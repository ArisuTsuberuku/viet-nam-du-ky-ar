/**
 * Vẽ mặt 56 ô thành hai tờ ảnh lớn (52 ô cạnh, 4 ô góc), mỗi tờ có thêm tờ mặt nạ vàng lá.
 * node scripts/board_faces/ve_mat_o.mjs --net <thư mục tranh khắc> --out <thư mục PNG>
 * Kích thước, vị trí từng ô ghi ra <out>/bo_cuc.json; dong_goi.py đọc lại để thêm vân giấy và nén.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { n, esc, mix, rect, circle, line, poly, fit, readJson, repo, textWidth } from '../../tools/print/svg.mjs';
import { drumFace } from '../../tools/print/drum_art.mjs';
import { motifPattern } from './hoa_van.mjs';

const arg = (k, d) => { const i = process.argv.indexOf(k); return i < 0 ? d : process.argv[i + 1]; };
const NET = path.resolve(arg('--net')); const OUT = path.resolve(arg('--out')); fs.mkdirSync(OUT, { recursive: true });
const board = readJson('data/board_graph.json'); const clusters = board.meta.clusters;
const TRANH = Object.fromEntries(readJson('scripts/board_faces/tranh.json').tranh.map((x) => [x.o, x]));
const CAN = JSON.parse(fs.readFileSync(path.join(NET, 'can.json'), 'utf8')); // [đỉnh vật, tâm phần cao nhất] theo tỉ lệ ảnh
const TYPE = { go: '#A3141F', chance: '#D92D4B', chest: '#2D6C8F', airport: '#0E7490', extreme_point: '#B45309', parking: '#15803D', jail: '#D97706', go_to_jail: '#991B1B', tax: '#475569' };

export const EDGE = { atlas: 4096, cols: 9, rows: 6, w: 420, h: 674, ppu: 151, zTop: -1.33, zBottom: 3.13, ledY: 352 };
export const CORNER = { atlas: 2048, size: 1010, unit: 6.06 };
const PAPER = '#F6EBD3'; const INK = '#2B1A0E'; const GOLD = '#DDB65C';

let foil = false;
const K = (c) => (foil ? '#000000' : c);
const G = () => (foil ? '#FFFFFF' : GOLD);
const txt = (t, x, y, size, { w = 800, fill = INK, sp = 0, gold = false, extra = '', anchor = 'middle' } = {}) =>
  `<text x="${n(x)}" y="${n(y)}" font-family="BVP" font-weight="${w}" font-size="${n(size)}" text-anchor="${anchor}" fill="${gold ? G() : K(fill)}"${sp ? ` letter-spacing="${sp}"` : ''} ${extra}>${esc(t)}</text>`;
const gradient = (id, stops, dir = 'x1="0" y1="0" x2="0" y2="1"') => `<linearGradient id="${id}" ${dir}>${stops.map(([o, c, a = 1]) => `<stop offset="${o}" stop-color="${K(c)}" stop-opacity="${a}"/>`).join('')}</linearGradient>`;
const dataUri = (f) => `data:image/png;base64,${fs.readFileSync(f).toString('base64')}`;

/** Đồng xu nhỏ cạnh giá. */
const coin = (x, y, r) => circle(x, y, r, { fill: G() }) + circle(x, y, r * 0.8, { stroke: K('#7A4E12'), sw: r * 0.09 }) + rect(x - r * 0.26, y - r * 0.26, r * 0.52, r * 0.52, { fill: K('#7A4E12') });
/** Góc hồi văn thếp vàng. */
const cornerOrn = (x, y, sx, sy, s = 1) => `<path d="M0 ${26 * s}V0H${26 * s}M${6 * s} ${18 * s}V${6 * s}H${18 * s}V${12 * s}H${12 * s}V${18 * s}Z" transform="translate(${n(x)},${n(y)}) scale(${sx},${sy})" fill="none" stroke="${G()}" stroke-width="${2.2 * s}"/>`;

const plane = (x, y, s, rot, fill) => `<path transform="translate(${n(x)},${n(y)}) rotate(${rot}) scale(${s})" d="M0-50C5-50 7-40 7-30V-12L46 14V22L7 10V32L18 41V47L0 42L-18 47V41L-7 32V10L-46 22V14L-7-12V-30C-7-40-5-50 0-50Z" fill="${fill}"/>`;

function compass(cx, cy, R, dir, base) {
  const dark = mix(base, INK, 0.5); let s = '';
  s += circle(cx, cy, R, { stroke: G(), sw: 3.4 }) + circle(cx, cy, R * 0.9, { stroke: K(dark), sw: 1.4 });
  for (let i = 0; i < 72; i++) { const a = (i * Math.PI) / 36; const r0 = R * (i % 9 ? 0.9 : 0.8); s += line(cx + Math.sin(a) * r0, cy - Math.cos(a) * r0, cx + Math.sin(a) * R * 0.96, cy - Math.cos(a) * R * 0.96, K(dark), i % 9 ? 1 : 2.4); }
  const arm = (deg, len, wid, on) => {
    const t = `transform="rotate(${deg} ${n(cx)} ${n(cy)})"`;
    return `<path ${t} d="M${n(cx)} ${n(cy - len)}L${n(cx + wid)} ${n(cy - wid)}L${n(cx)} ${n(cy)}Z" fill="${on ? G() : K(dark)}" ${on ? '' : 'opacity=".62"'}/><path ${t} d="M${n(cx)} ${n(cy - len)}L${n(cx - wid)} ${n(cy - wid)}L${n(cx)} ${n(cy)}Z" fill="${on ? K('#8C5A17') : K(mix(base, PAPER, 0.42))}" ${on ? '' : 'opacity=".75"'}/>`;
  };
  for (const d of [45, 135, 225, 315]) s += arm(d, R * 0.52, R * 0.1, false);
  for (const d of [0, 90, 180, 270]) s += arm(d, R * (d === dir ? 0.98 : 0.74), R * 0.15, d === dir);
  s += circle(cx, cy, R * 0.09, { fill: G() });
  for (const [d, ch] of [[0, 'B'], [90, 'Đ'], [180, 'N'], [270, 'T']]) {
    const a = (d * Math.PI) / 180; const on = d === dir; const r = R * 1.23;
    s += txt(ch, cx + Math.sin(a) * r, cy - Math.cos(a) * r + (on ? 13 : 9), on ? 38 : 25, { fill: on ? mix(base, INK, 0.25) : dark });
  }
  return s;
}

function coinsScene(w, y, base) {
  let s = ''; const dark = mix(base, INK, 0.45);
  const big = (x, yy, r, a) => `<g opacity="${a}">${circle(x, yy, r, { fill: K(mix(base, PAPER, 0.62)), stroke: K(dark), sw: 2.6 })}${circle(x, yy, r * 0.84, { stroke: K(dark), sw: 1.6 })}${rect(x - r * 0.24, yy - r * 0.24, r * 0.48, r * 0.48, { fill: K(PAPER), stroke: K(dark), sw: 2.4 })}</g>`;
  for (let i = 0; i < 5; i++) s += big(70 + i * 70, y - 24 - (i % 2) * 16, 44, 0.55);
  s += big(w * 0.5, y - 104, 76, 1);
  for (const [dx, dy, r] of [[0, -46, 0], [46, 6, 0], [0, 58, 0], [-46, 6, 0]]) s += circle(w * 0.5 + dx, y - 104 + dy - 2, 7, { stroke: K(dark), sw: 2, fill: r ? '' : 'none' });
  return s;
}

function journeyScene(w, y, base) {
  const dark = mix(base, INK, 0.5); let s = '';
  s += `<path d="M34 ${y - 14}C120 ${y - 30} 60 ${y - 104} 168 ${y - 112}S300 ${y - 64} 330 ${y - 150}S262 ${y - 252} 372 ${y - 266}" fill="none" stroke="${K(dark)}" stroke-width="4" stroke-dasharray="2 12" stroke-linecap="round"/>`;
  const pin = (x, yy, k, gold) => `<path transform="translate(${x},${yy}) scale(${k})" d="M0 0C-13-20-22-28-22-42A22 22 0 1 1 22-42C22-28 13-20 0 0Z" fill="${gold ? G() : K(mix(base, INK, 0.12))}" stroke="${K(dark)}" stroke-width="2.4"/><circle cx="${x}" cy="${yy - 42 * k}" r="${9 * k}" fill="${K(PAPER)}"/>`;
  s += pin(34, y - 16, 0.9, false) + pin(168, y - 114, 1.2, false) + pin(374, y - 268, 0.8, true);
  s += `<g opacity=".9">${compassMini(292, y - 214, 34, dark)}</g>`;
  s += `<path d="M196 ${y}L246 ${y - 74}L272 ${y - 40}L306 ${y - 92}L366 ${y}Z" fill="${K(mix(base, PAPER, 0.6))}" stroke="${K(dark)}" stroke-width="2.4" stroke-linejoin="round" opacity=".75"/>`;
  return s;
}
const compassMini = (x, y, r, c) => circle(x, y, r, { stroke: K(c), sw: 2 }) + poly([[x, y - r * 0.86], [x + r * 0.18, y], [x, y + r * 0.86], [x - r * 0.18, y]], K(c)) + poly([[x - r * 0.86, y], [x, y - r * 0.18], [x + r * 0.86, y], [x, y + r * 0.18]], K(c), 'opacity=".5"');

function festivalScene(w, y, base) {
  const dark = mix(base, INK, 0.5); let s = drumFace(w / 2, y - 128, 124, { line: K(mix(base, INK, 0.2)), opacity: foil ? 1 : 0.62 });
  const den = (x, yy, k) => `<g transform="translate(${x},${yy}) scale(${k})"><path d="M0-58V-34" stroke="${K(dark)}" stroke-width="3"/><ellipse cx="0" cy="0" rx="34" ry="30" fill="${K('#D9482F')}" stroke="${K(dark)}" stroke-width="2.6"/><path d="M-16-26Q-24 0-16 26M16-26Q24 0 16 26M0-30V30" fill="none" stroke="${K('#8E2416')}" stroke-width="2"/><rect x="-15" y="-37" width="30" height="8" rx="3" fill="${G()}"/><rect x="-15" y="29" width="30" height="8" rx="3" fill="${G()}"/><path d="M-6 38V60M0 38V66M6 38V60" stroke="${K('#D9482F')}" stroke-width="2.6"/></g>`;
  s += line(-10, y - 250, w + 10, y - 262, K(dark), 2.6);
  s += den(58, y - 190, 1) + den(w - 58, y - 194, 1);
  return s;
}

function airportScene(w, y, base) {
  const dark = mix(base, INK, 0.45); let s = '';
  s += `<g opacity=".55">${poly([[w / 2 - 34, y - 214], [w / 2 + 34, y - 214], [w / 2 + 150, y], [w / 2 - 150, y]], K(mix(base, INK, 0.2)))}</g>`;
  for (let i = 0; i < 5; i++) { const t = i / 5; const yy = y - 200 + 200 * t * t + 14 * t; s += rect(w / 2 - 2 - 5 * t, yy, 4 + 10 * t, 12 + 26 * t, { fill: K(PAPER) }); }
  for (const sg of [-1, 1]) for (let i = 0; i < 7; i++) { const t = i / 6; const e = t * t; s += circle(w / 2 + sg * (40 + 122 * e), y - 212 + 206 * e, 2.6 + 3 * e, { fill: G() }); }
  s += `<path d="M40 ${y - 150}Q${w / 2} ${y - 330} ${w - 40} ${y - 150}" fill="none" stroke="${K(dark)}" stroke-width="2.6" stroke-dasharray="2 9" stroke-linecap="round"/>`;
  s += plane(w / 2, y - 176, 1.7, 0, K('rgba(43,26,14,.22)')).replace('translate(', 'translate(') + plane(w / 2 - 6, y - 186, 1.7, 0, K('#FFFDF6')) + `<g opacity=".9">${plane(w / 2 - 6, y - 186, 1.02, 0, K(mix(base, PAPER, 0.35)))}</g>`;
  return s;
}

const REGION = { nam: 'Phương Nam', tay: 'Tây Nguyên', bac: 'Kinh Bắc', dong: 'Di Sản' };
function face(node) {
  const { w, h, ledY } = EDGE; const id = node.id; const prov = node.type === 'province';
  const base = prov ? clusters[node.cluster].color : TYPE[node.type]; const deep = mix(base, INK, 0.36); const motif = prov ? node.cluster : node.type;
  const defs = motifPattern(motif, `m_${id}`, K(mix(base, '#FFFFFF', 0.62)), 1.25) + motifPattern(motif, `q_${id}`, K(deep), 1.5)
    + gradient(`p_${id}`, [[0, mix(PAPER, base, 0.34)], [0.55, mix(PAPER, base, 0.1)], [1, PAPER]]) + gradient(`b_${id}`, [[0, mix(base, '#FFFFFF', 0.06)], [1, mix(base, INK, 0.16)]])
    + `<linearGradient id="f_${id}" x1="0" y1="0" x2="0" y2="1"><stop offset=".80" stop-color="#fff"/><stop offset=".97" stop-color="#000"/></linearGradient><mask id="k_${id}"><rect x="8" y="8" width="${w - 16}" height="${ledY - 20}" fill="url(#f_${id})"/></mask>`
    + `<filter id="t_${id}" color-interpolation-filters="sRGB"><feComponentTransfer>${['R', 'G', 'B'].map((c, i) => { const v = (hx) => parseInt(hx.slice(1 + i * 2, 3 + i * 2), 16) / 255; const a = v(mix(base, INK, 0.72)); const m = v(mix(base, INK, 0.12)); const z = v(mix(PAPER, '#FFFFFF', 0.4)); return `<feFunc${c} type="table" tableValues="${n(a)} ${n((a + m) / 2)} ${n(m)} ${n((m + z) / 2)} ${n(z)}"/>`; }).join('')}</feComponentTransfer></filter>`;
  let s = `<defs>${defs}</defs>` + rect(0, 0, w, h, { fill: K(PAPER) });
  // làn đi
  s += rect(0, 0, w, ledY, { fill: foil ? '#000' : `url(#p_${id})` });
  if (!foil) s += `<g mask="url(#k_${id})" opacity=".10">${rect(0, 0, w, ledY, { fill: `url(#q_${id})` })}</g>`;
  const ground = ledY - 22; let scene = '';
  if (prov) {
    const t = TRANH[id]; const [tp, cx] = CAN[id]; const k = t.rong || Math.min(1.72, Math.max(1.24, (ground - 18) / ((1 - tp) * w * 5 / 7))); const iw = k * w; const ih = iw * 5 / 7;
    const room = (iw * 0.97 - w) / 2; const dx = Math.max(-room, Math.min(room, (0.5 - cx) * iw * 0.8)) * (t.rong ? 0 : 1) + (t.dx || 0);
    if (!foil) scene = `<image href="${dataUri(path.join(NET, `${id}.png`))}" x="${n((w - iw) / 2 + dx)}" y="${n(ground + 34 - ih + (t.dy || 0))}" width="${n(iw)}" height="${n(ih)}" filter="url(#t_${id})"/>`;
  } else if (node.type === 'airport') scene = airportScene(w, ground + 6, base);
  else if (node.type === 'extreme_point') scene = compass(w / 2, 172, 104, { cuc_bac: 0, cuc_dong: 90, cuc_nam: 180, cuc_tay: 270 }[id], base);
  else if (node.type === 'chance') scene = journeyScene(w, ground, base);
  else if (node.type === 'chest') scene = festivalScene(w, ground - 2, base);
  else scene = coinsScene(w, ground, base);
  s += `<g mask="url(#k_${id})">${scene}</g>`;
  // mép làn: mũi tên hướng đi (sang trái khi nhìn từ ngoài bàn)
  for (const dx of [0, 13]) s += `<path d="M${22 + dx} ${n(ledY / 2 + 4 - 12)}l-9 12l9 12" fill="none" stroke="${G()}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>`;
  s += rect(7, 7, w - 14, ledY - 18, { r: 6, stroke: G(), sw: 2.6 });
  if (prov) { const c = TRANH[id].chu; const cw = Math.min(w - 60, c.length * 9.2 + 34); s += rect((w - cw) / 2, ledY - 38, cw, 24, { r: 12, fill: K(PAPER), stroke: G(), sw: 1.6 }) + txt(c, w / 2, ledY - 20.5, 16.5, { w: 600, fill: mix(base, INK, 0.62) }); }
  // dải chữ
  const y0 = ledY + 10; const band = 70;
  s += rect(0, y0, w, band, { fill: foil ? '#000' : `url(#b_${id})` });
  if (!foil) s += rect(0, y0, w, band, { fill: `url(#m_${id})`, opacity: 0.5 });
  s += rect(0, y0 + band, w, 5, { fill: G() }) + rect(0, y0 + band + 9, w, 1.8, { fill: G() });
  const top = y0 + band + 12; const bot = h - 12;
  if (!foil) s += `<g opacity=".07">${rect(12, top, w - 24, bot - top, { fill: `url(#q_${id})` })}</g>`;
  s += `<path d="M7 ${top}V${h - 13}a6 6 0 0 0 6 6H${w - 13}a6 6 0 0 0 6-6V${top}" fill="none" stroke="${G()}" stroke-width="2.6"/>`;
  s += cornerOrn(16, h - 16, 1, -1, 0.92) + cornerOrn(w - 16, h - 16, -1, -1, 0.92);
  // tên ô
  let name = node.name; let sub = '';
  if (node.type === 'airport') { name = name.replace('Sân Bay Quốc Tế ', ''); sub = 'SÂN BAY'; }
  else if (node.type === 'extreme_point') { sub = (name.match(/\((.*)\)/) || [])[1].toUpperCase(); name = name.replace('Điểm ', '').replace(/ \(.*/, ''); }
  else if (node.type === 'chance' || node.type === 'chest') { sub = name.replace(/^Thẻ (Hành Trình|Lễ Hội) /, '').toUpperCase(); name = name.match(/Hành Trình|Lễ Hội/)[0]; }
    const midTop = top + 8; const midBot = bot - 62;
  const F = fit(name, { max: sub ? 54 : 60, min: 34, weight: 800, maxW: w - 40, maxLines: name.length > 9 && !sub && !name.startsWith('TP.') ? 2 : 1 });
  const lead = F.size * 1.02; const block = lead * F.lines.length + (sub ? 30 : 0); let y = (midTop + midBot) / 2 - block / 2 + F.size * 0.83;
  if (sub) { s += txt(sub, w / 2, y - F.size * 0.83 + 13, 18.5, { w: 700, sp: 2.6, fill: mix(base, INK, 0.35) }); y += 30; }
  F.lines.forEach((l, i) => { s += txt(l, w / 2, y + i * lead, F.size, { fill: INK }); });
  // khung giá
  const amount = node.price || node.taxAmount; const tag = amount ? `${node.type === 'tax' ? 'Nộp ' : ''}${amount} Xu` : 'Rút 1 thẻ';
  const pw = node.type === 'tax' ? 248 : 214; const ph = 46; const px = (w - pw) / 2; const py = bot - 56;
  s += rect(px, py, pw, ph, { r: 23, fill: K(deep), stroke: G(), sw: 3 });
  const tw = textWidth(tag, 30, 800); const withCoin = Boolean(amount); const gap = 9; const all = tw + (withCoin ? 29 + gap : 0);
  if (withCoin) s += coin(w / 2 - all / 2 + 14.5, py + ph / 2, 14.5);
  s += txt(tag, w / 2 + (withCoin ? (29 + gap) / 2 : 0), py + ph / 2 + 10.5, 30, { fill: '#FFF8E6' });
  return s;
}

/** Góc sơn mài: nền màu trầm, tia mặt trời thếp vàng toả từ góc đặt mô hình. */
function corner(node) {
  const S = 512; const base = TYPE[node.type]; const id = node.id; let s = ''; const c = S / 2;
  const lac = { go: ['#7C1016', '#4A070C'], parking: ['#0F5A34', '#07331D'], go_to_jail: ['#7A1D1A', '#3E0A0C'], jail: ['#0B5563', '#062F39'] }[node.type];
  s += `<defs><radialGradient id="r_${id}" cx=".5" cy=".5" r=".72"><stop offset="0" stop-color="${K(lac[0])}"/><stop offset="1" stop-color="${K(lac[1])}"/></radialGradient>${motifPattern({ go: 'bac_trung_bo', parking: 'viet_bac', go_to_jail: 'phu_quoc_dat_mui', jail: 'phu_quoc_dat_mui' }[node.type], `n_${id}`, K(mix(lac[0], '#FFFFFF', 0.35)), 1.2)}</defs>`;
  s += rect(0, 0, S, S, { fill: foil ? '#000' : `url(#r_${id})` });
  if (!foil) s += `<g opacity=".16">${rect(0, 0, S, S, { fill: `url(#n_${id})` })}</g>`;
  const ang = { go: -45, parking: -45, go_to_jail: 45 }[node.type];
  const frame = rect(9, 9, S - 18, S - 18, { r: 10, stroke: G(), sw: 5 }) + rect(18, 18, S - 36, S - 36, { r: 7, stroke: G(), sw: 1.6 })
    + cornerOrn(26, 26, 1, 1, 1.15) + cornerOrn(S - 26, 26, -1, 1, 1.15) + cornerOrn(26, S - 26, 1, -1, 1.15) + cornerOrn(S - 26, S - 26, -1, -1, 1.15);
  if (node.type === 'jail') {
    // ô nước neo phà ở góc trên phải, lối dạo bến chữ L bên trái và phía dưới
    const x0 = 205; const y1 = 305;
    s += rect(x0, 26, S - 26 - x0, y1 - 26, { fill: K('#1C8FA3'), stroke: G(), sw: 4 });
    if (!foil) s += `<g opacity=".5">${rect(x0 + 3, 29, S - 32 - x0, y1 - 32, { fill: `url(#n_${id})` })}</g>`;
    for (let i = 0; i < 12; i++) s += line(34, 40 + i * 22.4, 194, 40 + i * 22.4, K('#0A4450'), 2);
    s += `<g transform="translate(112,172) rotate(-90)">${txt('DẠO BẾN', 0, 12, 37, { gold: true, sp: 2 })}</g>`;
    s += txt('Bến Phà Chờ Gió', 256, 376, 47, { gold: true }) + txt('Khách dạo chơi không mất phí', 256, 412, 21, { w: 600, fill: '#E9DDBE' });
    s += rect(82, 432, 348, 42, { r: 21, fill: K('#0A3B46'), stroke: G(), sw: 2.4 }) + txt('Kẹt bến: trả 50 Xu hoặc quay trúng số 12', 256, 459.5, 15.8, { w: 600, fill: '#FFF6DF' });
    return s + frame;
  }
  const T = { go: ['Khởi Hành', 'Cột mốc Km 0', 'Đi qua nhận 200 Xu'], parking: ['Trạm Dừng Nghỉ', 'Cao tốc Bắc Nam', 'Nhận cả Quỹ Lễ Hội'], go_to_jail: ['Lỡ Chuyến Phà', 'Về Bến Phà Chờ Gió', 'Không nhận 200 Xu'] }[node.type];
  s += `<g transform="rotate(${ang} ${c} ${c})">`;
  const ox = c; const oy = c - 262;                                   // tâm tia nằm dưới chân mô hình
  for (let i = -9; i <= 9; i++) { const a = (i * 7.4 * Math.PI) / 180; const b = 1.9 * Math.PI / 180; const r0 = 196; const r1 = 660; s += `<g opacity="${foil ? 1 : 1}">${poly([[ox + Math.sin(a) * r0, oy + Math.cos(a) * r0], [ox + Math.sin(a + b) * r1, oy + Math.cos(a + b) * r1], [ox + Math.sin(a - b) * r1, oy + Math.cos(a - b) * r1]], foil ? '#2A2A2A' : mix(lac[0], GOLD, 0.2))}</g>`; }
  for (const [r, w] of [[186, 5], [196, 1.6]]) s += circle(ox, oy, r, { stroke: G(), sw: w });
  for (let i = -16; i <= 16; i++) { const a = (i * 5.2 * Math.PI) / 180; s += circle(ox + Math.sin(a) * 208, oy + Math.cos(a) * 208, 5, { stroke: G(), sw: 1.8 }); }
  s += txt(T[0], c, 282, T[0].length > 11 ? 55 : 70, { gold: true, sp: 0.5 });
  s += line(c - 128, 304, c - 16, 304, G(), 2.2) + line(c + 16, 304, c + 128, 304, G(), 2.2) + poly([[c, 297], [c + 8, 304], [c, 311], [c - 8, 304]], G());
  s += txt(T[1], c, 341, 28, { w: 600, fill: '#F1E4C3' });
  s += rect(c - 150, 408, 300, 50, { r: 25, fill: K(lac[1]), stroke: G(), sw: 3 }) + txt(T[2], c, 442, 26, { w: 700, fill: '#FFF6DF' });
  if (node.type === 'go') s += `<path d="M${c - 96} 382H${c + 70}M${c - 96} 382l18-13M${c - 96} 382l18 13" fill="none" stroke="${G()}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" transform="rotate(0 ${c} 382)"/>`;
  if (node.type === 'parking') for (let i = 0; i < 5; i++) s += rect(c - 118 + i * 50, 378, 34, 7, { r: 3, fill: G() });
  if (node.type === 'go_to_jail') s += `<path d="M${c - 120} 382q20-16 40 0t40 0t40 0t40 0t40 0t40 0" fill="none" stroke="${G()}" stroke-width="5" stroke-linecap="round"/>`;
  return s + '</g>' + frame;
}

const edges = board.nodes.filter((x) => !x.layout.isCorner); const corners = board.nodes.filter((x) => x.layout.isCorner);
const layout = { note: 'Sinh bởi scripts/board_faces, không sửa tay.', edge: { ...EDGE, tiles: {} }, corner: { ...CORNER, tiles: {} }, text: {} };
const cw = EDGE.atlas / EDGE.cols; const ch = EDGE.atlas / EDGE.rows;
edges.forEach((nd, i) => { layout.edge.tiles[nd.id] = [Math.round((i % EDGE.cols) * cw + (cw - EDGE.w) / 2), Math.round(Math.floor(i / EDGE.cols) * ch + (ch - EDGE.h) / 2)]; });
corners.forEach((nd, i) => { layout.corner.tiles[nd.id] = [(i % 2) * 1024 + 7, Math.floor(i / 2) * 1024 + 7]; });
for (const nd of board.nodes) layout.text[nd.id] = `${nd.name}|${nd.price || nd.taxAmount || 0}|${nd.cluster || nd.type}`;
fs.writeFileSync(path.join(OUT, 'bo_cuc.json'), JSON.stringify(layout));

const css = `@font-face{font-family:BVP;font-weight:800;src:url(${pathToFileURL(repo('art', 'fonts', 'BeVietnamPro-ExtraBold.ttf'))})}@font-face{font-family:BVP;font-weight:700;src:url(${pathToFileURL(repo('art', 'fonts', 'BeVietnamPro-Bold.ttf'))})}@font-face{font-family:BVP;font-weight:600;src:url(${pathToFileURL(repo('art', 'fonts', 'BeVietnamPro-SemiBold.ttf'))})}body{margin:0;background:#000}svg{display:block}`;
function sheet(kind) {
  const L = layout[kind]; const list = kind === 'edge' ? edges : corners; const w = kind === 'edge' ? EDGE.w : CORNER.size; const h = kind === 'edge' ? EDGE.h : CORNER.size;
  const body = list.map((nd) => { const [x, y] = L.tiles[nd.id]; return `<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="0 0 ${kind === 'edge' ? `${w} ${h}` : '512 512'}">${kind === 'edge' ? face(nd) : corner(nd)}</svg>`; }).join('');
  return `<!doctype html><meta charset="utf-8"><style>${css}</style><svg xmlns="http://www.w3.org/2000/svg" width="${L.atlas}" height="${L.atlas}">${rect(0, 0, L.atlas, L.atlas, { fill: K('#E8DABB') })}${body}</svg>`;
}
let chromium; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/', '/usr/lib/node_modules/']) { try { ({ chromium } = createRequire(base)('playwright')); break; } catch { /* thử nơi khác */ } }
const browser = await chromium.launch(); 
for (const kind of ['edge', 'corner']) for (const f of [false, true]) {
  foil = f; const html = path.join(OUT, `${kind}${f ? '_vang' : ''}.html`); fs.writeFileSync(html, sheet(kind));
  const p = await browser.newPage({ viewport: { width: layout[kind].atlas, height: layout[kind].atlas } });
  await p.goto(pathToFileURL(html).href); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: html.replace('.html', '.png') }); await p.close(); console.log(kind, f ? 'vàng' : 'màu');
}
await browser.close();
