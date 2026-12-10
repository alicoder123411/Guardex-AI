export default function MetricCard({ title, value, subtitle, icon: Icon, statusText }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">{title}</p>
          <p className="text-2xl font-bold text-slate-100 mt-2">{value}</p>
        </div>
        {Icon && (
          <div className="p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-sky-400">
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
      <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs text-slate-400">
        <span>{subtitle}</span>
        {statusText && <span className="text-slate-300 font-medium">{statusText}</span>}
      </div>
    </div>
  );
}
