/** Tờ thẻ 63 x 88 mm in hai mặt: thẻ sở hữu, Hành Trình, Lễ Hội, thẻ vật phẩm, thẻ tóm tắt và thẻ trống để tự viết. */
import { INK, MUTED, PAPER, GOLD, GOLD_LIGHT, LACQUER, REGION_COLOR, REGION_NAME, n, text, lines, rect, circle, line, image, cropMarks, fit, wrap, wrapBalanced, darken, mix, readJson, repo, pt, textWidth } from './svg.mjs';
import { board, brand, spec, shortName, clusterIds, qr, siteUrl } from './board_sheet.mjs';
import { drumFace } from './drum_art.mjs';

const { widthMm: W, heightMm: H } = spec.card;
const BL = spec.card.gapMm / 2;
const M = 4;
const eco = board.meta.economy;
const clusters = board.meta.clusters;
const unit = board.meta.currency.shortUnit;
const journey = readJson('data/journey_cards.json');
const facts = readJson('data/landmark_facts_verified.json');
const wide = (id) => repo('art', 'print', 'khoi', 'rong', `${id}.jpg`);
const wideSize = (id) => ({ iw: /^(co_hoi|khi_van)/.test(id) ? 960 : 1155, ih: 420 });
const thumb = (key) => repo('public', 'assets', 'landmark_thumbs', `${key}.webp`);
const bg = (fill) => rect(-BL, -BL, W + 2 * BL, H + 2 * BL, { fill });
const dec = (v) => String(v).replace('.', ',');

/** Khối nhiều đoạn chữ tự hạ cỡ để vừa chiều cao; trả về svg và y cuối. */
function flow(paras, x, y, w, h, { max = pt(7.6), min = pt(5.6), gap = 0.75, lead = 1.32 } = {}) {
  let size = max;
  const measure = (s) => paras.reduce((sum, p) => sum + wrap(p.t, s * (p.k || 1), p.w || 500, w).length * s * (p.k || 1) * lead + s * (p.gap ?? gap), 0);
  while (size > min && measure(size) > h) size -= 0.03;
  let s = '';
  let cy = y;
  for (const p of paras) {
    const z = size * (p.k || 1);
    for (const l of wrap(p.t, z, p.w || 500, w)) { cy += z * lead; s += text(l, x, cy - z * 0.32, { size: z, weight: p.w || 500, fill: p.fill || INK }); }
    cy += size * (p.gap ?? gap);
  }
  return { svg: s, y: cy, overflow: measure(size) > h + 0.2, size };
}

function deedHead(color, small, name, badge) {
  const deep = darken(color);
  let s = `<rect x="${-BL}" y="${-BL}" width="${n(W + 2 * BL)}" height="${n(13.6 + BL)}" fill="${deep}"/>`;
  const nx = badge ? M + 9.5 : M;
  if (badge) s += circle(M + 3.6, 7, 3.6, { fill: PAPER }) + text(badge, M + 3.6, 8.75, { size: 4.8, weight: 800, fill: deep, anchor: 'middle' });
  const f = fit(name, { max: 5.4, min: 3.4, weight: 800, maxW: W - M - nx });
  return s + text(small, nx, 5, { size: pt(6), weight: 600, fill: mix(PAPER, color, 0.15) }) + text(f.lines[0], nx, 10.8, { size: f.size, weight: 800, fill: PAPER });
}
const pill = (x, y, w, label, value, deep) => rect(x, y, w, 7, { fill: deep, r: 1.6 }) + text(label, x + 2, y + 4.7, { size: pt(6.4), weight: 500, fill: PAPER }) + text(value, x + w - 2, y + 4.95, { size: pt(9.4), weight: 800, fill: PAPER, anchor: 'end' });

function provinceFront(node, issues) {
  const color = clusters[node.cluster].color;
  const deep = darken(color);
  let s = bg(PAPER) + image(wide(node.id), -BL, 13.6, W + 2 * BL, 24, wideSize(node.id)) + deedHead(color, `${clusters[node.cluster].name} · ${REGION_NAME[node.region]}`, node.name, String(clusterIds.indexOf(node.cluster) + 1));
  s += rect(-BL, 37.4, W + 2 * BL, 0.6, { fill: color });
  s += pill(M, 39.4, 28.6, 'Giá đất', `${node.price} ${unit}`, deep) + pill(M + 30, 39.4, W - 2 * M - 30, 'Thu', String(node.baseToll), deep);
  let y = 48;
  for (const st of node.stages) {
    s += image(thumb(st.modelKey), M, y, 12.4, 9.3, { iw: 320, ih: 240, r: 0.8 });
    const tx = M + 14;
    const f = fit(st.title, { max: pt(7), min: pt(5.4), weight: 700, maxW: W - M - tx, maxLines: 2 });
    if (f.overflow) issues.push(`Tên địa danh ${st.modelKey} không vừa thẻ`);
    s += lines(f.lines, tx, y + (f.lines.length > 1 ? 2.3 : 3.5), f.size * 1.18, { size: f.size, weight: 700 });
    s += text(`Xây ${st.upgradeCost}`, tx, y + 8.7, { size: pt(6.2), weight: 500, fill: MUTED }) + text(`Thu ${st.toll}`, W - M, y + 8.7, { size: pt(7.4), weight: 800, fill: deep, anchor: 'end' });
    y += 10.5;
    s += line(M, y - 0.6, W - M, y - 0.6, mix(PAPER, color, 0.45), 0.2);
  }
  const mort = Math.round(node.price * eco.mortgageRatio);
  s += text(`Đủ cụm ${clusters[node.cluster].size} tỉnh: đất thu gấp 2, công trình gấp ${dec(eco.fullClusterRentMultiplier)}`, M, 82.2, { size: pt(5.6), weight: 500, fill: MUTED });
  s += text(`Cầm cố nhận ${mort}, chuộc lại ${Math.round(mort * (1 + eco.unmortgageInterestRate) + 1e-9)} ${unit}`, M, 85.2, { size: pt(5.6), weight: 500, fill: MUTED });
  return s;
}

function provinceBack(node, issues) {
  const color = clusters[node.cluster].color;
  const f = facts.tinh[node.id];
  const paras = [{ t: node.noteChange.split('. Thuộc vùng')[0] + '.', gap: 0.5 }, { t: `Vùng: ${f.vung}.`, gap: 1.3 }];
  for (const d of f.dia_danh) if (d.dung_duoc.length) paras.push({ t: d.ten, w: 700, fill: darken(color), k: 1.04, gap: 0.12 }, ...d.dung_duoc.slice(0, 2).map((t, i, a) => ({ t, gap: i === a.length - 1 ? 1 : 0.35 })));
  let fl = flow(paras, M, 16.5, W - 2 * M, H - 16.5 - 4, { max: pt(7.4), min: pt(6) });
  if (fl.overflow) { // Bớt dữ kiện thứ hai của từng nơi khi chữ quá dài
    const short = paras.slice(0, 2);
    for (const d of f.dia_danh) if (d.dung_duoc.length) short.push({ t: d.ten, w: 700, fill: darken(color), k: 1.04, gap: 0.12 }, { t: d.dung_duoc[0], gap: 1 });
    fl = flow(short, M, 16.5, W - 2 * M, H - 16.5 - 4, { max: pt(7.4), min: pt(5.8) });
  }
  if (fl.overflow) issues.push(`Mặt sau thẻ ${node.id} tràn chữ`);
  return bg(mix(PAPER, color, 0.1)) + deedHead(color, 'Bạn có biết?', node.name) + fl.svg;
}

const TABLE = {
  airport: () => eco.airportTolls.slice(1).map((v, i) => [`Có ${i + 1} sân bay`, `Thu ${v} ${unit}`]),
  extreme_point: () => [1, 2, 3, 4].map((i) => [`Có ${i} điểm cực`, `Thu ${eco.extremePointRollMultiplierPerOwned * i} × số bước`])
};
const TABLE_NOTE = {
  airport: 'Ai dừng ở sân bay đã có chủ cũng được mua vé bay. Chủ sân bay chỉ trả nửa giá vé.',
  extreme_point: `Mỗi điểm cực cộng thêm ${eco.extremePointPassGoBonus} ${unit} lương khi qua Khởi Hành. Giữ đủ ${eco.extremePointsToWin} điểm cực là thắng ván.`
};

function specialFront(node) {
  const color = REGION_COLOR[node.region] || GOLD;
  const deep = darken(color);
  const kind = node.type === 'airport' ? 'Sân bay' : 'Điểm cực';
  let s = bg(PAPER) + image(wide(node.id), -BL, 13.6, W + 2 * BL, 25.4, wideSize(node.id)) + deedHead(color, `${kind} · ${REGION_NAME[node.region]}`, node.type === 'airport' ? shortName(node) : node.name.replace(/^Điểm /, ''));
  s += rect(-BL, 38.7, W + 2 * BL, 0.6, { fill: color }) + pill(M, 41, W - 2 * M, 'Giá mua', `${node.price} ${unit}`, deep);
  TABLE[node.type]().forEach(([a, b], i) => { const y = 54 + i * 5.6; s += text(a, M, y, { size: pt(7.2), weight: 500 }) + text(b, W - M, y, { size: pt(7.6), weight: 800, fill: deep, anchor: 'end' }) + line(M, y + 1.8, W - M, y + 1.8, mix(PAPER, color, 0.4), 0.2); });
  return s + flow([{ t: TABLE_NOTE[node.type] }], M, 74.5, W - 2 * M, 10.5, { max: pt(6.4), min: pt(5.6) }).svg;
}

function specialBack(node, issues) {
  const color = REGION_COLOR[node.region] || GOLD;
  const f = facts.dac_biet[node.id];
  const known = f?.dung_duoc || [];
  const paras = known.map((t) => ({ t, gap: 1.2 }));
  if (node.type === 'airport') {
    paras.push({ t: 'Cách bay', w: 700, fill: darken(color), gap: 0.15 }, { t: `Đứng ở sân bay đã có chủ: chọn một sân bay khác để bay tới. Giá vé là số ô bay qua nhân ${eco.airportFarePerTile} ${unit}, làm tròn tới 10, ít nhất ${eco.airportMinFare} ${unit}, trả cho chủ sân bay.`, gap: 1 }, { t: 'Giữ cả hai đầu tuyến thì bay miễn phí.', gap: 1 }, { t: 'Bay qua Khởi Hành không nhận lương.', gap: 1 });
  } else paras.push({ t: 'Bốn điểm cực trên đất liền của nước ta: Lũng Cú (Bắc), Mũi Cà Mau (Nam), A Pa Chải (Tây), Mũi Đôi (Đông).', gap: 1 });
  const fl = flow(paras, M, 17, W - 2 * M, H - 21, { max: pt(8) });
  if (fl.overflow) issues.push(`Mặt sau thẻ ${node.id} tràn chữ`);
  return bg(mix(PAPER, color, 0.1)) + deedHead(color, 'Bạn có biết?', node.type === 'airport' ? shortName(node) : node.name.replace(/^Điểm /, '')) + fl.svg + `<g opacity="0.16">${drumFace(W / 2, 73, 24, { line: darken(color) })}</g>`;
}

const DECK = {
  chance: { name: 'HÀNH TRÌNH', color: '#A32A22', deep: '#5E1310', emblem: 'backpack' },
  chest: { name: 'LỄ HỘI', color: '#0F7487', deep: '#06404C', emblem: 'lantern' },
  item: { name: 'VẬT PHẨM', color: '#6E4A1E', deep: '#3F290E', emblem: 'backpack' }
};

function emblem(kind, cx, cy, r) {
  if (kind === 'backpack') return `<g stroke="#FFFDF5" stroke-width="${n(r * 0.1)}" stroke-linejoin="round" stroke-linecap="round"><path d="M${n(cx - r * 0.22)} ${n(cy - r * 0.45)}a${n(r * 0.22)} ${n(r * 0.22)} 0 0 1 ${n(r * 0.44)} 0" fill="none"/><rect x="${n(cx - r * 0.52)}" y="${n(cy - r * 0.45)}" width="${n(r * 1.04)}" height="${n(r * 1.18)}" rx="${n(r * 0.22)}" fill="#FDE68A"/><path d="M${n(cx - r * 0.5)} ${n(cy - r * 0.02)}q${n(r * 0.5)} ${n(r * 0.14)} ${n(r)} 0" fill="none"/><rect x="${n(cx - r * 0.3)}" y="${n(cy + r * 0.14)}" width="${n(r * 0.6)}" height="${n(r * 0.36)}" fill="#B91C1C"/></g>`;
  return `<g stroke-linecap="round"><path d="M${n(cx)} ${n(cy - r * 0.85)}V${n(cy - r * 0.5)}" stroke="#FEF3C7" stroke-width="${n(r * 0.08)}"/><ellipse cx="${n(cx)}" cy="${n(cy)}" rx="${n(r * 0.54)}" ry="${n(r * 0.5)}" fill="#FDE68A" stroke="#FFFDF5" stroke-width="${n(r * 0.08)}"/><g fill="none" stroke="#0E7490" stroke-width="${n(r * 0.055)}"><ellipse cx="${n(cx)}" cy="${n(cy)}" rx="${n(r * 0.25)}" ry="${n(r * 0.48)}"/><path d="M${n(cx)} ${n(cy - r * 0.48)}v${n(r * 0.96)}"/></g><rect x="${n(cx - r * 0.24)}" y="${n(cy - r * 0.6)}" width="${n(r * 0.48)}" height="${n(r * 0.12)}" fill="#F59E0B"/><rect x="${n(cx - r * 0.2)}" y="${n(cy + r * 0.48)}" width="${n(r * 0.4)}" height="${n(r * 0.11)}" fill="#F59E0B"/><path d="M${n(cx - r * 0.12)} ${n(cy + r * 0.62)}v${n(r * 0.26)}M${n(cx)} ${n(cy + r * 0.62)}v${n(r * 0.26)}M${n(cx + r * 0.12)} ${n(cy + r * 0.62)}v${n(r * 0.26)}" stroke="#FDE68A" stroke-width="${n(r * 0.06)}"/></g>`;
}

function deckBack(kind) {
  const d = DECK[kind];
  const cy = H * 0.43;
  let s = bg(d.deep) + rect(2.4, 2.4, W - 4.8, H - 4.8, { r: 2.4, stroke: GOLD, sw: 0.7 }) + rect(5, 5, W - 10, H - 10, { r: 1.4, stroke: GOLD, sw: 0.3 });
  s += drumFace(W / 2, cy, 25.4, { fill: d.color, line: GOLD_LIGHT, opacity: 0.95 }) + circle(W / 2, cy, 12.2, { fill: d.deep, stroke: GOLD, sw: 0.7 }) + emblem(d.emblem, W / 2, cy, 8.6);
  s += rect(9, H * 0.79 - 5, W - 18, 10, { fill: d.deep, r: 2, stroke: GOLD, sw: 0.5 }) + text(d.name, W / 2, H * 0.79 + 2.1, { size: fit(d.name, { max: 6, min: 4, weight: 800, maxW: W - 23 }).size, weight: 800, fill: '#FFF3CF', anchor: 'middle' });
  return s;
}

/** Một dòng tóm tắt tác dụng của thẻ, đọc từ dữ liệu của máy chủ. */
function effect(c) {
  const m = /[+-]?\d+ Xu/.exec(c.desc);
  const pct = /\d+%/.exec(c.desc);
  const by = {
    grant_held_card: 'Giữ thẻ, dùng sau',
    jump_to_go_with_card: `Về Khởi Hành, +${eco.passGoSalary} ${unit}`,
    go_to_jail: 'Về Bến Phà Chờ Gió',
    claim_festival_pot_share: `Nhận ${pct?.[0] || ''} quỹ`,
    jump_to_node: 'Đi thẳng tới đích',
    move_relative: /lùi/i.test(c.desc) ? `Lùi ${/(\d+) bước/.exec(c.desc)?.[1]} bước` : 'Di chuyển',
    collect_from_each: `Mỗi đối thủ góp ${m?.[0].replace('+', '')}`,
    pay_each_player: `Trả mỗi đối thủ ${m?.[0]}`,
    repair_per_landmark: 'Nộp theo số địa danh',
    pay_per_province_to_pot: `Nộp ${m?.[0]} mỗi tỉnh`,
    bonus_per_upgraded_province: `Nhận ${m?.[0]} mỗi tỉnh Bậc 2+`,
    pay_to_pot: `Nộp ${m?.[0]} vào quỹ`
  };
  return by[c.action] || (m ? `Nhận ${m[0].replace('+', '')}` : '');
}

function drawCard(kind, c, i, issues) {
  const d = DECK[kind];
  const target = kind !== 'item' && c.action === 'jump_to_node' && board.nodes.find((q) => q.id === (c.targetNodeId));
  const pics = board.nodes.filter((q) => q.type === kind).map((q) => q.id);
  let s = bg(PAPER) + `<rect x="${-BL}" y="${-BL}" width="${n(W + 2 * BL)}" height="${n(9 + BL)}" fill="${d.color}"/>` + text(kind === 'item' ? 'THẺ VẬT PHẨM' : `THẺ ${d.name}`, M, 6, { size: pt(8), weight: 800, fill: PAPER }) + text(String(i + 1), W - M, 6, { size: pt(8), weight: 700, fill: GOLD_LIGHT, anchor: 'end' });
  let y = 9;
  if (kind === 'item') { s += rect(-BL, 9, W + 2 * BL, 25, { fill: d.deep }) + drumFace(W / 2, 21.5, 24, { line: GOLD, opacity: 0.35 }).replace('<g ', '<g clip-path="url(#band)" ') + circle(W / 2, 21.5, 10.4, { fill: d.color, stroke: GOLD, sw: 0.6 }) + emblem(d.emblem, W / 2, 21.3, 7.6); y = 34; } else { const pic = target ? target.id : pics[i % pics.length]; s += image(wide(pic), -BL, 9, W + 2 * BL, 29, wideSize(pic)); y = 38; }
  s += rect(-BL, y, W + 2 * BL, 0.6, { fill: GOLD });
  const f = fit(c.title || c.name, { max: pt(12), min: pt(8), weight: 800, maxW: W - 2 * M, maxLines: 3 });
  s += lines(f.lines, M, y + 2.6 + f.size, f.size * 1.18, { size: f.size, weight: 800 });
  const top = y + 2.6 + f.lines.length * f.size * 1.18 + 1.4;
  const bottom = kind === 'item' ? H - 6 : H - 14;
  const fl = flow([{ t: c.desc }], M, top, W - 2 * M, bottom - top, { max: pt(8.6), min: pt(6.4), lead: 1.38 });
  if (fl.overflow || f.overflow) issues.push(`Thẻ ${c.id} tràn chữ`);
  s += fl.svg;
  if (kind !== 'item') { const e = effect(c); s += rect(M, H - 12.4, W - 2 * M, 8.2, { fill: darken(d.color), r: 1.8 }) + text(e, W / 2, H - 6.9, { size: fit(e, { max: pt(9.6), min: pt(6.6), weight: 800, maxW: W - 2 * M - 4 }).size, weight: 800, fill: PAPER, anchor: 'middle' }); }
  return s;
}

function refFront() {
  const paras = [
    { t: 'Một lượt chơi', w: 800, k: 1.25, fill: LACQUER, gap: 0.5 },
    { t: '1. Quay trống hoặc vòng quay giấy, đi đúng số bước theo chiều kim đồng hồ.' },
    { t: '2. Ô chưa có chủ: mua theo giá ghi trên ô, nếu không thì đem đấu giá.' },
    { t: '3. Ô đã có chủ: trả tiền theo thẻ sở hữu của chủ ô.' },
    { t: '4. Ô của bạn: xây tiếp bậc địa danh kế tiếp, tối đa ba bậc.' },
    { t: `5. Qua Khởi Hành nhận ${eco.passGoSalary} ${unit}.`, gap: 1.6 },
    { t: 'Bến Phà Chờ Gió', w: 800, k: 1.1, fill: LACQUER, gap: 0.4 },
    { t: `Rời bến khi quay vào múi ${board.meta.dice.segments[board.meta.dice.jailBreakSlot]} có sao, trả ${eco.jailBailFee} ${unit} hoặc dùng Vé Ưu Tiên. Chờ tối đa ${eco.maxJailTurns} lượt.`, gap: 1.6 },
    { t: 'Thắng ngay khi có', w: 800, k: 1.1, fill: LACQUER, gap: 0.4 },
    { t: `${eco.wondersToWin} Kỳ quan bậc 3, hoặc ${eco.clustersToWin} cụm đủ tỉnh, hoặc cả ${eco.extremePointsToWin} điểm cực.` }
  ];
  return bg(PAPER) + rect(2, 2, W - 4, H - 4, { r: 2.4, stroke: GOLD, sw: 0.6 }) + flow(paras, M + 1, 5, W - 2 * M - 2, H - 10, { max: pt(7.4), min: pt(6) }).svg;
}
function refBack(credits) {
  return bg(PAPER) + rect(2, 2, W - 4, H - 4, { r: 2.4, stroke: GOLD, sw: 0.6 }) + qr(siteUrl, W / 2 - 13, 6, 26, INK) + text(brand.arName, W / 2, 37, { size: pt(8), weight: 800, anchor: 'middle', fill: LACQUER })
    + flow([{ t: `${brand.ideaCredit}. ${credits}` }], M + 0.5, 39, W - 2 * M - 1, H - 43.5, { max: pt(5), min: pt(3.6), lead: 1.25 }).svg;
}
function blankFront(kind) {
  const d = DECK[kind];
  let s = bg(PAPER) + `<rect x="${-BL}" y="${-BL}" width="${n(W + 2 * BL)}" height="${n(9 + BL)}" fill="${d.color}"/>` + text(`THẺ ${d.name} TỰ VIẾT`, M, 6, { size: pt(8), weight: 800, fill: PAPER });
  s += rect(M, 12.5, W - 2 * M, 25, { r: 1.6, stroke: MUTED, sw: 0.25, extra: 'stroke-dasharray="1.4 1"' }) + text('Vẽ hình ở đây', W / 2, 25.8, { size: pt(6.4), weight: 500, fill: MUTED, anchor: 'middle' });
  s += text('Tên thẻ', M, 43.5, { size: pt(6.4), weight: 600, fill: MUTED });
  for (let y = 49; y <= 74; y += 6.2) s += line(M, y, W - M, y, MUTED, 0.2);
  return s + rect(M, H - 12.4, W - 2 * M, 8.2, { r: 1.8, stroke: d.color, sw: 0.5 }) + text('Tác dụng:', M + 2, H - 7.2, { size: pt(6.4), weight: 600, fill: MUTED });
}

/** Danh sách mọi thẻ của một bộ, mỗi phần tử có mặt trước và mặt sau. */
export function cardList(credits, issues) {
  const nodes = [...board.nodes].sort((a, b) => a.boardIndex - b.boardIndex);
  const list = [];
  for (const c of clusterIds) for (const x of nodes.filter((q) => q.cluster === c)) list.push({ id: x.id, front: provinceFront(x, issues), back: provinceBack(x, issues) });
  for (const t of ['airport', 'extreme_point']) for (const x of nodes.filter((q) => q.type === t)) list.push({ id: x.id, front: specialFront(x), back: specialBack(x, issues) });
  for (const k of ['chance', 'chest']) journey[k].forEach((c, i) => list.push({ id: c.id, front: drawCard(k, c, i, issues), back: deckBack(k) }));
  for (const copy of [1, 2]) journey.journeyItems.forEach((c, i) => list.push({ id: `${c.id}_${copy}`, front: drawCard('item', c, i, issues), back: deckBack('item') }));
  for (let i = 0; i < 4; i++) list.push({ id: `tom_tat_${i}`, front: refFront(), back: refBack(credits) });
  for (let i = 0; list.length % 18 || i < 2; i++) { const k = i % 2 ? 'chest' : 'chance'; list.push({ id: `tu_viet_${i}`, front: blankFront(k), back: deckBack(k) }); }
  return list;
}

export function cardSheets(size, credits) {
  const sheet = spec.sheets[size];
  const w = sheet.heightMm;
  const h = sheet.widthMm;
  const g = spec.card.gapMm;
  const cols = Math.floor((w - 20 + g) / (W + g));
  const rows = Math.floor((h - 20 + g) / (H + g));
  const per = cols * rows;
  const issues = [];
  const list = cardList(credits, issues);
  const x0 = (w - cols * (W + g) + g) / 2;
  const y0 = (h - rows * (H + g) + g) / 2;
  const defs = `<clipPath id="band"><rect x="${-BL}" y="9" width="${W + 2 * BL}" height="25"/></clipPath><clipPath id="cell"><rect x="${-BL}" y="${-BL}" width="${W + 2 * BL}" height="${H + 2 * BL}"/></clipPath>`;
  const pages = [];
  const total = Math.ceil(list.length / per);
  for (let p = 0; p < total; p++) {
    const part = list.slice(p * per, (p + 1) * per);
    for (const back of [false, true]) {
      let s = defs;
      part.forEach((c, i) => {
        const col = i % cols;
        const x = x0 + (back ? cols - 1 - col : col) * (W + g);
        const y = y0 + Math.floor(i / cols) * (H + g);
        s += `<g transform="translate(${n(x)} ${n(y)})" clip-path="url(#cell)">${back ? c.back : c.front}</g>`;
      });
      // Dấu xén ở bốn mép tờ, cắt một nhát hết hàng
      const [gw, gh] = [cols * (W + g) - g, rows * (H + g) - g];
      for (let c = 0; c < cols; c++) for (const x of [x0 + c * (W + g), x0 + c * (W + g) + W]) s += line(x, y0 - 7, x, y0 - 2.4, '#000', 0.15) + line(x, y0 + gh + 2.4, x, y0 + gh + 7, '#000', 0.15);
      for (let r = 0; r < rows; r++) for (const y of [y0 + r * (H + g), y0 + r * (H + g) + H]) s += line(x0 - 7, y, x0 - 2.4, y, '#000', 0.15) + line(x0 + gw + 2.4, y, x0 + gw + 7, y, '#000', 0.15);
      s += text(`${brand.arName} · Thẻ ${spec.printVersion} · tờ ${p + 1}/${total}, mặt ${back ? 'sau' : 'trước'} · in hai mặt, lật theo cạnh ngắn · thẻ ${W} × ${H} mm`, x0 + 1.5, 4.6, { size: 2.6, weight: 500, fill: MUTED });
      pages.push(s);
    }
  }
  return { pages, w, h, issues, count: list.length, per };
}
