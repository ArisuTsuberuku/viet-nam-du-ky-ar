/**
 * Công trình trên mảnh tỉnh giữa bàn: cỡ và chỗ đứng đổi theo số công trình đang có.
 * Bố cục tính sẵn ở `landmarkLayouts` (scripts/sa_ban/xep_cong_trinh.py); tệp này san nền
 * dưới chân công trình và trượt công trình cũ sang chỗ mới khi tỉnh lên hoặc xuống bậc.
 */
export const MOVE_SEC = 0.85;
const LIFT = 0.004;

const smooth = (t) => { const x = Math.min(1, Math.max(0, t)); return x * x * (3 - 2 * x); };
const mix = (a, b, t) => a + (b - a) * t;

/** Vị trí các công trình khi tỉnh có `stage` công trình. */
export function slotsFor(d, stage, fallback) {
  const lay = d.landmarkLayouts?.[stage];
  if (Array.isArray(lay) && lay.length === stage) return lay;
  return Array.isArray(d.landmarkSlots) && d.landmarkSlots.length === 3 ? d.landmarkSlots : fallback;
}

/** Cỡ lúc công trình mới dựng: khối được nạp theo cỡ này, về sau chỉ đổi tỉ lệ. */
export function birthSlot(d, lv, fallback) {
  return slotsFor(d, lv, fallback)[lv - 1];
}

/** Pháp tuyến trong .glb nén thành số nguyên 8 bit, đan xen 4 byte một đỉnh: phải đọc qua getX/getY/getZ. */
function readNormals(normal) {
  const out = new Float32Array(normal.count * 3);
  for (let i = 0; i < normal.count; i++) out.set([normal.getX(i), normal.getY(i), normal.getZ(i)], i * 3);
  return out;
}

function prepareGround(d) {
  if (d.ground) return d.ground;
  const { position, normal, uv } = d.mesh.geometry.attributes;
  const n = position.count;
  const base = new Float32Array(n);
  const wall = [];
  for (let i = 0; i < n; i++) {
    base[i] = position.getY(i);
    if (uv.getY(i) > 1) wall.push([position.getX(i), position.getZ(i)]);
  }
  // Đỉnh ở sát viền giữ nguyên độ cao, không thì mặt đất hở khỏi thành mảnh
  const free = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    if (uv.getY(i) > 1) continue;
    let near = Infinity;
    for (const [x, z] of wall) near = Math.min(near, Math.hypot(position.getX(i) - x, position.getZ(i) - z));
    free[i] = smooth(near / 0.09);
  }
  d.ground = { base, normal: normal ? readNormals(normal) : null, free, pads: new Map() };
  return d.ground;
}

/** Nền san phẳng cho `stage` công trình: độ cao từng đỉnh và độ cao chân từng công trình. */
export function padsFor(d, stage, fallback) {
  const g = prepareGround(d);
  if (g.pads.has(stage)) return g.pads.get(stage);
  const { position, uv } = d.mesh.geometry.attributes;
  const slots = slotsFor(d, stage, fallback).slice(0, stage);
  const feet = slots.map((s) => {
    const r = s.footprint * 0.5;
    const ys = [];
    let near = Infinity;
    let nearY = d.topY;
    for (let i = 0; i < position.count; i++) {
      if (uv.getY(i) > 1) continue;
      const e = Math.hypot(position.getX(i) - s.x, position.getZ(i) - s.z);
      if (e < r) ys.push(g.base[i]);
      if (e < near) { near = e; nearY = g.base[i]; }
    }
    ys.sort((a, b) => a - b);
    return { x: s.x, z: s.z, r, y: ys.length ? ys[Math.floor(ys.length * 0.6)] : nearY };
  });
  const y = Float32Array.from(g.base);
  const flat = new Float32Array(position.count);
  for (let i = 0; i < position.count; i++) {
    if (!g.free[i]) continue;
    let most = 0;
    let sum = 0;
    let den = 0;
    for (const f of feet) {
      const w = smooth((f.r * 1.45 - Math.hypot(position.getX(i) - f.x, position.getZ(i) - f.z)) / (f.r * 0.4));
      most = Math.max(most, w);
      sum += w * f.y;
      den += w;
    }
    if (!den) continue;
    flat[i] = most * g.free[i];
    y[i] = mix(g.base[i], sum / den, flat[i]);
  }
  const pad = { y, flat, feet: feet.map((f) => f.y + LIFT) };
  g.pads.set(stage, pad);
  return pad;
}

function paintGround(d, from, to, t) {
  const g = d.ground;
  const { position, normal } = d.mesh.geometry.attributes;
  for (let i = 0; i < position.count; i++) {
    position.setY(i, mix(from.y[i], to.y[i], t));
    if (!g.normal) continue;
    const k = mix(from.flat[i], to.flat[i], t);
    const nx = g.normal[i * 3] * (1 - k);
    const ny = mix(g.normal[i * 3 + 1], 1, k);
    const nz = g.normal[i * 3 + 2] * (1 - k);
    const l = Math.hypot(nx, ny, nz) || 1;
    normal.setXYZ(i, nx / l, ny / l, nz / l);
  }
  position.needsUpdate = true;
  if (g.normal) normal.needsUpdate = true;
}

const bare = (d) => {
  const { base } = prepareGround(d);
  return { y: base, flat: new Float32Array(base.length), feet: [] };
};

/** Đặt cỡ, chỗ đứng cho một công trình; nếu nó đang mọc lên thì chỉnh đích của hoạt ảnh. */
function put(grp, x, y, z, k, pops) {
  const pop = pops.find((a) => a.obj === grp);
  grp.position.set(x, y, z);
  if (pop) {
    pop.targetScale = k;
    pop.baseY = y;
  } else grp.scale.setScalar(k);
}

/**
 * Đưa mảnh tỉnh sang bố cục của `stage` công trình (0 = trả lại nền đồi núi ban đầu).
 * `animate`: công trình có sẵn trượt sang chỗ mới, nếu không thì đặt luôn.
 */
export function arrangeLandmarks(d, stage, { animate = false, fallback = null, pops = [] } = {}) {
  if ((d.layoutStage || 0) === stage) return false;
  const to = stage ? padsFor(d, stage, fallback) : bare(d);
  if (!stage) {
    d.layoutMove = null;
    d.layoutStage = 0;
    d.layoutNow = null;
    d.mapLandmarks?.forEach((grp) => { if (grp) grp.userData.at = null; });
    paintGround(d, to, to, 1);
    return false;
  }
  const slots = slotsFor(d, stage, fallback);
  const items = [];
  for (let i = 0; i < stage; i++) {
    const grp = d.mapLandmarks[i];
    if (!grp) continue;
    const s = slots[i];
    const k = s.footprint / birthSlot(d, i + 1, fallback).footprint;
    const end = { x: s.x, y: to.feet[i], z: s.z, k };
    const was = grp.userData.at;
    const moves = animate && was && Math.hypot(was.x - end.x, was.z - end.z) + Math.abs(was.k - k) > 0.01;
    items.push({ grp, from: moves ? { ...was } : end, to: end });
  }
  // Đang trượt dở mà lên bậc tiếp: đi tiếp từ chỗ hiện tại
  const { position } = d.mesh.geometry.attributes;
  const now = d.layoutNow || bare(d);
  const from = { y: Float32Array.from({ length: position.count }, (_, i) => position.getY(i)), flat: now.flat };
  d.layoutStage = stage;
  d.layoutNow = to;
  d.layoutMove = { t: 0, from, to, items };
  if (!animate) d.layoutMove.t = MOVE_SEC;
  stepLandmarks(d, 0, pops);
  return Boolean(d.layoutMove);
}

/** Gọi mỗi khung hình. */
export function stepLandmarks(d, dt, pops = []) {
  const m = d.layoutMove;
  if (!m) return;
  m.t += dt;
  const p = Math.min(1, m.t / MOVE_SEC);
  const e = smooth(p);
  paintGround(d, m.from, m.to, e);
  for (const { grp, from, to } of m.items) {
    const at = { x: mix(from.x, to.x, e), y: mix(from.y, to.y, e), z: mix(from.z, to.z, e), k: mix(from.k, to.k, e) };
    grp.userData.at = at;
    const hop = from === to ? 0 : Math.sin(p * Math.PI) * 0.22;
    put(grp, at.x, at.y + hop, at.z, at.k, pops);
  }
  if (p >= 1) d.layoutMove = null;
}
