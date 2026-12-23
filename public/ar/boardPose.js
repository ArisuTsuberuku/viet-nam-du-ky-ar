/** boardPose.js — Tính vị trí bàn in so với camera từ góc các mốc AR. Toán thuần, không phụ thuộc DOM.
 *  Toạ độ bàn: đơn vị bàn 3D, X sang phải, Y xuống mép dưới (trục z của sa bàn), mặt bàn là Z = 0, Z dương đi xuống dưới mặt bàn.
 *  Toạ độ camera: x phải, y xuống, z ra trước. */

/** Bốn góc của ô đen một mốc theo thứ tự trên trái, trên phải, dưới phải, dưới trái. */
export function markerCorners(m) {
  const h = m.size / 2;
  return [[m.x - h, m.z - h], [m.x + h, m.z - h], [m.x + h, m.z + h], [m.x - h, m.z + h]];
}

function solve(A, b) {
  const n = b.length;
  for (let i = 0; i < n; i++) {
    let p = i;
    for (let r = i + 1; r < n; r++) if (Math.abs(A[r][i]) > Math.abs(A[p][i])) p = r;
    if (Math.abs(A[p][i]) < 1e-12) return null;
    [A[i], A[p]] = [A[p], A[i]];
    [b[i], b[p]] = [b[p], b[i]];
    for (let r = i + 1; r < n; r++) {
      const f = A[r][i] / A[i][i];
      if (!f) continue;
      for (let c = i; c < n; c++) A[r][c] -= f * A[i][c];
      b[r] -= f * b[i];
    }
  }
  for (let i = n - 1; i >= 0; i--) {
    for (let c = i + 1; c < n; c++) b[i] -= A[i][c] * b[c];
    b[i] /= A[i][i];
  }
  return b;
}

const normalizer = (pts) => {
  const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length;
  const cy = pts.reduce((s, p) => s + p[1], 0) / pts.length;
  const d = pts.reduce((s, p) => s + Math.hypot(p[0] - cx, p[1] - cy), 0) / pts.length || 1;
  return { cx, cy, k: Math.SQRT2 / d };
};

/** Phép chiếu phẳng (homography) bàn → ảnh bằng bình phương tối thiểu; trả về mảng 9 số theo hàng. */
export function fitHomography(world, image) {
  const a = normalizer(world);
  const b = normalizer(image);
  const N = Array.from({ length: 8 }, () => new Array(8).fill(0));
  const v = new Array(8).fill(0);
  const add = (row, rhs) => { for (let i = 0; i < 8; i++) { v[i] += row[i] * rhs; for (let j = 0; j < 8; j++) N[i][j] += row[i] * row[j]; } };
  world.forEach((w, i) => {
    const X = (w[0] - a.cx) * a.k;
    const Y = (w[1] - a.cy) * a.k;
    const x = (image[i][0] - b.cx) * b.k;
    const y = (image[i][1] - b.cy) * b.k;
    add([X, Y, 1, 0, 0, 0, -x * X, -x * Y], x);
    add([0, 0, 0, X, Y, 1, -y * X, -y * Y], y);
  });
  const h = solve(N, v);
  if (!h) return null;
  const T = [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]];
  // Bỏ chuẩn hoá: H = Tb^-1 · T · Ta
  const Q = T.map((r) => [r[0] * a.k, r[1] * a.k, r[2] - (r[0] * a.cx + r[1] * a.cy) * a.k]);
  const R = [Q[0].map((q, i) => q / b.k + b.cx * Q[2][i]), Q[1].map((q, i) => q / b.k + b.cy * Q[2][i]), Q[2]];
  const s = R[2][2] || 1;
  return R.flat().map((q) => q / s);
}

export const applyHomography = (H, x, y) => {
  const w = H[6] * x + H[7] * y + H[8];
  return [(H[0] * x + H[1] * y + H[2]) / w, (H[3] * x + H[4] * y + H[5]) / w];
};

export function invertHomography(H) {
  const [a, b, c, d, e, f, g, h, i] = H;
  const A = e * i - f * h;
  const B = f * g - d * i;
  const C = d * h - e * g;
  const det = a * A + b * B + c * C;
  return [A, c * h - b * i, b * f - c * e, B, a * i - c * g, c * d - a * f, C, b * g - a * h, a * e - b * d].map((v) => v / det);
}

/** Ước lượng tiêu cự từ homography (tâm ảnh là tâm quang học). Trả về null khi nhìn quá thẳng góc, lúc đó bài toán không có nghiệm tốt. */
export function focalFromHomography(H, cx, cy) {
  const h = [0, 1].map((c) => [H[c] - cx * H[6 + c], H[3 + c] - cy * H[6 + c], H[6 + c]]);
  const n0 = h[0][2] * h[1][2];
  const f2a = -(h[0][0] * h[1][0] + h[0][1] * h[1][1]) / n0;
  const num = h[0][0] ** 2 + h[0][1] ** 2 - h[1][0] ** 2 - h[1][1] ** 2;
  const den = h[1][2] ** 2 - h[0][2] ** 2;
  const f2b = num / den;
  // Trọng số theo độ rõ của phối cảnh
  const wa = Math.abs(n0);
  const wb = Math.abs(den);
  const scale = h[0][0] ** 2 + h[0][1] ** 2 + h[1][0] ** 2 + h[1][1] ** 2;
  const parts = [[f2a, wa], [f2b, wb]].filter(([v, w]) => v > 0 && Number.isFinite(v) && (w * v) / scale > 0.05);
  if (!parts.length) return null;
  const W = parts.reduce((s, p) => s + p[1], 0);
  return Math.sqrt(parts.reduce((s, p) => s + p[0] * p[1], 0) / W);
}

const rodrigues = (r) => {
  const t = Math.hypot(...r);
  if (t < 1e-9) return [1, -r[2], r[1], r[2], 1, -r[0], -r[1], r[0], 1];
  const [x, y, z] = r.map((v) => v / t);
  const c = Math.cos(t);
  const s = Math.sin(t);
  const k = 1 - c;
  return [c + x * x * k, x * y * k - z * s, x * z * k + y * s, y * x * k + z * s, c + y * y * k, y * z * k - x * s, z * x * k - y * s, z * y * k + x * s, c + z * z * k];
};
const mul = (A, B) => { const o = new Array(9); for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[r * 3 + c] = A[r * 3] * B[c] + A[r * 3 + 1] * B[3 + c] + A[r * 3 + 2] * B[6 + c]; return o; };

export const projectPoint = (p, K, x, y, z = 0) => {
  const X = p.R[0] * x + p.R[1] * y + p.R[2] * z + p.t[0];
  const Y = p.R[3] * x + p.R[4] * y + p.R[5] * z + p.t[1];
  const Z = p.R[6] * x + p.R[7] * y + p.R[8] * z + p.t[2];
  return [K.cx + (K.f * X) / Z, K.cy + (K.f * Y) / Z, Z];
};

function poseFromHomography(H, K) {
  const col = (c) => [(H[c] - K.cx * H[6 + c]) / K.f, (H[3 + c] - K.cy * H[6 + c]) / K.f, H[6 + c]];
  let a = col(0);
  let b = col(1);
  let t = col(2);
  let s = 2 / (Math.hypot(...a) + Math.hypot(...b));
  if (t[2] < 0) s = -s;
  a = a.map((v) => v * s);
  b = b.map((v) => v * s);
  t = t.map((v) => v * s);
  // Trực giao hoá đối xứng hai trục
  const e = (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / 2;
  let x = a.map((v, i) => v - e * b[i]);
  let y = b.map((v, i) => v - e * a[i]);
  x = x.map((v, _, q) => v / Math.hypot(...q));
  y = y.map((v, _, q) => v / Math.hypot(...q));
  const d = x[0] * y[0] + x[1] * y[1] + x[2] * y[2];
  y = y.map((v, i) => v - d * x[i]);
  y = y.map((v, _, q) => v / Math.hypot(...q));
  const z = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]];
  return { R: [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]], t };
}

/** Tinh chỉnh vị trí bằng Levenberg–Marquardt trên sai số chiếu lại (pixel). */
export function refinePose(pose, K, world, image, iterations = 12) {
  let cur = pose;
  const cost = (p) => world.reduce((s, w, i) => { const q = projectPoint(p, K, w[0], w[1]); return q[2] <= 0 ? Infinity : s + (q[0] - image[i][0]) ** 2 + (q[1] - image[i][1]) ** 2; }, 0);
  let err = cost(cur);
  let lambda = 1e-3;
  for (let it = 0; it < iterations; it++) {
    const N = Array.from({ length: 6 }, () => new Array(6).fill(0));
    const g = new Array(6).fill(0);
    world.forEach((w, i) => {
      const { R, t } = cur;
      const x = R[0] * w[0] + R[1] * w[1];
      const y = R[3] * w[0] + R[4] * w[1];
      const z = R[6] * w[0] + R[7] * w[1];
      const [X, Y, Z] = [x + t[0], y + t[1], z + t[2]];
      const fz = K.f / Z;
      const u = X / Z;
      const v = Y / Z;
      // Đạo hàm theo phép xoay nhỏ quanh gốc bàn và tịnh tiến
      const Ju = [fz * (-u * y), fz * (z + u * x), fz * -y, fz, 0, -fz * u];
      const Jv = [fz * (-z - v * y), fz * (v * x), fz * x, 0, fz, -fz * v];
      const eu = image[i][0] - (K.cx + K.f * u);
      const ev = image[i][1] - (K.cy + K.f * v);
      for (let a = 0; a < 6; a++) { g[a] += Ju[a] * eu + Jv[a] * ev; for (let b = 0; b < 6; b++) N[a][b] += Ju[a] * Ju[b] + Jv[a] * Jv[b]; }
    });
    const A = N.map((r, i) => r.map((v, j) => (i === j ? v * (1 + lambda) + 1e-12 : v)));
    const d = solve(A, [...g]);
    if (!d) break;
    const next = { R: mul(rodrigues(d.slice(0, 3)), cur.R), t: cur.t.map((v, i) => v + d[3 + i]) };
    const e = cost(next);
    if (e < err) {
      const gain = err - e;
      cur = next;
      err = e;
      lambda = Math.max(1e-7, lambda / 8);
      if (gain < 1e-7 * err) break;
    } else {
      lambda *= 10;
      if (lambda > 1e6) break;
    }
  }
  return { ...cur, rms: Math.sqrt(err / world.length) };
}

/** Từ các mốc nhìn thấy, tính vị trí bàn.
 *  detections: [{ id, corners: [[x,y] x4] }]; markers: danh sách trong data/ar_board_spec.json; size: { width, height, focal? }.
 *  Mốc nhận nhầm (lệch hẳn so với các mốc khác) bị loại dần. Trả về null khi không đủ tin cậy. */
export function estimateBoardPose(detections, markers, { width, height, focal } = {}) {
  const byId = new Map(markers.map((m) => [m.id, m]));
  let used = detections.filter((d) => byId.has(d.id)).map((d) => ({ id: d.id, world: markerCorners(byId.get(d.id)), image: d.corners }));
  used = used.filter((d, i) => used.findIndex((q) => q.id === d.id) === i);
  if (!used.length) return null;
  const long = Math.max(width, height);
  const cx = width / 2;
  const cy = height / 2;
  let H = null;
  while (used.length) {
    H = fitHomography(used.flatMap((d) => d.world), used.flatMap((d) => d.image));
    if (!H) return null;
    const errs = used.map((d) => Math.max(...d.world.map((w, i) => { const q = applyHomography(H, w[0], w[1]); return Math.hypot(q[0] - d.image[i][0], q[1] - d.image[i][1]); })));
    const worst = errs.indexOf(Math.max(...errs));
    if (errs[worst] <= long * 0.006) break;
    if (used.length === 1) return null;
    if (used.length === 2) { // Hai mốc cãi nhau: giữ mốc lớn hơn trên ảnh
      const area = (d) => Math.abs(d.image.reduce((s, p, i) => { const q = d.image[(i + 1) % 4]; return s + p[0] * q[1] - q[0] * p[1]; }, 0));
      used = [area(used[0]) > area(used[1]) ? used[0] : used[1]];
    } else used.splice(worst, 1);
  }
  // Chỉ thấy một mốc quá nhỏ thì phần còn lại của bàn lệch cả ô: coi như chưa thấy
  if (used.length === 1 && Math.min(...used[0].image.map((p, i, a) => Math.hypot(p[0] - a[(i + 1) % 4][0], p[1] - a[(i + 1) % 4][1]))) < long * 0.014) return null;
  const world = used.flatMap((d) => d.world);
  const image = used.flatMap((d) => d.image);
  const measured = used.length >= 3 ? focalFromHomography(H, cx, cy) : null;
  const K = { f: focal || long * 0.85, cx, cy };
  const start = poseFromHomography(H, K);
  let best = refinePose(start, K, world, image);
  if (used.length === 1) { // Một mốc nhỏ có hai lời giải gần bằng nhau: thử lời giải lật quanh hướng nhìn
    const n = [best.R[2], best.R[5], best.R[8]];
    const c = projectPoint(best, K, world[0][0], world[0][1]);
    const v = [(c[0] - cx) / K.f, (c[1] - cy) / K.f, 1];
    const lv = Math.hypot(...v);
    const u = v.map((q) => q / lv);
    const axis = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]];
    const sin = Math.hypot(...axis);
    const cos = n[0] * u[0] + n[1] * u[1] + n[2] * u[2];
    const ang = 2 * Math.atan2(sin, cos);
    if (sin > 0.02) {
      const Rf = mul(rodrigues(axis.map((q) => (q / sin) * ang)), best.R);
      const mx = world.reduce((s, w) => s + w[0], 0) / 4;
      const my = world.reduce((s, w) => s + w[1], 0) / 4;
      const at = (R) => [0, 1, 2].map((r) => R[r * 3] * mx + R[r * 3 + 1] * my);
      const [p, q] = [at(best.R), at(Rf)];
      const alt = refinePose({ R: Rf, t: best.t.map((v2, i) => v2 + p[i] - q[i]) }, K, world, image);
      if (alt.R[8] > 0 && alt.rms < best.rms) best = alt;
    }
  }
  if (used.length === 2 && best.rms > long * 0.00055) return null; // Hai mốc nhỏ không khớp nhau
  if (!(best.t[2] > 0) || best.R[8] <= 0.03) return null; // Phải nhìn thấy mặt trên của bàn
  return { ...best, H, K, focalEstimate: measured && measured > long * 0.5 && measured < long * 2 ? measured : null, markerIds: used.map((d) => d.id) };
}

/** Điểm trên mặt bàn ứng với một điểm ảnh. */
export const imageToBoard = (H, x, y) => applyHomography(invertHomography(H), x, y);

/** Homography ứng với một vị trí đã làm mượt (để chạm ô đúng với hình đang vẽ). */
export const homographyFromPose = (p, K) => {
  const { R, t } = p;
  const M = [[R[0], R[1], t[0]], [R[3], R[4], t[1]], [R[6], R[7], t[2]]];
  return [...M[0].map((v, i) => K.f * v + K.cx * M[2][i]), ...M[1].map((v, i) => K.f * v + K.cy * M[2][i]), ...M[2]];
};

const quatFromR = (R) => {
  const tr = R[0] + R[4] + R[8];
  let q;
  if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; q = [(R[7] - R[5]) / s, (R[2] - R[6]) / s, (R[3] - R[1]) / s, s / 4]; } else if (R[0] > R[4] && R[0] > R[8]) { const s = Math.sqrt(1 + R[0] - R[4] - R[8]) * 2; q = [s / 4, (R[1] + R[3]) / s, (R[2] + R[6]) / s, (R[7] - R[5]) / s]; } else if (R[4] > R[8]) { const s = Math.sqrt(1 + R[4] - R[0] - R[8]) * 2; q = [(R[1] + R[3]) / s, s / 4, (R[5] + R[7]) / s, (R[2] - R[6]) / s]; } else { const s = Math.sqrt(1 + R[8] - R[0] - R[4]) * 2; q = [(R[2] + R[6]) / s, (R[5] + R[7]) / s, s / 4, (R[3] - R[1]) / s]; }
  const l = Math.hypot(...q);
  return q.map((v) => v / l);
};
const rFromQuat = ([x, y, z, w]) => [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)];

/** Bộ lọc One Euro cho vị trí và hướng: đứng yên thì mượt, di chuyển nhanh thì bám kịp. */
export class PoseFilter {
  constructor({ minCutoff = 1.2, beta = 0.35, dCutoff = 1.5 } = {}) {
    Object.assign(this, { minCutoff, beta, dCutoff });
    this.reset();
  }

  reset() { this.last = null; this.speed = 0; }

  push(pose, timeMs) {
    const q = quatFromR(pose.R);
    if (!this.last || timeMs - this.last.time > 600) {
      this.last = { t: [...pose.t], q, time: timeMs };
      this.speed = 0;
      return { R: [...pose.R], t: [...pose.t] };
    }
    const dt = Math.max(1e-3, (timeMs - this.last.time) / 1000);
    const alpha = (fc) => { const r = 2 * Math.PI * fc * dt; return r / (r + 1); };
    const L = this.last;
    const dot = L.q.reduce((s, v, i) => s + v * q[i], 0);
    const to = dot < 0 ? q.map((v) => -v) : q;
    const angle = 2 * Math.acos(Math.min(1, Math.abs(dot)));
    const move = Math.hypot(...pose.t.map((v, i) => v - L.t[i])) / Math.max(1, L.t[2]);
    this.speed += alpha(this.dCutoff) * ((move + angle) / dt - this.speed);
    const a = alpha(this.minCutoff + this.beta * this.speed * 40);
    const t = L.t.map((v, i) => v + a * (pose.t[i] - v));
    const n = L.q.map((v, i) => v + a * (to[i] - v));
    const l = Math.hypot(...n);
    this.last = { t, q: n.map((v) => v / l), time: timeMs };
    return { R: rFromQuat(this.last.q), t: [...t] };
  }
}
