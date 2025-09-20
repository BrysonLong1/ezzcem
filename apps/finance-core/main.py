import os, uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import router as finance_router
from .db import init_schema

init_schema()
app = FastAPI(title="Finance Core", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(finance_router)

if __name__ == "__main__":
    uvicorn.run("apps.finance_core.main:app", host="0.0.0.0", port=int(os.getenv("FINANCE_API_PORT","8085")), reload=False)
