import { getCache } from '@vercel/functions';

const ROOM_TTL_SECONDS = 14400; // 4 giờ
const KEY_PREFIX = 'mvvn:room:';

const warmRoomMirrors = new Map();
const roomLocks = new Map();

function pickFresherRecord(a, b) {
  if (!a) return b || null;
  if (!b) return a || null;
  const va = Number(a.version || 0);
  const vb = Number(b.version || 0);
  if (vb !== va) return vb > va ? b : a;
  return Number(b.updatedAt || 0) >= Number(a.updatedAt || 0) ? b : a;
}

class UpstashRedisRoomStore {
  constructor(url, token) {
    this.kind = 'upstash-redis';
    this.url = url.replace(/\/+$/, '');
    this.token = token;
  }

  async _cmd(args) {
    const res = await fetch(this.url, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${this.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(args)
    });
    if (!res.ok) {
      const txt = await res.text().catch(() => '');
      throw new Error(`Upstash HTTP ${res.status}: ${txt}`);
    }
    return res.json();
  }

  async get(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return null;
    const data = await this._cmd(['GET', `${KEY_PREFIX}${code}`]);
    if (!data || data.result == null) return null;
    return typeof data.result === 'string' ? JSON.parse(data.result) : data.result;
  }

  async set(roomCode, record) {
    const code = String(roomCode || '').trim().toUpperCase();
    await this._cmd([
      'SET',
      `${KEY_PREFIX}${code}`,
      JSON.stringify(record),
      'EX',
      String(ROOM_TTL_SECONDS)
    ]);
    return record;
  }
}

class FirebaseRtdbRoomStore {
  constructor(baseUrl, secret = '') {
    this.kind = 'firebase-rtdb';
    this.baseUrl = baseUrl.replace(/\/+$/, '');
    this.secret = secret;
  }

  _endpoint(roomCode) {
    const code = encodeURIComponent(String(roomCode || '').trim().toUpperCase());
    const auth = this.secret ? `?auth=${encodeURIComponent(this.secret)}` : '';
    return `${this.baseUrl}/mvvn_rooms/${code}.json${auth}`;
  }

  async get(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return null;
    const res = await fetch(this._endpoint(code), { method: 'GET' });
    if (!res.ok) {
      throw new Error(`Firebase RTDB GET ${res.status}`);
    }
    const data = await res.json();
    return data && typeof data === 'object' ? data : null;
  }

  async set(roomCode, record) {
    const code = String(roomCode || '').trim().toUpperCase();
    const res = await fetch(this._endpoint(code), {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(record)
    });
    if (!res.ok) {
      throw new Error(`Firebase RTDB PUT ${res.status}`);
    }
    return record;
  }
}

class VercelRuntimeRoomStore {
  constructor() {
    this.kind = 'vercel-runtime-cache';
    this.runtimeStore = getCache({ namespace: 'mvvn-rooms-v1' });
  }

  async get(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return null;
    const localRec = warmRoomMirrors.get(code) || null;
    let remoteRec = null;
    try {
      remoteRec = await this.runtimeStore.get(`${KEY_PREFIX}${code}`);
    } catch (err) {
      console.error('[OnlineRoomStore] RuntimeCache get error:', err);
    }
    const chosen = pickFresherRecord(localRec, remoteRec);
    if (chosen) {
      warmRoomMirrors.set(code, chosen);
    }
    return chosen ? structuredClone(chosen) : null;
  }

  async set(roomCode, record) {
    const code = String(roomCode || '').trim().toUpperCase();
    const cloned = structuredClone(record);
    warmRoomMirrors.set(code, cloned);
    await this.runtimeStore.set(`${KEY_PREFIX}${code}`, cloned, {
      ttl: ROOM_TTL_SECONDS,
      name: `room-${code}`
    });
    return cloned;
  }
}

class MemoryRoomStore {
  constructor() {
    this.kind = 'in-memory';
  }

  async get(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return null;
    const rec = warmRoomMirrors.get(code);
    return rec ? structuredClone(rec) : null;
  }

  async set(roomCode, record) {
    const code = String(roomCode || '').trim().toUpperCase();
    const cloned = structuredClone(record);
    warmRoomMirrors.set(code, cloned);
    return cloned;
  }
}

let cachedStore = null;

export function getRoomStore() {
  if (cachedStore) return cachedStore;

  const upstashUrl = process.env.UPSTASH_REDIS_REST_URL || process.env.KV_REST_API_URL;
  const upstashToken = process.env.UPSTASH_REDIS_REST_TOKEN || process.env.KV_REST_API_TOKEN;
  if (upstashUrl && upstashToken) {
    cachedStore = new UpstashRedisRoomStore(upstashUrl, upstashToken);
    return cachedStore;
  }

  if (process.env.FIREBASE_RTDB_URL) {
    cachedStore = new FirebaseRtdbRoomStore(
      process.env.FIREBASE_RTDB_URL,
      process.env.FIREBASE_RTDB_SECRET || ''
    );
    return cachedStore;
  }

  if (process.env.VERCEL || process.env.VERCEL_ENV) {
    try {
      cachedStore = new VercelRuntimeRoomStore();
      return cachedStore;
    } catch (err) {
      console.error('[OnlineRoomStore] Fallback to memory store:', err);
    }
  }

  cachedStore = new MemoryRoomStore();
  return cachedStore;
}

export function describeStoreKind() {
  return getRoomStore().kind;
}

export function resetMemoryStoreForTests() {
  warmRoomMirrors.clear();
  cachedStore = null;
}

export async function withRoomLock(roomCode, fn) {
  const key = String(roomCode || 'GLOBAL').trim().toUpperCase();
  const prev = roomLocks.get(key) || Promise.resolve();
  let release;
  const next = new Promise((resolve) => {
    release = resolve;
  });
  roomLocks.set(key, next);
  try {
    await prev;
    return await fn();
  } finally {
    release();
    if (roomLocks.get(key) === next) {
      roomLocks.delete(key);
    }
  }
}
