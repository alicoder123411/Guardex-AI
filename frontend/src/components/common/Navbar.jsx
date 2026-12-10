import { Activity, RefreshCw } from 'lucide-react';
import StatusBadge from './StatusBadge';
import { useMonitoringContext } from '../../context/MonitoringContext';

export default function Navbar() {
  const { backendStatus, mlStatus, socketConnected, refreshHealth } = useMonitoringContext();

  return (
    <header className="h-16 bg-slate-900/90 border-b border-slate-800 px-6 flex items-center justify-between sticky top-0 z-20 backdrop-blur">
      <div className="flex items-center gap-3">
        <Activity className="w-5 h-5 text-sky-400" />
        <h1 className="text-sm sm:text-base font-semibold tracking-tight text-slate-100">
          Conveyor Belt AI Monitoring
        </h1>
      </div>

      <div className="flex items-center gap-3">
        <div className="hidden md:flex items-center gap-2 text-xs text-slate-400">
          <span>API:</span>
          <StatusBadge status={backendStatus} label={backendStatus} />
          <span className="ml-1">ML:</span>
          <StatusBadge status={mlStatus} label={mlStatus} />
          <span className="ml-1">WS:</span>
          <StatusBadge status={socketConnected ? 'connected' : 'unavailable'} label={socketConnected ? 'live' : 'offline'} />
        </div>

        <button
          type="button"
          onClick={refreshHealth}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors cursor-pointer"
          title="Refresh service health"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Check Health</span>
        </button>
      </div>
    </header>
  );
}
