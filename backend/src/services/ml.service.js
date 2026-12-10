import axios from 'axios';
import { env } from '../config/environment.js';

const mlClient = axios.create({
  baseURL: env.mlServiceUrl,
  timeout: 30000,
});

export async function checkMlHealth() {
  try {
    const { data } = await mlClient.get('/api/health', { timeout: 3000 });
    return { status: 'connected', details: data };
  } catch (error) {
    return { status: 'unavailable', message: error.message };
  }
}

export async function requestVideoProcessing(payload) {
  const { data } = await mlClient.post('/api/ml/process-video', payload);
  return data;
}

export async function requestStartLiveMonitoring(payload) {
  const { data } = await mlClient.post('/api/ml/live/start', payload);
  return data;
}

export async function requestStopLiveMonitoring(payload) {
  const { data } = await mlClient.post('/api/ml/live/stop', payload);
  return data;
}
