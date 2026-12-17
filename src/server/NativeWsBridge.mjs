import crypto from 'node:crypto';
import { EventEmitter } from 'node:events';

const WS_GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11';

/**
 * Đóng gói một thông điệp text UTF-8 thành WebSocket frame chuẩn RFC 6455 (từ Server không mask).
 */
function encodeWsTextFrame(text) {
  const payload = Buffer.from(text, 'utf8');
  const len = payload.length;
  let header;

  if (len < 126) {
    header = Buffer.allocUnsafe(2);
    header[0] = 0x81; // FIN + text opcode
    header[1] = len;
  } else if (len < 65536) {
    header = Buffer.allocUnsafe(4);
    header[0] = 0x81;
    header[1] = 126;
    header.writeUInt16BE(len, 2);
  } else {
    header = Buffer.allocUnsafe(10);
    header[0] = 0x81;
    header[1] = 127;
    header.writeBigUInt64BE(BigInt(len), 2);
  }
  return Buffer.concat([header, payload]);
}

function encodeWsControlFrame(opcode, payload = Buffer.alloc(0)) {
  const header = Buffer.from([0x80 | opcode, payload.length]);
  return Buffer.concat([header, payload]);
}

/**
 * Đại diện 1 kết nối WebSocket tương thích interface của Socket.io Socket.
 */
class NativeWsSocket extends EventEmitter {
  constructor(id, rawSocket, bridge) {
    super();
    this.id = id;
    this._raw = rawSocket;
    this._bridge = bridge;
    this._rooms = new Set();
    this._buffer = Buffer.alloc(0);
    this._fragmentChunks = [];
    this._closed = false;
    this._isAlive = true;

    this._raw.on('data', (chunk) => this._onData(chunk));
    this._raw.on('close', () => this._cleanup());
    this._raw.on('error', () => this._cleanup());
  }

  join(roomCode) {
    if (!roomCode) return;
    this._rooms.add(roomCode);
    this._bridge._addSocketToRoom(roomCode, this);
  }

  emit(event, payload) {
    // Gửi cho EventEmitter nội bộ nếu đang phát sự kiện hệ thống (không phải custom app emit)
    if (event === 'internal_trigger') {
      return super.emit(payload.event, payload.data, payload.ack);
    }
    this._sendJson({ type: 'ev', event, payload });
    return true;
  }

  _sendJson(obj) {
    if (this._closed || this._raw.destroyed) return;
    try {
      this._raw.write(encodeWsTextFrame(JSON.stringify(obj)));
    } catch {
      this._cleanup();
    }
  }

  _onData(chunk) {
    this._buffer = Buffer.concat([this._buffer, chunk]);

    while (this._buffer.length >= 2) {
      const b0 = this._buffer[0];
      const b1 = this._buffer[1];
      const fin = (b0 & 0x80) !== 0;
      const opcode = b0 & 0x0f;
      const masked = (b1 & 0x80) !== 0;
      let payloadLen = b1 & 0x7f;
      let offset = 2;

      if (payloadLen === 126) {
        if (this._buffer.length < 4) return;
        payloadLen = this._buffer.readUInt16BE(2);
        offset = 4;
      } else if (payloadLen === 127) {
        if (this._buffer.length < 10) return;
        const bigLen = this._buffer.readBigUInt64BE(2);
        payloadLen = Number(bigLen);
        offset = 10;
      }

      const maskLen = masked ? 4 : 0;
      if (this._buffer.length < offset + maskLen + payloadLen) return;

      let maskKey = null;
      if (masked) {
        maskKey = this._buffer.subarray(offset, offset + 4);
        offset += 4;
      }

      const payload = Buffer.from(this._buffer.subarray(offset, offset + payloadLen));
      this._buffer = this._buffer.subarray(offset + payloadLen);

      if (masked && maskKey) {
        for (let i = 0; i < payload.length; i++) {
          payload[i] ^= maskKey[i & 3];
        }
      }

      if (opcode === 0x8) {
        // Close frame
        try {
          this._raw.end(encodeWsControlFrame(0x8));
        } catch {
          // ignore
        }
        this._cleanup();
        return;
      }
      if (opcode === 0x9) {
        // Ping -> Pong
        this._isAlive = true;
        if (!this._closed && !this._raw.destroyed) {
          this._raw.write(encodeWsControlFrame(0xA, payload));
        }
        continue;
      }
      if (opcode === 0xA) {
        this._isAlive = true;
        continue;
      }

      if (opcode === 0x1 || opcode === 0x0) {
        this._isAlive = true;
        this._fragmentChunks.push(payload);
        if (fin) {
          const fullText = Buffer.concat(this._fragmentChunks).toString('utf8');
          this._fragmentChunks = [];
          this._handleMessageText(fullText);
        }
      }
    }
  }

  _handleMessageText(text) {
    let msg;
    try {
      msg = JSON.parse(text);
    } catch {
      return;
    }
    if (!msg || typeof msg.event !== 'string') return;
    if (['connection', 'disconnect', 'internal_trigger'].includes(msg.event)) return;

    const ack = (res) => {
      if (msg.reqId !== undefined && msg.reqId !== null) {
        this._sendJson({ type: 'ack', reqId: msg.reqId, data: res });
      }
    };
    super.emit(msg.event, msg.payload || {}, ack);
  }

  _cleanup() {
    if (this._closed) return;
    this._closed = true;
    for (const roomCode of this._rooms) {
      this._bridge._removeSocketFromRoom(roomCode, this);
    }
    this._rooms.clear();
    this._bridge._sockets?.delete(this);
    super.emit('disconnect');
  }
}

/**
 * Cầu nối WebSocket thuần Node.js (Zero-Dependency RFC 6455)
 * có API giống Socket.io để gắn trực tiếp vào SocketServer.mjs.
 */
export class NativeWsBridge extends EventEmitter {
  constructor() {
    super();
    this._rooms = new Map();
    this._sockets = new Set();
    this._seq = 1;
    this._heartbeatTimer = null;
  }

  _startHeartbeat(intervalMs = 25000) {
    if (this._heartbeatTimer) return;
    this._heartbeatTimer = setInterval(() => {
      for (const sock of Array.from(this._sockets)) {
        if (sock._closed || sock._raw.destroyed) continue;
        if (!sock._isAlive) {
          try {
            sock._raw.destroy();
          } catch {
            // ignore
          }
          sock._cleanup();
          continue;
        }
        sock._isAlive = false;
        try {
          sock._raw.write(encodeWsControlFrame(0x9));
        } catch {
          sock._cleanup();
        }
      }
    }, intervalMs);
    this._heartbeatTimer.unref?.();
  }

  closeAll() {
    if (this._heartbeatTimer) {
      clearInterval(this._heartbeatTimer);
      this._heartbeatTimer = null;
    }
    for (const sock of Array.from(this._sockets)) {
      try {
        sock._raw.destroy();
      } catch {
        // ignore
      }
      sock._cleanup();
    }
    this._sockets.clear();
  }

  _addSocketToRoom(roomCode, socket) {
    if (!this._rooms.has(roomCode)) {
      this._rooms.set(roomCode, new Set());
    }
    this._rooms.get(roomCode).add(socket);
  }

  _removeSocketFromRoom(roomCode, socket) {
    const set = this._rooms.get(roomCode);
    if (!set) return;
    set.delete(socket);
    if (set.size === 0) {
      this._rooms.delete(roomCode);
    }
  }

  to(roomCode) {
    const bridge = this;
    return {
      emit(event, payload) {
        const set = bridge._rooms.get(roomCode);
        if (!set) return;
        const encoded = encodeWsTextFrame(JSON.stringify({ type: 'ev', event, payload }));
        for (const sock of set) {
          if (!sock._closed && !sock._raw.destroyed) {
            try {
              sock._raw.write(encoded);
            } catch {
              sock._cleanup();
            }
          }
        }
      }
    };
  }

  attachToHttpServer(httpServer, wsPath = '/ws') {
    this._startHeartbeat();
    httpServer.on('upgrade', (req, socket, head) => {
      const reqUrl = (req.url || '').split('?')[0];
      if (reqUrl !== wsPath) {
        socket.destroy();
        return;
      }

      const key = req.headers['sec-websocket-key'];
      if (!key) {
        socket.end('HTTP/1.1 400 Bad Request\r\n\r\n');
        return;
      }

      const accept = crypto
        .createHash('sha1')
        .update(key + WS_GUID)
        .digest('base64');

      const headers = [
        'HTTP/1.1 101 Switching Protocols',
        'Upgrade: websocket',
        'Connection: Upgrade',
        `Sec-WebSocket-Accept: ${accept}`,
        '\r\n'
      ].join('\r\n');

      socket.write(headers);
      if (head && head.length > 0) {
        socket.unshift(head);
      }

      const wsSock = new NativeWsSocket(`ws_${this._seq++}`, socket, this);
      this._sockets.add(wsSock);
      this.emit('connection', wsSock);
    });
  }
}
