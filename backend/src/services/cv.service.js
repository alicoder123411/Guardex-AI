import axios from 'axios';
import { env } from '../config/environment.js';

const cvClient = axios.create({
  baseURL: env.mlServiceUrl,
  timeout: 60000,
});

export async function checkCvHealth() {
  try {
    const { data } = await cvClient.get('/api/health', { timeout: 3000 });
    return { status: 'connected', details: data };
  } catch (error) {
    return { status: 'unavailable', message: error.message };
  }
}

export async function requestClassicalDetection(payload) {
  const { data } = await cvClient.post('/api/cv/detect', payload);
  return data;
}

export async function requestFeatureExtraction(payload) {
  const { data } = await cvClient.post('/api/cv/extract-features', payload);
  return data;
}
