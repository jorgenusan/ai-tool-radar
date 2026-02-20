import { ClientToolList as ToolList } from "./client-tool-list";
import { getTools } from "@/lib/supabase/tools";
import { CommandCenter } from "@/components/ui/command-center";

/**
 * Server Component to fetch and display the tool grid.
 */
export default async function Home() {
  const tools = await getTools();

  return (
    <div className="container mx-auto max-width-[1400px]">
      <CommandCenter />
      
      {/* TOOL GRID GRID */}
      <ToolList tools={tools} />

      {/* SYSTEM STATUS FEEDBACK */}
      <div className="flex w-full items-center justify-center border-t border-border-main py-12 px-6">
        <div className="font-mono text-[10px] text-text-dim uppercase tracking-[0.3em]">
          RADAR_ACTIVE // TOTAL_RECORDS: {tools.length} // GRID_SYNC_OK
        </div>
      </div>
    </div>
  );
}
