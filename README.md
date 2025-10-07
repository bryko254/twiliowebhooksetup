# Webhooks Inbox Lite

Minimal Flask webhook capture app suitable for Twilio tutorials or sandbox installs. Ideal for open-source distribution on GitHub.

## Features
- `POST /twilio` persists headers, form fields, and raw body to SQLite.
- `GET /twilio` returns the 10 most recent events as JSON.
- Lightweight dependency stack (Flask only); runs with `flask run` or Gunicorn.

## Quick Start
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export WEBHOOK_DB_PATH=$(pwd)/webhooks.db
flask --app webhooks_app run --host 127.0.0.1 --port 8001
```

## Deployment Notes
- Reverse proxy with Nginx or Caddy if exposing to the internet.
- For persistence, ensure the process has write access to the `WEBHOOK_DB_PATH`.
- Consider upgrading to the Pro edition for HTML dashboards, systemd automation, and deployment scripts.
