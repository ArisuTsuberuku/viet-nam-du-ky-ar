import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');

const LEGACY_BOARD_PATH = path.join(ROOT_DIR, 'archive', 'data', 'board.json');
const LANDMARKS_LORE_PATH = path.join(ROOT_DIR, 'data', 'landmarks_lore.json');
const OUTPUT_GRAPH_PATH = path.join(ROOT_DIR, 'data', 'board_graph.json');

const legacyBoard = JSON.parse(fs.readFileSync(LEGACY_BOARD_PATH, 'utf8'));
const landmarksLore = JSON.parse(fs.readFileSync(LANDMARKS_LORE_PATH, 'utf8'));

const legacyByName = new Map();
for (const tile of legacyBoard) {
  if (tile.type === 'property') {
    legacyByName.set(tile.name.trim(), tile);
  }
}

const r5 = (v) => Math.max(5, Math.round(v / 5) * 5);
const r3 = (v) => Math.round(v * 1000) / 1000;

/**
 * Tham số Single Source of Truth cho Sa Bàn 56 Ô & 34 Tỉnh Thành (102 Địa Danh).
 * Quy ước: 1 đơn vị Engine = 1 Xu Đông Sơn.
 */
const META_CONFIG = {
  version: '4.2.0',
  boardMode: 'VN34_56_TABLETOP_DIORAMA',
  totalNodes: 56,
  currency: {
    unit: 'Xu Đông Sơn',
    shortUnit: 'Xu',
    multiplier: 1,
    banknotes: [10, 20, 50, 100, 500]
  },
  dice: {
    mode: 'bronze_drum_v4',
    segments: [12, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, 5, 3],
    doubleSlots: [0, 3],
    jailBreakSlot: 0,
    maxConsecutiveDoublesBeforeJail: 3
  },
  economy: {
    initialMoney: 1500,
    shuffleTurnOrderOnStart: true,
    openingOrderRoll: true,
    passGoSalary: 200,
    jailBailFee: 50,
    maxJailTurns: 3,
    auctionMinIncrement: 10,
    mortgageRatio: 0.5,
    unmortgageInterestRate: 0.1,
    landmarkSellRefundRatio: 0.5,
    remoteUpgradeAllowanceOnGo: 1,
    remoteUpgradeMaxStageOnGo: 1,
    remoteUpgradeOnHubVisit: false,
    hubTransitFee: 0,
    airportFlightEnabledOnlyWhenOwned: true,
    airportFlightGrantsPassGo: false,
    airportFarePerTile: 5,
    airportMinFare: 40,
    airportOwnerDiscountToOther: 0.5,
    airportOwnerFreeToOwned: true,
    airportFlightTicket: 70,
    airportTolls: [0, 25, 50, 100, 200],
    takeoverMultiplier: 1.75,
    weatherCycleRounds: 2,
    coastalSunMultiplier: 1.3,
    coastalStormMultiplier: 0.75,
    highlandCardMaxHand: 4,
    highlandOverflowBonus: 30,
    itemShopOverflowBonus: 30,
    industrialExportBonusPerProvince: 20,
    mekongUpgradeDiscount: 0.2,
    mekongChainBonusPerProvince: 0.2,
    fullClusterRentMultiplier: 1.5,
    parkingRestBonus: 0,
    festivalPotInitial: 100,
    festivalPotPayoutRatio: 1.0,
    extremePointRollMultiplierPerOwned: 10,
    extremePointTolls: [0, 50, 100, 150, 250],
    extremePointPassGoBonus: 25,
    interactiveCardPick: true,
    extremePointScoreWeight: 180,
    heritagePointScoreWeight: 250,
    maxRounds: 24,
    wondersToWin: 5,
    clustersToWin: 2,
    extremePointsToWin: 4
  },
  calendarSeasons: [
    {
      id: 'spring',
      name: 'Mùa Xuân (Tháng 1–3)',
      months: [1, 2, 3],
      weather: 'sunny',
      focusRegion: 'bac',
      focusTrait: 'highland_pass',
      bonusMult: 1.2,
      desc: 'Lễ hội mùa Xuân: các tỉnh miền Bắc & Cao nguyên tăng +20% phí tham quan.'
    },
    {
      id: 'summer',
      name: 'Mùa Hè Biển Đảo (Tháng 4–7)',
      months: [4, 5, 6, 7],
      weather: 'sunny',
      focusTrait: 'coastal_heritage',
      bonusMult: 1.3,
      desc: 'Cao điểm du lịch hè: các tỉnh Biển & Di sản tăng +30% phí tham quan.'
    },
    {
      id: 'autumn',
      name: 'Mùa Thu Mưa Bão (Tháng 8–10)',
      months: [8, 9, 10],
      weather: 'storm',
      focusTrait: 'coastal_heritage',
      bonusMult: 0.75,
      desc: 'Mùa mưa bão: các tỉnh Biển & Di sản giảm -25% phí; Miệt vườn sông nước miễn ảnh hưởng.'
    },
    {
      id: 'winter',
      name: 'Mùa Đông Cao Nguyên (Tháng 11–12)',
      months: [11, 12],
      weather: 'sunny',
      focusTrait: 'highland_pass',
      bonusMult: 1.25,
      desc: 'Mùa săn mây cuối năm: các tỉnh Cao nguyên & Đỉnh đèo tăng +25% phí tham quan.'
    }
  ],
  layoutSpec: {
    gridSize: 15,
    edgeSlotsPerSide: 13,
    courtyardSize: 38.0,
    tileDepth: 6.4,
    outerCabinetSize: 52.8,
    tabletopTopY: 0.0,
    playmatTopY: 0.18,
    seaWellY: 0.55,
    provinceRestY: 0.72,
    drumCenterY: 0.62,
    ringRaise: 1.95,
    tileTopY: 2.45,
    socketFloorY: 2.34,
    innerSocketRatio: 0.28,
    middleTrackRatio: 0.38,
    outerTextRatio: 0.34,
    cornerChamfer: 3.2
  },
  clusters: {
    phu_quoc_dat_mui: { name: 'Đảo Ngọc & Đất Mũi', color: '#8B5CF6', region: 'nam', size: 2 },
    song_tien_song_hau: { name: 'Miệt Vườn Sông Tiền - Hậu', color: '#38BDF8', region: 'nam', size: 3 },
    dong_nam_bo: { name: 'Đầu Tàu Đông Nam Bộ', color: '#EC4899', region: 'nam', size: 3 },
    tay_nguyen: { name: 'Đại Ngàn Tây Nguyên', color: '#3B82F6', region: 'trung', size: 3 },
    tay_bac: { name: 'Vòng Cung Tây Bắc', color: '#10B981', region: 'bac', size: 4 },
    viet_bac: { name: 'Đỉnh Núi Việt Bắc', color: '#059669', region: 'bac', size: 4 },
    dong_bac: { name: 'Biên Ải & Vịnh Hạ Long', color: '#0EA5E9', region: 'bac', size: 3 },
    thu_do_kinh_bac: { name: 'Thủ Đô & Kinh Bắc', color: '#F59E0B', region: 'bac', size: 3 },
    bac_trung_bo: { name: 'Bắc Trung Bộ', color: '#F97316', region: 'trung', size: 3 },
    con_duong_di_san: { name: 'Con Đường Di Sản', color: '#EF4444', region: 'trung', size: 4 },
    nam_trung_bo: { name: 'Nam Trung Bộ Biển Xanh', color: '#06B6D4', region: 'trung', size: 2 }
  },
  traits: {
    coastal_heritage: 'Biển & Di sản (Hè +30% / Thu Bão -25%)',
    highland_pass: 'Cao nguyên & Đỉnh đèo (Xuân/Đông +20–25%, nhận Thẻ khi xây Kỳ quan)',
    metro_hub: 'Đô thị Đầu tàu (Thu phí khi dừng đúng ô · Không thu phí đi ngang)',
    industrial_border: 'Công nghiệp & Cửa khẩu (Sinh lợi tức xuất khẩu mỗi vòng)',
    mekong_orchard: 'Miệt vườn Sông nước (Nâng cấp -20%, cộng hưởng +20%/tỉnh, miễn bão)',
    extreme_point: 'Điểm Cực Tổ Quốc (Cột cờ Lồng kính ngay khi mua, đủ 4 Cực thắng ngay)'
  }
};

/**
 * Ghi chú sắp xếp cấp tỉnh từ 01/7/2025 và vùng kinh tế - xã hội theo Nghị quyết 306/NQ-CP (05/10/2025).
 * Hiện ở tab Học; không dùng cho luật chơi.
 */
const PROVINCE_NOTES = {
  ca_mau: 'Hợp nhất từ Cà Mau và Bạc Liêu (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.',
  an_giang: 'Hợp nhất từ An Giang và Kiên Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.',
  can_tho: 'Hợp nhất từ Cần Thơ, Sóc Trăng và Hậu Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.',
  vinh_long: 'Hợp nhất từ Vĩnh Long, Bến Tre và Trà Vinh (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.',
  dong_thap: 'Hợp nhất từ Đồng Tháp và Tiền Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.',
  tay_ninh: 'Hợp nhất từ Tây Ninh và Long An (từ 01/7/2025). Thuộc vùng Đông Nam Bộ.',
  dong_nai: 'Hợp nhất từ Đồng Nai và Bình Phước (từ 01/7/2025). Thuộc vùng Đông Nam Bộ.',
  tp_hcm: 'Hợp nhất từ TP. Hồ Chí Minh, Bình Dương và Bà Rịa – Vũng Tàu (từ 01/7/2025). Thuộc vùng Đông Nam Bộ.',
  lam_dong: 'Hợp nhất từ Lâm Đồng, Đắk Nông và Bình Thuận (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.',
  dak_lak: 'Hợp nhất từ Đắk Lắk và Phú Yên (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.',
  gia_lai: 'Hợp nhất từ Gia Lai và Bình Định (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.',
  phu_tho: 'Hợp nhất từ Phú Thọ, Vĩnh Phúc và Hòa Bình (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.',
  son_la: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.',
  dien_bien: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.',
  lai_chau: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.',
  lao_cai: 'Hợp nhất từ Lào Cai và Yên Bái (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.',
  tuyen_quang: 'Hợp nhất từ Tuyên Quang và Hà Giang (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.',
  cao_bang: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.',
  thai_nguyen: 'Hợp nhất từ Thái Nguyên và Bắc Kạn (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.',
  lang_son: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.',
  bac_ninh: 'Hợp nhất từ Bắc Ninh và Bắc Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.',
  ha_noi: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Đồng bằng sông Hồng.',
  hung_yen: 'Hợp nhất từ Hưng Yên và Thái Bình (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.',
  hai_phong: 'Hợp nhất từ Hải Phòng và Hải Dương (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.',
  quang_ninh: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Đồng bằng sông Hồng.',
  ninh_binh: 'Hợp nhất từ Ninh Bình, Hà Nam và Nam Định (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.',
  thanh_hoa: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.',
  nghe_an: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.',
  ha_tinh: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.',
  quang_tri: 'Hợp nhất từ Quảng Trị và Quảng Bình (từ 01/7/2025). Thuộc vùng Bắc Trung Bộ.',
  hue: 'Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.',
  da_nang: 'Hợp nhất từ Đà Nẵng và Quảng Nam (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.',
  quang_ngai: 'Hợp nhất từ Quảng Ngãi và Kon Tum (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.',
  khanh_hoa: 'Hợp nhất từ Khánh Hòa và Ninh Thuận (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.'
};

function makeProvinceStages(id, price) {
  const loreList = landmarksLore.provinces[id];
  if (!Array.isArray(loreList) || loreList.length !== 3) {
    throw new Error(`Thiếu 3 địa danh chuẩn trong data/landmarks_lore.json cho tỉnh "${id}".`);
  }

  const s1Cost = r5(price * 0.4);
  const s2Cost = r5(price * 0.55);
  const s3Cost = r5(price * 0.8);

  const s1Toll = r5(price * 0.35);
  const s2Toll = r5(price * 0.85);
  const s3Toll = r5(price * 1.75);

  const costs = [s1Cost, s2Cost, s3Cost];
  const tolls = [s1Toll, s2Toll, s3Toll];

  return loreList.map((lm, idx) => ({
    stage: idx + 1,
    title: lm.name,
    category: lm.category,
    upgradeCost: costs[idx],
    toll: tolls[idx],
    modelKey: lm.id,
    glassDomeShowcase: Boolean(lm.glassDomeShowcase),
    isLockedWonder: idx === 2,
    heritagePoints: idx === 2 ? 1 : 0,
    desc: idx === 2 ? `Kỳ quan Lồng Kính — Khóa độc quyền: ${lm.summary}` : lm.summary
  }));
}

function buildProvince(spec) {
  const legacy = legacyByName.get(spec.legacyName || spec.name);
  if (!legacy) {
    throw new Error(`Không tìm thấy tỉnh "${spec.name}" trong archive/data/board.json gốc.`);
  }
  const baseToll = Math.max(4, Math.round((spec.price * 0.1) / 2) * 2);
  return {
    id: spec.id,
    name: spec.name,
    type: 'province',
    cluster: spec.cluster,
    clusterName: META_CONFIG.clusters[spec.cluster].name,
    region: spec.region,
    trait: spec.trait,
    isJunction: false,
    branchLabels: null,
    price: spec.price,
    legacyPrice: legacy.price,
    baseToll,
    seaCrossing: Boolean(spec.seaCrossing),
    stages: makeProvinceStages(spec.id, spec.price),
    noteChange: spec.noteChange || PROVINCE_NOTES[spec.id] || null
  };
}

/**
 * Thứ tự 56 ô bàn vuông theo chiều kim đồng hồ quanh lưới 15x15 (13 ô/cạnh):
 * - Góc 0 (SE): Khởi Hành — Cột Mốc Km 0
 * - Cạnh Nam (1..13, 7 là Điểm Cực Nam)
 * - Góc 14 (SW): Bến Phà Chờ Gió (Ô chờ chuyến + Viền L Bến khách dạo chơi)
 * - Cạnh Tây (15..27, 21 là Điểm Cực Tây)
 * - Góc 28 (NW): Trạm Dừng Nghỉ Cao Tốc (Bãi Đỗ Xe nhận Quỹ Thuế & Phạt)
 * - Cạnh Bắc (29..41, 35 là Điểm Cực Bắc)
 * - Góc 42 (NE): Lỡ Chuyến Phà
 * - Cạnh Đông (43..55, 49 là Điểm Cực Đông)
 */
const orderedNodes = [
  // 0 — GÓC SE: XUẤT PHÁT
  {
    id: 'go_khoi_hanh',
    name: 'Khởi Hành — Cột Mốc Km 0',
    type: 'go',
    safeZone: true,
    region: 'bac',
    trait: 'metro_hub',
    salary: META_CONFIG.economy.passGoSalary,
    desc: 'Nhận lương vòng hành trình +200 Xu và mở 1 quyền Đầu tư từ xa.'
  },

  // 1..13 — CẠNH NAM (SE -> SW), Ô 7 GIỮA CẠNH LÀ ĐIỂM CỰC NAM
  buildProvince({ id: 'ca_mau', name: 'Cà Mau', cluster: 'phu_quoc_dat_mui', region: 'nam', trait: 'mekong_orchard', price: 60, seaCrossing: true }),
  { id: 'khi_van_nam', name: 'Thẻ Lễ Hội Phương Nam', type: 'chest', safeZone: true, region: 'nam', deck: 'chest', desc: 'Rút 1 Thẻ Lễ Hội tại miền Tây Nam Bộ.' },
  buildProvince({ id: 'an_giang', name: 'An Giang', cluster: 'phu_quoc_dat_mui', region: 'nam', trait: 'coastal_heritage', price: 70, seaCrossing: true }),
  { id: 'thue_thu_nhap', name: 'Thuế Thu Nhập', type: 'tax', region: 'nam', taxAmount: 100, desc: 'Đóng 100 Xu thuế phát triển hạ tầng vào Quỹ Trạm Dừng Nghỉ Cao Tốc.' },
  {
    id: 'sb_tan_son_nhat',
    name: 'Sân Bay Quốc Tế Tân Sơn Nhất',
    type: 'airport',
    region: 'nam',
    trait: 'metro_hub',
    flightTargets: ['sb_cam_ranh', 'sb_noi_bai', 'sb_da_nang'],
    price: 200,
    legacyPrice: 500,
    baseToll: 25,
    glassDomeShowcase: true,
    desc: 'Lồng kính Nhà ga hàng không: thu vé theo số Sân bay sở hữu hoặc trả 50 Xu bay chuyển miền.'
  },
  buildProvince({ id: 'can_tho', name: 'TP. Cần Thơ', cluster: 'song_tien_song_hau', region: 'nam', trait: 'metro_hub', price: 100 }),
  {
    id: 'cuc_nam',
    name: 'Điểm Cực Nam (Mũi Cà Mau)',
    type: 'extreme_point',
    region: 'nam',
    trait: 'extreme_point',
    price: 150,
    legacyPrice: 300,
    glassDomeShowcase: true,
    seaCrossing: true,
    desc: 'Giữa cạnh Nam: Mua 1 lần dựng ngay Con tàu & Cột cờ Mũi Cà Mau trong lồng kính.'
  },
  buildProvince({ id: 'vinh_long', name: 'Vĩnh Long', cluster: 'song_tien_song_hau', region: 'nam', trait: 'mekong_orchard', price: 110 }),
  { id: 'co_hoi_nam', name: 'Thẻ Hành Trình Phương Nam', type: 'chance', safeZone: true, region: 'nam', deck: 'chance', desc: 'Rút 1 Thẻ Hành Trình mở rộng khám phá.' },
  buildProvince({ id: 'dong_thap', name: 'Đồng Tháp', cluster: 'song_tien_song_hau', region: 'nam', trait: 'mekong_orchard', price: 120 }),
  buildProvince({ id: 'tay_ninh', name: 'Tây Ninh', cluster: 'dong_nam_bo', region: 'nam', trait: 'industrial_border', price: 140 }),
  buildProvince({ id: 'dong_nai', name: 'Đồng Nai', cluster: 'dong_nam_bo', region: 'nam', trait: 'industrial_border', price: 150 }),
  buildProvince({ id: 'tp_hcm', name: 'TP. Hồ Chí Minh', cluster: 'dong_nam_bo', region: 'nam', trait: 'metro_hub', price: 180 }),

  // 14 — GÓC SW: BẾN PHÀ CHỜ GIÓ (2 VÙNG: BẾN KHÁCH DẠO CHƠI / CHỜ CHUYẾN PHÀ)
  {
    id: 'ben_pha_cho_gio',
    name: 'Bến Phà Chờ Gió',
    type: 'jail',
    safeZone: true,
    region: 'nam',
    seaCrossing: true,
    desc: 'Ô góc 14 chia 2 khu: Viền chữ L (Bến khách dạo chơi an toàn) và Ô chờ gió (Đang chờ chuyến phà: quay đúng 12⭐, đóng 50 Xu vé phà đêm hoặc dùng Vé Ưu Tiên Qua Phà để tiếp tục hành trình).'
  },

  // 15..27 — CẠNH TÂY (SW -> NW), Ô 21 GIỮA CẠNH LÀ ĐIỂM CỰC TÂY
  buildProvince({ id: 'lam_dong', name: 'Lâm Đồng', cluster: 'tay_nguyen', region: 'trung', trait: 'highland_pass', price: 180 }),
  buildProvince({ id: 'dak_lak', name: 'Đắk Lắk', cluster: 'tay_nguyen', region: 'trung', trait: 'highland_pass', price: 160 }),
  { id: 'khi_van_tay', name: 'Thẻ Lễ Hội Tây Nguyên', type: 'chest', safeZone: true, region: 'trung', deck: 'chest', desc: 'Rút 1 Thẻ Lễ Hội cao nguyên đại ngàn.' },
  buildProvince({ id: 'gia_lai', name: 'Gia Lai', cluster: 'tay_nguyen', region: 'trung', trait: 'highland_pass', price: 160 }),
  {
    id: 'sb_cam_ranh',
    name: 'Sân Bay Quốc Tế Cam Ranh',
    type: 'airport',
    region: 'trung',
    trait: 'metro_hub',
    flightTargets: ['sb_noi_bai', 'sb_da_nang', 'sb_tan_son_nhat'],
    price: 200,
    legacyPrice: 500,
    baseToll: 25,
    glassDomeShowcase: true,
    seaCrossing: true,
    desc: 'Lồng kính Nhà ga Cảng hàng không duyên hải miền Trung.'
  },
  buildProvince({ id: 'phu_tho', name: 'Phú Thọ', cluster: 'tay_bac', region: 'bac', trait: 'highland_pass', price: 130 }),
  {
    id: 'cuc_tay',
    name: 'Điểm Cực Tây (A Pa Chải)',
    type: 'extreme_point',
    region: 'bac',
    trait: 'extreme_point',
    price: 150,
    legacyPrice: 300,
    glassDomeShowcase: true,
    desc: 'Giữa cạnh Tây: Mua 1 lần dựng ngay Cột mốc Ngã ba biên giới A Pa Chải trong lồng kính.'
  },
  buildProvince({ id: 'son_la', name: 'Sơn La', cluster: 'tay_bac', region: 'bac', trait: 'highland_pass', price: 150 }),
  { id: 'co_hoi_tay', name: 'Thẻ Hành Trình Tây Bắc', type: 'chance', safeZone: true, region: 'bac', deck: 'chance', desc: 'Rút 1 Thẻ Hành Trình vùng núi Tây Bắc.' },
  buildProvince({ id: 'dien_bien', name: 'Điện Biên', cluster: 'tay_bac', region: 'bac', trait: 'highland_pass', price: 170 }),
  buildProvince({ id: 'lai_chau', name: 'Lai Châu', cluster: 'tay_bac', region: 'bac', trait: 'highland_pass', price: 170 }),
  buildProvince({ id: 'lao_cai', name: 'Lào Cai', cluster: 'viet_bac', region: 'bac', trait: 'highland_pass', price: 220 }),
  buildProvince({ id: 'tuyen_quang', name: 'Tuyên Quang', cluster: 'viet_bac', region: 'bac', trait: 'highland_pass', price: 210 }),

  // 28 — GÓC NW: TRẠM DỪNG NGHỈ CAO TỐC (BÃI ĐỖ XE GOM QUỸ)
  {
    id: 'tram_dung_nghi_cao_toc',
    name: 'Trạm Dừng Nghỉ Cao Tốc',
    type: 'parking',
    safeZone: true,
    region: 'bac',
    restBonus: META_CONFIG.economy.parkingRestBonus,
    desc: 'Bãi Đỗ Xe & Trạm Nghỉ Cao Tốc: Dừng chân an toàn và nhận toàn bộ Quỹ Thuế & Tiền Phạt tích lũy.'
  },

  // 29..41 — CẠNH BẮC (NW -> NE), Ô 35 GIỮA CẠNH LÀ ĐIỂM CỰC BẮC
  buildProvince({ id: 'cao_bang', name: 'Cao Bằng', cluster: 'viet_bac', region: 'bac', trait: 'highland_pass', price: 190 }),
  buildProvince({ id: 'thai_nguyen', name: 'Thái Nguyên', cluster: 'viet_bac', region: 'bac', trait: 'highland_pass', price: 200 }),
  { id: 'co_hoi_bac', name: 'Thẻ Hành Trình Kinh Bắc', type: 'chance', safeZone: true, region: 'bac', deck: 'chance', desc: 'Rút 1 Thẻ Hành Trình vùng đồng bằng Bắc Bộ.' },
  buildProvince({ id: 'lang_son', name: 'Lạng Sơn', cluster: 'dong_bac', region: 'bac', trait: 'industrial_border', price: 220 }),
  {
    id: 'sb_noi_bai',
    name: 'Sân Bay Quốc Tế Nội Bài',
    type: 'airport',
    region: 'bac',
    trait: 'metro_hub',
    flightTargets: ['sb_da_nang', 'sb_tan_son_nhat', 'sb_cam_ranh'],
    price: 200,
    legacyPrice: 500,
    baseToll: 25,
    glassDomeShowcase: true,
    desc: 'Lồng kính Nhà ga Cảng hàng không Quốc tế Thủ đô.'
  },
  buildProvince({ id: 'bac_ninh', name: 'Bắc Ninh', cluster: 'thu_do_kinh_bac', region: 'bac', trait: 'industrial_border', price: 240 }),
  {
    id: 'cuc_bac',
    name: 'Điểm Cực Bắc (Lũng Cú)',
    type: 'extreme_point',
    region: 'bac',
    trait: 'extreme_point',
    price: 150,
    legacyPrice: 300,
    glassDomeShowcase: true,
    desc: 'Giữa cạnh Bắc: Mua 1 lần dựng ngay Cột cờ Lũng Cú trong lồng kính & trên đỉnh cực Bắc.'
  },
  buildProvince({ id: 'ha_noi', name: 'Hà Nội', cluster: 'thu_do_kinh_bac', region: 'bac', trait: 'metro_hub', price: 350 }),
  { id: 'khi_van_bac', name: 'Thẻ Lễ Hội Thủ Đô', type: 'chest', safeZone: true, region: 'bac', deck: 'chest', desc: 'Rút 1 Thẻ Lễ Hội Thủ đô ngàn năm.' },
  buildProvince({ id: 'hung_yen', name: 'Hưng Yên', cluster: 'thu_do_kinh_bac', region: 'bac', trait: 'industrial_border', price: 230 }),
  buildProvince({ id: 'hai_phong', name: 'Hải Phòng', cluster: 'dong_bac', region: 'bac', trait: 'metro_hub', price: 280, seaCrossing: true }),
  buildProvince({ id: 'quang_ninh', name: 'Quảng Ninh', cluster: 'dong_bac', region: 'bac', trait: 'coastal_heritage', price: 320, seaCrossing: true }),
  buildProvince({ id: 'ninh_binh', name: 'Ninh Bình', cluster: 'bac_trung_bo', region: 'bac', trait: 'coastal_heritage', price: 270 }),

  // 42 — GÓC NE: LỠ CHUYẾN PHÀ
  {
    id: 'lo_chuyen_pha',
    name: 'Lỡ Chuyến Phà',
    type: 'go_to_jail',
    safeZone: false,
    region: 'bac',
    targetJailId: 'ben_pha_cho_gio',
    desc: 'Di chuyển thẳng tới Bến Phà Chờ Gió (ô 14), không nhận lương Khởi Hành và kết thúc lượt.'
  },

  // 43..55 — CẠNH ĐÔNG (NE -> SE), Ô 49 GIỮA CẠNH LÀ ĐIỂM CỰC ĐÔNG
  buildProvince({ id: 'thanh_hoa', name: 'Thanh Hóa', cluster: 'bac_trung_bo', region: 'trung', trait: 'industrial_border', price: 250 }),
  buildProvince({ id: 'nghe_an', name: 'Nghệ An', cluster: 'bac_trung_bo', region: 'trung', trait: 'industrial_border', price: 270 }),
  { id: 'khi_van_dong', name: 'Thẻ Lễ Hội Duyên Hải', type: 'chest', safeZone: true, region: 'trung', deck: 'chest', desc: 'Rút 1 Thẻ Lễ Hội Con Đường Di Sản.' },
  buildProvince({ id: 'ha_tinh', name: 'Hà Tĩnh', cluster: 'con_duong_di_san', region: 'trung', trait: 'industrial_border', price: 240 }),
  buildProvince({ id: 'quang_tri', name: 'Quảng Trị', cluster: 'con_duong_di_san', region: 'trung', trait: 'highland_pass', price: 290 }),
  {
    id: 'sb_da_nang',
    name: 'Sân Bay Quốc Tế Đà Nẵng',
    type: 'airport',
    region: 'trung',
    trait: 'metro_hub',
    flightTargets: ['sb_tan_son_nhat', 'sb_cam_ranh', 'sb_noi_bai'],
    price: 200,
    legacyPrice: 500,
    baseToll: 25,
    glassDomeShowcase: true,
    seaCrossing: true,
    desc: 'Lồng kính Nhà ga Cảng hàng không Quốc tế Đà Nẵng.'
  },
  {
    id: 'cuc_dong',
    name: 'Điểm Cực Đông (Mũi Đôi)',
    type: 'extreme_point',
    region: 'trung',
    trait: 'extreme_point',
    price: 150,
    legacyPrice: 300,
    glassDomeShowcase: true,
    seaCrossing: true,
    desc: 'Giữa cạnh Đông: Mua 1 lần dựng ngay Chóp Mũi Đôi đón bình minh trong lồng kính.'
  },
  buildProvince({ id: 'hue', name: 'Huế', cluster: 'con_duong_di_san', region: 'trung', trait: 'coastal_heritage', price: 320 }),
  { id: 'co_hoi_dong', name: 'Thẻ Hành Trình Di Sản', type: 'chance', safeZone: true, region: 'trung', deck: 'chance', desc: 'Rút 1 Thẻ Hành Trình miền Trung.' },
  buildProvince({ id: 'da_nang', name: 'Đà Nẵng', cluster: 'con_duong_di_san', region: 'trung', trait: 'coastal_heritage', price: 380, seaCrossing: true }),
  { id: 'thue_di_san', name: 'Thuế Di Sản', type: 'tax', region: 'trung', taxAmount: 75, desc: 'Đóng 75 Xu quỹ bảo tồn Di sản vào Quỹ Trạm Dừng Nghỉ Cao Tốc.' },
  buildProvince({ id: 'quang_ngai', name: 'Quảng Ngãi', cluster: 'nam_trung_bo', region: 'trung', trait: 'coastal_heritage', price: 340, seaCrossing: true }),
  buildProvince({ id: 'khanh_hoa', name: 'Khánh Hòa', cluster: 'nam_trung_bo', region: 'trung', trait: 'coastal_heritage', price: 400, seaCrossing: true })
];

function applySquare56Layout(list) {
  const { courtyardSize, tileTopY, socketFloorY, tileDepth, edgeSlotsPerSide } = META_CONFIG.layoutSpec;
  const halfCourtyard = courtyardSize / 2; // 19.0
  const edgeWidth = courtyardSize / edgeSlotsPerSide; // 2.923
  const ringMidDist = halfCourtyard + tileDepth / 2; // 22.2

  // 3 Dải không chồng lấn từ mép trong (19.0) ra mép ngoài (25.4):
  // - Dải trong (28%): tâm ~ 19.9 (off = -2.3) -> Lồng kính / Hốc kiến trúc
  // - Dải giữa (38%): tâm ~ 22.0 (off = -0.2) -> Làn di chuyển nhân vật & xe (trackPos)
  // - Dải ngoài (34%): tâm ~ 24.3 (off = +2.1) -> Chữ & giá xoay ra ngoài (textPos)
  // - Ngoài mép (25.9): Chip avatar chủ sở hữu (chipPos)
  const socketInwardOff = -2.3;
  const trackMidOff = -0.2;
  const textOutwardOff = 2.1;
  const chipOutwardOff = 3.65;

  // 4 Góc theo chiều kim đồng hồ:
  // 0 (SE): (+22.2, +22.2), 14 (SW): (-22.2, +22.2), 28 (NW): (-22.2, -22.2), 42 (NE): (+22.2, -22.2)
  const corners = {
    0: { idx: 2, x: ringMidDist, z: ringMidDist, sx: 20.6, sz: 20.6, tx: 22.2, tz: 22.2, ox: 24.4, oz: 24.4, textRotY: 0 },
    14: { idx: 3, x: -ringMidDist, z: ringMidDist, sx: -20.6, sz: 20.6, tx: -23.5, tz: 23.5, ox: -24.4, oz: 24.4, textRotY: 0 },
    28: { idx: 0, x: -ringMidDist, z: -ringMidDist, sx: -20.6, sz: -20.6, tx: -22.2, tz: -22.2, ox: -24.4, oz: -24.4, textRotY: Math.PI },
    42: { idx: 1, x: ringMidDist, z: -ringMidDist, sx: 20.6, sz: -20.6, tx: 22.2, tz: -22.2, ox: 24.4, oz: -24.4, textRotY: Math.PI }
  };

  return list.map((node, i) => {
    const nextNode = list[(i + 1) % list.length];
    let cx = 0;
    let cz = 0;
    let sx = 0;
    let sz = 0;
    let kx = 0;
    let kz = 0;
    let rx = 0;
    let rz = 0;
    let chx = 0;
    let chz = 0;
    let layout = null;
    let extraFields = {};

    if (i in corners) {
      const c = corners[i];
      cx = c.x;
      cz = c.z;
      sx = c.sx;
      sz = c.sz;
      kx = c.tx;
      kz = c.tz;
      rx = c.ox;
      rz = c.oz;
      chx = c.ox;
      chz = c.oz;
      layout = {
        side: 'corner',
        cornerIndex: c.idx,
        slotIndex: 0,
        isCorner: true,
        width: tileDepth,
        depth: tileDepth,
        textRotY: c.textRotY
      };
      if (node.id === 'ben_pha_cho_gio' || node.type === 'jail') {
        extraFields = {
          jailCellPos: { x: r3(cx + 0.9), y: tileTopY + 0.03, z: r3(cz - 0.9) },
          jailVisitPos: { x: r3(cx - 1.5), y: tileTopY + 0.03, z: r3(cz + 1.5) }
        };
      }
    } else {
      let side = 0;
      let slotIndex = 0;
      if (i >= 1 && i <= 13) {
        side = 2; // Nam: từ Đông sang Tây
        slotIndex = i - 1;
      } else if (i >= 15 && i <= 27) {
        side = 3; // Tây: từ Nam lên Bắc
        slotIndex = i - 15;
      } else if (i >= 29 && i <= 41) {
        side = 0; // Bắc: từ Tây sang Đông
        slotIndex = i - 29;
      } else {
        side = 1; // Đông: từ Bắc xuống Nam
        slotIndex = i - 43;
      }

      if (side === 2) {
        // Nam (+Z): chữ hướng ra Nam (textRotY = 0)
        cx = halfCourtyard - (slotIndex + 0.5) * edgeWidth;
        cz = ringMidDist;
        sx = cx;
        sz = cz + socketInwardOff;
        kx = cx;
        kz = cz + trackMidOff;
        rx = cx;
        rz = cz + textOutwardOff;
        chx = cx;
        chz = cz + chipOutwardOff;
      } else if (side === 3) {
        // Tây (-X): chữ hướng ra Tây (textRotY = Math.PI / 2)
        cx = -ringMidDist;
        cz = halfCourtyard - (slotIndex + 0.5) * edgeWidth;
        sx = cx - socketInwardOff;
        sz = cz;
        kx = cx - trackMidOff;
        kz = cz;
        rx = cx - textOutwardOff;
        rz = cz;
        chx = cx - chipOutwardOff;
        chz = cz;
      } else if (side === 0) {
        // Bắc (-Z): chữ hướng ra Bắc (textRotY = Math.PI)
        cx = -halfCourtyard + (slotIndex + 0.5) * edgeWidth;
        cz = -ringMidDist;
        sx = cx;
        sz = cz - socketInwardOff;
        kx = cx;
        kz = cz - trackMidOff;
        rx = cx;
        rz = cz - textOutwardOff;
        chx = cx;
        chz = cz - chipOutwardOff;
      } else {
        // Đông (+X): chữ hướng ra Đông (textRotY = -Math.PI / 2)
        cx = ringMidDist;
        cz = -halfCourtyard + (slotIndex + 0.5) * edgeWidth;
        sx = cx + socketInwardOff;
        sz = cz;
        kx = cx + trackMidOff;
        kz = cz;
        rx = cx + textOutwardOff;
        rz = cz;
        chx = cx + chipOutwardOff;
        chz = cz;
      }

      const textRotBySide = {
        2: 0,
        3: r3(-Math.PI / 2),
        0: r3(Math.PI),
        1: r3(Math.PI / 2)
      };

      layout = {
        side,
        slotIndex,
        isCorner: false,
        width: r3(side % 2 === 0 ? edgeWidth : tileDepth),
        depth: r3(side % 2 === 0 ? tileDepth : edgeWidth),
        textRotY: textRotBySide[side]
      };
    }

    return {
      ...node,
      ...extraFields,
      boardIndex: i,
      isJunction: false,
      branchLabels: null,
      layout,
      coords: { x: r3(cx), y: tileTopY, z: r3(cz), rotationY: layout.textRotY },
      socketPos: { x: r3(sx), y: socketFloorY, z: r3(sz) },
      trackPos: { x: r3(kx), y: tileTopY + 0.03, z: r3(kz) },
      tokenPos: { x: r3(kx), y: tileTopY + 0.03, z: r3(kz) },
      textPos: { x: r3(rx), y: tileTopY + 0.02, z: r3(rz) },
      chipPos: { x: r3(chx), y: r3(tileTopY - 0.10), z: r3(chz) },
      nextNodes: [nextNode.id]
    };
  });
}

const nodes = applySquare56Layout(orderedNodes);

const graphOutput = {
  meta: META_CONFIG,
  nodes
};

fs.writeFileSync(OUTPUT_GRAPH_PATH, JSON.stringify(graphOutput, null, 2) + '\n', 'utf8');

const counts = {};
for (const n of nodes) {
  counts[n.type] = (counts[n.type] || 0) + 1;
}
console.log(`[generate_board_graph] Đã xuất ${nodes.length} Node (${META_CONFIG.boardMode}) vào data/board_graph.json:`, counts);
