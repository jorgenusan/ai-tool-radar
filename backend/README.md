# Backend API (FastAPI)

FastAPI backend for AI Tool Radar. It handles ingestion, hybrid search, chat orchestration, and catalog operations on top of Supabase.

## Requirements

- Python 3.13+
- `uv` installed
- Supabase project (for real DB/RPC execution)

## Project structure (relevant)

```text
backend/
  main.py
  api/
    router.py
    routers/
  config.py
  db/
  models/
  crud/
  services/
  providers/
  tests/
```

## Install dependencies

```bash
cd backend
uv sync --dev
```

## Environment variables

Create `backend/.env` (or export variables) with at least:

```env
APP_ENV=development
API_PREFIX=/v1

SUPABASE_URL=https://<project>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<service-role-key>

# Embeddings
EMBEDDING_MODEL=openai:text-embedding-3-small
OPENAI_API_KEY=<optional-for-local-if-stub-enabled>
ALLOW_STUB_EMBEDDINGS_FALLBACK=true
EMBEDDINGS_TIMEOUT_SECONDS=15
EMBEDDINGS_MAX_RETRIES=1

# Scraping (Jina)
JINA_API_KEY=<optional-if-not-testing-real-scrape>
JINA_TIMEOUT_SECONDS=20
JINA_MAX_RETRIES=1

# CORS (comma-separated, empty disables CORS middleware)
CORS_ALLOW_ORIGINS=http://localhost:3000
```

Notes:
- If `OPENAI_API_KEY` is missing and `ALLOW_STUB_EMBEDDINGS_FALLBACK=true`, the backend uses a deterministic local embeddings stub for development.
- The hybrid search RPC (`match_resources_hybrid`) and `tool_embeddings` table must exist in Supabase (see `supabase/migrations/`).

## Run the API (development)

```bash
cd backend
uv run uvicorn backend.main:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/v1/health
```

## Quality checks

Run lint:

```bash
cd backend
uv run ruff check .
```

Run tests:

```bash
cd backend
uv run pytest
```

Run type checks:

```bash
cd backend
uv run mypy .
```

## Pre-commit

Install hooks once:

```bash
cd backend
uv run pre-commit install
```

Run manually:

```bash
cd backend
uv run pre-commit run --all-files
```

## API endpoints (MVP)

- `GET /v1/health`
- `POST /v1/chat`
- `POST /v1/ingest`
- `GET /v1/resources`
- `GET /v1/resources/{id}`
- `PATCH /v1/resources/{id}`

## Troubleshooting

- `500` on startup with Supabase:
  - Check `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY`.
- Empty hybrid search results:
  - Confirm `tool_embeddings` has rows and the RPC `match_resources_hybrid` is deployed.
- Slow provider calls:
  - Review `*_TIMEOUT_SECONDS` and `*_MAX_RETRIES` values in `.env`.
