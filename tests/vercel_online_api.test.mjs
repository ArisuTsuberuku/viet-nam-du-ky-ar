import { describe, it, beforeEach } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GAME_PHASES, GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';
import { FirebaseRtdbRoomStore, resetMemoryStoreForTests } from '../src/server/OnlineRoomStore.mjs';
import { getRoomDelta, handleAction } from '../src/server/OnlineRoomService.mjs';
import { GET as apiHealthGet } from '../api/health.mjs';
import { GET as apiRoomGet, POST as apiRoomPost } from '../api/room.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');

describe('VN34 AR Board — Vercel Online API & Snapshot Serialization', () => {
  beforeEach(() => {
    resetMemoryStoreForTests();
  });

  it('1. GraphGameEngineCore exportSnapshot() & importSnapshot() bảo toàn toàn vẹn state các pha', () => {
    const graphData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/board_graph.json'), 'utf8'));
    const cardsData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/journey_cards.json'), 'utf8'));
    const loreData = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'data/landmarks_lore.json'), 'utf8'));

    const eng1 = new GraphGameEngineCore(graphData, cardsData, {
      landmarksLore: loreData,
      shuffleTurnOrder: false,
      confirmPaymentBeforeDeduct: true,
      auctionBankruptProperties: true,
      rng: () => 13.5 / 14
    });
    eng1.addPlayer('p1', 'An');
    eng1.addPlayer('p2', 'Bình');
    eng1.startGame();
    eng1.rollAndMove('p1');
    eng1.buyCurrentNode('p1');

    const snap = eng1.exportSnapshot();
    const eng2 = new GraphGameEngineCore(graphData, cardsData, { landmarksLore: loreData });
    eng2.importSnapshot(snap);

    assert.equal(eng2.phase, eng1.phase);
    assert.equal(eng2.confirmPaymentBeforeDeduct, true);
    assert.equal(eng2.auctionBankruptProperties, true);
    assert.deepEqual(eng2.getStatePatch(), eng1.getStatePatch());
    assert.equal(eng2.ownership.an_giang?.ownerId, 'p1');
    assert.equal(eng2.players[0].money, eng1.players[0].money);
  });

  it('2. OnlineRoomService luồng 2 người + Bot: tạo phòng, vào phòng, delta máy 2, chống trùng room:bot_step & luật mặc định', async () => {
    // 1. Tạo phòng (mặc định bật confirmPaymentBeforeDeduct & auctionBankruptProperties)
    const c1 = await handleAction({
      event: 'room:create',
      payload: { name: 'Chủ Phòng', options: { shuffleTurnOrder: false } }
    });
    assert.equal(c1.ok, true);
    assert.match(c1.roomCode, /^[A-Z0-9]{4}$/);
    assert.equal(c1.playerId, 'p1');
    assert.ok(c1.reconnectToken);
    assert.equal(c1.fullSync.boardGraph.nodes.length, 56);

    // 2. Máy 2 vào phòng bằng mã 4 ký tự
    const j2 = await handleAction({
      event: 'room:join',
      roomCode: c1.roomCode,
      payload: { name: 'Khách 2' }
    });
    assert.equal(j2.ok, true);
    assert.equal(j2.playerId, 'p2');
    assert.ok(j2.reconnectToken);

    // 3. Chủ phòng thêm Bot & bắt đầu ván
    const b1 = await handleAction({
      event: 'room:add_bot',
      roomCode: c1.roomCode,
      reconnectToken: c1.reconnectToken
    });
    assert.equal(b1.ok, true);
    assert.equal(b1.statePatch.players.length, 3);

    const s1 = await handleAction({
      event: 'game:start',
      roomCode: c1.roomCode,
      reconnectToken: c1.reconnectToken
    });
    assert.equal(s1.ok, true);
    assert.equal(s1.statePatch.phase, GAME_PHASES.PRE_ROLL);

    // 4. Máy 2 poll delta thấy ván đã bắt đầu
    const d2 = await getRoomDelta({
      roomCode: c1.roomCode,
      reconnectToken: j2.reconnectToken,
      sinceEventSeq: 0,
      clientVersion: j2.version
    });
    assert.equal(d2.ok, true);
    assert.equal(d2.hasUpdates, true);
    assert.equal(d2.statePatch.phase, GAME_PHASES.PRE_ROLL);

    // 5. Người 1 quay -> Kết thúc lượt -> Chuyển sang p2 (không phải Bot nên room:bot_step skipped)
    const r1 = await handleAction({
      event: 'turn:roll',
      roomCode: c1.roomCode,
      reconnectToken: c1.reconnectToken
    });
    assert.equal(r1.ok, true);

    const skipBot = await handleAction({
      event: 'room:bot_step',
      roomCode: c1.roomCode,
      reconnectToken: j2.reconnectToken,
      payload: { expectedVersion: r1.version }
    });
    assert.equal(skipBot.ok, true);
    assert.equal(skipBot.skipped, true);

    const finishPlayerTurn = async (roomCode, reconnectToken, playerId, initialPatch) => {
      let patch = initialPatch;
      for (let step = 0; step < 12; step++) {
        if (!patch || patch.currentPlayerId !== playerId || patch.phase === GAME_PHASES.GAME_OVER) {
          break;
        }
        let res = null;
        if (patch.phase === GAME_PHASES.PRE_ROLL) {
          res = await handleAction({ event: 'turn:roll', roomCode, reconnectToken });
        } else if (patch.phase === GAME_PHASES.CARD_PICK) {
          res = await handleAction({
            event: 'turn:pick_card',
            roomCode,
            reconnectToken,
            payload: { slotIndex: 0 }
          });
        } else if (patch.phase === GAME_PHASES.PAYMENT_DUE) {
          res = await handleAction({ event: 'turn:pay_fee', roomCode, reconnectToken });
        } else if (patch.phase === GAME_PHASES.JUNCTION_CHOICE) {
          res = await handleAction({
            event: 'turn:choose_branch',
            roomCode,
            reconnectToken,
            payload: { nextNodeId: patch.pendingBranches?.[0]?.id }
          });
        } else if (patch.phase === GAME_PHASES.LAND_RESOLVE) {
          const me = patch.players?.find((p) => p.id === playerId);
          const alreadyOwned = Boolean(me && patch.ownership?.[me.nodeId]);
          if (!alreadyOwned) {
            res = await handleAction({ event: 'turn:buy', roomCode, reconnectToken });
          }
          if (!res?.ok) {
            res = await handleAction({ event: 'turn:end', roomCode, reconnectToken });
          }
        } else {
          res = await handleAction({ event: 'turn:end', roomCode, reconnectToken });
        }
        if (res?.statePatch) {
          patch = res.statePatch;
        } else {
          const fallbackDelta = await getRoomDelta({
            roomCode,
            reconnectToken,
            sinceEventSeq: 0,
            clientVersion: 0
          });
          patch = fallbackDelta.statePatch || patch;
          if (!res?.ok) break;
        }
      }
      return patch;
    };

    // Hoàn tất lượt p1 bất kể ô dừng (thẻ bài, đất trống, nộp phí hay quay thêm)
    await finishPlayerTurn(c1.roomCode, c1.reconnectToken, 'p1', r1.statePatch);

    // 6. Thử chạy p2 kết thúc lượt để tới p3 (Bot)
    const deltaP2 = await getRoomDelta({
      roomCode: c1.roomCode,
      reconnectToken: j2.reconnectToken,
      sinceEventSeq: 0,
      clientVersion: 0
    });
    if (deltaP2.statePatch?.currentPlayerId === 'p2') {
      await finishPlayerTurn(c1.roomCode, j2.reconnectToken, 'p2', deltaP2.statePatch);
    }

    // 7. Khi tới Bot (p3), test expectedVersion chống chạy trùng 2 lần
    const curState = await getRoomDelta({
      roomCode: c1.roomCode,
      reconnectToken: c1.reconnectToken,
      sinceEventSeq: 0,
      clientVersion: 0
    });
    if (curState.shouldBotAct) {
      const ver = curState.version;
      const botOk = await handleAction({
        event: 'room:bot_step',
        roomCode: c1.roomCode,
        reconnectToken: c1.reconnectToken,
        payload: { expectedVersion: ver }
      });
      assert.equal(botOk.ok, true);
      assert.equal(botOk.skipped, false);

      const botDup = await handleAction({
        event: 'room:bot_step',
        roomCode: c1.roomCode,
        reconnectToken: j2.reconnectToken,
        payload: { expectedVersion: ver }
      });
      assert.equal(botDup.ok, true);
      assert.equal(botDup.skipped, true);
    }

    // 8. Kiểm tra luật Đấu Giá Phá Sản mặc định trong phòng 3 người
    const bkRes = await handleAction({
      event: 'turn:declare_bankruptcy',
      roomCode: c1.roomCode,
      reconnectToken: c1.reconnectToken
    });
    assert.equal(bkRes.ok, true);
    assert.equal(bkRes.statePatch.players.find((p) => p.id === 'p1').bankrupt, true);
  });

  it('3. Vercel Web API Handlers (api/health.mjs & api/room.mjs) trả JSON hợp lệ', async () => {
    const hRes = await apiHealthGet();
    assert.equal(hRes.status, 200);
    const hJson = await hRes.json();
    assert.equal(hJson.ok, true);
    assert.equal(hJson.mode, 'vercel-online');

    const createReq = new Request('https://motvongvietnam.vercel.app/api/room', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ event: 'room:create', payload: { name: 'WebPlayer' } })
    });
    const cRes = await apiRoomPost(createReq);
    assert.equal(cRes.status, 200);
    const cJson = await cRes.json();
    assert.equal(cJson.ok, true);

    const deltaReq = new Request(
      `https://motvongvietnam.vercel.app/api/room?roomCode=${cJson.roomCode}&token=${cJson.reconnectToken}&sinceEventSeq=0&version=0`,
      { method: 'GET' }
    );
    const gRes = await apiRoomGet(deltaReq);
    assert.equal(gRes.status, 200);
    const gJson = await gRes.json();
    assert.equal(gJson.ok, true);
    assert.equal(gJson.hasUpdates, true);
    assert.equal(gJson.roomCode, cJson.roomCode);
  });

  it('4. FirebaseRtdbRoomStore tối ưu Spark Free: multi-path PATCH, snapshotJson, events<=15, meta fast-path & lazy TTL GC', async () => {
    const requests = [];
    const fakeDb = { srv_testsecret123: { rooms: {}, meta: {} } };

    // Chèn 1 phòng đã hết hạn để test lazy TTL GC
    fakeDb.srv_testsecret123.rooms.OLD1 = {
      roomCode: 'OLD1',
      version: 1,
      updatedAt: Date.now() - 100000,
      expiresAt: Date.now() - 5000,
      snapshotJson: '{}'
    };
    fakeDb.srv_testsecret123.meta.OLD1 = {
      version: 1,
      updatedAt: Date.now() - 100000,
      expiresAt: Date.now() - 5000,
      shouldBotAct: false
    };

    const mockFetch = async (url, init = {}) => {
      const method = (init.method || 'GET').toUpperCase();
      const parsed = new URL(url);
      requests.push({ method, pathname: parsed.pathname, search: parsed.search });
      const parts = parsed.pathname.replace(/^\//, '').replace(/\.json$/, '').split('/').filter(Boolean);
      const [root, bucket, code] = parts;
      if (root !== 'srv_testsecret123') {
        return new Response(JSON.stringify({ error: 'Permission denied' }), { status: 401 });
      }
      if (method === 'GET') {
        if (bucket === 'meta' && !code && parsed.searchParams.get('orderBy') === '"expiresAt"') {
          const endAt = Number(parsed.searchParams.get('endAt') || 0);
          const hit = {};
          for (const [k, m] of Object.entries(fakeDb[root].meta)) {
            if (Number(m.expiresAt || 0) <= endAt) hit[k] = m;
          }
          return new Response(JSON.stringify(hit), { status: 200 });
        }
        const val = code ? (fakeDb[root]?.[bucket]?.[code] ?? null) : (fakeDb[root]?.[bucket] ?? null);
        return new Response(JSON.stringify(val), { status: 200 });
      }
      if (method === 'PATCH') {
        const body = JSON.parse(init.body || '{}');
        for (const [pathKey, val] of Object.entries(body)) {
          const [b, c] = pathKey.split('/');
          if (val === null) {
            delete fakeDb[root][b][c];
          } else {
            fakeDb[root][b][c] = val;
          }
        }
        return new Response(JSON.stringify(body), { status: 200 });
      }
      return new Response(null, { status: 405 });
    };

    const store = new FirebaseRtdbRoomStore('https://example-rtdb.firebaseio.com', {
      secret: 'testsecret123',
      fetchImpl: mockFetch,
      gcCooldownMs: 0
    });

    const created = await handleAction({
      event: 'room:create',
      payload: { name: 'PlayerOne', options: { shuffleTurnOrder: false } },
      store
    });
    assert.equal(created.ok, true);

    const code = created.roomCode;
    const savedRoom = fakeDb.srv_testsecret123.rooms[code];
    const savedMeta = fakeDb.srv_testsecret123.meta[code];
    assert.ok(savedRoom, 'Phải lưu rooms/<CODE> qua multi-path PATCH');
    assert.ok(savedMeta, 'Phải lưu meta/<CODE> qua multi-path PATCH');
    assert.equal(typeof savedRoom.snapshotJson, 'string');
    assert.equal(savedRoom.snapshot, undefined, 'Không phình key JSON bằng snapshot lồng nhau');
    assert.equal(fakeDb.srv_testsecret123.rooms.OLD1, undefined, 'Lazy GC phải xoá phòng OLD1 hết hạn');
    assert.equal(fakeDb.srv_testsecret123.meta.OLD1, undefined, 'Lazy GC phải xoá meta OLD1 hết hạn');

    // Tạo > 15 events giả để kiểm tra cắt sự kiện <= 15 khi lưu
    const record = await store.get(code);
    record.snapshot.events = Array.from({ length: 24 }, (_, idx) => ({ id: idx + 1, type: 'roll', text: `ev${idx + 1}` }));
    record.snapshot.eventSeq = 24;
    await store.set(code, record, 43200);
    const joinRes = await handleAction({
      event: 'room:join',
      roomCode: code,
      payload: { name: 'PlayerTwo' },
      store
    });
    assert.equal(joinRes.ok, true);
    const persistedSnap = JSON.parse(fakeDb.srv_testsecret123.rooms[code].snapshotJson);
    assert.ok(persistedSnap.events.length <= 15, `Sự kiện lưu RTDB phải <= 15, thực tế=${persistedSnap.events.length}`);

    // Fast-path getRoomDelta khi clientVersion == meta.version -> chỉ đọc meta/, KHÔNG đọc rooms/
    requests.length = 0;
    const noChange = await getRoomDelta({
      roomCode: code,
      reconnectToken: joinRes.reconnectToken,
      sinceEventSeq: 24,
      clientVersion: joinRes.version,
      store
    });
    assert.equal(noChange.ok, true);
    assert.equal(noChange.hasUpdates, false);
    assert.equal(requests.some((r) => r.pathname.includes('/meta/')), true);
    assert.equal(requests.some((r) => r.pathname.includes('/rooms/')), false);

    // Non-blocking GC via waitUntilImpl trên đường nóng PATCH
    const queuedPromises = [];
    const nonBlockStore = new FirebaseRtdbRoomStore('https://example-rtdb.firebaseio.com', {
      secret: 'testsecret123',
      fetchImpl: mockFetch,
      gcCooldownMs: 0,
      waitUntilImpl: (p) => queuedPromises.push(p)
    });
    const setRec = await nonBlockStore.get(code);
    await nonBlockStore.set(code, setRec, 43200);
    assert.equal(queuedPromises.length, 1, 'set() phải đẩy GC vào waitUntil thay vì await chặn response');
    await queuedPromises[0];
  });

  it('5. Bảo mật phòng: phải có mã phiên mới đọc được ván, không nhận lựa chọn lạ, không lộ lỗi nội bộ', async () => {
    const created = await handleAction({
      event: 'room:create',
      payload: { name: 'An', options: { quizMode: true, quizRounds: 6, maxPlayers: 500, landmarksLore: { la: 1 } } }
    });
    assert.equal(created.ok, true);
    assert.equal(created.fullSync.landmarksLore.la, undefined);
    assert.equal(created.fullSync.boardGraph.meta.quizMode.quizRounds, 6);
    const { roomCode, reconnectToken } = created;

    for (const token of ['', 'sai-ma-phien', undefined]) {
      const peek = await getRoomDelta({ roomCode, reconnectToken: token });
      assert.equal(peek.ok, false);
      assert.equal(JSON.stringify(peek).includes('statePatch'), false);
    }
    assert.equal((await getRoomDelta({ roomCode, reconnectToken })).ok, true);

    const bots = [];
    for (let i = 0; i < 5; i += 1) bots.push((await handleAction({ event: 'room:add_bot', roomCode, reconnectToken })).ok);
    assert.deepEqual(bots, [true, true, true, false, false]);

    for (const bad of ['../A', '////', 'A?B#']) {
      assert.match((await handleAction({ event: 'room:join', roomCode: bad, payload: { name: 'B' } })).error, /Mã phòng không hợp lệ/);
      assert.equal((await getRoomDelta({ roomCode: bad, reconnectToken })).ok, false);
    }

    const originalError = console.error;
    console.error = () => {};
    try {
      const res = await apiRoomPost({ json: async () => { throw new Error('https://bi-mat.example/srv_abc'); } });
      assert.equal(res.status, 500);
      assert.equal((await res.text()).includes('bi-mat'), false);
    } finally {
      console.error = originalError;
    }
  });
});
