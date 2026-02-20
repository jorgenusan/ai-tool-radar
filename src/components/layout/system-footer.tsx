export function SystemFooter() {
  return (
    <footer className="fixed bottom-0 left-0 z-40 flex h-8 w-full items-center justify-between border-t border-border-main bg-black px-6 font-mono text-[10px] uppercase text-text-dim">
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2">
          <div className="h-1.5 w-1.5 rounded-full bg-green-500" />
          CORE_LOADED // SYSTEM_SYNC_OK
        </div>
        <div className="hidden sm:block">
          TOTAL_ITEMS: 154 // INGEST_SUCCESS: 94.2%
        </div>
      </div>
      <div className="flex gap-4 text-accent">
        <div>LATENCY: 14ms</div>
        <div className="hidden md:block">UPTIME: 99.9%</div>
      </div>
    </footer>
  );
}
