import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadBrand, buildWebManifest, injectBrandHtml } from './generate_brand_manifest.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');

const RUNTIME_MODELS = [
  'board_tabletop_56.glb',
  'vietnam_provinces_34.glb',
  'bronze_drum_wheel.glb',
  'room_dong_duong.glb',
  'houses_kit.glb',
  'tokens.glb'
];

const RUNTIME_DATA_FILES = [
  'brand.json',
  'board_graph.json',
  'journey_cards.json',
  'landmarks_lore.json',
  'landmark_models_manifest.json',
  'asset_licenses.json',
  'learning_objectives.json',
  'province_lifted_layout.json'
];

const RUNTIME_ENGINE_FILES = [
  'GraphBoardCore.mjs',
  'GraphGameEngineCore.mjs',
  'LocalClientCore.mjs'
];

function parseOutArg() {
  const idx = process.argv.indexOf('--out');
  if (idx !== -1 && process.argv[idx + 1]) {
    return path.resolve(process.cwd(), process.argv[idx + 1]);
  }
  return path.resolve(REPO_ROOT, 'dist-pages');
}

function copyDirRecursive(srcDir, dstDir, skipNames = new Set()) {
  if (!fs.existsSync(srcDir)) return;
  fs.mkdirSync(dstDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    if (skipNames.has(entry.name)) continue;
    const srcPath = path.join(srcDir, entry.name);
    const dstPath = path.join(dstDir, entry.name);
    if (entry.isDirectory()) {
      copyDirRecursive(srcPath, dstPath, skipNames);
    } else if (entry.isFile()) {
      fs.copyFileSync(srcPath, dstPath);
    }
  }
}

function copyFileEnsureDir(srcFile, dstFile) {
  fs.mkdirSync(path.dirname(dstFile), { recursive: true });
  fs.copyFileSync(srcFile, dstFile);
}

function measureDir(dir) {
  let files = 0;
  let bytes = 0;
  const walk = (cur) => {
    for (const entry of fs.readdirSync(cur, { withFileTypes: true })) {
      const p = path.join(cur, entry.name);
      if (entry.isDirectory()) walk(p);
      else if (entry.isFile()) {
        files += 1;
        bytes += fs.statSync(p).size;
      }
    }
  };
  walk(dir);
  return { files, bytes };
}

function normalizeManifestUrls(srcManifestPath, dstManifestPath) {
  const raw = JSON.parse(fs.readFileSync(srcManifestPath, 'utf8'));
  const norm = (u) => (typeof u === 'string' && u.startsWith('/') ? `.${u}` : u);
  const out = {};
  for (const [key, val] of Object.entries(raw)) {
    out[key] = {
      ...val,
      cardUrl: norm(val?.cardUrl),
      tileUrl: norm(val?.tileUrl)
    };
  }
  fs.mkdirSync(path.dirname(dstManifestPath), { recursive: true });
  fs.writeFileSync(dstManifestPath, JSON.stringify(out, null, 2) + '\n', 'utf8');
}

function main() {
  const outDir = parseOutArg();
  if (outDir === REPO_ROOT) {
    throw new Error('Thư mục xuất không được trùng với thư mục gốc repo.');
  }

  fs.rmSync(outDir, { recursive: true, force: true });
  fs.mkdirSync(outDir, { recursive: true });

  // 1. HTML, manifest (sinh động từ data/brand.json) & .nojekyll
  const brand = loadBrand();
  const rawIndexHtml = fs.readFileSync(path.join(REPO_ROOT, 'public/index.html'), 'utf8');
  fs.writeFileSync(path.join(outDir, 'index.html'), injectBrandHtml(rawIndexHtml, brand), 'utf8');
  fs.writeFileSync(
    path.join(outDir, 'manifest.json'),
    JSON.stringify(buildWebManifest(brand), null, 2) + '\n',
    'utf8'
  );
  fs.writeFileSync(path.join(outDir, '.nojekyll'), '', 'utf8');

  // 2. App JS/CSS, Assets, Vendor Three.js & Proto 2D
  copyDirRecursive(path.join(REPO_ROOT, 'public/app'), path.join(outDir, 'app'));
  copyDirRecursive(path.join(REPO_ROOT, 'public/assets'), path.join(outDir, 'assets'), new Set(['card_manifest.json']));
  normalizeManifestUrls(
    path.join(REPO_ROOT, 'public/assets/card_manifest.json'),
    path.join(outDir, 'assets/card_manifest.json')
  );
  copyDirRecursive(path.join(REPO_ROOT, 'public/vendor'), path.join(outDir, 'vendor'));
  copyDirRecursive(path.join(REPO_ROOT, 'public/proto'), path.join(outDir, 'proto'));

  // 2b. Trang quét bàn in /ar đang chạy thử: chỉ đưa vào bản xem thử, KHÔNG vào bản chính cho tới khi thầy Linh duyệt
  const withAr = process.argv.includes('--with-ar') || process.env.VERCEL_ENV === 'preview';
  if (withAr) {
    copyDirRecursive(path.join(REPO_ROOT, 'public/ar'), path.join(outDir, 'ar'));
    copyFileEnsureDir(path.join(REPO_ROOT, 'data/ar_board_spec.json'), path.join(outDir, 'data/ar_board_spec.json'));
  }

  // 3. Các file .glb runtime cần thiết (bỏ các .glb legacy không dùng ở runtime)
  for (const modelName of RUNTIME_MODELS) {
    const srcModel = path.join(REPO_ROOT, 'public/models', modelName);
    if (!fs.existsSync(srcModel)) {
      throw new Error(`Thiếu file mô hình runtime bắt buộc: ${srcModel}`);
    }
    copyFileEnsureDir(srcModel, path.join(outDir, 'models', modelName));
  }
  copyDirRecursive(path.join(REPO_ROOT, 'public/models/landmarks'), path.join(outDir, 'models/landmarks'));
  copyDirRecursive(path.join(REPO_ROOT, 'public/models/specials'), path.join(outDir, 'models/specials'));

  // 4. Preset, JSON dữ liệu & Engine Core thuần trình duyệt
  copyFileEnsureDir(path.join(REPO_ROOT, 'art/preset.json'), path.join(outDir, 'art/preset.json'));
  for (const dataName of RUNTIME_DATA_FILES) {
    copyFileEnsureDir(path.join(REPO_ROOT, 'data', dataName), path.join(outDir, 'data', dataName));
  }
  for (const engineName of RUNTIME_ENGINE_FILES) {
    copyFileEnsureDir(path.join(REPO_ROOT, 'src/engine', engineName), path.join(outDir, 'engine', engineName));
  }

  // 5. Mọi tệp mà mã giao diện gọi thẳng đều phải có trong gói (trước đây sót tệp phòng 3D mà không ai báo)
  const missing = new Set();
  for (const jsName of fs.readdirSync(path.join(outDir, 'app')).filter((n) => n.endsWith('.js') || n.endsWith('.css'))) {
    const src = fs.readFileSync(path.join(outDir, 'app', jsName), 'utf8');
    for (const m of src.matchAll(/\.{1,2}\/((?:models|assets|data|art|vendor|engine)\/[\w./-]+\.(?:glb|json|webp|png|jpg|svg|mp3|woff2|mjs))/g)) {
      if (!fs.existsSync(path.join(outDir, m[1]))) missing.add(`${m[1]} (${jsName})`);
    }
  }
  if (missing.size) throw new Error(`Gói web thiếu tệp mà giao diện cần: ${[...missing].join(', ')}`);

  const stats = measureDir(outDir);
  const mb = (stats.bytes / (1024 * 1024)).toFixed(2);
  console.log(`[build_gh_pages] Đã đóng gói thành công vào: ${outDir}`);
  console.log(`[build_gh_pages] Tổng số file: ${stats.files} | Tổng dung lượng: ${mb} MB`);
  // Các mô hình High-Detail được lazy-load theo từng tỉnh nên giữ ngưỡng tổng 55 MB (GitHub Pages giới hạn 1 GB)
  // Trang /ar chạy thử không tính vào ngưỡng của bản chính
  const arBytes = withAr ? measureDir(path.join(outDir, 'ar')).bytes : 0;
  if (stats.bytes - arBytes > 55 * 1024 * 1024) {
    throw new Error(`Dung lượng gói GitHub Pages (${mb} MB) vượt ngưỡng an toàn 55 MB!`);
  }
}

main();
