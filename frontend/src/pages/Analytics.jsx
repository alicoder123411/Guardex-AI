import { useMonitoringContext } from '../context/MonitoringContext';
import ObjectSpeedChart from '../components/charts/ObjectSpeedChart';
import BeltSpeedChart from '../components/charts/BeltSpeedChart';

export default function Analytics() {
  const { speedHistory } = useMonitoringContext();

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-100">Speed & Throughput Analytics</h2>
        <p className="text-sm text-slate-400">Historical object velocity and conveyor belt speed trends.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ObjectSpeedChart data={speedHistory} />
        <BeltSpeedChart data={speedHistory} />
      </div>
    </div>
  );
}
