import { startLiveSession, stopLiveSession, getLiveStatus } from '../services/monitoring.service.js';
import { emitMonitoringEvent } from '../sockets/monitoring.socket.js';
import { sendSuccess } from '../utils/responseHandler.js';

export async function startMonitoring(req, res, next) {
  try {
    const { rtspUrl, ...config } = req.body;
    const result = await startLiveSession(rtspUrl, config);
    emitMonitoringEvent('monitoring:started', {
      sessionId: result.session.id,
      sourceType: 'rtsp_stream',
      timestamp: new Date().toISOString(),
    });
    return sendSuccess(res, result, 'Live monitoring started');
  } catch (err) {
    return next(err);
  }
}

export async function stopMonitoring(req, res, next) {
  try {
    const { sessionId } = req.body || {};
    const result = await stopLiveSession(sessionId);
    emitMonitoringEvent('monitoring:stopped', {
      sessionId: result.sessionId,
      timestamp: new Date().toISOString(),
    });
    return sendSuccess(res, result, 'Live monitoring stopped');
  } catch (err) {
    return next(err);
  }
}

export async function getMonitoringStatus(_req, res, next) {
  try {
    const status = getLiveStatus();
    return sendSuccess(res, status);
  } catch (err) {
    return next(err);
  }
}

export async function reportLiveMetrics(req, res, next) {
  try {
    const {
      sessionId,
      totalObjects,
      averageObjectSpeed,
      beltSpeed,
      beltStatus,
      trackedObjects,
    } = req.body || {};

    const timestamp = new Date().toLocaleTimeString();
    emitMonitoringEvent('metrics:update', {
      sessionId,
      totalObjects,
      averageObjectSpeed,
      beltSpeed,
      beltStatus,
      trackedObjects,
      timestamp,
    });
    emitMonitoringEvent('belt:speed', {
      sessionId,
      beltSpeed,
      beltStatus,
      timestamp,
    });

    return sendSuccess(res, { received: true });
  } catch (err) {
    return next(err);
  }
}
