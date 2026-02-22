# AI Tool Radar - Data Model v1 (MVP + Vector Ready)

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

- Soporte MVP sin dependencia de RAG.
- Mantenga calidad de datos y control de duplicados.
- Permita activar vector search y RAG sin rediseño completo.

---

## 2. Principios de diseño

- `resources` es la entidad canonica (el recurso de IA catalogado).
- `resource_sources` guarda el historial de URLs/fuentes donde se descubrio.
- `ingestions` guarda cada ejecucion del pipeline de procesamiento.
- Vector es opcional en MVP, pero compatible desde v1.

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
| `taxonomy_version` | text NOT NULL default `v1` | |
| `llm_model` | text | modelo que hizo la clasificacion |
| `prompt_version` | text | |
| `embedding` | vector(1536) | opcional MVP, activar en v1.5 |
| `embedded_text_hash` | text | para detectar cuando re-embeber |
| `created_at` | timestamptz NOT NULL | |
| `updated_at` | timestamptz NOT NULL | trigger automatico |

Constraints clave:
- `unique(normalized_name)`, `unique(canonical_url)`
- `cardinality(main_categories) between 1 and 2`
- `cardinality(subcategories) <= 3`
- `cardinality(tags) <= 10`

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

### 3.3 `ingestions`

Cada ejecucion del pipeline de extraccion y clasificacion.

| Campo | Tipo | Notas |
|---|---|---|
| `id` | uuid PK | |
| `input_url` | text NOT NULL | URL original enviada por el usuario |
| `resource_id` | uuid FK → resources.id | null si falla |
| `status` | text NOT NULL | `success` \| `failed` \| `partial` |
| `error_code` | text | |
| `error_message` | text | |
| `raw_extraction` | jsonb | markdown crudo del scraper |
| `normalized_output` | jsonb | ClassificationResult del agente |
| `confidence_score` | numeric(5,4) | |
| `llm_model` | text | |
| `prompt_version` | text | |
| `latency_ms` | integer | |
| `token_input` | integer | |
| `token_output` | integer | |
| `cost_usd` | numeric(10,6) | |
| `created_at` | timestamptz NOT NULL | |

---

## 4. Estrategia de dedupe (v1)

1. Normalizar URL → `canonical_url` → exact match.
2. Normalizar nombre → `normalized_name` → exact match.
3. Colision incierta → `needs_review = true`, el agente marca `is_duplicate` en su resultado.

Reglas de normalizacion de URL:
- Lowercase
- Eliminar tracking params: `utm_*`, `ref`, `fbclid`, etc.
- Eliminar slash final salvo homepage
- Normalizar `www.`

---

## 5. Vector layer (v1.5, opcional)

Activar cuando el catalogo supere ~150 resources o cuando full-text + filtros se quede corto.

`embedded_text_hash` evita re-embeber si el contenido no cambio.

Texto a embeber: `name + main_categories + subcategories + short_description + long_description + use_cases + tags`

Re-embeber cuando cambie cualquiera de esos campos.

---

## 6. Estrategia de busqueda por fases

### Fase MVP

- Filtros por metadata: `main_categories`, `subcategories`, `tags`, `business_model`, `technical_level`
- Full-text sobre `name`, `short_description`, `long_description` (indice GIN `to_tsvector`)

### Fase MVP+ (hibrida)

1. Filtrar por metadata dura.
2. Ranking por similitud vectorial (`match_resources`).
3. Re-ranking por recencia / confidence_score / review_status.

---

## 7. Criterios de aceptacion

- Permite ingestar resources sin embeddings.
- Permite activar embeddings sin migracion destructiva.
- Trazabilidad completa por ingestion (coste, tokens, latencia, modelo).
- Base minima para dedupe y control de calidad.
