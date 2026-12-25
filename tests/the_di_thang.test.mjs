// Thẻ đưa đi thẳng tới một ô: nhân vật phải đi trên bàn (bộ, tàu, thuyền, ô tô), quá xa mới bay.
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { GraphGameEngine } from '../src/engine/GraphGameEngine.mjs';
import { FAR_STEPS, isFarWalk, planCardTrip } from '../public/app/cardTravel.js';

const load = (f) => JSON.parse(readFileSync(new URL(`../data/${f}`, import.meta.url), 'utf8'));
const board = load('board_graph.json');
const cards = load('journey_cards.json');
const nodes = board.nodes;
const JAIL = nodes.find((n) => n.type === 'jail').id;
const GO = nodes.find((n) => n.type === 'go').id;
const MOVES = ['jump_to_node', 'jump_to_go_with_card', 'move_relative', 'go_to_jail'];
const at = (id) => nodes.findIndex((n) => n.id === id);

/** Mọi cặp (ô rút thẻ, thẻ có di chuyển) có thể gặp trong ván. */
const cases = ['chance', 'chest'].flatMap((deck) =>
  nodes.filter((n) => n.type === deck).flatMap((n) => cards[deck].filter((c) => MOVES.includes(c.action)).map((card) => ({ from: n.id, deck, card }))));

describe('Thẻ đi thẳng có cảnh di chuyển', () => {
  it('đường đi trên hình tới đúng ô máy chủ đưa tới, tiền qua Khởi Hành khớp', () => {
    assert.ok(cases.length >= 20);
    for (const { from, deck, card } of cases) {
      const g = new GraphGameEngine();
      g.addPlayer('p1', 'A');
      g.addPlayer('p2', 'B');
      g.startGame();
      const p = g.getPlayer('p1');
      p.nodeId = from;
      const seq = Math.max(0, ...g.events.map((e) => e.id));
      g._applyCardAction(p, card, deck, 1);
      const trip = planCardTrip(card, from, nodes, JAIL);
      const tag = `${card.id} từ ${from}`;
      assert.equal(trip?.toId, p.nodeId, tag);
      assert.equal(trip.path.at(-1), p.nodeId, tag);
      const paid = g.events.some((e) => e.id > seq && e.type === 'pass_go');
      // Đi dưới đất mà không được lương thì trên hình không được đi ngang Khởi Hành, và ngược lại
      if (!trip.fly) assert.equal(trip.path.includes(GO), paid, tag);
      if (card.action === 'go_to_jail') assert.ok(!trip.path.includes(GO), tag);
    }
  });

  it('các ô trên đường luôn liền nhau, dưới đất không quá một lượt quay', () => {
    for (const { from, card } of cases) {
      const { path, fly } = planCardTrip(card, from, nodes, JAIL);
      let prev = at(from);
      for (const id of path) {
        const d = Math.abs(at(id) - prev);
        assert.ok(d === 1 || d === nodes.length - 1, `${card.id}: ${id}`);
        prev = at(id);
      }
      if (!fly) assert.ok(path.length <= FAR_STEPS);
    }
  });

  it('gần đi dưới đất, xa thì bay, thẻ Chuyến Bay Gấp luôn bay', () => {
    const c = (id) => [...cards.chance, ...cards.chest].find((x) => x.id === id);
    assert.equal(planCardTrip(c('ch_10'), 'co_hoi_bac', nodes, JAIL).fly, false); // Hà Nội cách 5 ô
    assert.equal(planCardTrip(c('ch_10'), 'co_hoi_nam', nodes, JAIL).fly, true); // cách 27 ô
    assert.equal(planCardTrip(c('ch_11'), 'co_hoi_dong', nodes, JAIL).fly, true); // cách 10 ô nhưng là vé máy bay
    assert.deepEqual(planCardTrip(c('ch_15'), 'co_hoi_nam', nodes, JAIL).path, ['vinh_long', 'cuc_nam', 'can_tho']); // lùi 3
    assert.deepEqual(planCardTrip(c('kv_06'), 'khi_van_nam', nodes, JAIL).path, ['ca_mau', GO]); // về Khởi Hành phía gần
    assert.equal(planCardTrip(cards.chance.find((x) => x.action === 'money'), 'co_hoi_nam', nodes, JAIL), null);
    assert.equal(isFarWalk(new Array(12).fill('x')), false);
    assert.equal(isFarWalk(new Array(13).fill('x')), true);
  });
});
