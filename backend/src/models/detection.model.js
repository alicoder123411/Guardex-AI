import { getPrismaClient, isCacheMode } from '../config/database.js';
import { CacheStore } from '../utils/cacheStore.js';

export const DetectionModel = {
  createMany(records) {
    if (isCacheMode()) return Promise.resolve(CacheStore.detections.createMany(records));
    return getPrismaClient().objectDetection.createMany({ data: records });
  },
  findBySession(sessionId) {
    if (isCacheMode()) return Promise.resolve(CacheStore.detections.findBySession(sessionId));
    return getPrismaClient().objectDetection.findMany({
      where: { sessionId },
      orderBy: { firstSeen: 'asc' },
    });
  },
};
