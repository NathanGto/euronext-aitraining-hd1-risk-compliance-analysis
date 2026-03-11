# Euronext Trade Alert Hub (MVP)

Trade Alert Hub is an internal prototype used by Compliance Operations to collect and review suspicious trading alerts across Euronext entities.

## Business context

- The app is used by 3 teams: Compliance Ops, Market Surveillance and Internal Audit.
- Alerts can include trader identifiers, client data and free-text comments from reviewers.
- Data can be exported daily for archiving and external control functions.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

The API listens on `http://localhost:8080`.

## Main endpoints

- `POST /login`
- `GET /clients/<id>`
- `POST /alerts`
- `GET /alerts/<id>`
- `GET /alerts/export`
- `GET /admin/debug-config?debug=true`

## Notes

- This repository reflects a fast-moving MVP used across entities.
- Some documentation may not yet be aligned with latest implementation details.
