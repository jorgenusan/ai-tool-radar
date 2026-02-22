-- ============================================================
-- AI Tool Radar - Hybrid Search Required (MVP)
-- ============================================================
-- Cambios principales:
-- - Separa embeddings de `resources` a `tool_embeddings`
-- - Endurece estados de `ingestions` para soportar `partial_failed`
-- - Agrega trazabilidad de embeddings en `ingestions`
-- - Agrega triggers: updated_at + needs_reembed
-- - Agrega RPC `match_resources_hybrid`
-- ============================================================

-- ------------------------------------------------------------
-- PREP: retirar funcion antigua que dependia de resources.embedding
-- ------------------------------------------------------------
drop function if exists match_resources(
  extensions.vector,
  integer,
  text,
  text,
  double precision
);


-- ------------------------------------------------------------
-- RESOURCES: alinear con arquitectura de embeddings separados
-- ------------------------------------------------------------
alter table resources
  add column if not exists needs_reembed boolean not null default false;

-- Quitar vector embebido en tabla canonica (ahora vive en tool_embeddings)
drop index if exists resources_embedding_idx;

alter table resources
  drop column if exists embedding,
  drop column if exists embedded_text_hash;

create index if not exists resources_needs_reembed_idx
  on resources(needs_reembed)
  where needs_reembed = true;


-- ------------------------------------------------------------
-- RESOURCE_SOURCES: un solo source primario por resource
-- ------------------------------------------------------------
create unique index if not exists resource_sources_one_primary_per_resource_idx
  on resource_sources(resource_id)
  where is_primary = true;


-- ------------------------------------------------------------
-- INGESTIONS: estados y trazabilidad de embeddings
-- ------------------------------------------------------------
alter table ingestions
  drop constraint if exists ingestions_status_check;

alter table ingestions
  add constraint ingestions_status_check
  check (status in ('partial', 'success', 'partial_failed', 'failed'));

alter table ingestions
  add column if not exists embedding_model text,
  add column if not exists embedding_status text,
  add column if not exists embedding_error_code text,
  add column if not exists embedding_error_message text,
  add column if not exists started_at timestamptz not null default now(),
  add column if not exists finished_at timestamptz;

alter table ingestions
  drop constraint if exists ingestions_embedding_status_check;

alter table ingestions
  add constraint ingestions_embedding_status_check
  check (
    embedding_status is null
    or embedding_status in ('pending', 'success', 'failed', 'skipped')
  );

-- Backfill conservador para filas existentes
update ingestions
set
  started_at = coalesce(started_at, created_at),
  finished_at = case
    when status in ('success', 'failed', 'partial_failed') then coalesce(finished_at, created_at)
    else finished_at
  end
where started_at is null
   or (finished_at is null and status in ('success', 'failed', 'partial_failed'));


-- ------------------------------------------------------------
-- TOOL_EMBEDDINGS: capa semantica obligatoria
-- ------------------------------------------------------------
create table if not exists tool_embeddings (
  id                 uuid primary key default gen_random_uuid(),
  resource_id        uuid not null references resources(id) on delete cascade,
  embedding_model    text not null,
  embedding_dim      integer not null check (embedding_dim > 0),
  embedded_text      text not null,
  embedded_text_hash text not null,
  embedding          extensions.vector(1536) not null,
  source_version     integer not null default 1 check (source_version > 0),
  indexed_at         timestamptz not null default now(),
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now(),
  unique(resource_id)
);

create index if not exists tool_embeddings_resource_id_idx
  on tool_embeddings(resource_id);

create index if not exists tool_embeddings_embedded_text_hash_idx
  on tool_embeddings(embedded_text_hash);

-- HNSW puede no estar disponible en versiones antiguas de pgvector; si falla, cambiar a ivfflat.
create index if not exists tool_embeddings_embedding_idx
  on tool_embeddings using hnsw (embedding extensions.vector_cosine_ops)
  with (m = 16, ef_construction = 64);


-- ------------------------------------------------------------
-- TRIGGERS / FUNCTIONS
-- ------------------------------------------------------------

create or replace function resources_mark_needs_reembed()
returns trigger as $$
begin
  if
    new.name is distinct from old.name
    or new.main_categories is distinct from old.main_categories
    or new.subcategories is distinct from old.subcategories
    or new.short_description is distinct from old.short_description
    or new.long_description is distinct from old.long_description
    or new.use_cases is distinct from old.use_cases
    or new.tags is distinct from old.tags
  then
    new.needs_reembed = true;
  end if;

  return new;
end;
$$ language plpgsql;

create or replace function clear_resource_needs_reembed_from_embedding()
returns trigger as $$
begin
  update resources
  set needs_reembed = false
  where id = new.resource_id;

  return new;
end;
$$ language plpgsql;

drop trigger if exists resources_mark_needs_reembed on resources;
create trigger resources_mark_needs_reembed
  before update on resources
  for each row
  execute function resources_mark_needs_reembed();

drop trigger if exists tool_embeddings_updated_at on tool_embeddings;
create trigger tool_embeddings_updated_at
  before update on tool_embeddings
  for each row
  execute function update_updated_at();

drop trigger if exists tool_embeddings_clear_needs_reembed on tool_embeddings;
create trigger tool_embeddings_clear_needs_reembed
  after insert or update on tool_embeddings
  for each row
  execute function clear_resource_needs_reembed_from_embedding();


-- ------------------------------------------------------------
-- HYBRID SEARCH RPC
-- ------------------------------------------------------------
-- Notas:
-- - `vector_score` en [0,1] aproximado usando cosine similarity transformada
-- - `text_score` usa ts_rank_cd; puede exceder 1.0, se normaliza parcialmente
-- - `hybrid_score` mantiene pesos iniciales 0.75 / 0.25 (ajustables)

create or replace function match_resources_hybrid(
  query_embedding           extensions.vector(1536),
  match_count               int default 10,
  filter_main_categories    text[] default null,
  filter_subcategories      text[] default null,
  filter_business_model     text default null,
  filter_technical_level    text default null,
  query_text                text default null,
  filter_review_status      text[] default null
)
returns table (
  resource_id         uuid,
  name                text,
  canonical_url       text,
  short_description   text,
  main_categories     text[],
  tags                text[],
  review_status       text,
  confidence_score    numeric,
  vector_score        double precision,
  text_score          double precision,
  hybrid_score        double precision
)
language sql
stable
as $$
  with base as (
    select
      r.id as resource_id,
      r.name,
      r.canonical_url,
      r.short_description,
      r.main_categories,
      r.tags,
      r.review_status,
      r.confidence_score,
      te.embedding,
      to_tsvector(
        'english',
        r.name || ' ' || r.short_description || ' ' || coalesce(r.long_description, '')
      ) as fts_doc
    from resources r
    join tool_embeddings te on te.resource_id = r.id
    where r.status = 'active'
      and (filter_main_categories is null or r.main_categories && filter_main_categories)
      and (filter_subcategories is null or r.subcategories && filter_subcategories)
      and (filter_business_model is null or r.business_model = filter_business_model)
      and (filter_technical_level is null or r.technical_level = filter_technical_level)
      and (filter_review_status is null or r.review_status = any(filter_review_status))
  ),
  scored as (
    select
      b.resource_id,
      b.name,
      b.canonical_url,
      b.short_description,
      b.main_categories,
      b.tags,
      b.review_status,
      b.confidence_score,
      greatest(0.0, 1 - (b.embedding <=> query_embedding))::double precision as vector_score,
      case
        when query_text is null or btrim(query_text) = '' then 0.0
        else ts_rank_cd(b.fts_doc, websearch_to_tsquery('english', query_text))::double precision
      end as text_score
    from base b
  )
  select
    s.resource_id,
    s.name,
    s.canonical_url,
    s.short_description,
    s.main_categories,
    s.tags,
    s.review_status,
    s.confidence_score,
    s.vector_score,
    s.text_score,
    (
      0.75 * s.vector_score
      + 0.25 * least(s.text_score, 1.0)
      + case when s.review_status = 'approved' then 0.02 else 0 end
      + case when s.review_status = 'rejected' then -0.10 else 0 end
    )::double precision as hybrid_score
  from scored s
  order by hybrid_score desc, vector_score desc, text_score desc
  limit greatest(match_count, 1);
$$;


-- Compatibilidad minima: mantiene nombre previo, ahora proxy simple a vector-only.
create or replace function match_resources(
  query_embedding      extensions.vector(1536),
  match_count          int default 10,
  filter_category      text default null,
  filter_status        text default 'active',
  similarity_threshold float default 0.5
)
returns table (
  id                uuid,
  name              text,
  canonical_url     text,
  short_description text,
  main_categories   text[],
  tags              text[],
  logo_url          text,
  similarity        float
)
language sql
stable
as $$
  select
    r.id,
    r.name,
    r.canonical_url,
    r.short_description,
    r.main_categories,
    r.tags,
    r.logo_url,
    (1 - (te.embedding <=> query_embedding))::float as similarity
  from resources r
  join tool_embeddings te on te.resource_id = r.id
  where (filter_status is null or r.status = filter_status)
    and (filter_category is null or r.main_categories @> array[filter_category])
    and (1 - (te.embedding <=> query_embedding)) > similarity_threshold
  order by te.embedding <=> query_embedding
  limit greatest(match_count, 1);
$$;


-- ------------------------------------------------------------
-- RLS / POLICIES
-- ------------------------------------------------------------
alter table tool_embeddings enable row level security;

drop policy if exists "tool_embeddings_select_service" on tool_embeddings;
create policy "tool_embeddings_select_service"
  on tool_embeddings for select
  to service_role
  using (true);

drop policy if exists "tool_embeddings_insert_service" on tool_embeddings;
create policy "tool_embeddings_insert_service"
  on tool_embeddings for insert
  to service_role
  with check (true);

drop policy if exists "tool_embeddings_update_service" on tool_embeddings;
create policy "tool_embeddings_update_service"
  on tool_embeddings for update
  to service_role
  using (true)
  with check (true);

drop policy if exists "tool_embeddings_delete_service" on tool_embeddings;
create policy "tool_embeddings_delete_service"
  on tool_embeddings for delete
  to service_role
  using (true);
