# AI Tool Radar - MVP Task Breakdown (v1)

Estado: Draft  
Ultima actualizacion: 2026-02-20  
Owner: Jose / Core Team

## 1. Objetivo

Traducir el scope MVP a tareas ejecutables, priorizadas y verificables.

## 2. Convenciones

- Prioridad:
  - `P0` critico para MVP.
  - `P1` importante para cerrar calidad MVP.
  - `P2` mejora opcional.
- Estimacion:
  - `S` (0.5-1 dia), `M` (1-2 dias), `L` (2-4 dias).
- Estados:
  - `todo`, `in_progress`, `done`, `blocked`.

## 3. Backlog por workstream

## 3.1 Foundation / Infra

### T-001 Configurar entorno base Supabase

- Prioridad: `P0`
- Estimacion: `S`
- Dependencias: ninguna
- Entregable:
  - Proyecto Supabase operativo.
  - Variables de entorno definidas.
- Criterio de aceptacion:
  - Conexion desde entorno local validada.

### T-002 Definir y aplicar esquema SQL v1

- Prioridad: `P0`
- Estimacion: `M`
- Dependencias: T-001
- Entregable:
  - Tablas `resources`, `resource_sources`, `ingestions` (y `tool_embeddings` para busqueda hibrida).
  - Indices y constraints basicos.
- Criterio de aceptacion:
  - Migracion ejecuta sin errores en entorno limpio.

### T-003 Inicializar proyecto FastAPI con uv

- Prioridad: `P0`
- Estimacion: `S`
- Dependencias: ninguna
- Entregable:
  - Monorepo reorganizado: frontend/ + api/
  - api/ con uv init, dependencias instaladas, estructura de directorios creada.
  - GET /healthz responde 200.
- Criterio de aceptacion:
  - `uv run uvicorn app.main:app` arranca sin errores.

## 3.2 Ingestion Pipeline

### T-010 Endpoint POST /v1/ingest (estructura base)

- Prioridad: `P0`
- Estimacion: `M`
- Dependencias: T-002, T-003
- Entregable:
  - Router, service e ingestion CRUD basico.
  - Al recibir URL: normaliza, crea registro en `ingestions` con status=partial.
- Criterio de aceptacion:
  - Al enviar URL valida se crea registro en `ingestions`.

### T-011 Implementar normalizacion de URL canonica

- Prioridad: `P0`
- Estimacion: `S`
- Dependencias: T-010
- Entregable:
  - Funcion reusable de canonicalizacion.
- Criterio de aceptacion:
  - Casos con `utm_*`, `www`, slash final quedan normalizados.

### T-012 Integrar extractor de contenido + fallback OG

- Prioridad: `P0`
- Estimacion: `M`
- Dependencias: T-010
- Entregable:
  - Extraccion principal y fallback metadata.
- Criterio de aceptacion:
  - >= 85% de URLs de prueba producen texto util.

### T-013 Integrar agente de clasificacion (pydantic-ai)

- Prioridad: `P0`
- Estimacion: `M`
- Dependencias: T-012
- Entregable:
  - classification_agent con agent tools de solo lectura (ej. `check_name_exists`).
  - System prompt v1 con taxonomia y guardrails.
  - Mock del agente para tests.
- Criterio de aceptacion:
  - Resource correctamente clasificado en >= 90% de corridas de prueba con URLs reales.

### T-014 Validacion taxonomia y guardrails

- Prioridad: `P0`
- Estimacion: `S`
- Dependencias: T-013
- Entregable:
  - Validadores de `main_category`, `subcategories`, limites tags.
- Criterio de aceptacion:
  - Items invalidos no se publican como validos silenciosamente.

### T-015 Upsert en `resources` + `resource_sources` + cierre ingestion

- Prioridad: `P0`
- Estimacion: `M`
- Dependencias: T-014
- Entregable:
  - Persistencia completa de resource/source + estado final `success/partial_failed/failed`.
- Criterio de aceptacion:
  - Flujo end-to-end funcional para URL valida y URL fallida.

### T-016 Dedupe v1 (URL + nombre normalizado)

- Prioridad: `P1`
- Estimacion: `M`
- Dependencias: T-015
- Entregable:
  - Reglas de merge auto y flag de revision.
- Criterio de aceptacion:
  - No se generan duplicados evidentes en set de prueba.

## 3.3 Frontend Catalogo

### T-020 Pantalla de alta manual por URL

- Prioridad: `P0`
- Estimacion: `S`
- Dependencias: T-010
- Entregable:
  - Formulario simple para enviar URL.
- Criterio de aceptacion:
  - Usuario envia URL y recibe feedback de estado.

### T-021 Lista de resources + filtros principales

- Prioridad: `P0`
- Estimacion: `M`
- Dependencias: T-015
- Entregable:
  - Tabla/lista con filtros por categoria/subcategoria.
- Criterio de aceptacion:
  - Filtros afectan resultados correctamente.

### T-022 Busqueda full-text en catalogo

- Prioridad: `P0`
- Estimacion: `S`
- Dependencias: T-021
- Entregable:
  - Barra de busqueda por texto libre.
- Criterio de aceptacion:
  - Query relevante devuelve resources esperados.

### T-023 Vista detalle de resource

- Prioridad: `P1`
- Estimacion: `S`
- Dependencias: T-021
- Entregable:
  - Pagina detalle con metadata completa.
- Criterio de aceptacion:
  - Se visualizan campos clave y source principal.

## 3.4 Quality / Review Ops

### T-030 Campo `needs_review` y cola de revision

- Prioridad: `P1`
- Estimacion: `S`
- Dependencias: T-015
- Entregable:
  - Query/vista de items marcados para revision.
- Criterio de aceptacion:
  - Items con baja confianza aparecen en cola.

### T-031 Edicion manual de resource en UI

- Prioridad: `P1`
- Estimacion: `M`
- Dependencias: T-023, T-030
- Entregable:
  - Form de edicion para campos criticos.
- Criterio de aceptacion:
  - Cambio persiste y actualiza `updated_at/review_status`.

### T-032 Logging basico de calidad y coste

- Prioridad: `P1`
- Estimacion: `S`
- Dependencias: T-015
- Entregable:
  - Registro de latencia, tokens, coste por ingestion.
- Criterio de aceptacion:
  - Se pueden consultar metricas por rango temporal.

## 3.5 Chat Baseline

### T-040 Endpoint de consulta en lenguaje natural (baseline)

- Prioridad: `P1`
- Estimacion: `M`
- Dependencias: T-022
- Entregable:
  - Endpoint que traduce query a busqueda estructurada simple.
- Criterio de aceptacion:
  - Devuelve shortlist con resources relevantes.

### T-041 UI minima de chat

- Prioridad: `P1`
- Estimacion: `S`
- Dependencias: T-040
- Entregable:
  - Caja de texto + respuesta con top resultados.
- Criterio de aceptacion:
  - Flujo completo desde pregunta hasta respuesta visible.

## 3.6 Hardening y release MVP

### T-050 Test de aceptacion con 30 URLs reales

- Prioridad: `P0`
- Estimacion: `M`
- Dependencias: T-015, T-021
- Entregable:
  - Reporte de exito/fallo por URL.
- Criterio de aceptacion:
  - >= 85% success en ingestion.

### T-051 Ajuste de prompt v1 y threshold de confianza

- Prioridad: `P1`
- Estimacion: `S`
- Dependencias: T-050
- Entregable:
  - Prompt v1.1 + umbral documentado.
- Criterio de aceptacion:
  - Mejora medible de calidad vs corrida inicial.

### T-052 Runbook operativo MVP

- Prioridad: `P1`
- Estimacion: `S`
- Dependencias: T-050
- Entregable:
  - Documento corto de operacion y troubleshooting.
- Criterio de aceptacion:
  - Cualquier miembro del equipo puede ejecutar demo script.

## 4. Secuencia sugerida por sprint

Sprint 1:

- T-001, T-002, T-003, T-010, T-011, T-012

Sprint 2:

- T-013, T-014, T-015, T-020, T-021, T-022

Sprint 3:

- T-016, T-023, T-030, T-031, T-032

Sprint 4:

- T-040, T-041, T-050, T-051, T-052

## 5. Gate de paso a post-MVP

Se habilita fase post-MVP solo si:

- Se cumple Definition of Done de `04-mvp-scope.md`.
- El equipo usa activamente el sistema al menos 2 semanas.
- Existen metricas de calidad/latencia suficientes para ajustar pesos y provider del hybrid search.

## 6. Candidatas post-MVP (no ejecutar aun)

- P-001 Optimizacion de `tool_embeddings` + tuning de busqueda hibrida.
- P-002 Ingestion RSS automatica.
- P-003 Integracion Slack.
- P-004 Deteccion de cambios de resources.
