import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');
const DEFAULT_BRAND_PATH = path.join(REPO_ROOT, 'data', 'brand.json');

export function loadBrand(brandPath = DEFAULT_BRAND_PATH) {
  return JSON.parse(fs.readFileSync(brandPath, 'utf8'));
}

export function buildWebManifest(brand = loadBrand()) {
  return {
    name: brand.name,
    short_name: brand.shortName || brand.name,
    description: brand.description || brand.fullProjectName,
    start_url: './',
    display: 'standalone',
    background_color: '#111827',
    theme_color: '#f5b82e',
    orientation: 'any',
    lang: 'vi',
    // Icon vẽ bằng tools/build_site_icon.py; bản đồ nằm trong vùng an toàn nên dùng được cả khi máy cắt tròn
    icons: [192, 512].flatMap((size) => ['any', 'maskable'].map((purpose) => ({
      src: `./icons/icon-${size}.png`,
      sizes: `${size}x${size}`,
      type: 'image/png',
      purpose
    })))
  };
}

export function injectBrandHtml(html, brand = loadBrand()) {
  let out = String(html || '');
  out = out.replace(/<title>[\s\S]*?<\/title>/i, `<title>${brand.name} — Bàn Cờ 56 Ô & Sa Bàn 34 Tỉnh</title>`);
  return out;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === __filename;
if (isMain) {
  const outIdx = process.argv.indexOf('--out');
  const outPath =
    outIdx !== -1 && process.argv[outIdx + 1]
      ? path.resolve(process.cwd(), process.argv[outIdx + 1])
      : path.join(REPO_ROOT, 'dist-pages', 'manifest.json');
  const manifest = buildWebManifest();
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, JSON.stringify(manifest, null, 2) + '\n', 'utf8');
  console.log(`[generate_brand_manifest] Written manifest (${manifest.name}) -> ${outPath}`);
}
