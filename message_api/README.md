# Message API (Standalone Folder)

Self-contained FastAPI service for message updates, designed to be deployable or sparse-checked out independently.

## Features
- `POST /message` (token required): updates one persisted message row
- `GET /health` (token required): returns `{ "status": "ok" }`
- Token auth via SHA-256 digest comparison (`X-API-Token` header)
- PostgreSQL via `DATABASE_URL`

## Setup (uv)
```bash
cd message_api
uv sync
```

## Configuration
Create `.env` from `.env.example`:

- `DATABASE_URL`: SQLAlchemy URL for Postgres, e.g. `postgresql+psycopg://user:pass@host:5432/db`
- `TOKEN_DIGEST`: SHA-256 hex digest of your plaintext API token
- `MESSAGE_ROW_ID`: integer row id used for the single mutable message (default `1`)

Generate digest example:
```bash
python -c "import hashlib; print(hashlib.sha256(b'my-secret-token').hexdigest())"
```

## Run
```bash
cd message_api
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

From repository root, equivalent:
```bash
uv run --directory message_api uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API usage
```bash
curl -H "X-API-Token: my-secret-token" http://127.0.0.1:8000/health

curl -X POST http://127.0.0.1:8000/message \
  -H "Content-Type: application/json" \
  -H "X-API-Token: my-secret-token" \
  -d '{"message":"Hello from API"}'
```

## Troubleshooting
- If you previously saw `ModuleNotFoundError: No module named 'app'`, run with one of the commands above so Python resolves the package correctly.
