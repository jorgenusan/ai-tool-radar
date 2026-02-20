"use client";

import { useState } from "react";
import { Tool } from "@/types/database";
import { ToolCard } from "@/components/ui/tool-card";
import { SystemInspector } from "@/components/ui/system-inspector";

interface ClientToolListProps {
  tools: Tool[];
}

export function ClientToolList({ tools }: ClientToolListProps) {
  const [selectedTool, setSelectedTool] = useState<Tool | null>(null);

  return (
    <>
      <section className="grid grid-cols-12 border-l border-t border-border-main md:mx-6">
        {tools.map((tool, idx) => (
          <ToolCard 
            key={tool.id} 
            id={tool.id}
            name={tool.name}
            short_description={tool.short_description}
            main_categories={tool.main_categories}
            technical_level={tool.technical_level}
            business_model={tool.business_model}
            stack_detected={tool.stack_detected}
            use_cases={tool.use_cases}
            isFeatured={idx === 0} // Feature the first one for the demo
            onClick={() => setSelectedTool(tool)}
          />
        ))}
      </section>

      <SystemInspector 
        tool={selectedTool} 
        onClose={() => setSelectedTool(null)} 
      />
    </>
  );
}
