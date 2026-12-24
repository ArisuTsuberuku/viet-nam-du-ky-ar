/**
 * Trang soi khối 3D: hiện mọi khối đang có trong game bằng đúng bộ nạp, vật liệu và ánh sáng của game,
 * để xem từng khối, đánh dấu đạt / lỗi rồi chép danh sách gửi đi sửa.
 * Nhận xét có sẵn nằm ở nhan-xet.json: { "<mã khối>": "lời nhận xét" }.
 */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { createGltfLoader } from '../app/modelLoader.js?v=64';
import { mergeByMaterial, flattenPlainMaterials, addShadowProxy } from '../app/stage3d.js?v=79';

const $ = (id) => document.getElementById(id);
const json = (url) => fetch(url).then((r) => { if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.json(); });
const TAGS = ['Vỡ hình', 'Lơ lửng', 'Sai màu', 'Chồng lấn', 'Sai với thật', 'Quá thô'];
const STORE = 'vndk-soi-khoi-v1';
const PLAYER_HEX = 0xf5b82e;
const VEHICLES = [['TAU_DAU', 'Đầu tàu hoả'], ['TAU_TOA', 'Toa tàu hoả'], ['O_TO', 'Ô tô'], ['THUYEN', 'Thuyền']];

let marks = {};
try { marks = JSON.parse(localStorage.getItem(STORE)) || {}; } catch { marks = {}; }
const saveMarks = () => { try { localStorage.setItem(STORE, JSON.stringify(marks)); } catch { toast('Trình duyệt không cho lưu đánh dấu trên máy này'); } };

const fix = (url) => url.replace(/^\.\//, '../');

async function buildItems() {
  const [manifest, graph, chars] = await Promise.all([
    json('../data/landmark_models_manifest.json'), json('../data/board_graph.json'), json('../data/characters.json')
  ]);
  const notes = await json('../kiem-tra/nhan-xet.json').catch(() => ({}));
  const items = [];
  const push = (id, name, sub, group, e) => items.push({
    id, name, sub, group, note: notes[id] || '',
    url: fix(e.url) + (e.url.includes('?') ? '' : `?v=${e.version || 1}`), lite: e.lite ? fix(e.lite) : '',
    kb: e.sizeKB, part: e.part || ''
  });
  const lm = manifest.landmarks || {}; const sp = manifest.specials || {};
  for (const n of graph.nodes) for (const s of n.stages || []) {
    const id = `${n.id}_l${s.stage}`;
    if (lm[id]) push(id, s.title, `${n.name}, cấp ${s.stage}`, 'Địa danh các tỉnh', lm[id]);
  }
  for (const n of graph.nodes) if (sp[n.id]) push(n.id, n.name, 'Ô đặc biệt', 'Sân bay, điểm cực, ô đặc biệt', sp[n.id]);
  const seen = new Set(items.map((x) => x.id));
  for (const [set, g] of [[lm, 'Địa danh các tỉnh'], [sp, 'Sân bay, điểm cực, ô đặc biệt']]) {
    for (const [id, e] of Object.entries(set)) if (!seen.has(id)) push(id, id, 'Có tệp nhưng chưa gắn vào ô nào', g, e);
  }
  for (const c of chars.characters) push(`nv_${c.id}`, c.name, 'Quân cờ', 'Nhân vật', { url: `./models/nhan_vat/${c.file}?v=${c.version || 64}` });
  for (const [part, name] of VEHICLES) push(`xe_${part.toLowerCase()}`, name, 'Phương tiện di chuyển', 'Xe, tàu, thuyền', { url: './models/xe_co.glb?v=64', part });
  return items;
}

/* ---------- Sân khấu dùng chung cho ảnh nhỏ và khung xem lớn ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true, preserveDrawingBuffer: true });
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xe6dfd2);
const camera = new THREE.PerspectiveCamera(30, 4 / 3, 0.05, 200);
const hemi = new THREE.HemisphereLight();
const sun = new THREE.DirectionalLight();
sun.position.set(-4.2, 4.8, 2.6);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -0.00045;
sun.shadow.normalBias = 0.012;
Object.assign(sun.shadow.camera, { left: -1.8, right: 1.8, top: 1.8, bottom: -1.8, near: 0.5, far: 14 });
const fill = new THREE.DirectionalLight(0xfff1dc, 0.26);
fill.position.set(3.2, 3.2, 3.4);
const floor = new THREE.Mesh(new THREE.CircleGeometry(30, 48), new THREE.MeshStandardMaterial({ color: 0xcbbfa9, roughness: 0.95, envMapIntensity: 0.4 }));
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.004;
floor.receiveShadow = true;
scene.add(hemi, sun, fill, floor);
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();
}
let preset = null;
function setLight(night) {
  const l = preset.light[night ? 'night' : 'day'];
  hemi.color.set(l.hemiSky); hemi.groundColor.set(l.hemiGround); hemi.intensity = l.hemiIntensity;
  sun.color.set(l.sunColor); sun.intensity = l.sunIntensity;
  scene.environmentIntensity = l.envIntensity;
  renderer.toneMappingExposure = l.exposure;
  scene.background.set(night ? 0x232a40 : 0xe6dfd2);
}

const loader = createGltfLoader();
async function loadModel(item, lite = false) {
  const url = lite && item.lite ? item.lite : item.url;
  const buf = await fetch(url).then((r) => { if (!r.ok) throw new Error(`Không tải được (${r.status})`); return r.arrayBuffer(); });
  const gltf = await loader.parseAsync(buf, THREE.LoaderUtils.extractUrlBase(url));
  let src = gltf.scene;
  if (item.part) { src = src.getObjectByName(item.part); src.position.set(0, 0, 0); }
  const figure = item.group === 'Nhân vật' || item.part;
  src.traverse((c) => {
    if (!c.isMesh) return;
    c.castShadow = c.receiveShadow = true;
    if (figure && /^MAT_CHU(?!HIEU)/.test(c.material.name)) { c.material = c.material.clone(); c.material.color.setHex(PLAYER_HEX); }
  });
  // Khối trên ô đi qua đúng các bước gộp lưới như trong ván chơi, để lỗi do gộp cũng hiện ra
  if (!figure) { flattenPlainMaterials(src); src = addShadowProxy(mergeByMaterial(src)); }
  const root = new THREE.Group();
  root.add(src);
  root.updateMatrixWorld(true);
  const box = new THREE.Box3();
  let tris = 0;
  src.traverse((c) => {
    if (!c.isMesh || c.material?.colorWrite === false) return;
    box.expandByObject(c);
    tris += (c.geometry.index ? c.geometry.index.count : c.geometry.attributes.position.count) / 3;
  });
  const size = box.getSize(new THREE.Vector3());
  const mid = box.getCenter(new THREE.Vector3());
  const s = 1.7 / Math.max(size.x, size.z, size.y * 0.95, 0.01);
  src.position.sub(new THREE.Vector3(mid.x, box.min.y, mid.z));
  root.scale.setScalar(s);
  const half = new THREE.Vector3(size.x / 2, 0, size.z / 2).multiplyScalar(s);
  const fitBox = new THREE.Box3(new THREE.Vector3(-half.x, 0, -half.z), new THREE.Vector3(half.x, size.y * s, half.z));
  return { root, tris: Math.round(tris), height: size.y * s, box: fitBox };
}
function dispose(m) {
  m?.root.traverse((c) => {
    if (!c.isMesh) return;
    c.geometry.dispose();
    for (const mat of [c.material].flat()) { for (const v of Object.values(mat)) if (v?.isTexture) v.dispose(); mat.dispose(); }
  });
}
/** Đặt máy ảnh sao cho cả hộp bao của khối nằm gọn và ở giữa khung hình. */
function frame(m, azimuth = 0, polar = 58) {
  const dir = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(polar), THREE.MathUtils.degToRad(azimuth));
  const target = new THREE.Vector3(0, m.height * 0.4, 0);
  const { min, max } = m.box;
  const corners = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => new THREE.Vector3(i & 1 ? max.x : min.x, i & 2 ? max.y : min.y, i & 4 ? max.z : min.z));
  let r = 5;
  for (let k = 0; k < 6; k++) {
    camera.position.copy(target).addScaledVector(dir, r);
    camera.lookAt(target);
    camera.updateMatrixWorld(true);
    let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
    for (const c of corners) { const v = c.clone().project(camera); x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y); }
    const half = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * r;
    const e = camera.matrixWorld.elements;
    target.addScaledVector(new THREE.Vector3(e[0], e[1], e[2]), ((x0 + x1) / 2) * half * camera.aspect);
    target.addScaledVector(new THREE.Vector3(e[4], e[5], e[6]), ((y0 + y1) / 2) * half);
    r *= Math.max(x1 - x0, y1 - y0) / 2 / 0.88;
  }
  camera.position.copy(target).addScaledVector(dir, r);
  camera.lookAt(target);
  return target;
}

/* ---------- Lưới ảnh nhỏ ---------- */
let items = [];
let shown = [];
const cards = new Map();
const waiting = new Set();
let busy = false;
let current = null; // khối đang mở trong khung lớn

async function pump() {
  if (busy || current || !waiting.size) return;
  busy = true;
  const item = waiting.values().next().value;
  waiting.delete(item);
  const canvas = cards.get(item.id).querySelector('canvas');
  try {
    const m = await loadModel(item);
    if (current) { dispose(m); waiting.add(item); }
    else {
      scene.add(m.root);
      setLight(false);
      renderer.setPixelRatio(1);
      renderer.setSize(480, 360, false);
      camera.aspect = 4 / 3; camera.updateProjectionMatrix();
      frame(m, 24);
      renderer.render(scene, camera);
      canvas.getContext('2d').drawImage(renderer.domElement, 0, 0, canvas.width, canvas.height);
      scene.remove(m.root);
      dispose(m);
      item.done = true;
    }
  } catch (err) {
    const g = canvas.getContext('2d');
    g.fillStyle = '#b3261e'; g.font = '26px sans-serif'; g.textAlign = 'center';
    g.fillText('Không tải được khối này', canvas.width / 2, canvas.height / 2);
    item.failed = String(err.message || err); item.done = true;
    refreshCard(item);
  }
  busy = false;
  pump();
}
const io = new IntersectionObserver((list) => {
  for (const e of list) {
    const item = items.find((x) => x.id === e.target.dataset.id);
    if (e.isIntersecting && !item.done) waiting.add(item); else waiting.delete(item);
  }
  pump();
}, { rootMargin: '300px' });

function refreshCard(item) {
  const f = cards.get(item.id).querySelector('.flag');
  const m = marks[item.id];
  f.className = `flag ${m?.state === 'loi' ? 'bad' : m?.state === 'dat' ? 'ok' : 'nghi'}`;
  f.textContent = m?.state === 'loi' ? `Lỗi${m.tags?.length ? `: ${m.tags.join(', ').toLowerCase()}` : ''}`
    : m?.state === 'dat' ? 'Đạt' : item.failed ? 'Không tải được' : item.note ? 'Claude nghi lỗi' : '';
}
const fold = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase();
function applyFilter() {
  const q = fold($('search').value.trim()); const g = $('group').value; const st = $('state').value;
  shown = items.filter((x) => (!q || fold(`${x.name} ${x.sub} ${x.id}`).includes(q)) && (!g || x.group === g)
    && (!st || (st === 'nghi' ? !!(x.note || x.failed) : st === 'chua' ? !marks[x.id]?.state : marks[x.id]?.state === st)));
  const keep = new Set(shown);
  for (const x of items) cards.get(x.id).hidden = !keep.has(x);
  $('empty').hidden = shown.length > 0;
}
function summary() {
  const n = (s) => items.filter((x) => marks[x.id]?.state === s).length;
  $('summary').textContent = `${items.length} khối, đã đánh dấu ${n('loi')} lỗi và ${n('dat')} đạt`;
}

/* ---------- Khung xem lớn ---------- */
const dlg = $('viewer');
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.enabled = false; controls.minDistance = 0.5; controls.maxDistance = 14; controls.maxPolarAngle = Math.PI * 0.53;
let model = null; let seq = 0; let raf = 0;
const on = (id) => $(id).getAttribute('aria-pressed') === 'true';
const press = (id, v) => $(id).setAttribute('aria-pressed', String(v));

function fitStage() {
  const w = $('stage').clientWidth; const h = $('stage').clientHeight;
  if (!w || !h) return;
  renderer.setPixelRatio(Math.min(2, devicePixelRatio));
  renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.updateProjectionMatrix();
}
function loop() {
  raf = requestAnimationFrame(loop);
  controls.autoRotate = on('v-spin');
  controls.update();
  renderer.render(scene, camera);
}
async function show(item, keepView = false) {
  const my = ++seq;
  current = item;
  if (!dlg.open) { dlg.showModal(); $('stage').prepend(renderer.domElement); fitStage(); controls.enabled = true; loop(); }
  history.replaceState(null, '', `#${item.id}`);
  $('v-name').textContent = item.name;
  $('v-sub').textContent = item.sub;
  $('v-spec').textContent = item.id;
  $('v-note').hidden = !item.note; $('v-note').querySelector('p').textContent = item.note;
  $('v-lite').hidden = !item.lite;
  const at = shown.indexOf(item);
  $('v-pos').textContent = at < 0 ? '' : `${at + 1} / ${shown.length}`;
  paintMarks();
  $('v-load').textContent = 'Đang tải khối...';
  setLight(on('v-night'));
  try {
    const m = await loadModel(item, on('v-lite'));
    if (my !== seq) { dispose(m); return; }
    if (model) { scene.remove(model.root); dispose(model); }
    model = m;
    scene.add(m.root);
    wire();
    if (!keepView) controls.target.copy(frame(m, 24));
    $('v-spec').textContent = [item.id, `${m.tris.toLocaleString('vi-VN')} tam giác`, item.kb && `${Math.round(item.kb)} KB`].filter(Boolean).join(' · ');
    $('v-load').textContent = '';
    window.__shown = item.id;
  } catch (err) {
    if (my === seq) $('v-load').textContent = `Không tải được khối này. ${err.message || err}`;
  }
}
function wire() { model?.root.traverse((c) => { if (c.isMesh) for (const m of [c.material].flat()) m.wireframe = on('v-wire'); }); }
function step(d) { const at = shown.indexOf(current); if (shown.length) show(shown[(at + d + shown.length) % shown.length]); }
function closed() {
  seq++; cancelAnimationFrame(raf); controls.enabled = false;
  if (model) { scene.remove(model.root); dispose(model); model = null; }
  renderer.domElement.remove();
  const id = current?.id; current = null;
  history.replaceState(null, '', location.pathname + location.search);
  applyFilter(); cards.get(id)?.focus({ preventScroll: false });
  pump();
}
function edit(fn) {
  const m = marks[current.id] || { state: '', tags: [], text: '' };
  fn(m);
  if (!m.state && !m.tags.length && !m.text) delete marks[current.id]; else marks[current.id] = m;
  saveMarks(); paintMarks(); refreshCard(current); summary();
}
function paintMarks() {
  const m = marks[current.id];
  press('v-ok', m?.state === 'dat'); press('v-bad', m?.state === 'loi');
  for (const b of $('v-tags').children) b.setAttribute('aria-pressed', String(!!m?.tags?.includes(b.textContent)));
  if (document.activeElement !== $('v-text')) $('v-text').value = m?.text || '';
}

let toastTimer = 0;
function toast(text) { const t = $('toast'); t.textContent = text; t.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, 2600); (dlg.open ? dlg : document.body).append(t); }
async function copyList() {
  const bad = items.filter((x) => marks[x.id]?.state === 'loi');
  if (!bad.length) { toast('Chưa có khối nào được đánh dấu lỗi'); return; }
  const text = `Khối 3D bị lỗi (${bad.length}):\n${bad.map((x) => { const m = marks[x.id]; return `- ${x.name} (${x.id})${[m.tags.join(', '), m.text].filter(Boolean).map((t) => `: ${t}`).join('')}`; }).join('\n')}`;
  try { await navigator.clipboard.writeText(text); toast(`Đã chép ${bad.length} khối lỗi`); }
  catch { prompt('Chép đoạn này:', text); }
}

async function main() {
  [items, preset] = await Promise.all([buildItems(), json('../art/preset.json')]);
  const groups = [...new Set(items.map((x) => x.group))];
  $('group').append(new Option(`tất cả (${items.length})`, ''), ...groups.map((g) => new Option(`${g} (${items.filter((x) => x.group === g).length})`, g)));
  for (const item of items) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'card'; b.dataset.id = item.id;
    b.innerHTML = '<canvas width="480" height="360"></canvas><div><strong></strong><small></small><span class="flag"></span></div>';
    b.querySelector('strong').textContent = item.name;
    b.querySelector('small').textContent = item.sub;
    b.onclick = () => show(item);
    cards.set(item.id, b);
    refreshCard(item);
    $('grid').append(b);
    io.observe(b);
  }
  for (const t of TAGS) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'btn'; b.textContent = t;
    b.onclick = () => edit((m) => { if (m.tags.includes(t)) m.tags = m.tags.filter((x) => x !== t); else { m.tags.push(t); m.state = 'loi'; } });
    $('v-tags').append(b);
  }
  for (const id of ['search', 'group', 'state']) $(id).addEventListener('input', applyFilter);
  $('copy').onclick = copyList;
  $('v-ok').onclick = () => edit((m) => { m.state = m.state === 'dat' ? '' : 'dat'; if (m.state) m.tags = []; });
  $('v-bad').onclick = () => edit((m) => { m.state = m.state === 'loi' ? '' : 'loi'; if (!m.state) m.tags = []; });
  $('v-text').oninput = (e) => edit((m) => { m.text = e.target.value.trimStart(); if (m.text && !m.state) m.state = 'loi'; });
  $('v-prev').onclick = () => step(-1);
  $('v-next').onclick = () => step(1);
  $('v-close').onclick = () => dlg.close();
  $('v-reset').onclick = () => { if (model) controls.target.copy(frame(model, 24)); };
  for (const id of ['v-spin', 'v-night', 'v-wire', 'v-lite']) $(id).onclick = () => {
    press(id, !on(id));
    if (id === 'v-night') setLight(on(id));
    if (id === 'v-wire') wire();
    if (id === 'v-lite') show(current, true);
  };
  dlg.addEventListener('close', closed);
  dlg.addEventListener('keydown', (e) => {
    if (e.target.matches('textarea')) return;
    if (e.key === 'ArrowLeft') step(-1); else if (e.key === 'ArrowRight') step(1); else return;
    e.preventDefault();
  });
  addEventListener('resize', () => { if (dlg.open) fitStage(); });
  summary();
  applyFilter();
  const open = items.find((x) => x.id === location.hash.slice(1));
  if (open) show(open);
}
main().catch((err) => { $('summary').textContent = `Không mở được danh sách khối. ${err.message || err}`; });

// Cho kịch bản chụp ảnh kiểm tra
window.__soi = { get items() { return items; }, show, camera, frame, controls, get model() { return model; } };
