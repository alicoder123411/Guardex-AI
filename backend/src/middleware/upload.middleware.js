import multer from 'multer';
import path from 'path';
import { v4 as uuidv4 } from 'uuid';
import { env } from '../config/environment.js';
import { UPLOAD_DIRS, ensureUploadDirs } from '../utils/fileManager.js';

ensureUploadDirs();

const ALLOWED_EXTENSIONS = new Set(['.mp4', '.avi', '.mov', '.mkv']);

const storage = multer.diskStorage({
  destination: (_req, _file, cb) => {
    ensureUploadDirs();
    cb(null, UPLOAD_DIRS.original);
  },
  filename: (_req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    cb(null, `${uuidv4()}${ext}`);
  },
});

function fileFilter(_req, file, cb) {
  const ext = path.extname(file.originalname).toLowerCase();
  if (!ALLOWED_EXTENSIONS.has(ext)) {
    const err = new Error('Unsupported video format. Allowed: MP4, AVI, MOV, MKV.');
    err.statusCode = 400;
    return cb(err);
  }
  return cb(null, true);
}

export const uploadVideoMiddleware = multer({
  storage,
  fileFilter,
  limits: {
    fileSize: env.maxVideoSizeBytes,
  },
});
