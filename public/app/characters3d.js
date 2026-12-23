/**
 * characters3d.js — Chuyển động của nhân vật quân cờ (dùng chung cho mọi nhân vật trong public/models/nhan_vat/).
 *
 * Nhân vật gồm các khúc cứng nối bằng khớp (quy ước ở scripts/nhan_vat/README.md). Mỗi động tác chỉ cho ra góc đích
 * của từng khớp; mọi khớp bám theo góc đích bằng lò xo tới hạn nên đổi động tác giữa chừng vẫn liền mạch.
 */
import * as THREE from 'three';

const JOINTS = ['BODY', 'HEAD', 'ARM_L', 'ARM_R', 'LEG_L', 'LEG_R', 'SKIRT_F', 'SKIRT_B', 'PROP', 'CAPE'];
const TAU = Math.PI * 2;
/** Quãng đường (tính theo cỡ gốc của nhân vật) của một chu kì hai bước chân. */
export const STRIDE = 1.12;

export class CharacterRig {
  /** root: bản sao nhóm NV trong tệp .glb; def: dòng khai trong data/characters.json */
  constructor(root, def = {}) {
    this.root = root;
    this.def = def;
    this.arm = root.userData?.tay || [1, 1];
    this.j = {};
    root.traverse((o) => {
      const k = JOINTS.find((n) => o.name === `NV_${n}`);
      if (!k) return;
      // Chuẩn: góc nghỉ bằng 0, chỉ xoay quanh khớp
      this.j[k] = { o, y0: o.position.y, z0: o.position.z, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, tx: 0, ty: 0, tz: 0 };
    });
    this.lift = 0; // độ cao thêm của cả người (nhún)
    this.phase = Math.random() * TAU;
    this.dist = 0;
    this.state = 'idle';
    this.emote = null;
    this.t = Math.random() * 10;
    this._look = { t: 2 + Math.random() * 3, y: 0, x: 0 };
  }

  /** Diễn cảm xúc ngắn đè lên động tác đứng: 'cheer' | 'sad' | 'wave'. */
  play(name, sec = 1.4) {
    this.emote = { name, t: 0, sec };
  }

  _set(k, x = 0, y = 0, z = 0) {
    const q = this.j[k];
    if (q) { q.tx = x; q.ty = y; q.tz = z; }
  }

  /**
   * state: idle | active | walk | sit | row | air ; move: quãng đường vừa đi (để bước chân khớp mặt đất).
   */
  update(dt, state, { move = 0, tilt = 0 } = {}) {
    this.t += dt;
    const t = this.t;
    const [aL, aR] = this.arm;
    let st = state;
    if (this.emote) {
      this.emote.t += dt;
      if (this.emote.t > this.emote.sec) this.emote = null;
      else if (st === 'idle' || st === 'active') st = this.emote.name;
    }
    if (st !== this.state) { this.state = st; if (st === 'walk') this.dist = 0; }
    let lift = 0;
    let stiff = 14; // độ gấp của lò xo khớp
    for (const k of JOINTS) this._set(k);

    if (st === 'walk') {
      stiff = 38;
      this.dist += move;
      const p = (this.dist / STRIDE) * TAU;
      const s = Math.sin(p);
      const c = Math.cos(p);
      const A = 0.78;
      this._set('LEG_L', -s * A, 0, 0.02);
      this._set('LEG_R', s * A, 0, -0.02);
      this._set('ARM_L', s * 0.92 * aL + 0.05, 0, 0.10 * aL);
      this._set('ARM_R', -s * 0.92 * aR + 0.05, 0, -0.10 * aR);
      this._set('BODY', 0.09, s * 0.13, -c * 0.035);
      this._set('HEAD', -0.02 + Math.abs(c) * 0.03, -s * 0.07, c * 0.05);
      // Vạt trước bị đùi đẩy ra, vạt sau bay theo chân sau
      this._set('SKIRT_F', -0.10 - Math.abs(s) * 0.42, 0, s * 0.05);
      this._set('SKIRT_B', 0.16 + Math.abs(s) * 0.40, 0, s * 0.05);
      this._set('CAPE', 0.55 + 0.12 * Math.sin(p * 2), 0, s * 0.06);
      this._set('PROP', Math.sin(p * 2 + 0.6) * 0.05, 0, s * 0.04);
      // Hai chân dạng ra thì hông hạ xuống đúng bằng phần chân nghiêng, bàn chân luôn sát đất
      lift = -(this.j.LEG_L?.y0 || 0.4) * (1 - Math.cos(A * s)) * 0.82;
    } else if (st === 'sit' || st === 'row') {
      const b = Math.sin(t * 9) * 0.012;
      if (st === 'sit') {
        this._set('LEG_L', -1.42, 0, 0.05);
        this._set('LEG_R', -1.42, 0, -0.05);
        this._set('SKIRT_F', -1.30, 0, 0);
        this._set('SKIRT_B', 0.30, 0, 0);
        this._set('CAPE', 0.16, 0, 0);
        this._set('ARM_L', -0.62 * Math.max(0.35, aL) + b, 0, 0.05);
        this._set('ARM_R', -0.34 * aR + b, 0, -0.03);
      } else {
        // Đứng chèo ở đuôi thuyền: đẩy mái chèo tới lui, người ngả theo
        const s = Math.sin(t * 3.4);
        const c = Math.cos(t * 3.4);
        this._set('LEG_L', -0.26, 0, 0.04);
        this._set('LEG_R', 0.20, 0, -0.04);
        this._set('BODY', 0.12 + s * 0.15, s * 0.16, 0);
        this._set('ARM_R', -0.15 - s * 0.42, 0, -0.10);
        this._set('ARM_L', -0.75 - s * 0.38, 0, -0.28);
        this._set('PROP', 0.30 + s * 0.34, 0, -0.18 + c * 0.08);
        lift = 0.012 * c;
      }
      if (st === 'sit') this._set('BODY', -0.03 + b, 0, tilt * 0.5);
      this._set('HEAD', 0.02 + Math.sin(t * 1.3) * 0.04, Math.sin(t * 0.8) * 0.30, tilt * 0.6);
    } else if (st === 'air') {
      this._set('LEG_L', -0.5, 0, 0.16);
      this._set('LEG_R', 0.35, 0, -0.16);
      this._set('ARM_L', 0, 0, 1.7 * Math.max(0.3, aL));
      this._set('ARM_R', 0, 0, -1.7 * Math.max(0.2, aR));
      this._set('SKIRT_F', -0.5);
      this._set('SKIRT_B', 0.6);
      this._set('CAPE', 0.9);
      this._set('HEAD', -0.18);
    } else if (st === 'cheer' && this.def.cheer === 'salute') {
      // Nhân vật lịch sử mừng trang nghiêm: cúi chào rồi ngẩng lên, tay đưa nhẹ, hai chân đứng yên
      const e = this.emote ? this.emote.t / this.emote.sec : 0.4;
      const b = Math.sin(Math.min(1, e * 1.5) * Math.PI);
      this._set('BODY', 0.15 * b);
      this._set('HEAD', 0.20 * b - 0.05 * (1 - b));
      this._set('ARM_L', -0.45 * b * aL, 0, 0.10 * aL);
      this._set('ARM_R', -0.45 * b * aR, 0, -0.10 * aR);
      this._set('SKIRT_B', 0.12 * b);
      this._set('CAPE', 0.10 * b);
      stiff = 10;
    } else if (st === 'cheer') {
      const e = this.emote ? this.emote.t : t;
      const h = Math.abs(Math.sin(e * 7.4));
      lift = h * 0.16;
      const w = Math.sin(e * 14.8) * 0.18;
      this._set('ARM_L', -0.15, 0, (2.45 + w) * Math.max(0.35, aL));
      this._set('ARM_R', -0.15, 0, -(2.45 - w) * Math.max(0.18, aR));
      this._set('LEG_L', 0, 0, 0.16 * h);
      this._set('LEG_R', 0, 0, -0.16 * h);
      this._set('HEAD', -0.16, w * 0.5, 0);
      this._set('SKIRT_F', -0.25 * h);
      this._set('SKIRT_B', 0.25 * h);
      this._set('CAPE', 0.3 * h);
      stiff = 24;
    } else if (st === 'sad') {
      const e = this.emote ? this.emote.t : t;
      this._set('HEAD', 0.36, Math.sin(e * 4.6) * 0.16, 0);
      this._set('BODY', 0.12);
      this._set('ARM_L', 0.10 * aL, 0, -0.05 * aL);
      this._set('ARM_R', 0.10 * aR, 0, 0.05 * aR);
    } else {
      const lively = st === 'active' ? 1 : 0;
      const br = Math.sin(t * (1.9 + lively * 0.7));
      this._look.t -= dt;
      if (this._look.t < 0) {
        this._look.t = 1.4 + Math.random() * 3.2;
        this._look.y = Math.random() < 0.4 ? 0 : (Math.random() - 0.5) * 0.9;
        this._look.x = (Math.random() - 0.4) * 0.16;
      }
      this._set('HEAD', this._look.x + br * 0.015, this._look.y, br * 0.02 * (1 + lively));
      this._set('BODY', 0, lively * Math.sin(t * 2.2) * 0.07, lively * Math.sin(t * 2.2) * 0.03);
      this._set('ARM_L', br * 0.03, 0, 0.03 + br * 0.02);
      this._set('ARM_R', -br * 0.03 * aR, 0, -0.02 * aR);
      this._set('SKIRT_F', -0.02 - 0.02 * Math.sin(t * 1.4));
      this._set('SKIRT_B', 0.02 + 0.02 * Math.sin(t * 1.4 + 1));
      this._set('CAPE', 0.05 + 0.03 * Math.sin(t * 1.4));
      if (lively) {
        lift = Math.abs(Math.sin(t * 2.2)) * 0.022;
        if (this.def.active === 'drum') {
          stiff = 30;
          const b = t * 9.2;
          this._set('ARM_L', -0.34 * Math.max(0, Math.sin(b)), 0, 0);
          this._set('ARM_R', -0.34 * Math.max(0, -Math.sin(b)), 0, 0);
        } else if (this.def.active === 'swing') {
          this._set('ARM_R', Math.sin(t * 2.2) * 0.07, 0, Math.sin(t * 2.2 + 0.6) * 0.06);
          this._set('PROP', 0, 0, Math.sin(t * 2.2) * 0.07);
        }
      }
    }

    // Lò xo tới hạn cho từng góc khớp
    const w = stiff;
    const n = Math.min(4, Math.max(1, Math.ceil(dt * w * 1.2)));
    const h = Math.min(dt, 0.1) / n;
    for (const q of Object.values(this.j)) {
      for (let i = 0; i < n; i++) {
        q.vx += (w * w * (q.tx - q.x) - 2 * w * q.vx) * h; q.x += q.vx * h;
        q.vy += (w * w * (q.ty - q.y) - 2 * w * q.vy) * h; q.y += q.vy * h;
        q.vz += (w * w * (q.tz - q.z) - 2 * w * q.vz) * h; q.z += q.vz * h;
      }
      q.o.rotation.set(q.x, q.y, q.z);
    }
    this.lift += (lift - this.lift) * (1 - Math.exp(-(st === 'walk' ? 60 : 18) * dt));
    // Thân ngả thì đầu và tay đi theo (các khúc là anh em, không phải con của thân)
    const b = this.j.BODY;
    if (b) {
      for (const [k, hgt] of [['HEAD', 0.265], ['ARM_L', 0.21], ['ARM_R', 0.21], ['CAPE', 0.22]]) {
        const q = this.j[k];
        if (!q) continue;
        q.o.position.z = q.z0 + Math.sin(b.x) * hgt;
        q.o.position.y = q.y0 - (1 - Math.cos(b.x)) * hgt;
        if (k === 'HEAD') q.o.position.x = -Math.sin(b.z) * hgt;
      }
      const p = this.j.PROP;
      if (p && p.o.parent === this.root) { p.o.position.z = p.z0 + Math.sin(b.x) * 0.1; p.o.rotation.x += b.x; }
    }
    this.root.position.y = this.lift;
  }
}

/** Vòng màu người chơi dưới chân: nhìn từ trên cao vẫn biết quân của ai. */
export function makeFootRing(hex) {
  const g = new THREE.RingGeometry(0.205, 0.262, 40).rotateX(-Math.PI / 2);
  const m = new THREE.MeshBasicMaterial({ color: hex, transparent: true, opacity: 0.92, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  const o = new THREE.Mesh(g, m);
  o.renderOrder = 3;
  o.raycast = () => {};
  return o;
}
