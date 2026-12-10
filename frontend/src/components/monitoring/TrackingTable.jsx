import { formatSpeed } from '../../utils/formatSpeed';

export default function TrackingTable({ objects = [] }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
      <div className="px-5 py-4 border-b border-slate-800 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-200">Tracked Objects</h3>
        <span className="text-xs text-slate-400">{objects.length} active</span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-slate-950/60 text-slate-400 uppercase tracking-wider">
            <tr>
              <th className="px-5 py-3">Track ID</th>
              <th className="px-5 py-3">Class</th>
              <th className="px-5 py-3">Speed</th>
              <th className="px-5 py-3">Counted</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {!objects.length ? (
              <tr>
                <td colSpan={4} className="px-5 py-8 text-center text-slate-500">
                  No tracked objects available.
                </td>
              </tr>
            ) : (
              objects.map((obj) => (
                <tr key={obj.trackId} className="hover:bg-slate-800/40">
                  <td className="px-5 py-3 font-mono text-sky-400">#{obj.trackId}</td>
                  <td className="px-5 py-3 text-slate-200">{obj.label || 'object'}</td>
                  <td className="px-5 py-3 text-slate-200">{formatSpeed(obj.speed)}</td>
                  <td className="px-5 py-3 text-slate-300">{obj.counted ? 'Yes' : 'No'}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
