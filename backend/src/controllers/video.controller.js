import path from 'path';
import {
  registerUploadedVideo,
  listAllVideos,
  getVideoById,
  triggerVideoProcessing,
  removeVideo,
} from '../services/video.service.js';
import { VideoModel } from '../models/video.model.js';
import { SessionModel } from '../models/session.model.js';
import { DetectionModel } from '../models/detection.model.js';
import { emitMonitoringEvent } from '../sockets/monitoring.socket.js';
import { env } from '../config/environment.js';
import { sendSuccess, sendError } from '../utils/responseHandler.js';

export async function uploadVideo(req, res, next) {
  try {
    if (!req.file) {
      return sendError(res, 'No video file uploaded.', 400);
    }
    const video = await registerUploadedVideo(req.file);
    return sendSuccess(res, video, 'Video uploaded successfully', 201);
  } catch (err) {
    return next(err);
  }
}

export async function getVideos(_req, res, next) {
  try {
    const videos = await listAllVideos();
    return sendSuccess(res, videos);
  } catch (err) {
    return next(err);
  }
}

export async function getVideo(req, res, next) {
  try {
    const video = await getVideoById(req.params.id);
    if (!video) {
      return sendError(res, 'Video not found.', 404);
    }
    return sendSuccess(res, video);
  } catch (err) {
    return next(err);
  }
}

export async function processVideo(req, res, next) {
  try {
    const result = await triggerVideoProcessing(req.params.id, req.body || {});
    return sendSuccess(res, result, 'Video processing initiated', 202);
  } catch (err) {
    return next(err);
  }
}

export async function getVideoStatus(req, res, next) {
  try {
    const video = await getVideoById(req.params.id);
    if (!video) {
      return sendError(res, 'Video not found.', 404);
    }
    return sendSuccess(res, { id: video.id, status: video.status });
  } catch (err) {
    return next(err);
  }
}

export async function getVideoResults(req, res, next) {
  try {
    const video = await getVideoById(req.params.id);
    if (!video) {
      return sendError(res, 'Video not found.', 404);
    }
    const sessions = video.sessions || [];
    const latestSession = sessions[sessions.length - 1] || null;
    const processedVideoUrl = video.processedPath
      ? `http://localhost:${env.port}/uploads/processed/${path.basename(video.processedPath)}`
      : null;

    return sendSuccess(res, {
      id: video.id,
      status: video.status,
      duration: video.duration,
      processedPath: video.processedPath,
      processedVideoUrl,
      totalObjects: latestSession?.totalObjects ?? 0,
      averageObjectSpeed: latestSession?.averageObjectSpeed ?? null,
      averageBeltSpeed: latestSession?.averageBeltSpeed ?? null,
      sessions,
    });
  } catch (err) {
    return next(err);
  }
}

export async function reportVideoProgress(req, res, next) {
  try {
    const { progress, totalObjects, averageObjectSpeed, beltSpeed, trackedObjects, sessionId } = req.body || {};
    emitMonitoringEvent('processing:progress', {
      videoId: req.params.id,
      sessionId,
      progress: progress ?? 0,
      totalObjects,
      averageObjectSpeed,
      beltSpeed,
    });
    emitMonitoringEvent('metrics:update', {
      sessionId,
      totalObjects,
      averageObjectSpeed,
      beltSpeed,
      trackedObjects,
      timestamp: new Date().toLocaleTimeString(),
    });
    return sendSuccess(res, { received: true });
  } catch (err) {
    return next(err);
  }
}

export async function completeVideoProcessing(req, res, next) {
  try {
    const {
      sessionId,
      processedPath,
      duration,
      totalObjects,
      averageObjectSpeed,
      averageBeltSpeed,
      detections,
    } = req.body || {};

    await VideoModel.update(req.params.id, {
      status: 'completed',
      ...(processedPath ? { processedPath } : {}),
      ...(duration !== undefined ? { duration } : {}),
    });

    if (sessionId) {
      await SessionModel.update(sessionId, {
        status: 'completed',
        totalObjects: totalObjects ?? 0,
        averageBeltSpeed: averageBeltSpeed ?? null,
        averageObjectSpeed: averageObjectSpeed ?? null,
        endedAt: new Date(),
      });

      if (Array.isArray(detections) && detections.length > 0) {
        await DetectionModel.createMany(
          detections.map((d) => ({
            sessionId,
            trackId: d.trackId,
            objectSpeed: d.objectSpeed ?? null,
            counted: Boolean(d.counted),
          }))
        );
      }
    }

    emitMonitoringEvent('processing:completed', {
      videoId: req.params.id,
      sessionId,
      totalObjects: totalObjects ?? 0,
      averageObjectSpeed: averageObjectSpeed ?? null,
      averageBeltSpeed: averageBeltSpeed ?? null,
    });

    return sendSuccess(res, { completed: true });
  } catch (err) {
    return next(err);
  }
}

export async function failVideoProcessing(req, res, next) {
  try {
    const { sessionId, error } = req.body || {};
    await VideoModel.update(req.params.id, { status: 'error' }).catch(() => {});
    if (sessionId) {
      await SessionModel.update(sessionId, { status: 'error', endedAt: new Date() }).catch(() => {});
    }
    emitMonitoringEvent('processing:error', {
      videoId: req.params.id,
      sessionId,
      message: error || 'Video processing failed.',
    });
    return sendSuccess(res, { recorded: true });
  } catch (err) {
    return next(err);
  }
}

export async function deleteVideo(req, res, next) {
  try {
    const result = await removeVideo(req.params.id);
    return sendSuccess(res, result, 'Video deleted successfully');
  } catch (err) {
    return next(err);
  }
}
