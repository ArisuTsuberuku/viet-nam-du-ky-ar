/** main.js — Trang thử AR cho bàn in: xin camera, nhận mốc, vẽ công trình lên từng ô.
 *  Hình camera chỉ nằm trong bộ nhớ của trình duyệt, không gửi và không lưu ở đâu. */
import { estimateBoardPose, PoseFilter } from './boardPose.js';
import { BoardScene } from './boardScene.js';

const BASE = new URL('../', import.meta.url);
const $ = (id) => document.getElementById(id);
const getJson = async (p) => (await fetch(new URL(p, BASE))).json();
const params = new URLSearchParams(location.search);

const [brand, board, spec, manifest, lore, characters, preset] = await Promise.all(['data/brand.json', 'data/board_graph.json', 'data/ar_board_spec.json', 'data/landmark_models_manifest.json', 'data/landmarks_lore.json', 'data/characters.json', 'art/preset.json'].map(getJson));
document.title = `${brand.arName} · quét bàn cờ`;
$('brand').textContent = brand.arName;

const view = new BoardScene($('view'), { board, spec, manifest });
const players = view.addPlayers(characters, preset.palette.players);
const video = $('camera');
const filter = new PoseFilter();
const LOST_MS = 1000;
const state = { moving: false, mode: 'start', pose: null, seenAt: 0, busy: false, focal: null, detectMs: 0, markers: 0, frames: 0, fps: 0, startedAt: 0, firstSeen: null, wide: 960, paused: false };

/* ---------- Cài đặt: bật tắt từng phần cho hợp với bàn chơi thật ---------- */
const SET_KEY = 'vndk-ar-cai-dat';
const setting = { models: true, drum: true, players: true, info: true };
try { Object.assign(setting, JSON.parse(localStorage.getItem(SET_KEY)) || {}); } catch { /* Trình duyệt chặn bộ nhớ thì dùng mặc định */ }
for (const input of document.querySelectorAll('[data-set]')) {
  input.checked = setting[input.dataset.set];
  input.onchange = () => {
    setting[input.dataset.set] = input.checked;
    try { localStorage.setItem(SET_KEY, JSON.stringify(setting)); } catch { /* không lưu được cũng không sao */ }
    applySettings();
  };
}
function applySettings() {
  view.setVisible(setting);
  $('settings-count').hidden = !setting.players;
  $('panel-put').hidden = !setting.players;
  if (!setting.info) $('panel').hidden = true;
  showTurn();
}
function openOnly(id) { for (const p of ['panel', 'steps', 'settings']) $(p).hidden = p !== id; $('open-settings').setAttribute('aria-expanded', String(id === 'settings')); if (id !== 'panel') view.focusId = null; }
$('open-settings').onclick = () => openOnly($('settings').hidden ? 'settings' : null);
$('settings-close').onclick = $('steps-close').onclick = () => openOnly(null);

/* ---------- Người chơi ---------- */
function choosePlayers(count, from) {
  players.setCount(count, from);
  for (const box of document.querySelectorAll('.player-count')) box.replaceChildren(...[1, 2, 3, 4].map((n) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = n;
    b.setAttribute('aria-pressed', String(n === count));
    b.setAttribute('aria-label', `${n} người chơi`);
    b.onclick = () => { if (!state.moving) choosePlayers(n); };
    return b;
  }));
  showTurn();
}
function showTurn() {
  const who = players.current?.name;
  $('spin').hidden = !setting.drum && !setting.players;
  $('spin').textContent = !setting.players ? 'Quay trống' : setting.drum ? `${who} quay` : `${who} đi`;
}
const saved = players.constructor.saved();
choosePlayers(saved?.at?.length || 2, saved);
applySettings();

/* ---------- Mở đầu ---------- */
const inApp = /Zalo|FBAN|FBAV|FB_IAB|Messenger|Instagram|Line\/|TikTok|musical_ly/i.test(navigator.userAgent);
$('inapp').hidden = !inApp;
$('copy-link').onclick = async () => {
  try { await navigator.clipboard.writeText(location.href); $('copy-link').textContent = 'Đã chép'; } catch { prompt('Chép địa chỉ này:', location.href); }
};
const printed = params.get('b');
if (printed && printed !== spec.printVersion) {
  $('version-note').hidden = false;
  $('version-note').textContent = `Bàn in của bạn là bản ${printed}, còn trang này làm cho bản ${spec.printVersion}. Công trình có thể nằm lệch ô, hãy in lại bàn mới.`;
}
$('open-camera').onclick = () => openCamera();
$('open-3d').onclick = () => enter('3d');

const CAMERA_ERROR = {
  NotAllowedError: 'Trình duyệt chưa được phép dùng camera. Mở phần cài đặt của trang này, cho phép Camera rồi bấm lại.',
  NotFoundError: 'Máy này không có camera. Bạn vẫn xem được bàn 3D.',
  NotReadableError: 'Ứng dụng khác đang dùng camera. Đóng ứng dụng đó rồi bấm lại.'
};

async function openCamera() {
  const btn = $('open-camera');
  btn.disabled = true;
  try {
    if (!navigator.mediaDevices?.getUserMedia) throw Object.assign(new Error(), { name: 'Unsupported' });
    const stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } } });
    const [track] = stream.getVideoTracks();
    track.applyConstraints({ advanced: [{ focusMode: 'continuous' }] }).catch(() => {});
    track.addEventListener('ended', () => { stopCamera(); enter('3d'); say('Camera đã tắt.'); });
    video.srcObject = stream;
    await video.play();
    startWorker();
    enter('ar');
  } catch (e) {
    $('version-note').hidden = false;
    $('version-note').textContent = CAMERA_ERROR[e.name] || 'Trình duyệt này không mở được camera trên trang web. Hãy mở bằng Chrome hoặc Safari bản mới.';
  } finally { btn.disabled = false; }
}
function stopCamera() { video.srcObject?.getTracks().forEach((t) => t.stop()); video.srcObject = null; }

function enter(mode) {
  state.mode = mode;
  $('start').hidden = true;
  $('hud').hidden = false;
  video.hidden = mode !== 'ar';
  $('switch').textContent = mode === 'ar' ? 'Bàn 3D' : 'Mở camera';
  state.pose = null;
  state.seenAt = 0;
  state.startedAt = performance.now();
  state.firstSeen = null;
  setFallback(mode !== 'ar');
  say(mode === 'ar' ? 'Đưa bàn in vào khung hình' : 'Kéo để xoay, chạm một ô để xem');
  if (mode === '3d') { setTimeout(() => state.mode === '3d' && say(''), 5000); if (video.srcObject) stopCamera(); }
}
$('switch').onclick = () => (state.mode === 'ar' ? enter('3d') : openCamera());

/** Khi mất dấu bàn quá một giây: tự hiện bàn 3D để vẫn xem tiếp được. */
function setFallback(on) {
  if (state.fallback === on) return;
  state.fallback = on;
  view.setMode(on ? '3d' : 'ar');
  if (on) view.resize();
}
let said = '';
let holdUntil = 0; // Lời báo kết quả được giữ một lúc, không bị câu nhắc camera đè mất
function announce(t, ms = 5000) { holdUntil = 0; say(t); holdUntil = performance.now() + ms; setTimeout(() => said === t && say(''), ms); }
function say(t) { if (performance.now() < holdUntil) return; if (t !== said) { said = t; $('status').textContent = t; } }

/* ---------- Nhận mốc ở luồng riêng ---------- */
let worker = null;
const grab = document.createElement('canvas');
const gg = grab.getContext('2d', { willReadFrequently: true });
function startWorker() {
  if (worker) return;
  worker = new Worker(new URL('./markerWorker.js', import.meta.url));
  worker.onmessage = ({ data }) => {
    if (data.type !== 'markers') return;
    state.busy = false;
    state.detectMs += (data.ms - state.detectMs) * 0.2;
    state.markers = data.markers.length;
    if (state.mode !== 'ar') return;
    // Thấy ít mốc thì lần sau dò trên ảnh nét hơn, thấy đủ thì quay về cỡ nhỏ cho nhanh
    state.wide = data.markers.length < 3 ? 1280 : 960;
    onMarkers(data);
  };
  worker.onerror = () => { state.busy = false; say('Trình duyệt này chưa nhận được mốc trên bàn. Bạn vẫn xem được bàn 3D.'); setFallback(true); };
  worker.postMessage({ type: 'setup', markers: spec.markers });
}

function sendFrame() {
  if (state.busy || video.readyState < 2 || !video.videoWidth) return;
  const long = Math.max(video.videoWidth, video.videoHeight);
  const k = Math.min(1, state.wide / long);
  const w = Math.round(video.videoWidth * k);
  const h = Math.round(video.videoHeight * k);
  if (grab.width !== w || grab.height !== h) { grab.width = w; grab.height = h; }
  gg.drawImage(video, 0, 0, w, h);
  const { data } = gg.getImageData(0, 0, w, h);
  state.busy = true;
  worker.postMessage({ type: 'frame', width: w, height: h, buffer: data.buffer }, [data.buffer]);
}

function onMarkers({ markers, width, height }) {
  const long = Math.max(width, height);
  const raw = estimateBoardPose(markers, spec.markers.items, { width, height, focal: state.focal && state.focal * long });
  if (!raw) return;
  if (raw.focalEstimate) { // Tiêu cự camera ước lượng dần qua nhiều khung hình
    const f = raw.focalEstimate / long;
    state.focal = state.focal ? state.focal + (f - state.focal) * 0.06 : 0.5 * f + 0.5 * 0.85;
  }
  const now = performance.now();
  if (now - state.seenAt > LOST_MS) filter.reset();
  state.seenAt = now;
  state.firstSeen ??= now - state.startedAt;
  state.pose = { ...filter.push(raw, now), K: raw.K, width, height };
}

/** Đổi tiêu cự, tâm ảnh từ khung dò sang khung nhìn (video phủ kín màn hình, cắt bớt mép). */
function viewIntrinsics(p) {
  const w = window.innerWidth;
  const h = window.innerHeight;
  const s = Math.max(w / p.width, h / p.height);
  return { f: p.K.f * s, cx: p.K.cx * s + (w - p.width * s) / 2, cy: p.K.cy * s + (h - p.height * s) / 2 };
}

/* ---------- Vòng vẽ ---------- */
let around = 0;
let fpsAt = performance.now();
function loop(now) {
  requestAnimationFrame(loop);
  if (document.hidden) return;
  if (state.mode === 'ar') {
    sendFrame();
    const age = now - state.seenAt;
    if (state.pose && age < LOST_MS) {
      setFallback(false);
      view.root.visible = true;
      view.setPose(state.pose, viewIntrinsics(state.pose));
      say('');
    } else {
      view.root.visible = state.fallback;
      if (now - state.startedAt > 1500 || state.firstSeen != null) { setFallback(true); view.root.visible = true; }
      say(state.firstSeen == null ? 'Đưa bàn in vào khung hình, thấy ít nhất hai ô vuông đen trắng' : 'Mất dấu bàn in. Đưa hai ô vuông đen trắng vào khung hình');
    }
  }
  if (now - around > 120 && state.mode !== 'start') { around = now; loadAround(); }
  view.render(now);
  state.frames++;
  if (now - fpsAt > 1000) { state.fps = Math.round((state.frames * 1000) / (now - fpsAt)); state.frames = 0; fpsAt = now; liveMeasure(); easeLoad(); }
}

/** Máy vẽ chậm nhiều giây liền thì hạ độ nét hình 3D một nấc, giữ camera và nhân vật mượt. */
let slowFor = 0;
function easeLoad() {
  if (state.mode === 'start' || view.pending) return;
  slowFor = state.fps < 22 ? slowFor + 1 : 0;
  const now = view.renderer.getPixelRatio();
  if (slowFor >= 3 && now > 1) { view.renderer.setPixelRatio(Math.max(1, now - 0.5)); view.resize(); slowFor = 0; }
}

/** Tải dần công trình cho đủ mọi ô, ô gần tâm màn hình trước, tối đa bốn tệp cùng lúc. */
function loadAround() {
  if (!setting.models || view.pending >= 4 || view.slots.size >= board.nodes.length) return;
  const c = centerOnBoard();
  const next = view.nearest(c.x, c.z, board.nodes.length).find((q) => !view.slots.has(q.id));
  if (next) view.show(next, 3);
}
function centerOnBoard() {
  if (!view.fallback && state.mode === 'ar' && state.pose && !state.fallback) {
    const { R, t } = state.pose;
    // Giao của trục nhìn với mặt bàn
    const o = [0, 1, 2].map((i) => -(R[i] * t[0] + R[3 + i] * t[1] + R[6 + i] * t[2]));
    const d = [R[6], R[7], R[8]];
    const k = -o[2] / d[2];
    return { x: o[0] + d[0] * k, z: o[1] + d[1] * k };
  }
  const p = view.camera.position;
  return { x: p.x * 0.5, z: p.z * 0.5 };
}

/* ---------- Chạm ô ---------- */
let down = null;
$('view').addEventListener('pointerdown', (e) => { down = [e.clientX, e.clientY]; });
$('view').addEventListener('pointerup', (e) => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 10) return;
  const node = view.pick(e.clientX, e.clientY);
  if (node && setting.info) openPanel(node);
});
const KIND = { airport: 'Sân bay', extreme_point: 'Điểm cực của Tổ quốc', chance: 'Rút thẻ Hành Trình', chest: 'Rút thẻ Lễ Hội', tax: 'Ô thuế', go: 'Ô xuất phát', jail: 'Ô góc', parking: 'Ô góc', go_to_jail: 'Ô góc' };
function openPanel(node, stage = 3) {
  const isP = node.type === 'province';
  const c = isP && board.meta.clusters[node.cluster];
  view.focusId = node.id;
  if (setting.models) view.show(node, isP ? stage : 3);
  openOnly('panel');
  $('panel-put').textContent = `Đặt ${players.current.name} vào ô này`;
  $('panel-kind').textContent = isP ? c.name : KIND[node.type];
  $('panel-name').textContent = node.name;
  $('panel-tabs').replaceChildren(...(isP ? [1, 2, 3].map((i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = `Bậc ${i}`;
    b.setAttribute('aria-pressed', String(i === stage));
    b.onclick = () => openPanel(node, i);
    return b;
  }) : []));
  const unit = board.meta.currency.shortUnit;
  const l = isP ? lore.provinces[node.id]?.[stage - 1] : null;
  const s = isP ? node.stages[stage - 1] : null;
  $('panel-title').textContent = l?.name || s?.title || '';
  $('panel-title').hidden = !isP;
  $('panel-text').textContent = l?.summary || s?.desc || node.desc || '';
  $('panel-fact').textContent = l?.fact || '';
  $('panel-price').textContent = isP ? `Giá đất ${node.price} ${unit}. Xây bậc này ${s.upgradeCost} ${unit}, thu ${s.toll} ${unit}.` : node.price ? `Giá mua ${node.price} ${unit}` : '';
}
$('panel-put').onclick = async () => {
  const node = board.nodes.find((n) => n.id === view.focusId);
  openOnly(null);
  if (!node || state.moving) return;
  busy(true);
  await players.put(players.current, node.boardIndex);
  busy(false);
};
$('panel-close').onclick = () => openOnly(null);

/* ---------- Trống quay số bước, rồi nhân vật đi ---------- */
const { segments, doubleSlots } = board.meta.dice;
function busy(on) { state.moving = on; $('spin').disabled = on; }
$('spin').onclick = async () => {
  if (!setting.drum) { askSteps(); return; }
  openOnly(null);
  const pickOne = crypto.getRandomValues(new Uint32Array(1))[0] % segments.length;
  const again = doubleSlots.includes(pickOne);
  busy(true);
  $('spin-result').hidden = true;
  await view.spinDrum(pickOne, again);
  const strong = document.createElement('b');
  strong.textContent = segments[pickOne];
  $('spin-result').replaceChildren(strong, again ? 'bước, được quay thêm' : 'bước');
  $('spin-result').hidden = false;
  setTimeout(() => { $('spin-result').hidden = true; }, setting.players ? 1800 : 3200);
  if (setting.players) await move(segments[pickOne], again);
  busy(false);
};

/** Bàn quay tắt: người chơi quay ngoài đời rồi bấm số. Hai múi có sao được quay thêm nên tách thành nút riêng. */
function askSteps() {
  $('steps-title').textContent = `${players.current.name} đi mấy bước?`;
  const plain = [...new Set(segments.filter((_, i) => !doubleSlots.includes(i)))].map((v) => [v, false]);
  const star = doubleSlots.map((i) => [segments[i], true]);
  $('steps-list').replaceChildren(...[...plain, ...star].sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(([v, again]) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = again ? `${v} có sao` : v;
    b.onclick = async () => { openOnly(null); if (state.moving) return; busy(true); await move(v, again); busy(false); };
    return b;
  }));
  openOnly('steps');
}

async function move(steps, again) {
  const who = players.current;
  announce(`${who.name} đi ${steps} bước`, 60000);
  const node = await players.walk(who, steps);
  if (!again) players.next();
  announce(`${who.name} tới ${node.name}${again ? ', được quay thêm' : ''}`);
  showTurn();
}

/* ---------- Đo kiểm cho học sinh: thêm ?do=1 vào địa chỉ ---------- */
const measuring = params.get('do') === '1';
const rows = [];
$('measure').hidden = !measuring;
const distanceCm = () => { const p = state.pose; if (!p) return null; const { R, t } = p; const o = [0, 1, 2].map((i) => R[i] * t[0] + R[3 + i] * t[1] + R[6 + i] * t[2]); return (Math.hypot(...o) * spec.sheets[$('measure-size').value].mmPerUnit) / 10; };
function liveMeasure() {
  if (!measuring) return;
  const d = distanceCm();
  $('measure-live').textContent = `${state.fps} hình/giây · dò ${Math.round(state.detectMs)} ms · ${state.markers} mốc${d ? ` · cách ${Math.round(d)} cm` : ''}`;
}
const deviceName = () => { const u = navigator.userAgent; return (/Android[^;]*; ([^;)]+)/.exec(u)?.[1] || /(iPhone|iPad)/.exec(u)?.[1] || 'máy tính').trim(); };
const browserName = () => { const u = navigator.userAgent; return /CriOS|Chrome/.test(u) ? 'Chrome' : /Safari/.test(u) ? 'Safari' : 'khác'; };
$('measure-add').onclick = () => {
  const seen = state.pose && performance.now() - state.seenAt < LOST_MS;
  const now = new Date();
  rows.push([`${now.getDate()}/${now.getMonth() + 1}/${now.getFullYear()}`, deviceName(), browserName(), $('measure-size').value, $('measure-light').value, seen ? Math.round(distanceCm()) : '', rows.length + 1, state.firstSeen == null ? '' : (state.firstSeen / 1000).toFixed(1), seen ? 1 : 0, '', state.fps]);
  $('measure-copy').textContent = `Chép bảng (${rows.length})`;
  state.startedAt = performance.now(); // Lần đo sau tính lại thời gian nhận mốc
  state.firstSeen = null;
  state.pose = null;
};
$('measure-copy').onclick = async () => { const t = rows.map((r) => r.join(',')).join('\n'); try { await navigator.clipboard.writeText(t); } catch { prompt('Chép bảng này:', t); } };

window.addEventListener('resize', () => view.resize());
document.addEventListener('visibilitychange', () => { if (!document.hidden && state.mode === 'ar') video.play().catch(() => {}); });
view.setMode('3d');
state.fallback = true;
requestAnimationFrame(loop);
window.__ar = { state, view };
