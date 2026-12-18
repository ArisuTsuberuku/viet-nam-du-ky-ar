import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');
const MODELS_DIR = path.join(ROOT_DIR, 'public', 'models');
const PRESET_PATH = path.join(ROOT_DIR, 'art', 'preset.json');

const presetJson = JSON.parse(fs.readFileSync(PRESET_PATH, 'utf8'));
const ALLOWED_MATERIALS = new Set(Object.keys(presetJson.materials || {}));

const BOARD_MAP_JSON = path.join(ROOT_DIR, 'data', 'vn_provinces_34_simplified.json');
const mapDataJson = JSON.parse(fs.readFileSync(BOARD_MAP_JSON, 'utf8'));
const PROV_NODE_NAMES = mapDataJson.provinces.map((p) => `PROV_${p.id}`);

const REQUIRED_TILE_NODES = [
  'BASE_TERRAIN',
  'GEAR_MECHANISM',
  'LED_RING',
  'STAGE_1',
  'STAGE_2',
  'STAGE_3',
  'ANCHOR_TOKEN_0',
  'ANCHOR_TOKEN_1',
  'ANCHOR_TOKEN_2',
  'ANCHOR_TOKEN_3'
];

const REQUIRED_BOARD_ROKR_NODES = [
  'BOARD_CABINET',
  'COLONNADE_ARCHES',
  'INNER_COURTYARD_RIM',
  'TILE_FRAMES_44',
  'TILE_SOCKETS_FLOOR',
  'TILE_SOCKETS_BRASS',
  'CENTER_SEA_WELL',
  'INDOCHINA_LAND'
];

const REQUIRED_BOARD_56_NODES = [
  'TABLETOP_SURFACE',
  'PLAYMATS_4_SIDES',
  'BOARD_CABINET_56',
  'COLONNADE_ARCHES',
  'INNER_COURTYARD_RIM',
  'TILE_FRAMES_56',
  'TILE_SOCKETS_FLOOR',
  'TILE_SOCKETS_BRASS',
  'JAIL_CON_DAO_CELL',
  'CENTER_SEA_WELL',
  'INDOCHINA_LAND',
  'HOANG_SA_ISLANDS',
  'TRUONG_SA_ISLANDS'
];

const REQUIRED_DRUM_NODES = ['DRUM_BASE', 'DRUM_ROTOR', 'DRUM_KNOB', 'DRUM_MARBLE'];
const REQUIRED_HOUSES_NODES = [
  'HOUSE_STAGE_1',
  'HOUSE_STAGE_2',
  'HOUSE_STAGE_3',
  'FUNC_AIRPORT',
  'FUNC_EXTREME',
  'FUNC_CHANCE',
  'FUNC_CHEST'
];

/**
 * Đọc trực tiếp cấu trúc glTF 2.0 nhị phân (.glb) bằng Pure Node.js
 * để đếm chính xác triangles, kích thước file và cây node mà không cần thư viện ngoài.
 */
function inspectGlb(filePath) {
  const buf = fs.readFileSync(filePath);
  const sizeBytes = buf.length;
  const magic = buf.readUInt32LE(0);
  if (magic !== 0x46546c67) {
    throw new Error(`File ${path.basename(filePath)} không phải glTF .glb hợp lệ.`);
  }

  const jsonLen = buf.readUInt32LE(12);
  const jsonType = buf.readUInt32LE(16);
  if (jsonType !== 0x4e4f534a) {
    throw new Error(`File ${path.basename(filePath)} thiếu JSON chunk.`);
  }

  const gltf = JSON.parse(buf.slice(20, 20 + jsonLen).toString('utf8'));
  const accessors = gltf.accessors || [];
  let totalTriangles = 0;

  for (const mesh of gltf.meshes || []) {
    for (const prim of mesh.primitives || []) {
      const mode = prim.mode ?? 4; // 4 = TRIANGLES
      if (mode !== 4) continue;
      if (prim.indices !== undefined) {
        totalTriangles += Math.floor((accessors[prim.indices]?.count || 0) / 3);
      } else if (prim.attributes?.POSITION !== undefined) {
        totalTriangles += Math.floor((accessors[prim.attributes.POSITION]?.count || 0) / 3);
      }
    }
  }

  const nodeNames = new Set((gltf.nodes || []).map((n) => n.name).filter(Boolean));
  const materialNames = (gltf.materials || []).map((m) => m.name).filter(Boolean);
  return {
    file: path.basename(filePath),
    sizeKB: +(sizeBytes / 1024).toFixed(1),
    triangles: totalTriangles,
    nodeNames,
    materialNames
  };
}

const TARGETS = [
  { file: 'board_tabletop_56.glb', maxTris: 36000, maxKB: 1800, requiredNodes: REQUIRED_BOARD_56_NODES },
  { file: 'board_rokr_48.glb', maxTris: 22000, maxKB: 1500, requiredNodes: REQUIRED_BOARD_ROKR_NODES },
  { file: 'vietnam_provinces_34.glb', maxTris: 18000, maxKB: 900, requiredNodes: PROV_NODE_NAMES },
  { file: 'bronze_drum_wheel.glb', maxTris: 8000, maxKB: 500, requiredNodes: REQUIRED_DRUM_NODES },
  { file: 'houses_kit.glb', maxTris: 6000, maxKB: 400, requiredNodes: REQUIRED_HOUSES_NODES },
  { file: 'cuc_bac.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'ha_noi.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'da_nang.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'can_tho.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'tp_hcm.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'board_terrain_s.glb', maxTris: 18000, maxKB: 1200, requiredNodes: [] },
  { file: 'tokens.glb', maxTris: 4000, maxKB: 250, requiredNodes: [] }
];

console.log('=== KIỂM TOÁN TÀI NGUYÊN 3D (.GLB AUDIT) ===');
let allOk = true;

for (const t of TARGETS) {
  const fullPath = path.join(MODELS_DIR, t.file);
  if (!fs.existsSync(fullPath)) {
    console.log(`FAIL  | ${t.file.padEnd(25)} | KHÔNG TỒN TẠI`);
    allOk = false;
    continue;
  }

  const info = inspectGlb(fullPath);
  const missingNodes = (t.requiredNodes || []).filter((req) => !info.nodeNames.has(req));
  const unknownMats = info.materialNames.filter((name) => !ALLOWED_MATERIALS.has(name));
  const trisOk = info.triangles > 0 && info.triangles <= t.maxTris;
  const sizeOk = info.sizeKB <= t.maxKB;
  const nodesOk = missingNodes.length === 0;
  const matsOk = ALLOWED_MATERIALS.size > 0 && unknownMats.length === 0;
  const pass = trisOk && sizeOk && nodesOk && matsOk;

  if (!pass) allOk = false;
  console.log(
    `${pass ? 'PASS' : 'FAIL'}  | ${info.file.padEnd(25)} | ${String(info.triangles).padStart(5)} / ${String(t.maxTris).padStart(5)} tris | ${String(info.sizeKB).padStart(6)} / ${String(t.maxKB).padStart(6)} KB | Nodes: ${nodesOk ? 'ĐỦ' : 'THIẾU: ' + missingNodes.slice(0, 4).join(',')} | Mats: ${matsOk ? `${info.materialNames.length} MAT_* chuẩn` : 'LẠ: ' + unknownMats.join(',')}`
  );
}

if (!allOk) {
  console.error('\n[audit_glb] CÓ MỤC CHƯA ĐẠT!');
  process.exit(1);
}
console.log('\n[audit_glb] MỌI MỤC ĐẠT 100%!');
