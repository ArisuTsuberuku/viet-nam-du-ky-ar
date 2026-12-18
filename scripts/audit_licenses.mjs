import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');
const LICENSES_PATH = path.join(REPO_ROOT, 'data', 'asset_licenses.json');

const ASSET_EXTS = new Set([
  '.webp',
  '.png',
  '.jpg',
  '.jpeg',
  '.svg',
  '.mp3',
  '.wav',
  '.ogg',
  '.ttf',
  '.otf',
  '.woff',
  '.woff2',
  '.glb',
  '.gltf'
]);

const REQUIRED_FIELDS = ['file', 'type', 'source', 'author', 'license', 'commercialOk'];
const ALLOWED_TYPES = new Set(['photo', 'card', 'audio', 'font', 'model', 'texture', 'vector', 'data', 'library']);

function toPosix(p) {
  return p.replace(/\\/g, '/');
}

function collectDiskAssets() {
  const found = [];

  function walk(dirRel) {
    const absDir = path.join(REPO_ROOT, dirRel);
    if (!fs.existsSync(absDir)) return;
    for (const ent of fs.readdirSync(absDir, { withFileTypes: true })) {
      const childRel = toPosix(path.join(dirRel, ent.name));
      if (ent.isDirectory()) {
        if (childRel === 'public/vendor') continue;
        walk(childRel);
      } else if (ent.isFile() && ASSET_EXTS.has(path.extname(ent.name).toLowerCase())) {
        found.push(childRel);
      }
    }
  }

  walk('public');
  walk('art/fonts');
  if (fs.existsSync(path.join(REPO_ROOT, 'data', 'vn_provinces_34_simplified.json'))) {
    found.push('data/vn_provinces_34_simplified.json');
  }
  if (fs.existsSync(path.join(REPO_ROOT, 'public', 'vendor', 'three'))) {
    found.push('public/vendor/three/');
  }

  return found.sort();
}

export function runLicenseAudit({ allowPending = false } = {}) {
  if (!fs.existsSync(LICENSES_PATH)) {
    throw new Error(`Thiếu tệp hồ sơ giấy phép: ${LICENSES_PATH}`);
  }
  const data = JSON.parse(fs.readFileSync(LICENSES_PATH, 'utf8'));
  const entries = Array.isArray(data.assets) ? data.assets : [];

  const diskAssets = collectDiskAssets();
  const diskSet = new Set(diskAssets);

  const entryMap = new Map();
  const duplicates = [];
  const invalidEntries = [];
  const orphanEntries = [];
  const pendingCommercial = [];

  for (const item of entries) {
    const fileKey = toPosix(String(item?.file || ''));
    if (!fileKey) {
      invalidEntries.push('(thiếu trường file)');
      continue;
    }
    if (entryMap.has(fileKey)) {
      duplicates.push(fileKey);
    }
    entryMap.set(fileKey, item);

    const missingFields = REQUIRED_FIELDS.filter((k) => item[k] === undefined || item[k] === null || item[k] === '');
    if (missingFields.length > 0) {
      invalidEntries.push(`${fileKey}: thiếu [${missingFields.join(', ')}]`);
    }
    if (!ALLOWED_TYPES.has(item.type)) {
      invalidEntries.push(`${fileKey}: type không hợp lệ (${item.type})`);
    }
    if (typeof item.commercialOk !== 'boolean') {
      invalidEntries.push(`${fileKey}: commercialOk phải là boolean`);
    }
    const absTarget = path.join(REPO_ROOT, fileKey.replace(/\/$/, ''));
    if (!fs.existsSync(absTarget)) {
      orphanEntries.push(fileKey);
    }
    if (item.commercialOk === false) {
      pendingCommercial.push(item);
    }
  }

  const missingEntries = diskAssets.filter((f) => !entryMap.has(f));
  const coverageOk =
    missingEntries.length === 0 &&
    orphanEntries.length === 0 &&
    duplicates.length === 0 &&
    invalidEntries.length === 0;
  const commercialReady = coverageOk && pendingCommercial.length === 0;
  const passed = allowPending ? coverageOk : commercialReady;

  return {
    totalDiskAssets: diskAssets.length,
    totalEntries: entries.length,
    missingEntries,
    orphanEntries,
    duplicates,
    invalidEntries,
    pendingCommercial,
    okCount: entries.length - pendingCommercial.length,
    coverageOk,
    commercialReady,
    passed
  };
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === __filename;
if (isMain) {
  const allowPending = process.argv.includes('--allow-pending');
  const res = runLicenseAudit({ allowPending });

  console.log('=== KIỂM TOÁN HỒ SƠ GIẤY PHÉP TÀI NGUYÊN (RV-023) ===');
  console.log(
    `Tài nguyên quét thấy: ${res.totalDiskAssets} | Hồ sơ ghi nhận: ${res.totalEntries} | Đủ điều kiện thương mại: ${res.okCount} | Chờ xác minh (commercialOk=false): ${res.pendingCommercial.length}`
  );

  if (res.missingEntries.length > 0) {
    console.error(`\n[LỖI] Thiếu hồ sơ cho ${res.missingEntries.length} tệp:`);
    res.missingEntries.slice(0, 20).forEach((f) => console.error(`  - ${f}`));
  }
  if (res.orphanEntries.length > 0) {
    console.error(`\n[LỖI] Có ${res.orphanEntries.length} mục trỏ tới tệp không còn tồn tại:`);
    res.orphanEntries.slice(0, 20).forEach((f) => console.error(`  - ${f}`));
  }
  if (res.duplicates.length > 0) {
    console.error(`\n[LỖI] Trùng lặp mục: ${res.duplicates.join(', ')}`);
  }
  if (res.invalidEntries.length > 0) {
    console.error(`\n[LỖI] Sai cấu trúc trường:`);
    res.invalidEntries.slice(0, 20).forEach((m) => console.error(`  - ${m}`));
  }

  if (res.pendingCommercial.length > 0) {
    const byType = new Map();
    for (const item of res.pendingCommercial) {
      byType.set(item.type, (byType.get(item.type) || 0) + 1);
    }
    const breakdown = Array.from(byType.entries())
      .map(([k, v]) => `${k}: ${v}`)
      .join(', ');
    console.log(`\n[CẢNH BÁO GATE] Còn ${res.pendingCommercial.length} mục commercialOk=false (${breakdown}) cần hoàn thiện nguồn gốc trước phát hành thương mại.`);
  }

  if (!res.passed) {
    console.error('\n[audit_licenses] CHƯA ĐẠT GATE PHÁP LÍ (dùng --allow-pending để kiểm tra độ phủ 100% hồ sơ).');
    process.exit(1);
  }
  console.log(`\n[audit_licenses] PASS (${allowPending ? 'độ phủ 100% hồ sơ' : '100% đủ điều kiện thương mại'}).`);
}
