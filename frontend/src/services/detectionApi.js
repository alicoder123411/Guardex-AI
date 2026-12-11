import api from './api';

export async function uploadImage(file, onUploadProgress) {
  const formData = new FormData();
  formData.append('image', file);
  const { data } = await api.post('/detection/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress,
  });
  return data;
}

export async function processDetection({ imageId, appleRef, orangeRef, config = {} }) {
  const { data } = await api.post('/detection/process', {
    imageId,
    appleRef,
    orangeRef,
    config,
  });
  return data;
}

export async function getDetectionResults(imageId) {
  const { data } = await api.get(`/detection/${imageId}/results`);
  return data;
}
