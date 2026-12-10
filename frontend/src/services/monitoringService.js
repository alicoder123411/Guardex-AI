import api from './api';

export async function startMonitoring(rtspUrl, config = {}) {
  const { data } = await api.post('/monitoring/start', { rtspUrl, ...config });
  return data;
}

export async function stopMonitoring(sessionId) {
  const { data } = await api.post('/monitoring/stop', { sessionId });
  return data;
}

export async function getMonitoringStatus() {
  const { data } = await api.get('/monitoring/status');
  return data;
}
