"use client";

import { useEffect, useState, useCallback } from "react";
import { supabase } from "@/lib/supabase/tools";

export function SystemHeader() {
  const [status, setStatus] = useState({
    backend: "CONNECTING",
    supabase: "CONNECTING",
  });

  const checkHealth = useCallback(async () => {
    // 1. Check Backend
    const getBackendStatus = async () => {
      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        const res = await fetch(`${apiUrl}/v1/health`, { 
          cache: 'no-store',
          signal: AbortSignal.timeout(5000) // Timeout de 5s para no bloquear
        });
        return res.ok ? "ACTIVE" : "ERROR";
      } catch {
        return "DOWN";
      }
    };

    // 2. Check Supabase (Best practice: light head query)
    const getSupabaseStatus = async () => {
      if (!supabase) return "CONFIG_ERROR";
      try {
        const { error } = await supabase
          .from('resources')
          .select('id', { count: 'estimated', head: true })
          .limit(1);
        
        if (error) {
          // Si el error es de red, es DOWN. Si es de permisos/otros, es ERROR.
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
    checkHealth();
    const interval = setInterval(checkHealth, 60000); // 1 minuto es suficiente para salud general
    return () => clearInterval(interval);
  }, [checkHealth]);

  return (
    <nav className="sticky top-0 z-50 flex h-14 w-full items-center justify-between border-b border-border-main bg-background/80 px-6 backdrop-blur-sm">
      <div className="flex items-center gap-4">
        <div className="text-xl font-black tracking-tighter uppercase">
          AI_TOOL_RADAR <span className="font-light text-accent">v{process.env.NEXT_PUBLIC_APP_VERSION}</span>
        </div>
      </div>
      <div className="hidden font-mono text-[10px] tracking-widest text-accent sm:flex sm:gap-6">
        <div className="flex items-center gap-2">
          <div className={`h-1.5 w-1.5 rounded-full ${status.backend === 'ACTIVE' ? 'animate-pulse bg-accent' : 'bg-destructive'}`} />
          BACKEND_CORE: {status.backend}
        </div>
        <div className="flex items-center gap-2">
          <div className={`h-1.5 w-1.5 rounded-full ${status.supabase === 'CONNECTED' ? 'animate-pulse bg-accent' : 'bg-destructive'}`} />
          DB_SUPABASE: {status.supabase}
        </div>
      </div>
    </nav>
  );
}
