import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { MonitoringProvider } from './context/MonitoringContext';
import Sidebar from './components/common/Sidebar';
import Navbar from './components/common/Navbar';
import Dashboard from './pages/Dashboard';
import VideoUpload from './pages/VideoUpload';
import LiveMonitoring from './pages/LiveMonitoring';
import Analytics from './pages/Analytics';
import History from './pages/History';

export default function App() {
  return (
    <MonitoringProvider>
      <BrowserRouter>
        <div className="min-h-screen flex bg-slate-950 text-slate-100">
          <Sidebar />
          <div className="flex-1 flex flex-col min-w-0">
            <Navbar />
            <main className="flex-1 p-6 max-w-7xl w-full mx-auto">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/upload" element={<VideoUpload />} />
                <Route path="/live" element={<LiveMonitoring />} />
                <Route path="/analytics" element={<Analytics />} />
                <Route path="/history" element={<History />} />
              </Routes>
            </main>
          </div>
        </div>
      </BrowserRouter>
    </MonitoringProvider>
  );
}
