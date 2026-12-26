import * as THREE from 'three';
import { AudioBank, SAMPLE_MAP } from './audioBank.js?v=3';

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
// ÂM THANH: TIẾNG NHẠC CỤ TRONG audioBank.js, DƯỚI ĐÂY LÀ TIẾNG THAY THẾ KHI CHƯA TẢI XONG
// ============================================================================

const PENTATONIC_HZ = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66];

export class SoundFX {
  constructor() {
    this.enabled = true;
    this.ctx = null;
    this._rollHum = null;
    this.bank = new AudioBank();
  }

  _ensureCtx() {
    if (!this.enabled) return null;
    try {
      if (!this.ctx) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return null;
        this.ctx = new AudioCtx();
        this.bank.attach(this.ctx);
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
    this.bank.setEnabled(this.enabled);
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

  /** Tiếng xì, tiếng nước, tiếng bánh sắt: nhiễu trắng qua lọc dải. */
  _playNoise(freq, duration = 0.12, q = 1.2, gainPeak = 0.05, delay = 0) {
    const ctx = this._ensureCtx();
    if (!ctx) return;
    if (!this._noiseBuf) {
      this._noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const d = this._noiseBuf.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    const t = ctx.currentTime + delay;
    const src = ctx.createBufferSource();
    src.buffer = this._noiseBuf;
    const f = ctx.createBiquadFilter();
    f.type = 'bandpass';
    f.frequency.value = freq;
    f.Q.value = q;
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(gainPeak, t + duration * 0.22);
    g.gain.exponentialRampToValueAtTime(0.0001, t + duration);
    src.connect(f).connect(g).connect(ctx.destination);
    src.start(t, Math.random() * 0.5);
    src.stop(t + duration + 0.02);
  }

  /** Còi tàu, còi xe, tiếng đẩy thuyền ra khỏi bến. */
  playVehicleStart(mode) {
    if (mode === 'tau') {
      for (const [d, l] of [[0, 0.24], [0.32, 0.5]]) for (const f of [311, 370, 466]) this._playTone(f, l, 'triangle', 0.035, d);
      this._playNoise(2600, 0.5, 0.7, 0.03, 0.1);
    } else if (mode === 'oto') {
      for (const d of [0, 0.17]) { this._playTone(440, 0.1, 'square', 0.022, d); this._playTone(554, 0.1, 'square', 0.018, d); }
    } else {
      this._playNoise(700, 0.6, 0.8, 0.06);
      this._playTone(1175, 0.5, 'sine', 0.03, 0.12);
    }
  }

  /** Tiếng chạy theo nhịp, gọi mỗi khi bánh lăn hoặc mái chèo quạt thêm một nhịp. */
  playVehicleBeat(mode, i, speed = 1) {
    if (mode === 'tau') this._playNoise(i % 4 === 0 ? 900 : 1500, 0.10, 1.1, i % 4 === 0 ? 0.055 : 0.030);
    else if (mode === 'oto') this._playTone(62 + 40 * speed + (i % 2) * 5, 0.12, 'triangle', 0.05);
    else if (mode === 'thuyen') this._playNoise(i % 2 ? 620 : 900, 0.42, 0.9, 0.035);
    else this._playNoise(i % 2 ? 420 : 520, 0.05, 1.6, 0.05);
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

  /** Sấm xa: nhiễu nâu qua lọc thấp, tắt dần. */
  playThunder(power = 0.3) {
    const ctx = this.enabled ? this.ctx : null;
    if (!ctx || ctx.state !== 'running') return;
    try {
      const dur = 2.4;
      const buf = ctx.createBuffer(1, Math.floor(ctx.sampleRate * dur), ctx.sampleRate);
      const d = buf.getChannelData(0);
      let last = 0;
      for (let i = 0; i < d.length; i++) {
        last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02;
        const t = i / ctx.sampleRate;
        d[i] = last * 3.2 * Math.exp(-t * 1.5) * (0.6 + 0.4 * Math.sin(t * 17 + Math.sin(t * 5) * 3));
      }
      const src = ctx.createBufferSource();
      src.buffer = buf;
      const lp = ctx.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = 210;
      const g = ctx.createGain();
      g.gain.value = Math.min(0.5, power);
      src.connect(lp).connect(g).connect(ctx.destination);
      src.start();
    } catch {
      /* thiết bị không cho phát âm thanh */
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

  /** Chuông nhẹ báo tới lượt mình. */
  playYourTurn() {
    this._playTone(1046.5, 0.3, 'sine', 0.03, 0);
    this._playTone(1567.98, 0.4, 'sine', 0.03, 0.12);
  }

  playOpening() {
    this._playTone(130.8, 1.2, 'sine', 0.1, 0);
  }

  playBuildThud() {
    this._playTone(92, 0.12, 'sine', 0.08, 0);
  }

  playVictory() {
    const fanfare = [523.25, 659.25, 783.99, 1046.5, 987.77, 1318.51];
    fanfare.forEach((f, i) => {
      this._playTone(f, i === fanfare.length - 1 ? 0.45 : 0.16, 'triangle', 0.075, i * 0.09);
    });
  }
}

// Có tiếng nhạc cụ thì phát tiếng nhạc cụ, chưa có thì rơi về tiếng bíp ở trên
for (const [name, map] of Object.entries(SAMPLE_MAP)) {
  const beep = SoundFX.prototype[name];
  SoundFX.prototype[name] = function (...args) {
    const hit = this._ensureCtx() && map(...args);
    if (hit && this.bank.play(hit[0], hit[1])) return;
    beep.apply(this, args);
  };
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

// Hệ hạt (bụi, tàn lửa, pháo hoa, giấy màu): fx3d.js
export { ParticlePool } from './fx3d.js?v=78';

// Bàn quay Trống Đồng: vật lí ở wheelSim.js, trình diễn ở wheelRig3d.js
export { BronzeDrumRig3D, dialColors } from './wheelRig3d.js?v=62';

// Máy bay và rút thẻ: xem motion3d.js, biểu tượng xấp bài: xem deckCard.js
export { AirplaneFlightRig3D, CardDrawRig3D } from './motion3d.js?v=65';
export { drawDeckEmblemVector } from './deckCard.js?v=60';

// Xu bay và ngân quỹ trên thảm: xem coins3d.js
