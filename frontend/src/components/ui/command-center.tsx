"use client";

import { useState, useEffect, useMemo } from "react";
import { ChevronDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { cn } from "@/lib/utils";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface CommandCenterProps {
  tools: any[];
  filters: {
    resource_type: string[];
    main_categories: string[];
    conf_score: boolean;
    needs_review: boolean;
  };
  onFilterChange: (filters: any) => void;
  onResourceAdded: () => void;
  onSearchResults?: (results: any[] | null) => void;
}

const RESOURCE_GROUPS = [
  { 
    id: "tools", 
    label: "TOOLS", 
    types: ["tool", "model", "api"],
    active: "border-[var(--nature-action)] bg-[var(--nature-action)]/10 text-[var(--nature-action)]", 
    hover: "hover:border-[var(--nature-action)]/60 hover:text-[var(--nature-action)] hover:bg-[var(--nature-action)]/5" 
  },
  { 
    id: "research", 
    label: "RESEARCH", 
    types: ["paper", "dataset"],
    active: "border-[var(--nature-science)] bg-[var(--nature-science)]/10 text-[var(--nature-science)]", 
    hover: "hover:border-[var(--nature-science)]/60 hover:text-[var(--nature-science)] hover:bg-[var(--nature-science)]/5" 
  },
  { 
    id: "knowledge", 
    label: "KNOWLEDGE", 
    types: ["article", "newsletter"],
    active: "border-[var(--nature-knowledge)] bg-[var(--nature-knowledge)]/10 text-[var(--nature-knowledge)]", 
    hover: "hover:border-[var(--nature-knowledge)]/60 hover:text-[var(--nature-knowledge)] hover:bg-[var(--nature-knowledge)]/5" 
  },
  { 
    id: "build", 
    label: "BUILD", 
    types: ["framework", "repo", "docs"],
    active: "border-[var(--nature-build)] bg-[var(--nature-build)]/10 text-[var(--nature-build)]", 
    hover: "hover:border-[var(--nature-build)]/60 hover:text-[var(--nature-build)] hover:bg-[var(--nature-build)]/5" 
  },
];

const ALL_CATEGORIES = [
  "agents", "automation", "text-generation", "image-generation", 
  "video-generation", "audio-voice", "developer-tools", "model-hosting-serving",
  "fine-tuning", "embeddings-vector-search", "evaluation-observability", "research"
];

const ALL_TYPES = ["tool", "model", "api", "framework", "paper", "article", "docs", "repo"];

export function CommandCenter({ tools, filters, onFilterChange, onResourceAdded, onSearchResults }: CommandCenterProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [inputValue, setInputValue] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  // Calculate dynamic counts
  const counts = useMemo(() => {
    const resourceCounts: Record<string, number> = {};
    const categoryCounts: Record<string, number> = {};

    tools.forEach(t => {
      // Type count
      resourceCounts[t.resource_type] = (resourceCounts[t.resource_type] || 0) + 1;
      
      // Category counts
      t.main_categories?.forEach((cat: string) => {
        categoryCounts[cat] = (categoryCounts[cat] || 0) + 1;
      });
    });

    return { resource: resourceCounts, category: categoryCounts };
  }, [tools]);

  const getGroupCount = (types: string[]) => {
    return types.reduce((acc, type) => acc + (counts.resource[type] || 0), 0);
  };
  
  // Suggestion State
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [suggestionIndex, setSuggestionIndex] = useState(0);
  const [suggestionType, setSuggestionType] = useState<'type' | 'cat' | null>(null);

  // Omnisearch & Suggestion Logic
  useEffect(() => {
    const input = inputValue.toLowerCase();
    
    // Suggestion logic
    const catMatch = input.match(/cat:([\w-]*)$/);
    const typeMatch = input.match(/type:([\w-]*)$/);

    if (catMatch) {
      const query = catMatch[1];
      const filtered = ALL_CATEGORIES.filter(c => c.startsWith(query));
      // Only show if not an exact single match (already complete)
      if (filtered.length === 1 && filtered[0] === query) {
        setSuggestions([]);
      } else {
        setSuggestions(filtered);
        setSuggestionType('cat');
        setSuggestionIndex(0);
      }
    } else if (typeMatch) {
      const query = typeMatch[1];
      const filtered = ALL_TYPES.filter(t => t.startsWith(query));
      // Only show if not an exact single match (already complete)
      if (filtered.length === 1 && filtered[0] === query) {
        setSuggestions([]);
      } else {
        setSuggestions(filtered);
        setSuggestionType('type');
        setSuggestionIndex(0);
      }
    } else {
      setSuggestions([]);
      setSuggestionType(null);
    }

    // Omnisearch Parsing logic (already exists...)
    const activeTypeMatch = input.match(/type:(\w+)/);
    const activeCatMatch = input.match(/cat:([\w-]+)/);
    
    // ... rest of filtering logic ...

    // If no predicates at all, we don't automatically clear (to avoid fighting manual clicks)
    // BUT if there WAS a predicate and now there isn't, we should reflect that.
    
    let nextResourceType = [...filters.resource_type];
    let nextCategories = [...filters.main_categories];
    let changed = false;

    // Handle Type Predicate
    if (typeMatch) {
      const typeMap: Record<string, string> = {
        'tool': 'tool', 'model': 'model', 'api': 'api', 'paper': 'paper', 
        'dataset': 'dataset', 'article': 'article', 'docs': 'docs', 'repo': 'repo'
      };
      const targetType = typeMap[typeMatch[1]];
      if (targetType && (filters.resource_type.length !== 1 || filters.resource_type[0] !== targetType)) {
        nextResourceType = [targetType];
        changed = true;
      }
    } else if (inputValue.includes("type:") === false && filters.resource_type.length > 0 && inputValue.length > 0) {
      // If user is typing but NO type: is found, we don't clear (might be manual)
    }

    // Handle Category Predicate
    if (catMatch) {
      const targetCat = catMatch[1];
      if (ALL_CATEGORIES.includes(targetCat) && (filters.main_categories.length !== 1 || filters.main_categories[0] !== targetCat)) {
        nextCategories = [targetCat];
        changed = true;
      }
    }

    // Special Case: Reset if input becomes empty and had predicates
    if (inputValue === "" && (filters.resource_type.length > 0 || filters.main_categories.length > 0)) {
       onFilterChange({ ...filters, resource_type: [], main_categories: [] });
    }

    if (changed) {
      onFilterChange({ ...filters, resource_type: nextResourceType, main_categories: nextCategories });
    }
  }, [inputValue]);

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

      if (!response.ok) {
        const data = await response.json();
        setStatusMessage(`ERROR> ${data.detail || "INGESTION_FAILED"}`);
        return;
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) return;

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split("\n");

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            try {
              const payload = JSON.parse(line.slice(6));
              const { step, detail, data, error } = payload;

              if (step === "COMPLETED") {
                setStatusMessage(`SUCCESS> RESOURCE_ID: ${data.resource_id.slice(0, 8)} // STATUS: ${data.status}`);
                setInputValue("");
                onResourceAdded();
              } else if (step === "FAILED") {
                setStatusMessage(`ERROR> ${detail} // ${error || ""}`);
              } else {
                setStatusMessage(`BUSY> [${step}] ${detail}...`);
              }
            } catch (e) {
              console.error("Error parsing stream chunk", e);
            }
          }
        }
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
            resource_type: filters.resource_type.length > 0 ? filters.resource_type : undefined,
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
    if (suggestions.length > 0) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        setSuggestionIndex(prev => (prev + 1) % suggestions.length);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        setSuggestionIndex(prev => (prev - 1 + suggestions.length) % suggestions.length);
      } else if (e.key === "Enter" || e.key === "Tab") {
        e.preventDefault();
        applySuggestion(suggestions[suggestionIndex]);
      } else if (e.key === "Escape") {
        setSuggestions([]);
      }
    } else if (e.key === "Enter" && !isLoading) {
      handleCommand();
    }
  };

  const applySuggestion = (suggestion: string) => {
    if (!suggestionType) return;
    const prefix = `${suggestionType}:`;
    const regex = new RegExp(`${prefix}[\\w-]*$`);
    setInputValue(prev => prev.replace(regex, `${prefix}${suggestion} `)); // Added trailing space
    setSuggestions([]);
  };

  const toggleCategory = (cat: string) => {
    onFilterChange({
      ...filters,
      main_categories: filters.main_categories.includes(cat) 
        ? filters.main_categories.filter(c => c !== cat) 
        : [...filters.main_categories, cat]
    });
  };

  const toggleResourceGroup = (types: string[]) => {
    // Check if the group is already fully selected
    const isGroupSelected = types.every(t => filters.resource_type.includes(t));
    
    if (isGroupSelected) {
      // Remove all types in the group
      onFilterChange({
        ...filters,
        resource_type: filters.resource_type.filter(t => !types.includes(t))
      });
    } else {
      // Add all types in the group (avoiding duplicates)
      const newTypes = [...new Set([...filters.resource_type, ...types])];
      onFilterChange({
        ...filters,
        resource_type: newTypes
      });
    }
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
          "pointer-events-none absolute top-0 left-0 h-[1px] w-full transition-all duration-500",
          (inputValue.includes("type:") || inputValue.includes("cat:")) ? "bg-cyan-400 shadow-[0_0_10px_#22d3ee]" : "bg-accent/40",
          (isLoading || inputValue.length > 0) ? "animate-[scan_3s_linear_infinite] scale-x-100" : "scale-x-0 group-focus-within:scale-x-100"
        )} />

        {/* SUGGESTIONS OVERLAY */}
        {suggestions.length > 0 && (
          <div className="absolute left-0 top-full z-50 mt-1 w-full border border-border-main bg-surface-alt shadow-2xl animate-in fade-in slide-in-from-top-1 duration-200">
            <div className="flex flex-col">
              {suggestions.map((s, i) => (
                <button
                  key={s}
                  onClick={() => applySuggestion(s)}
                  onMouseEnter={() => setSuggestionIndex(i)}
                  className={cn(
                    "flex items-center gap-3 px-4 py-2 text-left font-mono text-[10px] uppercase transition-colors border-l-2",
                    i === suggestionIndex 
                      ? "bg-accent/10 border-accent text-accent" 
                      : "bg-transparent border-transparent text-text-dim hover:text-white"
                  )}
                >
                  <span>&gt;</span> {s.replace('-', '_')}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* STATUS FEEDBACK MESSAGE */}
      {statusMessage && (
        <div className="w-full font-mono text-[10px] text-accent animate-in fade-in slide-in-from-left-2">
          {statusMessage}
        </div>
      )}

      {/* PARAMETER RAIL */}
      <div className="flex w-full items-center gap-1.5 overflow-x-auto scrollbar-none pb-2">
        <span className="shrink-0 font-mono text-[10px] text-text-dim mr-1 whitespace-nowrap">SCAN_MODE &gt;</span>
        
        {/* ALL_RESOURCES BUTTON */}
        <button 
          onClick={() => onFilterChange({ ...filters, resource_type: [] })}
          className={cn(
            "h-7 px-3 font-mono text-[10px] transition-all duration-200 border uppercase flex items-center gap-2 whitespace-nowrap",
            filters.resource_type.length === 0 
              ? "border-accent bg-accent-dim text-accent" 
              : "border-transparent text-text-dim hover:text-white hover:border-white/20 hover:bg-white/5"
          )}
        >
          <span>ALL_RESOURCES</span>
          <span className="opacity-50 font-bold">[{tools.length}]</span>
        </button>

        {/* DYNAMIC RESOURCE GROUP BUTTONS */}
        {RESOURCE_GROUPS.map((group) => {
          const count = getGroupCount(group.types);
          return (
            <button 
              key={group.id}
              onClick={() => toggleResourceGroup(group.types)}
              className={cn(
                "h-7 px-3 font-mono text-[10px] transition-all duration-200 border uppercase flex items-center gap-2 whitespace-nowrap",
                group.types.every(t => filters.resource_type.includes(t))
                  ? group.active
                  : `border-transparent text-text-dim ${group.hover}`
              )}
            >
              <span>{group.label}</span>
              <span className="opacity-50">[{count}]</span>
            </button>
          );
        })}

        <div className="mx-2 h-5 w-[1px] shrink-0 bg-border-subtle" />

        {/* PARAMETERS_EXTENDED BUTTON */}
        <button 
          onClick={() => setIsExpanded(!isExpanded)}
          className={cn(
            "h-7 px-3 font-mono text-[10px] transition-all duration-200 border uppercase flex items-center gap-2 whitespace-nowrap",
            isExpanded 
              ? "border-accent bg-accent-dim text-accent" 
              : "border-transparent text-text-dim hover:text-white hover:border-white/20 hover:bg-white/5"
          )}
        >
          PARAMETERS_EXTENDED
          <ChevronDown className={cn("h-3 w-3 transition-transform duration-300", isExpanded && "rotate-180")} />
        </button>
      </div>

      {/* CALIBRATION PANEL (EXPANDABLE) */}
      {isExpanded && (
        <div className="grid w-full grid-cols-1 gap-12 border border-border-main bg-surface p-8 sm:grid-cols-[160px_1fr_180px] animate-in fade-in slide-in-from-top-2 duration-200">
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Sub_Resource_Type</span>
            <div className="flex flex-col gap-3 font-mono text-[10px] text-text-dim">
              {[
                {id: "model", label: "AI_MODEL"},
                {id: "api", label: "INTERFACE_API"},
                {id: "framework", label: "FRAMEWORK"},
                {id: "dataset", label: "DATASET"},
                {id: "repo", label: "REPOSITORY"},
                {id: "article", label: "ARTICLE"},
              ].map(type => (
                <div key={type.id} className="flex items-center space-x-2">
                  <Checkbox 
                    id={type.id} 
                    checked={filters.resource_type.includes(type.id)} 
                    onCheckedChange={() => toggleResourceType(type.id)} 
                  />
                  <label htmlFor={type.id} className="cursor-pointer hover:text-foreground uppercase">
                    {type.label} ({counts.resource[type.id] || 0})
                  </label>
                </div>
              ))}
            </div>
          </div>
          
          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">Main_Categories</span>
            <div className="grid grid-cols-2 gap-x-4 gap-y-3 font-mono text-[10px] text-text-dim">
              {ALL_CATEGORIES.map(cat => (
                <div key={cat} className="flex items-center space-x-2">
                  <Checkbox 
                    id={cat} 
                    checked={filters.main_categories.includes(cat)}
                    onCheckedChange={() => toggleCategory(cat)}
                  />
                  <label htmlFor={cat} className="cursor-pointer hover:text-foreground uppercase">
                    {cat.replace('-', '_')} ({counts.category[cat] || 0})
                  </label>
                </div>
              ))}
            </div>
          </div>

          <div className="flex flex-col gap-4">
            <span className="font-mono text-[10px] text-accent uppercase tracking-tighter">System_Flags</span>
            <div className="flex flex-col gap-3 font-mono text-[10px]">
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
