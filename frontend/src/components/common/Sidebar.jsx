import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Upload, Video, BarChart3, History, Cpu } from 'lucide-react';

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/upload', label: 'Video Upload', icon: Upload },
  { to: '/live', label: 'Live Monitoring', icon: Video },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/history', label: 'History', icon: History },
];

export default function Sidebar() {
  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col shrink-0">
      <div className="h-16 px-5 flex items-center gap-2.5 border-b border-slate-800">
        <div className="w-8 h-8 rounded-lg bg-sky-500/20 border border-sky-500/40 flex items-center justify-center">
          <Cpu className="w-4 h-4 text-sky-400" />
        </div>
        <div>
          <p className="text-sm font-bold text-slate-100 leading-none">ConveyorAI</p>
          <p className="text-[11px] text-slate-400 mt-0.5">Vision Telemetry</p>
        </div>
      </div>

      <nav className="flex-1 p-3 space-y-1">
        {navItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-sky-500/15 text-sky-400 border border-sky-500/30'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/70'
              }`
            }
          >
            <Icon className="w-4 h-4 shrink-0" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-slate-800 text-xs text-slate-500">
        <p>Pipeline: YOLO + ByteTrack</p>
        <p className="mt-0.5">Optical Flow: OpenCV</p>
      </div>
    </aside>
  );
}
