import { Activity } from 'lucide-react';
import MetricCard from './MetricCard';
import { formatSpeed } from '../../utils/formatSpeed';

export default function BeltSpeedCard({ speed, mlConnected }) {
  return (
    <MetricCard
      title="CONVEYOR BELT SPEED"
      value={formatSpeed(speed)}
      subtitle="Independent optical flow estimate"
      icon={Activity}
      statusText={mlConnected ? 'Optical Flow' : 'ML Unavailable'}
    />
  );
}
