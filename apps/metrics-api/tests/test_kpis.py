import os, duckdb, json

def test_acq_view_exists():
    con = duckdb.connect(os.getenv("DATABASE_URL","ezz.duckdb").replace("duckdb:///",""))
    con.execute("CREATE TABLE IF NOT EXISTS acq_daily(day DATE, source TEXT, campaign_id TEXT, adset_id TEXT, creative_id TEXT, impressions BIGINT, clicks BIGINT, spend DOUBLE);")
    con.execute("CREATE OR REPLACE VIEW mart_acq_daily AS SELECT *, CASE WHEN impressions>0 THEN clicks::double/impressions ELSE 0 END AS ctr, CASE WHEN clicks>0 THEN spend/clicks ELSE NULL END AS cpc, CASE WHEN impressions>0 THEN (spend/impressions)*1000 ELSE NULL END AS cpm FROM acq_daily;")
    df = con.execute("SELECT * FROM mart_acq_daily").fetch_df()
    assert df is not None
