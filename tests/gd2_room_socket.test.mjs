import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { RoomManager } from '../src/server/RoomManager.mjs';
import { SocketServer } from '../src/server/SocketServer.mjs';
import { GAME_PHASES } from '../src/engine/GraphGameEngine.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

const boardData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/board_graph.json'), 'utf8'));
const cardsData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/journey_cards.json'), 'utf8'));

class FakeIo {
  constructor() {
    this.connHandler = null;
    this.sent = [];
    this.broadcasts = [];
  }
  on(event, cb) {
    if (event === 'connection') this.connHandler = cb;
  }
  to(roomCode) {
    return {
      emit: (event, payload) => {
        this.broadcasts.push({ roomCode, event, payload });
      }
    };
  }
  createSocket(id) {
    const handlers = {};
    const io = this;
    const socket = {
      id,
      rooms: new Set(),
      on(event, fn) {
        handlers[event] = fn;
      },
      join(rc) {
        socket.rooms.add(rc);
      },
      emit(event, payload) {
        io.sent.push({ to: id, event, payload });
      },
      trigger(event, payload = {}, ack = null) {
        if (handlers[event]) handlers[event](payload, ack);
      }
    };
    if (this.connHandler) this.connHandler(socket);
    return socket;
  }
}

function setupSocketTest(options = {}) {
  const io = new FakeIo();
  const rm = new RoomManager();
  const ss = new SocketServer(io, rm, { botStepDelayMs: 5, ...options });
  ss.attach();
  return { io, rm, ss };
}

function makeSeqRng(seq = [], fallback = 13.5 / 14) {
  let i = 0;
  return () => (i < seq.length ? seq[i++] : fallback);
}

function createStartedRoomWith2(rngSeq) {
  const { io, rm, ss } = setupSocketTest();
  const s1 = io.createSocket('sock_1');
  const s2 = io.createSocket('sock_2');
  const engineOpts = rngSeq ? { rng: makeSeqRng(rngSeq) } : {};
  s1.trigger('room:create', { name: 'Host', options: { maxPlayers: 4, shuffleTurnOrder: false, ...engineOpts } });
  const room = [...rm.rooms.values()][0];
  s2.trigger('room:join', { roomCode: room.roomCode, name: 'Guest' });
  s1.trigger('game:start', {});
  return { io, rm, ss, room, s1, s2 };
}

describe('VN34 AR Board — Bộ kiểm thử GĐ-2 / M1 (RoomManager & SocketServer)', () => {
  it('1. RoomManager tạo mã phòng 4 ký tự, nạp đúng board 56 ô + landmarksLore', () => {
    const rm = new RoomManager();
    const c = rm.createRoom('sock_a', 'An');
    assert.equal(c.ok, true);
    assert.match(c.roomCode, /^[A-Z0-9]{4}$/);
    const full = c.fullSync;
    assert.equal(full.boardGraph.nodes.length, 56);
    assert.equal(Object.keys(full.landmarksLore.provinces).length, 34);
  });

  it('2. Join / Disconnect & Reconnect qua reconnectToken giữ nguyên ghế', () => {
    const rm = new RoomManager();
    const c = rm.createRoom('sock_a', 'An');
    const j = rm.joinRoom(c.roomCode, 'sock_b', 'Bình');
    assert.equal(j.ok, true);
    const room = rm.getRoom(c.roomCode);

    rm.handleDisconnect('sock_b');
    assert.equal(room.engine.players[1].connected, false);

    const r = rm.reconnectPlayer(c.roomCode, j.reconnectToken, 'sock_b2');
    assert.equal(r.ok, true);
    assert.equal(room.engine.players[1].connected, true);
  });

  it('3. SocketServer từ chối thao tác khi sai lượt hoặc chưa bắt đầu ván (action_error)', () => {
    const { io, rm, ss } = setupSocketTest();
    try {
      const s1 = io.createSocket('s1');
      const s2 = io.createSocket('s2');
      s1.trigger('room:create', { name: 'An', options: { shuffleTurnOrder: false } });
      const room = [...rm.rooms.values()][0];
      s2.trigger('room:join', { roomCode: room.roomCode, name: 'Bình' });

      s1.trigger('turn:roll', {});
      assert.ok(io.sent.some((m) => m.to === 's1' && m.event === 'action_error'));

      s1.trigger('game:start', {});
      io.sent.length = 0;
      s2.trigger('turn:roll', {});
      assert.ok(io.sent.some((m) => m.to === 's2' && m.event === 'action_error'));
    } finally {
      ss.dispose();
    }
  });

  it('4. SocketServer xử lý luồng Roll -> Buy Stage 0 -> EndTurn trên bàn 56 ô', () => {
    const { ss, room, s1 } = createStartedRoomWith2([13.5 / 14]);
    try {
      s1.trigger('turn:roll', {});
      assert.equal(room.engine.players[0].nodeId, 'an_giang');
      s1.trigger('turn:buy', {});
      assert.equal(room.engine.ownership.an_giang.stage, 0);
      s1.trigger('turn:end', {});
      assert.equal(room.engine.getCurrentPlayer().id, room.engine.players[1].id);
    } finally {
      ss.dispose();
    }
  });

  it('5. SocketServer xử lý luồng Decline -> Auction -> Bid -> Pass -> Thắng đấu giá', () => {
    const { ss, room, s1, s2 } = createStartedRoomWith2([13.5 / 14]);
    try {
      s1.trigger('turn:roll', {});
      s1.trigger('turn:decline_buy', {});
      assert.equal(room.engine.phase, GAME_PHASES.AUCTION);

      const bidder1 = room.engine.getCurrentAuctionBidderId();
      const sockB1 = bidder1 === room.engine.players[0].id ? s1 : s2;
      const sockB2 = bidder1 === room.engine.players[0].id ? s2 : s1;

      sockB1.trigger('auction:bid', { amount: 60 });
      assert.equal(room.engine.auction.currentBid, 60);
      sockB2.trigger('auction:pass', {});

      assert.equal(room.engine.auction, null);
      assert.equal(room.engine.ownership.an_giang.ownerId, bidder1);
    } finally {
      ss.dispose();
    }
  });

  it('6. SocketServer xử lý Jail: jail:pay_bail và jail:use_card', () => {
    const { ss, room, s1 } = createStartedRoomWith2([13.5 / 14]);
    try {
      const p1 = room.engine.players[0];
      p1.nodeId = 'ben_pha_cho_gio';
      p1.inJail = true;

      s1.trigger('jail:pay_bail', {});
      assert.equal(p1.inJail, false);
      assert.equal(p1.money, 1450);

      p1.inJail = true;
      p1.cards.push('get_out_of_jail_free');
      s1.trigger('jail:use_card', {});
      assert.equal(p1.inJail, false);
      assert.equal(p1.cards.includes('get_out_of_jail_free'), false);
    } finally {
      ss.dispose();
    }
  });

  it('7. SocketServer xử lý Thế chấp / Chuộc / Bán Địa Danh (mortgage / unmortgage / sell_landmark)', () => {
    const { ss, room, s1 } = createStartedRoomWith2([13.5 / 14]);
    try {
      const p1 = room.engine.players[0];
      room.engine.ownership.ca_mau = { ownerId: p1.id, stage: 1, mortgaged: false, invested: 85 };

      s1.trigger('property:sell_landmark', { nodeId: 'ca_mau' });
      assert.equal(room.engine.ownership.ca_mau.stage, 0);

      s1.trigger('property:mortgage', { nodeId: 'ca_mau' });
      assert.equal(room.engine.ownership.ca_mau.mortgaged, true);

      s1.trigger('property:unmortgage', { nodeId: 'ca_mau' });
      assert.equal(room.engine.ownership.ca_mau.mortgaged, false);
    } finally {
      ss.dispose();
    }
  });

  it('8. SocketServer xử lý Trade P2P (trade:propose -> trade:respond -> trade:cancel)', () => {
    const { ss, room, s1, s2 } = createStartedRoomWith2();
    try {
      const p1 = room.engine.players[0];
      const p2 = room.engine.players[1];
      room.engine.ownership.ca_mau = { ownerId: p1.id, stage: 0, mortgaged: false, invested: 60 };

      s1.trigger('trade:propose', {
        toId: p2.id,
        offerMoney: 10,
        offerNodes: ['ca_mau'],
        requestMoney: 80,
        requestNodes: []
      });
      assert.ok(room.engine.pendingTrade);
      s2.trigger('trade:respond', { accept: true });
      assert.equal(room.engine.ownership.ca_mau.ownerId, p2.id);

      s1.trigger('trade:propose', {
        toId: p2.id,
        offerMoney: 50,
        offerNodes: [],
        requestMoney: 10,
        requestNodes: []
      });
      assert.ok(room.engine.pendingTrade);
      s1.trigger('trade:cancel', {});
      assert.equal(room.engine.pendingTrade, null);
    } finally {
      ss.dispose();
    }
  });

  it('9. SocketServer xử lý thẻ giữ tay turn:use_card (choose_destination & remote_upgrade_stage2)', () => {
    const { ss, room, s1 } = createStartedRoomWith2();
    try {
      const p1 = room.engine.players[0];
      p1.cards.push('choose_destination', 'remote_upgrade_stage2');
      room.engine.ownership.hue = { ownerId: p1.id, stage: 1, mortgaged: false, invested: 320 };

      s1.trigger('turn:use_card', { cardId: 'remote_upgrade_stage2', params: { nodeId: 'hue' } });
      assert.equal(room.engine.ownership.hue.stage, 2);

      room.engine.cardUsedThisTurn = false;
      s1.trigger('turn:use_card', { cardId: 'choose_destination', params: { targetNodeId: 'ha_noi' } });
      assert.equal(p1.nodeId, 'ha_noi');
    } finally {
      ss.dispose();
    }
  });

  it('10. SocketServer xử lý turn:declare_bankruptcy trong pha DEBT_RESOLVE', () => {
    const { ss, room, s1 } = createStartedRoomWith2();
    try {
      const p1 = room.engine.players[0];
      p1.money = -100;
      room.engine.phase = GAME_PHASES.DEBT_RESOLVE;
      room.engine.debtContext = { playerId: p1.id, creditorId: room.engine.players[1].id };

      s1.trigger('turn:declare_bankruptcy', {});
      assert.equal(p1.bankrupt, true);
      assert.equal(room.engine.phase, GAME_PHASES.GAME_OVER);
    } finally {
      ss.dispose();
    }
  });

  it('11. RoomManager.handleTurnTimeout tự động passBid trong AUCTION và autoResolveDebt trong DEBT_RESOLVE', () => {
    const { ss, rm, room } = createStartedRoomWith2([13.5 / 14]);
    try {
      const p1 = room.engine.players[0];
      const p2 = room.engine.players[1];

      room.engine.rollAndMove(p1.id);
      room.engine.declineBuyAndStartAuction(p1.id);
      const firstBidder = room.engine.getCurrentAuctionBidderId();
      rm.handleTurnTimeout(room.roomCode);
      assert.notEqual(room.engine.getCurrentAuctionBidderId(), firstBidder);

      p2.money = -50;
      room.engine.phase = GAME_PHASES.DEBT_RESOLVE;
      room.engine.debtContext = { playerId: p2.id, creditorId: p1.id };
      room.engine.currentPlayerIdx = 1;
      rm.handleTurnTimeout(room.roomCode);
      assert.equal(p2.bankrupt, true);
    } finally {
      ss.dispose();
    }
  });

  it('12. Bot AI tự động đấu giá (AUCTION) và xử lý Bến Phà Chờ Gió (inJail)', () => {
    const { io, rm, ss } = setupSocketTest({ autoRunBots: false });
    try {
      const s1 = io.createSocket('host');
      s1.trigger('room:create', { name: 'Host', options: { maxPlayers: 4, shuffleTurnOrder: false } });
      const room = [...rm.rooms.values()][0];
      s1.trigger('room:add_bot', {});
      s1.trigger('game:start', {});

      const p1 = room.engine.players[0];
      const bot = room.engine.players[1];

      room.engine.players[0].nodeId = 'ca_mau';
      room.engine.phase = GAME_PHASES.LAND_RESOLVE;
      room.engine.declineBuyAndStartAuction(p1.id);
      if (room.engine.getCurrentAuctionBidderId() !== bot.id) {
        room.engine.passBid(p1.id);
      }
      assert.equal(room.engine.getCurrentAuctionBidderId(), bot.id);
      ss._executeOneBotStep(room);
      assert.equal(room.engine.getCurrentAuctionBidderId() !== bot.id || room.engine.auction === null, true);

      room.engine.auction = null;
      bot.nodeId = 'ben_pha_cho_gio';
      bot.inJail = true;
      room.engine.phase = GAME_PHASES.PRE_ROLL;
      room.engine.currentPlayerIdx = 1;
      ss._executeOneBotStep(room);
      assert.equal(bot.inJail === false || room.engine.phase !== GAME_PHASES.PRE_ROLL, true);
    } finally {
      ss.dispose();
    }
  });

  it('13. Bot AI phản hồi Trade công bằng (chấp nhận có lời, từ chối thua lỗ)', () => {
    const { io, rm, ss } = setupSocketTest({ autoRunBots: false });
    try {
      const s1 = io.createSocket('host');
      s1.trigger('room:create', { name: 'Host', options: { shuffleTurnOrder: false } });
      const room = [...rm.rooms.values()][0];
      s1.trigger('room:add_bot', {});
      s1.trigger('game:start', {});

      const p1 = room.engine.players[0];
      const bot = room.engine.players[1];
      room.engine.ownership.ca_mau = { ownerId: bot.id, stage: 0, mortgaged: false, invested: 60 };

      // Chào giá cao (150k mua Cà Mau 60k) -> Bot đồng ý
      room.engine.proposeTrade(p1.id, bot.id, {
        offerMoney: 150,
        offerNodes: [],
        requestMoney: 0,
        requestNodes: ['ca_mau']
      });
      ss._executeOneBotStep(room);
      assert.equal(room.engine.pendingTrade, null);
      assert.equal(room.engine.ownership.ca_mau.ownerId, p1.id);

      // Chào giá bèo (10k mua Cà Mau 60k) -> Bot từ chối
      room.engine.ownership.ca_mau.ownerId = bot.id;
      room.engine.proposeTrade(p1.id, bot.id, {
        offerMoney: 10,
        offerNodes: [],
        requestMoney: 0,
        requestNodes: ['ca_mau']
      });
      ss._executeOneBotStep(room);
      assert.equal(room.engine.pendingTrade, null);
      assert.equal(room.engine.ownership.ca_mau.ownerId, bot.id);
    } finally {
      ss.dispose();
    }
  });

  it('14. Bot AI chạy full lượt qua SocketServer timer không treo deadlock', async () => {
    const { io, rm, ss } = setupSocketTest({ botStepDelayMs: 5 });
    try {
      const s1 = io.createSocket('host');
      s1.trigger('room:create', { name: 'Host', options: { maxPlayers: 2, shuffleTurnOrder: false, rng: makeSeqRng([], 13.5 / 14) } });
      const room = [...rm.rooms.values()][0];
      s1.trigger('room:add_bot', {});
      s1.trigger('game:start', {});

      s1.trigger('turn:roll', {});
      if (room.engine.phase === GAME_PHASES.LAND_RESOLVE) s1.trigger('turn:buy', {});
      if (room.engine.phase !== GAME_PHASES.PRE_ROLL) s1.trigger('turn:end', {});

      await new Promise((r) => setTimeout(r, 150));
      assert.equal(room.engine.round >= 2 || room.engine.turnCounter >= 3, true);
    } finally {
      ss.dispose();
    }
  });

  it('15. Đo tải tối đa: state_patch < 4096 bytes khi 4 người sở hữu đủ 42 ô + AUCTION + TRADE', () => {
    const rm = new RoomManager();
    const c = rm.createRoom('h', 'P1');
    rm.joinRoom(c.roomCode, 'p2s', 'P2');
    rm.joinRoom(c.roomCode, 'p3s', 'P3');
    rm.joinRoom(c.roomCode, 'p4s', 'P4');
    const r = rm.getRoom(c.roomCode);
    r.engine.startGame();

    const buyables = boardData.nodes.filter((n) => ['province', 'extreme_point', 'airport'].includes(n.type));
    assert.equal(buyables.length, 42);
    buyables.forEach((n, idx) => {
      const ownerId = r.engine.players[idx % 4].id;
      r.engine.ownership[n.id] = {
        ownerId,
        stage: n.type === 'province' ? (idx % 4) : 1,
        mortgaged: idx % 9 === 0,
        invested: n.price
      };
    });
    r.engine.players.forEach((p, idx) => {
      p.cards = ['get_out_of_jail_free', 'choose_destination', 'remote_upgrade_stage2', 'toll_shield_half'];
      p.inJail = idx === 1;
    });
    r.engine.proposeTrade(r.engine.players[0].id, r.engine.players[1].id, {
      offerMoney: 100,
      offerNodes: ['ca_mau'],
      requestMoney: 50,
      requestNodes: ['an_giang']
    });
    r.engine.phase = GAME_PHASES.AUCTION;
    r.engine.auction = {
      nodeId: 'khanh_hoa',
      currentBid: 250,
      highestBidderId: r.engine.players[0].id,
      activeBidders: r.engine.players.map((x) => x.id),
      currentBidderIdx: 1,
      minIncrement: 10
    };

    const patch = r.engine.getStatePatch();
    const bytes = Buffer.byteLength(JSON.stringify(patch), 'utf8');
    console.log(`   [Metric] state_patch max-load (42 ô + AUCTION + TRADE) = ${bytes} bytes`);
    assert.ok(bytes < 4096, `state_patch max-load ${bytes} bytes vượt ngưỡng 4096!`);
  });

  it('16. Benchmark hiệu năng: 500 hành động tung + mua/bay/kết thúc lượt trung bình < 5 ms/op', () => {
    const rm = new RoomManager();
    const c = rm.createRoom('h', 'Bench1');
    rm.joinRoom(c.roomCode, 'b2', 'Bench2');
    const eng = rm.getRoom(c.roomCode).engine;
    eng.startGame();

    const t0 = performance.now();
    let ops = 0;
    for (let i = 0; i < 250 && eng.phase !== GAME_PHASES.GAME_OVER; i++) {
      const pid = eng.getCurrentPlayer().id;
      if (eng.players.find((p) => p.id === pid)?.inJail) {
        eng.payJailBail(pid);
      }
      eng.rollAndMove(pid);
      ops++;
      if (eng.phase === GAME_PHASES.CARD_PICK) {
        eng.pickPendingCard(pid, 0);
        ops++;
      }
      if (eng.phase === GAME_PHASES.PAYMENT_DUE) {
        eng.confirmPendingPayment(pid);
        ops++;
      }
      if (eng.phase === GAME_PHASES.LAND_RESOLVE) {
        eng.buyCurrentNode(pid);
        ops++;
      } else if (eng.phase === GAME_PHASES.DEBT_RESOLVE) {
        eng.autoResolveDebt(pid);
        ops++;
      }
      if (eng.phase !== GAME_PHASES.GAME_OVER && eng.phase !== GAME_PHASES.PRE_ROLL) {
        eng.endTurn(pid);
        ops++;
      }
    }
    const avgMs = (performance.now() - t0) / Math.max(1, ops);
    console.log(`   [Metric] Benchmark ${ops} ops = ${avgMs.toFixed(4)} ms/op`);
    assert.ok(avgMs < 5, `Tốc độ ${avgMs.toFixed(3)} ms/op chậm hơn 5ms!`);
  });

  it('17. Kiểm thử an toàn toàn bộ 20 Thẻ Hành Trình & 20 Thẻ Lễ Hội (40/40) không gây exception', () => {
    const allCards = [
      ...cardsData.chance.map((card, i) => ({ type: 'chance', idx: i, card })),
      ...cardsData.chest.map((card, i) => ({ type: 'chest', idx: i, card }))
    ];
    assert.equal(allCards.length, 40);

    for (const item of allCards) {
      const rm = new RoomManager();
      const c = rm.createRoom('h', 'P1');
      rm.joinRoom(c.roomCode, 'g', 'P2');
      const eng = rm.getRoom(c.roomCode).engine;
      eng.startGame();
      eng.ownership.ca_mau = { ownerId: eng.players[0].id, stage: 1, mortgaged: false, invested: 85 };

      const targetIndex = item.type === 'chance' ? 9 : 2;
      eng.players[0].nodeId = boardData.nodes[targetIndex].id;
      assert.doesNotThrow(() => {
        eng._applyCardAction(eng.players[0], item.card, item.type);
      }, `Thẻ ${item.card.id} (${item.card.action}) gây lỗi!`);
    }
  });

  it('18. Không cho phép người chơi thứ 5 vào phòng tối đa 4 người', () => {
    const rm = new RoomManager();
    const c = rm.createRoom('s1', 'P1');
    assert.equal(rm.joinRoom(c.roomCode, 's2', 'P2').ok, true);
    assert.equal(rm.joinRoom(c.roomCode, 's3', 'P3').ok, true);
    assert.equal(rm.joinRoom(c.roomCode, 's4', 'P4').ok, true);
    const full = rm.joinRoom(c.roomCode, 's5', 'P5');
    assert.equal(full.ok, false);
  });

  it('19. Host kích bot khi ở trạng thái WAITING thành công, từ chối khi không phải Host', () => {
    const { io, rm, ss } = setupSocketTest();
    try {
      const s1 = io.createSocket('h1');
      const s2 = io.createSocket('g1');
      s1.trigger('room:create', { name: 'Host' });
      const room = [...rm.rooms.values()][0];
      s2.trigger('room:join', { roomCode: room.roomCode, name: 'Guest' });

      io.sent.length = 0;
      s2.trigger('room:add_bot', {});
      assert.ok(io.sent.some((m) => m.to === 'g1' && m.event === 'action_error'));
      assert.equal(room.engine.players.length, 2);

      s1.trigger('room:add_bot', {});
      assert.equal(room.engine.players.length, 3);
      assert.equal(room.engine.players[2].isBot, true);
    } finally {
      ss.dispose();
    }
  });

  it('20. RoomManager cập nhật round & month đồng bộ qua 12 tháng khi tất cả xong vòng', () => {
    const rm = new RoomManager();
    const c = rm.createRoom('s1', 'P1', { shuffleTurnOrder: false, rng: () => 13.5 / 14 });
    rm.joinRoom(c.roomCode, 's2', 'P2');
    const eng = rm.getRoom(c.roomCode).engine;
    eng.startGame();

    assert.equal(eng.round, 1);
    assert.equal(eng.month, 1);

    eng.rollAndMove(eng.players[0].id);
    eng.endTurn(eng.players[0].id);
    eng.rollAndMove(eng.players[1].id);
    eng.endTurn(eng.players[1].id);

    assert.equal(eng.round, 2);
    assert.equal(eng.month, 2);
    assert.equal(eng.season, 'spring');
  });

  it('21. RoomManager bật mặc định confirmPaymentBeforeDeduct & auctionBankruptProperties cho phòng Online', () => {
    const { ss, rm, room, s1 } = createStartedRoomWith2([13.5 / 14]);
    try {
      const p1 = room.engine.players[0];
      const p2 = room.engine.players[1];
      assert.equal(room.engine.confirmPaymentBeforeDeduct, true);
      assert.equal(room.engine.auctionBankruptProperties, true);

      // Tạo phòng 3 người để kiểm chứng Đấu Giá Thanh Lý khi 1 người phá sản
      const c3 = rm.createRoom('h3', 'Host3', { shuffleTurnOrder: false, rng: () => 13.5 / 14 });
      rm.joinRoom(c3.roomCode, 'g3a', 'Khách A');
      rm.joinRoom(c3.roomCode, 'g3b', 'Khách B');
      const eng3 = rm.getRoom(c3.roomCode).engine;
      eng3.startGame();
      eng3.ownership.an_giang = { ownerId: 'p2', stage: 1, mortgaged: false };
      eng3.ownership.ca_mau = { ownerId: 'p1', stage: 0, mortgaged: false };

      const mBefore = eng3.players[0].money;
      eng3.rollAndMove('p1');
      assert.equal(eng3.phase, GAME_PHASES.PAYMENT_DUE);
      assert.equal(eng3.players[0].money, mBefore);

      // Trả phí qua SocketServer trên phòng 2 người
      room.engine.ownership.an_giang = { ownerId: p2.id, stage: 1, mortgaged: false };
      room.engine.ownership.ca_mau = { ownerId: p1.id, stage: 0, mortgaged: false };
      s1.trigger('turn:roll', {});
      assert.equal(room.engine.phase, GAME_PHASES.PAYMENT_DUE);
      s1.trigger('turn:pay_fee', {});
      assert.equal(room.engine.players[0].money, 1472); // 25 Xu, tháng 1 nắng đẹp +10%

      // Phá sản trên phòng 3 người -> mở đấu giá thanh lý ca_mau
      eng3.declareBankruptcy('p1');
      assert.equal(eng3.phase, GAME_PHASES.AUCTION);
      assert.equal(eng3.auction?.nodeId, 'ca_mau');
      assert.equal(eng3.auction?.isBankruptSale, true);
    } finally {
      ss.dispose();
    }
  });
});
