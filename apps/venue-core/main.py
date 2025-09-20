import os, uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import init_schema
from .routes_venues import router as venues_router
from .routes_events import router as events_router
from .routes_webhooks import router as webhooks_router
from .routes_stream import router as stream_router
from .routes_tel import router as tel_router
from .routes_promoters import router as promoters_router

init_schema()
app = FastAPI(title="Venue Core", version="1.1.0")
app.add_middleware(CORSIMM := CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(venues_router)
app.include_router(events_router)
app.include_router(webhooks_router)     # eventlock (venue ops)
app.include_router(stream_router)       # SSE updates
app.include_router(tel_router)          # TEL link + ingest/webhook
app.include_router(promoters_router)    # Promoter performance queries

if __name__ == "__main__":
    uvicorn.run("apps.venue_core.main:app", host="0.0.0.0", port=int(os.getenv("VENUE_API_PORT","8086")), reload=False)
