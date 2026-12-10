import dotenv from 'dotenv';

dotenv.config();

export const env = {
  port: Number(process.env.PORT) || 5000,
  nodeEnv: process.env.NODE_ENV || 'development',
  storageMode: (process.env.STORAGE_MODE || 'postgres').toLowerCase(),
  databaseUrl: process.env.DATABASE_URL || '',
  mlServiceUrl: process.env.ML_SERVICE_URL || 'http://localhost:8000',
  frontendUrl: process.env.FRONTEND_URL || 'http://localhost:5173',
  maxVideoSizeBytes: (Number(process.env.MAX_VIDEO_SIZE_MB) || 500) * 1024 * 1024,
};
