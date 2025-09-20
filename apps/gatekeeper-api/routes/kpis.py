from fastapi import FastAPI, Query
from typing import Optional
import os, duckdb
import pandas as pd

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")
if DB_URL.startswith("duckdb:///"):
    con = duckdb.connect(DB_URL.replace("duckdb:///", ""))
else:
    con = duckdb.connect("ezz.duckdb")

app = FastAPI(title="Metrics API", version="1.0.0")

@app.get("/kpi/acquisition")
def acquisition(day: Optional[str]=Query(None), source: Optional[str]=None):
    sql = "SELECT * FROM mart_acq_daily"
    clauses = []
    if day: clauses.append(f"day = DATE '{day}'")
    if source: clauses.append(f"source = '{source}'")
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    df = con.execute(sql).fetch_df()
    return df.to_dict(orient="records")

@app.get("/kpi/conversion")
def conversion(day: Optional[str]=Query(None), source: Optional[str]=None):
    sql = "SELECT * FROM mart_conv_daily"
    clauses = []
    if day: clauses.append(f"day = DATE '{day}'")
    if source: clauses.append(f"source = '{source}'")
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    df = con.execute(sql).fetch_df()
    return df.to_dict(orient="records")

@app.get("/kpi/revenue")
def revenue(day: Optional[str]=Query(None), source: Optional[str]=None):
    sql = "SELECT * FROM mart_rev_daily"
    clauses = []
    if day: clauses.append(f"day = DATE '{day}'")
    if source: clauses.append(f"source = '{source}'")
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    df = con.execute(sql).fetch_df()
    return df.to_dict(orient="records")
