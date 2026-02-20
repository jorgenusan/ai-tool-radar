import { CommandCenter } from "@/components/ui/command-center";
import { ToolCard } from "@/components/ui/tool-card";

const MOCK_TOOLS = [
  {
    id: "TR-8829-VERCEL",
    name: "Vercel AI SDK",
    short_description: "The definitive library for building AI-powered user interfaces with React, Svelte, and Vue. It supports streaming responses, tool calling, and structured outputs.",
    main_categories: ["FRAMEWORK", "REACT"],
    technical_level: "DEVELOPER",
    business_model: "OSS (MIT)",
    stack_detected: ["Next.js", "LangChain", "OpenAI"],
    use_cases: [
      "Edge-ready streaming responses",
      "Unified model provider interface",
      "Built-in chat persistence hooks"
    ],
    isFeatured: true,
  },
  {
    id: "TR-8830-FIRECRAWL",
    name: "Firecrawl",
    short_description: "Turn any website into clean, LLM-ready Markdown while bypassing sophisticated bot protections automatically.",
    main_categories: ["SCRAPING", "DATA"],
    technical_level: "DEV",
    business_model: "PAID / API",
    stack_detected: ["Node.js", "Cheerio", "Puppeteer"],
    use_cases: [
      "Clean Markdown for RAG",
      "Sophisticated proxy rotation",
      "Structured data extraction"
    ],
  },
  {
    id: "TR-8832-BOLT",
    name: "Bolt.new",
    short_description: "A full-stack web container system that allows running complete Next.js environments directly in the browser with AI-assisted generation.",
    main_categories: ["WEB_CONTAINERS", "IDE"],
    technical_level: "DEV",
    business_model: "FREEMIUM",
    stack_detected: ["WebContainer", "React", "Next.js"],
    use_cases: [
      "In-browser code execution",
      "AI-driven scaffolding",
      "Zero-setup dev environments"
    ],
  },
  {
    id: "TR-8833-SUPABASE",
    name: "Supabase Vector",
    short_description: "Integrated semantic search inside PostgreSQL using pgvector. Store embeddings and perform similarity queries with standard SQL.",
    main_categories: ["DATABASE", "VECTOR"],
    technical_level: "DEV",
    business_model: "OPEN_SOURCE",
    stack_detected: ["PostgreSQL", "pgvector", "SQL"],
    use_cases: [
      "Vector storage and retrieval",
      "Semantic search with SQL",
      "Real-time RAG applications"
    ],
  },
  {
    id: "TR-8834-AUTOGEN",
    name: "Microsoft AutoGen",
    short_description: "A framework that enables multi-agent LLM applications using conversational agents that solve complex tasks autonomously.",
    main_categories: ["AGENTS", "MULTI-AGENT"],
    technical_level: "DEVELOPER",
    business_model: "OSS (MIT)",
    stack_detected: ["Python", "OpenAI", "Docker"],
    use_cases: [
      "Multi-agent conversation patterns",
      "Customizable agent personas",
      "Human-in-the-loop orchestration"
    ],
  },
];

export default function Home() {
  return (
    <div className="container mx-auto max-width-[1400px]">
      <CommandCenter />
      
      {/* TOOL GRID */}
      <section className="grid grid-cols-12 border-l border-t border-border-main md:mx-6">
        {MOCK_TOOLS.map((tool) => (
          <ToolCard key={tool.id} {...tool} />
        ))}
      </section>

      {/* SYSTEM STATUS FEEDBACK */}
      <div className="flex w-full items-center justify-center border-t border-border-main py-12 px-6">
        <div className="font-mono text-[10px] text-text-dim uppercase tracking-[0.3em]">
          RADAR_ACTIVE // TOTAL_RECORDS: {MOCK_TOOLS.length} // GRID_SYNC_OK
        </div>
      </div>
    </div>
  );
}
