import { useEffect, useState } from 'react';
import { listVideos } from '../services/videoService';
import StatusBadge from '../components/common/StatusBadge';
import Loader from '../components/common/Loader';
import { formatTimestamp } from '../utils/formatTime';

export default function History() {
  const [videos, setVideos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const res = await listVideos();
        if (active) setVideos(res?.data || []);
      } catch (err) {
        if (active) setError(err.response?.data?.message || 'Unable to load processing history.');
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-100">Processing History</h2>
        <p className="text-sm text-slate-400">Previously uploaded videos and completed monitoring sessions.</p>
      </div>

      {loading ? (
        <Loader label="Loading history..." />
      ) : error ? (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 text-sm text-slate-400">
          {error}
        </div>
      ) : (
        <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/60 text-slate-400 uppercase tracking-wider">
              <tr>
                <th className="px-5 py-3">Filename</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3">Created</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {!videos.length ? (
                <tr>
                  <td colSpan={3} className="px-5 py-8 text-center text-slate-500">
                    No uploaded videos found.
                  </td>
                </tr>
              ) : (
                videos.map((v) => (
                  <tr key={v.id} className="hover:bg-slate-800/40">
                    <td className="px-5 py-3 text-slate-200 font-medium">{v.filename}</td>
                    <td className="px-5 py-3">
                      <StatusBadge status={v.status} label={v.status} />
                    </td>
                    <td className="px-5 py-3 text-slate-400">{formatTimestamp(v.createdAt)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
