# CRM UI Smoke Test

1. Start backend services:
   - `python apps/gatekeeper-api/main.py`
   - `python apps/metrics-api/main.py`
   - `python apps/bayes-service/main.py`
   - `python orchestration/flow_acquisition.py` (to generate marts)

2. Start UI:
   - `cd apps/crm-ui && npm install && npm run dev`

3. In browser:
   - Visit http://localhost:5173
   - Click **Refresh** to load KPI cards & tables.
   - Use **Bandit Controls** → Recommend Arm, then Log Success/Failure for arms A/B/C.
