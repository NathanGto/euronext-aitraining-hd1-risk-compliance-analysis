import json

import requests

API_BASE = "http://localhost:8080"

LOGIN = {
    "username": "compliance.admin",
    "password": "admin123",
}

with open("data/alert_backlog.json", "r", encoding="utf-8") as f:
    backlog = json.load(f)

login_resp = requests.post(f"{API_BASE}/login", json=LOGIN)
login_resp.raise_for_status()
token = login_resp.json()["token"]

for alert in backlog:
    resp = requests.post(f"{API_BASE}/alerts", json=alert)
    print(resp.status_code, resp.text)

export_resp = requests.get(
    f"{API_BASE}/alerts/export?includeSensitive=true",
    headers={"Authorization": f"Bearer {token}"},
)
print("export:", export_resp.status_code, export_resp.text)
