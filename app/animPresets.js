import * as THREE from 'three';

// ============================================================================
// HÀM NỘI SUY & CHUYỂN ĐỘNG CÓ ĐÀ (ANIMATION PRESETS)
// ============================================================================

export function easeOutBack(x) {
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}

export function easeInOutCubic(x) {
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

/**
 * Nội suy phụ thuộc delta time (frame-rate independent ở cả 30 FPS lẫn 120 FPS).
 */
export function dampFactor(speed, dt) {
  return 1 - Math.exp(-speed * dt);
}

/**
 * Trả về tỷ lệ scale [sx, sy, sz] tạo cảm giác nhún đà -> kéo giãn khi bay -> bẹp khi đáp.
 */
export function computeHopSquashScale(progress, baseScale = 1) {
  let sx = 1;
  let sy = 1;
  if (progress < 0.16) {
    // Anticipation: nén nhẹ trước khi bật nhảy
    const k = Math.sin((progress / 0.16) * Math.PI);
    sx = 1 + 0.18 * k;
    sy = 1 - 0.22 * k;
  } else if (progress < 0.82) {
    // Trên không: hơi thu gọn & vươn cao
    const k = Math.sin(((progress - 0.16) / 0.66) * Math.PI);
    sx = 1 - 0.1 * k;
    sy = 1 + 0.16 * k;
  } else {
    // Đáp xuống: squash mềm
    const k = Math.sin(((progress - 0.82) / 0.18) * Math.PI);
    sx = 1 + 0.22 * k;
    sy = 1 - 0.2 * k;
  }
  return [baseScale * sx, baseScale * sy, baseScale * sx];
}

// ============================================================================
// ÂM THANH CƠ KHÍ & NHẠC CỤ GỖ NGŨ CUNG (WEB AUDIO API — ZERO ASSET)
// ============================================================================

const PENTATONIC_HZ = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66];

export class SoundFX {
  constructor() {
    this.enabled = true;
    this.ctx = null;
  }

  _ensureCtx() {
    if (!this.enabled) return null;
    try {
      if (!this.ctx) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return null;
        this.ctx = new AudioCtx();
      }
      if (this.ctx.state === 'suspended') {
        this.ctx.resume().catch(() => {});
      }
      return this.ctx;
    } catch {
      return null;
    }
  }

  unlock() {
    this._ensureCtx();
  }

  setEnabled(val) {
    this.enabled = Boolean(val);
    if (this.enabled) this._ensureCtx();
  }

  _playTone(freq, duration = 0.1, type = 'triangle', gainPeak = 0.08, delay = 0) {
    const ctx = this._ensureCtx();
    if (!ctx) return;
    const now = ctx.currentTime + delay;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(gainPeak, now + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + duration + 0.02);
  }

  playDiceRattle() {
    const freqs = [240, 320, 280, 410, 360];
    freqs.forEach((f, i) => {
      this._playTone(f, 0.055, 'triangle', 0.05, i * 0.075);
    });
  }

  playHop(stepIndex = 0) {
    const f = PENTATONIC_HZ[stepIndex % PENTATONIC_HZ.length];
    this._playTone(f, 0.09, 'sine', 0.075, 0);
  }

  playPopup(stage = 1) {
    this._playTone(220, 0.08, 'sawtooth', 0.03, 0);
    this._playTone(392, 0.14, 'triangle', 0.06, 0.06);
    this._playTone(523.25, 0.18, 'triangle', 0.07, 0.14);
    if (stage >= 3) {
      this._playTone(659.25, 0.22, 'triangle', 0.08, 0.22);
      this._playTone(783.99, 0.3, 'triangle', 0.09, 0.3);
    }
  }

  playCoin(isGain = true) {
    if (isGain) {
      this._playTone(987.77, 0.08, 'sine', 0.06, 0);
      this._playTone(1318.51, 0.16, 'sine', 0.07, 0.06);
    } else {
      this._playTone(440, 0.09, 'triangle', 0.05, 0);
      this._playTone(330, 0.14, 'triangle', 0.045, 0.06);
    }
  }

  playDrumSpin(isBonus = false) {
    // Tiếng trống đồng rền ấm + tiếng bi thép lăn gõ vách đồng
    this._playTone(98, 0.28, 'sine', 0.12, 0);
    this._playTone(146.83, 0.22, 'triangle', 0.07, 0.04);
    const clicks = [680, 740, 810, 720, 860, 920];
    clicks.forEach((f, i) => {
      this._playTone(f, 0.045, 'triangle', 0.04, 0.12 + i * 0.16);
    });
    if (isBonus) {
      this._playTone(110, 0.35, 'sine', 0.13, 1.55);
      this._playTone(523.25, 0.24, 'triangle', 0.08, 1.6);
      this._playTone(783.99, 0.32, 'triangle', 0.09, 1.72);
    }
  }

  playProvinceLift() {
    // Âm đàn tranh ngũ cung ngân vang khi mảnh đất tỉnh bay lên lơ lửng
    const chord = [523.25, 659.25, 783.99, 1046.5];
    chord.forEach((f, i) => {
      this._playTone(f, 0.28, 'sine', 0.065, i * 0.055);
    });
  }

  playMarbleDrop() {
    // Tiếng bi thép thả rơi chạm vành đồng rền vang
    this._playTone(1480, 0.08, 'triangle', 0.085, 0);
    this._playTone(1040, 0.06, 'sine', 0.055, 0.065);
  }

  playSlotTick(speedRatio = 0.5) {
    // Tiếng bi va vách ngăn giữa các ô Trống đồng giảm dần nhịp
    const freq = 660 + Math.max(0, Math.min(1, speedRatio)) * 280;
    this._playTone(freq, 0.028, 'triangle', 0.035, 0);
  }

  playAirplaneFlight() {
    // Tiếng động cơ máy bay lướt êm tăng dần rồi hạ cao độ mượt mà
    const tones = [
      [180, 0.28, 0.0],
      [240, 0.36, 0.14],
      [310, 0.42, 0.34],
      [260, 0.40, 0.68],
      [190, 0.34, 0.96]
    ];
    tones.forEach(([f, dur, del]) => {
      this._playTone(f, dur, 'sine', 0.055, del);
      this._playTone(f * 1.5, dur * 0.75, 'triangle', 0.022, del + 0.02);
    });
  }

  playCardFlip() {
    // Tiếng lật lá bài nhẹ & chuông sáng báo hiệu
    this._playTone(420, 0.065, 'triangle', 0.045, 0);
    this._playTone(880, 0.12, 'sine', 0.055, 0.05);
    this._playTone(1318.51, 0.18, 'sine', 0.06, 0.11);
  }

  playCashRegister() {
    // Âm máy tính tiền "cha-ching" khi nộp / nhận tiền thuê
    this._playTone(1046.5, 0.09, 'triangle', 0.065, 0);
    this._playTone(1567.98, 0.22, 'sine', 0.075, 0.075);
  }

  playPassGo() {
    // Hợp âm ngũ cung rộn ràng khi băng qua Khởi Hành
    const notes = [523.25, 659.25, 783.99, 1046.5, 1318.51];
    notes.forEach((f, i) => {
      this._playTone(f, 0.18, 'sine', 0.065, i * 0.055);
    });
  }

  playTakeover() {
    // Tiếng trống trầm & chuông đồng khi mua đứt tỉnh
    this._playTone(110, 0.22, 'sine', 0.11, 0);
    this._playTone(329.63, 0.16, 'triangle', 0.07, 0.05);
    this._playTone(493.88, 0.24, 'triangle', 0.075, 0.12);
  }

  playAlert() {
    // Âm báo trầm khi đóng thuế / thanh lý tài sản trả nợ
    this._playTone(311.13, 0.12, 'triangle', 0.06, 0);
    this._playTone(233.08, 0.2, 'triangle', 0.055, 0.09);
  }

  playVictory() {
    const fanfare = [523.25, 659.25, 783.99, 1046.5, 987.77, 1318.51];
    fanfare.forEach((f, i) => {
      this._playTone(f, i === fanfare.length - 1 ? 0.45 : 0.16, 'triangle', 0.075, i * 0.09);
    });
  }
}

// ============================================================================
// XÚC XẮC 3D VẬT LÝ GIẢ LẬP TRÊN KHAY GỖ (KHỚP 100% SERVER DICE)
// ============================================================================

const PIP_LAYOUTS = {
  1: [[0.5, 0.5]],
  2: [[0.28, 0.28], [0.72, 0.72]],
  3: [[0.26, 0.26], [0.5, 0.5], [0.74, 0.74]],
  4: [[0.28, 0.28], [0.72, 0.28], [0.28, 0.72], [0.72, 0.72]],
  5: [[0.26, 0.26], [0.74, 0.26], [0.5, 0.5], [0.26, 0.74], [0.74, 0.74]],
  6: [[0.28, 0.23], [0.72, 0.23], [0.28, 0.5], [0.72, 0.5], [0.28, 0.77], [0.72, 0.77]]
};

// Thứ tự mặt BoxGeometry trong Three.js: +X, -X, +Y, -Y, +Z, -Z
const BOX_FACE_VALUES = [3, 4, 1, 6, 2, 5];

// Góc Euler quay mặt tương ứng lên hướng +Y (ngửa mặt đọc số)
const FACE_UP_EULER = {
  1: new THREE.Euler(0, 0, 0, 'XYZ'),
  6: new THREE.Euler(Math.PI, 0, 0, 'XYZ'),
  2: new THREE.Euler(-Math.PI / 2, 0, 0, 'XYZ'),
  5: new THREE.Euler(Math.PI / 2, 0, 0, 'XYZ'),
  3: new THREE.Euler(0, 0, Math.PI / 2, 'XYZ'),
  4: new THREE.Euler(0, 0, -Math.PI / 2, 'XYZ')
};

function createDiceFaceMaterial(pips) {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');

  // Nền ngà voi viền bo ấm
  ctx.fillStyle = '#fffaf0';
  ctx.fillRect(0, 0, 128, 128);
  ctx.strokeStyle = '#d6c3a3';
  ctx.lineWidth = 8;
  ctx.strokeRect(4, 4, 120, 120);

  const isRed = pips === 1 || pips === 4;
  ctx.fillStyle = isRed ? '#c8102e' : '#1e293b';
  const radius = pips === 1 ? 18 : 11.5;

  for (const [nx, ny] of PIP_LAYOUTS[pips] || []) {
    ctx.beginPath();
    ctx.arc(nx * 128, ny * 128, radius, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshStandardMaterial({
    map: tex,
    roughness: 0.35,
    metalness: 0.05
  });
}

export class DiceRig3D {
  constructor(scene, palette = {}) {
    this.scene = scene;
    this.group = new THREE.Group();
    this.group.visible = false;

    const woodColor = new THREE.Color(palette.wood || '#8A5A34');
    const brassColor = new THREE.Color(palette.brass || '#D8A23A');

    // Khay xúc xắc gỗ bọc đồng
    const trayMat = new THREE.MeshStandardMaterial({ color: woodColor, roughness: 0.6 });
    const trayRimMat = new THREE.MeshStandardMaterial({ color: brassColor, roughness: 0.32, metalness: 0.85 });
    const feltMat = new THREE.MeshStandardMaterial({ color: 0x164e3b, roughness: 0.85 });

    const trayBase = new THREE.Mesh(new THREE.CylinderGeometry(1.75, 1.9, 0.16, 20), trayMat);
    trayBase.receiveShadow = true;
    const trayFelt = new THREE.Mesh(new THREE.CylinderGeometry(1.56, 1.56, 0.05, 20), feltMat);
    trayFelt.position.y = 0.08;
    trayFelt.receiveShadow = true;
    const trayRim = new THREE.Mesh(new THREE.TorusGeometry(1.66, 0.07, 8, 24), trayRimMat);
    trayRim.rotation.x = Math.PI / 2;
    trayRim.position.y = 0.12;
    this.group.add(trayBase, trayFelt, trayRim);

    const diceMats = BOX_FACE_VALUES.map((v) => createDiceFaceMaterial(v));
    const diceGeo = new THREE.BoxGeometry(0.68, 0.68, 0.68);
    this.dice = [0, 1].map((i) => {
      const m = new THREE.Mesh(diceGeo, diceMats);
      m.castShadow = true;
      m.position.set(i === 0 ? -0.58 : 0.58, 0.45, 0);
      this.group.add(m);
      return m;
    });

    this.scene.add(this.group);
    this._rollState = null;
    this._hideTimer = 0;
  }

  /**
   * Phát hoạt ảnh ném & lăn 2 viên xúc xắc tới đúng mặt d1, d2 trên lớp overlay 3D riêng (`diceScene`)
   * cố định tại (0, 0, 0) để không bao giờ che hoặc đè lên ô đất trên sa bàn (`RV-012`).
   */
  rollTo(d1, d2, onDone) {
    this.group.visible = true;
    this.group.position.set(0, 0, 0);
    this.group.scale.setScalar(0.08);
    this._hideTimer = 0;

    const specs = [d1, Math.max(0, d2)].map((val, idx) => {
      const targetVal = val >= 1 && val <= 6 ? val : 1;
      const faceQ = new THREE.Quaternion().setFromEuler(FACE_UP_EULER[targetVal]);
      const yawQ = new THREE.Quaternion().setFromAxisAngle(
        new THREE.Vector3(0, 1, 0),
        (Math.random() - 0.5) * 0.9
      );
      const endQuat = yawQ.multiply(faceQ);
      const startQuat = new THREE.Quaternion().setFromEuler(
        new THREE.Euler(Math.random() * 6, Math.random() * 6, Math.random() * 6)
      );
      const spinAxis = new THREE.Vector3(
        idx === 0 ? 1 : -0.8,
        0.7,
        idx === 0 ? 0.6 : -1
      ).normalize();
      return {
        visible: val > 0,
        startPos: new THREE.Vector3(idx === 0 ? -1.1 : 1.1, 2.35, -0.7),
        endPos: new THREE.Vector3(val > 0 && d2 === 0 ? 0 : idx === 0 ? -0.56 : 0.56, 0.44, (Math.random() - 0.5) * 0.2),
        startQuat,
        endQuat,
        spinAxis
      };
    });

    specs.forEach((sp, i) => {
      this.dice[i].visible = sp.visible;
    });

    this._rollState = {
      t: 0,
      rollDuration: 0.78,
      holdDuration: 0.42,
      doneCalled: false,
      specs,
      onDone
    };
  }

  update(dt) {
    if (this._rollState) {
      const st = this._rollState;
      st.t += dt;
      const popIn = Math.min(1, st.t / 0.16);
      this.group.scale.setScalar(easeOutBack(popIn));

      if (st.t <= st.rollDuration) {
        const p = Math.min(1, st.t / st.rollDuration);
        const ease = 1 - Math.pow(1 - p, 2.5);
        // Hai nhịp nảy vật lý giảm biên độ
        const bounce = p < 0.55
          ? Math.abs(Math.sin((p / 0.55) * Math.PI)) * 1.15
          : Math.abs(Math.sin(((p - 0.55) / 0.45) * Math.PI)) * 0.38;

        st.specs.forEach((sp, idx) => {
          const die = this.dice[idx];
          if (!sp.visible) return;
          die.position.lerpVectors(sp.startPos, sp.endPos, ease);
          die.position.y = sp.endPos.y + (1 - ease) * 1.65 + bounce;

          if (p < 0.55) {
            const spinQ = new THREE.Quaternion().setFromAxisAngle(sp.spinAxis, (1 - p) * 14);
            die.quaternion.copy(sp.endQuat).multiply(spinQ);
          } else {
            const settleP = (p - 0.55) / 0.45;
            const spinRemain = new THREE.Quaternion().setFromAxisAngle(sp.spinAxis, (1 - settleP) * 1.8);
            const cur = sp.endQuat.clone().multiply(spinRemain);
            die.quaternion.copy(cur).slerp(sp.endQuat, easeInOutCubic(settleP));
          }
        });
      } else {
        st.specs.forEach((sp, idx) => {
          if (!sp.visible) return;
          this.dice[idx].position.copy(sp.endPos);
          this.dice[idx].quaternion.copy(sp.endQuat);
        });
        if (!st.doneCalled && st.t >= st.rollDuration + st.holdDuration) {
          st.doneCalled = true;
          const cb = st.onDone;
          this._rollState = null;
          this._hideTimer = 1.6;
          if (cb) cb();
        }
      }
      return;
    }

    if (this._hideTimer > 0) {
      this._hideTimer -= dt;
      if (this._hideTimer <= 0) {
        this.group.visible = false;
      }
    }
  }
}

// ============================================================================
// HỆ HẠT POOL INSTANCED (1 DRAW CALL — TỐI ĐA 320 HẠT)
// ============================================================================

const MAX_PARTICLES = 320;

export class ParticlePool {
  constructor(scene) {
    const geo = new THREE.CylinderGeometry(0.11, 0.11, 0.045, 8);
    const mat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.3,
      metalness: 0.35
    });
    this.mesh = new THREE.InstancedMesh(geo, mat, MAX_PARTICLES);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;

    this._dummy = new THREE.Object3D();
    this._color = new THREE.Color();
    this.particles = Array.from({ length: MAX_PARTICLES }, () => ({
      active: false,
      x: 0,
      y: 0,
      z: 0,
      vx: 0,
      vy: 0,
      vz: 0,
      life: 0,
      maxLife: 1,
      size: 1,
      flat: false,
      billMode: false,
      arcHeight: 3.2,
      gravity: 9.8,
      spin: 0,
      arcTarget: null,
      arcStart: null
    }));

    // Ẩn toàn bộ hạt ban đầu
    this._dummy.scale.setScalar(0);
    this._dummy.updateMatrix();
    for (let i = 0; i < MAX_PARTICLES; i++) {
      this.mesh.setMatrixAt(i, this._dummy.matrix);
      this.mesh.setColorAt(i, this._color.setHex(0xffffff));
    }
    scene.add(this.mesh);
  }

  _alloc() {
    for (let i = 0; i < MAX_PARTICLES; i++) {
      if (!this.particles[i].active) return i;
    }
    return 0;
  }

  spawnDust(pos, count = 12, colorHex = 0xfef3c7) {
    for (let i = 0; i < count; i++) {
      const idx = this._alloc();
      const pt = this.particles[idx];
      const ang = (Math.PI * 2 * i) / count + Math.random() * 0.4;
      const spd = 1.2 + Math.random() * 2.1;
      pt.active = true;
      pt.x = pos.x + Math.cos(ang) * 0.25;
      pt.y = pos.y + 0.12;
      pt.z = pos.z + Math.sin(ang) * 0.25;
      pt.vx = Math.cos(ang) * spd;
      pt.vy = 1.6 + Math.random() * 2.2;
      pt.vz = Math.sin(ang) * spd;
      pt.life = 0;
      pt.maxLife = 0.45 + Math.random() * 0.25;
      pt.size = 0.75 + Math.random() * 0.55;
      pt.flat = false;
      pt.billMode = false;
      pt.arcHeight = 3.2;
      pt.gravity = 7.5;
      pt.spin = 4;
      pt.arcStart = null;
      pt.arcTarget = null;
      this.mesh.setColorAt(idx, this._color.setHex(colorHex));
    }
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }

  spawnFireworks(pos, count = 34) {
    const colors = [0xf59e0b, 0x06b6d4, 0xf43f5e, 0x10b981, 0xfde047];
    for (let i = 0; i < count; i++) {
      const idx = this._alloc();
      const pt = this.particles[idx];
      const ang = Math.random() * Math.PI * 2;
      const spd = 1.5 + Math.random() * 3.8;
      pt.active = true;
      pt.x = pos.x;
      pt.y = pos.y + 1.2;
      pt.z = pos.z;
      pt.vx = Math.cos(ang) * spd;
      pt.vy = 3.2 + Math.random() * 4.2;
      pt.vz = Math.sin(ang) * spd;
      pt.life = 0;
      pt.maxLife = 0.9 + Math.random() * 0.45;
      pt.size = 0.9 + Math.random() * 0.6;
      pt.flat = false;
      pt.billMode = false;
      pt.arcHeight = 3.2;
      pt.gravity = 6.5;
      pt.spin = 8;
      pt.arcStart = null;
      pt.arcTarget = null;
      this.mesh.setColorAt(idx, this._color.setHex(colors[i % colors.length]));
    }
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }

  spawnCoinArc(fromPos, toPos, count = 8) {
    for (let i = 0; i < count; i++) {
      const idx = this._alloc();
      const pt = this.particles[idx];
      pt.active = true;
      pt.x = fromPos.x;
      pt.y = fromPos.y + 0.6;
      pt.z = fromPos.z;
      pt.life = -i * 0.05;
      pt.maxLife = 0.68;
      pt.size = 1.25;
      pt.flat = true;
      pt.billMode = false;
      pt.arcHeight = 3.4;
      pt.spin = 12;
      pt.arcStart = { x: fromPos.x, y: fromPos.y + 0.6, z: fromPos.z };
      pt.arcTarget = { x: toPos.x, y: toPos.y + 0.6, z: toPos.z };
      this.mesh.setColorAt(idx, this._color.setHex(0xfacc15));
    }
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }

  spawnBillStream(fromPos, toPos, count = 12, colorHex = 0x22c55e) {
    for (let i = 0; i < count; i++) {
      const idx = this._alloc();
      const pt = this.particles[idx];
      const jitterX = (Math.random() - 0.5) * 0.45;
      const jitterZ = (Math.random() - 0.5) * 0.45;
      pt.active = true;
      pt.x = fromPos.x;
      pt.y = fromPos.y + 0.85;
      pt.z = fromPos.z;
      pt.life = -i * 0.035;
      pt.maxLife = 0.66;
      pt.size = 1.35;
      pt.flat = true;
      pt.billMode = i % 2 === 0;
      pt.arcHeight = 3.8 + (i % 3) * 0.45;
      pt.spin = 9;
      pt.arcStart = { x: fromPos.x + jitterX, y: fromPos.y + 0.85, z: fromPos.z + jitterZ };
      pt.arcTarget = { x: toPos.x, y: toPos.y + 0.85, z: toPos.z };
      this.mesh.setColorAt(idx, this._color.setHex(i % 2 === 0 ? colorHex : 0xfacc15));
    }
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }

  spawnContrail(pos) {
    const idx = this._alloc();
    const pt = this.particles[idx];
    pt.active = true;
    pt.x = pos.x + (Math.random() - 0.5) * 0.2;
    pt.y = pos.y + (Math.random() - 0.5) * 0.1;
    pt.z = pos.z + (Math.random() - 0.5) * 0.2;
    pt.vx = (Math.random() - 0.5) * 0.25;
    pt.vy = 0.28 + Math.random() * 0.22;
    pt.vz = (Math.random() - 0.5) * 0.25;
    pt.life = 0;
    pt.maxLife = 0.65;
    pt.size = 1.45;
    pt.flat = true;
    pt.billMode = false;
    pt.arcHeight = 0;
    pt.gravity = -0.35;
    pt.spin = 1.5;
    pt.arcStart = null;
    pt.arcTarget = null;
    this.mesh.setColorAt(idx, this._color.setHex(0xe0f2fe));
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }

  spawnBurstRing(pos, colorHex = 0xfacc15, count = 20) {
    for (let i = 0; i < count; i++) {
      const idx = this._alloc();
      const pt = this.particles[idx];
      const ang = (Math.PI * 2 * i) / count;
      const spd = 2.6 + Math.random() * 1.6;
      pt.active = true;
      pt.x = pos.x;
      pt.y = pos.y + 0.35;
      pt.z = pos.z;
      pt.vx = Math.cos(ang) * spd;
      pt.vy = 2.1 + Math.random() * 1.4;
      pt.vz = Math.sin(ang) * spd;
      pt.life = 0;
      pt.maxLife = 0.65 + Math.random() * 0.2;
      pt.size = 1.05;
      pt.flat = true;
      pt.billMode = false;
      pt.arcHeight = 0;
      pt.gravity = 5.2;
      pt.spin = 10;
      pt.arcStart = null;
      pt.arcTarget = null;
      this.mesh.setColorAt(idx, this._color.setHex(i % 3 === 0 ? 0xfef08a : colorHex));
    }
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
  }

  update(dt) {
    let dirty = false;
    for (let i = 0; i < MAX_PARTICLES; i++) {
      const pt = this.particles[i];
      if (!pt.active) continue;
      dirty = true;
      pt.life += dt;
      if (pt.life < 0) {
        this._dummy.scale.setScalar(0);
        this._dummy.updateMatrix();
        this.mesh.setMatrixAt(i, this._dummy.matrix);
        continue;
      }

      const p = pt.life / pt.maxLife;
      if (p >= 1) {
        pt.active = false;
        this._dummy.scale.setScalar(0);
        this._dummy.updateMatrix();
        this.mesh.setMatrixAt(i, this._dummy.matrix);
        continue;
      }

      if (pt.arcStart && pt.arcTarget) {
        const e = easeInOutCubic(p);
        pt.x = THREE.MathUtils.lerp(pt.arcStart.x, pt.arcTarget.x, e);
        pt.z = THREE.MathUtils.lerp(pt.arcStart.z, pt.arcTarget.z, e);
        pt.y = THREE.MathUtils.lerp(pt.arcStart.y, pt.arcTarget.y, e) + Math.sin(p * Math.PI) * (pt.arcHeight || 3.2);
      } else {
        pt.vy -= pt.gravity * dt;
        pt.x += pt.vx * dt;
        pt.y += pt.vy * dt;
        pt.z += pt.vz * dt;
      }

      const scaleFade = pt.size * (p > 0.7 ? (1 - p) / 0.3 : 1);
      this._dummy.position.set(pt.x, pt.y, pt.z);
      this._dummy.rotation.set(pt.flat ? Math.PI / 2 : pt.life * pt.spin, pt.life * pt.spin, 0);
      if (pt.billMode) {
        this._dummy.scale.set(scaleFade * 1.55, scaleFade * 0.45, scaleFade * 0.92);
      } else {
        this._dummy.scale.set(scaleFade, pt.flat ? scaleFade : scaleFade * 2.2, scaleFade);
      }
      this._dummy.updateMatrix();
      this.mesh.setMatrixAt(i, this._dummy.matrix);
    }

    if (dirty) {
      this.mesh.instanceMatrix.needsUpdate = true;
    }
  }
}

// ============================================================================
// TRỐNG ĐỒNG BÀN QUAY BI 14 Ô (KHỚP 100% KẾT QUẢ SERVER `bronze_drum_14`)
// ============================================================================

export class BronzeDrumRig3D {
  constructor(soundFx = null) {
    this.soundFx = soundFx;
    this.root = null;
    this.rotor = null;
    this.knob = null;
    this.marble = null;
    this.winGlowRing = null;
    this.center = new THREE.Vector3(8.6, 0.08, 0.2);
    this.slotCount = 14;
    this.currentRotorY = Math.PI;
    this.lockedSlot = 0;
    this._spinState = null;
  }

  setSoundFx(sfx) {
    this.soundFx = sfx;
  }

  attach(drumRoot, worldCenter = { x: 8.6, y: 0.62, z: 0.2 }) {
    this.root = drumRoot;
    this.center.set(worldCenter.x, worldCenter.y, worldCenter.z);
    this.rotor = drumRoot.getObjectByName('DRUM_ROTOR') || null;
    this.knob = drumRoot.getObjectByName('DRUM_KNOB') || null;
    this.marble = drumRoot.getObjectByName('DRUM_MARBLE') || null;

    // Đặt mâm xoay mặc định hướng ô 0 về vị trí 6 giờ (mép trước +Z, không bị DRUM_KNOB che)
    this.currentRotorY = Math.PI;
    if (this.rotor) {
      this.rotor.rotation.y = this.currentRotorY;
    }

    if (!this.winGlowRing) {
      const glowMat = new THREE.MeshBasicMaterial({
        color: 0xfde047,
        transparent: true,
        opacity: 0.88,
        side: THREE.DoubleSide
      });
      this.winGlowRing = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.64, 24), glowMat);
      this.winGlowRing.rotation.x = -Math.PI / 2;
      this.winGlowRing.position.set(0, 1.16, 2.88);
      this.winGlowRing.visible = false;
      drumRoot.add(this.winGlowRing);
    }

    if (this.marble) {
      this._placeMarbleAtSlot(this.lockedSlot, 2.88, 1.24);
    }
  }

  _placeMarbleAtSlot(slotIdx, radius = 2.88, localY = 1.24, bounceOffset = 0) {
    if (!this.marble) return;
    const stepAng = (Math.PI * 2) / this.slotCount;
    const slotTheta = slotIdx * stepAng;
    const az = slotTheta - this.currentRotorY;
    this.marble.position.set(
      Math.sin(az) * radius,
      localY + bounceOffset,
      -Math.cos(az) * radius
    );
  }

  _ballInertiaCurve(u) {
    // Hàm vị trí C1 liên tục: pha tăng tốc sine [0..w1] -> pha quán tính giảm tốc bậc 3.4 [w1..1]
    const w1 = 0.385;
    const i1 = w1 * (2 / Math.PI);
    const i2 = (1 - w1) / 3.4;
    const norm = i1 + i2;
    if (u <= w1) {
      return (w1 * (2 / Math.PI) * (1 - Math.cos((u / w1) * (Math.PI * 0.5)))) / norm;
    }
    const q = (u - w1) / (1 - w1);
    return (i1 + ((1 - w1) * (1 - Math.pow(1 - q, 3.4))) / 3.4) / norm;
  }

  setSpeedMultiplier(mult = 1.0) {
    if (this._spinState) {
      this._spinState.speedMult = Math.max(0.5, mult);
    }
  }

  spinTo(slotIndex, numberSlotIndex, bonusTriggered = false, onDone = null, speedMult = 1.0) {
    const targetSlot = typeof numberSlotIndex === 'number' ? numberSlotIndex : slotIndex;
    if (!this.root || !this.rotor || !this.marble) {
      if (onDone) onDone();
      return;
    }

    if (this.winGlowRing) this.winGlowRing.visible = false;

    const stepAng = (Math.PI * 2) / this.slotCount;
    const slotTheta = targetSlot * stepAng;
    // Dừng chính xác hốc trúng ở hướng 6 giờ (az = Math.PI -> tọa độ (+Z) sát mép trước dưới mũi tên đỏ)
    const targetAz = Math.PI;
    const desiredRotorBase = slotTheta - targetAz;
    const kTarget = Math.ceil((this.currentRotorY + Math.PI * 2 * 2.5 - desiredRotorBase) / (Math.PI * 2));
    const endRotorY = desiredRotorBase + kTarget * Math.PI * 2;
    const startRotorY = this.currentRotorY;
    const startKnobY = this.knob ? this.knob.rotation.y : 0;
    const endKnobY = startKnobY + Math.PI * 2 * 3.8;

    // Pha 1 thả bi tại rãnh ngoài góc phía Đông-Nam để dễ quan sát từ góc camera trước
    const dropAz = Math.PI * 0.72;
    const finalSlotAz = slotTheta - endRotorY;
    const turns = Math.ceil((dropAz + Math.PI * 2 * 4.5 - finalSlotAz) / (Math.PI * 2));
    const totalEndAz = finalSlotAz + turns * Math.PI * 2;

    this._spinState = {
      t: 0,
      tDrop: 0.28,
      tPushEnd: 1.05,
      tRotorStop: 2.02,
      tBallStop: 2.28,
      duration: 2.68,
      holdDuration: bonusTriggered ? 0.42 : 0.24,
      speedMult: Math.max(0.5, speedMult),
      targetSlot,
      slotTheta,
      startRotorY,
      endRotorY,
      startKnobY,
      endKnobY,
      dropAz,
      totalEndAz,
      dropSoundPlayed: false,
      lastSlotCell: null,
      tickBounce: 0,
      doneCalled: false,
      onDone
    };
  }

  isSpinning() {
    return Boolean(this._spinState);
  }

  update(dt) {
    if (!this._spinState || !this.rotor || !this.marble) return;
    const st = this._spinState;
    const stepDt = dt * (st.speedMult || 1.0);
    st.t += stepDt;
    st.tickBounce = Math.max(0, st.tickBounce - stepDt * 0.42);
    const stepAng = (Math.PI * 2) / this.slotCount;

    if (st.t < st.tDrop) {
      // PHA 1 (0..0.28s): Thả bi từ trên ống đồng rơi xuống rãnh ngoài kèm 1 cú nảy chạm vành
      const p = st.t / st.tDrop;
      let y = 3.25;
      if (p < 0.72) {
        const g = p / 0.72;
        y = THREE.MathUtils.lerp(3.25, 1.98, g * g);
      } else {
        if (!st.dropSoundPlayed) {
          st.dropSoundPlayed = true;
          this.soundFx?.playMarbleDrop();
        }
        const b = (p - 0.72) / 0.28;
        y = 1.98 + Math.sin(b * Math.PI) * 0.16;
      }
      this.marble.position.set(Math.sin(st.dropAz) * 4.22, y, -Math.cos(st.dropAz) * 4.22);
      return;
    }

    if (st.t <= st.duration) {
      // Cập nhật quay Mâm & Núm: mâm chậm dần và dừng HẲN ở tRotorStop (2.02s)
      if (st.t <= st.tRotorStop) {
        const pr = Math.min(1, (st.t - st.tDrop) / (st.tRotorStop - st.tDrop));
        const rotorEase = 1 - Math.pow(1 - pr, 2.75);
        const knobEase = 1 - Math.pow(1 - Math.min(1, pr / 0.72), 2.1);
        this.currentRotorY = THREE.MathUtils.lerp(st.startRotorY, st.endRotorY, rotorEase);
        this.rotor.rotation.y = this.currentRotorY;
        if (this.knob) {
          this.knob.rotation.y = THREE.MathUtils.lerp(st.startKnobY, st.endKnobY, knobEase);
        }
      } else {
        this.currentRotorY = st.endRotorY;
        this.rotor.rotation.y = this.currentRotorY;
      }

      if (st.t <= st.tBallStop) {
        // PHA 2 & PHA 3 (0.28..2.28s): Bi chạy mạnh cùng tốc độ rồi trôi QUÁN TÍNH khi mâm đã chậm
        const ub = Math.min(1, (st.t - st.tDrop) / (st.tBallStop - st.tDrop));
        const az = THREE.MathUtils.lerp(st.dropAz, st.totalEndAz, this._ballInertiaCurve(ub));

        let r = 4.22;
        let y = 1.98;
        if (st.t > st.tPushEnd) {
          const dropP = (st.t - st.tPushEnd) / (st.tBallStop - st.tPushEnd);
          const radialP = Math.max(0, (dropP - 0.14) / 0.86);
          const easeSpiral = 1 - Math.pow(1 - radialP, 2.2);
          r = THREE.MathUtils.lerp(4.22, 2.88, easeSpiral);
          y = THREE.MathUtils.lerp(1.98, 1.24, Math.pow(radialP, 1.35));

          const relAngle = az + this.currentRotorY;
          const cell = Math.floor((relAngle + stepAng * 0.5) / stepAng);
          if (st.lastSlotCell !== null && cell !== st.lastSlotCell && dropP > 0.16) {
            this.soundFx?.playSlotTick(1 - dropP);
            st.tickBounce = 0.055 * (1 - dropP * 0.55);
          }
          st.lastSlotCell = cell;
        }
        this.marble.position.set(Math.sin(az) * r, y + st.tickBounce, -Math.cos(az) * r);
      } else {
        // PHA 4 (2.28..2.68s): Bi rơi nảy 2 nhịp + bật vòng sáng ô kết quả tại 6 giờ
        const settleP = (st.t - st.tBallStop) / (st.duration - st.tBallStop);
        const bounce = Math.abs(Math.sin(settleP * Math.PI * 2)) * 0.15 * (1 - settleP);
        this._placeMarbleAtSlot(st.targetSlot, 2.88, 1.24, bounce);
        if (this.winGlowRing) {
          this.winGlowRing.visible = true;
          this.winGlowRing.material.opacity = 0.45 + 0.45 * Math.abs(Math.sin(st.t * 14));
          this.winGlowRing.scale.setScalar(1 + 0.08 * Math.sin(st.t * 14));
        }
      }
      return;
    }

    // Hoàn tất: khóa chặt rotor & marble vào tâm ô trúng tại vị trí 6 giờ
    this.currentRotorY = st.endRotorY;
    this.rotor.rotation.y = this.currentRotorY;
    this.lockedSlot = st.targetSlot;
    this._placeMarbleAtSlot(st.targetSlot, 2.88, 1.24, 0);
    if (this.winGlowRing) {
      this.winGlowRing.visible = true;
      this.winGlowRing.material.opacity = 0.85;
      this.winGlowRing.scale.setScalar(1);
    }

    if (!st.doneCalled && st.t >= st.duration + st.holdDuration) {
      st.doneCalled = true;
      if (this.winGlowRing) this.winGlowRing.visible = false;
      const cb = st.onDone;
      this._spinState = null;
      if (cb) cb();
    }
  }
}

// ============================================================================
// MÁY BAY 3D CHỞ NGƯỜI CHƠI BAY CHUYỂN MIỀN TỪ SÂN BAY
// ============================================================================

export class AirplaneFlightRig3D {
  constructor(scene, particlePool = null, soundFx = null) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;
    this.group = new THREE.Group();
    this.group.visible = false;

    const bodyMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.28, metalness: 0.2 });
    const stripeMat = new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.32, metalness: 0.45 });
    const redMat = new THREE.MeshStandardMaterial({ color: 0xc8102e, roughness: 0.35 });
    const glassMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.15, metalness: 0.65 });

    // Thân máy bay hướng dọc trục +Z
    const fuselage = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.20, 2.15, 12), bodyMat);
    fuselage.rotation.x = Math.PI / 2;
    fuselage.castShadow = true;

    const nose = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.62, 12), bodyMat);
    nose.rotation.x = Math.PI / 2;
    nose.position.z = 1.38;
    nose.castShadow = true;

    const cockpit = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.14, 0.42), glassMat);
    cockpit.position.set(0, 0.16, 1.02);

    const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.51, 0.08, 1.85), stripeMat);
    stripe.position.set(0, 0.04, 0);

    // Đôi cánh xuôi & động cơ hai bên
    const wing = new THREE.Mesh(new THREE.BoxGeometry(2.55, 0.07, 0.68), bodyMat);
    wing.position.set(0, -0.02, 0.12);
    wing.castShadow = true;

    const wingTips = [-1.26, 1.26].map((wx) => {
      const tip = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.22, 0.44), redMat);
      tip.position.set(wx, 0.08, -0.02);
      return tip;
    });

    const engines = [-0.66, 0.66].map((ex) => {
      const eng = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.11, 0.46, 10), stripeMat);
      eng.rotation.x = Math.PI / 2;
      eng.position.set(ex, -0.11, 0.28);
      return eng;
    });

    // Đuôi đứng & đuôi ngang
    const tailV = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.56, 0.54), redMat);
    tailV.position.set(0, 0.30, -0.92);
    tailV.rotation.x = -0.25;
    const tailH = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.06, 0.34), bodyMat);
    tailH.position.set(0, 0.08, -0.94);

    // Bóng mờ dưới mặt bàn
    this.shadowMesh = new THREE.Mesh(
      new THREE.CircleGeometry(1.05, 16),
      new THREE.MeshBasicMaterial({ color: 0x0f172a, transparent: true, opacity: 0.35, depthWrite: false })
    );
    this.shadowMesh.rotation.x = -Math.PI / 2;
    this.shadowMesh.visible = false;
    this.scene.add(this.shadowMesh);

    this.modelRoot = new THREE.Group();
    this.modelRoot.scale.setScalar(1.18);
    this.modelRoot.add(fuselage, nose, cockpit, stripe, wing, ...wingTips, ...engines, tailV, tailH);
    this.group.add(this.modelRoot);
    this.scene.add(this.group);

    this._flyState = null;
    this._curvePos = new THREE.Vector3();
    this._lookVec = new THREE.Vector3();
  }

  isFlying() {
    return Boolean(this._flyState);
  }

  getFocusPosition() {
    return this.group.position;
  }

  setSpeedMultiplier(mult = 1.0) {
    if (this._flyState) {
      this._flyState.speedMult = Math.max(0.5, mult);
    }
  }

  fly(fromPos, toPos, { speedMult = 1.0, onDone = null } = {}) {
    const start = fromPos.clone().setY(Math.max(2.75, fromPos.y + 0.3));
    const end = toPos.clone().setY(Math.max(2.75, toPos.y + 0.3));
    const mid = start.clone().lerp(end, 0.5);
    // Đẩy nhẹ điểm giữa vào trong bàn để đường bay lượn cong đẹp qua sa bàn
    mid.multiplyScalar(0.76);
    mid.y = Math.max(start.y, end.y) + 6.4;

    this.group.visible = true;
    this.group.position.copy(start);
    this.shadowMesh.visible = true;
    this.shadowMesh.position.set(start.x, 2.48, start.z);
    this.soundFx?.playAirplaneFlight();
    this.particlePool?.spawnDust(start, 10, 0xe0f2fe);

    this._flyState = {
      t: 0,
      duration: 1.48,
      speedMult: Math.max(0.5, speedMult),
      curve: new THREE.QuadraticBezierCurve3(start, mid, end),
      lastContrailT: 0,
      onDone
    };
  }

  update(dt) {
    if (!this._flyState) return;
    const st = this._flyState;
    st.t += dt * st.speedMult;
    const rawP = Math.min(1, st.t / st.duration);
    const p = easeInOutCubic(rawP);

    st.curve.getPoint(p, this._curvePos);
    const aheadP = Math.min(1, p + 0.03);
    st.curve.getPoint(aheadP, this._lookVec);

    this.group.position.copy(this._curvePos);
    if (this._lookVec.distanceToSquared(this._curvePos) > 0.0001) {
      this.group.lookAt(this._lookVec);
    }

    // Nghiêng cánh nhẹ khi lượn giữa hành trình
    const bank = Math.sin(rawP * Math.PI) * 0.28;
    this.modelRoot.rotation.z = bank;

    // Bóng mờ trượt theo mặt bàn & nhỏ dần khi bay cao
    const alt = Math.max(0, this._curvePos.y - 2.48);
    this.shadowMesh.position.set(this._curvePos.x, 2.48, this._curvePos.z);
    this.shadowMesh.scale.setScalar(Math.max(0.42, 1.05 - alt * 0.075));
    this.shadowMesh.material.opacity = Math.max(0.14, 0.36 - alt * 0.03);

    // Thả vệt mây trắng sau đuôi khi đang bay
    if (rawP > 0.08 && rawP < 0.9 && st.t - st.lastContrailT >= 0.048) {
      st.lastContrailT = st.t;
      const tailPos = this._curvePos.clone().add(
        this._lookVec.clone().sub(this._curvePos).normalize().multiplyScalar(-1.25)
      );
      this.particlePool?.spawnContrail(tailPos);
    }

    if (rawP >= 1) {
      const endPos = st.curve.getPoint(1);
      this.particlePool?.spawnDust(endPos, 14, 0xfef3c7);
      this.group.visible = false;
      this.shadowMesh.visible = false;
      const cb = st.onDone;
      this._flyState = null;
      if (cb) cb();
    }
  }
}

// ============================================================================
// LÁ BÀI 3D BAY LÊN TỪ CHỒNG BÀI CƠ HỘI / KHÍ VẬN & LẬT MỞ
// ============================================================================

function makeDeckCardTexture(title, symbol, bgHex) {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 360;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = bgHex;
  ctx.fillRect(0, 0, 256, 360);
  ctx.strokeStyle = '#F2C14E';
  ctx.lineWidth = 10;
  ctx.strokeRect(12, 12, 232, 336);
  ctx.fillStyle = '#FFFDF5';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = "800 124px 'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif";
  ctx.fillText(symbol, 128, 150);
  ctx.font = "800 32px 'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif";
  ctx.fillText(title, 128, 280);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export class CardDrawRig3D {
  constructor(scene, particlePool = null, soundFx = null) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;

    this.frontTexChance = makeDeckCardTexture('CƠ HỘI', '?', '#C8102E');
    this.frontTexChest = makeDeckCardTexture('KHÍ VẬN', '♦', '#2D6C8F');
    const edgeMat = new THREE.MeshStandardMaterial({ color: 0xfef3c7, roughness: 0.45 });
    const faceMat = new THREE.MeshStandardMaterial({ color: 0xfffaf0, roughness: 0.35 });

    this.topMat = new THREE.MeshStandardMaterial({ map: this.frontTexChance, roughness: 0.35 });
    const geo = new THREE.BoxGeometry(2.85, 0.06, 3.95);
    this.cardMesh = new THREE.Mesh(geo, [edgeMat, edgeMat, this.topMat, faceMat, edgeMat, edgeMat]);
    this.cardMesh.castShadow = true;
    this.cardMesh.visible = false;
    this.scene.add(this.cardMesh);

    this._state = null;
    this._camDir = new THREE.Vector3();
  }

  setSpeedMultiplier(mult = 1.0) {
    if (this._state) {
      this._state.speedMult = Math.max(0.5, mult);
    }
  }

  play(deck = 'chance', camera = null, { speedMult = 1.0, onDone = null } = {}) {
    const isChance = deck !== 'chest';
    this.topMat.map = isChance ? this.frontTexChance : this.frontTexChest;
    this.topMat.needsUpdate = true;

    const startPos = new THREE.Vector3(4.6, 1.12, isChance ? -13.0 : 13.0);
    const targetPos = startPos.clone().add(new THREE.Vector3(0, 6.2, 0));
    if (camera) {
      camera.getWorldDirection(this._camDir);
      targetPos.copy(camera.position).add(this._camDir.multiplyScalar(14.5));
      targetPos.y = Math.max(6.2, targetPos.y);
    }

    this.cardMesh.visible = true;
    this.cardMesh.position.copy(startPos);
    this.cardMesh.rotation.set(0, 0, 0);
    this.cardMesh.scale.setScalar(1.0);
    this.soundFx?.playCardFlip();
    this.particlePool?.spawnBurstRing(startPos, isChance ? 0xf43f5e : 0x38bdf8, 14);

    this._state = {
      t: 0,
      duration: 0.68,
      speedMult: Math.max(0.5, speedMult),
      startPos,
      targetPos,
      onDone
    };
  }

  update(dt) {
    if (!this._state) return;
    const st = this._state;
    st.t += dt * st.speedMult;
    const p = Math.min(1, st.t / st.duration);
    const ease = easeInOutCubic(p);

    this.cardMesh.position.lerpVectors(st.startPos, st.targetPos, ease);
    this.cardMesh.position.y += Math.sin(p * Math.PI) * 1.4;
    this.cardMesh.rotation.x = ease * Math.PI * 0.48;
    this.cardMesh.rotation.z = ease * Math.PI;
    const s = p < 0.8 ? 1 + ease * 0.42 : 1.42 * (1 - (p - 0.8) / 0.2);
    this.cardMesh.scale.setScalar(Math.max(0.05, s));

    if (p >= 1) {
      this.cardMesh.visible = false;
      const cb = st.onDone;
      this._state = null;
      if (cb) cb();
    }
  }
}
