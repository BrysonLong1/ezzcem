import os, duckdb
from datetime import datetime, timedelta, timezone
import random

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")
if DB_URL.startswith("duckdb:///"):
    con = duckdb.connect(DB_URL.replace("duckdb:///", ""))
else:
    con = duckdb.connect("ezz.duckdb")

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

now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
sources = ["meta", "google"]
campaigns = ["campA", "campB"]
adsets = ["set1", "set2"]
creatives = ["cr1", "cr2"]
users = [f"u{i}" for i in range(1,201)]

rows_i, rows_c, rows_p, rows_s = [], [], [], []
for d in range(7):
    day = now - timedelta(days=d)
    for src in sources:
        for camp in campaigns:
            for aset in adsets:
                for cr in creatives:
                    imp = random.randint(500, 1500)
                    clk = int(imp * random.uniform(0.02, 0.08))
                    spend = imp * random.uniform(0.001, 0.005)
                    rows_s.append((day, src, camp, aset, cr, spend, "USD"))
                    for _ in range(imp):
                        rows_i.append((day, src, camp, aset, cr, random.choice(users), None, random.randint(1,5)))
                    for _ in range(clk):
                        rows_c.append((day, src, camp, aset, cr, random.choice(users), None))
                    orders = int(clk * random.uniform(0.05, 0.20))
                    for k in range(orders):
                        rev = random.choice([25, 40, 60, 80, 120])
                        cogs = rev * 0.4
                        rows_p.append((day, "stripe", random.choice(users), f"{camp}-{aset}-{cr}-{d}-{k}", rev, cogs, "USD", camp, aset, cr))

con.executemany("INSERT INTO events_impressions VALUES (?,?,?,?,?,?,?,?)", rows_i)
con.executemany("INSERT INTO events_clicks VALUES (?,?,?,?,?,?,?)", rows_c)
con.executemany("INSERT INTO events_spend VALUES (?,?,?,?,?,?,?)", rows_s)
con.executemany("INSERT INTO events_purchases VALUES (?,?,?,?,?,?,?,?,?,?)", rows_p)

print(f"Seeded: impressions={len(rows_i)}, clicks={len(rows_c)}, spend_rows={len(rows_s)}, purchases={len(rows_p)}")
