"use client";

import { useState } from "react";
import { ChevronDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { cn } from "@/lib/utils";

export function CommandCenter() {
  const [isExpanded, setIsExpanded] = useState(false);
  const [inputValue, setInputValue] = useState("");
  const [isIngesting, setIsIngesting] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const handleIngest = async () => {
    if (!inputValue.startsWith("http")) return;

    setIsIngesting(true);
    setStatusMessage("INITIALIZING_INGESTION_SEQUENCE...");

    try {
      const response = await fetch(process.env.NEXT_PUBLIC_N8N_INGESTION_WEBHOOK_URL || "", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: inputValue }),
      });

      if (response.ok) {
        setStatusMessage("INGESTION_SUCCESS // SIGNAL_SENT_TO_N8N");
        setInputValue("");
      } else {
        setStatusMessage("INGESTION_ERROR // HTTP_STATUS_" + response.status);
      }
    } catch (error) {
      setStatusMessage("INGESTION_ERROR // CONNECTION_FAILED");
    } finally {
      setIsIngesting(false);
      setTimeout(() => setStatusMessage(null), 5000);
    }
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      handleIngest();
    }
  };

  return (
    <section className="mx-auto flex w-full max-w-[900px] flex-col items-center gap-6 px-6 py-12">
      {/* UNIVERSAL INPUT */}
      <div className={cn(
        "group relative w-full border border-border-main bg-surface-alt transition-colors",
        isIngesting ? "border-accent shadow-[0_0_20px_rgba(255,93,34,0.1)]" : "focus-within:border-accent"
      )}>
        <div className="absolute left-4 top-1/2 -translate-y-1/2 font-mono text-sm font-bold text-accent">
          {isIngesting ? "BUSY>" : "SYS.EXE>"}
        </div>
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={onKeyDown}
          disabled={isIngesting}
          placeholder={isIngesting ? "SCANNING_SOURCE..." : "PASTE_URL, ASK_OR_FILTER..."}
          className="w-full bg-transparent px-20 py-4 font-mono text-base text-foreground outline-none placeholder:text-text-dim disabled:opacity-50"
        />
        <div className="absolute right-4 top-1/2 flex -translate-y-1/2 items-center gap-2 font-mono text-[10px] text-text-dim">
          <kbd className="border border-border-main px-1">CTRL</kbd>
          <span>+</span>
          <kbd className="border border-border-main px-1">K</kbd>
        </div>
        
        {/* SCAN LINE ANIMATION (FOCUSED OR INGESTING) */}
        <div className={cn(
          "pointer-events-none absolute top-0 left-0 h-[1px] w-full bg-accent/40 transition-transform duration-500",
          (isIngesting || inputValue.length > 0) ? "animate-[scan_3s_linear_infinite] scale-x-100" : "scale-x-0 group-focus-within:scale-x-100"
        )} />
      </div>

      {/* STATUS FEEDBACK MESSAGE */}
      {statusMessage && (
        <div className="w-full font-mono text-[10px] text-accent animate-in fade-in slide-in-from-left-2">
          {statusMessage}
        </div>
      )}

      {/* PARAMETER RAIL */}
      <div className="flex w-full items-center gap-3 overflow-x-auto pb-2 scrollbar-none">
        <span className="shrink-0 font-mono text-[10px] text-text-dim">QUICK_FILTERS &gt;</span>
        <Button 
          variant="outline" 
          size="xs" 
          className="border-accent bg-accent-dim font-mono text-accent hover:bg-accent/20"
        >
          ALL_ITEMS
        </Button>
        <Button variant="outline" size="xs" className="font-mono text-text-dim">
          [AGENTS]
        </Button>
        <Button variant="outline" size="xs" className="font-mono text-text-dim">
          [MODELS]
        </Button>
        <Button variant="outline" size="xs" className="font-mono text-text-dim">
          [AUTOMATION]
        </Button>
        <Button variant="outline" size="xs" className="font-mono text-text-dim">
          [INFRA]
        </Button>
        <div className="h-4 w-[1px] shrink-0 bg-border-main" />
        <Button 
          variant="outline" 
          size="xs"
          onClick={() => setIsExpanded(!isExpanded)}
          className={cn(
            "font-mono transition-colors",
            isExpanded ? 'border-accent text-accent' : 'text-text-dim'
          )}
        >
          [ALL_PARAMETERS]
          <ChevronDown className={cn("h-3 w-3 transition-transform", isExpanded && "rotate-180")} />
        </Button>
      </div>

      {/* CALIBRATION PANEL (EXPANDABLE) */}
      {isExpanded && (
        <div className="grid w-full grid-cols-1 gap-8 border border-border-main bg-surface p-6 sm:grid-cols-3 animate-in fade-in slide-in-from-top-2 duration-200">
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Resource_Type</span>
            <div className="flex flex-col gap-3 font-mono text-xs text-text-dim">
              <div className="flex items-center space-x-2">
                <Checkbox id="tool" defaultChecked />
                <label htmlFor="tool" className="cursor-pointer hover:text-foreground">TOOL</label>
              </div>
              <div className="flex items-center space-x-2">
                <Checkbox id="model" />
                <label htmlFor="model" className="cursor-pointer hover:text-foreground">MODEL</label>
              </div>
              <div className="flex items-center space-x-2">
                <Checkbox id="api" />
                <label htmlFor="api" className="cursor-pointer hover:text-foreground">API</label>
              </div>
            </div>
          </div>
          
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Main_Categories</span>
            <div className="grid grid-cols-2 gap-x-4 gap-y-3 font-mono text-[10px] text-text-dim">
              <div className="flex items-center space-x-2">
                <Checkbox id="agents" />
                <label htmlFor="agents" className="cursor-pointer hover:text-foreground">AGENTS</label>
              </div>
              <div className="flex items-center space-x-2">
                <Checkbox id="automation" />
                <label htmlFor="automation" className="cursor-pointer hover:text-foreground">AUTOMATION</label>
              </div>
              <div className="flex items-center space-x-2">
                <Checkbox id="textgen" />
                <label htmlFor="textgen" className="cursor-pointer hover:text-foreground">TEXT_GEN</label>
              </div>
              <div className="flex items-center space-x-2">
                <Checkbox id="infra" />
                <label htmlFor="infra" className="cursor-pointer hover:text-foreground">INFRA</label>
              </div>
            </div>
          </div>

          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">System_Flags</span>
            <div className="flex flex-col gap-3 font-mono text-xs">
              <div className="flex items-center space-x-2 text-yellow-500">
                <Checkbox id="review" className="border-yellow-500/50 data-[state=checked]:bg-yellow-500 data-[state=checked]:text-black" />
                <label htmlFor="review" className="cursor-pointer hover:brightness-110">NEEDS_REVIEW</label>
              </div>
              <div className="flex items-center space-x-2 text-accent">
                <Checkbox id="conf" className="border-accent/50" />
                <label htmlFor="conf" className="cursor-pointer hover:brightness-110">CONF_SCORE &gt; 0.9</label>
              </div>
              <div className="flex items-center space-x-2 text-foreground">
                <Checkbox id="os" className="border-foreground/50 data-[state=checked]:bg-foreground data-[state=checked]:text-black" />
                <label htmlFor="os" className="cursor-pointer hover:text-white">OPEN_SOURCE</label>
              </div>
            </div>
          </div>
        </div>
      )}

      <style jsx global>{`
        @keyframes scan {
          0% { transform: translateY(0); }
          100% { transform: translateY(54px); }
        }
      `}</style>
    </section>
  );
}
