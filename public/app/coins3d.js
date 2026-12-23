/**
 * coins3d.js — Xu Đông Sơn trên bàn chơi.
 *
 * 1. Ngân quỹ của từng người là các chồng xu thật trên thảm của họ (5 mệnh giá), khớp đúng số dư.
 * 2. Trả tiền: xu bay theo đường ném xiên (cùng một gia tốc g), lộn quanh trục ngang, rơi xuống ô,
 *    nảy, lắc tròn rồi nằm phẳng, sau đó được hất tiếp tới thảm người nhận hoặc lên bản đồ.
 * Chỉ hiển thị: số dư do máy chủ quyết định, ở đây chỉ vẽ lại.
 */
import * as THREE from 'three';

export const SEATS = [
  { x: 0.0, z: 34.4, rotY: 0.0 },
  { x: -34.4, z: 0.0, rotY: -Math.PI / 2 },
  { x: 0.0, z: -34.4, rotY: Math.PI },
  { x: 34.4, z: 0.0, rotY: Math.PI / 2 }
];
export const FELT_TOP_Y = 0.242;

const DENOMS = [500, 100, 50, 20, 10];
/** r: bán kính; h: bề dày; stacks: vị trí các chồng trên khay giữa (u ngang, d về phía người chơi). */
const SPEC = {
  500: { cell: 0, r: 1.02, h: 0.2, keep: 0, stacks: [[-2.55, -1.5], [-2.55, 0.72], [-0.35, 0.72]] },
  100: { cell: 1, r: 0.94, h: 0.19, keep: 6, stacks: [[-0.4, -1.5], [1.65, 0.72]] },
  50: { cell: 2, r: 0.86, h: 0.18, keep: 4, stacks: [[1.6, -1.5]] },
  20: { cell: 3, r: 0.8, h: 0.17, keep: 5, stacks: [[3.5, -1.5]] },
  10: { cell: 4, r: 0.74, h: 0.16, keep: 5, stacks: [[5.3, -1.5]] }
};
const MAX_PER_STACK = 12;
const CAP_FULL = 260;
const CAP_INNER = 620;
const MAX_FLY = 96;
const G = 48;
const UP = new THREE.Vector3(0, 1, 0);

const hash = (n) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

/** Tách số dư thành xu: giữ một ít xu lẻ cho dễ nhìn, còn lại quy ra xu lớn. Tổng luôn khớp (làm tròn 10). */
export function splitCash(cash) {
  let rem = Math.max(0, Math.floor((Number(cash) || 0) / 10) * 10);
  const out = { 500: 0, 100: 0, 50: 0, 20: 0, 10: 0 };
  for (const d of [10, 20, 50, 100]) {
    for (let i = 0; i < SPEC[d].keep && rem >= d * 2; i++) {
      out[d]++;
      rem -= d;
    }
  }
  for (const d of DENOMS) {
    const n = Math.floor(rem / d);
    out[d] += n;
    rem -= n * d;
  }
  return out;
}

/** Chọn các xu sẽ bay cho một khoản tiền: đúng tổng, từ 4 đến 14 xu. */
export function coinsForAmount(amount, minN = 4, maxN = 14) {
  let rem = Math.max(10, Math.round(Math.abs(Number(amount) || 0) / 10) * 10);
  const list = [];
  for (const d of DENOMS) {
    while (rem >= d && list.length < maxN) {
      list.push(d);
      rem -= d;
    }
  }
  const change = { 500: [100, 100, 100, 100, 100], 100: [50, 50], 50: [20, 20, 10], 20: [10, 10] };
  while (list.length < minN) {
    const i = list.findIndex((d) => change[d]);
    if (i < 0) break;
    list.splice(i, 1, ...change[list[i]]);
  }
  return list.slice(0, maxN);
}

function coinGeometry(seg, full) {
  // Đường sinh (r, y) với y ∈ [-0.5, 0.5]; mặt lõm nhẹ, gờ tròn, vát cạnh
  const face = [[0, 0.4], [0.86, 0.4], [0.9, 0.5], [0.955, 0.5]];
  const side = [[0.955, 0.5], [1, 0.32], [1, -0.32], [0.955, -0.5]];
  const pos = [];
  const nor = [];
  const uv = [];
  const idx = [];
  const add = (prof, isFace, flip) => {
    for (let i = 0; i < prof.length - 1; i++) {
      const [r0, y0] = prof[i];
      const [r1, y1] = prof[i + 1];
      const base = pos.length / 3;
      const len = Math.hypot(r1 - r0, y1 - y0) || 1;
      const nr = isFace ? 0 : -(y1 - y0) / len;
      const ny = isFace ? 1 : (r1 - r0) / len;
      for (let k = 0; k <= seg; k++) {
        const a = (k / seg) * Math.PI * 2;
        const c = Math.cos(a);
        const s = Math.sin(a);
        for (const [r, y] of [[r0, y0], [r1, y1]]) {
          pos.push(c * r, flip ? -y : y, s * r);
          if (isFace) {
            nor.push(0, flip ? -1 : 1, 0);
            uv.push((192 + c * r * 176) / 1920, (192 + (flip ? -s : s) * r * 176) / 480);
          } else {
            nor.push(c * Math.abs(nr), Math.abs(y) > 0.4 ? Math.sign(y) * 0.55 : 0, s * Math.abs(nr));
            const w = 1 - Math.abs(((k / seg) * 2) % 2 - 1);
            uv.push((8 + w * 368) / 1920, (396 + (0.5 - y) * 72) / 480);
          }
        }
      }
      for (let k = 0; k < seg; k++) {
        const p = base + k * 2;
        if (isFace && i === 0) idx.push(...(flip ? [p, p + 1, p + 3] : [p, p + 3, p + 1]));
        else idx.push(...(flip ? [p, p + 1, p + 2, p + 1, p + 3, p + 2] : [p, p + 2, p + 1, p + 1, p + 2, p + 3]));
      }
    }
  };
  if (full) {
    add(face, true, false);
    add(face, true, true);
  }
  add(side, false, false);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}

export class CoinTable3D {
  constructor(scene, stage, { particlePool = null, soundFx = null, fontStack = 'sans-serif', lite = false } = {}) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;
    this.fontStack = fontStack;
    this.speed = 1;
    this.banks = new Map();
    this.hitTargets = [];
    this.fly = [];
    this._dirty = true;
    this._lastClink = 0;
    this._now = 0;

    const o = { flipY: false };
    const mat = new THREE.MeshStandardMaterial({
      map: stage.tex('xu_mau', { srgb: true, ...o }),
      normalMap: stage.tex('xu_n', o),
      normalScale: new THREE.Vector2(0.8, -0.8),
      roughnessMap: stage.tex('xu_orm', o),
      metalnessMap: stage.tex('xu_orm', o),
      roughness: 1.05,
      metalness: 0.62,
      color: new THREE.Color(1.3, 1.27, 1.2)
    });
    mat.name = 'MAT_XU_DONG_SON';
    mat.onBeforeCompile = (sh) => {
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nattribute float aCell;')
        .replace(
          '#include <uv_vertex>',
          '#include <uv_vertex>\nfloat cellU = aCell * 0.2;\nvMapUv.x += cellU; vNormalMapUv.x += cellU; vRoughnessMapUv.x += cellU; vMetalnessMapUv.x += cellU;'
        );
    };
    this.material = mat;
    const mk = (geo, cap) => {
      const m = new THREE.InstancedMesh(geo, mat, cap);
      geo.setAttribute('aCell', new THREE.InstancedBufferAttribute(new Float32Array(cap), 1).setUsage(THREE.DynamicDrawUsage));
      m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      m.frustumCulled = false;
      m.castShadow = true;
      m.receiveShadow = true;
      m.count = 0;
      m.raycast = () => {};
      scene.add(m);
      return m;
    };
    this.full = mk(coinGeometry(lite ? 18 : 28, true), CAP_FULL);
    this.inner = mk(coinGeometry(lite ? 14 : 20, false), CAP_INNER);

    this._m = new THREE.Matrix4();
    this._q = new THREE.Quaternion();
    this._q2 = new THREE.Quaternion();
    this._p = new THREE.Vector3();
    this._s = new THREE.Vector3();
    this._axis = new THREE.Vector3();
  }

  setSpeedMultiplier(mult = 1) {
    this.speed = Math.max(0.5, Number(mult) || 1);
  }

  // ---------------------------------------------------------------- ngân quỹ trên thảm
  _bank(playerId, seatIdx, color) {
    let b = this.banks.get(playerId);
    if (b) return b;
    const seat = SEATS[seatIdx % 4];
    const group = new THREE.Group();
    group.position.set(seat.x, FELT_TOP_Y, seat.z);
    group.rotation.y = seat.rotY;
    this.scene.add(group);

    // Biển đồng ghi tổng tiền, nghiêng về phía người chơi
    const canvas = document.createElement('canvas');
    canvas.width = 640;
    canvas.height = 128;
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    const plate = new THREE.Mesh(
      new THREE.BoxGeometry(6.6, 0.16, 1.32),
      [0, 0, 1, 0, 0, 0].map((f) =>
        f
          ? new THREE.MeshStandardMaterial({ map: tex, roughness: 0.42, metalness: 0.1 })
          : (this._edgeMat ||= new THREE.MeshStandardMaterial({ color: 0xc9973c, roughness: 0.32, metalness: 0.95 }))
      )
    );
    plate.position.set(1.4, 0.26, 3.1);
    plate.rotation.x = 0.3;
    plate.castShadow = true;
    plate.receiveShadow = true;
    plate.userData = { playmatAction: 'money', playerId, denom: 0, count: 0, baseY: plate.position.y };
    group.add(plate);

    b = { id: playerId, seat, color, group, plate, canvas, tex, target: null, shown: 0, label: 0, labelFrom: 0, labelT: 1, inflight: 0, waitT: 0, coins: new Map(), hits: {}, hop: null };
    for (const d of DENOMS) {
      const sp = SPEC[d];
      const hit = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), (this._hitMat ||= new THREE.MeshBasicMaterial({ visible: false })));
      hit.position.set(sp.stacks[0][0], 0, sp.stacks[0][1]);
      hit.userData = { playmatAction: 'money', denom: d, count: 0, cash: 0, playerId, baseY: 0 };
      hit.visible = false;
      group.add(hit);
      b.hits[d] = hit;
    }
    this.banks.set(playerId, b);
    this.hitTargets.push(plate, ...Object.values(b.hits));
    return b;
  }

  /** Đồng bộ số dư theo trạng thái ván. */
  syncPlayers(players = [], colorHexOf = () => '#C8102E') {
    const alive = new Set();
    players.slice(0, 4).forEach((p, i) => {
      if (p.bankrupt) return;
      alive.add(p.id);
      this._bank(p.id, i, colorHexOf(p, i));
      this.setCash(p.id, p.money ?? p.cash ?? 0);
    });
    for (const [id, b] of this.banks) {
      if (alive.has(id)) continue;
      this.scene.remove(b.group);
      this.hitTargets = this.hitTargets.filter((h) => h.userData.playerId !== id);
      b.tex.dispose();
      this.banks.delete(id);
      this._dirty = true;
    }
  }

  setCash(playerId, cash) {
    const b = this.banks.get(playerId);
    if (!b) return;
    const v = Math.max(0, Math.round(Number(cash) || 0));
    if (b.target === v) return;
    b.target = v;
    // Tiền vào mà xu còn đang bay: đợi xu tới nơi rồi chồng mới cao lên
    if (v > b.shown && b.inflight > 0) {
      b.waitT = 3.2;
      return;
    }
    this._applyCash(b);
  }

  _applyCash(b) {
    b.waitT = 0;
    const landed = b.justLanded || 0;
    b.justLanded = 0;
    const want = splitCash(b.target);
    const first = b.shown === 0 && b.coins.size === 0;
    let order = 0;
    for (const d of DENOMS) {
      const sp = SPEC[d];
      const cap = sp.stacks.length * MAX_PER_STACK;
      const n = Math.min(cap, want[d]);
      for (let k = 0; k < cap; k++) {
        const key = d * 100 + k;
        const c = b.coins.get(key);
        if (k < n && (!c || c.leaving)) {
          const st = Math.floor(k / MAX_PER_STACK);
          const lvl = k % MAX_PER_STACK;
          const j = key * 3.7 + b.seat.x + b.seat.z * 1.3;
          b.coins.set(key, {
            d, k, lvl, st,
            u: sp.stacks[st][0] + (hash(j) - 0.5) * 0.09,
            v: sp.stacks[st][1] + (hash(j + 1) - 0.5) * 0.09,
            yaw: (hash(j + 2) - 0.5) * 0.5,
            y: (lvl + 0.5) * sp.h,
            dy: first ? 5 + lvl * 0.5 : landed ? 0.35 : 2.4 + lvl * 0.12,
            vy: 0,
            delay: first ? order * 0.022 : (order % 8) * 0.03,
            leaving: 0,
            quiet: landed > 0
          });
          order++;
        } else if (k >= n && c && !c.leaving) {
          c.leaving = 0.0001;
          c.delay = 0;
        }
      }
      const hit = b.hits[d];
      const vis = Math.min(MAX_PER_STACK, n);
      hit.visible = n > 0;
      hit.scale.set(sp.r * 2, Math.max(0.3, vis * sp.h), sp.r * 2);
      hit.position.y = (vis * sp.h) / 2;
      hit.userData.count = want[d];
      hit.userData.cash = b.target;
      hit.userData.baseY = hit.position.y;
    }
    b.plate.userData.cash = b.target;
    b.labelFrom = first ? 0 : b.label;
    b.labelT = 0;
    b.shown = b.target;
    this._dirty = true;
  }

  _drawPlate(b, value) {
    const ctx = b.canvas.getContext('2d');
    const { width: w, height: h } = b.canvas;
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#2B1712');
    g.addColorStop(1, '#170B08');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#D9A441';
    ctx.lineWidth = 5;
    ctx.strokeRect(9, 9, w - 18, h - 18);
    ctx.fillStyle = b.color;
    ctx.fillRect(20, 20, 26, h - 40);
    // hình xu nhỏ
    ctx.beginPath();
    ctx.arc(104, h / 2, 34, 0, Math.PI * 2);
    ctx.fillStyle = '#E8B94C';
    ctx.fill();
    ctx.strokeStyle = '#7A4A08';
    ctx.lineWidth = 5;
    ctx.stroke();
    ctx.fillStyle = '#7A4A08';
    ctx.fillRect(92, h / 2 - 12, 24, 24);
    ctx.fillStyle = '#FFE9B0';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `800 82px ${this.fontStack}`;
    ctx.fillText(Math.round(value).toLocaleString('vi-VN'), 370, h / 2 + 5);
    b.tex.needsUpdate = true;
  }

  /** Điểm rơi trên thảm của người chơi (đỉnh chồng xu theo mệnh giá), toạ độ thế giới. */
  bankPoint(playerId, denom = 100) {
    const b = this.banks.get(playerId);
    if (!b) return null;
    const sp = SPEC[denom] || SPEC[100];
    let n = 0;
    for (const c of b.coins.values()) if (c.d === denom && !c.leaving && c.st === 0) n++;
    const [u, d] = sp.stacks[0];
    return b.group.localToWorld(new THREE.Vector3(u, (n + 0.5) * sp.h, d));
  }

  /** Chạm vào chồng xu: cả chồng nhún lên. */
  poke(playerId) {
    const b = this.banks.get(playerId);
    if (b) b.hop = 0;
  }

  // ---------------------------------------------------------------- xu bay
  /**
   * Chuỗi chặng bay. Mỗi điểm: { pos, playerId } — playerId nghĩa là chồng xu trên thảm người đó.
   * Điểm giữa là nơi xu rơi xuống, nảy, nằm phẳng rồi được hất tiếp; quick: chỉ nảy một cái rồi bay tiếp.
   * onTouch gọi mỗi khi một xu chạm đích. Trả về lời hứa xong khi đồng xu CUỐI CÙNG đã chạm đích,
   * để việc nhận hàng (đất nhô lên, công trình mọc, tiền cộng vào) luôn xảy ra sau khi trả tiền.
   */
  transfer(points, { amount = 0, count = 0, stagger = 0.055, accentHex = 0xfacc15, onArrive = null, onTouch = null, quick = false } = {}) {
    const pts = points.filter((p) => p && (p.pos || (p.playerId && this.banks.has(p.playerId))));
    if (pts.length < 2) {
      onArrive?.();
      return Promise.resolve();
    }
    const batch = { left: 0, onTouch };
    const landed = new Promise((res) => { batch.done = res; });
    const list = amount ? coinsForAmount(amount) : new Array(Math.max(1, count || 6)).fill(100);
    const last = pts[pts.length - 1];
    list.forEach((denom, i) => {
      if (this.fly.length >= MAX_FLY) return;
      const stops = pts.map((p, k) => {
        if (p.playerId) return { ground: false, pos: this.bankPoint(p.playerId, denom), playerId: p.playerId };
        const a = i * 2.4 + Math.random() * 0.5;
        const rr = k === 0 ? 0.25 : 0.35 + 0.34 * Math.sqrt(i);
        return { ground: k > 0, pos: new THREE.Vector3(p.pos.x + Math.cos(a) * rr, p.pos.y, p.pos.z + Math.sin(a) * rr) };
      });
      if (last.playerId) this.banks.get(last.playerId).inflight++;
      const c = { denom, stops, leg: -1, t: -i * stagger, accentHex, lead: i === 0, onArrive: i === list.length - 1 ? onArrive : null, batch, quick, yaw: Math.random() * 6.28 };
      this._nextLeg(c, true);
      this.fly.push(c);
      batch.left++;
    });
    if (!batch.left) batch.done();
    return landed;
  }

  _touchEnd(c) {
    if (c.touched) return;
    c.touched = true;
    c.batch.onTouch?.(c.lead);
    if (--c.batch.left <= 0) c.batch.done();
  }

  /** Bấm "Tua nhanh": mọi xu đang bay coi như đã tới nơi. */
  finishAll() {
    for (const c of this.fly.splice(0)) {
      this._touchEnd(c);
      this._arrive(c);
    }
    this._dirty = true;
  }

  /** Giữ chữ ký cũ cho các chỗ gọi từ toạ độ tới toạ độ. */
  spawnTransfer(fromPos, toPos, opts = {}) {
    if (!fromPos || !toPos) return Promise.resolve();
    return this.transfer([{ pos: fromPos }, { pos: toPos }], opts);
  }

  _nextLeg(c, keepT = false) {
    c.leg++;
    const a = c.stops[c.leg].pos;
    const s = c.stops[c.leg + 1];
    const b = s.pos;
    const dist = Math.hypot(b.x - a.x, b.z - a.z);
    c.mode = 'air';
    c.T = Math.min(1.18, 0.62 + dist * 0.0095) * (0.97 + Math.random() * 0.06);
    if (!keepT) c.t = 0;
    c.p0 = a.clone();
    c.v = new THREE.Vector3((b.x - a.x) / c.T, (b.y - a.y) / c.T + (G * c.T) / 2, (b.z - a.z) / c.T);
    c.axis = new THREE.Vector3(c.v.z, 0, -c.v.x);
    if (c.axis.lengthSq() < 1e-4) c.axis.set(1, 0, 0);
    c.axis.normalize();
    c.turns = (2 + Math.floor(Math.random() * 3)) * Math.PI;
    c.tilt = s.ground ? 0.24 + Math.random() * 0.22 : 0;
    c.bounces = 0;
  }

  _clink(power = 1) {
    if (this._now - this._lastClink < 0.045) return;
    this._lastClink = this._now;
    this.soundFx?.playCoinClink?.(power);
  }

  _updateFly(c, h) {
    c.t += h;
    if (c.t < 0) return false;
    const sp = SPEC[c.denom];
    const s = c.stops[c.leg + 1];
    const pos = this._p;
    if (c.mode === 'air') {
      const t = Math.min(c.t, c.T);
      pos.set(c.p0.x + c.v.x * t, c.p0.y + c.v.y * t - 0.5 * G * t * t, c.p0.z + c.v.z * t);
      this._q.setFromAxisAngle(c.axis, (c.turns + c.tilt) * (t / c.T)).multiply(this._q2.setFromAxisAngle(UP, c.yaw));
      if (c.t >= c.T) {
        this._clink(c.lead ? 1 : 0.6);
        if (c.leg + 2 >= c.stops.length) this._touchEnd(c);
        if (!s.ground) return this._arrive(c);
        if (c.lead) this.particlePool?.spawnBurstRing(s.pos, c.accentHex, 8);
        // Nảy lên: hệ số hồi phục 0,34; giữ lại một phần vận tốc ngang
        const vImp = G * c.T - c.v.y;
        c.mode = 'bounce';
        c.t = 0;
        c.vb = Math.min(9.5, vImp * 0.34);
        c.T = (2 * c.vb) / G;
        c.p0 = s.pos.clone();
        c.dx = c.v.x * 0.05;
        c.dz = c.v.z * 0.05;
      }
    } else if (c.mode === 'bounce') {
      const t = Math.min(c.t, c.T);
      const u = t / c.T;
      pos.set(c.p0.x + c.dx * u, c.p0.y + c.vb * t - 0.5 * G * t * t, c.p0.z + c.dz * u);
      this._q.setFromAxisAngle(c.axis, c.tilt * (1 - u) + Math.PI * u + c.tilt * u).multiply(this._q2.setFromAxisAngle(UP, c.yaw));
      if (u >= 1) {
        this._clink(0.4);
        if (c.quick && c.leg + 2 < c.stops.length) {
          c.stops[c.leg + 1].pos.set(c.p0.x + c.dx, c.p0.y, c.p0.z + c.dz);
          this._nextLeg(c);
          return false;
        }
        c.mode = 'settle';
        c.t = 0;
        c.phi = Math.atan2(c.axis.z, c.axis.x);
        c.p0.x += c.dx;
        c.p0.z += c.dz;
      }
    } else {
      // Đĩa Euler: góc nghiêng giảm dần, vòng lắc càng lúc càng nhanh rồi nằm phẳng
      const D = 0.34;
      const u = Math.min(1, c.t / D);
      const a = c.tilt * Math.sqrt(1 - u);
      c.phi += h * Math.min(60, 9 / Math.sqrt(Math.max(0.02, a)));
      this._axis.set(Math.cos(c.phi), 0, Math.sin(c.phi));
      pos.set(c.p0.x, c.p0.y + Math.sin(a) * sp.r * 0.8, c.p0.z);
      this._q.setFromAxisAngle(this._axis, a).multiply(this._q2.setFromAxisAngle(UP, c.yaw));
      if (u >= 1) {
        if (c.leg + 2 < c.stops.length) {
          c.stops[c.leg + 1].pos.copy(c.p0);
          this._nextLeg(c);
        } else if (c.t > D + (c.quick ? 0 : 0.28)) {
          const k = Math.min(1, (c.t - D - (c.quick ? 0 : 0.28)) / 0.22);
          c.fade = 1 - k * k;
          if (k >= 1) return this._arrive(c);
        }
      }
    }
    return false;
  }

  _arrive(c) {
    const last = c.stops[c.stops.length - 1];
    if (last.playerId) {
      const b = this.banks.get(last.playerId);
      if (b) {
        b.inflight = Math.max(0, b.inflight - 1);
        b.justLanded = (b.justLanded || 0) + 1;
        if (b.inflight === 0 && b.target !== null && b.target !== b.shown) this._applyCash(b);
      }
    } else if (c.lead) {
      this.particlePool?.spawnBurstRing(last.pos, c.accentHex, 10);
    }
    c.onArrive?.();
    return true;
  }

  // ---------------------------------------------------------------- mỗi khung hình
  _put(mesh, cell, pos, quat, r, h) {
    const i = mesh.count;
    if (i >= mesh.instanceMatrix.count) return;
    this._m.compose(pos, quat, this._s.set(r, h, r));
    mesh.setMatrixAt(i, this._m);
    mesh.geometry.attributes.aCell.array[i] = cell;
    mesh.count = i + 1;
  }

  update(dt) {
    const h = Math.min(0.05, dt) * this.speed;
    this._now += h;
    let moving = this._dirty || this.fly.length > 0;

    for (const b of this.banks.values()) {
      if (b.labelT < 1) {
        b.labelT = Math.min(1, b.labelT + h / 0.7);
        const e = 1 - (1 - b.labelT) ** 3;
        const v = b.labelFrom + (b.shown - b.labelFrom) * e;
        this._tickPlate = (this._tickPlate || 0) + 1;
        if (b.labelT >= 1 || this._tickPlate % 3 === 0) {
          b.label = v;
          this._drawPlate(b, v);
        }
      }
      if (b.waitT > 0) {
        b.waitT -= h;
        if (b.waitT <= 0) {
          b.inflight = 0;
          this._applyCash(b);
        }
      }
      if (b.hop !== null) {
        b.hop += h;
        moving = true;
        if (b.hop > 0.5) b.hop = null;
      }
      for (const [key, c] of b.coins) {
        if (c.leaving) {
          moving = true;
          c.leaving += h;
          c.dy += h * (4 + c.leaving * 60);
          if (c.leaving > 0.2) b.coins.delete(key);
          continue;
        }
        if (c.dy === 0) continue;
        moving = true;
        if ((c.delay -= h) > 0) continue;
        c.vy -= 70 * h;
        c.dy += c.vy * h;
        if (c.dy <= 0) {
          if (!c.quiet) this._clink(0.35);
          c.vy = -c.vy * 0.26;
          c.dy = Math.abs(c.vy) < 1.1 ? 0 : 1e-4;
          if (c.dy === 0) c.vy = 0;
        }
      }
    }
    if (!moving) return;
    this._dirty = false;

    this.full.count = 0;
    this.inner.count = 0;
    for (const b of this.banks.values()) {
      const cy = Math.cos(b.seat.rotY);
      const sy = Math.sin(b.seat.rotY);
      for (const c of b.coins.values()) {
        if (c.delay > 0 && c.dy > 2) continue;
        const sp = SPEC[c.d];
        let y = c.y + c.dy;
        if (b.hop !== null) y += Math.max(0, Math.sin(Math.min(1, Math.max(0, (b.hop - c.lvl * 0.012) / 0.32)) * Math.PI)) * (0.12 + c.lvl * 0.07);
        this._p.set(b.seat.x + c.u * cy + c.v * sy, FELT_TOP_Y + y, b.seat.z - c.u * sy + c.v * cy);
        this._q.setFromAxisAngle(UP, b.seat.rotY + c.yaw);
        const above = b.coins.get(c.d * 100 + c.k + 1);
        const covered = c.lvl < MAX_PER_STACK - 1 && above && !above.leaving && above.dy === 0 && c.dy === 0 && b.hop === null;
        const k = c.leaving ? Math.max(0.05, 1 - (c.leaving / 0.2) ** 3) : 1;
        this._put(covered ? this.inner : this.full, sp.cell, this._p, this._q, sp.r * k, sp.h);
      }
    }
    for (let i = this.fly.length - 1; i >= 0; i--) {
      const c = this.fly[i];
      if (this._updateFly(c, h)) {
        this.fly.splice(i, 1);
        this._dirty = true;
        continue;
      }
      if (c.t < 0 && c.leg === 0 && c.mode === 'air') continue;
      const sp = SPEC[c.denom];
      const k = 0.94 * (c.fade ?? 1);
      this._put(this.full, sp.cell, this._p, this._q, sp.r * k, sp.h * k);
    }
    for (const m of [this.full, this.inner]) {
      m.instanceMatrix.needsUpdate = true;
      m.geometry.attributes.aCell.needsUpdate = true;
    }
  }
}
