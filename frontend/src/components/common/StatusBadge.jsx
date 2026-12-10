export default function StatusBadge({ status, label }) {
  const styles = {
    connected: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    active: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    completed: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    processing: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    checking: 'bg-sky-500/15 text-sky-400 border-sky-500/30',
    waiting: 'bg-slate-700/40 text-slate-300 border-slate-600/50',
    unavailable: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
    error: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
  };

  const dotStyles = {
    connected: 'bg-emerald-400',
    active: 'bg-emerald-400 animate-pulse',
    completed: 'bg-emerald-400',
    processing: 'bg-amber-400 animate-pulse',
    checking: 'bg-sky-400 animate-pulse',
    waiting: 'bg-slate-400',
    unavailable: 'bg-rose-400',
    error: 'bg-rose-400',
  };

  const normalized = (status || 'waiting').toLowerCase();
  const badgeClass = styles[normalized] || styles.waiting;
  const dotClass = dotStyles[normalized] || dotStyles.waiting;

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-medium rounded-full border ${badgeClass}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${dotClass}`} />
      {label || status}
    </span>
  );
}
