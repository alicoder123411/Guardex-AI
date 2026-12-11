import { useState, useEffect, useCallback } from 'react';
import { RefreshCw, ScanSearch } from 'lucide-react';
import { checkBackendHealth } from './services/api';
import StatusBadge from './components/common/StatusBadge';
import DetectionPage from './pages/DetectionPage';

export default function App() {
  const [backendStatus, setBackendStatus] = useState('checking');
  const [cvStatus, setCvStatus] = useState('unavailable');

  const refreshHealth = useCallback(async () => {
    try {
      const data = await checkBackendHealth();
      setBackendStatus('connected');
      setCvStatus(data?.services?.cvService === 'connected' ? 'connected' : 'unavailable');
    } catch {
      setBackendStatus('unavailable');
      setCvStatus('unavailable');
    }
  }, []);

  useEffect(() => {
    refreshHealth();
    const id = setInterval(refreshHealth, 15000);
    return () => clearInterval(id);
  }, [refreshHealth]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100">
      <header className="h-16 bg-slate-900/90 border-b border-slate-800 px-6 flex items-center justify-between sticky top-0 z-20 backdrop-blur">
        <div className="flex items-center gap-3">
          <ScanSearch className="w-5 h-5 text-sky-400" />
          <h1 className="text-sm sm:text-base font-semibold tracking-tight text-slate-100">
            Classical CV Object Detection
          </h1>
        </div>
        <div className="flex items-center gap-3 text-xs text-slate-400">
          <span>API:</span>
          <StatusBadge status={backendStatus} label={backendStatus} />
          <span>CV Service:</span>
          <StatusBadge status={cvStatus} label={cvStatus} />
          <button
            type="button"
            onClick={refreshHealth}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Check Health</span>
          </button>
        </div>
      </header>

      <main className="flex-1 p-6 max-w-6xl w-full mx-auto">
        <DetectionPage />
      </main>
    </div>
  );
}
