import StatusBadge from '../common/StatusBadge';

export default function ProcessingProgress({ status, progress = 0, message }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-200">Processing Status</h3>
        <StatusBadge status={status || 'waiting'} label={status || 'Idle'} />
      </div>
      <div className="w-full bg-slate-800 rounded-full h-2.5">
        <div
          className="bg-sky-500 h-2.5 rounded-full transition-all"
          style={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
        />
      </div>
      <p className="text-xs text-slate-400">
        {message || 'Upload a video and start processing to track progress.'}
      </p>
    </div>
  );
}
