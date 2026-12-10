import { SessionModel } from '../models/session.model.js';
import { requestStartLiveMonitoring, requestStopLiveMonitoring } from './ml.service.js';

let activeMonitoringState = {
  active: false,
  sessionId: null,
  rtspUrl: null,
  startedAt: null,
};

export async function startLiveSession(rtspUrl, config = {}) {
  const session = await SessionModel.create({
    sourceType: 'rtsp_stream',
    status: 'active',
  });

  const mlResponse = await requestStartLiveMonitoring({
    sessionId: session.id,
    rtspUrl,
    config,
  });

  activeMonitoringState = {
    active: true,
    sessionId: session.id,
    rtspUrl,
    startedAt: session.startedAt,
  };

  return { session, mlResponse };
}

export async function stopLiveSession(sessionId) {
  const targetSessionId = sessionId || activeMonitoringState.sessionId;
  let mlResponse = null;

  if (targetSessionId) {
    mlResponse = await requestStopLiveMonitoring({ sessionId: targetSessionId }).catch(() => null);
    await SessionModel.update(targetSessionId, {
      status: 'stopped',
      endedAt: new Date(),
    }).catch(() => {});
  }

  activeMonitoringState = {
    active: false,
    sessionId: null,
    rtspUrl: null,
    startedAt: null,
  };

  return { stopped: true, sessionId: targetSessionId, mlResponse };
}

export function getLiveStatus() {
  return activeMonitoringState;
}
