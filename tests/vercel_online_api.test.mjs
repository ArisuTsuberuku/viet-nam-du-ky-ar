import { describe, it, beforeEach } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GAME_PHASES, GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';
import { resetMemoryStoreForTests } from '../src/server/OnlineRoomStore.mjs';
import { getRoomDelta, handleAction } from '../src/server/OnlineRoomService.mjs';
import { GET as apiHealthGet } from '../api/health.mjs';
import { GET as apiRoomGet, POST as apiRoomPost } from '../api/room.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');

describe('Monopoly Việt v4.4 — Vercel Online API & Snapshot Serialization', () => {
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

    // Nếu qua mặt bước CARD_PICK / PAYMENT_DUE / LAND_RESOLVE
    if (r1.statePatch.phase === GAME_PHASES.CARD_PICK) {
      await handleAction({
        event: 'turn:pick_card',
        roomCode: c1.roomCode,
        reconnectToken: c1.reconnectToken,
        payload: { slotIndex: 0 }
      });
    }
    const afterEnd1 = await handleAction({
      event: 'turn:end',
      roomCode: c1.roomCode,
      reconnectToken: c1.reconnectToken
    });
    // Xử lý nốt nếu p1 vẫn còn lượt phụ (bonusTurn) hoặc đang giữ lượt
    if (afterEnd1.statePatch.currentPlayerId === 'p1' && afterEnd1.statePatch.phase === GAME_PHASES.PRE_ROLL) {
      const r1b = await handleAction({
        event: 'turn:roll',
        roomCode: c1.roomCode,
        reconnectToken: c1.reconnectToken
      });
      if (r1b.statePatch.phase === GAME_PHASES.CARD_PICK) {
        await handleAction({
          event: 'turn:pick_card',
          roomCode: c1.roomCode,
          reconnectToken: c1.reconnectToken,
          payload: { slotIndex: 0 }
        });
      }
      await handleAction({
        event: 'turn:end',
        roomCode: c1.roomCode,
        reconnectToken: c1.reconnectToken
      });
    }

    // 6. Thử chạy p2 kết thúc lượt để tới p3 (Bot)
    let deltaP2 = await getRoomDelta({
      roomCode: c1.roomCode,
      reconnectToken: j2.reconnectToken,
      sinceEventSeq: 0,
      clientVersion: 0
    });
    if (deltaP2.statePatch.currentPlayerId === 'p2') {
      const r2 = await handleAction({
        event: 'turn:roll',
        roomCode: c1.roomCode,
        reconnectToken: j2.reconnectToken
      });
      if (r2.statePatch.phase === GAME_PHASES.CARD_PICK) {
        await handleAction({
          event: 'turn:pick_card',
          roomCode: c1.roomCode,
          reconnectToken: j2.reconnectToken,
          payload: { slotIndex: 0 }
        });
      }
      const end2 = await handleAction({
        event: 'turn:end',
        roomCode: c1.roomCode,
        reconnectToken: j2.reconnectToken
      });
      if (end2.statePatch.currentPlayerId === 'p2' && end2.statePatch.phase === GAME_PHASES.PRE_ROLL) {
        const r2b = await handleAction({
          event: 'turn:roll',
          roomCode: c1.roomCode,
          reconnectToken: j2.reconnectToken
        });
        if (r2b.statePatch.phase === GAME_PHASES.CARD_PICK) {
          await handleAction({
            event: 'turn:pick_card',
            roomCode: c1.roomCode,
            reconnectToken: j2.reconnectToken,
            payload: { slotIndex: 0 }
          });
        }
        await handleAction({
          event: 'turn:end',
          roomCode: c1.roomCode,
          reconnectToken: j2.reconnectToken
        });
      }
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
});
