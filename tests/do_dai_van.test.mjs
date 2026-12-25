import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GAME_PHASES, GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';
import { LocalMonopolyClient } from '../src/engine/LocalClientCore.mjs';
import { handleAction } from '../src/server/OnlineRoomService.mjs';

const read = (f) => JSON.parse(fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'));
const html = fs.readFileSync(new URL('../public/index.html', import.meta.url), 'utf8');
const board = read('data/board_graph.json');
const cards = read('data/journey_cards.json');

/** Ván hai người, đưa thẳng tới cuối vòng cho trước rồi chuyển sang lượt người đầu. */
function endOfRound(round, options = {}) {
  const engine = new GraphGameEngineCore(board, cards, { shuffleTurnOrder: false, ...options });
  engine.addPlayer('p1', 'An');
  engine.addPlayer('p2', 'Bình');
  engine.startGame('p1');
  engine.round = round;
  engine.currentPlayerIdx = 1;
  engine._advanceTurnToNextPlayer();
  return engine;
}

describe('Độ dài ván thường', () => {
  it('Sảnh có hai lựa chọn, mặc định 24 vòng', () => {
    assert.deepEqual(
      [...html.matchAll(/data-game-length="(\w+)" aria-pressed="(\w+)"/g)].map((m) => `${m[1]}:${m[2]}`),
      ['24:true', 'unlimited:false']
    );
    assert.equal(board.meta.economy.maxRounds, 24);
  });

  it('Mặc định: hết vòng 24 thì tính điểm và kết thúc', () => {
    const engine = endOfRound(24);
    assert.equal(engine.phase, GAME_PHASES.GAME_OVER);
    assert.equal(engine.winner.reason, 'max_rounds_score');
  });

  it('Không giới hạn: qua vòng 24 vẫn chơi tiếp, tháng vẫn xoay vòng', () => {
    const engine = endOfRound(24, { unlimitedRounds: true });
    assert.notEqual(engine.phase, GAME_PHASES.GAME_OVER);
    assert.equal(engine.round, 25);
    assert.equal(engine.month, 1);
    assert.equal(endOfRound(300, { unlimitedRounds: true }).round, 301);
  });

  it('Không giới hạn: lưu rồi mở lại phòng vẫn giữ lựa chọn; phòng cũ chưa có trường này thì 24 vòng', () => {
    const snap = JSON.parse(JSON.stringify(endOfRound(24, { unlimitedRounds: true }).exportSnapshot()));
    const restored = new GraphGameEngineCore(board, cards);
    restored.importSnapshot(snap);
    assert.equal(restored.eco.maxRounds, 0);
    delete snap.maxRounds;
    assert.equal(new GraphGameEngineCore(board, cards).importSnapshot(snap).eco.maxRounds, 24);
  });

  it('Phòng online: nhận lựa chọn của chủ phòng, người vào sau cũng thấy', async () => {
    const roundsOf = (res) => res.fullSync.boardGraph.meta.economy.maxRounds;
    const create = (options) => handleAction({ event: 'room:create', payload: { name: 'An', options } });
    const room = await create({ unlimitedRounds: true });
    assert.equal(roundsOf(room), 0);
    const joined = await handleAction({ event: 'room:join', roomCode: room.roomCode, payload: { name: 'Bình' } });
    assert.equal(joined.ok, true);
    assert.equal(roundsOf(joined), 0);
    assert.equal(roundsOf(await create({})), 24);
    assert.equal(roundsOf(await create({ unlimitedRounds: 'có' })), 24);
    assert.equal(roundsOf(await create({ quizMode: true, quizRounds: 8, unlimitedRounds: true })), 8);
  });

  it('Không giới hạn: bot tự đánh tới khi có người thắng thật, không tính điểm', async () => {
    const c = new LocalMonopolyClient({ botStepDelayMs: 1e9 });
    Object.assign(c, { boardGraphData: board, cardsData: cards, landmarksLore: read('data/landmarks_lore.json'), connected: true });
    await c.emit('room:create', { name: 'An', options: { unlimitedRounds: true } });
    for (let i = 0; i < 3; i++) await c.emit('room:add_bot');
    c.engine.players[0].isBot = true;
    await c.emit('game:start');
    for (let i = 0; c.engine.phase !== 'GAME_OVER' && i < 200000; i++) c._executeOneBotStep();
    c._clearBotTimer();
    assert.equal(c.engine.phase, 'GAME_OVER');
    assert.notEqual(c.engine.winner.reason, 'max_rounds_score');
  });
});
