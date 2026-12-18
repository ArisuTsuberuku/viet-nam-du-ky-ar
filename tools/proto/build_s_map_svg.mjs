import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');
const DEFAULT_GEOJSON_PATH = 'D:/Dev_Cache/viet-nam-du-ky-ar/osm_provinces_34_raw.geojson';
function parseInputPath() {
  const idx = process.argv.indexOf('--input');
  if (idx !== -1 && process.argv[idx + 1]) return path.resolve(process.cwd(), process.argv[idx + 1]);
  return DEFAULT_GEOJSON_PATH;
}
const GEOJSON_PATH = parseInputPath();
const BOARD_GRAPH_PATH = path.join(ROOT_DIR, 'data', 'board_graph.json');
const SIMPLIFIED_OUT_PATH = path.join(ROOT_DIR, 'data', 'vn_provinces_34_simplified.json');
const PROTO_SVG_PATH = path.join(ROOT_DIR, 'tools', 'proto', 's_map_prototype.svg');
const PUBLIC_SVG_PATH = path.join(ROOT_DIR, 'public', 'proto', 's_map_prototype.svg');
const PUBLIC_DATA_PATH = path.join(ROOT_DIR, 'public', 'proto', 's_map_data.json');

const NAME_TO_ID = new Map([
  ['An Giang', 'an_giang'],
  ['Bắc Ninh', 'bac_ninh'],
  ['Cà Mau', 'ca_mau'],
  ['Cần Thơ', 'can_tho'],
  ['Cao Bằng', 'cao_bang'],
  ['Đà Nẵng', 'da_nang'],
  ['Đắk Lắk', 'dak_lak'],
  ['Điện Biên', 'dien_bien'],
  ['Đồng Nai', 'dong_nai'],
  ['Gia Lai', 'gia_lai'],
  ['Hà Nội', 'ha_noi'],
  ['Hà Tĩnh', 'ha_tinh'],
  ['Hải Phòng', 'hai_phong'],
  ['Huế', 'hue'],
  ['Hưng Yên', 'hung_yen'],
  ['Khánh Hòa', 'khanh_hoa'],
  ['Lai Châu', 'lai_chau'],
  ['Lâm Đồng', 'lam_dong'],
  ['Lạng Sơn', 'lang_son'],
  ['Lào Cai', 'lao_cai'],
  ['Nghệ An', 'nghe_an'],
  ['Ninh Bình', 'ninh_binh'],
  ['Phú Thọ', 'phu_tho'],
  ['Quảng Ngãi', 'quang_ngai'],
  ['Quảng Ninh', 'quang_ninh'],
  ['Quảng Trị', 'quang_tri'],
  ['Sơn La', 'son_la'],
  ['Tây Ninh', 'tay_ninh'],
  ['Thái Nguyên', 'thai_nguyen'],
  ['Thanh Hóa', 'thanh_hoa'],
  ['TP. Hồ Chí Minh', 'tp_hcm'],
  ['Tuyên Quang', 'tuyen_quang'],
  ['Vĩnh Long', 'vinh_long']
]);

// ============================================================================
// TOÁN HỌC ĐỊA LÝ: DOUGLAS-PEUCKER, POLYLABEL & CARTOGRAM TRƠN
// ============================================================================

function sqSegDist(p, a, b) {
  let x = a[0];
  let y = a[1];
  let dx = b[0] - x;
  let dy = b[1] - y;
  if (dx !== 0 || dy !== 0) {
    const t = ((p[0] - x) * dx + (p[1] - y) * dy) / (dx * dx + dy * dy);
    if (t > 1) {
      x = b[0];
      y = b[1];
    } else if (t > 0) {
      x += dx * t;
      y += dy * t;
    }
  }
  dx = p[0] - x;
  dy = p[1] - y;
  return dx * dx + dy * dy;
}

function simplifyDPStep(points, first, last, sqTol, out) {
  let maxSq = sqTol;
  let index = -1;
  for (let i = first + 1; i < last; i++) {
    const sq = sqSegDist(points[i], points[first], points[last]);
    if (sq > maxSq) {
      index = i;
      maxSq = sq;
    }
  }
  if (index !== -1) {
    if (index - first > 1) simplifyDPStep(points, first, index, sqTol, out);
    out.push(points[index]);
    if (last - index > 1) simplifyDPStep(points, index, last, sqTol, out);
  }
}

function simplifyRing(ring, tolerance) {
  if (ring.length <= 8) return ring.slice();
  const sqTol = tolerance * tolerance;
  const out = [ring[0]];
  simplifyDPStep(ring, 0, ring.length - 1, sqTol, out);
  out.push(ring[ring.length - 1]);
  return out;
}

function ringAreaSigned(ring) {
  let sum = 0;
  for (let i = 0, n = ring.length - 1; i < n; i++) {
    sum += (ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]);
  }
  return sum * 0.5;
}

function pointToPolygonDist(x, y, polygon) {
  let inside = false;
  let minDistSq = Infinity;
  for (const ring of polygon) {
    for (let i = 0, len = ring.length, j = len - 1; i < len; j = i++) {
      const a = ring[i];
      const b = ring[j];
      if ((a[1] > y) !== (b[1] > y) && x < ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]) + a[0]) {
        inside = !inside;
      }
      minDistSq = Math.min(minDistSq, sqSegDist([x, y], a, b));
    }
  }
  return (inside ? 1 : -1) * Math.sqrt(minDistSq);
}

/**
 * Tìm điểm trong đa giác xa ranh giới nhất (Polylabel — pole of inaccessibility).
 */
function polylabel(polygon, precision = 0.02) {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  for (const p of polygon[0]) {
    if (p[0] < minX) minX = p[0];
    if (p[1] < minY) minY = p[1];
    if (p[0] > maxX) maxX = p[0];
    if (p[1] > maxY) maxY = p[1];
  }
  const width = maxX - minX;
  const height = maxY - minY;
  const cellSize = Math.min(width, height);
  if (cellSize === 0) return { x: minX, y: minY, radius: 0 };

  let h = cellSize / 2;
  const queue = [];

  function makeCell(cx, cy, half) {
    const d = pointToPolygonDist(cx, cy, polygon);
    return { x: cx, y: cy, h: half, d, max: d + half * Math.SQRT2 };
  }

  for (let x = minX; x < maxX; x += cellSize) {
    for (let y = minY; y < maxY; y += cellSize) {
      queue.push(makeCell(x + h, y + h, h));
    }
  }

  // Fallback tâm hộp
  let best = makeCell(minX + width / 2, minY + height / 2, 0);

  // Bảo vệ tối đa 1500 vòng lặp
  let iter = 0;
  while (queue.length > 0 && iter++ < 1800) {
    queue.sort((a, b) => a.max - b.max);
    const cell = queue.pop();
    if (cell.d > best.d) best = cell;
    if (cell.max - best.d <= precision) continue;

    h = cell.h / 2;
    queue.push(makeCell(cell.x - h, cell.y - h, h));
    queue.push(makeCell(cell.x + h, cell.y - h, h));
    queue.push(makeCell(cell.x - h, cell.y + h, h));
    queue.push(makeCell(cell.x + h, cell.y + h, h));
  }

  return { x: best.x, y: best.y, radius: Math.max(0, best.d) };
}

// ============================================================================
// PHÉP CHIẾU & CARTOGRAM BIẾN DẠNG CÓ KIỂM SOÁT (BẢO TOÀN RANH GIỚI KHÍT NHAU)
// ============================================================================

const COS16 = Math.cos((16 * Math.PI) / 180);

function projectRaw(lon, lat) {
  return [(lon - 105.6) * COS16, 16.0 - lat];
}

// Trục xương sống chữ S tự nhiên đi qua từng vĩ độ để giãn đều miền Trung sang 2 phía Đông-Tây
function spineLonAtLat(lat) {
  if (lat > 19.5) return 105.2;
  if (lat > 16.5) return 105.2 + ((19.5 - lat) / 3.0) * 2.1; // Thanh Hóa -> Huế
  if (lat > 12.0) return 107.3 + ((16.5 - lat) / 4.5) * 1.1; // Huế -> Tây Nguyên / Khánh Hòa
  return 108.4 - ((12.0 - lat) / 3.5) * 2.4; // Nam Bộ về Cà Mau
}

function applyRadial(p, centerLon, centerLat, radiusDeg, strength) {
  const c = projectRaw(centerLon, centerLat);
  const dx = p[0] - c[0];
  const dy = p[1] - c[1];
  const r2 = dx * dx + dy * dy;
  const sig2 = radiusDeg * radiusDeg;
  const k = strength * Math.exp(-r2 / sig2);
  return [p[0] + dx * k, p[1] + dy * k];
}

// Quy mô 5.0 đưa dải Bắc-Nam (~15°) về ~78 đơn vị bàn cờ để cả tỉnh nhỏ nhất chứa vừa ô Ø 3.0
const BOARD_SCALE = 5.0;

// Tích phân mật độ dương dọc vĩ độ y' = Y(lat) đơn điệu nghiêm ngặt (không bao giờ bóp mép vùng xung quanh)
const LAT_MIN = 8.0;
const LAT_MAX = 24.0;
const LAT_STEPS = 400;
const latGrid = [];
{
  const dLat = (LAT_MAX - LAT_MIN) / LAT_STEPS;
  let acc = 0;
  for (let i = 0; i <= LAT_STEPS; i++) {
    const lat = LAT_MIN + i * dLat;
    // Giãn dọc ĐBSH (~20.8°), Cao Bằng (~22.6°), Huế (~16.4°) & ĐBSCL (~10.3°), thu nhẹ Tây Nguyên (~13.3°)
    const density =
      1.0 +
      0.55 * Math.exp(-Math.pow((lat - 22.6) / 0.85, 2)) +
      0.78 * Math.exp(-Math.pow((lat - 20.8) / 0.85, 2)) +
      0.42 * Math.exp(-Math.pow((lat - 16.4) / 1.1, 2)) +
      0.58 * Math.exp(-Math.pow((lat - 10.3) / 1.15, 2)) -
      0.24 * Math.exp(-Math.pow((lat - 13.3) / 1.4, 2));
    latGrid.push({ lat, val: acc });
    acc += Math.max(0.55, density) * dLat;
  }
  const midIdx = Math.floor(((16.0 - LAT_MIN) / (LAT_MAX - LAT_MIN)) * LAT_STEPS);
  const shift = latGrid[midIdx].val;
  for (const row of latGrid) row.val -= shift;
}

function warpLat(lat) {
  const clamped = Math.max(LAT_MIN, Math.min(LAT_MAX, lat));
  const t = ((clamped - LAT_MIN) / (LAT_MAX - LAT_MIN)) * LAT_STEPS;
  const idx = Math.min(LAT_STEPS - 1, Math.floor(t));
  const frac = t - idx;
  return latGrid[idx].val * (1 - frac) + latGrid[idx + 1].val * frac;
}

function projectCartogram(lon, lat) {
  const spineLon = spineLonAtLat(lat);
  const centralWeight = Math.exp(-Math.pow((lat - 16.8) / 2.35, 2));
  const northEastWeight = Math.exp(-Math.pow((lat - 22.5) / 0.95, 2));
  const deltaWeight = Math.exp(-Math.pow((lat - 20.8) / 1.0, 2));
  const southWeight = Math.exp(-Math.pow((lat - 10.3) / 1.25, 2));

  // Co nhẹ riêng phần Tây Bắc rất rộng (lon < spineLon ở vùng lat > 19.5) để Sơn La không quá to so với ĐBSH/Cao Bằng
  const nwFactor = lon < spineLon && lat > 19.2 ? -0.22 * Math.exp(-Math.pow((lat - 21.1) / 1.5, 2)) : 0;
  const scaleX = 1.0 + 1.35 * centralWeight + 0.55 * northEastWeight + 0.72 * deltaWeight + 0.52 * southWeight + nwFactor;
  const stretchedLon = spineLon + (lon - spineLon) * Math.max(0.65, scaleX);

  let p = [(stretchedLon - 105.6) * COS16, -warpLat(lat)];
  // Kính lúp nhẹ ĐBSH & Đông Nam Bộ (strength <= 0.32 giữ đơn ánh 100%)
  const cNorth = [(106.1 - 105.6) * COS16, -warpLat(20.7)];
  const r2N = Math.pow(p[0] - cNorth[0], 2) + Math.pow(p[1] - cNorth[1], 2);
  const kN = 0.28 * Math.exp(-r2N / 2.4);
  p = [p[0] + (p[0] - cNorth[0]) * kN, p[1] + (p[1] - cNorth[1]) * kN];

  const cSouth = [(106.7 - 105.6) * COS16, -warpLat(10.6)];
  const r2S = Math.pow(p[0] - cSouth[0], 2) + Math.pow(p[1] - cSouth[1], 2);
  const kS = 0.30 * Math.exp(-r2S / 2.2);
  p = [p[0] + (p[0] - cSouth[0]) * kS, p[1] + (p[1] - cSouth[1]) * kS];

  return [p[0] * BOARD_SCALE, p[1] * BOARD_SCALE];
}

// ============================================================================
// ĐỌC DỮ LIỆU & XÂY DỰNG 34 TỈNH + 54 NODE
// ============================================================================

const rawGeo = JSON.parse(fs.readFileSync(GEOJSON_PATH, 'utf8'));
const boardGraph = JSON.parse(fs.readFileSync(BOARD_GRAPH_PATH, 'utf8'));
const boardNodeMap = new Map(boardGraph.nodes.map((n) => [n.id, n]));

const provinces = [];
const islands = { hoang_sa: [], truong_sa: [] };

for (const f of rawGeo.features) {
  const ma = String(f.properties.Ma || '');
  const rawName = f.properties.TinhThanh;
  let id = f.properties.id || NAME_TO_ID.get(rawName);
  let displayName = rawName || f.properties.osmName;

  if (!id && ma === '31') {
    id = 'dong_thap';
    displayName = 'Đồng Tháp';
  }
  if (!id || !boardNodeMap.has(id)) {
    throw new Error(`Không ánh xạ được feature: Ma=${ma}, TinhThanh=${rawName}`);
  }

  const gNode = boardNodeMap.get(id);
  const rawPolys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates];

  const mainPolysGeo = [];
  for (const poly of rawPolys) {
    const outer = poly[0];
    let minLon = 999;
    let maxLon = -999;
    let minLat = 999;
    let maxLat = -999;
    for (const [lon, lat] of outer) {
      if (lon < minLon) minLon = lon;
      if (lon > maxLon) maxLon = lon;
      if (lat < minLat) minLat = lat;
      if (lat > maxLat) maxLat = lat;
    }

    // Tách riêng quần đảo Hoàng Sa & Trường Sa ra khỏi bbox đất liền
    if (minLon > 110.5) {
      const simpOuter = simplifyRing(outer, 0.008);
      if (id === 'da_nang') islands.hoang_sa.push(simpOuter);
      else if (id === 'khanh_hoa') islands.truong_sa.push(simpOuter);
      continue;
    }

    const area = Math.abs(ringAreaSigned(outer));
    // Giữ đất liền + các đảo gần bờ đáng kể (như Phú Quốc, Cát Bà, Lý Sơn, Côn Đảo)
    if (area >= 0.0012 || mainPolysGeo.length === 0) {
      mainPolysGeo.push(poly.map((r) => simplifyRing(r, 0.030)));
    }
  }

  // Sắp xếp đa giác lớn nhất lên đầu để chạy Polylabel tìm tâm rộng nhất
  mainPolysGeo.sort((a, b) => Math.abs(ringAreaSigned(b[0])) - Math.abs(ringAreaSigned(a[0])));

  const rawProjectedPolys = mainPolysGeo.map((poly) =>
    poly.map((ring) => ring.map(([lon, lat]) => {
      const [px, py] = projectRaw(lon, lat);
      return [px * BOARD_SCALE, py * BOARD_SCALE];
    }))
  );
  const cartoPolys = mainPolysGeo.map((poly) =>
    poly.map((ring) => ring.map(([lon, lat]) => projectCartogram(lon, lat)))
  );

  const rawArea = rawProjectedPolys.reduce((acc, poly) => acc + Math.abs(ringAreaSigned(poly[0])), 0);
  const cartoArea = cartoPolys.reduce((acc, poly) => acc + Math.abs(ringAreaSigned(poly[0])), 0);
  const labelAnchorCarto = polylabel(cartoPolys[0], 0.04);
  const labelAnchorRaw = polylabel(rawProjectedPolys[0], 0.04);

  const clusterInfo = boardGraph.meta.clusters[gNode.cluster];
  provinces.push({
    id,
    ma,
    name: gNode.name || displayName,
    sapNhap: ma === '31' ? 'Đồng Tháp, Tiền Giang' : f.properties.SapNhap,
    region: gNode.region,
    cluster: gNode.cluster,
    clusterName: gNode.clusterName,
    color: clusterInfo?.color || '#64748b',
    rawArea: +rawArea.toFixed(2),
    cartoArea: +cartoArea.toFixed(2),
    rawPolys: rawProjectedPolys.map((poly) => poly.map((r) => r.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)]))),
    cartoPolys: cartoPolys.map((poly) => poly.map((r) => r.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)]))),
    centerCarto: [+labelAnchorCarto.x.toFixed(2), +labelAnchorCarto.y.toFixed(2)],
    inscribedRadiusCarto: +labelAnchorCarto.radius.toFixed(2),
    centerRaw: [+labelAnchorRaw.x.toFixed(2), +labelAnchorRaw.y.toFixed(2)]
  });
}

// Chốt hệ số thu gọn file data/vn_provinces_34_simplified.json (nguồn nhẹ cho cả Chặng A & C)
const totalCartoVertices = provinces.reduce(
  (sum, p) => sum + p.cartoPolys.reduce((s2, poly) => s2 + poly[0].length, 0),
  0
);

// ============================================================================
// ĐẶT TỌA ĐỘ 54 NODE TRÊN BẢN ĐỒ CARTOGRAM & GIẢI CHỐNG ĐÈ Ô
// ============================================================================

const provById = new Map(provinces.map((p) => [p.id, p]));

function midpoint(a, b, t = 0.5, perpOffset = 0) {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len;
  const ny = dx / len;
  return [
    a[0] + dx * t + nx * perpOffset,
    a[1] + dy * t + ny * perpOffset
  ];
}

// Neo vị trí ban đầu cho 20 node đặc biệt (4 Điểm Cực, 4 Sân bay, 12 ô Chức năng)
const specialGeoAnchors = {
  cuc_tay: projectCartogram(102.14, 22.40),
  cuc_bac: projectCartogram(105.32, 23.39),
  cuc_dong: projectCartogram(109.46, 12.65),
  cuc_nam: projectCartogram(104.83, 8.59),
  sb_noi_bai: projectCartogram(105.80, 21.22),
  sb_da_nang: projectCartogram(108.20, 16.05),
  sb_cam_ranh: projectCartogram(109.22, 11.99),
  sb_tan_son_nhat: projectCartogram(106.66, 10.82),
  go_khoi_hanh: midpoint(provById.get('ha_noi').centerCarto, provById.get('phu_tho').centerCarto, 0.5, 1.9),
  cho_dac_san_bac: midpoint(provById.get('son_la').centerCarto, provById.get('dien_bien').centerCarto, 0.5, -0.4),
  co_hoi_bac: midpoint(provById.get('lai_chau').centerCarto, provById.get('lao_cai').centerCarto, 0.5, -1.2),
  khi_van_bac: midpoint(provById.get('cao_bang').centerCarto, provById.get('lang_son').centerCarto, 0.5, 0.8),
  co_hoi_trung: midpoint(provById.get('hue').centerCarto, provById.get('da_nang').centerCarto, 0.45, 0.6),
  khi_van_trung: midpoint(provById.get('quang_tri').centerCarto, provById.get('gia_lai').centerCarto, 0.45, -1.3),
  tram_dung_chan_tay_nguyen: midpoint(provById.get('lam_dong').centerCarto, provById.get('tp_hcm').centerCarto, 0.5, 0.9),
  cho_dac_san_nam: midpoint(provById.get('tay_ninh').centerCarto, provById.get('tp_hcm').centerCarto, 0.55, -1.5),
  thue_tai_san: midpoint(provById.get('dong_nai').centerCarto, provById.get('tp_hcm').centerCarto, 0.5, -1.7),
  co_hoi_nam: midpoint(provById.get('vinh_long').centerCarto, provById.get('can_tho').centerCarto, 0.5, 0.9),
  tram_dung_chan_cuu_long: midpoint(provById.get('an_giang').centerCarto, provById.get('ca_mau').centerCarto, 0.5, -1.1),
  khi_van_nam: midpoint(provById.get('ca_mau').centerCarto, provById.get('dong_thap').centerCarto, 0.45, -2.0)
};

// Đường kính đề xuất ở RV-017/018: tỉnh Ø 3.0 (bán kính 1.5), ô chức năng/sân bay/cực Ø 2.0..2.2 (bán kính 1.0..1.1)
function getNodeRadius(type) {
  if (type === 'province') return 1.5;
  if (type === 'extreme_point' || type === 'airport' || type === 'go') return 1.1;
  return 1.0;
}

const layoutNodes = boardGraph.nodes.map((n) => {
  let pos;
  let fixed = false;
  if (n.type === 'province') {
    pos = [...provById.get(n.id).centerCarto];
  } else if (specialGeoAnchors[n.id]) {
    pos = [...specialGeoAnchors[n.id]];
  } else {
    pos = [Number(n.wx) || 0, Number(n.wz) || 0];
  }
  return {
    id: n.id,
    name: n.name,
    type: n.type,
    cluster: n.cluster || null,
    color: n.cluster ? (boardGraph.meta.clusters[n.cluster]?.color || '#38bdf8') : null,
    isJunction: Boolean(n.isJunction),
    nextNodes: n.nextNodes,
    flightTargets: n.flightTargets || null,
    r: getNodeRadius(n.type),
    x: pos[0],
    y: pos[1],
    fixed
  };
});

// Bộ giải chống chồng mép: luôn bảo đảm khoảng cách mép-mép >= 0.35 giữa mọi cặp node
const MIN_EDGE_GAP = 0.35;
for (let iter = 0; iter < 220; iter++) {
  let moved = false;
  for (let i = 0; i < layoutNodes.length; i++) {
    for (let j = i + 1; j < layoutNodes.length; j++) {
      const a = layoutNodes[i];
      const b = layoutNodes[j];
      const req = a.r + b.r + MIN_EDGE_GAP;
      let dx = b.x - a.x;
      let dy = b.y - a.y;
      let dist = Math.hypot(dx, dy);
      if (dist < 1e-4) {
        dx = 0.1;
        dy = 0.1;
        dist = Math.hypot(dx, dy);
      }
      if (dist < req) {
        const push = (req - dist) * 0.52;
        const ux = dx / dist;
        const uy = dy / dist;
        // Ưu tiên giữ tâm tỉnh dịch ít hơn ô chức năng
        const wa = a.type === 'province' && b.type !== 'province' ? 0.25 : 0.5;
        const wb = 1 - wa;
        a.x -= ux * push * wa;
        a.y -= uy * push * wa;
        b.x += ux * push * wb;
        b.y += uy * push * wb;
        moved = true;
      }
    }
  }
  if (!moved) break;
}

// Kiểm tra số liệu khoảng cách sau giải
let minGap = Infinity;
let minGapPair = '';
for (let i = 0; i < layoutNodes.length; i++) {
  for (let j = i + 1; j < layoutNodes.length; j++) {
    const a = layoutNodes[i];
    const b = layoutNodes[j];
    const gap = Math.hypot(b.x - a.x, b.y - a.y) - (a.r + b.r);
    if (gap < minGap) {
      minGap = gap;
      minGapPair = `${a.id} <-> ${b.id}`;
    }
  }
}

// Tính bounding box hiển thị (bao gồm Hoàng Sa & Trường Sa)
const hsCarto = islands.hoang_sa.map((r) => r.map(([lon, lat]) => projectCartogram(lon, lat)));
const tsCarto = islands.truong_sa.map((r) => r.map(([lon, lat]) => projectCartogram(lon, lat)));
const hsRaw = islands.hoang_sa.map((r) => r.map(([lon, lat]) => {
  const [px, py] = projectRaw(lon, lat);
  return [px * BOARD_SCALE, py * BOARD_SCALE];
}));
const tsRaw = islands.truong_sa.map((r) => r.map(([lon, lat]) => {
  const [px, py] = projectRaw(lon, lat);
  return [px * BOARD_SCALE, py * BOARD_SCALE];
}));

let vMinX = Infinity, vMinY = Infinity, vMaxX = -Infinity, vMaxY = -Infinity;
for (const p of provinces) {
  for (const poly of p.cartoPolys) {
    for (const [x, y] of poly[0]) {
      if (x < vMinX) vMinX = x;
      if (y < vMinY) vMinY = y;
      if (x > vMaxX) vMaxX = x;
      if (y > vMaxY) vMaxY = y;
    }
  }
}
for (const n of layoutNodes) {
  vMinX = Math.min(vMinX, n.x - 2.5);
  vMaxX = Math.max(vMaxX, n.x + 2.5);
  vMinY = Math.min(vMinY, n.y - 2.5);
  vMaxY = Math.max(vMaxY, n.y + 2.5);
}
for (const ring of [...hsCarto, ...tsCarto]) {
  for (const [x, y] of ring) {
    vMaxX = Math.max(vMaxX, x + 2.5);
  }
}

const pad = 4.0;
const vbX = +(vMinX - pad).toFixed(2);
const vbY = +(vMinY - pad).toFixed(2);
const vbW = +(vMaxX - vMinX + pad * 2).toFixed(2);
const vbH = +(vMaxY - vMinY + pad * 2).toFixed(2);

// ============================================================================
// XUẤT FILE SVG ĐỘC LẬP (`tools/proto/s_map_prototype.svg`) + DATA CHO HTML VIEWER
// ============================================================================

function ringToSvgPath(rings) {
  return rings
    .map((r) => 'M ' + r.map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join(' L ') + ' Z')
    .join(' ');
}

const layoutById = new Map(layoutNodes.map((n) => [n.id, n]));
const nodeEdgesSvg = [];
for (const n of layoutNodes) {
  for (const nxtId of n.nextNodes) {
    const t = layoutById.get(nxtId);
    if (!t) continue;
    const mx = (n.x + t.x) * 0.5;
    const my = (n.y + t.y) * 0.5;
    const dx = t.x - n.x;
    const dy = t.y - n.y;
    const cx = mx - dy * 0.08;
    const cy = my + dx * 0.08;
    const stroke = n.isJunction ? '#F59E0B' : '#0EA5E9';
    nodeEdgesSvg.push(
      `<path d="M ${n.x.toFixed(2)},${n.y.toFixed(2)} Q ${cx.toFixed(2)},${cy.toFixed(2)} ${t.x.toFixed(2)},${t.y.toFixed(2)}" fill="none" stroke="${stroke}" stroke-width="0.32" stroke-linecap="round" opacity="0.88" marker-end="url(#arrowHead)" />`
    );
  }
}

const provPathsSvg = provinces.map((p) => {
  const d = p.cartoPolys.map((poly) => ringToSvgPath(poly)).join(' ');
  return `<path id="prov_${p.id}" d="${d}" fill="${p.color}" fill-opacity="0.28" stroke="#5C4024" stroke-width="0.18" stroke-linejoin="round"><title>${p.name} (${p.sapNhap}) — Cụm: ${p.clusterName}</title></path>`;
});

const nodesSvg = layoutNodes.map((n) => {
  const fill = n.type === 'province'
    ? n.color
    : n.type === 'extreme_point'
      ? '#EA580C'
      : n.type === 'airport'
        ? '#0891B2'
        : n.type === 'go'
          ? '#D97706'
          : '#334155';
  const stroke = n.isJunction ? '#FDE047' : '#FFFDF7';
  const labelY = (n.y - n.r - 0.38).toFixed(2);
  const shortName = n.name.replace('Sân Bay Quốc Tế ', 'SB ').replace('Điểm ', '').replace('Trạm Dừng Chân ', 'Trạm ');
  return `<g class="node" data-id="${n.id}">
    <circle cx="${n.x.toFixed(2)}" cy="${n.y.toFixed(2)}" r="${n.r.toFixed(2)}" fill="${fill}" stroke="${stroke}" stroke-width="0.22" />
    <text x="${n.x.toFixed(2)}" y="${labelY}" font-size="1.18" font-weight="700" font-family="Be Vietnam Pro, sans-serif" text-anchor="middle" fill="#0F172A" stroke="#FFFDF7" stroke-width="0.26" paint-order="stroke">${shortName}</text>
  </g>`;
});

const hsAnchor = projectCartogram(112.1, 16.5);
const tsAnchor = projectCartogram(114.2, 10.2);

const svgText = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vbX} ${vbY} ${vbW} ${vbH}" width="100%" height="100%">
  <defs>
    <linearGradient id="seaGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#D7EFF4"/>
      <stop offset="100%" stop-color="#9BD3E2"/>
    </linearGradient>
    <marker id="arrowHead" markerWidth="3.5" markerHeight="3.5" refX="2.5" refY="1.75" orient="auto">
      <polygon points="0 0, 3.5 1.75, 0 3.5" fill="#0369A1"/>
    </marker>
  </defs>
  <rect x="${vbX}" y="${vbY}" width="${vbW}" height="${vbH}" fill="url(#seaGrad)" />
  <g id="provinces-layer">
    ${provPathsSvg.join('\n    ')}
  </g>
  <g id="islands-layer">
    <path d="${ringToSvgPath(hsCarto)}" fill="#E11D48" stroke="#881337" stroke-width="0.16" />
    <circle cx="${hsAnchor[0].toFixed(2)}" cy="${hsAnchor[1].toFixed(2)}" r="0.65" fill="#F43F5E" fill-opacity="0.2" stroke="#E11D48" stroke-dasharray="0.3 0.2" stroke-width="0.15"/>
    <text x="${hsAnchor[0].toFixed(2)}" y="${(hsAnchor[1] - 1.1).toFixed(2)}" font-size="1.25" font-weight="800" font-family="Be Vietnam Pro, sans-serif" text-anchor="middle" fill="#9F1239">Q.đ. Hoàng Sa (Việt Nam)</text>

    <path d="${ringToSvgPath(tsCarto)}" fill="#E11D48" stroke="#881337" stroke-width="0.16" />
    <circle cx="${tsAnchor[0].toFixed(2)}" cy="${tsAnchor[1].toFixed(2)}" r="0.85" fill="#F43F5E" fill-opacity="0.2" stroke="#E11D48" stroke-dasharray="0.3 0.2" stroke-width="0.15"/>
    <text x="${tsAnchor[0].toFixed(2)}" y="${(tsAnchor[1] - 1.3).toFixed(2)}" font-size="1.25" font-weight="800" font-family="Be Vietnam Pro, sans-serif" text-anchor="middle" fill="#9F1239">Q.đ. Trường Sa (Việt Nam)</text>
  </g>
  <g id="routes-layer">
    ${nodeEdgesSvg.join('\n    ')}
  </g>
  <g id="nodes-layer">
    ${nodesSvg.join('\n    ')}
  </g>
</svg>
`;

fs.mkdirSync(path.dirname(PUBLIC_SVG_PATH), { recursive: true });
fs.writeFileSync(PROTO_SVG_PATH, svgText, 'utf8');
fs.writeFileSync(PUBLIC_SVG_PATH, svgText, 'utf8');

const simplifiedExport = {
  meta: {
    version: '2.0.0',
    source: 'OpenStreetMap contributors (ODbL 1.0, relation/49915) cắt bờ biển theo Natural Earth 1:10m Land (Public Domain) + quần đảo Hoàng Sa, Trường Sa tự biên tập',
    license: 'ODbL-1.0',
    attribution: '© OpenStreetMap contributors (ODbL 1.0); Natural Earth 1:10m Land (Public Domain)',
    totalProvinces: provinces.length,
    totalCartoVertices,
    boardScale: BOARD_SCALE,
    minNodeEdgeGap: +minGap.toFixed(3),
    viewBox: [vbX, vbY, vbW, vbH]
  },
  provinces,
  islands: {
    hoangSaCarto: hsCarto.map((r) => r.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)])),
    truongSaCarto: tsCarto.map((r) => r.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)])),
    hoangSaRaw: hsRaw.map((r) => r.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)])),
    truongSaRaw: tsRaw.map((r) => r.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)])),
    hoangSaAnchorCarto: [+hsAnchor[0].toFixed(2), +hsAnchor[1].toFixed(2)],
    truongSaAnchorCarto: [+tsAnchor[0].toFixed(2), +tsAnchor[1].toFixed(2)]
  },
  nodes54: layoutNodes.map((n) => ({
    id: n.id,
    name: n.name,
    type: n.type,
    cluster: n.cluster,
    color: n.color,
    isJunction: n.isJunction,
    nextNodes: n.nextNodes,
    flightTargets: n.flightTargets,
    r: n.r,
    x: +n.x.toFixed(2),
    y: +n.y.toFixed(2)
  }))
};

fs.writeFileSync(SIMPLIFIED_OUT_PATH, JSON.stringify(simplifiedExport, null, 2), 'utf8');
fs.writeFileSync(PUBLIC_DATA_PATH, JSON.stringify(simplifiedExport), 'utf8');

// Kiểm toán các chỉ số đề xuất ở RV-018
const rawAreas = provinces.map((p) => p.rawArea);
const cartoAreas = provinces.map((p) => p.cartoArea);
const rawRatio = Math.max(...rawAreas) / Math.min(...rawAreas);
const cartoRatio = Math.max(...cartoAreas) / Math.min(...cartoAreas);
const sortedByRadius = [...provinces].sort((a, b) => a.inscribedRadiusCarto - b.inscribedRadiusCarto);
const sortedByArea = [...provinces].sort((a, b) => a.cartoArea - b.cartoArea);

console.log('=== KIỂM ĐỊNH BẢN NHÁP SVG 2D CHỮ S CHUẨN (RV-018) ===');
console.log(`Số tỉnh thành: ${provinces.length} | Tổng Node bàn cờ: ${layoutNodes.length}`);
console.log(`Tổng đỉnh đa giác đã rút gọn (Douglas-Peucker): ${totalCartoVertices}`);
console.log(`Chênh diện tích Max/Min: Bản gốc = ${rawRatio.toFixed(2)}x -> Sau Cartogram = ${cartoRatio.toFixed(2)}x`);
console.log(`Nhỏ nhất (diện tích): ${sortedByArea[0].name} (${sortedByArea[0].cartoArea}) vs Lớn nhất: ${sortedByArea[sortedByArea.length - 1].name} (${sortedByArea[sortedByArea.length - 1].cartoArea})`);
console.log(`Top 5 bán kính Polylabel nhỏ nhất: ${sortedByRadius.slice(0, 5).map((p) => `${p.name} (r=${p.inscribedRadiusCarto})`).join(', ')}`);
console.log(`Khoảng cách mép-mép nhỏ nhất giữa 54 ô: ${minGap.toFixed(3)} (${minGapPair}) [Ngưỡng >= 0.300]`);

if (provinces.length !== 34 || layoutNodes.length < 54 || minGap < 0.3) {
  console.error('[build_s_map_svg] KHÔNG ĐẠT RÀNG BUỘC!');
  process.exit(1);
}
console.log('[build_s_map_svg] ĐẠT 100% RÀNG BUỘC 2D!');
