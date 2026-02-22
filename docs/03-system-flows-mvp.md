# AI Tool Radar - System Flows MVP (v1)

Estado: Draft  
Ultima actualizacion: 2026-02-20  
Owner: Jose / Core Team

## 1. Objetivo

Definir los flujos operativos del MVP de forma implementable, con estados claros, guardrails y manejo de errores.

## 2. Flujo A - Ingestion manual de URL

### 2.1 Trigger

- Usuario pega una URL en UI (o webhook directo).
- Se crea registro inicial en `ingestions` con `status = partial`.

### 2.2 Pasos (implementacion n8n)

1. Validar formato URL (Function node).
2. Normalizar URL a `canonical_url` (Function node).
3. Crear registro en `ingestions` con `status = partial` (Supabase node).
4. Scrape de contenido con **Jina AI node** (operacion `Read`) → devuelve markdown limpio.
5. Consultar Supabase: lista de `normalized_names` existentes (para contexto de dedup).
6. Invocar **AI Agent** con todo el contexto (ver Flujo C).
7. El agente llama a sus tools para persistir resultados.
8. Actualizar `ingestions` a `success` o `failed`.

### 2.3 Output esperado

- Tool creada o actualizada.
- Source vinculada a la tool.
- Trazabilidad completa en `ingestions`.

## 3. Flujo B - Normalizacion y dedupe

### 3.1 Reglas v1

- URL canonical exacta = misma tool (chequeo previo al agente, en n8n).
- Si URL distinta: el agente recibe la lista de `normalized_names` existentes y razona si es duplicado.
- Si el agente detecta duplicado evidente: vincula nueva source a tool existente, no crea tool nueva.
- Si hay ambiguedad: crea tool y marca `needs_review = true`.

### 3.2 Resultado

- `merge_auto` cuando el agente tiene evidencia fuerte.
- `review_required` cuando la colision no es concluyente.

## 4. Flujo C - AI Agent (clasificacion + dedup + persistencia)

### 4.1 Contexto de entrada al agente

- URL canonica.
- Contenido markdown limpio (output de Jina AI node).
- Taxonomia cerrada v1 completa (en system prompt).
- Lista de `normalized_names` existentes en DB (para razonamiento de dedup).

### 4.2 Tools disponibles del agente

- `save_tool(data)` — upsert en `tools`.
- `save_source(data)` — insert en `tool_sources`.
- `close_ingestion(id, status, confidence_score)` — cierra el registro en `ingestions`.

### 4.3 Campos que el agente debe extraer y guardar

- `name`
- `resource_type`
- `main_categories` (1-2 valores del set cerrado)
- `subcategories` (max 3)
- `short_description`
- `long_description`
- `use_cases`
- `technical_level`
- `business_model`
- `stack_detected`
- `tags` (max 10, kebab-case)
- `confidence_score`

### 4.4 Guardrails en system prompt

- Solo valores permitidos en `resource_type`, `main_categories`, `subcategories`.
- Segunda `main_category` solo si la herramienta cubre genuinamente dos funcionalidades core.
- Maximo 3 subcategorias, maximo 10 tags.
- Si detecta nombre igual a uno de los existentes: no crear tool nueva, vincular source.
- Si `confidence_score < 0.70`: llamar `save_tool` con `needs_review = true`.

## 5. Flujo D - Publicacion automatica con guardrails

Politica acordada: auto-publicacion en MVP.

Reglas:

- Si validacion de schema falla -> no publicar, `ingestions.status = failed`.
- Si schema pasa y confianza alta -> `review_status = auto_published`.
- Si schema pasa y confianza baja -> publicar pero con `needs_review = true`.

Umbral inicial sugerido:

- `confidence_score >= 0.70` -> auto limpio.
- `< 0.70` -> auto con bandera de revision.

## 6. Flujo E - Edicion/revision manual

Objetivo: corregir clasificaciones sin frenar ingestion.

Pasos:

1. Usuario abre item marcado con `needs_review`.
2. Edita campos clave (categoria, descripcion, tags, etc.).
3. Guarda cambios.
4. Sistema actualiza:
   - `needs_review = false` (si aplica),
   - `review_status = approved`,
   - `updated_at`.

## 7. Flujo F - Busqueda MVP (sin vector)

### 7.1 Query estructurada

- Filtros por `main_categories`, `subcategories`, `business_model`, `technical_level`.
- Orden por recencia o relevancia textual.

### 7.2 Query libre

- Full-text sobre `name`, `short_description`, `long_description`.
- Boost por coincidencias en tags y use cases.

### 7.3 Resultado

- Lista de tools con:
  - nombre,
  - categoria,
  - descripcion corta,
  - tags,
  - URL canonica.

## 8. Flujo G - Chat (MVP baseline)

Objetivo: responder preguntas tipo "que herramienta tenemos para X".

Pasos:

1. Parse basico de intencion y posibles filtros.
2. Consulta al catalogo (metadata + full-text).
3. Seleccion top N herramientas.
4. Respuesta con shortlist y justificacion breve.

No incluir en MVP:

- RAG complejo con fuentes web crudas.
- Planificacion multi-agente.

## 9. Manejo de errores y fallbacks

### 9.1 URL inaccesible

- Registrar fallo en `ingestions`.
- Mensaje accionable al usuario.

### 9.2 Contenido insuficiente

- Fallback a OG metadata.
- Marcar `needs_review = true`.

### 9.3 Salida invalida del LLM

- Reintento 1 vez con prompt de correccion.
- Si vuelve a fallar, `status = failed`.

### 9.4 Duplicado detectado tarde

- Vincular nueva source a tool existente.
- Crear evento de merge para auditoria.

## 10. Estados de ciclo de vida (tool)

Estados recomendados en MVP:

- `auto_published`
- `pending_review`
- `approved`
- `rejected`

Transiciones:

- ingestion exitosa -> `auto_published` o `pending_review`
- revision humana positiva -> `approved`
- revision humana negativa -> `rejected`

## 11. Eventos minimos para observabilidad

Registrar eventos:

- `ingestion_started`
- `ingestion_succeeded`
- `ingestion_failed`
- `tool_created`
- `tool_updated`
- `review_flagged`
- `review_resolved`
- `search_executed`

## 12. Mapeo a implementacion FastAPI (alto nivel)

Ver docs/08-backend-architecture.md para el detalle completo.

Terminologia: en el codigo, los recursos catalogados se llaman **Resource** (no "tool").
"Tool" sin contexto = agent tool (funcion del LLM en pydantic-ai).

Endpoint 1: `POST /v1/ingest`

1. Router valida IngestRequest.
2. ingestion_service: normaliza URL, crea registro ingestions (status=partial).
3. scraper.jina: fetch markdown → fallback og si falla.
4. crud.resource.get_normalized_names(): lista para contexto de dedupe.
5. classification_agent (pydantic-ai):
   - result_type=ClassificationResult (Pydantic, validado automaticamente).
   - Agent tool check_name_exists: consulta de lectura para razonar sobre duplicados.
6. ingestion_service: persiste Resource, ResourceSource, cierra Ingestion.
7. Devuelve IngestResponse.

Endpoint 2: `GET /v1/resources`

- Filtros por main_categories, subcategories, business_model, technical_level.
- Full-text search sobre name, short_description, long_description.
- Paginacion.

Endpoint 3: `POST /v1/chat`

- chat_service: parse de intencion, traduccion a filtros Supabase + full-text.
- Devuelve shortlist de resources con justificacion.

## 13. SLOs operativos iniciales (internos)

- Exito de ingestion >= 85%.
- Tiempo medio por ingestion < 25s.
- Error de schema LLM < 10%.
- Items con `needs_review` < 30% del total.
