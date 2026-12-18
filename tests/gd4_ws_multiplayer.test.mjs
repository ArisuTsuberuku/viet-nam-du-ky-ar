import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import net from 'node:net';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createMonopolyWebServer } from '../src/server/index.mjs';
import { GraphBoardCore } from '../src/engine/GraphBoardCore.mjs';
import { GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';
import { LocalMonopolyClient } from '../src/engine/LocalClientCore.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');

function httpGetRaw(url) {
  return new Promise((resolve, reject) => {
    http.get(url, (res) => {
      let data = '';
      res.on('data', (c) => { data += c; });
      res.on('end', () => {
        resolve({ status: res.statusCode, headers: res.headers, body: data });
      });
    }).on('error', reject);
  });
}

function httpGetJson(url) {
  return new Promise((resolve, reject) => {
    http.get(url, (res) => {
      let data = '';
      res.on('data', (c) => { data += c; });
      res.on('end', () => {
        try {
          resolve({ status: res.statusCode, json: JSON.parse(data) });
        } catch (err) {
          reject(err);
        }
      });
    }).on('error', reject);
  });
}

class TestWsClient {
  constructor(port, reqPath = '/ws') {
    this.port = port;
    this.reqPath = reqPath;
    this.socket = null;
    this.buffer = Buffer.alloc(0);
    this.messages = [];
    this.waiters = [];
  }

  connect() {
    return new Promise((resolve, reject) => {
      const key = crypto.randomBytes(16).toString('base64');
      this.socket = net.createConnection({ host: '127.0.0.1', port: this.port }, () => {
        const req = [
          `GET ${this.reqPath} HTTP/1.1`,
          `Host: 127.0.0.1:${this.port}`,
          'Upgrade: websocket',
          'Connection: Upgrade',
          `Sec-WebSocket-Key: ${key}`,
          'Sec-WebSocket-Version: 13',
          '\r\n'
        ].join('\r\n');
        this.socket.write(req);
      });

      let upgraded = false;
      this.socket.on('data', (chunk) => {
        this.buffer = Buffer.concat([this.buffer, chunk]);
        if (!upgraded) {
          const idx = this.buffer.indexOf('\r\n\r\n');
          if (idx === -1) return;
          const header = this.buffer.slice(0, idx).toString('utf8');
          if (!header.includes('101')) {
            reject(new Error('WS Upgrade failed: ' + header));
            return;
          }
          this.buffer = this.buffer.slice(idx + 4);
          upgraded = true;
          resolve();
        }
        this._parseFrames();
      });
      this.socket.on('error', reject);
    });
  }

  _parseFrames() {
    while (this.buffer.length >= 2) {
      const b0 = this.buffer[0];
      const b1 = this.buffer[1];
      const opcode = b0 & 0x0f;
      let len = b1 & 0x7f;
      let offset = 2;
      if (len === 126) {
        if (this.buffer.length < 4) return;
        len = this.buffer.readUInt16BE(2);
        offset = 4;
      } else if (len === 127) {
        if (this.buffer.length < 10) return;
        len = Number(this.buffer.readBigUInt64BE(2));
        offset = 10;
      }
      if (this.buffer.length < offset + len) return;
      const payload = this.buffer.slice(offset, offset + len);
      this.buffer = this.buffer.slice(offset + len);

      if (opcode === 0x8) {
        this.close();
        return;
      }
      if (opcode === 0x9) {
        this._sendRaw(0xA, payload);
        continue;
      }
      if (opcode === 0x1) {
        const msg = JSON.parse(payload.toString('utf8'));
        const idx = this.waiters.findIndex((w) => w.pred(msg));
        if (idx !== -1) {
          const w = this.waiters.splice(idx, 1)[0];
          clearTimeout(w.timer);
          w.resolve(msg);
        } else {
          this.messages.push(msg);
        }
      }
    }
  }

  _sendRaw(opcode, buf) {
    const mask = crypto.randomBytes(4);
    const len = buf.length;
    let header;
    if (len < 126) {
      header = Buffer.alloc(6);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | len;
      mask.copy(header, 2);
    } else {
      header = Buffer.alloc(8);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | 126;
      header.writeUInt16BE(len, 2);
      mask.copy(header, 4);
    }
    const masked = Buffer.alloc(len);
    for (let i = 0; i < len; i++) masked[i] = buf[i] ^ mask[i % 4];
    this.socket.write(Buffer.concat([header, masked]));
  }

  sendEvent(event, payload = {}) {
    const json = Buffer.from(JSON.stringify({ event, payload }), 'utf8');
    this._sendRaw(0x1, json);
  }

  waitFor(pred, timeoutMs = 3000) {
    const existing = this.messages.findIndex(pred);
    if (existing !== -1) {
      return Promise.resolve(this.messages.splice(existing, 1)[0]);
    }
    return new Promise((resolve, reject) => {
      const entry = {
        pred,
        resolve,
        timer: setTimeout(() => {
          const pos = this.waiters.indexOf(entry);
          if (pos !== -1) this.waiters.splice(pos, 1);
          reject(new Error(`Timeout waiting for WS message (${timeoutMs}ms)`));
        }, timeoutMs)
      };
      this.waiters.push(entry);
    });
  }

  close() {
    if (this.socket && !this.socket.destroyed) {
      this.socket.end();
      this.socket.destroy();
    }
  }
}

async function withLiveServer(socketOptions, fn) {
  const srv = createMonopolyWebServer({ socketOptions });
  await new Promise((r) => srv.httpServer.listen(0, '127.0.0.1', r));
  const { port } = srv.httpServer.address();
  try {
    await fn({ port, ...srv });
  } finally {
    srv.socketServer.dispose();
    srv.wsBridge.closeAll();
    srv.httpServer.closeAllConnections?.();
    await new Promise((r) => srv.httpServer.close(() => r()));
  }
}

describe('VN34 AR Board — Kiểm thử WebSocket RFC-6455 & Server Live (M1)', () => {
  it('1. HTTP /health, /manifest.json và /art/preset.json trả về chuẩn Xu Đông Sơn (multiplier = 1)', async () => {
    await withLiveServer({}, async ({ port }) => {
      const h = await httpGetJson(`http://127.0.0.1:${port}/health`);
      assert.equal(h.status, 200);
      assert.equal(h.json.ok, true);

      const p = await httpGetJson(`http://127.0.0.1:${port}/art/preset.json`);
      assert.equal(p.status, 200);
      assert.equal(p.json.currency.multiplier, 1);
      assert.equal(p.json.currency.label, 'Xu Đông Sơn');
    });
  });

  it('2. Kết nối WS tạo phòng & ghép mã 4 ký tự, nhận fullSync 56 ô + landmarksLore', async () => {
    await withLiveServer({}, async ({ port }) => {
      const c1 = new TestWsClient(port);
      const c2 = new TestWsClient(port);
      try {
        await c1.connect();
        await c2.connect();

        c1.sendEvent('room:create', { name: 'Host', options: { maxPlayers: 4 } });
        const created = await c1.waitFor((m) => m.event === 'room:joined');
        assert.match(created.payload.roomCode, /^[A-Z0-9]{4}$/);
        assert.equal(created.payload.fullSync.boardGraph.nodes.length, 56);
        assert.equal(Object.keys(created.payload.fullSync.landmarksLore.provinces).length, 34);
        assert.equal(created.payload.fullSync.statePatch.festivalPot, 100);

        c2.sendEvent('room:join', { roomCode: created.payload.roomCode, name: 'Guest' });
        const joined = await c2.waitFor((m) => m.event === 'room:joined');
        assert.equal(joined.payload.roomCode, created.payload.roomCode);

        c1.sendEvent('game:start', {});
        const patch1 = await c1.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');
        assert.equal(patch1.payload.players.length, 2);
      } finally {
        c1.close();
        c2.close();
      }
    });
  });

  it('3. Luồng thực chiến qua WS: Roll 3 bước -> mua An Giang Stage 0 -> EndTurn -> đồng bộ state_patch', async () => {
    await withLiveServer({}, async ({ port, roomManager }) => {
      const c1 = new TestWsClient(port);
      const c2 = new TestWsClient(port);
      try {
        await c1.connect();
        await c2.connect();

        c1.sendEvent('room:create', { name: 'Host', options: { shuffleTurnOrder: false } });
        const { payload: j1 } = await c1.waitFor((m) => m.event === 'room:joined');
        c2.sendEvent('room:join', { roomCode: j1.roomCode, name: 'Guest' });
        const { payload: j2 } = await c2.waitFor((m) => m.event === 'room:joined');

        const room = roomManager.getRoom(j1.roomCode);
        room.engine.rng = () => 13.5 / 14;

        c1.sendEvent('game:start', {});
        await c2.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');

        c1.sendEvent('turn:roll', {});
        const pRoll = await c2.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'LAND_RESOLVE');
        assert.equal(pRoll.payload.players[0].nodeId, 'an_giang');

        c1.sendEvent('turn:buy', {});
        const pBuy = await c2.waitFor((m) => m.event === 'state_patch' && m.payload.ownership.an_giang?.s === 0);
        assert.equal(pBuy.payload.players[0].money, 1430);

        c1.sendEvent('turn:end', {});
        const pEnd = await c2.waitFor(
          (m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL' && m.payload.currentPlayerId === j2.playerId
        );
        assert.equal(pEnd.payload.currentPlayerId, j2.playerId);
      } finally {
        c1.close();
        c2.close();
      }
    });
  });

  it('4. Luồng Đấu Giá (turn:decline_buy -> auction:bid -> auction:pass) qua WebSocket thật', async () => {
    await withLiveServer({}, async ({ port, roomManager }) => {
      const c1 = new TestWsClient(port);
      const c2 = new TestWsClient(port);
      try {
        await c1.connect();
        await c2.connect();

        c1.sendEvent('room:create', { name: 'P1', options: { shuffleTurnOrder: false } });
        const { payload: j1 } = await c1.waitFor((m) => m.event === 'room:joined');
        c2.sendEvent('room:join', { roomCode: j1.roomCode, name: 'P2' });
        const { payload: j2 } = await c2.waitFor((m) => m.event === 'room:joined');

        const room = roomManager.getRoom(j1.roomCode);
        room.engine.rng = () => 13.5 / 14;

        c1.sendEvent('game:start', {});
        await c2.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');

        c1.sendEvent('turn:roll', {});
        await c1.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'LAND_RESOLVE');

        c1.sendEvent('turn:decline_buy', {});
        const pAuc = await c2.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'AUCTION');
        const firstBidder = pAuc.payload.auction.activeBidders[pAuc.payload.auction.currentBidderIdx];
        const bidClient = firstBidder === j1.playerId ? c1 : c2;
        const passClient = firstBidder === j1.playerId ? c2 : c1;

        bidClient.sendEvent('auction:bid', { amount: 55 });
        await passClient.waitFor((m) => m.event === 'state_patch' && m.payload.auction?.currentBid === 55);

        passClient.sendEvent('auction:pass', {});
        const pWon = await c1.waitFor(
          (m) => m.event === 'state_patch' && m.payload.ownership.an_giang?.o === firstBidder
        );
        assert.equal(pWon.payload.auction, null);
      } finally {
        c1.close();
        c2.close();
      }
    });
  });

  it('5. Luồng Giao Dịch P2P (trade:propose -> trade:respond) qua WebSocket thật', async () => {
    await withLiveServer({}, async ({ port, roomManager }) => {
      const c1 = new TestWsClient(port);
      const c2 = new TestWsClient(port);
      try {
        await c1.connect();
        await c2.connect();

        c1.sendEvent('room:create', { name: 'P1', options: { shuffleTurnOrder: false } });
        const { payload: j1 } = await c1.waitFor((m) => m.event === 'room:joined');
        c2.sendEvent('room:join', { roomCode: j1.roomCode, name: 'P2' });
        const { payload: j2 } = await c2.waitFor((m) => m.event === 'room:joined');

        const room = roomManager.getRoom(j1.roomCode);
        c1.sendEvent('game:start', {});
        await c2.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');

        room.engine.ownership.ca_mau = { ownerId: j1.playerId, stage: 0, mortgaged: false, invested: 60 };
        c1.sendEvent('trade:propose', {
          toId: j2.playerId,
          offerMoney: 0,
          offerNodes: ['ca_mau'],
          requestMoney: 90,
          requestNodes: []
        });
        await c2.waitFor((m) => m.event === 'state_patch' && m.payload.pendingTrade?.toId === j2.playerId);

        c2.sendEvent('trade:respond', { accept: true });
        const pTraded = await c1.waitFor(
          (m) => m.event === 'state_patch' && m.payload.ownership.ca_mau?.o === j2.playerId
        );
        assert.equal(pTraded.payload.pendingTrade, null);
      } finally {
        c1.close();
        c2.close();
      }
    });
  });

  it('6. Luồng Bến Phà Chờ Gió (jail:pay_bail) qua WebSocket thật', async () => {
    await withLiveServer({}, async ({ port, roomManager }) => {
      const c1 = new TestWsClient(port);
      const c2 = new TestWsClient(port);
      try {
        await c1.connect();
        await c2.connect();

        c1.sendEvent('room:create', { name: 'P1', options: { shuffleTurnOrder: false } });
        const { payload: j1 } = await c1.waitFor((m) => m.event === 'room:joined');
        c2.sendEvent('room:join', { roomCode: j1.roomCode, name: 'P2' });
        await c2.waitFor((m) => m.event === 'room:joined');

        const room = roomManager.getRoom(j1.roomCode);
        c1.sendEvent('game:start', {});
        await c2.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');

        room.engine.players[0].nodeId = 'ben_pha_cho_gio';
        room.engine.players[0].inJail = true;
        c1.sendEvent('jail:pay_bail', {});
        const pFree = await c2.waitFor(
          (m) => m.event === 'state_patch' && m.payload.players[0].inJail === false && m.payload.players[0].money === 1450
        );
        assert.equal(pFree.payload.festivalPot, 150);
      } finally {
        c1.close();
        c2.close();
      }
    });
  });

  it('7. Bot AI (room:add_bot) tự động quay & hoàn tất lượt qua WebSocket không cần Host bấm hộ', async () => {
    await withLiveServer({ botStepDelayMs: 10 }, async ({ port, roomManager }) => {
      const c1 = new TestWsClient(port);
      try {
        await c1.connect();

        c1.sendEvent('room:create', { name: 'SoloHost', options: { maxPlayers: 2, shuffleTurnOrder: false } });
        const { payload: j1 } = await c1.waitFor((m) => m.event === 'room:joined');
        c1.sendEvent('room:add_bot', {});
        await c1.waitFor((m) => m.event === 'state_patch' && m.payload.players.length === 2);

        const room = roomManager.getRoom(j1.roomCode);
        room.engine.rng = () => 13.5 / 14;
        c1.sendEvent('game:start', {});
        await c1.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');

        c1.sendEvent('turn:roll', {});
        await c1.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'LAND_RESOLVE');
        c1.sendEvent('turn:buy', {});
        await c1.waitFor((m) => m.event === 'state_patch' && m.payload.ownership.an_giang?.o === j1.playerId);
        c1.sendEvent('turn:end', {});

        const pRound2 = await c1.waitFor((m) => m.event === 'state_patch' && m.payload.round >= 2, 4000);
        assert.equal(pRound2.payload.currentPlayerId, j1.playerId);
      } finally {
        c1.close();
      }
    });
  });

  it('8. Reconnect WS bằng room:reconnect + reconnectToken khôi phục đúng ghế và fullSync', async () => {
    await withLiveServer({}, async ({ port }) => {
      const c1 = new TestWsClient(port);
      const c2 = new TestWsClient(port);
      let c2b = null;
      try {
        await c1.connect();
        await c2.connect();

        c1.sendEvent('room:create', { name: 'Host', options: { shuffleTurnOrder: false } });
        const { payload: j1 } = await c1.waitFor((m) => m.event === 'room:joined');
        c2.sendEvent('room:join', { roomCode: j1.roomCode, name: 'Guest' });
        const { payload: j2 } = await c2.waitFor((m) => m.event === 'room:joined');

        c1.sendEvent('game:start', {});
        await c2.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');
        c2.close();

        await new Promise((r) => setTimeout(r, 30));
        c2b = new TestWsClient(port);
        await c2b.connect();
        c2b.sendEvent('room:reconnect', {
          roomCode: j1.roomCode,
          reconnectToken: j2.reconnectToken
        });
        const rejoin = await c2b.waitFor((m) => m.event === 'room:reconnected');
        assert.equal(rejoin.payload.playerId, j2.playerId);
        assert.equal(rejoin.payload.fullSync.boardGraph.nodes.length, 56);
      } finally {
        c1.close();
        c2.close();
        if (c2b) c2b.close();
      }
    });
  });

  it('9. Server từ chối lịch sự gói sai phòng, sai lượt, đấu giá sai pha (action_error)', async () => {
    await withLiveServer({}, async ({ port }) => {
      const c1 = new TestWsClient(port);
      try {
        await c1.connect();

        c1.sendEvent('room:join', { roomCode: 'ZZZZ', name: 'Unknown' });
        const err1 = await c1.waitFor((m) => m.event === 'action_error');
        assert.ok(err1.payload.message);

        c1.sendEvent('room:create', { name: 'Host', options: { shuffleTurnOrder: false } });
        await c1.waitFor((m) => m.event === 'room:joined');
        c1.sendEvent('auction:bid', { amount: 100 });
        const err2 = await c1.waitFor((m) => m.event === 'action_error');
        assert.ok(err2.payload.message);
      } finally {
        c1.close();
      }
    });
  });

  it('10. [M2.5] Luồng CARD_PICK & turn:pick_card qua WebSocket thật', async () => {
    const seq = [2.5 / 14]; // 9 steps -> co_hoi_nam
    let idx = 0;
    await withLiveServer({}, async ({ port, roomManager }) => {
      const c1 = new TestWsClient(port);
      const c2 = new TestWsClient(port);
      try {
        await c1.connect();
        await c2.connect();
        c1.sendEvent('room:create', { name: 'Host', options: { shuffleTurnOrder: false } });
        const { payload: j1 } = await c1.waitFor((m) => m.event === 'room:joined');
        c2.sendEvent('room:join', { roomCode: j1.roomCode, name: 'Guest' });
        await c2.waitFor((m) => m.event === 'room:joined');

        const room = roomManager.getRoom(j1.roomCode);
        room.engine.rng = () => {
          const val = idx < seq.length ? seq[idx++] : 0.4;
          return val;
        };
        idx = 0;

        c1.sendEvent('game:start', {});
        await c1.waitFor((m) => m.event === 'state_patch' && m.payload.phase === 'PRE_ROLL');

        c1.sendEvent('turn:roll', {});
        const pickPhasePatch = await c1.waitFor(
          (m) => m.event === 'state_patch' && m.payload.phase === 'CARD_PICK'
        );
        assert.equal(pickPhasePatch.payload.pendingCardPick?.optionsCount, 5);

        c1.sendEvent('turn:pick_card', { slotIndex: 3 });
        const pickedPatch = await c1.waitFor(
          (m) => m.event === 'state_patch' && m.payload.phase !== 'CARD_PICK' && m.payload.pendingCardPick === null
        );
        assert.equal(pickedPatch.payload.pendingCardPick, null);
      } finally {
        c1.close();
        c2.close();
      }
    });
  });

  it('11. [M2.5 / Browser-Core] GraphBoardCore và GraphGameEngineCore không chứa import node:* và khởi tạo thuần JSON', () => {
    const boardSrc = fs.readFileSync(path.join(REPO_ROOT, 'src/engine/GraphBoardCore.mjs'), 'utf8');
    const engineSrc = fs.readFileSync(path.join(REPO_ROOT, 'src/engine/GraphGameEngineCore.mjs'), 'utf8');
    assert.equal(/\bfrom\s+['"]node:/.test(boardSrc), false);
    assert.equal(/\bfrom\s+['"]node:/.test(engineSrc), false);

    const graphData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/board_graph.json'), 'utf8'));
    const cardsData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/journey_cards.json'), 'utf8'));
    const loreData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/landmarks_lore.json'), 'utf8'));

    const board = new GraphBoardCore(graphData);
    assert.equal(board.validateIntegrity().totalNodes, 56);

    const core = new GraphGameEngineCore(graphData, cardsData, { landmarksLore: loreData });
    core.addPlayer('p1', 'Local Player');
    core.addPlayer('p2', 'Bot 1', { isBot: true });
    const startRes = core.startGame();
    assert.equal(startRes.ok, true);
    assert.equal(core.phase, 'PRE_ROLL');
  });

  it('12. [M2.5 / Static] HTTP Server phục vụ /data/*.json, /engine/*.mjs và chặn path traversal', async () => {
    await withLiveServer({}, async ({ port }) => {
      const base = `http://127.0.0.1:${port}`;
      const rGraph = await httpGetRaw(`${base}/data/board_graph.json`);
      const rCards = await httpGetRaw(`${base}/data/journey_cards.json`);
      const rLore = await httpGetRaw(`${base}/data/landmarks_lore.json`);
      const rBoardCore = await httpGetRaw(`${base}/engine/GraphBoardCore.mjs`);
      const rEngineCore = await httpGetRaw(`${base}/engine/GraphGameEngineCore.mjs`);
      const rLocalCore = await httpGetRaw(`${base}/engine/LocalClientCore.mjs`);

      assert.equal(rGraph.status, 200);
      assert.equal(rCards.status, 200);
      assert.equal(rLore.status, 200);
      assert.equal(rBoardCore.status, 200);
      assert.equal(rEngineCore.status, 200);
      assert.equal(rLocalCore.status, 200);
      assert.match(rEngineCore.headers['content-type'] || '', /javascript/);

      // Chặn path traversal ra ngoài /data và /engine
      const rBad1 = await httpGetRaw(`${base}/data/../package.json`);
      const rBad2 = await httpGetRaw(`${base}/engine/../server/index.mjs`);
      const rBad3 = await httpGetRaw(`${base}/data/secret.json`);
      assert.ok([403, 404].includes(rBad1.status));
      assert.ok([403, 404].includes(rBad2.status));
      assert.ok([403, 404].includes(rBad3.status));
    });
  });

  it('13. [M2.5 / LocalClient] Luồng GraphGameEngineCore xử lý chuẩn CARD_PICK, Sân bay và Điểm Cực', () => {
    const graphData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/board_graph.json'), 'utf8'));
    const cardsData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/journey_cards.json'), 'utf8'));
    const loreData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/landmarks_lore.json'), 'utf8'));

    const engine = new GraphGameEngineCore(graphData, cardsData, {
      landmarksLore: loreData,
      shuffleTurnOrder: false,
      rng: () => 2.5 / 14 // quay slot 2 -> 9 bước (co_hoi_nam)
    });
    engine.addPlayer('p1', 'Host');
    engine.addPlayer('p2', 'Bot', { isBot: true });
    engine.startGame();

    const rollRes = engine.rollAndMove('p1');
    assert.equal(rollRes.ok, true);
    assert.equal(engine.phase, 'CARD_PICK');
    assert.equal(engine.pendingCardPick.optionsCount, 5);

    const pickRes = engine.pickPendingCard('p1', 2);
    assert.equal(pickRes.ok, true);
    assert.equal(engine.pendingCardPick, null);

    // Kiểm tra công thức Điểm Cực & Sân Bay trên Engine Core
    engine.ownership['cuc_nam'] = { ownerId: 'p2', stage: 1, mortgaged: false };
    engine.ownership['cuc_bac'] = { ownerId: 'p2', stage: 1, mortgaged: false };
    assert.equal(engine.calculateToll(engine.board.getNode('cuc_nam'), 7), 140);

    engine.ownership['sb_tan_son_nhat'] = { ownerId: 'p1', stage: 1, mortgaged: false };
    engine.ownership['sb_cam_ranh'] = { ownerId: 'p1', stage: 1, mortgaged: false };
    const fareOwn = engine.calculateAirportFlightFare('p1', 'sb_tan_son_nhat', 'sb_cam_ranh');
    const fareOther = engine.calculateAirportFlightFare('p1', 'sb_tan_son_nhat', 'sb_noi_bai');
    assert.equal(fareOwn.ticketFee, 0);
    assert.equal(fareOther.ticketFee, 70);
  });

  it('14. [Dot1 / StrictPacing] LocalMonopolyClient waitForPresentation chặn Bot chạy sớm tới khi notifyPresentationIdle()', async () => {
    const graphData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/board_graph.json'), 'utf8'));
    const cardsData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/journey_cards.json'), 'utf8'));
    const loreData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/landmarks_lore.json'), 'utf8'));

    const client = new LocalMonopolyClient({ waitForPresentation: true, botStepDelayMs: 15 });
    client.boardGraphData = graphData;
    client.cardsData = cardsData;
    client.landmarksLore = loreData;
    client.connected = true;

    const events = [];
    const patches = [];
    client.on('turn_event', (ev) => events.push(ev));
    client.on('state_patch', (p) => patches.push(p));

    await client.emit('room:create', {
      name: 'Host',
      options: { shuffleTurnOrder: false, rng: () => 13.5 / 14 }
    });
    await client.emit('room:add_bot');
    await client.emit('game:start');
    client.notifyPresentationIdle();

    await client.emit('turn:roll');
    assert.match(events.map((e) => e.text).join(' '), /Vòng Quay Di Sản/);
    assert.equal(client.presentationBusy, true);

    await client.emit('turn:buy');
    await client.emit('turn:end');
    assert.equal(client.engine.getCurrentPlayer().id, 'p2');
    assert.equal(client.presentationBusy, true);

    const patchesBeforeIdle = patches.length;
    await new Promise((r) => setTimeout(r, 90));
    assert.equal(patches.length, patchesBeforeIdle, 'Bot không được bắn patch khi presentationBusy = true');

    client.notifyPresentationIdle();
    await new Promise((r) => setTimeout(r, 120));
    assert.ok(patches.length > patchesBeforeIdle, 'Bot phải chạy bước tiếp theo sau notifyPresentationIdle()');

    client.clearSession();
  });

  it('15. [Dot1 / Payment & BankruptSale] Dừng ô trả phí vào PAYMENT_DUE chưa trừ tiền, Phá sản mọi lúc mở Bảng Sale Đấu Giá', () => {
    const graphData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/board_graph.json'), 'utf8'));
    const cardsData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/journey_cards.json'), 'utf8'));
    const loreData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/landmarks_lore.json'), 'utf8'));

    const engine = new GraphGameEngineCore(graphData, cardsData, {
      landmarksLore: loreData,
      shuffleTurnOrder: false,
      confirmPaymentBeforeDeduct: true,
      auctionBankruptProperties: true,
      rng: () => 13.5 / 14 // 3 bước -> an_giang
    });
    engine.addPlayer('p1', 'Host');
    engine.addPlayer('p2', 'Khách 2');
    engine.addPlayer('p3', 'Khách 3');
    engine.startGame();

    engine.ownership['an_giang'] = { ownerId: 'p2', stage: 1, mortgaged: false };
    engine.ownership['ca_mau'] = { ownerId: 'p1', stage: 0, mortgaged: false };

    const moneyBeforeRoll = engine.getPlayer('p1').money;
    const rollRes = engine.rollAndMove('p1');
    assert.equal(rollRes.ok, true);
    assert.equal(engine.phase, 'PAYMENT_DUE');
    assert.equal(engine.getPlayer('p1').money, moneyBeforeRoll, 'Chưa được trừ tiền trước khi người chơi xác nhận thanh toán');
    assert.equal(engine.pendingPayment?.amount, 25);

    const payRes = engine.confirmPendingPayment('p1');
    assert.equal(payRes.ok, true);
    assert.equal(engine.getPlayer('p1').money, moneyBeforeRoll - 25);
    assert.equal(engine.getPlayer('p2').money, 1525);

    // Tuyên bố phá sản ngay ở LAND_RESOLVE -> mở Bảng Sale Đấu Giá ca_mau
    const bkRes = engine.declareBankruptcy('p1');
    assert.equal(bkRes.ok, true);
    assert.equal(engine.getPlayer('p1').bankrupt, true);
    assert.equal(engine.phase, 'AUCTION');
    assert.equal(engine.auction?.nodeId, 'ca_mau');
    assert.equal(engine.auction?.isBankruptSale, true);
    assert.equal(engine.auction?.startPrice, 30);
    assert.equal(engine.ownership['ca_mau'], undefined);
  });

  it('16. [Dot1 / BankruptInAuction] Người đang đấu giá tuyên bố phá sản -> tự chốt phiên hiện tại và mở Đấu Giá Thanh Lý', () => {
    const graphData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/board_graph.json'), 'utf8'));
    const cardsData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/journey_cards.json'), 'utf8'));
    const loreData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/landmarks_lore.json'), 'utf8'));

    const engine = new GraphGameEngineCore(graphData, cardsData, {
      landmarksLore: loreData,
      shuffleTurnOrder: false,
      confirmPaymentBeforeDeduct: true,
      auctionBankruptProperties: true,
      rng: () => 13.5 / 14 // 3 bước -> an_giang
    });
    engine.addPlayer('p1', 'Host');
    engine.addPlayer('p2', 'Khách 2');
    engine.addPlayer('p3', 'Khách 3');
    engine.startGame();

    engine.ownership['ca_mau'] = { ownerId: 'p3', stage: 0, mortgaged: false };

    const rollRes = engine.rollAndMove('p1');
    assert.equal(rollRes.ok, true);
    assert.equal(engine.phase, 'LAND_RESOLVE');

    const aucRes = engine.declineBuyAndStartAuction('p1');
    assert.equal(aucRes.ok, true);
    assert.equal(engine.phase, 'AUCTION');

    // Thứ tự đấu giá từ p1 là ['p2', 'p3', 'p1']
    assert.equal(engine.passBid('p2').ok, true);
    assert.equal(engine.placeBid('p3', 50).ok, true);
    assert.equal(engine.placeBid('p1', 60).ok, true);

    // Đến lượt p3 trong phiên đấu giá an_giang -> p3 tuyên bố phá sản
    const bkRes = engine.declareBankruptcy('p3');
    assert.equal(bkRes.ok, true);
    assert.equal(engine.getPlayer('p3').bankrupt, true);
    assert.equal(engine.ownership['an_giang']?.ownerId, 'p1');
    assert.equal(engine.phase, 'AUCTION');
    assert.equal(engine.auction?.nodeId, 'ca_mau');
    assert.equal(engine.auction?.isBankruptSale, true);
    assert.deepEqual(engine.auction?.activeBidders, ['p1', 'p2']);
  });
});
