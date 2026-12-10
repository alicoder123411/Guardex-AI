import { AlertTriangle } from 'lucide-react';
import { useMonitoringContext } from '../context/MonitoringContext';
import ObjectCountCard from '../components/dashboard/ObjectCountCard';
import ObjectSpeedCard from '../components/dashboard/ObjectSpeedCard';
import BeltSpeedCard from '../components/dashboard/BeltSpeedCard';
import SpeedChart from '../components/dashboard/SpeedChart';
import TrackingTable from '../components/monitoring/TrackingTable';
import StatusBadge from '../components/common/StatusBadge';

export default function Dashboard() {
  const {
    backendStatus,
    mlStatus,
    monitoringActive,
    totalObjects,
    latestObjectSpeed,
    beltSpeed,
    trackedObjects,
    speedHistory,
  } = useMonitoringContext();

  const mlConnected = mlStatus === 'connected';

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Operations Dashboard</h2>
          <p className="text-sm text-slate-400">Real-time conveyor throughput, object speed, and belt telemetry.</p>
        </div>
        <StatusBadge
          status={monitoringActive ? 'active' : 'waiting'}
          label={monitoringActive ? 'Monitoring Active' : 'Waiting for Stream or Video'}
        />
      </div>

      {(!mlConnected || backendStatus !== 'connected') && (
        <div className="bg-amber-500/10 border border-amber-500/30 rounded-xl p-4 flex items-start gap-3 text-amber-200 text-sm">
          <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div>
            <p className="font-medium">Waiting for service connectivity</p>
            <p className="text-xs text-amber-300/80 mt-0.5">
              Backend: {backendStatus} | ML Service: {mlStatus}. Live detections and speeds will appear once services are connected and a stream or video is running.
            </p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <ObjectCountCard count={totalObjects} mlConnected={mlConnected} />
        <ObjectSpeedCard speed={latestObjectSpeed} mlConnected={mlConnected} />
        <BeltSpeedCard speed={beltSpeed} mlConnected={mlConnected} />
      </div>

      <SpeedChart data={speedHistory} />
      <TrackingTable objects={trackedObjects} />
    </div>
  );
}
