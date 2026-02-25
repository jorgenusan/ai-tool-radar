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
        <div className="flex shrink-0 items-center gap-1 font-mono text-[9px] uppercase tracking-wider text-text-dim">
          <span className="opacity-70">ID_</span>
          <span className="font-bold text-foreground/60">{id.slice(0, 8).toUpperCase()}</span>
        </div>
      </div>

      {/* NAME + DESCRIPTION */}
      <h3 className="mb-2 line-clamp-1 text-lg font-extrabold tracking-tight text-white transition-colors">
        {name}
      </h3>
      <p className="mb-4 h-[40px] line-clamp-2 text-sm leading-relaxed text-text-dim">
        {short_description}
      </p>

      {/* USE CASES - Fixed height container for alignment */}
      <div className="mb-4 h-[64px] overflow-hidden">
        {visibleUseCases.length > 0 ? (
          <ul className="space-y-1.5">
            {visibleUseCases.map((useCase, i) => (
              <li key={i} className="flex items-start gap-2 font-mono text-xs leading-snug text-foreground">
                <span className={cn("mt-px shrink-0", nature.color)}>→</span>
                <span className="line-clamp-1">{useCase}</span>
              </li>
            ))}
          </ul>
        ) : (
          <div className="flex h-full items-center justify-center border border-dashed border-border-main/30">
             <span className="font-mono text-[9px] uppercase text-text-dim/30">No_Use_Cases_Defined</span>
          </div>
        )}
      </div>

      {/* SPACER */}
      <div className="flex-1" />

      {/* SPECS — Standardized height section */}
      <div className="mt-6 flex min-h-[120px] flex-col justify-end border-t border-border-main pt-4">
        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-2.5">
            <span className="font-mono text-[9px] uppercase tracking-[0.2em] text-accent/50 font-bold">System_Specs</span>
            <div className="flex flex-wrap gap-2">
              {/* Dynamic context badge (e.g. Citations for papers) */}
              {resource_type === 'paper' && type_specific?.citations && (
                <span className="mono-tag border border-white/20 bg-white/5 px-2.5 py-1 text-[10px] uppercase text-white shadow-sm">
                  CITATIONS: {type_specific.citations}
                </span>
              )}
              
              {technical_level && (
                <span className="mono-tag border border-border-main bg-surface-alt px-2.5 py-1 text-[10px] uppercase text-text-dim shadow-sm">
                  {technical_level}
                </span>
              )}
              {business_model && (
                <span className="mono-tag border border-border-main bg-surface-alt px-2.5 py-1 text-[10px] uppercase text-text-dim shadow-sm">
                  {business_model}
                </span>
              )}
              
              {!technical_level && !business_model && !type_specific?.citations && (
                <span className="font-mono text-[10px] italic uppercase text-text-dim/40 tracking-wider">DATA_PENDING_ANALYSIS</span>
              )}
            </div>
          </div>

          {/* Tags - Differentiated (No border, lighter weight) */}
          <div className="flex flex-col gap-2">
            <div className="flex min-h-[24px] flex-wrap gap-x-3 gap-y-1.5">
              {visibleTags.length > 0 ? (
                visibleTags.map((tag) => (
                  <span key={tag} className="font-mono text-[10px] text-text-dim transition-colors hover:text-accent cursor-default opacity-80">
                    #{tag.toUpperCase()}
                  </span>
                ))
              ) : (
                <span className="font-mono text-[9px] uppercase text-text-dim/20">No_Tags_Found</span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
