import { useState, useCallback, useEffect } from 'react';
import { uploadVideo, processVideo, getVideoStatus, getVideoResults } from '../services/videoService';
import { getSocket } from '../services/socketService';

export function useVideoUpload() {
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [processingStatus, setProcessingStatus] = useState(null);
  const [processingProgress, setProcessingProgress] = useState(0);
  const [processingMessage, setProcessingMessage] = useState('');
  const [videoRecord, setVideoRecord] = useState(null);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleUpload = useCallback(async (file) => {
    setUploading(true);
    setUploadProgress(0);
    setProcessingStatus(null);
    setProcessingProgress(0);
    setProcessingMessage('');
    setError(null);
    setResults(null);
    try {
      const response = await uploadVideo(file, (event) => {
        if (event.total) {
          setUploadProgress(Math.round((event.loaded * 100) / event.total));
        }
      });
      setVideoRecord(response?.data || response);
      return response;
    } catch (err) {
      const msg = err.response?.data?.message || err.message || 'Upload failed';
      setError(msg);
      throw err;
    } finally {
      setUploading(false);
    }
  }, []);

  const fetchResults = useCallback(async (videoId) => {
    const response = await getVideoResults(videoId);
    setResults(response?.data || response);
    return response;
  }, []);

  const startProcessing = useCallback(async (videoId, options = {}) => {
    setError(null);
    setProcessingProgress(0);
    setProcessingMessage('Running YOLO detection, ByteTrack, and optical flow...');
    try {
      const response = await processVideo(videoId, options);
      setProcessingStatus('processing');
      return response;
    } catch (err) {
      const msg = err.response?.data?.message || err.message || 'Processing request failed';
      setError(msg);
      throw err;
    }
  }, []);

  const fetchStatus = useCallback(async (videoId) => {
    const response = await getVideoStatus(videoId);
    const status = response?.data?.status || response?.status || null;
    setProcessingStatus(status);
    return status;
  }, []);

  // Subscribe to Socket.IO processing events for the active video
  useEffect(() => {
    const videoId = videoRecord?.id;
    if (!videoId) return undefined;

    const socket = getSocket();

    const onProgress = (payload) => {
      if (payload?.videoId !== videoId) return;
      setProcessingStatus('processing');
      setProcessingProgress(payload.progress ?? 0);
      setProcessingMessage(`Processing frames (${payload.progress ?? 0}%) — Counted: ${payload.totalObjects ?? 0}`);
    };

    const onCompleted = async (payload) => {
      if (payload?.videoId !== videoId) return;
      setProcessingStatus('completed');
      setProcessingProgress(100);
      setProcessingMessage('Video processing completed.');
      await fetchResults(videoId).catch(() => {});
    };

    const onError = (payload) => {
      if (payload?.videoId !== videoId) return;
      setProcessingStatus('error');
      setError(payload?.message || 'Video processing failed.');
      setProcessingMessage('Processing failed.');
    };

    socket.on('processing:progress', onProgress);
    socket.on('processing:completed', onCompleted);
    socket.on('processing:error', onError);

    return () => {
      socket.off('processing:progress', onProgress);
      socket.off('processing:completed', onCompleted);
      socket.off('processing:error', onError);
    };
  }, [videoRecord?.id, fetchResults]);

  // Fallback status polling while processing is active
  useEffect(() => {
    const videoId = videoRecord?.id;
    if (!videoId || processingStatus !== 'processing') return undefined;

    const timer = setInterval(async () => {
      try {
        const status = await fetchStatus(videoId);
        if (status === 'completed') {
          setProcessingProgress(100);
          setProcessingMessage('Video processing completed.');
          await fetchResults(videoId);
        } else if (status === 'error') {
          setError('Video processing failed.');
        }
      } catch {
        // Ignore transient poll errors
      }
    }, 2500);

    return () => clearInterval(timer);
  }, [videoRecord?.id, processingStatus, fetchStatus, fetchResults]);

  return {
    uploading,
    uploadProgress,
    processingStatus,
    processingProgress,
    processingMessage,
    videoRecord,
    results,
    error,
    handleUpload,
    startProcessing,
    fetchStatus,
    fetchResults,
  };
}
