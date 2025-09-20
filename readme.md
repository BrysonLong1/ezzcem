# EZZ-CRM Orchestrated Pipeline

## Quickstart
```bash
python -m pip install -r requirements.txt

# Seed demo data (only if empty) + build daily rollups + dbt marts + QA
python orchestration/flow_acquisition.py
