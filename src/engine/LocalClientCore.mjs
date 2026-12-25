import { GAME_PHASES, GraphGameEngineCore } from './GraphGameEngineCore.mjs';
import { answerQuiz, createGameEngine, pickQuizStar } from './QuizMode.mjs';

const LOCAL_SESSION_KEY = 'monopoly_viet_3d_local_session_v1';
const BOT_NAMES = ['Bot Trạng Tí', 'Bot Cô Ba', 'Bot Lữ Khách', 'Bot Du Hành'];
const CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

function makeLocalRoomCode() {
  let code = '';
  for (let i = 0; i < 4; i++) {
    code += CODE_ALPHABET[Math.floor(Math.random() * CODE_ALPHABET.length)];
  }
  return code;
}

/**
 * Nhiều người chơi chung một máy: ghế nào phải bấm lúc này.
 * Đấu giá thì tới người đang được hỏi giá, câu hỏi thì lần lượt từ người vừa dừng ở ô, còn lại là người tới lượt.
 * Đang chờ bot thì giữ nguyên ghế cũ.
 */
export function seatToAct(patch, seatIds, currentSeat) {
  const pick = (id) => (seatIds.includes(id) ? id : null);
  if (patch.phase === GAME_PHASES.QUIZ && patch.quiz) {
    const order = patch.players.map((p) => p.id);
    const start = Math.max(0, order.indexOf(patch.quiz.playerId));
    const waiting = new Set(patch.quiz.participants.filter((pt) => !pt.done).map((pt) => pt.id));
    const next = [...order.slice(start), ...order.slice(0, start)].find((id) => waiting.has(id) && pick(id));
    return next || currentSeat;
  }
  if (patch.phase === GAME_PHASES.AUCTION && patch.auction) {
    return pick(patch.auction.activeBidders?.[patch.auction.currentBidderIdx]) || currentSeat;
  }
  return pick(patch.currentPlayerId) || currentSeat;
}

/**
 * Client nội bộ chạy trực tiếp GraphGameEngineCore (thuần ES Module, dùng được cả trình duyệt & Node.js),
 * có chế độ waitForPresentation khóa bước Bot cho tới khi hoạt ảnh 3D trình diễn xong hoàn toàn.
 */
export class LocalMonopolyClient {
  constructor(options = {}) {
    this.listeners = new Map();
    this.connected = false;
    this.boardGraphData = null;
    this.cardsData = null;
    this.landmarksLore = null;
    this.quizBank = null;
    this.engine = null;
    this.roomCode = null;
    this.playerId = 'p1';
    this.seatIds = ['p1']; // những người thật ngồi ở máy này
    this.nextPlayerNum = 2;
    this.botTimer = null;
    this.explicitBotDelayMs = typeof options.botStepDelayMs === 'number' ? options.botStepDelayMs : null;
    this.botStepDelayMs = options.botStepDelayMs ?? 460;
    this.waitForPresentation = Boolean(options.waitForPresentation);
    this.presentationBusy = false;
    this.speedMult = 1.0;
    this.lastEmittedEventSeq = 0;
  }

  on(event, fn) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event).add(fn);
  }

  _dispatch(event, payload) {
    const set = this.listeners.get(event);
    if (!set) return;
    for (const fn of set) {
      fn(payload);
    }
  }

  setWaitForPresentation(enabled) {
    this.waitForPresentation = Boolean(enabled);
    if (!this.waitForPresentation) {
      this.presentationBusy = false;
    }
  }

  setSpeedMultiplier(mult = 1.0) {
    this.speedMult = Math.max(0.5, Number(mult) || 1.0);
  }

  notifyPresentationIdle() {
    this.presentationBusy = false;
    this._scheduleBotTurnIfNeeded();
  }

  saveSession() {
    // Chế độ cục bộ không khôi phục phòng WS qua sessionStorage
  }

  loadSession() {
    return null;
  }

  clearSession() {
    this._clearBotTimer();
    this.presentationBusy = false;
    this.lastEmittedEventSeq = 0;
    try {
      sessionStorage.removeItem(LOCAL_SESSION_KEY);
    } catch {
      // ignore
    }
  }

  _clearBotTimer() {
    if (this.botTimer) {
      clearTimeout(this.botTimer);
      this.botTimer = null;
    }
  }

  async connect() {
    if (this.connected && this.boardGraphData && this.cardsData) {
      return;
    }
    const [graphRes, cardsRes, loreRes] = await Promise.all([
      fetch('./data/board_graph.json'),
      fetch('./data/journey_cards.json'),
      fetch('./data/landmarks_lore.json')
    ]);
    if (!graphRes.ok || !cardsRes.ok) {
      throw new Error('Không thể tải dữ liệu bàn cờ và bộ thẻ cho chế độ chơi cục bộ.');
    }
    this.boardGraphData = await graphRes.json();
    this.cardsData = await cardsRes.json();
    this.landmarksLore = loreRes.ok ? await loreRes.json() : { provinces: {}, special: {} };
    this.connected = true;
    this._dispatch('ws:open', { mode: 'local' });
  }

  _emitStatePatch() {
    if (!this.engine) return null;
    const newEvents = [];
    for (const ev of this.engine.events || []) {
      if ((ev.id || 0) > this.lastEmittedEventSeq) {
        this.lastEmittedEventSeq = ev.id;
        newEvents.push(ev);
      }
    }
    for (const ev of newEvents) {
      this._dispatch('turn_event', structuredClone(ev));
    }
    if (this.waitForPresentation && this.engine.phase !== GAME_PHASES.WAITING) {
      this.presentationBusy = true;
    }
    const patch = structuredClone(this.engine.getStatePatch());
    if (this.seatIds.length > 1) {
      this.playerId = seatToAct(patch, this.seatIds, this.playerId);
      patch.seatId = this.playerId;
    }
    this._dispatch('state_patch', patch);
    return patch;
  }

  _shouldBotActNow() {
    const engine = this.engine;
    if (!engine || engine.phase === GAME_PHASES.WAITING || engine.phase === GAME_PHASES.GAME_OVER) {
      return false;
    }
    if (engine.pendingTrade) {
      const target = engine.getPlayer(engine.pendingTrade.toId);
      if (target?.isBot) return true;
    }
    if (engine.phase === GAME_PHASES.QUIZ) {
      return Boolean(engine.hasPendingBotQuiz?.());
    }
    if (engine.phase === GAME_PHASES.AUCTION) {
      const bidder = engine.getPlayer(engine.getCurrentAuctionBidderId());
      return Boolean(bidder?.isBot);
    }
    const current = engine.getCurrentPlayer();
    return Boolean(current?.isBot);
  }

  _scheduleBotTurnIfNeeded() {
    if (!this._shouldBotActNow()) return;
    if (this.waitForPresentation && this.presentationBusy) return;
    if (this.botTimer) return;
    const spd = Math.max(0.5, this.speedMult);
    const delayMs = this.explicitBotDelayMs !== null
      ? this.explicitBotDelayMs
      : this.waitForPresentation
        ? this.engine?.phase === GAME_PHASES.AUCTION
          ? Math.max(950, Math.round(1650 / spd))
          : Math.max(180, Math.round(420 / spd))
        : this.botStepDelayMs;
    this.botTimer = setTimeout(() => {
      this.botTimer = null;
      this._executeOneBotStep();
    }, delayMs);
  }

  _evaluateBotTradeOffer(trade, bot) {
    const engine = this.engine;
    const calcSideValue = (money, nodes, cards) => {
      let val = Number(money || 0);
      for (const nid of nodes || []) {
        const n = engine.board.getNode(nid);
        const st = engine.ownership[nid];
        val += (n?.price || 100) * (st?.mortgaged ? 0.55 : 1.0);
      }
      val += (cards?.length || 0) * 65;
      return val;
    };
    const gainVal = calcSideValue(trade.offerMoney, trade.offerNodes, trade.offerCards);
    const giveVal = calcSideValue(trade.requestMoney, trade.requestNodes, trade.requestCards);
    return gainVal >= giveVal * 0.92 && bot.money >= (trade.requestMoney || 0);
  }

  _executeOneBotStep() {
    const engine = this.engine;
    if (!this._shouldBotActNow()) return;

    if (engine.pendingTrade) {
      const receiver = engine.getPlayer(engine.pendingTrade.toId);
      if (receiver?.isBot) {
        const accept = this._evaluateBotTradeOffer(engine.pendingTrade, receiver);
        engine.respondTrade(receiver.id, accept);
        this._emitStatePatch();
        this._scheduleBotTurnIfNeeded();
        return;
      }
    }

    if (engine.phase === GAME_PHASES.QUIZ) {
      engine.runBotQuizAnswers();
      this._emitStatePatch();
      this._scheduleBotTurnIfNeeded();
      return;
    }

    if (engine.phase === GAME_PHASES.AUCTION) {
      const bidder = engine.getPlayer(engine.getCurrentAuctionBidderId());
      if (bidder?.isBot) {
        const node = engine.board.getNode(engine.auction.nodeId);
        const maxBid = Math.round((node?.price || 100) * (engine.auction.isBankruptSale ? 0.9 : 0.85));
        const nextBid = engine.auction.highestBidderId
          ? engine.auction.currentBid + engine.auction.minIncrement
          : (engine.auction.startPrice || engine.auction.minIncrement);
        if (nextBid <= maxBid && bidder.money >= nextBid + 80) {
          engine.placeBid(bidder.id, nextBid);
        } else {
          engine.passBid(bidder.id);
        }
        this._emitStatePatch();
        this._scheduleBotTurnIfNeeded();
        return;
      }
    }

    const bot = engine.getCurrentPlayer();
    if (!bot || !bot.isBot) return;
    if (engine.useBotHeldCard(bot.id)) {
      this._emitStatePatch();
      this._scheduleBotTurnIfNeeded();
      return;
    }

    if (engine.phase === GAME_PHASES.PAYMENT_DUE) {
      engine.confirmPendingPayment(bot.id);
    } else if (engine.phase === GAME_PHASES.DEBT_RESOLVE) {
      engine.autoResolveDebt(bot.id);
    } else if (engine.phase === GAME_PHASES.PRE_ROLL) {
      if (bot.inJail) {
        if (bot.cards.includes('get_out_of_jail_free')) {
          engine.useJailFreeCard(bot.id);
        } else if (bot.money >= 260) {
          engine.payJailBail(bot.id);
        } else {
          engine.rollAndMove(bot.id);
        }
      } else {
        engine.rollAndMove(bot.id);
      }
    } else if (engine.phase === GAME_PHASES.JUNCTION_CHOICE) {
      const optId = engine.pendingBranches[0]?.id;
      engine.chooseBranch(bot.id, optId);
    } else if (engine.phase === GAME_PHASES.CARD_PICK) {
      const count = engine.pendingCardPick?.optionsCount || 5;
      engine.pickPendingCard(bot.id, Math.floor(Math.random() * count));
    } else if (engine.phase === GAME_PHASES.LAND_RESOLVE) {
      const node = engine.board.getNode(bot.nodeId);
      const st = engine.ownership[node.id];
      if (!st) {
        if (bot.money >= (node.price || 0) + 60) {
          engine.buyCurrentNode(bot.id);
        } else {
          engine.declineBuyAndStartAuction(bot.id);
        }
      } else if (st.ownerId === bot.id && node.type === 'province' && st.stage < 3 && !st.mortgaged) {
        const upRes = engine.upgradeCurrentNode(bot.id);
        if (!upRes.ok) engine.endTurn(bot.id);
      } else if (st.ownerId !== bot.id && node.type === 'province' && st.stage < 3 && bot.money >= 900) {
        const tkRes = engine.takeoverCurrentNode(bot.id);
        if (!tkRes.ok) engine.endTurn(bot.id);
      } else {
        engine.endTurn(bot.id);
      }
    } else if (engine.phase === GAME_PHASES.AIRPORT_CHOICE) {
      engine.endTurn(bot.id);
    } else if (engine.phase === GAME_PHASES.REMOTE_UPGRADE) {
      const maxRemote = bot.remoteUpgradeMaxStage || engine.eco.remoteUpgradeMaxStageOnGo || 1;
      const candidate = engine.board
        .getNodesByType('province')
        .find((n) => {
          const st = engine.ownership[n.id];
          return st && st.ownerId === bot.id && !st.mortgaged && st.stage < maxRemote;
        });
      if (candidate) {
        const res = engine.remoteUpgradeProvince(bot.id, candidate.id);
        if (!res.ok) engine.endTurn(bot.id);
      } else {
        engine.endTurn(bot.id);
      }
    } else if (engine.phase === GAME_PHASES.TURN_END) {
      engine.endTurn(bot.id);
    }

    this._emitStatePatch();
    this._scheduleBotTurnIfNeeded();
  }

  _runEngineAction(executor) {
    if (!this.engine) {
      return { ok: false, error: 'Chưa tạo phòng chơi cục bộ.' };
    }
    const res = executor(this.engine, this.playerId);
    if (!res.ok) {
      return res;
    }
    const statePatch = this._emitStatePatch();
    this._scheduleBotTurnIfNeeded();
    return { ...structuredClone(res), statePatch };
  }

  /** Ở phòng chờ, một máy sửa tên và nhân vật cho mọi ghế của mình. */
  _seatOf(payload, pid) {
    return this.seatIds.includes(payload.seatId) ? payload.seatId : pid;
  }

  async emit(event, payload = {}) {
    if (!this.connected) {
      await this.connect();
    }

    if (event === 'room:create') {
      this._clearBotTimer();
      this.presentationBusy = false;
      this.lastEmittedEventSeq = 0;
      this.roomCode = makeLocalRoomCode();
      this.playerId = 'p1';
      this.seatIds = ['p1'];
      this.nextPlayerNum = 2;
      if (payload.options?.quizMode && !this.quizBank) {
        const bankRes = await fetch('./data/quiz_bank.json');
        if (!bankRes.ok) return { ok: false, error: 'Không thể tải ngân hàng câu hỏi.' };
        this.quizBank = await bankRes.json();
      }
      this.engine = createGameEngine(GraphGameEngineCore, this.boardGraphData, this.cardsData, {
        landmarksLore: this.landmarksLore,
        confirmPaymentBeforeDeduct: true,
        auctionBankruptProperties: true,
        ...(payload.options || {}),
        ...(payload.options?.quizMode ? { quizBank: this.quizBank } : {})
      });
      const addRes = this.engine.addPlayer(this.playerId, payload.name || 'Người chơi 1', { characterId: payload.characterId });
      if (!addRes.ok) return addRes;
      for (const seat of payload.extraSeats || []) {
        const pid = `p${this.nextPlayerNum}`;
        const seatRes = this.engine.addPlayer(pid, seat.name || `Người chơi ${this.nextPlayerNum}`, { characterId: seat.characterId });
        if (!seatRes.ok) return seatRes;
        this.seatIds.push(pid);
        this.nextPlayerNum += 1;
      }
      this.lastEmittedEventSeq = this.engine.eventSeq || 0;
      return {
        ok: true,
        roomCode: this.roomCode,
        playerId: this.playerId,
        seatIds: [...this.seatIds],
        reconnectToken: 'local-mode',
        fullSync: structuredClone(this.engine.getFullSync())
      };
    }

    if (event === 'room:join' || event === 'room:reconnect') {
      return {
        ok: false,
        error: 'Đang chơi trên máy này nên không vào phòng bằng mã được. Muốn mỗi người một máy, hãy mở lại trang khi có mạng.'
      };
    }

    if (event === 'room:add_bot') {
      if (!this.engine) return { ok: false, error: 'Chưa tạo phòng.' };
      const botIdx = this.engine.players.filter((p) => p.isBot).length;
      const botName = BOT_NAMES[botIdx % BOT_NAMES.length];
      const pid = `p${this.nextPlayerNum}`;
      const res = this.engine.addPlayer(pid, botName, { isBot: true });
      if (!res.ok) return res;
      this.nextPlayerNum += 1;
      const statePatch = this._emitStatePatch();
      return {
        ok: true,
        roomCode: this.roomCode,
        playerId: pid,
        botName,
        statePatch
      };
    }

    if (event === 'player:character') {
      return this._runEngineAction((engine, pid) => engine.setPlayerCharacter(this._seatOf(payload, pid), payload.characterId));
    }
    if (event === 'player:rename') {
      return this._runEngineAction((engine, pid) => engine.setPlayerName(this._seatOf(payload, pid), payload.name));
    }
    if (event === 'game:start') {
      return this._runEngineAction((engine) => engine.startGame());
    }
    if (event === 'turn:use_card') {
      return this._runEngineAction((engine, pid) =>
        engine.useJourneyCard(pid, payload.cardId, payload.params || {})
      );
    }
    if (event === 'jail:pay_bail') {
      return this._runEngineAction((engine, pid) => engine.payJailBail(pid));
    }
    if (event === 'jail:use_card') {
      return this._runEngineAction((engine, pid) => engine.useJailFreeCard(pid));
    }
    if (event === 'turn:roll') {
      return this._runEngineAction((engine, pid) => engine.rollAndMove(pid));
    }
    if (event === 'turn:choose_branch') {
      return this._runEngineAction((engine, pid) => engine.chooseBranch(pid, payload.nextNodeId));
    }
    if (event === 'turn:pick_card') {
      return this._runEngineAction((engine, pid) =>
        engine.pickPendingCard(pid, payload.slotIndex ?? 0)
      );
    }
    if (event === 'turn:pay_fee') {
      return this._runEngineAction((engine, pid) => engine.confirmPendingPayment(pid));
    }
    if (event === 'quiz:pick') {
      return this._runEngineAction((engine, pid) => pickQuizStar(engine, pid, payload));
    }
    if (event === 'quiz:answer') {
      return this._runEngineAction((engine, pid) => answerQuiz(engine, pid, payload));
    }
    if (event === 'turn:buy') {
      return this._runEngineAction((engine, pid) => engine.buyCurrentNode(pid));
    }
    if (event === 'turn:decline_buy') {
      return this._runEngineAction((engine, pid) => engine.declineBuyAndStartAuction(pid));
    }
    if (event === 'auction:bid') {
      return this._runEngineAction((engine, pid) => engine.placeBid(pid, payload.amount));
    }
    if (event === 'auction:pass') {
      return this._runEngineAction((engine, pid) => engine.passBid(pid));
    }
    if (event === 'turn:upgrade') {
      return this._runEngineAction((engine, pid) => engine.upgradeCurrentNode(pid));
    }
    if (event === 'turn:takeover') {
      return this._runEngineAction((engine, pid) => engine.takeoverCurrentNode(pid));
    }
    if (event === 'property:mortgage') {
      return this._runEngineAction((engine, pid) => engine.mortgageProperty(pid, payload.nodeId));
    }
    if (event === 'property:unmortgage') {
      return this._runEngineAction((engine, pid) => engine.unmortgageProperty(pid, payload.nodeId));
    }
    if (event === 'property:sell_landmark') {
      return this._runEngineAction((engine, pid) => engine.sellLandmark(pid, payload.nodeId));
    }
    if (event === 'trade:propose') {
      return this._runEngineAction((engine, pid) =>
        engine.proposeTrade(pid, payload.toId, payload)
      );
    }
    if (event === 'trade:respond') {
      return this._runEngineAction((engine, pid) =>
        engine.respondTrade(pid, Boolean(payload.accept))
      );
    }
    if (event === 'trade:cancel') {
      return this._runEngineAction((engine, pid) => engine.cancelTrade(pid));
    }
    if (event === 'turn:fly') {
      return this._runEngineAction((engine, pid) => engine.flyFromAirport(pid, payload.targetAirportId));
    }
    if (event === 'turn:remote_upgrade') {
      return this._runEngineAction((engine, pid) => engine.remoteUpgradeProvince(pid, payload.nodeId));
    }
    if (event === 'turn:declare_bankruptcy') {
      return this._runEngineAction((engine, pid) => engine.declareBankruptcy(pid));
    }
    if (event === 'turn:end') {
      return this._runEngineAction((engine, pid) => engine.endTurn(pid));
    }

    return { ok: false, error: `Lệnh chưa được hỗ trợ ở chế độ cục bộ: ${event}` };
  }
}
