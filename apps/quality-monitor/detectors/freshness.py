import os, duckdb
from datetime import datetime, timezone

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")
if DB_URL.startswith("duckdb:///"):
    con = duckdb.connect(DB_URL.replace("duckdb:///", ""))
else:
    con = duckdb.connect("ezz.duckdb")

def check_freshness(table: str, threshold_hours: int = 24):
    sql = f"SELECT max(ts) as max_ts FROM {table}"
    row = con.execute(sql).fetchone()
    if not row or row[0] is None:
        return {"table": table, "status": "empty"}
    max_ts = row[0]
    age_hours = (datetime.now(timezone.utc) - max_ts).total_seconds() / 3600
    status = "fresh" if age_hours <= threshold_hours else "stale"
    return {"table": table, "max_ts": max_ts.isoformat(), "age_hours": round(age_hours,2), "status": status}

if __name__ == "__main__":
    for t in ["events_impressions","events_clicks","events_spend","events_purchases"]:
        print(check_freshness(t))
