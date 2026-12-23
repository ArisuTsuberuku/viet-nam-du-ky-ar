import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GAME_PHASES, GraphGameEngine } from '../engine/GraphGameEngine.mjs';
import { createGameEngine } from '../engine/QuizMode.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const DEFAULT_GRAPH_PATH = path.resolve(__dirname, '../../data/board_graph.json');
const DEFAULT_CARDS_PATH = path.resolve(__dirname, '../../data/journey_cards.json');
const DEFAULT_LORE_PATH = path.resolve(__dirname, '../../data/landmarks_lore.json');

const DEFAULT_QUIZ_PATH = path.resolve(__dirname, '../../data/quiz_bank.json');

const ROOM_CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

/**
 * Quản lý nhiều phòng chơi đồng thời, xác thực socket <-> playerId,
 * cấp reconnectToken cho thiết bị di động và xử lý auto-resolve khi hết giờ.
 */
export class RoomManager {
  constructor(boardGraphData = null, cardsData = null, landmarksLore = null) {
    this.boardGraphData =
      boardGraphData || JSON.parse(fs.readFileSync(DEFAULT_GRAPH_PATH, 'utf8'));
    this.cardsData =
      cardsData || JSON.parse(fs.readFileSync(DEFAULT_CARDS_PATH, 'utf8'));
    this.landmarksLore =
      landmarksLore || JSON.parse(fs.readFileSync(DEFAULT_LORE_PATH, 'utf8'));

    this.rooms = new Map();
    this.socketToSession = new Map();
  }

  _generateRoomCode() {
    for (let attempt = 0; attempt < 50; attempt++) {
      let code = '';
      const bytes = crypto.randomBytes(4);
      for (let i = 0; i < 4; i++) {
        code += ROOM_CODE_ALPHABET[bytes[i] % ROOM_CODE_ALPHABET.length];
      }
      if (!this.rooms.has(code)) return code;
    }
    throw new Error('Không thể tạo mã phòng 4 ký tự duy nhất.');
  }

  _generateToken() {
    return crypto.randomBytes(12).toString('hex');
  }

  getRoom(roomCode) {
    if (!roomCode || typeof roomCode !== 'string') return null;
    return this.rooms.get(roomCode.trim().toUpperCase()) || null;
  }

  getSessionBySocket(socketId) {
    return this.socketToSession.get(socketId) || null;
  }

  createRoom(socketId, playerName, engineOptions = {}, characterId = null) {
    if (this.socketToSession.has(socketId)) {
      return { ok: false, error: 'Kết nối này đang ở trong một phòng khác.' };
    }
    const roomCode = this._generateRoomCode();
    const engine = createGameEngine(
      GraphGameEngine,
      this.boardGraphData,
      this.cardsData,
      {
        landmarksLore: this.landmarksLore,
        confirmPaymentBeforeDeduct: true,
        auctionBankruptProperties: true,
        ...engineOptions
      },
      () => {
        this.quizBank ||= JSON.parse(fs.readFileSync(DEFAULT_QUIZ_PATH, 'utf8'));
        return this.quizBank;
      }
    );
    const playerId = 'p1';
    const addRes = engine.addPlayer(playerId, playerName, { characterId });
    if (!addRes.ok) {
      return addRes;
    }

    const reconnectToken = this._generateToken();
    const room = {
      roomCode,
      hostPlayerId: playerId,
      engine,
      nextPlayerNum: 2,
      sessions: new Map([
        [
          playerId,
          {
            playerId,
            name: addRes.player.name,
            socketId,
            reconnectToken
          }
        ]
      ])
    };
    this.rooms.set(roomCode, room);
    this.socketToSession.set(socketId, { roomCode, playerId });

    return {
      ok: true,
      roomCode,
      playerId,
      reconnectToken,
      fullSync: engine.getFullSync()
    };
  }

  /**
   * Thêm Bot AI thử nghiệm vào phòng chờ (chỉ chủ phòng mới có quyền).
   */
  addBotPlayer(roomCode, requesterPlayerId) {
    const room = this.getRoom(roomCode);
    if (!room) {
      return { ok: false, error: `Phòng "${roomCode}" không tồn tại.` };
    }
    if (room.hostPlayerId !== requesterPlayerId) {
      return { ok: false, error: 'Chỉ chủ phòng mới được thêm Bot AI.' };
    }

    const botNames = ['Bot Trạng Tí', 'Bot Cô Ba', 'Bot Lữ Khách', 'Bot Tỷ Phú'];
    const botIdx = room.engine.players.filter((p) => p.isBot).length;
    const botName = botNames[botIdx % botNames.length];
    const playerId = `p${room.nextPlayerNum}`;
    const addRes = room.engine.addPlayer(playerId, botName, { isBot: true });
    if (!addRes.ok) return addRes;

    room.nextPlayerNum += 1;
    return {
      ok: true,
      roomCode: room.roomCode,
      playerId,
      botName,
      statePatch: room.engine.getStatePatch()
    };
  }

  joinRoom(roomCode, socketId, playerName, characterId = null) {
    if (this.socketToSession.has(socketId)) {
      return { ok: false, error: 'Kết nối này đã tham gia phòng khác.' };
    }
    const room = this.getRoom(roomCode);
    if (!room) {
      return { ok: false, error: `Phòng "${roomCode}" không tồn tại.` };
    }

    const playerId = `p${room.nextPlayerNum}`;
    const addRes = room.engine.addPlayer(playerId, playerName, { characterId });
    if (!addRes.ok) {
      return addRes;
    }
    room.nextPlayerNum += 1;

    const reconnectToken = this._generateToken();
    room.sessions.set(playerId, {
      playerId,
      name: addRes.player.name,
      socketId,
      reconnectToken
    });
    this.socketToSession.set(socketId, { roomCode: room.roomCode, playerId });

    return {
      ok: true,
      roomCode: room.roomCode,
      playerId,
      reconnectToken,
      fullSync: room.engine.getFullSync()
    };
  }

  reconnectPlayer(roomCode, reconnectToken, newSocketId) {
    const room = this.getRoom(roomCode);
    if (!room) {
      return { ok: false, error: `Phòng "${roomCode}" không tồn tại.` };
    }
    if (!reconnectToken || typeof reconnectToken !== 'string') {
      return { ok: false, error: 'Thiếu mã khôi phục kết nối (reconnectToken).' };
    }

    let matchedSession = null;
    for (const session of room.sessions.values()) {
      if (session.reconnectToken === reconnectToken) {
        matchedSession = session;
        break;
      }
    }
    if (!matchedSession) {
      return { ok: false, error: 'Mã khôi phục kết nối không hợp lệ.' };
    }

    if (matchedSession.socketId && matchedSession.socketId !== newSocketId) {
      this.socketToSession.delete(matchedSession.socketId);
    }
    matchedSession.socketId = newSocketId;
    this.socketToSession.set(newSocketId, {
      roomCode: room.roomCode,
      playerId: matchedSession.playerId
    });

    const player = room.engine.getPlayer(matchedSession.playerId);
    if (player) {
      player.connected = true;
    }

    return {
      ok: true,
      roomCode: room.roomCode,
      playerId: matchedSession.playerId,
      fullSync: room.engine.getFullSync()
    };
  }

  handleDisconnect(socketId) {
    const sessionRef = this.socketToSession.get(socketId);
    if (!sessionRef) return null;

    this.socketToSession.delete(socketId);
    const room = this.getRoom(sessionRef.roomCode);
    if (!room) return null;

    const session = room.sessions.get(sessionRef.playerId);
    if (session && session.socketId === socketId) {
      session.socketId = null;
    }
    const player = room.engine.getPlayer(sessionRef.playerId);
    if (player) {
      player.connected = false;
    }

    return {
      roomCode: room.roomCode,
      playerId: sessionRef.playerId,
      statePatch: room.engine.getStatePatch()
    };
  }

  /**
   * Giải quyết tự động khi người chơi hết thời gian chọn Ngã rẽ (12s timeout).
   */
  handleJunctionTimeout(roomCode) {
    const room = this.getRoom(roomCode);
    if (!room) return { ok: false, error: 'Phòng không tồn tại.' };

    const res = room.engine.autoResolveJunction();
    if (!res.ok) return res;

    return {
      ok: true,
      roomCode: room.roomCode,
      result: res,
      statePatch: room.engine.getStatePatch()
    };
  }

  /**
   * Giải quyết tự động khi người chơi mất kết nối quá thời gian giữ lượt.
   */
  handleTurnTimeout(roomCode) {
    const room = this.getRoom(roomCode);
    if (!room) return { ok: false, error: 'Phòng không tồn tại.' };

    const engine = room.engine;
    const active = engine.getCurrentPlayer();
    if (!active || engine.phase === GAME_PHASES.WAITING || engine.phase === GAME_PHASES.GAME_OVER) {
      return { ok: false, error: 'Ván đấu không ở pha đang đi lượt.' };
    }

    if (engine.phase === GAME_PHASES.AUCTION) {
      const bidderId = engine.getCurrentAuctionBidderId();
      if (bidderId) engine.passBid(bidderId);
      return { ok: true, roomCode: room.roomCode, statePatch: engine.getStatePatch() };
    }
    if (engine.phase === GAME_PHASES.QUIZ) {
      engine.skipRemainingQuizAnswers();
    }
    if (engine.phase === GAME_PHASES.DEBT_RESOLVE) {
      engine.autoResolveDebt(active.id);
    }
    if (engine.phase === GAME_PHASES.PRE_ROLL) {
      engine.rollAndMove(active.id);
    }
    while (engine.phase === GAME_PHASES.JUNCTION_CHOICE) {
      engine.autoResolveJunction();
    }
    if (engine.phase === GAME_PHASES.CARD_PICK) {
      engine.pickPendingCard(active.id, 0);
    }
    if (engine.phase === GAME_PHASES.QUIZ) {
      engine.skipRemainingQuizAnswers();
    }
    if (engine.phase === GAME_PHASES.PAYMENT_DUE) {
      engine.confirmPendingPayment(active.id);
    }
    if (engine.phase === GAME_PHASES.DEBT_RESOLVE) {
      engine.autoResolveDebt(active.id);
    }
    if (
      [
        GAME_PHASES.LAND_RESOLVE,
        GAME_PHASES.AIRPORT_CHOICE,
        GAME_PHASES.REMOTE_UPGRADE,
        GAME_PHASES.TURN_END
      ].includes(engine.phase)
    ) {
      engine.endTurn(active.id);
    }

    return {
      ok: true,
      roomCode: room.roomCode,
      statePatch: engine.getStatePatch()
    };
  }
}
