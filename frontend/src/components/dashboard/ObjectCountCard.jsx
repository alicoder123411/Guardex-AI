import { PackageCheck } from 'lucide-react';
import MetricCard from './MetricCard';

export default function ObjectCountCard({ count, mlConnected }) {
  const displayValue = count !== null && count !== undefined ? String(count) : '--';
  const statusText = mlConnected ? 'Ready' : 'ML Unavailable';

  return (
    <MetricCard
      title="TOTAL OBJECTS PASSED"
      value={displayValue}
      subtitle="Unique objects crossing counting line"
      icon={PackageCheck}
      statusText={statusText}
    />
  );
}
