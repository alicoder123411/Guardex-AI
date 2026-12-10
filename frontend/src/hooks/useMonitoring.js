import { useState, useCallback } from 'react';
import { startMonitoring, stopMonitoring, getMonitoringStatus } from '../services/monitoringService';
import { useMonitoringContext } from '../context/MonitoringContext';

export function useMonitoring() {
  const ctx = useMonitoringContext();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const start = useCallback(
    async (rtspUrl, config = {}) => {
      setLoading(true);
      setError(null);
      try {
        const res = await startMonitoring(rtspUrl, config);
        ctx.setMonitoringActive(true);
        ctx.setSessionId(res?.data?.sessionId || null);
        return res;
      } catch (err) {
        const msg = err.response?.data?.message || err.message || 'Failed to start monitoring';
        setError(msg);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [ctx]
  );

  const stop = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await stopMonitoring(ctx.sessionId);
      ctx.setMonitoringActive(false);
      return res;
    } catch (err) {
      const msg = err.response?.data?.message || err.message || 'Failed to stop monitoring';
      setError(msg);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [ctx]);

  const refreshStatus = useCallback(async () => {
    try {
      const res = await getMonitoringStatus();
      const active = Boolean(res?.data?.active);
      ctx.setMonitoringActive(active);
      ctx.setSessionId(res?.data?.sessionId || null);
      return res;
    } catch (err) {
      setError(err.response?.data?.message || err.message);
      return null;
    }
  }, [ctx]);

  return {
    ...ctx,
    loading,
    error,
    start,
    stop,
    refreshStatus,
  };
}
