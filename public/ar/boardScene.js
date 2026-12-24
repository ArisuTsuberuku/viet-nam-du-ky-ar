/** boardScene.js — Cảnh 3D của bàn in: khối công trình trên từng ô, trống ở giữa, và bàn ảo khi không dùng camera. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { createGltfLoader, textureLimits } from '../app/modelLoader.js?v=65';
import { shrinkTexture } from '../app/deviceTier.js?v=64';
import { loadDrum } from './drum.js';
import { Players } from './players.js';

const BASE = new URL('../', import.meta.url);
const SIDE_YAW = { 2: 0, 3: -Math.PI / 2, 0: Math.PI, 1: Math.PI / 2 };
const CORNER_YAW = { go: 0, jail: -Math.PI / 2, parking: Math.PI, go_to_jail: Math.PI / 2 };
const FOOTPRINT = 2.75;
const CORNER_FOOTPRINT = 4.6;
const CORNER_SHIFT = 0.75; // Ô góc lùi khối vào trong, chừa mép ngoài cho nhân vật đứng
const TEXTURE_MAX = 512; // Đủ 56 khối cùng lúc trên điện thoại; khối trên bàn in nhỏ nên không cần ảnh vân lớn hơn

/** Gộp các mảng chỉ có màu (không ảnh vân) của một khối thành một lưới, để điện thoại vẽ đủ 56 khối vẫn mượt. */
function mergePlain(scene) {
  scene.updateMatrixWorld(true);
  const plain = [];
  scene.traverse((o) => { const m = o.material; if (o.isMesh && !m.map && !m.transparent && !m.alphaTest && !m.emissiveMap && m.emissive.getHex() === 0) plain.push(o); });
  if (plain.length < 2) return;
  const total = plain.reduce((sum, o) => sum + o.geometry.attributes.position.count, 0);
  const [pos, nor, col] = [0, 1, 2].map(() => new Float32Array(total * 3));
  const index = [];
  const v = new THREE.Vector3();
  let at = 0;
  for (const o of plain) {
    const { position, normal, color } = o.geometry.attributes;
    const turn = new THREE.Matrix3().getNormalMatrix(o.matrixWorld);
    const c = o.material.color;
    for (let i = 0; i < position.count; i++) {
      const k = (at + i) * 3;
      v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld).toArray(pos, k);
      v.fromBufferAttribute(normal, i).applyMatrix3(turn).normalize().toArray(nor, k);
      col[k] = c.r * (color ? color.getX(i) : 1);
      col[k + 1] = c.g * (color ? color.getY(i) : 1);
      col[k + 2] = c.b * (color ? color.getZ(i) : 1);
    }
    const ix = o.geometry.index;
    for (let i = 0; i < (ix ? ix.count : position.count); i++) index.push(at + (ix ? ix.getX(i) : i));
    at += position.count;
    o.removeFromParent();
    o.geometry.dispose();
    o.material.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setIndex(index);
  const mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.65 }));
  mesh.applyMatrix4(scene.matrixWorld.clone().invert());
  scene.add(mesh);
}

export class BoardScene {
  constructor(canvas, { board, spec, manifest }) {
    Object.assign(this, { board, spec, manifest });
    this.renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(38, 1, 0.5, 400);
    this.controls = new OrbitControls(this.camera, canvas);
    Object.assign(this.controls, { enableDamping: true, maxPolarAngle: 1.35, minDistance: 8, maxDistance: 95 });
    this._frameBoard();
    this.scene.add(new THREE.HemisphereLight('#fff6e6', '#8a6f52', 1.5));
    const sun = new THREE.DirectionalLight('#ffe9c8', 2.6);
    sun.position.set(-18, 34, 14);
    this.scene.add(sun);
    this.root = new THREE.Group();
    this.scene.add(this.root);
    this.table = new THREE.Group();
    this.root.add(this.table);
    this.loader = createGltfLoader(); // Bộ nạp chung với trò chơi: đọc được tệp nén, ảnh vân giống nhau chỉ lên GPU một lần
    this.textureMax = Number.isFinite(textureLimits().max) ? TEXTURE_MAX : 1024;
    this.slots = new Map(); // mã ô -> { holder, key, scale }
    this.cache = new Map();
    this.pending = 0;
    this.focusId = null;
    this.shown = { models: true, drum: true };
    this.mode = '3d';
    this.shadowTex = this._shadowTexture();
    this._buildTable();
    this._loadDrum();
    this.resize();
  }

  /** Đặt máy quay thấy trọn bàn; màn hình dọc hẹp ngang nên phải lùi xa hơn. */
  _frameBoard() {
    const far = window.innerWidth < window.innerHeight ? 1.42 : 1;
    this.camera.position.set(0, 46 * far, 44 * far);
    this.controls.target.set(0, 0, 1);
  }

  _shadowTexture() {
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const g = c.getContext('2d');
    const r = g.createRadialGradient(64, 64, 20, 64, 64, 64);
    r.addColorStop(0, 'rgba(20,10,4,.5)');
    r.addColorStop(1, 'rgba(20,10,4,0)');
    g.fillStyle = r;
    g.fillRect(0, 0, 128, 128);
    return new THREE.CanvasTexture(c);
  }

  async _buildTable() {
    const sheet = this.spec.sheets.A1;
    const size = sheet.boardMm / sheet.mmPerUnit;
    const tex = await new THREE.TextureLoader().loadAsync(new URL('ar/ban_in.webp', BASE).href);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    const top = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
    top.rotation.x = -Math.PI / 2;
    const body = new THREE.Mesh(new THREE.BoxGeometry(size, 0.7, size), new THREE.MeshStandardMaterial({ color: '#3b1512', roughness: 0.8 }));
    body.position.y = -0.37;
    this.table.add(top, body);
  }

  async _loadDrum() {
    const c = this.spec.court.spinner;
    try {
      const { group, rig } = await loadDrum({ loader: this.loader, renderer: this.renderer, base: BASE, dice: this.board.meta.dice, radius: c.r, shadowTex: this.shadowTex });
      group.position.set(c.x, 0, c.z);
      this.root.add(group);
      this.drum = rig;
      this.drumGroup = group;
      group.visible = this.shown.drum;
    } catch (e) { console.warn('Chưa tải được bàn quay', e); }
  }

  /** Quay để bi dừng ở ô đã chọn; hứa hẹn xong khi bi nằm yên. */
  spinDrum(index, bonus) {
    if (!this.drum) return Promise.resolve();
    return new Promise((done) => { this.drum.spinTo(index, index, bonus, done); });
  }

  /** Bày nhân vật lên bàn. characters: data/characters.json; colors: màu bốn người chơi trong trò chơi. */
  addPlayers(characters, colors) {
    this.players = new Players({ root: this.root, board: this.board, characters, colors, loader: this.loader, base: BASE, shadowTex: this.shadowTex, yawOf: (n) => this.yawOf(n) });
    return this.players;
  }

  /** Bật tắt từng phần theo bảng cài đặt. */
  setVisible({ models, drum, players }) {
    Object.assign(this.shown, { models, drum });
    for (const s of this.slots.values()) s.holder.visible = models;
    if (this.drumGroup) this.drumGroup.visible = drum;
    this.players?.setVisible(players);
  }

  yawOf(node) { return node.layout.isCorner ? CORNER_YAW[node.type] : SIDE_YAW[node.layout.side]; }

  modelOf(node, stage = 3) {
    const e = node.type === 'province' ? this.manifest.landmarks[node.stages[stage - 1].modelKey] : this.manifest.specials[node.id];
    const url = e && (e.lite || `${e.url}?v=${e.version || 1}`);
    return e ? { url: url.replace(/^\.\//, ''), key: `${node.id}:${node.type === 'province' ? stage : 0}` } : null;
  }

  async _load(node, stage) {
    const m = this.modelOf(node, stage);
    if (!m) return null;
    if (!this.cache.has(m.key)) {
      this.pending++;
      this.cache.set(m.key, this.loader.loadAsync(new URL(m.url, BASE).href).then(({ scene }) => {
        scene.traverse((o) => { if (o.isMesh) for (const v of Object.values(o.material)) if (v?.isTexture) shrinkTexture(v, this.textureMax); });
        mergePlain(scene);
        const box = new THREE.Box3().setFromObject(scene);
        const s = 1 / Math.max(box.max.x - box.min.x, box.max.z - box.min.z);
        const g = new THREE.Group();
        scene.scale.multiplyScalar(s);
        scene.position.set(-((box.min.x + box.max.x) / 2) * s, -box.min.y * s, -((box.min.z + box.max.z) / 2) * s);
        g.add(scene);
        return g;
      }).catch((e) => { this.cache.delete(m.key); console.warn('Chưa tải được', m.key, e); return null; }).finally(() => { this.pending--; }));
    }
    return this.cache.get(m.key);
  }

  /** Dựng công trình lên ô (nếu chưa có) và đánh dấu vừa dùng. */
  async show(node, stage = 3) {
    let slot = this.slots.get(node.id);
    if (!slot) {
      const holder = new THREE.Group();
      const yaw = this.yawOf(node);
      const { x, z } = node.coords;
      // Lùi về phía giữa bàn, đúng chỗ tranh in trên ô
      if (node.layout.isCorner) holder.position.set(x - Math.sign(x) * CORNER_SHIFT, 0.02, z - Math.sign(z) * CORNER_SHIFT);
      else holder.position.set(x - Math.sin(yaw) * 1.05, 0.02, z - Math.cos(yaw) * 1.05);
      holder.rotation.y = yaw;
      const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ map: this.shadowTex, transparent: true, depthWrite: false }));
      shadow.rotation.x = -Math.PI / 2;
      shadow.position.y = 0.01;
      holder.add(shadow);
      holder.scale.setScalar(0.01);
      holder.visible = this.shown.models;
      this.root.add(holder);
      slot = { node, holder, stage: 0, scale: 0.01 };
      this.slots.set(node.id, slot);
    }
    if (slot.stage === stage) return;
    slot.stage = stage;
    const model = await this._load(node, stage);
    if (slot.stage !== stage) return;
    if (!model) { slot.stage = 0; return; }
    if (slot.model) this._drop(slot);
    slot.model = model;
    slot.key = this.modelOf(node, stage).key;
    slot.holder.add(model);
    slot.scale = 0.2;
  }

  /** Gỡ khối của bậc cũ khỏi ô và trả bộ nhớ, để mỗi ô chỉ giữ một khối. */
  _drop(slot) {
    slot.holder.remove(slot.model);
    this.cache.delete(slot.key);
    slot.model.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const v of Object.values(o.material)) if (v?.isTexture) v.dispose(); o.material.dispose(); } });
  }

  /** Các ô gần điểm (x, z) nhất, để tải dần công trình quanh chỗ người chơi đang nhìn. */
  nearest(x, z, count) {
    return [...this.board.nodes].sort((a, b) => Math.hypot(a.coords.x - x, a.coords.z - z) - Math.hypot(b.coords.x - x, b.coords.z - z)).slice(0, count);
  }

  nodeAt(x, z) {
    const L = this.board.meta.layoutSpec;
    return this.board.nodes.find((q) => {
      const side = q.layout.side;
      const w = q.layout.isCorner ? L.tileDepth : side % 2 ? L.tileDepth : 2.923;
      const d = q.layout.isCorner ? L.tileDepth : side % 2 ? 2.923 : L.tileDepth;
      return Math.abs(x - q.coords.x) <= w / 2 && Math.abs(z - q.coords.z) <= d / 2;
    }) || null;
  }

  pick(clientX, clientY) {
    const r = this.renderer.domElement.getBoundingClientRect();
    const ndc = new THREE.Vector3(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1, 0.5);
    const eye = this.mode === 'ar' ? new THREE.Vector3() : this.camera.position.clone();
    const ray = new THREE.Ray(eye, (this.mode === 'ar' ? ndc.applyMatrix4(this.camera.projectionMatrixInverse) : ndc.unproject(this.camera)).sub(eye).normalize());
    const inv = this.root.matrixWorld.clone().invert();
    ray.applyMatrix4(inv);
    // Chạm vào công trình trước, rồi mới tới mặt bàn
    let best = null;
    for (const s of this.shown.models ? this.slots.values() : []) {
      const k = s.scale;
      const hit = ray.intersectBox(new THREE.Box3(new THREE.Vector3(s.holder.position.x - k * 0.45, 0, s.holder.position.z - k * 0.45), new THREE.Vector3(s.holder.position.x + k * 0.45, k * 0.7, s.holder.position.z + k * 0.45)), new THREE.Vector3());
      if (hit) { const d = hit.distanceTo(ray.origin); if (!best || d < best.d) best = { d, node: s.node }; }
    }
    if (best) return best.node;
    const p = ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), new THREE.Vector3());
    return p && this.nodeAt(p.x, p.z);
  }

  setMode(mode) {
    if (mode === '3d' && this.mode === 'ar') this._frameBoard();
    this.mode = mode;
    this.table.visible = mode === '3d';
    this.controls.enabled = mode === '3d';
    this.scene.background = mode === '3d' ? new THREE.Color('#260c0b') : null;
    if (mode === '3d') {
      this.root.matrixAutoUpdate = true;
      this.root.position.set(0, 0, 0);
      this.root.quaternion.identity();
      this.root.scale.setScalar(1);
      this.root.updateMatrix();
      this.root.visible = true;
      this.camera.matrixAutoUpdate = true;
      this.resize();
    } else {
      this.camera.position.set(0, 0, 0);
      this.camera.quaternion.identity();
      this.camera.updateMatrixWorld(true);
      this.root.matrixAutoUpdate = false;
    }
  }

  /** Đặt bàn theo camera thật. pose: { R, t } từ boardPose.js; view: { f, cx, cy } tính bằng pixel CSS của khung nhìn. */
  setPose(pose, view) {
    const { R, t } = pose;
    // Trục cảnh 3D: x phải, y lên, z xuống mép dưới bàn; trục camera của WebGL ngược y và z so với camera ảnh
    this.root.matrix.set(
      R[0], -R[2], R[1], t[0],
      -R[3], R[5], -R[4], -t[1],
      -R[6], R[8], -R[7], -t[2],
      0, 0, 0, 1
    );
    this.root.matrixWorldNeedsUpdate = true;
    const w = window.innerWidth;
    const h = window.innerHeight;
    const near = 1;
    const far = 500;
    this.camera.projectionMatrix.set(
      (2 * view.f) / w, 0, 1 - (2 * view.cx) / w, 0,
      0, (2 * view.f) / h, (2 * view.cy) / h - 1, 0,
      0, 0, -(far + near) / (far - near), (-2 * far * near) / (far - near),
      0, 0, -1, 0
    );
    this.camera.projectionMatrixInverse.copy(this.camera.projectionMatrix).invert();
  }

  resize() {
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.renderer.setSize(w, h, false);
    if (this.mode === '3d') {
      this.camera.aspect = w / h;
      this.camera.fov = w < h ? 62 : 38;
      this.camera.updateProjectionMatrix();
    }
  }

  render(now) {
    for (const s of this.slots.values()) {
      const base = s.node.layout.isCorner ? CORNER_FOOTPRINT : FOOTPRINT;
      const target = s.model ? (s.node.id === this.focusId ? Math.max(5.4, base) : base) : 0.01;
      s.scale += (target - s.scale) * 0.16;
      s.holder.scale.setScalar(s.scale);
    }
    const dt = Math.min(0.1, (now - (this.lastFrame ?? now)) / 1000);
    this.drum?.update(dt);
    this.players?.update(dt, now);
    this.lastFrame = now;
    if (this.mode === '3d') this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }
}
