import fs from 'fs';
import path from 'path';
import { v4 as uuidv4 } from 'uuid';
import { env } from '../config/environment.js';
import { STORAGE_DIRS, ensureStorageDirs } from '../middleware/upload.middleware.js';
import { requestClassicalDetection } from '../services/cv.service.js';
import { sendError, sendSuccess } from '../utils/responseHandler.js';

const STORE_FILE = path.join(STORAGE_DIRS.uploads, '.detection-store.json');

function loadDetectionStore() {
  try {
    if (fs.existsSync(STORE_FILE)) {
      const parsed = JSON.parse(fs.readFileSync(STORE_FILE, 'utf-8'));
      return {
        images: parsed.images || {},
        results: parsed.results || {},
      };
    }
  } catch {
    // Start fresh if store file is unreadable
  }
  return { images: {}, results: {} };
}

const store = loadDetectionStore();

function saveDetectionStore() {
  ensureStorageDirs();
  fs.writeFileSync(STORE_FILE, JSON.stringify(store, null, 2), 'utf-8');
}

function isValidBox(box) {
  return (
    box &&
    typeof box.x === 'number' &&
    typeof box.y === 'number' &&
    typeof box.w === 'number' &&
    typeof box.h === 'number' &&
    box.w > 0 &&
    box.h > 0
  );
}

export async function uploadImage(req, res, next) {
  try {
    if (!req.file) {
      return sendError(res, 'No image file uploaded.', 400);
    }

    const id = uuidv4();
    const record = {
      id,
      filename: req.file.originalname,
      storedFilename: req.file.filename,
      filePath: req.file.path,
      imageUrl: `http://localhost:${env.port}/storage/uploads/${req.file.filename}`,
      createdAt: new Date().toISOString(),
    };

    store.images[id] = record;
    saveDetectionStore();

    return sendSuccess(res, record, 'Image uploaded successfully', 201);
  } catch (err) {
    return next(err);
  }
}

export async function processDetection(req, res, next) {
  try {
    const { imageId, appleRef, orangeRef, config } = req.body || {};

    if (!imageId || !store.images[imageId]) {
      return sendError(res, 'Valid imageId is required.', 400);
    }

    const hasRefs = isValidBox(appleRef) && isValidBox(orangeRef);
    const imageRecord = store.images[imageId];
    const resultFilename = `annotated_${imageRecord.storedFilename}.png`;
    const outputPath = path.join(STORAGE_DIRS.results, resultFilename);

    const cvResult = await requestClassicalDetection({
      imagePath: imageRecord.filePath,
      ...(hasRefs ? { appleRef, orangeRef } : {}),
      outputPath,
      config: config || {},
    });

    const resultRecord = {
      id: imageId,
      imageId,
      originalImageUrl: imageRecord.imageUrl,
      annotatedImageUrl: `http://localhost:${env.port}/storage/results/${resultFilename}?t=${Date.now()}`,
      totalDetections: cvResult.totalDetections,
      appleCount: cvResult.appleCount,
      orangeCount: cvResult.orangeCount,
      processingTimeMs: cvResult.processingTimeMs,
      detections: cvResult.detections || [],
      completedAt: new Date().toISOString(),
    };

    store.results[imageId] = resultRecord;
    saveDetectionStore();

    return sendSuccess(res, resultRecord, 'Classical CV detection completed');
  } catch (err) {
    return next(err);
  }
}

export async function getDetectionResults(req, res, next) {
  try {
    const { id } = req.params;
    const result = store.results[id];
    if (!result) {
      return sendError(res, 'Detection results not found.', 404);
    }
    return sendSuccess(res, result);
  } catch (err) {
    return next(err);
  }
}
