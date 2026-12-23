/** Hoa văn mặt trống Đông Sơn vẽ bằng nét, chuyển từ hàm trong_dong() của scripts/cards/ghep_the.py. */
import { circle, poly } from './svg.mjs';

export function drumFace(cx, cy, R, { fill = 'none', line = '#F0D28A', opacity = 1, star = 14, birds = 18 } = {}) {
  let s = fill === 'none' ? '' : circle(cx, cy, R, { fill });
  for (const [r, w] of [[0.98, 0.024], [0.92, 0.01], [0.78, 0.01], [0.735, 0.02], [0.55, 0.01], [0.51, 0.016], [0.31, 0.012]]) s += circle(cx, cy, R * r, { stroke: line, sw: R * w });
  const P = (r, a) => [cx + R * r * Math.sin(a), cy - R * r * Math.cos(a)];
  const spikes = [];
  for (let i = 0; i < star * 2; i++) spikes.push(P(i % 2 ? 0.1 : 0.285, (i * Math.PI) / star));
  s += poly(spikes, line);
  for (let i = 0; i < 40; i++) s += circle(...P(0.85, (i * Math.PI) / 20), R * 0.03, { stroke: line, sw: R * 0.012 });
  for (let i = 0; i < 28; i++) { const a = (i * Math.PI) / 14; s += poly([P(0.34, a - 0.07), P(0.47, a), P(0.34, a + 0.07)], line, 'opacity="0.55"'); }
  for (let i = 0; i < birds; i++) {
    const a = (i * 2 * Math.PI) / birds;
    s += poly([[0.645, -0.13], [0.665, -0.03], [0.72, 0], [0.665, 0.03], [0.655, 0.1], [0.63, 0.13], [0.625, 0.04], [0.6, -0.05]].map(([r, t]) => P(r, a + t)), line);
  }
  return `<g opacity="${opacity}">${s}</g>`;
}
