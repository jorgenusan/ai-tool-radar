-- ============================================================
-- AI Tool Radar - Initial Schema v1
-- ============================================================

-- ============================================================
-- EXTENSIONS
-- ============================================================

create extension if not exists vector with schema extensions;


-- ============================================================
-- FUNCTIONS
-- ============================================================

create or replace function update_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;


-- ============================================================
-- TABLES
-- ============================================================

-- tools: entidad canonica de cada herramienta
create table if not exists tools (
  id                uuid         primary key default gen_random_uuid(),
  name              text         not null,
  normalized_name   text         not null unique,
  canonical_url     text         not null unique,
  domain            text         not null,
  resource_type     text         not null check (resource_type in (
                                   'tool','model','api','framework',
                                   'dataset','paper','newsletter','repo'
                                 )),
  main_categories   text[]       not null check (
                                   cardinality(main_categories) between 1 and 2
                                 ),
  subcategories     text[]       not null default '{}' check (
                                   cardinality(subcategories) <= 3
                                 ),
  short_description text         not null,
  long_description  text,
  use_cases         text[]       not null default '{}',
  technical_level   text         check (technical_level in ('no-code','dev','research')),
  business_model    text         check (business_model in (
                                   'open-source','freemium','paid','api-pricing'
                                 )),
  stack_detected    text[]       not null default '{}',
  tags              text[]       not null default '{}' check (
                                   cardinality(tags) <= 10
                                 ),
  logo_url          text,
  github_url        text,
  status            text         not null default 'active' check (
                                   status in ('active','deprecated','acquired','shutdown')
                                 ),
  confidence_score  numeric(5,4) check (confidence_score between 0 and 1),
  needs_review      boolean      not null default false,
  review_status     text         not null default 'auto_published' check (
                                   review_status in (
                                     'auto_published','pending_review','approved','rejected'
                                   )
                                 ),
  taxonomy_version  text         not null default 'v1',
  llm_model         text,
  prompt_version    text,
  -- vector: embedding del texto concatenado (name + categories + description + use_cases + tags)
  embedding         extensions.vector(1536),
  embedded_text_hash text,       -- hash del texto embebido, para detectar cuando re-embeber
  created_at        timestamptz  not null default now(),
  updated_at        timestamptz  not null default now()
);

-- tool_sources: historial de fuentes donde se descubrio la tool
create table if not exists tool_sources (
  id            uuid        primary key default gen_random_uuid(),
  tool_id       uuid        not null references tools(id) on delete cascade,
  source_url    text        not null,
  source_type   text        not null check (
                              source_type in ('manual','rss','x','newsletter','api')
                            ),
  source_title  text,
  discovered_at timestamptz not null default now(),
  is_primary    boolean     not null default false,
  unique(tool_id, source_url)
);

-- ingestions: auditoria de cada ejecucion del pipeline
create table if not exists ingestions (
  id                uuid         primary key default gen_random_uuid(),
  input_url         text         not null,
  tool_id           uuid         references tools(id) on delete set null,
  status            text         not null check (status in ('success','failed','partial')),
  error_code        text,
  error_message     text,
  raw_extraction    jsonb,
  normalized_output jsonb,
  confidence_score  numeric(5,4) check (confidence_score between 0 and 1),
  llm_model         text,
  prompt_version    text,
  latency_ms        integer,
  token_input       integer,
  token_output      integer,
  cost_usd          numeric(10,6),
  created_at        timestamptz  not null default now()
);


-- ============================================================
-- INDEXES
-- ============================================================

-- tools: arrays
create index if not exists tools_main_categories_idx on tools using gin(main_categories);
create index if not exists tools_subcategories_idx   on tools using gin(subcategories);
create index if not exists tools_tags_idx            on tools using gin(tags);

-- tools: escalares
create index if not exists tools_domain_idx          on tools(domain);
create index if not exists tools_status_idx          on tools(status);
create index if not exists tools_review_status_idx   on tools(review_status);
create index if not exists tools_needs_review_idx    on tools(needs_review) where needs_review = true;
create index if not exists tools_created_at_idx      on tools(created_at desc);

-- tools: full-text search
create index if not exists tools_fts_idx on tools using gin(
  to_tsvector('english',
    name || ' ' ||
    short_description || ' ' ||
    coalesce(long_description, '')
  )
);

-- tools: vector (HNSW para cosine similarity)
-- m=16, ef_construction=64 son valores seguros para volumen inicial
create index if not exists tools_embedding_idx
  on tools using hnsw (embedding extensions.vector_cosine_ops)
  with (m = 16, ef_construction = 64);

-- tool_sources
create index if not exists tool_sources_tool_id_idx     on tool_sources(tool_id);
create index if not exists tool_sources_source_type_idx on tool_sources(source_type);

-- ingestions
create index if not exists ingestions_tool_id_idx    on ingestions(tool_id);
create index if not exists ingestions_status_idx     on ingestions(status);
create index if not exists ingestions_created_at_idx on ingestions(created_at desc);


-- ============================================================
-- TRIGGERS
-- ============================================================

create trigger tools_updated_at
  before update on tools
  for each row execute function update_updated_at();


-- ============================================================
-- SEARCH FUNCTION
-- ============================================================

-- Busqueda semantica sobre el catalogo de tools.
-- Combina similitud vectorial con filtros de metadata.
-- Llamada desde n8n (workflow search_assist) o directamente desde el frontend.
create or replace function match_tools(
  query_embedding      extensions.vector(1536),
  match_count          int     default 10,
  filter_category      text    default null,   -- filtra por main_categories
  filter_status        text    default 'active',
  similarity_threshold float   default 0.5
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
language plpgsql
as $$
begin
  return query
  select
    t.id,
    t.name,
    t.canonical_url,
    t.short_description,
    t.main_categories,
    t.tags,
    t.logo_url,
    1 - (t.embedding <=> query_embedding) as similarity
  from tools t
  where
    t.embedding is not null
    and (filter_status   is null or t.status = filter_status)
    and (filter_category is null or t.main_categories @> array[filter_category])
    and 1 - (t.embedding <=> query_embedding) > similarity_threshold
  order by t.embedding <=> query_embedding
  limit match_count;
end;
$$;


-- ============================================================
-- ROW LEVEL SECURITY
-- ============================================================

alter table tools        enable row level security;
alter table tool_sources enable row level security;
alter table ingestions   enable row level security;

-- ----------------------------------------------------------
-- tools
-- Lectura publica (anon + authenticated).
-- Escritura solo service_role (n8n usa la service_role key).
-- ----------------------------------------------------------
create policy "tools_select_public"
  on tools for select
  to anon, authenticated
  using (true);

create policy "tools_insert_service"
  on tools for insert
  to service_role
  with check (true);

create policy "tools_update_service"
  on tools for update
  to service_role
  using (true)
  with check (true);

create policy "tools_delete_service"
  on tools for delete
  to service_role
  using (true);

-- ----------------------------------------------------------
-- tool_sources
-- Misma politica que tools.
-- ----------------------------------------------------------
create policy "tool_sources_select_public"
  on tool_sources for select
  to anon, authenticated
  using (true);

create policy "tool_sources_insert_service"
  on tool_sources for insert
  to service_role
  with check (true);

create policy "tool_sources_update_service"
  on tool_sources for update
  to service_role
  using (true)
  with check (true);

create policy "tool_sources_delete_service"
  on tool_sources for delete
  to service_role
  using (true);

-- ----------------------------------------------------------
-- ingestions
-- Solo service_role. Auditoria interna, no expuesta al front.
-- ----------------------------------------------------------
create policy "ingestions_select_service"
  on ingestions for select
  to service_role
  using (true);

create policy "ingestions_insert_service"
  on ingestions for insert
  to service_role
  with check (true);

create policy "ingestions_update_service"
  on ingestions for update
  to service_role
  using (true)
  with check (true);

create policy "ingestions_delete_service"
  on ingestions for delete
  to service_role
  using (true);
