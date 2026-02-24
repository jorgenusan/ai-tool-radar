# Backend: AI Tool Radar API

FastAPI backend for ingestion, search, and chat orchestration.

## Tech Stack

- **Framework**: FastAPI (Python 3.13)
- **Dependency Manager**: uv
- **Database**: Supabase (Postgres + pgvector)
- **AI Orchestration**: LiteLLM
- **Structured Extraction**: Instructor (Pydantic)
- **Scraping**: Jina Reader

## Setup

### 1. Dependencies
```bash
uv sync --dev
```

### 2. Configuration
```bash
cp sample.env .env
```

| Variable | Purpose |
|---|---|
| `SUPABASE_URL` / `SUPABASE_SECRET_KEY` | Database access |
| `*_API_KEY` | Provider API Key (OpenAI, Anthropic, Gemini) |
| `JINA_API_KEY` | Scraping service key |

### 3. Development
```bash
uv run uvicorn main:app --reload
```

## Workflows

### Ingestion Pipeline
1. **Scrape**: Clean Markdown extraction via Jina.
2. **Extract**: Structured metadata extraction via Instructor.
3. **Embed**: Vector generation for semantic indexing.
4. **Store**: Persistence in Supabase (Resource + Embedding).

### Hybrid Search
- **Semantic**: Vector similarity search.
- **Metadata**: SQL-based filtering on structured fields.

## Quality Control

```bash
uv run ruff check .  # Linting
uv run pytest        # Testing
uv run mypy .        # Type checking
```
