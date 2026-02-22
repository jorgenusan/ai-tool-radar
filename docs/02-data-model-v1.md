# AI Tool Radar - Data Model v1 (MVP + Hybrid Search Required)

Estado: Draft
Ultima actualizacion: 2026-02-22
Owner: Jorge

---

## Terminologia importante

| Termino | Significado en este proyecto |
|---|---|
| **Resource** | Un recurso de IA catalogado: herramienta, modelo, API, framework, paper, etc. Entidad principal del dominio. |
| **resource_type** | Tipo del recurso: `tool`, `model`, `api`, `framework`, `dataset`, `paper`, `newsletter`, `repo`. |
| **Agent tool** | Funcion que el LLM puede invocar durante su razonamiento (terminologia de pydantic-ai). No tiene relacion con la tabla `resources`. |

El termino "tool" en este proyecto **solo** se usa para referirse a agent tools (funciones del LLM).
Para los recursos catalogados siempre se usa **Resource**.

---

## 1. Objetivo

Definir un modelo de datos que:

- Soporte MVP con busqueda hibrida obligatoria (vector + metadata + text signals).
- Mantenga calidad de datos y control de duplicados.
- Mantenga trazabilidad operativa (ingestion, embeddings, errores, retries).

---

## 2. Principios de diseño

- `resources` es la entidad canonica (el recurso de IA catalogado).
- `resource_sources` guarda el historial de URLs/fuentes donde se descubrio.
- `ingestions` guarda cada ejecucion del pipeline de procesamiento.
- `tool_embeddings` almacena embeddings y metadatos de indexacion semantica.
- Hybrid Search es obligatorio en MVP; texto-only es solo fallback operativo.

---

## 3. Entidades principales

### 3.1 `resources`

Un registro por recurso canonico.

| Campo | Tipo | Notas |
|---|---|---|
| `id` | uuid PK | |
| `name` | text NOT NULL | |
| `normalized_name` | text NOT NULL UNIQUE | lowercase, sin espacios |
| `canonical_url` | text NOT NULL UNIQUE | URL normalizada |
| `domain` | text NOT NULL | hostname sin www |
| `resource_type` | text NOT NULL | enum cerrado |
| `main_categories` | text[] NOT NULL | 1-2 valores, enum cerrado |
| `subcategories` | text[] NOT NULL default `{}` | max 3, enum cerrado |
| `short_description` | text NOT NULL | |
| `long_description` | text | |
| `use_cases` | text[] NOT NULL default `{}` | |
| `technical_level` | text | `no-code` \| `dev` \| `research` |
| `business_model` | text | `open-source` \| `freemium` \| `paid` \| `api-pricing` |
| `stack_detected` | text[] NOT NULL default `{}` | |
| `tags` | text[] NOT NULL default `{}` | max 10, kebab-case |
| `logo_url` | text | |
| `github_url` | text | |
| `status` | text NOT NULL default `active` | `active` \| `deprecated` \| `acquired` \| `shutdown` |
| `confidence_score` | numeric(5,4) | 0.0 - 1.0 |
| `needs_review` | boolean NOT NULL default false | |
| `review_status` | text NOT NULL default `auto_published` | enum cerrado |
| `needs_reembed` | boolean NOT NULL default false | pendiente de regenerar embedding |
| `taxonomy_version` | text NOT NULL default `v1` | |
| `llm_model` | text | modelo que hizo la clasificacion |
| `prompt_version` | text | |
| `created_at` | timestamptz NOT NULL | |
| `updated_at` | timestamptz NOT NULL | trigger automatico |

Constraints clave:
- `unique(normalized_name)`, `unique(canonical_url)`
- `cardinality(main_categories) between 1 and 2`
- `cardinality(subcategories) <= 3`
- `cardinality(tags) <= 10`
- `confidence_score between 0 and 1` (cuando no sea null)

Notas de diseño:
- El vector **no** vive en `resources`; se separa en `tool_embeddings` para permitir reindexado, versionado y cambios de dimension/modelo sin tocar la entidad canonica.
- `needs_reembed = true` indica drift entre metadata actual y embedding indexado.

### 3.2 `resource_sources`

Una resource puede aparecer en multiples URLs/fuentes.

| Campo | Tipo | Notas |
|---|---|---|
| `id` | uuid PK | |
| `resource_id` | uuid NOT NULL FK → resources.id | cascade on delete |
| `source_url` | text NOT NULL | |
| `source_type` | text NOT NULL | `manual` \| `rss` \| `x` \| `newsletter` \| `api` |
| `source_title` | text | |
| `discovered_at` | timestamptz NOT NULL | |
| `is_primary` | boolean NOT NULL default false | |

Constraint: `unique(resource_id, source_url)`

Constraint recomendado:
- Un solo source primario por resource (indice unico parcial): `unique(resource_id) where is_primary = true`

### 3.3 `ingestions`

Cada ejecucion del pipeline de extraccion y clasificacion.

| Campo | Tipo | Notas |
|---|---|---|
| `id` | uuid PK | |
| `input_url` | text NOT NULL | URL original enviada por el usuario |
| `resource_id` | uuid FK → resources.id | null si falla |
| `status` | text NOT NULL | `partial` \| `success` \| `partial_failed` \| `failed` |
| `error_code` | text | |
| `error_message` | text | |
| `raw_extraction` | jsonb | markdown/meta crudo del scraper (truncado si aplica) |
| `normalized_output` | jsonb | ClassificationResult del agente |
| `confidence_score` | numeric(5,4) | |
| `llm_model` | text | |
| `prompt_version` | text | |
| `embedding_model` | text | modelo de embedding usado (si aplica) |
| `embedding_status` | text | `pending` \| `success` \| `failed` \| `skipped` |
| `embedding_error_code` | text | |
| `embedding_error_message` | text | |
| `latency_ms` | integer | |
| `token_input` | integer | |
| `token_output` | integer | |
| `cost_usd` | numeric(10,6) | |
| `started_at` | timestamptz NOT NULL | inicio de pipeline |
| `finished_at` | timestamptz | null mientras corre |
| `created_at` | timestamptz NOT NULL | alias operacional / auditoria |

Semantica de estados:
- `partial`: ingestion creada y en progreso.
- `success`: resource persistido + embedding persistido.
- `partial_failed`: resource persistido pero embedding fallido (o paso no critico fallido con item recuperable).
- `failed`: no se pudo completar la ingestion del resource.

### 3.4 `tool_embeddings` (capa semantica obligatoria)

Tabla separada para indexacion vectorial e historial minimo de indexado.

| Campo | Tipo | Notas |
|---|---|---|
| `id` | uuid PK | |
| `resource_id` | uuid NOT NULL FK → resources.id | cascade on delete |
| `embedding_model` | text NOT NULL | ej. `openai:text-embedding-3-small` |
| `embedding_dim` | integer NOT NULL | ej. `1536` |
| `embedded_text` | text NOT NULL | texto canonico construido por backend |
| `embedded_text_hash` | text NOT NULL | detectar drift/reindexado |
| `embedding` | vector(1536) NOT NULL | pgvector |
| `source_version` | integer NOT NULL default 1 | version de indexado por resource |
| `indexed_at` | timestamptz NOT NULL | |
| `created_at` | timestamptz NOT NULL | |
| `updated_at` | timestamptz NOT NULL | |

Constraints clave:
- `unique(resource_id)` en MVP (una embedding activa por resource)
- `unique(resource_id, embedded_text_hash)` opcional si se decide conservar historial
- `embedding_dim > 0`

Nota de naming:
- Se mantiene `tool_embeddings` por continuidad con el manifesto. El dominio del catalogo sigue siendo `resource`.

---

## 4. Dedupe e idempotencia (v1)

1. Normalizar URL → `canonical_url` → exact match.
2. Normalizar nombre → `normalized_name` → exact match.
3. Colision incierta → `needs_review = true`, el agente marca `is_duplicate` en su resultado.
4. Ingestion debe ser idempotente por `canonical_url` + `resource_source`:
   - si el resource ya existe, se actualiza/vincula source sin duplicar.
   - si la source ya existe, no insertar duplicado (`unique(resource_id, source_url)`).

Reglas de normalizacion de URL:
- Lowercase
- Eliminar tracking params: `utm_*`, `ref`, `fbclid`, etc.
- Eliminar slash final salvo homepage
- Normalizar `www.`

Regla de re-embedding:
- Si cambia cualquier campo que participa en `embedded_text`, marcar `resources.needs_reembed = true` y regenerar `tool_embeddings`.

---

## 5. Capa de busqueda hibrida (MVP)

### 5.1 Senales y ranking

- Metadata filters: `main_categories`, `subcategories`, `tags`, `business_model`, `technical_level`
- Senal semantica: similitud vectorial sobre `tool_embeddings.embedding`
- Senal textual: full-text sobre `resources` (`name`, `short_description`, `long_description`)
- Re-ranking/boosts: `review_status`, `confidence_score`, recencia (opcional)

### 5.2 RPC sugerida en Supabase (`match_resources_hybrid`)

Entrada (minimo):
- `query_embedding vector(1536)`
- `match_count int`
- `filter_main_categories text[] default null`
- `filter_subcategories text[] default null`
- `filter_business_model text default null`
- `filter_technical_level text default null`
- `query_text text default null`

Salida (minimo):
- `resource_id uuid`
- `vector_score float`
- `text_score float`
- `hybrid_score float`

Notas:
- El score final exacto puede iterarse (`alpha`, `beta`) sin cambiar contrato de API.
- Si falla la capa vectorial temporalmente, backend puede hacer fallback a texto-only y emitir evento `hybrid_search_fallback_text_only`.

### 5.3 Indices minimos recomendados

- `resources(canonical_url)` UNIQUE
- `resources(normalized_name)` UNIQUE
- GIN en arrays usados en filtros:
  - `resources.main_categories`
  - `resources.subcategories`
  - `resources.tags`
- GIN full-text (`fts`) sobre `name`, `short_description`, `long_description`
- `resource_sources(resource_id, source_url)` UNIQUE
- `tool_embeddings(resource_id)` UNIQUE
- IVFFlat/HNSW (segun soporte/operacion) sobre `tool_embeddings.embedding`
- Indice parcial para cola de re-embedding:
  - `resources(needs_reembed) where needs_reembed = true`
- Indice parcial para review:
  - `resources(needs_review) where needs_review = true`

---

## 6. Criterios de aceptacion

- Permite marcar y procesar `partial_failed` cuando falla embedding sin perder el resource.
- Cada resource publicado para chat tiene fila correspondiente en `tool_embeddings` (salvo fallback operativo temporal).
- Trazabilidad completa por ingestion (coste, tokens, latencia, modelo).
- Base minima para dedupe, reindexado y control de calidad.
