# AI Tool Radar - API Implementation Plan (FastAPI)

Estado: Draft
Ultima actualizacion: 2026-02-22
Owner: Jorge

---

## 1. Objetivo

Definir un plan de implementacion del backend en FastAPI con una estructura modular alineada con buenas practicas (patron `APIRouter` + `api/router.py`) y con la arquitectura ya decidida en `docs/08-backend-architecture.md`.

Referencia de estilo (oficial FastAPI):
- "Bigger Applications - Multiple Files" (APIRouter + composicion de routers)

---

## 2. Estructura canonica de la API (FastAPI)

```text
api/
  app/
    main.py
    api/
      routers/
        health.py
        resources.py
        ingest.py
        chat.py
      router.py
    dependencies.py
    core/
      config.py
      constants.py
      exceptions.py
      logging.py
    db/
      client.py
      rpc.py
    models/
      resource.py
      ingestion.py
      embedding.py
      chat.py
    crud/
      resource.py
      resource_source.py
      ingestion.py
      tool_embedding.py
    services/
      ingestion_service.py
      classification_service.py
      embedding_service.py
      search_service.py
      chat_service.py
    providers/
      jina.py
      embeddings.py
      classifier_agent.py
      chat_agent.py
    utils/
      normalizer.py
      text_builder.py
      text_hash.py
  tests/
    unit/
    integration/
```

---

## 3. Reglas de responsabilidad (obligatorias)

### 3.1 `app/main.py`

- Crea la app (`create_app()`).
- Registra lifespan (init/close clientes).
- Incluye router principal (`app.api.router`).
- No contiene logica de negocio.

### 3.2 `app/api/router.py`

- Compone todos los routers con `include_router(...)`.
- Define prefijos globales (`/v1`) y tags por modulo.
- No contiene logica de negocio ni acceso a DB.

### 3.3 `app/api/routers/*.py`

- Validan request/response y status code HTTP.
- Usan `Depends(...)` para DB/settings/deps.
- Llaman a `services`.
- No llaman Supabase directo.
- No contienen reglas de negocio.

### 3.4 `app/crud/*.py`

- Encapsulan acceso a datos (Supabase).
- Sin logica de negocio.
- Metodos tipados y pequenos (get/upsert/update/list/rpc wrapper si aplica).

### 3.5 `app/services/*.py`

- Orquestan flujos de negocio (ingestion, embeddings, busqueda, chat).
- Llaman a `crud`, `providers`, `db.rpc`.
- No deben lanzar `HTTPException` (usar excepciones de dominio).

### 3.6 `app/providers/*.py`

- Adaptadores externos (Jina, embeddings, pydantic-ai).
- Encapsulan SDKs/HTTP payloads.
- Definen timeouts y manejo de errores transitorios.

### 3.7 `app/models/*.py`

- Modelos Pydantic internos (dominio/servicio).
- No acoplarlos 1:1 al payload raw de Supabase si este cambia.

---

## 4. Dependencias y ciclo de vida (FastAPI)

### 4.1 `app/dependencies.py`

Dependencias compartidas:
- `get_settings()`
- `get_db()` (Supabase client)
- `get_request_id()` (si se implementa middleware)

### 4.2 `app/db/client.py`

- Inicializa cliente Supabase en `lifespan`.
- Exponer `init_db_client()`, `get_db_client()`, `close_db_client()`.
- Evitar crear cliente por request.

---

## 5. Contratos minimos de servicios (MVP)

### 5.1 `embedding_service.upsert_resource_embedding(...)`

Responsabilidad:
- Construir `embedded_text` desde `resource`.
- Calcular hash.
- Llamar provider de embeddings.
- Upsert en `tool_embeddings`.
- Marcar `needs_reembed = false` via DB trigger (ya definido en SQL).

Resultado esperado (modelo interno):
- `ok: bool`
- `embedding_model: str | None`
- `embedded_text_hash: str | None`
- `error_code: str | None`
- `error_message: str | None`

### 5.2 `search_service.search_hybrid(...)`

Responsabilidad:
- Generar embedding de query.
- Llamar RPC `match_resources_hybrid` (Supabase).
- Mapear resultados a modelo interno.
- Fallback a texto-only si falla proveedor/RPC (registrando evento).

Resultado esperado:
- `items: list[...]`
- `fallback_used: bool`
- `query_embedding_model: str | None`

### 5.3 `ingestion_service.run(...)`

Responsabilidad:
- URL normalize
- crear ingestion (`partial`)
- scraping + fallback OG
- clasificacion (LLM)
- persistir `resource` + `resource_source`
- embedding obligatorio
- cerrar ingestion (`success` / `partial_failed` / `failed`)

---

## 6. Endpoints MVP (implementacion)

### 6.1 `GET /v1/health`

- Health check basico.
- No bloquear por dependencias externas (opcional `deep=false/true` en futuro).

### 6.2 `POST /v1/ingest`

- Router delgado.
- Status code `200` (sincrono) mientras no haya cola/job.
- Devuelve `success` o `partial_failed` cuando el resource se persiste pero falla embedding.

### 6.3 `GET /v1/resources`

- Filtros metadata + full-text (catalogo).
- Paginacion.
- No meter chat logic aqui.

### 6.4 `POST /v1/chat`

- Parse de intencion (simple / agent).
- Usa `search_service.search_hybrid()`.
- Justificacion basada en match semantico + filtros.

---

## 7. Buenas practicas FastAPI (aplicables al repo)

1. `create_app()` + lifespan en `main.py`
2. `APIRouter` por modulo y composicion en `api/router.py`
3. `Depends(...)` para inyectar DB/settings
4. Excepciones de dominio + handlers centralizados
5. Timeouts explicitos en `httpx` y providers
6. Tipado Pydantic en entradas/salidas internas de services
7. Logging estructurado con `request_id`, `ingestion_id`, `resource_id`
8. Tests de routers con services mockeados
9. Tests de services con CRUD/providers mockeados
10. Nada de acceso a Supabase desde routers

---

## 8. Anti-patrones (prohibidos)

- Router -> `db.table(...)` directo
- Agent tool con escritura en DB
- `except Exception` silencioso en services sin clasificar error
- Mezclar payload raw de Supabase en respuesta HTTP sin mapeo
- Duplicar logica de scoring entre `chat_service` y `search_service`

---

## 9. Plan de implementacion (orden sugerido)

### Fase 1 - Skeleton API

1. `app/main.py`
2. `app/api/router.py`
3. `app/api/routers/health.py`
4. `app/core/config.py`
5. `app/db/client.py`
6. `app/dependencies.py`

### Fase 2 - Datos y CRUD

1. `models/resource.py`, `models/ingestion.py`, `models/embedding.py`
2. `crud/resource.py`
3. `crud/resource_source.py`
4. `crud/ingestion.py`
5. `crud/tool_embedding.py`
6. `db/rpc.py` (`match_resources_hybrid`)

### Fase 3 - Servicios core

1. `services/embedding_service.py`
2. `services/search_service.py`
3. `services/classification_service.py`
4. `services/ingestion_service.py`
5. `services/chat_service.py`

### Fase 4 - Routers de negocio

1. `api/routers/resources.py`
2. `api/routers/ingest.py`
3. `api/routers/chat.py`

### Fase 5 - Tests

1. Unit tests (`utils`, `services`)
2. Integration tests (`/health`, `/ingest`, `/chat`)
3. Mocks de providers (Jina, embeddings, pydantic-ai)

---

## 10. Checklist de Definition of Ready (antes de codificar)

- [x] Arquitectura backend documentada (`docs/08`)
- [x] Modelo de datos + RPC hibrida documentados (`docs/02`)
- [x] Migracion SQL creada (`supabase/migrations/20260222010000_hybrid_search_required.sql`)
- [x] Estructura FastAPI acordada (`api/router.py` + `api/routers/*`)
- [ ] Dependencias Python confirmadas en `api/pyproject.toml`
- [ ] Estrategia de provider embeddings confirmada (modelo + coste)

