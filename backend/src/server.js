import http from 'http';
import app from './app.js';
import { env } from './config/environment.js';
import { initializeSocket } from './sockets/socket.js';
import { ensureUploadDirs } from './utils/fileManager.js';

ensureUploadDirs();

const server = http.createServer(app);
initializeSocket(server);

server.listen(env.port, () => {
  console.log(`[Backend] ConveyorAI Node.js server listening on http://localhost:${env.port}`);
});
