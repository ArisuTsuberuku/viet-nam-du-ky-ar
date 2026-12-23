/** Hàm dựng SVG dùng chung cho bàn in, thẻ và xu. Mọi số đo là mm trừ khi ghi khác. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { loadFont } from './font_metrics.mjs';

export const REPO_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const FONT_DIR = path.join(REPO_ROOT, 'art', 'fonts');
const WEIGHTS = { 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold' };
const fonts = {};
const fontOf = (w) => (fonts[w] ??= loadFont(path.join(FONT_DIR, `BeVietnamPro-${WEIGHTS[w]}.ttf`)));

export const INK = '#34261C';
export const MUTED = '#6B5646';
export const PAPER = '#FBF5E8';
export const GOLD = '#C9973A';
export const GOLD_LIGHT = '#F0D28A';
export const LACQUER = '#3B1512';
export const LACQUER_DEEP = '#260C0B';
export const REGION_COLOR = { bac: '#C9871F', trung: '#CF5F45', nam: '#2F94AD' };
export const REGION_NAME = { bac: 'Miền Bắc', trung: 'Miền Trung', nam: 'Miền Nam' };

export const n = (v) => String(Math.round(v * 1000) / 1000);
// Phông Be Vietnam Pro không có dấu phút góc (′), dùng dấu nháy thay để PDF không rơi sang phông khác.
export const esc = (s) => String(s).replace(/′/g, '’').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
export const pt = (v) => (v * 25.4) / 72;

const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const hex = (c) => `#${c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('')}`;
export const mix = (a, b, k) => { const p = rgb(a); const q = rgb(b); return hex(p.map((v, i) => v * (1 - k) + q[i] * k)); };
export const luminance = (h) => rgb(h).map((v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
export const contrast = (a, b) => { const [x, y] = [luminance(a), luminance(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
/** Hạ sáng màu cho tới khi chữ màu giấy đọc được trên đó. */
export const darken = (h, k = 4.6) => { let c = rgb(h); while (contrast(PAPER, hex(c)) < k) c = c.map((v) => v * 0.95); return hex(c); };

export const textWidth = (t, size, weight = 500, spacing = 0) => fontOf(weight).width(t, size) + spacing * [...t].length;
export const missingGlyphs = (t, weight = 500) => fontOf(weight).missing(t);

export function wrap(text, size, weight, maxW) {
  const out = [];
  let cur = '';
  // Giữ số đi liền đơn vị (12,6 m; 99,2 MW) và chữ số La Mã sau "thế kỷ"
  const glued = String(text).replace(/(\d) (m²|m|km|cm|mm|ha|MW|Xu|năm|tấn|%)(?![\p{L}\d])/gu, '$1\u00a0$2').replace(/(thế k[ỷỉ]) ([IVX]+)/gi, '$1\u00a0$2').replace(/([Bb]ậc|tối đa) (\d)/g, '$1\u00a0$2').replace(/ – /g, '\u00a0– ');
  for (const word of glued.split(' ')) {
    const next = cur ? `${cur} ${word}` : word;
    if (cur && textWidth(next, size, weight) > maxW) { out.push(cur); cur = word; } else cur = next;
  }
  if (cur) out.push(cur);
  return out;
}

/** Chia dòng cân nhau (tránh dòng cuối còn một chữ). */
export function wrapBalanced(text, size, weight, maxW) {
  const base = wrap(text, size, weight, maxW);
  if (base.length < 2) return base;
  let lo = maxW * 0.4;
  let hi = maxW;
  for (let i = 0; i < 12; i++) { const mid = (lo + hi) / 2; if (wrap(text, size, weight, mid).length > base.length) lo = mid; else hi = mid; }
  return wrap(text, size, weight, hi);
}

/** Cỡ chữ lớn nhất để text nằm trong maxW với tối đa maxLines dòng. */
export function fit(text, { max, min, weight = 700, maxW, maxLines = 1 }) {
  for (let s = max; s >= min - 1e-6; s -= (max - min) / 40 || 1) {
    const lines = wrapBalanced(text, s, weight, maxW);
    if (lines.length <= maxLines && lines.every((l) => textWidth(l, s, weight) <= maxW)) return { size: s, lines };
  }
  const lines = wrapBalanced(text, min, weight, maxW);
  return { size: min, lines, overflow: lines.length > maxLines || lines.some((l) => textWidth(l, min, weight) > maxW) };
}

export function text(t, x, y, { size, weight = 500, fill = INK, anchor = 'start', spacing = 0, halo = '', haloW = 0, italic = false, extra = '' }) {
  return `<text x="${n(x)}" y="${n(y)}" font-size="${n(size)}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}"${spacing ? ` letter-spacing="${n(spacing)}"` : ''}${italic ? ' font-style="italic"' : ''}${halo ? ` stroke="${halo}" stroke-width="${n(haloW)}" stroke-linejoin="round" paint-order="stroke"` : ''} ${extra}>${esc(t)}</text>`;
}
/** Khối nhiều dòng; y là đường chân chữ dòng đầu. */
export const lines = (ls, x, y, lead, o) => ls.map((l, i) => text(l, x, y + i * lead, o)).join('');
export const rect = (x, y, w, h, o = {}) => `<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}"${o.r ? ` rx="${n(o.r)}"` : ''} fill="${o.fill || 'none'}"${o.stroke ? ` stroke="${o.stroke}" stroke-width="${n(o.sw)}"` : ''}${o.opacity != null ? ` opacity="${o.opacity}"` : ''} ${o.extra || ''}/>`;
export const circle = (x, y, r, o = {}) => `<circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" fill="${o.fill || 'none'}"${o.stroke ? ` stroke="${o.stroke}" stroke-width="${n(o.sw)}"` : ''}${o.opacity != null ? ` opacity="${o.opacity}"` : ''}/>`;
export const line = (x1, y1, x2, y2, stroke, sw, extra = '') => `<line x1="${n(x1)}" y1="${n(y1)}" x2="${n(x2)}" y2="${n(y2)}" stroke="${stroke}" stroke-width="${n(sw)}" ${extra}/>`;
export const poly = (pts, fill, extra = '') => `<polygon points="${pts.map((p) => `${n(p[0])},${n(p[1])}`).join(' ')}" fill="${fill}" ${extra}/>`;

let uid = 0;
/** Ảnh cắt vừa khung (cover), có bo góc; fx, fy là tâm cắt 0..1. */
export function image(file, x, y, w, h, { r = 0, iw, ih, fx = 0.5, fy = 0.5, zoom = 1 } = {}) {
  const id = `c${++uid}`;
  const k = Math.max(w / iw, h / ih) * zoom;
  const W = iw * k;
  const H = ih * k;
  const href = pathToFileURL(file).href;
  return `<clipPath id="${id}"><rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}" rx="${n(r)}"/></clipPath><g clip-path="url(#${id})"><image href="${href}" x="${n(x - (W - w) * fx)}" y="${n(y - (H - h) * fy)}" width="${n(W)}" height="${n(H)}" preserveAspectRatio="none"/></g>`;
}

/** Bốn cặp dấu xén quanh khung x, y, w, h: nét từ gap tới gap + len phía ngoài. */
export function cropMarks(x, y, w, h, { gap = 3.5, len = 5, sw = 0.15, color = '#000' } = {}) {
  let s = '';
  for (const [cx, dx] of [[x, -1], [x + w, 1]]) for (const [cy, dy] of [[y, -1], [y + h, 1]]) {
    s += line(cx + dx * gap, cy, cx + dx * (gap + len), cy, color, sw) + line(cx, cy + dy * gap, cx, cy + dy * (gap + len), color, sw);
  }
  return s;
}

/** Trang HTML đúng khổ giấy, mỗi phần tử của pages là nội dung SVG tính bằng mm. */
export function htmlDocument({ title, widthMm, heightMm, pages }) {
  const faces = Object.entries(WEIGHTS).map(([w, name]) => `@font-face{font-family:"Be Vietnam Pro";font-weight:${w};src:url("${pathToFileURL(path.join(FONT_DIR, `BeVietnamPro-${name}.ttf`)).href}")}`).join('')
    + `@font-face{font-family:"Be Vietnam Pro";font-weight:500;font-style:italic;src:url("${pathToFileURL(path.join(FONT_DIR, 'BeVietnamPro-Italic.ttf')).href}")}`;
  return `<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>${esc(title)}</title><style>${faces}
@page{size:${widthMm}mm ${heightMm}mm;margin:0}html,body{margin:0;padding:0;background:#fff}
svg{display:block;width:${widthMm}mm;height:${heightMm}mm;break-after:page;font-family:"Be Vietnam Pro";-webkit-print-color-adjust:exact;print-color-adjust:exact;overflow:hidden}svg:last-child{break-after:auto}</style></head><body>${pages.map((p) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n(widthMm)} ${n(heightMm)}">${p}</svg>`).join('\n')}</body></html>`;
}

export const readJson = (rel) => JSON.parse(fs.readFileSync(path.join(REPO_ROOT, rel), 'utf8'));
export const repo = (...p) => path.join(REPO_ROOT, ...p);
