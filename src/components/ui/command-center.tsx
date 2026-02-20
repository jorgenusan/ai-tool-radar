"use client";

import { useState } from "react";
import { Search, ChevronDown, Monitor, Cpu, Settings } from "lucide-react";

export function CommandCenter() {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <section className="mx-auto flex w-full max-width-[900px] flex-col items-center gap-6 px-6 py-12">
      {/* UNIVERSAL INPUT */}
      <div className="group relative w-full border border-border-main bg-surface-alt transition-colors focus-within:border-accent">
        <div className="absolute left-4 top-1/2 -translate-y-1/2 font-mono text-sm font-bold text-accent">
          SYS.EXE&gt;
        </div>
        <input
          type="text"
          placeholder="PASTE_URL, ASK_OR_FILTER..."
          className="w-full bg-transparent px-20 py-4 font-mono text-base text-foreground outline-none placeholder:text-text-dim"
        />
        <div className="absolute right-4 top-1/2 flex -translate-y-1/2 items-center gap-2 font-mono text-[10px] text-text-dim">
          <kbd className="border border-border-main px-1">CTRL</kbd>
          <span>+</span>
          <kbd className="border border-border-main px-1">K</kbd>
        </div>
        
        {/* SCAN LINE ANIMATION (FOCUSED) */}
        <div className="pointer-events-none absolute top-0 left-0 h-[1px] w-full scale-x-0 bg-accent/40 transition-transform duration-500 group-focus-within:animate-[scan_3s_linear_infinite] group-focus-within:scale-x-100" />
      </div>

      {/* PARAMETER RAIL */}
      <div className="flex w-full items-center gap-3 overflow-x-auto pb-2 scrollbar-none">
        <span className="shrink-0 font-mono text-[10px] text-text-dim">QUICK_FILTERS &gt;</span>
        <button className="mono-tag border border-accent bg-accent-dim px-2 py-1 text-accent transition-colors hover:bg-accent/20">
          ALL_ITEMS
        </button>
        <button className="mono-tag border border-border-main px-2 py-1 text-text-dim transition-colors hover:border-border-hover hover:text-foreground">
          [AGENTS]
        </button>
        <button className="mono-tag border border-border-main px-2 py-1 text-text-dim transition-colors hover:border-border-hover hover:text-foreground">
          [MODELS]
        </button>
        <button className="mono-tag border border-border-main px-2 py-1 text-text-dim transition-colors hover:border-border-hover hover:text-foreground">
          [AUTOMATION]
        </button>
        <button className="mono-tag border border-border-main px-2 py-1 text-text-dim transition-colors hover:border-border-hover hover:text-foreground">
          [INFRA]
        </button>
        <div className="h-4 w-[1px] shrink-0 bg-border-main" />
        <button 
          onClick={() => setIsExpanded(!isExpanded)}
          className={`mono-tag flex items-center gap-1 border px-2 py-1 transition-colors ${
            isExpanded ? 'border-accent text-accent' : 'border-border-main text-text-dim hover:text-accent hover:border-accent'
          }`}
        >
          [ALL_PARAMETERS]
          <ChevronDown className={`h-3 w-3 transition-transform ${isExpanded ? 'rotate-180' : ''}`} />
        </button>
      </div>

      {/* CALIBRATION PANEL (EXPANDABLE) */}
      {isExpanded && (
        <div className="grid w-full grid-cols-1 gap-8 border border-border-main bg-surface p-6 sm:grid-cols-3 animate-in fade-in slide-in-from-top-2 duration-200">
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Resource_Type</span>
            <div className="flex flex-col gap-2 font-mono text-xs text-text-dim">
              <label className="flex items-center gap-2 cursor-pointer hover:text-foreground">
                <input type="checkbox" className="accent-accent" /> [ ] TOOL
              </label>
              <label className="flex items-center gap-2 cursor-pointer hover:text-foreground">
                <input type="checkbox" className="accent-accent" /> [ ] MODEL
              </label>
              <label className="flex items-center gap-2 cursor-pointer hover:text-foreground">
                <input type="checkbox" className="accent-accent" /> [ ] API
              </label>
            </div>
          </div>
          
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Main_Categories</span>
            <div className="grid grid-cols-2 gap-x-4 gap-y-2 font-mono text-[10px] text-text-dim">
              <label className="flex items-center gap-2 cursor-pointer hover:text-foreground">
                <input type="checkbox" className="accent-accent" /> AGENTS
              </label>
              <label className="flex items-center gap-2 cursor-pointer hover:text-foreground">
                <input type="checkbox" className="accent-accent" /> AUTOMATION
              </label>
              <label className="flex items-center gap-2 cursor-pointer hover:text-foreground">
                <input type="checkbox" className="accent-accent" /> TEXT_GEN
              </label>
              <label className="flex items-center gap-2 cursor-pointer hover:text-foreground">
                <input type="checkbox" className="accent-accent" /> INFRA
              </label>
            </div>
          </div>

          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">System_Flags</span>
            <div className="flex flex-col gap-2 font-mono text-xs">
              <label className="flex items-center gap-2 cursor-pointer text-yellow-500 hover:brightness-110">
                <input type="checkbox" className="accent-yellow-500" /> NEEDS_REVIEW
              </label>
              <label className="flex items-center gap-2 cursor-pointer text-accent hover:brightness-110">
                <input type="checkbox" className="accent-accent" /> CONF_SCORE &gt; 0.9
              </label>
              <label className="flex items-center gap-2 cursor-pointer text-foreground hover:text-white">
                <input type="checkbox" className="accent-white" /> OPEN_SOURCE
              </label>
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
