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
2. **Extract**: Structured metadata extraction via Instructor/Pydantic (type-aware schema).
3. **Dedup**:
   - Canonical URL dedup (all resources)
   - Identifier dedup for papers (`doi`, `arxiv_id`) when available
4. **Store**:
   - Base resource in `resources`
   - Type-specific metadata in `resource_papers` / `resource_articles` (when applicable)
5. **Embed**: Vector generation for semantic indexing (`resource_embeddings`) using type-aware `embedded_text`.

### Hybrid Search
- **Semantic**: Vector similarity search.
- **Metadata**: SQL-based filtering on structured fields.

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

- `POST /v1/ingest`: synchronous ingestion pipeline (current contract)
- `GET /v1/resources/{id}`: returns base resource plus optional `type_specific` payload for `paper` / `article`

## Quality Control

```bash
uv run ruff check .  # Linting
uv run pytest        # Testing
uv run mypy .        # Type checking
```
