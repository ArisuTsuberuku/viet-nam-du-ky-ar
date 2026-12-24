/** Lịch năm: tiền tham quan, tiền thưởng theo lễ hội và thời tiết từng vùng. */
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GraphGameEngine } from '../src/engine/GraphGameEngine.mjs';
import { GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';
import { createGameEngine } from '../src/engine/QuizMode.mjs';
import { festivalsAt, landfallNode, tollChange, zoneIdOf } from '../src/engine/YearCalendar.mjs';
import { buildYearCalendar } from '../scripts/build_year_calendar.mjs';

const json = (rel) => JSON.parse(fs.readFileSync(new URL(rel, import.meta.url), 'utf8'));
const board = json('../data/board_graph.json');
const cards = json('../data/journey_cards.json');
const cal = board.meta.yearCalendar;
const provinces = board.nodes.filter((n) => n.type === 'province');
const node = (id) => board.nodes.find((n) => n.id === id);
const MONTHS = Array.from({ length: 12 }, (_, i) => i + 1);

function newGame(options = {}) {
  const engine = new GraphGameEngine(null, null, { shuffleTurnOrder: false, rng: () => 0.4, ...options });
  engine.addPlayer('p1', 'An');
  engine.addPlayer('p2', 'Bình');
  engine.startGame();
  engine.currentPlayerIdx = engine.players.findIndex((p) => p.id === 'p1');
  engine.events.length = 0;
  return engine;
}

describe('Lịch năm: dữ liệu', () => {
  it('bản trong board_graph.json khớp bản gốc (quên chạy npm run build:calendar thì báo ở đây)', () => {
    assert.deepEqual(cal, buildYearCalendar());
  });

  it('tỉnh nào cũng thuộc đúng một vùng khí hậu và có ít nhất một lễ hội', () => {
    for (const p of provinces) {
      assert.equal(Object.values(cal.zones).filter((z) => z.provinces.includes(p.id)).length, 1, p.name);
      assert.ok(MONTHS.some((m) => festivalsAt(cal, p.id, m).length), `${p.name} chưa có lễ hội`);
    }
  });

  it('lễ hội trỏ đúng tỉnh, tháng nào cũng có mức thời tiết, tháng nào cũng có nơi bão đổ bộ', () => {
    for (const f of cal.festivals) {
      assert.ok(!f.nodeId || node(f.nodeId)?.type === 'province', f.id);
      assert.ok(f.months.length && f.months.every((m) => MONTHS.includes(m)), f.id);
    }
    for (const z of Object.values(cal.zones)) {
      assert.equal(z.months.length, 12);
      for (const key of z.months) assert.ok(cal.rules.weather[key] && cal.conditions[key], key);
    }
    for (const m of MONTHS) assert.ok(zoneIdOf(cal, landfallNode(cal, m)), `tháng ${m}`);
  });

  it('cả năm không tỉnh nào lệch quá 25% so với giá gốc, từng tháng nằm trong khoảng −40% đến +80%', () => {
    for (const p of provinces) {
      const pcts = MONTHS.map((m) => tollChange(cal, p, m, [8, 9, 10].includes(m) ? 'storm' : 'sunny').pct);
      assert.ok(Math.abs(pcts.reduce((a, b) => a + b, 0) / 12) <= 25, `${p.name}: ${pcts}`);
      assert.ok(pcts.every((x) => x >= -40 && x <= 80), `${p.name}: ${pcts}`);
    }
  });
});

describe('Lịch năm: luật', () => {
  it('dừng đúng nơi mở hội thì được tặng 30 Xu, tháng khác thì không', () => {
    for (const [month, gift] of [[2, 30], [7, 0]]) {
      const engine = newGame();
      engine.month = month;
      const p1 = engine.getPlayer('p1');
      p1.nodeId = 'bac_ninh';
      const before = p1.money;
      engine._resolveLanding(p1);
      assert.equal(p1.money - before, gift);
      assert.equal(engine.events.some((e) => e.type === 'festival_gift'), gift > 0);
    }
  });

  it('phiếu trả tiền ghi rõ lí do tăng giảm', () => {
    const engine = newGame({ confirmPaymentBeforeDeduct: true });
    engine.month = 5;
    engine.ownership.an_giang = { ownerId: 'p2', stage: 1, mortgaged: false };
    const p1 = engine.getPlayer('p1');
    p1.nodeId = 'an_giang';
    engine._resolveLanding(p1);
    assert.equal(engine.pendingPayment.amount, Math.round(node('an_giang').stages[0].toll * 1.4));
    assert.match(engine.pendingPayment.formulaText, /Vía Bà Chúa Xứ Núi Sam \+50%.*mưa dông.*−10%/);
  });

  it('thẻ thời tiết đổi thật tiền tham quan trong tháng', () => {
    const engine = newGame();
    engine.month = 10;
    engine.weather = 'storm';
    engine.ownership.quang_ngai = { ownerId: 'p2', stage: 1, mortgaged: false };
    const toll = node('quang_ngai').stages[0].toll;
    assert.equal(engine.calculateToll(node('quang_ngai')), Math.round(toll * 0.6));
    engine._applyCardAction(engine.getPlayer('p1'), cards.chance.find((c) => c.id === 'ch_18'), 'chance');
    assert.equal(engine.calculateToll(node('quang_ngai')), Math.round(toll * 0.8));
  });

  it('thẻ đúng mùa được thêm tiền, trái mùa thì như cũ', () => {
    for (const card of [...cards.chance, ...cards.chest].filter((c) => c.season && c.action === 'money')) {
      for (const month of MONTHS) {
        const engine = newGame();
        engine.month = month;
        const p1 = engine.getPlayer('p1');
        const before = p1.money;
        engine._applyCardAction(p1, card, 'chance');
        assert.equal(p1.money - before, card.amount + (card.season.months.includes(month) ? card.season.bonus : 0), `${card.id} tháng ${month}`);
      }
    }
  });

  it('đầu mỗi tháng có một tin báo, tháng 9 nói rõ nơi bão vào', () => {
    const engine = newGame();
    const news = {};
    for (let turn = 0; turn < 22; turn++) {
      engine.events.length = 0;
      engine.phase = 'TURN_END';
      engine.endTurn(engine.getCurrentPlayer().id);
      const ev = engine.events.find((e) => e.type === 'weather');
      if (ev) news[ev.data.month] = ev.text;
    }
    assert.deepEqual(Object.keys(news).map(Number), MONTHS.slice(1));
    assert.match(news[9], /Bão vào Bắc Trung Bộ, tiền tham quan −40%/);
    assert.match(news[9], /Tết Trung thu: qua Khởi Hành thêm 30/);
  });

  it('chế độ Học mà chơi dùng quà nhỏ hơn cho hợp vốn 400 Xu và không đụng bản gốc', () => {
    const engine = createGameEngine(GraphGameEngineCore, board, cards, { quizMode: true, quizBank: json('../data/quiz_bank.json') });
    assert.equal(engine.meta.yearCalendar.rules.festivalVisitGift, 10);
    assert.equal(engine.meta.yearCalendar.rules.passGoGifts.tet, 15);
    assert.equal(cal.rules.festivalVisitGift, 30);
  });
});
