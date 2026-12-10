import { Loader2 } from 'lucide-react';

export default function Loader({ label = 'Loading...' }) {
  return (
    <div className="flex items-center justify-center gap-2.5 py-6 text-slate-400">
      <Loader2 className="w-5 h-5 animate-spin text-sky-400" />
      <span className="text-sm">{label}</span>
    </div>
  );
}
