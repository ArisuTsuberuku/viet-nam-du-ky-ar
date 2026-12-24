/**
 * cameraRig.js — Phần tính toán của máy quay, không phụ thuộc Three.js nên thử được bằng node.
 *
 * Máy quay được mô tả như người cầm máy đi quanh một điểm nhìn: điểm nhìn (x, y, z), hướng đứng (yaw),
 * độ cao góc máy (el) và khoảng cách. Nội suy trên các đại lượng này thì hình không bao giờ lật ngang
 * khi đi qua đỉnh đầu bàn quay, và người chơi luôn là tâm của mọi cú xoay.
 *
 * Hai lớp chuyển động:
 *  - Trong cùng một cảnh: lò xo tới hạn bám theo đích đang chạy.
 *  - Khi đổi cảnh: phần lệch giữa góc cũ và góc mới tan dần theo đa thức bậc 5. Vị trí, vận tốc, gia tốc
 *    đều liền mạch, kể cả khi bị đổi cảnh lần nữa giữa chừng.
 */
const TAU = Math.PI * 2;
const TX = 0, TY = 1, TZ = 2, YAW = 3, EL = 4, LD = 5;
const EL_MIN = 0.13;
const EL_MAX = 1.522;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const nearAngle = (a, ref) => a - TAU * Math.round((a - ref) / TAU);

/** Vị trí máy và điểm nhìn → sáu đại lượng quỹ đạo. */
export function toOrbit(p, t, refYaw = 0) {
  const dx = p.x - t.x, dy = p.y - t.y, dz = p.z - t.z;
  const flat = Math.hypot(dx, dz);
  const yaw = flat > 1e-4 ? nearAngle(Math.atan2(dx, dz), refYaw) : refYaw;
  return [t.x, t.y, t.z, yaw, clamp(Math.atan2(dy, flat), EL_MIN, EL_MAX), Math.log(Math.max(0.5, Math.hypot(flat, dy)))];
}

export function fromOrbit(s, p, t) {
  const d = Math.exp(s[LD]);
  const el = clamp(s[EL], EL_MIN, EL_MAX);
  const f = Math.cos(el) * d;
  t.x = s[TX]; t.y = s[TY]; t.z = s[TZ];
  p.x = t.x + Math.sin(s[YAW]) * f;
  p.y = t.y + Math.sin(el) * d;
  p.z = t.z + Math.cos(s[YAW]) * f;
}

/** Đa thức bậc 5 đi từ (x0, v0, a0) về 0 sau T giây, dừng hẳn cả vận tốc lẫn gia tốc. */
export function decay5(x0, v0, a0, T, t) {
  if (t >= T) return 0;
  const T2 = T * T, T3 = T2 * T;
  const A = -(a0 * T2 + 6 * v0 * T + 12 * x0) / (2 * T3 * T2);
  const B = (3 * a0 * T2 + 16 * v0 * T + 30 * x0) / (2 * T2 * T2);
  const C = -(3 * a0 * T2 + 12 * v0 * T + 20 * x0) / (2 * T3);
  return ((((A * t + B) * t + C) * t + a0 / 2) * t + v0) * t + x0;
}

/** Thời gian đổi cảnh: xa hơn, xoay nhiều hơn thì đi lâu hơn để tốc độ trên màn hình vẫn dễ chịu. */
export function blendSeconds(dist, dYaw, dLog, speed = 1) {
  return clamp(0.62 + 0.017 * dist + 0.34 * Math.abs(dYaw) + 0.22 * Math.abs(dLog), 0.62, 2.1) / clamp(speed, 0.75, 4.5);
}

export class OrbitRig {
  constructor() {
    this.out = null;
    this.reduced = false;
  }

  /** Lấy một góc máy làm điểm xuất phát; vel: tốc độ tâm nhìn đang trôi theo nhân vật, nếu có. */
  reset(p, t, vel = null) {
    this.out = toOrbit(p, t, this.out?.[YAW] ?? 0);
    this.vel = vel ? [vel.x, vel.y, vel.z, 0, 0, 0] : [0, 0, 0, 0, 0, 0];
    this.seed = vel ? this.vel.slice() : null;
    this.acc = [0, 0, 0, 0, 0, 0];
    this.shot = null;
    this.t = this.T = 0;
  }

  /** 0 → 1: phần đường đã đi của cú đổi cảnh đang chạy. */
  get progress() {
    return this.shot === null || this.T <= 0 ? 1 : Math.min(1, this.t / this.T);
  }

  _cut(goal, shot, speed) {
    const o = this.out;
    const dist = Math.hypot(goal[TX] - o[TX], goal[TZ] - o[TZ]);
    const T = blendSeconds(dist, goal[YAW] - o[YAW], goal[LD] - o[LD], speed);
    this.shot = shot;
    this.f = goal.slice();
    this.fv = this.seed || [0, 0, 0, 0, 0, 0];
    this.seed = null;
    this.x0 = o.map((v, i) => v - goal[i]);
    this.v0 = this.vel.map((x, i) => x - this.fv[i]);
    this.a0 = this.acc.slice();
    // Đang lao sẵn về phía đích thì rút ngắn kênh đó để không trôi quá đà
    this.Ti = this.x0.map((x, i) => (x * this.v0[i] < 0 ? clamp((-5 * x) / this.v0[i], T * 0.6, T) : T));
    this.t = 0;
    this.T = T;
    // Đi xa thì lùi máy ra và nâng cao một nhịp như cần cẩu, thấy cả nơi đi lẫn nơi đến
    const mid = (o[LD] + goal[LD]) / 2;
    const far = this.reduced ? 0 : clamp((dist - 6) / 22, 0, 1);
    this.liftD = far * Math.max(0, Math.log(8 + 0.42 * dist) - mid);
    this.liftE = far * Math.max(0, 0.78 - (o[EL] + goal[EL]) / 2);
  }

  /**
   * @param {{x,y,z}} pos vị trí máy mong muốn, @param {{x,y,z}} target điểm nhìn mong muốn
   * @param {object} o shot: tên cảnh (đổi tên là đổi cảnh); keepYaw: giữ hướng đứng đang có;
   *                   smooth/turn: độ trễ (giây) khi bám đích và khi xoay theo đích trong cùng cảnh
   */
  step(pos, target, dt, { shot = 'main', speed = 1, keepYaw = false, smooth = 0.3, turn = 0.75 } = {}) {
    const same = this.shot === shot;
    const goal = toOrbit(pos, target, same ? this.f[YAW] : this.out[YAW]);
    if (keepYaw) goal[YAW] = same ? this.f[YAW] : this.out[YAW];
    // Cùng cảnh mà đích nhảy hẳn sang chỗ khác thì cũng là đổi cảnh
    const jumped = same && Math.hypot(goal[TX] - this.goal[TX], goal[TZ] - this.goal[TZ]) > 2.5 + 60 * speed * dt;
    if (jumped) goal[YAW] = nearAngle(goal[YAW], this.out[YAW]);
    if (!same || jumped) this._cut(goal, shot, speed);
    this.goal = goal;
    if (dt <= 0) return;

    for (let i = 0; i < 6; i++) {
      const w = 2 / (i < YAW ? smooth : turn);
      const x = w * dt;
      const e = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x);
      const c = this.f[i] - goal[i];
      const tmp = (this.fv[i] + w * c) * dt;
      this.fv[i] = (this.fv[i] - w * tmp) * e;
      this.f[i] = goal[i] + (c + tmp) * e;
    }
    this.t += dt;
    const u = this.progress;
    const hump = 64 * (u * (1 - u)) ** 3;
    for (let i = 0; i < 6; i++) {
      let v = this.f[i] + (u < 1 ? decay5(this.x0[i], this.v0[i], this.a0[i], this.Ti[i], this.t) : 0);
      if (i === LD) v += this.liftD * hump;
      else if (i === EL) v += this.liftE * hump;
      const nv = (v - this.out[i]) / dt;
      this.acc[i] = (nv - this.vel[i]) / dt;
      this.vel[i] = nv;
      this.out[i] = v;
    }
  }
}
