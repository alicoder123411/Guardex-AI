import { useEffect } from 'react';
import { getSocket } from '../services/socketService';

export function useSocket(eventName, handler) {
  useEffect(() => {
    if (!eventName || typeof handler !== 'function') return undefined;
    const socket = getSocket();
    socket.on(eventName, handler);
    return () => {
      socket.off(eventName, handler);
    };
  }, [eventName, handler]);
}
