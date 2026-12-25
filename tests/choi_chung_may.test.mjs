import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LocalMonopolyClient, seatToAct } from '../src/engine/LocalClientCore.mjs';

const read = (f) => JSON.parse(fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'));
const html = fs.readFileSync(new URL('../public/index.html', import.meta.url), 'utf8');
const data = {
  boardGraphData: read('data/board_graph.json'), cardsData: read('data/journey_cards.json'),
  landmarksLore: read('data/landmarks_lore.json'), quizBank: read('data/quiz_bank.json')
};
const NAMES = ['An', 'Bình', 'Chi', 'Dũng'];

async function openTable(humans, bots = 0, options = {}) {
  const c = new LocalMonopolyClient({ botStepDelayMs: 1e9 });
  Object.assign(c, structuredClone(data), { connected: true });
  const res = await c.emit('room:create', { name: NAMES[0], extraSeats: NAMES.slice(1, humans).map((name) => ({ name })), options });
  assert.equal(res.ok, true);
  for (let i = 0; i < bots; i++) assert.equal((await c.emit('room:add_bot')).ok, true);
  return { c, res };
}

/** Bấm thay người chơi, đúng những nút màn hình đưa ra cho người đang cầm máy. */
function nextPress(c, patch) {
  const me = patch.players.find((p) => p.id === c.playerId);
  const rand = Math.random();
  if (patch.phase === 'QUIZ') {
    const { quiz } = patch;
    if (quiz.stage === 'pick') return ['quiz:pick', { star: Math.floor(rand * 4), lock: true }];
    const star = quiz.participants.find((p) => p.id === me.id).star || quiz.questions[0].star;
    return ['quiz:answer', { star, answerIndex: Math.floor(rand * 2), elapsedMs: 3000 }];
  }
  if (patch.phase === 'AUCTION') {
    const bid = (patch.auction.highestBidderId ? patch.auction.currentBid : 0) + Math.max(patch.auction.minIncrement, patch.auction.startPrice || 0);
    return rand < 0.6 && me.money > bid + 100 ? ['auction:bid', { amount: bid }] : ['auction:pass'];
  }
  if (patch.phase === 'PRE_ROLL') return ['turn:roll'];
  if (patch.phase === 'CARD_PICK') return ['turn:pick_card', { slotIndex: 0 }];
  if (patch.phase === 'PAYMENT_DUE') return ['turn:pay_fee'];
  if (patch.phase === 'JUNCTION_CHOICE') return ['turn:choose_branch', { nextNodeId: patch.pendingBranches[0].id }];
  if (patch.phase === 'DEBT_RESOLVE') return ['turn:declare_bankruptcy'];
  if (patch.phase === 'LAND_RESOLVE' && !patch.quiz && !patch.ownership[me.nodeId] && !c.engine.quizBank) {
    return rand < 0.6 && me.money > 500 ? ['turn:buy'] : ['turn:decline_buy'];
  }
  return ['turn:end'];
}

async function playToEnd(c) {
  assert.equal((await c.emit('game:start')).ok, true);
  const acted = new Map();
  for (let i = 0; i < 20000 && c.engine.phase !== 'GAME_OVER'; i++) {
    if (c._shouldBotActNow()) { c._executeOneBotStep(); continue; }
    const patch = c.engine.getStatePatch();
    const [event, payload] = nextPress(c, patch);
    const res = await c.emit(event, payload);
    assert.equal(res.ok, true, `${event} của ${c.playerId} ở pha ${patch.phase}: ${res.error}`);
    acted.set(patch.phase, (acted.get(patch.phase) || new Set()).add(patch.phase === 'AUCTION' || patch.phase === 'QUIZ' ? 'khác lượt' : c.playerId));
  }
  c._clearBotTimer();
  assert.equal(c.engine.phase, 'GAME_OVER');
  return acted;
}

describe('Chơi chung một máy', () => {
  it('Sảnh có 2, 3, 4 người, mặc định 4', () => {
    assert.deepEqual([...html.matchAll(/data-seat-count="(\d)" aria-pressed="(\w+)"/g)].map((m) => m[1] + m[2]), ['2false', '3false', '4true']);
    assert.match(html, /id="btn-shared-play"/);
  });

  it('Mở bàn 4 người thật, đổi tên và nhân vật cho từng ghế', async () => {
    const { c, res } = await openTable(4);
    assert.deepEqual(res.seatIds, ['p1', 'p2', 'p3', 'p4']);
    assert.deepEqual(res.fullSync.statePatch.players.map((p) => [p.name, p.isBot]), NAMES.map((n) => [n, false]));
    assert.equal((await c.emit('player:rename', { name: 'Chi Mai', seatId: 'p3' })).ok, true);
    assert.equal((await c.emit('player:character', { characterId: 'ngo_quyen', seatId: 'p4' })).ok, true);
    assert.equal(c.engine.getPlayer('p3').name, 'Chi Mai');
    assert.equal(c.engine.getPlayer('p4').characterId, 'ngo_quyen');
    assert.equal(c.engine.getPlayer('p1').name, 'An');
    // Ghế lạ (bot, người không có) không sửa được, lệnh về người đang cầm máy.
    assert.equal(c._seatOf({ seatId: 'p9' }, 'p1'), 'p1');
  });

  it('Máy được giao đúng người: tới lượt, đấu giá, câu hỏi, chờ bot', () => {
    const seats = ['p1', 'p2', 'p3'];
    const players = ['p2', 'p4', 'p1', 'p3'].map((id) => ({ id }));
    assert.equal(seatToAct({ phase: 'PRE_ROLL', players, currentPlayerId: 'p3' }, seats, 'p1'), 'p3');
    assert.equal(seatToAct({ phase: 'PRE_ROLL', players, currentPlayerId: 'p4' }, seats, 'p1'), 'p1');
    assert.equal(seatToAct({ phase: 'AUCTION', players, currentPlayerId: 'p1', auction: { activeBidders: ['p2', 'p3'], currentBidderIdx: 1 } }, seats, 'p1'), 'p3');
    const quiz = (done) => ({ phase: 'QUIZ', players, currentPlayerId: 'p1', quiz: { playerId: 'p1', participants: ['p1', 'p2', 'p3', 'p4'].map((id) => ({ id, done: done.includes(id) })) } });
    assert.equal(seatToAct(quiz([]), seats, 'p2'), 'p1');
    assert.equal(seatToAct(quiz(['p1']), seats, 'p1'), 'p3');
    assert.equal(seatToAct(quiz(['p1', 'p3']), seats, 'p3'), 'p2');
    assert.equal(seatToAct(quiz(['p1', 'p2', 'p3']), seats, 'p2'), 'p2');
  });

  for (const [humans, bots] of [[2, 0], [3, 0], [4, 0], [2, 2]]) {
    it(`${humans} người${bots ? `, ${bots} bot` : ''}: ván thường và Học mà chơi đi tới hết ván, ai cũng được bấm`, async () => {
      const { c } = await openTable(humans, bots);
      const acted = await playToEnd(c);
      assert.equal(acted.get('PRE_ROLL').size, humans);
      const quiz = await openTable(humans, bots, { quizMode: true, quizRounds: 8 });
      assert.ok((await playToEnd(quiz.c)).has('QUIZ'));
    });
  }

  it('Một người với bot không đổi: không gửi seatId, người chơi luôn là p1', async () => {
    const { c } = await openTable(1, 3);
    const patches = [];
    c.on('state_patch', (p) => patches.push(p));
    await playToEnd(c);
    assert.ok(patches.length > 10 && patches.every((p) => !('seatId' in p)));
    assert.equal(c.playerId, 'p1');
  });
});
