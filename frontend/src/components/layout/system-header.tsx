"use client";

import { useEffect, useState, useCallback } from "react";
import { supabase } from "@/lib/supabase/tools";

export function SystemHeader() {
  const [mounted, setMounted] = useState(false);
  const [status, setStatus] = useState({
    backend: "CONNECTING",
    supabase: "CONNECTING",
  });

  const checkHealth = useCallback(async () => {
    const getBackendStatus = async () => {
      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        const res = await fetch(`${apiUrl}/v1/health`, { 
          cache: 'no-store',
          signal: AbortSignal.timeout(5000)
        });
        return res.ok ? "ACTIVE" : "ERROR";
      } catch {
        return "DOWN";
      }
    };

    const getSupabaseStatus = async () => {
      if (!supabase) return "CONFIG_ERROR";
      try {
        const { error } = await supabase
          .from('resources')
          .select('id', { count: 'estimated', head: true })
          .limit(1);
        
        if (error) {
          return error.code === 'PGRST301' || error.message.includes('fetch') ? "DOWN" : "ERROR";
        }
        return "CONNECTED";
      } catch {
        return "DOWN";
      }
    };

    const [bStatus, sStatus] = await Promise.all([
      getBackendStatus(),
      getSupabaseStatus()
    ]);

    setStatus({ backend: bStatus, supabase: sStatus });
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- hydration guard: must run client-side only
    setMounted(true);
    checkHealth();
    const interval = setInterval(checkHealth, 60000);
    return () => clearInterval(interval);
  }, [checkHealth]);

  // Contenido base para evitar Hydration Mismatch
  const renderStatus = (label: string, value: string, isActive: boolean) => (
    <div className="flex items-center gap-2">
      <div className={`h-1.5 w-1.5 rounded-full ${!mounted ? 'bg-muted' : isActive ? 'animate-pulse bg-accent' : 'bg-destructive'}`} />
      {label}: {mounted ? value : '...'}
    </div>
  );

  return (
    <nav className="sticky top-0 z-50 flex h-14 w-full items-center justify-between border-b border-border-main bg-background/80 px-6 backdrop-blur-sm">
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-3">
          <svg width="20" height="20" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" className="text-white">
            <path d="M6 8L18 16L6 24" stroke="currentColor" strokeWidth="4" strokeLinejoin="bevel"/>
            <rect x="22" y="14" width="6" height="4" fill="#FF5D22"/>
          </svg>
          <div className="text-xl font-black tracking-tighter uppercase">
            AI_TOOL_RADAR <span className="font-light text-accent">v{process.env.NEXT_PUBLIC_APP_VERSION}</span>
          </div>
        </div>
      </div>
      <div className="hidden font-mono text-[10px] tracking-widest text-accent sm:flex sm:gap-6">
        {renderStatus('BACKEND_CORE', status.backend, status.backend === 'ACTIVE')}
        {renderStatus('DB_SUPABASE', status.supabase, status.supabase === 'CONNECTED')}
      </div>
    </nav>
  );
}
