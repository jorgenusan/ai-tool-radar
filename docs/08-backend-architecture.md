# AI Tool Radar - Backend Architecture (FastAPI)

Estado: Active
Ultima actualizacion: 2026-02-22
Owner: Jorge
Reemplaza: ADR-002 (n8n)

---

## Glosario de terminologia

Dos conceptos comparten la palabra "tool" en el ecosistema de este proyecto.
Para evitar ambiguedad, se adoptan estos terminos de forma estricta:

| Termino | Definicion | Donde aparece |
|---|---|---|
| **Resource** | Un recurso de IA catalogado: herramienta, modelo, API, paper, repo... Entidad principal del dominio. | Tabla `resources`, modelos Python `Resource*`, endpoints `/v1/resources` |
| **Agent tool** | Funcion que el LLM puede invocar durante su razonamiento. Terminologia de pydantic-ai. | `@agent.tool` en `agents/` |

**Regla**: en este codebase "tool" sin contexto = agent tool. El dominio siempre dice "resource".

---

## 1. Decision

Se abandona n8n. La logica de clasificacion, validacion de schema, guardrails y versionado
de prompts no es mantenible en nodos visuales ni testeable. Se adopta FastAPI + Python.

Next.js se mantiene como frontend. Se comunica con el backend via HTTP.

Hybrid Search (vector + metadata + text signals) es parte del MVP y no es opcional.
La ingestion queda "completa" solo cuando el resource y su embedding estan persistidos.

---

## 2. Monorepo: reorganizacion

```
ai-tool-radar/
  frontend/          ← Next.js (src/, public/, package.json, tsconfig, next.config.ts…)
  api/               ← FastAPI (generado con uv)
  docs/
  supabase/
  docker-compose.yml
  .gitignore
  README.md
```

Variables de entorno separadas: `frontend/.env.local` y `api/.env`.

---

## 3. Stack

| Paquete | Uso |
|---|---|
| `fastapi` | Framework HTTP |
| `uvicorn[standard]` | ASGI server |
| `pydantic-settings` | Settings tipados desde .env |
| `pydantic-ai` | Agentes: agent tools, structured output, multi-provider nativo |
| `httpx` | HTTP async: Jina AI + OG fallback |
| `supabase` | Cliente async oficial |

Dev:

| Paquete | Uso |
|---|---|
| `pytest` + `pytest-asyncio` | Tests async |
| `ruff` | Linter + formatter |
| `mypy` | Type checking |
| `pre-commit` | Hooks en git commit |

### Setup inicial

```bash
cd api/
uv init .
uv add fastapi "uvicorn[standard]" pydantic-settings pydantic-ai httpx supabase
uv add --dev pytest pytest-asyncio ruff mypy pre-commit
```

Sin versiones en `pyproject.toml`. `uv.lock` se commitea.

### Por que pydantic-ai

- Multi-provider nativo: `"anthropic:..."`, `"openai:..."`, `"google-gla:..."`. Cambio via `.env`.
- `result_type`: el output del agente es un modelo Pydantic validado; reintenta si el LLM falla el schema.
- Async nativo. V1 estable. Del mismo equipo que FastAPI/Pydantic.
- LangChain descartado: abstraccion costosa, API historicamente inestable.
- LangGraph descartado para MVP: no hay grafo de estados; revisitar si el agente necesita bifurcaciones complejas.
- LiteLLM descartado: pydantic-ai ya abstrae Anthropic, OpenAI y Gemini sin intermediarios.

---

## 4. Estructura de directorios

```
api/
  app/
    main.py
    core/
      config.py              # Settings (pydantic-settings), unica fuente de verdad
      constants.py           # Enums: ResourceType, MainCategory, Subcategory, ReviewStatus
      deps.py                # Depends(): get_db
      exceptions.py          # Excepciones de dominio + HTTP exception handlers
    models/
      resource.py            # Resource — modelo de dominio interno
      ingestion.py           # Ingestion
      resource_source.py     # ResourceSource
    schemas/
      resource.py            # ResourceCreate, ResourceRead, ResourceUpdate, ResourceListResponse
      ingestion.py           # IngestionCreate, IngestionRead, IngestionStatusUpdate
      requests.py            # IngestRequest, ChatRequest
      responses.py           # IngestResponse, ChatResponse
    crud/
      resource.py            # CRUDResource: get, get_multi, upsert, update, get_normalized_names
      ingestion.py           # CRUDIngestion: create, get_by_id, update_status
      resource_source.py     # CRUDResourceSource: create
    routers/
      resources.py           # GET /v1/resources, GET /v1/resources/{id}, PATCH /v1/resources/{id}
      ingestion.py           # POST /v1/ingest
      chat.py                # POST /v1/chat
    services/
      ingestion_service.py   # Orquesta el pipeline completo
      embedding_service.py   # Construye embedded_text, genera y persiste embeddings
      search_service.py      # Ranking hibrido: vector + metadata + text signals
      chat_service.py        # Query → busqueda → shortlist
    agents/
      classification.py      # pydantic-ai Agent de clasificacion (result_type=ClassificationResult)
      chat.py                # pydantic-ai Agent de intent parsing del chat
    db/
      client.py              # AsyncClient de Supabase (singleton via lifespan)
      rpc.py                 # Wrappers de RPC SQL (ej. busqueda vectorial)
    scraper/
      jina.py                # fetch_markdown() via Jina AI
      og_fallback.py         # fetch_og() extrae OG metadata como fallback
    prompts/
      classification_system.txt   # System prompt: taxonomia v1 completa + guardrails
      chat_system.txt
  tests/
    conftest.py
    unit/
      test_normalizer.py
      test_constants.py
      test_crud_resource.py
    integration/
      test_ingestion_endpoint.py
      test_resources_endpoint.py
  pyproject.toml
  uv.lock
  Dockerfile
  .env
  .env.example
  .pre-commit-config.yaml
```

---

## 5. Capas y flujo de dependencias

```
Router             valida Request (Pydantic), llama Service, devuelve Response schema
  └─ Service       logica de negocio, orquesta pasos, desconoce HTTP y Supabase
       ├─ CRUD           operaciones Supabase, sin logica de negocio
       ├─ Agent          pydantic-ai: razona, devuelve ClassificationResult validado
       └─ Scraper        I/O externo puro (Jina, OG)
```

**Regla dura**: nadie importa hacia arriba. `crud` no importa `services`. `routers` no importa `crud` directamente.

---

## 6. Config y cambio de proveedor LLM

### api/.env

```env
# Formato pydantic-ai: "proveedor:modelo"
# Anthropic : anthropic:claude-sonnet-4-6 | anthropic:claude-haiku-4-5-20251001
# OpenAI    : openai:gpt-4o | openai:gpt-4o-mini
# Gemini    : google-gla:gemini-2.0-flash
LLM_MODEL=anthropic:claude-sonnet-4-6
LLM_FALLBACK_MODEL=anthropic:claude-haiku-4-5-20251001
LLM_EMBEDDING_MODEL=openai:text-embedding-3-small

ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=
GEMINI_API_KEY=

JINA_API_KEY=jina_...
SUPABASE_URL=https://xxxx.supabase.co
SUPABASE_SECRET_KEY=sb_secret_...

CONFIDENCE_THRESHOLD=0.70
PROMPT_VERSION=v1
MAX_CONTENT_CHARS=20000
```

### core/config.py

```python
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_model: str = "anthropic:claude-sonnet-4-6"
    llm_fallback_model: str = "anthropic:claude-haiku-4-5-20251001"
    llm_embedding_model: str = "openai:text-embedding-3-small"

    anthropic_api_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""

    jina_api_key: str
    supabase_url: str
    supabase_secret_key: str

    confidence_threshold: float = Field(default=0.70, ge=0.0, le=1.0)
    prompt_version: str = "v1"
    max_content_chars: int = 20000


settings = Settings()
```

---

## 7. main.py

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.client import init_db_client, close_db_client
from app.routers import resources, ingestion, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db_client()
    yield
    await close_db_client()


def create_app() -> FastAPI:
    app = FastAPI(title="AI Tool Radar API", lifespan=lifespan)
    app.include_router(resources.router, prefix="/v1")
    app.include_router(ingestion.router, prefix="/v1")
    app.include_router(chat.router, prefix="/v1")
    return app


app = create_app()
```

---

## 8. CRUD (patron de clase)

```python
# crud/resource.py
from uuid import UUID
from supabase import AsyncClient
from app.models.resource import Resource
from app.schemas.resource import ResourceCreate, ResourceUpdate


class CRUDResource:
    TABLE = "resources"

    async def get(self, db: AsyncClient, id: UUID) -> Resource | None:
        res = await db.table(self.TABLE).select("*").eq("id", str(id)).maybe_single().execute()
        return Resource(**res.data) if res.data else None

    async def get_multi(
        self,
        db: AsyncClient,
        *,
        category: str | None = None,
        q: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Resource], int]:
        query = db.table(self.TABLE).select("*", count="exact")
        if category:
            query = query.contains("main_categories", [category])
        if q:
            query = query.text_search("fts", q)
        query = query.range(offset, offset + limit - 1)
        res = await query.execute()
        return [Resource(**r) for r in res.data], res.count

    async def get_by_normalized_name(self, db: AsyncClient, normalized_name: str) -> Resource | None:
        res = (
            await db.table(self.TABLE)
            .select("*")
            .eq("normalized_name", normalized_name)
            .maybe_single()
            .execute()
        )
        return Resource(**res.data) if res.data else None

    async def upsert(self, db: AsyncClient, data: ResourceCreate) -> Resource:
        res = await (
            db.table(self.TABLE)
            .upsert(data.model_dump(), on_conflict="canonical_url")
            .execute()
        )
        return Resource(**res.data[0])

    async def update(self, db: AsyncClient, id: UUID, data: ResourceUpdate) -> Resource:
        res = await (
            db.table(self.TABLE)
            .update(data.model_dump(exclude_unset=True))
            .eq("id", str(id))
            .execute()
        )
        return Resource(**res.data[0])

    async def get_normalized_names(self, db: AsyncClient) -> list[str]:
        res = await db.table(self.TABLE).select("normalized_name").execute()
        return [r["normalized_name"] for r in res.data]


resource = CRUDResource()
```

---

## 9. Agente de clasificacion (pydantic-ai)

El agente **solo clasifica**: razona sobre el contenido y devuelve un `ClassificationResult`
validado. No escribe en base de datos. La persistencia es responsabilidad del service.

```python
# agents/classification.py
from dataclasses import dataclass
from pathlib import Path
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from app.core.constants import ResourceType, MainCategory, Subcategory, TechnicalLevel, BusinessModel
from app.core.config import settings

SYSTEM_PROMPT = (Path(__file__).parent.parent / "prompts" / "classification_system.txt").read_text()


class ClassificationResult(BaseModel):
    name: str
    normalized_name: str
    resource_type: ResourceType
    main_categories: list[MainCategory] = Field(min_length=1, max_length=2)
    subcategories: list[Subcategory] = Field(default=[], max_length=3)
    short_description: str
    long_description: str | None = None
    use_cases: list[str] = []
    technical_level: TechnicalLevel | None = None
    business_model: BusinessModel | None = None
    stack_detected: list[str] = []
    tags: list[str] = Field(default=[], max_length=10)
    logo_url: str | None = None
    github_url: str | None = None
    confidence_score: float = Field(ge=0.0, le=1.0)
    is_duplicate: bool = False
    duplicate_of_name: str | None = None  # normalized_name del resource existente si es dup


@dataclass
class ClassificationDeps:
    existing_names: list[str]


classification_agent = Agent(
    model=settings.llm_model,
    result_type=ClassificationResult,   # pydantic-ai reintenta si el LLM no valida el schema
    deps_type=ClassificationDeps,
    system_prompt=SYSTEM_PROMPT,
)

classification_fallback_agent = Agent(
    model=settings.llm_fallback_model,
    result_type=ClassificationResult,
    deps_type=ClassificationDeps,
    system_prompt=SYSTEM_PROMPT,
)


# Agent tool de solo lectura: el agente puede consultar si un nombre ya existe
# para razonar sobre duplicados sin tener que recibir toda la lista en el prompt.
@classification_fallback_agent.tool
@classification_agent.tool
async def check_name_exists(ctx: RunContext[ClassificationDeps], normalized_name: str) -> bool:
    """Devuelve True si ya existe un resource con ese normalized_name."""
    return normalized_name in ctx.deps.existing_names
```

---

## 10. Service de ingestion

El service orquesta todos los pasos y es el unico responsable de la persistencia.

```python
# services/ingestion_service.py
from supabase import AsyncClient
from app.core.config import settings
from app.schemas.requests import IngestRequest
from app.schemas.responses import IngestResponse
from app.schemas.ingestion import IngestionCreate, IngestionStatusUpdate
from app.schemas.resource import ResourceCreate
from app.schemas.resource_source import ResourceSourceCreate
from app.agents.classification import (
    classification_agent,
    classification_fallback_agent,
    ClassificationDeps,
)
from app.scraper.jina import fetch_markdown
from app.scraper.og_fallback import fetch_og
from app.services import embedding_service
from app.utils.normalizer import canonicalize
from app import crud


async def run(db: AsyncClient, req: IngestRequest) -> IngestResponse:
    canonical_url, domain = canonicalize(req.url)

    ingestion = await crud.ingestion.create(
        db,
        IngestionCreate(input_url=req.url, status="partial"),
    )

    try:
        content = await fetch_markdown(canonical_url, settings.jina_api_key)
    except Exception:
        content = await fetch_og(canonical_url)

    content = (content or "")[: settings.max_content_chars]

    existing_names = await crud.resource.get_normalized_names(db)

    agent_input = f"URL: {canonical_url}\n\nContenido:\n{content}"
    deps = ClassificationDeps(existing_names=existing_names)
    try:
        result = await classification_agent.run(agent_input, deps=deps)
    except Exception:
        result = await classification_fallback_agent.run(agent_input, deps=deps)
    classification = result.data

    if classification.is_duplicate and classification.duplicate_of_name:
        existing = await crud.resource.get_by_normalized_name(db, classification.duplicate_of_name)
        if existing:
            await crud.resource_source.create(
                db,
                ResourceSourceCreate(
                    resource_id=existing.id,
                    source_url=canonical_url,
                    source_type="manual",
                ),
            )
            await crud.ingestion.update_status(
                db,
                ingestion.id,
                IngestionStatusUpdate(
                    status="success",
                    resource_id=existing.id,
                    confidence_score=classification.confidence_score,
                ),
            )
            return IngestResponse(
                ingestion_id=str(ingestion.id),
                resource_id=str(existing.id),
                status="success",
                confidence_score=classification.confidence_score,
            )

    resource = await crud.resource.upsert(
        db,
        ResourceCreate(
            **classification.model_dump(
                exclude={"is_duplicate", "duplicate_of_name"}
            ),
            canonical_url=canonical_url,
            domain=domain,
            needs_review=classification.confidence_score < settings.confidence_threshold,
            review_status="pending_review"
            if classification.confidence_score < settings.confidence_threshold
            else "auto_published",
            llm_model=settings.llm_model,
            prompt_version=settings.prompt_version,
        ),
    )

    await crud.resource_source.create(
        db,
        ResourceSourceCreate(
            resource_id=resource.id,
            source_url=canonical_url,
            source_type="manual",
            is_primary=True,
        ),
    )

    # Hybrid search es obligatorio: el resource no queda completamente indexado sin embedding.
    embedding_ok = await embedding_service.upsert_resource_embedding(db, resource)

    await crud.ingestion.update_status(
        db,
        ingestion.id,
        IngestionStatusUpdate(
            status="success" if embedding_ok else "partial_failed",
            resource_id=resource.id,
            confidence_score=classification.confidence_score,
        ),
    )

    return IngestResponse(
        ingestion_id=str(ingestion.id),
        resource_id=str(resource.id),
        status="success" if embedding_ok else "partial_failed",
        confidence_score=classification.confidence_score,
    )
```

---

## 11. Busqueda hibrida (obligatoria)

El backend implementa busqueda hibrida como contrato del sistema:

1. `embedding_service` construye `embedded_text` con `name`, `main_categories`, `short_description` y `use_cases`.
2. Se genera embedding y se persiste en `tool_embeddings` (o tabla equivalente definida en `supabase/`).
3. `search_service` consulta Supabase con similitud vectorial + filtros metadata.
4. Se mezclan senales de texto (`fts`) para desempates/boosts y fallback operativo.
5. `chat_service` usa el shortlist y devuelve justificacion basada en match semantico + filtros.

Fallback operativo:
- Si falla temporalmente el proveedor de embeddings al consultar, se permite texto-only con evento `hybrid_search_fallback_text_only`.
- Esto no cambia la decision arquitectonica: Hybrid Search sigue siendo el camino por defecto y requerido.

---

## 12. Router

```python
# routers/ingestion.py
from fastapi import APIRouter, Depends
from supabase import AsyncClient
from app.core.deps import get_db
from app.schemas.requests import IngestRequest
from app.schemas.responses import IngestResponse
from app.services import ingestion_service

router = APIRouter(tags=["ingestion"])


@router.post("/ingest", response_model=IngestResponse, status_code=200)
async def ingest(req: IngestRequest, db: AsyncClient = Depends(get_db)) -> IngestResponse:
    return await ingestion_service.run(db, req)
```

---

## 13. Endpoints MVP

| Metodo | Ruta | Descripcion |
|---|---|---|
| `POST` | `/v1/ingest` | Ingesta sincronica URL → resource_id + status (`success`/`partial_failed`) |
| `GET` | `/v1/resources` | Listado con filtros + full-text + paginacion |
| `GET` | `/v1/resources/{id}` | Detalle de un resource |
| `PATCH` | `/v1/resources/{id}` | Edicion manual de clasificacion |
| `POST` | `/v1/chat` | Query lenguaje natural → shortlist via busqueda hibrida |

---

## 14. Async en todo el stack

Toda la I/O es externa (Jina AI, LLM, Supabase). Todo async.
Un proceso uvicorn maneja multiples ingestas concurrentes sin bloquearse.

---

## 15. Testing

```python
# tests/conftest.py
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
```

- **Unit**: normalizer, enums de taxonomia, logica de dedupe.
- **Integration**: endpoints con mock del agente y mock de Supabase via `monkeypatch`.
- **Integration (search)**: mock de embeddings provider + RPC vectorial de Supabase.
- LLM y Jina AI no se llaman en CI.

---

## 16. Pre-commit

`.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: ""  # rellenar con: uv run pre-commit autoupdate
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: ""  # rellenar con: uv run pre-commit autoupdate
    hooks:
      - id: mypy
```

```bash
uv run pre-commit install
uv run pre-commit autoupdate
```

---

## 17. Variables del frontend

`frontend/.env.local`:

```env
NEXT_PUBLIC_SUPABASE_URL=...
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=sb_publishable_...   # scoped key, solo lectura
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Frontend llama a Supabase directamente para lecturas (catalogo, filtros).
Llama a la API para operaciones con logica: ingestion, chat y busqueda hibrida.
