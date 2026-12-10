import { sendError } from '../utils/responseHandler.js';

export function notFoundMiddleware(req, res) {
  return sendError(res, `Route not found: ${req.method} ${req.originalUrl}`, 404);
}

export function errorMiddleware(err, _req, res, _next) {
  const statusCode = err.statusCode || (err.code === 'LIMIT_FILE_SIZE' ? 400 : 500);
  const message =
    err.code === 'LIMIT_FILE_SIZE'
      ? 'Uploaded video exceeds the maximum allowed file size.'
      : err.message || 'Internal server error';

  if (statusCode >= 500) {
    console.error('[Backend Error]', err);
  }

  return sendError(res, message, statusCode);
}
