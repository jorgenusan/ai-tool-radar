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

Tip:

```bash
cd backend
cp sample.env .env
```

```env
APP_ENV=development
API_PREFIX=/v1

SUPABASE_URL=https://<project>.supabase.co
SUPABASE_SECRET_KEY=<service-role-key>

# OpenAI (required: embeddings + classifier + chat)
EMBEDDING_MODEL=openai:text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-4.1-mini
OPENAI_CLASSIFIER_MODEL=gpt-4.1-mini
OPENAI_API_KEY=<required>
EMBEDDINGS_TIMEOUT_SECONDS=15
EMBEDDINGS_MAX_RETRIES=1
LLM_TIMEOUT_SECONDS=20
LLM_MAX_RETRIES=1

# Scraping (Jina - required)
JINA_API_KEY=<required>
JINA_TIMEOUT_SECONDS=20
JINA_MAX_RETRIES=1

# CORS (comma-separated, empty disables CORS middleware)
CORS_ALLOW_ORIGINS=http://localhost:3000
```

Notes:
- This backend is **AI-required**. It is expected to run with real OpenAI and Jina API keys.
- Startup validates `OPENAI_API_KEY` and `JINA_API_KEY`. If missing, the app must fail fast.
- The hybrid search RPC (`match_resources_hybrid`) and `tool_embeddings` table must exist in Supabase (see `supabase/migrations/`).

## Run the API (development)

Run from the **project root** directory:

```bash
uv run --project backend uvicorn backend.main:app --reload
```

Alternatively, if you are inside the `backend` directory:

```bash
PYTHONPATH=.. uv run uvicorn backend.main:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/v1/health
```

## Quality checks

Run from the **project root** directory:

```bash
# Lint
uv run --project backend ruff check backend

# Tests
uv run --project backend pytest

# Type checks
uv run --project backend mypy backend
```

Alternatively, if you are inside the `backend` directory:

```bash
# Lint
uv run ruff check .

# Tests
PYTHONPATH=.. uv run pytest

# Type checks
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
  - Check `SUPABASE_URL` and `SUPABASE_SECRET_KEY`.
- Startup fails with AI config error:
  - Confirm `OPENAI_API_KEY` and `JINA_API_KEY` are set in `backend/.env`.
- Empty hybrid search results:
  - Confirm `tool_embeddings` has rows and the RPC `match_resources_hybrid` is deployed.
- Slow provider calls:
  - Review `*_TIMEOUT_SECONDS` and `*_MAX_RETRIES` values in `.env`.
