from fastapi import APIRouter, HTTPException
from .db import con

router = APIRouter(prefix="/promoters", tags=["promoters"])

@router.get("/performance/by_event/{event_id}")
def by_event(event_id: str):
    c = con()
    rows = c.execute("""
      select promoter_name, tel_promoter_id, invites, rsvps, checkins, sales, payout, last_sync_at
      from promoter_performance
      where event_id=?
      order by checkins desc, sales desc
    """, [event_id]).fetchall()
    c.close()
    keys = ["promoter_name","tel_promoter_id","invites","rsvps","checkins","sales","payout","last_sync_at"]
    return [dict(zip(keys,r)) for r in rows]
