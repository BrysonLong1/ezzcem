import os
import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("METRICS_API_PORT", "8081"))
    uvicorn.run("apps.metrics_api.routes.kpis:app", host="0.0.0.0", port=port, reload=False)
