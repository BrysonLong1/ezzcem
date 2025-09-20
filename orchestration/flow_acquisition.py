from datetime import datetime, timezone, date
import os
from prefect import flow, task, get_run_logger
from orchestration.utils import run
from orchestration.run_dbt import run_dbt_all

# Environment defaults
DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")
DATA_DIR = os.getenv("DATA_DIR", "storage")

# ---------- Tasks ----------

@task
def seed_demo_if_empty():
    """
    Seeds a week of synthetic events if the base tables are empty.
    Safe to run repeatedly; only seeds when empty.
    """
    from duckdb import connect
    logger = get_run_logger()
    path = DB_URL.replace("duckdb:///", "") if DB_URL.startswith("duckdb:///") else "ezz.duckdb"
    con = connect(path)
    # ensure tables exist
    con.execute("""
        CREATE TABLE IF NOT EXISTS events_impressions (
          ts TIMESTAMP, source TEXT, campaign_id TEXT, adset_id TEXT, creative_id TEXT, user_id TEXT,
          cost DOUBLE, frequency INTEGER
        );
        CREATE TABLE IF NOT EXISTS events_clicks (
          ts TIMESTAMP, source TEXT, campaign_id TEXT, adset_id TEXT, creative_id TEXT, user_id TEXT, session_id TEXT
        );
        CREATE TABLE IF NOT EXISTS events_purchases (
          ts TIMESTAMP, source TEXT, user_id TEXT, order_id TEXT, revenue DOUBLE, cost_of_goods DOUBLE,
          currency TEXT, campaign_id TEXT, adset_id TEXT, creative_id TEXT
        );
        CREATE TABLE IF NOT EXISTS events_spend (
          ts TIMESTAMP, source TEXT, campaign_id TEXT, adset_id TEXT, creative_id TEXT, spend DOUBLE, currency TEXT
        );
    """)
    counts = {}
    for t in ["events_impressions","events_clicks","events_purchases","events_spend"]:
        counts[t] = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    if sum(counts.values()) == 0:
        logger.info("No events found; seeding demo data...")
        run(["python", "apps/stream-aggregator/jobs/seed_demo.py"])
    else:
        logger.info(f"Tables already populated: {counts}")

@task
def rollup_daily():
    """
    Builds acq_daily (impressions, clicks, spend) aggregate.
    """
    run(["python", "apps/stream-aggregator/jobs/daily_rollup.py"])

@task
def build_marts():
    """
    Runs dbt models and tests to materialize marts:
      - mart_acq_daily (CTR/CPC/CPM)
      - mart_conv_daily (CVR/CPA placeholder)
      - mart_rev_daily (ROAS/ROI/AOV)
      - mart_retention_daily (active_30d, churn, cohort LTV) if present
      - finance views if present
    """
    run_dbt_all()

@task
def quality_checks():
    """
    Runs basic freshness checks on event tables.
    """
    run(["python", "apps/quality-monitor/detectors/freshness.py"])

@task
def show_sample_outputs():
    """
    Prints a small sample of KPI rows to stdout for verification.
    """
    import duckdb
    logger = get_run_logger()
    path = DB_URL.replace("duckdb:///", "") if DB_URL.startswith("duckdb:///") else "ezz.duckdb"
    con = duckdb.connect(path)
    for view in ["mart_acq_daily", "mart_conv_daily", "mart_rev_daily"]:
        try:
            df = con.execute(f"SELECT * FROM {view} ORDER BY day DESC LIMIT 5").fetch_df()
            logger.info(f"=== {view} (top 5) ===\n{df}")
        except Exception as e:
            logger.warning(f"{view} not available yet: {e}")

# ---- Finance: monthly close task (added) ----
@task
def monthly_close_task(month_str: str, tax_reserve_pct: float = 0.25):
    """
    Run finance monthly close for YYYY-MM-01, including tax reserve move.
    Example: month_str="2025-09-01"
    """
    from apps.finance_core.close import monthly_close  # local import to avoid import-time deps
    y, m, _ = map(int, month_str.split("-"))
    res = monthly_close(date(y, m, 1), tax_reserve_pct=tax_reserve_pct)
    print("Monthly close:", res)

# ---------- Flow ----------

@flow(name="acquisition_pipeline")
def acquisition_pipeline(run_seed: bool = True, run_monthly_close: bool = False, close_month: str | None = None):
    """
    End-to-end pipeline:
    1) Seed demo data if empty (optional)
    2) Build daily aggregates
    3) Run dbt marts
    4) Run quality checks
    5) Print KPI samples
    6) (Optional) Run finance monthly close for `close_month` (YYYY-MM-01)
    """
    start = datetime.now(timezone.utc)
    if run_seed:
        seed_demo_if_empty()
    rollup_daily()
    build_marts()
    quality_checks()
    show_sample_outputs()

    if run_monthly_close:
        # Default to first day of current month if not provided
        if not close_month:
            today = datetime.now(timezone.utc).date()
            close_month = f"{today.year}-{today.month:02d}-01"
        monthly_close_task(close_month)

    print(f"Pipeline completed at {datetime.now(timezone.utc).isoformat()} (started {start.isoformat()})")

if __name__ == "__main__":
    acquisition_pipeline()
