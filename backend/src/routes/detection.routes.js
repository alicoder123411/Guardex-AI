import { Router } from 'express';
import {
  uploadImage,
  processDetection,
  getDetectionResults,
} from '../controllers/detection.controller.js';
import { uploadImageMiddleware } from '../middleware/upload.middleware.js';
import { validateUuidParam } from '../middleware/validation.middleware.js';

const router = Router();

router.post('/upload', uploadImageMiddleware.single('image'), uploadImage);
router.post('/process', processDetection);
router.get('/:id/results', validateUuidParam('id'), getDetectionResults);

export default router;
