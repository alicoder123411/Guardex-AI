import api from './api';

export async function uploadVideo(file, onUploadProgress) {
  const formData = new FormData();
  formData.append('video', file);
  const { data } = await api.post('/videos/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress,
  });
  return data;
}

export async function listVideos() {
  const { data } = await api.get('/videos');
  return data;
}

export async function getVideo(id) {
  const { data } = await api.get(`/videos/${id}`);
  return data;
}

export async function processVideo(id, options = {}) {
  const { data } = await api.post(`/videos/${id}/process`, options);
  return data;
}

export async function getVideoStatus(id) {
  const { data } = await api.get(`/videos/${id}/status`);
  return data;
}

export async function getVideoResults(id) {
  const { data } = await api.get(`/videos/${id}/results`);
  return data;
}

export async function deleteVideo(id) {
  const { data } = await api.delete(`/videos/${id}`);
  return data;
}
