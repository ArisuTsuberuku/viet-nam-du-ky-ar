/**
 * wheelRig3d.js — Bàn quay Trống Đồng: phát lại nghiệm vật lí của wheelSim.js lên mô hình 3D.
 *
 * Một lượt quay: vặn núm → mâm tăng tốc, bi được hất lên máng gỗ → bi lăn ngược chiều mâm, mất tốc độ,
 * trượt xuống lòng chảo, va chốt đồng, nảy qua vách ngăn rồi nằm lại đúng ô máy chủ đã báo.
 * Trong lúc núm vặn (0,45 s) máy khách gieo dần các cú búng trong ngân sách vài mili giây mỗi khung hình.
 */
import * as THREE from 'three';
import { WHEEL, simulateSpin, rotorAngle, rotorSpeed } from './wheelSim.js?v=60';

/**
 * Màu các ô trên vòng quay, dùng chung cho trò chơi và trang quét /ar.
 * KHÔNG dùng cặp đỏ và đen: Thầy Linh yêu cầu tránh gợi tới bàn roulette (25/12/2026).
 * Bốn màu vải thổ cẩm đi lần lượt qua các ô thường, mỗi màu ba ô; ô được quay thêm thếp vàng.
 * hi, lo: mép trong và mép ngoài vành số; deep: chỗ tối của hốc bi.
 */
const DIAL_CYCLE = [
  { hi: '#2F66A8', lo: '#1D4680', deep: '#122B52', ink: '#FFFFFF' }, // chàm
  { hi: '#4F8A35', lo: '#356422', deep: '#203F14', ink: '#FFFFFF' }, // lá chuối
  { hi: '#7D4DA3', lo: '#59327A', deep: '#361D4C', ink: '#FFFFFF' }, // tím nếp cẩm
  { hi: '#15857F', lo: '#0C5E5B', deep: '#073A39', ink: '#FFFFFF' } // ngọc
];
const DIAL_BONUS = { hi: '#FFD766', lo: '#DDA02A', deep: '#8E5D10', ink: '#3A2405' };

/** Trả về màu của từng ô theo thứ tự trong segments. */
export function dialColors(segments, doubleSlots = [0, 3]) {
  let k = 0;
  return segments.map((raw, i) => (raw === 'BONUS' || doubleSlots.includes(i) ? DIAL_BONUS : DIAL_CYCLE[k++ % DIAL_CYCLE.length]));
}

const TAU = Math.PI * 2;
const { SLOTS, R_BALL, W_IDLE } = WHEEL;
const STEP = TAU / SLOTS;
const REST = { off: 0, r: 2.48, y: 1.105 };
const T_WINDUP = 0.45;
const UP = new THREE.Vector3(0, 1, 0);

const smooth = (u) => u * u * (3 - 2 * u);

function sectorGeometry() {
  // Dải sáng ôm đúng ô trúng: đáy hốc + vành số, tính tại góc 0 (hướng bắc)
  const prof = [[2.2, 0.965], [2.48, 0.93], [2.78, 0.965], [2.86, 1.045], [3.2, 1.15], [3.52, 1.25]];
  const seg = 8;
  const pos = [];
  const idx = [];
  const half = STEP / 2 - 0.018;
  for (const [r, y] of prof) {
    for (let k = 0; k <= seg; k++) {
      const a = -half + (2 * half * k) / seg;
      pos.push(Math.sin(a) * r, y, -Math.cos(a) * r);
    }
  }
  for (let i = 0; i < prof.length - 1; i++) {
    for (let k = 0; k < seg; k++) {
      const a = i * (seg + 1) + k;
      idx.push(a, a + 1, a + seg + 2, a, a + seg + 2, a + seg + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  return g;
}

export class BronzeDrumRig3D {
  constructor(soundFx = null) {
    this.soundFx = soundFx;
    this.root = null;
    this.rotor = null;
    this.knob = null;
    this.marble = null;
    this.winGlowRing = null;
    this.center = new THREE.Vector3(12.6, 0.62, -12.6);
    this.slotCount = SLOTS;
    this.currentRotorY = Math.PI;
    this._rotorVel = W_IDLE;
    this.lockedSlot = 0;
    this._rest = { ...REST };
    this._spinState = null;
    this._prev = new THREE.Vector3();
    this._axis = new THREE.Vector3(1, 0, 0);
    this._glow = 0;
  }

  setSoundFx(sfx) {
    this.soundFx = sfx;
  }

  attach(drumRoot, worldCenter = { x: 12.6, y: 0.62, z: -12.6 }) {
    const isSameRoot = this.root === drumRoot;
    this.root = drumRoot;
    this.center.set(worldCenter.x, worldCenter.y, worldCenter.z);
    this.rotor = drumRoot.getObjectByName('DRUM_ROTOR') || null;
    this.knob = drumRoot.getObjectByName('DRUM_KNOB') || null;
    this.marble = drumRoot.getObjectByName('DRUM_MARBLE') || null;
    if (isSameRoot) return;

    this.currentRotorY = Math.PI;
    this._rotorVel = W_IDLE;
    if (!this.winGlowRing) {
      this.winGlowRing = new THREE.Mesh(
        sectorGeometry(),
        new THREE.MeshBasicMaterial({
          color: 0xffc94d,
          transparent: true,
          opacity: 0,
          depthWrite: false,
          blending: THREE.AdditiveBlending,
          side: THREE.DoubleSide,
          polygonOffset: true,
          polygonOffsetFactor: -2
        })
      );
      this.winGlowRing.visible = false;
    }
    (this.rotor || drumRoot).add(this.winGlowRing);
    this._applyRotor(0);
    this._placeResting(0);
  }

  _applyRotor(knobExtra = 0) {
    if (this.rotor) this.rotor.rotation.y = this.currentRotorY;
    if (this.knob) this.knob.rotation.y = this.currentRotorY + knobExtra;
  }

  /** Bi nằm yên trong hốc, đi theo mâm đang quay. */
  _placeResting(dRot = 0) {
    if (!this.marble) return;
    const az = this.lockedSlot * STEP + this._rest.off - this.currentRotorY;
    this.marble.position.set(Math.sin(az) * this._rest.r, this._rest.y, -Math.cos(az) * this._rest.r);
    if (dRot) this.marble.rotateOnWorldAxis(UP, dRot);
    this._prev.copy(this.marble.position);
  }

  _roll(x, y, z) {
    const dx = x - this._prev.x;
    const dz = z - this._prev.z;
    const dist = Math.hypot(dx, dz);
    if (dist > 1e-4) {
      this._axis.set(dz / dist, 0, -dx / dist);
      this.marble.rotateOnWorldAxis(this._axis, Math.min(2.6, dist / R_BALL));
    }
    this.marble.position.set(x, y, z);
    this._prev.set(x, y, z);
  }

  setSpeedMultiplier(mult = 1.0) {
    if (this._spinState) this._spinState.speedMult = Math.max(0.5, mult);
  }

  isSpinning() {
    return Boolean(this._spinState);
  }

  spinTo(slotIndex, numberSlotIndex, bonusTriggered = false, onDone = null, speedMult = 1.0) {
    const targetSlot = typeof numberSlotIndex === 'number' ? numberSlotIndex : slotIndex;
    if (!this.root || !this.rotor || !this.marble) {
      if (onDone) onDone();
      return;
    }
    this._glow = 0;
    if (this.winGlowRing) this.winGlowRing.visible = false;
    this.soundFx?.stopBallRollHum?.();

    const dW = 6.0 + Math.random() * 1.4;
    const rotStart = this.currentRotorY;
    const vStart = this._rotorVel;
    const vEnd = W_IDLE + dW;
    // ∫ smoothstep = T/2 nên góc mâm lúc thả bi biết trước chính xác
    const rot0 = rotStart + T_WINDUP * (vStart + vEnd) * 0.5;
    const ballAz = this.lockedSlot * STEP + this._rest.off - rot0;
    const az0 = ((ballAz % TAU) + TAU) % TAU + 0.35 + Math.random() * 0.5;

    this._spinState = {
      phase: 'windup',
      t: 0,
      speedMult: Math.max(0.5, speedMult),
      targetSlot,
      bonusTriggered: Boolean(bonusTriggered),
      hold: bonusTriggered ? 0.62 : 0.42,
      rotStart,
      vStart,
      vEnd,
      base: { rot0, dW, tau: 2.1, az0 },
      result: null,
      fallback: null,
      evt: 0,
      lastCell: null,
      onDone
    };
  }

  /** Gieo thêm vài cú búng trong ngân sách thời gian; trả về true khi đã có quỹ đạo đúng ô. */
  _search(st, budgetMs) {
    if (st.result) return true;
    const t0 = performance.now();
    do {
      const params = { ...st.base, v0: 52 + Math.random() * 20, seed: 1 + Math.floor(Math.random() * 1e9) };
      const probe = simulateSpin(params, { maxT: 4.2, record: false });
      if (!probe || probe.slot !== st.targetSlot) continue;
      if (probe.tEnd < 2.35 && !st.fallback) { st.fallback = params; continue; }
      if (probe.tEnd < 2.35) continue;
      st.result = simulateSpin(params, { maxT: 4.2, record: true });
      if (st.result) return true;
    } while (performance.now() - t0 < budgetMs);
    return false;
  }

  _playEvents(st, t) {
    const ev = st.result.events;
    while (st.evt < ev.length && ev[st.evt][0] <= t) {
      const [, kind, power] = ev[st.evt++];
      if (kind === 'stud') this.soundFx?.playDeflectorClack?.(0.35 + 0.65 * power);
      else if (kind === 'fret') this.soundFx?.playPocketBounce?.(0.3 + 0.7 * power);
      else if (power > 0.35) this.soundFx?.playPocketBounce?.(0.35 * power);
    }
  }

  update(dt) {
    if (!this.rotor || !this.marble) return;
    const st = this._spinState;

    if (!st) {
      this._rotorVel = THREE.MathUtils.lerp(this._rotorVel, W_IDLE, 1 - Math.exp(-3.5 * dt));
      const d = this._rotorVel * dt;
      this.currentRotorY += d;
      this._applyRotor();
      this._placeResting(d);
      if (this.winGlowRing?.visible) {
        this._glow = Math.max(0, this._glow - dt * 0.55);
        this.winGlowRing.material.opacity = this._glow * 0.34;
        if (this._glow <= 0) this.winGlowRing.visible = false;
      }
      return;
    }

    const h = Math.min(0.06, dt) * st.speedMult;
    st.t += h;

    if (st.phase === 'windup') {
      this._search(st, 7);
      const u = Math.min(1, st.t / T_WINDUP);
      const s = u * u * u - 0.5 * u * u * u * u;
      this.currentRotorY = st.rotStart + T_WINDUP * (st.vStart * u + (st.vEnd - st.vStart) * s);
      this._rotorVel = st.vStart + (st.vEnd - st.vStart) * smooth(u);
      this._applyRotor(TAU * smooth(u) * 0.5);
      // Bi được hất từ hốc lên máng: cung ném thấp, chạm máng đúng lúc mâm đạt tốc độ
      const from = this.lockedSlot * STEP + this._rest.off - this.currentRotorY;
      const fromAz = Math.atan2(Math.sin(from - st.base.az0), Math.cos(from - st.base.az0));
      const w = smooth(Math.max(0, (u - 0.18) / 0.82));
      const az = st.base.az0 + fromAz * (1 - w);
      const r = this._rest.r + (4.205 - this._rest.r) * w;
      const y = this._rest.y + (1.93 - this._rest.y) * w + Math.sin(Math.PI * w) * 0.95;
      this._roll(Math.sin(az) * r, y, -Math.cos(az) * r);
      if (u < 1) return;
      // Hết thời gian vặn núm mà chưa tìm ra (hiếm): tìm nốt trong một nhịp
      if (!st.result && !this._search(st, 260) && st.fallback) {
        st.result = simulateSpin(st.fallback, { maxT: 4.2, record: true });
      }
      if (!st.result) { this._finish(st); return; }
      st.phase = 'roll';
      st.t = st.t - T_WINDUP;
      this.soundFx?.startBallRollHum?.();
    }

    const res = st.result;
    this.currentRotorY = rotorAngle(res.sp, st.t);
    this._rotorVel = rotorSpeed(res.sp, st.t);
    this._applyRotor(Math.PI);

    if (st.phase === 'roll') {
      const f = st.t * res.rate;
      const n = res.samples.length / 3;
      const i = Math.min(n - 2, Math.floor(f));
      const a = Math.min(1, f - i);
      const S = res.samples;
      const p = i * 3;
      const x = S[p] + (S[p + 3] - S[p]) * a;
      const y = S[p + 1] + (S[p + 4] - S[p + 1]) * a;
      const z = S[p + 2] + (S[p + 5] - S[p + 2]) * a;
      const v = Math.hypot(S[p + 3] - S[p], S[p + 5] - S[p + 2]) * res.rate;
      this._roll(x, y, z);
      this._playEvents(st, st.t);
      if (st.t < res.tDrop) this.soundFx?.updateBallRollHum?.(Math.min(1, Math.max(0.12, v / 62)));
      else if (!st.humOff) { st.humOff = true; this.soundFx?.stopBallRollHum?.(); }
      if (Math.hypot(x, z) < 3.5) {
        const cell = Math.floor((Math.atan2(x, -z) + this.currentRotorY) / STEP + 0.5);
        if (st.lastCell !== null && cell !== st.lastCell) this.soundFx?.playSlotTick?.(0.4);
        st.lastCell = cell;
      }
      if (st.t < res.tEnd) return;
      st.phase = 'hold';
      st.tHold = 0;
      this.lockedSlot = st.targetSlot;
      this._rest = { off: res.off, r: res.rRest, y: res.yRest };
      this.soundFx?.playPocketBounce?.(0.25);
      if (st.bonusTriggered) this.soundFx?.playDrumBonusChime?.();
      if (this.winGlowRing) {
        this.winGlowRing.rotation.y = -st.targetSlot * STEP;
        this.winGlowRing.visible = true;
      }
    }

    st.tHold += h;
    this._placeResting(this._rotorVel * h);
    this._glow = Math.min(1, st.tHold / 0.12);
    if (this.winGlowRing) this.winGlowRing.material.opacity = this._glow * (0.26 + 0.16 * Math.sin(st.tHold * 15));
    if (st.tHold >= st.hold) this._finish(st);
  }

  _finish(st) {
    this.soundFx?.stopBallRollHum?.();
    this.lockedSlot = st.targetSlot;
    this._spinState = null;
    st.onDone?.();
  }
}
