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

-- 1. resources: Entidad canónica
create table if not exists resources (
  id                uuid         primary key default gen_random_uuid(),
  name              text         not null,
  normalized_name   text         not null unique,
  canonical_url     text         not null unique,
  domain            text         not null,
  resource_type     text         not null check (resource_type in (
                                   'tool','model','api','framework',
                                   'dataset','paper','article','newsletter','repo'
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

-- 2. resource_embeddings: Capa semántica (Separada para performance y flexibilidad)
create table if not exists resource_embeddings (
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

-- 3. resource_sources: Origen de los datos
create table if not exists resource_sources (
  id            uuid        primary key default gen_random_uuid(),
  resource_id   uuid        not null references resources(id) on delete cascade,
  source_url    text        not null,
  source_type   text        not null check (
                              source_type in ('manual','rss','x','newsletter','api')
                            ),
  source_title  text,
  discovered_at timestamptz not null default now(),
  is_primary    boolean     not null default false,
  unique(resource_id, source_url)
);

-- 4. resource_papers: Metadata específica de papers (1:1)
create table if not exists resource_papers (
  resource_id        uuid primary key references resources(id) on delete cascade,
  abstract           text,
  publication_date   date,
  venue              text,
  publisher          text,
  doi                text,
  arxiv_id           text,
  pdf_url            text,
  peer_reviewed      boolean,
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now(),
  constraint resource_papers_doi_unique unique (doi),
  constraint resource_papers_arxiv_id_unique unique (arxiv_id)
);

-- 5. resource_articles: Metadata específica de artículos (1:1)
create table if not exists resource_articles (
  resource_id            uuid primary key references resources(id) on delete cascade,
  author_name            text,
  published_at           timestamptz,
  source_name            text,
  article_kind           text check (
                           article_kind in (
                             'blog_post',
                             'tutorial',
                             'analysis',
                             'news_analysis',
                             'opinion',
                             'documentation_article'
                           )
                         ),
  reading_time_minutes   integer check (reading_time_minutes is null or reading_time_minutes > 0),
  paywalled              boolean,
  created_at             timestamptz not null default now(),
  updated_at             timestamptz not null default now()
);

-- 6. ingestions: Auditoría del pipeline
create table if not exists ingestions (
  id                uuid         primary key default gen_random_uuid(),
  input_url         text         not null,
  resource_id       uuid         references resources(id) on delete set null,
  status            text         not null check (status in ('success','failed','partial','partial_failed')),
  error_code        text,
  error_message     text,
  raw_extraction    jsonb,
  normalized_output jsonb,
  confidence_score  numeric(5,4) check (confidence_score between 0 and 1),
  llm_model         text,
  prompt_version    text,
  embedding_status        text         check (embedding_status in ('pending', 'success', 'failed', 'skipped')),
  embedding_model         text,
  embedding_error_code    text,
  embedding_error_message text,
  latency_ms              integer,
  token_input             integer,
  token_output            integer,
  cost_usd                numeric(10,6),
  started_at              timestamptz  not null default now(),
  finished_at             timestamptz,
  created_at              timestamptz  not null default now()
);

-- INDEXES
create index if not exists resources_main_categories_idx on resources using gin(main_categories);
create index if not exists resources_created_at_idx      on resources(created_at desc);
create index if not exists resource_embeddings_embedding_idx on resource_embeddings using hnsw (embedding extensions.vector_cosine_ops);
create index if not exists resource_papers_publication_date_idx on resource_papers(publication_date desc);
create index if not exists resource_articles_published_at_idx   on resource_articles(published_at desc);
create index if not exists resource_articles_source_name_idx    on resource_articles(source_name);

-- RLS POLICIES
alter table resources        enable row level security;
alter table resource_embeddings  enable row level security;
alter table resource_sources enable row level security;
alter table resource_papers enable row level security;
alter table resource_articles enable row level security;
alter table ingestions       enable row level security;

-- Public read access
create policy "resources_select_public" on resources for select to anon, authenticated using (true);
create policy "resource_embeddings_select_public" on resource_embeddings for select to anon, authenticated using (true);
create policy "resource_sources_select_public" on resource_sources for select to anon, authenticated using (true);
create policy "resource_papers_select_public" on resource_papers for select to anon, authenticated using (true);
create policy "resource_articles_select_public" on resource_articles for select to anon, authenticated using (true);

-- Full Service access
create policy "resources_service_all" on resources for all to service_role using (true) with check (true);
create policy "resource_embeddings_service_all" on resource_embeddings for all to service_role using (true) with check (true);
create policy "resource_sources_service_all" on resource_sources for all to service_role using (true) with check (true);
create policy "resource_papers_service_all" on resource_papers for all to service_role using (true) with check (true);
create policy "resource_articles_service_all" on resource_articles for all to service_role using (true) with check (true);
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
  id                uuid,
  name              text,
  canonical_url     text,
  short_description text,
  main_categories   text[],
  tags                text[],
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
    (1 - (te.embedding <=> query_embedding))::float as similarity
  from resources r
  join resource_embeddings te on te.resource_id = r.id
  where (filter_status is null or r.status = filter_status)
    and (filter_category is null or r.main_categories @> array[filter_category])
    and (1 - (te.embedding <=> query_embedding)) > similarity_threshold
  order by te.embedding <=> query_embedding
  limit greatest(match_count, 1);
$$;

create or replace function match_resources_hybrid(
  query_embedding        extensions.vector(1536),
  query_text             text    default null,
  match_count            int     default 10,
  filter_main_categories text[]  default null,
  filter_subcategories   text[]  default null,
  filter_business_model  text    default null,
  filter_technical_level text    default null,
  filter_review_status   text[]  default null,
  filter_resource_type   text[]  default null,
  similarity_threshold   float   default 0.4
)
returns table (
  resource_id       uuid,
  name              text,
  canonical_url     text,
  short_description text,
  main_categories   text[],
  tags              text[],
  review_status     text,
  resource_type     text,
  confidence_score  numeric,
  vector_score      float,
  text_score        float,
  hybrid_score      float
)
language sql
stable
as $$
  with base as (
    select
      r.id                                                          as resource_id,
      r.name,
      r.canonical_url,
      r.short_description,
      r.main_categories,
      r.tags,
      r.review_status,
      r.resource_type,
      r.confidence_score,
      (1 - (re.embedding <=> query_embedding))::float               as vector_score,
      case
        when query_text is null or query_text = '' then 0.0
        else coalesce(
          ts_rank(
            to_tsvector('english',
              r.name || ' ' ||
              r.short_description || ' ' ||
              coalesce(r.long_description, '')
            ),
            websearch_to_tsquery('english', query_text)
          )::float,
          0.0
        )
      end                                                           as text_score
    from resources r
    join resource_embeddings re on re.resource_id = r.id
    where r.status = 'active'
      and (filter_main_categories is null or r.main_categories && filter_main_categories)
      and (filter_subcategories   is null or r.subcategories   && filter_subcategories)
      and (filter_business_model  is null or r.business_model  = filter_business_model)
      and (filter_technical_level is null or r.technical_level = filter_technical_level)
      and (filter_review_status   is null or r.review_status   = any(filter_review_status))
      and (filter_resource_type   is null or r.resource_type   = any(filter_resource_type))
  ),
  ranked as (
    select *, (0.7 * vector_score + 0.3 * text_score) as hybrid_score
    from base
  )
  select
    resource_id, name, canonical_url, short_description,
    main_categories, tags, review_status, resource_type, confidence_score,
    vector_score, text_score, hybrid_score
  from ranked
  where hybrid_score >= similarity_threshold
  order by hybrid_score desc
  limit greatest(match_count, 1);
$$;

grant execute on function match_resources_hybrid to anon, authenticated, service_role;

-- TRIGGERS
create trigger resources_updated_at before update on resources for each row execute function update_updated_at();
create trigger resource_embeddings_updated_at before update on resource_embeddings for each row execute function update_updated_at();
create trigger resource_papers_updated_at before update on resource_papers for each row execute function update_updated_at();
create trigger resource_articles_updated_at before update on resource_articles for each row execute function update_updated_at();
