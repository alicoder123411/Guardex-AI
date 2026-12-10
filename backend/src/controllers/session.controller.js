import { SessionModel } from '../models/session.model.js';
import { sendSuccess, sendError } from '../utils/responseHandler.js';

export async function getSessions(_req, res, next) {
  try {
    const sessions = await SessionModel.findAll();
    return sendSuccess(res, sessions);
  } catch (err) {
    return next(err);
  }
}

export async function getSession(req, res, next) {
  try {
    const session = await SessionModel.findById(req.params.id);
    if (!session) {
      return sendError(res, 'Session not found.', 404);
    }
    return sendSuccess(res, session);
  } catch (err) {
    return next(err);
  }
}
