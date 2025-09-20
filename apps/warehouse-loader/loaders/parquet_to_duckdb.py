import os, duckdb, glob

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")
DATA_DIR = os.getenv("DATA_DIR", "storage")

if DB_URL.startswith("duckdb:///"):
    con = duckdb.connect(DB_URL.replace("duckdb:///", ""))
else:
    con = duckdb.connect("ezz.duckdb")

def load_parquet(pattern: str, table: str):
    paths = glob.glob(os.path.join(DATA_DIR, pattern))
    if not paths:
        print(f"No files for pattern {pattern}")
        return
    con.execute(f"CREATE TABLE IF NOT EXISTS {table} AS SELECT * FROM read_parquet('{paths[0]}') WHERE 1=0;")
    for p in paths:
        con.execute(f"INSERT INTO {table} SELECT * FROM read_parquet('{p}');")
        print(f"Loaded {p} -> {table}")

if __name__ == "__main__":
    # Example usage: load daily rollups if any external job produces them
    load_parquet("acq_daily.parquet", "acq_daily")
