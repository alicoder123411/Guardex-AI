import ObjectCountCard from '../dashboard/ObjectCountCard';
import ObjectSpeedCard from '../dashboard/ObjectSpeedCard';
import BeltSpeedCard from '../dashboard/BeltSpeedCard';

export default function LiveMetrics({ totalObjects, objectSpeed, beltSpeed, mlConnected }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <ObjectCountCard count={totalObjects} mlConnected={mlConnected} />
      <ObjectSpeedCard speed={objectSpeed} mlConnected={mlConnected} />
      <BeltSpeedCard speed={beltSpeed} mlConnected={mlConnected} />
    </div>
  );
}
