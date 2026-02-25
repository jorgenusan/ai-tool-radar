"use client";

import { useEffect, useState } from "react";

export function SystemFooter() {
  const [recordCount, setRecordCount] = useState<number | null>(null);
  const [isLoaded, setIsLoaded] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- hydration guard: must run client-side only
    setMounted(true);

    const handleSystemReady = (e: Event) => {
      const { detail } = e as CustomEvent<{ count?: number }>;
      setIsLoaded(true);
      if (detail?.count !== undefined) {
        setRecordCount(detail.count);
      }
    };

    window.addEventListener('radar-system-ready', handleSystemReady);
    
    return () => {
      window.removeEventListener('radar-system-ready', handleSystemReady);
    };
  }, []);

  // Función para renderizar el bloque de registros con estructura consistente
  const renderRecords = () => (
    <div className="hidden sm:block">
      TOTAL_RECORDS: {mounted && recordCount !== null ? recordCount : "---"}
    </div>
  );

  // Función para renderizar el estado del core con estructura consistente
  const renderCoreStatus = () => (
    <div className="flex items-center gap-2">
      <div className={`h-1.5 w-1.5 rounded-full transition-colors duration-500 ${
        !mounted ? 'bg-yellow-500' : isLoaded ? 'bg-green-500 animate-pulse' : 'bg-yellow-500'
      }`} />
      <span>{mounted && isLoaded ? "CORE_LOADED // SYSTEM_SYNC_OK" : "INITIALIZING_CORE..."}</span>
    </div>
  );

  return (
    <footer className="fixed bottom-0 left-0 z-40 flex h-8 w-full items-center justify-between border-t border-border-main bg-black px-6 font-mono text-[10px] uppercase text-text-dim">
      <div className="flex items-center gap-6">
        {renderCoreStatus()}
        {renderRecords()}
      </div>
      <div className="flex gap-4 text-accent">
        <div className="hidden md:block">RADAR_OS_v1.0.4</div>
        <div className="text-accent">© 2026 AI_TOOL_RADAR</div>
      </div>
    </footer>
  );
}
