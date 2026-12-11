import express from 'express';
import cors from 'cors';
import path from 'path';
import { fileURLToPath } from 'url';
import { env } from './config/environment.js';
import { checkCvHealth } from './services/cv.service.js';
import detectionRoutes from './routes/detection.routes.js';
import { notFoundMiddleware, errorMiddleware } from './middleware/error.middleware.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..', '..');

const app = express();

app.use(cors({ origin: env.frontendUrl }));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use('/storage', express.static(path.join(REPO_ROOT, 'storage')));

app.get('/api/health', async (_req, res) => {
  const cvHealth = await checkCvHealth();
  res.status(200).json({
    status: 'ok',
    service: 'classical-cv-backend',
    timestamp: new Date().toISOString(),
    services: {
      cvService: cvHealth.status,
    },
  });
});

app.use('/api/detection', detectionRoutes);

app.use(notFoundMiddleware);
app.use(errorMiddleware);

export default app;
