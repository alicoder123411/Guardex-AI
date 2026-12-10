import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const CACHE_FILE_PATH = path.resolve(__dirname, '..', '..', 'uploads', '.cache-store.json');

const defaultState = {
  videos: [],
  sessions: [],
  detections: [],
  speedHistory: [],
};

function loadStore() {
  try {
    if (fs.existsSync(CACHE_FILE_PATH)) {
      const raw = fs.readFileSync(CACHE_FILE_PATH, 'utf-8');
      const parsed = JSON.parse(raw);
      return {
        videos: Array.isArray(parsed.videos) ? parsed.videos : [],
        sessions: Array.isArray(parsed.sessions) ? parsed.sessions : [],
        detections: Array.isArray(parsed.detections) ? parsed.detections : [],
        speedHistory: Array.isArray(parsed.speedHistory) ? parsed.speedHistory : [],
      };
    }
  } catch (err) {
    console.warn('[CacheStore] Failed to load cache file, starting fresh:', err.message);
  }
  return structuredClone(defaultState);
}

const store = loadStore();

function persistStore() {
  try {
    const dir = path.dirname(CACHE_FILE_PATH);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }
    fs.writeFileSync(CACHE_FILE_PATH, JSON.stringify(store, null, 2), 'utf-8');
  } catch (err) {
    console.warn('[CacheStore] Failed to persist cache file:', err.message);
  }
}

export const CacheStore = {
  videos: {
    create(data) {
      const record = {
        id: uuidv4(),
        filename: data.filename,
        originalPath: data.originalPath,
        processedPath: data.processedPath ?? null,
        duration: data.duration ?? null,
        status: data.status ?? 'uploaded',
        createdAt: new Date().toISOString(),
      };
      store.videos.push(record);
      persistStore();
      return record;
    },
    findAll() {
      return [...store.videos].sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
    },
    findById(id) {
      const video = store.videos.find((v) => v.id === id);
      if (!video) return null;
      return {
        ...video,
        sessions: store.sessions.filter((s) => s.videoId === id),
      };
    },
    update(id, data) {
      const idx = store.videos.findIndex((v) => v.id === id);
      if (idx === -1) return null;
      store.videos[idx] = { ...store.videos[idx], ...data };
      persistStore();
      return store.videos[idx];
    },
    delete(id) {
      const idx = store.videos.findIndex((v) => v.id === id);
      if (idx === -1) return null;
      const [removed] = store.videos.splice(idx, 1);
      persistStore();
      return removed;
    },
    count() {
      return store.videos.length;
    },
  },
  sessions: {
    create(data) {
      const record = {
        id: uuidv4(),
        videoId: data.videoId ?? null,
        sourceType: data.sourceType,
        totalObjects: data.totalObjects ?? 0,
        averageBeltSpeed: data.averageBeltSpeed ?? null,
        status: data.status ?? 'pending',
        startedAt: new Date().toISOString(),
        endedAt: data.endedAt ?? null,
      };
      store.sessions.push(record);
      persistStore();
      return record;
    },
    findAll() {
      return [...store.sessions].sort((a, b) => new Date(b.startedAt) - new Date(a.startedAt));
    },
    findById(id) {
      const session = store.sessions.find((s) => s.id === id);
      if (!session) return null;
      return {
        ...session,
        detections: store.detections.filter((d) => d.sessionId === id),
        speedHistory: store.speedHistory.filter((h) => h.sessionId === id),
      };
    },
    update(id, data) {
      const idx = store.sessions.findIndex((s) => s.id === id);
      if (idx === -1) return null;
      store.sessions[idx] = { ...store.sessions[idx], ...data };
      persistStore();
      return store.sessions[idx];
    },
    count() {
      return store.sessions.length;
    },
    findRecent(limit = 10) {
      return [...store.sessions]
        .sort((a, b) => new Date(b.startedAt) - new Date(a.startedAt))
        .slice(0, limit);
    },
  },
  detections: {
    createMany(records) {
      const created = records.map((r) => ({
        id: uuidv4(),
        sessionId: r.sessionId,
        trackId: r.trackId,
        objectSpeed: r.objectSpeed ?? null,
        counted: Boolean(r.counted),
        firstSeen: r.firstSeen ?? new Date().toISOString(),
        countedAt: r.countedAt ?? null,
      }));
      store.detections.push(...created);
      persistStore();
      return { count: created.length };
    },
    findBySession(sessionId) {
      return store.detections.filter((d) => d.sessionId === sessionId);
    },
  },
};
