"use client";

import { useState, useEffect } from "react";
import { Tool } from "@/types/database";
import { ToolCard } from "@/components/ui/tool-card";
import { SystemInspector } from "@/components/ui/system-inspector";

interface ClientToolListProps {
  tools: Tool[];
  filters: {
    resource_type: string[];
    main_categories: string[];
    conf_score: boolean;
    needs_review: boolean;
  };
  onUpdate?: (updatedTool: Tool) => void;
  onDelete?: (deletedId: string) => void;
}

export function ClientToolList({ tools, filters, onUpdate, onDelete }: ClientToolListProps) {
  const [selectedTool, setSelectedTool] = useState<Tool | null>(null);

  useEffect(() => {
    // Dispatch system ready event with total count
    window.dispatchEvent(new CustomEvent('radar-system-ready', { 
      detail: { count: tools.length } 
    }));
  }, [tools.length]);

  const handleUpdate = (updatedTool: Tool) => {
    setSelectedTool(updatedTool);
    if (onUpdate) onUpdate(updatedTool);
  };

  const filteredTools = tools.filter(tool => {
    // Filter by needs_review if active
    if (filters.needs_review && !tool.needs_review) return false;

    // Filter by resource type if any selected
    if (filters.resource_type.length > 0) {
      if (!filters.resource_type.includes(tool.resource_type)) return false;
    }

    // Filter by main category if any selected
    if (filters.main_categories.length > 0) {
      const hasCategory = tool.main_categories?.some(cat => 
        filters.main_categories.includes(cat)
      );
      if (!hasCategory) return false;
    }

    // Filter by confidence score
    if (filters.conf_score) {
      if ((tool.confidence_score || 0) < 0.9) return false;
    }

    return true;
  });

  // Navigation Logic for SystemInspector
  const selectedIndex = selectedTool ? filteredTools.findIndex(t => t.id === selectedTool.id) : -1;
  const handleNext = selectedIndex >= 0 && selectedIndex < filteredTools.length - 1 
    ? () => setSelectedTool(filteredTools[selectedIndex + 1]) 
    : undefined;
  const handlePrevious = selectedIndex > 0 
    ? () => setSelectedTool(filteredTools[selectedIndex - 1]) 
    : undefined;

  return (
    <>
      <section className="grid grid-cols-12 border-l border-t border-border-main md:mx-6 min-h-[400px]">
        {filteredTools.length > 0 ? (
          filteredTools.map((tool) => (
            <ToolCard
              key={tool.id}
              id={tool.id}
              name={tool.name}
              short_description={tool.short_description}
              resource_type={tool.resource_type}
              main_categories={tool.main_categories}
              technical_level={tool.technical_level}
              business_model={tool.business_model}
              stack_detected={tool.stack_detected}
              tags={tool.tags}
              use_cases={tool.use_cases}
              type_specific={tool.type_specific}
              onClick={() => setSelectedTool(tool)}
            />
          ))
        ) : (
          <div className="col-span-12 flex flex-col items-center justify-center py-24 text-center">
            <div className="mb-4 font-mono text-sm text-accent">[NO_RESOURCES_MATCHING_PARAMETERS]</div>
            <div className="font-mono text-[10px] text-text-dim uppercase tracking-widest">
              Try adjusting your filters or search query
            </div>
          </div>
        )}
      </section>

      <SystemInspector 
        tool={selectedTool} 
        onClose={() => setSelectedTool(null)} 
        onUpdate={handleUpdate}
        onDelete={onDelete}
        onNext={handleNext}
        onPrevious={handlePrevious}
      />
    </>
  );
}
