from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict
import os, duckdb
from datetime import datetime

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")
if DB_URL.startswith("duckdb:///"):
    con = duckdb.connect(DB_URL.replace("duckdb:///", ""))
else:
    con = duckdb.connect("ezz.duckdb")

app = FastAPI(title="Gatekeeper API", version="1.0.0")

class ImpressionIn(BaseModel):
    ts: datetime
    source: str
    campaign_id: str
    adset_id: Optional[str] = None
    creative_id: str
    user_id: Optional[str] = None
    cost: Optional[float] = None
    frequency: Optional[int] = None
    ctx: Optional[Dict[str,str]] = None

class ClickIn(BaseModel):
    ts: datetime
    source: str
    campaign_id: str
    adset_id: Optional[str] = None
    creative_id: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    ctx: Optional[Dict[str,str]] = None

class PurchaseIn(BaseModel):
    ts: datetime
    source: str
    user_id: str
    order_id: str
    revenue: float
    cost_of_goods: Optional[float] = None
    currency: Optional[str] = "USD"
    campaign_id: Optional[str] = None
    adset_id: Optional[str] = None
    creative_id: Optional[str] = None
    ctx: Optional[Dict[str,str]] = None

class SpendIn(BaseModel):
    ts: datetime
    source: str
    campaign_id: str
    adset_id: Optional[str] = None
    creative_id: Optional[str] = None
    spend: float
    currency: Optional[str] = "USD"

@app.post("/ingest/impression")
def ingest_impression(body: ImpressionIn):
    con.execute("""
        INSERT INTO events_impressions
        (ts,source,campaign_id,adset_id,creative_id,user_id,cost,frequency)
        VALUES (?,?,?,?,?,?,?,?)
    """, (body.ts, body.source, body.campaign_id, body.adset_id, body.creative_id, body.user_id, body.cost, body.frequency))
    return {"status":"ok"}

@app.post("/ingest/click")
def ingest_click(body: ClickIn):
    con.execute("""
        INSERT INTO events_clicks
        (ts,source,campaign_id,adset_id,creative_id,user_id,session_id)
        VALUES (?,?,?,?,?,?,?)
    """, (body.ts, body.source, body.campaign_id, body.adset_id, body.creative_id, body.user_id, body.session_id))
    return {"status":"ok"}

@app.post("/ingest/purchase")
def ingest_purchase(body: PurchaseIn):
    con.execute("""
        INSERT INTO events_purchases
        (ts,source,user_id,order_id,revenue,cost_of_goods,currency,campaign_id,adset_id,creative_id)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (body.ts, body.source, body.user_id, body.order_id, body.revenue, body.cost_of_goods, body.currency, body.campaign_id, body.adset_id, body.creative_id))
    return {"status":"ok"}

@app.post("/ingest/spend")
def ingest_spend(body: SpendIn):
    con.execute("""
        INSERT INTO events_spend
        (ts,source,campaign_id,adset_id,creative_id,spend,currency)
        VALUES (?,?,?,?,?,?,?)
    """, (body.ts, body.source, body.campaign_id, body.adset_id, body.creative_id, body.spend, body.currency))
    return {"status":"ok"}
