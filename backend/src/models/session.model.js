import { getPrismaClient, isCacheMode } from '../config/database.js';
import { CacheStore } from '../utils/cacheStore.js';

export const SessionModel = {
  create(data) {
    if (isCacheMode()) return Promise.resolve(CacheStore.sessions.create(data));
    return getPrismaClient().monitoringSession.create({ data });
  },
  findAll() {
    if (isCacheMode()) return Promise.resolve(CacheStore.sessions.findAll());
    return getPrismaClient().monitoringSession.findMany({ orderBy: { startedAt: 'desc' } });
  },
  findById(id) {
    if (isCacheMode()) return Promise.resolve(CacheStore.sessions.findById(id));
    return getPrismaClient().monitoringSession.findUnique({
      where: { id },
      include: { detections: true, speedHistory: true },
    });
  },
  update(id, data) {
    if (isCacheMode()) return Promise.resolve(CacheStore.sessions.update(id, data));
    return getPrismaClient().monitoringSession.update({ where: { id }, data });
  },
};
