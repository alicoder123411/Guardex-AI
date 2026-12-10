import { PrismaClient } from '@prisma/client';
import { env } from './environment.js';

let prisma = null;

export function isCacheMode() {
  return env.storageMode === 'cache';
}

export function getPrismaClient() {
  if (!prisma) {
    prisma = new PrismaClient({
      log: process.env.NODE_ENV === 'development' ? ['warn', 'error'] : ['error'],
    });
  }
  return prisma;
}

export async function checkDatabaseHealth() {
  if (isCacheMode()) {
    return { status: 'cache' };
  }
  if (!process.env.DATABASE_URL) {
    return { status: 'unconfigured', message: 'DATABASE_URL is not set' };
  }
  try {
    const client = getPrismaClient();
    await client.$queryRaw`SELECT 1`;
    return { status: 'connected' };
  } catch (error) {
    return { status: 'unavailable', message: error.message };
  }
}
