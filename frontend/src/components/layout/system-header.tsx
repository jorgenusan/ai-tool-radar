export function SystemHeader() {
  return (
    <nav className="sticky top-0 z-50 flex h-14 w-full items-center justify-between border-b border-border-main bg-background/80 px-6 backdrop-blur-sm">
      <div className="flex items-center gap-4">
        <div className="text-xl font-black tracking-tighter uppercase">
          AI_TOOL_RADAR <span className="font-light text-accent">v{process.env.NEXT_PUBLIC_APP_VERSION}</span>
        </div>
      </div>
      <div className="hidden font-mono text-[10px] tracking-widest text-accent sm:flex sm:gap-6">
        <div className="flex items-center gap-2">
          <div className="h-1.5 w-1.5 animate-pulse rounded-full bg-accent" />
          BACKEND_CORE: ACTIVE
        </div>
        <div>DB_SUPABASE: CONNECTED</div>
        <div className="text-foreground/40">LLM_GATEWAY: READY</div>
      </div>
    </nav>
  );
}
