import { createClient } from '@supabase/supabase-js';
import { Tool } from '@/types/database';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const supabasePublishableKey = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY || '';

// Initialize client only if credentials exist
if (!supabaseUrl || !supabasePublishableKey) {
  console.log('--- SYSTEM_SIGNAL: SUPABASE_OFFLINE // MISSING_ENV_VARS ---');
  console.log('--- SYSTEM_SIGNAL: FALLBACK_TO_MOCK_DATA_STREAM ---');
}

export const supabase = (supabaseUrl && supabasePublishableKey) 
  ? createClient(supabaseUrl, supabasePublishableKey)
  : null;

/**
 * Service to fetch tools with a mock fallback if Supabase is not configured.
 * This ensures the UI is functional even without DB credentials.
 */
export async function getTools(): Promise<Tool[]> {
  if (supabase) {
    const { data, error } = await supabase
      .from('tools')
      .select('*')
      .order('created_at', { ascending: false });

    if (!error && data) return data;
    console.error('Supabase Error:', error);
  }

  // Fallback to Mock Data (mapped to real Tool interface)
  return [
    {
      id: "TR-8829-VERCEL",
      name: "Vercel AI SDK",
      normalized_name: "vercel-ai-sdk",
      canonical_url: "https://sdk.vercel.ai/",
      domain: "vercel.ai",
      resource_type: "framework",
      main_categories: ["FRAMEWORK", "REACT"],
      subcategories: ["streaming", "chat-assistant"],
      short_description: "The definitive library for building AI-powered user interfaces with React, Svelte, and Vue. It supports streaming responses, tool calling, and structured outputs.",
      long_description: "The Vercel AI SDK is a unified library that simplifies the integration of LLMs into your applications. It provides a consistent interface for major providers like OpenAI, Anthropic, and Google, while handling the complexities of edge-ready streaming, state management, and structured data generation automatically.",
      use_cases: ["Edge-ready streaming responses", "Unified model provider interface", "Built-in chat persistence hooks"],
      technical_level: "dev",
      business_model: "open-source",
      stack_detected: ["Next.js", "LangChain", "OpenAI"],
      tags: ["multi-agent", "orchestration"],
      status: "active",
      confidence_score: 0.9824,
      needs_review: false,
      review_status: "approved",
      taxonomy_version: "v1",
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    },
    {
      id: "TR-8830-FIRECRAWL",
      name: "Firecrawl",
      normalized_name: "firecrawl",
      canonical_url: "https://www.firecrawl.dev/",
      domain: "firecrawl.dev",
      resource_type: "api",
      main_categories: ["SCRAPING", "DATA"],
      subcategories: ["rag-pipelines"],
      short_description: "Turn any website into clean, LLM-ready Markdown while bypassing sophisticated bot protections automatically.",
      long_description: "Firecrawl is a specialized API that handles the entire scraping lifecycle for AI applications. It manages headless browsers, proxy rotation, and complex DOM traversals to deliver perfectly formatted Markdown that can be fed directly into your RAG pipelines or LLM context windows.",
      use_cases: ["Clean Markdown for RAG", "Sophisticated proxy rotation", "Structured data extraction"],
      technical_level: "dev",
      business_model: "api-pricing",
      stack_detected: ["Node.js", "Cheerio", "Puppeteer"],
      tags: ["scraping"],
      status: "active",
      confidence_score: 0.8542,
      needs_review: false,
      review_status: "auto_published",
      taxonomy_version: "v1",
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    },
    {
        id: "TR-8832-BOLT",
        name: "Bolt.new",
        normalized_name: "bolt-new",
        canonical_url: "https://bolt.new/",
        domain: "bolt.new",
        resource_type: "tool",
        main_categories: ["WEB_CONTAINERS", "IDE"],
        subcategories: ["coding-assistant"],
        short_description: "A full-stack web container system that allows running complete Next.js environments directly in the browser with AI-assisted generation.",
        use_cases: ["In-browser code execution", "AI-driven scaffolding", "Zero-setup dev environments"],
        technical_level: "dev",
        business_model: "freemium",
        stack_detected: ["WebContainer", "React", "Next.js"],
        tags: ["web-containers"],
        status: "active",
        confidence_score: 0.6210,
        needs_review: true,
        review_status: "pending_review",
        taxonomy_version: "v1",
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }
  ];
}
