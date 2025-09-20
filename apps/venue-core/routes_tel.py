import os, json, hmac, hashlib, asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request, Header
from pydantic import BaseModel
from .db import con

router = APIRouter(prefix="/tel", tags=["tel"])

TEL_WEBHOOK_SECRET = (os.getenv("TEL_WEBHOOK_SECRET") or "").encode("utf-8")

def _verify(sig: str, body: bytes) -> bool:
    if not TEL_WEBHOOK_SECRET or not sig: return False
    if sig.startswith("sha256="): sig = sig.split("=",1)[1]
    mac = hmac.new(TEL_WEBHOOK_SECRET, body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(mac, sig)

class ConnectIn(BaseModel):
    venue_id: str
    mode: str = "pull"   # 'pull' (Ezz pulls from TEL API) or 'push' (TEL posts webhooks)
    config: dict         # store api_base, api_key, etc.

@router.post("/connect")
def connect(body: ConnectIn):
    c = con()
    # upsert
    exists = c.execute("select id from tel_link where venue_id=?", [body.venue_id]).fetchone()
    if exists:
        c.execute("""update tel_link set status='CONNECTED', mode=?, config=?, connected_at=now(), disconnected_at=NULL
                     where venue_id=?""", [json.dumps(body.config), json.dumps(body.config), body.venue_id])
    else:
        c.execute("""insert into tel_link(venue_id,status,mode,config,connected_at)
                     values (?,?,?,?,now())""", [body.venue_id, "CONNECTED", body.mode, json.dumps(body.config)])
    c.execute("""insert into tel_sync_log(venue_id, action, status, message)
                 values (?,?,?,?)""", [body.venue_id, "connect", "OK", f"mode={body.mode}"])
    c.close()
    return {"ok": True}

@router.post("/disconnect/{venue_id}")
def disconnect(venue_id: str):
    c = con()
    c.execute("update tel_link set status='DISCONNECTED', disconnected_at=now() where venue_id=?", [venue_id])
    c.execute("""insert into tel_sync_log(venue_id, action, status, message)
                 values (?,?,?,?)""", [venue_id, "disconnect", "OK", ""])
    c.close()
    return {"ok": True}

@router.get("/status/{venue_id}")
def status(venue_id: str):
    c = con()
    row = c.execute("select status, mode, config, connected_at, disconnected_at from tel_link where venue_id=?", [venue_id]).fetchone()
    c.close()
    if not row:
        return {"status":"DISCONNECTED","mode":None,"connected_at":None,"disconnected_at":None,"config":None}
    keys = ["status","mode","config","connected_at","disconnected_at"]
    out = dict(zip(keys,row))
    try:
        out["config"] = json.loads(out["config"]) if out["config"] else None
    except Exception:
        pass
    return out

# --- Pull mode: Ezz calls TEL API and upserts promoter performance ---
class PullIn(BaseModel):
    venue_id: str
    event_id: str
    tel_event_id: str
    records: list  # list of {tel_promoter_id, promoter_name, invites, rsvps, checkins, sales, payout}

@router.post("/ingest")
def ingest(body: PullIn):
    c = con()
    # ensure venue_id exists
    v = c.execute("select id from venue where id=?", [body.venue_id]).fetchone()
    if not v:
        raise HTTPException(404, "venue not found")
    # upsert per promoter
    for r in body.records:
        row = c.execute("select id from promoter_performance where event_id=? and tel_promoter_id=?",
                        [body.event_id, r.get("tel_promoter_id")]).fetchone()
        fields = [
            body.venue_id, body.event_id, body.tel_event_id,
            r.get("tel_promoter_id"), r.get("promoter_name"),
            int(r.get("invites") or 0), int(r.get("rsvps") or 0), int(r.get("checkins") or 0),
            float(r.get("sales") or 0.0), float(r.get("payout") or 0.0),
            datetime.now(timezone.utc)
        ]
        if row:
            c.execute("""
              update promoter_performance
              set promoter_name=?, invites=?, rsvps=?, checkins=?, sales=?, payout=?, last_sync_at=?
              where event_id=? and tel_promoter_id=?
            """, [r.get("promoter_name"), int(r.get("invites") or 0), int(r.get("rsvps") or 0),
                  int(r.get("checkins") or 0), float(r.get("sales") or 0.0), float(r.get("payout") or 0.0),
                  datetime.now(timezone.utc), body.event_id, r.get("tel_promoter_id")])
        else:
            c.execute("""
              insert into promoter_performance(venue_id,event_id,tel_event_id,tel_promoter_id,promoter_name,invites,rsvps,checkins,sales,payout,last_sync_at)
              values (?,?,?,?,?,?,?,?,?,?,?)
            """, fields)
    c.execute("""insert into tel_sync_log(venue_id,event_id,action,status,message)
                 values (?,?,?,?,?)""", [body.venue_id, body.event_id, "pull", "OK", f"records={len(body.records)}"])
    c.close()
    return {"ok": True, "count": len(body.records)}

# --- Push mode: TEL posts webhooks to Ezz (signature verified) ---
@router.post("/webhook")
async def webhook(request: Request, x_tel_signature: str = Header(default="")):
    raw = await request.body()
    if not _verify(x_tel_signature, raw):
        raise HTTPException(401, "invalid signature")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except Exception:
        raise HTTPException(400, "invalid json")

    # expected payload: { venue_id, event_id, tel_event_id, records: [...] }
    venue_id = payload.get("venue_id")
    event_id = payload.get("event_id")
    records = payload.get("records") or []
    if not venue_id or not event_id:
        raise HTTPException(400, "missing venue_id or event_id")

    # Reuse ingest
    ingest(PullIn(venue_id=venue_id, event_id=event_id,
                  tel_event_id=payload.get("tel_event_id") or "",
                  records=records))
    return {"ok": True}
