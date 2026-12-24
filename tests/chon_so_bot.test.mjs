import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LocalMonopolyClient } from '../src/engine/LocalClientCore.mjs';

const read = (f) => JSON.parse(fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'));
const html = fs.readFileSync(new URL('../public/index.html', import.meta.url), 'utf8');

/** Ván trên máy với n bot; ghế người chơi cũng để bot đánh hộ cho tới khi hết ván. */
async function playWithBots(n, options = {}) {
  const c = new LocalMonopolyClient({ botStepDelayMs: 1e9 });
  Object.assign(c, {
    boardGraphData: read('data/board_graph.json'), cardsData: read('data/journey_cards.json'),
    landmarksLore: read('data/landmarks_lore.json'), quizBank: read('data/quiz_bank.json'), connected: true
  });
  assert.equal((await c.emit('room:create', { name: 'An', options })).ok, true);
  for (let i = 0; i < n; i++) assert.equal((await c.emit('room:add_bot')).ok, true);
  assert.equal(c.engine.players.length, n + 1);
  c.engine.players[0].isBot = true;
  assert.equal((await c.emit('game:start')).ok, true);
  let steps = 0;
  while (c.engine.phase !== 'GAME_OVER' && steps < 20000) { c._executeOneBotStep(); steps++; }
  c._clearBotTimer();
  return c.engine;
}

describe('Chọn 1 đến 3 bot', () => {
  it('Sảnh có đủ ba lựa chọn, mặc định 3', () => {
    assert.deepEqual([...html.matchAll(/data-bot-count="(\d)" aria-pressed="(\w+)"/g)].map((m) => m[1] + m[2]), ['1false', '2false', '3true']);
  });

  for (const n of [1, 2, 3]) {
    it(`${n} bot: ván thường và Học mà chơi đều đi tới hết ván`, async () => {
      assert.equal((await playWithBots(n)).phase, 'GAME_OVER');
      assert.equal((await playWithBots(n, { quizMode: true, quizRounds: 8 })).phase, 'GAME_OVER');
    });
  }
});
