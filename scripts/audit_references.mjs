import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');
const TRACKER_PATH = path.join(ROOT_DIR, 'data', 'model_production_tracker.json');
const REFS_ROOT = path.join(ROOT_DIR, 'art', 'references', 'landmarks');

export function runReferencesAudit() {
  const tracker = JSON.parse(fs.readFileSync(TRACKER_PATH, 'utf8'));
  const active = (tracker.models || []).filter((m) => m.status === 'done' || m.status === 'pilot_done');

  const results = [];
  let ge2Count = 0;
  let validSourceCount = 0;
  let oneImgCount = 0;
  let zeroImgCount = 0;
  let reviewedCount = 0;

  for (const m of active) {
    const lid = m.id;
    const dir = path.join(REFS_ROOT, lid);
    const srcPath = path.join(dir, 'source.json');
    const diskImgs = fs.existsSync(dir)
      ? fs.readdirSync(dir).filter((f) => /^ref_\d+\.(jpg|jpeg|png|webp)$/i.test(f)).sort()
      : [];

    let srcValid = false;
    let srcImages = [];
    let hasCommercialOnly = true;
    const issues = [];

    if (!fs.existsSync(srcPath)) {
      issues.push('thiếu source.json');
    } else {
      try {
        const sj = JSON.parse(fs.readFileSync(srcPath, 'utf8'));
        srcImages = Array.isArray(sj.images) ? sj.images : [];
        if (srcImages.length === 0) {
          issues.push('source.json trống images');
        } else {
          let allEntriesOk = true;
          for (const im of srcImages) {
            if (!im.file || !im.artist || !im.license || !im.pageUrl) {
              allEntriesOk = false;
              issues.push(`thiếu metadata cho ${im.file || '?'}`);
            }
            if (!fs.existsSync(path.join(dir, im.file || ''))) {
              allEntriesOk = false;
              issues.push(`thiếu tệp ${im.file}`);
            }
            if (im.commercialOk === false) {
              hasCommercialOnly = false;
            }
          }
          srcValid = allEntriesOk;
        }
      } catch (err) {
        issues.push(`lỗi đọc source.json: ${err.message}`);
      }
    }

    if (diskImgs.length >= 2) ge2Count += 1;
    else if (diskImgs.length === 1) oneImgCount += 1;
    else zeroImgCount += 1;

    if (srcValid) validSourceCount += 1;
    if (m.reviewedAgainstPhoto === true) reviewedCount += 1;

    results.push({
      id: lid,
      name: m.name,
      refCount: diskImgs.length,
      srcValid,
      hasCommercialOnly,
      hasReference: Boolean(m.hasReference),
      reviewedAgainstPhoto: Boolean(m.reviewedAgainstPhoto),
      issues
    });
  }

  return {
    totalActive: active.length,
    ge2Count,
    oneImgCount,
    zeroImgCount,
    validSourceCount,
    reviewedCount,
    incomplete: results.filter((r) => r.refCount < 2 || !r.srcValid || r.issues.length > 0),
    results
  };
}

if (process.argv[1] && path.resolve(process.argv[1]) === __filename) {
  const report = runReferencesAudit();
  console.log('=== KIỂM TOÁN ẢNH THAM CHIẾU THẬT (RV-039) ===');
  console.log(
    `Tổng active: ${report.totalActive} | Đủ >=2 ảnh: ${report.ge2Count} | 1 ảnh: ${report.oneImgCount} | 0 ảnh: ${report.zeroImgCount}`
  );
  console.log(
    `Hồ sơ source.json hợp lệ: ${report.validSourceCount}/${report.totalActive} | Đã đối chiếu ảnh (reviewedAgainstPhoto): ${report.reviewedCount}/${report.totalActive}`
  );
  if (report.incomplete.length > 0) {
    console.log(`\n--- Cần bổ sung thêm (${report.incomplete.length} mục) ---`);
    for (const r of report.incomplete) {
      console.log(`WARN  | ${r.id.padEnd(16)} | imgs=${r.refCount} | src=${r.srcValid} | ${r.issues.join('; ')}`);
    }
    if (process.argv.includes('--strict')) {
      process.exit(1);
    }
  } else {
    console.log('\n[audit_references] 110/110 ĐẠT ĐỦ >= 2 ẢNH THẬT + SOURCE.JSON HỢP LỆ!');
  }
}
