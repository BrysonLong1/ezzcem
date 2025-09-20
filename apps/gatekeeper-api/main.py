import os
import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("GATEKEEPER_API_PORT", "8082"))
    uvicorn.run("apps.gatekeeper_api.routes.ingest:app", host="0.0.0.0", port=port, reload=False)
