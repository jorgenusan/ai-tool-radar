"use client";

import { useEffect, useState } from "react";
import { ClientToolList as ToolList } from "./client-tool-list";
import { getTools } from "@/lib/supabase/tools";
import { CommandCenter } from "@/components/ui/command-center";
import { Tool } from "@/types/database";

export default function Home() {
  const [tools, setTools] = useState<Tool[]>([]);
  const [topCategories, setTopCategories] = useState<string[]>([]);
  const [searchResults, setSearchResults] = useState<any[] | null>(null);
  const [filters, setFilters] = useState({
    resource_type: [] as string[],
    main_categories: [] as string[],
    conf_score: false,
    needs_review: false,
  });

  const loadTools = async () => {
    const data = await getTools();
    setTools(data);

    // Notify footer of real sync date (latest update from DB)
    if (data.length > 0) {
      const latestUpdate = data.reduce((latest, tool) => {
        const toolDate = new Date(tool.updated_at || tool.created_at || "");
        return toolDate > latest ? toolDate : latest;
      }, new Date(0));
      
      window.dispatchEvent(new CustomEvent('radar-sync-update', { 
        detail: { date: latestUpdate.toISOString() } 
      }));
    }

    // Calcular Top 4 categorías dinámicamente
    const counts: Record<string, number> = {};
    data.forEach(tool => {
      tool.main_categories?.forEach(cat => {
        counts[cat] = (counts[cat] || 0) + 1;
      });
    });

    const sortedCats = Object.entries(counts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 4)
      .map(([cat]) => cat);
    
    setTopCategories(sortedCats);
  };

  useEffect(() => {
    loadTools();
  }, []);

  const handleToolUpdate = (updatedTool: Tool) => {
    setTools(prev => prev.map(t => t.id === updatedTool.id ? updatedTool : t));
    
    // Refresh last sync date to NOW
    window.dispatchEvent(new CustomEvent('radar-sync-update', { 
      detail: { date: new Date().toISOString() } 
    }));
  };

  const handleSearchResults = (results: any[] | null) => {
    setSearchResults(results);
  };

  // Filter tools based on search results first, then UI filters
  const displayedTools = searchResults 
    ? tools.filter(t => searchResults.some(r => r.resource_id === t.id))
    : tools;

  return (
    <div className="container mx-auto max-width-[1400px]">
      <CommandCenter 
        filters={filters}
        onFilterChange={setFilters}
        availableCategories={topCategories}
        onResourceAdded={loadTools}
        onSearchResults={handleSearchResults}
      />
      
      {/* TOOL GRID GRID */}
      <ToolList tools={displayedTools} filters={filters} onUpdate={handleToolUpdate} />

      {/* SYSTEM STATUS FEEDBACK */}
      <div className="flex w-full items-center justify-center border-t border-border-main py-12 px-6">
        <div className="font-mono text-[10px] text-text-dim uppercase tracking-[0.3em]">
          RADAR_ACTIVE // TOTAL_RECORDS: {tools.length} // GRID_SYNC_OK
        </div>
      </div>
    </div>
  );
}
