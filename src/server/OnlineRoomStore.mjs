import { getCache, waitUntil } from '@vercel/functions';

const ROOM_TTL_SECONDS = 14400; // 4 giờ cho Upstash / Runtime Cache
const RTDB_DEFAULT_TTL_SEC = 43200; // 12 giờ cho Firebase RTDB
const RTDB_GC_COOLDOWN_MS = 30 * 60 * 1000; // Chạy dọn phòng hết hạn tối đa mỗi 30 phút/instance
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

function isExpiredRecord(rec, now = Date.now()) {
  return Boolean(rec && rec.expiresAt && Number(rec.expiresAt) <= now);
}

function extractMetaFromRecord(rec) {
  if (!rec || typeof rec !== 'object') return null;
  return {
    version: Number(rec.version || 1),
    updatedAt: Number(rec.updatedAt || 0),
    expiresAt: Number(rec.expiresAt || 0),
    shouldBotAct: Boolean(rec.shouldBotAct)
  };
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
    const rec = typeof data.result === 'string' ? JSON.parse(data.result) : data.result;
    return isExpiredRecord(rec) ? null : rec;
  }

  async getMeta(roomCode) {
    const rec = await this.get(roomCode);
    return extractMetaFromRecord(rec);
  }

  async set(roomCode, record, ttlSec = ROOM_TTL_SECONDS) {
    const code = String(roomCode || '').trim().toUpperCase();
    const ttl = Math.max(60, Number(ttlSec) || ROOM_TTL_SECONDS);
    const saved = { ...record, expiresAt: Date.now() + ttl * 1000 };
    await this._cmd([
      'SET',
      `${KEY_PREFIX}${code}`,
      JSON.stringify(saved),
      'EX',
      String(ttl)
    ]);
    return saved;
  }
}

export class FirebaseRtdbRoomStore {
  constructor(baseUrl, options = {}) {
    this.kind = 'firebase-rtdb';
    this.baseUrl = String(baseUrl || '').replace(/\/+$/, '');
    const opts = typeof options === 'string' ? { secret: options } : (options || {});
    this.secret = opts.secret || '';
    const rawRoot = opts.root || (this.secret ? `srv_${this.secret}` : 'monopoly_viet');
    this.root = String(rawRoot).replace(/^\/+|\/+$/g, '');
    this.auth = opts.auth || '';
    this._fetch = opts.fetchImpl || globalThis.fetch.bind(globalThis);
    this._gcCooldownMs = typeof opts.gcCooldownMs === 'number' ? opts.gcCooldownMs : RTDB_GC_COOLDOWN_MS;
    this._waitUntil = typeof opts.waitUntilImpl === 'function' ? opts.waitUntilImpl : null;
    this._syncGc = Boolean(opts.syncGc);
    this._lastGcAt = 0;
  }

  _endpoint(subPath = '', queryStr = '') {
    const cleanSub = subPath ? `/${String(subPath).replace(/^\/+|\/+$/g, '')}` : '';
    const qs = [];
    if (queryStr) qs.push(queryStr);
    if (this.auth) qs.push(`auth=${encodeURIComponent(this.auth)}`);
    const suffix = qs.length ? `?${qs.join('&')}` : '';
    return `${this.baseUrl}/${this.root}${cleanSub}.json${suffix}`;
  }

  async getMeta(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return null;
    const res = await this._fetch(this._endpoint(`meta/${encodeURIComponent(code)}`), {
      method: 'GET'
    });
    if (!res.ok) {
      throw new Error(`Firebase RTDB GET meta ${res.status}`);
    }
    const data = await res.json();
    if (!data || typeof data !== 'object' || isExpiredRecord(data)) {
      return null;
    }
    return extractMetaFromRecord(data);
  }

  async get(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return null;
    const res = await this._fetch(this._endpoint(`rooms/${encodeURIComponent(code)}`), {
      method: 'GET'
    });
    if (!res.ok) {
      throw new Error(`Firebase RTDB GET ${res.status}`);
    }
    const raw = await res.json();
    if (!raw || typeof raw !== 'object' || isExpiredRecord(raw)) {
      return null;
    }
    let snapshot = raw.snapshot || null;
    if (!snapshot && typeof raw.snapshotJson === 'string') {
      snapshot = JSON.parse(raw.snapshotJson);
    }
    return {
      roomCode: raw.roomCode || code,
      hostPlayerId: raw.hostPlayerId || 'p1',
      nextPlayerNum: Number(raw.nextPlayerNum || 2),
      version: Number(raw.version || 1),
      updatedAt: Number(raw.updatedAt || 0),
      expiresAt: Number(raw.expiresAt || 0),
      shouldBotAct: Boolean(raw.shouldBotAct),
      sessions: Array.isArray(raw.sessions) ? raw.sessions : [],
      snapshot
    };
  }

  async set(roomCode, record, ttlSec = RTDB_DEFAULT_TTL_SEC) {
    const code = String(roomCode || '').trim().toUpperCase();
    const now = Date.now();
    const ttl = Math.max(60, Number(ttlSec) || RTDB_DEFAULT_TTL_SEC);
    const expiresAt = now + ttl * 1000;
    const version = Number(record.version || 1);
    const updatedAt = Number(record.updatedAt || now);
    const shouldBotAct = Boolean(record.shouldBotAct);

    const roomPayload = {
      roomCode: code,
      hostPlayerId: record.hostPlayerId || 'p1',
      nextPlayerNum: Number(record.nextPlayerNum || 2),
      version,
      updatedAt,
      expiresAt,
      shouldBotAct,
      sessions: Array.isArray(record.sessions) ? record.sessions : [],
      snapshotJson: JSON.stringify(record.snapshot || {})
    };
    const metaPayload = {
      version,
      updatedAt,
      expiresAt,
      shouldBotAct
    };

    const res = await this._fetch(this._endpoint(''), {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        [`rooms/${code}`]: roomPayload,
        [`meta/${code}`]: metaPayload
      })
    });
    if (!res.ok) {
      const errBody = await res.text().catch(() => '');
      throw new Error(`Firebase RTDB PATCH ${res.status}${errBody ? `: ${errBody}` : ''}`);
    }

    const gcPromise = this._maybeGcExpired(now, code);
    if (this._syncGc) {
      await gcPromise;
    } else if (this._waitUntil) {
      this._waitUntil(gcPromise);
    } else if (process.env.VERCEL || process.env.VERCEL_ENV) {
      try {
        waitUntil(gcPromise);
      } catch {
        gcPromise.catch(() => {});
      }
    } else {
      await gcPromise;
    }

    return {
      ...record,
      roomCode: code,
      expiresAt
    };
  }

  async del(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return;
    const res = await this._fetch(this._endpoint(''), {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        [`rooms/${code}`]: null,
        [`meta/${code}`]: null
      })
    });
    if (!res.ok) {
      throw new Error(`Firebase RTDB DEL ${res.status}`);
    }
  }

  async _maybeGcExpired(now = Date.now(), skipCode = '') {
    if (now - this._lastGcAt < this._gcCooldownMs) return 0;
    this._lastGcAt = now;
    try {
      const query = `orderBy=${encodeURIComponent('"expiresAt"')}&endAt=${now}&limitToFirst=20`;
      const res = await this._fetch(this._endpoint('meta', query), { method: 'GET' });
      if (!res.ok) return 0;
      const expiredMap = await res.json();
      if (!expiredMap || typeof expiredMap !== 'object') return 0;
      const patchNulls = {};
      let count = 0;
      for (const [code, meta] of Object.entries(expiredMap)) {
        if (!code || code === skipCode) continue;
        if (meta && Number(meta.expiresAt || 0) <= now) {
          patchNulls[`rooms/${code}`] = null;
          patchNulls[`meta/${code}`] = null;
          count++;
        }
      }
      if (count > 0) {
        await this._fetch(this._endpoint(''), {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(patchNulls)
        });
      }
      return count;
    } catch {
      return 0;
    }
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
    if (!chosen || isExpiredRecord(chosen)) return null;
    warmRoomMirrors.set(code, chosen);
    return structuredClone(chosen);
  }

  async getMeta(roomCode) {
    const rec = await this.get(roomCode);
    return extractMetaFromRecord(rec);
  }

  async set(roomCode, record, ttlSec = ROOM_TTL_SECONDS) {
    const code = String(roomCode || '').trim().toUpperCase();
    const ttl = Math.max(60, Number(ttlSec) || ROOM_TTL_SECONDS);
    const cloned = structuredClone({
      ...record,
      expiresAt: Date.now() + ttl * 1000
    });
    warmRoomMirrors.set(code, cloned);
    await this.runtimeStore.set(`${KEY_PREFIX}${code}`, cloned, {
      ttl,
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
    if (!rec || isExpiredRecord(rec)) {
      if (rec) warmRoomMirrors.delete(code);
      return null;
    }
    return structuredClone(rec);
  }

  async getMeta(roomCode) {
    const code = String(roomCode || '').trim().toUpperCase();
    if (!code) return null;
    const rec = warmRoomMirrors.get(code);
    if (!rec || isExpiredRecord(rec)) {
      if (rec) warmRoomMirrors.delete(code);
      return null;
    }
    return extractMetaFromRecord(rec);
  }

  async set(roomCode, record, ttlSec = ROOM_TTL_SECONDS) {
    const code = String(roomCode || '').trim().toUpperCase();
    const ttl = Math.max(60, Number(ttlSec) || ROOM_TTL_SECONDS);
    const cloned = structuredClone({
      ...record,
      expiresAt: Date.now() + ttl * 1000
    });
    warmRoomMirrors.set(code, cloned);
    return cloned;
  }
}

let cachedStore = null;

export function getRoomStore() {
  if (cachedStore) return cachedStore;

  if (process.env.FIREBASE_RTDB_URL) {
    cachedStore = new FirebaseRtdbRoomStore(process.env.FIREBASE_RTDB_URL, {
      secret: process.env.FIREBASE_RTDB_SECRET || '',
      root: process.env.FIREBASE_RTDB_ROOT || '',
      auth: process.env.FIREBASE_RTDB_AUTH || ''
    });
    return cachedStore;
  }

  const upstashUrl = process.env.UPSTASH_REDIS_REST_URL || process.env.KV_REST_API_URL;
  const upstashToken = process.env.UPSTASH_REDIS_REST_TOKEN || process.env.KV_REST_API_TOKEN;
  if (upstashUrl && upstashToken) {
    cachedStore = new UpstashRedisRoomStore(upstashUrl, upstashToken);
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
