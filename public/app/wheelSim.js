/**
 * wheelSim.js — Vật lí hòn bi trên bàn quay Trống Đồng (thuần tính toán, không phụ thuộc Three.js).
 *
 * Máy chủ quyết định ô trúng. Ở đây chỉ dựng lại chuyển động: tích phân bi lăn trong lòng chảo
 * (trọng lực, phản lực pháp tuyến, lăn không trượt 5/7, ma sát lăn, lực cản, va chạm chốt đồng,
 * va chạm vách ngăn đang quay), rồi gieo lại cú búng tay cho tới khi bi tự dừng đúng ô máy chủ đã báo.
 * Không có đoạn nào bị "kéo" về ô: quỹ đạo nhìn thấy là nghiệm vật lí thật.
 *
 * Đơn vị: 1 đơn vị = 8 cm (vành bàn quay thật bán kính 40 cm) nên g = 9,81 m/s² = 122,6 đơn vị/s².
 */
export const WHEEL = {
  SLOTS: 14,
  R_BALL: 0.2,
  G: 122.6,
  /** Mặt cắt cố định (r, y): vành → máng lăn → sườn chảo. */
  STATOR: [[4.33, 2.27], [4.43, 2.17], [4.45, 1.98], [4.41, 1.84], [4.33, 1.75], [4.2, 1.7], [4.06, 1.665], [3.92, 1.6], [3.76, 1.46], [3.62, 1.32], [3.57, 1.26]],
  /** Mặt cắt mâm quay: vành số nghiêng vào trong → gờ → đáy hốc → nón đồng. */
  ROTOR: [[3.55, 1.24], [2.84, 1.02], [2.8, 0.94], [2.48, 0.9], [2.18, 0.94], [2.14, 1.14], [1.7, 1.3], [1.05, 1.62], [0.4, 1.86]],
  /** Vách ngăn hốc: dài theo bán kính, đỉnh cao đều. */
  FRET: { r0: 2.16, r1: 2.86, top: 1.2, half: 0.028 },
  /** 8 chốt đồng hình thoi trên sườn chảo, xen kẽ dọc/ngang. */
  STUDS: { n: 8, r: 3.84, y: 1.6, half: 0.17, rad: 0.06 },
  W_IDLE: 0.24
};

const TAU = Math.PI * 2;
const mod = (a, m) => ((a % m) + m) % m;

export function rotorAngle(sp, t) {
  return sp.rot0 + WHEEL.W_IDLE * t + sp.dW * sp.tau * (1 - Math.exp(-t / sp.tau));
}
export function rotorSpeed(sp, t) {
  return WHEEL.W_IDLE + sp.dW * Math.exp(-t / sp.tau);
}

/** Một lần búng bi. Trả về quỹ đạo lấy mẫu 120 Hz + các tiếng va, hoặc null nếu không hợp lệ. */
export function simulateSpin({ rot0 = Math.PI, dW = 5.6, tau = 2.1, az0 = 0, v0 = 60, seed = 1 } = {}, { maxT = 5.2, record = true } = {}) {
  const { R_BALL: R, G, SLOTS, STATOR, ROTOR, FRET, STUDS } = WHEEL;
  const sp = { rot0, dW, tau };
  const step = TAU / SLOTS;
  const DT = 1 / 960;
  let rnd = seed >>> 0 || 1;
  const rand = () => { rnd = (rnd * 1664525 + 1013904223) >>> 0; return rnd / 4294967296; };

  const rStart = 4.205;
  let x = Math.sin(az0) * rStart, z = -Math.cos(az0) * rStart, y = 1.93;
  let vx = Math.cos(az0) * v0, vz = Math.sin(az0) * v0, vy = 0;
  const samples = record ? [] : null;
  const events = [];
  let tDrop = 0, quiet = 0, lastFret = -1, lastStud = -1, frets = 0;
  const N = Math.floor(maxT / DT);

  for (let i = 0; i < N; i++) {
    const t = i * DT;
    if (record && i % 8 === 0) samples.push(x, y, z);
    const W = rotorSpeed(sp, t);          // rotation.y tăng → góc az của mâm giảm
    const ax = 0, az = 0;
    vy -= G * DT;
    x += (vx + ax * DT) * DT; y += vy * DT; z += (vz + az * DT) * DT;

    const r = Math.hypot(x, z) || 1e-6;
    const ux = x / r, uz = z / r;         // hướng bán kính
    const tx = -uz, tz = ux;              // hướng az tăng: d/daz (sin,-cos) = (cos, sin)

    // 1. Lòng chảo và mâm: hình tròn bán kính R trong mặt phẳng (r, y) chạm đường gấp khúc
    for (let part = 0; part < 2; part++) {
      const P = part === 0 ? STATOR : ROTOR;
      if (part === 0 && r < 3.57 - R) continue;
      if (part === 1 && r > 3.55 + R) continue;
      for (let k = 0; k < P.length - 1; k++) {
        const ar = P[k][0], ay = P[k][1], br = P[k + 1][0], by = P[k + 1][1];
        const dr = br - ar, dy = by - ay;
        const cr0 = Math.hypot(x, z);
        let s = ((cr0 - ar) * dr + (y - ay) * dy) / (dr * dr + dy * dy);
        s = s < 0 ? 0 : s > 1 ? 1 : s;
        let nr = cr0 - (ar + dr * s), ny = y - (ay + dy * s);
        const d = Math.hypot(nr, ny);
        if (d >= R || d < 1e-6) continue;
        nr /= d; ny /= d;
        const pen = R - d;
        x += ux * nr * pen; z += uz * nr * pen; y += ny * pen;
        const vr = vx * ux + vz * uz;
        const vt = vx * tx + vz * tz;
        const vn = vr * nr + vy * ny;
        const surf = part === 1 ? -W * r : 0;
        let nvr = vr, nvy = vy;
        if (vn < 0) {
          const e = vn < -3.2 ? 0.42 : 0;
          const j = -(1 + e) * vn;
          nvr += j * nr; nvy += j * ny;
          if (vn < -5.5 && t > 0.1) events.push([t, 'bowl', Math.min(1, -vn / 22)]);
        }
        // Lăn không trượt: phần trọng lực dọc dốc chỉ còn 5/7 (2/7 đi vào quay bi)
        const gt = G * nr;                  // thành phần đẩy ngang do dốc (theo r)
        nvr -= Math.sign(gt) * Math.min(Math.abs(gt) * (2 / 7) * Math.abs(ny) * DT, Math.abs(nvr));
        // Ma sát lăn + cản không khí, tính theo vận tốc tương đối với bề mặt
        const rel = vt - surf;
        const relS = Math.hypot(rel, nvr);
        const c = part === 0 ? 17 + 0.0135 * vt * vt : 5 + 0.8 * relS;
        const q = relS > 1e-5 ? Math.min(1, (c * DT) / relS) : 1;
        const nvt = vt - rel * q;
        nvr -= nvr * q;
        vx = ux * nvr + tx * nvt; vz = uz * nvr + tz * nvt; vy = nvy;
      }
    }

    // 2. Chốt đồng trên sườn chảo (viên nang nằm yên)
    if (r > 3.4 && r < 4.15) {
      const azb = Math.atan2(x, -z);
      const k = mod(Math.round(azb / (TAU / STUDS.n)), STUDS.n);
      const a = k * (TAU / STUDS.n);
      const sx = Math.sin(a) * STUDS.r, sz = -Math.cos(a) * STUDS.r;
      const radial = k % 2 === 0;
      const dx = radial ? Math.sin(a) : Math.cos(a), dz = radial ? -Math.cos(a) : Math.sin(a);
      let s = (x - sx) * dx + (z - sz) * dz;
      s = Math.max(-STUDS.half, Math.min(STUDS.half, s));
      let nx = x - (sx + dx * s), nz = z - (sz + dz * s), ny = y - STUDS.y;
      const d = Math.hypot(nx, ny, nz);
      if (d < R + STUDS.rad && d > 1e-6) {
        nx /= d; ny /= d; nz /= d;
        const pen = R + STUDS.rad - d;
        x += nx * pen; y += ny * pen; z += nz * pen;
        const vn = vx * nx + vy * ny + vz * nz;
        if (vn < 0) {
          const j = -(1.58) * vn;
          vx += j * nx; vy += j * ny; vz += j * nz;
          if (lastStud !== k || vn < -4) events.push([t, 'stud', Math.min(1, -vn / 16)]);
          lastStud = k;
        }
      }
    }

    // 3. Vách ngăn đang quay cùng mâm
    if (r < FRET.r1 + R + 0.05 && r > FRET.r0 - R && y < FRET.top + R) {
      const rotY = rotorAngle(sp, t);
      const phi = Math.atan2(x, -z) + rotY;          // góc trong hệ mâm
      const k = Math.round(phi / step - 0.5);
      const a = (k + 0.5) * step - rotY;
      const fx = Math.sin(a), fz = -Math.cos(a);
      let s = x * fx + z * fz;
      s = Math.max(FRET.r0, Math.min(FRET.r1, s));
      const cy = Math.min(y, FRET.top - FRET.half);
      let nx = x - fx * s, nz = z - fz * s, ny = y - cy;
      const d = Math.hypot(nx, ny, nz);
      if (d < R + FRET.half && d > 1e-6) {
        nx /= d; ny /= d; nz /= d;
        const pen = R + FRET.half - d;
        x += nx * pen; y += ny * pen; z += nz * pen;
        // vận tốc vách tại điểm chạm
        const wx = Math.cos(a) * -W * s, wz = Math.sin(a) * -W * s;
        const rx = vx - wx, rz = vz - wz;
        const vn = rx * nx + vy * ny + rz * nz;
        if (vn < 0) {
          const e = vn < -1.3 ? 0.62 : 0;
          const j = -(1 + e) * vn;
          vx += j * nx; vy += j * ny; vz += j * nz;
          // mép vách không hoàn hảo: lệch hướng rất nhỏ
          if (vn < -2) { const w = (rand() - 0.5) * 0.10 * -vn; vx += fx * w; vz += fz * w; }
          if (vn < -1.2) { events.push([t, 'fret', Math.min(1, -vn / 14)]); if (lastFret !== k) frets++; lastFret = k; }
        }
      }
    }

    const rr = Math.hypot(x, z);
    if (!tDrop && rr < 4.0) tDrop = t;
    if (rr > 4.6 || y > 4 || y < 0.4 || !Number.isFinite(x)) return null;

    // 4. Đã nằm yên trong hốc?
    if (rr < 2.78 && rr > 2.16 && y < 1.2) {
      const relT = (vx * tx + vz * tz) + W * r;
      const e2 = relT * relT + vy * vy + (vx * ux + vz * uz) ** 2;
      quiet = e2 < 0.9 ? quiet + DT : 0;
      if (quiet > 0.1) {
        const tEnd = t;
        const phi = Math.atan2(x, -z) + rotorAngle(sp, t);
        const slot = mod(Math.round(phi / step), SLOTS);
        const off = Math.atan2(Math.sin(phi - slot * step), Math.cos(phi - slot * step));
        return { slot, off, rRest: rr, yRest: y, tEnd, tDrop, frets, events, rate: 120, samples: record ? Float32Array.from(samples) : null, sp };
      }
    } else quiet = 0;
  }
  return null;
}

/** Gieo cú búng cho tới khi bi tự dừng đúng ô `target`. */
export function findSpin(target, rot0, { tries = 900, minT = 2.5, maxT = 4.2, random = Math.random } = {}) {
  let best = null;
  for (let i = 0; i < tries; i++) {
    const params = {
      rot0,
      dW: 6.0 + random() * 1.4,
      tau: 2.1,
      az0: random() * TAU,
      v0: 54 + random() * 16,
      seed: 1 + Math.floor(random() * 1e9)
    };
    const probe = simulateSpin(params, { maxT, record: false });
    if (!probe || probe.slot !== target) continue;
    if (probe.tEnd < minT) { best ||= params; continue; }
    const full = simulateSpin(params, { maxT, record: true });
    if (full) { full.tries = i + 1; return full; }
  }
  return best ? simulateSpin(best, { maxT, record: true }) : null;
}
