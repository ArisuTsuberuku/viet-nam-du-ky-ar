import { describe, it, before, beforeEach } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GAME_PHASES, GraphGameEngineCore } from '../src/engine/GraphGameEngineCore.mjs';
import { QUIZ_CONSOLATION, QUIZ_MAX_TIE_ROUNDS, answerQuiz, createGameEngine, pickQuizStar } from '../src/engine/QuizMode.mjs';
import { RoomManager } from '../src/server/RoomManager.mjs';
import { executeOneBotStepOnEngine, handleAction } from '../src/server/OnlineRoomService.mjs';
import { resetMemoryStoreForTests } from '../src/server/OnlineRoomStore.mjs';

const readData = (file) => JSON.parse(fs.readFileSync(new URL(`../data/${file}`, import.meta.url), 'utf8'));
const board = readData('board_graph.json');
const cards = readData('journey_cards.json');
const quizBank = readData('quiz_bank.json');

function startQuizGame(options = {}, playerCount = 3) {
  const engine = createGameEngine(GraphGameEngineCore, board, cards, { quizMode: true, quizBank, ...options });
  for (let i = 1; i <= playerCount; i++) engine.addPlayer(`p${i}`, `Người ${i}`);
  assert.equal(engine.startGame().ok, true);
  engine.currentPlayerIndex = 0;
  return engine;
}

/** Đặt người đang tới lượt xuống một ô và chạy luật đáp ô. */
function landOn(engine, nodeId) {
  const player = engine.getCurrentPlayer();
  player.nodeId = nodeId;
  engine._resolveLanding(player);
  return player;
}

/** Chốt mức sao cho từng người, ví dụ pickAll(engine, { p1: 2, p2: 0 }). */
function pickAll(engine, stars) {
  for (const [id, star] of Object.entries(stars)) assert.equal(engine.pickQuizStar(id, star, true).ok, true);
}

const rightIndex = (engine, star) => engine.quizQuestionById.get(engine.quiz.questionIds[star]).answerIndex;
const wrongIndex = (engine, star) => (rightIndex(engine, star) === 0 ? 1 : 0);
const lastEvent = (engine, type) => engine.events.filter((ev) => ev.type === type).at(-1);

describe('Chế độ Học mà chơi: giành đất bằng câu hỏi', () => {
  let engine;
  let lander;
  let others;
  beforeEach(() => {
    engine = startQuizGame();
    lander = landOn(engine, 'ha_noi');
    others = engine.players.filter((p) => p.id !== lander.id);
  });

  it('mở câu hỏi cho cả bàn khi dừng ở ô chưa có chủ, không cho mua hoặc đấu giá bằng Xu', () => {
    assert.equal(engine.phase, GAME_PHASES.QUIZ);
    assert.equal(engine.getStatePatch().quiz.participants.length, 3);
    assert.equal(engine.buyCurrentNode(lander.id).ok, false);
    assert.equal(engine.declineBuyAndStartAuction(lander.id).ok, false);
  });

  it('không gửi đáp án và lời giải về máy người chơi trước khi chốt', () => {
    const text = JSON.stringify(engine.getStatePatch());
    assert.doesNotMatch(text, /answerIndex|explanation/);
    assert.doesNotMatch(JSON.stringify(engine.getFullSync()), /answerIndex|explanation/);
  });

  it('đúng câu nhiều sao nhất được đất miễn phí, người đúng còn lại được thưởng', () => {
    const [a, b] = others;
    pickAll(engine, { [lander.id]: 1, [a.id]: 3, [b.id]: 2 });
    engine.submitQuizAnswer(lander.id, 1, rightIndex(engine, 1));
    engine.submitQuizAnswer(a.id, 3, wrongIndex(engine, 3));
    engine.submitQuizAnswer(b.id, 2, rightIndex(engine, 2));
    assert.equal(engine.ownership.ha_noi.ownerId, b.id);
    assert.equal(b.money, 400);
    assert.equal(lander.money, 400 + QUIZ_CONSOLATION);
    assert.equal(a.money, 400);
    assert.equal(engine.phase, GAME_PHASES.TURN_END);
    assert.equal(lastEvent(engine, 'quiz_result').data.reveals.length, 3);
  });

  it('cả bàn thấy lựa chọn của nhau, đổi được đến khi chốt, chưa thấy nội dung câu hỏi', () => {
    engine.pickQuizStar(others[0].id, 3);
    engine.pickQuizStar(others[0].id, 2);
    engine.pickQuizStar(others[1].id, 1, true);
    const quiz = engine.getStatePatch().quiz;
    assert.equal(quiz.stage, 'pick');
    assert.deepEqual(quiz.participants.find((p) => p.id === others[0].id), { id: others[0].id, done: false, star: 2 });
    assert.deepEqual(quiz.participants.find((p) => p.id === others[1].id), { id: others[1].id, done: true, star: 1 });
    assert.ok(quiz.questions.every((q) => q.question === undefined && q.options === undefined));
    assert.equal(engine.pickQuizStar(others[1].id, 2, true).ok, false);
    assert.equal(engine.submitQuizAnswer(others[1].id, 1, 0).ok, false);
    pickAll(engine, { [others[0].id]: 2, [lander.id]: 2 });
    const opened = engine.getStatePatch().quiz;
    assert.equal(opened.stage, 'answer');
    assert.deepEqual(opened.questions.map((q) => q.star), [1, 2]);
    assert.ok(opened.questions.every((q) => q.question && q.options.length));
    assert.equal(engine.submitQuizAnswer(lander.id, 1, 0).ok, false);
  });

  /** Mọi người cùng chọn một mức và trả lời đúng hết. */
  function tieAt(star) {
    pickAll(engine, Object.fromEntries(engine.players.map((p) => [p.id, star])));
    const right = rightIndex(engine, star);
    for (const p of engine.players) engine.submitQuizAnswer(p.id, star, right);
  }

  it('hoà ở mức cao nhất thì chỉ những người hoà trả lời thêm câu khó hơn 1 sao', () => {
    const [a, b] = others;
    pickAll(engine, { [lander.id]: 1, [a.id]: 2, [b.id]: 2 });
    const right = rightIndex(engine, 2);
    engine.submitQuizAnswer(lander.id, 1, rightIndex(engine, 1));
    engine.submitQuizAnswer(a.id, 2, right);
    engine.submitQuizAnswer(b.id, 2, right);
    assert.equal(engine.phase, GAME_PHASES.QUIZ);
    assert.equal(engine.ownership.ha_noi, undefined);
    assert.equal(lander.money, 400);
    assert.deepEqual(engine.quiz.participants, [a.id, b.id]);
    assert.deepEqual(engine.getStatePatch().quiz.tie, { round: 1, maxRounds: QUIZ_MAX_TIE_ROUNDS, star: 3 });
    assert.equal(engine.submitQuizAnswer(lander.id, 3, 0).ok, false);
    assert.doesNotMatch(JSON.stringify(engine.getStatePatch().quiz), /answerIndex|explanation/);

    engine.submitQuizAnswer(a.id, 3, wrongIndex(engine, 3));
    engine.submitQuizAnswer(b.id, 3, rightIndex(engine, 3));
    assert.equal(engine.ownership.ha_noi.ownerId, b.id);
    assert.deepEqual([lander.money, a.money, b.money], [430, 430, 400]);
    assert.equal(engine.phase, GAME_PHASES.TURN_END);
  });

  it('hoà ở 3 sao thì hỏi câu 3 sao khác, hoà đến câu cuối thì ai đúng nhanh hơn thắng', () => {
    tieAt(3);
    const seen = new Set();
    for (let round = 1; round <= QUIZ_MAX_TIE_ROUNDS; round++) {
      assert.equal(engine.quiz.tie.round, round);
      assert.deepEqual(Object.keys(engine.quiz.questionIds), ['3']);
      seen.add(engine.quiz.questionIds[3]);
      engine.quiz.openedAt -= 30000;
      const right = rightIndex(engine, 3);
      engine.submitQuizAnswer(lander.id, 3, right, 9000);
      engine.submitQuizAnswer(others[0].id, 3, right, 12000);
      engine.submitQuizAnswer(others[1].id, 3, right, 4500);
    }
    assert.equal(seen.size, QUIZ_MAX_TIE_ROUNDS);
    assert.equal(engine.ownership.ha_noi.ownerId, others[1].id);
    assert.match(lastEvent(engine, 'quiz_result').text, /nhanh nhất \(4,5 giây\)/);
    assert.equal(engine.phase, GAME_PHASES.TURN_END);
  });

  it('câu phân định không ai đúng thì cả nhóm đi tiếp; sai hết câu cuối thì người đáp vào ô được đất', () => {
    tieAt(1);
    const stars = [];
    while (engine.quiz) {
      const { star } = engine.quiz.tie;
      stars.push(star);
      assert.equal(engine.quiz.participants.length, 3);
      const wrong = wrongIndex(engine, star);
      for (const p of [...others, lander]) engine.submitQuizAnswer(p.id, star, wrong);
    }
    assert.deepEqual(stars, [2, 3, 3]);
    assert.equal(engine.ownership.ha_noi.ownerId, lander.id);
    assert.deepEqual(others.map((p) => p.money), [430, 430]);
  });

  it('máy người chơi không khai được thời gian âm hoặc dài hơn thực tế', () => {
    pickAll(engine, Object.fromEntries(engine.players.map((p) => [p.id, 1])));
    engine.submitQuizAnswer(lander.id, 1, 0, -500);
    engine.submitQuizAnswer(others[0].id, 1, 0, 1e9);
    assert.equal(engine.quiz.answers[lander.id].elapsedMs, 0);
    assert.ok(engine.quiz.answers[others[0].id].elapsedMs < 5000);
  });

  it('không ai đúng thì ô vẫn chưa có chủ', () => {
    pickAll(engine, Object.fromEntries(engine.players.map((p) => [p.id, 0])));
    assert.equal(engine.ownership.ha_noi, undefined);
    assert.equal(engine.phase, GAME_PHASES.TURN_END);
  });

  it('chặn trả lời hai lần, sao sai và phương án không tồn tại', () => {
    assert.equal(engine.pickQuizStar(lander.id, 9, true).ok, false);
    assert.equal(engine.pickQuizStar('nguoi_la', 1, true).ok, false);
    pickAll(engine, { [lander.id]: 1, [others[0].id]: 1, [others[1].id]: 1 });
    assert.equal(engine.submitQuizAnswer(lander.id, 9, 0).ok, false);
    assert.equal(engine.submitQuizAnswer(lander.id, 1, 99).ok, false);
    assert.equal(engine.submitQuizAnswer('nguoi_la', 1, 0).ok, false);
    assert.equal(engine.submitQuizAnswer(lander.id, 1, 0).ok, true);
    assert.equal(engine.submitQuizAnswer(lander.id, 2, 0).ok, false);
  });

  it('người phá sản giữa lúc hỏi không làm kẹt ván', () => {
    pickAll(engine, { [lander.id]: 1, [others[0].id]: 0 });
    assert.equal(engine.quiz.stage, 'pick');
    engine._declareBankruptForPlayer(others[1], null);
    assert.equal(engine.quiz.stage, 'answer');
    engine.submitQuizAnswer(lander.id, 1, rightIndex(engine, 1));
    assert.equal(engine.quiz, null);
    assert.equal(engine.ownership.ha_noi.ownerId, lander.id);
  });

  it('đối thủ phá sản giữa câu phân định thì người còn lại nhận đất', () => {
    pickAll(engine, { [lander.id]: 3, [others[0].id]: 0, [others[1].id]: 3 });
    const right = rightIndex(engine, 3);
    engine.submitQuizAnswer(lander.id, 3, right);
    engine.submitQuizAnswer(others[1].id, 3, right);
    engine.submitQuizAnswer(lander.id, 3, wrongIndex(engine, 3));
    engine._declareBankruptForPlayer(others[1], null);
    assert.equal(engine.quiz, null);
    assert.equal(engine.ownership.ha_noi.ownerId, lander.id);
  });
});

describe('Chế độ Học mà chơi: giảm tiền tham quan và tiền thẻ', () => {
  function landOnOwned(stage) {
    const engine = startQuizGame();
    const owner = engine.players.find((p) => p.id !== engine.getCurrentPlayer().id);
    engine.ownership.ha_noi = { ownerId: owner.id, stage, mortgaged: false, invested: 0 };
    const payer = landOn(engine, 'ha_noi');
    return { engine, owner, payer, toll: engine.pendingPayment.amount };
  }

  it('đúng 2 sao giảm 50 Xu, chủ đất vẫn nhận đủ', () => {
    const { engine, owner, payer, toll } = landOnOwned(3);
    assert.ok(toll > 50, 'ô thử nghiệm phải có phí lớn hơn 50 Xu');
    engine.submitQuizAnswer(payer.id, 2, rightIndex(engine, 2));
    assert.equal(engine.pendingPayment.amount, toll - 50);
    engine.confirmPendingPayment(payer.id);
    assert.equal(owner.money, 400 + toll);
    if (!payer.bankrupt) assert.equal(payer.money, 400 - (toll - 50));
    assert.equal(lastEvent(engine, 'pay_toll').data.quizDiscount, 50);
  });

  it('giảm không quá số phải nộp', () => {
    const { engine, payer, owner, toll } = landOnOwned(0);
    engine.submitQuizAnswer(payer.id, 3, rightIndex(engine, 3));
    assert.equal(engine.pendingPayment.amount, Math.max(0, toll - 100));
    engine.confirmPendingPayment(payer.id);
    assert.equal(owner.money, 400 + toll);
  });

  it('trả lời sai thì nộp đủ và không được thử lại', () => {
    const { engine, payer, toll } = landOnOwned(0);
    engine.submitQuizAnswer(payer.id, 1, wrongIndex(engine, 1));
    assert.equal(engine.pendingPayment.amount, toll);
    assert.equal(engine.submitQuizAnswer(payer.id, 1, 0).ok, false);
    engine.confirmPendingPayment(payer.id);
    assert.equal(payer.money, 400 - toll);
    assert.notEqual(engine.phase, GAME_PHASES.LAND_RESOLVE);
  });

  for (const card of [...cards.chance, ...cards.chest].filter((c) => quizBank.cards[c.id] && ['money', 'pay_to_pot'].includes(c.action))) {
    it(`thẻ "${card.title}" tính đúng khi trả lời đúng và sai`, () => {
      const deck = cards.chance.includes(card) ? 'chance' : 'chest';
      const { star, direction } = quizBank.cards[card.id];
      const full = card.action === 'pay_to_pot' ? -card.amount : card.amount;
      const value = { 1: 10, 2: 50, 3: 100 }[star];
      for (const isRight of [true, false]) {
        const engine = startQuizGame();
        engine.month = 5; // tháng không có thẻ nào đúng mùa
        const player = engine.getCurrentPlayer();
        player.nodeId = 'ha_noi';
        engine._applyCardAction(player, card, deck);
        assert.equal(engine.phase, GAME_PHASES.QUIZ);
        engine.submitQuizAnswer(player.id, star, isRight ? rightIndex(engine, star) : wrongIndex(engine, star));
        const expected = direction === 'pay'
          ? (isRight ? Math.min(0, full + value) : full)
          : (isRight ? full : full - Math.floor(full / 2));
        assert.equal(player.money - 400, expected);
        assert.equal(lastEvent(engine, 'draw_card').data.delta, expected);
        assert.notEqual(engine.phase, GAME_PHASES.QUIZ);
      }
    });
  }
});

describe('Chế độ Học mà chơi: chọn câu hỏi, hết giờ, lưu phòng', () => {
  it('chỉ lấy câu trong mức lớp đã chọn', () => {
    const engine = startQuizGame({ quizGrade: 6 });
    let checked = 0;
    for (const node of board.nodes.filter((n) => n.type === 'province')) {
      for (const star of [1, 2, 3]) {
        const q = engine._pickQuizQuestion(star, node.id);
        assert.equal(q.star, star);
        assert.ok(q.grade <= 6, `${q.id} là câu lớp ${q.grade}`);
        checked += 1;
      }
    }
    assert.equal(checked, 102);
  });

  it('hết giờ thì người chưa chốt tính là bỏ qua, chưa hết giờ thì từ chối', () => {
    const engine = startQuizGame({ quizSeconds: 60 });
    const lander = landOn(engine, 'ha_noi');
    engine.pickQuizStar(lander.id, 1);
    assert.equal(engine.expireQuiz().ok, false);
    assert.equal(engine.expireQuiz(Date.now() + 62000).ok, true);
    assert.equal(engine.quiz.stage, 'answer', 'hết giờ chọn thì lấy mức đang chọn');
    engine.submitQuizAnswer(lander.id, 1, rightIndex(engine, 1));
    assert.equal(engine.ownership.ha_noi.ownerId, lander.id);
  });

  it('khôi phục từ bản lưu giữ nguyên câu hỏi đang mở và không hỏi lại câu cũ', () => {
    const engine = startQuizGame({ quizSeconds: 90 });
    const lander = landOn(engine, 'ha_noi');
    pickAll(engine, Object.fromEntries(engine.players.map((p) => [p.id, 1])));
    engine.submitQuizAnswer(lander.id, 1, 0);
    const snapshot = JSON.parse(JSON.stringify(engine.exportSnapshot()));
    const restored = createGameEngine(GraphGameEngineCore, board, cards, { ...snapshot.quizSettings, quizBank });
    restored.importSnapshot(snapshot);
    assert.deepEqual(restored.getStatePatch().quiz, engine.getStatePatch().quiz);
    restored.skipRemainingQuizAnswers();
    assert.equal(restored.usedQuizIds.length, 1);
  });

  it('30 ván toàn bot đều chạy đến hết 8 vòng', () => {
    for (let game = 0; game < 30; game++) {
      const engine = createGameEngine(GraphGameEngineCore, board, cards, { quizMode: true, quizBank });
      for (let i = 1; i <= 4; i++) engine.addPlayer(`b${i}`, `Bot ${i}`, { isBot: true });
      engine.startGame();
      let steps = 0;
      while (engine.phase !== GAME_PHASES.GAME_OVER && steps++ < 2000) executeOneBotStepOnEngine(engine);
      assert.equal(engine.phase, GAME_PHASES.GAME_OVER);
      assert.ok(engine.getStatePatch().quizReview);
    }
  });
});

describe('Chế độ Học mà chơi: máy chủ và ván thường', () => {
  before(() => resetMemoryStoreForTests());

  it('ván thường giữ nguyên lớp gốc, vốn 1.500 Xu và từ chối lệnh trả lời', () => {
    const engine = createGameEngine(GraphGameEngineCore, board, cards, {});
    assert.equal(engine.constructor, GraphGameEngineCore);
    assert.equal(engine.addPlayer('p1', 'A').player.money, 1500);
    assert.equal('quiz' in engine.getStatePatch(), false);
    assert.equal(answerQuiz(engine, 'p1', { star: 1, answerIndex: 0 }).ok, false);
    assert.equal(pickQuizStar(engine, 'p1', { star: 1 }).ok, false);
  });

  it('phòng WebSocket bỏ qua ngân hàng câu hỏi do máy khách gửi lên', () => {
    const manager = new RoomManager();
    const res = manager.createRoom('sock1', 'Cô giáo', { quizMode: true, quizBank: { tiles: {} } });
    assert.equal(res.ok, true);
    const room = manager.rooms.get(res.room?.roomCode || res.roomCode);
    assert.ok(room.engine.quizBank.tiles.ha_noi.questions.length >= 12);
    manager.dispose?.();
  });

  it('phòng qua Internet giữ chế độ học sau mỗi lần lưu và nạp lại', async () => {
    const created = await handleAction({ event: 'room:create', payload: { name: 'Cô giáo', options: { quizMode: true, quizGrade: 7, quizSeconds: 90 } } });
    assert.equal(created.ok, true);
    assert.equal(created.fullSync.boardGraph.meta.quizMode.quizGrade, 7);
    const auth = { roomCode: created.roomCode, reconnectToken: created.reconnectToken };
    await handleAction({ event: 'room:add_bot', payload: {}, ...auth });
    const started = await handleAction({ event: 'game:start', payload: {}, ...auth });
    assert.equal(started.ok, true);
    const noPick = await handleAction({ event: 'quiz:pick', payload: { star: 1, lock: true }, ...auth });
    assert.match(noPick.error, /không phải lúc chọn mức sao/);
    const noQuiz = await handleAction({ event: 'quiz:answer', payload: { star: 1, answerIndex: 0 }, ...auth });
    assert.match(noQuiz.error, /không có câu hỏi nào đang mở/);
  });
});
