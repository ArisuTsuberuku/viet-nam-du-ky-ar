import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GraphGameEngine } from '../src/engine/GraphGameEngine.mjs';
import { QUIZ_CONSOLATION, QUIZ_MAX_TIE_ROUNDS, QUIZ_STAR_VALUES, withQuizMode } from '../src/engine/QuizMode.mjs';
import { GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';

const read = (f) => JSON.parse(fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'));
const html = fs.readFileSync(new URL('../public/index.html', import.meta.url), 'utf8');
const guide = html.slice(html.indexOf('id="guide-modal"'), html.indexOf('<script type="module"'))
  .replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
const has = (text) => assert.ok(guide.includes(text), `Phần Cách chơi không còn khớp luật, thiếu: "${text}"`);
const vi = (n) => n.toLocaleString('vi-VN');
const board = read('data/board_graph.json');
const cards = read('data/journey_cards.json');

describe('Phần Cách chơi ở sảnh khớp luật trong mã', () => {
  it('Ẩn khi mới mở trang, có nút ở sảnh và trong Cài đặt', () => {
    assert.match(html, /id="guide-modal" class="modal-backdrop hidden"/);
    assert.match(html, /id="btn-open-guide-lobby"/);
    assert.match(html, /id="btn-open-guide"/);
  });

  it('Ván thường', () => {
    const { eco, meta } = new GraphGameEngine(board, cards);
    const seg = meta.dice.segments;
    const type = (t) => board.nodes.filter((n) => n.type === t);
    has(`đi ${Math.min(...seg)} đến ${Math.max(...seg)} bước`);
    has(`trọn ${eco.clustersToWin} cụm màu`);
    has(`Có ${eco.wondersToWin} kỳ quan`);
    has(`đủ ${eco.extremePointsToWin} điểm cực`);
    has(`Hết ${eco.maxRounds} vòng`);
    has(`cộng ${eco.heritagePointScoreWeight} cho mỗi kỳ quan và ${eco.extremePointScoreWeight} cho mỗi điểm cực`);
    has(`mỗi lần đi qua nhận ${eco.passGoSalary} Xu và được xây bậc ${eco.remoteUpgradeMaxStageOnGo} từ xa`);
    has(`thu ${eco.airportTolls.slice(1).join(', ')} Xu`);
    has(`khách trả ${eco.extremePointRollMultiplierPerOwned} Xu nhân số vừa quay`);
    has(`nộp ${type('tax').map((n) => n.taxAmount).join(' hoặc ')} Xu vào Quỹ`);
    has(`trúng ⭐ ${meta.dice.maxConsecutiveDoublesBeforeJail} lần liền`);
    has(`quay trúng ${seg[meta.dice.jailBreakSlot]}⭐, trả ${eco.jailBailFee} Xu`);
    has(`lượt thứ ${eco.maxJailTurns} thì trả ${eco.jailBailFee} Xu`);
    has(`bắt đầu với ${vi(eco.initialMoney)} Xu`);
    has(`đã xây thu gấp ${vi(eco.fullClusterRentMultiplier)} lần`);
    has(`giá ${vi(eco.takeoverMultiplier)} lần`);
    assert.equal(eco.mortgageRatio, 0.5);
    assert.equal(eco.landmarkSellRefundRatio, 0.5);
    assert.equal(eco.festivalPotPayoutRatio, 1);
    has(`trả thêm ${eco.unmortgageInterestRate * 100}%`);
  });

  it('Lễ hội và thời tiết', () => {
    const { rules, festivals } = board.meta.yearCalendar;
    const months = (id) => festivals.find((f) => f.id === id).months.join(', ');
    has(`tăng ${rules.festivalTollPct}%, ai dừng ở đó được tặng ${rules.festivalVisitGift} Xu`);
    has(`Tết (tháng ${months('tet')}) thêm ${rules.passGoGifts.tet} Xu`);
    has(`Trung thu (tháng ${months('trung_thu')}) thêm ${rules.passGoGifts.trung_thu} Xu`);
    has(`bão giảm ${-rules.weather.bao.pct}%`);
    has(`nắng gắt tăng ${rules.weather.nang_gat.byTrait.coastal_heritage.pct}%`);
  });

  it('Học mà chơi', () => {
    const plain = new GraphGameEngine(board, cards);
    const quiz = new (withQuizMode(GraphGameEngineCore))(board, cards, { quizBank: read('data/quiz_bank.json') });
    const cost = (e) => e.board.getAllNodes().find((n) => n.type === 'province').stages[0].upgradeCost;
    has(`vốn ${quiz.eco.initialMoney} Xu, qua Khởi Hành nhận ${quiz.eco.passGoSalary} Xu, giá xây gấp ${cost(quiz) / cost(plain)} lần`);
    has(`giảm ${Object.values(QUIZ_STAR_VALUES).join(', ')} Xu`);
    has(`tối đa ${QUIZ_MAX_TIE_ROUNDS} câu`);
    has(`thưởng ${QUIZ_CONSOLATION} Xu`);
    has(`Ván ${quiz.eco.maxRounds} vòng`);
  });
});
