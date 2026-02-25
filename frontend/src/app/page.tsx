"use client";

import { useEffect, useState } from "react";
import { ClientToolList as ToolList } from "./client-tool-list";
import { getTools, PAGE_SIZE } from "@/lib/supabase/tools";
import { CommandCenter } from "@/components/ui/command-center";
import { Tool, ToolFilters, SearchResult } from "@/types/database";

export default function Home() {
  const [tools, setTools] = useState<Tool[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [offset, setOffset] = useState(0);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [searchResults, setSearchResults] = useState<SearchResult[] | null>(null);
  const [filters, setFilters] = useState<ToolFilters>({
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
  };

  const handleLoadMore = async () => {
    setIsLoadingMore(true);
    const { data } = await getTools(offset, offset + PAGE_SIZE - 1);
    setTools(prev => [...prev, ...data]);
    setOffset(prev => prev + PAGE_SIZE);
    setIsLoadingMore(false);
  };

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- intentional: load data on mount
    loadTools();
  }, []);

  const handleToolUpdate = (updatedTool: Tool) => {
    setTools(prev => prev.map(t => t.id === updatedTool.id ? updatedTool : t));

    // Refresh last sync date to NOW
    window.dispatchEvent(new CustomEvent('radar-sync-update', {
      detail: { date: new Date().toISOString() }
    }));
  };

  const handleToolDelete = (deletedId: string) => {
    setTools(prev => prev.filter(t => t.id !== deletedId));
    setTotalCount(prev => prev - 1);
  };

  const handleSearchResults = (results: SearchResult[] | null) => {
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
        tools={tools}
        filters={filters}
        onFilterChange={setFilters}
        onResourceAdded={loadTools}
        onSearchResults={handleSearchResults}
      />

      {/* TOOL GRID */}
      <ToolList tools={displayedTools} filters={filters} onUpdate={handleToolUpdate} onDelete={handleToolDelete} />

      {/* SYSTEM STATUS FEEDBACK */}
      <div className="flex w-full flex-col items-center justify-center py-24 px-6 gap-8">
        <div className="font-mono text-[10px] text-text-dim uppercase tracking-[0.3em]">
          {`RADAR_ACTIVE // LOADED: ${tools.length}/${totalCount} // GRID_SYNC_OK`}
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
