/**
 * audioBank.js — Kho tiếng của trò chơi: tiếng động (đàn tranh, trống, đồng xu, gỗ, giấy) và nhạc nền ngày, đêm.
 *
 * Tệp tiếng dựng bằng mã trong scripts/am_thanh, không dùng bản thu của ai. Mọi tiếng động nằm nối tiếp trong một tệp mp3,
 * am_thanh.json ghi vị trí từng tiếng. Chưa tải xong hoặc máy không giải mã được thì SoundFX dùng tiếng bíp như trước.
 */
const DIR = './assets/audio/';
const VER = 'v=1';
const MUSIC_GAIN = 0.17;
const FADE = 2.4;

export class AudioBank {
  constructor() {
    this.sfx = null;
    this.music = new Map();
    this.want = null;
    this.now = null;
    this.musicOn = readFlag('vn_nhac', true);
    // Máy ít bộ nhớ hoặc đang bật tiết kiệm dữ liệu: chỉ giữ tiếng động
    this.noMusic = (navigator.deviceMemory || 8) <= 2 || Boolean(navigator.connection?.saveData);
    this._last = new Map();
    this._voices = 0;
  }

  attach(ctx) {
    if (this.ctx) return;
    this.ctx = ctx;
    this.master = ctx.createGain();
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -14;
    comp.ratio.value = 3.5;
    this.master.connect(comp).connect(ctx.destination);
    this.musicBus = ctx.createGain();
    this.musicBus.connect(this.master);
    // Rời thẻ trình duyệt thì nhạc dừng hẳn, quay lại mới phát tiếp
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) ctx.suspend?.().catch(() => {});
      else if (this.enabled !== false) ctx.resume?.().catch(() => {});
    });
    this._load().catch((e) => console.warn('Không nạp được tiếng của trò chơi, dùng tiếng thay thế', e));
  }

  async _load() {
    const cfg = await fetch(`${DIR}am_thanh.json?${VER}`).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); });
    const buf = await this._decode('hieu_ung');
    // Bộ giải mã mp3 của từng trình duyệt chèn thêm một quãng lặng khác nhau: dò xung mốc để bù
    const d = buf.getChannelData(0);
    const lim = Math.min(d.length, Math.floor(buf.sampleRate * 0.4));
    let at = 0;
    for (let i = 0, top = 0; i < lim; i++) if (Math.abs(d[i]) > top) { top = Math.abs(d[i]); at = i; }
    this.shift = Math.max(-0.02, Math.min(0.12, at / buf.sampleRate - cfg.mark - 0.0003));
    this.cfg = cfg;
    this.sfx = buf;
    this._syncMusic();
  }

  async _decode(name) {
    const raw = await fetch(`${DIR}${name}.mp3?${VER}`).then((r) => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); });
    return new Promise((res, rej) => { const p = this.ctx.decodeAudioData(raw, res, rej); p?.catch?.(rej); });
  }

  /** Phát một tiếng. Trả về false khi chưa sẵn sàng để nơi gọi dùng tiếng thay thế. */
  play(name, { gain = 1, rate = 1, delay = 0, gap = 0.03 } = {}) {
    const at = this.cfg?.sfx[name];
    if (!at || !this.sfx) return false;
    if (this.enabled === false) return true;
    const t = this.ctx.currentTime + delay;
    if (t - (this._last.get(name) ?? -1) < gap || this._voices > 26) return true;
    this._last.set(name, t);
    const src = this.ctx.createBufferSource();
    src.buffer = this.sfx;
    src.playbackRate.value = rate;
    const g = this.ctx.createGain();
    g.gain.value = gain;
    src.connect(g).connect(this.master);
    this._voices += 1;
    src.onended = () => { this._voices -= 1; g.disconnect(); };
    src.start(t, at[0] + this.shift, at[1]);
    return true;
  }

  setEnabled(on) {
    this.enabled = on;
    if (!this.ctx) return;
    this.master.gain.setTargetAtTime(on ? 1 : 0, this.ctx.currentTime, 0.04);
    this._syncMusic();
  }

  setMusicOn(on) {
    this.musicOn = on;
    try { localStorage.setItem('vn_nhac', on ? '1' : '0'); } catch { /* trình duyệt chặn lưu */ }
    this._syncMusic();
  }

  /** 'ngay' | 'dem' | null */
  setMusic(kind) {
    if (this.want === kind) return;
    this.want = kind;
    this._syncMusic();
  }

  /** Hạ nhạc khi có đoạn cần nghe rõ (cảnh mở màn, trúng thưởng), rồi trả lại. */
  duck(sec = 3, to = 0.3) {
    if (!this.ctx) return;
    const g = this.musicBus.gain, t = this.ctx.currentTime;
    g.cancelScheduledValues(t);
    g.setTargetAtTime(to, t, 0.15);
    g.setTargetAtTime(1, t + sec, 0.9);
  }

  _syncMusic() {
    if (!this.cfg) return;
    const kind = this.enabled !== false && this.musicOn && !this.noMusic ? this.want : null;
    if ((this.now?.kind ?? null) === kind) return;
    const old = this.now;
    this.now = null;
    if (old) {
      const t = this.ctx.currentTime;
      old.gain.gain.cancelScheduledValues(t);
      old.gain.gain.setTargetAtTime(0, t, FADE / 4);
      old.src?.stop(t + FADE * 1.4);
      old.dead = true;
    }
    if (!kind) return;
    const cur = (this.now = { kind, gain: this.ctx.createGain(), src: null });
    cur.gain.gain.value = 0;
    cur.gain.connect(this.musicBus);
    const name = `nhac_${kind}`;
    const cached = this.music.get(name) || this._decode(name);
    this.music.clear(); // một bản nhạc giải nén chiếm hơn 20 MB, chỉ giữ bản đang phát
    this.music.set(name, cached);
    Promise.resolve(cached).then((buf) => {
      if (cur.dead) return;
      const m = this.cfg.music[name];
      const src = (cur.src = this.ctx.createBufferSource());
      src.buffer = buf;
      src.loop = true;
      // Đầu và cuối tệp chép lấn sang nhau nên lặp ở giữa phần lấn thì không nghe thấy mối nối
      src.loopStart = m.lead * 0.5;
      src.loopEnd = m.lead * 0.5 + m.loop;
      src.connect(cur.gain);
      const t = this.ctx.currentTime;
      src.start(t, m.lead);
      cur.gain.gain.setTargetAtTime(MUSIC_GAIN, t, FADE / 2);
    }).catch(() => { this.music.delete(name); });
  }
}

export function readFlag(key, fallback) {
  try {
    const v = localStorage.getItem(key);
    return v === null ? fallback : v === '1';
  } catch {
    return fallback;
  }
}

const pick = (list) => list[(Math.random() * list.length) | 0];
const jitter = (k = 0.05) => 1 - k + Math.random() * 2 * k;

/** Tên hàm phát tiếng của SoundFX → tiếng trong kho. */
export const SAMPLE_MAP = {
  playHop: (i = 0) => [`buoc${i % 7}`, { gain: 0.8 }],
  playPopup: (stage = 1) => (stage >= 3 ? ['xay3', { delay: 0.66 }] : ['xay', { delay: 0.74 }]), // trống rơi đúng lúc dỡ giàn
  playBuildThud: () => ['thud', { gain: 0.6, rate: 1.25 * jitter(0.08), gap: 0.08 }],
  playCoin: (gain = true) => [gain ? 'xu_vao' : 'xu_ra', { rate: jitter(0.03) }],
  playCoinClink: () => [pick(['xu0', 'xu1', 'xu2']), { rate: jitter(0.06), gap: 0.02 }],
  playCashRegister: () => ['tien', {}],
  playDrumSpin: () => ['quay', {}],
  playDrumBonusChime: () => ['dup', {}],
  playDeflectorClack: (s = 1) => ['chot', { gain: 0.35 + 0.65 * Math.min(1.2, s), rate: jitter(0.06), gap: 0.02 }],
  playPocketBounce: (s = 0.7) => ['nay', { gain: 0.3 + 0.7 * Math.min(1, s), rate: jitter(0.08), gap: 0.02 }],
  playSlotTick: (r = 0.5) => ['vach', { gain: 0.5 + 0.5 * r, rate: 0.86 + 0.3 * r, gap: 0.02 }],
  playMarbleDrop: () => ['bi_roi', {}],
  playProvinceLift: () => ['nho_dat', { gap: 0.2 }],
  playAirplaneFlight: () => ['may_bay', {}],
  playCardFlip: () => ['lat_the', { gap: 0.08 }],
  playCardShuffle: () => ['tron_the', {}],
  playWoodTap: () => ['cham', { rate: jitter(0.05) }],
  playGavel: () => ['bua', {}],
  playPassGo: () => ['qua_khoi_hanh', {}],
  playTakeover: () => ['mua_dut', {}],
  playAlert: () => ['bao', {}],
  playVictory: () => ['thang', {}],
  playYourTurn: () => ['den_luot', {}],
  playOpening: () => ['mo_man', {}],
  playVehicleStart: (mode) => (mode === 'tau' ? ['tau_coi', {}] : mode === 'thuyen' ? ['nuoc', {}] : null)
};
