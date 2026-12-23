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

  // Pháp tuyến dài 0 biến thành NaN trong shader và làm đen cả khung hình (gặp ở cao_bang_l1, 23/12/2026)
  const bin = buf.slice(20 + jsonLen + 8);
  const READ = { 5120: ['readInt8', 1], 5122: ['readInt16LE', 2], 5126: ['readFloatLE', 4] };
  let zeroNormals = 0;
  for (const mesh of gltf.meshes || []) {
    for (const prim of mesh.primitives || []) {
      const acc = accessors[prim.attributes?.NORMAL];
      const view = gltf.bufferViews?.[acc?.bufferView];
      const rd = READ[acc?.componentType];
      if (!view || !rd || view.extensions) continue;
      const stride = view.byteStride || rd[1] * 3;
      const start = (view.byteOffset || 0) + (acc.byteOffset || 0);
      for (let i = 0; i < acc.count; i++) {
        const o = start + i * stride;
        if (!bin[rd[0]](o) && !bin[rd[0]](o + rd[1]) && !bin[rd[0]](o + 2 * rd[1])) zeroNormals++;
      }
    }
  }

  const nodeNames = new Set((gltf.nodes || []).map((n) => n.name).filter(Boolean));
  const materialNames = (gltf.materials || []).map((m) => m.name).filter(Boolean);

  // Tính bounding box theo cây node glTF (hỗ trợ translation/scale cơ bản)
  const nodes = gltf.nodes || [];
  const meshes = gltf.meshes || [];
  let minX = Infinity, minY = Infinity, minZ = Infinity;
  let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;

  function applyQuat(v, q) {
    const [x, y, z] = v;
    const [qx, qy, qz, qw] = q;
    const ix = qw * x + qy * z - qz * y;
    const iy = qw * y + qz * x - qx * z;
    const iz = qw * z + qx * y - qy * x;
    const iw = -qx * x - qy * y - qz * z;
    return [
      ix * qw + iw * -qx + iy * -qz - iz * -qy,
      iy * qw + iw * -qy + iz * -qx - ix * -qz,
      iz * qw + iw * -qz + ix * -qy - iy * -qx
    ];
  }

  function composeTransform(parentTf, node) {
    const s = node.scale || [1, 1, 1];
    const r = node.rotation || [0, 0, 0, 1];
    const t = node.translation || [0, 0, 0];
    return (pt) => {
      const scaled = [pt[0] * s[0], pt[1] * s[1], pt[2] * s[2]];
      const rot = applyQuat(scaled, r);
      const local = [rot[0] + t[0], rot[1] + t[1], rot[2] + t[2]];
      return parentTf ? parentTf(local) : local;
    };
  }

  // KHR_mesh_quantization: min/max của accessor chuẩn hoá là số nguyên, phải đổi về số thực
  const NORM_DIV = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };
  const deq = (acc, v) => (acc.normalized && NORM_DIV[acc.componentType] ? v.map((c) => c / NORM_DIV[acc.componentType]) : v);

  function visitNode(nodeIdx, parentTf) {
    const node = nodes[nodeIdx];
    if (!node) return;
    const tf = composeTransform(parentTf, node);
    if (node.mesh !== undefined && meshes[node.mesh]) {
      for (const prim of meshes[node.mesh].primitives || []) {
        const posAcc = accessors[prim.attributes?.POSITION];
        if (posAcc?.min && posAcc?.max) {
          const [x0, y0, z0] = deq(posAcc, posAcc.min);
          const [x1, y1, z1] = deq(posAcc, posAcc.max);
          for (const cx of [x0, x1]) {
            for (const cy of [y0, y1]) {
              for (const cz of [z0, z1]) {
                const [wx, wy, wz] = tf([cx, cy, cz]);
                minX = Math.min(minX, wx); maxX = Math.max(maxX, wx);
                minY = Math.min(minY, wy); maxY = Math.max(maxY, wy);
                minZ = Math.min(minZ, wz); maxZ = Math.max(maxZ, wz);
              }
            }
          }
        }
      }
    }
    for (const childIdx of node.children || []) {
      visitNode(childIdx, tf);
    }
  }

  const sceneRoots = gltf.scenes?.[gltf.scene ?? 0]?.nodes || [];
  if (sceneRoots.length > 0) {
    for (const rIdx of sceneRoots) visitNode(rIdx, null);
  } else {
    for (const mesh of meshes) {
      for (const prim of mesh.primitives || []) {
        const posAcc = accessors[prim.attributes?.POSITION];
        if (posAcc?.min && posAcc?.max) {
          minX = Math.min(minX, posAcc.min[0]); maxX = Math.max(maxX, posAcc.max[0]);
          minY = Math.min(minY, posAcc.min[1]); maxY = Math.max(maxY, posAcc.max[1]);
          minZ = Math.min(minZ, posAcc.min[2]); maxZ = Math.max(maxZ, posAcc.max[2]);
        }
      }
    }
  }

  const hasBounds = Number.isFinite(minX) && Number.isFinite(maxX);
  return {
    file: path.basename(filePath),
    sizeKB: +(sizeBytes / 1024).toFixed(1),
    triangles: totalTriangles,
    zeroNormals,
    nodeNames,
    materialNames,
    bounds: hasBounds
      ? {
          w: +(maxX - minX).toFixed(3),
          h: +(maxY - minY).toFixed(3),
          d: +(maxZ - minZ).toFixed(3),
          minY: +minY.toFixed(3)
        }
      : null
  };
}

const TARGETS = [
  { file: 'board_tabletop_56.glb', maxTris: 36000, maxKB: 1800, requiredNodes: REQUIRED_BOARD_56_NODES },
  { file: 'board_rokr_48.glb', maxTris: 22000, maxKB: 1500, requiredNodes: REQUIRED_BOARD_ROKR_NODES },
  // Bờ biển, địa hình theo số liệu độ cao thật (23/12/2026) cần lưới dày hơn bản vẽ tay.
  { file: 'vietnam_provinces_34.glb', maxTris: 24000, maxKB: 900, requiredNodes: PROV_NODE_NAMES },
  { file: 'bronze_drum_wheel.glb', maxTris: 8000, maxKB: 500, requiredNodes: REQUIRED_DRUM_NODES },
  { file: 'houses_kit.glb', maxTris: 6000, maxKB: 400, requiredNodes: REQUIRED_HOUSES_NODES },
  { file: 'cuc_bac.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'ha_noi.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'da_nang.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'can_tho.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'tp_hcm.glb', maxTris: 3500, maxKB: 250, requiredNodes: REQUIRED_TILE_NODES },
  { file: 'board_terrain_s.glb', maxTris: 18000, maxKB: 1200, requiredNodes: [] },
  // Quan co tac tay (23/12/2026): moi van chi co toi da 4 quan tren ban nen cho phep luoi day hon.
  { file: 'tokens.glb', maxTris: 30000, maxKB: 650, requiredNodes: ['TOKEN_0', 'TOKEN_1', 'TOKEN_2', 'TOKEN_3'], matRe: /^MAT_(TOKEN_[0-3]|FIX_V3)_/ },
  { file: 'sa_ban_nen.glb', maxTris: 14000, maxKB: 450, requiredNodes: [], matRe: /^MAT_SA_BAN/ },
  { file: 'xe_co.glb', maxTris: 40000, maxKB: 700, requiredNodes: ['TAU_DAU', 'TAU_TOA', 'O_TO', 'THUYEN'], matRe: /^MAT_/ },
  // Nhân vật quân cờ: tối đa 4 người trên bàn; tên khúc theo scripts/nhan_vat/README.md
  ...fs.readdirSync(path.join(MODELS_DIR, 'nhan_vat')).filter((f) => f.endsWith('.glb')).sort().map((f) => ({
    file: `nhan_vat/${f}`, maxTris: 18000, maxKB: 360, requiredNodes: ['NV', 'NV_BODY', 'NV_HEAD', 'NV_ARM_L', 'NV_ARM_R', 'NV_LEG_L', 'NV_LEG_R'], matRe: /^MAT_(CHU|FIX)_/
  })),
  // Căn phòng tải sau bàn cờ; từ bản 4.10.0 có thêm bình gốm, sách in gáy, đồng hồ, nón lá và ánh sáng nướng theo đỉnh
  { file: 'room_dong_duong.glb', maxTris: 50000, maxKB: 2000, requiredNodes: [] },
  { file: 'do_ban.glb', maxTris: 14000, maxKB: 260, requiredNodes: ['TRA', 'THAM_HIEM', 'DEN', 'SO_TAY', 'KIM', 'LUA'], matRe: /^BAN_(DO|KINH|LUA)$/ }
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
  const unknownMats = info.materialNames.filter((name) => !ALLOWED_MATERIALS.has(name) && !(t.matRe && t.matRe.test(name)));
  const trisOk = info.triangles > 0 && info.triangles <= t.maxTris;
  const sizeOk = info.sizeKB <= t.maxKB && info.zeroNormals === 0;
  const nodesOk = missingNodes.length === 0;
  const matsOk = ALLOWED_MATERIALS.size > 0 && unknownMats.length === 0;
  const pass = trisOk && sizeOk && nodesOk && matsOk;

  if (!pass) allOk = false;
  console.log(
    `${pass ? 'PASS' : 'FAIL'}  | ${info.file.padEnd(25)} | ${String(info.triangles).padStart(5)} / ${String(t.maxTris).padStart(5)} tris | ${String(info.sizeKB).padStart(6)} / ${String(t.maxKB).padStart(6)} KB | Nodes: ${nodesOk ? 'ĐỦ' : 'THIẾU: ' + missingNodes.slice(0, 4).join(',')} | Mats: ${matsOk ? `${info.materialNames.length} MAT_* chuẩn` : 'LẠ: ' + unknownMats.join(',')}`
  );
}

// Kiểm toán bổ sung cho toàn bộ công trình thật trong public/models/landmarks & public/models/specials
const EXTRA_GROUPS = [
  { subDir: 'specials', maxTris: 12000, maxKB: 450, maxBox: 2.15 },
  { subDir: 'landmarks', maxTris: 12000, maxKB: 450, maxBox: 2.0 }
];
for (const grp of EXTRA_GROUPS) {
  const subPath = path.join(MODELS_DIR, grp.subDir);
  if (!fs.existsSync(subPath)) continue;
  const files = fs.readdirSync(subPath).filter((f) => f.endsWith('.glb')).sort();
  if (files.length === 0) continue;
  console.log(`\n--- Kiểm toán công trình thật (${grp.subDir}/: ${files.length} files) ---`);
  for (const f of files) {
    const fullPath = path.join(subPath, f);
    const info = inspectGlb(fullPath);
    const trisOk = info.triangles > 0 && info.triangles <= grp.maxTris;
    const sizeOk = info.sizeKB <= grp.maxKB && info.zeroNormals === 0;
    const badMats = info.materialNames.filter(
      (n) => !ALLOWED_MATERIALS.has(n) && !n.startsWith('MAT_') && !n.startsWith('PBR_')
    );
    const matsOk = info.materialNames.length > 0 && badMats.length === 0;
    const b = info.bounds;
    const boundsOk = Boolean(
      b &&
      b.w > 0.05 && b.h > 0.05 && b.d > 0.05 &&
      b.w <= grp.maxBox && b.d <= grp.maxBox && b.h <= grp.maxBox &&
      b.minY >= -0.18 && b.minY <= 0.12
    );
    const pass = trisOk && sizeOk && matsOk && boundsOk;
    if (!pass) allOk = false;
    const dimTxt = b ? `${b.w}x${b.d}x${b.h} (y0=${b.minY})` : 'no-bounds';
    console.log(
      `${pass ? 'PASS' : 'FAIL'}  | ${(grp.subDir + '/' + f).padEnd(28)} | ${String(info.triangles).padStart(5)} / ${String(grp.maxTris).padStart(5)} tris | ${String(info.sizeKB).padStart(6)} / ${String(grp.maxKB).padStart(6)} KB | ${dimTxt} | Mats: ${matsOk ? info.materialNames.length : 'LẠ: ' + badMats.join(',')}`
    );
  }
}

if (!allOk) {
  console.error('\n[audit_glb] CÓ MỤC CHƯA ĐẠT!');
  process.exit(1);
}
console.log('\n[audit_glb] MỌI MỤC ĐẠT 100%!');
