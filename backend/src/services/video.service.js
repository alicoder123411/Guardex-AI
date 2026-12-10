import path from 'path';
import { VideoModel } from '../models/video.model.js';
import { SessionModel } from '../models/session.model.js';
import { UPLOAD_DIRS, deleteFileIfExists } from '../utils/fileManager.js';
import { requestVideoProcessing } from './ml.service.js';

export async function registerUploadedVideo(file) {
  return VideoModel.create({
    filename: file.originalname,
    originalPath: file.path,
    status: 'uploaded',
  });
}

export async function listAllVideos() {
  return VideoModel.findAll();
}

export async function getVideoById(id) {
  return VideoModel.findById(id);
}

export async function triggerVideoProcessing(id, options = {}) {
  const video = await VideoModel.findById(id);
  if (!video) {
    const err = new Error('Video not found.');
    err.statusCode = 404;
    throw err;
  }

  const processedFilename = `processed_${path.basename(video.originalPath)}`;
  const processedPath = path.join(UPLOAD_DIRS.processed, processedFilename);

  const session = await SessionModel.create({
    videoId: video.id,
    sourceType: 'video_upload',
    status: 'processing',
  });

  await VideoModel.update(video.id, { status: 'processing', processedPath });

  // Dispatch asynchronously to Python ML service without blocking request thread
  requestVideoProcessing({
    videoId: video.id,
    sessionId: session.id,
    inputPath: video.originalPath,
    outputPath: processedPath,
    options,
  }).catch(async (err) => {
    console.error('[VideoProcessing] Failed to dispatch to ML service:', err.message);
    await VideoModel.update(video.id, { status: 'error' }).catch(() => {});
    await SessionModel.update(session.id, { status: 'error', endedAt: new Date() }).catch(() => {});
  });

  return { videoId: video.id, sessionId: session.id, status: 'processing' };
}

export async function removeVideo(id) {
  const video = await VideoModel.findById(id);
  if (!video) {
    const err = new Error('Video not found.');
    err.statusCode = 404;
    throw err;
  }
  deleteFileIfExists(video.originalPath);
  deleteFileIfExists(video.processedPath);
  await VideoModel.delete(id);
  return { deleted: true, id };
}
