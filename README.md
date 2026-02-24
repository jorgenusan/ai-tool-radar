# AI Tool Radar

Engineering tool for cataloging and exploring the AI ecosystem. 
Precision over decoration.

## Vision

Operating memory for AI tools. Automated extraction, classification, and indexing via LLM to provide a searchable, high-signal catalog.

## Key Functions

- **Automated Ingestion**: URL scraping via Jina Reader and structured metadata extraction via Instructor/Pydantic.
- **Hybrid Search**: Resource discovery via vector similarity (semantic) and metadata filtering (SQL).
- **AI Chat Interface**: Natural language queries for tool discovery with grounded technical justifications.
- **Technical Taxonomy**: Closed category system for consistent tool classification.

## Architecture

```mermaid
graph TD
    User((User))
    FE[Next.js 16 - Bun]
    BE[FastAPI - uv]
    DB[(Supabase - pgvector)]
    Jina[Jina Reader]
    LLM[LiteLLM / Instructor]

    User -->|Search / Browse| FE
    User -->|URL| FE
    FE -->|Ingest Request| BE
    BE -->|Scrape| Jina
    Jina -->|Markdown| BE
    BE -->|Extract & Embed| LLM
    LLM -->|Metadata & Embeddings| BE
    BE -->|Store| DB
    FE -->|Hybrid Search| BE
    BE -->|Vector Search| DB
```

## Tech Stack

| Layer | Technology | Key Features |
|---|---|---|
| Frontend | Next.js 16, React 19, Bun | Tailwind CSS v4, shadcn/ui, Terminal Aesthetic |
| Backend | FastAPI, Python 3.13, uv | Async ingestion, Hybrid RAG |
| Database | Supabase | PostgreSQL, pgvector, Real-time |
| AI/ML | LiteLLM, Instructor | Unified provider interface + Structured data extraction |
| Scraping | Jina AI | Clean Markdown extraction from any URL |

## Getting Started

Monorepo managed with Bun (frontend/tooling) and uv (backend).

1. **Global Setup**: See [CONTRIBUTING.md](CONTRIBUTING.md).
2. **Frontend**: See [frontend/README.md](frontend/README.md).
3. **Backend**: See [backend/README.md](backend/README.md).
