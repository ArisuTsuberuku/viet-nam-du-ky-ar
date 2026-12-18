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
    this._rollHum = null;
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
    if (this.enabled) {
      this._ensureCtx();
    } else {
      this.stopBallRollHum();
    }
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

  playCoinClink() {
    this._playTone(1567.98, 0.07, 'sine', 0.045, 0);
    this._playTone(2093.0, 0.11, 'sine', 0.05, 0.045);
  }

  playDrumSpin(_isBonus = false) {
    // Tiếng trống đồng rền trầm mở màn khi đẩy mâm quay & phóng bi
    this._playTone(96, 0.28, 'sine', 0.12, 0);
    this._playTone(146.83, 0.20, 'triangle', 0.065, 0.035);
    this._playTone(720, 0.04, 'triangle', 0.03, 0.06);
  }

  playDrumBonusChime() {
    // Hợp âm trống & chuông sáng báo trúng ô ĐÔI (x2) ngay khi bi yên vị vào hốc
    this._playTone(110, 0.34, 'sine', 0.12, 0);
    this._playTone(523.25, 0.24, 'triangle', 0.08, 0.05);
    this._playTone(783.99, 0.32, 'triangle', 0.09, 0.16);
  }

  startBallRollHum() {
    const ctx = this._ensureCtx();
    if (!ctx) return;
    if (this._rollHum) {
      try {
        this._rollHum.gain.gain.setTargetAtTime(0.024, ctx.currentTime, 0.03);
      } catch {
        // ignore
      }
      return;
    }
    try {
      const len = Math.floor(ctx.sampleRate * 1.0);
      const buf = ctx.createBuffer(1, len, ctx.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < len; i++) {
        data[i] = Math.random() * 2 - 1;
      }
      const src = ctx.createBufferSource();
      src.buffer = buf;
      src.loop = true;

      const filter = ctx.createBiquadFilter();
      filter.type = 'bandpass';
      filter.frequency.setValueAtTime(1180, ctx.currentTime);
      filter.Q.setValueAtTime(4.5, ctx.currentTime);

      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.0001, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.026, ctx.currentTime + 0.08);

      src.connect(filter);
      filter.connect(gain);
      gain.connect(ctx.destination);
      src.start(ctx.currentTime);
      this._rollHum = { src, filter, gain };
    } catch {
      this._rollHum = null;
    }
  }

  updateBallRollHum(speedRatio = 0.5) {
    if (!this._rollHum || !this.ctx || !this.enabled) return;
    const r = Math.max(0, Math.min(1, speedRatio));
    try {
      const now = this.ctx.currentTime;
      this._rollHum.filter.frequency.setTargetAtTime(480 + r * 1150, now, 0.04);
      this._rollHum.gain.gain.setTargetAtTime(0.004 + r * 0.026, now, 0.04);
    } catch {
      // ignore
    }
  }

  stopBallRollHum() {
    const hum = this._rollHum;
    if (!hum) return;
    this._rollHum = null;
    try {
      const ctx = this.ctx;
      if (ctx) {
        const now = ctx.currentTime;
        hum.gain.gain.cancelScheduledValues(now);
        hum.gain.gain.setTargetAtTime(0.0001, now, 0.02);
        hum.src.stop(now + 0.08);
      } else {
        hum.src.stop();
      }
      setTimeout(() => {
        try {
          hum.src.disconnect();
          hum.filter.disconnect();
          hum.gain.disconnect();
        } catch {
          // ignore
        }
      }, 120);
    } catch {
      // ignore
    }
  }

  playDeflectorClack(strength = 1.0) {
    const s = Math.max(0.25, Math.min(1.2, strength));
    this._playTone(1950, 0.055, 'triangle', 0.065 * s, 0);
    this._playTone(3120, 0.038, 'sine', 0.042 * s, 0.008);
  }

  playPocketBounce(strength = 0.7) {
    const s = Math.max(0.2, Math.min(1.0, strength));
    this._playTone(1180 + s * 420, 0.045, 'triangle', 0.05 * s, 0);
    this._playTone(620, 0.042, 'sine', 0.03 * s, 0.01);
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

  playCardShuffle() {
    // Chuỗi 6 tiếng tạch nhanh mô phỏng xào bài riffle trước khi rút thẻ
    for (let i = 0; i < 6; i++) {
      this._playTone(320 + i * 38, 0.032, 'triangle', 0.035, i * 0.065);
    }
  }

  playWoodTap() {
    // Tiếng gõ thẻ gỗ nhẹ khi chạm vào cọc tiền / thẻ đất trên Playmat
    this._playTone(210, 0.055, 'triangle', 0.06, 0);
    this._playTone(420, 0.035, 'sine', 0.03, 0.015);
  }

  playGavel() {
    // Tiếng búa đấu giá gỗ 2 nhịp chắc chắn
    this._playTone(185, 0.08, 'triangle', 0.085, 0);
    this._playTone(145, 0.11, 'sine', 0.075, 0.12);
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

const W_IDLE = 0.24;
const R_BALL = 0.20;
const R_REST = 2.48;
const Y_REST = 1.34;
const R_RING = 2.98;
const Y_RING = 1.16;

function mod2Pi(a) {
  const twopi = Math.PI * 2;
  return ((a % twopi) + twopi) % twopi;
}

function wrapDeltaPi(a) {
  const twopi = Math.PI * 2;
  let d = mod2Pi(a);
  if (d > Math.PI) d -= twopi;
  return d;
}

function yApron(r) {
  // Mặt gỗ nghiêng (4.28, 1.76) -> (3.55, 1.06) cộng thêm độ cao pháp tuyến bóng 0.277
  return 1.06 + (r - 3.55) * (0.70 / 0.73) + 0.275;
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
    this.slotCount = 14;
    this.currentRotorY = Math.PI;
    this._rotorVel = W_IDLE;
    this.lockedSlot = 0;
    this.lockedAz = Math.PI;
    this._spinState = null;
    this._prevMarblePos = new THREE.Vector3();
    this._hasPrevMarble = false;
    this._rollAxis = new THREE.Vector3(1, 0, 0);
  }

  setSoundFx(sfx) {
    this.soundFx = sfx;
  }

  _placeRingAtSlot(slotIdx = 0, radius = R_RING, localY = Y_RING) {
    if (!this.winGlowRing) return;
    const stepAng = (Math.PI * 2) / this.slotCount;
    const az = slotIdx * stepAng - this.currentRotorY;
    this.winGlowRing.position.set(Math.sin(az) * radius, localY, -Math.cos(az) * radius);
  }

  attach(drumRoot, worldCenter = { x: 12.6, y: 0.62, z: -12.6 }) {
    const isSameRoot = this.root === drumRoot;
    this.root = drumRoot;
    this.center.set(worldCenter.x, worldCenter.y, worldCenter.z);
    this.rotor = drumRoot.getObjectByName('DRUM_ROTOR') || null;
    this.knob = drumRoot.getObjectByName('DRUM_KNOB') || null;
    this.marble = drumRoot.getObjectByName('DRUM_MARBLE') || null;

    if (!isSameRoot) {
      this.currentRotorY = Math.PI;
      this._rotorVel = W_IDLE;
      this._hasPrevMarble = false;
    }
    if (this.rotor) {
      this.rotor.rotation.y = this.currentRotorY;
    }
    if (this.knob) {
      this.knob.rotation.y = this.currentRotorY;
    }

    if (!this.winGlowRing) {
      const glowMat = new THREE.MeshBasicMaterial({
        color: 0xfde047,
        transparent: true,
        opacity: 0.88,
        side: THREE.DoubleSide
      });
      this.winGlowRing = new THREE.Mesh(new THREE.RingGeometry(0.44, 0.62, 24), glowMat);
      this.winGlowRing.rotation.x = -Math.PI / 2;
      this.winGlowRing.visible = false;
      drumRoot.add(this.winGlowRing);
    } else if (this.winGlowRing.parent !== drumRoot) {
      drumRoot.add(this.winGlowRing);
    }
    this._placeRingAtSlot(this.lockedSlot, R_RING, Y_RING);

    if (this.marble) {
      this._placeMarbleAtSlot(this.lockedSlot, R_REST, Y_REST);
      this._prevMarblePos.copy(this.marble.position);
      this._hasPrevMarble = true;
    }
  }

  _placeMarbleAtSlot(slotIdx, radius = R_REST, localY = Y_REST, bounceOffset = 0, relPhiOffset = 0) {
    if (!this.marble) return;
    const stepAng = (Math.PI * 2) / this.slotCount;
    const slotTheta = slotIdx * stepAng + relPhiOffset;
    const az = slotTheta - this.currentRotorY;
    this.marble.position.set(
      Math.sin(az) * radius,
      localY + bounceOffset,
      -Math.cos(az) * radius
    );
  }

  _applyMarbleSelfRoll(dt = 0) {
    if (!this.marble) return;
    const cur = this.marble.position;
    if (this._hasPrevMarble) {
      const dx = cur.x - this._prevMarblePos.x;
      const dz = cur.z - this._prevMarblePos.z;
      const dist = Math.hypot(dx, dz);
      if (dist > 1e-4) {
        this._rollAxis.set(dz, 0, -dx).normalize();
        this.marble.rotateOnWorldAxis(this._rollAxis, dist / R_BALL);
      } else if (dt > 0 && !this._spinState) {
        // Bi nhẹ nhàng lắc nhỏ theo mâm
        this.marble.rotation.y += W_IDLE * dt * 0.25;
      }
    }
    this._prevMarblePos.copy(cur);
    this._hasPrevMarble = true;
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
    this.soundFx?.stopBallRollHum();

    const twopi = Math.PI * 2;
    const stepAng = twopi / this.slotCount;
    const slotTheta = targetSlot * stepAng;

    const startRotorY = this.currentRotorY;
    const dW = 5.2 + Math.random() * 1.2;
    const tauR = 1.65;
    const rotorAt = (t) => startRotorY + W_IDLE * t + dW * tauR * (1 - Math.exp(-t / tauR));
    const rotorVelAt = (t) => W_IDLE + dW * Math.exp(-t / tauR);

    const t1 = 1.15;
    const t2 = 1.55;
    const tb1 = 1.92;
    const tb2 = 2.28;
    const t3 = 2.62;
    const duration = 3.05;
    const holdDuration = bonusTriggered ? 0.55 : 0.38;

    const rT2 = rotorAt(t2);
    // Chọn 1 trong 8 chướng ngại đồng (az = k * π/4) sao cho sau va chạm bi nảy tiến 3..6 ô đúng targetSlot
    const desiredPostPhi = (3.0 + Math.random() * 3.0) * stepAng;
    const idealAzHit = mod2Pi(slotTheta - desiredPostPhi - rT2);
    let bestK = 0;
    let bestDiff = 999;
    for (let k = 0; k < 8; k++) {
      const kAng = k * (Math.PI * 0.25);
      const diff = Math.abs(wrapDeltaPi(kAng - idealAzHit));
      if (diff < bestDiff) {
        bestDiff = diff;
        bestK = k;
      }
    }

    const azHitMod = bestK * (Math.PI * 0.25);
    const phiHit = azHitMod + rT2;
    // Giải nguyên m để phiTarget = slotTheta + 2π*m nằm trong [phiHit + 2*stepAng, phiHit + 9*stepAng]
    let mTarget = Math.ceil((phiHit + 2.0 * stepAng - slotTheta) / twopi);
    let phiTarget = slotTheta + twopi * mTarget;
    if (phiTarget - phiHit > 9.0 * stepAng) {
      mTarget -= 1;
      phiTarget = slotTheta + twopi * mTarget;
    }
    const totalDeltaPhi = phiTarget - phiHit;
    const bounce2Frac = 0.86 + (Math.random() - 0.5) * 0.04;

    const azStart = Math.random() * twopi;
    const extraTurns = 3.6 + Math.random() * 1.0;
    const kBall = Math.ceil((azStart + twopi * extraTurns - azHitMod) / twopi);
    const azHitTotal = azHitMod + kBall * twopi;

    this.lockedAz = slotTheta - rotorAt(duration);
    this._spinState = {
      t: 0,
      t1,
      t2,
      tb1,
      tb2,
      t3,
      duration,
      holdDuration,
      bonusTriggered: Boolean(bonusTriggered),
      speedMult: Math.max(0.5, speedMult),
      targetSlot,
      slotTheta,
      startRotorY,
      dW,
      tauR,
      rotorAt,
      rotorVelAt,
      azStart,
      azHitTotal,
      phiHit,
      phiTarget,
      totalDeltaPhi,
      bounce2Frac,
      humStarted: false,
      deflectorPlayed: false,
      bounce1Played: false,
      bounce2Played: false,
      settledPlayed: false,
      lastSlotCell: null,
      doneCalled: false,
      onDone
    };
  }

  isSpinning() {
    return Boolean(this._spinState);
  }

  update(dt) {
    if (!this.rotor || !this.marble) return;
    const stepAng = (Math.PI * 2) / this.slotCount;

    // 1. Trạng thái nghỉ: mâm vẫn quay êm liên tục quanh trục và bi nằm gọn theo ô trúng
    if (!this._spinState) {
      const kIdle = 1 - Math.exp(-3.5 * dt);
      this._rotorVel = THREE.MathUtils.lerp(this._rotorVel, W_IDLE, kIdle);
      this.currentRotorY += this._rotorVel * dt;
      this.rotor.rotation.y = this.currentRotorY;
      if (this.knob) this.knob.rotation.y = this.currentRotorY;
      this._placeMarbleAtSlot(this.lockedSlot, R_REST, Y_REST, 0);
      this._applyMarbleSelfRoll(dt);
      return;
    }

    const st = this._spinState;
    const stepDt = Math.min(0.06, dt) * (st.speedMult || 1.0);
    st.t += stepDt;

    this.currentRotorY = st.rotorAt(st.t);
    this._rotorVel = st.rotorVelAt(st.t);
    this.rotor.rotation.y = this.currentRotorY;
    if (this.knob) {
      // Tay vặn khẽ xoắn tròn khớp hoàn toàn sau ~0.8s về cùng mâm
      const knobFlick = (Math.PI * 2) * (1 - Math.exp(-st.t / 0.42));
      this.knob.rotation.y = this.currentRotorY + knobFlick;
    }

    let r = R_REST;
    let y = Y_REST;
    let az = st.slotTheta - this.currentRotorY;

    if (st.t <= st.t2) {
      // PHA 1 & PHA 2: Quỹ đạo xoáy vành ngoài ngược chiều mâm + mất ly tâm tụt dốc
      const u = Math.min(1, st.t / st.t2);
      const q = 0.40 * u + 0.60 * (1 - Math.pow(1 - u, 2.3));
      const dq = 0.40 + 0.60 * 2.3 * Math.pow(1 - u, 1.3);
      az = st.azStart + (st.azHitTotal - st.azStart) * q;

      if (!st.humStarted) {
        st.humStarted = true;
        this.soundFx?.startBallRollHum();
      }
      this.soundFx?.updateBallRollHum(Math.min(1, Math.max(0.15, (dq - 0.35) / 1.4)));

      if (st.t <= st.t1) {
        r = 4.20;
        y = 1.96;
      } else {
        const p2 = (st.t - st.t1) / (st.t2 - st.t1);
        r = THREE.MathUtils.lerp(4.20, 3.94, Math.pow(p2, 1.85));
        y = yApron(r);
      }
      this.marble.position.set(Math.sin(az) * r, y, -Math.cos(az) * r);
      this._applyMarbleSelfRoll(stepDt);
      return;
    }

    // Vừa vượt t2: tắt tiếng rít rãnh & gõ va chướng ngại đồng (Deflector)
    if (!st.deflectorPlayed) {
      st.deflectorPlayed = true;
      this.soundFx?.stopBallRollHum();
      this.soundFx?.playDeflectorClack(1.0);
    }

    if (st.t <= st.t3) {
      // PHA 3 & PHA 4: 3 nhịp nảy văng từ chướng ngại qua các vách ngăn vào đúng hốc số
      let phi = st.phiTarget;
      let hop = 0;

      if (st.t <= st.tb1) {
        const p = (st.t - st.t2) / (st.tb1 - st.t2);
        const ep = 1 - Math.pow(1 - p, 1.55);
        phi = st.phiHit + st.totalDeltaPhi * 0.52 * ep;
        r = THREE.MathUtils.lerp(3.94, 3.12, p);
        hop = Math.sin(p * Math.PI) * 0.30;
        y = THREE.MathUtils.lerp(yApron(3.94), 1.38, p) + hop;
      } else if (st.t <= st.tb2) {
        if (!st.bounce1Played) {
          st.bounce1Played = true;
          this.soundFx?.playPocketBounce(0.85);
        }
        const p = (st.t - st.tb1) / (st.tb2 - st.tb1);
        const ep = 1 - Math.pow(1 - p, 1.65);
        phi = st.phiHit + st.totalDeltaPhi * THREE.MathUtils.lerp(0.52, st.bounce2Frac, ep);
        r = THREE.MathUtils.lerp(3.12, 2.60, p);
        hop = Math.sin(p * Math.PI) * 0.16;
        y = THREE.MathUtils.lerp(1.38, Y_REST + 0.04, p) + hop;
      } else {
        if (!st.bounce2Played) {
          st.bounce2Played = true;
          this.soundFx?.playPocketBounce(0.55);
        }
        const p = (st.t - st.tb2) / (st.t3 - st.tb2);
        const ep = 1 - Math.pow(1 - p, 1.85);
        phi = st.phiHit + st.totalDeltaPhi * THREE.MathUtils.lerp(st.bounce2Frac, 1.0, ep);
        r = THREE.MathUtils.lerp(2.60, R_REST, p);
        hop = Math.sin(p * Math.PI) * 0.08;
        y = THREE.MathUtils.lerp(Y_REST + 0.04, Y_REST, p) + hop;
      }

      const cell = Math.floor((phi + stepAng * 0.5) / stepAng);
      if (st.lastSlotCell !== null && cell !== st.lastSlotCell) {
        const remP = Math.max(0.1, 1 - (st.t - st.t2) / (st.t3 - st.t2));
        this.soundFx?.playSlotTick(remP);
      }
      st.lastSlotCell = cell;

      az = phi - this.currentRotorY;
      this.marble.position.set(Math.sin(az) * r, y, -Math.cos(az) * r);
      this._applyMarbleSelfRoll(stepDt);
      return;
    }

    if (!st.settledPlayed) {
      st.settledPlayed = true;
      this.soundFx?.playPocketBounce(0.32);
      if (st.bonusTriggered) {
        this.soundFx?.playDrumBonusChime();
      }
    }

    if (st.t <= st.duration) {
      // PHA 5: Bi rung tắt dần cùng hốc đang quay & bật vòng hào quang quanh ô số trúng
      const p5 = (st.t - st.t3) / (st.duration - st.t3);
      const damp = 1 - p5;
      const relOff = Math.sin(p5 * Math.PI * 3.0) * 0.075 * damp;
      const rOff = Math.sin(p5 * Math.PI * 2.0) * 0.045 * damp;
      const yOff = Math.abs(Math.sin(p5 * Math.PI * 2.0)) * 0.055 * damp;
      this._placeMarbleAtSlot(st.targetSlot, R_REST + rOff, Y_REST, yOff, relOff);
      this._applyMarbleSelfRoll(stepDt);
      this._placeRingAtSlot(st.targetSlot, R_RING, Y_RING);
      if (this.winGlowRing) {
        this.winGlowRing.visible = true;
        this.winGlowRing.material.opacity = 0.55 + 0.40 * Math.abs(Math.sin(st.t * 14));
        this.winGlowRing.scale.setScalar(1 + 0.07 * Math.sin(st.t * 14));
      }
      return;
    }

    // Hoàn tất: khóa bi trong hốc & vòng sáng quay bám đúng theo rotor trong lúc giữ
    this.lockedSlot = st.targetSlot;
    this._placeMarbleAtSlot(st.targetSlot, R_REST, Y_REST, 0);
    this._applyMarbleSelfRoll(stepDt);
    this._placeRingAtSlot(st.targetSlot, R_RING, Y_RING);
    if (this.winGlowRing) {
      this.winGlowRing.visible = true;
      this.winGlowRing.material.opacity = 0.9;
      this.winGlowRing.scale.setScalar(1);
    }

    if (!st.doneCalled && st.t >= st.duration + st.holdDuration) {
      st.doneCalled = true;
      this.soundFx?.stopBallRollHum();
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
// LÁ BÀI 3D BAY LÊN TỪ CHỒNG BÀI HÀNH TRÌNH / LỄ HỘI & LẬT MỞ
// ============================================================================

export function drawDeckEmblemVector(ctx, kind, cx, cy, r = 46) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  if (kind === 'backpack') {
    // Biểu tượng Ba lô Du hành (Thẻ Hành Trình)
    ctx.strokeStyle = '#FFFDF5';
    ctx.fillStyle = '#FDE68A';
    ctx.lineWidth = Math.max(3, r * 0.11);
    // Quai xách trên
    ctx.beginPath();
    ctx.arc(0, -r * 0.52, r * 0.22, Math.PI, 0, false);
    ctx.stroke();

    // Thân ba lô bo tròn
    const bw = r * 1.04;
    const bh = r * 1.18;
    const x = -bw * 0.5;
    const y = -bh * 0.38;
    const rr = r * 0.22;
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.arcTo(x + bw, y, x + bw, y + bh, rr);
    ctx.arcTo(x + bw, y + bh, x, y + bh, rr);
    ctx.arcTo(x, y + bh, x, y, rr);
    ctx.arcTo(x, y, x + bw, y, rr);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Đường nắp & túi trước
    ctx.beginPath();
    ctx.moveTo(x + 2, -r * 0.02);
    ctx.quadraticCurveTo(0, r * 0.12, x + bw - 2, -r * 0.02);
    ctx.stroke();

    ctx.fillStyle = '#B91C1C';
    ctx.strokeStyle = '#FFFDF5';
    ctx.fillRect(-r * 0.30, r * 0.14, r * 0.60, r * 0.34);
    ctx.strokeRect(-r * 0.30, r * 0.14, r * 0.60, r * 0.34);

    // Khóa đồng giữa nắp
    ctx.fillStyle = '#FFFDF5';
    ctx.fillRect(-r * 0.08, -r * 0.02, r * 0.16, r * 0.20);
  } else {
    // Biểu tượng Đèn lồng Hội An (Thẻ Lễ Hội)
    ctx.strokeStyle = '#FEF3C7';
    ctx.lineWidth = Math.max(3, r * 0.09);
    // Dây treo trên
    ctx.beginPath();
    ctx.moveTo(0, -r * 0.85);
    ctx.lineTo(0, -r * 0.54);
    ctx.stroke();

    // Chụp đèn trên
    ctx.fillStyle = '#F59E0B';
    ctx.fillRect(-r * 0.24, -r * 0.56, r * 0.48, r * 0.12);

    // Bầu đèn lồng phát sáng
    ctx.fillStyle = '#FDE68A';
    ctx.beginPath();
    ctx.ellipse(0, 0, r * 0.52, r * 0.48, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#FFFDF5';
    ctx.stroke();

    // Nan đèn cong dọc
    ctx.strokeStyle = '#0E7490';
    ctx.lineWidth = Math.max(2, r * 0.06);
    ctx.beginPath();
    ctx.ellipse(0, 0, r * 0.24, r * 0.46, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, -r * 0.46);
    ctx.lineTo(0, r * 0.46);
    ctx.stroke();

    // Chụp đèn dưới & tua rua
    ctx.fillStyle = '#F59E0B';
    ctx.fillRect(-r * 0.20, r * 0.44, r * 0.40, r * 0.11);
    ctx.strokeStyle = '#FDE68A';
    ctx.lineWidth = Math.max(2, r * 0.07);
    for (const dx of [-0.12, 0, 0.12]) {
      ctx.beginPath();
      ctx.moveTo(r * dx, r * 0.55);
      ctx.lineTo(r * dx, r * 0.84);
      ctx.stroke();
    }
  }
  ctx.restore();
}

function makeDeckCardTexture(title, emblemKind, bgHex, accentHex = '#F2C14E') {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 360;
  const ctx = canvas.getContext('2d');
  const grad = ctx.createLinearGradient(0, 0, 256, 360);
  grad.addColorStop(0, bgHex);
  grad.addColorStop(1, '#121a2a');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 256, 360);

  ctx.strokeStyle = accentHex;
  ctx.lineWidth = 10;
  ctx.strokeRect(12, 12, 232, 336);
  ctx.strokeStyle = 'rgba(255, 251, 235, 0.55)';
  ctx.lineWidth = 3;
  ctx.strokeRect(24, 24, 208, 312);

  // Vòng huy hiệu trung tâm
  ctx.fillStyle = 'rgba(255, 255, 255, 0.12)';
  ctx.beginPath();
  ctx.arc(128, 148, 74, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = accentHex;
  ctx.lineWidth = 4;
  ctx.stroke();

  if (emblemKind === 'backpack' || emblemKind === 'lantern') {
    drawDeckEmblemVector(ctx, emblemKind, 128, 148, 50);
  } else {
    ctx.fillStyle = '#FFFDF5';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = "800 96px 'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif";
    ctx.fillText(emblemKind, 128, 150);
  }

  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = "800 28px 'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif";
  ctx.fillStyle = '#FEF3C7';
  ctx.fillText(title, 128, 282);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export class CardDrawRig3D {
  constructor(scene, particlePool = null, soundFx = null) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;

    this.frontTexChance = makeDeckCardTexture('HÀNH TRÌNH', 'backpack', '#B91C1C', '#FBBF24');
    this.frontTexChest = makeDeckCardTexture('LỄ HỘI', 'lantern', '#0E7490', '#38BDF8');
    const edgeMat = new THREE.MeshStandardMaterial({ color: 0xfef3c7, roughness: 0.72, metalness: 0.05 });
    const faceMat = new THREE.MeshStandardMaterial({ color: 0xfef8ec, roughness: 0.75, metalness: 0.02 });

    this.topMat = new THREE.MeshStandardMaterial({ map: this.frontTexChance, roughness: 0.72, metalness: 0.02 });
    const geo = new THREE.BoxGeometry(2.85, 0.08, 3.95);
    this.cardMesh = new THREE.Mesh(geo, [edgeMat, edgeMat, this.topMat, faceMat, edgeMat, edgeMat]);
    this.cardMesh.castShadow = true;
    this.cardMesh.visible = false;
    this.scene.add(this.cardMesh);

    this._state = null;
    this._camDir = new THREE.Vector3();
    this._tmpPos = new THREE.Vector3();
    this._startQuat = new THREE.Quaternion();
    this._endQuat = new THREE.Quaternion();
    this._spinQuat = new THREE.Quaternion();
    this._flipEuler = new THREE.Euler();
    this._upAxis = new THREE.Vector3(0, 1, 0);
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

    const startPos = isChance ? new THREE.Vector3(-14.2, 1.16, 8.2) : new THREE.Vector3(-8.2, 1.16, 14.2);
    const liftPos = startPos.clone().add(new THREE.Vector3(0, 4.4, 0));
    const targetPos = startPos.clone().add(new THREE.Vector3(0, 8.4, 0));
    const startEuler = new THREE.Euler(0, Math.PI / 4, 0);
    const startQuat = new THREE.Quaternion().setFromEuler(startEuler);
    const endQuat = startQuat.clone();

    if (camera) {
      camera.getWorldDirection(this._camDir);
      const camDist = Math.max(11.5, Math.min(24.0, camera.position.distanceTo(new THREE.Vector3(0, 1.5, 0)) * 0.25));
      targetPos.copy(camera.position).add(this._camDir.multiplyScalar(camDist));
      targetPos.y = Math.max(7.2, targetPos.y);
      const alignQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0));
      endQuat.copy(camera.quaternion).multiply(alignQ);
    }

    const midPos = liftPos.clone().lerp(targetPos, 0.5);
    midPos.y = Math.max(liftPos.y, targetPos.y) + 2.6;
    const sweepCurve = new THREE.QuadraticBezierCurve3(liftPos, midPos, targetPos);

    this.cardMesh.visible = true;
    this.cardMesh.position.copy(startPos);
    this.cardMesh.quaternion.copy(startQuat);
    this.cardMesh.scale.setScalar(1.0);
    this.soundFx?.playCardFlip();
    this.particlePool?.spawnBurstRing(startPos, isChance ? 0xf59e0b : 0x38bdf8, 18);

    this._state = {
      t: 0,
      duration: 1.04,
      speedMult: Math.max(0.5, speedMult),
      isChance,
      startPos,
      liftPos,
      targetPos,
      sweepCurve,
      startQuat,
      endQuat,
      lastSparkT: 0,
      burstAtCenter: false,
      onDone
    };
  }

  update(dt) {
    if (!this._state) return;
    const st = this._state;
    st.t += dt * st.speedMult;
    const p = Math.min(1, st.t / st.duration);

    if (p < 0.26) {
      // Nhịp 1: Bốc lên khỏi chồng bài, nghiêng nhẹ khoe mặt lưng thẻ
      const k = easeInOutCubic(p / 0.26);
      this.cardMesh.position.lerpVectors(st.startPos, st.liftPos, k);
      this.cardMesh.quaternion.slerpQuaternions(st.startQuat, st.endQuat, k * 0.28);
      this.cardMesh.scale.setScalar(1.0 + 0.14 * k);
    } else if (p < 0.78) {
      // Nhịp 2: Lướt cong mềm ra giữa khung nhìn + lật xoay 360° khoe thẻ
      const k = easeInOutCubic((p - 0.26) / 0.52);
      st.sweepCurve.getPoint(k, this._tmpPos);
      this.cardMesh.position.copy(this._tmpPos);
      this.cardMesh.quaternion.slerpQuaternions(st.startQuat, st.endQuat, 0.28 + 0.72 * k);
      this._flipEuler.set(0, k * Math.PI * 2, 0);
      this._spinQuat.setFromAxisAngle(this._upAxis, this._flipEuler.y);
      this.cardMesh.quaternion.multiply(this._spinQuat);
      this.cardMesh.scale.setScalar(1.14 + 0.44 * k);
      if (st.t - st.lastSparkT >= 0.055) {
        st.lastSparkT = st.t;
        this.particlePool?.spawnDust(this._tmpPos, 3, st.isChance ? 0xfbbf24 : 0x38bdf8);
      }
    } else {
      // Nhịp 3: Khựng sáng giữa màn hình rồi thu gọn nhường cho Modal thẻ
      const k = (p - 0.78) / 0.22;
      this.cardMesh.position.copy(st.targetPos);
      this.cardMesh.quaternion.copy(st.endQuat);
      if (!st.burstAtCenter) {
        st.burstAtCenter = true;
        this.particlePool?.spawnBurstRing(st.targetPos, st.isChance ? 0xf59e0b : 0x38bdf8, 16);
      }
      const scaleOut = k < 0.45 ? 1.58 + 0.12 * Math.sin((k / 0.45) * Math.PI) : 1.58 * (1 - (k - 0.45) / 0.55);
      this.cardMesh.scale.setScalar(Math.max(0.05, scaleOut));
    }

    if (p >= 1) {
      this.cardMesh.visible = false;
      const cb = st.onDone;
      this._state = null;
      if (cb) cb();
    }
  }
}

// ============================================================================
// ĐỒNG XU ĐÔNG SƠN 3D BAY CHẬM & RÕ KHI MUA / TRẢ PHÍ / NHẬN TIỀN
// ============================================================================

const MAX_TRANSFER_COINS = 96;

function createDongSonCoinTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');
  const cx = 128;
  const cy = 128;

  const grad = ctx.createRadialGradient(cx - 26, cy - 28, 12, cx, cy, 126);
  grad.addColorStop(0.0, '#fff5b8');
  grad.addColorStop(0.45, '#f5b82e');
  grad.addColorStop(0.84, '#d97706');
  grad.addColorStop(1.0, '#b45309');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 256, 256);

  // Vành gờ đúc nổi đôi sáng - tối quanh mép đồng xu
  ctx.strokeStyle = '#78350f';
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.arc(cx, cy, 114, 0, Math.PI * 2);
  ctx.stroke();

  ctx.strokeStyle = '#fef3c7';
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.arc(cx, cy, 104, 0, Math.PI * 2);
  ctx.stroke();

  // Hoa văn chấm tròn nổi quanh vành ngoài
  ctx.fillStyle = '#fffbeb';
  for (let i = 0; i < 24; i++) {
    const a = (Math.PI * 2 * i) / 24;
    const px = cx + Math.cos(a) * 90;
    const py = cy + Math.sin(a) * 90;
    ctx.beginPath();
    ctx.arc(px, py, 3.6, 0, Math.PI * 2);
    ctx.fill();
  }

  // Vòng trong bao ngôi sao Đông Sơn
  ctx.strokeStyle = '#92400e';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(cx, cy, 74, 0, Math.PI * 2);
  ctx.stroke();

  // Ngôi sao mặt trời 12 cánh Đông Sơn tương phản rõ ở tâm
  ctx.save();
  ctx.translate(cx, cy);
  ctx.fillStyle = '#fff9d6';
  ctx.strokeStyle = '#92400e';
  ctx.lineWidth = 3;
  ctx.beginPath();
  const rays = 12;
  for (let i = 0; i < rays * 2; i++) {
    const r = i % 2 === 0 ? 64 : 25;
    const a = (Math.PI * i) / rays - Math.PI / 2;
    const x = Math.cos(a) * r;
    const y = Math.sin(a) * r;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = '#f59e0b';
  ctx.beginPath();
  ctx.arc(0, 0, 16, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
  ctx.restore();

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export class CoinTransferRig3D {
  constructor(scene, particlePool = null, soundFx = null) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;
    this._speedMultiplier = 1.0;

    const coinTex = createDongSonCoinTexture();
    const rimMat = new THREE.MeshStandardMaterial({
      color: 0xf59e0b,
      metalness: 0.78,
      roughness: 0.24,
      emissive: 0x78350f,
      emissiveIntensity: 0.35
    });
    const faceMat = new THREE.MeshStandardMaterial({
      map: coinTex,
      color: 0xffe58f,
      metalness: 0.62,
      roughness: 0.26,
      emissive: 0x6b4300,
      emissiveIntensity: 0.28
    });

    const geo = new THREE.CylinderGeometry(0.42, 0.42, 0.11, 24);
    this.mesh = new THREE.InstancedMesh(geo, [rimMat, faceMat, faceMat], MAX_TRANSFER_COINS);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.castShadow = false;

    this._dummy = new THREE.Object3D();
    this._dummy.scale.setScalar(0);
    this._dummy.updateMatrix();
    for (let i = 0; i < MAX_TRANSFER_COINS; i++) {
      this.mesh.setMatrixAt(i, this._dummy.matrix);
    }
    scene.add(this.mesh);

    this.coins = Array.from({ length: MAX_TRANSFER_COINS }, () => ({
      active: false,
      life: 0,
      maxLife: 1.18,
      arcHeight: 4.8,
      accentHex: 0xfacc15,
      idx: 0,
      total: 1,
      midSparked: false,
      onArrive: null,
      fromPos: { x: 0, y: 0, z: 0 },
      toPos: { x: 0, y: 0, z: 0 },
      sideOffset: { x: 0, z: 0 },
      phase: 0
    }));
  }

  setSpeedMultiplier(mult = 1.0) {
    this._speedMultiplier = Math.max(0.5, Number(mult) || 1.0);
  }

  _alloc() {
    for (let i = 0; i < MAX_TRANSFER_COINS; i++) {
      if (!this.coins[i].active) return i;
    }
    let bestIdx = 0;
    let maxP = -1;
    for (let i = 0; i < MAX_TRANSFER_COINS; i++) {
      const p = this.coins[i].life / Math.max(0.01, this.coins[i].maxLife);
      if (p > maxP) {
        maxP = p;
        bestIdx = i;
      }
    }
    return bestIdx;
  }

  spawnTransfer(
    fromPos,
    toPos,
    { count = null, amount = 0, arcHeight = null, duration = null, stagger = null, accentHex = 0xfacc15, onArrive = null } = {}
  ) {
    if (!fromPos || !toPos) return;
    const absAmt = Math.abs(Math.round(Number(amount) || 0));
    const coinCount = count != null
      ? Math.max(1, Math.min(18, Math.round(count)))
      : absAmt <= 40
        ? 5
        : absAmt <= 120
          ? 7
          : absAmt <= 250
            ? 10
            : 12;

    const dx = toPos.x - fromPos.x;
    const dz = toPos.z - fromPos.z;
    const horizDist = Math.hypot(dx, dz);
    const perpX = horizDist > 0.05 ? -dz / horizDist : 0;
    const perpZ = horizDist > 0.05 ? dx / horizDist : 1;

    const baseLife = duration ?? 1.18;
    const stepStagger = stagger ?? 0.085;
    const arcH = arcHeight ?? Math.min(7.2, Math.max(4.4, 3.6 + horizDist * 0.095));

    for (let i = 0; i < coinCount; i++) {
      const slot = this._alloc();
      const c = this.coins[slot];
      const spread = (i - (coinCount - 1) * 0.5) * 0.22;
      c.active = true;
      c.life = -i * stepStagger;
      c.maxLife = baseLife;
      c.arcHeight = arcH + (i % 3) * 0.24;
      c.accentHex = accentHex;
      c.idx = i;
      c.total = coinCount;
      c.midSparked = false;
      c.onArrive = i === coinCount - 1 ? onArrive : null;
      c.phase = i * 0.65;
      c.fromPos = {
        x: fromPos.x + perpX * spread * 0.45,
        y: (fromPos.y ?? 2.0) + 0.75,
        z: fromPos.z + perpZ * spread * 0.45
      };
      c.toPos = {
        x: toPos.x + (Math.random() - 0.5) * 0.24,
        y: (toPos.y ?? 2.0) + 0.75,
        z: toPos.z + (Math.random() - 0.5) * 0.24
      };
      c.sideOffset = {
        x: perpX * spread * 1.15,
        z: perpZ * spread * 1.15
      };
    }
  }

  update(dt) {
    let dirty = false;
    const effDt = Math.min(0.1, dt) * (this._speedMultiplier || 1.0);

    for (let i = 0; i < MAX_TRANSFER_COINS; i++) {
      const c = this.coins[i];
      if (!c.active) continue;
      dirty = true;
      c.life += effDt;

      if (c.life < 0) {
        this._dummy.scale.setScalar(0);
        this._dummy.updateMatrix();
        this.mesh.setMatrixAt(i, this._dummy.matrix);
        continue;
      }

      const p = c.life / Math.max(0.01, c.maxLife);
      if (p >= 1) {
        c.active = false;
        this._dummy.scale.setScalar(0);
        this._dummy.updateMatrix();
        this.mesh.setMatrixAt(i, this._dummy.matrix);

        if (c.idx === 0 || c.idx === c.total - 1) {
          this.particlePool?.spawnBurstRing(c.toPos, c.accentHex || 0xfacc15, 10);
          this.soundFx?.playCoinClink?.();
        }
        if (c.onArrive) {
          const cb = c.onArrive;
          c.onArrive = null;
          cb();
        }
        continue;
      }

      const e = easeInOutCubic(p);
      const bell = Math.sin(p * Math.PI);
      const px = THREE.MathUtils.lerp(c.fromPos.x, c.toPos.x, e) + c.sideOffset.x * bell;
      const pz = THREE.MathUtils.lerp(c.fromPos.z, c.toPos.z, e) + c.sideOffset.z * bell;
      const py = THREE.MathUtils.lerp(c.fromPos.y, c.toPos.y, e) + bell * c.arcHeight;

      if (!c.midSparked && p >= 0.48) {
        c.midSparked = true;
        if (c.idx % 2 === 0) {
          this.particlePool?.spawnDust({ x: px, y: py, z: pz }, 1, 0xfde047);
        }
      }

      let sc = 1.0;
      if (p < 0.14) {
        sc = THREE.MathUtils.lerp(0.35, 1.05, p / 0.14);
      } else if (p > 0.86) {
        sc = THREE.MathUtils.lerp(1.0, 0.25, (p - 0.86) / 0.14);
      }

      this._dummy.position.set(px, py, pz);
      this._dummy.rotation.set(
        Math.PI * 0.35 + c.life * 3.4 + c.phase,
        c.life * 4.6 + c.phase,
        c.phase * 0.4
      );
      this._dummy.scale.setScalar(sc);
      this._dummy.updateMatrix();
      this.mesh.setMatrixAt(i, this._dummy.matrix);
    }

    if (dirty) {
      this.mesh.instanceMatrix.needsUpdate = true;
    }
  }
}
