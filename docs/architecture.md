# Architecture Overview

_Last reviewed: 2024-04-02_

## Principles

- All sensitive client data is encrypted at rest and in transit.
- Production secrets are never stored in the code repository.
- Data exports are anonymized before being sent outside the platform.
- Access to client records requires authenticated internal users.

## Components

- Flask API service (`app/main.py`)
- SQLite storage for operational alerts
- Daily export and archiving flow
- Optional partner handoff process for control reconciliations

## Resilience

- Single-zone deployment is currently accepted for MVP phase.
- Recovery is based on daily backup restoration.
