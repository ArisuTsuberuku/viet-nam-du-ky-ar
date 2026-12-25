import { GAME_PHASES } from './GraphGameEngineCore.mjs';

/** Đúng câu 1, 2, 3 sao thay được 10, 50, 100 Xu (bằng ba nút tăng giá của phiên đấu giá thường). */
export const QUIZ_STAR_VALUES = Object.freeze({ 1: 10, 2: 50, 3: 100 });
/** Trả lời đúng nhưng người khác được đất thì vẫn có thưởng. */
export const QUIZ_CONSOLATION = 30;

const STARS = [1, 2, 3];
const PROPERTY_TYPES = ['province', 'extreme_point', 'airport'];
const BOT_ACCURACY = { 1: 0.75, 2: 0.55, 3: 0.35 };
const MAX_REVIEW_ITEMS = 12;
const EXPIRE_GRACE_MS = 1500;
/** Hoà ở mức sao cao nhất: tối đa ngần này câu phân định, sau đó xét ai trả lời đúng nhanh hơn. */
export const QUIZ_MAX_TIE_ROUNDS = 3;
/** Chơi qua mạng: thời gian đọc thẻ tư liệu và chọn mức sao. */
const PICK_SECONDS = 60;

/* Kinh tế riêng của chế độ học: đất không tốn Xu nên vốn ít hơn, xây địa danh đắt hơn. */
const QUIZ_ECONOMY = { initialMoney: 400, passGoSalary: 50, upgradeCostMultiplier: 3 };
/** Quà lễ hội nhỏ lại cho hợp vốn 400 Xu của chế độ học. */
const QUIZ_CALENDAR_GIFTS = { festivalVisitGift: 10, passGoGifts: { tet: 15, trung_thu: 10 } };

function formatXu(amount) {
  return `${Math.round(Number(amount) || 0).toLocaleString('vi-VN')} Xu`;
}

export function normalizeQuizSettings(options = {}) {
  const rounds = Math.round(Number(options.quizRounds) || 8);
  const grade = Math.round(Number(options.quizGrade) || 0);
  const seconds = Math.round(Number(options.quizSeconds) || 0);
  return {
    quizMode: true,
    quizRounds: Math.min(24, Math.max(4, rounds)),
    quizGrade: grade >= 6 && grade <= 9 ? grade : 0,
    quizSeconds: seconds > 0 ? Math.min(300, Math.max(20, seconds)) : 0
  };
}

/**
 * Chế độ "Học mà chơi": lớp phủ lên bộ máy luật gốc, ván thường không bị ảnh hưởng.
 * - Ô đất chưa có chủ: cả bàn chọn mức sao (thấy lựa chọn của nhau, đổi được đến khi chốt) rồi cùng trả lời,
 *   đúng câu nhiều sao nhất thì được đất (không tốn Xu). Hoà ở mức cao nhất thì trả lời thêm câu khó hơn 1 sao.
 * - Tiền tham quan và thuế: trả lời đúng thì được trừ theo số sao, chủ đất vẫn nhận đủ.
 * - Thẻ cộng hoặc trừ Xu: trả lời câu hỏi của thẻ trước khi thẻ có hiệu lực.
 * Đáp án chỉ rời khỏi bộ máy trong sự kiện "quiz_result", sau khi đã chốt câu trả lời.
 */
export const withQuizMode = (Base) => class QuizGameEngine extends Base {
  constructor(boardGraphData, cardsData, options = {}) {
    if (!options.quizBank?.tiles) throw new Error('Chế độ Học mà chơi cần có ngân hàng câu hỏi (quizBank).');
    const { quizBank, ...rest } = options;
    super(boardGraphData, cardsData, {
      ...rest,
      confirmPaymentBeforeDeduct: true,
      auctionBankruptProperties: false
    });
    this.quizBank = quizBank;
    this.quizSettings = normalizeQuizSettings(options);
    this.quizQuestionById = new Map();
    for (const tile of Object.values(quizBank.tiles)) for (const q of tile.questions) this.quizQuestionById.set(q.id, q);
    for (const q of quizBank.lessons || []) this.quizQuestionById.set(q.id, q);
    for (const q of Object.values(quizBank.cards || {})) this.quizQuestionById.set(q.id, q);

    this.eco.initialMoney = QUIZ_ECONOMY.initialMoney;
    this.eco.passGoSalary = QUIZ_ECONOMY.passGoSalary;
    this.eco.maxRounds = this.quizSettings.quizRounds;
    if (this.meta.yearCalendar) Object.assign(this.meta.yearCalendar.rules, structuredClone(QUIZ_CALENDAR_GIFTS));
    for (const node of this.board.getAllNodes()) {
      for (const stage of node.stages || []) stage.upgradeCost *= QUIZ_ECONOMY.upgradeCostMultiplier;
    }
    this.meta.quizMode = { ...this.quizSettings, starValues: QUIZ_STAR_VALUES, consolation: QUIZ_CONSOLATION };
  }

  resetGame() {
    super.resetGame();
    this.quiz = null;
    this.quizSeq = 0;
    this.quizStats = {};
    this.usedQuizIds = [];
  }

  // ==========================================================================
  // CHỌN CÂU HỎI
  // ==========================================================================

  /** Ưu tiên câu chưa dùng của chính ô đất, rồi câu theo bài có liên quan, rồi câu theo bài bất kì. */
  _pickQuizQuestion(star, nodeId, preferFacts = false) {
    const grade = this.quizSettings.quizGrade;
    const used = new Set(this.usedQuizIds);
    const fits = (q) => q.star === star && (!grade || q.grade <= grade);
    const own = this.quizBank.tiles[nodeId]?.questions || [];
    const lessons = this.quizBank.lessons || [];
    const pools = [
      preferFacts ? own.filter((q) => fits(q) && q.basedOnFacts) : [],
      own.filter(fits),
      lessons.filter((q) => fits(q) && (q.relatedNodes || []).includes(nodeId)),
      lessons.filter(fits),
      own.filter((q) => q.star === star)
    ];
    for (const pool of pools) {
      const fresh = pool.filter((q) => !used.has(q.id));
      if (fresh.length) return fresh[Math.floor(this.rng() * fresh.length)];
    }
    // Đã dùng hết: lấy câu lâu chưa gặp nhất.
    const fallback = pools.find((pool) => pool.length) || lessons.filter((q) => q.star === star);
    return fallback.slice().sort((a, b) => this.usedQuizIds.lastIndexOf(a.id) - this.usedQuizIds.lastIndexOf(b.id))[0];
  }

  _openQuiz(kind, player, participantIds, questionIds, extra = {}) {
    this.quizSeq += 1;
    this.quiz = {
      seq: this.quizSeq,
      kind,
      playerId: player.id,
      nodeId: player.nodeId,
      questionIds,
      participants: participantIds,
      answers: {},
      ...extra
    };
    this._startQuizClock();
  }

  _startQuizClock() {
    const { quizSeconds } = this.quizSettings;
    const seconds = this.quiz.stage === 'pick' ? Math.min(PICK_SECONDS, quizSeconds) : quizSeconds;
    this.quiz.openedAt = Date.now();
    this.quiz.deadlineAt = seconds ? this.quiz.openedAt + seconds * 1000 : 0;
  }

  _pickThreeStars(nodeId, preferFactsForEasy) {
    return Object.fromEntries(STARS.map((star) => [star, this._pickQuizQuestion(star, nodeId, preferFactsForEasy && star === 1).id]));
  }

  // ==========================================================================
  // MỞ CÂU HỎI: Ô ĐẤT, PHIẾU THANH TOÁN, THẺ
  // ==========================================================================

  _resolveLanding(player, cardDepth = 0) {
    super._resolveLanding(player, cardDepth);
    // Thẻ dịch chuyển gọi lại hàm này: lượt gọi trong đã mở câu hỏi thì lượt ngoài thôi.
    if (this.quiz) return;
    const node = this.board.getNode(player.nodeId);
    if (this.phase === GAME_PHASES.LAND_RESOLVE && PROPERTY_TYPES.includes(node.type)) {
      const st = this.ownership[node.id];
      if (!st) {
        const alive = this.players.filter((p) => !p.bankrupt).map((p) => p.id);
        this._openQuiz('land', player, alive, this._pickThreeStars(node.id, true), { stage: 'pick', picks: {} });
        this.phase = GAME_PHASES.QUIZ;
        this._pushEvent(`Cả bàn trả lời câu hỏi để giành "${node.name}"!`, 'quiz_start', { playerId: player.id, nodeId: node.id });
      }
      return;
    }
    if (this.phase === GAME_PHASES.PAYMENT_DUE && this.pendingPayment?.amount > 0) {
      // Không có mua đứt trong chế độ học.
      this.pendingPayment.canTakeoverAfter = false;
      this._openQuiz('payment', player, [player.id], this._pickThreeStars(node.id, false));
    }
  }

  _applyCardAction(player, card, deckType = 'chance', cardDepth = 0, chosenSlot = null) {
    const question = this.quizBank.cards?.[card.id];
    if (!question) {
      super._applyCardAction(player, card, deckType, cardDepth, chosenSlot);
      return;
    }
    this._openQuiz('card', player, [player.id], { [question.star]: question.id }, {
      card: { id: card.id, title: card.title, desc: card.desc, deck: deckType, depth: cardDepth, slot: chosenSlot, direction: question.direction }
    });
    this.phase = GAME_PHASES.QUIZ;
  }

  // ==========================================================================
  // TRẢ LỜI
  // ==========================================================================

  /**
   * Chọn mức sao trước khi vào câu hỏi giành đất. Cả bàn thấy lựa chọn của nhau.
   * Chưa chốt thì đổi thoải mái; mọi người chốt xong thì câu hỏi mới mở. star = 0 kèm lock nghĩa là bỏ qua.
   */
  pickQuizStar(playerId, star, lock = false) {
    const quiz = this.quiz;
    if (quiz?.stage !== 'pick') return { ok: false, error: 'Hiện không phải lúc chọn mức sao.' };
    if (!quiz.participants.includes(playerId)) return { ok: false, error: 'Lượt hỏi này không dành cho bạn.' };
    if (quiz.picks[playerId]?.locked) return { ok: false, error: 'Bạn đã chốt mức sao rồi.' };
    const chosenStar = Math.round(Number(star) || 0);
    if (chosenStar !== 0 && !quiz.questionIds[chosenStar]) return { ok: false, error: 'Mức sao không hợp lệ.' };
    quiz.picks[playerId] = { star: chosenStar, locked: Boolean(lock) };
    this._openAnswersIfAllLocked();
    return { ok: true, phase: this.phase };
  }

  _openAnswersIfAllLocked() {
    const quiz = this.quiz;
    if (!quiz.participants.every((id) => quiz.picks[id]?.locked)) return;
    this.quizSeq += 1;
    quiz.seq = this.quizSeq;
    quiz.stage = 'answer';
    for (const id of quiz.participants) {
      if (!quiz.picks[id].star) quiz.answers[id] = { star: 0, answerIndex: null, correct: false };
    }
    this._startQuizClock();
    this._settleIfAllAnswered();
  }

  _settleIfAllAnswered() {
    const quiz = this.quiz;
    if (quiz.participants.every((id) => quiz.answers[id])) this._settleQuiz();
  }

  /**
   * star = 0 nghĩa là bỏ qua. Mỗi người chỉ trả lời một lần cho một lượt hỏi.
   * elapsedMs do máy người chơi đo từ lúc thấy câu hỏi (mạng chậm không bị thiệt), chỉ dùng khi hoà đến câu cuối.
   */
  submitQuizAnswer(playerId, star, answerIndex, elapsedMs = null) {
    const quiz = this.quiz;
    if (!quiz) return { ok: false, error: 'Hiện không có câu hỏi nào đang mở.' };
    if (!quiz.participants.includes(playerId)) return { ok: false, error: 'Lượt hỏi này không dành cho bạn.' };
    if (quiz.stage === 'pick') return { ok: false, error: 'Hãy chốt mức sao trước.' };
    if (quiz.answers[playerId]) return { ok: false, error: 'Bạn đã chốt câu trả lời rồi.' };
    const chosenStar = Math.round(Number(star) || 0);
    if (chosenStar !== 0) {
      const question = this.quizQuestionById.get(quiz.questionIds[chosenStar]);
      if (!question) return { ok: false, error: 'Mức sao không hợp lệ.' };
      if (quiz.picks && quiz.picks[playerId]?.star !== chosenStar) return { ok: false, error: 'Bạn đã chốt mức sao khác.' };
      const index = Number(answerIndex);
      if (!Number.isInteger(index) || index < 0 || index >= question.options.length) {
        return { ok: false, error: 'Hãy chọn một phương án.' };
      }
      quiz.answers[playerId] = {
        star: chosenStar,
        answerIndex: index,
        correct: index === question.answerIndex,
        elapsedMs: this._answerTimeMs(quiz, playerId, elapsedMs)
      };
    } else {
      quiz.answers[playerId] = { star: 0, answerIndex: null, correct: false };
    }
    this._settleIfAllAnswered();
    return { ok: true, phase: this.phase };
  }

  _answerTimeMs(quiz, playerId, measuredMs) {
    // Bot trả lời ngay khi tới lượt chạy nên dùng thời gian suy nghĩ giả định 6 đến 20 giây.
    if (this.getPlayer(playerId)?.isBot) return 6000 + Math.floor(this.rng() * 14000);
    const sinceOpen = Math.max(0, Date.now() - (quiz.openedAt || 0));
    const measured = measuredMs === null ? NaN : Number(measuredMs);
    return Math.round(Number.isFinite(measured) ? Math.min(sinceOpen, Math.max(0, measured)) : sinceOpen);
  }

  /** Hết giờ: ai chưa chốt thì tính là bỏ qua (đang chọn mức sao thì chốt luôn mức đang chọn). Mọi máy đều có quyền báo hết giờ, bộ máy tự kiểm tra lại. */
  expireQuiz(now = Date.now()) {
    const quiz = this.quiz;
    if (!quiz) return { ok: false, error: 'Hiện không có câu hỏi nào đang mở.' };
    if (!quiz.deadlineAt || now < quiz.deadlineAt + EXPIRE_GRACE_MS) return { ok: false, error: 'Chưa hết giờ trả lời.' };
    this.skipRemainingQuizAnswers();
    return { ok: true, phase: this.phase };
  }

  skipRemainingQuizAnswers() {
    const quiz = this.quiz;
    if (!quiz) return;
    if (quiz.stage === 'pick') {
      for (const id of quiz.participants) quiz.picks[id] = { star: quiz.picks[id]?.star || 0, locked: true };
      this._openAnswersIfAllLocked();
      return;
    }
    for (const id of quiz.participants) {
      if (!quiz.answers[id]) quiz.answers[id] = { star: 0, answerIndex: null, correct: false };
    }
    this._settleQuiz();
  }

  hasPendingBotQuiz() {
    const quiz = this.quiz;
    if (!quiz) return false;
    const isDone = (id) => (quiz.stage === 'pick' ? quiz.picks[id]?.locked : quiz.answers[id]);
    return quiz.participants.some((id) => !isDone(id) && this.getPlayer(id)?.isBot);
  }

  runBotQuizAnswers() {
    const quiz = this.quiz;
    if (!quiz) return;
    if (quiz.stage === 'pick') {
      for (const id of quiz.participants) {
        if (!this.getPlayer(id)?.isBot || quiz.picks[id]?.locked) continue;
        const roll = this.rng();
        this.pickQuizStar(id, roll < 0.4 ? 1 : roll < 0.75 ? 2 : 3, true);
      }
      return;
    }
    for (const id of quiz.participants) {
      if (this.quiz !== quiz) return;
      if (quiz.answers[id] || !this.getPlayer(id)?.isBot) continue;
      const stars = Object.keys(quiz.questionIds).map(Number);
      let star = stars[0];
      if (quiz.kind === 'payment') {
        const amount = this.pendingPayment?.amount || 0;
        star = amount <= QUIZ_STAR_VALUES[1] ? 1 : amount <= QUIZ_STAR_VALUES[2] ? 2 : 3;
      } else if (quiz.picks) {
        star = quiz.picks[id].star;
      }
      const question = this.quizQuestionById.get(quiz.questionIds[star]);
      const wrong = question.options.map((_, i) => i).filter((i) => i !== question.answerIndex);
      const answerIndex = this.rng() < BOT_ACCURACY[star] ? question.answerIndex : wrong[Math.floor(this.rng() * wrong.length)];
      this.submitQuizAnswer(id, star, answerIndex);
    }
  }

  // ==========================================================================
  // CHỐT KẾT QUẢ
  // ==========================================================================

  _settleQuiz() {
    const quiz = this.quiz;
    this.quiz = null;
    for (const id of quiz.participants) {
      const answer = quiz.answers[id];
      if (!answer?.star) continue;
      const stats = (this.quizStats[id] ||= { answered: 0, correct: 0, wrongIds: [] });
      stats.answered += 1;
      if (answer.correct) stats.correct += 1;
      else stats.wrongIds.push(quiz.questionIds[answer.star]);
    }
    const pickedStars = STARS.filter((star) => Object.values(quiz.answers).some((a) => a.star === star));
    this.usedQuizIds.push(...pickedStars.map((star) => quiz.questionIds[star]));

    if (quiz.kind === 'land') this._settleLandQuiz(quiz, pickedStars);
    else if (quiz.kind === 'payment') this._settlePaymentQuiz(quiz, pickedStars);
    else this._settleCardQuiz(quiz, pickedStars);
  }

  _pushQuizResult(quiz, pickedStars, text, extra = {}) {
    this._pushEvent(text, 'quiz_result', {
      kind: quiz.kind,
      seq: quiz.seq,
      playerId: quiz.playerId,
      nodeId: quiz.nodeId,
      entries: quiz.participants.map((id) => ({ playerId: id, ...quiz.answers[id] })),
      reveals: pickedStars.map((star) => {
        const q = this.quizQuestionById.get(quiz.questionIds[star]);
        return { star, question: q.question, lines: q.lines || [], options: q.options, answerIndex: q.answerIndex, explanation: q.explanation };
      }),
      ...extra
    });
  }

  _settleLandQuiz(quiz, pickedStars) {
    const node = this.board.getNode(quiz.nodeId);
    const alive = quiz.participants.filter((id) => !this.getPlayer(id)?.bankrupt);
    const correctIds = alive.filter((id) => quiz.answers[id].correct);
    const topStar = Math.max(0, ...correctIds.map((id) => quiz.answers[id].star));
    // Câu phân định mà không ai đúng thì cả nhóm đang hoà cùng đi tiếp.
    const contenders = quiz.tie && !correctIds.length ? alive : correctIds.filter((id) => quiz.answers[id].star === topStar);
    const bonusIds = quiz.tie?.bonusIds || correctIds;
    const tieRound = quiz.tie?.round || 0;

    if (contenders.length > 1 && tieRound < QUIZ_MAX_TIE_ROUNDS) {
      this._startTieRound(quiz, pickedStars, contenders, bonusIds);
      return;
    }

    const ownedCount = (id) => Object.values(this.ownership).filter((st) => st.ownerId === id).length;
    const order = this.players.map((p) => p.id);
    const landerIdx = order.indexOf(quiz.playerId);
    const seat = (id) => (order.indexOf(id) - landerIdx + order.length) % order.length;
    // Vẫn hoà sau câu cuối: trả lời đúng nhanh hơn thắng; không ai đúng thì người đáp vào ô, rồi người ít đất hơn, rồi thứ tự lượt.
    const speed = (id) => (quiz.answers[id].correct ? quiz.answers[id].elapsedMs || 0 : 0);
    const isTied = contenders.length > 1;
    const winBySpeed = isTied && correctIds.length > 0;
    contenders.sort((a, b) => speed(a) - speed(b)
      || Number(b === quiz.playerId) - Number(a === quiz.playerId)
      || ownedCount(a) - ownedCount(b)
      || seat(a) - seat(b));
    const winner = this.getPlayer(contenders[0]);
    const bonuses = bonusIds
      .filter((id) => id !== winner?.id && !this.getPlayer(id)?.bankrupt)
      .map((id) => ({ playerId: id, amount: QUIZ_CONSOLATION }));
    for (const bonus of bonuses) this.getPlayer(bonus.playerId).money += bonus.amount;

    let text = `Chưa ai trả lời đúng, "${node.name}" vẫn chưa có chủ.`;
    if (winBySpeed) text = `${winner.name} trả lời đúng nhanh nhất (${(speed(winner.id) / 1000).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} giây) và giành "${node.name}"!`;
    else if (isTied) text = `Chưa ai đúng câu phân định cuối, ${winner.name} được ưu tiên và nhận "${node.name}".`;
    else if (winner && !quiz.answers[winner.id]?.correct) text = `${winner.name} là người duy nhất còn lại và giành "${node.name}"!`;
    else if (winner) text = `${winner.name} trả lời đúng câu ${topStar} sao${quiz.tie ? ' phân định' : ''} và giành "${node.name}"!`;
    this._pushQuizResult(quiz, pickedStars, text, { winnerId: winner?.id || null, bonuses, ...(tieRound ? { tieRound } : {}) });
    if (winner) {
      const stage = node.type === 'province' ? 0 : 1;
      this.ownership[node.id] = { ownerId: winner.id, stage, mortgaged: false, invested: 0 };
      this._pushEvent(`${winner.name} nhận "${node.name}" nhờ kiến thức!`, 'quiz_won', { playerId: winner.id, nodeId: node.id, stage });
      this._checkWinnerAndSet();
    }
    if (this.phase === GAME_PHASES.GAME_OVER) return;
    // Rời pha QUIZ trước để luật gốc quyết định pha kế tiếp (sân bay, nâng cấp từ xa hoặc hết lượt).
    this.phase = GAME_PHASES.LAND_RESOLVE;
    this._transitionAfterAction(this.getCurrentPlayer());
  }

  /** Mở câu phân định cho nhóm đang hoà: khó hơn câu trước 1 sao, đã ở 3 sao thì hỏi câu 3 sao khác. */
  _startTieRound(quiz, pickedStars, contenders, bonusIds) {
    const node = this.board.getNode(quiz.nodeId);
    const prevStar = quiz.tie?.star || Math.max(...contenders.map((id) => quiz.answers[id].star));
    const star = Math.min(3, prevStar + 1);
    const tie = { round: (quiz.tie?.round || 0) + 1, maxRounds: QUIZ_MAX_TIE_ROUNDS, star, bonusIds };
    const names = contenders.map((id) => this.getPlayer(id).name).join(', ');
    this._pushQuizResult(quiz, pickedStars, `${names} hoà nhau, trả lời thêm câu ${star} sao để giành "${node.name}"!`, {
      winnerId: null,
      nextTie: { round: tie.round, maxRounds: tie.maxRounds, star, playerIds: contenders }
    });
    this._openQuiz('land', this.getPlayer(quiz.playerId), contenders, { [star]: this._pickQuizQuestion(star, node.id).id }, { stage: 'answer', nodeId: node.id, tie });
  }

  _settlePaymentQuiz(quiz, pickedStars) {
    const pay = this.pendingPayment;
    const answer = quiz.answers[quiz.playerId];
    if (!pay) return;
    const discount = answer.correct ? Math.min(pay.amount, QUIZ_STAR_VALUES[answer.star]) : 0;
    pay.quizAnswered = true;
    pay.quizDiscount = discount;
    pay.fullAmount = pay.amount;
    pay.amount -= discount;
    if (!answer.star) return;
    const name = this.getPlayer(quiz.playerId)?.name;
    this._pushQuizResult(
      quiz,
      pickedStars,
      discount ? `${name} trả lời đúng, được giảm ${formatXu(discount)}.` : `${name} trả lời chưa đúng, nộp đủ ${formatXu(pay.amount)}.`,
      { discount, remaining: pay.amount }
    );
  }

  _settleCardQuiz(quiz, pickedStars) {
    const player = this.getPlayer(quiz.playerId);
    const deck = quiz.card.deck === 'chest' ? this.cardsData.chest : this.cardsData.chance;
    const card = deck.find((c) => c.id === quiz.card.id);
    const [star] = Object.keys(quiz.questionIds).map(Number);
    const { correct } = quiz.answers[quiz.playerId];
    const isPay = quiz.card.direction === 'pay';
    const outcome = isPay
      ? correct ? `đúng, được giảm đến ${formatXu(QUIZ_STAR_VALUES[star])}` : 'chưa đúng, nộp đủ theo thẻ'
      : correct ? 'đúng, nhận đủ theo thẻ' : 'chưa đúng, nhận một nửa theo thẻ';
    this._pushQuizResult(quiz, pickedStars.length ? pickedStars : [star], `${player.name} trả lời ${outcome}.`, { card: quiz.card });

    // Ứng trước phần được giảm để luật gốc không tính nhầm là hết tiền, sau đó thu lại phần dư.
    const before = player.money;
    const credit = isPay && correct ? QUIZ_STAR_VALUES[star] : 0;
    player.money += credit;
    const eventSeqBefore = this.eventSeq;
    this.phase = GAME_PHASES.LAND_RESOLVE;
    super._applyCardAction(player, card, quiz.card.deck, quiz.card.depth, quiz.card.slot);
    if (player.bankrupt) return;
    const change = player.money - credit - before;
    let adjust = 0;
    if (isPay) adjust = Math.min(credit, Math.max(0, -change)) - credit;
    else if (!correct && change > 0) adjust = -Math.floor(change / 2);
    player.money += adjust;
    const cardEvent = this.events.find((ev) => ev.id > eventSeqBefore && ev.type === 'draw_card');
    if (cardEvent) cardEvent.data.delta = player.money - before;
  }

  // ==========================================================================
  // CÁC LUẬT GỐC ĐỔI KHÁC TRONG CHẾ ĐỘ HỌC
  // ==========================================================================

  /** Phiếu tiền phải trả lời câu hỏi trước rồi mới dùng thẻ giảm hoặc miễn. */
  useJourneyCard(playerId, cardId, params = {}) {
    if (this.quiz?.kind === 'payment') {
      if (!this.getPlayer(playerId)?.isBot) return { ok: false, error: 'Hãy trả lời câu hỏi trước rồi dùng thẻ.' };
      this.runBotQuizAnswers();
    }
    return super.useJourneyCard(playerId, cardId, params);
  }

  confirmPendingPayment(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.PAYMENT_DUE]);
    if (!guard.ok) return guard;
    if (this.quiz?.kind === 'payment') {
      if (guard.player.isBot) this.runBotQuizAnswers();
      this.quiz = null;
    }
    const pay = this.pendingPayment;
    const discount = pay?.quizDiscount || 0;
    const owner = pay?.creditorId ? this.getPlayer(pay.creditorId) : null;
    if (discount && pay.kind === 'toll' && owner && !owner.bankrupt) owner.money += discount;
    if (discount && pay.kind === 'tax') this.festivalPot += discount;
    const eventSeqBefore = this.eventSeq;
    const res = super.confirmPendingPayment(playerId);
    const payEvent = this.events.find((ev) => ev.id > eventSeqBefore && ['pay_toll', 'tax'].includes(ev.type));
    if (payEvent && discount) {
      payEvent.data.quizDiscount = discount;
      payEvent.text += ` Ngân hàng trả thay ${formatXu(discount)} nhờ trả lời đúng.`;
    }
    return res;
  }

  buyCurrentNode() {
    return { ok: false, error: 'Chế độ Học mà chơi không mua đất bằng Xu, hãy trả lời câu hỏi.' };
  }

  declineBuyAndStartAuction() {
    return { ok: false, error: 'Chế độ Học mà chơi không đấu giá bằng Xu, hãy trả lời câu hỏi.' };
  }

  takeoverCurrentNode() {
    return { ok: false, error: 'Chế độ Học mà chơi không có mua đứt.' };
  }

  proposeTrade(fromId, toId, payload = {}) {
    if (this.phase === GAME_PHASES.QUIZ) return { ok: false, error: 'Hãy trả lời câu hỏi trước rồi mới trao đổi.' };
    return super.proposeTrade(fromId, toId, payload);
  }

  /** Người phá sản trả đất lại cho bàn cờ để cả bàn giành lại bằng câu hỏi. */
  _declareBankruptForPlayer(player) {
    super._declareBankruptForPlayer(player, null);
    const quiz = this.quiz;
    if (!quiz) return;
    if (quiz.playerId === player.id || this.phase === GAME_PHASES.GAME_OVER) {
      this.quiz = null;
      return;
    }
    quiz.participants = quiz.participants.filter((id) => id !== player.id);
    delete quiz.answers[player.id];
    if (quiz.stage === 'pick') {
      delete quiz.picks[player.id];
      this._openAnswersIfAllLocked();
    } else {
      this._settleIfAllAnswered();
    }
  }

  _advanceTurnToNextPlayer() {
    this.quiz = null;
    super._advanceTurnToNextPlayer();
  }

  // ==========================================================================
  // ĐỒNG BỘ & LƯU PHÒNG
  // ==========================================================================

  _publicQuiz() {
    const quiz = this.quiz;
    if (!quiz) return null;
    const isPicking = quiz.stage === 'pick';
    const pickedStars = quiz.picks && !isPicking ? new Set(Object.values(quiz.picks).map((pick) => pick.star)) : null;
    return {
      seq: quiz.seq,
      kind: quiz.kind,
      stage: quiz.stage || 'answer',
      playerId: quiz.playerId,
      nodeId: quiz.nodeId,
      facts: this.quizBank.tiles[quiz.nodeId]?.facts || [],
      questions: Object.entries(quiz.questionIds).filter(([star]) => !pickedStars || pickedStars.has(Number(star))).map(([star, id]) => {
        const q = this.quizQuestionById.get(id);
        const brief = { star: Number(star), grade: q.grade, subject: q.subject || null, skill: q.skill || null, type: q.type };
        // Đang chọn mức sao thì chưa gửi nội dung câu hỏi, để không ai xem trước rồi mới chọn.
        return isPicking ? brief : { ...brief, question: q.question, lines: q.lines || [], options: q.options };
      }),
      participants: quiz.participants.map((id) => ({
        id,
        done: Boolean(isPicking ? quiz.picks[id]?.locked : quiz.answers[id]),
        ...(quiz.picks ? { star: quiz.picks[id]?.star || 0 } : {})
      })),
      ...(quiz.tie ? { tie: { round: quiz.tie.round, maxRounds: quiz.tie.maxRounds, star: quiz.tie.star } } : {}),
      ...(quiz.card ? { card: quiz.card } : {}),
      ...(quiz.kind === 'payment' ? { amount: this.pendingPayment?.amount || 0 } : {}),
      ...(quiz.deadlineAt ? { secondsLeft: Math.max(0, Math.ceil((quiz.deadlineAt - Date.now()) / 1000)) } : {})
    };
  }

  getStatePatch() {
    const patch = super.getStatePatch();
    patch.quiz = this._publicQuiz();
    for (const pl of patch.players) {
      const stats = this.quizStats[pl.id];
      pl.quiz = { answered: stats?.answered || 0, correct: stats?.correct || 0 };
    }
    if (this.phase === GAME_PHASES.GAME_OVER) {
      patch.quizReview = Object.fromEntries(this.players.map((p) => [
        p.id,
        [...new Set(this.quizStats[p.id]?.wrongIds || [])].slice(-MAX_REVIEW_ITEMS).map((id) => {
          const q = this.quizQuestionById.get(id);
          return { question: q.question, lines: q.lines || [], answer: q.options[q.answerIndex], explanation: q.explanation };
        })
      ]));
    }
    return patch;
  }

  exportSnapshot() {
    return {
      ...super.exportSnapshot(),
      quizSettings: { ...this.quizSettings },
      quiz: structuredClone(this.quiz),
      quizSeq: this.quizSeq,
      quizStats: structuredClone(this.quizStats),
      usedQuizIds: [...this.usedQuizIds]
    };
  }

  importSnapshot(snap) {
    super.importSnapshot(snap);
    this.quiz = snap.quiz ? structuredClone(snap.quiz) : null;
    this.quizSeq = Number(snap.quizSeq) || 0;
    this.quizStats = structuredClone(snap.quizStats || {});
    this.usedQuizIds = Array.isArray(snap.usedQuizIds) ? [...snap.usedQuizIds] : [];
    return this;
  }
};

/**
 * Tạo bộ máy theo lựa chọn của phòng: ván thường dùng nguyên lớp gốc.
 * Máy chủ truyền loadQuizBank để luôn dùng ngân hàng của mình, không nhận ngân hàng do máy khách gửi lên.
 */
export function createGameEngine(Base, boardGraphData, cardsData, options = {}, loadQuizBank = null) {
  if (!options.quizMode) return new Base(boardGraphData, cardsData, options);
  const quizBank = loadQuizBank ? loadQuizBank() : options.quizBank;
  const QuizEngine = withQuizMode(Base);
  return new QuizEngine(boardGraphData, cardsData, { ...options, quizBank });
}

/** Các cổng nhận lệnh chung cho mọi kiểu kết nối; ván thường trả lỗi thay vì dừng máy chủ. */
export function answerQuiz(engine, playerId, payload = {}) {
  if (!engine.submitQuizAnswer) return { ok: false, error: 'Ván này không có câu hỏi.' };
  return engine.submitQuizAnswer(playerId, payload.star, payload.answerIndex, payload.elapsedMs ?? null);
}

export function pickQuizStar(engine, playerId, payload = {}) {
  if (!engine.pickQuizStar) return { ok: false, error: 'Ván này không có câu hỏi.' };
  return engine.pickQuizStar(playerId, payload.star, payload.lock);
}

export function expireQuiz(engine) {
  if (!engine.expireQuiz) return { ok: false, error: 'Ván này không có câu hỏi.' };
  return engine.expireQuiz();
}
