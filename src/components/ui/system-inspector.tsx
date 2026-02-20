"use client";

import { useEffect, useState } from "react";
import { X, ExternalLink, Shield, Code, Database, Info, Activity } from "lucide-react";

interface SystemInspectorProps {
  tool: any | null;
  onClose: () => void;
}

export function SystemInspector({ tool, onClose }: SystemInspectorProps) {
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    if (tool) {
      setIsOpen(true);
    } else {
      setIsOpen(false);
    }
  }, [tool]);

  if (!tool) return null;

  return (
    <>
      {/* OVERLAY */}
      <div 
        className={`fixed inset-0 z-[60] bg-black/40 transition-opacity duration-300 ${isOpen ? 'opacity-100' : 'pointer-events-none opacity-0'}`}
        onClick={() => {
          setIsOpen(false);
          setTimeout(onClose, 300);
        }}
      />
      
      {/* SIDE PANEL */}
      <aside 
        className={`fixed right-0 top-0 z-[70] h-full w-full border-l border-border-main bg-surface transition-transform duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] sm:w-[450px] ${
          isOpen ? 'translate-x-0' : 'translate-x-full'
        }`}
      >
        <div className="flex h-14 items-center justify-between border-b border-border-main px-6">
          <div className="font-mono text-[10px] tracking-widest text-accent uppercase">
            SYSTEM_INSPECTOR_v3 // ANALYSIS_MODE
          </div>
          <button 
            onClick={() => {
              setIsOpen(false);
              setTimeout(onClose, 300);
            }}
            className="flex items-center gap-2 font-mono text-[10px] text-text-dim hover:text-white transition-colors"
          >
            [ESC] <X className="h-4 w-4" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-8 custom-scrollbar">
          <section className="mb-12">
            <span className="mono-tag mb-4 inline-block border border-accent/20 bg-accent-dim px-2 py-0.5 text-accent">
              METADATA_ANALYSIS
            </span>
            <h1 className="mb-4 text-4xl font-black tracking-tighter text-white">
              {tool.name}
            </h1>
            
            <div className="mb-8 border border-border-main bg-surface-alt p-6">
              <span className="mb-2 block font-mono text-[10px] text-text-dim uppercase">
                INTERNAL_CONFIDENCE_SCORE
              </span>
              <div className="font-mono text-3xl font-bold text-accent">
                {tool.confidence_score || "0.9824"}
              </div>
            </div>

            <p className="text-base leading-relaxed text-text-dim">
              {tool.long_description || tool.short_description}
            </p>
          </section>

          <section className="mb-12">
            <span className="mb-4 block font-mono text-[10px] text-accent uppercase tracking-tighter">
              TECHNICAL_SPEC_SHEET
            </span>
            <div className="grid grid-cols-1 gap-6 border border-border-main p-6">
              <div className="flex flex-col gap-1">
                <span className="font-mono text-[9px] text-text-dim uppercase">Resource_Type</span>
                <span className="font-mono text-sm text-foreground uppercase">
                  {tool.main_categories?.[0] || "GENERAL_TOOL"}
                </span>
              </div>
              <div className="flex flex-col gap-1">
                <span className="font-mono text-[9px] text-text-dim uppercase">Implementation_Status</span>
                <span className="font-mono text-sm text-foreground uppercase">
                  {tool.review_status || "AUTO_PUBLISHED"}
                </span>
              </div>
              <div className="flex flex-col gap-1">
                <span className="font-mono text-[9px] text-text-dim uppercase">Detected_Architecture</span>
                <span className="font-mono text-sm text-foreground">
                  {tool.stack_detected?.join(", ") || "N/A"}
                </span>
              </div>
            </div>
          </section>

          <section className="mb-12">
            <span className="mb-4 block font-mono text-[10px] text-accent uppercase tracking-tighter">
              ACTIONS_AND_UPSTREAM
            </span>
            <div className="flex flex-col gap-4">
              <a 
                href={tool.canonical_url || "#"} 
                target="_blank" 
                rel="noopener noreferrer"
                className="flex w-full items-center justify-center gap-2 bg-accent py-4 font-mono text-sm font-black uppercase text-black transition-opacity hover:opacity-90"
              >
                VISIT_CANONICAL_SOURCE <ExternalLink className="h-4 w-4" />
              </a>
              <button className="flex w-full items-center justify-center gap-2 border border-border-main py-4 font-mono text-sm font-black uppercase text-white transition-colors hover:border-accent hover:text-accent">
                EDIT_METADATA_STREAM
              </button>
            </div>
          </section>
        </div>

        <div className="border-t border-border-main p-6 bg-black/40">
           <div className="flex items-center gap-4 font-mono text-[9px] text-text-dim">
              <div className="flex items-center gap-2">
                <Activity className="h-3 w-3 text-accent" />
                SYSTEM_OK
              </div>
              <div>ID_TOKEN: {tool.id.slice(0, 12)}</div>
           </div>
        </div>
      </aside>

      <style jsx>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: var(--border);
        }
      `}</style>
    </>
  );
}
