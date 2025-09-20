import csv, os, requests
from datetime import datetime, timezone

FINANCE_URL = os.getenv("FINANCE_URL","http://localhost:8085")

def post(path, payload):
    r = requests.post(FINANCE_URL+path, json=payload, timeout=30)
    r.raise_for_status(); return r.json()

def load_stripe_csv(path):
    # Stripe Payout or Balance Transaction export recommended
    with open(path, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            ts = r.get("Created (UTC)") or r.get("Date")
            typ = r.get("Type") or r.get("Type (grouped)")
            gross = float(r.get("Amount", "0").replace(",",""))
            fee = float(r.get("Fee", "0").replace(",",""))
            tax = float(r.get("Tax", "0").replace(",","")) if r.get("Tax") else 0.0
            net = gross - fee - tax
            ext = r.get("Balance transaction ID") or r.get("Charge ID") or r.get("ID")
            kind = "charge" if "charge" in typ else ("refund" if "refund" in typ else ("payout" if "payout" in typ else "other"))
            yield dict(ts=datetime.fromisoformat(ts).replace(tzinfo=timezone.utc).isoformat(),
                       source="stripe", kind=kind, external_id=ext, currency="USD",
                       gross=gross, fee=fee, tax=tax, net=net, customer_id=None, memo=typ)

def ingest_file(path):
    for p in load_stripe_csv(path):
        post("/finance/txn", p)

if __name__ == "__main__":
    import sys
    ingest_file(sys.argv[1])
