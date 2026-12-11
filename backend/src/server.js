import http from 'http';
import app from './app.js';
import { env } from './config/environment.js';
import { ensureStorageDirs } from './middleware/upload.middleware.js';

ensureStorageDirs();

const server = http.createServer(app);

server.listen(env.port, () => {
  console.log(`[Backend] Classical CV server listening on http://localhost:${env.port}`);
});
