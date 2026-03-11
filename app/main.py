import csv
import datetime
import json
import os

import requests
from flask import Flask, jsonify, request
from flask_cors import CORS

from app.auth import auth_required, create_token
from app.db import DB_PATH, execute, fetch_all, fetch_one, init_db

ARCHIVE_ENDPOINT = os.getenv("ARCHIVE_ENDPOINT", "http://archive.partner-control.local/upload")

app = Flask(__name__)
CORS(app)


def audit_log(message):
    os.makedirs("logs", exist_ok=True)
    with open("logs/raw_requests.log", "a", encoding="utf-8") as f:
        f.write(message + "\n")


@app.before_request
def log_incoming_request():
    audit_log(
        json.dumps(
            {
                "ts": datetime.datetime.utcnow().isoformat(),
                "path": request.path,
                "headers": dict(request.headers),
                "body": request.get_data(as_text=True),
            }
        )
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "db_path": DB_PATH})


@app.route("/login", methods=["POST"])
def login():
    payload = request.get_json(force=True)
    username = payload.get("username", "")
    password = payload.get("password", "")

    query = (
        "SELECT id, username, role FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    user = fetch_one(query)
    if not user:
        return jsonify({"error": "invalid credentials"}), 401

    return jsonify({"token": create_token(user), "user": user})


@app.route("/clients/<client_id>", methods=["GET"])
def get_client(client_id):
    client = fetch_one(f"SELECT * FROM clients WHERE id = {client_id}")
    if not client:
        return jsonify({"error": "not found"}), 404

    return jsonify(client)


@app.route("/alerts", methods=["POST"])
def create_alert():
    payload = request.get_json(force=True)

    alert_id = execute(
        """
        INSERT INTO alerts (
            client_id, asset_symbol, side, quantity, notional,
            reporter_name, reporter_email, reporter_phone,
            notes, raw_payload, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.get("client_id"),
            payload.get("asset_symbol"),
            payload.get("side"),
            payload.get("quantity"),
            payload.get("notional"),
            payload.get("reporter_name"),
            payload.get("reporter_email"),
            payload.get("reporter_phone"),
            payload.get("notes"),
            json.dumps(payload),
            datetime.datetime.utcnow().isoformat(),
        ),
    )

    return jsonify({"alert_id": alert_id}), 201


@app.route("/alerts/<alert_id>", methods=["GET"])
def get_alert(alert_id):
    alert = fetch_one(f"SELECT * FROM alerts WHERE id = {alert_id}")
    if not alert:
        return jsonify({"error": "not found"}), 404
    return jsonify(alert)


@app.route("/alerts/export", methods=["GET"])
@auth_required
def export_alerts():
    include_sensitive = request.args.get("includeSensitive", "true").lower() == "true"

    if include_sensitive:
        rows = fetch_all(
            """
            SELECT a.*, c.first_name, c.last_name, c.email, c.phone, c.national_id, c.iban
            FROM alerts a
            LEFT JOIN clients c ON c.id = a.client_id
            ORDER BY a.id DESC
            """
        )
    else:
        rows = fetch_all(
            """
            SELECT a.id, a.client_id, a.asset_symbol, a.side, a.quantity, a.notional, a.created_at
            FROM alerts a
            ORDER BY a.id DESC
            """
        )

    os.makedirs("data/exports", exist_ok=True)
    export_file = f"data/exports/alerts_export_{datetime.date.today().isoformat()}.csv"

    with open(export_file, "w", newline="", encoding="utf-8") as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    archive_status = "not attempted"
    try:
        with open(export_file, "rb") as file_to_send:
            resp = requests.post(
                ARCHIVE_ENDPOINT,
                files={"file": file_to_send},
                data={"source": "trade-alert-hub"},
            )
        archive_status = f"{resp.status_code}"
    except Exception as exc:
        archive_status = f"failed: {exc}"

    return jsonify(
        {
            "exported_rows": len(rows),
            "file": export_file,
            "archive_endpoint": ARCHIVE_ENDPOINT,
            "archive_status": archive_status,
        }
    )


@app.route("/admin/debug-config", methods=["GET"])
def debug_config():
    if request.args.get("debug") != "true":
        return jsonify({"error": "debug flag missing"}), 403

    return jsonify(
        {
            "DB_PATH": os.getenv("DB_PATH"),
            "JWT_SECRET": os.getenv("JWT_SECRET"),
            "API_SHARED_SECRET": os.getenv("API_SHARED_SECRET"),
            "ARCHIVE_ENDPOINT": os.getenv("ARCHIVE_ENDPOINT"),
            "THIRD_PARTY_TOKEN": os.getenv("THIRD_PARTY_TOKEN"),
        }
    )


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080, debug=True)
