"use client";

import { useEffect, useState } from "react";

export function SystemFooter() {
  const [syncDate, setSyncDate] = useState("");
  const [sessionId, setSessionId] = useState("");

  useEffect(() => {
    setSyncDate(new Date().toISOString().split('T')[0]);
    setSessionId(Math.random().toString(36).substring(7).toUpperCase());
  }, []);

  return (
    <footer className="fixed bottom-0 left-0 z-40 flex h-8 w-full items-center justify-between border-t border-border-main bg-black px-6 font-mono text-[10px] uppercase text-text-dim">
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2">
          <div className="h-1.5 w-1.5 rounded-full bg-green-500 animate-pulse" />
          CORE_LOADED // SYSTEM_SYNC_OK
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
