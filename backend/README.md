# Backend: AI Tool Radar API

FastAPI backend for ingestion, search, and chat orchestration.

Backend currently supports a unified catalog of AI resources with typed metadata:
- `tool`
- `model`
- `api`
- `paper`
- `article`
- `framework`
- `dataset`
- `newsletter`
- `repo`

## Tech Stack

- **Framework**: FastAPI (Python 3.13)
- **Dependency Manager**: uv
- **Database**: Supabase (Postgres + pgvector)
- **AI Orchestration**: LiteLLM
- **Structured Extraction**: Instructor (Pydantic)
- **Scraping**: Jina Reader

## Setup

> **Prefer Docker?** Use `docker compose up` from the project root — see [`docker-compose.yml`](../docker-compose.yml).

### 1. Dependencies
```bash
uv sync --dev
```

### 2. Database

Run the migration on your Supabase project via the SQL Editor or CLI:

```bash
# CLI
supabase db push

# or paste the file manually in Supabase → SQL Editor
supabase/migrations/20260220000000_initial_schema.sql
```

### 3. Configuration
```bash
cp sample.env .env
```

| Variable | Purpose |
|---|---|
| `SUPABASE_URL` / `SUPABASE_SECRET_KEY` | Database access |
| `*_API_KEY` | API key for your LiteLLM-supported provider |
| `JINA_API_KEY` | Scraping service key |
| `CHAT_MODEL` | LLM for chat answer generation |
| `QUERY_PLANNER_MODEL` | LLM for query planning |
| `CLASSIFIER_MODEL` | LLM for resource classification |

### 4. Development
```bash
uv run uvicorn main:app --reload
```

## Workflows

### Ingestion Pipeline
1. **Scrape**: Clean Markdown extraction via Jina.
2. **Extract**: Structured metadata extraction via Instructor/Pydantic (type-aware schema).
3. **Dedup**:
   - Canonical URL dedup (all resources)
   - Identifier dedup for papers (`doi`, `arxiv_id`) when available
4. **Store**:
   - Base resource in `resources`
   - Type-specific metadata in `resource_papers` / `resource_articles` (when applicable)
5. **Embed**: Vector generation for semantic indexing (`resource_embeddings`) using type-aware `embedded_text`.

### Agentic Chat (`POST /v1/chat`)

Query planning runs before retrieval to interpret the user's intent:

1. **Query Planner**: LLM (via Instructor) classifies the query into one of two intents:
   - `listing` — enumerate resources by type ("all papers", "show me models") → direct DB query, no embedding.
   - `search` — semantic query ("best tool for RAG", "tool for image generation") → hybrid search.
2. **Retrieval**: Executes the appropriate strategy with filters merged from UI and planner.
3. **Answer generation**: LLM produces a grounded response from the retrieved shortlist.

Resilience: if the query planner fails, the endpoint falls back to direct hybrid search with the original request parameters (`fallback_used: true` in the response).

### Hybrid Search

- **Semantic**: Vector similarity search via pgvector.
- **Lexical**: Full-text search with `ts_rank`.
- **Scoring**: `hybrid_score = 0.7 × vector_score + 0.3 × text_score`.
- **Threshold fallback**: if no results meet the similarity threshold, retries with `threshold=0.0` and sets `fallback_used: true`.
- **Filters**: `main_categories`, `subcategories`, `business_model`, `technical_level`, `review_status`, `resource_type`.

## Data Model (Summary)

- `resources`: Canonical resource catalog (common metadata)
- `resource_papers`: Paper-specific metadata (1:1 with `resources`)
- `resource_articles`: Article-specific metadata (1:1 with `resources`)
- `resource_embeddings`: Semantic indexing layer (pgvector)
- `resource_sources`: Source URL linkage and provenance
- `ingestions`: Pipeline execution audit trail

Detailed design references:
- `docs/13-resource-expansion-contract-v1.md`
- `docs/12-resource-expansion-roadmap.md`

## API Notes

- `POST /v1/chat`: agentic chat — query planning + hybrid search + LLM answer. Response includes `fallback_used: bool`.
- `POST /v1/ingest`: synchronous ingestion pipeline (current contract).
- `GET /v1/resources/{id}`: returns base resource plus optional `type_specific` payload for `paper` / `article`.

## Docker

```bash
docker build -t ai-tool-radar-backend .
docker run --env-file .env -p 8000:8000 ai-tool-radar-backend
```

Or use the compose at the project root to run both services together:
```bash
# from project root
docker compose up --build
```

## Quality Control

```bash
uv run ruff check .  # Linting
uv run pytest        # Testing
uv run mypy .        # Type checking
```
