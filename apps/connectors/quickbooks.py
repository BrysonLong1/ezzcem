import os, time, requests, json
from datetime import datetime, timezone

# Set in env: QBO_CLIENT_ID, QBO_CLIENT_SECRET, QBO_REFRESH_TOKEN, QBO_REALM_ID
QBO_BASE = "https://quickbooks.api.intuit.com/v3/company"

def _refresh_access_token():
    url = "https://oauth.platform.intuit.com/oauth2/v1/tokens/bearer"
    data = {"grant_type": "refresh_token", "refresh_token": os.getenv("QBO_REFRESH_TOKEN")}
    auth = (os.getenv("QBO_CLIENT_ID"), os.getenv("QBO_CLIENT_SECRET"))
    r = requests.post(url, data=data, auth=auth, headers={"Accept":"application/json"})
    r.raise_for_status()
    tok = r.json()
    return tok["access_token"]

def _headers(token):
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

def create_account(name, acct_type, code=None, sub_type=None):
    token = _refresh_access_token()
    realm = os.getenv("QBO_REALM_ID")
    url = f"{QBO_BASE}/{realm}/account?minorversion=70"
    payload = {
        "Name": name,
        "AccountType": acct_type,    # 'Bank'|'Income'|'Expense'|'Other Current Liability'...
    }
    if code: payload["AcctNum"] = code
    if sub_type: payload["AccountSubType"] = sub_type
    r = requests.post(url, headers=_headers(token), data=json.dumps(payload))
    r.raise_for_status()
    return r.json()

def post_journal_entry(lines, txn_date=None, memo=None):
    """
    lines = [
      {"AccountRef":{"value": "123"}, "DetailType":"JournalEntryLineDetail", "Amount": 100.0, "PostingType":"Debit"},
      {"AccountRef":{"value": "456"}, "DetailType":"JournalEntryLineDetail", "Amount": 100.0, "PostingType":"Credit"}
    ]
    """
    token = _refresh_access_token()
    realm = os.getenv("QBO_REALM_ID")
    url = f"{QBO_BASE}/{realm}/journalentry?minorversion=70"
    payload = {
        "TxnDate": (txn_date or datetime.now(timezone.utc).date().isoformat()),
        "PrivateNote": memo or "",
        "Line": lines
    }
    r = requests.post(url, headers=_headers(token), data=json.dumps(payload))
    r.raise_for_status()
    return r.json()
