#!/usr/bin/env node
/**
 * Khởi tạo / cập nhật sổ theo dõi sản xuất 122 mô hình 3D (20 lõi + 102 địa danh 34 tỉnh)
 * tại data/model_production_tracker.json từ data/landmarks_lore.json.
 *
 * Lưu ý: Tuân thủ kn_ar_gates (không ghi chuỗi thương hiệu cứng hoặc từ cấm trong data/).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');
const LORE_PATH = path.join(REPO_ROOT, 'data', 'landmarks_lore.json');
const TRACKER_PATH = path.join(REPO_ROOT, 'data', 'model_production_tracker.json');

const BATCH_BY_PROVINCE = {
  // Đợt 1 (4 tỉnh mẫu 3 miền)
  ha_noi: 'batch_1',
  quang_tri: 'batch_1',
  da_nang: 'batch_1',
  tp_hcm: 'batch_1',
  // Đợt 2 (ĐB Sông Hồng & Trung Du - 6 tỉnh)
  hai_phong: 'batch_2',
  quang_ninh: 'batch_2',
  ninh_binh: 'batch_2',
  bac_ninh: 'batch_2',
  hung_yen: 'batch_2',
  phu_tho: 'batch_2',
  // Đợt 3A (Tây Bắc - 4 tỉnh)
  lao_cai: 'batch_3a',
  dien_bien: 'batch_3a',
  lai_chau: 'batch_3a',
  son_la: 'batch_3a',
  // Đợt 3B (Đông Bắc - 4 tỉnh)
  tuyen_quang: 'batch_3b',
  cao_bang: 'batch_3b',
  thai_nguyen: 'batch_3b',
  lang_son: 'batch_3b',
  // Đợt 4 (Bắc Trung Bộ & DH Nam Trung Bộ - 6 tỉnh)
  thanh_hoa: 'batch_4',
  nghe_an: 'batch_4',
  ha_tinh: 'batch_4',
  hue: 'batch_4',
  quang_ngai: 'batch_4',
  khanh_hoa: 'batch_4',
  // Đợt 5 (Tây Nguyên & Đông Nam Bộ - 5 tỉnh)
  lam_dong: 'batch_5',
  dak_lak: 'batch_5',
  gia_lai: 'batch_5',
  dong_nai: 'batch_5',
  tay_ninh: 'batch_5',
  // Đợt 6 (ĐB Sông Cửu Long - 5 tỉnh)
  can_tho: 'batch_6',
  an_giang: 'batch_6',
  ca_mau: 'batch_6',
  vinh_long: 'batch_6',
  dong_thap: 'batch_6'
};

const METHOD_OVERRIDES = {
  // Đợt 1
  quang_tri_l2: 'hybrid',
  quang_tri_l3: 'hybrid',
  da_nang_l1: 'hybrid',
  da_nang_l2: 'ai_retopo',
  // Đợt 2
  hai_phong_l3: 'hybrid',
  quang_ninh_l3: 'hybrid',
  ninh_binh_l3: 'hybrid',
  bac_ninh_l3: 'hybrid',
  phu_tho_l2: 'hybrid',
  // Đợt 3A
  lao_cai_l3: 'ai_retopo',
  dien_bien_l3: 'ai_retopo',
  lai_chau_l2: 'hybrid',
  lai_chau_l3: 'ai_retopo',
  son_la_l2: 'hybrid',
  // Đợt 3B
  cao_bang_l2: 'hybrid',
  cao_bang_l3: 'hybrid',
  thai_nguyen_l3: 'hybrid',
  lang_son_l2: 'hybrid',
  // Đợt 4
  nghe_an_l2: 'ai_retopo',
  ha_tinh_l2: 'hybrid',
  quang_ngai_l2: 'hybrid',
  quang_ngai_l3: 'ai_retopo',
  // Đợt 5
  gia_lai_l2: 'ai_retopo',
  dong_nai_l2: 'ai_retopo',
  tay_ninh_l2: 'hybrid',
  tay_ninh_l3: 'ai_retopo',
  // Đợt 6
  can_tho_l2: 'ai_retopo',
  can_tho_l3: 'hybrid',
  ca_mau_l3: 'ai_retopo',
  vinh_long_l2: 'ai_retopo',
  dong_thap_l1: 'hybrid'
};

const PILOT_BATCH1_IDS = new Set([
  'cuc_bac',
  'ha_noi_l1',
  'ha_noi_l2',
  'ha_noi_l3',
  'da_nang_l2',
  'da_nang_l3',
  'tp_hcm_l1',
  'tp_hcm_l3'
]);

function main() {
  const lore = JSON.parse(fs.readFileSync(LORE_PATH, 'utf8'));
  const existing = fs.existsSync(TRACKER_PATH)
    ? JSON.parse(fs.readFileSync(TRACKER_PATH, 'utf8'))
    : null;
  const existingMap = new Map(
    (existing?.models || []).map((m) => [m.id, m])
  );

  const models = [];

  const pushItem = (item) => {
    const prev = existingMap.get(item.id);
    models.push({
      ...item,
      status: prev?.status || item.status,
      tris: prev?.tris ?? 0,
      sizeKB: prev?.sizeKB ?? 0,
      refCount: prev?.refCount ?? 0,
      previewUrl: prev?.previewUrl || ''
    });
  };

  // A. 4 Ô Góc (specials)
  const cornerIds = ['go_khoi_hanh', 'ben_pha_cho_gio', 'tram_dung_nghi_cao_toc', 'lo_chuyen_pha'];
  for (const cid of cornerIds) {
    const sp = lore.specials[cid];
    pushItem({
      id: cid,
      batch: 'batch_1',
      group: 'corner',
      provinceId: null,
      level: 0,
      name: sp?.name || cid,
      method: 'blender',
      modelUrl: `/models/specials/${cid}.glb`,
      referenceQuery: sp?.referenceQuery || cid,
      isPilot: false,
      status: 'planned'
    });
  }

  // B. 4 Điểm Cực Tổ Quốc
  const extremeIds = ['cuc_bac', 'cuc_nam', 'cuc_tay', 'cuc_dong'];
  for (const eid of extremeIds) {
    const sp = lore.specials[eid];
    pushItem({
      id: eid,
      batch: 'batch_1',
      group: 'extreme_point',
      provinceId: null,
      level: 1,
      name: sp?.name || eid,
      method: 'blender',
      modelUrl: `/models/specials/${eid}.glb`,
      referenceQuery: sp?.referenceQuery || eid,
      isPilot: PILOT_BATCH1_IDS.has(eid),
      status: 'planned'
    });
  }

  // C. 4 Sân Bay Quốc Tế
  const airportIds = ['sb_noi_bai', 'sb_da_nang', 'sb_cam_ranh', 'sb_tan_son_nhat'];
  for (const aid of airportIds) {
    const sp = lore.specials[aid];
    pushItem({
      id: aid,
      batch: 'batch_1',
      group: 'airport',
      provinceId: null,
      level: 1,
      name: sp?.name || aid,
      method: 'blender',
      modelUrl: `/models/specials/${aid}.glb`,
      referenceQuery: sp?.referenceQuery || aid,
      isPilot: false,
      status: 'planned'
    });
  }

  // D. 4 Quân cờ + 4 Phương tiện
  const tokenDefs = [
    { id: 'token_non_la', name: 'Quân cờ Nón Lá', method: 'ai_retopo', referenceQuery: 'Vietnamese conical hat Non La diorama figurine' },
    { id: 'token_thuyen_buom', name: 'Quân cờ Thuyền Buồm', method: 'blender', referenceQuery: 'Vietnamese wooden junk sailboat Ha Long' },
    { id: 'token_trong_dong', name: 'Quân cờ Trống Đồng', method: 'blender', referenceQuery: 'Dong Son bronze drum artifact' },
    { id: 'token_den_long', name: 'Quân cờ Đèn Lồng Hội An', method: 'blender', referenceQuery: 'Hoi An silk lantern' }
  ];
  for (const td of tokenDefs) {
    pushItem({
      ...td,
      batch: 'batch_1',
      group: 'token',
      provinceId: null,
      level: 0,
      modelUrl: `/models/specials/${td.id}.glb`,
      isPilot: false,
      status: 'planned'
    });
  }

  const vehicleDefs = [
    { id: 'vehicle_motorbike', name: 'Phương tiện Xe máy cổ điển', method: 'ai_retopo', referenceQuery: 'Vintage Vespa scooter Vietnam miniature' },
    { id: 'vehicle_car', name: 'Phương tiện Ô tô du lịch', method: 'blender', referenceQuery: 'Compact touring car miniature' },
    { id: 'vehicle_boat', name: 'Phương tiện Thuyền sông nước', method: 'blender', referenceQuery: 'Vietnamese wooden sampan boat' },
    { id: 'vehicle_plane', name: 'Phương tiện Máy bay dân dụng', method: 'blender', referenceQuery: 'Commercial passenger jet miniature' }
  ];
  for (const vd of vehicleDefs) {
    pushItem({
      ...vd,
      batch: 'batch_1',
      group: 'vehicle',
      provinceId: null,
      level: 0,
      modelUrl: `/models/specials/${vd.id}.glb`,
      isPilot: false,
      status: 'planned'
    });
  }

  // E. 34 Tỉnh x 3 Cấp = 102 địa danh
  for (const [provId, entries] of Object.entries(lore.provinces || {})) {
    const batch = BATCH_BY_PROVINCE[provId];
    if (!batch) {
      throw new Error(`Chưa gán đợt sản xuất cho tỉnh ${provId}`);
    }
    for (const entry of entries) {
      pushItem({
        id: entry.id,
        batch,
        group: 'province_landmark',
        provinceId: provId,
        level: entry.level,
        name: entry.name,
        method: METHOD_OVERRIDES[entry.id] || 'blender',
        modelUrl: entry.modelUrl || `/models/landmarks/${entry.id}.glb`,
        referenceQuery: entry.referenceQuery || entry.name,
        isPilot: PILOT_BATCH1_IDS.has(entry.id),
        status: 'planned'
      });
    }
  }

  const byBatch = {};
  const byStatus = {};
  for (const m of models) {
    byBatch[m.batch] = (byBatch[m.batch] || 0) + 1;
    byStatus[m.status] = (byStatus[m.status] || 0) + 1;
  }

  const out = {
    meta: {
      version: '1.0.0',
      updated: '2026-12-19',
      totalModels: models.length,
      byBatch,
      byStatus
    },
    models
  };

  fs.writeFileSync(TRACKER_PATH, JSON.stringify(out, null, 2) + '\n', 'utf8');
  console.log(`[init_model_tracker] Đã ghi ${models.length} mục vào ${TRACKER_PATH}`);
  console.log('Phân bổ theo đợt:', byBatch);
}

main();
