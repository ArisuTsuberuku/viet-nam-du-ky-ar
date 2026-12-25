import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GraphGameEngine } from '../src/engine/GraphGameEngine.mjs';
import { GAME_PHASES, GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';
import { HELD_CARD_WHEN, heldCardBlockReason } from '../src/engine/HeldCards.mjs';
import { withQuizMode } from '../src/engine/QuizMode.mjs';

const text = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
const board = JSON.parse(text('data/board_graph.json'));
const cards = JSON.parse(text('data/journey_cards.json'));
const bank = JSON.parse(text('data/quiz_bank.json'));

function makeGame({ hand = [], node = 'co_hoi_nam', phase = GAME_PHASES.TURN_END, Engine = GraphGameEngine, options = {} } = {}) {
  const e = new Engine(board, cards, { confirmPaymentBeforeDeduct: true, shuffleTurnOrder: false, ...options });
  e.addPlayer('p1', 'An');
  e.addPlayer('p2', 'Bình');
  e.startGame();
  e.weather = 'sunny';
  const me = e.getPlayer('p1');
  e.currentPlayerIdx = e.players.indexOf(me);
  me.cards.push(...hand);
  me.nodeId = node;
  e.phase = phase;
  return { e, me };
}
const own = (e, id, ownerId, stage = 0) => { e.ownership[id] = { ownerId, stage, mortgaged: false, invested: 100 }; };

/** Đưa p1 tới một ô đất của p2 hoặc ô thuế để hiện phiếu thanh toán. */
function landOn(e, me, nodeId) {
  me.nodeId = nodeId;
  e._resolveLanding(me);
  assert.equal(e.phase, GAME_PHASES.PAYMENT_DUE);
}

describe('Thẻ giữ tay', () => {
  it('Vừa rút Vé Máy Bay xong là bay được ngay trong lượt, bay xong mua được sân bay', () => {
    const { e, me } = makeGame({ phase: GAME_PHASES.CARD_PICK });
    e.pendingCardPick = { playerId: 'p1', deck: 'chance', optionsCount: 1, _options: [cards.chance.find((c) => c.id === 'ch_05')] };
    assert.equal(e.pickPendingCard('p1', 0).ok, true);
    assert.deepEqual(me.cards, ['free_flight_voucher']);
    assert.equal(e.phase, GAME_PHASES.TURN_END);
    const money = me.money;
    assert.equal(e.useJourneyCard('p1', 'free_flight_voucher', { targetAirportId: 'sb_noi_bai' }).ok, true);
    assert.equal(me.nodeId, 'sb_noi_bai');
    assert.equal(me.money, money);
    assert.equal(e.lastMove.mode, 'fly');
    assert.equal(e.buyCurrentNode('p1').ok, true);
  });

  it('Bay tới chính sân bay đang đứng thì báo lỗi và không mất thẻ', () => {
    const { e, me } = makeGame({ hand: ['free_flight_voucher'], node: 'sb_noi_bai' });
    assert.equal(e.useJourneyCard('p1', 'free_flight_voucher', { targetAirportId: 'sb_noi_bai' }).ok, false);
    assert.deepEqual(me.cards, ['free_flight_voucher']);
  });

  it('Hộ Chiếu Di Sản và Giấy Phép Bậc 2 dùng được ở mọi bước rảnh trong lượt, tối đa một thẻ mạnh mỗi lượt', () => {
    for (const phase of ['PRE_ROLL', 'LAND_RESOLVE', 'AIRPORT_CHOICE', 'REMOTE_UPGRADE', 'TURN_END']) {
      const { e, me } = makeGame({ hand: ['choose_destination', 'remote_upgrade_stage2'], phase });
      own(e, 'hue', 'p1', 1);
      assert.equal(e.useJourneyCard('p1', 'remote_upgrade_stage2', { nodeId: 'hue' }).ok, true, phase);
      assert.equal(e.phase, phase);
      assert.equal(e.useJourneyCard('p1', 'choose_destination', { targetNodeId: 'ha_noi' }).ok, false);
      e.cardUsedThisTurn = false;
      assert.equal(e.useJourneyCard('p1', 'choose_destination', { targetNodeId: 'ha_noi' }).ok, true, phase);
      assert.equal(me.nodeId, 'ha_noi');
      assert.equal(e.phase, GAME_PHASES.LAND_RESOLVE);
    }
  });

  it('Quà Biếu giảm nửa phiếu tiền tham quan đang hiện, kể cả sau khi đã dùng thẻ mạnh; không giảm hai lần', () => {
    const { e, me } = makeGame({ hand: ['toll_shield_half', 'toll_shield_half', 'tax_amnesty_shield'] });
    own(e, 'ha_noi', 'p2', 2);
    e.cardUsedThisTurn = true;
    landOn(e, me, 'ha_noi');
    const full = e.pendingPayment.amount;
    assert.equal(e.useJourneyCard('p1', 'tax_amnesty_shield').ok, false);
    assert.equal(e.useJourneyCard('p1', 'toll_shield_half').ok, true);
    assert.equal(e.pendingPayment.amount, Math.round(full / 2));
    assert.equal(e.useJourneyCard('p1', 'toll_shield_half').ok, false);
    const before = [me.money, e.getPlayer('p2').money];
    e.confirmPendingPayment('p1');
    assert.equal(me.money, before[0] - Math.round(full / 2));
    assert.equal(e.getPlayer('p2').money, before[1] + Math.round(full / 2));
    assert.equal(me.hasHalfToll, false);
    assert.equal(me.cards.length, 2);
  });

  it('Chứng Nhận Bảo Tồn xoá phiếu thuế đang hiện', () => {
    const { e, me } = makeGame({ hand: ['tax_amnesty_shield', 'toll_shield_half'] });
    landOn(e, me, 'thue_thu_nhap');
    const money = me.money;
    assert.equal(e.useJourneyCard('p1', 'toll_shield_half').ok, false);
    assert.equal(e.useJourneyCard('p1', 'tax_amnesty_shield').ok, true);
    assert.equal(e.pendingPayment, null);
    assert.equal(me.money, money);
    assert.equal(me.hasTaxShield, false);
    assert.equal(e.phase, GAME_PHASES.TURN_END);
  });

  it('Phiếu Trợ Giá bật ngay lúc sắp xây, bật rồi thì không cho phí thêm lá nữa', () => {
    const { e, me } = makeGame({ hand: ['build_discount_50', 'build_discount_50'], node: 'hue', phase: GAME_PHASES.LAND_RESOLVE });
    own(e, 'hue', 'p1');
    assert.equal(e.useJourneyCard('p1', 'build_discount_50').ok, true);
    assert.deepEqual(e.getStatePatch().players.find((p) => p.id === 'p1').fx, ['build_discount_50']);
    assert.equal(e.useJourneyCard('p1', 'build_discount_50').ok, false);
    const cost = e.board.getNode('hue').stages[0].upgradeCost;
    assert.equal(e.upgradeCurrentNode('p1').cost, Math.round((cost * 0.5) / 5) * 5);
    assert.equal(me.cards.length, 1);
  });

  it('Vé Qua Phà dùng được ngay khi vừa bị đưa ra bến; thẻ khác thì chờ rời bến', () => {
    const { e, me } = makeGame({ hand: ['get_out_of_jail_free', 'free_flight_voucher'] });
    e._sendToJail(me, 'card');
    assert.equal(e.useJourneyCard('p1', 'free_flight_voucher', { targetAirportId: 'sb_noi_bai' }).ok, false);
    assert.equal(e.useJourneyCard('p1', 'get_out_of_jail_free').ok, true);
    assert.equal(me.inJail, false);
  });

  it('Không dùng được thẻ khi chưa tới lượt; túi đầy thì nói rõ đã đổi thành Xu', () => {
    const { e, me } = makeGame({ hand: Array(4).fill('toll_shield_half') });
    e.getPlayer('p2').cards.push('free_flight_voucher');
    assert.equal(e.useJourneyCard('p2', 'free_flight_voucher', { targetAirportId: 'sb_noi_bai' }).ok, false);
    const money = me.money;
    e._applyCardAction(me, cards.chance.find((c) => c.id === 'ch_05'));
    const ev = e.events.findLast((x) => x.type === 'draw_card');
    assert.equal(me.cards.length, 4);
    assert.equal(ev.data.handFull, true);
    assert.equal(ev.data.delta, me.money - money);
    assert.match(ev.text, /Túi thẻ đã đầy/);
  });

  it('Học mà chơi: trả lời câu hỏi trước, sau đó thẻ giảm hoặc miễn phần còn lại', () => {
    const Quiz = withQuizMode(GraphGameEngineCore);
    for (const [cardId, nodeId] of [['toll_shield_half', 'ha_noi'], ['tax_amnesty_shield', 'thue_thu_nhap']]) {
      const { e, me } = makeGame({ hand: [cardId], Engine: Quiz, options: { quizBank: bank } });
      own(e, 'ha_noi', 'p2', 3);
      landOn(e, me, nodeId);
      assert.equal(e.useJourneyCard('p1', cardId).ok, false);
      e.submitQuizAnswer('p1', 1, 0);
      const due = e.pendingPayment.amount;
      assert.equal(e.useJourneyCard('p1', cardId).ok, true, cardId);
      if (cardId === 'toll_shield_half') assert.equal(e.pendingPayment.amount, Math.round(due / 2));
      else assert.equal(e.phase, GAME_PHASES.TURN_END);
    }
  });

  it('Bot biết dùng thẻ thay vì giữ mãi', () => {
    const { e, me } = makeGame({ hand: ['toll_shield_half', 'free_flight_voucher'], phase: GAME_PHASES.PRE_ROLL });
    me.isBot = true;
    assert.equal(e.useBotHeldCard('p1'), true);
    assert.equal(e.board.getNode(me.nodeId).type, 'airport');
    own(e, 'ha_noi', 'p2', 2);
    landOn(e, me, 'ha_noi');
    assert.equal(e.useBotHeldCard('p1'), true);
    assert.equal(e.useBotHeldCard('p1'), false);
    assert.equal(me.cards.length, 0);
  });

  it('Giao diện: thẻ nào cũng có lời nhắc, và mọi tệp luật trình duyệt cần đều được đóng gói lên web', () => {
    for (const { id } of cards.journeyItems) {
      assert.ok(HELD_CARD_WHEN[id], id);
      assert.notEqual(heldCardBlockReason(id, { phase: 'QUIZ', inJail: id === 'get_out_of_jail_free' }), '');
      assert.ok(text('public/app/handBag.js').includes(`${id}: { icon`), id);
    }
    const lists = ['tools/build_gh_pages.mjs', 'src/server/index.mjs'];
    for (const file of ['GraphGameEngineCore', 'QuizMode', 'LocalClientCore']) {
      for (const [, dep] of text(`src/engine/${file}.mjs`).matchAll(/from '\.\/([\w.]+)'/g)) {
        for (const list of lists) assert.ok(text(list).includes(`'${dep}'`), `${dep} chưa có trong danh sách tệp luật của ${list}`);
      }
    }
  });
});
