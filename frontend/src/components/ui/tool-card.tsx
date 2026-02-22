import { ExternalLink, Terminal, Shield, Briefcase, Code, Database, Info } from "lucide-react";

interface ToolCardProps {
  id: string;
  name: string;
  short_description: string;
  main_categories: string[];
  technical_level?: string;
  business_model?: string;
  stack_detected?: string[];
  use_cases?: string[];
  isFeatured?: boolean;
  onClick?: () => void;
}

export function ToolCard({
  id,
  name,
  short_description,
  main_categories,
  technical_level,
  business_model,
  stack_detected,
  use_cases,
  isFeatured,
  onClick,
}: ToolCardProps) {
  return (
    <div
      onClick={onClick}
      className={`group relative flex cursor-pointer flex-col border-r border-b border-border-main bg-background p-8 transition-colors hover:z-10 hover:bg-surface-alt ${
        isFeatured ? "col-span-full md:col-span-8" : "col-span-full md:col-span-4"
      }`}
    >
      {/* FRAMING CORNERS (HOVER) */}
      <div className="pointer-events-none absolute -left-[1px] -top-[1px] h-3 w-3 border-l border-t border-accent opacity-0 transition-opacity group-hover:opacity-100" />
      <div className="pointer-events-none absolute -right-[1px] -bottom-[1px] h-3 w-3 border-r border-b border-accent opacity-0 transition-opacity group-hover:opacity-100" />

      <div className="mb-6 flex items-start justify-between">
        <div className="flex flex-wrap gap-2">
          {main_categories.map((cat) => (
            <span
              key={cat}
              className="mono-tag border border-accent/20 bg-accent-dim px-2 py-0.5 text-accent"
            >
              {cat}
            </span>
          ))}
        </div>
        <span className="font-mono text-[9px] text-text-dim uppercase tracking-widest">
          ID_REF: {id.slice(0, 8)}
        </span>
      </div>

      <div className={`${isFeatured ? "flex flex-col gap-8 md:flex-row" : "flex flex-col"}`}>
        <div className="flex-1">
          <h3 className="mb-3 text-2xl font-black tracking-tight text-white md:text-3xl">
            {name}
          </h3>
          <p className="mb-6 line-clamp-3 text-sm leading-relaxed text-text-dim">
            {short_description}
          </p>

          {use_cases && use_cases.length > 0 && (
            <ul className="mb-6 space-y-2">
              {use_cases.map((useCase, i) => (
                <li key={i} className="flex items-start gap-3 font-mono text-[11px] text-foreground">
                  <span className="text-accent">→</span> {useCase}
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className={`${isFeatured ? "w-full shrink-0 md:w-64" : "w-full"}`}>
          {/* TECHNICAL SPEC SHEET */}
          <div className="mb-6 border border-border-main bg-white/[0.02] p-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="flex flex-col gap-1">
                <span className="font-mono text-[8px] text-text-dim uppercase">Tech_Level</span>
                <span className="font-mono text-[10px] text-foreground uppercase">
                  {technical_level || "N/A"}
                </span>
              </div>
              <div className="flex flex-col gap-1">
                <span className="font-mono text-[8px] text-text-dim uppercase">Pricing</span>
                <span className="font-mono text-[10px] text-foreground uppercase">
                  {business_model || "N/A"}
                </span>
              </div>
              <div className="col-span-2 flex flex-col gap-1 border-t border-border-main pt-2">
                <span className="font-mono text-[8px] text-text-dim uppercase">Detected_Stack</span>
                <span className="font-mono text-[10px] text-foreground">
                  {stack_detected?.join(", ") || "DETECTION_PENDING"}
                </span>
              </div>
            </div>
          </div>
          
          <div className="flex flex-wrap gap-1.5">
            {stack_detected?.slice(0, 2).map((tag) => (
              <span key={tag} className="mono-tag border border-border-main px-1.5 py-0.5 text-text-dim">
                #{tag}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
