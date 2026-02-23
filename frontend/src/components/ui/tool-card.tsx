interface ToolCardProps {
  id: string;
  name: string;
  short_description: string;
  main_categories: string[];
  technical_level?: string;
  business_model?: string;
  stack_detected?: string[];
  tags?: string[];
  use_cases?: string[];
  onClick?: () => void;
}

export function ToolCard({
  id,
  name,
  short_description,
  main_categories,
  technical_level,
  business_model,
  tags,
  use_cases,
  onClick,
}: ToolCardProps) {
  const visibleUseCases = use_cases?.slice(0, 3) ?? [];
  const visibleTags = tags?.slice(0, 4) ?? [];

  return (
    <div
      onClick={onClick}
      className="group relative col-span-full flex cursor-pointer flex-col border-r border-b border-border-main bg-background p-6 transition-colors hover:z-10 hover:bg-surface-alt md:col-span-4"
    >
      {/* FRAMING CORNERS (HOVER) */}
      <div className="pointer-events-none absolute -left-[1px] -top-[1px] h-3 w-3 border-l border-t border-accent opacity-0 transition-opacity group-hover:opacity-100" />
      <div className="pointer-events-none absolute -right-[1px] -bottom-[1px] h-3 w-3 border-r border-b border-accent opacity-0 transition-opacity group-hover:opacity-100" />

      {/* HEADER */}
      <div className="mb-4 flex items-start justify-between gap-2">
        <div className="flex flex-wrap gap-1.5">
          {main_categories.map((cat) => (
            <span
              key={cat}
              className="mono-tag border border-accent/20 bg-accent-dim px-2 py-0.5 text-accent"
            >
              {cat}
            </span>
          ))}
        </div>
        <span className="shrink-0 font-mono text-[9px] text-text-dim uppercase tracking-widest">
          ID_REF: {id.slice(0, 8).toUpperCase()}
        </span>
      </div>

      {/* NAME + DESCRIPTION */}
      <h3 className="mb-2 text-xl font-black tracking-tight text-white">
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
              <span className="mt-px shrink-0 text-accent">→</span>
              <span className="line-clamp-1">{useCase}</span>
            </li>
          ))}
        </ul>
      )}

      {/* SPACER */}
      <div className="flex-1" />

      {/* SPECS — always at the bottom */}
      <div className="mt-4 border-t border-border-main pt-3 flex flex-col gap-2">
        <div className="flex flex-col gap-1.5">
          <span className="font-mono text-[8px] uppercase tracking-widest text-text-dim">Specs</span>
          <div className="flex flex-wrap gap-1.5">
            {technical_level && (
              <span className="mono-tag border border-border-main px-2 py-0.5 text-text-dim uppercase">
                {technical_level}
              </span>
            )}
            {business_model && (
              <span className="mono-tag border border-border-main px-2 py-0.5 text-text-dim uppercase">
                {business_model}
              </span>
            )}
            {!technical_level && !business_model && (
              <span className="font-mono text-[9px] uppercase text-text-dim">METADATA_PENDING</span>
            )}
          </div>
        </div>

        {visibleTags.length > 0 && (
          <div className="flex flex-col gap-1.5">
            <span className="font-mono text-[8px] uppercase tracking-widest text-text-dim">Tags</span>
            <div className="flex flex-wrap gap-1">
              {visibleTags.map((tag) => (
                <span key={tag} className="mono-tag border border-border-main px-1.5 py-0.5 text-text-dim">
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
