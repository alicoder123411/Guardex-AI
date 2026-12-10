import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { checkBackendHealth } from '../services/api';
import { connectSocket, disconnectSocket } from '../services/socketService';

const MonitoringContext = createContext(null);

export function MonitoringProvider({ children }) {
  const [backendStatus, setBackendStatus] = useState('checking'); // 'checking' | 'connected' | 'unavailable'
  const [mlStatus, setMlStatus] = useState('unavailable'); // 'connected' | 'unavailable'
  const [socketConnected, setSocketConnected] = useState(false);

  const [monitoringActive, setMonitoringActive] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [totalObjects, setTotalObjects] = useState(null);
  const [latestObjectSpeed, setLatestObjectSpeed] = useState(null);
  const [beltSpeed, setBeltSpeed] = useState(null);
  const [trackedObjects, setTrackedObjects] = useState([]);
  const [speedHistory, setSpeedHistory] = useState([]);

  const refreshHealth = useCallback(async () => {
    try {
      const data = await checkBackendHealth();
      setBackendStatus('connected');
      setMlStatus(data?.services?.mlService === 'connected' ? 'connected' : 'unavailable');
    } catch {
      setBackendStatus('unavailable');
      setMlStatus('unavailable');
    }
  }, []);

  useEffect(() => {
    refreshHealth();
    const interval = setInterval(refreshHealth, 15000);
    return () => clearInterval(interval);
  }, [refreshHealth]);

  useEffect(() => {
    const socket = connectSocket();

    const onConnect = () => setSocketConnected(true);
    const onDisconnect = () => setSocketConnected(false);

    const onMonitoringStarted = (payload) => {
      setMonitoringActive(true);
      setSessionId(payload?.sessionId ?? null);
    };

    const onMonitoringStopped = () => {
      setMonitoringActive(false);
    };

    const onMetricsUpdate = (payload) => {
      if (typeof payload?.totalObjects === 'number') setTotalObjects(payload.totalObjects);
      if (typeof payload?.averageObjectSpeed === 'number') setLatestObjectSpeed(payload.averageObjectSpeed);
      if (typeof payload?.beltSpeed === 'number') setBeltSpeed(payload.beltSpeed);
      if (Array.isArray(payload?.trackedObjects)) setTrackedObjects(payload.trackedObjects);
      if (payload?.timestamp) {
        setSpeedHistory((prev) => [
          ...prev.slice(-59),
          {
            timestamp: payload.timestamp,
            objectSpeed: payload.averageObjectSpeed ?? null,
            beltSpeed: payload.beltSpeed ?? null,
          },
        ]);
      }
    };

    socket.on('connect', onConnect);
    socket.on('disconnect', onDisconnect);
    socket.on('monitoring:started', onMonitoringStarted);
    socket.on('monitoring:stopped', onMonitoringStopped);
    socket.on('metrics:update', onMetricsUpdate);

    return () => {
      socket.off('connect', onConnect);
      socket.off('disconnect', onDisconnect);
      socket.off('monitoring:started', onMonitoringStarted);
      socket.off('monitoring:stopped', onMonitoringStopped);
      socket.off('metrics:update', onMetricsUpdate);
      disconnectSocket();
    };
  }, []);

  const value = {
    backendStatus,
    mlStatus,
    socketConnected,
    monitoringActive,
    sessionId,
    totalObjects,
    latestObjectSpeed,
    beltSpeed,
    trackedObjects,
    speedHistory,
    refreshHealth,
    setMonitoringActive,
    setSessionId,
  };

  return <MonitoringContext.Provider value={value}>{children}</MonitoringContext.Provider>;
}

export function useMonitoringContext() {
  const ctx = useContext(MonitoringContext);
  if (!ctx) {
    throw new Error('useMonitoringContext must be used inside MonitoringProvider');
  }
  return ctx;
}
