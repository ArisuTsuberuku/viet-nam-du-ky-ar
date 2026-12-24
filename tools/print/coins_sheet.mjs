/** Tờ xu Đông Sơn: hoạ tiết vẽ lại bằng nét từ scripts/textures/xu.py, in hai mặt, cắt tròn 30 mm. */
import { n, text, rect, circle, line, poly, textWidth, mix } from './svg.mjs';
import { board, brand, spec } from './board_sheet.mjs';

const COLORS = { 500: ['#7a4a08', '#e2a52c', '#ffdf83', '#a3120f'], 100: ['#5c6166', '#c3c8cd', '#f7f9fb', '#173a78'], 50: ['#5a2411', '#c06a3c', '#f0a878', '#0d6b4d'], 20: ['#5d4d1a', '#b39a45', '#e9d795', '#0f6f86'], 10: ['#33210f', '#86592d', '#d9ab74', '#5d3a19'] };
const BIRD = [[-1.5, 0.12], [-0.7, -0.02], [-0.25, -0.22], [-0.55, -0.62], [0.05, -0.36], [0.35, -0.3], [0.6, -0.5], [0.72, -0.32], [1.45, -0.2], [0.72, -0.1], [0.45, 0.06], [0.1, 0.16], [-0.2, 0.46], [-0.28, 0.18], [-0.8, 0.2], [-1.45, 0.4]];
const BOAT = [[-1.2, -0.5], [-0.95, -0.05], [-0.5, 0.18], [0.5, 0.18], [0.95, -0.05], [1.2, -0.55], [0.95, 0.28], [0.5, 0.46], [-0.5, 0.46], [-0.95, 0.28]];
/** Số xu mỗi mệnh giá trong một bộ cho 4 người (chia vốn ban đầu và phần ngân hàng). */
export const COIN_SET = { 500: 28, 100: 44, 50: 36, 20: 40, 10: 44 };
export const PLAYER_START = { 500: 2, 100: 3, 50: 2, 20: 3, 10: 4 };

export function coin(v, cx, cy, back) {
  const R = spec.coin.diameterMm / 2;
  const [dark, mid, hi, enamel] = COLORS[v];
  const at = (r, a) => [cx + r * R * Math.sin(a), cy - r * R * Math.cos(a)];
  const shape = (r, a, k, P, fill = hi) => { const [x, y] = at(r, a); const c = Math.cos(a) * k * R; const s = Math.sin(a) * k * R; return poly(P.map(([px, py]) => [x + px * c - py * s, y + px * s + py * c]), fill); };
  const ring = (r, w, col = hi) => circle(cx, cy, r * R, { stroke: col, sw: w * R });
  const turn = 2 * Math.PI;
  let s = circle(cx, cy, R + 0.9, { fill: mid }) + circle(cx, cy, R * 0.965, { fill: mix(mid, hi, 0.45), stroke: dark, sw: 0.25 }) + circle(cx, cy, R * 0.885, { fill: enamel, stroke: dark, sw: 0.3 });
  const dots = (r, c, q) => Array.from({ length: c }, (_, i) => circle(...at(r, (turn * i) / c), q * R, { fill: hi })).join('');
  if (v === 500) { s += dots(0.835, 48, 0.013); for (let i = 0; i < 8; i++) s += shape(0.7, (i * turn) / 8, 0.155, BIRD) + shape(0.7, ((i + 0.5) * turn) / 8, 0.05, [[-0.4, 0], [0, -0.9], [0.4, 0], [0, 0.9]]); }
  if (v === 100) { s += dots(0.835, 44, 0.013); for (let i = 0; i < 6; i++) { s += shape(0.7, (i * turn) / 6, 0.21, BOAT); for (const k of [-1, 0, 1]) s += shape(0.755, (i * turn) / 6 + k * 0.1, 0.05, [[-0.45, 1.2], [-0.3, -0.6], [0, -1.2], [0.3, -0.6], [0.45, 1.2]]); } }
  if (v === 50) { for (let i = 0; i < 36; i++) s += shape(0.8, (i * turn) / 36, 0.06, [[-0.95, 0.7], [0, -0.9], [0.95, 0.7]]); for (let i = 0; i < 18; i++) { const [x, y] = at(0.675, (i * turn) / 18); s += circle(x, y, 0.045 * R, { stroke: hi, sw: 0.016 * R }); } }
  if (v === 20) for (let i = 0; i < 24; i++) s += shape(0.79, (i * turn) / 24, 0.055, [[-0.3, 0.9], [-0.3, -0.9], [0.3, -0.9], [0.3, 0.9]]);
  if (v === 10) { s += dots(0.79, 30, 0.022); for (let i = 0; i < 4; i++) s += shape(0.64, (i * turn) / 4, 0.08, [[-1.6, 0.35], [0, -0.5], [1.6, 0.35]]); }
  const inner = v >= 50 ? 0.57 : 0.6;
  s += v >= 50 ? circle(cx, cy, inner * R, { fill: mix(mid, hi, 0.55), stroke: dark, sw: 0.25 }) + ring(inner - 0.035, 0.016, dark) : rect(cx - 0.52 * R, cy - 0.52 * R, 1.04 * R, 1.04 * R, { r: 0.07 * R, fill: mix(mid, hi, 0.55), stroke: dark, sw: 0.25 });
  if (back) {
    const spikes = Array.from({ length: 28 }, (_, i) => at(i % 2 ? 0.13 : 0.42, (i * turn) / 28));
    s += poly(spikes, dark) + circle(cx, cy, R * 0.1, { fill: hi });
  } else {
    const t = String(v);
    const size = Math.min(R * 0.66, (R * 0.92) / textWidth(t, 1, 800));
    s += text(t, cx, cy + size * 0.3, { size, weight: 800, fill: dark, anchor: 'middle' }) + text(board.meta.currency.shortUnit, cx, cy + size * 0.3 + 2.5, { size: 2.2, weight: 700, fill: dark, anchor: 'middle' });
  }
  return s;
}

export function coinSheets(size) {
  const sheet = spec.sheets[size];
  const w = sheet.heightMm;
  const h = sheet.widthMm;
  const D = spec.coin.diameterMm;
  const pitch = D + spec.coin.gapMm;
  const cols = Math.floor((w - 24 + spec.coin.gapMm) / pitch / 2) * 2;
  const rows = Math.floor((h - 34 + spec.coin.gapMm) / pitch);
  const per = cols * rows;
  const one = Object.entries(COIN_SET).sort((a, b) => b[0] - a[0]).flatMap(([v, c]) => Array(c).fill(+v));
  const sets = Math.max(1, Math.floor(per / one.length));
  const all = Array.from({ length: sets }, () => one).flat();
  while (all.length % per) all.push(10);
  const x0 = (w - cols * pitch + spec.coin.gapMm) / 2 + D / 2;
  const y0 = (h - rows * pitch + spec.coin.gapMm) / 2 + D / 2 + 2;
  const start = Object.entries(PLAYER_START).sort((a, b) => b[0] - a[0]).map(([v, c]) => `${c} xu ${v}`).join(', ');
  const pages = [];
  for (let p = 0; p * per < all.length; p++) {
    for (const back of [false, true]) {
      let s = '';
      for (let i = 0; i < per; i++) {
        const c = back ? cols - 1 - (i % cols) : i % cols;
        s += coin(all[p * per + i], x0 + c * pitch, y0 + Math.floor(i / cols) * pitch, back);
      }
      s += text(back ? `${brand.arName} · Xu ${spec.printVersion} · khổ ${size} · tờ ${p + 1}, mặt sau (in hai mặt, lật theo cạnh ngắn)` : `${brand.arName} · Xu ${spec.printVersion} · khổ ${size} · tờ ${p + 1}, mặt trước. Cắt tròn ${D} mm. Mỗi người bắt đầu với ${board.meta.economy.initialMoney} Xu: ${start}.`, 12, 11, { size: 3.4, weight: 600 });
      const ry = w < 400 ? h - 10 : 14; // khổ A4 hẹp: đưa thước xuống mép dưới để khỏi đè dòng ghi chú
      s += line(w - 112, ry, w - 12, ry, '#000', 0.2) + line(w - 112, ry - 1.5, w - 112, ry + 1.5, '#000', 0.2) + line(w - 12, ry - 1.5, w - 12, ry + 1.5, '#000', 0.2) + text('100 mm', w - 62, ry - 1.2, { size: 3, weight: 600, anchor: 'middle' });
      pages.push(s);
    }
  }
  return { pages, w, h, issues: [], counts: { cols, rows, per, sets } };
}
