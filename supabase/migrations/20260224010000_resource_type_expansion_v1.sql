-- ============================================================
-- Resource Type Expansion v1 (papers + articles)
-- Tasks: 1.1, 1.2, 1.3
-- ============================================================

-- 1) Expand resources.resource_type to support `article`
alter table resources
  drop constraint if exists resources_resource_type_check;

alter table resources
  add constraint resources_resource_type_check
  check (
    resource_type in (
      'tool',
      'model',
      'api',
      'framework',
      'dataset',
      'paper',
      'article',
      'newsletter',
      'repo'
    )
  );

-- 2) Paper-specific metadata (1:1 with resources)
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

-- 3) Article-specific metadata (1:1 with resources)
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

-- INDEXES
create index if not exists resource_papers_publication_date_idx on resource_papers(publication_date desc);
create index if not exists resource_articles_published_at_idx   on resource_articles(published_at desc);
create index if not exists resource_articles_source_name_idx    on resource_articles(source_name);

-- TRIGGERS (updated_at)
drop trigger if exists resource_papers_set_updated_at on resource_papers;
create trigger resource_papers_set_updated_at
before update on resource_papers
for each row execute function update_updated_at();

drop trigger if exists resource_articles_set_updated_at on resource_articles;
create trigger resource_articles_set_updated_at
before update on resource_articles
for each row execute function update_updated_at();

-- RLS
alter table resource_papers enable row level security;
alter table resource_articles enable row level security;

-- Public read access
create policy "resource_papers_select_public"
  on resource_papers for select to anon, authenticated using (true);

create policy "resource_articles_select_public"
  on resource_articles for select to anon, authenticated using (true);

-- Service role full access
create policy "resource_papers_service_all"
  on resource_papers for all to service_role using (true) with check (true);

create policy "resource_articles_service_all"
  on resource_articles for all to service_role using (true) with check (true);
