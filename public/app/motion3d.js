/**
 * motion3d.js — Chuyển động: máy quay, bước nhảy quân cờ, dựng công trình, máy bay, rút thẻ.
 *
 * Nguyên tắc: mọi thứ đổi trạng thái đều có gia tốc và quán tính (lò xo tới hạn, ném xiên, giảm chấn),
 * không nội suy thẳng. Chỉ là phần nhìn, không đổi luật hay nhịp mà máy chủ quy định.
 */
import * as THREE from 'three';
import { makeDeckCardTexture } from './deckCard.js?v=60';
import { OrbitRig, fromOrbit } from './cameraRig.js?v=1';

const clamp = THREE.MathUtils.clamp;
const smooth = (x) => { const t = clamp(x, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); };
/** Lò xo giảm chấn nhẹ: 0 → 1, vọt lố một chút rồi lắng. */
export const spring01 = (x, zeta = 0.42, w = 15) => {
  if (x <= 0) return 0;
  const wd = w * Math.sqrt(1 - zeta * zeta);
  return 1 - Math.exp(-zeta * w * x) * (Math.cos(wd * x) + ((zeta * w) / wd) * Math.sin(wd * x));
};

// ============================================================================
// MÁY QUAY
// ============================================================================

/** Nối phần tính toán (cameraRig.js) với máy quay Three.js và OrbitControls. */
export class CameraDirector {
  constructor(camera, controls) {
    this.camera = camera;
    this.controls = controls;
    this.rig = new OrbitRig();
    this._lastP = new THREE.Vector3(NaN, 0, 0);
    this._lastT = new THREE.Vector3(NaN, 0, 0);
    this._carryV = new THREE.Vector3();
    this._shake = new THREE.Vector3();
    this.reduced = Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches);
    this.rig.reduced = this.reduced;
  }

  /** Người chơi vừa cầm máy: lần bám kế tiếp xuất phát từ góc họ để lại. */
  release() {
    this._lastP.x = NaN;
    this._carryV.set(0, 0, 0);
  }

  /** Góc máy đã bị đổi từ bên ngoài thì lấy góc đang có làm điểm xuất phát. Lệch dưới 1 đơn vị là do bấm rung tay, bỏ qua. */
  _sync() {
    const p = this.camera.position;
    const t = this.controls.target;
    if (!(this._lastP.distanceToSquared(p) < 1 && this._lastT.distanceToSquared(t) < 1)) this.rig.reset(p, t, this._carryV);
    this._carryV.set(0, 0, 0);
  }

  /** pos/target: góc mong muốn; opts.shot: tên cảnh, đổi tên là máy trôi sang cảnh mới. */
  follow(pos, target, dt, opts) {
    this._sync();
    this.rig.step(pos, target, dt, opts);
    fromOrbit(this.rig.out, this.camera.position, this.controls.target);
    this._lastP.copy(this.camera.position);
    this._lastT.copy(this.controls.target);
  }

  /** Người chơi đang tự xoay: giữ nguyên góc họ chọn, chỉ dời tâm xoay theo nhân vật. */
  carry(pivot, dt) {
    const t = this.controls.target;
    // Còn xa thì trôi lại từ từ, đã ở gần thì bám sát để nhân vật luôn giữa khung
    const w = 2 / (0.09 + 0.2 * clamp((t.distanceTo(pivot) - 1.5) / 6, 0, 1));
    const x = w * dt;
    const e = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x);
    for (const k of ['x', 'y', 'z']) {
      const c = t[k] - pivot[k];
      const tmp = (this._carryV[k] + w * c) * dt;
      this._carryV[k] = (this._carryV[k] - w * tmp) * e;
      const next = pivot[k] + (c + tmp) * e;
      this.camera.position[k] += next - t[k];
      t[k] = next;
    }
  }

  /** Phần đường đã đi của cú đổi cảnh, 1 là đã tới nơi. */
  get progress() {
    return this.rig.progress;
  }

  /** Rung máy: cộng độ lệch lúc vẽ rồi trả lại, máy quay không bị trôi. */
  beginShake(time, dur, elapsed) {
    if (time <= 0 || this.reduced) return;
    const k = (time / dur) ** 2 * 0.22;
    this._shake.set(
      Math.sin(elapsed * 71) * 0.6 + Math.sin(elapsed * 117 + 1.3) * 0.4,
      Math.sin(elapsed * 83 + 0.7) * 0.7 + Math.sin(elapsed * 131) * 0.3,
      Math.sin(elapsed * 97 + 2.1) * 0.5
    ).multiplyScalar(k);
    this.camera.position.add(this._shake);
    this._shaking = true;
  }

  endShake() {
    if (!this._shaking) return;
    this.camera.position.sub(this._shake);
    this._shaking = false;
  }
}

/** Khoảng cách nhỏ nhất theo hướng dir để mọi điểm nằm gọn trong khung (chừa lề theo NDC). */
export function fitDistance(points, target, dir, { fov = 35, aspect = 1.6, padX = 0.05, padTop = 0.08, padBottom = 0.08 } = {}) {
  const cam = new THREE.PerspectiveCamera(fov, aspect, 0.5, 2000);
  const v = new THREE.Vector3();
  const ok = (d) => {
    cam.position.copy(target).addScaledVector(dir, d);
    cam.up.set(0, 1, 0);
    cam.lookAt(target);
    cam.updateMatrixWorld();
    for (const q of points) {
      v.copy(q).project(cam);
      if (v.z > 1 || Math.abs(v.x) > 1 - padX * 2 || v.y > 1 - padTop * 2 || v.y < -1 + padBottom * 2) return false;
    }
    return true;
  };
  let lo = 20;
  let hi = 420;
  for (let i = 0; i < 20; i++) { const m = (lo + hi) / 2; if (ok(m)) hi = m; else lo = m; }
  return hi;
}

// ============================================================================
// QUÂN CỜ
// ============================================================================

const HOP_A = 0.15;
const HOP_B = 0.84;

/**
 * Một bước nhảy: lấy đà (chùn xuống) → bật, bay theo parabol, vận tốc ngang đều → chạm đất, nhún một nhịp.
 * Trả về { k: đoạn đường 0..1, h: độ cao 0..1, sx, sy, lean }.
 */
export function hopPose(p) {
  if (p < HOP_A) {
    const c = Math.sin((p / HOP_A) * Math.PI * 0.5);
    return { k: 0, h: 0, sx: 1 + 0.11 * c, sy: 1 - 0.17 * c, lean: -0.07 * c };
  }
  if (p < HOP_B) {
    const u = (p - HOP_A) / (HOP_B - HOP_A);
    const v = Math.abs(1 - 2 * u);
    return { k: u, h: 4 * u * (1 - u), sx: 1.0 - 0.07 * v, sy: 1.0 + 0.13 * v, lean: 0.20 * (1 - 2 * u) + 0.03 };
  }
  const u = (p - HOP_B) / (1 - HOP_B);
  const c = Math.sin(u * Math.PI) * (1 - 0.35 * u);
  return { k: 1, h: 0, sx: 1 + 0.15 * c, sy: 1 - 0.19 * c, lean: -0.10 * c };
}

const _up = new THREE.Vector3(0, 1, 0);
const _axis = new THREE.Vector3();
const _qYaw = new THREE.Quaternion();
const _qLean = new THREE.Quaternion();

/** Xoay quân cờ về hướng đi (theo cung ngắn) và ngả người theo gia tốc. */
export function poseToken(mesh, state, dirX, dirZ, lean, dt, turnRate = 13) {
  if (dirX * dirX + dirZ * dirZ > 1e-4) state.yawGoal = Math.atan2(dirX, dirZ);
  state.yaw ??= state.yawGoal ?? 0;
  let d = (state.yawGoal ?? state.yaw) - state.yaw;
  d = Math.atan2(Math.sin(d), Math.cos(d));
  state.yaw += d * (1 - Math.exp(-turnRate * dt));
  _qYaw.setFromAxisAngle(_up, state.yaw);
  _axis.set(Math.cos(state.yaw), 0, -Math.sin(state.yaw));
  _qLean.setFromAxisAngle(_axis, lean);
  mesh.quaternion.copy(_qLean).multiply(_qYaw);
}

// ============================================================================
// DỰNG CÔNG TRÌNH
// ============================================================================

export const BUILD_SEC = 1.9;
/** Mốc nện ba nhịp và mốc dỡ giàn, tính theo phần thời gian dựng. */
const KNOCK = [0.17, 0.31, 0.45];
const TOP_OUT = 0.6;

const _poleGeo = new THREE.CylinderGeometry(0.5, 0.55, 1, 6, 1).translate(0, 0.5, 0);
const _poleMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.62 });
const _poleM = new THREE.Matrix4(), _poleQ = new THREE.Quaternion(), _poleUp = new THREE.Vector3(0, 1, 0);

/** Giàn giáo tre ôm quanh công trình: cọc đứng, đà ngang ba tầng, thanh chéo. */
export class BambooScaffold {
  constructor(obj, scale) {
    const keep = obj.scale.clone(), ry = obj.rotation.y, y = obj.position.y;
    obj.scale.setScalar(scale);
    obj.rotation.y = 0;
    obj.updateWorldMatrix(true, true);
    const box = new THREE.Box3().setFromObject(obj, false);
    const inv = _poleM.copy(obj.parent.matrixWorld).invert();
    box.applyMatrix4(inv);
    obj.scale.copy(keep); obj.rotation.y = ry; obj.position.y = y;
    const size = box.getSize(new THREE.Vector3());
    const c = box.getCenter(new THREE.Vector3());
    const hx = size.x / 2 + 0.05, hz = size.z / 2 + 0.05;
    const H = Math.max(0.35, size.y * 1.04);
    const r = clamp(Math.min(size.x, size.z) * 0.022, 0.012, 0.03);
    const poles = [];
    const add = (a, b, at, k = 1) => poles.push({ a: new THREE.Vector3(...a), b: new THREE.Vector3(...b), at, r: r * k });
    const X = [-hx, 0, hx];
    for (const z of [-hz, hz]) for (const [n, x] of X.entries()) add([x, 0, z], [x * 0.98, H * (1.05 + 0.05 * ((n * 7 + (z > 0 ? 3 : 0)) % 3)), z * 0.98], 0.02 * n);
    for (const x of [-hx, hx]) add([x, 0, 0], [x * 0.98, H * 1.08, 0], 0.03);
    for (let i = 1; i <= 3; i++) {
      const yy = (H * i) / 3.15, o = 0.06, at = 0.05 + 0.045 * i;
      for (const z of [-hz, hz]) add([-hx - o, yy, z], [hx + o, yy + 0.01, z], at, 0.8);
      for (const x of [-hx, hx]) add([x, yy + 0.02, -hz - o], [x, yy + 0.02, hz + o], at + 0.02, 0.8);
    }
    for (const z of [-hz, hz]) add([-hx, H * 0.04, z], [hx, H * 0.94, z], 0.2, 0.7);
    this.poles = poles;
    this.H = H;
    this.mesh = new THREE.InstancedMesh(_poleGeo, _poleMat, poles.length);
    this.mesh.position.set(c.x, Math.max(0, box.min.y), c.z);
    this.mesh.castShadow = true;
    this.mesh.frustumCulled = false;
    const col = new THREE.Color();
    poles.forEach((_, i) => this.mesh.setColorAt(i, col.setHSL(0.115 + 0.018 * ((i * 5) % 4), 0.5, 0.42 + 0.05 * ((i * 3) % 4))));
    obj.parent.add(this.mesh);
    this.update(0);
  }

  /** p: tiến độ 0…1 của cả cảnh dựng. */
  update(p) {
    const dir = new THREE.Vector3(), pos = new THREE.Vector3(), sc = new THREE.Vector3();
    const gone = smooth((p - TOP_OUT - 0.02) / 0.26);
    this.poles.forEach((o, i) => {
      dir.subVectors(o.b, o.a);
      const L = dir.length();
      dir.divideScalar(L);
      const g = smooth((p - o.at) / 0.1);
      // Dỡ giàn: từng cây ngả ra ngoài rồi thu lại, không biến mất đột ngột
      const out = gone * (0.10 + 0.05 * (i % 3));
      pos.copy(o.a).multiplyScalar(1 + out * 0.8);
      pos.y = o.a.y * (1 - gone);
      dir.x += out * Math.sign(o.a.x || (i % 2 ? 1 : -1));
      dir.z += out * Math.sign(o.a.z || (i % 2 ? 1 : -1));
      _poleQ.setFromUnitVectors(_poleUp, dir.normalize());
      const w = o.r * 2 * Math.min(1, g * 2) * (1 - gone);
      sc.set(w, Math.max(1e-4, L * g * (1 - gone * 0.75)), w);
      this.mesh.setMatrixAt(i, _poleM.compose(pos, _poleQ, sc));
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }

  dispose() {
    this.mesh.removeFromParent();
    this.mesh.dispose();
  }
}

/**
 * Dựng công trình: giàn tre dựng lên → ba nhịp nện, khối vươn theo từng nhịp → dỡ giàn, khối lắng như lò xo.
 * a.scaffold = false: chỉ bật lên (công trình nhỏ trên sa bàn). a.onTop: gọi một lần lúc xong phần thô.
 * a.sizeKey: chuỗi đổi khi khối thật tải xong; giàn đợi khối tối đa 0,7 giây và dựng lại theo cỡ mới nếu khối tới muộn.
 * Trả về true khi xong.
 */
export function stepBuild(a, dt, { particlePool, soundFx, getWorld } = {}) {
  const key = a.sizeKey?.();
  if (key === null && (a.waited = (a.waited || 0) + dt) < 0.7) return false;
  a.t += dt;
  if (!a.started && a.t > (a.delay || 0)) {
    a.started = true;
    a.onStart?.();
  }
  const p = clamp((a.t - (a.delay || 0)) / (a.duration || BUILD_SEC), 0, 1);
  const s = a.targetScale || 0.96;
  const y0 = a.baseY ?? 0;
  if (a.frame && a.frameKey !== key) {
    a.frame.dispose();
    a.frame = null;
  }
  if (a.scaffold !== false && !a.frame && a.obj.parent) {
    a.frame = new BambooScaffold(a.obj, s);
    a.frameKey = key;
  }
  let h = 0;
  KNOCK.forEach((k, i) => { h += [0.3, 0.32, 0.3][i] * spring01(clamp((p - k) / 0.2, 0, 1), 0.6, 9); });
  h += 0.08 * spring01(clamp((p - TOP_OUT) / 0.4, 0, 1), 0.2, 13);
  const w = 0.86 * smooth((p - 0.1) / 0.16) + 0.14 * spring01(clamp((p - TOP_OUT) / 0.4, 0, 1), 0.3, 12);
  a.obj.scale.set(s * Math.max(0.05, w), s * Math.max(0.03, h), s * Math.max(0.05, w));
  a.obj.position.y = y0;
  a.obj.rotation.y = a.baseRotY ?? 0;
  a.frame?.update(p);
  const g = particlePool && getWorld ? getWorld(a.obj) : null;
  a.beat ??= 0;
  while (a.beat < KNOCK.length && p >= KNOCK[a.beat]) {
    a.beat++;
    if (g) particlePool.spawnDust(g, a.frame ? 7 : 3, 0xe9d8b4);
    if (a.frame) soundFx?.playBuildThud?.();
  }
  if (!a.top && p >= TOP_OUT) {
    a.top = true;
    if (g) {
      particlePool.spawnBurstRing(g.clone().setY(g.y + 0.05), a.colorHex ?? 0xf5b82e, a.frame ? 22 : 10);
      particlePool.spawnDust(g, a.frame ? 12 : 4, 0xfff0c8);
    }
    a.onTop?.();
  }
  if (p >= 1) {
    a.obj.scale.setScalar(s);
    a.obj.position.y = y0;
    a.frame?.dispose();
    return true;
  }
  return false;
}

// ============================================================================
// MÁY BAY
// ============================================================================

function liveryTexture() {
  // u quanh thân (0 = bụng, .5 = lưng), v dọc thân (0 = đuôi, 1 = mũi)
  const c = document.createElement('canvas');
  c.width = 512; c.height = 1024;
  const g = c.getContext('2d');
  g.fillStyle = '#f6f7f4'; g.fillRect(0, 0, 512, 1024);
  g.fillStyle = '#c9d3da'; g.fillRect(0, 0, 118, 1024); g.fillRect(394, 0, 118, 1024);
  g.fillStyle = '#b0171f'; g.fillRect(118, 0, 9, 1024); g.fillRect(385, 0, 9, 1024);
  g.fillStyle = '#d9a441'; g.fillRect(129, 0, 5, 1024); g.fillRect(378, 0, 5, 1024);
  // hai bên sườn: u = .30 và .70
  for (const [x, flip] of [[172, 1], [340, -1]]) {
    g.fillStyle = '#22313f';
    for (let y = 196; y < 830; y += 19) {
      if (Math.abs(y - 330) < 14 || Math.abs(y - 700) < 14) continue;
      g.beginPath(); g.roundRect(x - 7, y, 14, 10, 4); g.fill();
    }
    g.strokeStyle = '#8fa0ad'; g.lineWidth = 2;
    for (const y of [330, 700]) { g.beginPath(); g.roundRect(x - 26, y - 11, 50, 23, 5); g.stroke(); }
    g.save();
    g.translate(x + flip * 34, 330); g.rotate((flip * Math.PI) / 2);
    g.fillStyle = '#a8141c'; g.font = '800 27px "Be Vietnam Pro",Arial,sans-serif'; g.textAlign = 'center';
    g.fillText('VIỆT NAM DU KÝ', 0, 0);
    g.restore();
  }
  // kính buồng lái (canvas y = 0 là mũi vì flipY)
  g.fillStyle = '#18242e';
  g.beginPath(); g.moveTo(182, 92); g.lineTo(330, 92); g.lineTo(312, 58); g.lineTo(200, 58); g.closePath(); g.fill();
  g.strokeStyle = '#f6f7f4'; g.lineWidth = 4;
  for (const x of [222, 256, 290]) { g.beginPath(); g.moveTo(x, 56); g.lineTo(x, 94); g.stroke(); }
  // đuôi đỏ chuyển dần
  g.fillStyle = '#b0171f';
  g.beginPath(); g.moveTo(118, 1024); g.lineTo(118, 900); g.quadraticCurveTo(256, 800, 394, 900); g.lineTo(394, 1024); g.closePath(); g.fill();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

function finTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d');
  g.fillStyle = '#b0171f'; g.fillRect(0, 0, 256, 256);
  g.translate(128, 128); g.fillStyle = '#f2c14e';
  for (let i = 0; i < 14; i++) { g.rotate((Math.PI * 2) / 14); g.beginPath(); g.moveTo(-9, -34); g.lineTo(9, -34); g.lineTo(0, -86); g.fill(); }
  g.beginPath(); g.arc(0, 0, 32, 0, 7); g.fill();
  g.strokeStyle = '#f2c14e'; g.lineWidth = 6; g.beginPath(); g.arc(0, 0, 98, 0, 7); g.stroke();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Cánh nối từ các mặt cắt: [{ p:[x,y,z] mép trước, chord, thick }], vert = cánh đứng. */
function loftWing(sections, vert = false) {
  const prof = [[0, 0], [0.06, 0.42], [0.28, 0.5], [0.62, 0.32], [1, 0.03], [0.62, -0.16], [0.28, -0.3], [0.06, -0.26]];
  const n = prof.length;
  const pos = [];
  const uv = [];
  const idx = [];
  sections.forEach((s, k) => prof.forEach(([c, h]) => {
    const [x, y, z] = s.p;
    const hh = h * s.thick;
    pos.push(x + (vert ? hh : 0), y + (vert ? 0 : hh), z - c * s.chord);
    uv.push(c, k / (sections.length - 1));
  }));
  for (let k = 0; k < sections.length - 1; k++) for (let i = 0; i < n; i++) {
    const a = k * n + i, b = k * n + ((i + 1) % n), c = a + n, d = b + n;
    idx.push(a, c, b, b, c, d);
  }
  const last = (sections.length - 1) * n;
  for (let i = 1; i < n - 1; i++) idx.push(last, last + i, last + i + 1);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

const mirrorX = (g) => {
  const m = g.clone();
  m.scale(-1, 1, 1);
  const i = m.index.array;
  for (let k = 0; k < i.length; k += 3) { const t = i[k]; i[k] = i[k + 1]; i[k + 1] = t; }
  m.computeVertexNormals();
  return m;
};

function lathe(profile, seg) {
  // profile [z, r] từ đuôi tới mũi; trục quay = +Z
  const g = new THREE.LatheGeometry(profile.map(([z, r]) => new THREE.Vector2(r, z)), seg, 0);
  g.rotateX(Math.PI / 2);
  return g;
}

export class AirplaneFlightRig3D {
  constructor(scene, particlePool = null, soundFx = null) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;
    this.group = new THREE.Group();
    this.group.visible = false;
    this.modelRoot = new THREE.Group();
    this.modelRoot.scale.setScalar(1.25);
    this.group.add(this.modelRoot);
    this.scene.add(this.group);
    this._buildModel();
    this._flyState = null;
    this._pos = new THREE.Vector3();
    this._tan = new THREE.Vector3();
    this._tan2 = new THREE.Vector3();
    this._look = new THREE.Vector3();
    this._bank = 0;
  }

  _buildModel() {
    const white = new THREE.MeshPhysicalMaterial({ color: 0xf6f7f4, roughness: 0.34, metalness: 0.05, clearcoat: 0.6, clearcoatRoughness: 0.2 });
    const body = white.clone();
    body.color.set(0xffffff);
    body.map = liveryTexture();
    const fin = white.clone();
    fin.color.set(0xffffff);
    fin.map = finTexture();
    const grey = new THREE.MeshStandardMaterial({ color: 0xb9c4cc, roughness: 0.4, metalness: 0.35, side: THREE.DoubleSide });
    const metal = new THREE.MeshStandardMaterial({ color: 0xd9dde0, roughness: 0.22, metalness: 0.85 });
    const dark = new THREE.MeshStandardMaterial({ color: 0x20262b, roughness: 0.6, metalness: 0.4 });
    const add = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = true; this.modelRoot.add(o); return o; };

    const fus = lathe([[-1.62, 0.012], [-1.5, 0.05], [-1.2, 0.12], [-0.85, 0.185], [-0.5, 0.215], [0.9, 0.215], [1.2, 0.2], [1.42, 0.165], [1.58, 0.11], [1.67, 0.055], [1.7, 0.0]], 28);
    {
      // đuôi vểnh lên và v tính theo chiều dài thật để hoa văn không bị dồn
      const P = fus.attributes.position, U = fus.attributes.uv;
      for (let i = 0; i < P.count; i++) {
        const z = P.getZ(i);
        if (z < -0.5) P.setY(i, P.getY(i) + ((-0.5 - z) / 1.12) ** 1.6 * 0.15);
        U.setY(i, (z + 1.62) / 3.32);
      }
      fus.computeVertexNormals();
    }
    add(fus, body);

    const wing = loftWing([
      { p: [0.12, -0.10, 0.52], chord: 0.92, thick: 0.13 },
      { p: [0.62, -0.05, 0.22], chord: 0.56, thick: 0.075 },
      { p: [1.52, 0.05, -0.30], chord: 0.27, thick: 0.034 },
      { p: [1.60, 0.10, -0.38], chord: 0.22, thick: 0.028 },
      { p: [1.65, 0.27, -0.52], chord: 0.11, thick: 0.014 }
    ]);
    grey.side = THREE.DoubleSide;
    add(wing, grey);
    add(mirrorX(wing), grey);
    const tail = loftWing([
      { p: [0.04, 0.10, -1.12], chord: 0.40, thick: 0.05 },
      { p: [0.60, 0.15, -1.42], chord: 0.17, thick: 0.02 }
    ]);
    add(tail, grey);
    add(mirrorX(tail), grey);
    const vfin = loftWing([
      { p: [0, 0.13, -0.86], chord: 0.70, thick: 0.05 },
      { p: [0, 0.30, -1.08], chord: 0.46, thick: 0.04 },
      { p: [0, 0.78, -1.40], chord: 0.25, thick: 0.018 }
    ], true);
    fin.side = THREE.DoubleSide;
    add(vfin, fin);

    this.fans = [];
    for (const sx of [-1, 1]) {
      const e = new THREE.Group();
      e.position.set(sx * 0.60, -0.185, 0.30);
      const nac = new THREE.Mesh(lathe([[-0.34, 0.055], [-0.2, 0.092], [0.02, 0.118], [0.2, 0.118], [0.245, 0.104]], 20), white);
      const lip = new THREE.Mesh(new THREE.TorusGeometry(0.102, 0.014, 8, 22), metal);
      lip.position.z = 0.245;
      const cone = new THREE.Mesh(lathe([[-0.45, 0.004], [-0.34, 0.04], [-0.26, 0.05]], 12), metal);
      const disc = new THREE.Mesh(new THREE.CircleGeometry(0.1, 20), dark);
      disc.position.z = 0.19;
      const fan = new THREE.Group();
      fan.position.z = 0.2;
      const blade = new THREE.PlaneGeometry(0.018, 0.085).translate(0, 0.052, 0);
      for (let i = 0; i < 12; i++) { const b = new THREE.Mesh(blade, metal); b.rotation.z = (i / 12) * Math.PI * 2; fan.add(b); }
      const hub = new THREE.Mesh(new THREE.ConeGeometry(0.026, 0.06, 12).rotateX(Math.PI / 2), metal);
      fan.add(hub);
      const pylon = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.12, 0.3), grey);
      pylon.position.set(0, 0.11, -0.04);
      nac.castShadow = true;
      e.add(nac, lip, cone, disc, fan, pylon);
      this.modelRoot.add(e);
      this.fans.push(fan);
    }
    // đèn hàng hải: trái đỏ, phải xanh, chớp trắng ở đuôi (nhìn từ buồng lái)
    const lamp = (hex, x, y, z) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(3) }));
      m.position.set(x, y, z);
      this.modelRoot.add(m);
      return m;
    };
    lamp(0xff2020, 1.6, 0.11, -0.4);
    lamp(0x20ff50, -1.6, 0.11, -0.4);
    this.strobe = lamp(0xffffff, 0, 0.14, -1.63);
  }

  isFlying() { return Boolean(this._flyState); }

  getFocusPosition() { return this.group.position; }

  setSpeedMultiplier(mult = 1.0) { if (this._flyState) this._flyState.speedMult = Math.max(0.5, mult); }

  fly(fromPos, toPos, { speedMult = 1.0, onDone = null } = {}) {
    const a = fromPos.clone().setY(fromPos.y + 0.42);
    const b = toPos.clone().setY(toPos.y + 0.42);
    const L = a.distanceTo(b);
    const dir = b.clone().sub(a).setY(0).normalize();
    const mid = a.clone().add(b).multiplyScalar(0.5);
    // Lượn vào trong bàn; cất và hạ cánh thoải theo phương ngang rồi mới dốc lên
    const inward = mid.clone().setY(0).multiplyScalar(-1);
    if (inward.lengthSq() < 1) inward.set(-dir.z, 0, dir.x);
    inward.normalize().multiplyScalar(Math.min(7, L * 0.22));
    const H = clamp(L * 0.2, 3.6, 7.6);
    const pts = [
      a,
      a.clone().addScaledVector(dir, L * 0.10).addScaledVector(inward, 0.08).setY(a.y + 0.10),
      a.clone().addScaledVector(dir, L * 0.28).addScaledVector(inward, 0.62).setY(a.y + H * 0.62),
      mid.clone().add(inward).setY(a.y + H),
      b.clone().addScaledVector(dir, -L * 0.28).addScaledVector(inward, 0.62).setY(b.y + H * 0.58),
      b.clone().addScaledVector(dir, -L * 0.09).addScaledVector(inward, 0.08).setY(b.y + 0.12),
      b
    ];
    this.group.visible = true;
    this.group.position.copy(a);
    this._bank = 0;
    this.soundFx?.playAirplaneFlight();
    this.particlePool?.spawnDust(a, 12, 0xe0f2fe);
    this._flyState = {
      t: 0, duration: clamp(1.5 + L * 0.018, 1.7, 2.4), speedMult: Math.max(0.5, speedMult),
      curve: new THREE.CatmullRomCurve3(pts, false, 'centripetal'), lastTrail: 0, touched: false, end: b, onDone
    };
  }

  update(dt) {
    const st = this._flyState;
    if (!st) return;
    st.t += dt * st.speedMult;
    const raw = Math.min(1, st.t / st.duration);
    // chạy đà tăng tốc, bay đều, giảm tốc khi hạ cánh
    const A = 0.30, D = 0.32, V = 1 / (1 - A / 2 - D / 2);
    const s = raw < A ? (V * raw * raw) / (2 * A)
      : raw < 1 - D ? V * (raw - A / 2)
      : 1 - (V * (1 - raw) ** 2) / (2 * D);
    const p = clamp(s, 0, 1);
    st.curve.getPointAt(p, this._pos);
    st.curve.getTangentAt(p, this._tan);
    st.curve.getTangentAt(Math.min(1, p + 0.04), this._tan2);
    this.group.position.copy(this._pos);
    this._look.copy(this._pos).add(this._tan);
    this.group.lookAt(this._look);
    // nghiêng cánh theo độ gắt của khúc lượn
    const turn = this._tan.x * this._tan2.z - this._tan.z * this._tan2.x;
    const want = clamp(turn * 6.5, -0.62, 0.62);
    this._bank += (want - this._bank) * (1 - Math.exp(-7 * dt));
    this.modelRoot.rotation.z = this._bank;
    this.modelRoot.rotation.x = raw > 1 - D ? -0.10 * Math.sin(((raw - (1 - D)) / D) * Math.PI) : 0;
    for (const f of this.fans) f.rotation.z += dt * 46;
    this.strobe.visible = (st.t * 2.2) % 1 < 0.14;

    if (raw > 0.16 && raw < 0.8 && st.t - st.lastTrail >= 0.034) {
      st.lastTrail = st.t;
      this.modelRoot.updateWorldMatrix(true, false);
      for (const sx of [-0.6, 0.6]) {
        this._look.set(sx, -0.18, -0.55).applyMatrix4(this.modelRoot.matrixWorld);
        this.particlePool?.spawnContrail(this._look);
      }
    }
    if (!st.touched && raw > 0.93) {
      st.touched = true;
      this.particlePool?.spawnDust(st.end, 14, 0xf1f5f9);
    }
    if (raw >= 1) {
      this.group.visible = false;
      this.particlePool?.spawnDust(st.end, 10, 0xfef3c7);
      const cb = st.onDone;
      this._flyState = null;
      cb?.();
    }
  }
}

// ============================================================================
// RÚT THẺ
// ============================================================================

const CARD_W = 2.85;
const CARD_H = 3.95;

export class CardDrawRig3D {
  constructor(scene, particlePool = null, soundFx = null) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;
    this.frontTexChance = makeDeckCardTexture('HÀNH TRÌNH', 'backpack', '#B91C1C', '#FBBF24');
    this.frontTexChest = makeDeckCardTexture('LỄ HỘI', 'lantern', '#0E7490', '#38BDF8');

    // Lá giấy chia lưới để uốn cong khi bay; vạt mép dày bằng khung mảnh
    this.uBend = { value: 0 };
    this.uTwist = { value: 0 };
    const bend = (mat) => {
      mat.onBeforeCompile = (sh) => {
        sh.uniforms.uBend = this.uBend;
        sh.uniforms.uTwist = this.uTwist;
        const fn = `uniform float uBend; uniform float uTwist;
        vec3 vnBend(vec3 p){ float a=uTwist*p.x*p.z*.12; float t=p.z/${(CARD_H / 2).toFixed(3)}; p.y += uBend*(1.-t*t)*.62 + a; p.z *= 1.-.10*uBend*uBend; return p; }\n`;
        sh.vertexShader = fn + sh.vertexShader
          .replace('#include <beginnormal_vertex>', `vec3 objectNormal = vec3(normal);
            { float e=.02; vec3 b0=vnBend(position); vec3 bx=vnBend(position+vec3(e,0.,0.))-b0; vec3 bz=vnBend(position+vec3(0.,0.,e))-b0; vec3 nn=normalize(cross(bz,bx)); objectNormal = normal.y<0. ? -nn : nn; }`)
          .replace('#include <begin_vertex>', 'vec3 transformed = vnBend(position);');
      };
      return mat;
    };
    this.topMat = bend(new THREE.MeshPhysicalMaterial({ map: this.frontTexChance, roughness: 0.5, clearcoat: 0.45, clearcoatRoughness: 0.35 }));
    const backMat = bend(new THREE.MeshStandardMaterial({ color: 0xfef8ec, roughness: 0.75 }));
    const top = new THREE.PlaneGeometry(CARD_W, CARD_H, 6, 18).rotateX(-Math.PI / 2).translate(0, 0.022, 0);
    const bot = new THREE.PlaneGeometry(CARD_W, CARD_H, 6, 18).rotateX(Math.PI / 2).translate(0, -0.022, 0);
    this.cardMesh = new THREE.Group();
    for (const [g, m] of [[top, this.topMat], [bot, backMat]]) {
      const o = new THREE.Mesh(g, m);
      o.castShadow = true;
      o.frustumCulled = false;
      this.cardMesh.add(o);
    }
    this.cardMesh.visible = false;
    this.scene.add(this.cardMesh);

    this._state = null;
    this._camDir = new THREE.Vector3();
    this._tmp = new THREE.Vector3();
    this._prev = new THREE.Vector3();
    this._spin = new THREE.Quaternion();
    this._axisY = new THREE.Vector3(0, 1, 0);
    this._axisZ = new THREE.Vector3(0, 0, 1);
    this._boardMid = new THREE.Vector3(0, 1.5, 0);
    this._faceCam = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0));
  }

  isPlaying() { return Boolean(this._state); }

  setSpeedMultiplier(mult = 1.0) { if (this._state) this._state.speedMult = Math.max(0.5, mult); }

  /** Chỗ thẻ dừng: chính giữa khung hình của máy quay lúc này. Trả về cỡ thẻ. */
  _aim(camera, target, endQ) {
    camera.getWorldDirection(this._camDir);
    const dist = clamp(camera.position.distanceTo(this._boardMid) * 0.25, 11.5, 24);
    target.copy(camera.position).addScaledVector(this._camDir, dist);
    endQ.copy(camera.quaternion).multiply(this._faceCam);
    // cao khoảng 46% khung hình, hẹp quá thì theo bề ngang
    const vh = 2 * dist * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    return Math.min((vh * 0.46) / CARD_H, (vh * camera.aspect * 0.62) / CARD_W);
  }

  play(deck = 'chance', camera = null, { speedMult = 1.0, onDone = null } = {}) {
    const isChance = deck !== 'chest';
    this.topMat.map = isChance ? this.frontTexChance : this.frontTexChest;
    const start = isChance ? new THREE.Vector3(-14.2, 1.16, 8.2) : new THREE.Vector3(-8.2, 1.16, 14.2);
    const startQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 4, 0));
    const target = start.clone().add(new THREE.Vector3(0, 8.4, 0));
    const endQ = startQ.clone();
    let endScale = 1.5;
    if (camera) endScale = this._aim(camera, target, endQ);
    // Trượt ngang khỏi xấp trước, rồi mới vút lên
    const slide = start.clone().add(new THREE.Vector3(0.95, 0.16, 0.95).multiplyScalar(isChance ? 1 : -1).setY(0.16));
    const c1 = slide.clone().add(new THREE.Vector3(0, 3.2, 0)).addScaledVector(this._tmp.copy(slide).sub(start).setY(0), 1.2);
    const c2 = target.clone().lerp(slide, 0.22).setY(Math.max(target.y, slide.y) + 1.8);
    this.cardMesh.visible = true;
    this.cardMesh.position.copy(start);
    this.cardMesh.quaternion.copy(startQ);
    this.cardMesh.scale.setScalar(1);
    this._prev.copy(start);
    this.soundFx?.playCardFlip();
    this._state = {
      t: 0, duration: 1.3, speedMult: Math.max(0.5, speedMult), isChance, start, slide, target, startQ, endQ, endScale, camera,
      // target dùng chung nên đường bay tự bám máy quay
      curve: new THREE.CubicBezierCurve3(slide, c1, c2, target),
      spark: 0, burst: false, bend: 0, bendV: 0, onDone
    };
  }

  update(dt) {
    const st = this._state;
    if (!st) return;
    const h = dt * st.speedMult;
    st.t += h;
    const p = Math.min(1, st.t / st.duration);
    const m = this.cardMesh;
    if (st.camera) st.endScale = this._aim(st.camera, st.target, st.endQ);
    if (p < 0.2) {
      const k = smooth(p / 0.2);
      m.position.lerpVectors(st.start, st.slide, k);
      m.position.y += Math.sin(k * Math.PI) * 0.12;
    } else if (p < 0.74) {
      const k = smooth((p - 0.2) / 0.54);
      st.curve.getPoint(k, this._tmp);
      m.position.copy(this._tmp);
      m.quaternion.slerpQuaternions(st.startQ, st.endQ, smooth(k * 1.15));
      this._spin.setFromAxisAngle(this._axisZ, Math.PI * 2 * smooth(k * 1.02));
      m.quaternion.multiply(this._spin);
      m.scale.setScalar(THREE.MathUtils.lerp(1, st.endScale, smooth(k)));
      if (st.t - st.spark > 0.05) { st.spark = st.t; this.particlePool?.spawnDust(this._tmp, 2, st.isChance ? 0xfbbf24 : 0x7dd3fc); }
    } else {
      const k = (p - 0.74) / 0.26;
      m.position.copy(st.target);
      m.quaternion.copy(st.endQ);
      this._spin.setFromAxisAngle(this._axisY, Math.sin(k * 9) * 0.035 * (1 - k));
      m.quaternion.multiply(this._spin);
      if (!st.burst) { st.burst = true; this.particlePool?.spawnBurstRing(st.target, st.isChance ? 0xf59e0b : 0x38bdf8, 16); }
      const s = k < 0.62 ? 1 + 0.06 * Math.exp(-7 * k) * Math.cos(k * 24) : Math.max(0.03, 1 - smooth((k - 0.62) / 0.38));
      m.scale.setScalar(st.endScale * s);
    }
    // Giấy cong theo tốc độ bay, thả ra thì rung rồi phẳng
    const v = this._prev.distanceTo(m.position) / Math.max(1e-3, h);
    this._prev.copy(m.position);
    const goal = clamp(v * 0.028, 0, 0.75);
    st.bendV += ((goal - st.bend) * 210 - st.bendV * 13) * Math.min(h, 0.03);
    st.bend += st.bendV * Math.min(h, 0.03);
    this.uBend.value = st.bend;
    this.uTwist.value = st.bend * 0.8;
    if (p >= 1) {
      m.visible = false;
      const cb = st.onDone;
      this._state = null;
      cb?.();
    }
  }
}
