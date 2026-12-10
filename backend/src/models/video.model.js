import { getPrismaClient, isCacheMode } from '../config/database.js';
import { CacheStore } from '../utils/cacheStore.js';

export const VideoModel = {
  create(data) {
    if (isCacheMode()) return Promise.resolve(CacheStore.videos.create(data));
    return getPrismaClient().video.create({ data });
  },
  findAll() {
    if (isCacheMode()) return Promise.resolve(CacheStore.videos.findAll());
    return getPrismaClient().video.findMany({ orderBy: { createdAt: 'desc' } });
  },
  findById(id) {
    if (isCacheMode()) return Promise.resolve(CacheStore.videos.findById(id));
    return getPrismaClient().video.findUnique({ where: { id }, include: { sessions: true } });
  },
  update(id, data) {
    if (isCacheMode()) return Promise.resolve(CacheStore.videos.update(id, data));
    return getPrismaClient().video.update({ where: { id }, data });
  },
  delete(id) {
    if (isCacheMode()) return Promise.resolve(CacheStore.videos.delete(id));
    return getPrismaClient().video.delete({ where: { id } });
  },
};
