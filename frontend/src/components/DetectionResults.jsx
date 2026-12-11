export default function DetectionResults({ results }) {
  if (!results) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 text-xs text-slate-500">
        Detection counts and feature similarity scores will appear here after processing.
      </div>
    );
  }

  const detections = results.detections || [];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400">Apples</p>
          <p className="text-2xl font-bold text-rose-400 mt-1">{results.appleCount ?? 0}</p>
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400">Oranges</p>
          <p className="text-2xl font-bold text-amber-400 mt-1">{results.orangeCount ?? 0}</p>
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400">Total Objects</p>
          <p className="text-2xl font-bold text-slate-100 mt-1">{results.totalDetections ?? 0}</p>
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <p className="text-xs text-slate-400">Processing Time</p>
          <p className="text-2xl font-bold text-sky-400 mt-1">{results.processingTimeMs ?? '--'} ms</p>
        </div>
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="px-5 py-3 border-b border-slate-800 text-sm font-semibold text-slate-200">
          Detected Objects ({detections.length})
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 text-slate-400 uppercase tracking-wider">
              <tr>
                <th className="px-4 py-2.5">#</th>
                <th className="px-4 py-2.5">Class</th>
                <th className="px-4 py-2.5">Similarity</th>
                <th className="px-4 py-2.5">Colour</th>
                <th className="px-4 py-2.5">Shape</th>
                <th className="px-4 py-2.5">Texture</th>
                <th className="px-4 py-2.5">Bounding Box</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {detections.map((det, idx) => (
                <tr key={idx} className="hover:bg-slate-800/40">
                  <td className="px-4 py-2.5 text-slate-400">{idx + 1}</td>
                  <td className="px-4 py-2.5 font-semibold text-slate-200 capitalize">{det.label}</td>
                  <td className="px-4 py-2.5 text-sky-400 font-mono">{det.similarity?.toFixed(3)}</td>
                  <td className="px-4 py-2.5 text-slate-300 font-mono">{det.colourScore?.toFixed(3)}</td>
                  <td className="px-4 py-2.5 text-slate-300 font-mono">{det.shapeScore?.toFixed(3)}</td>
                  <td className="px-4 py-2.5 text-slate-300 font-mono">{det.textureScore?.toFixed(3)}</td>
                  <td className="px-4 py-2.5 text-slate-400 font-mono">[{det.bbox?.join(', ')}]</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
