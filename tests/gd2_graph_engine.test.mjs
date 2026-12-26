import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GraphBoard } from '../src/engine/GraphBoard.mjs';
import { GraphGameEngine, GAME_PHASES } from '../src/engine/GraphGameEngine.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

const boardData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/board_graph.json'), 'utf8'));
const cardsData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/journey_cards.json'), 'utf8'));
const loreData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/landmarks_lore.json'), 'utf8'));
const presetData = JSON.parse(fs.readFileSync(path.join(ROOT, 'art/preset.json'), 'utf8'));

function makeSeqRng(seq = [], fallback = 13.5 / 14) {
  let i = 0;
  return () => {
    if (i < seq.length) return seq[i++];
    return fallback;
  };
}

// Slot map trong bronze_drum_v4: [12, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, 5, 3]
// doubleSlots = [0 (12⭐ / jailBreak), 3 (6⭐)]
const SLOT = {
  D12: 0.5 / 14,
  S5: 1.5 / 14,
  S9: 2.5 / 14,
  D6: 3.5 / 14,
  S11: 4.5 / 14,
  S7: 5.5 / 14,
  S4: 6.5 / 14,
  S8: 7.5 / 14,
  S10: 9.5 / 14,
  S3: 13.5 / 14
};

function createTestEngine({ rng, playerCount = 2, maxPlayers = 4, shuffleTurnOrder = false } = {}) {
  const engine = new GraphGameEngine(boardData, cardsData, {
    rng: rng || makeSeqRng([], SLOT.S3),
    landmarksLore: loreData,
    maxPlayers,
    shuffleTurnOrder
  });
  for (let i = 1; i <= playerCount; i++) {
    engine.addPlayer(`p${i}`, `Người chơi ${i}`);
  }
  const start = engine.startGame();
  assert.equal(start.ok, true);
  return engine;
}

describe('VN34 AR Board — Bộ kiểm thử GĐ-1 / M1 (56 ô · Tỉ lệ 1:1)', () => {
  it('1. [G1-Data] board_graph v4.0 có đủ 56 ô, 11 cụm màu, 34 tỉnh, 4 điểm cực giữa cạnh, 4 sân bay, 4 góc chuẩn', () => {
    assert.equal(boardData.meta.totalNodes, 56);
    assert.equal(boardData.nodes.length, 56);

    const counts = {};
    const clusters = new Set();
    for (const n of boardData.nodes) {
      counts[n.type] = (counts[n.type] || 0) + 1;
      if (n.cluster) clusters.add(n.cluster);
    }

    assert.equal(counts.province, 34);
    assert.equal(counts.extreme_point, 4);
    assert.equal(counts.airport, 4);
    assert.equal(counts.chance, 4);
    assert.equal(counts.chest, 4);
    assert.equal(counts.tax, 2);
    assert.equal(counts.go, 1);
    assert.equal(counts.jail, 1);
    assert.equal(counts.parking, 1);
    assert.equal(counts.go_to_jail, 1);
    assert.equal(clusters.size, 11);

    assert.equal(boardData.nodes[0].id, 'go_khoi_hanh');
    assert.equal(boardData.nodes[14].id, 'ben_pha_cho_gio');
    assert.equal(boardData.nodes[28].id, 'tram_dung_nghi_cao_toc');
    assert.equal(boardData.nodes[42].id, 'lo_chuyen_pha');

    assert.equal(boardData.nodes[7].id, 'cuc_nam');
    assert.equal(boardData.nodes[21].id, 'cuc_tay');
    assert.equal(boardData.nodes[35].id, 'cuc_bac');
    assert.equal(boardData.nodes[49].id, 'cuc_dong');
  });

  it('2. [G1-Data] GraphBoard.validateIntegrity() xác thực liên thông mạnh 56 ô khép kín', () => {
    const board = new GraphBoard(boardData);
    const check = board.validateIntegrity();
    assert.equal(check.totalNodes, 56);
    assert.equal(check.provinces, 34);
    assert.equal(check.extremePoints, 4);
    assert.equal(check.airports, 4);
    assert.equal(check.stronglyConnected, true);
    assert.equal(board.getNextNodes('khanh_hoa')[0].id, 'go_khoi_hanh');
  });

  it('3. [G1-Data] landmarks_lore.json đủ 34 tỉnh x 3 địa danh = 102 mốc, đúng thứ tự Quảng Trị & Đà Nẵng', () => {
    const provinces = Object.keys(loreData.provinces || {});
    assert.equal(provinces.length, 34);

    let totalLandmarks = 0;
    for (const pid of provinces) {
      const list = loreData.provinces[pid];
      assert.equal(Array.isArray(list), true, `${pid} phải là mảng 3 mốc`);
      assert.equal(list.length, 3, `${pid} phải có đúng 3 địa danh`);
      totalLandmarks += list.length;
      for (const lm of list) {
        assert.ok(lm.name && lm.summary && lm.referenceQuery);
      }
    }
    assert.equal(totalLandmarks, 102);

    const qt = loreData.provinces.quang_tri.map((x) => x.name);
    assert.deepEqual(qt, ['Thành cổ Quảng Trị', 'Nghĩa trang Liệt sĩ Trường Sơn', 'Hang Sơn Đoòng']);

    const dn = loreData.provinces.da_nang.map((x) => x.name);
    assert.equal(dn[0].startsWith('Cù Lao Chàm'), true);
    assert.equal(dn[1].startsWith('Bán đảo Sơn Trà'), true);
    assert.equal(dn[2].startsWith('Phố cổ Hội An'), true);

    assert.equal(Object.keys(loreData.specials || {}).length >= 12, true);
    assert.ok(loreData.specials?.con_dao_di_tich);
  });

  it('4. [G1-Data] Cấu hình tiền tệ v4.0 dùng tỉ lệ 1:1 (Xu Đông Sơn), mệnh giá [10,20,50,100,500], vốn 1500 Xu', () => {
    assert.equal(boardData.meta.boardMode, 'VN34_56_TABLETOP_DIORAMA');
    assert.equal(boardData.meta.currency.unit, 'Xu Đông Sơn');
    assert.equal(boardData.meta.currency.multiplier, 1);
    assert.deepEqual(boardData.meta.currency.banknotes, [10, 20, 50, 100, 500]);
    assert.equal(boardData.meta.economy.initialMoney, 1500);
    assert.equal(boardData.meta.economy.passGoSalary, 200);
    assert.equal(boardData.meta.economy.jailBailFee, 50);
    assert.equal(presetData.currency.multiplier, 1);
  });

  it('5. [G1-Data] Tất cả 56 ô có tọa độ tabletop 3D đầy đủ và Bến Phà Chờ Gió tách 2 vùng', () => {
    for (const n of boardData.nodes) {
      assert.ok(n.coords && typeof n.coords.x === 'number' && typeof n.coords.z === 'number');
      assert.ok(n.socketPos && n.trackPos && n.textPos && n.chipPos);
    }
    const jail = boardData.nodes[14];
    assert.ok(jail.jailCellPos && jail.jailVisitPos);
    assert.notDeepEqual(jail.jailCellPos, jail.jailVisitPos);
    assert.equal(boardData.nodes.some((n) => n.seaCrossing === true), true);
  });

  it('6. [G1-Data] Bộ thẻ journey_cards.json v4.1 có đủ 7 thẻ đặc biệt, 20 Thẻ Hành Trình, 20 Thẻ Lễ Hội chuẩn bội 10 Xu', () => {
    assert.equal(cardsData.journeyItems.length, 7);
    assert.deepEqual(
      cardsData.journeyItems.map((x) => x.id),
      [
        'get_out_of_jail_free',
        'choose_destination',
        'remote_upgrade_stage2',
        'toll_shield_half',
        'free_flight_voucher',
        'build_discount_50',
        'tax_amnesty_shield'
      ]
    );
    assert.equal(cardsData.chance.length, 20);
    assert.equal(cardsData.chest.length, 20);
    const s2Cards = cardsData.chance.filter((c) => c.heldCardId === 'remote_upgrade_stage2');
    assert.equal(s2Cards.length, 2);
    for (const deck of [cardsData.chance, cardsData.chest]) {
      for (const c of deck) {
        if (typeof c.amount === 'number') assert.equal(c.amount % 10, 0, `${c.id} tiền phải là bội 10k`);
        if (typeof c.landmarkCost === 'number') assert.equal(c.landmarkCost % 10, 0);
        if (typeof c.wonderCost === 'number') assert.equal(c.wonderCost % 10, 0);
      }
    }
  });

  it('7. [G2-Engine] Khởi tạo ván 4 người: vốn 1.500k đồng đều, không cấp thẻ bù đi sau, Tháng 1 Mùa Xuân', () => {
    const engine = createTestEngine({ playerCount: 4, shuffleTurnOrder: false });
    assert.equal(engine.phase, GAME_PHASES.PRE_ROLL);
    assert.equal(engine.round, 1);
    assert.equal(engine.month, 1);
    assert.equal(engine.season, 'spring');
    assert.equal(engine.festivalPot, 100);
    assert.deepEqual(
      engine.players.map((p) => p.money),
      [1500, 1500, 1500, 1500]
    );
    for (const p of engine.players) {
      assert.deepEqual(p.cards, []);
      assert.equal(p.nodeId, 'go_khoi_hanh');
      assert.equal(p.inJail, false);
    }
  });

  it('8. [G2-Engine] Trống đồng slot 13 quay 3 bước tới An Giang và vào pha LAND_RESOLVE', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]) });
    const res = engine.rollAndMove('p1');
    assert.equal(res.ok, true);
    assert.equal(engine.lastDice.finalSteps, 3);
    assert.equal(engine.lastDice.isDouble, false);
    assert.equal(engine.players[0].nodeId, 'an_giang');
    assert.equal(engine.phase, GAME_PHASES.LAND_RESOLVE);
  });

  it('9. [G2-Engine] Trống đồng slot 0 (12⭐) và slot 3 (6⭐) thưởng lượt bonusTurnPending', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.D12, SLOT.D6]) });
    const r1 = engine.rollAndMove('p1');
    assert.equal(r1.ok, true);
    assert.equal(engine.lastDice.finalSteps, 12);
    assert.equal(engine.lastDice.isDouble, true);
    assert.equal(engine.players[0].consecutiveDoubles, 1);
    assert.equal(engine.players[0].bonusTurnPending, true);

    const end1 = engine.endTurn('p1');
    assert.equal(end1.ok, true);
    assert.equal(engine.getCurrentPlayer().id, 'p1');
    assert.equal(engine.phase, GAME_PHASES.PRE_ROLL);

    const r2 = engine.rollAndMove('p1');
    assert.equal(r2.ok, true);
    assert.equal(engine.lastDice.finalSteps, 6);
    assert.equal(engine.lastDice.isDouble, true);
    assert.equal(engine.players[0].consecutiveDoubles, 2);
  });

  it('10. [G2-Engine] Quay trúng Double 3 lần liên tiếp đưa thẳng tới Bến Phà Chờ Gió', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.D12, SLOT.D6, SLOT.D12]) });
    engine.rollAndMove('p1');
    engine.endTurn('p1');
    engine.rollAndMove('p1');
    engine.endTurn('p1');
    const r3 = engine.rollAndMove('p1');
    assert.equal(r3.ok, true);
    assert.equal(r3.sentToJail, true);
    assert.equal(r3.reason, '3_doubles');
    assert.equal(engine.players[0].nodeId, 'ben_pha_cho_gio');
    assert.equal(engine.players[0].inJail, true);
    assert.equal(engine.players[0].consecutiveDoubles, 0);
  });

  it('11. [G2-Engine] Mua tỉnh mới (An Giang 70k) mở Stage 0 Đất nền, không tự xây nhà, phí thuê 8k (tháng 1 nắng đẹp +10%)', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]) });
    engine.rollAndMove('p1');
    const buy = engine.buyCurrentNode('p1');
    assert.equal(buy.ok, true);
    assert.equal(buy.nodeId, 'an_giang');
    assert.equal(buy.stage, 0);
    assert.equal(engine.players[0].money, 1500 - 70);
    assert.equal(engine.ownership.an_giang.stage, 0);
    assert.equal(engine.calculateToll(engine.board.getNode('an_giang')), 9);
  });

  it('12. [G2-Engine] Nâng cấp tỉnh qua đủ Stage 0 -> 1 -> 2 -> 3 khóa Kỳ quan Lồng kính', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]) });
    engine.rollAndMove('p1');
    engine.buyCurrentNode('p1');

    engine.phase = GAME_PHASES.LAND_RESOLVE;
    const up1 = engine.upgradeCurrentNode('p1');
    assert.equal(up1.ok, true);
    assert.equal(up1.stage, 1);

    engine.phase = GAME_PHASES.LAND_RESOLVE;
    const up2 = engine.upgradeCurrentNode('p1');
    assert.equal(up2.ok, true);
    assert.equal(up2.stage, 2);

    engine.phase = GAME_PHASES.LAND_RESOLVE;
    const up3 = engine.upgradeCurrentNode('p1');
    assert.equal(up3.ok, true);
    assert.equal(up3.stage, 3);
    assert.equal(engine.ownership.an_giang.stage, 3);

    engine.phase = GAME_PHASES.LAND_RESOLVE;
    const up4 = engine.upgradeCurrentNode('p1');
    assert.equal(up4.ok, false);
  });

  it('13. [G2-Engine] Mua Điểm Cực hoặc Sân Bay lên thẳng Stage 1 lồng kính', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S7, SLOT.S5]) });
    engine.rollAndMove('p1'); // 0 -> 7 (cuc_nam)
    assert.equal(engine.players[0].nodeId, 'cuc_nam');
    const b1 = engine.buyCurrentNode('p1');
    assert.equal(b1.ok, true);
    assert.equal(b1.stage, 1);
    assert.equal(engine.players[0].money, 1500 - 150);

    engine.endTurn('p1');
    engine.rollAndMove('p2'); // 0 -> 5 (sb_tan_son_nhat)
    assert.equal(engine.players[1].nodeId, 'sb_tan_son_nhat');
    const b2 = engine.buyCurrentNode('p2');
    assert.equal(b2.ok, true);
    assert.equal(b2.stage, 1);
    assert.equal(engine.players[1].money, 1500 - 200);
  });

  it('14. [G2-Engine / M2.5] Điểm Cực giữa cạnh tính tiền thuê theo 10k × số bước quay × số Cực sở hữu', () => {
    const engine = createTestEngine({});
    const cucNam = engine.board.getNode('cuc_nam');
    engine.ownership.cuc_nam = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 150 };
    assert.equal(engine.calculateToll(cucNam, 7), 70);

    engine.ownership.cuc_tay = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 150 };
    assert.equal(engine.calculateToll(cucNam, 7), 140);

    engine.ownership.cuc_bac = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 150 };
    assert.equal(engine.calculateToll(cucNam, 10), 300);

    engine.ownership.cuc_dong = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 150 };
    assert.equal(engine.calculateToll(cucNam, 12), 480);
  });

  it('15. [G2-Engine] Sân bay tính tiền thuê [25, 50, 100, 200] và mở pha chọn chuyến bay', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S5]) });
    const tsn = engine.board.getNode('sb_tan_son_nhat');
    engine.ownership.sb_tan_son_nhat = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 200 };
    assert.equal(engine.calculateToll(tsn), 25);
    engine.ownership.sb_noi_bai = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 200 };
    assert.equal(engine.calculateToll(tsn), 50);

    engine.rollAndMove('p1'); // 0 -> 5 (own airport)
    assert.equal(engine.players[0].nodeId, 'sb_tan_son_nhat');
    assert.equal(engine.phase, GAME_PHASES.AIRPORT_CHOICE);
  });

  it('16. [G2-Engine / M2.5] Bay Sân Bay theo khoảng cách ô, chủ nửa giá/0đ & không ăn +200k qua GO', () => {
    const engine = createTestEngine({});
    engine.ownership.sb_da_nang = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 200 };
    engine.players[0].nodeId = 'sb_da_nang';
    engine.phase = GAME_PHASES.AIRPORT_CHOICE;
    const moneyBefore = engine.players[0].money;

    // 48 -> 5 = 13 ô => baseFare 70k, chủ sân bay đi tới sân bay chưa có chủ -> nửa giá 40k, KHÔNG cộng +200k GO
    const fly = engine.flyFromAirport('p1', 'sb_tan_son_nhat');
    assert.equal(fly.ok, true);
    assert.equal(fly.crossesGo, true);
    assert.equal(fly.ticketFee, 40);
    assert.equal(engine.players[0].nodeId, 'sb_tan_son_nhat');
    assert.equal(engine.players[0].money, moneyBefore - 40);
  });

  it('17. [G2-Engine] Bán lại Địa danh (sellLandmark) giảm Stage và hoàn 50% upgradeCost', () => {
    const engine = createTestEngine({});
    const anGiang = engine.board.getNode('an_giang');
    engine.ownership.an_giang = { ownerId: 'p1', stage: 2, mortgaged: false, invested: 145 };
    const before = engine.players[0].money;
    const s2Cost = anGiang.stages[1].upgradeCost;

    const sell = engine.sellLandmark('p1', 'an_giang');
    assert.equal(sell.ok, true);
    assert.equal(engine.ownership.an_giang.stage, 1);
    assert.equal(engine.players[0].money, before + Math.round(s2Cost * 0.5));

    engine.ownership.an_giang.stage = 0;
    const sellFail = engine.sellLandmark('p1', 'an_giang');
    assert.equal(sellFail.ok, false);
  });

  it('18. [G2-Engine] Thế chấp đất Stage 0 nhận +50% giá đất và tiền thuê bằng 0', () => {
    const engine = createTestEngine({});
    const caMau = engine.board.getNode('ca_mau');
    engine.ownership.ca_mau = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 60 };
    const m = engine.mortgageProperty('p1', 'ca_mau');
    assert.equal(m.ok, true);
    assert.equal(engine.ownership.ca_mau.mortgaged, true);
    assert.equal(engine.players[0].money, 1530);
    assert.equal(engine.calculateToll(caMau), 0);
  });

  it('19. [G2-Engine] Cấm thế chấp khi đất đang có công trình Stage >= 1', () => {
    const engine = createTestEngine({});
    engine.ownership.ca_mau = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 85 };
    const m = engine.mortgageProperty('p1', 'ca_mau');
    assert.equal(m.ok, false);
  });

  it('20. [G2-Engine] Chuộc lại đất đã thế chấp trả 55% giá đất (gốc + 10% lãi) và khôi phục thu phí', () => {
    const engine = createTestEngine({});
    const canTho = engine.board.getNode('can_tho');
    engine.ownership.can_tho = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 100 };
    engine.mortgageProperty('p1', 'can_tho'); // +50 => 1550
    const u = engine.unmortgageProperty('p1', 'can_tho'); // -55 => 1495
    assert.equal(u.ok, true);
    assert.equal(engine.ownership.can_tho.mortgaged, false);
    assert.equal(engine.players[0].money, 1500 + 50 - 55);
    assert.ok(engine.calculateToll(canTho) > 0);
  });

  it('21. [G2-Engine] Sở hữu trọn bộ cụm màu nhân x2.0 ở Stage 0 và x1.5 ở Stage 1+', () => {
    const engine = createTestEngine({});
    const qn = engine.board.getNode('quang_ngai'); // nam_trung_bo (coastal_heritage, trung), tháng 1 mùa xuân không dính thưởng mùa
    engine.ownership.quang_ngai = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 340 };
    const singleS0 = engine.calculateToll(qn);
    assert.equal(singleS0, 34);

    engine.ownership.khanh_hoa = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 400 };
    assert.equal(engine.calculateToll(qn), singleS0 * 2);

    engine.ownership.quang_ngai.stage = 1;
    const s1Base = qn.stages[0].toll;
    assert.equal(engine.calculateToll(qn), Math.round(s1Base * 1.5));
  });

  it('22. [G2-Engine] Lịch Thời tiết 12 tháng tác động đúng nội tại vùng: Hè biển +30%, bão đổ bộ -40%, săn mây +25%, mở hội +50%', () => {
    const engine = createTestEngine({});
    const daNang = engine.board.getNode('da_nang');
    const lamDong = engine.board.getNode('lam_dong');
    const caMau = engine.board.getNode('ca_mau');
    engine.ownership.da_nang = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 380 };
    engine.ownership.lam_dong = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 180 };
    engine.ownership.ca_mau = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 60 };

    const setMonth = (m) => {
      engine.month = m;
      const sd = engine._getSeasonDefForMonth(m);
      engine.season = sd.id;
      engine.weather = sd.weather;
    };

    const base = (n) => n.stages[0].toll;
    setMonth(5); // nắng gắt: biển là cao điểm
    assert.equal(engine.calculateToll(daNang), Math.round(base(daNang) * 1.3));

    setMonth(6); // thêm Lễ hội Pháo hoa Đà Nẵng
    assert.equal(engine.calculateToll(daNang), Math.round(base(daNang) * 1.8));

    setMonth(10); // bão đổ bộ Nam Trung Bộ; miệt vườn không giảm
    assert.equal(engine.calculateToll(daNang), Math.round(base(daNang) * 0.6));
    assert.equal(engine.calculateToll(caMau), base(caMau));

    setMonth(1); // mùa săn mây Tây Nguyên
    assert.equal(engine.calculateToll(lamDong), Math.round(base(lamDong) * 1.25));

    setMonth(12); // săn mây và Festival Hoa Đà Lạt
    assert.equal(engine.calculateToll(lamDong), Math.round(base(lamDong) * 1.75));
  });

  it('23. [G2-Engine] Đi qua Khởi Hành nhận +200k và thưởng +25k mỗi Điểm Cực đang sở hữu', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]) });
    engine.ownership.cuc_bac = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 150 };
    engine.ownership.cuc_dong = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 150 };
    engine.players[0].nodeId = 'thue_di_san'; // 53 + 3 = 56 wraps to 0 (go_khoi_hanh)
    engine.month = 5; // tháng không có quà Tết, Trung thu
    const before = engine.players[0].money;

    engine.rollAndMove('p1');
    assert.equal(engine.players[0].nodeId, 'go_khoi_hanh');
    assert.equal(engine.players[0].money, before + 200 + 50);
  });

  it('24. [G2-Engine] Ô Thuế Thu Nhập (100k) cộng trực tiếp vào Quỹ Trạm Nghỉ Cao Tốc', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4]) });
    const pot0 = engine.festivalPot;
    engine.rollAndMove('p1'); // 0 -> 4 (thue_thu_nhap)
    assert.equal(engine.players[0].nodeId, 'thue_thu_nhap');
    assert.equal(engine.players[0].money, 1500 - 100);
    assert.equal(engine.festivalPot, pot0 + 100);
  });

  it('25. [G2-Engine] Đáp vào Trạm Dừng Nghỉ Cao Tốc (28) nhận trọn Quỹ Trạm Nghỉ và đưa quỹ về 0', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4]) });
    engine.festivalPot = 325;
    engine.players[0].nodeId = 'dien_bien'; // 24 + 4 = 28
    engine.rollAndMove('p1');
    assert.equal(engine.players[0].nodeId, 'tram_dung_nghi_cao_toc');
    assert.equal(engine.players[0].money, 1500 + 325);
    assert.equal(engine.festivalPot, 0);
  });

  it('26. [G2-Engine] Đáp vào Lỡ Chuyến Phà (42) chuyển thẳng tới Bến Phà Chờ Gió (14) không qua Khởi Hành', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4]) });
    engine.players[0].nodeId = 'hung_yen'; // 38 + 4 = 42 (lo_chuyen_pha)
    engine.rollAndMove('p1');
    assert.equal(engine.players[0].nodeId, 'ben_pha_cho_gio');
    assert.equal(engine.players[0].inJail, true);
    assert.equal(engine.players[0].money, 1500);
  });

  it('27. [G2-Engine] Đi bộ tới Bến Phà Chờ Gió (14) chỉ là dạo bến an toàn (inJail = false)', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4]) });
    engine.players[0].nodeId = 'dong_thap'; // 10 + 4 = 14 (ben_pha_cho_gio)
    engine.rollAndMove('p1');
    assert.equal(engine.players[0].nodeId, 'ben_pha_cho_gio');
    assert.equal(engine.players[0].inJail, false);
  });

  it('28. [G2-Engine] Chờ phà: đóng 50 Xu vé phà đêm được rời bến ngay và cộng 50 Xu vào Quỹ Trạm Nghỉ', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4]) });
    engine.players[0].nodeId = 'ben_pha_cho_gio';
    engine.players[0].inJail = true;
    const pot0 = engine.festivalPot;

    const bail = engine.payJailBail('p1');
    assert.equal(bail.ok, true);
    assert.equal(engine.players[0].inJail, false);
    assert.equal(engine.players[0].money, 1450);
    assert.equal(engine.festivalPot, pot0 + 50);

    const roll = engine.rollAndMove('p1');
    assert.equal(roll.ok, true);
    assert.equal(engine.players[0].nodeId, 'gia_lai'); // 14 + 4 = 18
  });

  it('29. [G2-Engine] Chờ phà: dùng thẻ Vé Ưu Tiên Qua Phà (get_out_of_jail_free) rời bến miễn phí', () => {
    const engine = createTestEngine({});
    engine.players[0].nodeId = 'ben_pha_cho_gio';
    engine.players[0].inJail = true;
    engine.players[0].cards.push('get_out_of_jail_free');

    const free = engine.useJailFreeCard('p1');
    assert.equal(free.ok, true);
    assert.equal(engine.players[0].inJail, false);
    assert.equal(engine.players[0].money, 1500);
    assert.equal(engine.players[0].cards.includes('get_out_of_jail_free'), false);
  });

  it('30. [G2-Engine] Chờ phà: quay trúng Trống đồng slot 0 (12⭐) rời bến miễn phí và tiến 12 bước', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.D12]) });
    engine.players[0].nodeId = 'ben_pha_cho_gio';
    engine.players[0].inJail = true;

    const roll = engine.rollAndMove('p1');
    assert.equal(roll.ok, true);
    assert.equal(engine.lastDice.isJailBreak, true);
    assert.equal(engine.players[0].inJail, false);
    assert.equal(engine.players[0].nodeId, 'lao_cai'); // 14 + 12 = 26
    assert.equal(engine.players[0].money, 1500);
  });

  it('31. [G2-Engine] Chờ phà: quay trượt 3 lượt bị buộc đóng 50 Xu vé phà đêm ở lượt thứ 3 để đi tiếp', () => {
    // p1 lần 1 trượt (S3), p2 S3, p1 lần 2 trượt (S3), p2 S3, p1 lần 3 trượt (S4 -> 14+4=18 gia_lai)
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3, SLOT.S3, SLOT.S3, SLOT.S3, SLOT.S4]) });
    engine.players[0].nodeId = 'ben_pha_cho_gio';
    engine.players[0].inJail = true;

    const t1 = engine.rollAndMove('p1');
    assert.equal(t1.stayedInJail, true);
    assert.equal(engine.players[0].inJail, true);
    engine.endTurn('p1');
    engine.rollAndMove('p2');
    engine.endTurn('p2');

    const t2 = engine.rollAndMove('p1');
    assert.equal(t2.stayedInJail, true);
    assert.equal(engine.players[0].inJail, true);
    engine.endTurn('p1');
    engine.rollAndMove('p2');
    engine.endTurn('p2');

    const t3 = engine.rollAndMove('p1');
    assert.equal(t3.ok, true);
    assert.equal(engine.players[0].inJail, false);
    assert.equal(engine.players[0].money, 1450);
    assert.equal(engine.players[0].nodeId, 'gia_lai');
  });

  it('32. [G2-Engine] Từ chối mua đất (declineBuyAndStartAuction) kích hoạt pha AUCTION cho bàn chơi', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]), playerCount: 3 });
    engine.rollAndMove('p1'); // 0 -> 3 (an_giang 70k)
    const dec = engine.declineBuyAndStartAuction('p1');
    assert.equal(dec.ok, true);
    assert.equal(engine.phase, GAME_PHASES.AUCTION);
    assert.ok(engine.auction);
    assert.equal(engine.auction.nodeId, 'an_giang');
    assert.equal(engine.auction.currentBid, 0);
    assert.equal(engine.auction.activeBidders.length, 3);
  });

  it('33. [G2-Engine] Đấu giá: người chơi trả giá hợp lệ, các đối thủ Pass, người cao nhất thắng đất', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]), playerCount: 3 });
    engine.rollAndMove('p1');
    engine.declineBuyAndStartAuction('p1');

    const b1 = engine.getCurrentAuctionBidderId();
    const b1Before = engine.players.find((x) => x.id === b1).money;
    const bidRes = engine.placeBid(b1, 50);
    assert.equal(bidRes.ok, true);
    assert.equal(engine.auction.currentBid, 50);
    assert.equal(engine.auction.highestBidderId, b1);

    const b2 = engine.getCurrentAuctionBidderId();
    engine.passBid(b2);
    const b3 = engine.getCurrentAuctionBidderId();
    const fin = engine.passBid(b3);

    assert.equal(fin.ok, true);
    assert.equal(fin.winnerId, b1);
    assert.equal(engine.auction, null);
    assert.equal(engine.ownership.an_giang.ownerId, b1);
    assert.equal(engine.ownership.an_giang.stage, 0);
    const winnerPlayer = engine.players.find((x) => x.id === b1);
    assert.equal(winnerPlayer.money, b1Before - 50);
  });

  it('34. [G2-Engine] Đấu giá: từ chối bid thấp hơn bước tối thiểu (+10k), vượt tiền mặt hoặc sai lượt', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]), playerCount: 3 });
    engine.rollAndMove('p1');
    engine.declineBuyAndStartAuction('p1');

    const b1 = engine.getCurrentAuctionBidderId();
    const other = engine.players.find((x) => x.id !== b1).id;
    assert.equal(engine.placeBid(other, 20).ok, false);
    assert.equal(engine.placeBid(b1, 5).ok, false);
    assert.equal(engine.placeBid(b1, 9999).ok, false);
    assert.equal(engine.placeBid(b1, 40).ok, true);

    const b2 = engine.getCurrentAuctionBidderId();
    assert.equal(engine.placeBid(b2, 45).ok, false); // < 40 + 10
    assert.equal(engine.placeBid(b2, 50).ok, true);
  });

  it('35. [G2-Engine] Đấu giá: tất cả cùng Pass khi chưa ai ra giá -> đất vẫn vô chủ và chuyển lượt', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]), playerCount: 2 });
    engine.rollAndMove('p1');
    engine.declineBuyAndStartAuction('p1');

    const b1 = engine.getCurrentAuctionBidderId();
    engine.passBid(b1);
    const b2 = engine.getCurrentAuctionBidderId();
    const fin = engine.passBid(b2);

    assert.equal(fin.ok, true);
    assert.equal(fin.winnerId, null);
    assert.equal(engine.ownership.an_giang, undefined);
    assert.equal(engine.phase, GAME_PHASES.TURN_END);
  });

  it('36. [G2-Engine] Giao dịch P2P trao đổi nguyên tử tiền + đất + thẻ Vé Ưu Tiên Qua Phà', () => {
    const engine = createTestEngine({});
    engine.ownership.ca_mau = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 60 };
    engine.ownership.can_tho = { ownerId: 'p2', stage: 0, mortgaged: false, invested: 100 };
    engine.players[0].cards.push('get_out_of_jail_free');

    const prop = engine.proposeTrade('p1', 'p2', {
      offerMoney: 100,
      offerNodes: ['ca_mau'],
      offerCards: ['get_out_of_jail_free'],
      requestMoney: 20,
      requestNodes: ['can_tho'],
      requestCards: []
    });
    assert.equal(prop.ok, true);
    assert.ok(engine.pendingTrade);

    const acc = engine.respondTrade('p2', true);
    assert.equal(acc.ok, true);
    assert.equal(engine.pendingTrade, null);
    assert.equal(engine.ownership.ca_mau.ownerId, 'p2');
    assert.equal(engine.ownership.can_tho.ownerId, 'p1');
    assert.equal(engine.players[0].money, 1420); // -100 + 20
    assert.equal(engine.players[1].money, 1500 + 100 - 20); // 1500 đồng đều + 100 - 20
    assert.equal(engine.players[1].cards.includes('get_out_of_jail_free'), true);
    assert.equal(engine.players[0].cards.includes('get_out_of_jail_free'), false);
  });

  it('37. [G2-Engine] Từ chối hoặc hủy giao dịch P2P không làm thay đổi tiền hay tài sản', () => {
    const engine = createTestEngine({});
    engine.ownership.ca_mau = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 60 };
    engine.proposeTrade('p1', 'p2', {
      offerMoney: 50,
      offerNodes: ['ca_mau'],
      requestMoney: 0,
      requestNodes: []
    });
    const rej = engine.respondTrade('p2', false);
    assert.equal(rej.ok, true);
    assert.equal(engine.pendingTrade, null);
    assert.equal(engine.ownership.ca_mau.ownerId, 'p1');
    assert.equal(engine.players[0].money, 1500);
  });

  it('38. [G2-Engine] Thẻ giữ tay Chọn Đích Đến (choose_destination) đưa tới đúng ô và nhận +200k nếu qua GO', () => {
    const engine = createTestEngine({});
    engine.players[0].nodeId = 'da_nang'; // 52
    engine.players[0].cards.push('choose_destination');
    const use = engine.useJourneyCard('p1', 'choose_destination', { targetNodeId: 'tp_hcm' }); // 13
    assert.equal(use.ok, true);
    assert.equal(engine.players[0].nodeId, 'tp_hcm');
    assert.equal(engine.players[0].money, 1700 + 50); // tháng 1 có 50 Xu mừng Tết
    assert.equal(engine.players[0].cards.includes('choose_destination'), false);
    assert.equal(engine.phase, GAME_PHASES.LAND_RESOLVE);
  });

  it('39. [G2-Engine] Thẻ Hành Trình remote_upgrade_stage2 nâng từ xa Stage 1 -> Stage 2 và chặn sai bậc', () => {
    const engine = createTestEngine({});
    const node = engine.board.getNode('hue');
    engine.ownership.hue = { ownerId: 'p1', stage: 0, mortgaged: false, invested: node.price };
    engine.players[0].cards.push('remote_upgrade_stage2');

    const failS0 = engine.useJourneyCard('p1', 'remote_upgrade_stage2', { nodeId: 'hue' });
    assert.equal(failS0.ok, false);

    engine.ownership.hue.stage = 1;
    const s2Cost = node.stages[1].upgradeCost;
    const use = engine.useJourneyCard('p1', 'remote_upgrade_stage2', { nodeId: 'hue' });
    assert.equal(use.ok, true);
    assert.equal(engine.ownership.hue.stage, 2);
    assert.equal(engine.players[0].money, 1500 - s2Cost);
    assert.equal(engine.players[0].cards.includes('remote_upgrade_stage2'), false);
  });

  it('40. [G2-Engine] Thâu tóm bị CHẶN ở Stage 3 (Kỳ quan Lồng kính) và được phép ở Stage < 3', () => {
    const engine = createTestEngine({});
    engine.ownership.quang_tri = { ownerId: 'p2', stage: 3, mortgaged: false, invested: 500 };
    engine.players[0].nodeId = 'quang_tri';
    engine.phase = GAME_PHASES.LAND_RESOLVE;
    const blocked = engine.takeoverCurrentNode('p1');
    assert.equal(blocked.ok, false);

    engine.ownership.an_giang = { ownerId: 'p2', stage: 0, mortgaged: false, invested: 70 };
    engine.players[0].nodeId = 'an_giang';
    engine.phase = GAME_PHASES.LAND_RESOLVE;
    const okTakeover = engine.takeoverCurrentNode('p1');
    assert.equal(okTakeover.ok, true);
    assert.equal(engine.ownership.an_giang.ownerId, 'p1');
  });

  it('40b. [G2-Engine] Giá mua đứt gửi cho giao diện gồm cả tiền xây nhà, khớp đúng số tiền bị trừ', () => {
    const engine = createTestEngine({});
    const node = engine.board.getNode('can_tho');
    const me = engine.players[0];
    const shown = () => engine.getStatePatch().ownership.can_tho.t;
    engine.ownership.can_tho = { ownerId: 'p2', stage: 0, mortgaged: false, invested: node.price };
    assert.equal(shown(), 175);

    const invested = node.price + node.stages[0].upgradeCost + node.stages[1].upgradeCost;
    engine.ownership.can_tho = { ownerId: 'p2', stage: 2, mortgaged: false, invested };
    const price = shown();
    assert.equal(price, Math.round((invested * 1.75) / 5) * 5);
    assert.ok(price > 175);

    me.nodeId = 'can_tho';
    me.money = price - 1;
    engine.phase = GAME_PHASES.LAND_RESOLVE;
    assert.equal(engine.takeoverCurrentNode('p1').ok, false);
    me.money = price;
    assert.equal(engine.takeoverCurrentNode('p1').takeoverPrice, price);
    assert.equal(me.money, 0);

    engine.ownership.can_tho = { ownerId: 'p2', stage: 3, mortgaged: false, invested };
    assert.equal(shown(), undefined, 'Kỳ quan bậc 3 không có giá mua đứt');
  });

  it('40c. [G2-Engine] Chủ bán bớt nhà thì giá mua đứt trừ đúng tiền nhà đã bán, không xuống dưới giá đất', () => {
    const engine = createTestEngine({});
    const node = engine.board.getNode('can_tho');
    const me = engine.players[0];
    const price = () => engine.getStatePatch().ownership.can_tho.t;
    const build = () => {
      me.nodeId = 'can_tho';
      engine.phase = GAME_PHASES.LAND_RESOLVE;
      assert.equal(engine.upgradeCurrentNode('p1').ok, true);
      engine.currentPlayerIdx = engine.players.indexOf(me);
    };
    const sell = () => {
      engine.phase = GAME_PHASES.TURN_END;
      assert.equal(engine.sellLandmark('p1', 'can_tho').ok, true);
    };
    engine.ownership.can_tho = { ownerId: 'p1', stage: 0, mortgaged: false, invested: node.price };
    build();
    const oneHouse = price();
    me.upgradeDiscount = 0.5; // xây bậc 2 bằng phiếu trợ giá: bán đi thì trừ đúng số đã trả
    build();
    assert.ok(price() > oneHouse);
    sell();
    assert.equal(price(), oneHouse);
    sell();
    assert.equal(price(), 175);

    // Ván đang chơi dở từ bản cũ chưa nhớ giá từng bậc: trừ theo giá niêm yết.
    engine.ownership.can_tho = { ownerId: 'p1', stage: 2, mortgaged: false, invested: 195 };
    sell();
    assert.equal(price(), 245);

    // Phá sản, đất về tay chủ nợ và nhà bị xoá: giá về mức đất trống.
    const duel = createTestEngine({});
    duel.players = duel.players.slice(0, 2);
    duel.ownership.can_tho = { ownerId: 'p1', stage: 2, mortgaged: false, invested: 195 };
    duel._declareBankruptForPlayer(duel.getPlayer('p1'), 'p2');
    assert.equal(duel.ownership.can_tho.ownerId, 'p2');
    assert.equal(duel.takeoverPriceOf('can_tho'), 175);
  });

  it('41. [G2-Engine] Nợ tiền vào pha DEBT_RESOLVE; autoResolveDebt thanh lý tài sản hoặc xử phá sản đúng chủ nợ', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]) });
    engine.ownership.an_giang = { ownerId: 'p2', stage: 3, mortgaged: false, invested: 200 };
    engine.ownership.ca_mau = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 85 };
    engine.players[0].money = 10; // S3 toll an_giang ~125 -> nợ lớn hơn tiền thanh lý ca_mau (43)

    const r = engine.rollAndMove('p1'); // 0 -> 3 (an_giang)
    assert.equal(r.ok, true);
    assert.equal(engine.phase, GAME_PHASES.DEBT_RESOLVE);
    assert.ok(engine.players[0].money < 0);

    const resolved = engine.autoResolveDebt('p1');
    assert.equal(resolved.ok, true);
    assert.equal(engine.players[0].bankrupt, true);
    assert.equal(engine.phase, GAME_PHASES.GAME_OVER);
    assert.equal(engine.winner.reason, 'bankruptcy');
    assert.equal(engine.winner.winnerId, 'p2');
  });

  it('42. [G2-Engine] Đủ 4 điều kiện thắng tức thời: 5 Kỳ quan 3 miền, 2 Cụm màu, 4 Điểm Cực và Hết vòng 24', () => {
    // a) 5 Wonders S3 ở cả 3 miền (bac / trung / nam)
    const e1 = createTestEngine({});
    for (const id of ['ca_mau', 'an_giang', 'quang_tri', 'hue', 'ha_noi']) {
      e1.ownership[id] = { ownerId: 'p1', stage: 3, mortgaged: false, invested: 100 };
    }
    const w1 = e1._checkWinnerAndSet();
    assert.equal(w1?.reason, 'wonder_ambassador');

    // b) 2 Full Clusters
    const e2 = createTestEngine({});
    for (const id of ['ca_mau', 'an_giang', 'quang_ngai', 'khanh_hoa']) {
      e2.ownership[id] = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 100 };
    }
    const w2 = e2._checkWinnerAndSet();
    assert.equal(w2?.reason, '2_full_clusters');

    // c) 4 Extreme Points
    const e3 = createTestEngine({});
    for (const id of ['cuc_nam', 'cuc_tay', 'cuc_bac', 'cuc_dong']) {
      e3.ownership[id] = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 150 };
    }
    const w3 = e3._checkWinnerAndSet();
    assert.equal(w3?.reason, '4_extreme_points');

    // d) Round limit Net Worth
    const e4 = createTestEngine({});
    e4.round = 24;
    e4.players[1].money = 2200;
    const w4 = e4._checkWinnerAndSet(true);
    assert.equal(w4?.reason, 'max_rounds_score');
    assert.equal(w4?.winnerId, 'p2');
  });

  it('43. [G2-Engine] getFullSync() & getStatePatch() đầy đủ, không lặp landmarksLore, latestEvents <= 3', () => {
    const engine = createTestEngine({ playerCount: 4 });
    const full = engine.getFullSync();
    assert.ok(full.boardGraph && full.landmarksLore && full.cardsCatalog && full.statePatch);

    const patch = engine.getStatePatch();
    assert.equal(patch.landmarksLore, undefined);
    assert.equal(patch.boardGraph, undefined);
    assert.ok(patch.latestEvents.length <= 3);
    assert.ok(Buffer.byteLength(JSON.stringify(patch), 'utf8') < 2048);
  });

  it('44. [v4.1.1-FairStart] Quay lấy số chọn thứ tự đi đầu khi startGame (shuffleTurnOrder: true), vốn 1.500k & 0 thẻ', () => {
    // p1=3(S3), p1_tie, p2=8(S8), p2_tie, p3=12(D12), p3_tie, p4=6(D6), p4_tie -> thứ tự phải là p3 -> p2 -> p4 -> p1
    const engine = createTestEngine({
      playerCount: 4,
      shuffleTurnOrder: true,
      rng: makeSeqRng([SLOT.S3, 0.2, SLOT.S8, 0.2, SLOT.D12, 0.2, SLOT.D6, 0.2], SLOT.S3)
    });
    assert.deepEqual(
      engine.players.map((p) => p.id),
      ['p3', 'p2', 'p4', 'p1']
    );
    assert.equal(engine.openingRolls.length, 4);
    assert.deepEqual(
      engine.openingRolls.map((r) => [r.playerId, r.roll, r.order]),
      [['p3', 12, 1], ['p2', 8, 2], ['p4', 6, 3], ['p1', 3, 4]]
    );
    assert.deepEqual(
      engine.players.map((p) => p.money),
      [1500, 1500, 1500, 1500]
    );
    assert.equal(engine.players.every((p) => p.cards.length === 0), true);
  });

  it('45. [v4.1-PassGO] Qua Khởi Hành chỉ nâng Stage 0 -> Stage 1 (mất tiền) hoặc Bỏ Qua; chặn nâng Stage 1 -> 2 qua GO', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4]) });
    const hue = engine.board.getNode('hue');
    const caMau = engine.board.getNode('ca_mau');
    // p1 đang ở thue_di_san (53) + 4 = 57 -> đi qua GO tới ca_mau (1)
    engine.ownership.hue = { ownerId: 'p1', stage: 1, mortgaged: false, invested: hue.price };
    engine.ownership.ca_mau = { ownerId: 'p1', stage: 0, mortgaged: false, invested: caMau.price };
    engine.players[0].nodeId = 'thue_di_san';

    // Nếu không có tỉnh S0 -> không vào REMOTE_UPGRADE; ở đây ca_mau là S0 nên vào REMOTE_UPGRADE
    // Trước hết hạ ca_mau tạm -> giả sử test lúc landing vào ô đất đã sở hữu khác
    engine.players[0].money = 1500;
    engine.rollAndMove('p1');
    // ca_mau thuộc p1 ở S0 -> vào LAND_RESOLVE trước hoặc REMOTE_UPGRADE; dùng node trung tính (khi_van_nam)
    const e2 = createTestEngine({ rng: makeSeqRng([SLOT.S3]) });
    e2.ownership.hue = { ownerId: 'p1', stage: 1, mortgaged: false, invested: hue.price };
    e2.ownership.quang_tri = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 290 };
    e2.players[0].nodeId = 'khanh_hoa'; // 55 + 3 = 58 -> qua GO tới khi_van_nam (2) — ép trả 1 thẻ tiền đơn giản
    // Test trực tiếp pha REMOTE_UPGRADE sau qua GO
    e2.players[0].pendingRemoteUpgrades = 1;
    e2.phase = GAME_PHASES.REMOTE_UPGRADE;
    assert.equal(e2.remoteUpgradeProvince('p1', 'hue').ok, false); // Cấm nâng S1 -> S2 qua GO!
    const upQt = e2.remoteUpgradeProvince('p1', 'quang_tri'); // Cho phép nâng S0 -> S1
    assert.equal(upQt.ok, true);
    assert.equal(e2.ownership.quang_tri.stage, 1);

    // Kiểm tra quyền Skip khi qua GO
    e2.players[0].pendingRemoteUpgrades = 1;
    e2.ownership.an_giang = { ownerId: 'p1', stage: 0, mortgaged: false, invested: 70 };
    e2.phase = GAME_PHASES.REMOTE_UPGRADE;
    const skip = e2.endTurn('p1');
    assert.equal(skip.ok, true);
    assert.equal(e2.ownership.an_giang.stage, 0);
  });

  it('46. [v4.1-ChanceS2] Thẻ Hành Trình remote_upgrade_stage2 chặn dùng trên đất thế chấp & Stage 2+', () => {
    const engine = createTestEngine({});
    engine.ownership.da_nang = { ownerId: 'p1', stage: 2, mortgaged: false, invested: 500 };
    engine.players[0].cards.push('remote_upgrade_stage2');
    assert.equal(engine.useJourneyCard('p1', 'remote_upgrade_stage2', { nodeId: 'da_nang' }).ok, false);

    engine.ownership.ca_mau = { ownerId: 'p1', stage: 1, mortgaged: true, invested: 60 };
    assert.equal(engine.useJourneyCard('p1', 'remote_upgrade_stage2', { nodeId: 'ca_mau' }).ok, false);
  });

  it('47. [v4.1-Cards] Thẻ Đặc Sản Quà Biếu (toll_shield_half) giảm 50% tiền thuê đất đối thủ', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S3]) });
    const anGiang = engine.board.getNode('an_giang');
    engine.ownership.an_giang = { ownerId: 'p2', stage: 2, mortgaged: false, invested: 150 };
    const fullToll = engine.calculateToll(anGiang);
    engine.players[0].cards.push('toll_shield_half');

    const u = engine.useJourneyCard('p1', 'toll_shield_half');
    assert.equal(u.ok, true);
    assert.equal(engine.players[0].hasHalfToll, true);

    engine.rollAndMove('p1'); // 0 -> 3 (an_giang)
    assert.equal(engine.players[0].money, 1500 - Math.round(fullToll * 0.5));
    assert.equal(engine.players[0].hasHalfToll, false);
  });

  it('48. [v4.1-Cards] Thẻ Phiếu Trợ Giá (build_discount_50) giảm 50% chi phí nâng cấp Địa danh', () => {
    const engine = createTestEngine({});
    const hue = engine.board.getNode('hue');
    engine.ownership.hue = { ownerId: 'p1', stage: 0, mortgaged: false, invested: hue.price };
    engine.players[0].cards.push('build_discount_50');

    const act = engine.useJourneyCard('p1', 'build_discount_50');
    assert.equal(act.ok, true);
    assert.equal(engine.players[0].upgradeDiscount, 0.5);

    engine.players[0].nodeId = 'hue';
    engine.phase = GAME_PHASES.LAND_RESOLVE;
    const up = engine.upgradeCurrentNode('p1');
    const expectedCost = Math.max(5, Math.round((hue.stages[0].upgradeCost * 0.5) / 5) * 5);
    assert.equal(up.ok, true);
    assert.equal(up.cost, expectedCost);
    assert.equal(engine.players[0].money, 1500 - expectedCost);
  });

  it('49. [v4.2-Cards] Thẻ Vé Bay 0 Đồng (free_flight_voucher) bay thẳng tới Sân Bay 0đ & không farm +200k qua GO', () => {
    const engine = createTestEngine({});
    engine.players[0].nodeId = 'hue'; // 50 -> bay tới sb_tan_son_nhat (5) => vượt qua GO nhưng không thưởng 200k
    engine.players[0].cards.push('free_flight_voucher');
    const fly = engine.useJourneyCard('p1', 'free_flight_voucher', { targetAirportId: 'sb_tan_son_nhat' });
    assert.equal(fly.ok, true);
    assert.equal(engine.players[0].nodeId, 'sb_tan_son_nhat');
    assert.equal(engine.players[0].money, 1500);
    assert.equal(engine.phase, GAME_PHASES.LAND_RESOLVE);
  });

  it('50. [v4.1-Cards] Thẻ Chứng Nhận Di Sản (tax_amnesty_shield) miễn 100% Thuế & +50k khi Mưa Bão', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4]) });
    engine.weather = 'storm';
    engine.players[0].cards.push('tax_amnesty_shield');
    const act = engine.useJourneyCard('p1', 'tax_amnesty_shield');
    assert.equal(act.ok, true);
    assert.equal(act.stormRelief, 50);
    assert.equal(engine.players[0].money, 1550);

    engine.rollAndMove('p1'); // 0 -> 4 (thue_thu_nhap 100k -> miễn 100%!)
    assert.equal(engine.players[0].nodeId, 'thue_thu_nhap');
    assert.equal(engine.players[0].money, 1550);
    assert.equal(engine.festivalPot, 100);
    assert.equal(engine.players[0].hasTaxShield, false);
  });

  it('51. [v4.2-M2.5] Sân Bay chưa sở hữu cấm bay; chủ bay 0đ giữa sân bay mình, khách trả đủ theo khoảng cách', () => {
    const engine = createTestEngine({});
    engine.players[0].nodeId = 'sb_tan_son_nhat';
    engine.phase = GAME_PHASES.AIRPORT_CHOICE;
    assert.equal(engine.flyFromAirport('p1', 'sb_cam_ranh').ok, false);

    // Chủ sở hữu cả 2 sân bay bay 0đ; bay tới sb_da_nang xa 43 ô chưa chủ -> nửa giá 110k (base 220k)
    engine.ownership.sb_tan_son_nhat = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 200 };
    engine.ownership.sb_cam_ranh = { ownerId: 'p1', stage: 1, mortgaged: false, invested: 200 };
    assert.equal(engine.calculateAirportFlightFare('p1', 'sb_tan_son_nhat', 'sb_cam_ranh').ticketFee, 0);
    assert.equal(engine.calculateAirportFlightFare('p1', 'sb_tan_son_nhat', 'sb_noi_bai').ticketFee, 70); // base 140k (28 ô) -> 70k
    assert.equal(engine.calculateAirportFlightFare('p1', 'sb_tan_son_nhat', 'sb_da_nang').ticketFee, 110); // base 220k (43 ô) -> 110k

    // Người bình thường (p2) đáp vào sb_tan_son_nhat của p1 phải trả đủ 100% theo khoảng cách cho p1
    engine.endTurn('p1');
    engine.players[1].nodeId = 'sb_tan_son_nhat';
    engine.phase = GAME_PHASES.AIRPORT_CHOICE;
    const p1Before = engine.players[0].money;
    const p2Before = engine.players[1].money;
    const guestFly = engine.flyFromAirport('p2', 'sb_noi_bai');
    assert.equal(guestFly.ok, true);
    assert.equal(guestFly.ticketFee, 140);
    assert.equal(engine.players[1].money, p2Before - 140);
    assert.equal(engine.players[0].money, p1Before + 140);
  });

  it('52. [v4.2-M2.5] Đáp Thẻ Hành Trình / Thẻ Lễ Hội vào pha CARD_PICK cho chọn 1 trong 5 lá rồi mới áp dụng', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S9]) });
    const res = engine.rollAndMove('p1'); // 0 -> 9 (co_hoi_nam)
    assert.equal(res.ok, true);
    assert.equal(engine.players[0].nodeId, 'co_hoi_nam');
    assert.equal(engine.phase, GAME_PHASES.CARD_PICK);
    assert.equal(engine.getStatePatch().pendingCardPick?.optionsCount, 5);
    assert.equal(engine.getStatePatch().pendingCardPick?.deck, 'chance');

    const pick = engine.pickPendingCard('p1', 2);
    assert.equal(pick.ok, true);
    assert.equal(engine.pendingCardPick, null);
    assert.notEqual(engine.phase, GAME_PHASES.CARD_PICK);
    assert.equal(engine.events.some((e) => e.type === 'draw_card' && e.data.chosenSlot === 2), true);
  });

  it('53. [Rule-Transit] Đi ngang qua Đô thị Đầu tàu (metro_hub) KHÔNG mất 15 Xu; chỉ trả phí khi dừng đúng ô', () => {
    const engine = createTestEngine({ rng: makeSeqRng([SLOT.S4, SLOT.S3]) });
    const tpHcm = engine.board.getNode('tp_hcm');
    engine.ownership.tp_hcm = { ownerId: 'p2', stage: 1, mortgaged: false, invested: tpHcm.price };

    // Tìm ô nằm đúng 2 bước trước tp_hcm để quay 4 bước sẽ đi ngang qua tp_hcm mà không dừng ở đó
    const back1 = engine.board.nodes.find((n) => n.nextNodes?.includes('tp_hcm'));
    const back2 = engine.board.nodes.find((n) => n.nextNodes?.includes(back1.id));
    engine.players[0].nodeId = back2.id;
    const p1Start = engine.players[0].money;
    const p2Start = engine.players[1].money;

    const passRes = engine.rollAndMove('p1'); // bước 4 ô: đi qua back1 -> tp_hcm -> hai ô sau
    assert.equal(passRes.ok, true);
    assert.notEqual(engine.players[0].nodeId, 'tp_hcm');
    assert.equal(engine.players[0].money, p1Start);
    assert.equal(engine.players[1].money, p2Start);
    assert.equal(engine.events.some((e) => e.type === 'hub_transit'), false);

    // Kiểm tra khi dừng ĐÚNG ô tp_hcm -> mới thu phí tham quan chuẩn (chế độ direct hay PAYMENT_DUE đều thu đúng toll)
    const eStop = new GraphGameEngine(boardData, cardsData, {
      rng: makeSeqRng([SLOT.S3]),
      landmarksLore: loreData,
      maxPlayers: 4,
      shuffleTurnOrder: false,
      confirmPaymentBeforeDeduct: true
    });
    eStop.addPlayer('p1', 'Người chơi 1');
    eStop.addPlayer('p2', 'Người chơi 2');
    eStop.startGame();
    eStop.ownership.tp_hcm = { ownerId: 'p2', stage: 1, mortgaged: false, invested: tpHcm.price };
    const back3 = eStop.board.nodes.find((n) => n.nextNodes?.includes(back2.id));
    eStop.players[0].nodeId = back3.id; // tiến 3 bước -> đáp đúng tp_hcm
    const stopRes = eStop.rollAndMove('p1');
    assert.equal(stopRes.ok, true);
    assert.equal(eStop.players[0].nodeId, 'tp_hcm');
    assert.equal(eStop.phase, GAME_PHASES.PAYMENT_DUE);
    assert.equal(eStop.pendingPayment?.nodeId, 'tp_hcm');
  });
});
