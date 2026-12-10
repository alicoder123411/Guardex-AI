import { VideoOff } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';

export default function LiveCamera({ active, rtspUrl }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-200">CCTV Camera Feed</h3>
        <StatusBadge status={active ? 'active' : 'waiting'} label={active ? 'Streaming' : 'Disconnected'} />
      </div>
      <div className="h-72 rounded-lg bg-slate-950 border border-slate-800 flex flex-col items-center justify-center text-center p-4">
        <VideoOff className="w-8 h-8 text-slate-600 mb-2" />
        <p className="text-sm text-slate-300">
          {active ? `Connected to stream: ${rtspUrl || 'RTSP'}` : 'No active RTSP camera stream'}
        </p>
        <p className="text-xs text-slate-500 mt-1">
          Configure an RTSP stream URL and start monitoring to receive annotated frames.
        </p>
      </div>
    </div>
  );
}
