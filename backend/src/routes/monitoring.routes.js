import { Router } from 'express';
import {
  startMonitoring,
  stopMonitoring,
  getMonitoringStatus,
  reportLiveMetrics,
} from '../controllers/monitoring.controller.js';
import { validateStartMonitoring } from '../middleware/validation.middleware.js';

const router = Router();

router.post('/start', validateStartMonitoring, startMonitoring);
router.post('/stop', stopMonitoring);
router.get('/status', getMonitoringStatus);
router.post('/metrics', reportLiveMetrics);

export default router;
