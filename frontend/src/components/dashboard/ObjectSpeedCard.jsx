import { Gauge } from 'lucide-react';
import MetricCard from './MetricCard';
import { formatSpeed } from '../../utils/formatSpeed';

export default function ObjectSpeedCard({ speed, mlConnected }) {
  return (
    <MetricCard
      title="INDIVIDUAL OBJECT SPEED"
      value={formatSpeed(speed)}
      subtitle="Latest tracked object velocity"
      icon={Gauge}
      statusText={mlConnected ? 'Calibrated m/s' : 'ML Unavailable'}
    />
  );
}
