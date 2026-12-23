/** boardScene.js — Cảnh 3D của bàn in: khối công trình trên từng ô, trống ở giữa, và bàn ảo khi không dùng camera. */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const BASE = new URL('../', import.meta.url);
const SIDE_YAW = { 2: 0, 3: -Math.PI / 2, 0: Math.PI, 1: Math.PI / 2 };
const CORNER_YAW = { go: 0, jail: -Math.PI / 2, parking: Math.PI, go_to_jail: Math.PI / 2 };
const MAX_LOADED = 14;
const FOOTPRINT = 2.75;

export class BoardScene {
  constructor(canvas, { board, spec, manifest }) {
    Object.assign(this, { board, spec, manifest });
    this.renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(38, 1, 0.5, 400);
    this.camera.position.set(0, 46, 44);
    this.controls = new OrbitControls(this.camera, canvas);
    Object.assign(this.controls, { enableDamping: true, maxPolarAngle: 1.35, minDistance: 8, maxDistance: 95 });
    this.controls.target.set(0, 0, 1);
    this.scene.add(new THREE.HemisphereLight('#fff6e6', '#8a6f52', 1.5));
    const sun = new THREE.DirectionalLight('#ffe9c8', 2.6);
    sun.position.set(-18, 34, 14);
    this.scene.add(sun);
    this.root = new THREE.Group();
    this.scene.add(this.root);
    this.table = new THREE.Group();
    this.root.add(this.table);
    this.loader = new GLTFLoader();
    // Gói web đã nén khối 3D (manifest có bản nhẹ `lite`) thì cần thêm bộ giải nén; chạy từ tệp gốc thì không
    const packed = Object.values(manifest.landmarks).some((e) => e.lite);
    this.loaderReady = packed
      ? import('three/addons/libs/meshopt_decoder.module.js').then(({ MeshoptDecoder }) => { this.loader.setMeshoptDecoder(MeshoptDecoder); })
      : Promise.resolve();
    this.slots = new Map(); // mã ô -> { holder, key, usedAt, scale }
    this.cache = new Map();
    this.pending = 0;
    this.focusId = null;
    this.mode = '3d';
    this.shadowTex = this._shadowTexture();
    this._buildTable();
    this._loadDrum();
    this.resize();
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
    const g = new THREE.Group();
    g.position.set(c.x, 0, c.z);
    this.root.add(g);
    try {
      await this.loaderReady;
      const { scene } = await this.loader.loadAsync(new URL('models/bronze_drum_wheel.glb', BASE).href);
      const box = new THREE.Box3().setFromObject(scene);
      const s = (c.r * 2) / (box.max.x - box.min.x);
      scene.scale.setScalar(s);
      scene.position.y = -box.min.y * s;
      g.add(scene);
      this.drumRotor = scene.getObjectByName('DRUM_ROTOR');
    } catch (e) { console.warn('Chưa tải được trống', e); }
  }

  /** Quay trống tới múi đã chọn; hứa hẹn xong khi trống dừng. */
  spinDrum(index, count) {
    if (!this.drumRotor) return Promise.resolve();
    const from = this.drumRotor.rotation.y;
    const to = from + Math.PI * 6 + (index / count) * Math.PI * 2;
    const start = performance.now();
    return new Promise((done) => { this.spin = { from, to, start, ms: 2600, done }; });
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
      this.cache.set(m.key, this.loaderReady.then(() => this.loader.loadAsync(new URL(m.url, BASE).href)).then(({ scene }) => {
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
      const depth = node.layout.isCorner ? 0 : 1.05; // Lùi về phía giữa bàn, đúng chỗ tranh in trên ô
      holder.position.set(node.coords.x - Math.sin(yaw) * depth, 0.02, node.coords.z - Math.cos(yaw) * depth);
      holder.rotation.y = yaw;
      const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ map: this.shadowTex, transparent: true, depthWrite: false }));
      shadow.rotation.x = -Math.PI / 2;
      shadow.position.y = 0.01;
      holder.add(shadow);
      holder.scale.setScalar(0.01);
      this.root.add(holder);
      slot = { node, holder, stage: 0, scale: 0.01, usedAt: 0 };
      this.slots.set(node.id, slot);
    }
    slot.usedAt = performance.now();
    if (slot.stage === stage) return;
    slot.stage = stage;
    const model = await this._load(node, stage);
    if (slot.stage !== stage) return;
    if (!model) { slot.stage = 0; return; }
    if (slot.model) slot.holder.remove(slot.model);
    slot.model = model;
    slot.holder.add(model);
    slot.scale = 0.2;
    this._trim();
  }

  _trim() {
    const extra = [...this.slots.values()].filter((s) => s.node.id !== this.focusId).sort((a, b) => a.usedAt - b.usedAt).slice(0, Math.max(0, this.slots.size - MAX_LOADED));
    for (const s of extra) {
      this.root.remove(s.holder);
      this.slots.delete(s.node.id);
      this.cache.delete(`${s.node.id}:${s.node.type === 'province' ? s.stage : 0}`);
      s.model?.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const m of [o.material].flat()) { for (const v of Object.values(m)) if (v?.isTexture) v.dispose(); m.dispose(); } } });
    }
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
    for (const s of this.slots.values()) {
      const k = s.scale;
      const hit = ray.intersectBox(new THREE.Box3(new THREE.Vector3(s.holder.position.x - k * 0.45, 0, s.holder.position.z - k * 0.45), new THREE.Vector3(s.holder.position.x + k * 0.45, k * 0.7, s.holder.position.z + k * 0.45)), new THREE.Vector3());
      if (hit) { const d = hit.distanceTo(ray.origin); if (!best || d < best.d) best = { d, node: s.node }; }
    }
    if (best) return best.node;
    const p = ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), new THREE.Vector3());
    return p && this.nodeAt(p.x, p.z);
  }

  setMode(mode) {
    if (mode === '3d' && this.mode === 'ar') { this.camera.position.set(0, 46, 44); this.controls.target.set(0, 0, 1); }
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
      const base = s.node.layout.isCorner ? 5.6 : FOOTPRINT;
      const target = s.model ? (s.node.id === this.focusId ? Math.max(5.4, base) : base) : 0.01;
      s.scale += (target - s.scale) * 0.16;
      s.holder.scale.setScalar(s.scale);
    }
    if (this.spin) {
      const k = Math.min(1, (now - this.spin.start) / this.spin.ms);
      this.drumRotor.rotation.y = this.spin.from + (this.spin.to - this.spin.from) * (1 - (1 - k) ** 3);
      if (k === 1) { this.spin.done(); this.spin = null; }
    }
    if (this.mode === '3d') this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }
}
