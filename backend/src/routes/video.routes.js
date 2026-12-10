import { Router } from 'express';
import {
  uploadVideo,
  getVideos,
  getVideo,
  processVideo,
  getVideoStatus,
  getVideoResults,
  deleteVideo,
  reportVideoProgress,
  completeVideoProcessing,
  failVideoProcessing,
} from '../controllers/video.controller.js';
import { uploadVideoMiddleware } from '../middleware/upload.middleware.js';
import { validateUuidParam } from '../middleware/validation.middleware.js';

const router = Router();

router.post('/upload', uploadVideoMiddleware.single('video'), uploadVideo);
router.get('/', getVideos);
router.get('/:id', validateUuidParam('id'), getVideo);
router.post('/:id/process', validateUuidParam('id'), processVideo);
router.get('/:id/status', validateUuidParam('id'), getVideoStatus);
router.get('/:id/results', validateUuidParam('id'), getVideoResults);
router.post('/:id/progress', validateUuidParam('id'), reportVideoProgress);
router.post('/:id/complete', validateUuidParam('id'), completeVideoProcessing);
router.post('/:id/fail', validateUuidParam('id'), failVideoProcessing);
router.delete('/:id', validateUuidParam('id'), deleteVideo);

export default router;
