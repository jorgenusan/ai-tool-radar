"use client";

import { useEffect, useState } from "react";

export function SystemFooter() {
  const [syncDate, setSyncDate] = useState("");
  const [sessionId, setSessionId] = useState("");
  const [isLoaded, setIsLoaded] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    // Initial data
    setSyncDate(new Date().toISOString().split('T')[0]);
    setSessionId(Math.random().toString(36).substring(7).toUpperCase());
    
    // Set loaded after a small delay to simulate real system initialization
    const timer = setTimeout(() => setIsLoaded(true), 800);

    // Listen for real sync updates from the data layer
    const handleSyncUpdate = (e: any) => {
      if (e.detail?.date) {
        setSyncDate(e.detail.date.split('T')[0]);
      }
    };

    window.addEventListener('radar-sync-update', handleSyncUpdate);
    
    return () => {
      clearTimeout(timer);
      window.removeEventListener('radar-sync-update', handleSyncUpdate);
    };
  }, []);

  // Structural placeholder for SSR to prevent hydration mismatch
  if (!mounted) {
    return (
      <footer className="fixed bottom-0 left-0 z-40 flex h-8 w-full items-center justify-between border-t border-border-main bg-black px-6 font-mono text-[10px] uppercase text-text-dim">
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <div className="h-1.5 w-1.5 rounded-full bg-yellow-500" />
            INITIALIZING_CORE...
          </div>
        </div>
      </footer>
    );
  }

  return (
    <footer className="fixed bottom-0 left-0 z-40 flex h-8 w-full items-center justify-between border-t border-border-main bg-black px-6 font-mono text-[10px] uppercase text-text-dim">
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2">
          <div className={`h-1.5 w-1.5 rounded-full transition-colors duration-500 ${isLoaded ? 'bg-green-500 animate-pulse' : 'bg-yellow-500'}`} />
          {isLoaded ? "CORE_LOADED // SYSTEM_SYNC_OK" : "INITIALIZING_CORE..."}
        </div>
        <div className="hidden sm:block">
          LAST_SYNC: {syncDate || "----"} // SESSION_ID: {sessionId || "----"}
        </div>
      </div>
      <div className="flex gap-4 text-accent">
        <div className="hidden md:block">RADAR_OS_v1.0.4</div>
        <div className="text-accent">© 2026 AI_TOOL_RADAR</div>
      </div>
    </footer>
  );
}
