import { sendError } from '../utils/responseHandler.js';

const UUID_REGEX = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

export function validateUuidParam(paramName = 'id') {
  return (req, res, next) => {
    const value = req.params[paramName];
    if (!value || !UUID_REGEX.test(value)) {
      return sendError(res, `Invalid UUID for parameter '${paramName}'.`, 400);
    }
    return next();
  };
}

export function validateStartMonitoring(req, res, next) {
  const { rtspUrl } = req.body || {};
  if (!rtspUrl || typeof rtspUrl !== 'string' || !rtspUrl.trim().startsWith('rtsp://')) {
    return sendError(res, 'A valid rtspUrl starting with rtsp:// is required.', 400);
  }
  return next();
}
