-- ============================================================
-- Add resource_type filter and return field to hybrid search
-- ============================================================

-- Drop the previous signature explicitly (different param count → not replaceable in-place).
drop function if exists match_resources_hybrid(
  extensions.vector(1536), text, int, text[], text[], text, text, text[], float
);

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
