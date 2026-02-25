export interface Tool {
  id: string;
  name: string;
  normalized_name: string;
  canonical_url: string;
  domain: string;
  resource_type: "tool" | "model" | "api" | "framework" | "dataset" | "paper" | "article" | "newsletter" | "repo";
  main_categories: string[];
  subcategories: string[];
  short_description: string;
  long_description?: string;
  use_cases: string[];
  technical_level?: "no-code" | "dev" | "research";
  business_model?: "open-source" | "freemium" | "paid" | "api-pricing";
  stack_detected: string[];
  tags: string[];
  github_url?: string;
  status: "active" | "deprecated" | "acquired" | "shutdown";
  confidence_score: number;
  needs_review: boolean;
  review_status: "auto_published" | "pending_review" | "approved" | "rejected";
  taxonomy_version: string;
  type_specific?: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface ToolSource {
  id: string;
  resource_id: string;
  source_url: string;
  source_type: "manual" | "rss" | "x" | "newsletter" | "api";
  source_title?: string;
  discovered_at: string;
  is_primary: boolean;
}

export interface ToolFilters {
  resource_type: string[];
  main_categories: string[];
  conf_score: boolean;
  needs_review: boolean;
}

export interface SearchResult {
  resource_id: string;
}

export interface Ingestion {
  id: string;
  input_url: string;
  resource_id?: string;
  status: "success" | "failed" | "partial";
  error_code?: string;
  error_message?: string;
  confidence_score?: number;
  created_at: string;
}
