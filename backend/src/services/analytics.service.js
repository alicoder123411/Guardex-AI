import { getPrismaClient, isCacheMode } from '../config/database.js';
import { CacheStore } from '../utils/cacheStore.js';

export async function getAnalyticsSummary() {
  if (isCacheMode()) {
    return {
      totalVideos: CacheStore.videos.count(),
      totalSessions: CacheStore.sessions.count(),
      recentSessions: CacheStore.sessions.findRecent(10),
    };
  }

  const prisma = getPrismaClient();
  const [totalVideos, totalSessions, recentSessions] = await Promise.all([
    prisma.video.count(),
    prisma.monitoringSession.count(),
    prisma.monitoringSession.findMany({
      take: 10,
      orderBy: { startedAt: 'desc' },
    }),
  ]);

  return {
    totalVideos,
    totalSessions,
    recentSessions,
  };
}
