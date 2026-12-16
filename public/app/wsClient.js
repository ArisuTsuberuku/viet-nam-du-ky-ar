const SESSION_KEY = 'monopoly_viet_3d_session_v2';

/**
 * Client WebSocket thuần kết nối tới NativeWsBridge (/ws),
 * hỗ trợ Promise ACK, lưu sessionStorage theo từng tab để test đa phòng
 * và tự động khôi phục kết nối khi F5 / mất sóng trên di động.
 */
export class MonopolyWsClient {
  constructor() {
    this.ws = null;
    this.reqSeq = 1;
    this.pendingAcks = new Map();
    this.listeners = new Map();
    this.connected = false;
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

  saveSession(session) {
    try {
      sessionStorage.setItem(SESSION_KEY, JSON.stringify(session));
    } catch {
      // ignore storage errors
    }
  }

  loadSession() {
    try {
      const raw = sessionStorage.getItem(SESSION_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  clearSession() {
    try {
      sessionStorage.removeItem(SESSION_KEY);
    } catch {
      // ignore
    }
  }

  connect(customUrl = null, timeoutMs = 3500) {
    return new Promise((resolve, reject) => {
      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const url = customUrl || `${proto}//${window.location.host}/ws`;
      let settled = false;
      let timer = null;
      const ws = new WebSocket(url);
      this.ws = ws;

      const failEarly = (err) => {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        try {
          if (ws.readyState === WebSocket.CONNECTING) ws.close();
        } catch {
          // ignore
        }
        reject(err);
      };

      timer = setTimeout(() => {
        failEarly(new Error('Hết thời gian kết nối WebSocket.'));
      }, timeoutMs);

      ws.addEventListener('open', () => {
        if (settled) {
          ws.close();
          return;
        }
        settled = true;
        clearTimeout(timer);
        this.connected = true;
        this._dispatch('ws:open', {});
        resolve();
      });

      ws.addEventListener('error', (err) => {
        failEarly(err);
        this._dispatch('ws:error', err);
      });

      ws.addEventListener('close', () => {
        this.connected = false;
        for (const [, p] of this.pendingAcks) {
          p.reject(new Error('Kết nối WebSocket đã đóng.'));
        }
        this.pendingAcks.clear();
        this._dispatch('ws:close', {});
      });

      ws.addEventListener('message', (ev) => {
        let msg;
        try {
          msg = JSON.parse(ev.data);
        } catch {
          return;
        }
        if (msg.type === 'ack' && this.pendingAcks.has(msg.reqId)) {
          const { resolve: resAck } = this.pendingAcks.get(msg.reqId);
          this.pendingAcks.delete(msg.reqId);
          resAck(msg.data);
          return;
        }
        if (msg.type === 'ev') {
          this._dispatch(msg.event, msg.payload);
        }
      });
    });
  }

  emit(event, payload = {}) {
    return new Promise((resolve, reject) => {
      if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
        reject(new Error('Chưa kết nối tới máy chủ trò chơi.'));
        return;
      }
      const reqId = this.reqSeq++;
      const timer = setTimeout(() => {
        if (this.pendingAcks.has(reqId)) {
          this.pendingAcks.delete(reqId);
          reject(new Error(`Hết thời gian chờ phản hồi (${event}).`));
        }
      }, 10000);

      this.pendingAcks.set(reqId, {
        resolve: (data) => {
          clearTimeout(timer);
          resolve(data);
        },
        reject: (err) => {
          clearTimeout(timer);
          reject(err);
        }
      });

      this.ws.send(JSON.stringify({ type: 'ev', event, payload, reqId }));
    });
  }
}
