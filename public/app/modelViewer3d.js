/**
 * modelViewer3d.js — Khung xem khối 3D trên bưu thiếp: bấm công trình ở cột trái, kéo để xoay ở bên phải.
 * Chỉ vẽ khi có thay đổi (không chạy vòng lặp nền) và chỉ tạo ngữ cảnh WebGL khi thẻ được mở lần đầu.
 * Góc mặc định trùng góc chụp hình thẻ trong scripts/cards/chup_khoi.py.
 */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const RAD = Math.PI / 180;
const HOME_AZIMUTH = 24 * RAD;
const HOME_POLAR = (90 - 23) * RAD;
const FOV = 28;
/** Phần khung hình dành cho khối (chừa mép và dải tên công trình ở dưới). */
const FIT_X = 0.95;
const FIT_Y = 0.8;
const LIFT = 0.05;
const RESET_MS = 420;

/** Khoảng cách máy quay để khối nằm trọn khung ở mọi hướng xoay ngang, tính từ các đỉnh lưới (toạ độ quanh tâm). */
export function fitDistance(points, aspect, polar = HOME_POLAR, fov = FOV) {
  const tanY = Math.tan((fov * RAD) / 2);
  const tanX = tanY * aspect;
  const sinP = Math.sin(polar);
  const cosP = Math.cos(polar);
  let best = 0;
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    const sa = Math.sin(a);
    const ca = Math.cos(a);
    for (const p of points) {
      const flat = p.x * sa + p.z * ca;
      const right = Math.abs(p.x * ca - p.z * sa);
      const up = Math.abs(p.y * sinP - flat * cosP);
      const toward = p.y * cosP + flat * sinP;
      best = Math.max(best, right / (tanX * FIT_X) + toward, up / (tanY * FIT_Y) + toward);
    }
  }
  return best;
}

/** Bản sao có bộ nhớ GPU riêng: khung xem dùng ngữ cảnh khác bàn chơi nên không được giải phóng nhầm đồ của bàn. */
function ownCopy(root) {
  const copy = root.clone(true);
  const mats = new Map();
  const texs = new Map();
  const geos = new Map();
  const once = (map, src, make) => {
    if (!map.has(src)) map.set(src, make(src));
    return map.get(src);
  };
  const ownMaterial = (src) => {
    const m = src.clone();
    for (const [k, v] of Object.entries(m)) if (v?.isTexture) m[k] = once(texs, v, (t) => t.clone());
    return m;
  };
  copy.traverse((o) => {
    if (!o.isMesh) return;
    o.geometry = once(geos, o.geometry, (g) => g.clone());
    o.material = Array.isArray(o.material) ? o.material.map((m) => once(mats, m, ownMaterial)) : once(mats, o.material, ownMaterial);
    o.castShadow = true;
    o.receiveShadow = true;
  });
  const dispose = () => [geos, mats, texs].forEach((map) => map.forEach((x) => x.dispose()));
  return { copy, dispose };
}

function verticesOf(root) {
  root.updateMatrixWorld(true);
  const pts = [];
  root.traverse((o) => {
    if (!o.isMesh) return;
    const pos = o.geometry.attributes.position;
    for (let i = 0; i < pos.count; i++) pts.push(new THREE.Vector3().fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld));
  });
  return pts;
}

export class ModelViewer3D {
  /**
   * @param {HTMLElement} host khung chứa, lớp canvas được chèn vào đầu khung
   * @param {(url: string) => Promise<THREE.Object3D|null>} loadModel bộ nạp dùng chung với bàn chơi
   */
  constructor(host, loadModel, { onMovedChange } = {}) {
    this.host = host;
    this.loadModel = loadModel;
    this.onMovedChange = onMovedChange;
    this.items = new Map();
    this.current = null;
    this.seq = 0;
    this.moved = false;
    this._frame = 0;
  }

  _init() {
    if (this.renderer) return;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' });
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.02;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    renderer.shadowMap.autoUpdate = false;
    this.renderer = renderer;
    const el = renderer.domElement;
    el.className = 'deed-model-canvas';
    this.host.prepend(el);

    const scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.42;
    pmrem.dispose();
    scene.add(new THREE.HemisphereLight(0xeaf3ff, 0x8a7458, 0.62));
    this.sun = new THREE.DirectionalLight(0xffecd0, 3.1);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(1024, 1024);
    this.sun.shadow.radius = 3;
    this.sun.shadow.normalBias = 0.01;
    scene.add(this.sun, this.sun.target);
    this.ground = new THREE.Mesh(new THREE.CircleGeometry(1, 48).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.22 }));
    this.ground.receiveShadow = true;
    scene.add(this.ground);
    this.scene = scene;

    this.camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 100);
    const c = new OrbitControls(this.camera, el);
    c.enablePan = false;
    c.enableDamping = true;
    c.dampingFactor = 0.09;
    c.rotateSpeed = 0.9;
    c.zoomSpeed = 0.8;
    c.minPolarAngle = 8 * RAD;
    c.maxPolarAngle = 88 * RAD;
    c.addEventListener('start', () => { this._tween = null; this._byUser = true; });
    c.addEventListener('change', () => { if (this._byUser) this._setMoved(true); this._requestRender(); });
    this.controls = c;
    el.addEventListener('dblclick', () => this.resetView());
    el.addEventListener('webglcontextlost', (e) => e.preventDefault());
    el.addEventListener('webglcontextrestored', () => { this.renderer.shadowMap.needsUpdate = true; this._requestRender(); });

    this._resize = new ResizeObserver(() => this._fitCanvas());
    this._resize.observe(this.host);
  }

  /** Bỏ các khối của thẻ cũ khỏi GPU khi sang thẻ khác. */
  clear() {
    this.seq++;
    this.items.forEach((it) => { this.scene?.remove(it.root); it.dispose(); });
    this.items.clear();
    this.current = null;
    this._tween = null;
    this._setMoved(false);
    this._requestRender();
  }

  /** Hiện khối theo địa chỉ, đưa về góc mặc định. Trả về false nếu không nạp được, null nếu đã có yêu cầu mới hơn. */
  async show(url) {
    const seq = ++this.seq;
    if (!this.items.has(url)) {
      const tpl = await this.loadModel(url);
      if (seq !== this.seq) return null;
      if (!tpl) return false;
      this._init();
      this.items.set(url, this._prepare(tpl));
    }
    const item = this.items.get(url);
    if (this.current) this.scene.remove(this.current.root);
    this.current = item;
    this.scene.add(item.root);
    this._lightFor(item);
    this._fitCanvas();
    this._goHome();
    // Vẽ ngay để khung không chớp trống lúc hiện ra
    this._render();
    return true;
  }

  _prepare(tpl) {
    const { copy, dispose } = ownCopy(tpl);
    const root = new THREE.Group();
    root.add(copy);
    const box = new THREE.Box3().setFromPoints(verticesOf(root));
    const center = box.getCenter(new THREE.Vector3());
    copy.position.sub(center);
    return { root, dispose, points: verticesOf(root), floor: box.min.y - center.y, radius: box.getSize(new THREE.Vector3()).length() / 2 };
  }

  _lightFor({ radius: r, floor }) {
    this.sun.position.set(0.62, 1.05, 0.72).multiplyScalar(r * 2);
    const cam = this.sun.shadow.camera;
    Object.assign(cam, { left: -r, right: r, top: r, bottom: -r, near: r * 0.5, far: r * 4.5 });
    cam.updateProjectionMatrix();
    this.ground.scale.setScalar(r * 2.4);
    this.ground.position.y = floor - r * 0.002;
    this.renderer.shadowMap.needsUpdate = true;
  }

  _fitCanvas() {
    if (!this.renderer) return;
    const w = this.host.clientWidth;
    const h = this.host.clientHeight;
    if (!w || !h) return;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.setViewOffset(w, h, 0, h * LIFT, w, h);
    if (this.current) {
      const zoom = this.homeDist ? this.camera.position.length() / this.homeDist : 1;
      if (this.current.aspect !== w / h) {
        this.current.aspect = w / h;
        this.current.dist = fitDistance(this.current.points, w / h);
      }
      this.homeDist = this.current.dist;
      this.controls.minDistance = this.homeDist * 0.4;
      this.controls.maxDistance = this.homeDist * 1.25;
      this.camera.near = this.homeDist * 0.05;
      this.camera.far = this.homeDist * 4;
      this.camera.position.setLength(this.homeDist * zoom);
    }
    this.camera.updateProjectionMatrix();
    this._requestRender();
  }

  _place(azimuth, polar, dist) {
    this.camera.position.setFromSphericalCoords(dist, polar, azimuth);
    this.camera.lookAt(0, 0, 0);
  }

  _goHome() {
    this._tween = null;
    this._byUser = false;
    // Xả quán tính còn sót của lần kéo trước, nếu không nó sẽ cộng thêm vào góc mặc định
    this.controls.enableDamping = false;
    this.controls.update();
    this._place(HOME_AZIMUTH, HOME_POLAR, this.homeDist || 5);
    this.controls.update();
    this.controls.enableDamping = true;
    this._setMoved(false);
  }

  /** Xoay êm về góc mặc định theo đường ngắn nhất. */
  resetView() {
    if (!this.current) return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
      this._goHome();
      this._requestRender();
      return;
    }
    const from = new THREE.Spherical().setFromVector3(this.camera.position);
    let dAz = (HOME_AZIMUTH - from.theta) % (Math.PI * 2);
    if (dAz > Math.PI) dAz -= Math.PI * 2;
    if (dAz < -Math.PI) dAz += Math.PI * 2;
    this._byUser = false;
    this._tween = { t0: performance.now(), from, dAz };
    this._requestRender();
  }

  _setMoved(v) {
    if (this.moved === v) return;
    this.moved = v;
    this.onMovedChange?.(v);
  }

  _requestRender() {
    if (this._frame || !this.renderer) return;
    this._frame = requestAnimationFrame(() => {
      this._frame = 0;
      this._step();
    });
  }

  _step() {
    if (!this.host.clientWidth) return;
    const tw = this._tween;
    if (tw) {
      const k = Math.min(1, (performance.now() - tw.t0) / RESET_MS);
      if (k >= 1) this._goHome();
      else {
        const e = 1 - (1 - k) ** 3;
        this._place(tw.from.theta + tw.dAz * e, tw.from.phi + (HOME_POLAR - tw.from.phi) * e, tw.from.radius + (this.homeDist - tw.from.radius) * e);
        this._requestRender();
      }
    } else if (this.current) {
      // Còn quán tính thì update() phát 'change' và tự xin khung kế tiếp
      this.controls.update();
    }
    this._render();
  }

  _render() {
    this.renderer.render(this.scene, this.camera);
  }
}
