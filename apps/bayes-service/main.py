import os
import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("BAYES_API_PORT", "8083"))
    uvicorn.run("apps.bayes_service.api.thompson:app", host="0.0.0.0", port=port, reload=False)
