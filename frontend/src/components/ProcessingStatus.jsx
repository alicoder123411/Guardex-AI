import StatusBadge from './common/StatusBadge';

export default function ProcessingStatus({ status, message }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex items-center justify-between">
      <div>
        <p className="text-xs font-semibold text-slate-300">Pipeline Status</p>
        <p className="text-xs text-slate-400 mt-0.5">
          {message || 'Upload an image and select apple & orange reference boxes to begin.'}
        </p>
      </div>
      <StatusBadge status={status || 'waiting'} label={status || 'Idle'} />
    </div>
  );
}
