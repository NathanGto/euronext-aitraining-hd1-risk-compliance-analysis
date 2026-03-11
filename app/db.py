import csv
import os
import sqlite3

DB_PATH = os.getenv("DB_PATH", "data/trading_alerts.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            phone TEXT,
            dob TEXT,
            national_id TEXT,
            iban TEXT,
            risk_country TEXT,
            pep_flag INTEGER
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            asset_symbol TEXT,
            side TEXT,
            quantity REAL,
            notional REAL,
            reporter_name TEXT,
            reporter_email TEXT,
            reporter_phone TEXT,
            notes TEXT,
            raw_payload TEXT,
            created_at TEXT
        )
        """
    )

    seed_users(cur)
    seed_clients(cur)

    conn.commit()
    conn.close()


def seed_users(cur):
    cur.execute("SELECT COUNT(*) AS c FROM users")
    if cur.fetchone()["c"] > 0:
        return

    users = [
        ("compliance.admin", "admin123", "admin"),
        ("ops.reviewer", "welcome1", "reviewer"),
        ("audit.readonly", "readonly", "audit"),
    ]
    cur.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users)


def seed_clients(cur):
    cur.execute("SELECT COUNT(*) AS c FROM clients")
    if cur.fetchone()["c"] > 0:
        return

    with open("data/clients.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cur.execute(
                """
                INSERT INTO clients (
                    id, first_name, last_name, email, phone, dob,
                    national_id, iban, risk_country, pep_flag
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["id"],
                    row["first_name"],
                    row["last_name"],
                    row["email"],
                    row["phone"],
                    row["dob"],
                    row["national_id"],
                    row["iban"],
                    row["risk_country"],
                    row["pep_flag"],
                ),
            )


def fetch_one(query):
    conn = get_conn()
    row = conn.execute(query).fetchone()
    conn.close()
    return dict(row) if row else None


def fetch_all(query):
    conn = get_conn()
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def execute(query, params):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params)
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id
