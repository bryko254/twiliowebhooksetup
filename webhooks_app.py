import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict

from flask import Flask, jsonify, request


DB_PATH = os.environ.get("WEBHOOK_DB_PATH", "./webhooks.db")
app = Flask(__name__)


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            method TEXT NOT NULL,
            created_at TEXT NOT NULL,
            headers TEXT NOT NULL,
            form TEXT,
            raw_body BLOB
        )
        """
    )
    conn.commit()
    conn.close()


@app.before_request
def ensure_db() -> None:
    init_db()


def serialize_row(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "method": row["method"],
        "created_at": row["created_at"],
        "headers": json.loads(row["headers"] or "{}"),
        "form": json.loads(row["form"] or "{}"),
        "raw_body": (row["raw_body"] or b"").decode("utf-8", errors="replace"),
    }


@app.route("/twilio", methods=["POST"])
def capture_webhook():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    headers = {k: v for k, v in request.headers.items()}
    form_payload = request.form.to_dict(flat=False)
    raw_body = request.get_data(cache=True)

    conn.execute(
        """
        INSERT INTO events (method, created_at, headers, form, raw_body)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            request.method,
            datetime.now(tz=timezone.utc).isoformat(),
            json.dumps(headers),
            json.dumps(form_payload),
            raw_body,
        ),
    )
    conn.commit()
    conn.close()
    return ("", 200)


@app.route("/twilio", methods=["GET"])
def list_events():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, method, created_at, headers, form, raw_body FROM events ORDER BY id DESC LIMIT 10"
    ).fetchall()
    conn.close()
    events = [serialize_row(row) for row in rows]
    return jsonify({"events": events})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8001)
