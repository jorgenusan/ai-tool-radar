import { cn } from "@/lib/utils";

interface ToolCardProps {
  id: string;
  name: string;
  short_description: string;
  resource_type: string;
  main_categories: string[];
  technical_level?: string;
  business_model?: string;
  stack_detected?: string[];
  tags?: string[];
  use_cases?: string[];
  type_specific?: Record<string, any>;
  onClick?: () => void;
}

const NATURE_CONFIG: Record<string, { label: string; color: string; dimColor: string }> = {
  // Action/Productivity (Orange)
  tool: { label: "Executable_Tool", color: "text-[#FF5D22]", dimColor: "bg-[#FF5D22]/10 border-[#FF5D22]/20" },
  model: { label: "AI_Model", color: "text-[#FF5D22]", dimColor: "bg-[#FF5D22]/10 border-[#FF5D22]/20" },
  api: { label: "Interface_API", color: "text-[#FF5D22]", dimColor: "bg-[#FF5D22]/10 border-[#FF5D22]/20" },
  
  // Science/Foundation (Blue)
  paper: { label: "Research_Paper", color: "text-[#0084FF]", dimColor: "bg-[#0084FF]/10 border-[#0084FF]/20" },
  dataset: { label: "Dataset", color: "text-[#0084FF]", dimColor: "bg-[#0084FF]/10 border-[#0084FF]/20" },
  
  // Knowledge/Content (Violet)
  article: { label: "Knowledge_Article", color: "text-[#A78BFA]", dimColor: "bg-[#A78BFA]/10 border-[#A78BFA]/20" },
  newsletter: { label: "Newsletter", color: "text-[#A78BFA]", dimColor: "bg-[#A78BFA]/10 border-[#A78BFA]/20" },
  
  // Engineering/Build (Green)
  docs: { label: "Documentation", color: "text-[#10B981]", dimColor: "bg-[#10B981]/10 border-[#10B981]/20" },
  framework: { label: "Framework", color: "text-[#10B981]", dimColor: "bg-[#10B981]/10 border-[#10B981]/20" },
  repo: { label: "Code_Repository", color: "text-[#10B981]", dimColor: "bg-[#10B981]/10 border-[#10B981]/20" },
};

const DOMAIN_CONFIG: Record<string, { color: string; dimColor: string }> = {
  // Agents & Automation (Cyan)
  agents: { color: "text-[#22D3EE]", dimColor: "bg-[#22D3EE]/10 border-[#22D3EE]/20" },
  automation: { color: "text-[#22D3EE]", dimColor: "bg-[#22D3EE]/10 border-[#22D3EE]/20" },
  
  // Generative AI (Rose/Pink)
  "text-generation": { color: "text-[#FB7185]", dimColor: "bg-[#FB7185]/10 border-[#FB7185]/20" },
  "image-generation": { color: "text-[#FB7185]", dimColor: "bg-[#FB7185]/10 border-[#FB7185]/20" },
  "video-generation": { color: "text-[#FB7185]", dimColor: "bg-[#FB7185]/10 border-[#FB7185]/20" },
  "audio-voice": { color: "text-[#FB7185]", dimColor: "bg-[#FB7185]/10 border-[#FB7185]/20" },
  "prompt-engineering": { color: "text-[#FB7185]", dimColor: "bg-[#FB7185]/10 border-[#FB7185]/20" },

  // Engineering & Infra (Silver/White)
  "developer-tools": { color: "text-[#E4E4E7]", dimColor: "bg-[#E4E4E7]/10 border-[#E4E4E7]/20" },
  "model-hosting-serving": { color: "text-[#E4E4E7]", dimColor: "bg-[#E4E4E7]/10 border-[#E4E4E7]/20" },
  "infra-deployment": { color: "text-[#E4E4E7]", dimColor: "bg-[#E4E4E7]/10 border-[#E4E4E7]/20" },
  "evaluation-observability": { color: "text-[#E4E4E7]", dimColor: "bg-[#E4E4E7]/10 border-[#E4E4E7]/20" },

  // Data & Research (Lime)
  "fine-tuning": { color: "text-[#A3E635]", dimColor: "bg-[#A3E635]/10 border-[#A3E635]/20" },
  "embeddings-vector-search": { color: "text-[#A3E635]", dimColor: "bg-[#A3E635]/10 border-[#A3E635]/20" },
  "data-datasets": { color: "text-[#A3E635]", dimColor: "bg-[#A3E635]/10 border-[#A3E635]/20" },
  research: { color: "text-[#A3E635]", dimColor: "bg-[#A3E635]/10 border-[#A3E635]/20" },
};

const DEFAULT_STYLE = { color: "text-text-dim", dimColor: "bg-surface border-border-main" };

export function ToolCard({
  id,
  name,
  short_description,
  resource_type,
  main_categories,
  technical_level,
  business_model,
  tags,
  use_cases,
  type_specific,
  onClick,
}: ToolCardProps) {
  const visibleUseCases = use_cases?.slice(0, 3) ?? [];
  const visibleTags = tags?.slice(0, 4) ?? [];
  const nature = NATURE_CONFIG[resource_type] || NATURE_CONFIG.tool;

  return (
    <div
      onClick={onClick}
      className="group relative col-span-full flex cursor-pointer flex-col border-r border-b border-border-main bg-background p-6 transition-colors hover:z-10 hover:bg-surface-alt md:col-span-4"
    >
      {/* FRAMING CORNERS (HOVER) — Use nature color */}
      <div className={cn(
        "pointer-events-none absolute -left-[1px] -top-[1px] h-3 w-3 border-l border-t opacity-0 transition-opacity group-hover:opacity-100",
        nature.color.replace('text-', 'border-')
      )} />
      <div className={cn(
        "pointer-events-none absolute -right-[1px] -bottom-[1px] h-3 w-3 border-r border-b opacity-0 transition-opacity group-hover:opacity-100",
        nature.color.replace('text-', 'border-')
      )} />

      {/* HEADER */}
      <div className="mb-4 flex items-start justify-between gap-2">
        <div className="flex flex-wrap gap-1.5">
          {/* Nature Badge (What it IS) */}
          <span className={cn(
            "mono-tag border px-2 py-0.5 font-bold uppercase text-[9px]",
            nature.dimColor,
            nature.color
          )}>
            {nature.label}
          </span>
          {/* Domain Badge (What it's ABOUT - Fixed Semantic Colors) */}
          {main_categories.slice(0, 1).map((cat) => {
            const domain = DOMAIN_CONFIG[cat] || DEFAULT_STYLE;
            return (
              <span
                key={cat}
                className={cn(
                  "mono-tag border px-2 py-0.5 text-[9px] uppercase",
                  domain.dimColor,
                  domain.color
                )}
              >
                {cat}
              </span>
            );
          })}
        </div>
        <span className="shrink-0 font-mono text-[9px] text-text-dim uppercase tracking-widest">
          ID_{id.slice(0, 8).toUpperCase()}
        </span>
      </div>

      {/* NAME + DESCRIPTION */}
      <h3 className="mb-2 text-xl font-black tracking-tight text-white transition-colors">
        {name}
      </h3>
      <p className="mb-4 line-clamp-2 text-sm leading-relaxed text-text-dim">
        {short_description}
      </p>

      {/* USE CASES */}
      {visibleUseCases.length > 0 && (
        <ul className="mb-4 space-y-1.5">
          {visibleUseCases.map((useCase, i) => (
            <li key={i} className="flex items-start gap-2 font-mono text-xs leading-snug text-foreground">
              <span className={cn("mt-px shrink-0", nature.color)}>→</span>
              <span className="line-clamp-1">{useCase}</span>
            </li>
          ))}
        </ul>
      )}

      {/* SPACER */}
      <div className="flex-1" />

      {/* SPECS — Restoration of the original "Badge" style */}
      <div className="mt-4 border-t border-border-main pt-3 flex flex-col gap-2">
        <div className="flex flex-col gap-1.5">
          <span className="font-mono text-[8px] uppercase tracking-widest text-text-dim">Specs</span>
          <div className="flex flex-wrap gap-1.5">
            {/* Dynamic context badge (e.g. Citations for papers) */}
            {resource_type === 'paper' && type_specific?.citations && (
              <span className="mono-tag border border-border-main px-2 py-0.5 text-white bg-surface uppercase text-[9px]">
                CITATIONS: {type_specific.citations}
              </span>
            )}
            
            {technical_level && (
              <span className="mono-tag border border-border-main px-2 py-0.5 text-text-dim uppercase text-[9px]">
                {technical_level}
              </span>
            )}
            {business_model && (
              <span className="mono-tag border border-border-main px-2 py-0.5 text-text-dim uppercase text-[9px]">
                {business_model}
              </span>
            )}
            
            {!technical_level && !business_model && !type_specific?.citations && (
              <span className="font-mono text-[9px] uppercase text-text-dim italic">METADATA_PENDING</span>
            )}
          </div>
        </div>

        {/* Tags Restoration (Original Style with Borders) */}
        {visibleTags.length > 0 && (
          <div className="flex flex-col gap-1.5">
            <div className="flex flex-wrap gap-1">
              {visibleTags.map((tag) => (
                <span key={tag} className="mono-tag border border-border-main px-1.5 py-0.5 text-text-dim text-[9px]">
                  #{tag.toUpperCase()}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
