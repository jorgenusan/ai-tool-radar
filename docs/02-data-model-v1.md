# AI Tool Radar - Data Model v1 (MVP + Vector Ready)

Estado: Draft  
Ultima actualizacion: 2026-02-20  
Owner: Jose / Core Team

## 1. Objetivo

Definir un modelo de datos que:

- Soporte MVP sin dependencia de RAG.
- Mantenga calidad de datos y control de duplicados.
- Permita activar vector search y RAG sin rediseño completo.

## 2. Principios de diseño

- `tools` es la entidad canonica (la herramienta).
- `tool_sources` guarda el historial de URLs/fuentes vistas.
- `ingestions` guarda cada corrida de procesamiento LLM.
- Vector es opcional en MVP, pero compatible desde v1.

## 3. Entidades principales

### 3.1 `tools` (source of truth)

Un registro por herramienta canonica.

Campos propuestos:

- `id` (uuid, pk)
- `name` (text, not null)
- `normalized_name` (text, not null)
- `canonical_url` (text, not null)
- `domain` (text, not null)
- `resource_type` (text, not null, enum cerrado)
- `main_categories` (text[], not null, min 1 elemento, taxonomy v1)
- `subcategories` (text[], not null default `{}`)
- `short_description` (text, not null)
- `long_description` (text, null)
- `use_cases` (text[], not null default `{}`)
- `technical_level` (text, null)  // no-code | dev | research
- `business_model` (text, null)   // open-source | freemium | paid | api-pricing
- `stack_detected` (text[], not null default `{}`)
- `tags` (text[], not null default `{}`)
- `logo_url` (text, null)
- `github_url` (text, null)
- `status` (text, not null default 'active')  // active | deprecated | acquired | shutdown
- `confidence_score` (numeric(5,4), null)
- `needs_review` (boolean, not null default false)
- `review_status` (text, not null default 'auto_published') // auto_published | pending_review | approved | rejected
- `taxonomy_version` (text, not null default 'v1')
- `llm_model` (text, null)
- `prompt_version` (text, null)
- `created_at` (timestamptz, not null default now())
- `updated_at` (timestamptz, not null default now())

Constraints/indices clave:

- unique (`normalized_name`)
- unique (`canonical_url`)
- gin index (`main_categories`)
- gin index (`subcategories`)
- gin index (`tags`)
- index (`domain`)

### 3.2 `tool_sources` (historial de origen)

Una herramienta puede aparecer en multiples enlaces/fuentes.

Campos propuestos:

- `id` (uuid, pk)
- `tool_id` (uuid, fk -> tools.id, not null)
- `source_url` (text, not null)
- `source_type` (text, not null) // manual | rss | x | newsletter | api
- `source_title` (text, null)
- `discovered_at` (timestamptz, not null default now())
- `is_primary` (boolean, not null default false)

Constraints/indices clave:

- unique (`tool_id`, `source_url`)
- index (`source_type`)

### 3.3 `ingestions` (auditoria de pipeline)

Cada ejecucion de ingestion/extraccion/clasificacion.

Campos propuestos:

- `id` (uuid, pk)
- `input_url` (text, not null)
- `tool_id` (uuid, fk -> tools.id, null) // null si falla
- `status` (text, not null) // success | failed | partial
- `error_code` (text, null)
- `error_message` (text, null)
- `raw_extraction` (jsonb, null)
- `normalized_output` (jsonb, null)
- `confidence_score` (numeric(5,4), null)
- `llm_model` (text, null)
- `prompt_version` (text, null)
- `latency_ms` (integer, null)
- `token_input` (integer, null)
- `token_output` (integer, null)
- `cost_usd` (numeric(10,6), null)
- `created_at` (timestamptz, not null default now())

Constraints/indices clave:

- index (`status`)
- index (`created_at`)
- index (`tool_id`)

## 4. Dedupe strategy (v1)

Orden recomendado:

1. Normalizar URL (`canonical_url`) y comparar exact match.
2. Normalizar nombre (`normalized_name`) y comparar exact match.
3. Si hay colision incierta:
   - marcar `needs_review = true`
   - no crear tool nueva hasta revision.

Reglas de normalizacion sugeridas:

- Lowercase
- Quitar tracking params comunes (`utm_*`, `ref`, etc.)
- Quitar slash final salvo homepage
- Normalizar `www.`

## 5. Vector layer opcional (v1.5)

### 5.1 `tool_embeddings`

Campos propuestos:

- `id` (uuid, pk)
- `tool_id` (uuid, fk -> tools.id, not null unique)
- `embedding_model` (text, not null)
- `embedding_dim` (integer, not null)
- `embedding` (vector, not null) // pgvector
- `embedded_text` (text, not null)
- `embedded_text_hash` (text, not null)
- `created_at` (timestamptz, not null default now())
- `updated_at` (timestamptz, not null default now())

Indices:

- ivfflat/hnsw index sobre `embedding` (segun volumen y plan de Supabase).
- index (`embedding_model`)

### 5.2 Texto a embeber

Construir `embedded_text` con:

- `name`
- `main_categories` + `subcategories`
- `short_description`
- `long_description` (si existe)
- `use_cases`
- `tags`

No embeber HTML crudo en MVP.

### 5.3 Re-embedding policy

Recalcular embedding cuando cambie cualquiera de:

- `short_description`
- `long_description`
- `main_categories`
- `subcategories`
- `use_cases`
- `tags`

Usar `embedded_text_hash` para evitar trabajo innecesario.

## 6. Estrategia de busqueda por fases

### Fase MVP (sin vector obligatorio)

- Filtros por metadata (`main_categories`, `subcategories`, `tags`, `business_model`, `technical_level`)
- Full-text search sobre `name`, `short_description`, `long_description`

### Fase MVP+ (hibrida)

- Paso 1: filtrar por metadata dura.
- Paso 2: ranking por similitud vectorial.
- Paso 3: re-ranking simple por reglas (recencia/confidence/review_status).

## 7. RAG en chat (cuando activar)

Activar solo si:

- hay volumen suficiente de herramientas (orientativo: >150),
- aparecen queries ambiguas frecuentes,
- full-text + filtros empieza a quedarse corto.

Flujo RAG recomendado:

1. Parse de intencion + filtros.
2. Recuperacion hibrida (metadata + vector).
3. Contexto con top-k tools (no paginas web crudas).
4. Respuesta con citas a `tool_id/name/url`.

## 8. SQL base de referencia (borrador)

```sql
-- Nota: esquema orientativo, ajustar tipos/enums segun migraciones reales.

create table if not exists tools (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  normalized_name text not null unique,
  canonical_url text not null unique,
  domain text not null,
  resource_type text not null,
  main_categories text[] not null,
  subcategories text[] not null default '{}',
  short_description text not null,
  long_description text,
  use_cases text[] not null default '{}',
  technical_level text,
  business_model text,
  stack_detected text[] not null default '{}',
  tags text[] not null default '{}',
  logo_url text,
  github_url text,
  status text not null default 'active',
  confidence_score numeric(5,4),
  needs_review boolean not null default false,
  review_status text not null default 'auto_published',
  taxonomy_version text not null default 'v1',
  llm_model text,
  prompt_version text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists tool_sources (
  id uuid primary key default gen_random_uuid(),
  tool_id uuid not null references tools(id) on delete cascade,
  source_url text not null,
  source_type text not null,
  source_title text,
  discovered_at timestamptz not null default now(),
  is_primary boolean not null default false,
  unique(tool_id, source_url)
);

create table if not exists ingestions (
  id uuid primary key default gen_random_uuid(),
  input_url text not null,
  tool_id uuid references tools(id) on delete set null,
  status text not null,
  error_code text,
  error_message text,
  raw_extraction jsonb,
  normalized_output jsonb,
  confidence_score numeric(5,4),
  llm_model text,
  prompt_version text,
  latency_ms integer,
  token_input integer,
  token_output integer,
  cost_usd numeric(10,6),
  created_at timestamptz not null default now()
);
```

## 9. Criterios de aceptacion de este modelo

- Permite ingestar items sin embeddings.
- Permite activar embeddings sin migracion destructiva.
- Tiene trazabilidad de cada ingestion.
- Tiene base minima para dedupe y control de calidad.
