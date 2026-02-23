"use client";

import { useEffect, useState } from "react";
import { ClientToolList as ToolList } from "./client-tool-list";
import { getTools, PAGE_SIZE } from "@/lib/supabase/tools";
import { CommandCenter } from "@/components/ui/command-center";
import { Tool } from "@/types/database";

export default function Home() {
  const [tools, setTools] = useState<Tool[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [offset, setOffset] = useState(0);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [topCategories, setTopCategories] = useState<string[]>([]);
  const [searchResults, setSearchResults] = useState<any[] | null>(null);
  const [filters, setFilters] = useState({
    resource_type: [] as string[],
    main_categories: [] as string[],
    conf_score: false,
    needs_review: false,
  });

  const loadTools = async () => {
    const { data, count } = await getTools(0, PAGE_SIZE - 1);
    setTools(data);
    setTotalCount(count);
    setOffset(PAGE_SIZE);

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

  const handleLoadMore = async () => {
    setIsLoadingMore(true);
    const { data } = await getTools(offset, offset + PAGE_SIZE - 1);
    setTools(prev => [...prev, ...data]);
    setOffset(prev => prev + PAGE_SIZE);
    setIsLoadingMore(false);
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

  const hasMore = tools.length < totalCount && !searchResults;

  return (
    <div className="container mx-auto max-width-[1400px]">
      <CommandCenter
        filters={filters}
        onFilterChange={setFilters}
        availableCategories={topCategories}
        onResourceAdded={loadTools}
        onSearchResults={handleSearchResults}
      />

      {/* TOOL GRID */}
      <ToolList tools={displayedTools} filters={filters} onUpdate={handleToolUpdate} />

      {/* SYSTEM STATUS FEEDBACK */}
      <div className="flex w-full flex-col items-center justify-center border-t border-border-main py-12 px-6 gap-6">
        <div className="font-mono text-[10px] text-text-dim uppercase tracking-[0.3em]">
          RADAR_ACTIVE // LOADED: {tools.length}/{totalCount} // GRID_SYNC_OK
        </div>
        {hasMore && (
          <button
            onClick={handleLoadMore}
            disabled={isLoadingMore}
            className="font-mono text-[10px] uppercase tracking-[0.3em] border border-accent/30 px-6 py-2 text-text-dim hover:border-accent hover:text-accent transition-colors disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
          >
            {isLoadingMore ? '// FETCHING_NEXT_BATCH...' : '[ LOAD_NEXT_BATCH >> ]'}
          </button>
        )}
      </div>
    </div>
  );
}
