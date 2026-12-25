import { MonopolyLivingScene } from './scene3d.js?v=95';
import { ArUi } from './arUi.js?v=3';
import { isFarWalk, planCardTrip } from './cardTravel.js?v=1';
import { StageCurtain } from './stageReady.js?v=1';
import { fetchBody, retryImages, withRetry } from './netRetry.js?v=1';
import { paintDeckCard } from './deckCard.js?v=60';
import { CharacterPicker, portraitUrl } from './characterPicker.js?v=67';
import { loadProvinceLessons, lessonsLoaded, provinceLessonHtml } from './lessonTab.js?v=2';
import { ModelViewer3D } from './modelViewer3d.js?v=72';
import { StageTour } from './stageTour.js?v=1';
import { MonopolyWsClient } from './wsClient.js';
import { LocalMonopolyClient } from './localClient.js';
import { OnlineApiMonopolyClient } from './httpRoomClient.js';
import { passGoGift, signedPct, tollChange, weatherEffect } from '../engine/YearCalendar.mjs';
import { HELD_CARD_WHEN, upgradeCostOf } from '../engine/HeldCards.mjs';
import { createHandBag } from './handBag.js?v=1';
import { createQuizUi, describeRoom, getRoomOptions, initQuizLobby } from './quiz.js?v=5';

let PLAYER_COLORS = ['#F5B82E', '#2BB3C0', '#3FAE6A', '#E0533D'];
let CURRENCY_MULT = 1;
let CURRENCY_SHORT = 'Xu';
let BRAND_INFO = {
  name: 'Sa Bàn 34 Tỉnh',
  tagline: 'Mỗi ô một trang sử, mỗi tỉnh một trang địa',
  currencyName: 'Xu Đông Sơn',
  currencyShort: 'Xu'
};

const els = {
  viewport: document.getElementById('viewport-3d'),
  fxLayer: document.getElementById('fx-layer'),
  diceBanner: document.getElementById('dice-banner'),
  txBanner: document.getElementById('tx-banner'),
  lobbyModal: document.getElementById('lobby-modal'),
  winnerModal: document.getElementById('winner-modal'),
  playerNameInput: document.getElementById('input-player-name'),
  roomCodeInput: document.getElementById('input-room-code'),
  renameForm: document.getElementById('rename-form'),
  renameInput: document.getElementById('input-rename'),
  btnRenameSave: document.getElementById('btn-rename-save'),
  btnRenameCancel: document.getElementById('btn-rename-cancel'),
  btnCreateRoom: document.getElementById('btn-create-room'),
  btnJoinRoom: document.getElementById('btn-join-room'),
  lobbySetupBox: document.getElementById('lobby-setup-box'),
  lobbyModeBadge: document.getElementById('lobby-mode-badge'),
  lobbyJoinSection: document.getElementById('lobby-join-section'),
  btnQuickPlay: document.getElementById('btn-quick-play'),
  lobbyWaitingBox: document.getElementById('lobby-waiting-box'),
  displayRoomCode: document.getElementById('display-room-code'),
  waitingPlayersList: document.getElementById('waiting-players-list'),
  btnAddBot: document.getElementById('btn-add-bot'),
  btnStartGame: document.getElementById('btn-start-game'),
  btnCopyCode: document.getElementById('btn-copy-code'),

  hudRoomCode: document.getElementById('hud-room-code'),
  hudRound: document.getElementById('hud-round'),
  hudPot: document.getElementById('hud-pot'),
  btnSound: document.getElementById('btn-sound'),
  btnFullscreen: document.getElementById('btn-fullscreen'),
  btnSettings: document.getElementById('btn-settings'),
  settingsPopover: document.getElementById('settings-popover'),
  btnCloseSettings: document.getElementById('btn-close-settings'),
  btnCameraPov: document.getElementById('btn-camera-pov'),
  btnSpectate: document.getElementById('btn-spectate'),
  btnDrumZoom: document.getElementById('btn-drum-zoom'),
  btnTheme: document.getElementById('btn-theme'),
  btnThemeLobby: document.getElementById('btn-theme-lobby'),
  btnTime: document.getElementById('btn-time'),
  btnQuality: document.getElementById('btn-quality'),
  btnWeather: document.getElementById('btn-weather'),
  btnViewTools: document.getElementById('btn-view-tools'),
  btnAlmanac: document.getElementById('btn-almanac'),
  hudAlmanac: document.getElementById('hud-almanac'),
  almanacPopover: document.getElementById('almanac-popover'),
  almanacTitle: document.getElementById('almanac-title'),
  almanacBody: document.getElementById('almanac-body'),
  btnOpenLogSettings: document.getElementById('btn-open-log-settings'),
  btnOpenCredits: document.getElementById('btn-open-credits'),
  btnOpenCreditsLobby: document.getElementById('btn-open-credits-lobby'),
  btnLobbyReopen: document.getElementById('btn-lobby-reopen'),
  btnDeclareBankrupt: document.getElementById('btn-declare-bankrupt'),
  lobbyBrandTitle: document.getElementById('lobby-brand-title'),
  lobbyBrandTagline: document.getElementById('lobby-brand-tagline'),
  lobbyBrandSubtitle: document.getElementById('lobby-brand-subtitle'),
  welcomeLogItem: document.getElementById('welcome-log-item'),
  creditsModal: document.getElementById('credits-modal'),
  creditsSummary: document.getElementById('credits-summary'),
  creditsBody: document.getElementById('credits-body'),
  btnCloseCredits: document.getElementById('btn-close-credits'),

  playersDock: document.getElementById('players-dock'),
  leftAssetDrawer: document.getElementById('left-asset-drawer'),
  drawerPlayerTitle: document.getElementById('drawer-player-title'),
  drawerVictoryBars: document.getElementById('drawer-victory-bars'),
  drawerHeldCards: document.getElementById('drawer-held-cards'),
  drawerAssetsList: document.getElementById('drawer-assets-list'),
  btnCloseDrawer: document.getElementById('btn-close-drawer'),

  tickerDock: document.getElementById('ticker-dock'),
  tickerLines: document.getElementById('ticker-lines'),
  btnToggleLog: document.getElementById('btn-toggle-log'),
  eventLogDrawer: document.getElementById('event-log-drawer'),
  btnCloseLog: document.getElementById('btn-close-log'),
  eventLog: document.getElementById('event-log'),

  phaseGuide: document.getElementById('phase-guide'),
  actionBar: document.getElementById('action-bar'),
  toast: document.getElementById('toast'),
  sovereigntyInset: document.getElementById('sovereignty-inset'),
  btnSovereigntyLearn: document.getElementById('btn-sovereignty-learn'),
  btnSovereigntyExpand: document.getElementById('btn-sovereignty-expand'),
  btnSovereigntyCollapse: document.getElementById('btn-sovereignty-collapse'),
  winnerTitle: document.getElementById('winner-title'),
  winnerDesc: document.getElementById('winner-desc'),
  btnPlayAgain: document.getElementById('btn-play-again'),

  cardLightbox: document.getElementById('card-lightbox'),
  lightboxTitle: document.getElementById('lightbox-title'),
  lightboxBody: document.getElementById('lightbox-body'),
  btnCloseLightbox: document.getElementById('btn-close-lightbox'),

  cardPickModal: document.getElementById('card-pick-modal'),
  cardPickShell: document.getElementById('card-pick-shell'),
  cardPickBadge: document.getElementById('card-pick-badge'),
  cardPickTitle: document.getElementById('card-pick-title'),
  cardPickSubtitle: document.getElementById('card-pick-subtitle'),
  cardPickDeckWrap: document.getElementById('card-pick-deck-wrap'),
  cardPickDeckBtn: document.getElementById('card-pick-deck-btn'),
  deckTopTag: document.getElementById('deck-top-tag'),
  deckTopEmblem: document.getElementById('deck-top-emblem'),
  deckTopHint: document.getElementById('deck-top-hint'),

  eventCardModal: document.getElementById('event-card-modal'),
  eventCardShell: document.getElementById('event-card-shell'),
  eventCardBadge: document.getElementById('event-card-badge'),
  eventCardIcon: document.getElementById('event-card-icon'),
  eventCardTitle: document.getElementById('event-card-title'),
  eventCardDesc: document.getElementById('event-card-desc'),
  eventCardEffect: document.getElementById('event-card-effect'),
  btnEventCardOk: document.getElementById('btn-event-card-ok'),

  landingDeedModal: document.getElementById('landing-deed-modal'),
  landingDeedShell: document.getElementById('landing-deed-shell'),
  deedModalPhoto: document.getElementById('deed-modal-photo'),
  deedModelRows: document.getElementById('deed-model-rows'),
  deedModel: document.getElementById('deed-model'),
  deedModelStill: document.getElementById('deed-model-still'),
  deedModelName: document.getElementById('deed-model-name'),
  deedModelKind: document.getElementById('deed-model-kind'),
  btnDeedModelHome: document.getElementById('btn-deed-model-home'),
  btnDeedPrev: document.getElementById('btn-deed-prev'),
  btnDeedNext: document.getElementById('btn-deed-next'),
  deedModalCluster: document.getElementById('deed-modal-cluster'),
  deedModalStatus: document.getElementById('deed-modal-status'),
  deedModalTitle: document.getElementById('deed-modal-title'),
  deedModalPaymentBox: document.getElementById('deed-modal-payment-box'),
  deedModalTable: document.getElementById('deed-modal-table'),
  deedTabBar: document.getElementById('deed-tab-bar'),
  deedTabPostcard: document.getElementById('deed-tab-postcard'),
  deedTabLearn: document.getElementById('deed-tab-learn'),
  deedPostcardPanel: document.getElementById('deed-postcard-panel'),
  deedLearnPanel: document.getElementById('deed-learn-panel'),
  deedModalActions: document.getElementById('deed-modal-actions'),
  btnCloseDeedModal: document.getElementById('btn-close-deed-modal'),

  auctionModal: document.getElementById('auction-modal'),
  auctionBankruptBanner: document.getElementById('auction-bankrupt-banner'),
  auctionPhoto: document.getElementById('auction-photo'),
  auctionTitle: document.getElementById('auction-title'),
  auctionCluster: document.getElementById('auction-cluster'),
  auctionTurnBanner: document.getElementById('auction-turn-banner'),
  auctionCurrentBid: document.getElementById('auction-current-bid'),
  auctionHighestBidder: document.getElementById('auction-highest-bidder'),
  auctionBiddersList: document.getElementById('auction-bidders-list'),
  auctionActions: document.getElementById('auction-actions'),

  turnOrderModal: document.getElementById('turn-order-modal'),
  turnOrderList: document.getElementById('turn-order-list'),
  btnTurnOrderOk: document.getElementById('btn-turn-order-ok'),

  confirmBankruptModal: document.getElementById('confirm-bankrupt-modal'),
  confirmBankruptDesc: document.getElementById('confirm-bankrupt-desc'),
  btnConfirmBankruptYes: document.getElementById('btn-confirm-bankrupt-yes'),
  btnConfirmBankruptNo: document.getElementById('btn-confirm-bankrupt-no'),

  qaCameraBar: document.getElementById('qa-camera-bar'),
  btnQaSpread: document.getElementById('btn-qa-spread'),
  btnQaDanang: document.getElementById('btn-qa-danang'),
  btnQaToggleHud: document.getElementById('btn-qa-toggle-hud'),
  qaStatusPill: document.getElementById('qa-status-pill')
};

const state = {
  roomCode: null,
  playerId: null,
  sharedSeats: null,
  seatSince: 0,
  reconnectToken: null,
  boardGraph: null,
  nodeById: new Map(),
  cardsCatalog: { journeyItems: [], chance: [], chest: [] },
  patch: null,
  patchQueue: [],
  pendingTurnEvents: [],
  isPresenting: false,
  animStage: 'idle',
  animStatusText: '',
  skipRequested: false,
  speedMultiplier: 1.0,
  presentedDiceSeq: 0,
  presentedMoveSeq: 0,
  displayMoney: new Map(),
  moneyDeltaBadges: new Map(),
  moneyAnimFrames: new Map(),
  _activeCardResolve: null,
  cardPickSubmitting: false,
  cardPickKey: '',
  cardShuffleReady: false,
  cardShuffleTimer: null,
  quickPlayBusy: false,
  actionInFlight: false,
  inspectedNodeId: 'go_khoi_hanh',
  deedModalNodeId: null,
  deedModalManual: false,
  deedActiveTab: 'postcard',
  _deedPhotoSeq: 0,
  deedModelNodeId: null,
  deedModelStage: 0,
  selectedLearnArchipelago: null,
  brand: null,
  assetLicenses: null,
  learningObjectives: null,
  drawerPlayerId: null,
  logDrawerOpen: false,
  settingsOpen: false,
  turnOrderShownForGame: false,
  turnOrderAutoTimer: null,
  eventsHistory: [],
  seenEventIds: new Set(),
  spectateOthers: true,
  pinnedPlayerId: null,
  soundEnabled: true,
  uiTheme: 'dark',
  cameraMode: 'overview',
  timeIdx: 0,
  qualityIdx: 1
};

/** Chơi chung một máy: state.playerId là người đang cầm máy, đổi theo lượt (bộ máy cục bộ báo qua patch.seatId). */
const isShared = () => Boolean(state.sharedSeats);
const seatName = () => state.patch?.players?.find((p) => p.id === state.playerId)?.name || 'Người chơi';
const isMe = (id) => !isShared() && id === state.playerId;

/** Chung một máy: bỏ cú chạm dư khi máy vừa sang người khác, để không ai lỡ bấm thay người kế tiếp. */
const SEAT_SETTLE_MS = 500;
const seatBlocked = () => isShared() && state.patch?.phase !== 'WAITING'
  && (netClient.playerId !== state.playerId || performance.now() - state.seatSince < SEAT_SETTLE_MS);

const isQuizMode = () => Boolean(state.boardGraph?.meta?.quizMode);

const handBag = createHandBag({ state, sendAction, fmtMoney, escapeHtml, isQuizMode, isShared });
const quizUi = createQuizUi({
  getState: () => state,
  send: (event, payload, opts) => (opts?.quiet && !seatBlocked() ? netClient.emit(event, payload).catch(() => null) : sendAction(event, payload)),
  fmtMoney,
  getPlayerColor: (id) => PLAYER_COLORS[(state.patch?.players || []).findIndex((p) => p.id === id) % 4] || '#f5b82e'
});
initQuizLobby();

const UI_THEME_KEY = 'vn34_ar_ui_theme';

function applyUiTheme(theme = 'dark') {
  const safeTheme = theme === 'light' ? 'light' : 'dark';
  state.uiTheme = safeTheme;
  document.documentElement.dataset.theme = safeTheme;
  try {
    localStorage.setItem(UI_THEME_KEY, safeTheme);
  } catch {
    // ignore storage errors
  }
  const label = safeTheme === 'light' ? '☀️ Giao diện: Sáng' : '🌙 Giao diện: Tối';
  if (els.btnTheme) {
    els.btnTheme.textContent = label;
    els.btnTheme.classList.toggle('is-on', safeTheme === 'light');
  }
  if (els.btnThemeLobby) {
    els.btnThemeLobby.textContent = label;
    els.btnThemeLobby.classList.toggle('is-on', safeTheme === 'light');
  }
}

function updateCameraModeUi(modeKey) {
  state.cameraMode = modeKey || 'overview';
  document.querySelectorAll('[data-cam-mode]').forEach((btn) => {
    btn.classList.toggle('is-on', btn.dataset.camMode === state.cameraMode);
  });
  if (els.btnCameraPov) {
    els.btnCameraPov.classList.toggle('is-on', state.cameraMode === 'pov');
    els.btnCameraPov.textContent =
      state.cameraMode === 'pov' ? '🧭 Camera POV Nhân Vật: BẬT' : '🧭 Camera POV Nhân Vật';
  }
  if (scene3d) {
    scene3d._lastInsetShown = null;
  }
}

function refreshQaSovereigntyStatus() {
  if (!els.qaStatusPill || els.qaStatusPill.dataset.holdText || !scene3d) return;
  const markers = scene3d.getSovereigntyMarkersStatus();
  const hs = markers.find((m) => m.key === 'HOANG_SA_ISLANDS' || m.key === 'hoang_sa');
  const ts = markers.find((m) => m.key === 'TRUONG_SA_ISLANDS' || m.key === 'truong_sa');
  const srcTag = (m) => (m?.in3dView ? '3D' : '') + (m?.insetVisible ? (m?.in3dView ? '+Inset' : 'Inset') : '') || 'OFF';
  els.qaStatusPill.textContent = `cam=${state.cameraMode} · ${window.innerWidth}x${window.innerHeight} · HS:${srcTag(hs)} · TS:${srcTag(ts)}`;
}

function updateSovereigntyInsetUi(status) {
  const inset = els.sovereigntyInset;
  if (!inset) {
    refreshQaSovereigntyStatus();
    return;
  }
  const lobbyOpen = Boolean(els.lobbyModal && !els.lobbyModal.classList.contains('hidden'));
  const show = Boolean(status?.showInset) && !lobbyOpen;
  inset.classList.toggle('hidden', !show);
  if (show) {
    const hudBottom = document.querySelector('.hud-bottom');
    if (hudBottom) {
      const bRect = hudBottom.getBoundingClientRect();
      const w = window.innerWidth || 1280;
      const h = window.innerHeight || 720;
      const insetW = w <= 640 || h <= 540 ? 184 : w <= 1024 ? 214 : 238;
      const overlapX = bRect.width > 0 && bRect.right > w - insetW;
      inset.style.bottom = overlapX || w <= 1024 ? `${Math.max(88, Math.round(bRect.height + 16))}px` : '10px';
    }
  }
  refreshQaSovereigntyStatus();
}

const SOUND_ICONS = {
  on: '<svg viewBox="0 0 24 24"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5Z"/><path d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a7.8 7.8 0 0 1 0 11"/></svg>',
  off: '<svg viewBox="0 0 24 24"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5Z"/><path d="m16 9.5 5 5M21 9.5l-5 5"/></svg>'
};

const TRAIT_SHORT = { coastal_heritage: 'biển', highland_pass: 'vùng cao', mekong_orchard: 'miệt vườn' };

/** Mức cộng trừ tiền tham quan của một vùng theo thời tiết, ví dụ "−10% · biển +30%". */
function zoneTollNote(cal, zone) {
  const base = weatherEffect(cal, zone.key).pct;
  const provinces = (cal.zones[zone.id]?.provinces || []).map((id) => state.nodeById?.get?.(id)).filter(Boolean);
  const special = new Map();
  let hasBase = false;
  for (const { trait } of provinces) {
    const { pct } = weatherEffect(cal, zone.key, trait);
    if (pct !== base) special.set(trait, pct);
    else hasBase = true;
  }
  const chip = (pct, name = '') => `<i class="toll-chip ${pct > 0 ? 'is-up' : pct < 0 ? 'is-down' : ''}">${name ? `${name} ` : ''}${pct ? signedPct(pct) : 'giữ giá'}</i>`;
  return [...(hasBase && base ? [chip(base)] : []), ...[...special].map(([t, pct]) => chip(pct, hasBase ? TRAIT_SHORT[t] : ''))].join('');
}

/** Dòng trên thẻ đất: tháng này tiền tham quan tăng giảm bao nhiêu, vì sao. */
function tollChangeHtml(node) {
  const { pct, parts } = tollChange(state.boardGraph?.meta?.yearCalendar, node, state.patch?.month || 1, state.patch?.weather);
  if (!parts.length) return '';
  const why = parts.map((p) => `${p.icon} ${escapeHtml(p.label)}${p.pct ? ` ${signedPct(p.pct)}` : ''}${p.why ? ` <small>(${escapeHtml(p.why)})</small>` : ''}`).join('<br>');
  return `<div class="deed-month-note ${pct > 0 ? 'is-up' : pct < 0 ? 'is-down' : ''}"><b>Tháng ${state.patch?.month || 1}: tiền tham quan ${pct ? signedPct(pct) : 'giữ nguyên'}</b><span>${why}</span></div>`;
}

/** Đồng bộ lịch thời tiết và lễ hội trong tháng lên thanh trên và bảng lịch. */
function renderAlmanac(info) {
  if (!info || !els.almanacBody) return;
  state.almanac = info;
  const landName = state.nodeById?.get?.(info.landfall)?.name;
  const top = info.storm ? '🌀' : info.zones[2]?.icon || '🗓️';
  if (els.hudAlmanac) els.hudAlmanac.innerHTML = `T<span class="lbl">háng </span>${info.month}`;
  if (els.btnAlmanac) {
    els.btnAlmanac.firstChild.textContent = `${top} `;
    els.btnAlmanac.classList.toggle('is-storm', info.storm);
    els.btnAlmanac.title = info.storm ? `Bão đổ bộ ${landName || ''}` : 'Thời tiết và lễ hội tháng này';
  }
  els.almanacTitle.textContent = `🗓️ Tháng ${info.month}${info.storm ? ` · Bão đổ bộ ${landName || 'đất liền'}` : ''}`;
  const cal = state.boardGraph?.meta?.yearCalendar;
  const zones = info.zones
    .map((z) => `<div class="almanac-zone"><span>${z.icon}</span><b>${escapeHtml(z.name)}</b><span>${escapeHtml(z.label)}${cal ? zoneTollNote(cal, z) : ''}</span></div>`)
    .join('');
  const fests = info.festivals
    .map((f) => {
      const where = f.nodeId ? state.nodeById?.get?.(f.nodeId)?.name || '' : 'cả nước';
      return `<button type="button" class="almanac-fest" data-fest-node="${f.nodeId || ''}">${escapeHtml(f.title)}<small>${escapeHtml([where, f.when].filter(Boolean).join(' · '))}</small></button>`;
    })
    .join('');
  const goGift = passGoGift(cal, info.month);
  const festRule = cal ? `<p class="almanac-rule">Nơi mở hội: tiền tham quan <b>${signedPct(cal.rules.festivalTollPct)}</b>, ai dừng chân được tặng <b>${fmtMoney(cal.rules.festivalVisitGift)}</b>.${goGift ? ` ${escapeHtml(goGift.festival.title)}: qua Khởi Hành thêm <b>${fmtMoney(goGift.amount)}</b>.` : ''}</p>` : '';
  els.almanacBody.innerHTML = `${cal ? '<div class="almanac-sub is-first">Thời tiết và tiền tham quan</div>' : ''}<div class="almanac-grid">${zones}</div>${fests ? `<div class="almanac-sub">Lễ hội trong tháng</div>${festRule}<div class="almanac-grid">${fests}</div>` : ''}`;
  els.almanacBody.querySelectorAll('[data-fest-node]').forEach((btn) => {
    btn.onclick = () => {
      if (!btn.dataset.festNode) return;
      toggleAlmanac(false);
      scene3d?.setInspectedNode(btn.dataset.festNode);
      scene3d?.lookAtProvince?.(btn.dataset.festNode);
    };
  });
}

function toggleAlmanac(open = els.almanacPopover?.classList.contains('hidden')) {
  els.almanacPopover?.classList.toggle('hidden', !open);
  els.btnAlmanac?.setAttribute('aria-expanded', String(open));
}

function toggleViewTools(open = !document.body.classList.contains('show-view-tools')) {
  document.body.classList.toggle('show-view-tools', open);
  els.btnViewTools?.setAttribute('aria-expanded', String(open));
}

/** Báo cho cảnh 3D biết phần màn hình bị giao diện che, để bàn cờ nằm giữa vùng còn trống. */
function syncUiInsets() {
  if (!scene3d?.setUiInsets) return;
  const h = window.innerHeight || 720;
  const portrait = window.innerWidth < h;
  const topEl = portrait ? els.playersDock : document.querySelector('.hud-top');
  const top = topEl?.getBoundingClientRect().bottom || 0;
  document.documentElement.style.setProperty('--ar-top', `${Math.round(top + 8)}px`);
  const bar = els.actionBar?.getBoundingClientRect();
  const bottom = bar && bar.height > 4 ? h - bar.top : 0;
  const next = { top: Math.min(0.3, (top + 6) / h), bottom: Math.min(0.32, (portrait ? bottom + 40 : h <= 540 ? 0 : bottom * 0.45) / h) };
  const old = state.uiInsets;
  if (old && Math.abs(old.top - next.top) < 0.02 && Math.abs(old.bottom - next.bottom) < 0.045) return;
  state.uiInsets = next;
  scene3d.setUiInsets(next);
}

function updateSpeedUi(mult = 1.0) {
  state.speedMultiplier = Number(mult) || 1.0;
  document.querySelectorAll('[data-speed]').forEach((btn) => {
    btn.classList.toggle('is-on', Math.abs(Number(btn.dataset.speed) - state.speedMultiplier) < 0.05);
  });
  scene3d?.setSpeedMultiplier(state.speedMultiplier);
  netClient?.setSpeedMultiplier?.(state.speedMultiplier);
}

const TIME_MODES = [
  { key: 'auto', label: '🌓 Ánh sáng: Tự động' },
  { key: 'day', label: '☀️ Ánh sáng: Ban ngày' },
  { key: 'night', label: '🌙 Ánh sáng: Đêm lễ hội' }
];

const QUALITY_LEVELS = [
  { key: 'low', label: 'Đồ hoạ: Thấp' },
  { key: 'medium', label: 'Đồ hoạ: Vừa' },
  { key: 'high', label: 'Đồ hoạ: Cao' }
];

function fmtMoney(pts) {
  const k = Math.round(Number(pts || 0) * CURRENCY_MULT);
  return `${k.toLocaleString('vi-VN')} ${CURRENCY_SHORT}`;
}

function payButtonLabel(pay) {
  return pay.amount > 0 ? `💸 Thanh Toán (${fmtMoney(pay.amount)})` : '✅ Tiếp tục (đã được miễn)';
}

function fmtMoneyShort(pts) {
  const k = Math.round(Number(pts || 0) * CURRENCY_MULT);
  return `${k.toLocaleString('vi-VN')} ${CURRENCY_SHORT}`;
}

function getJailNodeIdFromBoard() {
  return state.boardGraph?.nodes?.find((n) => n.type === 'jail')?.id || 'ben_pha_cho_gio';
}

function escapeHtml(text) {
  return String(text ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function applyBrandDataUi(brand) {
  if (!brand || typeof brand !== 'object') return;
  BRAND_INFO = { ...BRAND_INFO, ...brand };
  state.brand = BRAND_INFO;
  CURRENCY_SHORT = BRAND_INFO.currencyShort || 'Xu';
  if (BRAND_INFO.name) {
    document.title = `${BRAND_INFO.name} — Bàn Cờ 56 Ô & Sa Bàn 34 Tỉnh`;
  }
  if (els.lobbyBrandTitle && BRAND_INFO.name) {
    els.lobbyBrandTitle.textContent = `🎡 ${BRAND_INFO.name} — Bàn Cờ 56 Ô`;
  }
  if (els.lobbyBrandTagline && BRAND_INFO.tagline) {
    els.lobbyBrandTagline.textContent = `“${BRAND_INFO.tagline}”`;
  }
  if (BRAND_INFO.ideaCredit) {
    for (const el of document.querySelectorAll('[data-idea-credit]')) el.textContent = BRAND_INFO.ideaCredit;
  }
  if (BRAND_INFO.mediaPartnerCredit) {
    for (const el of document.querySelectorAll('[data-media-partner-credit]')) el.textContent = BRAND_INFO.mediaPartnerCredit;
  }
  if (els.lobbyBrandSubtitle && BRAND_INFO.currencyName) {
    els.lobbyBrandSubtitle.textContent = `Quay Vòng Quay Di Sản đi khắp 34 tỉnh thành, mua địa danh, dựng kỳ quan và mở câu chuyện sử, địa của từng vùng đất.`;
  }
  if (els.welcomeLogItem && BRAND_INFO.name) {
    els.welcomeLogItem.textContent = `Chào mừng bạn đến với ${BRAND_INFO.name}!`;
  }
  if (els.hudPot && !state.patch) {
    els.hudPot.innerHTML = `🎁 <span class="lbl">Quỹ:</span> ${fmtMoney(100)}`;
  }
}

function spawnFloatingDom(worldPos, text, kind = 'gain') {
  if (!scene3d || !els.fxLayer) return;
  const screen = scene3d.projectWorldToScreen(worldPos);
  if (!screen) return;

  const vw = window.innerWidth || 1280;
  const vh = window.innerHeight || 720;
  const clampedX = Math.max(56, Math.min(vw - 56, screen.x));
  const clampedY = Math.max(68, Math.min(vh - 96, screen.y));

  const el = document.createElement('div');
  el.className = `float-money ${kind}`;
  el.textContent = text;
  el.style.left = `${clampedX}px`;
  el.style.top = `${clampedY}px`;
  els.fxLayer.appendChild(el);
  setTimeout(() => el.remove(), 2150);
}

function showDiceBanner(dice) {
  if (!els.diceBanner || !dice) return;
  const sum = dice.finalSteps ?? dice.total;
  const isDrum = dice.mode === 'bronze_drum_v4' || dice.mode === 'bronze_drum_14';
  const hasDouble = Boolean(dice.isDouble || dice.extraTurn || dice.bonusTriggered);
  if (isDrum && !dice.byCard) {
    els.diceBanner.textContent = hasDouble
      ? `🎡 VÒNG QUAY DI SẢN: ${sum} BƯỚC${dice.extraTurn ? ' — ★ LƯỢT ĐÔI!' : '!'}`
      : `🎡 Vòng Quay Di Sản: ${sum} bước`;
  } else {
    els.diceBanner.textContent = dice.die2 > 0
      ? `🎲 ${dice.die1} + ${dice.die2} = ${sum} bước`
      : `🎲 ${sum} bước`;
  }
  els.diceBanner.classList.remove('hidden');
  clearTimeout(showDiceBanner._t);
  showDiceBanner._t = setTimeout(() => {
    els.diceBanner.classList.add('hidden');
  }, hasDouble ? 2200 : 1700);
}

function showTxBanner(msg, kind = 'is-special', durationMs = 2300) {
  if (!els.txBanner || !msg) return;
  const diceVisible = els.diceBanner && !els.diceBanner.classList.contains('hidden');
  els.txBanner.textContent = msg;
  els.txBanner.className = `tx-banner ${kind}${diceVisible ? ' under-dice' : ''}`;
  clearTimeout(showTxBanner._t);
  showTxBanner._t = setTimeout(() => {
    els.txBanner.classList.add('hidden');
  }, durationMs);
}

function requestSkipPresentation() {
  state.skipRequested = true;
  scene3d?.setSpeedMultiplier(4.5);
  if (state._activeCardResolve) {
    els.eventCardModal?.classList.add('hidden');
    const fn = state._activeCardResolve;
    state._activeCardResolve = null;
    fn();
  }
}

function waitPresentationMs(ms) {
  if (state.skipRequested || ms <= 0) return Promise.resolve();
  return new Promise((resolve) => {
    const start = performance.now();
    const tick = () => {
      if (state.skipRequested || performance.now() - start >= ms) {
        resolve();
      } else {
        setTimeout(tick, 40);
      }
    };
    setTimeout(tick, Math.min(40, ms));
  });
}

/**
 * Sau khi máy phóng vào sa bàn xem mảnh tỉnh: xem đủ rồi đưa máy về ô đất gốc.
 * Ô có công trình thì đợi lồng kính chụp xuống và dừng thêm một nhịp để xem. Trả false nếu máy không ghé sa bàn.
 */
async function returnToHomeTile(getSpeed) {
  const visit = scene3d.takeMapVisit();
  if (!visit) return false;
  await waitPresentationMs((visit.sec * 1000) / getSpeed());
  const arrived = scene3d.panCameraBeforeAction(visit.built ? scene3d.getCaseWorldPos(visit.nodeId) : scene3d.getTileWorldPos(visit.nodeId), {
    playerId: visit.playerId,
    mode: visit.built ? 'case' : 'tile',
    speedMult: getSpeed()
  });
  await arrived;
  if (!visit.built) return true;
  // Có trần thời gian để không bao giờ đứng ván
  for (let i = 0; i < 40 && !state.skipRequested && !scene3d.isCaseSettled(visit.nodeId); i++) await waitPresentationMs(80);
  await waitPresentationMs(800 / getSpeed());
  return true;
}

/** Sang lượt người khác (cả bot): máy về nhân vật của họ, dừng một nhịp, rồi mới tới vòng quay. */
async function greetNextPlayer(playerId, getSpeed) {
  if (!playerId || state.greetedPlayerId === playerId) return;
  state.greetedPlayerId = playerId;
  if (!scene3d.isCameraFollowing(playerId)) return;
  const name = state.patch?.players?.find((p) => p.id === playerId)?.name;
  if (name) setAnimStatus(`🎯 Tới lượt ${name}`);
  const t0 = performance.now();
  await scene3d.panCameraBeforeAction(scene3d.getPlayerWorldPos(playerId), { playerId, mode: 'player', speedMult: getSpeed() });
  // Người thật bấm quay khi máy đã đứng sẵn ở nhân vật của mình thì không bắt đợi nữa
  const wasThere = performance.now() - t0 < 50;
  if (!wasThere || playerId !== state.playerId) await waitPresentationMs(700 / getSpeed());
}

/** Đợi đồng xu cuối cùng chạm đích rồi mới giao hàng; bấm Tua nhanh thì xu tới ngay; có trần thời gian phòng khi thẻ trình duyệt bị ẩn. */
function waitCoinsLanded(landed, speed = 1) {
  return new Promise((resolve) => {
    let over = false;
    const end = () => {
      if (over) return;
      over = true;
      resolve();
    };
    Promise.resolve(landed).then(end, end);
    const start = performance.now();
    const tick = () => {
      if (over) return;
      if (state.skipRequested) scene3d?.finishCoins?.();
      if (state.skipRequested || performance.now() - start > 4200 / Math.max(0.5, speed)) end();
      else setTimeout(tick, 40);
    };
    tick();
  });
}

function getDisplayedMoney(player) {
  if (!player) return 0;
  return state.displayMoney.has(player.id) ? state.displayMoney.get(player.id) : player.money;
}

function syncDisplayMoneyImmediate(patch) {
  for (const raf of state.moneyAnimFrames.values()) cancelAnimationFrame(raf);
  state.moneyAnimFrames.clear();
  state.moneyDeltaBadges.clear();
  for (const pl of patch?.players || []) {
    state.displayMoney.set(pl.id, pl.money);
  }
}

function animateDisplayMoney(playerId, targetMoney, explicitDelta = null) {
  if (!playerId) return;
  const current = state.displayMoney.has(playerId)
    ? state.displayMoney.get(playerId)
    : targetMoney;
  const delta = explicitDelta !== null ? explicitDelta : targetMoney - current;

  if (state.moneyAnimFrames.has(playerId)) {
    cancelAnimationFrame(state.moneyAnimFrames.get(playerId));
    state.moneyAnimFrames.delete(playerId);
  }

  if (delta !== 0) {
    state.moneyDeltaBadges.set(playerId, {
      text: `${delta > 0 ? '+' : '-'}${fmtMoney(Math.abs(delta))}`,
      kind: delta > 0 ? 'gain' : 'loss',
      ts: performance.now()
    });
    const badgeEl = els.playersDock?.querySelector(`[data-money-badge="${playerId}"]`);
    if (badgeEl) {
      badgeEl.textContent = state.moneyDeltaBadges.get(playerId).text;
      badgeEl.className = `money-delta-flash ${delta > 0 ? 'gain' : 'loss'}`;
    }
    setTimeout(() => {
      const b = state.moneyDeltaBadges.get(playerId);
      if (b && performance.now() - b.ts >= 2450) {
        state.moneyDeltaBadges.delete(playerId);
        const curBadgeEl = els.playersDock?.querySelector(`[data-money-badge="${playerId}"]`);
        if (curBadgeEl) {
          curBadgeEl.textContent = '';
          curBadgeEl.className = 'money-delta-flash hidden';
        }
      }
    }, 2600);
  }

  const duration = state.skipRequested ? 100 : 680;
  const startTime = performance.now();
  const step = (now) => {
    const p = Math.min(1, (now - startTime) / duration);
    const eased = 1 - Math.pow(1 - p, 2.5);
    const val = Math.round(current + (targetMoney - current) * eased);
    state.displayMoney.set(playerId, val);

    const moneyEl = els.playersDock?.querySelector(`[data-money-player="${playerId}"]`);
    const shortEl = els.playersDock?.querySelector(`[data-money-short="${playerId}"]`);
    const fullStr = fmtMoney(val);
    const shortStr = fmtMoneyShort(val);
    if (moneyEl) moneyEl.textContent = fullStr;
    if (shortEl) shortEl.textContent = shortStr !== fullStr ? shortStr : '';

    if (p < 1) {
      state.moneyAnimFrames.set(playerId, requestAnimationFrame(step));
    } else {
      state.displayMoney.set(playerId, targetMoney);
      state.moneyAnimFrames.delete(playerId);
    }
  };
  state.moneyAnimFrames.set(playerId, requestAnimationFrame(step));
}

function setAnimStatus(text) {
  state.animStage = 'busy';
  state.animStatusText = text;
  renderActionBar();
}

function showEventCardModal(cardId, deck = 'chance', getSpeed = () => 1, actorName = '', isHumanActor = false, handFull = false) {
  if (!els.eventCardModal) return Promise.resolve();
  const list = deck === 'chest' ? (state.cardsCatalog.chest || []) : (state.cardsCatalog.chance || []);
  const card = list.find((c) => c.id === cardId) || {
    title: deck === 'chest' ? 'Thẻ Lễ Hội' : 'Thẻ Hành Trình',
    desc: actorName ? `${actorName} vừa kích hoạt một thẻ sự kiện đặc biệt.` : 'Kích hoạt sự kiện đặc biệt.',
    action: 'info'
  };
  const isChest = deck === 'chest';

  els.eventCardShell.className = `event-card-3d ${isChest ? 'is-chest' : 'is-chance'}`;
  els.eventCardBadge.textContent = isChest ? '🏮 THẺ LỄ HỘI' : '🎒 THẺ HÀNH TRÌNH';
  const actorNode = state.patch?.players?.find((pl) => pl.name === actorName)?.nodeId || '';
  const artPrefix = isChest ? 'khi_van_' : 'co_hoi_';
  const artRegions = ['nam', 'tay', 'bac', 'dong'];
  const artNode = actorNode.startsWith(artPrefix)
    ? actorNode
    : artPrefix + artRegions[[...String(cardId)].reduce((n, ch) => n + ch.charCodeAt(0), 0) % 4];
  els.eventCardIcon.innerHTML = `<img src="./assets/cards/tranh_${artNode}.webp" alt="" width="640" height="360" decoding="async" />`;
  els.eventCardTitle.textContent = card.title || 'Thẻ Sự Kiện';
  els.eventCardDesc.textContent = card.desc || '';

  let effText = '✨ Kích hoạt hiệu ứng';
  if (card.action === 'money' && card.amount) {
    effText = card.amount > 0 ? `+${fmtMoney(card.amount)}` : `-${fmtMoney(Math.abs(card.amount))}`;
  } else if (card.action === 'pay_to_pot' && card.amount) {
    effText = `Đóng góp Quỹ Lễ Hội -${fmtMoney(card.amount)}`;
  } else if (card.action === 'pay_per_province_to_pot' && card.amountPerProvince) {
    effText = `Đóng góp Quỹ ${fmtMoney(card.amountPerProvince)} / tỉnh sở hữu`;
  } else if (card.action === 'claim_festival_pot_share') {
    effText = 'Nhận thưởng từ Quỹ Lễ Hội';
  } else if (card.action === 'collect_from_each' && card.amount) {
    effText = `Thu +${fmtMoney(card.amount)} từ mỗi đối thủ`;
  } else if (card.action === 'pay_each_player' && card.amount) {
    effText = `Gửi tặng mỗi người chơi ${fmtMoney(card.amount)}`;
  } else if (card.action === 'bonus_per_upgraded_province' && card.amountPerProvince) {
    effText = `Thưởng +${fmtMoney(card.amountPerProvince)} / tỉnh có địa danh`;
  } else if (card.action === 'repair_per_landmark') {
    effText = 'Bảo trì theo số công trình đang sở hữu';
  } else if (card.action === 'weather_bonus') {
    effText = 'Chuyển thời tiết thuận lợi & nhận thưởng';
  } else if (card.action === 'go_to_jail') {
    effText = '⛵ Di chuyển thẳng tới Bến Phà Chờ Gió';
  } else if (card.action === 'grant_held_card') {
    const heldDef = (state.cardsCatalog.journeyItems || []).find((c) => c.id === card.heldCardId);
    effText = handFull
      ? '🎴 Túi thẻ đã đầy, thẻ này đổi thành Xu'
      : `🎴 Vào túi thẻ: ${heldDef?.name || 'Thẻ Đặc Quyền'}. ${HELD_CARD_WHEN[card.heldCardId] || ''}`;
  } else if (card.action === 'move_relative') {
    effText = card.steps < 0 ? `👣 Lùi ${Math.abs(card.steps)} ô` : `👣 Tiến ${card.steps} ô`;
  } else if (card.action === 'free_upgrade_one') {
    effText = '⬆️ Nâng cấp miễn phí 1 tỉnh +1 Stage';
  } else if (card.action === 'jump_to_go_with_card' || card.action === 'jump_to_node' || card.action === 'jump_to_with_bonus') {
    effText = `🧭 Đi thẳng tới ${state.nodeById.get(card.targetNodeId)?.name || 'điểm mốc'}`;
  }
  els.eventCardEffect.textContent = effText;
  if (els.btnEventCardOk) {
    els.btnEventCardOk.textContent = isHumanActor ? 'Xác nhận & Tiếp tục' : 'Tiếp tục';
  }
  els.eventCardModal.classList.remove('hidden');

  return new Promise((resolve) => {
    let closed = false;
    const finish = () => {
      if (closed) return;
      closed = true;
      state._activeCardResolve = null;
      els.eventCardModal.classList.add('hidden');
      resolve();
    };
    state._activeCardResolve = finish;
    els.btnEventCardOk.onclick = finish;
    els.eventCardModal.onclick = (e) => {
      if (e.target === els.eventCardModal) finish();
    };

    if (!isHumanActor) {
      const autoHold = Math.round(2200 / getSpeed());
      const start = performance.now();
      const checkAuto = () => {
        if (closed) return;
        if (state.skipRequested || performance.now() - start >= autoHold) {
          finish();
        } else {
          setTimeout(checkAuto, 60);
        }
      };
      setTimeout(checkAuto, Math.min(80, autoHold));
    }
  });
}

let netClient = new MonopolyWsClient();
let isLocalMode = false;
let connectionMode = 'ws';
let scene3d = null;

/** Số bot của nút "Chơi ngay", chọn ở sảnh và nhớ trong máy. */
const BOT_COUNT_KEY = 'vndk_bot_count';
const BOT_COUNT_DEFAULT = 3;
const toBotCount = (v) => ([1, 2, 3].includes(Number(v)) ? Number(v) : BOT_COUNT_DEFAULT);
let botCount = BOT_COUNT_DEFAULT;
try { botCount = toBotCount(localStorage.getItem(BOT_COUNT_KEY)); } catch { /* trình duyệt chặn lưu trữ */ }

function renderBotCount() {
  document.querySelectorAll('[data-bot-count]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(Number(btn.dataset.botCount) === botCount));
  });
  if (els.btnQuickPlay && !state.quickPlayBusy) els.btnQuickPlay.textContent = `⚡ Chơi ngay với ${botCount} bot`;
  if (isLocalMode && !isShared() && els.lobbyModeBadge) els.lobbyModeBadge.textContent = `🎮 Chơi ngay trên máy này với ${botCount} bot`;
}

document.querySelectorAll('[data-bot-count]').forEach((btn) => {
  btn.onclick = () => {
    if (state.quickPlayBusy) return;
    botCount = toBotCount(btn.dataset.botCount);
    try { localStorage.setItem(BOT_COUNT_KEY, String(botCount)); } catch { /* trình duyệt chặn lưu trữ */ }
    renderBotCount();
  };
});
renderBotCount();

/** Chơi chung một máy: số người thật, tên từng người nhớ trong máy để ván sau khỏi gõ lại. */
const SHARED_STORE_KEY = 'vndk_shared_seats';
const toSeatCount = (v) => ([2, 3, 4].includes(Number(v)) ? Number(v) : 4);
let sharedSaved = {};
try { sharedSaved = JSON.parse(localStorage.getItem(SHARED_STORE_KEY)) || {}; } catch { /* trình duyệt chặn lưu trữ */ }
let seatCount = toSeatCount(sharedSaved.count);

function rememberShared(changes) {
  sharedSaved = { ...sharedSaved, ...changes };
  try { localStorage.setItem(SHARED_STORE_KEY, JSON.stringify(sharedSaved)); } catch { /* trình duyệt chặn lưu trữ */ }
}

function renderSeatCount() {
  document.querySelectorAll('[data-seat-count]').forEach((btn) => {
    btn.setAttribute('aria-pressed', String(Number(btn.dataset.seatCount) === seatCount));
  });
  document.getElementById('btn-shared-play').textContent = `👥 Chơi chung máy này, ${seatCount} người`;
}

document.querySelectorAll('[data-seat-count]').forEach((btn) => {
  btn.onclick = () => {
    seatCount = toSeatCount(btn.dataset.seatCount);
    rememberShared({ count: seatCount });
    renderSeatCount();
  };
});
renderSeatCount();

function setConnectionModeUi(modeOrLocal) {
  const mode =
    modeOrLocal === true
      ? 'local'
      : modeOrLocal === false
        ? 'ws'
        : String(modeOrLocal || 'ws');
  connectionMode = mode;
  isLocalMode = mode === 'local';
  if (els.lobbyModeBadge) {
    els.lobbyModeBadge.className = `mode-badge ${isLocalMode ? 'is-local' : ''}`;
    if (mode === 'local') {
      renderBotCount();
    } else if (mode === 'online') {
      els.lobbyModeBadge.textContent = '🌐 Chơi qua Internet: 2 đến 4 người, chung mã phòng';
    } else {
      els.lobbyModeBadge.textContent = '🌐 Đã kết nối: chơi chung bằng mã phòng';
    }
  }
  if (els.lobbyJoinSection) {
    els.lobbyJoinSection.classList.toggle('hidden', isLocalMode);
  }
}

function normalizeRelUrl(u) {
  if (!u) return '';
  if (u.startsWith('/assets/')) return `.${u}`;
  if (u.startsWith('assets/')) return `./${u}`;
  return u;
}

function showToast(msg) {
  els.toast.textContent = msg;
  els.toast.classList.remove('hidden');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => els.toast.classList.add('hidden'), 3200);
}

function maybeNotifyIdle() {
  if (state.patchQueue.length > 0 || state.isPresenting) return;
  const turnModalOpen = els.turnOrderModal && !els.turnOrderModal.classList.contains('hidden');
  if (turnModalOpen || scene3d?.opening.active) return;
  netClient?.notifyPresentationIdle?.();
}

/** Phòng chờ chung một máy: ghi rõ đang sửa cho ghế nào. */
const seatPayload = () => (isShared() ? { seatId: state.playerId } : {});

/** Nhân vật quân cờ: bảng chọn ở sảnh và hình trên bàn đều theo danh sách máy chủ gửi về. */
const characterPicker = new CharacterPicker(document.getElementById('character-picker'), {
  onPick: (characterId) => sendAction('player:character', { characterId, ...seatPayload() }),
  colors: () => PLAYER_COLORS
});
characterPicker.load().then(() => state.patch && renderAll()).catch(() => { characterPicker.root.hidden = true; });

function syncCharacters(patch) {
  for (const pl of patch?.players || []) {
    const id = characterPicker.idOf(pl);
    if (id) scene3d?.setPlayerCharacter?.(pl.id, id).catch(() => {});
  }
  const waiting = patch?.phase === 'WAITING' && !state.qaPilotMode;
  const slot = document.getElementById(waiting ? 'character-slot-waiting' : 'character-slot-setup');
  if (slot && characterPicker.root.parentElement !== slot) slot.append(characterPicker.root);
  characterPicker.setRoom(waiting ? { players: patch.players, myId: state.playerId, shared: isShared() } : null);
}

/** Chân dung tròn viền màu người chơi; chưa có nhân vật thì chấm màu như cũ. */
function playerFaceHtml(pl, color) {
  const id = characterPicker.idOf(pl);
  return id
    ? `<span class="nv-face" style="border-color:${color}"><img src="${portraitUrl(id)}" alt="" width="256" height="256" /></span>`
    : `<span class="player-dot" style="background:${color}"></span>`;
}

/** Tên người chơi nhớ trong máy để lần sau khỏi gõ lại. */
const NAME_STORE_KEY = 'vndk_player_name';

function rememberPlayerName(name) {
  els.playerNameInput.value = name;
  try { localStorage.setItem(NAME_STORE_KEY, name); } catch { /* trình duyệt chặn lưu trữ */ }
}

/** Ô đổi tên nằm ngoài danh sách người chơi, vì danh sách vẽ lại mỗi khi máy chủ gửi trạng thái mới. */
function openRenameForm() {
  els.renameInput.value = state.patch?.players.find((p) => p.id === state.playerId)?.name || '';
  els.renameForm.classList.remove('hidden');
  els.renameInput.focus();
  els.renameInput.select();
}

/** Phòng chờ chung một máy: chọn người đang được sửa tên hoặc nhân vật. */
function selectWaitingSeat(seatId) {
  if (!isShared() || seatId === state.playerId) return;
  state.playerId = seatId;
  renderAll();
}

function closeRenameForm() {
  els.renameForm.classList.add('hidden');
}

async function submitRename() {
  const name = els.renameInput.value.trim();
  if (!name) return showToast('Bạn chưa nhập tên.');
  const res = await sendAction('player:rename', { name, ...seatPayload() }, { triggerBtn: els.btnRenameSave });
  if (!res?.ok) return;
  if (isShared() && state.playerId !== 'p1') rememberShared({ names: { ...sharedSaved.names, [state.playerId]: res.name || name } });
  else rememberPlayerName(res.name || name);
  closeRenameForm();
}

try {
  const savedName = localStorage.getItem(NAME_STORE_KEY);
  if (savedName) els.playerNameInput.value = savedName;
} catch { /* trình duyệt chặn lưu trữ */ }
els.playerNameInput.addEventListener('change', () => {
  const name = els.playerNameInput.value.trim();
  if (name) rememberPlayerName(name);
});
els.renameForm.addEventListener('submit', (e) => {
  e.preventDefault();
  submitRename();
});
els.btnRenameCancel.addEventListener('click', closeRenameForm);

async function applyFullSync(res) {
  closeRenameForm();
  state.roomCode = res.roomCode;
  state.playerId = res.playerId;
  state.sharedSeats = res.seatIds?.length > 1 ? res.seatIds : null;
  document.body.classList.toggle('chung-may', isShared());
  if (res.reconnectToken) state.reconnectToken = res.reconnectToken;

  netClient.saveSession({
    roomCode: state.roomCode,
    playerId: state.playerId,
    reconnectToken: state.reconnectToken
  });

  if (!state.boardGraph && res.fullSync?.boardGraph) {
    state.boardGraph = res.fullSync.boardGraph;
    state.landmarksLore = res.fullSync.landmarksLore || null;
    state.nodeById = new Map(state.boardGraph.nodes.map((n) => [n.id, n]));
    state.cardsCatalog = res.fullSync.cardsCatalog || { journeyItems: [], chance: [], chest: [] };
    await scene3d.loadBoard(state.boardGraph);
  } else if (res.fullSync?.cardsCatalog) {
    state.cardsCatalog = res.fullSync.cardsCatalog;
  }

  state.patchQueue = [];
  state.pendingTurnEvents = [];
  state.isPresenting = false;
  state.animStage = 'idle';
  state.skipRequested = false;
  state.turnOrderShownForGame = false;
  if (state._activeCardResolve) state._activeCardResolve();

  if (res.fullSync?.statePatch) {
    const patch = res.fullSync.statePatch;
    state.patch = patch;
    state.presentedDiceSeq = patch.lastDice?.seq || 0;
    state.presentedMoveSeq = patch.lastMove?.seq || 0;
    syncDisplayMoneyImmediate(patch);
    for (const ev of patch.latestEvents || []) {
      if (!state.seenEventIds.has(ev.id)) {
        state.seenEventIds.add(ev.id);
        state.eventsHistory.push(ev);
      }
    }
    if (state.eventsHistory.length > 35) state.eventsHistory = state.eventsHistory.slice(-35);

    const activePlayer = patch.players?.find((p) => p.id === patch.currentPlayerId);
    if (activePlayer) {
      state.inspectedNodeId = activePlayer.nodeId;
      scene3d?.setInspectedNode(activePlayer.nodeId);
    }
    scene3d?.syncStateImmediate(patch);
    if (patch.phase !== 'WAITING') await enterStage(); // vào lại ván đang dở cũng đợi đủ cảnh
    renderAll();
    if (patch.phase !== 'WAITING') {
      maybeNotifyIdle();
    }
  }
}

function enqueueStatePatch(patch) {
  if (!patch) return;
  patch._receivedAt = performance.now();
  if (!state.patch || patch.phase === 'WAITING') {
    state.patchQueue = [];
    state.pendingTurnEvents = [];
    state.patch = patch;
    state.presentedDiceSeq = patch.lastDice?.seq || 0;
    state.presentedMoveSeq = patch.lastMove?.seq || 0;
    if (patch.phase === 'WAITING') {
      state.turnOrderShownForGame = false;
      state.greetedPlayerId = null;
      state.deedModalManual = false;
      state.drawerPlayerId = null;
    }
    syncDisplayMoneyImmediate(patch);
    for (const ev of patch.latestEvents || []) {
      if (!state.seenEventIds.has(ev.id)) {
        state.seenEventIds.add(ev.id);
        state.eventsHistory.push(ev);
      }
    }
    scene3d?.syncStateImmediate(patch);
    renderAll();
    if (patch.phase !== 'WAITING') {
      maybeNotifyIdle();
    }
    return;
  }

  state.patchQueue.push(patch);
  drainPatchQueue();
}

/** Màn chờ trước ván đầu tiên: chỉ vén khi phòng, đồ bàn, quân cờ, các ô đã đủ. Gọi lại nhiều lần vẫn là một lượt. */
const arUi = new ArUi({ getScene: () => scene3d, toast: showToast });
const curtain = new StageCurtain(() => state.brand?.name);
function enterStage() {
  if (!scene3d || state.qaPilotMode) return Promise.resolve();
  // Đợi trả lời quyền camera, nhưng không để hộp hỏi bị bỏ quên làm đứng ván
  return (state.stagePromise ||= curtain.wait(scene3d).then(() => Promise.race([arUi.startIfWanted(), new Promise((r) => { setTimeout(r, 20000); })])));
}

async function drainPatchQueue() {
  if (state.isPresenting) return;
  state.isPresenting = true;
  try {
    if (state.patchQueue[0]?.phase !== 'WAITING') await enterStage();
    while (state.patchQueue.length > 0) {
      const nextPatch = state.patchQueue.shift();
      const prevPatch = state.patch;
      try {
        await presentPatchTransition(prevPatch, nextPatch);
      } catch (err) {
        console.error('[PresentationDirector] Lỗi trình diễn:', err);
        state.patch = nextPatch;
        syncDisplayMoneyImmediate(nextPatch);
        scene3d?.syncFinalState(nextPatch);
      }
    }
  } finally {
    state.isPresenting = false;
    state.animStage = 'idle';
    state.animStatusText = '';
    state.skipRequested = false;
    scene3d?.setSpeedMultiplier(state.speedMultiplier);
    renderAll();
    maybeNotifyIdle();
  }
}

function appendLogEntry(ev) {
  if (!ev || state.seenEventIds.has(ev.id)) return;
  state.seenEventIds.add(ev.id);
  state.eventsHistory.push(ev);
  if (state.eventsHistory.length > 35) state.eventsHistory.shift();
  renderEventLogOnly();
}

function renderEventLogOnly() {
  const recent = state.eventsHistory.slice().reverse();
  if (els.tickerDock && state.patch && state.patch.phase !== 'WAITING') {
    els.tickerDock.classList.remove('hidden');
  } else if (els.tickerDock) {
    els.tickerDock.classList.add('hidden');
  }
  if (els.tickerLines) {
    const top2 = recent.slice(0, 2);
    els.tickerLines.innerHTML = top2.length
      ? top2.map((ev) => `<div class="ticker-line" title="${ev.text}">${ev.text}</div>`).join('')
      : `<div class="ticker-line">Chào mừng bạn đến với ${escapeHtml(BRAND_INFO.name)}!</div>`;
  }
  if (els.eventLog) {
    els.eventLog.innerHTML = recent
      .slice(0, 25)
      .map((ev) => `<div class="event-item">${ev.text}</div>`)
      .join('');
  }
}

function updateHudPotOnly(patch) {
  if (els.hudPot && patch) {
    els.hudPot.innerHTML = `🎁 <span class="lbl">Quỹ:</span> ${fmtMoney(patch.festivalPot)}`;
  }
}

function findCardDef(cardId, deck = 'chance') {
  const list = deck === 'chest' ? (state.cardsCatalog.chest || []) : (state.cardsCatalog.chance || []);
  return list.find((c) => c.id === cardId) || null;
}

/** Chung một máy: diễn xong nước đi thì giao máy cho người phải bấm tiếp theo. */
function passDevice(patch) {
  if (!isShared() || !patch.seatId || patch.seatId === state.playerId) return;
  if (state.drawerPlayerId === state.playerId) state.drawerPlayerId = null;
  state.playerId = patch.seatId;
  handBag.close();
  state.seatSince = performance.now();
  // Hộp đấu giá và hộp câu hỏi đã ghi tên người được mời.
  if (['AUCTION', 'QUIZ', 'GAME_OVER'].includes(patch.phase)) return;
  showTxBanner(`👉 ${patch.phase === 'PRE_ROLL' ? 'Đến lượt' : 'Mời đi tiếp:'} ${seatName()}`, 'is-special', 2600);
}

async function presentPatchTransition(prevPatch, nextPatch) {
  // Hợp nhất đầy đủ mọi sự kiện từ turn_event và latestEvents, bảo toàn thứ tự & chống lặp
  const evMap = new Map();
  for (const ev of state.pendingTurnEvents.splice(0)) {
    if (ev && !state.seenEventIds.has(ev.id)) evMap.set(ev.id, ev);
  }
  for (const ev of nextPatch.latestEvents || []) {
    if (ev && !state.seenEventIds.has(ev.id) && !evMap.has(ev.id)) evMap.set(ev.id, ev);
  }
  const newEvents = Array.from(evMap.values()).sort((a, b) => (a.id || 0) - (b.id || 0));

  const hasNewDice = Boolean(
    nextPatch.lastDice &&
      (nextPatch.lastDice.seq || 0) > state.presentedDiceSeq &&
      !nextPatch.lastDice.byCard
  );
  const hasNewMove = Boolean(
    nextPatch.lastMove && (nextPatch.lastMove.seq || 0) > state.presentedMoveSeq
  );

  // Giữ workingPatch phản ánh trạng thái ĐANG DIỄN để HUD không tiết lộ trước kết quả
  const workingPatch = prevPatch
    ? {
        ...prevPatch,
        players: (prevPatch.players || []).map((p) => ({
          ...p,
          money: getDisplayedMoney(p)
        })),
        ownership: { ...(prevPatch.ownership || {}) }
      }
    : nextPatch;
  state.patch = workingPatch;

  const actorId =
    nextPatch.lastDice?.playerId ||
    nextPatch.lastMove?.playerId ||
    newEvents[0]?.data?.playerId ||
    prevPatch?.currentPlayerId ||
    nextPatch.currentPlayerId;
  const actor =
    (nextPatch.players || []).find((p) => p.id === actorId) ||
    (workingPatch.players || []).find((p) => p.id === actorId);
  const actorName = actor?.name || 'Người chơi';
  const isHumanActor = Boolean(state.playerId && (isShared() || actorId === state.playerId) && !actor?.isBot);
  // Tốc độ 1.0x đồng đều cho Người và Bot
  const getSpeed = () => (state.skipRequested ? 4.5 : state.speedMultiplier);

  const prevActorNodeId = prevPatch?.players?.find((p) => p.id === actorId)?.nodeId;
  const stepCreditMoney = (pid, delta) => {
    if (!pid || !delta) return;
    const wPl = workingPatch.players?.find((pl) => pl.id === pid);
    const base = wPl ? wPl.money : getDisplayedMoney({ id: pid, money: 0 });
    const nextVal = base + delta;
    if (wPl) wPl.money = nextVal;
    scene3d?.setPlayerCash?.(pid, nextVal);
    animateDisplayMoney(pid, nextVal, delta);
  };

  const handledIds = new Set();

  /** Đi ngang một ô: diễn tiền qua Khởi Hành, phí đường của chủ đô thị. Trả true nếu có chuyện để dừng lại xem. */
  const settlePassedNode = (pid, stepNodeId) => {
    let paused = false;
    if (stepNodeId === 'go_khoi_hanh') {
      const pg = newEvents.find((e) => e.type === 'pass_go' && (e.data?.playerId ?? pid) === pid && !handledIds.has(e.id));
      if (pg) {
        handledIds.add(pg.id);
        const gain = pg.data?.totalGain || pg.data?.amount || 0;
        scene3d.playPassGoFx(pid, gain);
        stepCreditMoney(pid, gain);
        appendLogEntry(pg);
        showTxBanner(`🎉 ${pg.text}`, 'is-gain');
        paused = true;
      }
    }
    const ht = newEvents.find(
      (e) => e.type === 'hub_transit' && e.data?.nodeId === stepNodeId && !handledIds.has(e.id)
    );
    if (ht) {
      handledIds.add(ht.id);
      const fee = Math.abs(ht.data?.fee || ht.data?.amount || 0);
      scene3d.playMoneyTransfer({
        fromPlayerId: pid,
        toPlayerId: ht.data?.ownerId,
        amount: fee,
        anchorNodeId: stepNodeId,
        colorHex: 0x38bdf8
      });
      stepCreditMoney(pid, -fee);
      if (ht.data?.ownerId) stepCreditMoney(ht.data.ownerId, fee);
      appendLogEntry(ht);
      showTxBanner(`🚆 ${ht.text}`, 'is-loss');
      paused = true;
    }
    return paused;
  };

  /** Diễn một chuyến đi trên bàn: đi bộ, tàu, thuyền, ô tô theo từng ô; fly thì bay thẳng rồi mới tính tiền dọc đường. */
  const presentTrip = async (pid, fromId, path, { fly = false, toJail = false, lead = '' } = {}) => {
    const who = `${lead}${(nextPatch.players || []).find((p) => p.id === pid)?.name || actorName}`;
    const endId = path[path.length - 1];
    const endName = state.nodeById.get(endId)?.name || '';
    const trip = scene3d.describeTravel(pid, path);
    setAnimStatus(fly
      ? `✈️ ${who} bay tới ${endName}...`
      : `${trip.icon} ${who} ${trip.label} ${path.length} ô${endName ? ` tới ${endName}` : ''}...`);
    await scene3d.panCameraBeforeAction(scene3d.getTileWorldPos(fromId || path[0]), {
      playerId: pid,
      mode: 'tile',
      speedMult: getSpeed()
    });
    const settle = async (id) => {
      if (settlePassedNode(pid, id)) await waitPresentationMs(Math.round(560 / getSpeed()));
    };
    if (fly) {
      await scene3d.playAirportFlight(pid, fromId, endId, getSpeed(), { toJail });
      for (const id of path) await settle(id);
    } else {
      await scene3d.playTokenWalk(pid, path, { speedMult: getSpeed(), onStepLand: settle, toJail });
    }
  };

  if (hasNewDice || hasNewMove) scene3d?.opening.finish();

  // NHỊP 0: Khoá thanh hành động & ẩn modal khi đang diễn hoạt ảnh (giữ nguyên modal đấu giá khi chỉ có bid/pass)
  state.skipRequested = false;
  const isAuctionStepOnly = Boolean(
    nextPatch.phase === 'AUCTION' &&
      !hasNewDice &&
      !hasNewMove &&
      newEvents.length > 0 &&
      newEvents.every((e) => ['auction_bid', 'auction_pass', 'auction_start'].includes(e.type))
  );
  if (
    !isAuctionStepOnly &&
    (hasNewDice || hasNewMove || newEvents.some((e) => !['join', 'game_start'].includes(e.type)))
  ) {
    state.animStage = 'busy';
    renderCardPickModal(null, false);
    if (!state.deedModalManual || isHumanActor) {
      state.deedModalManual = false;
      renderLandingDeedModal(null);
    } else {
      renderLandingDeedModal(workingPatch);
    }
    renderAuctionModal(null);
    renderActionBar();
  }

  // NHỊP 1: Quay Vòng Quay Di Sản -> chỉ hiện kết quả & log SAU KHI bi dừng
  if (hasNewDice) {
    state.presentedDiceSeq = nextPatch.lastDice.seq;
    await greetNextPlayer(actorId, getSpeed);
    scene3d?.focusPlayerSmooth(actorId);
    setAnimStatus(`🎡 ${actorName} đang quay Vòng Quay Di Sản...`);
    if (scene3d?.autoZoomDrum) {
      await scene3d.panCameraBeforeAction(scene3d.getDrumWorldPos(), {
        playerId: actorId,
        mode: 'drum',
        speedMult: getSpeed(),
        maxWaitMs: 360
      });
    }
    await scene3d.playDiceRoll(nextPatch.lastDice, actorId, getSpeed());
    showDiceBanner(nextPatch.lastDice);
    const rollEv = newEvents.find((e) =>
      ['roll', 'jail_break_roll', 'jail_stay', 'jail_forced_bail'].includes(e.type)
    );
    if (rollEv) {
      handledIds.add(rollEv.id);
      if (rollEv.type !== 'roll') {
        showTxBanner(rollEv.text, rollEv.type === 'jail_break_roll' ? 'is-gain' : 'is-loss');
      }
      appendLogEntry(rollEv);
    }
    await waitPresentationMs(Math.round(420 / getSpeed()));
  }

  // NHỊP 2: Di chuyển trên sa bàn (Bay Máy bay 3D hoặc Nhảy từng ô) -> trừ phí & ghi log SAU KHI hạ cánh
  let landedNodeId = null;
  if (hasNewMove) {
    const move = nextPatch.lastMove;
    state.presentedMoveSeq = move.seq;
    const path = move.path || [];
    landedNodeId = path[path.length - 1] || null;

    if (move.mode === 'fly') {
      const flyEv = newEvents.find((e) => e.type === 'airport_fly');
      const ticketFee = Math.abs(flyEv?.data?.ticketFee || 0);
      const destName = state.nodeById.get(landedNodeId)?.name || landedNodeId;
      setAnimStatus(`✈️ ${actorName} đang bay tới ${destName}...`);
      const fromId = move.fromNodeId || prevActorNodeId || actor?.nodeId;
      await scene3d.panCameraBeforeAction(scene3d.getTileWorldPos(fromId), {
        playerId: move.playerId,
        mode: 'tile',
        speedMult: getSpeed()
      });
      await scene3d.playAirportFlight(move.playerId, fromId, landedNodeId, getSpeed());

      if (ticketFee > 0) {
        stepCreditMoney(move.playerId, -ticketFee);
      }
      if (flyEv) {
        handledIds.add(flyEv.id);
        appendLogEntry(flyEv);
        showTxBanner(`✈️ ${flyEv.text}`, 'is-fly');
      }
      const pg = newEvents.find((e) => e.type === 'pass_go' && !handledIds.has(e.id));
      if (pg) {
        handledIds.add(pg.id);
        const gain = pg.data?.totalGain || pg.data?.amount || 0;
        scene3d.playPassGoFx(move.playerId, gain);
        stepCreditMoney(move.playerId, gain);
        appendLogEntry(pg);
        showTxBanner(`🎉 ${pg.text}`, 'is-gain');
      }
    } else if (move.mode === 'jail') {
      // Để NHỊP 4 diễn hoạt ảnh bay vòng cung tới Bến Phà Chờ Gió
    } else {
      // Thẻ Chọn Đích Đến có thể đưa đi gần hết vòng bàn: xa hơn một lượt quay thì bay
      const byCard = Boolean(nextPatch.lastDice?.byCard);
      await presentTrip(move.playerId, scene3d.getTokenNodeId(move.playerId) || prevActorNodeId, path, {
        fly: byCard && isFarWalk(path)
      });
    }

    // NHỊP 3: Vừa đặt chân xuống ô mới highlight ô đích & nghỉ nhẹ trước sự kiện
    if (landedNodeId && nextPatch.lastMove?.mode !== 'jail') {
      state.inspectedNodeId = landedNodeId;
      scene3d?.setInspectedNode(landedNodeId);
      await waitPresentationMs(Math.round(240 / getSpeed()));
    }
  } else if (nextPatch.currentPlayerId !== prevPatch?.currentPlayerId) {
    const curPl = nextPatch.players?.find((p) => p.id === nextPatch.currentPlayerId);
    if (curPl) {
      state.inspectedNodeId = curPl.nodeId;
      scene3d?.setInspectedNode(curPl.nodeId);
      scene3d?.focusPlayerSmooth(curPl.id, { follow: true });
    }
  }

  // NHỊP 4: Diễn tuần tự các sự kiện -> CHỈ ghi log & đổi tiền SAU KHI chạy hoạt ảnh xong
  for (const ev of newEvents) {
    if (handledIds.has(ev.id)) continue;
    handledIds.add(ev.id);

    if (ev.type === 'draw_card') {
      const deck = ev.data?.deck || 'chance';
      const cardDef = findCardDef(ev.data?.cardId, deck);
      setAnimStatus(`🃏 ${actorName} rút ${deck === 'chest' ? 'Thẻ Lễ Hội' : 'Thẻ Hành Trình'}...`);
      await scene3d.panCameraBeforeAction(scene3d.getDeckWorldPos(deck), {
        playerId: ev.data?.playerId,
        mode: 'deck',
        speedMult: getSpeed()
      });
      await scene3d.playCardDraw(deck, getSpeed());
      await showEventCardModal(ev.data?.cardId, deck, getSpeed, actorName, isHumanActor, ev.data?.handFull);

      // Ô đang đứng lấy theo quân cờ trên bàn: gói tin có thể gộp nhiều việc, ô cuối trong gói không chắc là ô rút thẻ
      const cardFromId = scene3d.getTokenNodeId(ev.data?.playerId) || landedNodeId || prevActorNodeId;
      const cardTrip = planCardTrip(cardDef, cardFromId, state.boardGraph?.nodes, getJailNodeIdFromBoard());
      const cardPassGo = cardTrip
        ? newEvents.find((e) => e.type === 'pass_go' && e.id > ev.id && e.data?.playerId === ev.data?.playerId && !handledIds.has(e.id))
        : null;

      let cardHadMoneyTx = false;
      if (cardPassGo) {
        // delta của thẻ chính là lương qua Khởi Hành; cộng lúc đi ngang ô đó để khỏi hiện hai lần
        cardHadMoneyTx = true;
      } else if (cardDef?.action === 'collect_from_each' && cardDef.amount) {
        let totalCollected = 0;
        for (const op of workingPatch.players || []) {
          if (op.id !== ev.data.playerId && !op.bankrupt) {
            scene3d.playMoneyTransfer({
              fromPlayerId: op.id,
              toPlayerId: ev.data.playerId,
              amount: cardDef.amount,
              colorHex: 0x22c55e
            });
            stepCreditMoney(op.id, -cardDef.amount);
            totalCollected += cardDef.amount;
            cardHadMoneyTx = true;
          }
        }
        // Chế độ học có thể chỉ cho nhận một nửa nên theo số thực nhận trong sự kiện.
        if (totalCollected > 0) stepCreditMoney(ev.data.playerId, ev.data?.delta ?? totalCollected);
      } else if (typeof ev.data?.delta === 'number' && ev.data.delta !== 0) {
        cardHadMoneyTx = true;
        const isPotAction =
          cardDef?.action === 'pay_to_pot' ||
          cardDef?.action === 'pay_per_province_to_pot' ||
          cardDef?.action === 'claim_festival_pot_share';
        if (isPotAction) {
          scene3d.playFestivalPotFx(ev.data.playerId, Math.abs(ev.data.delta), ev.data.delta > 0);
          workingPatch.festivalPot = nextPatch.festivalPot;
          updateHudPotOnly(workingPatch);
        } else {
          scene3d.playMoneyTransfer({
            fromPlayerId: ev.data.delta < 0 ? ev.data.playerId : null,
            toPlayerId: ev.data.delta > 0 ? ev.data.playerId : null,
            amount: ev.data.delta,
            anchorNodeId: landedNodeId
          });
        }
        stepCreditMoney(ev.data.playerId, ev.data.delta);
      }

      if (cardTrip) {
        const isJailCard = cardDef.action === 'go_to_jail';
        if (isJailCard) scene3d.playJailAlarm(cardFromId);
        await presentTrip(ev.data.playerId, cardFromId, cardTrip.path, {
          fly: cardTrip.fly,
          toJail: isJailCard,
          lead: 'Thẻ đưa '
        });
        state.inspectedNodeId = cardTrip.toId;
        scene3d?.setInspectedNode(cardTrip.toId);
        const jailEv = isJailCard && newEvents.find((e) => e.type === 'go_to_jail' && !handledIds.has(e.id));
        if (jailEv) {
          handledIds.add(jailEv.id);
          showTxBanner(`⛵ ${jailEv.text}`, 'is-loss');
          appendLogEntry(jailEv);
        }
        // Đi vòng không ngang ô Khởi Hành trên hình (bay) thì tiền lương vẫn phải hiện
        if (cardPassGo && !handledIds.has(cardPassGo.id)) settlePassedNode(ev.data.playerId, 'go_khoi_hanh');
      }
      appendLogEntry(ev);
      await waitPresentationMs(Math.round((cardHadMoneyTx ? 960 : 320) / getSpeed()));
    } else if (ev.type === 'go_to_jail') {
      const jailNodeId = getJailNodeIdFromBoard();
      setAnimStatus(`⛵ ${actorName} ghé Bến Phà Chờ Gió...`);
      await scene3d.playGoToJail(ev.data?.playerId, prevActorNodeId || landedNodeId, jailNodeId, getSpeed());
      state.inspectedNodeId = jailNodeId;
      scene3d?.setInspectedNode(jailNodeId);
      showTxBanner(`⛵ ${ev.text}`, 'is-loss');
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(520 / getSpeed()));
    } else if (ev.type === 'pay_toll') {
      const toll = Math.abs(ev.data?.toll || ev.data?.amount || 0);
      setAnimStatus(`💸 ${actorName} thanh toán phí ${fmtMoney(toll)}...`);
      const tollLanded = scene3d.playMoneyTransfer({
        fromPlayerId: ev.data?.playerId,
        toPlayerId: ev.data?.ownerId,
        amount: toll,
        anchorNodeId: ev.data?.nodeId,
        colorHex: 0xef4444
      });
      stepCreditMoney(ev.data?.playerId, -toll);
      showTxBanner(`💸 ${ev.text}`, 'is-loss');
      appendLogEntry(ev);
      await waitCoinsLanded(tollLanded, getSpeed());
      // Phần được giảm nhờ trả lời đúng do ngân hàng trả thay, chủ đất vẫn nhận đủ.
      if (ev.data?.ownerId) stepCreditMoney(ev.data.ownerId, toll + (ev.data.quizDiscount || 0));
      await waitPresentationMs(Math.round(380 / getSpeed()));
    } else if (ev.type === 'parking') {
      const gain = Math.abs(ev.data?.gain || ev.data?.amount || 0);
      scene3d.playFestivalPotFx(ev.data?.playerId, gain, true);
      stepCreditMoney(ev.data?.playerId, gain);
      workingPatch.festivalPot = nextPatch.festivalPot;
      updateHudPotOnly(workingPatch);
      showTxBanner(`🎁 ${ev.text}`, 'is-gain');
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(960 / getSpeed()));
    } else if (ev.type === 'tax') {
      const taxAmt = Math.abs(ev.data?.taxAmt || ev.data?.amount || 0);
      scene3d.playFestivalPotFx(ev.data?.playerId, taxAmt, false);
      stepCreditMoney(ev.data?.playerId, -taxAmt);
      workingPatch.festivalPot = nextPatch.festivalPot;
      updateHudPotOnly(workingPatch);
      showTxBanner(`🏛️ ${ev.text}`, 'is-loss');
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(960 / getSpeed()));
    } else if (ev.type === 'quiz_result') {
      appendLogEntry(ev);
      if (quizUi.shouldShowResult(ev)) {
        setAnimStatus('📣 Xem đáp án...');
        await quizUi.showResult(ev, nextPatch, { autoCloseMs: isLocalMode ? 0 : 30000 });
      } else {
        showTxBanner(`🧠 ${ev.text}`, 'is-special', 2200);
        await waitPresentationMs(Math.round(1100 / getSpeed()));
      }
      for (const bonus of ev.data.bonuses || []) stepCreditMoney(bonus.playerId, bonus.amount);
    } else if (['buy', 'upgrade', 'remote_upgrade', 'free_upgrade', 'quiz_won'].includes(ev.type)) {
      const cost = Math.abs(ev.data?.cost || ev.data?.amount || 0);
      const targetNode = ev.data?.nodeId ? state.nodeById.get(ev.data.nodeId) : null;
      if (ev.data?.nodeId) {
        await scene3d.panCameraBeforeAction(scene3d.getTileWorldPos(ev.data.nodeId), {
          playerId: ev.data?.playerId,
          mode: 'tile',
          speedMult: getSpeed()
        });
      }
      if (cost > 0) {
        stepCreditMoney(ev.data?.playerId, -cost);
        await waitCoinsLanded(scene3d.playPurchasePaymentFx(ev.data?.playerId, ev.data?.nodeId, cost, getSpeed()), getSpeed());
        await waitPresentationMs(Math.round(200 / getSpeed()));
      }
      workingPatch.ownership = nextPatch.ownership;
      scene3d.syncOwnership(nextPatch.ownership, nextPatch.players, {
        animateNew: true,
        focusPlayerId: ev.data?.playerId,
        skipCoinArc: true
      });
      if (ev.data?.nodeId) {
        state.inspectedNodeId = ev.data.nodeId;
        scene3d?.setInspectedNode(ev.data.nodeId);
      }
      showTxBanner(`🏛️ ${ev.text}`, 'is-gain');
      appendLogEntry(ev);
      const builtLevel = nextPatch.ownership?.[ev.data?.nodeId]?.s || 0;
      const holdMs = targetNode?.type === 'province' ? (builtLevel >= 1 ? 1650 : 820) : 640;
      if (!(await returnToHomeTile(getSpeed))) await waitPresentationMs(Math.round(holdMs / getSpeed()));
    } else if (ev.type === 'takeover') {
      const tk = Math.abs(ev.data?.takeoverPrice || ev.data?.amount || 0);
      if (ev.data?.nodeId) {
        await scene3d.panCameraBeforeAction(scene3d.getTileWorldPos(ev.data.nodeId), {
          playerId: ev.data?.playerId,
          mode: 'tile',
          speedMult: getSpeed()
        });
      }
      const tkLanded = scene3d.playTakeoverFx(ev.data?.nodeId, ev.data?.playerId, ev.data?.ownerId, tk);
      stepCreditMoney(ev.data?.playerId, -tk);
      await waitCoinsLanded(tkLanded, getSpeed());
      if (ev.data?.ownerId) stepCreditMoney(ev.data.ownerId, tk);
      await waitPresentationMs(Math.round(240 / getSpeed()));
      workingPatch.ownership = nextPatch.ownership;
      scene3d.syncOwnership(nextPatch.ownership, nextPatch.players, {
        animateNew: true,
        focusPlayerId: ev.data?.playerId,
        skipCoinArc: true
      });
      showTxBanner(`⚡ ${ev.text}`, 'is-special');
      appendLogEntry(ev);
      if (!(await returnToHomeTile(getSpeed))) await waitPresentationMs(Math.round(720 / getSpeed()));
    } else if (['liquidate', 'mortgage', 'unmortgage', 'sell_landmark', 'bankrupt'].includes(ev.type)) {
      if (ev.type === 'unmortgage') {
        const cost = Math.abs(ev.data?.cost || ev.data?.amount || 0);
        const landed = scene3d.playUnmortgageFx?.(ev.data?.nodeId, ev.data?.playerId, cost);
        if (cost > 0) stepCreditMoney(ev.data?.playerId, -cost);
        await waitCoinsLanded(landed, getSpeed());
      }
      workingPatch.ownership = nextPatch.ownership;
      scene3d.syncOwnership(nextPatch.ownership, nextPatch.players, { animateNew: false });
      if (ev.type === 'bankrupt') {
        scene3d.playBankruptFx(ev.data?.playerId);
        showTxBanner(`⚠️ ${ev.text}`, 'is-loss');
      } else if (ev.type === 'unmortgage') {
        showTxBanner(`🔓 ${ev.text}`, 'is-gain');
      } else {
        const rec = Math.abs(ev.data?.recovered || ev.data?.loan || ev.data?.refund || ev.data?.amount || 0);
        scene3d.playLiquidateFx(ev.data?.nodeId, ev.data?.playerId, rec);
        if (rec > 0) stepCreditMoney(ev.data?.playerId, rec);
        showTxBanner(`🏦 ${ev.text}`, 'is-special');
      }
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(780 / getSpeed()));
    } else if (ev.type === 'pass_go') {
      const gain = ev.data?.totalGain || ev.data?.amount || 0;
      scene3d.playPassGoFx(ev.data?.playerId, gain);
      stepCreditMoney(ev.data?.playerId, gain);
      showTxBanner(`🎉 ${ev.text}`, 'is-gain');
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(820 / getSpeed()));
    } else if (ev.type === 'festival_gift') {
      scene3d.playPassGoFx(ev.data?.playerId, ev.data?.amount || 0);
      stepCreditMoney(ev.data?.playerId, ev.data?.amount || 0);
      showTxBanner(`🏮 ${ev.text}`, 'is-gain');
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(780 / getSpeed()));
    } else if (ev.type === 'weather') {
      showTxBanner(`${nextPatch.weather === 'storm' ? '🌀' : '🗓️'} ${ev.text}`, 'is-special', 4200);
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(1100 / getSpeed()));
    } else if (ev.type === 'auction_bid' || ev.type === 'auction_pass') {
      if (ev.type === 'auction_bid') scene3d?.soundFx?.playGavel?.();
      else scene3d?.soundFx?.playWoodTap?.();
      if (nextPatch.phase === 'AUCTION') {
        renderAuctionModal(nextPatch, true);
      }
      showTxBanner(`🔨 ${ev.text}`, ev.type === 'auction_bid' ? 'is-special' : 'is-fly', 1800);
      appendLogEntry(ev);
      await waitPresentationMs(Math.round(850 / getSpeed()));
    } else if (ev.type === 'auction_start' || ev.type === 'auction_won') {
      const isWon = ev.type === 'auction_won';
      if (isWon && ev.data?.nodeId) {
        await scene3d.panCameraBeforeAction(scene3d.getTileWorldPos(ev.data.nodeId), {
          playerId: ev.data?.playerId,
          mode: 'tile',
          speedMult: getSpeed()
        });
      }
      scene3d?.soundFx?.playGavel?.();
      if (isWon && ev.data?.price > 0) {
        const winPrice = Math.abs(ev.data.price);
        stepCreditMoney(ev.data?.playerId, -winPrice);
        await waitCoinsLanded(scene3d.playPurchasePaymentFx(ev.data?.playerId, ev.data?.nodeId, winPrice, getSpeed()), getSpeed());
        await waitPresentationMs(Math.round(200 / getSpeed()));
      }
      workingPatch.ownership = nextPatch.ownership;
      scene3d.syncOwnership(nextPatch.ownership, nextPatch.players, {
        animateNew: isWon,
        focusPlayerId: isWon ? ev.data?.playerId : null,
        skipCoinArc: isWon
      });
      showTxBanner(`🔨 ${ev.text}`, isWon ? 'is-gain' : 'is-special', 2000);
      appendLogEntry(ev);
      if (!isWon || !(await returnToHomeTile(getSpeed))) await waitPresentationMs(Math.round((isWon ? 760 : 420) / getSpeed()));
    } else {
      if (ev.type === 'journey_card') scene3d.soundFx?.playCardFlip();
      if (ev.data?.overflowBonus) stepCreditMoney(ev.data?.playerId, ev.data.overflowBonus);
      if (ev.type !== 'join' && ev.type !== 'game_start') {
        showTxBanner(ev.text, ev.type === 'bonus_turn' ? 'is-special' : 'is-fly', 1900);
      }
      appendLogEntry(ev);
      if (ev.type !== 'join' && ev.type !== 'game_start') {
        await waitPresentationMs(Math.round(280 / getSpeed()));
      }
    }
  }

  // NHỊP 5: Chốt trạng thái hoàn chỉnh -> Nghỉ thở nhẹ rồi đồng bộ tiền, 4 Playmat 3D và Render HUD
  if (newEvents.some((e) => !['join', 'game_start'].includes(e.type))) {
    await waitPresentationMs(Math.round(220 / getSpeed()));
  }
  state.patch = nextPatch;
  passDevice(nextPatch);
  if (state.patchQueue.length === 0) {
    state.animStage = 'idle';
    state.animStatusText = '';
  }
  for (const pl of nextPatch.players || []) {
    if (Math.round(getDisplayedMoney(pl)) !== Math.round(pl.money)) {
      animateDisplayMoney(pl.id, pl.money, null);
    } else {
      state.displayMoney.set(pl.id, pl.money);
    }
  }
  scene3d?.syncFinalState(nextPatch);

  if (nextPatch.phase === 'PRE_ROLL') {
    const active = nextPatch.players?.find((p) => p.id === nextPatch.currentPlayerId);
    if (active) {
      state.inspectedNodeId = active.nodeId;
      scene3d?.setInspectedNode(active.nodeId);
      if (prevPatch?.currentPlayerId !== active.id) {
        scene3d?.focusPlayerSmooth(active.id, { follow: true });
        if (active.id === state.playerId) scene3d?.soundFx.playYourTurn();
      }
    }
  }
  renderAll();

  if (nextPatch.phase === 'GAME_OVER' && nextPatch.winner) {
    scene3d?.playVictoryFx(nextPatch.winner.winnerId);
  }
}

function renderTurnOrderModal(p) {
  if (!els.turnOrderModal || !els.turnOrderList) return;
  if (
    !p ||
    p.phase === 'WAITING' ||
    p.round !== 1 ||
    !Array.isArray(p.openingRolls) ||
    p.openingRolls.length === 0 ||
    state.turnOrderShownForGame
  ) {
    return;
  }
  state.turnOrderShownForGame = true;
  // Ván vừa bắt đầu thì chạy cảnh mở màn trước, vào lại ván đang dở thì thôi
  if (!scene3d?.ar && scene3d?.opening.canPlay() && !state.qaPilotMode && !p.lastDice?.seq) {
    scene3d.opening.play().then(() => {
      if (state.patch?.phase !== 'WAITING') showTurnOrder(p);
      else maybeNotifyIdle();
    });
    return;
  }
  showTurnOrder(p);
}

function showTurnOrder(p) {
  els.turnOrderList.innerHTML = p.openingRolls
    .map(
      (r, idx) => `
    <div style="display:flex;justify-content:space-between;align-items:center;padding:8px 10px;border-radius:10px;background:var(--surface-soft);border-left:4px solid ${PLAYER_COLORS[idx % 4]}">
      <span><strong>#${idx + 1}</strong> · ${r.name}${isMe(r.playerId || r.id) ? ' (Bạn)' : ''}</span>
      <span class="badge-chip" style="border-color:var(--gold);color:var(--gold)">${r.roll != null ? `🎡 ${r.roll} điểm` : 'Theo thứ tự'}</span>
    </div>`
    )
    .join('');

  els.turnOrderModal.classList.remove('hidden');
  const closeModal = () => {
    clearTimeout(state.turnOrderAutoTimer);
    els.turnOrderModal.classList.add('hidden');
    maybeNotifyIdle();
  };
  els.btnTurnOrderOk.onclick = closeModal;
  clearTimeout(state.turnOrderAutoTimer);
  state.turnOrderAutoTimer = setTimeout(closeModal, 3600);
}

function renderPlayersDock(p) {
  const clusters = state.boardGraph?.meta?.clusters || {};
  els.playersDock.innerHTML = p.players
    .map((pl, i) => {
      const isActive = pl.id === p.currentPlayerId;
      let owned = 0;
      const ownedClusters = new Set();
      for (const [nid, st] of Object.entries(p.ownership || {})) {
        if (st?.o === pl.id) {
          owned++;
          const nd = state.nodeById.get(nid);
          if (nd?.cluster) ownedClusters.add(nd.cluster);
        }
      }
      const dotHtml = Array.from(ownedClusters)
        .slice(0, 6)
        .map((cid) => `<span class="cluster-dot" style="background:${clusters[cid]?.color || '#f5b82e'}"></span>`)
        .join('');
      const heldCount = (pl.cards || []).length;
      const shownMoney = getDisplayedMoney(pl);
      const badge = state.moneyDeltaBadges.get(pl.id);
      const isDrawerOpen = state.drawerPlayerId === pl.id;

      const fullMoneyText = fmtMoney(shownMoney);
      const shortMoneyText = fmtMoneyShort(shownMoney);
      return `
      <div class="player-card ${isActive ? 'active' : ''} ${isDrawerOpen ? 'pinned' : ''} ${pl.bankrupt ? 'bankrupt' : ''}" data-open-drawer="${pl.id}" title="Bấm để mở ngăn kéo tài sản & ghim camera">
        <div style="display:flex;align-items:center;gap:7px;min-width:0;flex:1">
          ${playerFaceHtml(pl, PLAYER_COLORS[i % 4])}
          <div class="player-meta">
            <span class="player-name">${isMe(pl.id) ? `<span class="ten-day-du">${escapeHtml(pl.name)} (Bạn)</span><span class="ten-gon">Bạn</span>` : escapeHtml(pl.name)}</span>
            <span class="player-sub" style="display:flex;align-items:center;gap:4px;flex-wrap:wrap">
              <span>${owned} ô${heldCount > 0 ? ` · 🎴${heldCount}` : ''}${pl.quiz ? ` · 🧠${pl.quiz.correct}/${pl.quiz.answered}` : ''}</span>
              ${dotHtml ? `<span class="cluster-dots">${dotHtml}</span>` : ''}
            </span>
          </div>
        </div>
        <div style="text-align:right;flex-shrink:0">
          <div class="player-money"><span data-money-player="${pl.id}">${fullMoneyText}</span><span data-money-badge="${pl.id}" class="money-delta-flash ${badge ? badge.kind : 'hidden'}">${badge ? badge.text : ''}</span></div>
          <div style="font-size:10px;color:var(--muted)" data-money-short="${pl.id}">${shortMoneyText !== fullMoneyText ? shortMoneyText : ''}</div>
        </div>
      </div>`;
    })
    .join('');

  els.playersDock.querySelectorAll('[data-open-drawer]').forEach((card) => {
    card.onclick = () => {
      const pid = card.dataset.openDrawer;
      state.drawerPlayerId = state.drawerPlayerId === pid ? null : pid;
      if (state.drawerPlayerId && state.cameraMode === 'cinematic') {
        scene3d?.focusPlayerSmooth(state.drawerPlayerId);
      }
      renderPlayersDock(state.patch);
      renderLeftAssetDrawer(state.patch);
    };
  });
}

function renderLeftAssetDrawer(p) {
  if (!els.leftAssetDrawer) return;
  if (!p || !state.drawerPlayerId || p.phase === 'WAITING' || !state.boardGraph) {
    els.leftAssetDrawer.classList.add('hidden');
    return;
  }
  const target = p.players.find((pl) => pl.id === state.drawerPlayerId);
  if (!target) {
    els.leftAssetDrawer.classList.add('hidden');
    return;
  }
  els.leftAssetDrawer.classList.remove('hidden');
  els.drawerPlayerTitle.textContent = `🗂️ ${target.name} (${fmtMoney(getDisplayedMoney(target))})`;

  let wonders = 0;
  let extremes = 0;
  const clusterOwned = {};
  const ownedNodes = [];
  for (const node of state.boardGraph.nodes) {
    const own = p.ownership?.[node.id];
    if (!own || own.o !== target.id) continue;
    ownedNodes.push({ node, own });
    if (node.type === 'province' && own.s >= 3) wonders++;
    if (node.type === 'extreme_point') extremes++;
    if (node.cluster) clusterOwned[node.cluster] = (clusterOwned[node.cluster] || 0) + 1;
  }
  let fullClusters = 0;
  for (const [cid, cMeta] of Object.entries(state.boardGraph.meta?.clusters || {})) {
    if ((clusterOwned[cid] || 0) >= cMeta.size) fullClusters++;
  }

  els.drawerVictoryBars.innerHTML = `
    <div style="display:flex;gap:6px;flex-wrap:wrap;font-size:11px">
      <span class="badge-chip">🏛️ ${wonders}/5 S3</span>
      <span class="badge-chip">🚩 ${extremes}/4 Cực</span>
      <span class="badge-chip">🎨 ${fullClusters}/2 Cụm</span>
    </div>`;

  const cards = target.cards || [];
  els.drawerHeldCards.innerHTML = cards.length
    ? `<div style="display:flex;gap:5px;flex-wrap:wrap;font-size:11px">${cards
        .map((cid) => {
          const def = (state.cardsCatalog.journeyItems || []).find((c) => c.id === cid);
          return `<button type="button" class="mini-btn hand-chip" data-hand-owner="${target.id}" title="Xem chức năng thẻ">${handBag.iconOf(cid)} ${def?.name || cid}</button>`;
        })
        .join('')}</div>`
    : `<div style="font-size:11px;color:var(--muted)">Chưa có thẻ giữ tay nào.</div>`;

  els.drawerHeldCards.querySelectorAll('[data-hand-owner]').forEach((b) => {
    b.onclick = () => handBag.open(b.dataset.handOwner);
  });

  const canManage = Boolean(target.id === state.playerId && target.id === p.currentPlayerId && state.animStage === 'idle');
  const clusters = state.boardGraph.meta?.clusters || {};

  if (ownedNodes.length === 0) {
    els.drawerAssetsList.innerHTML = `<div style="font-size:12px;color:var(--muted);padding:6px">Chưa sở hữu tỉnh hay công trình nào.</div>`;
    return;
  }

  els.drawerAssetsList.innerHTML = ownedNodes
    .map(({ node, own }) => {
      const col = node.cluster && clusters[node.cluster] ? clusters[node.cluster].color : '#f5b82e';
      const lvLabel = own.m
        ? 'Cầm cố'
        : node.type === 'province'
          ? `S${own.s}`
          : node.type === 'extreme_point'
            ? 'Cực'
            : 'Sân bay';
      let actionsHtml = `<button class="mini-btn" data-drawer-inspect="${node.id}">Xem</button>`;
      if (canManage) {
        if (node.type === 'province' && own.s > 0 && !own.m) {
          actionsHtml += `<button class="mini-btn" data-drawer-sell="${node.id}">Bán S${own.s}</button>`;
        } else if (!own.m && (node.type !== 'province' || own.s === 0)) {
          actionsHtml += `<button class="mini-btn" data-drawer-mortgage="${node.id}">Thế chấp</button>`;
        } else if (own.m) {
          actionsHtml += `<button class="mini-btn" data-drawer-unmortgage="${node.id}">Chuộc</button>`;
        }
      }
      return `
      <div class="drawer-asset-row" style="border-left-color:${col}">
        <div style="min-width:0">
          <div style="font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${node.name}</div>
          <div style="font-size:10.5px;color:var(--muted)">${lvLabel} · ${fmtMoney(node.price || 0)}</div>
        </div>
        <div class="drawer-asset-actions">${actionsHtml}</div>
      </div>`;
    })
    .join('');

  els.drawerAssetsList.querySelectorAll('[data-drawer-inspect]').forEach((b) => {
    b.onclick = () => openDeedModalForNode(b.dataset.drawerInspect);
  });
  els.drawerAssetsList.querySelectorAll('[data-drawer-sell]').forEach((b) => {
    b.onclick = () => sendAction('property:sell_landmark', { nodeId: b.dataset.drawerSell });
  });
  els.drawerAssetsList.querySelectorAll('[data-drawer-mortgage]').forEach((b) => {
    b.onclick = () => sendAction('property:mortgage', { nodeId: b.dataset.drawerMortgage });
  });
  els.drawerAssetsList.querySelectorAll('[data-drawer-unmortgage]').forEach((b) => {
    b.onclick = () => sendAction('property:unmortgage', { nodeId: b.dataset.drawerUnmortgage });
  });
}

function renderAll() {
  const p = state.patch;
  if (!p) return;
  syncCharacters(p);

  els.hudRoomCode.textContent = state.roomCode || '----';
  const maxR = state.boardGraph?.meta?.economy?.maxRounds ?? 24; // 0 là ván không giới hạn vòng
  els.hudRound.innerHTML = `<span class="lbl">Vòng</span> ${p.round}${maxR ? `/${maxR}` : ''}`;
  els.hudRound.title = maxR ? '' : 'Ván không giới hạn vòng';
  if (state.almanac && !state.almanacNamed && state.nodeById?.size) {
    state.almanacNamed = true;
    renderAlmanac(state.almanac);
  }
  updateHudPotOnly(p);

  if (p.phase === 'WAITING' && !state.qaPilotMode) {
    els.lobbyModal.classList.remove('hidden');
    els.sovereigntyInset?.classList.add('hidden');
    els.lobbySetupBox.classList.add('hidden');
    els.lobbyWaitingBox.classList.remove('hidden');
    els.displayRoomCode.textContent = state.roomCode;
    const quizNote = document.getElementById('quiz-room-note');
    const roomNote = describeRoom(state.boardGraph?.meta);
    quizNote?.classList.toggle('hidden', !roomNote);
    if (quizNote) quizNote.textContent = roomNote;

    els.waitingPlayersList.innerHTML = p.players
      .map(
        (pl, i) => `
      <div style="display:flex;justify-content:space-between;align-items:center;padding:6px 8px;border-radius:8px;background:var(--surface-soft)">
        <span style="display:flex;align-items:center;gap:8px;min-width:0">${playerFaceHtml(pl, PLAYER_COLORS[i % 4])} <span class="waiting-name">${escapeHtml(pl.name)}${isMe(pl.id) ? ' (Bạn)' : ''}</span></span>
        ${state.sharedSeats?.includes(pl.id)
          ? `<span class="seat-tools"><button type="button" class="mini-btn btn-rename" data-rename="${pl.id}" aria-label="Đổi tên ${escapeHtml(pl.name)}">✏️ Tên</button><button type="button" class="mini-btn btn-rename ${pl.id === state.playerId ? 'is-on' : ''}" data-seat-pick="${pl.id}" aria-pressed="${pl.id === state.playerId}" aria-label="Chọn nhân vật cho ${escapeHtml(pl.name)}">🎭 Nhân vật</button></span>`
          : pl.id === state.playerId
          ? `<button type="button" class="mini-btn btn-rename" data-rename="${pl.id}">✏️ Đổi tên</button>`
          : `<span style="font-size:12px;color:var(--muted);flex-shrink:0">${pl.isBot ? '🤖 Bot AI' : '👤 Người chơi'}</span>`}
      </div>`
      )
      .join('');

    els.waitingPlayersList.querySelectorAll('[data-rename]').forEach((btn) => {
      btn.onclick = () => {
        selectWaitingSeat(btn.dataset.rename);
        openRenameForm();
      };
    });
    els.waitingPlayersList.querySelectorAll('[data-seat-pick]').forEach((btn) => {
      btn.onclick = () => {
        closeRenameForm();
        characterPicker.open = true;
        selectWaitingSeat(btn.dataset.seatPick);
        document.getElementById('character-slot-waiting').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      };
    });
    document.getElementById('room-code-card').classList.toggle('hidden', isShared());
    document.getElementById('shared-room-card').classList.toggle('hidden', !isShared());
    document.getElementById('shared-pick-note').textContent = isShared() ? `🎭 Đang chọn nhân vật cho ${seatName()}` : '';

    const isHost = isShared() || state.playerId === 'p1';
    els.btnAddBot.disabled = !isHost || p.players.length >= 4;
    els.btnStartGame.disabled = !isHost || p.players.length < 2;
  } else {
    const wasLobbyOpen = els.lobbyModal && !els.lobbyModal.classList.contains('hidden');
    els.lobbyModal.classList.add('hidden');
    if (wasLobbyOpen && scene3d) {
      scene3d._lastInsetShown = null;
    }
  }

  const me = p.players.find((pl) => pl.id === state.playerId);
  if (els.btnDeclareBankrupt) {
    els.btnDeclareBankrupt.disabled = Boolean(
      !me || me.bankrupt || p.phase === 'WAITING' || p.phase === 'GAME_OVER' || state.animStage === 'busy'
    );
  }

  renderPlayersDock(p);
  renderLeftAssetDrawer(p);
  renderEventLogOnly();
  renderTurnOrderModal(p);
  renderLandingDeedModal(p);
  renderAuctionModal(p);
  renderActionBar();
  quizUi.render(p);

  if (p.phase === 'GAME_OVER' && p.winner) {
    const reasons = {
      wonder_ambassador: 'Đạt danh hiệu Đại Sứ Kỳ Quan (5 Kỳ Quan Stage 3 đủ 3 miền)!',
      '4_extreme_points': 'Cắm cờ chinh phục trọn vẹn 4 Điểm Cực Tổ Quốc!',
      '2_full_clusters': 'Độc quyền hoàn toàn 2 Cụm Vùng Miền!',
      bankruptcy: 'Đối thủ phá sản — Trụ vững cuối cùng trên sa bàn!',
      max_rounds_score: `Tổng kết Điểm Chung Cuộc cao nhất sau ${maxR} vòng!`
    };
    els.winnerTitle.textContent = `🏆 Vinh Danh: ${p.winner.name}`;
    els.winnerDesc.textContent = reasons[p.winner.reason] || 'Chiến thắng ván cờ!';
    quizUi.renderReview(p);
    els.winnerModal.classList.remove('hidden');
  } else {
    els.winnerModal.classList.add('hidden');
  }
}

/** Mat lung la bai trong hop rut the: ve cung mau voi xap bai 3D tren ban. */
function paintDeckBack(btn, isChest) {
  if (!btn) return;
  let cv = btn.querySelector('canvas');
  if (!cv) {
    cv = document.createElement('canvas');
    cv.className = 'deck-top-art';
    cv.width = 560;
    cv.height = 776;
    btn.prepend(cv);
  }
  const kind = isChest ? 'chest' : 'chance';
  if (cv.dataset.kind === kind) return;
  cv.dataset.kind = kind;
  paintDeckCard(cv.getContext('2d'), isChest ? 'LỄ HỘI' : 'HÀNH TRÌNH', isChest ? 'lantern' : 'backpack', isChest ? '#2D6C8F' : '#C8102E');
}

const NODE_TYPE_LABEL = {
  airport: 'Sân bay',
  extreme_point: 'Điểm cực',
  chance: 'Thẻ Hành Trình',
  chest: 'Thẻ Lễ Hội',
  tax: 'Ô thuế',
  go: 'Ô xuất phát',
  jail: 'Ô góc',
  go_to_jail: 'Ô góc',
  parking: 'Ô góc'
};

/** Nút Mua Đứt: giá do luật tính sẵn (own.t, gồm cả tiền xây nhà); không đủ tiền thì khoá nút và ghi còn thiếu bao nhiêu. */
function takeoverButtonHtml(id, me, own) {
  if (!own?.t) return '';
  const lack = own.t - me.money;
  return `<button id="${id}" class="btn btn-danger" ${lack > 0 ? 'disabled' : ''}>⚡ Mua Đứt (${fmtMoney(own.t)}${lack > 0 ? `, còn thiếu ${fmtMoney(lack)}` : ''})</button>`;
}

function openDeedModalForNode(nodeId, defaultTab = 'postcard', archId = null) {
  if (!nodeId) return;
  state.inspectedNodeId = nodeId;
  state.deedModalNodeId = nodeId;
  state.deedModalManual = true;
  state.deedActiveTab = defaultTab === 'learn' ? 'learn' : 'postcard';
  state.selectedLearnArchipelago = archId || null;
  state.deedModelNodeId = null;
  scene3d?.setInspectedNode(nodeId);
  renderLandingDeedModal(state.patch);
}

function setDeedTabUi(tabName = 'postcard') {
  const isLearn = tabName === 'learn';
  state.deedActiveTab = isLearn ? 'learn' : 'postcard';
  document.getElementById('landing-deed-shell')?.classList.toggle('is-learn', isLearn);
  els.deedTabPostcard?.classList.toggle('is-on', !isLearn);
  els.deedTabLearn?.classList.toggle('is-on', isLearn);
  els.deedPostcardPanel?.classList.toggle('hidden', isLearn);
  els.deedLearnPanel?.classList.toggle('hidden', !isLearn);
}

/** Ba dia danh cua tinh: hinh khoi 3D, ten, gioi thieu va mot du kien (data/landmarks_lore.json). */
function learnLandmarksHtml(loreArr) {
  if (!loreArr.length) return '';
  return `<div class="learn-landmarks">${loreArr
    .slice(0, 3)
    .map(
      (l) => `
      <article class="learn-landmark">
        <img src="./assets/landmark_thumbs/${encodeURIComponent(l.id)}.webp" alt="" width="320" height="240" loading="lazy" decoding="async" />
        <div>
          <span class="learn-landmark-stage">Công trình cấp ${Number(l.level) || 1}</span>
          <strong>${escapeHtml(l.name)}</strong>
          <p>${escapeHtml(l.summary || '')}</p>
          ${l.fact ? `<p class="learn-landmark-fact">${escapeHtml(l.fact)}</p>` : ''}
        </div>
      </article>`
    )
    .join('')}</div>`;
}

function renderLearnTabPanel(node) {
  if (!els.deedLearnPanel) return;
  const loData = state.learningObjectives || {};
  const objMap = new Map((loData.objectives || []).map((o) => [o.ma, o]));
  const archList = loData.archipelagos || [];

  if (state.selectedLearnArchipelago) {
    const arch = archList.find((a) => a.id === state.selectedLearnArchipelago);
    if (arch) {
      const objChips = (arch.objectiveCodes || [])
        .map((ma) => {
          const obj = objMap.get(ma);
          return `<span class="badge-chip" title="${escapeHtml(obj?.noiDung || '')}">${escapeHtml(ma)}${obj ? ` (${escapeHtml(obj.lop)} · ${escapeHtml(obj.mon)})` : ''}</span>`;
        })
        .join('');
      els.deedLearnPanel.innerHTML = `
        <div class="learn-archipelago-pills">
          <button type="button" class="mini-btn" data-learn-arch-back="1">← Quay lại ${escapeHtml(node.name)}</button>
          ${archList.map((a) => `<button type="button" class="mini-btn ${a.id === arch.id ? 'is-on' : ''}" data-learn-arch="${escapeHtml(a.id)}">🏝️ ${escapeHtml(a.name)}</button>`).join('')}
        </div>
        <div class="learn-box">
          <strong>${escapeHtml(arch.title)}</strong><br/>
          <div>• <strong>Trực thuộc:</strong> ${escapeHtml(arch.adminUnit)}</div>
          <div>• <strong>Ý nghĩa lịch sử – địa lí:</strong> ${escapeHtml(arch.summary)}</div>
          <div>• <strong>Khẳng định chủ quyền:</strong> ${escapeHtml(arch.sovereigntyNote)}</div>
        </div>
        <div style="display:flex;gap:5px;flex-wrap:wrap">${objChips}</div>`;
      els.deedLearnPanel.querySelector('[data-learn-arch-back]')?.addEventListener('click', () => {
        state.selectedLearnArchipelago = null;
        renderLearnTabPanel(node);
      });
      els.deedLearnPanel.querySelectorAll('[data-learn-arch]').forEach((btn) => {
        btn.addEventListener('click', () => {
          state.selectedLearnArchipelago = btn.dataset.learnArch;
          renderLearnTabPanel(node);
        });
      });
      return;
    }
  }

  const pLearn = loData.provinces?.[node.id] || null;
  const loreArr = state.landmarksLore?.provinces?.[node.id] || [];
  const mergeFallback = node.noteChange || 'Đang cập nhật thông tin sắp xếp đơn vị hành chính.';
  const landmarksHtml = learnLandmarksHtml(loreArr);
  const archButtonsHtml = archList.length
    ? `<div class="learn-archipelago-pills">${archList
        .map((a) => `<button type="button" class="mini-btn" data-learn-arch="${escapeHtml(a.id)}">🏝️ ${escapeHtml(a.name)}</button>`)
        .join('')}</div>`
    : '';

  if (node.type === 'province' && !lessonsLoaded()) {
    loadProvinceLessons().then((d) => {
      if (d && state.deedModalNodeId === node.id && !state.selectedLearnArchipelago) renderLearnTabPanel(node);
    });
  }
  const lessonHtml = node.type === 'province' ? provinceLessonHtml(node.id, landmarksHtml) : null;

  if (lessonHtml) {
    els.deedLearnPanel.innerHTML = `${lessonHtml}${archButtonsHtml}`;
  } else if (pLearn) {
    const objChips = (pLearn.objectiveCodes || [])
      .map((ma) => {
        const obj = objMap.get(ma);
        return `<span class="badge-chip" title="${escapeHtml(obj?.noiDung || '')}">${escapeHtml(ma)}${obj ? ` (${escapeHtml(obj.lop)} · ${escapeHtml(obj.mon)})` : ''}</span>`;
      })
      .join('');
    const quiz = pLearn.cauHoiNhanh;
    els.deedLearnPanel.innerHTML = `
      ${archButtonsHtml}
      <div class="learn-meta-grid">
        <div class="learn-box"><strong>Sáp nhập (từ 01/7/2025)</strong><br/>${escapeHtml(pLearn.sapNhap)}</div>
        <div class="learn-box"><strong>Vùng mới (TT 17/2025)</strong><br/>${escapeHtml(pLearn.vung)}</div>
        <div class="learn-box"><strong>Vùng kinh tế</strong><br/>${escapeHtml(pLearn.vungKinhTe)}</div>
        <div class="learn-box"><strong>Trung tâm hành chính</strong><br/>${escapeHtml(pLearn.trungTamHanhChinh)}</div>
      </div>
      <div class="learn-box"><strong>Tiếp giáp:</strong> ${escapeHtml(pLearn.giapRanh)}</div>
      <div class="learn-box"><strong>🏛️ Di tích lịch sử:</strong> ${escapeHtml(pLearn.diTich)}</div>
      <div class="learn-box"><strong>⛰️ Đặc điểm địa lí:</strong> ${escapeHtml(pLearn.dacDiemDiaLi)}</div>
      ${landmarksHtml}
      <div style="display:flex;gap:5px;flex-wrap:wrap">${objChips}</div>
      ${
        quiz
          ? `<div class="learn-box" id="learn-quiz-box">
              <strong>📝 Câu hỏi nhanh (${escapeHtml(quiz.objectiveCode || '')}):</strong> ${escapeHtml(quiz.question)}
              <div id="learn-quiz-options">${(quiz.options || [])
                .map((opt, idx) => `<button type="button" class="learn-quiz-opt" data-quiz-idx="${idx}">${String.fromCharCode(65 + idx)}. ${escapeHtml(opt)}</button>`)
                .join('')}</div>
              <div id="learn-quiz-feedback" style="margin-top:6px;font-size:12px;color:var(--muted)"></div>
            </div>`
          : ''
      }`;
    if (quiz) {
      const opts = els.deedLearnPanel.querySelectorAll('[data-quiz-idx]');
      const fb = document.getElementById('learn-quiz-feedback');
      opts.forEach((btn) => {
        btn.addEventListener('click', () => {
          const picked = Number(btn.dataset.quizIdx);
          const ok = picked === Number(quiz.answerIndex);
          opts.forEach((b, idx) => {
            b.classList.remove('is-correct', 'is-wrong');
            if (idx === Number(quiz.answerIndex)) b.classList.add('is-correct');
            else if (idx === picked && !ok) b.classList.add('is-wrong');
          });
          if (fb) {
            fb.style.color = ok ? '#4ade80' : '#fca5a5';
            fb.textContent = `${ok ? '✔ Chính xác!' : '✖ Chưa đúng.'} ${quiz.explanation || ''}`;
          }
        });
      });
    }
  } else if (node.type === 'province') {
    els.deedLearnPanel.innerHTML = `
      ${archButtonsHtml}
      <div class="learn-box">
        <strong>${escapeHtml(node.name)}</strong><br/>
        <div>• <strong>Thông tin sáp nhập:</strong> ${escapeHtml(mergeFallback)}</div>
        <div>• <strong>Cụm trên sa bàn:</strong> ${escapeHtml(node.clusterName || '')}</div>
      </div>
      ${landmarksHtml || '<div class="learn-box">Đang cập nhật địa danh lịch sử – địa lí.</div>'}
      <div class="learn-box" style="color:var(--muted)">
        📚 Bộ dữ liệu chi tiết theo Chương trình GDPT 2018 (sửa đổi theo Thông tư 17/2025/TT-BGDĐT) cho tỉnh này đang chờ học sinh biên soạn và giáo viên Lịch sử – Địa lí kiểm duyệt.
      </div>`;
  } else {
    els.deedLearnPanel.innerHTML = `
      ${archButtonsHtml}
      <div class="learn-box">
        <strong>${escapeHtml(node.name)}</strong><br/>
        <div>${escapeHtml(node.desc || 'Ô chức năng trên sa bàn 56 ô.')}</div>
      </div>`;
  }

  els.deedLearnPanel.querySelectorAll('[data-learn-arch]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.selectedLearnArchipelago = btn.dataset.learnArch;
      renderLearnTabPanel(node);
    });
  });
}

function openCreditsModal() {
  if (!els.creditsModal || !els.creditsBody || !els.creditsSummary) return;
  const data = state.assetLicenses || {};
  const assets = Array.isArray(data.assets) ? data.assets : [];
  const okCount = assets.filter((a) => a.commercialOk === true).length;
  const pendingCount = assets.filter((a) => a.commercialOk === false).length;

  els.creditsSummary.textContent =
    assets.length > 0
      ? `Tổng ${assets.length} tài nguyên được lập hồ sơ: ${okCount} mục đã rõ giấy phép thương mại, ${pendingCount} mục đang chờ xác minh hoặc thay thế.`
      : 'Chưa nạp được tệp hồ sơ giấy phép tài nguyên (asset_licenses.json).';

  const groups = new Map();
  for (const item of assets) {
    const grpKey = `${item.type}|${item.license}|${item.author}|${item.commercialOk ? '1' : '0'}|${item.source}`;
    if (!groups.has(grpKey)) {
      groups.set(grpKey, { ...item, files: [item.file] });
    } else {
      groups.get(grpKey).files.push(item.file);
    }
  }

  els.creditsBody.innerHTML = Array.from(groups.values())
    .map((g) => {
      const sampleFiles = g.files.length <= 2 ? g.files.join(', ') : `${g.files[0]} … (${g.files.length} tệp)`;
      const badgeCls = g.commercialOk ? 'is-ok' : 'is-pending';
      const badgeTxt = g.commercialOk ? '✔ Đủ điều kiện' : '⚠ Chờ xác minh';
      return `
      <div class="credits-item">
        <div class="credits-item-head">
          <span>[${escapeHtml(String(g.type || '').toUpperCase())}] ${escapeHtml(sampleFiles)}</span>
          <span class="license-pill ${badgeCls}">${badgeTxt}</span>
        </div>
        <div><strong>Tác giả / Nguồn:</strong> ${escapeHtml(g.author)} · ${escapeHtml(g.source)}</div>
        <div><strong>Giấy phép:</strong> ${escapeHtml(g.license)}${g.attribution ? ` · <strong>Ghi công:</strong> ${escapeHtml(g.attribution)}` : ''}</div>
        ${g.note ? `<div style="color:var(--muted)">Ghi chú: ${escapeHtml(g.note)}</div>` : ''}
      </div>`;
    })
    .join('');

  els.creditsModal.classList.remove('hidden');
}

function openCardLightbox(node) {
  if (!node || !els.cardLightbox) return;
  const manifest = scene3d?.cardManifest || {};
  const entry = manifest[node.id] || {};
  const imgUrl = normalizeRelUrl(entry.cardUrl || entry.tileUrl);
  const own = state.patch?.ownership?.[node.id];
  const owner = own ? state.patch.players.find((pl) => pl.id === own.o) : null;

  els.lightboxTitle.textContent = `💌 Thẻ Bưu Thiếp Di Sản: ${node.name}`;
  const stagesHtml =
    node.type === 'province'
      ? node.stages
          .map(
            (st) => `
        <div class="stage-row ${own && own.s >= st.stage ? 'unlocked' : ''}">
          <span>S${st.stage}: ${st.title}</span>
          <strong>Thu ${fmtMoney(st.toll)}${st.upgradeCost ? ` (Nâng ${fmtMoney(st.upgradeCost)})` : ''}</strong>
        </div>`
          )
          .join('')
      : `<div style="font-size:13px;color:var(--text-soft);line-height:1.45">${node.desc || ''}</div>`;

  els.lightboxBody.innerHTML = `
    ${imgUrl ? `<img class="lightbox-photo" src="${imgUrl}" alt="${node.name}" />` : ''}
    <div class="lightbox-info">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span class="badge-chip">${node.clusterName || NODE_TYPE_LABEL[node.type] || 'Ô chức năng'}</span>
        <span class="badge-chip" style="border:1px solid #f5b82e">${owner ? `Chủ: ${owner.name} (S${own.s})` : node.price ? `Giá: ${fmtMoney(node.price)}` : 'An toàn'}</span>
      </div>
      ${node.trait ? `<div style="font-size:12px;color:var(--muted)">✨ ${state.boardGraph?.meta?.traits?.[node.trait] || node.trait}</div>` : ''}
      <div class="stage-list">${stagesHtml}</div>
    </div>`;
  els.cardLightbox.classList.remove('hidden');
}

function stepDeedModalNode(delta) {
  const nodes = (state.boardGraph?.nodes || []).slice().sort((a, b) => (a.boardIndex ?? 0) - (b.boardIndex ?? 0));
  if (nodes.length < 2) return;
  const curId = state.deedModalNodeId || state.inspectedNodeId || nodes[0].id;
  const curIdx = Math.max(0, nodes.findIndex((n) => n.id === curId));
  const nextIdx = (curIdx + delta + nodes.length) % nodes.length;
  scene3d?.soundFx?.playWoodTap?.();
  openDeedModalForNode(nodes[nextIdx].id, state.deedActiveTab || 'postcard');
}

function setDeedPhotoSmooth(photoUrl) {
  const imgEl = els.deedModalPhoto;
  if (!imgEl) return;
  const seq = ++state._deedPhotoSeq;
  if (imgEl.dataset.loadedUrl === photoUrl) {
    imgEl.classList.remove('is-loading');
    return;
  }
  imgEl.classList.add('is-loading');
  const pre = new Image();
  pre.onload = () => {
    if (seq !== state._deedPhotoSeq) return;
    imgEl.src = photoUrl;
    imgEl.dataset.loadedUrl = photoUrl;
    imgEl.classList.remove('is-loading');
  };
  pre.onerror = () => {
    if (seq !== state._deedPhotoSeq) return;
    imgEl.src = photoUrl;
    imgEl.dataset.loadedUrl = photoUrl;
    imgEl.classList.remove('is-loading');
  };
  pre.src = photoUrl;
}

let deedViewer = null;
let deedTour = null;
let deedTourNode = null;

/** Hai màu nền của tranh trên thẻ (sát trên và sát dưới), để khung 3D liền màu với hình in sẵn. */
function samplePhotoBackdrop() {
  const img = els.deedModalPhoto;
  try {
    const cv = document.createElement('canvas');
    cv.width = 100;
    cv.height = 56;
    const ctx = cv.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(img, 0, 0, 100, 56);
    // Mép phải của tranh luôn trống: không có khối, không có chữ, nằm dưới con dấu
    const at = (x, y) => `rgb(${[...ctx.getImageData(x, y, 1, 1).data].slice(0, 3).join(',')})`;
    els.deedModel.style.setProperty('--sky-top', at(98, 20));
    els.deedModel.style.setProperty('--sky-bottom', at(98, 53));
  } catch {
    // giữ màu mặc định trong CSS
  }
}

/** Gắn khung xem 3D vào thẻ của ô `node`. Gọi lại nhiều lần với cùng một ô thì giữ nguyên góc đang xoay. */
function syncDeedModel(node) {
  if (!els.deedModel || !scene3d) return;
  if (state.deedModelNodeId === node.id) {
    deedTour?.resume();
    return;
  }
  state.deedModelNodeId = node.id;
  deedViewer ||= new ModelViewer3D(els.deedModel, (url) => scene3d.loadModelForViewer(url), {
    onMovedChange: (moved) => {
      els.deedModel.classList.toggle('is-moved', moved);
      if (moved) els.deedModel.classList.add('is-learned');
      if (moved) deedTour?.stop();
    }
  });
  deedTour ||= new StageTour({
    show: (stage) => showDeedModel(deedTourNode, stage),
    preload: (stage) => {
      const url = scene3d.modelUrlFor(deedTourNode.stages[stage - 1].modelKey);
      return url ? scene3d.loadModelForViewer(url) : null;
    },
    status: () => {
      if (els.landingDeedModal.classList.contains('hidden')) return 'closed';
      const covered = document.hidden || state.deedActiveTab === 'learn' || !els.cardLightbox?.classList.contains('hidden');
      return covered ? 'wait' : 'run';
    }
  });
  // Vừa đặt tay vào khối là dừng, kẻo khối đổi giữa lúc đang định xoay
  els.deedModel.onpointerdown = () => deedTour.stop();
  deedViewer.clear();
  els.deedModel.classList.remove('is-ready', 'is-failed', 'is-loading');
  els.btnDeedModelHome.onclick = () => deedViewer.resetView();
  els.deedModalPhoto.onload = samplePhotoBackdrop;

  const stages = node.type === 'province' ? node.stages || [] : [];
  els.deedModelRows.innerHTML = stages
    .map((st) => `<button type="button" class="deed-model-row" data-model-stage="${st.stage}" aria-label="Xem mô hình ${escapeHtml(st.title)}" title="Xem mô hình"></button>`)
    .join('');
  els.deedModelRows.style.setProperty('--row-color', state.boardGraph?.meta?.clusters?.[node.cluster]?.color || '#c9871f');
  els.deedModelRows.querySelectorAll('[data-model-stage]').forEach((btn) => {
    btn.onclick = () => {
      scene3d?.soundFx?.playWoodTap?.();
      deedTour.stop();
      showDeedModel(node, Number(btn.dataset.modelStage));
    };
  });
  // Hình in sẵn là cấp 3; phủ nền trời ngay để không thấy cấp 3 thoáng qua trước khi hiện cấp khác
  if (stages.length) {
    samplePhotoBackdrop();
    els.deedModelStill.classList.add('hidden');
    els.deedModel.classList.add('is-ready');
  }
  deedTourNode = node;
  deedTour.open(stages.length, { auto: !matchMedia('(prefers-reduced-motion: reduce)').matches });
}

async function showDeedModel(node, stage) {
  const st = node.type === 'province' ? node.stages?.[stage - 1] : null;
  state.deedModelStage = stage;
  markDeedModelStage();
  els.deedModelName.textContent = st?.title || '';
  els.deedModelKind.textContent = st?.category || '';
  const url = scene3d.modelUrlFor(st ? st.modelKey : node.id);
  els.deedModel.classList.remove('is-failed');
  els.deedModel.classList.add('is-loading');
  let ok = false;
  try {
    ok = url ? await deedViewer.show(url) : false;
  } catch (err) {
    console.warn('Khung xem 3D trên thẻ:', err);
  }
  if (ok === null || state.deedModelNodeId !== node.id) return;
  if (!ok && st) {
    // Không nạp được khối hoặc máy không có WebGL thứ hai: dùng hình chụp sẵn, vẫn đổi được công trình
    els.deedModelStill.src = `./assets/landmark_thumbs/${encodeURIComponent(st.modelKey)}.webp`;
  }
  els.deedModelStill.classList.toggle('hidden', ok || !st);
  samplePhotoBackdrop();
  els.deedModel.classList.remove('is-loading');
  els.deedModel.classList.toggle('is-failed', !ok);
  els.deedModel.classList.toggle('is-ready', ok || Boolean(st));
}

function markDeedModelStage() {
  els.landingDeedModal.querySelectorAll('[data-model-stage]').forEach((b) => {
    const on = Number(b.dataset.modelStage) === state.deedModelStage;
    b.classList.toggle('is-viewing', on);
    b.setAttribute('aria-pressed', String(on));
  });
}

function renderLandingDeedModal(p) {
  if (!els.landingDeedModal) return;
  if (!p || ['WAITING', 'GAME_OVER', 'AUCTION', 'QUIZ'].includes(p.phase)) {
    els.landingDeedModal.classList.add('hidden');
    return;
  }

  const isPaymentDueMe = Boolean(
    p.phase === 'PAYMENT_DUE' && !p.quiz && p.pendingPayment && p.pendingPayment.playerId === state.playerId && state.animStage === 'idle'
  );
  if (state.animStage === 'busy' && !state.deedModalManual) {
    els.landingDeedModal.classList.add('hidden');
    return;
  }

  const targetNodeId = isPaymentDueMe
    ? p.pendingPayment.nodeId
    : state.deedModalManual
      ? state.deedModalNodeId
      : null;

  if (!targetNodeId) {
    els.landingDeedModal.classList.add('hidden');
    return;
  }

  const node = state.nodeById.get(targetNodeId);
  if (!node) {
    els.landingDeedModal.classList.add('hidden');
    return;
  }

  const own = p.ownership?.[node.id];
  const owner = own ? p.players.find((pl) => pl.id === own.o) : null;
  const manifest = scene3d?.cardManifest || {};
  const entry = manifest[node.id] || {};
  const photoUrl = normalizeRelUrl(entry.cardUrl || entry.tileUrl) || './assets/cards/go_khoi_hanh.webp';

  setDeedPhotoSmooth(photoUrl);
  els.deedModalPhoto.onclick = () => openCardLightbox(node);
  els.deedModalTitle.textContent = node.name;
  els.deedModalCluster.textContent = node.clusterName || NODE_TYPE_LABEL[node.type] || 'Ô chức năng';
  els.deedModalStatus.textContent = owner
    ? `Chủ: ${owner.name}${own.m ? ' (Cầm cố)' : node.type === 'province' ? ` (S${own.s})` : ''}${own.t && !own.m && own.o !== state.playerId && !isQuizMode() ? ` · Mua đứt ${fmtMoney(own.t)}` : ''}`
    : node.price
      ? isQuizMode() ? 'Trả lời câu hỏi để giành' : `Giá: ${fmtMoney(node.price)}`
      : node.safeZone
        ? 'Ô An Toàn'
        : 'Chức năng';

  const closeDeedModal = () => {
    state.deedModalManual = false;
    state.deedModalNodeId = null;
    els.landingDeedModal.classList.add('hidden');
  };
  els.btnCloseDeedModal.onclick = closeDeedModal;
  els.landingDeedModal.onclick = (e) => {
    if (e.target === els.landingDeedModal && !isPaymentDueMe) {
      closeDeedModal();
    }
  };
  const showNav = !isPaymentDueMe && (state.boardGraph?.nodes?.length || 0) > 1;
  els.btnDeedPrev?.classList.toggle('hidden', !showNav);
  els.btnDeedNext?.classList.toggle('hidden', !showNav);
  if (els.btnDeedPrev) els.btnDeedPrev.onclick = (e) => { e.stopPropagation(); stepDeedModalNode(-1); };
  if (els.btnDeedNext) els.btnDeedNext.onclick = (e) => { e.stopPropagation(); stepDeedModalNode(1); };

  if (els.deedTabPostcard) {
    els.deedTabPostcard.onclick = () => setDeedTabUi('postcard');
  }
  if (els.deedTabLearn) {
    els.deedTabLearn.onclick = () => setDeedTabUi('learn');
  }
  setDeedTabUi(state.deedActiveTab || 'postcard');
  renderLearnTabPanel(node);

  if (isPaymentDueMe) {
    const pay = p.pendingPayment;
    els.deedModalPaymentBox.classList.remove('hidden');
    els.deedModalPaymentBox.innerHTML = `
      <div style="font-size:13px;font-weight:800;color:#fca5a5">💸 PHIẾU THANH TOÁN BẮT BUỘC</div>
      <div style="font-size:20px;font-weight:800;color:var(--money-text)">Nộp ${fmtMoney(pay.amount)}</div>
      <div style="font-size:12px;color:var(--text-soft)">Người nhận: <strong>${pay.creditorName || 'Ngân hàng / Quỹ Lễ Hội'}</strong></div>
      ${pay.formulaText ? `<div style="font-size:11.5px;color:var(--muted)">📐 ${pay.formulaText}</div>` : ''}
      ${pay.quizDiscount ? `<div style="font-size:12.5px;color:var(--emerald);font-weight:800">🧠 Trả lời đúng: ${fmtMoney(pay.fullAmount)} giảm ${fmtMoney(pay.quizDiscount)}</div>` : ''}`;
  } else {
    els.deedModalPaymentBox.classList.add('hidden');
    els.deedModalPaymentBox.innerHTML = '';
  }

  if (node.type === 'province') {
    const pills = [
      `<span class="deed-stage-pill ${own ? 'unlocked' : ''}">S0: Đất nền (${fmtMoney(node.baseToll || 10)})</span>`,
      ...(node.stages || []).map(
        (st) => `<button type="button" class="deed-stage-pill ${own && own.s >= st.stage ? 'unlocked' : ''}" data-model-stage="${st.stage}" title="Xem mô hình">S${st.stage}: ${st.title} (${isQuizMode() ? `xây ${fmtMoney(st.upgradeCost)}, thu ` : ''}${fmtMoney(st.toll)})</button>`
      )
    ].join('');
    els.deedModalTable.innerHTML = `${tollChangeHtml(node)}<div class="deed-stage-pills">${pills}</div>`;
    els.deedModalTable.querySelectorAll('[data-model-stage]').forEach((btn) => {
      btn.onclick = () => {
        scene3d?.soundFx?.playWoodTap?.();
        deedTour?.stop();
        showDeedModel(node, Number(btn.dataset.modelStage));
      };
    });
  } else if (node.type === 'airport') {
    const ownedAirports = owner
      ? Object.entries(p.ownership || {}).filter(([nid, st]) => st?.o === owner.id && !st.m && state.nodeById.get(nid)?.type === 'airport').length
      : 0;
    els.deedModalTable.innerHTML = `<div class="deed-stage-pills"><span class="deed-stage-pill ${own ? 'unlocked' : ''}">${owner ? `Đang kích hoạt mạng ${ownedAirports}/4 Sân bay` : isQuizMode() ? 'Chưa có chủ' : `Sẵn sàng mở đấu giá / mua ${fmtMoney(node.price || 200)}`}</span></div>`;
  } else if (node.type === 'extreme_point') {
    const ownedExt = owner
      ? Object.entries(p.ownership || {}).filter(([nid, st]) => st?.o === owner.id && !st.m && state.nodeById.get(nid)?.type === 'extreme_point').length
      : 0;
    els.deedModalTable.innerHTML = `<div class="deed-stage-pills"><span class="deed-stage-pill ${own ? 'unlocked' : ''}">${owner ? `Đã chinh phục ${ownedExt}/4 Điểm Cực` : isQuizMode() ? 'Chưa có chủ' : `Chưa có chủ · Giá ${fmtMoney(node.price || 150)}`}</span></div>`;
  } else {
    els.deedModalTable.innerHTML = '';
  }

  const me = p.players.find((pl) => pl.id === state.playerId);
  const isMyTurn = p.currentPlayerId === state.playerId;
  let actions = '';
  if (isPaymentDueMe) {
    const pay = p.pendingPayment;
    actions = `
      ${handBag.payCardButton(p)}
      <button id="btn-deed-pay" class="btn btn-primary">${payButtonLabel(pay)}</button>
      <button id="btn-deed-manage" class="btn btn-cyan">🏦 Quản Lý Tài Sản</button>
      <button id="btn-deed-bankrupt" class="btn btn-danger">🏳️ Phá Sản</button>`;
  } else if (state.animStage === 'idle' && p.phase === 'LAND_RESOLVE' && isMyTurn && me?.nodeId === node.id) {
    if (!own && ['province', 'extreme_point', 'airport'].includes(node.type)) {
      actions = `
        <button id="btn-deed-buy" class="btn btn-emerald">🏛️ Mua (${fmtMoney(node.price)})</button>
        <button id="btn-deed-auc" class="btn btn-cyan">🔨 Đấu Giá</button>
        <button id="btn-deed-pass" class="btn btn-ghost">⏭️ Bỏ Qua</button>`;
    } else if (own && own.o === me.id && !own.m && node.type === 'province' && own.s < 3) {
      const nextSt = node.stages[own.s];
      actions = `
        <button id="btn-deed-upg" class="btn btn-primary">⬆️ Xây ${nextSt.title} (${fmtMoney(myUpgradeCost(me, node, own.s + 1))})</button>
        <button id="btn-deed-pass" class="btn btn-ghost">⏭️ Xong Lượt</button>`;
    } else if (own && own.o !== me.id && !own.m && own.t && !isQuizMode()) {
      actions = `
        ${takeoverButtonHtml('btn-deed-takeover', me, own)}
        <button id="btn-deed-pass" class="btn btn-ghost">⏭️ Bỏ Qua</button>`;
    }
  }
  els.deedModalActions.innerHTML = actions;

  document.getElementById('btn-deed-pay')?.addEventListener('click', (e) => {
    sendAction('turn:pay_fee', {}, { triggerBtn: e.currentTarget, closeDeedModal: true });
  });
  document.getElementById('btn-deed-use-card')?.addEventListener('click', (e) => handBag.useCard(e.currentTarget.dataset.card, {}, e.currentTarget));
  document.getElementById('btn-deed-manage')?.addEventListener('click', () => {
    scene3d?.soundFx?.playWoodTap?.();
    state.deedModalManual = false;
    els.landingDeedModal.classList.add('hidden');
    state.drawerPlayerId = state.playerId;
    renderPlayersDock(p);
    renderLeftAssetDrawer(p);
  });
  document.getElementById('btn-deed-bankrupt')?.addEventListener('click', () => {
    scene3d?.soundFx?.playWoodTap?.();
    openBankruptConfirm();
  });
  document.getElementById('btn-deed-buy')?.addEventListener('click', (e) => {
    sendAction('turn:buy', {}, { triggerBtn: e.currentTarget, closeDeedModal: true });
  });
  document.getElementById('btn-deed-auc')?.addEventListener('click', (e) => {
    sendAction('turn:decline_buy', {}, { triggerBtn: e.currentTarget, closeDeedModal: true });
  });
  document.getElementById('btn-deed-upg')?.addEventListener('click', (e) => {
    sendAction('turn:upgrade', {}, { triggerBtn: e.currentTarget, closeDeedModal: true });
  });
  document.getElementById('btn-deed-takeover')?.addEventListener('click', (e) => {
    sendAction('turn:takeover', {}, { triggerBtn: e.currentTarget, closeDeedModal: true });
  });
  document.getElementById('btn-deed-pass')?.addEventListener('click', (e) => {
    sendAction('turn:end', {}, { triggerBtn: e.currentTarget, closeDeedModal: true });
  });

  els.landingDeedModal.classList.remove('hidden');
  syncDeedModel(node);
  markDeedModelStage();
}

function renderAuctionModal(p, allowWhileBusy = false) {
  if (!els.auctionModal) return;
  if (!p || (!allowWhileBusy && state.animStage === 'busy') || p.phase !== 'AUCTION' || !p.auction) {
    els.auctionModal.classList.add('hidden');
    return;
  }

  const auc = p.auction;
  const node = state.nodeById.get(auc.nodeId);
  const manifest = scene3d?.cardManifest || {};
  const entry = manifest[auc.nodeId] || {};
  const photoUrl = normalizeRelUrl(entry.cardUrl || entry.tileUrl) || './assets/cards/go_khoi_hanh.webp';
  const curBidderId = auc.activeBidders?.[auc.currentBidderIdx];
  const curBidder = p.players.find((pl) => pl.id === curBidderId);
  const highestPl = p.players.find((pl) => pl.id === auc.highestBidderId);
  const me = p.players.find((pl) => pl.id === state.playerId);
  const isMyBid = curBidderId === state.playerId;
  const minInc = auc.minIncrement || 10;
  const minNextBid = auc.highestBidderId
    ? auc.currentBid + minInc
    : Math.max(minInc, auc.startPrice || auc.currentBid || minInc);

  if (auc.isBankruptSale) {
    els.auctionBankruptBanner.classList.remove('hidden');
    els.auctionBankruptBanner.textContent = `🏷️ ĐẤU GIÁ THANH LÝ TÀI SẢN PHÁ SẢN · Từ ${auc.sellerName || 'Người phá sản'} · Còn ${auc.remainingCount ?? 0} ô`;
  } else {
    els.auctionBankruptBanner.classList.add('hidden');
  }

  els.auctionPhoto.src = photoUrl;
  els.auctionTitle.textContent = node?.name || auc.nodeId;
  els.auctionCluster.textContent = node?.clusterName || 'Bất Động Sản';
  els.auctionCurrentBid.textContent = fmtMoney(auc.currentBid || 0);
  els.auctionHighestBidder.textContent = highestPl ? highestPl.name : 'Chưa có người trả';
  els.auctionTurnBanner.textContent = isMyBid
    ? `Đến lượt ${isShared() ? me?.name : 'BẠN'} trả giá!`
    : `Đang chờ ${curBidder?.name || '...'} ra quyết định...`;

  els.auctionBiddersList.innerHTML = p.players
    .filter((pl) => !pl.bankrupt)
    .map((pl) => {
      const active = auc.activeBidders.includes(pl.id);
      const isTurn = pl.id === curBidderId;
      return `<span class="auction-bidder-chip ${isTurn ? 'is-turn' : ''} ${!active ? 'is-out' : ''}">${pl.name} (${fmtMoney(pl.money)})</span>`;
    })
    .join('');

  if (isMyBid && me) {
    const baseBid = auc.highestBidderId ? auc.currentBid : minNextBid;
    const bid50 = Math.max(minNextBid + minInc, baseBid + 50);
    const bid100 = Math.max(bid50 + minInc, baseBid + 100);
    const bids = [
      { label: `Trả ${fmtMoney(minNextBid)}`, amt: minNextBid, cls: 'btn-emerald' },
      { label: `+50 ${CURRENCY_SHORT} (${fmtMoney(bid50)})`, amt: bid50, cls: 'btn-primary' },
      { label: `+100 ${CURRENCY_SHORT} (${fmtMoney(bid100)})`, amt: bid100, cls: 'btn-cyan' }
    ];
    els.auctionActions.innerHTML =
      bids
        .map(
          (b, idx) =>
            `<button class="btn ${b.cls}" data-auc-bid="${b.amt}" data-auc-idx="${idx}" ${me.money < b.amt ? 'disabled' : ''}>🔨 ${b.label}</button>`
        )
        .join('') + `<button id="btn-auc-pass" class="btn btn-ghost">✖️ Bỏ Lượt</button>`;

    els.auctionActions.querySelectorAll('[data-auc-bid]').forEach((btn) => {
      btn.onclick = (e) => {
        scene3d?.soundFx?.playGavel?.();
        sendAction('auction:bid', { amount: Number(btn.dataset.aucBid) }, { triggerBtn: e.currentTarget });
      };
    });
    document.getElementById('btn-auc-pass')?.addEventListener('click', (e) => {
      sendAction('auction:pass', {}, { triggerBtn: e.currentTarget });
    });
  } else {
    els.auctionActions.innerHTML = `<span class="turn-banner">⏳ Vui lòng chờ lượt trả giá của ${curBidder?.name || 'đối thủ'}...</span>`;
  }

  els.auctionModal.classList.remove('hidden');
}

function estimateAirportFareUi(player, fromNode, targetNode) {
  if (!fromNode || !targetNode) {
    return { canFly: false, dist: 0, ticketFee: 0, label: 'Không hợp lệ', reason: 'Sân bay không hợp lệ' };
  }
  const eco = state.boardGraph?.meta?.economy || {};
  const ownership = state.patch?.ownership || {};
  const fromSt = ownership[fromNode.id];
  if (eco.airportFlightEnabledOnlyWhenOwned !== false && (!fromSt || fromSt.m)) {
    return { canFly: false, dist: 0, ticketFee: 0, label: 'Chưa mở', reason: 'Sân bay chưa có chủ hoặc đang thế chấp' };
  }
  const totalNodes = state.boardGraph?.nodes?.length || 56;
  const dist = (targetNode.boardIndex - fromNode.boardIndex + totalNodes) % totalNodes || totalNodes;
  const perTile = eco.airportFarePerTile || 5;
  const minFare = eco.airportMinFare || 40;
  const baseFare = Math.max(minFare, Math.round((dist * perTile) / 10) * 10);

  const targetSt = ownership[targetNode.id];
  const isOwnRoute = fromSt?.o === player?.id && targetSt?.o === player?.id && !targetSt?.m;
  if (player?.fx?.includes('free_flight_voucher') && !isOwnRoute) {
    return { canFly: true, dist, ticketFee: 0, label: 'Vé Bay 0đ', reason: '' };
  }
  if (fromSt && fromSt.o === player?.id) {
    if (targetSt && targetSt.o === player.id && !targetSt.m) {
      return { canFly: true, dist, ticketFee: 0, label: 'Miễn phí nội mạng', reason: '' };
    }
    const ratio = eco.airportOwnerDiscountToOther ?? 0.5;
    const discounted = Math.max(10, Math.ceil((baseFare * ratio) / 10) * 10);
    return { canFly: true, dist, ticketFee: discounted, label: `Ưu đãi 50%: ${fmtMoney(discounted)}`, reason: '' };
  }
  return { canFly: true, dist, ticketFee: baseFare, label: fmtMoney(baseFare), reason: '' };
}

/** Giá xây thật sự phải trả, đã tính ưu đãi miệt vườn và phiếu trợ giá đang bật. */
function myUpgradeCost(player, node, stage) {
  const factor = player?.fx?.includes('build_discount_50') ? 0.5 : 1;
  return upgradeCostOf(node, stage, state.boardGraph?.meta?.economy, factor);
}

async function handlePickCardSlot(slotIndex = 0) {
  if (state.cardPickSubmitting) return;
  state.cardPickSubmitting = true;
  if (els.cardPickDeckBtn) els.cardPickDeckBtn.disabled = true;
  scene3d?.soundFx?.playCardFlip();
  els.cardPickModal?.classList.add('hidden');
  const res = await sendAction('turn:pick_card', { slotIndex });
  if (!res || res.ok === false) {
    state.cardPickSubmitting = false;
    renderActionBar();
  }
}

function renderCardPickModal(p, isMyTurn) {
  if (!els.cardPickModal || !els.cardPickDeckBtn) return;
  const shouldOpen = Boolean(
    p &&
      p.phase === 'CARD_PICK' &&
      isMyTurn &&
      state.animStage === 'idle' &&
      p.pendingCardPick
  );
  if (!shouldOpen) {
    clearTimeout(state.cardShuffleTimer);
    state.cardPickKey = '';
    state.cardShuffleReady = false;
    state.cardPickSubmitting = false;
    els.cardPickModal.classList.add('hidden');
    return;
  }

  const deck = p.pendingCardPick.deck || 'chance';
  const isChest = deck === 'chest';
  const key = `${p.turn}:${p.currentPlayerId}:${deck}`;

  els.cardPickShell.className = `modal-card card-pick-panel ${isChest ? 'is-chest' : 'is-chance'}`;
  els.cardPickBadge.textContent = isChest ? '🏮 THẺ LỄ HỘI' : '🎒 THẺ HÀNH TRÌNH';
  els.deckTopTag.textContent = isChest ? 'LỄ HỘI' : 'HÀNH TRÌNH';
  els.deckTopEmblem.textContent = '';
  paintDeckBack(els.deckTopTag.parentElement, isChest);

  const stackEl = els.cardPickDeckWrap?.querySelector('.shuffle-stack');

  if (state.cardPickKey !== key) {
    state.cardPickKey = key;
    state.cardShuffleReady = false;
    state.cardPickSubmitting = false;
    clearTimeout(state.cardShuffleTimer);
    scene3d?.soundFx?.playCardShuffle?.();

    const shuffleMs = Math.max(360, Math.round(950 / state.speedMultiplier));
    state.cardShuffleTimer = setTimeout(() => {
      state.cardShuffleReady = true;
      stackEl?.classList.remove('is-shuffling');
      els.cardPickDeckBtn.disabled = false;
      els.cardPickDeckBtn.classList.add('is-ready');
      els.cardPickTitle.textContent = `Xào xong ${isChest ? 'xấp Thẻ Lễ Hội' : 'xấp Thẻ Hành Trình'}!`;
      els.cardPickSubtitle.textContent = 'Chạm vào lá bài trên cùng để rút ngẫu nhiên.';
      els.deckTopHint.textContent = '✨ Chạm để rút ngay!';
    }, shuffleMs);
  }

  els.cardPickDeckBtn.className = `deck-top-card ${isChest ? 'is-chest' : 'is-chance'} ${state.cardShuffleReady ? 'is-ready' : ''}`;
  if (!state.cardShuffleReady) {
    stackEl?.classList.add('is-shuffling');
    els.cardPickDeckBtn.disabled = true;
    els.cardPickTitle.textContent = `Đang xào ${isChest ? 'xấp Thẻ Lễ Hội' : 'xấp Thẻ Hành Trình'}...`;
    els.cardPickSubtitle.textContent = 'Xấp bài đang được trộn ngẫu nhiên...';
    els.deckTopHint.textContent = 'Đang xào bài...';
  } else {
    stackEl?.classList.remove('is-shuffling');
    els.cardPickDeckBtn.disabled = state.cardPickSubmitting;
    els.cardPickTitle.textContent = `Rút 1 lá ${isChest ? 'Thẻ Lễ Hội' : 'Thẻ Hành Trình'}`;
    els.cardPickSubtitle.textContent = 'Chạm vào lá bài trên cùng đang phát sáng.';
    els.deckTopHint.textContent = '✨ Chạm để rút ngay!';
  }

  els.cardPickDeckBtn.onclick = () => {
    if (!state.cardShuffleReady) return;
    handlePickCardSlot(Math.floor(Math.random() * 5));
  };
  els.cardPickModal.classList.remove('hidden');
}

function splitBranchLabel(label) {
  const idx = label.indexOf('(');
  if (idx === -1) return { main: label, sub: '' };
  return {
    main: label.slice(0, idx).trim(),
    sub: label.slice(idx).trim()
  };
}

function renderActionBar() {
  const p = state.patch;
  handBag.renderTray(p);
  handBag.refresh(p);
  if (!p || p.phase === 'WAITING' || p.phase === 'GAME_OVER') {
    els.actionBar.innerHTML = '';
    els.phaseGuide?.classList.add('hidden');
    renderCardPickModal(null, false);
    return;
  }

  if (state.animStage === 'busy') {
    renderCardPickModal(null, false);
    if (els.phaseGuide) {
      // Thanh hành động bên dưới đã ghi trạng thái này rồi
      els.phaseGuide.classList.add('hidden');
    }
    els.actionBar.innerHTML = `
      <span class="anim-status-pill">⏳ ${state.animStatusText || 'Đang diễn hoạt ảnh...'}</span>
      <button id="btn-skip-anim" class="btn btn-ghost btn-skip-anim">⏩ Tua nhanh</button>`;
    document.getElementById('btn-skip-anim')?.addEventListener('click', () => requestSkipPresentation());
    return;
  }

  const me = p.players.find((pl) => pl.id === state.playerId);
  const active = p.players.find((pl) => pl.id === p.currentPlayerId);
  const isMyTurn = Boolean(me && active && me.id === active.id);
  const curNode = me ? state.nodeById.get(me.nodeId) : null;

  if (p.phase === 'QUIZ' && p.quiz) {
    renderCardPickModal(null, false);
    els.phaseGuide?.classList.add('hidden');
    const answering = p.quiz.participants.filter((pt) => !pt.done).map((pt) => p.players.find((pl) => pl.id === pt.id)?.name);
    els.actionBar.innerHTML = '<span class="turn-banner"></span>';
    els.actionBar.firstElementChild.textContent = `🧠 ${p.quiz.stage === 'pick' ? 'Đang chọn mức sao' : p.quiz.tie ? 'Đang trả lời câu phân định' : 'Đang trả lời câu hỏi'}: ${answering.join(', ')}`;
    return;
  }

  if (p.phase === 'AUCTION' && p.auction) {
    renderCardPickModal(null, false);
    const curBidderId = p.auction.activeBidders?.[p.auction.currentBidderIdx];
    const isMyBid = curBidderId === state.playerId;
    const aucNode = state.nodeById.get(p.auction.nodeId);
    const minInc = p.auction.minIncrement || 10;
    const nextBid = p.auction.highestBidderId
      ? p.auction.currentBid + minInc
      : Math.max(minInc, p.auction.startPrice || minInc);
    if (els.phaseGuide) {
      els.phaseGuide.classList.remove('hidden');
      els.phaseGuide.textContent = `🔨 Đấu Giá "${aucNode?.name || p.auction.nodeId}" — Giá hiện tại: ${fmtMoney(p.auction.currentBid)}`;
    }
    if (isMyBid) {
      els.actionBar.innerHTML = `
        <button id="act-bid" class="btn btn-emerald">🔨 Trả giá ${fmtMoney(nextBid)}</button>
        <button id="act-pass-bid" class="btn btn-ghost">✖️ Bỏ Đấu Giá</button>`;
      document.getElementById('act-bid').onclick = (e) => sendAction('auction:bid', { amount: nextBid }, { triggerBtn: e.currentTarget });
      document.getElementById('act-pass-bid').onclick = (e) => sendAction('auction:pass', {}, { triggerBtn: e.currentTarget });
    } else {
      const bidderName = p.players.find((pl) => pl.id === curBidderId)?.name || '...';
      els.actionBar.innerHTML = `<span class="turn-banner">🔨 Đợi ${bidderName} trả giá...</span>`;
    }
    return;
  }

  const curOwn = p.ownership?.[me.nodeId];
  const canTakeOver = Boolean(curOwn?.t && !curOwn.m && curOwn.o !== me.id);
  if (els.phaseGuide) {
    els.phaseGuide.classList.remove('hidden');
    if (!isMyTurn) {
      els.phaseGuide.classList.add('hidden');
    } else if (p.phase === 'PRE_ROLL') {
      els.phaseGuide.textContent = me.inJail
        ? `⛵ Đang ở Bến Phà Chờ Gió (${me.jailTurns}/3): Quay trúng 12⭐ hoặc đóng ${fmtMoney(state.boardGraph?.meta?.economy?.jailBailFee || 50)} vé phà đêm`
        : `🎡 ${isShared() ? 'Đến lượt, bấm' : 'Lượt của bạn: Bấm'} Quay Vòng Quay Di Sản`;
    } else if (p.phase === 'CARD_PICK') {
      els.phaseGuide.textContent = '🃏 Xào bài & chạm lá trên cùng để rút thẻ!';
    } else if (p.phase === 'PAYMENT_DUE') {
      els.phaseGuide.textContent = `💸 Phiếu thanh toán ${fmtMoney(p.pendingPayment?.amount || 0)} — Kiểm tra rồi xác nhận trả!`;
    } else if (p.phase === 'LAND_RESOLVE') {
      els.phaseGuide.textContent = isQuizMode()
        ? `🏛️ Đang dừng tại ${curNode?.name || 'ô'}: Xây địa danh hoặc Bỏ qua`
        : canTakeOver
          ? `🏛️ Đang dừng tại ${curNode?.name || 'ô'} của ${p.players.find((pl) => pl.id === curOwn.o)?.name || 'người khác'}: Mua đứt hoặc Bỏ qua`
          : `🏛️ Đang dừng tại ${curNode?.name || 'ô'}: Chọn Mua / Nâng cấp / Đấu Giá hoặc Bỏ qua`;
    } else if (p.phase === 'AIRPORT_CHOICE') {
      els.phaseGuide.textContent = '✈️ Tại Sân Bay: Chọn chuyến bay xuôi chiều hoặc Xong Lượt';
    } else if (p.phase === 'REMOTE_UPGRADE') {
      els.phaseGuide.textContent = '🏗️ Qua Khởi Hành: Chọn 1 tỉnh Đất nền (S0) nâng Bậc 1 hoặc Bỏ qua';
    } else if (p.phase === 'DEBT_RESOLVE') {
      els.phaseGuide.textContent = `⚠️ Đang âm ${fmtMoney(Math.abs(me.money))} — Bán Địa danh, Thế chấp đất hoặc Tuyên bố Phá Sản!`;
    } else {
      els.phaseGuide.textContent = '✅ Hoàn tất lượt — Bấm Kết Thúc Lượt để chuyển người';
    }
    if (isShared() && isMyTurn) {
      const chip = Object.assign(document.createElement('b'), { className: 'seat-chip', textContent: me.name });
      chip.style.borderColor = PLAYER_COLORS[p.players.indexOf(me) % 4];
      els.phaseGuide.prepend(chip);
    }
  }

  if (!isMyTurn) {
    renderCardPickModal(p, false);
    els.actionBar.innerHTML = `<span class="turn-banner">⏳ Đang đến lượt: ${active ? active.name : '...'}</span>`;
    return;
  }

  renderCardPickModal(p, true);

  const own = p.ownership?.[me.nodeId];
  let html = '';

  if (p.phase === 'CARD_PICK') {
    html = `<button id="act-open-deck" class="btn btn-primary">🃏 Rút Thẻ Ngay</button>`;
  } else if (p.phase === 'PAYMENT_DUE' && p.pendingPayment) {
    html = `
      <button id="act-pay-fee" class="btn btn-primary">${payButtonLabel(p.pendingPayment)}</button>
      <button id="act-open-bill" class="btn btn-cyan">📋 Xem Phiếu</button>
      <button id="act-bankrupt" class="btn btn-danger">🏳️ Phá Sản</button>`;
  } else if (p.phase === 'PRE_ROLL') {
    const rollLabel = me.inJail ? '⛵ Quay Vòng Quay (Tìm 12⭐ Rời Bến)' : '🎡 Quay Vòng Quay Di Sản';
    html = `<button id="act-roll" class="btn btn-primary">${rollLabel}</button>`;
    if (me.inJail) {
      html += `<button id="act-bail" class="btn btn-cyan">🎫 Vé Phà Đêm (${fmtMoney(state.boardGraph?.meta?.economy?.jailBailFee || 50)})</button>`;
      if (me.cards?.includes('get_out_of_jail_free')) {
        html += `<button id="act-jail-card" class="btn btn-emerald">🎫 Dùng Vé Ưu Tiên Qua Phà</button>`;
      }
    }
  } else if (p.phase === 'JUNCTION_CHOICE') {
    html =
      `<span class="turn-banner">🔀 Chọn hướng (còn ${p.remainingSteps} bước):</span>` +
      (p.pendingBranches || [])
        .map((b) => {
          const sp = splitBranchLabel(b.label);
          return `<button class="btn btn-cyan btn-branch" data-branch="${b.id}">
            <span>➡️ ${sp.main}</span>
            ${sp.sub ? `<span class="btn-branch-sub">${sp.sub}</span>` : ''}
          </button>`;
        })
        .join('');
  } else if (p.phase === 'LAND_RESOLVE') {
    if (!own && ['province', 'extreme_point', 'airport'].includes(curNode?.type)) {
      html += `<button id="act-buy" class="btn btn-emerald">🏛️ Mua ${curNode.name} (${fmtMoney(curNode.price)})</button>`;
      html += `<button id="act-decline-buy" class="btn btn-cyan">🔨 Đấu Giá</button>`;
    } else if (own && own.o === me.id && !own.m && curNode?.type === 'province' && own.s < 3) {
      const nextSt = curNode.stages[own.s];
      html += `<button id="act-upgrade" class="btn btn-primary">⬆️ Xây ${nextSt.title} (${fmtMoney(myUpgradeCost(me, curNode, own.s + 1))})</button>`;
    } else if (own && own.o !== me.id && !own.m && curNode?.type === 'province' && own.s < 3) {
      html += takeoverButtonHtml('act-takeover', me, own);
    }
    html += `<button id="act-inspect-cur" class="btn btn-cyan">📋 Chi tiết ô</button>`;
    html += `<button id="act-end" class="btn btn-ghost">⏭️ Bỏ Qua / Xong Lượt</button>`;
  } else if (p.phase === 'AIRPORT_CHOICE') {
    const targets = curNode?.flightTargets || [];
    html =
      targets
        .map((tid) => {
          const tn = state.nodeById.get(tid);
          const fare = estimateAirportFareUi(me, curNode, tn);
          const shortName = (tn ? tn.name : tid).replace('Sân Bay Quốc Tế ', 'SB ');
          const disabledAttr = !fare.canFly || me.money < fare.ticketFee ? 'disabled' : '';
          const titleAttr = !fare.canFly ? fare.reason : `Bay ${fare.dist} ô · ${fare.label}`;
          return `<button class="btn btn-cyan" data-fly="${tid}" ${disabledAttr} title="${titleAttr}">✈️ ${shortName} (${fare.dist} ô · ${fare.label})</button>`;
        })
        .join('') + `<button id="act-end" class="btn btn-ghost">⏭️ Không Bay / Xong Lượt</button>`;
  } else if (p.phase === 'REMOTE_UPGRADE') {
    const myProvinces = state.boardGraph.nodes.filter(
      (n) => n.type === 'province' && p.ownership?.[n.id]?.o === me.id && !p.ownership[n.id].m && p.ownership[n.id].s === 0
    );
    html =
      `<span class="turn-banner">🏗️ Qua Khởi Hành (Lên Bậc 1):</span>` +
      myProvinces
        .slice(0, 3)
        .map((n) => `<button class="btn btn-primary" data-remote="${n.id}">⬆️ ${n.name} (${fmtMoney(myUpgradeCost(me, n, 1))})</button>`)
        .join('') +
      `<button id="act-end" class="btn btn-ghost">⏭️ Bỏ Qua (Skip)</button>`;
  } else if (p.phase === 'DEBT_RESOLVE') {
    const myOwned = state.boardGraph.nodes.filter((n) => p.ownership?.[n.id]?.o === me.id);
    const sellable = myOwned.find((n) => n.type === 'province' && p.ownership[n.id].s > 0);
    const mortgageable = myOwned.find((n) => (n.type !== 'province' || p.ownership[n.id].s === 0) && !p.ownership[n.id].m);
    if (sellable) {
      html += `<button id="act-sell-lm" class="btn btn-primary">🏚️ Bán Địa danh ${sellable.name}</button>`;
    }
    if (mortgageable) {
      html += `<button id="act-mortgage" class="btn btn-cyan">🏦 Thế Chấp ${mortgageable.name}</button>`;
    }
    html += `<button id="act-bankrupt" class="btn btn-danger">🏳️ Tuyên Bố Phá Sản</button>`;
  } else {
    html = `<button id="act-end" class="btn btn-primary">⏭️ Kết Thúc Lượt</button>`;
  }

  els.actionBar.innerHTML = html;

  const byId = (id) => document.getElementById(id);
  byId('act-open-deck')?.addEventListener('click', () => handlePickCardSlot(Math.floor(Math.random() * 5)));
  byId('act-pay-fee')?.addEventListener('click', (e) => sendAction('turn:pay_fee', {}, { triggerBtn: e.currentTarget, closeDeedModal: true }));
  byId('act-open-bill')?.addEventListener('click', () => renderLandingDeedModal(p));
  byId('act-inspect-cur')?.addEventListener('click', () => openDeedModalForNode(me.nodeId));
  byId('act-roll')?.addEventListener('click', (e) => sendAction('turn:roll', {}, { triggerBtn: e.currentTarget }));
  byId('act-bail')?.addEventListener('click', (e) => sendAction('jail:pay_bail', {}, { triggerBtn: e.currentTarget }));
  byId('act-jail-card')?.addEventListener('click', (e) => sendAction('jail:use_card', {}, { triggerBtn: e.currentTarget }));
  byId('act-buy')?.addEventListener('click', (e) => sendAction('turn:buy', {}, { triggerBtn: e.currentTarget, closeDeedModal: true }));
  byId('act-decline-buy')?.addEventListener('click', (e) => sendAction('turn:decline_buy', {}, { triggerBtn: e.currentTarget, closeDeedModal: true }));
  byId('act-upgrade')?.addEventListener('click', (e) => sendAction('turn:upgrade', {}, { triggerBtn: e.currentTarget, closeDeedModal: true }));
  byId('act-takeover')?.addEventListener('click', (e) => sendAction('turn:takeover', {}, { triggerBtn: e.currentTarget, closeDeedModal: true }));
  if (byId('act-sell-lm')) {
    const n = state.boardGraph.nodes.find((nd) => p.ownership?.[nd.id]?.o === me.id && nd.type === 'province' && p.ownership[nd.id].s > 0);
    if (n) byId('act-sell-lm').onclick = (e) => sendAction('property:sell_landmark', { nodeId: n.id }, { triggerBtn: e.currentTarget });
  }
  if (byId('act-mortgage')) {
    const n = state.boardGraph.nodes.find((nd) => p.ownership?.[nd.id]?.o === me.id && (nd.type !== 'province' || p.ownership[nd.id].s === 0) && !p.ownership[nd.id].m);
    if (n) byId('act-mortgage').onclick = (e) => sendAction('property:mortgage', { nodeId: n.id }, { triggerBtn: e.currentTarget });
  }
  byId('act-bankrupt')?.addEventListener('click', openBankruptConfirm);
  byId('act-end')?.addEventListener('click', (e) => sendAction('turn:end', {}, { triggerBtn: e.currentTarget, closeDeedModal: true }));

  els.actionBar.querySelectorAll('[data-branch]').forEach((btn) => {
    btn.onclick = () => handleChooseBranch(btn.dataset.branch);
  });
  els.actionBar.querySelectorAll('[data-fly]').forEach((btn) => {
    btn.onclick = (e) => sendAction('turn:fly', { targetAirportId: btn.dataset.fly }, { triggerBtn: e.currentTarget });
  });
  els.actionBar.querySelectorAll('[data-remote]').forEach((btn) => {
    btn.onclick = (e) => sendAction('turn:remote_upgrade', { nodeId: btn.dataset.remote }, { triggerBtn: e.currentTarget });
  });
  updateSovereigntyInsetUi({ showInset: scene3d?._lastInsetShown });
}

async function sendAction(event, payload = {}, opts = {}) {
  if (state.actionInFlight || seatBlocked()) return { ok: false, ignored: true };
  scene3d?.soundFx?.unlock();
  scene3d?.soundFx?.playWoodTap?.();
  if (opts.closeDeedModal) {
    state.deedModalManual = false;
    els.landingDeedModal?.classList.add('hidden');
  }

  const pendingBtns = [];
  if (!isLocalMode) {
    state.actionInFlight = true;
    const candidates = new Set();
    if (opts.triggerBtn) candidates.add(opts.triggerBtn);
    els.actionBar?.querySelectorAll('button:not(:disabled)')?.forEach((b) => candidates.add(b));
    els.auctionActions?.querySelectorAll('button:not(:disabled)')?.forEach((b) => candidates.add(b));
    els.deedModalActions?.querySelectorAll('button:not(:disabled)')?.forEach((b) => candidates.add(b));
    for (const b of candidates) {
      b.disabled = true;
      b.classList.add('is-pending');
      pendingBtns.push(b);
    }
  }

  try {
    const res = await netClient.emit(event, payload);
    if (res && res.ok === false) {
      showToast(res.error || 'Thao tác không hợp lệ.');
      if (opts.closeDeedModal) renderAll();
    }
    return res;
  } catch (err) {
    showToast(err.message || 'Lỗi kết nối máy chủ.');
    if (opts.closeDeedModal) renderAll();
    return { ok: false, error: err.message };
  } finally {
    state.actionInFlight = false;
    for (const b of pendingBtns) {
      if (b.isConnected) {
        b.disabled = false;
        b.classList.remove('is-pending');
      }
    }
  }
}

function openBankruptConfirm() {
  document.getElementById('confirm-bankrupt-who').textContent = isShared() ? `${seatName()} phá sản?` : '';
  els.confirmBankruptModal?.classList.remove('hidden');
}

function handleChooseBranch(nextNodeId) {
  sendAction('turn:choose_branch', { nextNodeId });
}

function bindNetClientEvents(client) {
  client.setWaitForPresentation?.(true);
  client.setSpeedMultiplier?.(state.speedMultiplier);
  client.on('turn_event', (ev) => {
    if (ev && !state.seenEventIds.has(ev.id)) {
      state.pendingTurnEvents.push(ev);
    }
  });
  client.on('state_patch', (patch) => enqueueStatePatch(patch));
  client.on('action_error', (err) => showToast(err.message || 'Thao tác bị từ chối.'));
}

/** Chuyển sang bộ máy chạy ngay trong trình duyệt, không cần máy chủ. */
async function useLocalClient() {
  if (netClient instanceof LocalMonopolyClient) return;
  netClient?.clearSession?.();
  netClient?.close?.();
  netClient = new LocalMonopolyClient();
  bindNetClientEvents(netClient);
  await withRetry(() => netClient.connect());
  setConnectionModeUi('local');
}

document.getElementById('btn-shared-play').onclick = async (e) => {
  if (state.quickPlayBusy) return;
  const btn = e.currentTarget;
  state.quickPlayBusy = true;
  btn.disabled = true;
  btn.classList.add('is-pending');
  scene3d?.soundFx?.unlock();
  scene3d?.soundFx?.playWoodTap?.();
  try {
    await useLocalClient();
    const res = await netClient.emit('room:create', {
      name: els.playerNameInput.value.trim() || 'Người chơi 1',
      characterId: characterPicker?.selected,
      extraSeats: Array.from({ length: seatCount - 1 }, (_, i) => ({ name: sharedSaved.names?.[`p${i + 2}`] || `Người chơi ${i + 2}` })),
      options: getRoomOptions()
    });
    if (!res?.ok) return showToast(res?.error || 'Không thể mở bàn chơi chung.');
    await applyFullSync(res);
    if (els.lobbyModeBadge) els.lobbyModeBadge.textContent = '👥 Chơi chung một máy, không cần mạng';
  } catch (err) {
    showToast(err?.message || 'Không thể mở bàn chơi chung.');
  } finally {
    state.quickPlayBusy = false;
    btn.disabled = false;
    btn.classList.remove('is-pending');
  }
};
document.getElementById('btn-shared-back').onclick = () => window.location.reload();

if (els.btnQuickPlay) {
  els.btnQuickPlay.onclick = async () => {
    if (state.quickPlayBusy) return;
    state.quickPlayBusy = true;
    els.btnQuickPlay.disabled = true;
    els.btnQuickPlay.classList.add('is-pending');
    els.btnQuickPlay.textContent = '⏳ Đang vào bàn cục bộ...';
    if (!state.stagePromise) curtain.open(scene3d);
    let started = false;
    scene3d?.soundFx?.unlock();
    scene3d?.soundFx?.playWoodTap?.();
    try {
      // Chơi Ngay (1 người + 1 đến 3 bot) luôn chạy cục bộ ngay trên trình duyệt để đạt 0ms độ trễ
      await useLocalClient();
      const name = els.playerNameInput.value.trim() || 'Thầy Linh';
      const cRes = await netClient.emit('room:create', { name, characterId: characterPicker?.selected, options: getRoomOptions() });
      if (!cRes?.ok) {
        showToast(cRes?.error || 'Không thể tạo phòng nhanh.');
        return;
      }
      await applyFullSync(cRes);
      for (let i = 0; i < botCount; i++) {
        const bRes = await netClient.emit('room:add_bot');
        if (!bRes?.ok) throw new Error(bRes?.error || 'Không thể thêm bot.');
      }
      const sRes = await netClient.emit('game:start');
      started = Boolean(sRes?.ok);
      if (!sRes?.ok) {
        showToast(sRes?.error || 'Không thể bắt đầu ván nhanh.');
      }
    } catch (err) {
      showToast(err?.message || 'Lỗi khi khởi tạo ván chơi nhanh.');
    } finally {
      if (!started && !state.stagePromise) curtain.close(); // không vào được ván thì trả lại sảnh
      state.quickPlayBusy = false;
      els.btnQuickPlay.disabled = false;
      els.btnQuickPlay.classList.remove('is-pending');
      renderBotCount();
    }
  };
}

els.btnCreateRoom.onclick = async () => {
  if (els.btnCreateRoom.disabled) return;
  scene3d?.soundFx?.unlock();
  scene3d?.soundFx?.playWoodTap?.();
  els.btnCreateRoom.disabled = true;
  els.btnCreateRoom.classList.add('is-pending');
  try {
    const name = els.playerNameInput.value.trim() || 'Thầy Linh';
    const res = await netClient.emit('room:create', { name, characterId: characterPicker?.selected, options: getRoomOptions({ online: !isLocalMode }) });
    if (!res.ok) return showToast(res.error);
    await applyFullSync(res);
  } finally {
    els.btnCreateRoom.disabled = false;
    els.btnCreateRoom.classList.remove('is-pending');
  }
};

els.btnJoinRoom.onclick = async () => {
  if (els.btnJoinRoom.disabled) return;
  scene3d?.soundFx?.unlock();
  scene3d?.soundFx?.playWoodTap?.();
  const name = els.playerNameInput.value.trim() || 'Người chơi';
  const roomCode = els.roomCodeInput.value.trim().toUpperCase();
  if (roomCode.length !== 4) return showToast('Vui lòng nhập đủ 4 ký tự mã phòng.');
  els.btnJoinRoom.disabled = true;
  els.btnJoinRoom.classList.add('is-pending');
  try {
    const res = await netClient.emit('room:join', { roomCode, name, characterId: characterPicker?.selected });
    if (!res.ok) return showToast(res.error);
    await applyFullSync(res);
  } finally {
    els.btnJoinRoom.disabled = false;
    els.btnJoinRoom.classList.remove('is-pending');
  }
};

els.btnAddBot.onclick = (e) => sendAction('room:add_bot', {}, { triggerBtn: e.currentTarget });
els.btnStartGame.onclick = (e) => sendAction('game:start', {}, { triggerBtn: e.currentTarget });
els.btnCopyCode.onclick = async () => {
  if (!state.roomCode) return;
  const inviteUrl =
    connectionMode === 'online'
      ? `${window.location.origin}${window.location.pathname}?room=${state.roomCode}`
      : state.roomCode;
  try {
    await navigator.clipboard.writeText(inviteUrl);
    showToast(
      connectionMode === 'online'
        ? `Đã sao chép link mời & mã phòng ${state.roomCode}!`
        : `Đã sao chép mã phòng: ${state.roomCode}`
    );
  } catch {
    showToast(`Mã phòng của bạn: ${state.roomCode}`);
  }
};

document.querySelectorAll('[data-speed]').forEach((btn) => {
  btn.onclick = () => updateSpeedUi(Number(btn.dataset.speed));
});

document.querySelectorAll('[data-cam-mode]').forEach((btn) => {
  btn.onclick = () => {
    const mode = btn.dataset.camMode || 'overview';
    if (els.qaStatusPill) delete els.qaStatusPill.dataset.holdText;
    scene3d?.setCameraMode(mode, true);
    updateCameraModeUi(mode);
    setTimeout(refreshQaSovereigntyStatus, 250);
    setTimeout(refreshQaSovereigntyStatus, 800);
  };
});

els.btnCameraPov?.addEventListener('click', () => {
  const next = state.cameraMode === 'pov' ? 'overview' : 'pov';
  if (els.qaStatusPill) delete els.qaStatusPill.dataset.holdText;
  scene3d?.setCameraMode(next, true);
  updateCameraModeUi(next);
  setTimeout(refreshQaSovereigntyStatus, 250);
  setTimeout(refreshQaSovereigntyStatus, 800);
});

els.btnSettings?.addEventListener('click', () => {
  state.settingsOpen = !state.settingsOpen;
  els.settingsPopover?.classList.toggle('hidden', !state.settingsOpen);
});
els.btnCloseSettings?.addEventListener('click', () => {
  state.settingsOpen = false;
  els.settingsPopover?.classList.add('hidden');
});

els.btnFullscreen?.addEventListener('click', () => {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen?.().catch(() => {});
  } else {
    document.exitFullscreen?.().catch(() => {});
  }
});

els.btnCloseDrawer?.addEventListener('click', () => {
  state.drawerPlayerId = null;
  els.leftAssetDrawer?.classList.add('hidden');
  if (state.patch) renderPlayersDock(state.patch);
});

els.btnToggleLog?.addEventListener('click', () => {
  state.logDrawerOpen = !state.logDrawerOpen;
  els.eventLogDrawer?.classList.toggle('hidden', !state.logDrawerOpen);
});
els.btnCloseLog?.addEventListener('click', () => {
  state.logDrawerOpen = false;
  els.eventLogDrawer?.classList.add('hidden');
});

els.btnDeclareBankrupt?.addEventListener('click', () => {
  state.settingsOpen = false;
  els.settingsPopover?.classList.add('hidden');
  openBankruptConfirm();
});
els.btnConfirmBankruptNo?.addEventListener('click', () => {
  els.confirmBankruptModal?.classList.add('hidden');
});
els.btnConfirmBankruptYes?.addEventListener('click', async () => {
  els.confirmBankruptModal?.classList.add('hidden');
  await sendAction('turn:declare_bankruptcy');
});

els.btnTime?.addEventListener('click', () => {
  state.timeIdx = (state.timeIdx + 1) % TIME_MODES.length;
  const tm = TIME_MODES[state.timeIdx];
  scene3d?.setTimeOverride(tm.key);
  els.btnTime.textContent = tm.label;
});

if (els.btnSound) els.btnSound.innerHTML = SOUND_ICONS.on;
els.btnAlmanac?.addEventListener('click', () => toggleAlmanac());
document.getElementById('btn-close-almanac')?.addEventListener('click', () => toggleAlmanac(false));
els.btnViewTools?.addEventListener('click', () => toggleViewTools());
els.btnWeather?.addEventListener('click', () => {
  state.weatherOn = state.weatherOn === false;
  scene3d?.weatherRig?.setEnabled(state.weatherOn);
  els.btnWeather.classList.toggle('is-on', state.weatherOn);
  els.btnWeather.textContent = `🌦️ Thời tiết trên bản đồ: ${state.weatherOn ? 'BẬT' : 'TẮT'}`;
});
// Chạm ra ngoài thì đóng các bảng nổi
els.viewport?.addEventListener('pointerdown', () => {
  toggleAlmanac(false);
  toggleViewTools(false);
});

els.btnSound?.addEventListener('click', () => {
  state.soundEnabled = !state.soundEnabled;
  scene3d?.soundFx?.setEnabled(state.soundEnabled);
  els.btnSound.innerHTML = state.soundEnabled ? SOUND_ICONS.on : SOUND_ICONS.off;
});

const btnMusic = document.getElementById('btn-music');
function paintMusicButton() {
  const on = scene3d?.soundFx?.bank?.musicOn !== false;
  btnMusic?.classList.toggle('is-on', on);
  if (btnMusic) btnMusic.textContent = `🎵 Nhạc nền: ${on ? 'BẬT' : 'TẮT'}`;
}
btnMusic?.addEventListener('click', () => {
  const fx = scene3d?.soundFx;
  if (!fx) return;
  fx.unlock();
  fx.bank.setMusicOn(!fx.bank.musicOn);
  paintMusicButton();
});

const toggleUiTheme = () => {
  applyUiTheme(state.uiTheme === 'light' ? 'dark' : 'light');
};
els.btnTheme?.addEventListener('click', toggleUiTheme);
els.btnThemeLobby?.addEventListener('click', toggleUiTheme);

els.btnSpectate?.addEventListener('click', () => {
  state.spectateOthers = !state.spectateOthers;
  scene3d?.setSpectateOthers(state.spectateOthers);
  els.btnSpectate.textContent = state.spectateOthers ? '👁️ Theo dõi Bot/Đối thủ: BẬT' : '👁️ Theo dõi Bot/Đối thủ: TẮT';
  els.btnSpectate.classList.toggle('is-on', state.spectateOthers);
});

els.btnDrumZoom?.addEventListener('click', () => {
  const next = !(scene3d?.autoZoomDrum ?? true);
  scene3d?.setAutoZoomDrum(next);
  els.btnDrumZoom.textContent = next ? '🎯 Phóng to vòng quay: BẬT' : '🎯 Phóng to vòng quay: TẮT';
  els.btnDrumZoom.classList.toggle('is-on', next);
});

els.btnCloseLightbox?.addEventListener('click', () => els.cardLightbox.classList.add('hidden'));
els.cardLightbox?.addEventListener('click', (e) => {
  if (e.target === els.cardLightbox) els.cardLightbox.classList.add('hidden');
});

els.btnOpenLogSettings?.addEventListener('click', () => {
  state.settingsOpen = false;
  els.settingsPopover?.classList.add('hidden');
  state.logDrawerOpen = true;
  els.eventLogDrawer?.classList.remove('hidden');
});

els.btnOpenCredits?.addEventListener('click', () => {
  state.settingsOpen = false;
  els.settingsPopover?.classList.add('hidden');
  openCreditsModal();
});
els.btnOpenCreditsLobby?.addEventListener('click', () => openCreditsModal());
els.btnCloseCredits?.addEventListener('click', () => els.creditsModal?.classList.add('hidden'));
els.creditsModal?.addEventListener('click', (e) => {
  if (e.target === els.creditsModal) els.creditsModal.classList.add('hidden');
});

/* Cách chơi và luật chơi: chỉ hiện khi bấm, mở được từ sảnh và giữa ván */
const guideModal = document.getElementById('guide-modal');
let guideOpener = null;

function openGuide(opener) {
  guideOpener = opener;
  guideModal.classList.remove('hidden');
  const body = document.getElementById('guide-body');
  body.scrollTop = 0;
  body.focus({ preventScroll: true });
}

function closeGuide() {
  guideModal.classList.add('hidden');
  guideOpener?.focus({ preventScroll: true });
}

document.getElementById('btn-open-guide-lobby')?.addEventListener('click', (e) => openGuide(e.currentTarget));
document.getElementById('btn-open-guide')?.addEventListener('click', () => {
  state.settingsOpen = false;
  els.settingsPopover?.classList.add('hidden');
  openGuide(els.btnSettings);
});
document.getElementById('btn-close-guide')?.addEventListener('click', closeGuide);
guideModal?.addEventListener('click', (e) => {
  if (e.target === guideModal) closeGuide();
});

document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  if (guideModal && !guideModal.classList.contains('hidden')) {
    closeGuide();
    return;
  }
  if (els.cardLightbox && !els.cardLightbox.classList.contains('hidden')) {
    els.cardLightbox.classList.add('hidden');
    return;
  }
  if (els.creditsModal && !els.creditsModal.classList.contains('hidden')) {
    els.creditsModal.classList.add('hidden');
    return;
  }
  if (els.confirmBankruptModal && !els.confirmBankruptModal.classList.contains('hidden')) {
    els.confirmBankruptModal.classList.add('hidden');
    return;
  }
  if (els.landingDeedModal && !els.landingDeedModal.classList.contains('hidden')) {
    const p = state.patch;
    const isPaymentDueMe = Boolean(
      p?.phase === 'PAYMENT_DUE' && p?.pendingPayment?.playerId === state.playerId && state.animStage === 'idle'
    );
    if (!isPaymentDueMe) {
      state.deedModalManual = false;
      state.deedModalNodeId = null;
      els.landingDeedModal.classList.add('hidden');
    }
    return;
  }
  if (state.settingsOpen) {
    state.settingsOpen = false;
    els.settingsPopover?.classList.add('hidden');
    return;
  }
  if (state.drawerPlayerId) {
    state.drawerPlayerId = null;
    els.leftAssetDrawer?.classList.add('hidden');
    if (state.patch) renderPlayersDock(state.patch);
    return;
  }
  if (state.logDrawerOpen) {
    state.logDrawerOpen = false;
    els.eventLogDrawer?.classList.add('hidden');
  }
});

const syncViewportResponsiveUi = () => {
  scene3d?.onResize();
  if (scene3d?._lastInsetShown !== undefined) {
    updateSovereigntyInsetUi({ showInset: scene3d._lastInsetShown });
  }
};
window.addEventListener('resize', syncViewportResponsiveUi);
window.addEventListener('orientationchange', () => setTimeout(syncViewportResponsiveUi, 180));

els.btnSovereigntyLearn?.addEventListener('click', () => {
  openDeedModalForNode('da_nang', 'learn', 'hoang_sa');
});
/** Điện thoại dọc: mở hoặc thu khung Biển Đông (màn khác luôn hiện đủ, xem ui.css). */
function toggleSovereigntyInset(open) {
  els.sovereigntyInset?.classList.toggle('is-open', open);
  els.btnSovereigntyExpand?.setAttribute('aria-expanded', String(open));
  (open ? els.btnSovereigntyCollapse : els.btnSovereigntyExpand)?.focus({ preventScroll: true });
}
els.btnSovereigntyExpand?.addEventListener('click', () => toggleSovereigntyInset(true));
els.btnSovereigntyCollapse?.addEventListener('click', () => toggleSovereigntyInset(false));
els.sovereigntyInset?.querySelector('.sovereignty-inset-map svg')?.addEventListener('click', () => toggleSovereigntyInset(false));
els.sovereigntyInset?.querySelectorAll('[data-inset-arch]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const archId = btn.dataset.insetArch;
    const nodeId = archId === 'truong_sa' ? 'khanh_hoa' : 'da_nang';
    openDeedModalForNode(nodeId, 'learn', archId);
  });
});

els.btnQuality?.addEventListener('click', () => {
  state.qualityIdx = (state.qualityIdx + 1) % QUALITY_LEVELS.length;
  const q = QUALITY_LEVELS[state.qualityIdx];
  scene3d?.setQuality(q.key);
  els.btnQuality.textContent = `⚙️ ${q.label}`;
});

els.btnLobbyReopen?.addEventListener('click', () => {
  netClient.clearSession();
  window.location.reload();
});
els.btnPlayAgain?.addEventListener('click', () => {
  netClient.clearSession();
  window.location.reload();
});

async function bootstrap() {
  retryImages();
  let savedTheme = 'dark';
  try {
    savedTheme = localStorage.getItem(UI_THEME_KEY) || 'dark';
  } catch {
    savedTheme = 'dark';
  }
  applyUiTheme(savedTheme);
  updateSpeedUi(1.0);
  updateCameraModeUi('overview');

  try {
    await Promise.race([
      document.fonts?.ready || Promise.resolve(),
      new Promise((resolve) => setTimeout(resolve, 900))
    ]);
  } catch {
    // ignore font timeout
  }

  let preset = null;
  try {
    // Thiếu một tệp thì phần còn lại vẫn dùng được
    const read = (url) => fetchBody(url, 'json').catch(() => null);
    const [presetData, brand, licenses, objectives] = await Promise.all([
      read('./art/preset.json?v=60'),
      read('./data/brand.json?v=58'),
      read('./data/asset_licenses.json?v=63'),
      read('./data/learning_objectives.json?v=62')
    ]);
    if (presetData) {
      preset = presetData;
      if (preset.palette?.players?.length) PLAYER_COLORS = preset.palette.players;
      if (preset.currency?.multiplier) CURRENCY_MULT = preset.currency.multiplier;
    }
    if (brand) applyBrandDataUi(brand);
    if (licenses) state.assetLicenses = licenses;
    if (objectives) state.learningObjectives = objectives;
  } catch {
    preset = null;
  }

  scene3d = new MonopolyLivingScene(els.viewport, {
    preset: preset || undefined,
    brand: BRAND_INFO,
    getLocalPlayerId: () => state.playerId,
    onBranchPick: (nextNodeId) => handleChooseBranch(nextNodeId),
    onNodeInspect: (nodeId) => openDeedModalForNode(nodeId),
    onPlaymatCardClick: (nodeId) => openDeedModalForNode(nodeId),
    onPlaymatMoneyClick: (playerId, denom, count) => {
      const pl = state.patch?.players?.find((x) => x.id === playerId);
      if (pl) {
        showToast(`🪙 ${pl.name}: tổng ${fmtMoney(pl.money)}${denom ? ` · xu ${denom} × ${count}` : ''}`);
      }
    },
    onPlaymatHeldClick: (playerId, label) => {
      const pl = state.patch?.players?.find((x) => x.id === playerId);
      showToast(`🎴 Thẻ giữ tay (${pl?.name || ''}): ${label}`);
    },
    onDiceBanner: (dice) => showDiceBanner(dice),
    onFloatingText: (worldPos, txt, kind) => spawnFloatingDom(worldPos, txt, kind),
    onMoneyFloat: (worldPos, deltaAmt) => {
      const sign = deltaAmt > 0 ? '+' : '-';
      const txt = `🪙 ${sign}${fmtMoney(Math.abs(deltaAmt))}`;
      spawnFloatingDom(worldPos, txt, deltaAmt > 0 ? 'gain' : 'loss');
    },
    onSovereigntyStatus: (status) => updateSovereigntyInsetUi(status),
    onAlmanac: (info) => renderAlmanac(info)
  });
  scene3d.setCameraMode('overview', true);
  window.__monopolyScene = scene3d;
  if (window.ResizeObserver) {
    const ro = new ResizeObserver(() => syncUiInsets());
    [els.actionBar, els.playersDock].forEach((el) => el && ro.observe(el));
  }
  window.addEventListener('resize', () => syncUiInsets());

  const urlParams = new URLSearchParams(window.location.search);
  const prefillRoom = (urlParams.get('room') || '').trim().toUpperCase();
  if (prefillRoom && els.roomCodeInput) {
    els.roomCodeInput.value = prefillRoom.slice(0, 4);
  }
  const initCam = urlParams.get('cam');
  if (initCam) {
    scene3d.setDebugCameraView(initCam);
  }
  if (urlParams.get('qa') === '1' && els.qaCameraBar) {
    els.qaCameraBar.classList.remove('hidden');
    els.qaCameraBar.style.display = 'flex';
    const syncQaPill = () => {
      if (els.qaStatusPill) delete els.qaStatusPill.dataset.holdText;
      refreshQaSovereigntyStatus();
    };
    const camBtns = Array.from(els.qaCameraBar.querySelectorAll('[data-qa-cam]'));
    camBtns.forEach((btn) => {
      btn.onclick = () => {
        const camName = btn.dataset.qaCam;
        scene3d.setDebugCameraView(camName);
        camBtns.forEach((b) => b.classList.toggle('is-on', b === btn));
        setTimeout(syncQaPill, 200);
      };
    });
    if (els.btnQaSpread) {
      els.btnQaSpread.onclick = () => {
        const allIds = Array.from(scene3d.provinceDiorama.keys());
        const stats = scene3d.previewOwnedProvincesForQa(allIds);
        if (els.qaStatusPill) {
          els.qaStatusPill.dataset.holdText = '1';
          els.qaStatusPill.textContent = `Tách ${stats.count} tỉnh · gap=${stats.minTrueGap ?? stats.minLiftDist} · overlaps=${stats.overlaps ?? 0} · scale ${stats.minScale ?? 1.1}–${stats.maxScale ?? 1.28}×`;
        }
      };
    }
    if (els.btnQaDanang) {
      els.btnQaDanang.onclick = () => {
        openDeedModalForNode('da_nang', 'learn', 'hoang_sa');
      };
    }
    if (els.btnQaToggleHud) {
      let qaHudHidden = false;
      els.btnQaToggleHud.onclick = () => {
        qaHudHidden = !qaHudHidden;
        document.querySelectorAll('.hud-top, .left-column, .left-asset-drawer, .ticker-dock, .hud-bottom').forEach((el) => {
          el.classList.toggle('hidden', qaHudHidden);
        });
        els.btnQaToggleHud.textContent = qaHudHidden ? '👁️ Hiện HUD' : '👁️ Ẩn HUD';
        els.btnQaToggleHud.classList.toggle('is-on', qaHudHidden);
      };
    }
  }

  const forceMode = urlParams.get('mode');
  const customWsUrl = urlParams.get('ws');
  const isGithubPagesHost = window.location.hostname.endsWith('github.io');
  const isLocalHost = ['localhost', '127.0.0.1', ''].includes(window.location.hostname);
  const preferLocal = forceMode === 'local' || (isGithubPagesHost && !customWsUrl);

  const tryRestoreSession = async () => {
    const saved = netClient.loadSession();
    if (saved && saved.roomCode && saved.reconnectToken) {
      const rec = await netClient.emit('room:reconnect', {
        roomCode: saved.roomCode,
        reconnectToken: saved.reconnectToken
      });
      if (rec?.ok) {
        await applyFullSync(rec);
        return true;
      }
      netClient.clearSession();
    }
    return false;
  };

  if (preferLocal) {
    netClient = new LocalMonopolyClient();
    bindNetClientEvents(netClient);
    try {
      await withRetry(() => netClient.connect());
      setConnectionModeUi('local');
    } catch {
      showToast('Không thể khởi tạo dữ liệu bàn cờ cục bộ.');
    }
  } else if (!customWsUrl && forceMode !== 'ws' && (forceMode === 'online' || !isLocalHost)) {
    const apiClient = new OnlineApiMonopolyClient();
    try {
      await apiClient.connect(5000);
      netClient = apiClient;
      bindNetClientEvents(netClient);
      setConnectionModeUi('online');
      if (await tryRestoreSession()) return;
    } catch {
      netClient = new LocalMonopolyClient();
      bindNetClientEvents(netClient);
      try {
        await withRetry(() => netClient.connect());
        setConnectionModeUi('local');
        showToast('Chưa thấy máy chủ Online — đã chuyển sang chế độ chơi 1 Người + Bot AI.');
      } catch {
        showToast('Không thể kết nối máy chủ hoặc tải dữ liệu cục bộ.');
      }
    }
  } else {
    netClient = new MonopolyWsClient();
    bindNetClientEvents(netClient);
    const isRemoteWs = Boolean(customWsUrl) || !isLocalHost;
    try {
      if (isRemoteWs) {
        if (els.lobbyModeBadge) {
          els.lobbyModeBadge.className = 'mode-badge';
          els.lobbyModeBadge.textContent = '⏳ Đang đánh thức máy chủ online (có thể mất 20–40s)...';
        }
        try {
          await netClient.connect(customWsUrl || null, 20000);
        } catch {
          if (els.lobbyModeBadge) {
            els.lobbyModeBadge.textContent = '⏳ Máy chủ online đang khởi động, đang thử lại kết nối...';
          }
          await netClient.connect(customWsUrl || null, 20000);
        }
      } else {
        await netClient.connect(customWsUrl || null, 3500);
      }
      setConnectionModeUi('ws');
      if (await tryRestoreSession()) return;
    } catch {
      if (forceMode === 'ws') {
        setConnectionModeUi('ws');
        showToast('Không thể kết nối WebSocket tới máy chủ.');
      } else {
        netClient = new LocalMonopolyClient();
        bindNetClientEvents(netClient);
        try {
          await withRetry(() => netClient.connect());
          setConnectionModeUi('local');
          showToast('Chưa thấy máy chủ WebSocket — đã chuyển sang chế độ chơi 1 Người + Bot AI.');
        } catch {
          showToast('Không thể kết nối máy chủ hoặc tải dữ liệu cục bộ.');
        }
      }
    }
  }

  scene3d._loadTerrainGlb().catch(() => {
    // fallback box handled inside scene3d
  });

  if (urlParams.get('qa') === 'pilot1' && netClient?.emit) {
    try {
      state.qaPilotMode = true;
      const cRes = await netClient.emit('room:create', { name: 'QA Pilot' });
      if (cRes?.ok) {
        await applyFullSync(cRes);
        els.lobbyModal?.classList.add('hidden');
        els.turnOrderModal?.classList.add('hidden');
        const lvParam = Number(urlParams.get('s'));
        const overrides = lvParam === 1
          ? { ha_noi: 1, da_nang: 2, tp_hcm: 1 }
          : lvParam === 2
            ? { ha_noi: 2, da_nang: 2, tp_hcm: 2 }
            : { ha_noi: 3, da_nang: 3, tp_hcm: 3 };
        scene3d?.showcaseBatch1Pilot?.(overrides);
        if (urlParams.get('cam') === 'top') {
          scene3d?.setCameraMode?.('topdown');
        }
      }
    } catch {
      // ignore QA auto-showcase errors
    }
  }
}

bootstrap();
