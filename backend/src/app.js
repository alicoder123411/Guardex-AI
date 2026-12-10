import express from 'express';
import cors from 'cors';
import path from 'path';
import { fileURLToPath } from 'url';
import { env } from './config/environment.js';
import { checkDatabaseHealth } from './config/database.js';
import { checkMlHealth } from './services/ml.service.js';
import videoRoutes from './routes/video.routes.js';
import monitoringRoutes from './routes/monitoring.routes.js';
import analyticsRoutes from './routes/analytics.routes.js';
import sessionRoutes from './routes/session.routes.js';
import { notFoundMiddleware, errorMiddleware } from './middleware/error.middleware.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const app = express();

app.use(cors({ origin: env.frontendUrl }));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use('/uploads', express.static(path.resolve(__dirname, '..', 'uploads')));

app.get('/api/health', async (_req, res) => {
  const [dbHealth, mlHealth] = await Promise.all([checkDatabaseHealth(), checkMlHealth()]);
  res.status(200).json({
    status: 'ok',
    service: 'conveyor-ai-backend',
    timestamp: new Date().toISOString(),
    services: {
      database: dbHealth.status,
      mlService: mlHealth.status,
    },
  });
});

app.use('/api/videos', videoRoutes);
app.use('/api/monitoring', monitoringRoutes);
app.use('/api/analytics', analyticsRoutes);
app.use('/api/sessions', sessionRoutes);

app.use(notFoundMiddleware);
app.use(errorMiddleware);

export default app;
