/** Dựng tờ bàn chơi: khung 56 ô, bản đồ địa hình ở giữa, mốc AR và dải hướng dẫn phía dưới.
 *  Vẽ theo cỡ thiết kế A1 (1 đơn vị bàn = 11 mm), các khổ A2, A3, A4 dùng lại đúng bản vẽ thu nhỏ.
 *  Khổ A4 thu dải hướng dẫn thì chữ quá nhỏ, nên tờ 1 chỉ có hướng dẫn quét, phần còn lại nằm ở tờ 2. */
import fs from 'node:fs';
import qrcode from './vendor/qrcode.mjs';
import {
  INK, MUTED, PAPER, GOLD, GOLD_LIGHT, LACQUER, LACQUER_DEEP, REGION_COLOR, n, text, lines, rect, circle, line, poly, image, cropMarks,
  fit, wrap, wrapBalanced, textWidth, mix, darken, readJson, repo, pt, esc
} from './svg.mjs';
import { drumFace } from './drum_art.mjs';
import { dialColors } from '../../public/app/dialColors.js';

const K = 11;
const HERO = { iw: 1008, ih: 972 };
const SIDE_ROT = { 2: 0, 3: 90, 0: 180, 1: 270 };
const CORNER_ROT = { go: 0, jail: 90, parking: 180, go_to_jail: 270 };

export const spec = readJson('data/ar_board_spec.json');
export const board = readJson('data/board_graph.json');
export const brand = readJson('data/brand.json');
const net = readJson('art/print/ban_do_net.json');
const eco = board.meta.economy;
const clusters = board.meta.clusters;
export const clusterIds = Object.keys(clusters);
export const heroPath = (id) => repo('art', 'print', 'khoi', `${id}.jpg`);
export const missingHeroes = () => board.nodes.filter((x) => !fs.existsSync(heroPath(x.id))).map((x) => x.id);
export const siteUrl = `${spec.siteUrl}${spec.arPath}?b=${spec.printVersion}`;

/** Toạ độ in của một ô: tâm, bề rộng, chiều sâu (đơn vị bàn) và góc xoay chữ. */
export function tilePlacement(node) {
  const L = board.meta.layoutSpec;
  const corner = node.layout.isCorner;
  const w = corner ? L.tileDepth : Math.min(node.layout.width, node.layout.depth);
  const inset = spec.tile.insetUnits;
  return {
    x: node.coords.x, z: node.coords.z, corner,
    w: w - inset * 2, h: L.tileDepth - inset * 2,
    rot: corner ? CORNER_ROT[node.type] : SIDE_ROT[node.layout.side]
  };
}

export const shortName = (node) => node.name.replace('Sân Bay Quốc Tế ', '').replace(/ \(.*\)$/, '').split(' — ')[0];
const xu = (v) => `${v} ${board.meta.currency.shortUnit}`;

export function qr(url, x, y, size, dark = INK) {
  const q = qrcode(0, 'M');
  q.addData(url);
  q.make();
  const c = q.getModuleCount();
  const s = size / (c + 4);
  let d = '';
  for (let r = 0; r < c; r++) for (let i = 0; i < c; i++) if (q.isDark(r, i)) d += `M${n(x + (i + 2) * s)} ${n(y + (r + 2) * s)}h${n(s)}v${n(s)}h${n(-s)}z`;
  return rect(x, y, size, size, { fill: '#fff', r: s }) + `<path d="${d}" fill="${dark}" stroke="${dark}" stroke-width="${n(s * 0.03)}"/>`;
}

/** Ma trận 6x6 của một mốc (1 = đen), gồm viền đen một ô. */
export function markerCells(code) {
  const v = parseInt(code, 16);
  const g = Array.from({ length: 6 }, () => Array(6).fill(1));
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) g[r + 1][c + 1] = (v >> (15 - (r * 4 + c))) & 1 ? 0 : 1;
  return g;
}

export function marker(m, k = K) {
  const s = m.size * k;
  const cell = s / 6;
  const x = m.x * k - s / 2;
  const y = m.z * k - s / 2;
  const q = cell * spec.markers.quietCells;
  // Vẽ ô trắng theo cả dải ngang lẫn dải dọc chồng lên nhau để máy in không lộ kẽ tóc giữa hai ô liền kề.
  const cells = markerCells(m.code);
  let d = '';
  for (let r = 0; r < 6; r++) for (let c = 0; c < 6; c++) {
    if (cells[r][c]) continue;
    const right = c < 5 && !cells[r][c + 1] ? 2 : 1;
    const down = r < 5 && !cells[r + 1][c] ? 2 : 1;
    d += `M${n(x + c * cell)} ${n(y + r * cell)}h${n(right * cell)}v${n(cell)}h${n(-right * cell)}z`;
    if (down === 2) d += `M${n(x + c * cell)} ${n(y + r * cell)}h${n(cell)}v${n(2 * cell)}h${n(-cell)}z`;
  }
  return rect(x - q - 0.9, y - q - 0.9, s + 2 * q + 1.8, s + 2 * q + 1.8, { fill: GOLD, r: 2.2 })
    + rect(x - q, y - q, s + 2 * q, s + 2 * q, { fill: '#fff', r: 1.4 }) + rect(x, y, s, s, { fill: '#000' }) + `<path d="${d}" fill="#fff"/>`;
}

const TYPE_TEXT = {
  airport: (t) => ({ head: 'Sân bay', big: xu(t.price), small: `Thu ${eco.airportTolls[1]} đến ${eco.airportTolls[4]}` }),
  extreme_point: (t) => ({ head: 'Điểm cực', big: xu(t.price), small: `Thu ${eco.extremePointRollMultiplierPerOwned} × số bước` }),
  chance: () => ({ head: 'Hành Trình', big: 'Rút 1 thẻ', small: 'Hành Trình' }),
  chest: () => ({ head: 'Lễ Hội', big: 'Rút 1 thẻ', small: 'Lễ Hội' }),
  tax: (t) => ({ head: 'Ô thuế', big: `Đóng ${/(\d+) Xu/.exec(t.desc)[1]} Xu`, small: 'vào Quỹ Trạm' })
};

function tile(node, issues) {
  const p = tilePlacement(node);
  const w = p.w * K;
  const h = p.h * K;
  const x = -w / 2;
  const y = -h / 2;
  const isP = node.type === 'province';
  const color = isP ? clusters[node.cluster].color : REGION_COLOR[node.region] || GOLD;
  const deep = darken(color);
  const band = 10;
  let s = rect(x, y, w, h, { fill: PAPER, r: 1.6 });
  s += `<path d="M${n(x)} ${n(y + band)}V${n(y + 1.6)}q0 -1.6 1.6 -1.6H${n(x + w - 1.6)}q1.6 0 1.6 1.6V${n(y + band)}z" fill="${isP ? color : deep}"/>`;
  if (isP) {
    const no = String(clusterIds.indexOf(node.cluster) + 1);
    s += circle(0, y + band / 2, 3.5, { fill: PAPER }) + text(no, 0, y + band / 2 + 1.75, { size: 4.9, weight: 800, fill: deep, anchor: 'middle' });
  } else {
    const head = TYPE_TEXT[node.type](node).head;
    s += text(head, 0, y + band / 2 + 1.6, { size: 4.5, weight: 700, fill: PAPER, anchor: 'middle' });
  }
  const ph = 28.4;
  s += image(heroPath(node.id), x, y + band, w, ph, { ...HERO, fy: 0.56, zoom: 1.24 });
  s += rect(x, y + band + ph, w, 0.8, { fill: color });
  const name = shortName(node).replace('Thẻ Hành Trình ', '').replace('Thẻ Lễ Hội ', '').replace(/^Điểm /, '');
  const f = fit(name, { max: 5.9, min: 4.3, weight: 800, maxW: w - 2.6, maxLines: 2 });
  if (f.overflow) issues.push(`Tên ô ${node.id} không vừa khung`);
  const top = y + band + ph + 0.8;
  const nameH = 14.2;
  const lead = f.size * 1.12;
  const y0 = top + nameH / 2 - ((f.lines.length - 1) * lead) / 2 + f.size * 0.36;
  s += lines(f.lines, 0, y0, lead, { size: f.size, weight: 800, anchor: 'middle' });
  const info = isP ? { big: xu(node.price), small: `Thu ${node.baseToll}` } : TYPE_TEXT[node.type](node);
  const by = top + nameH;
  s += rect(x + 1.6, by, w - 3.2, 8.2, { fill: deep, r: 1.6 }) + text(info.big, 0, by + 5.9, { size: fit(info.big, { max: 5.1, min: 4, weight: 800, maxW: w - 5 }).size, weight: 800, fill: PAPER, anchor: 'middle' });
  s += text(info.small, 0, by + 12.7, { size: fit(info.small, { max: 4, min: 3.3, weight: 600, maxW: w - 2 }).size, weight: 600, fill: MUTED, anchor: 'middle' });
  return `<g transform="translate(${n(p.x * K)} ${n(p.z * K)}) rotate(${p.rot})">${s}</g>`;
}

const CORNER_TEXT = {
  go: () => ['KHỞI HÀNH', `Đi qua nhận ${xu(eco.passGoSalary)}`],
  jail: () => ['BẾN PHÀ CHỜ GIÓ', 'Khách dạo chơi: an toàn'],
  parking: () => ['TRẠM DỪNG NGHỈ', 'Nhận cả quỹ đang gom'],
  go_to_jail: () => ['LỠ CHUYẾN PHÀ', 'Về Bến Phà Chờ Gió']
};

function corner(node) {
  const p = tilePlacement(node);
  const w = p.w * K;
  const x = -w / 2;
  const deep = darken(REGION_COLOR[node.region] || GOLD);
  const [t1, t2] = CORNER_TEXT[node.type](node);
  let s = rect(x, x, w, w, { fill: PAPER, r: 2 }) + image(heroPath(node.id), x, x, w, 50, { ...HERO, r: 2, fy: 0.55, zoom: 1.08 });
  s += rect(x, x + 47.5, w, w - 47.5, { fill: deep, r: 2 }) + rect(x, x + 47.5, w, 4, { fill: deep }) + rect(x, x + 47.5, w, 0.9, { fill: GOLD_LIGHT });
  const f = fit(t1, { max: 8.4, min: 5, weight: 800, maxW: w - 6 });
  s += text(f.lines[0], 0, x + 58.6, { size: f.size, weight: 800, fill: PAPER, anchor: 'middle' }) + text(t2, 0, x + 65.2, { size: 4.5, weight: 600, fill: GOLD_LIGHT, anchor: 'middle' });
  if (node.type === 'go') s += poly([[x + 5, x + 9], [x + 12, x + 4.6], [x + 12, x + 7.2], [x + 22, x + 7.2], [x + 22, x + 10.8], [x + 12, x + 10.8], [x + 12, x + 13.4]], deep);
  return `<g transform="translate(${n(p.x * K)} ${n(p.z * K)}) rotate(${p.rot})">${s}</g>`;
}

const pathOf = (pts, k, dx = 0, dz = 0) => pts.map((q, i) => `${i ? 'L' : 'M'}${n(q[0] * k + dx)} ${n(q[1] * k + dz)}`).join('');
const mapText = (t, x, z, o) => text(t, x * K, z * K, { anchor: 'middle', ...o });

function centerMap() {
  const half = (board.meta.layoutSpec.courtyardSize / 2) * K;
  let s = `<clipPath id="court"><rect x="${-half}" y="${-half}" width="${half * 2}" height="${half * 2}"/></clipPath><g clip-path="url(#court)">`;
  s += `<image href="${esc(new URL(`file://${repo('art', 'print', 'ban_do_nen.jpg')}`).href)}" x="${-half}" y="${-half}" width="${half * 2}" height="${half * 2}"/>`;
  const L = (arr, stroke, sw, extra = '') => `<path d="${arr.map((p) => pathOf(p.pts || p, K)).join('')}" fill="none" stroke="${stroke}" stroke-width="${n(sw)}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
  s += L(net.rivers.filter((r) => r.rank <= 6), '#3E8FB5', 0.55, 'opacity="0.85"') + L(net.rivers.filter((r) => r.rank > 6), '#3E8FB5', 0.32, 'opacity="0.8"');
  s += `<path d="${net.lakes.map((p) => `${pathOf(p.pts || p, K)}Z`).join('')}" fill="#6DB9CF"/>`;
  s += L(net.coastOther, '#8D7B62', 0.25) + L(net.countryLines, '#8D7B62', 0.3, 'stroke-dasharray="2 1.2"');
  s += L(net.provinceLines, '#FFFFFF', 0.45) + L(net.coastVn, '#7A3A12', 0.6);
  // Tên nước, biển, sông
  const sea = { fill: '#0E4A66', weight: 700, italic: false };
  s += mapText('BIỂN ĐÔNG', 8.6, -7.2, { ...sea, size: 13, spacing: 2.6, weight: 800, fill: '#F4FBFF' });
  s += mapText('Vịnh', -2.4, -10.4, { ...sea, size: 6.2 }) + mapText('Bắc Bộ', -2.4, -9.7, { ...sea, size: 6.2 });
  s += mapText('Vịnh', 4.9, 16.6, { ...sea, size: 5.6 }) + mapText('Thái Lan', 4.9, 17.2, { ...sea, size: 5.6 });
  const ctry = { fill: '#8A7254', weight: 700, spacing: 1.4 };
  s += mapText('TRUNG QUỐC', -5.2, -17.4, { ...ctry, size: 7 }) + mapText('LÀO', 3.6, 0.9, { ...ctry, size: 7 }) + mapText('THÁI LAN', -2.7, 3.6, { ...ctry, size: 6 })
    + mapText('MI-AN-MA', -15.3, 3.9, { ...ctry, size: 5 }) + mapText('CAM-PU-CHIA', 6.4, 3.3, { ...ctry, size: 5, spacing: 0.8 }) + mapText('Đảo Hải Nam', 2.8, -13.4, { ...ctry, size: 4.4, spacing: 0 }) + mapText('(Trung Quốc)', 2.8, -12.9, { ...ctry, size: 4, spacing: 0, weight: 500 });
  // Tên tỉnh: chấm màu cụm + tên viền trắng
  for (const node of board.nodes.filter((q) => q.type === 'province')) {
    const [x, z, r] = net.provinceLabel[node.id];
    const nm = node.name.replace('TP. ', '');
    const label = node.id === 'tp_hcm' ? 'TP. Hồ Chí Minh' : nm;
    const size = Math.max(3.55, Math.min(4.9, (r * K * 2.1) / textWidth(label, 1, 800)));
    const [ox, oz] = LABEL_SHIFT[node.id] || [0, 0];
    s += circle((x + ox) * K, (z + oz) * K - size * 1.05, 1.25, { fill: clusters[node.cluster].color, stroke: '#fff', sw: 0.35 });
    s += mapText(label, x + ox, z + oz + (size * 0.42) / K, { size, weight: 800, fill: '#2B1A10', halo: '#FFFDF2', haloW: 0.95 });
  }
  const isl = { size: 3.55, weight: 700, fill: '#0E3A52', halo: '#E9F7FB', haloW: 0.7 };
  s += mapText('Phú Quốc', 7.3, 15.75, isl) + mapText('Côn Đảo', 15.05, 14.2, isl) + mapText('Lý Sơn', 9.25, -4.95, isl) + mapText('Phú Quý', 17.1, 6.55, isl);
  // Quần đảo Hoàng Sa đúng vị trí
  const islet = (arr, f) => arr.map((q) => { const [x, z] = f(q); return circle(x * K, z * K, Math.max(0.55, q[2] * K * 0.62), { fill: '#F6E27A', stroke: '#7A3A12', sw: 0.28 }); }).join('');
  s += islet(net.islets.hoang_sa, (q) => q);
  s += mapText('QUẦN ĐẢO HOÀNG SA', 12.35, -14.55, { size: 5.4, weight: 800, fill: '#fff' }) + mapText('(Việt Nam)', 12.35, -14.0, { size: 4.9, weight: 700, fill: '#fff' }) + mapText('Đặc khu Hoàng Sa, TP. Đà Nẵng', 12.35, -13.52, { size: 3.55, weight: 500, fill: '#E3F3FA' });
  // Khung phụ quần đảo Trường Sa
  const b = spec.court.insetTruongSa;
  const ts = net.islets.truong_sa;
  const mm = (i) => [Math.min(...ts.map((q) => q[i])), Math.max(...ts.map((q) => q[i]))];
  const cx = (mm(0)[0] + mm(0)[1]) / 2;
  const cz = (mm(1)[0] + mm(1)[1]) / 2;
  const ks = Math.min((b.w - 0.9) / (mm(0)[1] - mm(0)[0]), (b.h - 2.7) / (mm(1)[1] - mm(1)[0]));
  s += rect(b.x * K, b.z * K, b.w * K, b.h * K, { fill: '#2F7FA6', r: 2, stroke: '#fff', sw: 0.6 });
  s += islet(ts, (q) => [b.x + b.w / 2 + (q[0] - cx) * ks, b.z + 0.45 + (b.h - 2.7) / 2 + (q[1] - cz) * ks]);
  const tx = b.x + b.w / 2;
  s += mapText('QUẦN ĐẢO TRƯỜNG SA', tx, b.z + b.h - 1.45, { size: 4.2, weight: 800, fill: '#fff' }) + mapText('(Việt Nam)', tx, b.z + b.h - 0.95, { size: 4.4, weight: 700, fill: '#fff' }) + mapText('Đặc khu Trường Sa, Khánh Hòa', tx, b.z + b.h - 0.45, { size: 3.4, weight: 500, fill: '#E3F3FA' });
  s += compass();
  s += '</g>';
  // Viền vàng hoa văn quanh bản đồ
  s += rect(-half, -half, half * 2, half * 2, { stroke: LACQUER, sw: 6 }) + rect(-half + 3.4, -half + 3.4, half * 2 - 6.8, half * 2 - 6.8, { stroke: GOLD, sw: 0.7 });
  return s;
}

const LABEL_SHIFT = { ha_noi: [-0.15, 0.05], bac_ninh: [0, 0.05], hung_yen: [0.15, 0.05], hai_phong: [0.05, 0], quang_ninh: [0.15, 0.1], hue: [0.1, 0.35], tp_hcm: [0.1, -0.1], vinh_long: [0.65, 0.05], dong_thap: [-0.25, -0.1], can_tho: [0.35, 0.1], an_giang: [-0.1, 0], khanh_hoa: [0.25, 0.1], quang_ngai: [0, 0.1] };

/** La bàn: bản đồ xoay 40 độ nên hướng Bắc chỉ chếch lên trái. */
function compass() {
  const x = -1.2 * K;
  const y = 14.4 * K;
  const r = 9;
  return `<g transform="translate(${n(x)} ${n(y)})">${circle(0, 0, r, { fill: '#FFFDF2', stroke: GOLD, sw: 0.7, opacity: 0.94 })}<g transform="rotate(-40)">${poly([[0, -r * 0.82], [2.1, 0], [0, -1]], '#B3261E')}${poly([[0, -r * 0.82], [-2.1, 0], [0, -1]], '#7A140F')}${poly([[0, r * 0.7], [1.7, 0], [0, -1], [-1.7, 0]], '#8A7254')}${text('B', 0, -r - 1.4, { size: 5.4, weight: 800, anchor: 'middle', fill: '#7A140F', halo: '#FFFDF2', haloW: 1 })}</g></g>`;
}

function court(issues, sheetName) {
  const c = spec.court;
  let s = '';
  // Khối tên trò chơi
  const t = c.title;
  const x = (t.x - t.w / 2) * K;
  const y = (t.z - t.h / 2) * K;
  s += rect(x, y, t.w * K, t.h * K, { fill: LACQUER, r: 5, stroke: GOLD, sw: 1 }) + rect(x + 2, y + 2, t.w * K - 4, t.h * K - 4, { r: 3.6, stroke: GOLD, sw: 0.35 });
  const [a, b] = [brand.name.toUpperCase(), brand.tagline];
  const f = fit(a, { max: 17, min: 8, weight: 800, maxW: t.w * K - 12 });
  s += text(a, t.x * K, y + 21.5, { size: f.size, weight: 800, fill: GOLD_LIGHT, anchor: 'middle' });
  s += line(t.x * K - 26, y + 27.6, t.x * K + 26, y + 27.6, GOLD, 0.5) + poly([[t.x * K, y + 26], [t.x * K + 1.6, y + 27.6], [t.x * K, y + 29.2], [t.x * K - 1.6, y + 27.6]], GOLD);
  s += lines(wrapBalanced(b, 5.2, 500, t.w * K - 14), t.x * K, y + 36, 6.8, { size: 5.2, weight: 500, fill: PAPER, anchor: 'middle' });
  // Chỗ đặt hai xấp thẻ, vừa thẻ 63 x 88 mm ở khổ A1
  for (const d of c.decks) {
    const chance = d.kind === 'chance';
    const col = chance ? '#8E1F1A' : '#0C5A6B';
    const dx = (d.x - d.w / 2) * K;
    const dy = (d.z - d.h / 2) * K;
    s += rect(dx, dy, d.w * K, d.h * K, { fill: col, r: 4, opacity: 0.93, stroke: GOLD, sw: 0.9 }) + rect(dx + 2, dy + 2, d.w * K - 4, d.h * K - 4, { r: 3, stroke: GOLD_LIGHT, sw: 0.4, extra: 'stroke-dasharray="2.4 1.6"' });
    s += drumFace(d.x * K, d.z * K - 9, 19, { line: GOLD_LIGHT, opacity: 0.75, star: 12 });
    s += text(chance ? 'THẺ HÀNH TRÌNH' : 'THẺ LỄ HỘI', d.x * K, d.z * K + 24, { size: 6.2, weight: 800, fill: PAPER, anchor: 'middle' }) + text(sheetName === 'A1' ? 'Đặt xấp thẻ úp ở đây' : 'Để xấp thẻ cạnh bàn', d.x * K, d.z * K + 31.5, { size: 4.1, weight: 500, fill: GOLD_LIGHT, anchor: 'middle' });
  }
  s += spinner(c.spinner.x * K, c.spinner.z * K, c.spinner.r * K);
  for (const m of spec.markers.items) s += marker(m);
  const at = 'Bản đồ: © OpenStreetMap contributors (ODbL 1.0) · Natural Earth · Terrain Tiles';
  s += text(at, -6.8 * K, 18.42 * K, { size: 3.4, weight: 500, anchor: 'middle', fill: '#4A3A2A', halo: '#F3EAD6', haloW: 0.7 });
  if (missingHeroes().length) issues.push(`Thiếu ảnh khối: ${missingHeroes().join(', ')}`);
  return s;
}

/** Vòng quay giấy: cùng 14 múi số bước và cùng màu như trống trong game, quay bằng ghim giấy và đầu bút. */
export function spinner(cx, cy, R) {
  const { segments: seg, doubleSlots } = board.meta.dice;
  const N = seg.length;
  const colors = dialColors(seg, doubleSlots);
  const P = (r, a) => [cx + r * Math.sin(a), cy - r * Math.cos(a)];
  let s = circle(cx, cy, R, { fill: LACQUER_DEEP, stroke: GOLD, sw: R * 0.03 });
  seg.forEach((v, i) => {
    const a0 = ((i - 0.5) * 2 * Math.PI) / N;
    const a1 = ((i + 0.5) * 2 * Math.PI) / N;
    const dbl = doubleSlots.includes(i);
    const [p0, p1] = [P(R * 0.93, a0), P(R * 0.93, a1)];
    s += `<path d="M${n(cx)} ${n(cy)}L${n(p0[0])} ${n(p0[1])}A${n(R * 0.93)} ${n(R * 0.93)} 0 0 1 ${n(p1[0])} ${n(p1[1])}Z" fill="${colors[i].hi}" stroke="${GOLD_LIGHT}" stroke-width="0.35"/>`;
    const am = (i * 2 * Math.PI) / N;
    const [tx, ty] = P(R * 0.75, am);
    s += `<g transform="translate(${n(tx)} ${n(ty)}) rotate(${n((am * 180) / Math.PI)})">${text(String(v), 0, R * 0.075, { size: R * 0.215, weight: 800, fill: colors[i].ink, anchor: 'middle' })}${dbl ? star(0, R * 0.155, R * 0.055, colors[i].ink) : ''}</g>`;
  });
  s += drumFace(cx, cy, R * 0.5, { fill: '#4A2C12', line: GOLD_LIGHT, star: 14 });
  return s + circle(cx, cy, R * 0.022, { fill: '#000' });
}
const star = (x, y, r, fill) => poly(Array.from({ length: 10 }, (_, i) => { const a = (i * Math.PI) / 5; const q = i % 2 ? r * 0.45 : r; return [x + q * Math.sin(a), y - q * Math.cos(a)]; }), fill);

const mm = (v) => String(v).replace('.', ',');

function strip(sheet, credits) {
  // Khung dải dưới tính theo cỡ thiết kế A1: x 12..582, y 594..829
  const x0 = 12;
  const y0 = 598;
  const W = 570;
  let s = '';
  const H1 = { size: 7.4, weight: 800, fill: LACQUER };
  const P1 = { size: 5, weight: 500, fill: INK };
  s += text(brand.arName, x0, y0 + 13, { size: 15, weight: 800, fill: LACQUER }) + text(`Bản in thử ${spec.printVersion} · khổ ${sheet.name}`, x0 + W, y0 + 13, { size: 5.6, weight: 600, fill: MUTED, anchor: 'end' });
  s += text(brand.ideaCredit, x0 + W / 2, y0 + 13, { size: 7, weight: 700, fill: INK, anchor: 'middle' });
  s += line(x0, y0 + 19, x0 + W, y0 + 19, GOLD, 0.8);
  // Cột 1: QR + ba bước
  s += qr(siteUrl, x0, y0 + 27, 58);
  s += lines(['Trang quét AR đang chạy thử.', 'Mở bằng Chrome hoặc Safari.'], x0, y0 + 91.5, 6.2, { size: 4.4, weight: 500, fill: MUTED });
  const c2 = x0 + 70;
  s += text('Quét bàn cờ bằng điện thoại', c2, y0 + 33, H1);
  const steps = ['Quét mã bằng camera. Nếu mã mở trong Zalo hoặc Facebook, chọn “Mở bằng trình duyệt”.', 'Cho phép dùng camera. Hình chỉ xử lí trên máy của bạn, không gửi đi đâu.', `Đưa điện thoại cách bàn khoảng ${sheet.scanCm} sao cho thấy ít nhất hai ô vuông đen trắng.`];
  let y = y0 + 43;
  steps.forEach((t, i) => {
    const ls = wrap(t, P1.size, 500, 122);
    s += circle(c2 + 3.6, y - 1.7, 3.8, { fill: LACQUER }) + text(String(i + 1), c2 + 3.6, y + 0.2, { size: 5.4, weight: 800, fill: GOLD_LIGHT, anchor: 'middle' });
    s += lines(ls, c2 + 11, y, 6.6, P1);
    y += ls.length * 6.6 + 3.4;
  });
  // Cột 2: cách quay không cần điện thoại
  const c3 = x0 + 218;
  s += text('Chơi không cần điện thoại', c3, y0 + 33, H1);
  s += lines(wrap(`Lồng một chiếc ghim giấy vào đầu bút, chống bút ở tâm vòng quay rồi búng ghim. Ghim chỉ số nào thì đi bấy nhiêu ô theo chiều kim đồng hồ. Múi vàng có ngôi sao: được quay thêm một lượt. Múi ${board.meta.dice.segments[board.meta.dice.jailBreakSlot]} có sao cũng là múi rời Bến Phà Chờ Gió. Mỗi người nhận ${xu(eco.initialMoney)} lúc bắt đầu.`, 5, 500, 150), c3, y0 + 43, 6.6, P1);
  // Cột 3: kiểm tra tỉ lệ in
  const c4 = x0 + 388;
  s += text('Kiểm tra tỉ lệ sau khi in', c4, y0 + 33, H1);
  s += lines(wrapBalanced(`Thước phải dài đúng 100 mm. Đo bàn theo vạch cắt, hai cạnh đều phải bằng ${mm(sheet.boardMm)} mm. In sai cỡ một chút vẫn quét AR được, nhưng hai cạnh lệch nhau thì mô hình sẽ lệch ô.`, 5, 500, 180), c4, y0 + 43, 6.6, P1);
  // Chú giải cụm màu
  const ly = y0 + 122;
  s += text('Mười một cụm tỉnh', x0, ly, H1);
  const colW = W / 4;
  const cols = [0, 1, 2, 3].map((i) => x0 + i * colW);
  clusterIds.forEach((id, i) => {
    const c = cols[Math.floor(i / 3)];
    const yy = ly + 11.5 + (i % 3) * 20;
    const members = board.nodes.filter((q) => q.cluster === id).map((q) => q.name.replace('TP. ', '')).join(', ');
    s += rect(c, yy - 5.4, 10, 10, { fill: clusters[id].color, r: 2 }) + circle(c + 5, yy - 0.4, 3.4, { fill: PAPER }) + text(String(i + 1), c + 5, yy + 1.35, { size: 4.8, weight: 800, fill: darken(clusters[id].color), anchor: 'middle' });
    s += text(clusters[id].name, c + 13, yy - 1.2, { size: 4.9, weight: 700 }) + lines(wrap(members, 4.2, 500, colW - 17), c + 13, yy + 4.6, 5.3, { size: 4.2, weight: 500, fill: MUTED });
  });
  s += lines(wrap(`Đủ cụm: đất trống thu gấp 2, công trình thu gấp ${String(eco.fullClusterRentMultiplier).replace('.', ',')}. Mỗi tỉnh xây ba bậc địa danh, giá ghi trên thẻ sở hữu.`, 4.4, 500, colW - 17), cols[3] + 13, ly + 11.5 + 40 - 1.2, 5.6, { size: 4.4, weight: 600, fill: INK });
  // Ghi công
  const gy = y0 + 197;
  s += line(x0, gy - 7, x0 + W, gy - 7, GOLD, 0.5);
  s += lines(wrap(credits, 3.5, 500, W), x0, gy - 1.4, 4.5, { size: 3.5, weight: 500, fill: MUTED });
  return s;
}

/** Thước 100 mm và ô vuông vẽ theo mm thật của tờ giấy, không theo cỡ thiết kế: [x, y, x ô vuông, y ô vuông, cạnh ô vuông, bề cao thước].
 *  Khổ A3 cột cuối hẹp nên thước nằm bên trái ô vuông. */
const RULER_AT = { A1: [400, 670, 512, 668, 50, 6], A2: [282, 474, 387, 470, 20, 5], A3: [91, 346, 200, 336.5, 20, 4.2], A4: [5.25, 268, 112, 262, 20, 4.6] };
function rulers(name) {
  const big = name === 'A1';
  const [x, y, qx, qy, sq, h] = RULER_AT[name];
  let s = rect(x, y, 100, h, { fill: '#fff', stroke: '#000', sw: 0.2 });
  for (let i = 0; i <= 100; i++) s += line(x + i, y, x + i, y + h * (i % 10 === 0 ? 0.68 : i % 5 === 0 ? 0.48 : 0.28), '#000', 0.18);
  s += text('Thước 100 mm', x, y + h + (big ? 4.4 : 3), { size: pt(big ? 10 : 6.5), weight: 700 });
  return s + rect(qx, qy, sq, sq, { stroke: '#000', sw: 0.25 }) + text(`${sq} × ${sq} mm`, qx + sq / 2, qy + sq / 2 + 1, { size: pt(big ? 10 : 6), weight: 700, anchor: 'middle' });
}

/** Dải dưới của tờ A4, vẽ thẳng bằng mm: chữ từ 7 điểm trở lên để in máy ở nhà vẫn đọc được. */
function stripA4(sheet) {
  const [x0, x1] = [5.25, 204.75];
  const H1 = { size: 3.7, weight: 800, fill: LACQUER };
  const P1 = { size: 2.8, weight: 500, fill: INK };
  let s = text(brand.arName, x0, 218, { size: 5.6, weight: 800, fill: LACQUER }) + text(`Bản in thử ${spec.printVersion} · khổ ${sheet.name} · tờ 1/2`, x1, 218, { size: 2.6, weight: 600, fill: MUTED, anchor: 'end' });
  s += text(brand.ideaCredit, (x0 + x1) / 2, 218, { size: 3, weight: 700, fill: INK, anchor: 'middle' });
  s += line(x0, 220.6, x1, 220.6, GOLD, 0.4) + qr(siteUrl, x0, 224, 32);
  s += text('Quét bàn cờ bằng điện thoại', 42, 227.4, H1);
  let y = 233;
  [`Quét mã bằng camera, mở bằng Chrome hoặc Safari.`, 'Cho phép dùng camera. Hình chỉ xử lí trên máy của bạn, không gửi đi đâu.', `Đưa điện thoại cách bàn khoảng ${sheet.scanCm}, thấy ít nhất hai ô vuông đen trắng.`].forEach((t, i) => {
    const ls = wrap(t, P1.size, 500, 74);
    s += circle(44, y - 1, 2.1, { fill: LACQUER }) + text(String(i + 1), 44, y + 0.1, { size: 3, weight: 800, fill: GOLD_LIGHT, anchor: 'middle' }) + lines(ls, 48, y, 3.8, P1);
    y += ls.length * 3.8 + 1.8;
  });
  s += text('Chơi trên khổ A4', 134, 227.4, H1);
  s += lines(wrap('Ô trên bàn rộng khoảng 11 mm, hãy dùng quân nhỏ như cúc áo hoặc hạt đậu. Để thẻ và xu cạnh bàn. Muốn chơi thoải mái hơn, hãy in khổ A3 trở lên.', P1.size, 500, 70), 134, 233, 3.8, P1);
  s += lines(wrap(`Thước phải dài đúng 100 mm, hai cạnh bàn đều phải bằng ${mm(sheet.boardMm)} mm. Khi in, chọn cỡ thật (100%), đừng chọn vừa trang.`, P1.size, 500, 66), 138, 265.4, 3.8, P1);
  return s + text('Mười một cụm tỉnh, cách quay không cần điện thoại và phần ghi công nằm ở tờ 2.', x0, 287, { size: 2.6, weight: 500, fill: MUTED });
}

/** Tờ 2 của khổ A4: nguyên dải hướng dẫn cỡ A3, đặt nằm ngang trên tờ giấy dọc. */
const guideA4 = (sheet, credits) => `<g transform="translate(${sheet.widthMm} 0) rotate(90) translate(0 -256)"><g transform="scale(0.5)">${strip(sheet, credits)}</g>${rulers('A3')}</g>`;

/** Tờ bàn chơi hoàn chỉnh. sheetName là một khổ trong spec.sheets. Trả về { svg, pages, issues }; svg là tờ có bàn, pages có thêm tờ hướng dẫn ở khổ A4. */
export function boardSheet(sheetName, credits) {
  const sheet = { name: sheetName, ...spec.sheets[sheetName] };
  const k = sheet.mmPerUnit / K;
  const issues = [];
  const half = sheet.boardMm / 2;
  const [bx, by] = sheet.boardCenterMm;
  let g = '';
  for (const node of board.nodes) g += tilePlacement(node).corner ? corner(node) : tile(node, issues);
  const rim = (half / k) - 2.4;
  const svg = rect(bx - half - spec.bleedMm, by - half - spec.bleedMm, sheet.boardMm + 2 * spec.bleedMm, sheet.boardMm + 2 * spec.bleedMm, { fill: LACQUER })
    + `<g transform="translate(${bx} ${by}) scale(${k})">${rect(-rim, -rim, rim * 2, rim * 2, { stroke: GOLD, sw: 0.8, r: 3 })}${centerMap()}${g}${court(issues, sheetName)}</g>`
    + (sheetName === 'A4' ? stripA4(sheet) : `<g transform="translate(${n(bx - 297 * k)} ${n(by - 297 * k)}) scale(${k})">${strip(sheet, credits)}</g>`) + rulers(sheetName)
    + cropMarks(bx - half, by - half, sheet.boardMm, sheet.boardMm, { gap: spec.bleedMm + 0.6, len: Math.min(5, bx - half - spec.bleedMm - 1) });
  return { svg, pages: sheetName === 'A4' ? [svg, guideA4(sheet, credits)] : [svg], issues };
}
