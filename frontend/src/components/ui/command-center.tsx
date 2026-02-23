"use client";

import { useState } from "react";
import { ChevronDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { cn } from "@/lib/utils";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface CommandCenterProps {
  filters: {
    resource_type: string[];
    main_categories: string[];
    conf_score: boolean;
    needs_review: boolean;
  };
  onFilterChange: (filters: any) => void;
  availableCategories: string[];
  onResourceAdded: () => void;
  onSearchResults?: (results: any[] | null) => void;
}

export function CommandCenter({ filters, onFilterChange, availableCategories, onResourceAdded, onSearchResults }: CommandCenterProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [inputValue, setInputValue] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const isUrl = (str: string) => {
    const pattern = /^(https?:\/\/)?([\da-z.-]+)\.([a-z.]{2,6})([\/\w .-]*)*\/?$/;
    return pattern.test(str.trim());
  };

  const handleCommand = async () => {
    const input = inputValue.trim();
    if (!input) {
      if (onSearchResults) onSearchResults(null);
      return;
    }

    setIsLoading(true);
    
    if (isUrl(input)) {
      await executeIngest(input);
    } else {
      await executeChat(input);
    }
    
    setIsLoading(false);
  };

  const executeIngest = async (url: string) => {
    setStatusMessage("BUSY> INITIALIZING_INGESTION_SEQUENCE...");
    try {
      const response = await fetch(`${API_BASE_URL}/v1/ingest`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });

      const data = await response.json();
      if (response.ok) {
        setStatusMessage(`SUCCESS> RESOURCE_ID: ${data.resource_id.slice(0, 8)} // STATUS: ${data.status}`);
        setInputValue("");
        onResourceAdded();
      } else {
        setStatusMessage(`ERROR> ${data.detail || "INGESTION_FAILED"}`);
      }
    } catch (error) {
      setStatusMessage("ERROR> CONNECTION_FAILED_TO_BACKEND");
    } finally {
      setTimeout(() => setStatusMessage(null), 8000);
    }
  };

  const executeChat = async (query: string) => {
    setStatusMessage("BUSY> ANALYZING_QUERY_IN_INDEX...");
    try {
      const response = await fetch(`${API_BASE_URL}/v1/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ 
          query,
          filters: {
            main_categories: filters.main_categories.length > 0 ? filters.main_categories : undefined,
          },
          limit: 10
        }),
      });

      const data = await response.json();
      if (response.ok) {
        setStatusMessage(`SUCCESS> ${data.results.length} MATCHES_FOUND. RESPONSE_READY.`);
        if (onSearchResults) {
          onSearchResults(data.results);
        }
      } else {
        setStatusMessage(`ERROR> ${data.detail || "CHAT_FAILED"}`);
      }
    } catch (error) {
      setStatusMessage("ERROR> CONNECTION_FAILED_TO_BACKEND");
    } finally {
      setTimeout(() => setStatusMessage(null), 8000);
    }
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !isLoading) {
      handleCommand();
    }
  };

  const toggleCategory = (cat: string) => {
    onFilterChange({
      ...filters,
      main_categories: filters.main_categories.includes(cat) 
        ? filters.main_categories.filter(c => c !== cat) 
        : [...filters.main_categories, cat]
    });
  };

  const toggleResourceType = (type: string) => {
    onFilterChange({
      ...filters,
      resource_type: filters.resource_type.includes(type)
        ? filters.resource_type.filter(t => t !== type)
        : [...filters.resource_type, type]
    });
  };

  return (
    <section className="mx-auto flex w-full max-w-[900px] flex-col items-center gap-6 px-6 py-12">
      {/* UNIVERSAL INPUT */}
      <div className={cn(
        "group relative w-full border border-border-main bg-surface-alt transition-colors",
        isLoading ? "border-accent shadow-[0_0_20px_rgba(255,93,34,0.1)]" : "focus-within:border-accent"
      )}>
        <div className="absolute left-4 top-1/2 -translate-y-1/2 font-mono text-sm font-bold text-accent">
          {isLoading ? "BUSY > " : "SYS.EXE > "}
        </div>
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={onKeyDown}
          disabled={isLoading}
          placeholder={isLoading ? "COMMUNICATING_WITH_SERVER..." : "PASTE_URL, ASK_OR_FILTER..."}
          className="w-full bg-transparent pl-[100px] pr-36 py-4 font-mono text-base text-foreground outline-none placeholder:text-text-dim disabled:opacity-50"
        />
        <div className="absolute right-0 top-0 bottom-0 flex items-center px-4 bg-surface-alt z-10">
          {inputValue.trim().length > 0 && !isLoading && (
            <Button 
              size="xs"
              onClick={handleCommand}
              className="h-8 border border-accent bg-accent-dim px-3 font-mono text-[10px] font-bold text-accent hover:bg-accent hover:text-black transition-all animate-in fade-in zoom-in-95 duration-200"
            >
              RUN_EXECUTION [ENTER]
            </Button>
          )}
        </div>
        
        {/* SCAN LINE ANIMATION (FOCUSED OR LOADING) */}
        <div className={cn(
          "pointer-events-none absolute top-0 left-0 h-[1px] w-full bg-accent/40 transition-transform duration-500",
          (isLoading || inputValue.length > 0) ? "animate-[scan_3s_linear_infinite] scale-x-100" : "scale-x-0 group-focus-within:scale-x-100"
        )} />
      </div>

      {/* STATUS FEEDBACK MESSAGE */}
      {statusMessage && (
        <div className="w-full font-mono text-[10px] text-accent animate-in fade-in slide-in-from-left-2">
          {statusMessage}
        </div>
      )}

      {/* PARAMETER RAIL */}
      <div className="flex w-full items-center gap-3">
        <span className="shrink-0 font-mono text-[10px] text-text-dim">QUICK_FILTERS &gt;</span>
        <Button 
          variant="outline" 
          size="xs" 
          className={cn(
            "font-mono transition-colors",
            filters.main_categories.length === 0 
              ? "border-accent bg-accent-dim text-accent hover:text-white" 
              : "text-text-dim hover:text-white"
          )}
          onClick={() => onFilterChange({ ...filters, main_categories: [] })}
        >
          ALL_ITEMS
        </Button>
        {availableCategories.map((cat) => (
          <Button 
            key={cat}
            variant="outline" 
            size="xs" 
            onClick={() => toggleCategory(cat)}
            className={cn(
              "font-mono transition-colors uppercase",
              filters.main_categories.includes(cat) 
                ? "border-accent bg-accent-dim text-accent hover:text-white" 
                : "text-text-dim hover:text-white"
            )}
          >
            [{cat.replace('-', '_')}]
          </Button>
        ))}
        <div className="h-4 w-[1px] shrink-0 bg-border-main mx-1" />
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
        <div className="grid w-full grid-cols-1 gap-12 border border-border-main bg-surface p-8 sm:grid-cols-[160px_1fr_180px] animate-in fade-in slide-in-from-top-2 duration-200">
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Resource_Type</span>
            <div className="flex flex-col gap-3 font-mono text-xs text-text-dim">
              <div className="flex items-center space-x-2">
                <Checkbox 
                  id="tool" 
                  checked={filters.resource_type.includes("tool")} 
                  onCheckedChange={() => toggleResourceType("tool")} 
                />
                <label htmlFor="tool" className="cursor-pointer hover:text-foreground">TOOL</label>
              </div>
              <div className="flex items-center space-x-2">
                <Checkbox 
                  id="model" 
                  checked={filters.resource_type.includes("model")} 
                  onCheckedChange={() => toggleResourceType("model")} 
                />
                <label htmlFor="model" className="cursor-pointer hover:text-foreground">MODEL</label>
              </div>
              <div className="flex items-center space-x-2">
                <Checkbox 
                  id="api" 
                  checked={filters.resource_type.includes("api")} 
                  onCheckedChange={() => toggleResourceType("api")} 
                />
                <label htmlFor="api" className="cursor-pointer hover:text-foreground">API</label>
              </div>
            </div>
          </div>
          
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Main_Categories</span>
            <div className="grid grid-cols-2 gap-x-4 gap-y-3 font-mono text-[10px] text-text-dim">
              {["agents", "automation", "text-generation", "infra-deployment"].map(cat => (
                <div key={cat} className="flex items-center space-x-2">
                  <Checkbox 
                    id={cat} 
                    checked={filters.main_categories.includes(cat)}
                    onCheckedChange={() => toggleCategory(cat)}
                  />
                  <label htmlFor={cat} className="cursor-pointer hover:text-foreground uppercase">{cat.replace('-', '_')}</label>
                </div>
              ))}
            </div>
          </div>

          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">System_Flags</span>
            <div className="flex flex-col gap-3 font-mono text-xs">
              <div className="flex items-center space-x-2 text-yellow-500">
                <Checkbox 
                  id="review" 
                  className="border-yellow-500/50 data-[state=checked]:bg-yellow-500 data-[state=checked]:text-black"
                  checked={filters.needs_review}
                  onCheckedChange={(checked) => onFilterChange({ ...filters, needs_review: !!checked })}
                />
                <label htmlFor="review" className="cursor-pointer hover:brightness-110">NEEDS_REVIEW</label>
              </div>
              <div className="flex items-center space-x-2 text-accent">
                <Checkbox 
                  id="conf" 
                  className="border-accent/50"
                  checked={filters.conf_score}
                  onCheckedChange={(checked) => onFilterChange({ ...filters, conf_score: !!checked })}
                />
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
