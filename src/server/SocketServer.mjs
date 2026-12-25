import { GAME_PHASES } from '../engine/GraphGameEngine.mjs';
import { answerQuiz, expireQuiz, pickQuizStar } from '../engine/QuizMode.mjs';
import { RoomManager } from './RoomManager.mjs';

/**
 * Tầng giao tiếp Socket / WebSocket tách biệt hoàn toàn khỏi GraphGameEngine (v4.0).
 * Hỗ trợ đầy đủ Đấu giá (AUCTION), Giao dịch (TRADE), Thế chấp (MORTGAGE), Bến Phà Chờ Gió & Bot AI thông minh.
 */
export class SocketServer {
  constructor(io, roomManager = new RoomManager(), options = {}) {
    this.io = io;
    this.roomManager = roomManager;
    this.autoRunBots = options.autoRunBots !== false;
    this.dynamicBotPacing = typeof options.botStepDelayMs !== 'number';
    this.botStepDelayMs = typeof options.botStepDelayMs === 'number' ? options.botStepDelayMs : 1600;
    this._botTimers = new Map();
    this._roomNextBotDelay = new Map();
  }

  attach() {
    this.io.on('connection', (socket) => {
      this._bindSocketEvents(socket);
    });
  }

  dispose() {
    for (const timer of this._botTimers.values()) {
      clearTimeout(timer);
    }
    this._botTimers.clear();
  }

  _reply(socket, ack, errorEventPayload, responsePayload) {
    if (typeof ack === 'function') {
      ack(responsePayload);
    }
    if (errorEventPayload) {
      socket.emit('action_error', errorEventPayload);
    }
  }

  _broadcastRoomPatch(room, prevEventSeq = 0) {
    const newEvents = [];
    for (const ev of room.engine.events) {
      if (ev.id > prevEventSeq) {
        newEvents.push(ev);
        this.io.to(room.roomCode).emit('turn_event', ev);
      }
    }

    if (this.dynamicBotPacing) {
      let nextDelay = 1400;
      const hasRollOrFly = newEvents.some((e) =>
        ['roll', 'jail_break_roll', 'jail_forced_bail', 'jail_stay', 'airport_fly'].includes(e.type)
      );
      const hasQuizResult = newEvents.some((e) => e.type === 'quiz_result');
      const hasCard = newEvents.some((e) => e.type === 'draw_card');
      const hasAuction = room.engine.phase === GAME_PHASES.AUCTION || newEvents.some((e) => e.type?.startsWith('auction_'));
      const hasMajor = newEvents.some((e) =>
        ['buy', 'upgrade', 'remote_upgrade', 'takeover', 'go_to_jail', 'bankrupt', 'trade_completed'].includes(e.type)
      );
      if (hasRollOrFly) nextDelay = 4200;
      else if (hasQuizResult) nextDelay = 6000;
      else if (hasCard) nextDelay = 3000;
      else if (hasAuction) nextDelay = 1850;
      else if (hasMajor) nextDelay = 1800;
      this._roomNextBotDelay.set(room.roomCode, nextDelay);
    }

    const patch = room.engine.getStatePatch();
    this.io.to(room.roomCode).emit('state_patch', patch);
  }

  _shouldBotActNow(engine) {
    if (engine.phase === GAME_PHASES.GAME_OVER || engine.phase === GAME_PHASES.WAITING) {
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

  _scheduleBotTurnIfNeeded(room) {
    if (!this.autoRunBots) return;
    if (!this._shouldBotActNow(room.engine)) return;
    if (this._botTimers.has(room.roomCode)) return;

    const delayMs = this.dynamicBotPacing
      ? (this._roomNextBotDelay.get(room.roomCode) ?? this.botStepDelayMs)
      : this.botStepDelayMs;

    const timer = setTimeout(() => {
      this._botTimers.delete(room.roomCode);
      this._executeOneBotStep(room);
    }, delayMs);
    this._botTimers.set(room.roomCode, timer);
  }

  _evaluateBotTradeOffer(engine, trade, bot) {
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

  _executeOneBotStep(room) {
    const engine = room.engine;
    if (!this._shouldBotActNow(engine)) return;

    const prevEventSeq = engine.eventSeq;

    // 1. Bot nhận được đề nghị Giao dịch
    if (engine.pendingTrade) {
      const receiver = engine.getPlayer(engine.pendingTrade.toId);
      if (receiver?.isBot) {
        const accept = this._evaluateBotTradeOffer(engine, engine.pendingTrade, receiver);
        engine.respondTrade(receiver.id, accept);
        this._broadcastRoomPatch(room, prevEventSeq);
        this._scheduleBotTurnIfNeeded(room);
        return;
      }
    }

    // Bot trả lời câu hỏi trong chế độ Học mà chơi
    if (engine.phase === GAME_PHASES.QUIZ) {
      engine.runBotQuizAnswers();
      this._broadcastRoomPatch(room, prevEventSeq);
      this._scheduleBotTurnIfNeeded(room);
      return;
    }

    // 2. Bot đấu giá trong pha AUCTION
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
        this._broadcastRoomPatch(room, prevEventSeq);
        this._scheduleBotTurnIfNeeded(room);
        return;
      }
    }

    const bot = engine.getCurrentPlayer();
    if (!bot || !bot.isBot) return;
    if (engine.useBotHeldCard(bot.id)) {
      this._broadcastRoomPatch(room, prevEventSeq);
      this._scheduleBotTurnIfNeeded(room);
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

    this._broadcastRoomPatch(room, prevEventSeq);
    this._scheduleBotTurnIfNeeded(room);
  }

  _handleRoomActionIntent(socket, ack, executor) {
    const session = this.roomManager.getSessionBySocket(socket.id);
    if (!session) {
      this._reply(
        socket,
        ack,
        { message: 'Bạn chưa tham gia phòng chơi nào.' },
        { ok: false, error: 'Bạn chưa tham gia phòng chơi nào.' }
      );
      return;
    }
    const room = this.roomManager.getRoom(session.roomCode);
    if (!room) {
      this._reply(
        socket,
        ack,
        { message: 'Phòng chơi không tồn tại.' },
        { ok: false, error: 'Phòng chơi không tồn tại.' }
      );
      return;
    }

    const prevEventSeq = room.engine.eventSeq;
    const res = executor(room.engine, session.playerId, room);
    if (!res.ok) {
      this._reply(socket, ack, { message: res.error }, res);
      return;
    }

    this._broadcastRoomPatch(room, prevEventSeq);
    this._reply(socket, ack, null, { ...res, statePatch: room.engine.getStatePatch() });
    this._scheduleBotTurnIfNeeded(room);
  }

  _bindSocketEvents(socket) {
    socket.on('room:create', (payload = {}, ack) => {
      const res = this.roomManager.createRoom(socket.id, payload.name, payload.options || {}, payload.characterId);
      if (!res.ok) {
        this._reply(socket, ack, { message: res.error }, res);
        return;
      }
      socket.join(res.roomCode);
      socket.emit('room:joined', res);
      this._reply(socket, ack, null, res);
    });

    socket.on('room:join', (payload = {}, ack) => {
      const res = this.roomManager.joinRoom(payload.roomCode, socket.id, payload.name, payload.characterId);
      if (!res.ok) {
        this._reply(socket, ack, { message: res.error }, res);
        return;
      }
      socket.join(res.roomCode);
      socket.emit('room:joined', res);
      const room = this.roomManager.getRoom(res.roomCode);
      this._broadcastRoomPatch(room, Math.max(0, room.engine.eventSeq - 1));
      this._reply(socket, ack, null, res);
    });

    socket.on('room:add_bot', (_payload = {}, ack) => {
      const session = this.roomManager.getSessionBySocket(socket.id);
      if (!session) {
        this._reply(socket, ack, { message: 'Bạn chưa tham gia phòng nào.' }, { ok: false, error: 'Bạn chưa tham gia phòng nào.' });
        return;
      }
      const room = this.roomManager.getRoom(session.roomCode);
      const prevEventSeq = room ? room.engine.eventSeq : 0;
      const res = this.roomManager.addBotPlayer(session.roomCode, session.playerId);
      if (!res.ok) {
        this._reply(socket, ack, { message: res.error }, res);
        return;
      }
      this._broadcastRoomPatch(room, prevEventSeq);
      this._reply(socket, ack, null, res);
    });

    socket.on('room:reconnect', (payload = {}, ack) => {
      const res = this.roomManager.reconnectPlayer(
        payload.roomCode,
        payload.reconnectToken,
        socket.id
      );
      if (!res.ok) {
        this._reply(socket, ack, { message: res.error }, res);
        return;
      }
      socket.join(res.roomCode);
      socket.emit('room:reconnected', res);
      const room = this.roomManager.getRoom(res.roomCode);
      this._broadcastRoomPatch(room, room.engine.eventSeq);
      this._reply(socket, ack, null, res);
    });

    socket.on('player:character', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.setPlayerCharacter(playerId, payload.characterId));
    });

    socket.on('player:rename', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId, room) => {
        const res = engine.setPlayerName(playerId, payload.name);
        const session = room.sessions.get(playerId);
        if (res.ok && session) session.name = res.name;
        return res;
      });
    });

    socket.on('game:start', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId, room) => {
        if (room.hostPlayerId !== playerId) {
          return { ok: false, error: 'Chỉ chủ phòng mới có quyền bắt đầu ván cờ.' };
        }
        return engine.startGame();
      });
    });

    socket.on('turn:use_card', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.useJourneyCard(playerId, payload.cardId, payload.params || {})
      );
    });

    socket.on('jail:pay_bail', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.payJailBail(playerId));
    });

    socket.on('jail:use_card', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.useJailFreeCard(playerId));
    });

    socket.on('turn:roll', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.rollAndMove(playerId));
    });

    socket.on('turn:choose_branch', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.chooseBranch(playerId, payload.nextNodeId)
      );
    });

    socket.on('turn:pick_card', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.pickPendingCard(playerId, payload.slotIndex ?? 0)
      );
    });

    socket.on('turn:pay_fee', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.confirmPendingPayment(playerId)
      );
    });

    socket.on('quiz:pick', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => pickQuizStar(engine, playerId, payload));
    });

    socket.on('quiz:answer', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => answerQuiz(engine, playerId, payload));
    });

    socket.on('quiz:expire', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine) => expireQuiz(engine));
    });

    socket.on('turn:buy', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.buyCurrentNode(playerId));
    });

    socket.on('turn:decline_buy', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.declineBuyAndStartAuction(playerId)
      );
    });

    socket.on('auction:bid', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.placeBid(playerId, payload.amount)
      );
    });

    socket.on('auction:pass', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.passBid(playerId));
    });

    socket.on('turn:upgrade', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.upgradeCurrentNode(playerId));
    });

    socket.on('turn:takeover', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.takeoverCurrentNode(playerId));
    });

    socket.on('property:mortgage', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.mortgageProperty(playerId, payload.nodeId)
      );
    });

    socket.on('property:unmortgage', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.unmortgageProperty(playerId, payload.nodeId)
      );
    });

    socket.on('property:sell_landmark', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.sellLandmark(playerId, payload.nodeId)
      );
    });

    socket.on('trade:propose', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.proposeTrade(playerId, payload.toId, payload)
      );
    });

    socket.on('trade:respond', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.respondTrade(playerId, Boolean(payload.accept))
      );
    });

    socket.on('trade:cancel', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.cancelTrade(playerId));
    });

    socket.on('turn:fly', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.flyFromAirport(playerId, payload.targetAirportId)
      );
    });

    socket.on('turn:remote_upgrade', (payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) =>
        engine.remoteUpgradeProvince(playerId, payload.nodeId)
      );
    });

    socket.on('turn:declare_bankruptcy', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.declareBankruptcy(playerId));
    });

    socket.on('turn:end', (_payload = {}, ack) => {
      this._handleRoomActionIntent(socket, ack, (engine, playerId) => engine.endTurn(playerId));
    });

    socket.on('disconnect', () => {
      const info = this.roomManager.handleDisconnect(socket.id);
      if (info) {
        this.io.to(info.roomCode).emit('state_patch', info.statePatch);
      }
    });
  }
}
