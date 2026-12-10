import { getIO } from './socket.js';

export function registerMonitoringSocket(socket) {
  socket.on('monitoring:subscribe', (payload) => {
    if (payload?.sessionId) {
      socket.join(`session:${payload.sessionId}`);
    }
  });
}

export function emitMonitoringEvent(eventName, payload, sessionId = null) {
  const io = getIO();
  if (!io) return;
  if (sessionId) {
    io.to(`session:${sessionId}`).emit(eventName, payload);
  } else {
    io.emit(eventName, payload);
  }
}
