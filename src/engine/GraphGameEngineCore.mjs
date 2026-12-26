import { GraphBoardCore, migrateNodeId } from './GraphBoardCore.mjs';
import { heldCardBlockReason, upgradeCostOf } from './HeldCards.mjs';
import { festivalsIn, landfallNode, passGoGift, signedPct, tollChange, visitGift, zoneIdOf } from './YearCalendar.mjs';

function formatXu(amount) {
  return `${Math.round(Number(amount) || 0).toLocaleString('vi-VN')} Xu`;
}

/** Số chữ tối đa của tên người chơi, khớp maxlength ở sảnh. */
export const PLAYER_NAME_MAX = 20;

/** Mã 12 nhân vật quân cờ, đúng thứ tự trong data/characters.json (bốn mã đầu là mặc định cho người chơi 1–4). */
export const CHARACTER_IDS = Object.freeze([
  'co_gai',
  'lai_do',
  'dong_son',
  'em_be',
  'trung_trac',
  'ba_trieu',
  'ngo_quyen',
  'ly_thuong_kiet',
  'tran_hung_dao',
  'le_loi',
  'nguyen_trai',
  'quang_trung'
]);

export const GAME_PHASES = Object.freeze({
  WAITING: 'WAITING',
  PRE_ROLL: 'PRE_ROLL',
  JUNCTION_CHOICE: 'JUNCTION_CHOICE',
  CARD_PICK: 'CARD_PICK',
  LAND_RESOLVE: 'LAND_RESOLVE',
  PAYMENT_DUE: 'PAYMENT_DUE',
  AIRPORT_CHOICE: 'AIRPORT_CHOICE',
  REMOTE_UPGRADE: 'REMOTE_UPGRADE',
  AUCTION: 'AUCTION',
  QUIZ: 'QUIZ',
  DEBT_RESOLVE: 'DEBT_RESOLVE',
  TURN_END: 'TURN_END',
  GAME_OVER: 'GAME_OVER'
});

/** Các pha mà người đang tới lượt có thể dùng ít nhất một loại thẻ giữ tay. */
const HELD_CARD_TURN_PHASES = [
  GAME_PHASES.PRE_ROLL,
  GAME_PHASES.LAND_RESOLVE,
  GAME_PHASES.PAYMENT_DUE,
  GAME_PHASES.AIRPORT_CHOICE,
  GAME_PHASES.REMOTE_UPGRADE,
  GAME_PHASES.TURN_END
];

/**
 * Bộ máy xử lý luật chơi Authoritative chuẩn Sa bàn 56 Ô & 34 Tỉnh Thành (thuần ES Module, chạy được cả trình duyệt & Node.js):
 * - Bàn 56 ô: 4 góc chuẩn (Xuất Phát / Bến Phà Chờ Gió / Trạm Dừng Nghỉ Cao Tốc / Lỡ Chuyến Phà) + 4 Điểm Cực giữa cạnh
 * - Trống Đồng 14 ô (2 ô Đôi ⭐, 3 lần Đôi liên tiếp -> Tới Bến Phà Chờ Gió, quay 12⭐ -> Tiếp tục hành trình miễn phí)
 * - 4 bậc sở hữu tỉnh (0: Đất -> 1..2: Địa danh -> 3: Kỳ quan Lồng Kính khóa độc quyền)
 * - Pha CARD_PICK (chọn 1 trong 5 lá), Đấu giá (AUCTION), Giao dịch (TRADE), Thế chấp/Chuộc/Bán địa danh, Lịch 12 Tháng / 4 Mùa
 */
export class GraphGameEngineCore {
  constructor(boardGraphData, cardsData, options = {}) {
    if (!boardGraphData || !cardsData) {
      throw new Error('GraphGameEngineCore yêu cầu truyền đủ boardGraphData và cardsData.');
    }
    this.board = new GraphBoardCore(boardGraphData);
    this.eco = this.board.getEconomy();
    this.meta = this.board.getMeta();

    this.cardsData = structuredClone(cardsData);
    this.landmarksLore = structuredClone(options.landmarksLore || { provinces: {}, special: {} });

    this.journeyItemMap = new Map(
      (this.cardsData.journeyItems || []).map((item) => [item.id, item])
    );

    this.rng = typeof options.rng === 'function' ? options.rng : Math.random;
    this.maxPlayers = options.maxPlayers || 4;
    this.shuffleTurnOrder =
      typeof options.shuffleTurnOrder === 'boolean'
        ? options.shuffleTurnOrder
        : this.eco.shuffleTurnOrderOnStart !== false;
    this.autoPickCards = Boolean(options.autoPickCards);
    this.confirmPaymentBeforeDeduct = Boolean(options.confirmPaymentBeforeDeduct);
    this.auctionBankruptProperties = Boolean(options.auctionBankruptProperties);
    // maxRounds = 0: ván không giới hạn vòng, chơi đến khi có người thắng (không tính điểm cuối ván)
    if (options.unlimitedRounds === true) this.eco.maxRounds = 0;

    this.resetGame();
  }

  _getSeasonDefForMonth(month = 1) {
    const seasons = this.meta.calendarSeasons || [];
    const found = seasons.find((s) => Array.isArray(s.months) && s.months.includes(month));
    return (
      found || {
        id: 'spring',
        name: `Tháng ${month}`,
        months: [month],
        weather: 'sunny',
        focusTrait: null,
        bonusMult: 1.0,
        desc: 'Thời tiết ôn hòa'
      }
    );
  }

  resetGame() {
    this.phase = GAME_PHASES.WAITING;
    this.players = [];
    this.ownership = {};
    this.round = 1;
    this.turnCounter = 0;
    this.currentPlayerIdx = 0;

    this.month = 1;
    const s0 = this._getSeasonDefForMonth(1);
    this.season = s0.id;
    this.weather = s0.weather || 'sunny';

    this.festivalPot = this.eco.freeParkingInitialPot ?? this.eco.festivalPotInitial ?? 100;
    this.festivalBoostOwnerId = null;

    this.remainingSteps = 0;
    this.pendingBranches = [];
    this.pendingCardPick = null;
    this.lastRollSteps = 7;
    this.lastDice = null;
    this.diceSeq = 0;
    this.lastMove = null;
    this.moveSeq = 0;
    this.winner = null;

    this.auction = null;
    this.pendingTrade = null;
    this.tradeSeq = 0;
    this.debtContext = null;
    this.pendingPayment = null;
    this.bankruptSaleQueue = [];
    this.bankruptSaleSellerName = null;
    this.bankruptSaleResume = null;
    this.openingRolls = [];

    this.cardUsedThisTurn = false;
    this.forcedStepsThisTurn = null;
    this.extraStepsThisTurn = 0;

    this.events = [];
    this.eventSeq = 0;
  }

  _pushEvent(text, type = 'info', data = {}) {
    this.eventSeq += 1;
    const entry = {
      id: this.eventSeq,
      round: this.round,
      turn: this.turnCounter,
      type,
      text,
      data
    };
    this.events.push(entry);
    if (this.events.length > 50) {
      this.events.shift();
    }
    return entry;
  }

  addPlayer(id, name, options = {}) {
    if (this.phase !== GAME_PHASES.WAITING) {
      return { ok: false, error: 'Ván đấu đã bắt đầu, không thể thêm người chơi mới.' };
    }
    const cleanName = this._cleanPlayerName(name);
    if (!id || !cleanName) {
      return { ok: false, error: 'Tên người chơi không hợp lệ.' };
    }
    if (this.players.length >= this.maxPlayers) {
      return { ok: false, error: `Phòng đã đủ tối đa ${this.maxPlayers} người chơi.` };
    }
    if (this.players.some((p) => p.id === id)) {
      return { ok: false, error: 'Người chơi đã có mặt trong phòng.' };
    }

    const player = {
      id,
      name: this._uniquePlayerName(cleanName),
      isBot: Boolean(options?.isBot),
      characterId: this._assignCharacter(options?.characterId),
      nodeId: this.board.getStartNodeId(),
      money: this.eco.initialMoney || 1500,
      cards: [],
      laps: 0,
      stepsMoved: 0,
      bankrupt: false,
      connected: true,
      inJail: false,
      jailTurns: 0,
      consecutiveDoubles: 0,
      pendingRemoteUpgrades: 0,
      remoteUpgradeMaxStage: this.eco.remoteUpgradeMaxStageOnGo || 1,
      upgradeDiscount: 1,
      hasFreeFlight: false,
      hasHalfToll: false,
      hasTaxShield: false,
      bonusTurnPending: false
    };
    this.players.push(player);
    this._pushEvent(`Người chơi "${player.name}" đã tham gia phòng.`, 'join', { playerId: id });
    return { ok: true, player };
  }

  /** Tên gọn để hiện trên mọi máy: bỏ ký tự điều khiển và ký tự chen được mã HTML, tối đa 20 chữ. */
  _cleanPlayerName(raw) {
    if (typeof raw !== 'string') return '';
    const text = raw.normalize('NFC').replace(/[\p{Cc}<>"`]/gu, ' ').replace(/\s+/g, ' ').trim();
    return Array.from(text).slice(0, PLAYER_NAME_MAX).join('').trim();
  }

  _isNameTaken(name, exceptPlayerId = null) {
    const key = name.toLocaleLowerCase('vi');
    return this.players.some((p) => p.id !== exceptPlayerId && p.name.toLocaleLowerCase('vi') === key);
  }

  /** Người vào sau trùng tên thì thêm số: "Người chơi 1" thành "Người chơi 2", "An" thành "An 2". */
  _uniquePlayerName(name) {
    if (!this._isNameTaken(name)) return name;
    const base = name.replace(/ \d+$/, '');
    for (let n = 2; ; n += 1) {
      const suffix = ` ${n}`;
      const candidate = Array.from(base).slice(0, PLAYER_NAME_MAX - suffix.length).join('').trimEnd() + suffix;
      if (!this._isNameTaken(candidate)) return candidate;
    }
  }

  /** Người chơi đổi tên mình ở phòng chờ. Không cho trùng để nhật ký ván không lẫn người. */
  setPlayerName(playerId, name) {
    const player = this.getPlayer(playerId);
    if (!player) return { ok: false, error: 'Không tìm thấy người chơi.' };
    if (this.phase !== GAME_PHASES.WAITING) return { ok: false, error: 'Chỉ đổi tên khi ván chưa bắt đầu.' };
    const cleanName = this._cleanPlayerName(name);
    if (!cleanName) return { ok: false, error: 'Tên người chơi không hợp lệ.' };
    if (this._isNameTaken(cleanName, playerId)) return { ok: false, error: `Tên "${cleanName}" đã có người dùng, hãy chọn tên khác.` };
    player.name = cleanName;
    return { ok: true, name: cleanName };
  }

  /** Nhân vật cho người mới vào: đúng mã đã xin nếu còn trống (bot đang giữ thì nhường), không thì mã trống đầu tiên. */
  _assignCharacter(wanted, forPlayerId = null) {
    const holder = (id) => this.players.find((p) => p.characterId === id && p.id !== forPlayerId);
    const firstFree = () => CHARACTER_IDS.find((id) => id !== wanted && !holder(id));
    if (CHARACTER_IDS.includes(wanted)) {
      const other = holder(wanted);
      if (!other) return wanted;
      if (other.isBot) {
        other.characterId = firstFree();
        return wanted;
      }
    }
    return firstFree();
  }

  /** Người chơi đổi nhân vật quân cờ (chỉ đổi hình, không đổi luật). Mỗi nhân vật chỉ một người dùng. */
  setPlayerCharacter(playerId, characterId) {
    const player = this.getPlayer(playerId);
    if (!player) return { ok: false, error: 'Không tìm thấy người chơi.' };
    if (this.phase !== GAME_PHASES.WAITING) return { ok: false, error: 'Chỉ đổi nhân vật khi ván chưa bắt đầu.' };
    if (!CHARACTER_IDS.includes(characterId)) return { ok: false, error: 'Nhân vật không hợp lệ.' };
    const other = this.players.find((p) => p.characterId === characterId && p.id !== playerId);
    if (other && !other.isBot) return { ok: false, error: `${other.name} đã chọn nhân vật này rồi.` };
    player.characterId = this._assignCharacter(characterId, playerId);
    return { ok: true, characterId: player.characterId };
  }

  getPlayer(playerId) {
    return this.players.find((p) => p.id === playerId) || null;
  }

  getCurrentPlayer() {
    if (this.players.length === 0) return null;
    return this.players[this.currentPlayerIdx] || null;
  }

  _getJailNodeId() {
    const jailNode = this.board.getNodesByType('jail')[0];
    return jailNode ? jailNode.id : 'ben_pha_cho_gio';
  }

  startGame() {
    if (this.phase !== GAME_PHASES.WAITING) {
      return { ok: false, error: 'Ván đấu đã được khởi động trước đó.' };
    }
    if (this.players.length < 2) {
      return { ok: false, error: 'Cần tối thiểu 2 người chơi để bắt đầu ván cờ.' };
    }

    if (this.shuffleTurnOrder && this.players.length >= 2) {
      const rolled = this.players.map((p, idx) => {
        const spin = this._spinBronzeDrumV4();
        return {
          player: p,
          roll: spin.total,
          slotIndex: spin.slotIndex,
          tieBreak: this.rng(),
          joinIdx: idx
        };
      });
      rolled.sort((a, b) => (b.roll - a.roll) || (b.tieBreak - a.tieBreak) || (a.joinIdx - b.joinIdx));
      this.players = rolled.map((r) => r.player);
      this.openingRolls = rolled.map((r, idx) => ({
        playerId: r.player.id,
        name: r.player.name,
        roll: r.roll,
        order: idx + 1
      }));
    } else {
      this.openingRolls = this.players.map((p, idx) => ({
        playerId: p.id,
        name: p.name,
        roll: null,
        order: idx + 1
      }));
    }

    this.phase = GAME_PHASES.PRE_ROLL;
    this.round = 1;
    this.turnCounter = 1;
    this.currentPlayerIdx = 0;
    this.month = 1;
    const s1 = this._getSeasonDefForMonth(1);
    this.season = s1.id;
    this.weather = s1.weather || 'sunny';
    const orderSummary = this.shuffleTurnOrder && this.openingRolls.length
      ? ` Thứ tự quay chọn lượt: ${this.openingRolls.map((r) => `${r.name} (${r.roll})`).join(' → ')}.`
      : '';
    this._pushEvent(
      `Ván cờ bắt đầu (${s1.name})!${orderSummary} Lượt đầu tiên của ${this.getCurrentPlayer().name}.`,
      'game_start',
      {
        playerId: this.getCurrentPlayer().id,
        month: this.month,
        season: this.season
      }
    );
    return { ok: true, openingRolls: this.openingRolls };
  }

  _requireActivePlayer(playerId, allowedPhases) {
    const active = this.getCurrentPlayer();
    if (!active || active.id !== playerId) {
      return { ok: false, error: 'Chưa đến lượt của bạn.' };
    }
    if (!allowedPhases.includes(this.phase)) {
      return {
        ok: false,
        error: `Hành động không hợp lệ ở pha hiện tại (${this.phase}).`
      };
    }
    return { ok: true, player: active };
  }

  // ============================================================================
  // BẾN PHÀ CHỜ GIÓ (CHỜ CHUYẾN / VÉ PHÀ ĐÊM / THẺ ƯU TIÊN / ĐỔ 12⭐)
  // ============================================================================

  _sendToJail(player, reason = 'go_to_jail') {
    const fromId = player.nodeId;
    const jailId = this._getJailNodeId();
    player.nodeId = jailId;
    player.inJail = true;
    player.jailTurns = 0;
    player.consecutiveDoubles = 0;
    player.bonusTurnPending = false;
    this.remainingSteps = 0;
    this.pendingBranches = [];
    this.pendingCardPick = null;

    this._recordLastMove(player.id, [jailId], 'jail', fromId);
    const reasonText =
      reason === '3_doubles'
        ? 'quay trúng Đôi ⭐ 3 lần liên tiếp'
        : reason === 'card'
          ? 'rút thẻ Lỡ Chuyến Phà'
          : 'dừng tại ô Lỡ Chuyến Phà';
    this._pushEvent(
      `${player.name} ${reasonText}, ghé Bến Phà Chờ Gió đợi chuyến kế!`,
      'go_to_jail',
      { playerId: player.id, nodeId: jailId, reason }
    );
    this.phase = GAME_PHASES.TURN_END;
  }

  payJailBail(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.PRE_ROLL]);
    if (!guard.ok) return guard;
    const player = guard.player;
    if (!player.inJail) {
      return { ok: false, error: 'Bạn hiện không ở khu chờ chuyến của Bến Phà Chờ Gió.' };
    }
    const fee = this.eco.jailBailFee ?? 50;
    if (player.money < fee) {
      return { ok: false, error: `Cần ${formatXu(fee)} để trả vé phà đêm và tiếp tục hành trình.` };
    }

    player.money -= fee;
    this.festivalPot += fee;
    player.inJail = false;
    player.jailTurns = 0;
    this._pushEvent(
      `${player.name} đóng ${formatXu(fee)} vé phà đêm vào Quỹ Trạm Nghỉ và rời Bến Phà Chờ Gió.`,
      'jail_bail',
      { playerId, nodeId: player.nodeId, fee, amount: -fee }
    );
    return { ok: true, fee };
  }

  useJailFreeCard(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.PRE_ROLL, GAME_PHASES.TURN_END]);
    if (!guard.ok) return guard;
    const player = guard.player;
    if (!player.inJail) {
      return { ok: false, error: 'Bạn chỉ dùng được Vé Ưu Tiên Qua Phà khi đang chờ ở Bến Phà Chờ Gió.' };
    }
    const idx = player.cards.indexOf('get_out_of_jail_free');
    if (idx === -1) {
      return { ok: false, error: 'Bạn không có thẻ Vé Ưu Tiên Qua Phà.' };
    }
    player.cards.splice(idx, 1);
    player.inJail = false;
    player.jailTurns = 0;
    this._pushEvent(
      `${player.name} sử dụng thẻ "Vé Ưu Tiên Qua Phà" và rời Bến Phà Chờ Gió miễn phí!`,
      'jail_card_used',
      { playerId, nodeId: player.nodeId }
    );
    return { ok: true };
  }

  // ============================================================================
  // THẺ CHIẾN THUẬT TÍCH HỢP (RỜI BẾN PHÀ / CHỌN ĐÍCH / NÂNG CẤP TỪ XA TRẢ TIỀN)
  // ============================================================================

  /** Thẻ đã bật và còn hiệu lực, chưa dùng tới. */
  _activeCardEffects(player) {
    return [
      player.hasHalfToll && 'toll_shield_half',
      player.hasTaxShield && 'tax_amnesty_shield',
      player.hasFreeFlight && 'free_flight_voucher',
      player.upgradeDiscount < 1 && 'build_discount_50'
    ].filter(Boolean);
  }

  useJourneyCard(playerId, cardId, params = {}) {
    const guard = this._requireActivePlayer(playerId, HELD_CARD_TURN_PHASES);
    if (!guard.ok) return guard;
    const player = guard.player;

    if (cardId === 'get_out_of_jail_free') {
      return this.useJailFreeCard(playerId);
    }
    const cardIdx = player.cards.indexOf(cardId);
    if (cardIdx === -1) {
      return { ok: false, error: 'Bạn không sở hữu thẻ này trên tay.' };
    }
    const cardDef = this.journeyItemMap.get(cardId);
    if (!cardDef) {
      return { ok: false, error: 'Loại thẻ không tồn tại.' };
    }
    const blocked = heldCardBlockReason(cardId, {
      phase: this.phase,
      inJail: player.inJail,
      cardUsed: this.cardUsedThisTurn,
      active: this._activeCardEffects(player),
      payment: this.pendingPayment
    });
    if (blocked) return { ok: false, error: blocked };

    if (cardId === 'choose_destination') {
      const targetId = params.targetNodeId;
      const targetNode = this.board.getNode(targetId);
      if (!targetNode) {
        return { ok: false, error: 'Ô đích đến không tồn tại trên bàn cờ.' };
      }
      const all = this.board.getAllNodes();
      const curIdx = all.findIndex((n) => n.id === player.nodeId);
      const targetIdx = all.findIndex((n) => n.id === targetId);
      let steps = targetIdx - curIdx;
      if (steps <= 0) steps += all.length;

      player.cards.splice(cardIdx, 1);
      this.cardUsedThisTurn = true;
      this.diceSeq += 1;
      this.lastDice = {
        mode: 'bronze_drum_v4',
        total: steps,
        finalSteps: steps,
        byCard: true,
        isDouble: false,
        seq: this.diceSeq
      };
      this.remainingSteps = steps;
      this._pushEvent(
        `${player.name} dùng "Hộ Chiếu Di Sản" chọn đi thẳng ${steps} bước tới ${targetNode.name}!`,
        'journey_card',
        { playerId, cardId, targetNodeId: targetId }
      );
      return { ok: true, card: cardDef, ...(this._advanceAlongGraph(player, [])) };
    }

    if (cardId === 'remote_upgrade_stage2' || cardId === 'remote_paid_upgrade') {
      const targetNodeId = params.nodeId;
      const node = this.board.getNode(targetNodeId);
      const st = this.ownership[targetNodeId];
      if (!node || node.type !== 'province' || !st || st.ownerId !== player.id) {
        return { ok: false, error: 'Hãy chọn một tỉnh bạn sở hữu để nâng cấp từ xa Bậc 2.' };
      }
      if (st.mortgaged) {
        return { ok: false, error: 'Không thể nâng cấp tỉnh đang thế chấp — hãy chuộc lại trước.' };
      }
      if (st.stage !== 1) {
        return {
          ok: false,
          error:
            st.stage === 0
              ? 'Thẻ Hành Trình này chỉ nâng tỉnh từ Bậc 1 lên Bậc 2 (hãy lên Bậc 1 khi qua Khởi Hành trước).'
              : 'Tỉnh này đã đạt từ Bậc 2 trở lên.'
        };
      }
      const nextStage = 2;
      const cost = this._calculateUpgradeCost(node, nextStage, player.upgradeDiscount);
      if (player.money < cost) {
        return { ok: false, error: `Cần ${formatXu(cost)} để xây ${node.stages[nextStage - 1].title}.` };
      }

      player.cards.splice(cardIdx, 1);
      this.cardUsedThisTurn = true;
      player.money -= cost;
      player.upgradeDiscount = 1;
      st.stage = nextStage;
      this._addBuildCost(st, nextStage, cost);

      this._pushEvent(
        `${player.name} dùng "Giấy Phép Kiến Thiết Bậc 2" xây ${node.stages[nextStage - 1].title} tại ${node.name} (-${formatXu(cost)})!`,
        'remote_upgrade',
        { playerId, nodeId: targetNodeId, stage: nextStage, cost, amount: -cost }
      );
      this._checkWinnerAndSet();
      return { ok: true, card: cardDef, nodeId: targetNodeId, stage: nextStage, cost };
    }

    if (cardId === 'toll_shield_half') {
      player.cards.splice(cardIdx, 1);
      player.hasHalfToll = true;
      const pay = this.pendingPayment;
      if (this.phase === GAME_PHASES.PAYMENT_DUE && pay) {
        // Phiếu đã hiện: giảm thẳng số tiền đang chờ trả
        pay.amount = Math.round(pay.amount * 0.5);
        pay.consumeHalfToll = true;
        pay.formulaText = `${pay.formulaText} × 50% (Quà biếu)`;
      }
      this._pushEvent(
        `${player.name} mang "Đặc Sản Quà Biếu Miền Quê" — Giảm 50% tiền thuê đất đối thủ khi ghé thăm!`,
        'journey_card',
        { playerId, cardId }
      );
      return { ok: true, card: cardDef };
    }

    if (cardId === 'build_discount_50') {
      player.cards.splice(cardIdx, 1);
      player.upgradeDiscount = 0.5;
      this._pushEvent(
        `${player.name} kích hoạt "Phiếu Trợ Giá Kiến Thiết" — Giảm 50% chi phí nâng cấp Địa danh kế tiếp!`,
        'journey_card',
        { playerId, cardId }
      );
      return { ok: true, card: cardDef };
    }

    if (cardId === 'tax_amnesty_shield') {
      player.cards.splice(cardIdx, 1);
      player.hasTaxShield = true;
      let stormRelief = 0;
      if (this.weather === 'storm') {
        stormRelief = 50;
        player.money += stormRelief;
      }
      this._pushEvent(
        `${player.name} bật "Chứng Nhận Bảo Tồn Di Sản" (Miễn 100% Thuế lượt này${stormRelief ? ' & +50 Xu hỗ trợ Mưa Bão' : ''})!`,
        'journey_card',
        { playerId, cardId, stormRelief, ...(stormRelief ? { amount: stormRelief } : {}) }
      );
      if (this.phase === GAME_PHASES.PAYMENT_DUE) {
        this.pendingPayment = null;
        this._exemptTax(player);
      }
      return { ok: true, card: cardDef, stormRelief };
    }

    if (cardId === 'free_flight_voucher') {
      const targetAirportId = params.targetAirportId;
      if (targetAirportId) {
        const targetNode = this.board.getNode(targetAirportId);
        if (!targetNode || targetNode.type !== 'airport') {
          return { ok: false, error: 'Điểm đến của Vé Bay Miễn Phí phải là 1 trong 4 Sân bay Quốc tế.' };
        }
        if (targetAirportId === player.nodeId) {
          return { ok: false, error: 'Bạn đang đứng ở sân bay này rồi, hãy chọn sân bay khác.' };
        }
        const all = this.board.getAllNodes();
        const fromId = player.nodeId;
        const curIdx = all.findIndex((n) => n.id === fromId);
        const tgtIdx = all.findIndex((n) => n.id === targetAirportId);

        player.cards.splice(cardIdx, 1);
        this.cardUsedThisTurn = true;
        player.nodeId = targetAirportId;
        const crossesGo = tgtIdx !== -1 && curIdx !== -1 && tgtIdx < curIdx;
        if (crossesGo && this.eco.airportFlightGrantsPassGo !== false) {
          this._applyPassGoEffects(player);
        }
        this._recordLastMove(player.id, [targetAirportId], 'fly', fromId);
        this._pushEvent(
          `${player.name} dùng "Vé Máy Bay Khứ Hồi Miễn Phí" bay thẳng tới ${targetNode.name}!`,
          'airport_fly',
          { playerId, from: fromId, to: targetAirportId, nodeId: targetAirportId, crossesGo, ticketFee: 0, amount: 0 }
        );
        this._resolveLanding(player, 0);
        return { ok: true, card: cardDef, targetAirportId, crossesGo, phase: this.phase };
      }
      player.cards.splice(cardIdx, 1);
      player.hasFreeFlight = true;
      this._pushEvent(
        `${player.name} kích hoạt "Vé Bay Miễn Phí" — Miễn vé 50 Xu cho chuyến bay kế tiếp!`,
        'journey_card',
        { playerId, cardId }
      );
      return { ok: true, card: cardDef };
    }

    return { ok: false, error: 'Thẻ này chưa hỗ trợ kích hoạt ở pha hiện tại.' };
  }

  /**
   * Bot dùng thẻ đang giữ khi thẻ có lợi rõ ràng. Mỗi nhịp tối đa một thẻ.
   * @returns {boolean} true nếu vừa dùng một thẻ
   */
  useBotHeldCard(botId) {
    const bot = this.getPlayer(botId);
    if (!bot?.isBot || bot.inJail || !bot.cards.length) return false;
    const has = (id) => bot.cards.includes(id);
    const play = (id, params) => this.useJourneyCard(botId, id, params).ok;

    if (this.phase === GAME_PHASES.PAYMENT_DUE) {
      const isToll = this.pendingPayment?.kind === 'toll';
      const cardId = isToll ? 'toll_shield_half' : 'tax_amnesty_shield';
      return has(cardId) && (!isToll || this.pendingPayment.amount >= 40) && play(cardId);
    }
    if (this.phase === GAME_PHASES.LAND_RESOLVE) {
      const node = this.board.getNode(bot.nodeId);
      const st = this.ownership[node.id];
      if (!has('build_discount_50') || node.type !== 'province' || st?.ownerId !== botId || st.mortgaged || st.stage >= 3) return false;
      return bot.money >= this._calculateUpgradeCost(node, st.stage + 1, 0.5) && play('build_discount_50');
    }
    if (this.phase !== GAME_PHASES.PRE_ROLL || this.cardUsedThisTurn) return false;

    if (has('remote_upgrade_stage2')) {
      const target = this.board
        .getNodesByType('province')
        .find((n) => {
          const st = this.ownership[n.id];
          return st?.ownerId === botId && st.stage === 1 && !st.mortgaged
            && bot.money >= this._calculateUpgradeCost(n, 2, bot.upgradeDiscount) + 200;
        });
      if (target) return play('remote_upgrade_stage2', { nodeId: target.id });
    }
    const canBuy = (n) => !this.ownership[n.id] && bot.money >= (n.price || 0) + 200;
    if (has('choose_destination')) {
      // Đi tới tỉnh trống cùng cụm màu với tỉnh mình đã có
      const mine = new Set(this.board.getNodesByType('province').filter((n) => this.ownership[n.id]?.ownerId === botId).map((n) => n.cluster));
      const target = this.board.getNodesByType('province').find((n) => mine.has(n.cluster) && canBuy(n));
      if (target) return play('choose_destination', { targetNodeId: target.id });
    }
    if (has('free_flight_voucher')) {
      const target = this.board.getNodesByType('airport').find((n) => n.id !== bot.nodeId && canBuy(n));
      if (target) return play('free_flight_voucher', { targetAirportId: target.id });
    }
    return false;
  }

  // ============================================================================
  // QUAY TRỐNG ĐỒNG 14 Ô (ĐÔI ⭐, 3 LẦN ĐÔI -> BẾN PHÀ, 12⭐ RỜI BẾN) & DI CHUYỂN
  // ============================================================================

  _spinBronzeDrumV4() {
    const diceCfg = this.meta?.dice || {};
    const segments = diceCfg.segments || [12, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, 5, 3];
    const doubleSlots = new Set(diceCfg.doubleSlots || [0, 3]);
    const jailBreakSlot = typeof diceCfg.jailBreakSlot === 'number' ? diceCfg.jailBreakSlot : 0;

    const slotIndex = Math.floor(this.rng() * segments.length);
    const baseSteps = Number(segments[slotIndex]) || 7;
    const isDouble = doubleSlots.has(slotIndex);
    const isJailBreak = slotIndex === jailBreakSlot;

    return {
      mode: diceCfg.mode || 'bronze_drum_v4',
      slotIndex,
      numberSlotIndex: slotIndex,
      bonusTriggered: isDouble,
      isDouble,
      isJailBreak,
      total: baseSteps,
      die1: Math.floor(baseSteps / 2),
      die2: baseSteps - Math.floor(baseSteps / 2)
    };
  }

  rollAndMove(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.PRE_ROLL]);
    if (!guard.ok) return guard;
    const player = guard.player;

    this.diceSeq += 1;
    const spin = this._spinBronzeDrumV4();
    const maxDoubles = this.eco.maxConsecutiveDoublesBeforeJail ?? 3;

    // Xử lý riêng nếu đang chờ chuyến tại Bến Phà Chờ Gió
    if (player.inJail) {
      this.lastDice = {
        ...spin,
        finalSteps: spin.total,
        extraTurn: false,
        inJailRoll: true,
        seq: this.diceSeq
      };

      if (spin.isJailBreak) {
        player.inJail = false;
        player.jailTurns = 0;
        player.consecutiveDoubles = 0;
        player.bonusTurnPending = false;
        this.lastRollSteps = spin.total;
        this.remainingSteps = spin.total;
        this._pushEvent(
          `${player.name} quay Vòng Quay Di Sản trúng đúng 12⭐ — Rời Bến Phà Chờ Gió miễn phí và đi ${spin.total} bước!`,
          'jail_break_roll',
          { playerId, dice: this.lastDice }
        );
        return this._advanceAlongGraph(player, []);
      }

      player.jailTurns += 1;
      player.bonusTurnPending = false;
      player.consecutiveDoubles = 0;

      const maxJailTurns = this.eco.maxJailTurns ?? 3;
      if (player.jailTurns >= maxJailTurns) {
        const bail = this.eco.jailBailFee ?? 50;
        player.money -= bail;
        this.festivalPot += bail;
        player.inJail = false;
        player.jailTurns = 0;
        this._pushEvent(
          `${player.name} hết ${maxJailTurns} lượt chờ phà, đóng ${formatXu(bail)} vé phà đêm vào Quỹ và đi ${spin.total} bước.`,
          'jail_forced_bail',
          { playerId, bail, amount: -bail, dice: this.lastDice }
        );
        if (this._handleNegativeBalanceIfNeeded(player, null)) {
          return { ok: true, forcedBailDebt: true, phase: this.phase };
        }
        this.lastRollSteps = spin.total;
        this.remainingSteps = spin.total;
        return this._advanceAlongGraph(player, []);
      }

      this._pushEvent(
        `${player.name} quay được ${spin.total} (chưa trúng 12⭐), tiếp tục chờ tại Bến Phà Chờ Gió (${player.jailTurns}/${maxJailTurns}).`,
        'jail_stay',
        { playerId, jailTurns: player.jailTurns, dice: this.lastDice }
      );
      this.phase = GAME_PHASES.TURN_END;
      return { ok: true, stayedInJail: true, jailTurns: player.jailTurns, phase: this.phase };
    }

    // Kiểm tra luật 3 lần Đôi ⭐ liên tiếp -> Tới Bến Phà Chờ Gió
    if (spin.isDouble) {
      player.consecutiveDoubles += 1;
      if (player.consecutiveDoubles >= maxDoubles) {
        this.lastDice = {
          ...spin,
          finalSteps: spin.total,
          extraTurn: false,
          tripleDoubleJail: true,
          seq: this.diceSeq
        };
        this._pushEvent(
          `${player.name} quay trúng ${spin.total}⭐ (lần Đôi thứ ${maxDoubles} liên tiếp)!`,
          'roll',
          { playerId, dice: this.lastDice }
        );
        this._sendToJail(player, '3_doubles');
        return { ok: true, sentToJail: true, reason: '3_doubles', phase: this.phase };
      }
      player.bonusTurnPending = true;
    } else {
      player.consecutiveDoubles = 0;
      player.bonusTurnPending = false;
    }

    const steps = spin.total + this.extraStepsThisTurn;
    this.lastRollSteps = spin.total;
    this.lastDice = {
      ...spin,
      extraSteps: this.extraStepsThisTurn,
      extraTurn: Boolean(player.bonusTurnPending),
      finalSteps: steps,
      seq: this.diceSeq
    };
    this.remainingSteps = steps;

    const rollMsg = spin.isDouble
      ? `${player.name} quay trúng ĐÔI ${spin.total}⭐ — đi ${steps} bước & ĐƯỢC THÊM 1 LƯỢT!`
      : `${player.name} quay Vòng Quay Di Sản được ${steps} bước.`;

    this._pushEvent(rollMsg, 'roll', { playerId, dice: this.lastDice });
    return this._advanceAlongGraph(player, []);
  }

  chooseBranch(playerId, nextNodeId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.JUNCTION_CHOICE]);
    if (!guard.ok) return guard;
    const player = guard.player;

    const current = this.board.getNode(player.nodeId);
    if (!current.nextNodes.includes(nextNodeId)) {
      return { ok: false, error: 'Nhánh rẽ không hợp lệ từ vị trí hiện tại.' };
    }

    this._stepToNode(player, nextNodeId, this.remainingSteps === 1);
    this.remainingSteps -= 1;
    this.pendingBranches = [];

    const nextDef = this.board.getNode(nextNodeId);
    this._pushEvent(`${player.name} rẽ hướng vào "${nextDef.name}".`, 'branch_choice', {
      playerId,
      nodeId: nextNodeId
    });

    return this._advanceAlongGraph(player, [nextNodeId]);
  }

  autoResolveJunction() {
    if (this.phase !== GAME_PHASES.JUNCTION_CHOICE) {
      return { ok: false, error: 'Không ở trạng thái chờ chọn nhánh.' };
    }
    const player = this.getCurrentPlayer();
    const firstOption = this.pendingBranches[0]?.id || this.board.getNode(player.nodeId).nextNodes[0];
    return this.chooseBranch(player.id, firstOption);
  }

  _recordLastMove(playerId, pathList, mode = 'walk', fromNodeId = null) {
    if (!Array.isArray(pathList) || pathList.length === 0) return;
    this.moveSeq += 1;
    this.lastMove = {
      seq: this.moveSeq,
      playerId,
      path: pathList.slice(),
      mode,
      ...(fromNodeId ? { fromNodeId } : {})
    };
  }

  _advanceAlongGraph(player, movePath = []) {
    while (this.remainingSteps > 0) {
      const curNode = this.board.getNode(player.nodeId);
      if (this.board.isJunction(curNode.id)) {
        this._recordLastMove(player.id, movePath, 'walk');
        this.phase = GAME_PHASES.JUNCTION_CHOICE;
        this.pendingBranches = curNode.nextNodes.map((nid) => {
          const target = this.board.getNode(nid);
          return {
            id: nid,
            name: target.name,
            label: (curNode.branchLabels && curNode.branchLabels[nid]) || target.name
          };
        });
        return {
          ok: true,
          pausedAtJunction: true,
          remainingSteps: this.remainingSteps,
          pendingBranches: this.pendingBranches
        };
      }

      const nextId = curNode.nextNodes[0];
      const isFinalStep = this.remainingSteps === 1;
      this._stepToNode(player, nextId, isFinalStep);
      movePath.push(nextId);
      this.remainingSteps -= 1;
    }

    const landedBeforeCard = player.nodeId;
    this._recordLastMove(player.id, movePath, 'walk');
    this._resolveLanding(player, 0);
    if (player.nodeId !== landedBeforeCard && this.phase !== GAME_PHASES.TURN_END) {
      if (this.lastMove && this.lastMove.playerId === player.id && this.lastMove.mode !== 'jail') {
        this.lastMove.cardJump = { from: landedBeforeCard, to: player.nodeId };
      }
    }
    return {
      ok: true,
      pausedAtJunction: false,
      landedNodeId: player.nodeId,
      phase: this.phase
    };
  }

  _applyPassGoEffects(player) {
    player.laps += 1;
    let exportBonus = 0;
    let extremeOwned = 0;
    for (const n of this.board.getAllNodes()) {
      const st = this.ownership[n.id];
      if (st && st.ownerId === player.id && !st.mortgaged) {
        if (n.trait === 'industrial_border') {
          exportBonus += this.eco.industrialExportBonusPerProvince || 0;
        }
        if (n.type === 'extreme_point') {
          extremeOwned += 1;
        }
      }
    }
    const extremeBonus = extremeOwned * (this.eco.extremePointPassGoBonus || 0);
    const holiday = passGoGift(this.meta.yearCalendar, this.month);
    const totalGain = (this.eco.passGoSalary || 200) + exportBonus + extremeBonus + (holiday?.amount || 0);
    player.money += totalGain;
    player.pendingRemoteUpgrades += this.eco.remoteUpgradeAllowanceOnGo || 1;
    player.remoteUpgradeMaxStage = this.eco.remoteUpgradeMaxStageOnGo || 1;

    this._pushEvent(
      `${player.name} qua Khởi Hành (+${formatXu(totalGain)} lương & lợi tức${holiday ? `, có ${formatXu(holiday.amount)} mừng ${holiday.festival.title}` : ''}).`,
      'pass_go',
      { playerId: player.id, nodeId: this.board.getStartNodeId(), totalGain, amount: totalGain, ...(holiday ? { holidayGift: holiday.amount } : {}) }
    );
  }

  _stepToNode(player, nextNodeId, isFinalStep) {
    player.nodeId = nextNodeId;
    player.stepsMoved += 1;
    const node = this.board.getNode(nextNodeId);

    if (nextNodeId === this.board.getStartNodeId()) {
      this._applyPassGoEffects(player);
      return;
    }

    if (!isFinalStep && node.trait === 'metro_hub' && this.eco.remoteUpgradeOnHubVisit) {
      const st = this.ownership[node.id];
      if (st && st.ownerId === player.id && !st.mortgaged) {
        player.pendingRemoteUpgrades += 1;
      }
    }
  }

  _grantHeldCard(player, cardId) {
    const maxHand = this.eco.highlandCardMaxHand || 4;
    if (player.cards.length >= maxHand) {
      const bonus = this.eco.highlandOverflowBonus || 30;
      player.money += bonus;
      return { overflowBonus: bonus };
    }
    const def = cardId
      ? this.journeyItemMap.get(cardId)
      : (this.cardsData.journeyItems || [])[Math.floor(this.rng() * (this.cardsData.journeyItems || []).length)];
    if (!def) return { card: null };
    player.cards.push(def.id);
    return { card: def };
  }

  _countOwnedExtreme(playerId, onlyActive = false) {
    let count = 0;
    for (const n of this.board.getNodesByType('extreme_point')) {
      const st = this.ownership[n.id];
      if (st && st.ownerId === playerId && (!onlyActive || !st.mortgaged)) count += 1;
    }
    return count;
  }

  // ============================================================================
  // TÍNH PHÍ THAM QUAN (4 BẬC ĐỊA DANH + THẾ CHẤP + LỊCH 4 MÙA)
  // ============================================================================

  calculateToll(node, rollSteps = this.lastRollSteps) {
    const st = this.ownership[node.id];
    if (!st || st.mortgaged) return 0;

    if (node.type === 'extreme_point') {
      const count = Math.max(1, this._countOwnedExtreme(st.ownerId, true));
      const mult = this.eco.extremePointRollMultiplierPerOwned || 10;
      const steps = Math.max(3, Number(rollSteps) || this.lastRollSteps || 7);
      return count * mult * steps;
    }

    if (node.type === 'airport') {
      let airportCount = 0;
      for (const a of this.board.getNodesByType('airport')) {
        const ast = this.ownership[a.id];
        if (ast && ast.ownerId === st.ownerId && !ast.mortgaged) airportCount += 1;
      }
      const scale = this.eco.airportTolls || [0, 25, 50, 100, 200];
      return scale[Math.min(Math.max(1, airportCount), scale.length - 1)];
    }

    if (node.type !== 'province') return 0;

    const clusterNodes = this.board.getClusterNodes(node.cluster);
    const hasFullCluster =
      clusterNodes.length > 0 &&
      clusterNodes.every((m) => this.ownership[m.id]?.ownerId === st.ownerId && !this.ownership[m.id]?.mortgaged);

    let toll = st.stage <= 0 ? (node.baseToll || 10) : node.stages[st.stage - 1].toll;

    if (hasFullCluster) {
      toll = Math.round(toll * (st.stage <= 0 ? 2.0 : (this.eco.fullClusterRentMultiplier || 1.5)));
    }

    // Nội tại Miệt vườn miễn giảm mùa bão & cộng hưởng chuỗi
    if (node.trait === 'mekong_orchard') {
      let mekongOwned = 0;
      for (const n of this.board.getNodesByTrait('mekong_orchard')) {
        const mst = this.ownership[n.id];
        if (mst && mst.ownerId === st.ownerId && !mst.mortgaged) mekongOwned += 1;
      }
      if (mekongOwned > 1) {
        toll = Math.round(toll * (1 + (mekongOwned - 1) * (this.eco.mekongChainBonusPerProvince || 0.2)));
      }
    }

    // Lễ hội và thời tiết của vùng trong tháng
    const { pct } = this.getTollChange(node);
    if (pct) toll = Math.round(toll * (1 + pct / 100));

    return toll;
  }

  /** Tiền tham quan tháng này tăng giảm bao nhiêu phần trăm và vì sao (xem YearCalendar.mjs). */
  getTollChange(node) {
    return tollChange(this.meta.yearCalendar, node, this.month, this.weather);
  }

  /** Câu báo đầu tháng: nơi mở hội, vùng có bão, thưởng dịp Tết. */
  _describeMonth() {
    const cal = this.meta.yearCalendar;
    if (!cal) return '';
    const nameOf = (id) => this.board.getNode(id)?.name || '';
    const out = [];
    const hosts = [...new Set(festivalsIn(cal, this.month).filter((f) => f.nodeId).map((f) => nameOf(f.nodeId)))];
    if (hosts.length) {
      const more = hosts.length > 3 ? ` và ${hosts.length - 3} nơi khác` : '';
      out.push(`${hosts.slice(0, 3).join(', ')}${more} mở hội, tiền tham quan ${signedPct(cal.rules.festivalTollPct)}`);
    }
    if (this.weather === 'storm') {
      const zone = cal.zones[zoneIdOf(cal, landfallNode(cal, this.month))];
      if (zone) out.push(`Bão vào ${zone.name}, tiền tham quan ${signedPct(cal.rules.weather.bao.pct)}`);
    }
    const gift = passGoGift(cal, this.month);
    if (gift) out.push(`${gift.festival.title}: qua Khởi Hành thêm ${formatXu(gift.amount)}`);
    return out.join('. ');
  }

  _calculateUpgradeCost(node, nextStage, discountFactor = 1) {
    return upgradeCostOf(node, nextStage, this.eco, discountFactor);
  }

  _canRaiseFunds(playerId) {
    for (const [nid, st] of Object.entries(this.ownership)) {
      if (st.ownerId !== playerId) continue;
      if (st.stage > 0 && this.board.getNode(nid)?.type === 'province') return true;
      if (!st.mortgaged) return true;
    }
    return false;
  }

  _handleNegativeBalanceIfNeeded(player, creditorId = null) {
    if (player.money >= 0 || player.bankrupt) return false;
    if (this._canRaiseFunds(player.id)) {
      this.debtContext = { playerId: player.id, creditorId };
      this.phase = GAME_PHASES.DEBT_RESOLVE;
      this._pushEvent(
        `${player.name} đang âm ${formatXu(Math.abs(player.money))}! Cần bán địa danh hoặc thế chấp đất để trả nợ.`,
        'debt_warning',
        { playerId: player.id, deficit: Math.abs(player.money), creditorId }
      );
      return true;
    }
    this._declareBankruptForPlayer(player, creditorId);
    return true;
  }

  _startNextBankruptSaleAuction() {
    while (this.bankruptSaleQueue.length > 0) {
      const nodeId = this.bankruptSaleQueue.shift();
      const node = this.board.getNode(nodeId);
      if (!node || this.ownership[nodeId]) continue;

      const aliveIds = this.players.filter((p) => !p.bankrupt).map((p) => p.id);
      if (aliveIds.length < 2) {
        this.bankruptSaleQueue = [];
        return false;
      }

      const startPrice = Math.max(
        10,
        Math.round(((node.price || 100) * 0.5) / 10) * 10
      );
      this.auction = {
        nodeId: node.id,
        isBankruptSale: true,
        sellerName: this.bankruptSaleSellerName || 'Người chơi phá sản',
        remainingCount: this.bankruptSaleQueue.length,
        startPrice,
        currentBid: 0,
        highestBidderId: null,
        activeBidders: aliveIds,
        currentBidderIdx: 0,
        minIncrement: this.eco.auctionMinIncrement || 10
      };
      this.phase = GAME_PHASES.AUCTION;
      this._pushEvent(
        `🏷️ Bảng Sale Phá Sản (${this.auction.sellerName}): Mở đấu giá "${node.name}" từ ${formatXu(startPrice)}!`,
        'auction_start',
        { nodeId: node.id, isBankruptSale: true, startPrice }
      );
      return true;
    }
    this.bankruptSaleSellerName = null;
    return false;
  }

  _declareBankruptForPlayer(player, creditorId = null) {
    if (!player || player.bankrupt) return;
    const creditor = creditorId ? this.getPlayer(creditorId) : null;
    const liquidatedNodes = Object.keys(this.ownership).filter(
      (nid) => this.ownership[nid].ownerId === player.id
    );
    const remainingAlive = this.players.filter((p) => !p.bankrupt && p.id !== player.id);
    const runSaleAuction =
      this.auctionBankruptProperties &&
      liquidatedNodes.length > 0 &&
      remainingAlive.length >= 2;

    if (runSaleAuction) {
      for (const nid of liquidatedNodes) {
        delete this.ownership[nid];
      }
    } else {
      const transferToCreditor = Boolean(creditor && !creditor.bankrupt && creditor.id !== player.id);
      for (const nid of liquidatedNodes) {
        const st = this.ownership[nid];
        if (transferToCreditor) {
          st.ownerId = creditor.id;
          st.stage = this.board.getNode(nid)?.type === 'province' ? 0 : 1;
          st.invested = this.board.getNode(nid)?.price || 0; // nhà đã mất, giá mua đứt về giá đất
          delete st.buildCosts;
        } else {
          delete this.ownership[nid];
        }
      }
      if (transferToCreditor && player.cards.length > 0) {
        for (const cid of player.cards) {
          if (creditor.cards.length < (this.eco.highlandCardMaxHand || 4)) {
            creditor.cards.push(cid);
          }
        }
      }
    }

    if (this.pendingPayment?.playerId === player.id) this.pendingPayment = null;
    if (this.pendingCardPick?.playerId === player.id) this.pendingCardPick = null;
    if (this.pendingTrade && (this.pendingTrade.fromId === player.id || this.pendingTrade.toId === player.id)) {
      this.pendingTrade = null;
    }

    const activeBefore = this.getCurrentPlayer();
    const wasActive = activeBefore?.id === player.id;
    const resumePhase = this.phase;

    player.cards = [];
    player.money = 0;
    player.bankrupt = true;
    player.bonusTurnPending = false;
    this.debtContext = null;

    this._pushEvent(
      `${player.name} đã PHÁ SẢN${!runSaleAuction && creditor && !creditor.bankrupt ? ` (chuyển giao tài sản cho ${creditor.name})` : ''}!`,
      'bankrupt',
      {
        playerId: player.id,
        creditorId: !runSaleAuction && creditor && !creditor.bankrupt ? creditor.id : null,
        saleAuctionCount: runSaleAuction ? liquidatedNodes.length : 0
      }
    );

    if (this.auction && this.phase === GAME_PHASES.AUCTION) {
      const bIdx = this.auction.activeBidders.indexOf(player.id);
      if (bIdx !== -1) {
        this.auction.activeBidders.splice(bIdx, 1);
        if (bIdx < this.auction.currentBidderIdx) {
          this.auction.currentBidderIdx -= 1;
        }
        if (this.auction.highestBidderId === player.id) {
          this.auction.highestBidderId = null;
          this.auction.currentBid = 0;
        }
        if (this.auction.activeBidders.length > 0) {
          this.auction.currentBidderIdx %= this.auction.activeBidders.length;
        } else {
          this.auction.currentBidderIdx = 0;
        }
      }
    }

    this._checkWinnerAndSet();
    if (this.phase === GAME_PHASES.GAME_OVER) {
      this.bankruptSaleQueue = [];
      this.bankruptSaleSellerName = null;
      this.bankruptSaleResume = null;
      this.auction = null;
      return;
    }

    if (runSaleAuction) {
      this.bankruptSaleQueue.push(...liquidatedNodes);
      this.bankruptSaleSellerName = player.name;
      if (this.phase !== GAME_PHASES.AUCTION) {
        this.bankruptSaleResume = {
          wasActive,
          activeId: activeBefore?.id || null,
          prevPhase: resumePhase
        };
        this._pushEvent(
          `🏷️ Toàn bộ ${liquidatedNodes.length} tài sản của ${player.name} được đưa lên Bảng Sale Đấu Giá!`,
          'bankrupt_sale_start',
          { playerId: player.id, sellerName: player.name, nodeIds: liquidatedNodes }
        );
        this._startNextBankruptSaleAuction();
        return;
      }
      this._pushEvent(
        `🏷️ Toàn bộ ${liquidatedNodes.length} tài sản của ${player.name} được xếp hàng vào Bảng Sale Đấu Giá!`,
        'bankrupt_sale_start',
        { playerId: player.id, sellerName: player.name, nodeIds: liquidatedNodes, queued: true }
      );
      if (!this.bankruptSaleResume) {
        this.bankruptSaleResume = {
          wasActive,
          activeId: activeBefore?.id || null,
          prevPhase: GAME_PHASES.TURN_END
        };
      } else if (wasActive) {
        this.bankruptSaleResume.wasActive = true;
      }
    } else if (wasActive && this.phase === GAME_PHASES.AUCTION) {
      if (!this.bankruptSaleResume) {
        this.bankruptSaleResume = {
          wasActive: true,
          activeId: activeBefore?.id || null,
          prevPhase: resumePhase
        };
      } else {
        this.bankruptSaleResume.wasActive = true;
      }
    }

    if (
      this.auction &&
      this.phase === GAME_PHASES.AUCTION &&
      (this.auction.activeBidders.length === 0 ||
        (this.auction.activeBidders.length === 1 &&
          this.auction.highestBidderId === this.auction.activeBidders[0]))
    ) {
      this._finalizeAuction();
      return;
    }

    if (wasActive && this.phase !== GAME_PHASES.AUCTION) {
      this._advanceTurnToNextPlayer();
    }
  }

  declareBankruptcy(playerId) {
    if (this.phase === GAME_PHASES.WAITING || this.phase === GAME_PHASES.GAME_OVER) {
      return { ok: false, error: 'Ván đấu chưa bắt đầu hoặc đã kết thúc.' };
    }
    const player = this.getPlayer(playerId);
    if (!player || player.bankrupt) {
      return { ok: false, error: 'Người chơi không hợp lệ hoặc đã phá sản.' };
    }
    const creditorId = this.debtContext?.creditorId || this.pendingPayment?.creditorId || null;
    this._declareBankruptForPlayer(player, creditorId);
    return { ok: true, phase: this.phase };
  }

  autoResolveDebt(playerId) {
    const player = this.getPlayer(playerId);
    if (!player || player.bankrupt) return { ok: false, error: 'Người chơi không hợp lệ.' };

    let safety = 0;
    while (player.money < 0 && safety < 120) {
      safety += 1;
      // 1. Ưu tiên bán địa danh trên các tỉnh đang có stage > 0 (bán tỉnh rẻ/cấp thấp trước)
      const withStage = Object.keys(this.ownership)
        .filter((nid) => {
          const n = this.board.getNode(nid);
          const st = this.ownership[nid];
          return st.ownerId === playerId && n?.type === 'province' && st.stage > 0;
        })
        .sort((a, b) => this.ownership[a].stage - this.ownership[b].stage);

      if (withStage.length > 0) {
        this.sellLandmark(playerId, withStage[0]);
        continue;
      }

      // 2. Sau đó thế chấp đất trống / sân bay / cực
      const mortgageable = Object.keys(this.ownership)
        .filter((nid) => {
          const st = this.ownership[nid];
          return st.ownerId === playerId && !st.mortgaged;
        })
        .sort((a, b) => (this.board.getNode(a)?.price || 0) - (this.board.getNode(b)?.price || 0));

      if (mortgageable.length > 0) {
        this.mortgageProperty(playerId, mortgageable[0]);
        continue;
      }

      break;
    }

    if (player.money < 0) {
      this._declareBankruptForPlayer(player, this.debtContext?.creditorId || null);
      return { ok: true, bankrupt: true, phase: this.phase };
    }

    if (this.phase === GAME_PHASES.DEBT_RESOLVE) {
      this.debtContext = null;
      this.phase = GAME_PHASES.TURN_END;
    }
    return { ok: true, bankrupt: false, phase: this.phase, money: player.money };
  }

  // ============================================================================
  // ĐÁP Ô ĐẤT (LANDING RESOLUTION) & THẺ HÀNH TRÌNH / THẺ LỄ HỘI
  // ============================================================================

  _exemptTax(player) {
    const node = this.board.getNode(player.nodeId);
    player.hasTaxShield = false;
    this._pushEvent(
      `${player.name} xuất trình "Chứng Nhận Bảo Tồn Di Sản" — Miễn 100% ${node.name}!`,
      'tax_exempt',
      { playerId: player.id, nodeId: node.id, taxAmt: 0 }
    );
    this._transitionAfterAction(player);
  }

  _resolveLanding(player, cardDepth = 0) {
    const node = this.board.getNode(player.nodeId);
    const st = this.ownership[node.id];

    if (node.type === 'go_to_jail') {
      this._sendToJail(player, 'go_to_jail');
      return;
    }

    if (node.type === 'jail' || node.type === 'go') {
      this._transitionAfterAction(player);
      return;
    }

    if (node.type === 'parking') {
      const potShare = Math.round(this.festivalPot * (this.eco.festivalPotPayoutRatio ?? 1.0));
      this.festivalPot -= potShare;
      const gain = (node.restBonus ?? this.eco.parkingRestBonus ?? 0) + potShare;
      player.money += gain;
      this._pushEvent(
        `${player.name} nghỉ tại ${node.name}, nhận trọn +${formatXu(gain)} từ Quỹ Thuế & Tiền Phạt!`,
        'parking',
        { playerId: player.id, nodeId: node.id, gain, potShare, amount: gain }
      );
      this._transitionAfterAction(player);
      return;
    }

    if (node.type === 'tax') {
      if (player.hasTaxShield) {
        this._exemptTax(player);
        return;
      }
      const taxAmt = node.taxAmount ?? 100;
      if (this.confirmPaymentBeforeDeduct) {
        this.pendingPayment = {
          playerId: player.id,
          kind: 'tax',
          nodeId: node.id,
          nodeName: node.name,
          amount: taxAmt,
          consumeHalfToll: false,
          creditorId: null,
          creditorName: 'Quỹ Trạm Nghỉ Cao Tốc',
          formulaText: `Thuế cố định ${formatXu(taxAmt)} nộp vào Quỹ Trạm Nghỉ`,
          canTakeoverAfter: false,
          isAirportAfter: false
        };
        this.phase = GAME_PHASES.PAYMENT_DUE;
        return;
      }
      player.money -= taxAmt;
      this.festivalPot += taxAmt;
      this._pushEvent(
        `${player.name} đóng ${formatXu(taxAmt)} (${node.name}) vào Quỹ Trạm Nghỉ Cao Tốc.`,
        'tax',
        { playerId: player.id, nodeId: node.id, taxAmt, amount: -taxAmt }
      );
      if (!this._handleNegativeBalanceIfNeeded(player, null)) {
        this._checkWinnerAndSet();
        if (this.phase !== GAME_PHASES.GAME_OVER) this._transitionAfterAction(player);
      }
      return;
    }

    if (node.type === 'chance' || node.type === 'chest') {
      const deck = node.type === 'chance' ? this.cardsData.chance : this.cardsData.chest;
      if (cardDepth === 0 && this.eco.interactiveCardPick !== false && !this.autoPickCards) {
        const pool = deck.slice();
        for (let k = pool.length - 1; k > 0; k--) {
          const j = Math.floor(this.rng() * (k + 1));
          [pool[k], pool[j]] = [pool[j], pool[k]];
        }
        const options = pool.slice(0, Math.min(5, pool.length));
        this.pendingCardPick = {
          playerId: player.id,
          deck: node.type,
          optionsCount: options.length,
          _options: options
        };
        this.phase = GAME_PHASES.CARD_PICK;
        return;
      }
      const card = deck[Math.floor(this.rng() * deck.length)];
      this._applyCardAction(player, card, node.type, cardDepth);
      return;
    }

    const gift = visitGift(this.meta.yearCalendar, node.id, this.month);
    if (gift) {
      player.money += gift.amount;
      this._pushEvent(
        `${player.name} đến ${node.name} đúng dịp ${gift.festival.title}, nhận quà +${formatXu(gift.amount)}.`,
        'festival_gift',
        { playerId: player.id, nodeId: node.id, festivalId: gift.festival.id, amount: gift.amount }
      );
    }

    // Nhóm ô Tài sản (province, extreme_point, airport)
    if (!st) {
      this.phase = GAME_PHASES.LAND_RESOLVE;
      return;
    }

    if (st.ownerId === player.id) {
      if (node.type === 'province' && st.stage < 3 && !st.mortgaged) {
        this.phase = GAME_PHASES.LAND_RESOLVE;
      } else if (node.type === 'airport' && !st.mortgaged) {
        this.phase = GAME_PHASES.AIRPORT_CHOICE;
      } else {
        this._transitionAfterAction(player);
      }
      return;
    }

    // Đất thuộc đối thủ
    if (st.mortgaged) {
      this._pushEvent(
        `${player.name} dừng tại ${node.name} (đang thế chấp — miễn phí tham quan).`,
        'mortgaged_visit',
        { playerId: player.id, nodeId: node.id }
      );
      this._transitionAfterAction(player);
      return;
    }

    const owner = this.getPlayer(st.ownerId);
    let toll = this.calculateToll(node, this.lastRollSteps);
    const hasHalf = Boolean(player.hasHalfToll);
    if (hasHalf) {
      toll = Math.round(toll * 0.5);
    }

    if (this.confirmPaymentBeforeDeduct) {
      let formulaText = '';
      if (node.type === 'extreme_point') {
        const mult = this.eco.extremePointRollMultiplierPerOwned || 10;
        const cnt = this._countOwnedExtreme(st.ownerId, true);
        formulaText = `${formatXu(mult)} × ${this.lastRollSteps} bước × ${cnt} Điểm Cực${hasHalf ? ' × 50%' : ''}`;
      } else if (node.type === 'airport') {
        formulaText = `Phí đỗ Sân bay${hasHalf ? ' × 50% (Quà biếu)' : ''}`;
      } else {
        const reasons = this.getTollChange(node).parts.filter((p) => p.pct).map((p) => `${p.icon} ${p.label} ${signedPct(p.pct)}`);
        formulaText = [`Bậc S${st.stage} · Phí tham quan`, ...reasons].join(' · ') + (hasHalf ? ' × 50% (Quà biếu)' : '');
      }
      this.pendingPayment = {
        playerId: player.id,
        kind: 'toll',
        nodeId: node.id,
        nodeName: node.name,
        amount: toll,
        consumeHalfToll: hasHalf,
        creditorId: st.ownerId,
        creditorName: owner ? owner.name : 'Ngân hàng',
        formulaText,
        canTakeoverAfter: node.type === 'province' && st.stage < 3,
        isAirportAfter: node.type === 'airport'
      };
      this.phase = GAME_PHASES.PAYMENT_DUE;
      return;
    }

    if (hasHalf) {
      player.hasHalfToll = false;
    }
    player.money -= toll;
    if (owner && !owner.bankrupt) {
      owner.money += toll;
    }

    this._pushEvent(
      `${player.name} dừng tại ${node.name}, trả ${formatXu(toll)} cho ${owner ? owner.name : 'Ngân hàng'}.`,
      'pay_toll',
      { playerId: player.id, ownerId: st.ownerId, nodeId: node.id, toll, amount: -toll }
    );

    if (this._handleNegativeBalanceIfNeeded(player, st.ownerId)) {
      return;
    }
    this._checkWinnerAndSet();
    if (this.phase === GAME_PHASES.GAME_OVER) return;

    if (node.type === 'province' && st.stage < 3) {
      this.phase = GAME_PHASES.LAND_RESOLVE;
    } else if (node.type === 'airport') {
      this.phase = GAME_PHASES.AIRPORT_CHOICE;
    } else {
      this._transitionAfterAction(player);
    }
  }

  confirmPendingPayment(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.PAYMENT_DUE]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const pay = this.pendingPayment;
    this.pendingPayment = null;

    if (!pay) {
      this._transitionAfterAction(player);
      return { ok: true, phase: this.phase };
    }

    if (pay.kind === 'tax') {
      player.money -= pay.amount;
      this.festivalPot += pay.amount;
      this._pushEvent(
        `${player.name} đóng ${formatXu(pay.amount)} (${pay.nodeName}) vào Quỹ Trạm Nghỉ Cao Tốc.`,
        'tax',
        { playerId: player.id, nodeId: pay.nodeId, taxAmt: pay.amount, amount: -pay.amount }
      );
      if (this._handleNegativeBalanceIfNeeded(player, null)) {
        return { ok: true, paid: pay.amount, inDebt: true, phase: this.phase };
      }
      this._checkWinnerAndSet();
      if (this.phase !== GAME_PHASES.GAME_OVER) {
        this._transitionAfterAction(player);
      }
      return { ok: true, paid: pay.amount, phase: this.phase };
    }

    if (pay.consumeHalfToll) {
      player.hasHalfToll = false;
    }
    const owner = pay.creditorId ? this.getPlayer(pay.creditorId) : null;
    player.money -= pay.amount;
    if (owner && !owner.bankrupt) {
      owner.money += pay.amount;
    }

    this._pushEvent(
      `${player.name} dừng tại ${pay.nodeName}, trả ${formatXu(pay.amount)} cho ${owner ? owner.name : 'Ngân hàng'}.`,
      'pay_toll',
      {
        playerId: player.id,
        ownerId: pay.creditorId,
        nodeId: pay.nodeId,
        toll: pay.amount,
        formulaText: pay.formulaText,
        amount: -pay.amount
      }
    );

    if (this._handleNegativeBalanceIfNeeded(player, pay.creditorId)) {
      return { ok: true, paid: pay.amount, inDebt: true, phase: this.phase };
    }
    this._checkWinnerAndSet();
    if (this.phase === GAME_PHASES.GAME_OVER) {
      return { ok: true, paid: pay.amount, phase: this.phase };
    }

    if (pay.canTakeoverAfter) {
      this.phase = GAME_PHASES.LAND_RESOLVE;
    } else if (pay.isAirportAfter) {
      this.phase = GAME_PHASES.AIRPORT_CHOICE;
    } else {
      this._transitionAfterAction(player);
    }
    return { ok: true, paid: pay.amount, phase: this.phase };
  }

  pickPendingCard(playerId, slotIndex = 0) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.CARD_PICK]);
    if (!guard.ok) return guard;
    if (!this.pendingCardPick || this.pendingCardPick.playerId !== playerId) {
      return { ok: false, error: 'Không có lượt chọn thẻ đang chờ.' };
    }
    const { deck, _options } = this.pendingCardPick;
    const rawList = Array.isArray(_options) && _options.length > 0
      ? _options
      : (deck === 'chest' ? this.cardsData.chest : this.cardsData.chance);
    const safeSlot = Math.max(0, Math.min(rawList.length - 1, Math.floor(Number(slotIndex) || 0)));
    const chosenCard = rawList[safeSlot];
    this.pendingCardPick = null;
    this._applyCardAction(guard.player, chosenCard, deck, 0, safeSlot);
    return { ok: true, card: chosenCard, deck, slotIndex: safeSlot, phase: this.phase };
  }

  _applyCardAction(player, card, deckType = 'chance', cardDepth = 0, chosenSlot = null) {
    const moneyBefore = player.money;
    const cardEvent = this._pushEvent(`${player.name} rút thẻ "${card.title}": ${card.desc}`, 'draw_card', {
      playerId: player.id,
      cardId: card.id,
      deck: deckType,
      delta: 0,
      ...(typeof chosenSlot === 'number' ? { chosenSlot } : {})
    });

    if (card.action === 'go_to_jail') {
      this._sendToJail(player, 'card');
      return;
    }

    if (card.action === 'grant_held_card') {
      const granted = this._grantHeldCard(player, card.heldCardId);
      if (granted.overflowBonus) {
        cardEvent.text += ` Túi thẻ đã đầy nên đổi thành +${formatXu(granted.overflowBonus)}.`;
        cardEvent.data.handFull = true;
      }
      cardEvent.data.delta = player.money - moneyBefore;
      this._transitionAfterAction(player);
      return;
    }

    if (card.action === 'jump_to_go_with_card') {
      player.nodeId = this.board.getStartNodeId();
      this._applyPassGoEffects(player);
      cardEvent.data.delta = player.money - moneyBefore;
      this._transitionAfterAction(player);
      return;
    }

    if (card.action === 'jump_to_node' || card.action === 'move_relative') {
      const all = this.board.getAllNodes();
      const curIdx = all.findIndex((n) => n.id === player.nodeId);
      let targetId = card.targetNodeId;
      if (card.action === 'move_relative') {
        const steps = Number(card.steps || -3);
        const nxtIdx = ((curIdx + steps) % all.length + all.length) % all.length;
        targetId = all[nxtIdx].id;
      } else {
        const tIdx = all.findIndex((n) => n.id === targetId);
        if (tIdx !== -1 && tIdx < curIdx) {
          this._applyPassGoEffects(player);
        }
      }
      if (this.board.getNode(targetId)) {
        player.nodeId = targetId;
      }
      cardEvent.data.delta = player.money - moneyBefore;
      if (cardDepth < 1) {
        this._resolveLanding(player, cardDepth + 1);
      } else {
        this._transitionAfterAction(player);
      }
      return;
    }

    const seasonal = card.season?.months.includes(this.month) ? card.season : null;
    if (seasonal) {
      card = { ...card, amount: card.amount + seasonal.bonus };
      cardEvent.text += ` Tháng ${this.month} ${seasonal.why}: thêm ${formatXu(seasonal.bonus)}!`;
      cardEvent.data.seasonBonus = seasonal.bonus;
    }

    if (card.action === 'money') {
      player.money += card.amount;
    } else if (card.action === 'pay_to_pot') {
      player.money -= card.amount;
      this.festivalPot += card.amount;
    } else if (card.action === 'weather_bonus') {
      this.weather = card.weather || this.weather;
      player.money += card.amount || 0;
    } else if (card.action === 'collect_from_each') {
      for (const op of this.players) {
        if (op.id !== player.id && !op.bankrupt) {
          op.money -= card.amount;
          player.money += card.amount;
        }
      }
    } else if (card.action === 'pay_each_player') {
      for (const op of this.players) {
        if (op.id !== player.id && !op.bankrupt) {
          player.money -= card.amount;
          op.money += card.amount;
        }
      }
    } else if (card.action === 'pay_per_province_to_pot') {
      let ownedCount = 0;
      for (const n of this.board.getNodesByType('province')) {
        if (this.ownership[n.id]?.ownerId === player.id) ownedCount += 1;
      }
      const fee = ownedCount * card.amount;
      player.money -= fee;
      this.festivalPot += fee;
    } else if (card.action === 'repair_per_landmark') {
      let fee = 0;
      for (const n of this.board.getNodesByType('province')) {
        const st = this.ownership[n.id];
        if (!st || st.ownerId !== player.id) continue;
        if (st.stage === 1 || st.stage === 2) fee += st.stage * (card.landmarkCost || 25);
        else if (st.stage === 3) fee += card.wonderCost || 80;
      }
      player.money -= fee;
      this.festivalPot += fee;
    } else if (card.action === 'bonus_per_upgraded_province') {
      let upCount = 0;
      for (const n of this.board.getNodesByType('province')) {
        const st = this.ownership[n.id];
        if (st && st.ownerId === player.id && st.stage >= 2) upCount += 1;
      }
      player.money += upCount * card.amount;
    } else if (card.action === 'claim_festival_pot_share') {
      const share = Math.max(card.minAmount || 60, Math.round(this.festivalPot * (card.ratio || 0.35)));
      const take = Math.min(this.festivalPot, share);
      this.festivalPot -= take;
      player.money += Math.max(card.minAmount || 60, take);
    }

    cardEvent.data.delta = player.money - moneyBefore;
    if (this._handleNegativeBalanceIfNeeded(player, null)) return;
    this._checkWinnerAndSet();
    if (this.phase !== GAME_PHASES.GAME_OVER) {
      this._transitionAfterAction(player);
    }
  }

  _hasUpgradableProvince(playerId, maxTargetStage = 3) {
    return this.board.getNodesByType('province').some((n) => {
      const st = this.ownership[n.id];
      return st && st.ownerId === playerId && !st.mortgaged && st.stage < maxTargetStage;
    });
  }

  _transitionAfterAction(player) {
    const node = this.board.getNode(player.nodeId);
    if (
      node.type === 'airport' &&
      Boolean(this.ownership[node.id]) &&
      !this.ownership[node.id].mortgaged &&
      this.phase !== GAME_PHASES.AIRPORT_CHOICE &&
      this.phase !== GAME_PHASES.REMOTE_UPGRADE
    ) {
      this.phase = GAME_PHASES.AIRPORT_CHOICE;
      return;
    }
    const maxRemoteStage = player.remoteUpgradeMaxStage || this.eco.remoteUpgradeMaxStageOnGo || 1;
    if (player.pendingRemoteUpgrades > 0 && this._hasUpgradableProvince(player.id, maxRemoteStage)) {
      this.phase = GAME_PHASES.REMOTE_UPGRADE;
      return;
    }
    this.phase = GAME_PHASES.TURN_END;
  }

  // ============================================================================
  // MUA ĐẤT (STAGE 0), NÂNG ĐỊA DANH (STAGE 1..3), THẾ CHẤP & ĐẤU GIÁ
  // ============================================================================

  buyCurrentNode(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.LAND_RESOLVE]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(player.nodeId);

    if (!['province', 'extreme_point', 'airport'].includes(node.type)) {
      return { ok: false, error: 'Ô này không phải tài sản có thể mua.' };
    }
    if (this.ownership[node.id]) {
      return { ok: false, error: 'Ô đất này đã có chủ sở hữu.' };
    }
    if (player.money < node.price) {
      return { ok: false, error: 'Bạn không đủ tiền để mua ô đất này (có thể đưa ra Đấu giá).' };
    }

    const initialStage = node.type === 'province' ? 0 : 1;
    player.money -= node.price;
    this.ownership[node.id] = {
      ownerId: player.id,
      stage: initialStage,
      mortgaged: false,
      invested: node.price
    };

    const noteTxt =
      node.type === 'province'
        ? `${player.name} mua đất "${node.name}" (-${formatXu(node.price)}) — Mảnh tỉnh sáng lên trên sa bàn!`
        : `${player.name} mua "${node.name}" (-${formatXu(node.price)}) — Dựng ngay mô hình trong Lồng kính!`;

    this._pushEvent(noteTxt, 'buy', {
      playerId,
      nodeId: node.id,
      stage: initialStage,
      cost: node.price,
      amount: -node.price
    });

    this._checkWinnerAndSet();
    if (this.phase !== GAME_PHASES.GAME_OVER) {
      if (node.type === 'airport') {
        this.phase = GAME_PHASES.AIRPORT_CHOICE;
      } else {
        this._transitionAfterAction(player);
      }
    }
    return { ok: true, nodeId: node.id, stage: initialStage };
  }

  declineBuyAndStartAuction(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.LAND_RESOLVE]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(player.nodeId);

    if (!['province', 'extreme_point', 'airport'].includes(node.type)) {
      return { ok: false, error: 'Ô này không thể đấu giá.' };
    }
    if (this.ownership[node.id]) {
      return { ok: false, error: 'Ô đất đã có chủ, không thể đấu giá.' };
    }

    const aliveIds = this.players.filter((p) => !p.bankrupt).map((p) => p.id);
    if (aliveIds.length < 2) {
      this._transitionAfterAction(player);
      return { ok: true, skippedAuction: true };
    }

    // Xếp thứ tự đấu giá bắt đầu từ người kế tiếp người hiện tại
    const curPos = aliveIds.indexOf(player.id);
    const orderedBidders = [];
    for (let k = 1; k <= aliveIds.length; k++) {
      orderedBidders.push(aliveIds[(curPos + k) % aliveIds.length]);
    }

    this.auction = {
      nodeId: node.id,
      currentBid: 0,
      highestBidderId: null,
      activeBidders: orderedBidders,
      currentBidderIdx: 0,
      minIncrement: this.eco.auctionMinIncrement || 10
    };
    this.phase = GAME_PHASES.AUCTION;
    this._pushEvent(
      `${player.name} không mua "${node.name}" — Mở phiên Đấu Giá công khai!`,
      'auction_start',
      { playerId, nodeId: node.id }
    );
    return { ok: true, auction: this.auction };
  }

  getCurrentAuctionBidderId() {
    if (this.phase !== GAME_PHASES.AUCTION || !this.auction) return null;
    return this.auction.activeBidders[this.auction.currentBidderIdx] || null;
  }

  placeBid(playerId, amount) {
    if (this.phase !== GAME_PHASES.AUCTION || !this.auction) {
      return { ok: false, error: 'Hiện không có phiên đấu giá nào đang mở.' };
    }
    const expectedId = this.getCurrentAuctionBidderId();
    if (playerId !== expectedId) {
      return { ok: false, error: 'Chưa tới lượt trả giá của bạn trong phiên đấu giá.' };
    }
    const bidder = this.getPlayer(playerId);
    const minBid = this.auction.highestBidderId
      ? this.auction.currentBid + this.auction.minIncrement
      : (this.auction.startPrice || this.auction.minIncrement);
    const bidVal = Number(amount);
    if (!Number.isFinite(bidVal) || bidVal < minBid) {
      return { ok: false, error: `Giá trả tối thiểu hiện tại là ${formatXu(minBid)}.` };
    }
    if (bidder.money < bidVal) {
      return { ok: false, error: 'Bạn không đủ tiền mặt để theo mức giá này.' };
    }

    this.auction.currentBid = bidVal;
    this.auction.highestBidderId = playerId;
    this._pushEvent(`${bidder.name} trả giá ${formatXu(bidVal)}.`, 'auction_bid', {
      playerId,
      nodeId: this.auction.nodeId,
      amount: bidVal
    });

    if (this.auction.activeBidders.length === 1) {
      return this._finalizeAuction();
    }
    this.auction.currentBidderIdx =
      (this.auction.currentBidderIdx + 1) % this.auction.activeBidders.length;
    return { ok: true, auction: this.auction };
  }

  passBid(playerId) {
    if (this.phase !== GAME_PHASES.AUCTION || !this.auction) {
      return { ok: false, error: 'Hiện không có phiên đấu giá nào đang mở.' };
    }
    const expectedId = this.getCurrentAuctionBidderId();
    if (playerId !== expectedId) {
      return { ok: false, error: 'Chưa tới lượt của bạn trong phiên đấu giá.' };
    }

    const passer = this.getPlayer(playerId);
    const idx = this.auction.activeBidders.indexOf(playerId);
    this.auction.activeBidders.splice(idx, 1);
    this._pushEvent(`${passer.name} rút khỏi phiên đấu giá.`, 'auction_pass', {
      playerId,
      nodeId: this.auction.nodeId
    });

    if (this.auction.activeBidders.length === 0) {
      return this._finalizeAuction();
    }
    this.auction.currentBidderIdx %= this.auction.activeBidders.length;

    if (
      this.auction.activeBidders.length === 1 &&
      this.auction.highestBidderId === this.auction.activeBidders[0]
    ) {
      return this._finalizeAuction();
    }
    return { ok: true, auction: this.auction };
  }

  _finalizeAuction() {
    const auc = this.auction;
    const node = this.board.getNode(auc.nodeId);
    const active = this.getCurrentPlayer();
    this.auction = null;

    let winnerId = null;
    if (!auc.highestBidderId) {
      this._pushEvent(`Phiên đấu giá "${node.name}" kết thúc — không ai mua.`, 'auction_end', {
        nodeId: node.id,
        winnerId: null,
        isBankruptSale: Boolean(auc.isBankruptSale)
      });
    } else {
      const winner = this.getPlayer(auc.highestBidderId);
      winnerId = winner.id;
      const initialStage = node.type === 'province' ? 0 : 1;
      winner.money -= auc.currentBid;
      this.ownership[node.id] = {
        ownerId: winner.id,
        stage: initialStage,
        mortgaged: false,
        invested: auc.currentBid
      };

      this._pushEvent(
        `🔨 ${winner.name} thắng đấu giá "${node.name}" với giá ${formatXu(auc.currentBid)}!`,
        'auction_won',
        {
          playerId: winner.id,
          nodeId: node.id,
          price: auc.currentBid,
          amount: -auc.currentBid,
          isBankruptSale: Boolean(auc.isBankruptSale)
        }
      );
      this._checkWinnerAndSet();
    }

    if (this.phase === GAME_PHASES.GAME_OVER) {
      this.bankruptSaleQueue = [];
      this.bankruptSaleSellerName = null;
      this.bankruptSaleResume = null;
      return { ok: true, winnerId, nodeId: node.id, price: auc.currentBid || 0, phase: this.phase };
    }

    if (this.bankruptSaleQueue.length > 0 && this._startNextBankruptSaleAuction()) {
      return { ok: true, winnerId, nodeId: node.id, price: auc.currentBid || 0, phase: this.phase };
    }

    if (this.bankruptSaleResume) {
      const resume = this.bankruptSaleResume;
      this.bankruptSaleResume = null;
      if (resume.wasActive || !active || active.bankrupt) {
        this._advanceTurnToNextPlayer();
      } else if (
        [GAME_PHASES.PRE_ROLL, GAME_PHASES.CARD_PICK, GAME_PHASES.PAYMENT_DUE].includes(resume.prevPhase)
      ) {
        this.phase = resume.prevPhase;
      } else {
        this._transitionAfterAction(active);
      }
      return { ok: true, winnerId, nodeId: node.id, price: auc.currentBid || 0, phase: this.phase };
    }

    this._transitionAfterAction(active);
    return {
      ok: true,
      winnerId,
      nodeId: node.id,
      price: winnerId ? auc.currentBid : 0,
      phase: this.phase
    };
  }

  upgradeCurrentNode(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.LAND_RESOLVE]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(player.nodeId);
    const st = this.ownership[node.id];

    if (node.type !== 'province' || !st || st.ownerId !== player.id) {
      return { ok: false, error: 'Bạn không phải chủ sở hữu tỉnh này để nâng cấp.' };
    }
    if (st.mortgaged) {
      return { ok: false, error: 'Đất đang thế chấp — cần chuộc lại trước khi xây Địa danh.' };
    }
    if (st.stage >= 3) {
      return { ok: false, error: 'Tỉnh đã đạt cấp Kỳ Quan Lồng Kính (Bậc 3).' };
    }

    const nextStage = st.stage + 1;
    const cost = this._calculateUpgradeCost(node, nextStage, player.upgradeDiscount);
    if (player.money < cost) {
      return { ok: false, error: `Cần ${formatXu(cost)} để nâng cấp lên "${node.stages[nextStage - 1].title}".` };
    }

    player.money -= cost;
    player.upgradeDiscount = 1;
    st.stage = nextStage;
    this._addBuildCost(st, nextStage, cost);

    const gift = node.trait === 'highland_pass' && nextStage === 3 ? this._grantHeldCard(player) : null;

    this._pushEvent(
      `${player.name} xây dựng "${node.stages[nextStage - 1].title}" (Bậc ${nextStage}) tại ${node.name} (-${formatXu(cost)})!`,
      'upgrade',
      { playerId, nodeId: node.id, stage: nextStage, cost, amount: -cost }
    );
    if (gift?.card) {
      this._pushEvent(`${player.name} được tặng thẻ "${gift.card.name}" nhờ hoàn thành kỳ quan vùng cao!`, 'card_gift', {
        playerId,
        cardId: gift.card.id
      });
    }

    this._checkWinnerAndSet();
    if (this.phase !== GAME_PHASES.GAME_OVER) {
      this._transitionAfterAction(player);
    }
    return { ok: true, nodeId: node.id, stage: nextStage, cost };
  }

  /** Cộng tiền xây vào tiền chủ đã bỏ ra, nhớ giá thật của từng bậc để trừ lại khi bán. */
  _addBuildCost(st, stage, cost) {
    st.invested += cost;
    st.buildCosts = { ...st.buildCosts, [stage]: cost };
  }

  /** Giá mua đứt: 1,75 lần tổng tiền chủ đã bỏ ra (đất và nhà còn trên ô), làm tròn 5 Xu. Trả về 0 nếu ô không mua đứt được. */
  takeoverPriceOf(nodeId) {
    const node = this.board.getNode(nodeId);
    const st = this.ownership[nodeId];
    if (node?.type !== 'province' || !st || st.stage >= 3 || node.stages[st.stage - 1]?.isLockedWonder) return 0;
    const baseVal = Math.max(node.price || 0, st.invested || 0);
    return Math.round((baseVal * (this.eco.takeoverMultiplier || 1.75)) / 5) * 5;
  }

  takeoverCurrentNode(playerId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.LAND_RESOLVE]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(player.nodeId);
    const st = this.ownership[node.id];

    if (node.type !== 'province' || !st || st.ownerId === player.id) {
      return { ok: false, error: 'Không thể mua đứt ô đất này.' };
    }
    if (st.stage >= 3 || node.stages[st.stage - 1]?.isLockedWonder) {
      return {
        ok: false,
        error: 'Kỳ Quan Lồng Kính (Bậc 3) đã khóa độc quyền, bất khả xâm phạm!'
      };
    }

    const takeoverPrice = this.takeoverPriceOf(node.id);
    if (player.money < takeoverPrice) {
      return { ok: false, error: `Cần ${formatXu(takeoverPrice)} để mua đứt tỉnh này.` };
    }

    const oldOwner = this.getPlayer(st.ownerId);
    player.money -= takeoverPrice;
    if (oldOwner && !oldOwner.bankrupt) {
      oldOwner.money += takeoverPrice;
    }
    st.ownerId = player.id;
    st.mortgaged = false;
    st.invested = takeoverPrice;

    this._pushEvent(
      `${player.name} mua đứt "${node.name}" từ ${oldOwner ? oldOwner.name : 'chủ cũ'} với giá ${formatXu(takeoverPrice)}!`,
      'takeover',
      { playerId, ownerId: oldOwner?.id || null, nodeId: node.id, takeoverPrice, amount: -takeoverPrice }
    );

    this._checkWinnerAndSet();
    if (this.phase !== GAME_PHASES.GAME_OVER) {
      this._transitionAfterAction(player);
    }
    return { ok: true, nodeId: node.id, takeoverPrice };
  }

  mortgageProperty(playerId, nodeId) {
    const guard = this._requireActivePlayer(playerId, [
      GAME_PHASES.PRE_ROLL,
      GAME_PHASES.LAND_RESOLVE,
      GAME_PHASES.TURN_END,
      GAME_PHASES.DEBT_RESOLVE
    ]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(nodeId);
    const st = this.ownership[nodeId];

    if (!node || !st || st.ownerId !== playerId) {
      return { ok: false, error: 'Bạn không sở hữu ô đất này.' };
    }
    if (st.mortgaged) {
      return { ok: false, error: 'Ô đất này đang ở trạng thái thế chấp.' };
    }
    if (node.type === 'province' && st.stage > 0) {
      return { ok: false, error: 'Cần bán bớt Địa danh về Đất trống (Bậc 0) trước khi thế chấp.' };
    }

    const loan = Math.round((node.price || 0) * (this.eco.mortgageRatio || 0.5));
    st.mortgaged = true;
    player.money += loan;

    this._pushEvent(
      `${player.name} thế chấp "${node.name}" nhận +${formatXu(loan)}.`,
      'mortgage',
      { playerId, nodeId, loan, amount: loan }
    );

    if (this.phase === GAME_PHASES.DEBT_RESOLVE && player.money >= 0) {
      this.debtContext = null;
      this.phase = GAME_PHASES.TURN_END;
    }
    return { ok: true, nodeId, loan, money: player.money };
  }

  unmortgageProperty(playerId, nodeId) {
    const guard = this._requireActivePlayer(playerId, [
      GAME_PHASES.PRE_ROLL,
      GAME_PHASES.LAND_RESOLVE,
      GAME_PHASES.TURN_END
    ]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(nodeId);
    const st = this.ownership[nodeId];

    if (!node || !st || st.ownerId !== playerId || !st.mortgaged) {
      return { ok: false, error: 'Ô đất này không ở trạng thái thế chấp thuộc quyền bạn.' };
    }
    const baseLoan = Math.round((node.price || 0) * (this.eco.mortgageRatio || 0.5));
    const cost = Math.round(baseLoan * (1 + (this.eco.unmortgageInterestRate || 0.1)));
    if (player.money < cost) {
      return { ok: false, error: `Cần ${formatXu(cost)} để chuộc lại "${node.name}".` };
    }

    player.money -= cost;
    st.mortgaged = false;
    this._pushEvent(
      `${player.name} chuộc lại "${node.name}" (-${formatXu(cost)}).`,
      'unmortgage',
      { playerId, nodeId, cost, amount: -cost }
    );
    return { ok: true, nodeId, cost, money: player.money };
  }

  sellLandmark(playerId, nodeId) {
    const guard = this._requireActivePlayer(playerId, [
      GAME_PHASES.PRE_ROLL,
      GAME_PHASES.LAND_RESOLVE,
      GAME_PHASES.TURN_END,
      GAME_PHASES.DEBT_RESOLVE
    ]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(nodeId);
    const st = this.ownership[nodeId];

    if (!node || node.type !== 'province' || !st || st.ownerId !== playerId || st.stage < 1) {
      return { ok: false, error: 'Ô đất này chưa có Địa danh để bán.' };
    }

    const removedStage = st.stage;
    const stageDef = node.stages[removedStage - 1];
    const refund = Math.round(
      (stageDef.upgradeCost || 0) * (this.eco.landmarkSellRefundRatio || 0.5)
    );
    st.stage -= 1;
    // Nhà đã bán thì không còn tính vào tiền chủ đã bỏ ra (giá mua đứt giảm theo).
    const spent = st.buildCosts?.[removedStage] ?? upgradeCostOf(node, removedStage, this.eco);
    st.invested = Math.max(node.price || 0, (st.invested || 0) - spent);
    if (st.buildCosts) delete st.buildCosts[removedStage];
    player.money += refund;

    this._pushEvent(
      `${player.name} bán lại "${stageDef.title}" tại ${node.name} thu về +${formatXu(refund)}.`,
      'sell_landmark',
      { playerId, nodeId, removedStage, refund, amount: refund }
    );

    if (this.phase === GAME_PHASES.DEBT_RESOLVE && player.money >= 0) {
      this.debtContext = null;
      this.phase = GAME_PHASES.TURN_END;
    }
    return { ok: true, nodeId, stage: st.stage, refund, money: player.money };
  }

  // ============================================================================
  // GIAO DỊCH / THƯƠNG LƯỢNG (TRADE)
  // ============================================================================

  proposeTrade(fromId, toId, payload = {}) {
    if ([GAME_PHASES.WAITING, GAME_PHASES.GAME_OVER, GAME_PHASES.AUCTION].includes(this.phase)) {
      return { ok: false, error: 'Không thể đề nghị giao dịch ở pha hiện tại.' };
    }
    if (this.pendingTrade) {
      return { ok: false, error: 'Đang có một đề nghị giao dịch khác chờ phản hồi.' };
    }
    if (!fromId || !toId || fromId === toId) {
      return { ok: false, error: 'Đối tác giao dịch không hợp lệ.' };
    }
    const fromP = this.getPlayer(fromId);
    const toP = this.getPlayer(toId);
    if (!fromP || !toP || fromP.bankrupt || toP.bankrupt) {
      return { ok: false, error: 'Người chơi không hợp lệ hoặc đã phá sản.' };
    }

    const offerMoney = Math.max(0, Math.round(Number(payload.offerMoney || 0)));
    const requestMoney = Math.max(0, Math.round(Number(payload.requestMoney || 0)));
    const offerNodes = Array.isArray(payload.offerNodes) ? [...new Set(payload.offerNodes)] : [];
    const requestNodes = Array.isArray(payload.requestNodes) ? [...new Set(payload.requestNodes)] : [];
    const offerCards = Array.isArray(payload.offerCards) ? payload.offerCards.slice(0, 3) : [];
    const requestCards = Array.isArray(payload.requestCards) ? payload.requestCards.slice(0, 3) : [];

    if (fromP.money < offerMoney || toP.money < requestMoney) {
      return { ok: false, error: 'Số tiền mặt giao dịch vượt quá số dư hiện có.' };
    }
    for (const nid of offerNodes) {
      const st = this.ownership[nid];
      const n = this.board.getNode(nid);
      if (!st || st.ownerId !== fromId || (n?.type === 'province' && st.stage > 0)) {
        return { ok: false, error: `Tài sản "${nid}" không hợp lệ để giao dịch (chỉ đổi đất chưa xây địa danh).` };
      }
    }
    for (const nid of requestNodes) {
      const st = this.ownership[nid];
      const n = this.board.getNode(nid);
      if (!st || st.ownerId !== toId || (n?.type === 'province' && st.stage > 0)) {
        return { ok: false, error: `Tài sản yêu cầu "${nid}" không hợp lệ để giao dịch.` };
      }
    }
    for (const cid of offerCards) {
      if (!fromP.cards.includes(cid)) return { ok: false, error: 'Bạn không có thẻ đề xuất đổi.' };
    }
    for (const cid of requestCards) {
      if (!toP.cards.includes(cid)) return { ok: false, error: 'Đối tác không có thẻ bạn yêu cầu.' };
    }

    this.tradeSeq += 1;
    this.pendingTrade = {
      id: this.tradeSeq,
      fromId,
      toId,
      offerMoney,
      offerNodes,
      offerCards,
      requestMoney,
      requestNodes,
      requestCards
    };
    this._pushEvent(
      `${fromP.name} gửi đề nghị giao dịch cho ${toP.name}.`,
      'trade_proposed',
      { playerId: fromId, toId, tradeId: this.tradeSeq }
    );
    return { ok: true, trade: this.pendingTrade };
  }

  respondTrade(playerId, accept) {
    if (!this.pendingTrade) {
      return { ok: false, error: 'Không có đề nghị giao dịch nào.' };
    }
    const tr = this.pendingTrade;
    if (tr.toId !== playerId) {
      return { ok: false, error: 'Chỉ người nhận mới có quyền chấp nhận hoặc từ chối giao dịch.' };
    }
    const fromP = this.getPlayer(tr.fromId);
    const toP = this.getPlayer(tr.toId);
    this.pendingTrade = null;

    if (!accept) {
      this._pushEvent(`${toP.name} từ chối giao dịch của ${fromP.name}.`, 'trade_rejected', {
        playerId: toP.id,
        fromId: fromP.id
      });
      return { ok: true, accepted: false };
    }

    // Kiểm tra lại tính hợp lệ trước khi thực thi nguyên tử
    if (fromP.money < tr.offerMoney || toP.money < tr.requestMoney) {
      return { ok: false, error: 'Số tiền mặt không còn đủ để hoàn tất giao dịch.' };
    }
    for (const nid of tr.offerNodes) {
      if (this.ownership[nid]?.ownerId !== fromP.id) {
        return { ok: false, error: 'Quyền sở hữu tài sản đã thay đổi.' };
      }
    }
    for (const nid of tr.requestNodes) {
      if (this.ownership[nid]?.ownerId !== toP.id) {
        return { ok: false, error: 'Quyền sở hữu tài sản yêu cầu đã thay đổi.' };
      }
    }

    fromP.money = fromP.money - tr.offerMoney + tr.requestMoney;
    toP.money = toP.money - tr.requestMoney + tr.offerMoney;

    for (const nid of tr.offerNodes) this.ownership[nid].ownerId = toP.id;
    for (const nid of tr.requestNodes) this.ownership[nid].ownerId = fromP.id;

    for (const cid of tr.offerCards) {
      const idx = fromP.cards.indexOf(cid);
      if (idx !== -1) {
        fromP.cards.splice(idx, 1);
        toP.cards.push(cid);
      }
    }
    for (const cid of tr.requestCards) {
      const idx = toP.cards.indexOf(cid);
      if (idx !== -1) {
        toP.cards.splice(idx, 1);
        fromP.cards.push(cid);
      }
    }

    const netToFrom = tr.requestMoney - tr.offerMoney;
    this._pushEvent(
      `🤝 ${fromP.name} và ${toP.name} hoàn tất giao dịch trao đổi tài sản!`,
      'trade_completed',
      {
        playerId: fromP.id,
        toId: toP.id,
        offerMoney: tr.offerMoney,
        requestMoney: tr.requestMoney,
        amount: netToFrom
      }
    );
    this._checkWinnerAndSet();
    return { ok: true, accepted: true };
  }

  cancelTrade(playerId) {
    if (!this.pendingTrade) {
      return { ok: false, error: 'Không có đề nghị giao dịch nào.' };
    }
    if (this.pendingTrade.fromId !== playerId && this.pendingTrade.toId !== playerId) {
      return { ok: false, error: 'Bạn không nằm trong giao dịch này.' };
    }
    this.pendingTrade = null;
    return { ok: true };
  }

  // ============================================================================
  // SÂN BAY, ĐẦU TƯ TỪ XA & CHUYỂN LƯỢT (CẬP NHẬT LỊCH 12 THÁNG / 4 MÙA)
  // ============================================================================

  calculateAirportFlightFare(playerId, fromAirportId, targetAirportId) {
    const player = this.getPlayer(playerId);
    const fromNode = this.board.getNode(fromAirportId);
    const targetNode = this.board.getNode(targetAirportId);
    if (!fromNode || fromNode.type !== 'airport') {
      return { ok: false, error: 'Sân bay xuất phát không hợp lệ.' };
    }
    if (!targetNode || targetNode.type !== 'airport' || !fromNode.flightTargets?.includes(targetAirportId)) {
      return { ok: false, error: 'Tuyến bay đích không nằm trong lộ trình của sân bay này.' };
    }

    const fromSt = this.ownership[fromNode.id];
    if (this.eco.airportFlightEnabledOnlyWhenOwned !== false && (!fromSt || fromSt.mortgaged)) {
      return { ok: false, error: 'Sân bay chưa có chủ (hoặc đang thế chấp) không thể mở chuyến bay.' };
    }

    const totalNodes = this.board.getAllNodes().length || 56;
    const dist = (targetNode.boardIndex - fromNode.boardIndex + totalNodes) % totalNodes || totalNodes;
    const perTile = this.eco.airportFarePerTile || 5;
    const minFare = this.eco.airportMinFare || 40;
    const baseFare = Math.max(minFare, Math.round((dist * perTile) / 10) * 10);

    const targetSt = this.ownership[targetNode.id];
    const isOwnRoute = fromSt?.ownerId === playerId && targetSt?.ownerId === playerId && !targetSt.mortgaged;
    if (player?.hasFreeFlight && !isOwnRoute) {
      return { ok: true, dist, baseFare, ticketFee: 0, recipientId: null, tier: 'voucher' };
    }

    if (fromSt && fromSt.ownerId === playerId) {
      if (targetSt && targetSt.ownerId === playerId && !targetSt.mortgaged) {
        return { ok: true, dist, baseFare, ticketFee: 0, recipientId: null, tier: 'owner_free' };
      }
      const ratio = this.eco.airportOwnerDiscountToOther ?? 0.5;
      const discounted = Math.max(10, Math.ceil((baseFare * ratio) / 10) * 10);
      const recipientId = targetSt && !targetSt.mortgaged && targetSt.ownerId !== playerId ? targetSt.ownerId : null;
      return { ok: true, dist, baseFare, ticketFee: discounted, recipientId, tier: 'owner_half' };
    }

    return {
      ok: true,
      dist,
      baseFare,
      ticketFee: baseFare,
      recipientId: fromSt && !fromSt.mortgaged ? fromSt.ownerId : null,
      tier: 'visitor_full'
    };
  }

  flyFromAirport(playerId, targetAirportId) {
    const guard = this._requireActivePlayer(playerId, [
      GAME_PHASES.AIRPORT_CHOICE,
      GAME_PHASES.LAND_RESOLVE
    ]);
    if (!guard.ok) return guard;
    const player = guard.player;
    const node = this.board.getNode(player.nodeId);

    if (node.type !== 'airport') {
      return { ok: false, error: 'Bạn phải đang đứng ở Sân Bay mới có thể bay.' };
    }

    const fareInfo = this.calculateAirportFlightFare(playerId, node.id, targetAirportId);
    if (!fareInfo.ok) return fareInfo;

    const { dist, ticketFee, recipientId, tier } = fareInfo;
    if (player.money < ticketFee) {
      return { ok: false, error: `Không đủ ${formatXu(ticketFee)} tiền vé máy bay.` };
    }
    if (tier === 'voucher') {
      player.hasFreeFlight = false;
    }

    player.money -= ticketFee;
    const recipient = recipientId ? this.getPlayer(recipientId) : null;
    if (recipient && !recipient.bankrupt && ticketFee > 0) {
      recipient.money += ticketFee;
    }

    const targetNode = this.board.getNode(targetAirportId);
    const crossesGo =
      typeof node.boardIndex === 'number' && typeof targetNode?.boardIndex === 'number'
        ? targetNode.boardIndex < node.boardIndex
        : false;

    player.nodeId = targetAirportId;
    if (crossesGo && this.eco.airportFlightGrantsPassGo === true) {
      this._applyPassGoEffects(player);
    }
    this._recordLastMove(player.id, [targetAirportId], 'fly', node.id);

    const tierNote =
      tier === 'owner_free'
        ? 'Miễn phí nội mạng'
        : tier === 'owner_half'
          ? `Ưu đãi chủ sân bay 50%: -${formatXu(ticketFee)}`
          : tier === 'voucher'
            ? 'Vé Bay 0 Đồng'
            : `-${formatXu(ticketFee)}`;

    this._pushEvent(
      `${player.name} bay thẳng từ ${node.name} tới ${targetNode.name} (${dist} ô · ${tierNote}).`,
      'airport_fly',
      {
        playerId,
        ownerId: recipientId,
        from: node.id,
        to: targetAirportId,
        nodeId: targetAirportId,
        dist,
        tier,
        crossesGo,
        ticketFee,
        amount: -ticketFee
      }
    );

    const maxRemoteStage = player.remoteUpgradeMaxStage || this.eco.remoteUpgradeMaxStageOnGo || 1;
    if (player.pendingRemoteUpgrades > 0 && this._hasUpgradableProvince(player.id, maxRemoteStage)) {
      this.phase = GAME_PHASES.REMOTE_UPGRADE;
    } else {
      this.phase = GAME_PHASES.TURN_END;
    }
    return { ok: true, targetAirportId, crossesGo, ticketFee, dist, tier };
  }

  remoteUpgradeProvince(playerId, targetNodeId) {
    const guard = this._requireActivePlayer(playerId, [GAME_PHASES.REMOTE_UPGRADE]);
    if (!guard.ok) return guard;
    const player = guard.player;

    if (player.pendingRemoteUpgrades <= 0) {
      return { ok: false, error: 'Bạn đã hết lượt đầu tư nâng cấp từ xa trong lượt này.' };
    }
    const maxRemoteStage = player.remoteUpgradeMaxStage || this.eco.remoteUpgradeMaxStageOnGo || 1;
    const node = this.board.getNode(targetNodeId);
    const st = this.ownership[targetNodeId];
    if (!node || node.type !== 'province' || !st || st.ownerId !== player.id) {
      return { ok: false, error: 'Chỉ được đầu tư từ xa vào tỉnh thuộc quyền sở hữu của bạn.' };
    }
    if (st.mortgaged) {
      return { ok: false, error: 'Đất đang thế chấp không thể nâng cấp.' };
    }
    if (st.stage >= maxRemoteStage) {
      return {
        ok: false,
        error: `Quyền qua Khởi Hành chỉ nâng cấp tỉnh từ Đất nền (Bậc 0) lên Địa danh Bậc ${maxRemoteStage}; để nâng Bậc 2 từ xa hãy dùng Thẻ Hành Trình.`
      };
    }

    const nextStage = st.stage + 1;
    const cost = this._calculateUpgradeCost(node, nextStage, player.upgradeDiscount);
    if (player.money < cost) {
      return { ok: false, error: `Không đủ ${formatXu(cost)} để nâng cấp từ xa ${node.name}.` };
    }

    player.money -= cost;
    player.upgradeDiscount = 1;
    player.pendingRemoteUpgrades -= 1;
    st.stage = nextStage;
    this._addBuildCost(st, nextStage, cost);

    this._pushEvent(
      `${player.name} đầu tư từ xa xây "${node.stages[nextStage - 1].title}" (Bậc ${nextStage}) tại ${node.name} (-${formatXu(cost)})!`,
      'remote_upgrade',
      { playerId, nodeId: targetNodeId, stage: nextStage, cost, amount: -cost }
    );

    this._checkWinnerAndSet();
    if (this.phase !== GAME_PHASES.GAME_OVER) {
      if (player.pendingRemoteUpgrades <= 0 || !this._hasUpgradableProvince(player.id, maxRemoteStage)) {
        this.phase = GAME_PHASES.TURN_END;
      }
    }
    return { ok: true, nodeId: targetNodeId, stage: nextStage, cost };
  }

  endTurn(playerId) {
    const guard = this._requireActivePlayer(playerId, [
      GAME_PHASES.LAND_RESOLVE,
      GAME_PHASES.AIRPORT_CHOICE,
      GAME_PHASES.REMOTE_UPGRADE,
      GAME_PHASES.TURN_END
    ]);
    if (!guard.ok) return guard;

    this._advanceTurnToNextPlayer();
    return {
      ok: true,
      nextPlayerId: this.getCurrentPlayer()?.id || null,
      phase: this.phase
    };
  }

  _advanceTurnToNextPlayer() {
    this.cardUsedThisTurn = false;
    this.forcedStepsThisTurn = null;
    this.extraStepsThisTurn = 0;
    this.remainingSteps = 0;
    this.pendingBranches = [];
    this.pendingCardPick = null;

    const total = this.players.length;
    if (total === 0) return;

    const active = this.getCurrentPlayer();
    if (active) active.hasTaxShield = false;
    if (active && !active.bankrupt && active.bonusTurnPending) {
      active.bonusTurnPending = false;
      active.pendingRemoteUpgrades = 0;
      this.turnCounter += 1;
      this.phase = GAME_PHASES.PRE_ROLL;
      this._pushEvent(
        `${active.name} nhận thêm 1 lượt quay do trúng Đôi ⭐!`,
        'bonus_turn',
        { playerId: active.id }
      );
      return;
    }

    let nextIdx = this.currentPlayerIdx;
    let wrappedAround = false;
    for (let step = 1; step <= total; step++) {
      const candidate = (this.currentPlayerIdx + step) % total;
      if (candidate <= this.currentPlayerIdx) wrappedAround = true;
      if (!this.players[candidate].bankrupt) {
        nextIdx = candidate;
        break;
      }
    }

    this.currentPlayerIdx = nextIdx;
    this.turnCounter += 1;

    if (wrappedAround) {
      if (this.eco.maxRounds > 0 && this.round >= this.eco.maxRounds) {
        this._checkWinnerAndSet(true);
        return;
      }
      this.round += 1;
      const prevSeason = this.season;
      this.month = ((this.round - 1) % 12) + 1;
      const sDef = this._getSeasonDefForMonth(this.month);
      this.season = sDef.id;
      this.weather = sDef.weather || 'sunny';
      const seasonNote = this.season !== prevSeason ? ` — ${sDef.name}` : '';
      const monthNote = this._describeMonth() || sDef.desc;
      this._pushEvent(`Sang Tháng ${this.month}${seasonNote}: ${monthNote}`.replace(/\.?$/, '.'), 'weather', {
        month: this.month,
        season: this.season,
        weather: this.weather
      });
    }

    const nextPlayer = this.getCurrentPlayer();
    nextPlayer.pendingRemoteUpgrades = 0;
    this.phase = GAME_PHASES.PRE_ROLL;
  }

  // ============================================================================
  // ĐIỀU KIỆN CHIẾN THẮNG & ĐỒNG BỘ PAYLOAD (< 4 KB)
  // ============================================================================

  _checkWinnerAndSet(forceMaxRoundScoring = false) {
    const alive = this.players.filter((p) => !p.bankrupt);
    if (alive.length === 1 && this.players.length >= 2) {
      this.winner = { winnerId: alive[0].id, name: alive[0].name, reason: 'bankruptcy' };
      this.phase = GAME_PHASES.GAME_OVER;
      return this.winner;
    }

    for (const p of alive) {
      if (this._countOwnedExtreme(p.id, false) >= (this.eco.extremePointsToWin || 4)) {
        this.winner = { winnerId: p.id, name: p.name, reason: '4_extreme_points' };
        this.phase = GAME_PHASES.GAME_OVER;
        return this.winner;
      }

      const regions = new Set();
      let wonders = 0;
      for (const n of this.board.getNodesByType('province')) {
        const st = this.ownership[n.id];
        if (st && st.ownerId === p.id && st.stage === 3) {
          wonders += 1;
          regions.add(n.region);
        }
      }
      if (wonders >= (this.eco.wondersToWin || 5) && regions.size === 3) {
        this.winner = { winnerId: p.id, name: p.name, reason: 'wonder_ambassador' };
        this.phase = GAME_PHASES.GAME_OVER;
        return this.winner;
      }

      let fullClusters = 0;
      for (const cid of Object.keys(this.meta.clusters)) {
        const members = this.board.getClusterNodes(cid);
        if (
          members.length > 0 &&
          members.every((m) => this.ownership[m.id]?.ownerId === p.id)
        ) {
          fullClusters += 1;
        }
      }
      if (fullClusters >= (this.eco.clustersToWin || 2)) {
        this.winner = { winnerId: p.id, name: p.name, reason: '2_full_clusters' };
        this.phase = GAME_PHASES.GAME_OVER;
        return this.winner;
      }
    }

    if (forceMaxRoundScoring) {
      let best = null;
      let bestScore = -Infinity;
      for (const p of alive) {
        let assetVal = 0;
        let heritagePoints = 0;
        let extremeCount = 0;
        for (const n of this.board.getAllNodes()) {
          const st = this.ownership[n.id];
          if (st && st.ownerId === p.id) {
            assetVal += st.mortgaged ? Math.round((n.price || 0) * 0.5) : (n.price || 0);
            if (n.type === 'extreme_point') extremeCount += 1;
            if (n.type === 'province') {
              for (let s = 1; s <= st.stage; s++) assetVal += n.stages[s - 1].upgradeCost;
              if (st.stage === 3) heritagePoints += n.stages[2].heritagePoints || 1;
            }
          }
        }
        const score =
          p.money +
          assetVal +
          heritagePoints * (this.eco.heritagePointScoreWeight || 250) +
          extremeCount * (this.eco.extremePointScoreWeight || 180);
        if (score > bestScore) {
          bestScore = score;
          best = p;
        }
      }
      if (best) {
        this.winner = {
          winnerId: best.id,
          name: best.name,
          reason: 'max_rounds_score',
          score: bestScore
        };
        this.phase = GAME_PHASES.GAME_OVER;
        return this.winner;
      }
    }

    return null;
  }

  getStatePatch() {
    const compactOwnership = {};
    for (const [nid, st] of Object.entries(this.ownership)) {
      const takeover = this.takeoverPriceOf(nid);
      compactOwnership[nid] = {
        o: st.ownerId,
        s: st.stage,
        ...(st.mortgaged ? { m: 1 } : {}),
        // Giá mua đứt đã tính sẵn, để giao diện không tự tính lệch với luật.
        ...(takeover ? { t: takeover } : {})
      };
    }
    return {
      phase: this.phase,
      round: this.round,
      turn: this.turnCounter,
      month: this.month,
      season: this.season,
      weather: this.weather,
      festivalPot: this.festivalPot,
      currentPlayerId: this.getCurrentPlayer()?.id || null,
      ...(this.cardUsedThisTurn ? { cardUsed: true } : {}),
      remainingSteps: this.remainingSteps,
      pendingBranches: this.pendingBranches,
      lastRollSteps: this.lastRollSteps,
      pendingCardPick: this.pendingCardPick
        ? {
            playerId: this.pendingCardPick.playerId,
            deck: this.pendingCardPick.deck,
            optionsCount: this.pendingCardPick.optionsCount
          }
        : null,
      lastDice: this.lastDice,
      lastMove: this.lastMove,
      auction: this.auction,
      pendingTrade: this.pendingTrade,
      debtContext: this.debtContext,
      pendingPayment: this.pendingPayment,
      bankruptSaleQueue: this.bankruptSaleQueue,
      ...(this.round === 1 && this.turnCounter <= 2 ? { openingRolls: this.openingRolls } : {}),
      winner: this.winner,
      players: this.players.map((p) => ({
        id: p.id,
        name: p.name,
        isBot: Boolean(p.isBot),
        char: CHARACTER_IDS.indexOf(p.characterId), // số thứ tự cho gói tin gọn (trần 2 KB)
        nodeId: p.nodeId,
        money: p.money,
        cards: p.cards,
        ...(this._activeCardEffects(p).length ? { fx: this._activeCardEffects(p) } : {}), // thẻ đã bật, còn hiệu lực
        laps: p.laps,
        bankrupt: p.bankrupt,
        connected: p.connected,
        inJail: Boolean(p.inJail),
        jailTurns: p.jailTurns || 0,
        remote: p.pendingRemoteUpgrades,
        bonusTurn: Boolean(p.bonusTurnPending)
      })),
      ownership: compactOwnership,
      latestEvents: this.events.slice(-3)
    };
  }

  getFullSync() {
    return {
      boardGraph: {
        meta: this.meta,
        nodes: this.board.getAllNodes()
      },
      cardsCatalog: {
        journeyItems: this.cardsData.journeyItems || [],
        chance: this.cardsData.chance || [],
        chest: this.cardsData.chest || []
      },
      landmarksLore: this.landmarksLore,
      statePatch: this.getStatePatch()
    };
  }

  exportSnapshot() {
    return structuredClone({
      phase: this.phase,
      players: this.players,
      ownership: this.ownership,
      round: this.round,
      turnCounter: this.turnCounter,
      currentPlayerIdx: this.currentPlayerIdx,
      month: this.month,
      season: this.season,
      weather: this.weather,
      festivalPot: this.festivalPot,
      festivalBoostOwnerId: this.festivalBoostOwnerId,
      remainingSteps: this.remainingSteps,
      pendingBranches: this.pendingBranches,
      pendingCardPick: this.pendingCardPick,
      lastRollSteps: this.lastRollSteps,
      lastDice: this.lastDice,
      diceSeq: this.diceSeq,
      lastMove: this.lastMove,
      moveSeq: this.moveSeq,
      winner: this.winner,
      auction: this.auction,
      pendingTrade: this.pendingTrade,
      tradeSeq: this.tradeSeq,
      debtContext: this.debtContext,
      pendingPayment: this.pendingPayment,
      bankruptSaleQueue: this.bankruptSaleQueue,
      bankruptSaleSellerName: this.bankruptSaleSellerName,
      bankruptSaleResume: this.bankruptSaleResume,
      openingRolls: this.openingRolls,
      cardUsedThisTurn: this.cardUsedThisTurn,
      forcedStepsThisTurn: this.forcedStepsThisTurn,
      extraStepsThisTurn: this.extraStepsThisTurn,
      events: this.events,
      eventSeq: this.eventSeq,
      maxPlayers: this.maxPlayers,
      maxRounds: this.eco.maxRounds,
      shuffleTurnOrder: this.shuffleTurnOrder,
      autoPickCards: this.autoPickCards,
      confirmPaymentBeforeDeduct: this.confirmPaymentBeforeDeduct,
      auctionBankruptProperties: this.auctionBankruptProperties
    });
  }

  importSnapshot(snap) {
    if (!snap || typeof snap !== 'object') {
      throw new Error('Snapshot phòng chơi không hợp lệ.');
    }
    const s = structuredClone(snap);
    this.phase = s.phase || GAME_PHASES.WAITING;
    this.players = Array.isArray(s.players)
      ? s.players.map((pl) => ({ ...pl, nodeId: migrateNodeId(pl?.nodeId) }))
      : [];
    this.ownership = {};
    for (const [k, v] of Object.entries(s.ownership || {})) {
      this.ownership[migrateNodeId(k)] = v;
    }
    this.round = Number(s.round) || 1;
    this.turnCounter = Number(s.turnCounter) || 0;
    this.currentPlayerIdx = Number(s.currentPlayerIdx) || 0;
    this.month = Number(s.month) || 1;
    const s0 = this._getSeasonDefForMonth(this.month);
    this.season = s.season || s0.id;
    this.weather = s.weather || s0.weather || 'sunny';
    this.festivalPot = Number(s.festivalPot ?? 100);
    this.festivalBoostOwnerId = s.festivalBoostOwnerId || null;
    this.remainingSteps = Number(s.remainingSteps) || 0;
    this.pendingBranches = Array.isArray(s.pendingBranches) ? s.pendingBranches : [];
    this.pendingCardPick = s.pendingCardPick || null;
    this.lastRollSteps = Number(s.lastRollSteps) || 7;
    this.lastDice = s.lastDice || null;
    this.diceSeq = Number(s.diceSeq) || 0;
    this.lastMove = s.lastMove
      ? {
          ...s.lastMove,
          ...(s.lastMove.fromNodeId ? { fromNodeId: migrateNodeId(s.lastMove.fromNodeId) } : {}),
          ...(Array.isArray(s.lastMove.path) ? { path: s.lastMove.path.map(migrateNodeId) } : {})
        }
      : null;
    this.moveSeq = Number(s.moveSeq) || 0;
    this.winner = s.winner || null;
    this.auction = s.auction ? { ...s.auction, nodeId: migrateNodeId(s.auction.nodeId) } : null;
    this.pendingTrade = s.pendingTrade || null;
    this.tradeSeq = Number(s.tradeSeq) || 0;
    this.debtContext = s.debtContext || null;
    this.pendingPayment = s.pendingPayment
      ? { ...s.pendingPayment, nodeId: migrateNodeId(s.pendingPayment.nodeId) }
      : null;
    this.bankruptSaleQueue = Array.isArray(s.bankruptSaleQueue) ? s.bankruptSaleQueue : [];
    this.bankruptSaleSellerName = s.bankruptSaleSellerName || null;
    this.bankruptSaleResume = s.bankruptSaleResume || null;
    this.openingRolls = Array.isArray(s.openingRolls) ? s.openingRolls : [];
    this.cardUsedThisTurn = Boolean(s.cardUsedThisTurn);
    this.forcedStepsThisTurn = s.forcedStepsThisTurn ?? null;
    this.extraStepsThisTurn = Number(s.extraStepsThisTurn) || 0;
    this.events = Array.isArray(s.events) ? s.events : [];
    this.eventSeq = Number(s.eventSeq) || 0;
    if (typeof s.maxPlayers === 'number') this.maxPlayers = s.maxPlayers;
    if (Number.isInteger(s.maxRounds) && s.maxRounds >= 0) this.eco.maxRounds = s.maxRounds;
    if (typeof s.shuffleTurnOrder === 'boolean') this.shuffleTurnOrder = s.shuffleTurnOrder;
    if (typeof s.autoPickCards === 'boolean') this.autoPickCards = s.autoPickCards;
    if (typeof s.confirmPaymentBeforeDeduct === 'boolean') {
      this.confirmPaymentBeforeDeduct = s.confirmPaymentBeforeDeduct;
    }
    if (typeof s.auctionBankruptProperties === 'boolean') {
      this.auctionBankruptProperties = s.auctionBankruptProperties;
    }
    return this;
  }
}
