const VERCEL_SESSION_KEY = 'monopoly_viet_3d_vercel_session_v1';

/**
 * Phòng bỏ quên: lâu không ai đi, không ai chạm máy thì hỏi máy chủ thưa dần rồi ngừng hẳn, để dành lượt gọi hàm.
 * Chạm, gõ phím hoặc mở lại tab là hỏi ngay và chạy tiếp như thường.
 */
const QUIET_STEPS = [
  { after: 60 * 60_000, every: 0 },
  { after: 10 * 60_000, every: 30_000 },
  { after: 2 * 60_000, every: 5_000 }
];
const GONE_AFTER = 3; // số lần liền máy chủ báo phòng không còn thì thôi hỏi
const WAKE_EVENTS = ['pointerdown', 'keydown', 'focus'];

/**
 * Client HTTP Authoritative kết nối tới Vercel Functions (/api/health, /api/room),
 * hỗ trợ tạo/vào phòng 4 ký tự qua Internet, đồng bộ delta mỗi ~900ms,
 * chống bước Bot trùng giữa các máy bằng expectedVersion và tự khôi phục khi F5.
 */
export class OnlineApiMonopolyClient {
  constructor(options = {}) {
    this.baseUrl = (options.baseUrl || '').replace(/\/+$/, '');
    this.listeners = new Map();
    this.connected = false;
    this.roomCode = null;
    this.playerId = null;
    this.reconnectToken = null;
    this.version = 0;
    this.lastEmittedEventSeq = 0;
    this.waitForPresentation = Boolean(options.waitForPresentation);
    this.presentationBusy = false;
    this.speedMult = 1.0;
    this.shouldBotAct = false;
    this.lastPhase = 'WAITING';
    this.explicitPollIntervalMs = typeof options.pollIntervalMs === 'number' ? options.pollIntervalMs : null;
    this.pollIntervalMs = options.pollIntervalMs || 1500;
    this._pollTimer = null;
    this._pollInFlight = false;
    this._botTimer = null;
    this._botInFlight = false;
    this._visHandler = null;
    this._wakeHandler = null;
    this._lastActiveAt = Date.now();
    this._goneCount = 0;
  }

  on(event, fn) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event).add(fn);
  }

  _dispatch(event, payload) {
    const set = this.listeners.get(event);
    if (!set) return;
    for (const fn of set) {
      fn(payload);
    }
  }

  setWaitForPresentation(enabled) {
    this.waitForPresentation = Boolean(enabled);
    if (!this.waitForPresentation) {
      this.presentationBusy = false;
    }
  }

  setSpeedMultiplier(mult = 1.0) {
    this.speedMult = Math.max(0.5, Number(mult) || 1.0);
  }

  notifyPresentationIdle() {
    this.presentationBusy = false;
    this._scheduleBotStepIfNeeded();
  }

  saveSession(session) {
    try {
      sessionStorage.setItem(VERCEL_SESSION_KEY, JSON.stringify(session));
    } catch {
      // ignore storage errors
    }
  }

  loadSession() {
    try {
      const raw = sessionStorage.getItem(VERCEL_SESSION_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  clearSession() {
    this._stopPolling();
    this._clearBotTimer();
    this.roomCode = null;
    this.playerId = null;
    this.reconnectToken = null;
    this.version = 0;
    this.lastEmittedEventSeq = 0;
    this.presentationBusy = false;
    this.shouldBotAct = false;
    this.lastPhase = 'WAITING';
    try {
      sessionStorage.removeItem(VERCEL_SESSION_KEY);
    } catch {
      // ignore
    }
  }

  async connect(timeoutMs = 5000) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);
    try {
      const url = `${this.baseUrl}/api/health`.replace(/^\/+api/, './api');
      const res = await fetch(url, {
        method: 'GET',
        cache: 'no-store',
        signal: ctrl.signal
      });
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const data = await res.json();
      if (!data?.ok || data?.mode !== 'vercel-online') {
        throw new Error('Máy chủ không hỗ trợ chế độ Vercel Online.');
      }
      this.connected = true;
      this._dispatch('ws:open', { mode: 'vercel-online', store: data.store });
      return data;
    } finally {
      clearTimeout(timer);
    }
  }

  _apiRoomUrl(query = '') {
    const base = this.baseUrl ? `${this.baseUrl}/api/room` : './api/room';
    return query ? `${base}?${query}` : base;
  }

  _clearBotTimer() {
    if (this._botTimer) {
      clearTimeout(this._botTimer);
      this._botTimer = null;
    }
  }

  _stopPolling() {
    if (this._pollTimer) {
      clearTimeout(this._pollTimer);
      this._pollTimer = null;
    }
    if (this._visHandler && typeof document !== 'undefined') {
      document.removeEventListener('visibilitychange', this._visHandler);
      this._visHandler = null;
    }
    if (this._wakeHandler && typeof window !== 'undefined') {
      for (const name of WAKE_EVENTS) window.removeEventListener(name, this._wakeHandler, true);
      this._wakeHandler = null;
    }
  }

  /** Mili giây tới lần hỏi kế tiếp; 0 là ngừng hỏi tới khi có người chạm máy. */
  _getAdaptivePollDelayMs() {
    if (this.lastPhase === 'GAME_OVER' || this._goneCount >= GONE_AFTER) return 0;
    if (typeof document !== 'undefined' && document.hidden) return 6000;
    const base = this.explicitPollIntervalMs ?? (this.lastPhase === 'WAITING' ? 2500 : 1500);
    const quiet = Date.now() - this._lastActiveAt;
    const step = QUIET_STEPS.find((q) => quiet >= q.after);
    if (!step) return base;
    return step.every && Math.max(base, step.every);
  }

  /** Có người chạm máy hoặc mở lại tab: nếu đang hỏi thưa hay đã ngừng thì hỏi ngay rồi về nhịp thường. */
  _wake() {
    const slowed = !this._pollTimer || Date.now() - this._lastActiveAt >= QUIET_STEPS.at(-1).after;
    this._lastActiveAt = Date.now();
    if (!slowed || this._pollInFlight || !this.roomCode || this.lastPhase === 'GAME_OVER') return;
    this._goneCount = Math.min(this._goneCount, GONE_AFTER - 1); // phòng đã báo mất thì thử lại đúng một lần
    clearTimeout(this._pollTimer);
    this._pollTimer = null;
    this._pollOnce().then(() => this._scheduleNextPoll());
  }

  _scheduleNextPoll() {
    const delay = this._getAdaptivePollDelayMs();
    if (!this.roomCode || delay <= 0) return;
    clearTimeout(this._pollTimer);
    this._pollTimer = setTimeout(async () => {
      this._pollTimer = null;
      if (this.lastPhase === 'GAME_OVER') return;
      if (typeof document === 'undefined' || !document.hidden) await this._pollOnce();
      this._scheduleNextPoll();
    }, delay);
  }

  /** Máy chủ báo phòng không còn (hết hạn hoặc mã phiên không hợp lệ): thôi hỏi, thôi gọi bước Bot. */
  _noteRoomGone(message) {
    this._goneCount++;
    if (this._goneCount < GONE_AFTER) return;
    this.shouldBotAct = false;
    this._clearBotTimer();
    if (this._goneTold) return;
    this._goneTold = true;
    this._dispatch('action_error', { message: message || 'Phòng này đã hết hạn. Hãy tạo phòng mới.' });
  }

  _startPolling() {
    this._stopPolling();
    if (!this.roomCode || this.lastPhase === 'GAME_OVER') return;

    this._lastActiveAt = Date.now();
    this._goneCount = 0;
    this._goneTold = false;
    if (typeof document !== 'undefined') {
      this._visHandler = () => {
        if (document.hidden || !this.roomCode || this.lastPhase === 'GAME_OVER') return;
        clearTimeout(this._pollTimer);
        this._pollTimer = null;
        this._wake();
      };
      document.addEventListener('visibilitychange', this._visHandler);
    }
    if (typeof window !== 'undefined') {
      this._wakeHandler = () => this._wake();
      for (const name of WAKE_EVENTS) window.addEventListener(name, this._wakeHandler, true);
    }

    this._scheduleNextPoll();
  }

  async _pollOnce() {
    if (!this.roomCode || this._pollInFlight) return;
    this._pollInFlight = true;
    try {
      const qs = new URLSearchParams({
        roomCode: this.roomCode,
        token: this.reconnectToken || '',
        sinceEventSeq: String(this.lastEmittedEventSeq || 0),
        version: String(this.version || 0)
      });
      const res = await fetch(this._apiRoomUrl(qs.toString()), {
        method: 'GET',
        cache: 'no-store'
      });
      if (res.status === 400) {
        this._noteRoomGone((await res.json().catch(() => null))?.error);
        return;
      }
      if (!res.ok) return;
      const data = await res.json();
      if (!data?.ok) return;
      this._goneCount = 0;

      if (typeof data.shouldBotAct === 'boolean') {
        this.shouldBotAct = data.shouldBotAct;
      }
      if (data.hasUpdates && Number(data.version || 0) >= this.version) {
        this._ingestDeltaResponse(data);
      } else {
        this._scheduleBotStepIfNeeded();
      }
    } catch {
      // transient network error, retry next poll
    } finally {
      this._pollInFlight = false;
    }
  }

  _ingestDeltaResponse(data) {
    if (!data) return;
    const incomingVer = Number(data.version || 0);
    if (incomingVer && incomingVer < this.version) {
      return;
    }
    if (incomingVer > this.version) this._lastActiveAt = Date.now(); // ván có diễn biến mới
    if (incomingVer) {
      this.version = incomingVer;
    }
    if (typeof data.shouldBotAct === 'boolean') {
      this.shouldBotAct = data.shouldBotAct;
    }

    const events = Array.isArray(data.events) ? data.events : [];
    for (const ev of events) {
      if ((ev?.id || 0) > this.lastEmittedEventSeq) {
        this.lastEmittedEventSeq = ev.id;
        this._dispatch('turn_event', ev);
      }
    }

    if (data.statePatch) {
      this.lastPhase = data.statePatch.phase || this.lastPhase;
      if (this.lastPhase === 'GAME_OVER') {
        this._stopPolling();
      }
      if (this.waitForPresentation && data.statePatch.phase !== 'WAITING') {
        this.presentationBusy = true;
      }
      this._dispatch('state_patch', data.statePatch);
    }
    this._scheduleBotStepIfNeeded();
  }

  _scheduleBotStepIfNeeded() {
    if (!this.roomCode || !this.shouldBotAct) return;
    if (this.waitForPresentation && this.presentationBusy) return;
    if (this._botTimer || this._botInFlight) return;

    const spd = Math.max(0.5, this.speedMult);
    const baseDelay = this.lastPhase === 'AUCTION'
      ? Math.max(950, Math.round(1650 / spd))
      : Math.max(300, Math.round(520 / spd));
    const delayMs = this.playerId === 'p1' ? baseDelay : baseDelay + 550;
    this._botTimer = setTimeout(async () => {
      this._botTimer = null;
      await this._triggerBotStep();
    }, delayMs);
  }

  async _triggerBotStep() {
    if (!this.roomCode || !this.shouldBotAct || this._botInFlight) return;
    if (this.waitForPresentation && this.presentationBusy) return;
    this._botInFlight = true;
    try {
      const res = await this.emit('room:bot_step', {
        expectedVersion: this.version
      });
      if (res?.ok && res.skipped && typeof res.shouldBotAct === 'boolean') {
        this.shouldBotAct = res.shouldBotAct;
      }
    } catch {
      // retry via next poll
    } finally {
      this._botInFlight = false;
      this._scheduleBotStepIfNeeded();
    }
  }

  async emit(event, payload = {}) {
    if (!this.connected) {
      await this.connect();
    }

    const res = await fetch(this._apiRoomUrl(), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      cache: 'no-store',
      body: JSON.stringify({
        event,
        payload,
        roomCode: payload.roomCode || this.roomCode || '',
        reconnectToken: payload.reconnectToken || this.reconnectToken || ''
      })
    });
    const data = await res.json();

    if (!data?.ok) {
      return data || { ok: false, error: 'Thao tác không hợp lệ.' };
    }

    if (event === 'room:create' || event === 'room:join' || event === 'room:reconnect') {
      this.roomCode = data.roomCode;
      this.playerId = data.playerId;
      if (data.reconnectToken) {
        this.reconnectToken = data.reconnectToken;
      }
      this.version = Number(data.version || 1);
      const latest = data.fullSync?.statePatch?.latestEvents || [];
      this.lastEmittedEventSeq = latest.reduce((mx, ev) => Math.max(mx, ev?.id || 0), 0);
      this.lastPhase = data.fullSync?.statePatch?.phase || 'WAITING';
      this.shouldBotAct = Boolean(data.shouldBotAct);
      this.saveSession({
        roomCode: this.roomCode,
        playerId: this.playerId,
        reconnectToken: this.reconnectToken
      });
      this._startPolling();
      this._scheduleBotStepIfNeeded();
      return data;
    }

    if (data.skipped) {
      if (typeof data.version === 'number' && data.version > this.version) {
        this._ingestDeltaResponse(data);
      }
      return data;
    }

    this._ingestDeltaResponse(data);
    return data;
  }
}
