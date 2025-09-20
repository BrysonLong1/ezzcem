from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict
import random

app = FastAPI(title="Bayes Service (Thompson Sampling)")

# In-memory state (swap for DB/Redis in prod)
STATE: Dict[str, Dict[str, Dict[str,int]]] = {}
# campaign -> arm -> {"success":int, "fail":int}

class Observe(BaseModel):
    campaign: str
    arm: str
    reward: int  # 1 or 0

class Recommend(BaseModel):
    campaign: str

def ensure_campaign(campaign: str):
    if campaign not in STATE:
        STATE[campaign] = {}

@app.post("/observe")
def observe(obs: Observe):
    ensure_campaign(obs.campaign)
    arm = STATE[obs.campaign].setdefault(obs.arm, {"success":1, "fail":1})  # Beta(1,1) prior
    if obs.reward == 1:
        arm["success"] += 1
    else:
        arm["fail"] += 1
    return {"ok": True, "state": STATE[obs.campaign]}

@app.post("/recommend")
def recommend(req: Recommend):
    ensure_campaign(req.campaign)
    if not STATE[req.campaign]:
        # Cold start: pick a placeholder arm
        return {"arm": "default"}
    best_arm, best_draw = None, -1.0
    for arm_name, sf in STATE[req.campaign].items():
        # Thompson: sample from Beta(alpha, beta)
        import random
        import math
        # simple beta sampling via Python's random.gammavariate
        a = sf["success"]
        b = sf["fail"]
        x = random.gammavariate(a, 1.0)
        y = random.gammavariate(b, 1.0)
        draw = x / (x + y)
        if draw > best_draw:
            best_draw, best_arm = draw, arm_name
    return {"arm": best_arm, "sample": best_draw}
