import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GAME_PHASES, GraphGameEngineCore } from '../engine/GraphGameEngineCore.mjs';
import { answerQuiz, createGameEngine, expireQuiz, pickQuizStar } from '../engine/QuizMode.mjs';
import { getRoomStore, withRoomLock } from './OnlineRoomStore.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const ROOM_CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const ROOM_CODE_PATTERN = /^[A-Z0-9]{4}$/;
const BOT_NAMES = ['Bot Trạng Tí', 'Bot Cô Ba', 'Bot Lữ Khách', 'Bot Tỷ Phú'];

let cachedGameData = null;
let cachedQuizBank = null;

function readDataJson(fileName) {
  const cwdPath = path.join(process.cwd(), 'data', fileName);
  const relPath = path.resolve(__dirname, '../../data', fileName);
  const target = fs.existsSync(cwdPath) ? cwdPath : relPath;
  return JSON.parse(fs.readFileSync(target, 'utf8'));
}

function getGameData() {
  if (!cachedGameData) {
    cachedGameData = {
      boardGraphData: readDataJson('board_graph.json'),
      cardsData: readDataJson('journey_cards.json'),
      landmarksLore: readDataJson('landmarks_lore.json')
    };
  }
  return cachedGameData;
}

/* Ngân hàng câu hỏi khá lớn, chỉ đọc khi có phòng bật chế độ Học mà chơi. */
function getQuizBank() {
  if (!cachedQuizBank) cachedQuizBank = readDataJson('quiz_bank.json');
  return cachedQuizBank;
}

function generateToken() {
  return crypto.randomBytes(12).toString('hex');
}

function randomRoomCode() {
  let code = '';
  const bytes = crypto.randomBytes(4);
  for (let i = 0; i < 4; i++) {
    code += ROOM_CODE_ALPHABET[bytes[i] % ROOM_CODE_ALPHABET.length];
  }
  return code;
}

export function computeShouldBotAct(engine) {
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

function evaluateBotTradeOffer(engine, trade, bot) {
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

export function executeOneBotStepOnEngine(engine) {
  if (!computeShouldBotAct(engine)) return false;

  if (engine.pendingTrade) {
    const receiver = engine.getPlayer(engine.pendingTrade.toId);
    if (receiver?.isBot) {
      const accept = evaluateBotTradeOffer(engine, engine.pendingTrade, receiver);
      engine.respondTrade(receiver.id, accept);
      return true;
    }
  }

  if (engine.phase === GAME_PHASES.QUIZ) {
    engine.runBotQuizAnswers();
    return true;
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
      return true;
    }
  }

  const bot = engine.getCurrentPlayer();
  if (!bot || !bot.isBot) return false;
  if (engine.useBotHeldCard(bot.id)) {
    return true;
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
  return true;
}

function createEngineFromData(options = {}) {
  const { boardGraphData, cardsData, landmarksLore } = getGameData();
  return createGameEngine(GraphGameEngineCore, boardGraphData, cardsData, {
    landmarksLore,
    confirmPaymentBeforeDeduct: true,
    auctionBankruptProperties: true,
    ...options
  }, getQuizBank);
}

const MAX_PERSISTED_EVENTS = 15;
const TTL_ACTIVE_ROOM_SEC = 43200; // 12 giờ
const TTL_FINISHED_ROOM_SEC = 1800; // 30 phút sau khi kết thúc ván

function compactSnapshotForStore(engine) {
  const snap = engine.exportSnapshot();
  if (Array.isArray(snap.events) && snap.events.length > MAX_PERSISTED_EVENTS) {
    snap.events = snap.events.slice(-MAX_PERSISTED_EVENTS);
  }
  return snap;
}

function computeRoomTtlSec(engine) {
  return engine.phase === GAME_PHASES.GAME_OVER ? TTL_FINISHED_ROOM_SEC : TTL_ACTIVE_ROOM_SEC;
}

function restoreEngine(record) {
  const engine = createEngineFromData(record.snapshot?.quizSettings || {});
  engine.importSnapshot(record.snapshot);
  return engine;
}

/** Chỉ nhận các lựa chọn phòng mà sảnh thật sự gửi; trường lạ (số người, dữ liệu địa danh...) bị bỏ qua. */
function sanitizeRoomOptions(raw) {
  const options = raw && typeof raw === 'object' ? raw : {};
  const clean = {};
  if (typeof options.shuffleTurnOrder === 'boolean') clean.shuffleTurnOrder = options.shuffleTurnOrder;
  if (options.unlimitedRounds === true && !options.quizMode) clean.unlimitedRounds = true;
  if (options.quizMode) {
    clean.quizMode = true;
    for (const key of ['quizRounds', 'quizGrade', 'quizSeconds']) {
      if (Number.isFinite(Number(options[key]))) clean[key] = Number(options[key]);
    }
  }
  return clean;
}

async function allocateUniqueRoomCode(store) {
  for (let i = 0; i < 20; i++) {
    const code = randomRoomCode();
    const existing = typeof store.getMeta === 'function'
      ? await store.getMeta(code)
      : await store.get(code);
    if (!existing) return code;
  }
  throw new Error('Không thể cấp mã phòng 4 ký tự duy nhất lúc này.');
}

function findSession(record, reconnectToken) {
  if (!reconnectToken || typeof reconnectToken !== 'string') return null;
  return (record.sessions || []).find((s) => s.reconnectToken === reconnectToken) || null;
}

export async function handleAction({
  event,
  payload = {},
  roomCode = '',
  reconnectToken = '',
  store = getRoomStore()
}) {
  if (!event || typeof event !== 'string') {
    return { ok: false, error: 'Thiếu tên sự kiện (event).' };
  }

  if (event === 'room:create') {
    const code = await allocateUniqueRoomCode(store);
    return withRoomLock(code, async () => {
      const engine = createEngineFromData(sanitizeRoomOptions(payload.options));
      const addRes = engine.addPlayer('p1', payload.name, { characterId: payload.characterId });
      if (!addRes.ok) return addRes;

      const token = generateToken();
      const record = {
        roomCode: code,
        hostPlayerId: 'p1',
        nextPlayerNum: 2,
        version: 1,
        updatedAt: Date.now(),
        shouldBotAct: false,
        sessions: [
          {
            playerId: 'p1',
            name: addRes.player.name,
            reconnectToken: token
          }
        ],
        snapshot: compactSnapshotForStore(engine)
      };
      await store.set(code, record, computeRoomTtlSec(engine));

      return {
        ok: true,
        roomCode: code,
        playerId: 'p1',
        reconnectToken: token,
        fullSync: engine.getFullSync(),
        version: record.version,
        events: engine.events.slice(),
        shouldBotAct: false
      };
    });
  }

  const targetCode = String(roomCode || payload.roomCode || '').trim().toUpperCase();
  if (!ROOM_CODE_PATTERN.test(targetCode)) {
    return { ok: false, error: 'Mã phòng không hợp lệ (cần đúng 4 ký tự).' };
  }

  return withRoomLock(targetCode, async () => {
    const record = await store.get(targetCode);
    if (!record) {
      return { ok: false, error: `Phòng "${targetCode}" không tồn tại hoặc đã hết hạn.` };
    }

    const engine = restoreEngine(record);
    const prevEventSeq = engine.eventSeq || 0;

    if (event === 'room:join') {
      const playerId = `p${record.nextPlayerNum}`;
      const addRes = engine.addPlayer(playerId, payload.name, { characterId: payload.characterId });
      if (!addRes.ok) return addRes;

      const token = generateToken();
      record.nextPlayerNum += 1;
      record.sessions.push({
        playerId,
        name: addRes.player.name,
        reconnectToken: token
      });
      record.version = Number(record.version || 1) + 1;
      record.updatedAt = Date.now();
      record.shouldBotAct = computeShouldBotAct(engine);
      record.snapshot = compactSnapshotForStore(engine);
      await store.set(targetCode, record, computeRoomTtlSec(engine));

      return {
        ok: true,
        roomCode: targetCode,
        playerId,
        reconnectToken: token,
        fullSync: engine.getFullSync(),
        version: record.version,
        events: engine.events.filter((ev) => ev.id > prevEventSeq),
        shouldBotAct: record.shouldBotAct
      };
    }

    const tokenToUse = reconnectToken || payload.reconnectToken || '';
    const session = findSession(record, tokenToUse);

    if (event === 'room:reconnect') {
      if (!session) {
        return { ok: false, error: 'Mã khôi phục kết nối không hợp lệ.' };
      }
      const pl = engine.getPlayer(session.playerId);
      if (pl) pl.connected = true;
      record.version = Number(record.version || 1) + 1;
      record.updatedAt = Date.now();
      record.shouldBotAct = computeShouldBotAct(engine);
      record.snapshot = compactSnapshotForStore(engine);
      await store.set(targetCode, record, computeRoomTtlSec(engine));

      return {
        ok: true,
        roomCode: targetCode,
        playerId: session.playerId,
        reconnectToken: session.reconnectToken,
        fullSync: engine.getFullSync(),
        version: record.version,
        events: [],
        shouldBotAct: record.shouldBotAct
      };
    }

    if (!session) {
      return { ok: false, error: 'Phiên chơi không hợp lệ hoặc thiếu reconnectToken.' };
    }
    const playerId = session.playerId;

    if (event === 'room:add_bot') {
      if (playerId !== record.hostPlayerId) {
        return { ok: false, error: 'Chỉ chủ phòng mới được thêm Bot AI.' };
      }
      const botIdx = engine.players.filter((p) => p.isBot).length;
      const botName = BOT_NAMES[botIdx % BOT_NAMES.length];
      const botId = `p${record.nextPlayerNum}`;
      const addRes = engine.addPlayer(botId, botName, { isBot: true });
      if (!addRes.ok) return addRes;

      record.nextPlayerNum += 1;
      record.version = Number(record.version || 1) + 1;
      record.updatedAt = Date.now();
      record.shouldBotAct = computeShouldBotAct(engine);
      record.snapshot = compactSnapshotForStore(engine);
      await store.set(targetCode, record, computeRoomTtlSec(engine));

      return {
        ok: true,
        roomCode: targetCode,
        playerId: botId,
        botName,
        version: record.version,
        statePatch: engine.getStatePatch(),
        events: engine.events.filter((ev) => ev.id > prevEventSeq),
        shouldBotAct: record.shouldBotAct
      };
    }

    if (event === 'room:bot_step') {
      if (
        typeof payload.expectedVersion === 'number' &&
        payload.expectedVersion !== Number(record.version || 1)
      ) {
        return {
          ok: true,
          skipped: true,
          roomCode: targetCode,
          version: record.version,
          statePatch: engine.getStatePatch(),
          events: [],
          shouldBotAct: computeShouldBotAct(engine)
        };
      }
      const acted = executeOneBotStepOnEngine(engine);
      if (!acted) {
        return {
          ok: true,
          skipped: true,
          roomCode: targetCode,
          version: record.version,
          statePatch: engine.getStatePatch(),
          events: [],
          shouldBotAct: false
        };
      }

      record.version = Number(record.version || 1) + 1;
      record.updatedAt = Date.now();
      record.shouldBotAct = computeShouldBotAct(engine);
      record.snapshot = compactSnapshotForStore(engine);
      await store.set(targetCode, record, computeRoomTtlSec(engine));

      return {
        ok: true,
        skipped: false,
        roomCode: targetCode,
        version: record.version,
        statePatch: engine.getStatePatch(),
        events: engine.events.filter((ev) => ev.id > prevEventSeq),
        shouldBotAct: record.shouldBotAct
      };
    }

    let actionRes;
    switch (event) {
      case 'game:start':
        if (playerId !== record.hostPlayerId) {
          return { ok: false, error: 'Chỉ chủ phòng mới có quyền bắt đầu ván cờ.' };
        }
        actionRes = engine.startGame();
        break;
      case 'player:character':
        actionRes = engine.setPlayerCharacter(playerId, payload.characterId);
        break;
      case 'player:rename':
        actionRes = engine.setPlayerName(playerId, payload.name);
        if (actionRes.ok) session.name = actionRes.name;
        break;
      case 'turn:use_card':
        actionRes = engine.useJourneyCard(playerId, payload.cardId, payload.params || {});
        break;
      case 'jail:pay_bail':
        actionRes = engine.payJailBail(playerId);
        break;
      case 'jail:use_card':
        actionRes = engine.useJailFreeCard(playerId);
        break;
      case 'turn:roll':
        actionRes = engine.rollAndMove(playerId);
        break;
      case 'turn:choose_branch':
        actionRes = engine.chooseBranch(playerId, payload.nextNodeId);
        break;
      case 'turn:pick_card':
        actionRes = engine.pickPendingCard(playerId, payload.slotIndex ?? 0);
        break;
      case 'turn:pay_fee':
        actionRes = engine.confirmPendingPayment(playerId);
        break;
      case 'quiz:pick':
        actionRes = pickQuizStar(engine, playerId, payload);
        break;
      case 'quiz:answer':
        actionRes = answerQuiz(engine, playerId, payload);
        break;
      case 'quiz:expire':
        actionRes = expireQuiz(engine);
        break;
      case 'turn:buy':
        actionRes = engine.buyCurrentNode(playerId);
        break;
      case 'turn:decline_buy':
        actionRes = engine.declineBuyAndStartAuction(playerId);
        break;
      case 'auction:bid':
        actionRes = engine.placeBid(playerId, payload.amount);
        break;
      case 'auction:pass':
        actionRes = engine.passBid(playerId);
        break;
      case 'turn:upgrade':
        actionRes = engine.upgradeCurrentNode(playerId);
        break;
      case 'turn:takeover':
        actionRes = engine.takeoverCurrentNode(playerId);
        break;
      case 'property:mortgage':
        actionRes = engine.mortgageProperty(playerId, payload.nodeId);
        break;
      case 'property:unmortgage':
        actionRes = engine.unmortgageProperty(playerId, payload.nodeId);
        break;
      case 'property:sell_landmark':
        actionRes = engine.sellLandmark(playerId, payload.nodeId);
        break;
      case 'trade:propose':
        actionRes = engine.proposeTrade(playerId, payload.toId, payload);
        break;
      case 'trade:respond':
        actionRes = engine.respondTrade(playerId, Boolean(payload.accept));
        break;
      case 'trade:cancel':
        actionRes = engine.cancelTrade(playerId);
        break;
      case 'turn:fly':
        actionRes = engine.flyFromAirport(playerId, payload.targetAirportId);
        break;
      case 'turn:remote_upgrade':
        actionRes = engine.remoteUpgradeProvince(playerId, payload.nodeId);
        break;
      case 'turn:declare_bankruptcy':
        actionRes = engine.declareBankruptcy(playerId);
        break;
      case 'turn:end':
        actionRes = engine.endTurn(playerId);
        break;
      default:
        return { ok: false, error: `Lệnh không được hỗ trợ: ${event}` };
    }

    if (!actionRes?.ok) {
      return actionRes || { ok: false, error: 'Thao tác không hợp lệ.' };
    }

    record.version = Number(record.version || 1) + 1;
    record.updatedAt = Date.now();
    record.shouldBotAct = computeShouldBotAct(engine);
    record.snapshot = compactSnapshotForStore(engine);
    await store.set(targetCode, record, computeRoomTtlSec(engine));

    return {
      ...actionRes,
      roomCode: targetCode,
      version: record.version,
      statePatch: engine.getStatePatch(),
      events: engine.events.filter((ev) => ev.id > prevEventSeq),
      shouldBotAct: record.shouldBotAct
    };
  });
}

export async function getRoomDelta({
  roomCode,
  reconnectToken = '',
  sinceEventSeq = 0,
  clientVersion = 0,
  store = getRoomStore()
}) {
  const targetCode = String(roomCode || '').trim().toUpperCase();
  if (!ROOM_CODE_PATTERN.test(targetCode)) {
    return { ok: false, error: 'Mã phòng không hợp lệ.' };
  }

  const verNum = Number(clientVersion) || 0;
  if (verNum > 0 && typeof store.getMeta === 'function') {
    const meta = await store.getMeta(targetCode);
    if (!meta) {
      return { ok: false, error: `Phòng "${targetCode}" không tồn tại hoặc đã hết hạn.` };
    }
    const metaVer = Number(meta.version || 1);
    if (metaVer <= verNum) {
      return {
        ok: true,
        roomCode: targetCode,
        version: metaVer,
        hasUpdates: false,
        events: [],
        shouldBotAct: Boolean(meta.shouldBotAct)
      };
    }
  }

  const record = await store.get(targetCode);
  if (!record) {
    return { ok: false, error: `Phòng "${targetCode}" không tồn tại hoặc đã hết hạn.` };
  }

  // Trạng thái ván có tên người chơi nên chỉ gửi cho máy đã vào phòng, biết mã phòng thôi là chưa đủ.
  if (!findSession(record, reconnectToken)) {
    return { ok: false, error: 'Mã khôi phục kết nối không hợp lệ.' };
  }

  const engine = restoreEngine(record);
  const seqNum = Number(sinceEventSeq) || 0;
  const recVersion = Number(record.version || 1);
  const newEvents = engine.events.filter((ev) => ev.id > seqNum);
  const hasUpdates = recVersion > verNum || newEvents.length > 0;

  return {
    ok: true,
    roomCode: targetCode,
    version: recVersion,
    hasUpdates,
    ...(hasUpdates ? { statePatch: engine.getStatePatch() } : {}),
    events: newEvents,
    shouldBotAct: computeShouldBotAct(engine)
  };
}
