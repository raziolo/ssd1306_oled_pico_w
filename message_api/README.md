# Message API (Standalone Folder)

Self-contained FastAPI service for message updates, designed to be deployable or sparse-checked out independently.

## Features
- `POST /message` (token required): updates one persisted message row
- `GET /message` (token required): reads the current persisted message
- `GET /history` (token required): reads recent message history
- `GET /health` (token required): returns `{ "status": "ok" }`
- Token auth via SHA-256 digest comparison (`X-API-Token` header)
  - Preferred header value is plaintext token (server hashes and compares)
  - Backward-compatible: digest value in header is also accepted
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
- `API_PREFIX`: API prefix path, default `/api/v1`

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
curl -H "X-API-Token: my-secret-token" http://127.0.0.1:8000/api/v1/health

curl -H "X-API-Token: my-secret-token" http://127.0.0.1:8000/api/v1/message

curl -H "X-API-Token: my-secret-token" http://127.0.0.1:8000/api/v1/history?limit=20

curl -X POST http://127.0.0.1:8000/api/v1/message \
  -H "Content-Type: application/json" \
  -H "X-API-Token: my-secret-token" \
  -d '{"message":"Hello from API"}'
```

Response shapes:
- `GET /api/v1/message` -> latest message (resolved from newest history record): `{ "id": 123, "message": "...", "updated_at": "..." }`
- `GET /api/v1/history` -> `{ "items": [{ "id": 10, "message": "...", "updated_at": "..." }, ...] }`

## Troubleshooting
- If you previously saw `ModuleNotFoundError: No module named 'app'`, run with one of the commands above so Python resolves the package correctly.
