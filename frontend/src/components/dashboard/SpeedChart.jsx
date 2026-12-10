import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';

export default function SpeedChart({ data = [] }) {
  if (!data.length) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 flex flex-col items-center justify-center h-72 text-center">
        <p className="text-sm font-medium text-slate-300">No speed telemetry recorded yet</p>
        <p className="text-xs text-slate-500 mt-1">
          Start live monitoring or process a video to view real-time object and belt speed trends.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
      <h3 className="text-sm font-semibold text-slate-200 mb-4">Speed Telemetry (m/s)</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="timestamp" stroke="#64748b" fontSize={11} />
            <YAxis stroke="#64748b" fontSize={11} unit=" m/s" />
            <Tooltip
              contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#f1f5f9' }}
            />
            <Legend />
            <Line type="monotone" dataKey="objectSpeed" name="Object Speed" stroke="#38bdf8" dot={false} />
            <Line type="monotone" dataKey="beltSpeed" name="Belt Speed" stroke="#34d399" dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
