-- ============================================================
-- AI Tool Radar - Initial Schema v1 (CONSOLIDATED)
-- ============================================================

-- EXTENSIONS
create extension if not exists vector with schema extensions;

-- FUNCTIONS
create or replace function update_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

-- TABLES

-- 1. resources: Entidad canónica (ID como TEXT para slugs/IDs legibles)
create table if not exists resources (
  id                text         primary key,
  name              text         not null,
  normalized_name   text         not null unique,
  canonical_url     text         not null unique,
  domain            text         not null,
  resource_type     text         not null check (resource_type in (
                                   'tool','model','api','framework',
                                   'dataset','paper','newsletter','repo'
                                 )),
  main_categories   text[]       not null,
  subcategories     text[]       not null default '{}',
  short_description text         not null,
  long_description  text,
  use_cases         text[]       not null default '{}',
  technical_level   text         check (technical_level in ('no-code','dev','research')),
  business_model    text         check (business_model in (
                                   'open-source','freemium','paid','api-pricing'
                                 )),
  stack_detected    text[]       not null default '{}',
  tags              text[]       not null default '{}',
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
  needs_reembed     boolean      not null default false,
  created_at        timestamptz  not null default now(),
  updated_at        timestamptz  not null default now()
);

-- 2. tool_embeddings: Capa semántica (Separada para performance y flexibilidad)
create table if not exists tool_embeddings (
  id                 uuid primary key default gen_random_uuid(),
  resource_id        text not null references resources(id) on delete cascade,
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

-- 3. resource_sources: Origen de los datos
create table if not exists resource_sources (
  id            uuid        primary key default gen_random_uuid(),
  resource_id   text        not null references resources(id) on delete cascade,
  source_url    text        not null,
  source_type   text        not null check (
                              source_type in ('manual','rss','x','newsletter','api')
                            ),
  source_title  text,
  discovered_at timestamptz not null default now(),
  is_primary    boolean     not null default false,
  unique(resource_id, source_url)
);

-- 4. ingestions: Auditoría del pipeline
create table if not exists ingestions (
  id                uuid         primary key default gen_random_uuid(),
  input_url         text         not null,
  resource_id       text         references resources(id) on delete set null,
  status            text         not null check (status in ('success','failed','partial','partial_failed')),
  error_code        text,
  error_message     text,
  raw_extraction    jsonb,
  normalized_output jsonb,
  confidence_score  numeric(5,4) check (confidence_score between 0 and 1),
  llm_model         text,
  prompt_version    text,
  embedding_status  text         check (embedding_status in ('pending', 'success', 'failed', 'skipped')),
  started_at        timestamptz  not null default now(),
  finished_at       timestamptz,
  created_at        timestamptz  not null default now()
);

-- INDEXES
create index if not exists resources_main_categories_idx on resources using gin(main_categories);
create index if not exists resources_created_at_idx      on resources(created_at desc);
create index if not exists tool_embeddings_embedding_idx on tool_embeddings using hnsw (embedding extensions.vector_cosine_ops);

-- RLS POLICIES
alter table resources        enable row level security;
alter table tool_embeddings  enable row level security;
alter table resource_sources enable row level security;
alter table ingestions       enable row level security;

-- Public read access
create policy "resources_select_public" on resources for select to anon, authenticated using (true);
create policy "tool_embeddings_select_public" on tool_embeddings for select to anon, authenticated using (true);
create policy "resource_sources_select_public" on resource_sources for select to anon, authenticated using (true);

-- Full Service access
create policy "resources_service_all" on resources for all to service_role using (true) with check (true);
create policy "tool_embeddings_service_all" on tool_embeddings for all to service_role using (true) with check (true);
create policy "resource_sources_service_all" on resource_sources for all to service_role using (true) with check (true);
create policy "ingestions_service_all" on ingestions for all to service_role using (true) with check (true);

-- FUNCTIONS & RPC
create or replace function match_resources(
  query_embedding      extensions.vector(1536),
  match_count          int default 10,
  filter_category      text default null,
  filter_status        text default 'active',
  similarity_threshold float default 0.5
)
returns table (
  id                text,
  name              text,
  canonical_url     text,
  short_description text,
  main_categories   text[],
  tags                text[],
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

-- TRIGGERS
create trigger resources_updated_at before update on resources for each row execute function update_updated_at();
create trigger tool_embeddings_updated_at before update on tool_embeddings for each row execute function update_updated_at();
