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
  'do_ban.glb',
  'houses_kit.glb',
  'tokens.glb',
  'sa_ban_nen.glb',
  'xe_co.glb'
];

const MODEL_GROUPS = ['landmarks', 'specials', 'nhan_vat'];

const RUNTIME_DATA_FILES = [
  'brand.json',
  'board_graph.json',
  'journey_cards.json',
  'landmarks_lore.json',
  'landmark_models_manifest.json',
  'asset_licenses.json',
  'learning_objectives.json',
  'province_lessons.json',
  'characters.json',
  'province_lifted_layout.json',
  'quiz_bank.json'
];

const RUNTIME_ENGINE_FILES = [
  'GraphBoardCore.mjs',
  'GraphGameEngineCore.mjs',
  'HeldCards.mjs',
  'QuizMode.mjs',
  'YearCalendar.mjs',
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

/**
 * Nén mọi khối 3D vào gói web (xem tools/nen_glb.mjs). Tệp gốc trong public/models/ giữ nguyên.
 * Thiếu thư viện nén thì vẫn đóng gói bằng tệp gốc để không chặn việc phát hành, nhưng báo rõ.
 */
async function packModels(outDir) {
  const srcRoot = path.join(REPO_ROOT, 'public/models');
  const dstRoot = path.join(outDir, 'models');
  const versions = {};
  const grouped = MODEL_GROUPS.flatMap((dir) => fs.readdirSync(path.join(srcRoot, dir)).filter((f) => f.endsWith('.glb')).sort().map((f) => `${dir}/${f}`));
  for (const name of RUNTIME_MODELS) {
    if (!fs.existsSync(path.join(srcRoot, name))) throw new Error(`Thiếu file mô hình runtime bắt buộc: ${name}`);
  }
  let nen;
  try {
    nen = await import('./nen_glb.mjs');
    await nen.readyEncoders();
  } catch (err) {
    console.warn(`[build_gh_pages] CẢNH BÁO: không nén được mô hình (${err.message}). Chạy "npm install --include=dev" rồi đóng gói lại.`);
    for (const rel of [...RUNTIME_MODELS, ...grouped]) copyFileEnsureDir(path.join(srcRoot, rel), path.join(dstRoot, rel));
    return { versions };
  }

  const write = (rel, buf) => {
    const p = path.join(dstRoot, rel);
    fs.mkdirSync(path.dirname(p), { recursive: true });
    fs.writeFileSync(p, buf);
  };
  let before = 0;
  let after = 0;
  let liteBytes = 0;
  const buffers = new Map(grouped.map((rel) => [rel, fs.readFileSync(path.join(srcRoot, rel))]));

  // Ảnh vân có mặt trong từ hai khối trở lên chỉ giao cho trình duyệt một lần
  const uses = new Map();
  for (const buf of buffers.values()) {
    for (const im of new Map(nen.listImages(buf).map((x) => [x.hash, x])).values()) {
      if (!uses.has(im.hash)) uses.set(im.hash, { ...im, n: 0 });
      uses.get(im.hash).n += 1;
    }
  }
  const sharedUris = new Map();
  for (const im of uses.values()) {
    if (im.n < 2) continue;
    const file = `${im.name.replace(/[^\w-]+/g, '_')}-${im.hash}.webp`;
    write(`chung/${file}`, im.data);
    after += im.data.length;
    sharedUris.set(im.hash, file);
  }

  const relUris = (prefix) => new Map([...sharedUris].map(([h, f]) => [h, `${prefix}chung/${f}`]));
  for (const [rel, buf] of buffers) {
    before += buf.length;
    const full = nen.compressGlb(buf, { sharedUris: relUris('../') });
    const lite = nen.compressGlb(buf, { sharedUris: relUris('../../'), lite: true });
    write(rel, full.glb);
    write(`nhe/${rel}`, lite.glb);
    after += full.glb.length;
    liteBytes += lite.glb.length;
    versions[rel] = { version: nen.hash8(full.glb), liteVersion: nen.hash8(lite.glb), sizeKB: +(full.glb.length / 1024).toFixed(1), liteKB: +(lite.glb.length / 1024).toFixed(1) };
  }
  for (const name of RUNTIME_MODELS) {
    const buf = fs.readFileSync(path.join(srcRoot, name));
    const { glb } = nen.compressGlb(buf, { posStep: 1 / 1024, normalBits: 12 });
    write(name, glb);
    before += buf.length;
    after += glb.length;
  }
  const mb = (x) => (x / 1048576).toFixed(1);
  console.log(`[build_gh_pages] Khối 3D: ${mb(before)} MB -> ${mb(after)} MB (${sharedUris.size} ảnh vân dùng chung); bản nhẹ ${mb(liteBytes)} MB`);
  return { versions };
}

/** Ghi mã nội dung vào danh mục khối để trình duyệt không dùng nhầm bản cũ còn trong bộ nhớ đệm. */
function writeModelManifest(outDir, versions) {
  const p = path.join(outDir, 'data/landmark_models_manifest.json');
  const manifest = JSON.parse(fs.readFileSync(p, 'utf8'));
  for (const dir of MODEL_GROUPS) {
    for (const entry of Object.values(manifest[dir] || {})) {
      const rel = String(entry.url || '').replace(/^\.?\/?models\//, '');
      const v = versions[rel];
      if (!v) continue;
      entry.version = v.version;
      entry.sizeKB = v.sizeKB;
      entry.lite = `./models/nhe/${rel}?v=${v.liteVersion}`;
      entry.liteKB = v.liteKB;
    }
  }
  fs.writeFileSync(p, JSON.stringify(manifest), 'utf8');
}

/** Bỏ khoảng trắng và chú thích của three.js (tệp lớn nhất phải tải trước khi hiện được gì). */
async function minifyThree(outDir) {
  let esbuild;
  try {
    esbuild = await import('esbuild');
  } catch {
    console.warn('[build_gh_pages] CẢNH BÁO: thiếu esbuild nên three.js giữ nguyên bản chưa rút gọn.');
    return;
  }
  const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]));
  for (const file of walk(path.join(outDir, 'vendor')).filter((f) => f.endsWith('.js'))) {
    const { code } = await esbuild.transform(fs.readFileSync(file, 'utf8'), { minify: true, format: 'esm', target: 'es2022', legalComments: 'inline' });
    fs.writeFileSync(file, code, 'utf8');
  }
}

/** Báo trước cho trình duyệt các mô-đun sẽ cần, thay vì để nó dò từng tầng import qua mạng chậm. */
function injectPreload(outDir) {
  const importMap = (spec) => {
    if (spec === 'three') return 'vendor/three/three.module.js';
    if (spec.startsWith('three/addons/')) return `vendor/three/addons/${spec.slice(13)}`;
    return null;
  };
  const seen = new Map();
  const visit = (rel, url) => {
    if (seen.has(rel)) return;
    seen.set(rel, url);
    const src = fs.readFileSync(path.join(outDir, rel), 'utf8');
    for (const m of src.matchAll(/(?:^|[;}\s])(?:import|export)\s*(?:[\w$*{][^'"();]*?from\s*)?["']([^"']+)["']/g)) {
      const [spec, query = ''] = m[1].split('?');
      const mapped = importMap(spec);
      const next = mapped || (spec.startsWith('.') ? path.posix.join(path.posix.dirname(rel), spec) : null);
      if (next && fs.existsSync(path.join(outDir, next))) visit(next, `./${next}${query ? `?${query}` : ''}`);
    }
  };
  const indexPath = path.join(outDir, 'index.html');
  const html = fs.readFileSync(indexPath, 'utf8');
  const entry = html.match(/<script type="module" src="\.\/([^"?]+)(\?[^"]*)?"/);
  if (!entry) return;
  visit(entry[1], `./${entry[1]}${entry[2] || ''}`);
  const links = [...seen.values()].map((u) => `  <link rel="modulepreload" href="${u}" />`).join('\n');
  fs.writeFileSync(indexPath, html.replace('</head>', `${links}\n</head>`), 'utf8');
}

async function main() {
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
  copyDirRecursive(path.join(REPO_ROOT, 'public/icons'), path.join(outDir, 'icons'));
  copyFileEnsureDir(path.join(REPO_ROOT, 'public/favicon.ico'), path.join(outDir, 'favicon.ico'));
  copyDirRecursive(path.join(REPO_ROOT, 'public/vendor'), path.join(outDir, 'vendor'));
  copyDirRecursive(path.join(REPO_ROOT, 'public/proto'), path.join(outDir, 'proto'));

  // 2b. Trang quét bàn in /ar (thầy Linh cho đưa vào bản chính ngày 24/12/2026)
  copyDirRecursive(path.join(REPO_ROOT, 'public/ar'), path.join(outDir, 'ar'));
  copyFileEnsureDir(path.join(REPO_ROOT, 'data/ar_board_spec.json'), path.join(outDir, 'data/ar_board_spec.json'));

  // 2c. Trang tài liệu học của từng tỉnh /hoc
  copyDirRecursive(path.join(REPO_ROOT, 'public/hoc'), path.join(outDir, 'hoc'));

  // 2c. Trang soi khối 3D /kiem-tra (xem từng khối, đánh dấu lỗi)
  copyDirRecursive(path.join(REPO_ROOT, 'public/kiem-tra'), path.join(outDir, 'kiem-tra'));

  // 3. Các file .glb runtime cần thiết (bỏ các .glb legacy không dùng ở runtime), nén ngay lúc đóng gói
  const modelStats = await packModels(outDir);
  await minifyThree(outDir);

  // 4. Preset, JSON dữ liệu & Engine Core thuần trình duyệt
  copyFileEnsureDir(path.join(REPO_ROOT, 'art/preset.json'), path.join(outDir, 'art/preset.json'));
  for (const dataName of RUNTIME_DATA_FILES) {
    copyFileEnsureDir(path.join(REPO_ROOT, 'data', dataName), path.join(outDir, 'data', dataName));
  }
  for (const engineName of RUNTIME_ENGINE_FILES) {
    copyFileEnsureDir(path.join(REPO_ROOT, 'src/engine', engineName), path.join(outDir, 'engine', engineName));
  }

  writeModelManifest(outDir, modelStats.versions);
  injectPreload(outDir);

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
  if (stats.bytes > 55 * 1024 * 1024) {
    throw new Error(`Dung lượng gói GitHub Pages (${mb} MB) vượt ngưỡng an toàn 55 MB!`);
  }
}

await main();
