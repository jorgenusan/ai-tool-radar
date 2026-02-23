"use client";

import { X, ExternalLink, Activity } from "lucide-react";
import { 
  Sheet, 
  SheetContent, 
  SheetHeader, 
  SheetTitle,
  SheetDescription 
} from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";

interface SystemInspectorProps {
  tool: any | null;
  onClose: () => void;
}

export function SystemInspector({ tool, onClose }: SystemInspectorProps) {
  if (!tool) return null;

  return (
    <Sheet open={!!tool} onOpenChange={(open) => !open && onClose()}>
      <SheetContent 
        side="right" 
        className="w-full sm:max-w-[450px] p-0 border-l border-border-main bg-surface flex flex-col gap-0 rounded-none overflow-hidden"
        showCloseButton={false}
      >
        <SheetHeader className="h-14 flex flex-row items-center justify-between border-b border-border-main px-6 py-0 space-y-0 shrink-0">
          <SheetTitle className="font-mono text-[10px] tracking-widest text-accent uppercase font-normal">
            SYSTEM_INSPECTOR_v3 // ANALYSIS_MODE
          </SheetTitle>
          <button 
            onClick={onClose}
            className="flex items-center gap-2 font-mono text-[10px] text-text-dim hover:text-white transition-colors"
          >
            [ESC] <X className="h-4 w-4" />
          </button>
        </SheetHeader>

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

            <SheetDescription className="text-base leading-relaxed text-text-dim">
              {tool.long_description || tool.short_description}
            </SheetDescription>
          </section>

          <section className="mb-12">
            <span className="mb-4 block font-mono text-[10px] text-accent uppercase tracking-tighter">
              TECHNICAL_SPEC_SHEET
            </span>
            <div className="grid grid-cols-1 gap-6 border border-border-main p-6">
              <div className="flex flex-col gap-1">
                <span className="font-mono text-[9px] text-text-dim uppercase">Resource_Type</span>
                <span className="font-mono text-sm text-foreground uppercase">
                  {tool.resource_type || "GENERAL_TOOL"}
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
              <Button 
                asChild
                className="w-full h-14 font-mono text-sm font-black uppercase text-black"
              >
                <a 
                  href={tool.canonical_url || "#"} 
                  target="_blank" 
                  rel="noopener noreferrer"
                >
                  VISIT_CANONICAL_SOURCE <ExternalLink className="h-4 w-4" />
                </a>
              </Button>
              <Button 
                variant="outline"
                className="w-full h-14 font-mono text-sm font-black uppercase border-border-main hover:border-accent hover:bg-accent hover:text-black"
              >
                EDIT_METADATA_STREAM
              </Button>
            </div>
          </section>
        </div>

        <div className="border-t border-border-main p-6 bg-black/40 shrink-0">
           <div className="flex items-center gap-4 font-mono text-[9px] text-text-dim">
              <div className="flex items-center gap-2">
                <Activity className="h-3 w-3 text-accent" />
                SYSTEM_OK
              </div>
              <div>ID_TOKEN: {tool.id.slice(0, 12)}</div>
           </div>
        </div>
      </SheetContent>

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
    </Sheet>
  );
}
