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
  tool: { label: "Executable_Tool", color: "text-[var(--nature-action)]", dimColor: "bg-[var(--nature-action)]/5 border-[var(--nature-action)]/20" },
  model: { label: "AI_Model", color: "text-[var(--nature-action)]", dimColor: "bg-[var(--nature-action)]/5 border-[var(--nature-action)]/20" },
  api: { label: "Interface_API", color: "text-[var(--nature-action)]", dimColor: "bg-[var(--nature-action)]/5 border-[var(--nature-action)]/20" },
  
  // Science/Foundation (Blue)
  paper: { label: "Research_Paper", color: "text-[var(--nature-science)]", dimColor: "bg-[var(--nature-science)]/5 border-[var(--nature-science)]/20" },
  dataset: { label: "Dataset", color: "text-[var(--nature-science)]", dimColor: "bg-[var(--nature-science)]/5 border-[var(--nature-science)]/20" },
  
  // Knowledge/Content (Violet)
  article: { label: "Knowledge_Article", color: "text-[var(--nature-knowledge)]", dimColor: "bg-[var(--nature-knowledge)]/5 border-[var(--nature-knowledge)]/20" },
  newsletter: { label: "Newsletter", color: "text-[var(--nature-knowledge)]", dimColor: "bg-[var(--nature-knowledge)]/5 border-[var(--nature-knowledge)]/20" },
  
  // Engineering/Build (Green)
  docs: { label: "Documentation", color: "text-[var(--nature-build)]", dimColor: "bg-[var(--nature-build)]/5 border-[var(--nature-build)]/20" },
  framework: { label: "Framework", color: "text-[var(--nature-build)]", dimColor: "bg-[var(--nature-build)]/5 border-[var(--nature-build)]/20" },
  repo: { label: "Code_Repository", color: "text-[var(--nature-build)]", dimColor: "bg-[var(--nature-build)]/5 border-[var(--nature-build)]/20" },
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
        nature.color.replace('text-', 'border-').replace('[', '').replace(']', '')
      )} />
      <div className={cn(
        "pointer-events-none absolute -right-[1px] -bottom-[1px] h-3 w-3 border-r border-b opacity-0 transition-opacity group-hover:opacity-100",
        nature.color.replace('text-', 'border-').replace('[', '').replace(']', '')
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
          {/* Domain Badge (Monochrome/Subtle) */}
          {main_categories.slice(0, 1).map((cat) => {
            return (
              <span
                key={cat}
                className="mono-tag border border-border-main bg-surface px-2 py-0.5 text-[9px] uppercase text-text-dim"
              >
                {cat}
              </span>
            );
          })}
        </div>
        <span className="shrink-0 font-mono text-[8px] text-text-dim/50 uppercase tracking-widest">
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
