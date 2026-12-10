import { useState } from 'react';
import { Play, Square } from 'lucide-react';
import { useMonitoring } from '../hooks/useMonitoring';
import LiveCamera from '../components/monitoring/LiveCamera';
import LiveMetrics from '../components/monitoring/LiveMetrics';
import TrackingTable from '../components/monitoring/TrackingTable';

export default function LiveMonitoring() {
  const [rtspUrl, setRtspUrl] = useState('');
  const {
    mlStatus,
    monitoringActive,
    totalObjects,
    latestObjectSpeed,
    beltSpeed,
    trackedObjects,
    loading,
    error,
    start,
    stop,
  } = useMonitoring();

  const handleStart = async (event) => {
    event.preventDefault();
    if (!rtspUrl.trim()) return;
    await start(rtspUrl.trim());
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-100">Real-Time CCTV Monitoring</h2>
        <p className="text-sm text-slate-400">Connect an RTSP camera stream to monitor objects and belt speed continuously.</p>
      </div>

      <form onSubmit={handleStart} className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col sm:flex-row gap-3">
        <input
          type="text"
          value={rtspUrl}
          onChange={(e) => setRtspUrl(e.target.value)}
          placeholder="rtsp://camera-host:554/stream"
          className="flex-1 px-3.5 py-2 rounded-lg bg-slate-950 border border-slate-700 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-sky-500"
        />
        <div className="flex gap-2">
          <button
            type="submit"
            disabled={loading || monitoringActive || !rtspUrl.trim()}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium bg-sky-600 hover:bg-sky-500 disabled:opacity-50 text-white cursor-pointer"
          >
            <Play className="w-4 h-4" />
            Start
          </button>
          <button
            type="button"
            disabled={loading || !monitoringActive}
            onClick={stop}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium bg-rose-600 hover:bg-rose-500 disabled:opacity-50 text-white cursor-pointer"
          >
            <Square className="w-4 h-4" />
            Stop
          </button>
        </div>
      </form>

      {error && (
        <div className="bg-rose-500/10 border border-rose-500/30 rounded-xl p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      <LiveMetrics
        totalObjects={totalObjects}
        objectSpeed={latestObjectSpeed}
        beltSpeed={beltSpeed}
        mlConnected={mlStatus === 'connected'}
      />

      <LiveCamera active={monitoringActive} rtspUrl={rtspUrl} />
      <TrackingTable objects={trackedObjects} />
    </div>
  );
}
