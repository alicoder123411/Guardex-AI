import { getAnalyticsSummary } from '../services/analytics.service.js';
import { sendSuccess } from '../utils/responseHandler.js';

export async function getSummary(_req, res, next) {
  try {
    const summary = await getAnalyticsSummary();
    return sendSuccess(res, summary);
  } catch (err) {
    return next(err);
  }
}
