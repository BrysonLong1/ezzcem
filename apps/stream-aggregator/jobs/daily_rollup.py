import os
from datetime import datetime, timezone
import duckdb
import pandas as pd

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")
DATA_DIR = os.getenv("DATA_DIR", "storage")
os.makedirs(DATA_DIR, exist_ok=True)

# Connect
if DB_URL.startswith("duckdb:///"):
    db_path = DB_URL.replace("duckdb:///", "")
    con = duckdb.connect(db_path)
else:
    # DuckDB can attach Postgres via extensions, but keep it simple/local.
    con = duckdb.connect("ezz.duckdb")

# Base event tables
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

# Create/refresh daily aggregate table
con.execute("""
CREATE TABLE IF NOT EXISTS acq_daily (
  day DATE, source TEXT, campaign_id TEXT, adset_id TEXT, creative_id TEXT,
  impressions BIGINT, clicks BIGINT, spend DOUBLE
);
""")

# Build aggregates and upsert (replace for simplicity)
df = con.execute("""
WITH i AS (
  SELECT DATE_TRUNC('day', ts)::DATE AS day, source, campaign_id, adset_id, creative_id,
         COUNT(*)::BIGINT AS impressions
  FROM events_impressions
  GROUP BY 1,2,3,4,5
),
c AS (
  SELECT DATE_TRUNC('day', ts)::DATE AS day, source, campaign_id, adset_id, creative_id,
         COUNT(*)::BIGINT AS clicks
  FROM events_clicks
  GROUP BY 1,2,3,4,5
),
s AS (
  SELECT DATE_TRUNC('day', ts)::DATE AS day, source, campaign_id, adset_id, creative_id,
         SUM(spend)::DOUBLE AS spend
  FROM events_spend
  GROUP BY 1,2,3,4,5
)
SELECT coalesce(i.day, c.day, s.day) AS day,
       coalesce(i.source, c.source, s.source) AS source,
       coalesce(i.campaign_id, c.campaign_id, s.campaign_id) AS campaign_id,
       coalesce(i.adset_id, c.adset_id, s.adset_id) AS adset_id,
       coalesce(i.creative_id, c.creative_id, s.creative_id) AS creative_id,
       coalesce(i.impressions, 0) AS impressions,
       coalesce(c.clicks, 0) AS clicks,
       coalesce(s.spend, 0.0) AS spend
FROM i
FULL OUTER JOIN c USING(day,source,campaign_id,adset_id,creative_id)
FULL OUTER JOIN s USING(day,source,campaign_id,adset_id,creative_id)
ORDER BY 1,2,3,4,5;
""").fetch_df()

con.execute("DELETE FROM acq_daily;")
con.register("tmp_df", df)
con.execute("INSERT INTO acq_daily SELECT * FROM tmp_df;")
con.unregister("tmp_df")

out_path = os.path.join(DATA_DIR, "acq_daily.parquet")
df.to_parquet(out_path, index=False)

print(f"[{datetime.now(timezone.utc).isoformat()}] acq_daily refreshed -> {out_path} rows={len(df)}")
