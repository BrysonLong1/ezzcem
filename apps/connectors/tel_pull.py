import os, requests, argparse

VENUE_API = os.getenv("VENUE_API", "http://localhost:8086")
TEL_API_BASE = os.getenv("TEL_API_BASE", "https://api.telapp.example")
TEL_API_KEY = os.getenv("TEL_API_KEY", "changeme")

def fetch_tel_records(tel_event_id: str):
    r = requests.get(f"{TEL_API_BASE}/events/{tel_event_id}/promoter_performance",
                     headers={"Authorization": f"Bearer {TEL_API_KEY}"}, timeout=30)
    r.raise_for_status()
    return r.json()  # expect list of {tel_promoter_id, promoter_name, invites, rsvps, checkins, sales, payout}

def push_to_ezz(venue_id: str, event_id: str, tel_event_id: str, records: list):
    r = requests.post(f"{VENUE_API}/tel/ingest", json={
        "venue_id": venue_id, "event_id": event_id, "tel_event_id": tel_event_id, "records": records
    }, timeout=30)
    r.raise_for_status()
    return r.json()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--venue-id", required=True)
    ap.add_argument("--event-id", required=True)
    ap.add_argument("--tel-event-id", required=True)
    args = ap.parse_args()

    data = fetch_tel_records(args.tel_event_id)
    res = push_to_ezz(args.venue_id, args.event_id, args.tel_event_id, data)
    print(res)
