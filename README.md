<div align="center">

<img src="docs/logo.svg" alt="AI Tool Radar" width="64" height="64">

# AI Tool Radar

**Operating memory for the AI ecosystem.**

A self-hosted catalog that automatically extracts, classifies, and indexes AI tools, models, papers, and APIs — powered by AI.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) [![Next.js](https://img.shields.io/badge/Next.js-16-black?logo=next.js)](https://nextjs.org/) [![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com/) [![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://python.org) [![Supabase](https://img.shields.io/badge/Supabase-pgvector-3ECF8E?logo=supabase)](https://supabase.com/) [![Bun](https://img.shields.io/badge/Bun-latest-fbf0df?logo=bun)](https://bun.sh/)

</div>

## The Problem

The AI ecosystem ships faster than any Notion page can keep up with. New tools, papers, and APIs drop daily — and most discovery happens through Twitter threads you forget in 20 minutes.

**AI Tool Radar** is your personal intelligence layer. Paste a URL. The system fetches, classifies, and indexes it automatically. Come back tomorrow and actually find what you saved.

## Screenshots

![Dashboard — grid view with terminal aesthetic](docs/front-dashboard.png)

![Inspector — structured metadata panel](docs/front-resource-detail.png)

## How It Works

```text
Paste URL → [FETCHING] → [CLASSIFYING] → [INDEXING] → Searchable in seconds
```

1. **Paste any URL** into the command center
2. **Jina Reader** scrapes clean markdown from the page
3. **LLM + Instructor** extracts structured metadata (type, categories, summary, tags)
4. **pgvector** stores embeddings for semantic search
5. **Done** — find it later by keyword, category, type, or natural language

## Features

### Automated Ingestion

Drop any URL and get a structured catalog entry with real-time SSE progress (`[FETCHING]` → `[CLASSIFYING]` → `[INDEXING]`). Duplicate detection via canonical URL + paper identifiers (DOI, arXiv ID).

### Omnisearch

Command-line style filtering right in the UI:

- `type:paper` — filter by resource type
- `cat:agents` — filter by technical category
- Natural language: *"What tools can I use for RAG with Python?"*
Active filters are highlighted in the search bar so you always know what's applied.

### Multi-Type Resources

Native support for `tool`, `model`, `api`, `paper`, and `article` — each with type-specific metadata (e.g., citations for papers, license for models).

### Hybrid Search

Semantic similarity via pgvector + SQL metadata filtering. Find things even when you don't remember the exact name.

### AI Chat

Ask natural language questions about your catalog. Answers are grounded in your indexed resources with technical justifications.

### Terminal Aesthetic

Dark, high-signal UI. No decoration for decoration's sake — just information density and keyboard shortcuts.

## Resource Taxonomy

Resources are classified into a closed category system for consistent filtering:

`agents` · `automation` · `text-generation` · `code-generation` · `image-generation` · `video-generation` · `audio` · `embeddings` · `vector-search` · `fine-tuning` · `evaluation` · `observability` · `infrastructure` · `frameworks` · `research`

## Architecture

```mermaid
graph TD
    User((User))
    FE[Next.js 16 - Bun]
    BE[FastAPI - uv]
    DB[(Supabase - pgvector)]
    Jina[Jina Reader]
    LLM[LiteLLM / Instructor]

    User -->|Search / Browse / Chat| FE
    User -->|URL| FE
    FE -->|Ingest Request| BE
    BE -->|Scrape| Jina
    Jina -->|Markdown| BE
    BE -->|Classify & Embed| LLM
    LLM -->|Typed Metadata & Embeddings| BE
    BE -->|Store| DB
    FE -->|Chat / Search| BE
    BE -->|Query Plan & Answer| LLM
    BE -->|Vector + Direct Query| DB
```

## Tech Stack

| Layer | Technology | Role |
|---|---|---|
| Frontend | Next.js 16, React 19, Bun | Terminal-aesthetic UI, SSE streaming |
| Backend | FastAPI, Python 3.13, uv | Async ingestion pipeline, hybrid RAG |
| Database | Supabase (PostgreSQL + pgvector) | Vector store + relational metadata |
| AI/ML | LiteLLM + Instructor | Unified LLM interface + structured extraction |
| Scraping | Jina AI Reader | Clean markdown from any URL |

## Quick Start

### Prerequisites

- [Supabase](https://supabase.com/) project (free tier works)
- API key for any [LiteLLM-supported provider](https://docs.litellm.ai/docs/providers) (OpenAI, Anthropic, Gemini, etc.)
- [Jina AI](https://jina.ai/reader/) API key (free tier available)
- [Docker](https://docs.docker.com/get-docker/)

### Run with Docker

```bash
git clone https://github.com/jorgenusan/ai-tool-radar.git
cd ai-tool-radar
cp backend/sample.env backend/.env      # fill in your keys
cp frontend/sample.env frontend/.env
docker compose up --build
```

Open [http://localhost:3000](http://localhost:3000).

> For manual setup without Docker, see [backend/README.md](backend/README.md) and [frontend/README.md](frontend/README.md).

## Contributing

Setup, dev standards, commit conventions, and release workflow in [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
