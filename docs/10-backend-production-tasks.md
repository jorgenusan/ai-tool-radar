# AI Tool Radar - Backend Production Tasks

Estado: Active
Ultima actualizacion: 2026-02-22
Owner: Jorge

---

## Objetivo

Checklist de implementación para llevar el backend a un estado funcional y production-ready, ejecutando tasks pequeñas, verificables y commiteables una a una.

Regla de trabajo:
- Hacer **una task cada vez**
- Verificar
- Marcar como completada
- Commit con mensaje corto y claro

---

## Estado actual (ya completado)

- [x] Estructura base FastAPI creada (`backend/` + `backend/api/router.py` + `backend/api/routers/*`)
- [x] Dependencias base instaladas con `uv`
- [x] Config + DB client base
- [x] Modelos internos + CRUD + wrapper RPC
- [x] `embedding_service`, `search_service`, `chat_service` baseline
- [x] `POST /v1/chat` baseline
- [x] Refactor de estructura (`api/ -> backend`, eliminación de `app/`)

---

## Fase A - Base técnica y calidad

### T10. Tooling config real (ruff, mypy, pytest, pre-commit)

- [x] Estado: completada
- Objetivo:
  - Configurar `ruff`, `mypy`, `pytest` en `backend/pyproject.toml`
  - Añadir `.pre-commit-config.yaml`
- Criterios de aceptación:
  - `ruff check backend`
  - `pytest` (aunque no haya tests aún, sin fallo de config)
  - `mypy backend` (configurado, aunque se relaxen reglas al inicio)
- Commit sugerido:
  - `Add backend lint and test tooling config`

### T11. Errores de dominio + handlers FastAPI

- [x] Estado: completada
- Objetivo:
  - Crear excepciones de dominio reutilizables
  - Mapear errores a respuestas HTTP consistentes
- Criterios de aceptación:
  - Los services no lanzan `HTTPException` directamente
  - Respuestas de error con estructura consistente
- Commit sugerido:
  - `Add API error handling`

### T12. Logging base con Loguru (simple)

- [x] Estado: completada
- Decision:
  - Usar **Loguru** de forma simple, sin configuración compleja ni wrappers innecesarios.
- Implementación:
  - Instalar con `uv add loguru`
  - Importar y usar `loguru` directamente donde haga falta (sin módulo/capa de logging dedicada)
- Criterios de aceptación:
  - `loguru` instalado y disponible
  - Sin wrappers ni configuración extraña
- Commit sugerido:
  - `Add simple logging with loguru`

## Fase B - Providers reales (HTTP/AI)

### T13. Provider real de embeddings (reemplazar stub)

- [x] Estado: completada
- Objetivo:
  - Mantener interfaz `EmbeddingsProvider`
  - Implementar provider real configurable
- Criterios de aceptación:
  - `search_service` y `embedding_service` no cambian de firma
  - Errores tipados / controlados
- Commit sugerido:
  - `Implement real embeddings provider`

### T14. Provider Jina (scraping)

- [x] Estado: completada
- Objetivo:
  - Añadir `httpx` con `uv add httpx` (si no se usa ya explícitamente)
  - Implementar provider `backend/providers/jina.py`
- Criterios de aceptación:
  - Timeouts explícitos
  - Error tipado si falla
- Commit sugerido:
  - `Add Jina scraping provider`

### T15. Fallback OG metadata

- [x] Estado: completada
- Objetivo:
  - Implementar `backend/providers/og_fallback.py`
- Criterios de aceptación:
  - Devuelve metadata mínima usable para clasificación
- Commit sugerido:
  - `Add OG fallback provider`

### T16. Provider de clasificación (pydantic-ai o stub estructurado)

- [x] Estado: completada
- Objetivo:
  - Implementar `backend/providers/classifier_agent.py`
  - Output estructurado validado
- Criterios de aceptación:
  - `classification_service` puede consumirlo sin parsing manual ad-hoc
- Commit sugerido:
  - `Add classifier provider contract`

---

## Fase C - Ingestión end-to-end

### T17. `classification_service.py`

- [x] Estado: completada
- Objetivo:
  - Orquestar clasificación y fallback de modelo/provider
- Criterios de aceptación:
  - Resultado estructurado con metadata de ejecución
- Commit sugerido:
  - `Add classification service`

### T18. `ingestion_service.py` (pipeline completo)

- [x] Estado: completada
- Objetivo:
  - URL normalize
  - crear `ingestion` (`partial`)
  - scraping + fallback
  - clasificación
  - persist `resource` + `resource_source`
  - embedding obligatorio
  - cierre `ingestion`
- Criterios de aceptación:
  - Flujo E2E con mocks de providers
  - Estados correctos: `success`, `partial_failed`, `failed`
- Commit sugerido:
  - `Implement ingestion pipeline service`

### T19. Endpoint `POST /v1/ingest`

- [x] Estado: completada
- Objetivo:
  - Router delgado para ingestión
- Criterios de aceptación:
  - Respuesta con `ingestion_id`, `resource_id`, `status`
  - Status HTTP `200` (sincrono)
- Commit sugerido:
  - `Add ingest endpoint`

### T20. Dedupe e idempotencia v1

- [x] Estado: completada
- Objetivo:
  - Reglas por `canonical_url` / `normalized_name`
  - No duplicar `resource_sources`
- Criterios de aceptación:
  - Reintentos de misma URL no duplican filas
- Commit sugerido:
  - `Add ingestion dedupe rules`

---

## Fase D - Catálogo (`resources`)

### T21. `GET /v1/resources` (listado + filtros + paginación)

- [x] Estado: completada
- Criterios de aceptación:
  - Filtros funcionales
  - Paginación estable
- Commit sugerido:
  - `Add resources listing endpoint`

### T22. `GET /v1/resources/{id}` (detalle)

- [x] Estado: completada
- Criterios de aceptación:
  - `404` correcto si no existe
- Commit sugerido:
  - `Add resource detail endpoint`

### T23. `PATCH /v1/resources/{id}` (edición manual)

- [x] Estado: completada
- Criterios de aceptación:
  - Persiste cambios
  - Trigger de DB marca `needs_reembed` cuando corresponda
- Commit sugerido:
  - `Add resource update endpoint`

---

## Fase E - Chat / Search (finalizar contrato)

### T24. Endurecer `search_service`

- [x] Estado: completada
- Objetivo:
  - Fallback controlado
  - Trazabilidad de fallback
  - Validación de resultados RPC
- Criterios de aceptación:
  - Chat no rompe si falla provider de embeddings o RPC
- Commit sugerido:
  - `Harden hybrid search service`

### T25. Mejorar `chat_service`

- [x] Estado: completada
- Objetivo:
  - Respuesta con justificación breve basada en match semántico + filtros
- Criterios de aceptación:
  - Respuesta útil y consistente
- Commit sugerido:
  - `Improve chat response generation`

### T26. Cerrar contrato final de `POST /v1/chat`

- [x] Estado: completada
- Criterios de aceptación:
  - Payload request/response estable
  - Errores controlados
- Commit sugerido:
  - `Finalize chat endpoint contract`

---

## Fase F - Tests (production-ready mínimo)

### T27. `backend/tests/conftest.py` + fixtures compartidos

- [x] Estado: completada
- Nota:
  - Revisar siempre `conftest.py` antes de crear tests nuevos (regla del proyecto)
- Criterios de aceptación:
  - Fixtures reutilizables para app, db y providers mockeados
- Commit sugerido:
  - `Add pytest fixtures and conftest`

### T28. Integration tests `/health` y `/chat`

- [x] Estado: completada
- Criterios de aceptación:
  - Status codes y payloads validados
- Commit sugerido:
  - `Add health and chat integration tests`

### T29. Integration tests `/ingest`

- [x] Estado: completada
- Criterios de aceptación:
  - Casos `success`, `partial_failed`, `failed`
- Commit sugerido:
  - `Add ingest integration tests`

### T30. Unit tests de services y utils

- [x] Estado: completada
- Criterios de aceptación:
  - Cobertura de lógica crítica (`text_builder`, `text_hash`, `search_service`, `embedding_service`)
- Commit sugerido:
  - `Add service and utility unit tests`

---

## Fase G - Hardening final (operación)

### T31. Timeouts y retries configurables en providers

- [x] Estado: completada
- Criterios de aceptación:
  - Sin defaults implícitos peligrosos
- Commit sugerido:
  - `Configure provider timeouts and retries`

### T32. Observabilidad mínima de negocio

- [x] Estado: completada
- Objetivo:
  - Eventos/logs útiles: `ingestion_started`, `embedding_failed`, `hybrid_search_fallback_text_only`, etc.
- Criterios de aceptación:
  - Una ingestión fallida se puede diagnosticar desde logs
- Commit sugerido:
  - `Add ingestion and search observability events`

### T33. Seguridad básica API

- [x] Estado: completada
- Objetivo:
  - CORS (si aplica)
  - defaults seguros
  - no exponer errores sensibles
- Criterios de aceptación:
  - Configuración razonable para entorno de desarrollo y producción
- Commit sugerido:
  - `Add API security defaults`

### T34. Runbook backend

- [x] Estado: completada
- Objetivo:
  - Documentar arranque local, env vars, comandos `uv`, tests, lint
- Criterios de aceptación:
  - Otro dev puede levantar backend sin ayuda
- Commit sugerido:
  - `Add backend runbook`

### T35. CI básica (lint + tests)

- [x] Estado: completada
- Criterios de aceptación:
  - Pipeline ejecuta lint y tests
- Commit sugerido:
  - `Add backend CI checks`

---

## Fase H - AI Required (no stubs, no fake fallbacks)

### T36. Enforce AI-required configuration and remove embedding stub fallback

- [x] Estado: completada
- Objetivo:
  - Embeddings must require a real provider/API key
  - No local stub fallback in runtime
  - Fail fast when required AI configuration is missing
- Criterios de aceptación:
  - Missing `OPENAI_API_KEY` causes a controlled startup/runtime configuration error
  - `EmbeddingsProvider` no longer returns deterministic stub vectors
- Commit sugerido:
  - `Enforce AI-required embeddings configuration`

### T37. Real LLM classifier provider (structured output)

- [x] Estado: completada
- Objetivo:
  - Replace heuristic classifier stub with real LLM classification
  - Keep typed structured output (`ClassificationResult`)
- Criterios de aceptación:
  - Classifier provider calls LLM API and validates parsed output
  - Ingestion uses LLM classification path by default
- Commit sugerido:
  - `Implement LLM classifier provider`

### T38. Real LLM chat provider (grounded answer generation)

- [x] Estado: completada
- Objetivo:
  - Replace template chat answer with LLM-generated grounded answer
  - Force grounding on hybrid search results
- Criterios de aceptación:
  - `/chat` uses LLM provider when search returns results
  - Output references retrieved resources in a grounded way
- Commit sugerido:
  - `Implement LLM chat provider`

### T39. AI-required tests and docs update

- [x] Estado: completada
- Objetivo:
  - Update tests, runbook, and config docs for mandatory API keys
- Criterios de aceptación:
  - Tests use provider mocks (not runtime stubs)
  - `backend/README.md` documents fail-fast AI configuration
- Commit sugerido:
  - `Update tests and docs for AI-required backend`

---

## Milestone M1 (API funcional como se quiere)

M1 se considera completado cuando:

- [x] `GET /v1/health` OK
- [x] `POST /v1/chat` usa hybrid search real
- [x] `POST /v1/ingest` end-to-end (`success` / `partial_failed` / `failed`)
- [x] `GET /v1/resources` / `GET /v1/resources/{id}` / `PATCH /v1/resources/{id}`
- [x] Tests de integración principales
- [x] Logging simple con Loguru
- [x] Providers reales mínimos (embeddings + Jina)

---

## Orden recomendado de ejecución (próximas 5 tasks)

1. T10 - Tooling config real
2. T11 - Errores de dominio + handlers
3. T12 - Logging simple con Loguru
4. T13 - Provider real de embeddings
5. T14 - Provider Jina (scraping)
