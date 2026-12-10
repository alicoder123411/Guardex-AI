import { formatSpeed } from '../../utils/formatSpeed';

export default function VideoResults({ results }) {
  if (!results) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 text-xs text-slate-500">
        Processing results will appear here once video analysis completes.
      </div>
    );
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
      <h3 className="text-sm font-semibold text-slate-200">Analysis Results</h3>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
          <p className="text-xs text-slate-400">Objects Counted</p>
          <p className="text-lg font-bold text-slate-100 mt-1">{results.totalObjects ?? '--'}</p>
        </div>
        <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
          <p className="text-xs text-slate-400">Avg Object Speed</p>
          <p className="text-lg font-bold text-slate-100 mt-1">{formatSpeed(results.averageObjectSpeed)}</p>
        </div>
        <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
          <p className="text-xs text-slate-400">Avg Belt Speed</p>
          <p className="text-lg font-bold text-slate-100 mt-1">{formatSpeed(results.averageBeltSpeed)}</p>
        </div>
      </div>
    </div>
  );
}
