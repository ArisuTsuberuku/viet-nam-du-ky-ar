/**
 * Chụp chân dung nhân vật (nền trong) cho ô chọn ở sảnh: public/assets/nhan_vat/<id>.webp
 *   node scripts/nhan_vat/chan_dung.mjs [id ...]
 * Cần Playwright kèm Chromium. Áo màu người chơi tô vàng nhạt trung tính.
 */
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); } catch { playwright = require(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }

const SIZE = 256;
const HTML = `<!doctype html><body style="margin:0"><script type="importmap">{"imports":{"three":"/public/vendor/three/three.module.js","three/addons/":"/public/vendor/three/addons/"}}</script><script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
r.setSize(${SIZE * 2}, ${SIZE * 2}); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.12; document.body.append(r.domElement);
window.chup = async (file) => {
  const sc = new THREE.Scene();
  sc.add(new THREE.HemisphereLight('#f4f7ff', '#c9a987', 1.9));
  const k = new THREE.DirectionalLight('#fff1dc', 3); k.position.set(-1.2, 2.2, 2.6); sc.add(k);
  const b = new THREE.DirectionalLight('#cfe0ff', 1.4); b.position.set(2, 1.6, -1.6); sc.add(b);
  const o = (await new GLTFLoader().loadAsync(file)).scene;
  o.traverse((c) => { if (c.isMesh && c.material.name.startsWith('MAT_CHU')) c.material.color.set('#f0c25a'); });
  o.rotation.y = .32; sc.add(o);
  const cam = new THREE.PerspectiveCamera(20, 1, .1, 20);
  cam.position.set(0, .86, 2.55); cam.lookAt(0, .765, 0);
  r.render(sc, cam);
  const c = document.createElement('canvas'); c.width = c.height = ${SIZE};
  const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(r.domElement, 0, 0, ${SIZE}, ${SIZE});
  return c.toDataURL('image/webp', .84).split(',')[1];
};
document.title = 'ok';
</script>`;
const server = http.createServer((q, s) => {
  if (q.url === '/') { s.setHeader('content-type', 'text/html'); s.end(HTML); return; }
  const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { s.statusCode = 404; s.end(); return; }
  s.setHeader('content-type', f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream');
  fs.createReadStream(f).pipe(s);
}).listen(0);
const list = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/characters.json'), 'utf8')).characters;
const want = process.argv.slice(2);
const out = path.join(ROOT, 'public/assets/nhan_vat');
fs.mkdirSync(out, { recursive: true });
const browser = await playwright.chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage();
page.on('pageerror', (e) => console.error(String(e)));
await page.goto(`http://127.0.0.1:${server.address().port}/`);
await page.waitForFunction(() => document.title === 'ok');
for (const c of list) {
  if (want.length && !want.includes(c.id)) continue;
  const b64 = await page.evaluate((f) => window.chup(f), `/public/models/nhan_vat/${c.file}`);
  fs.writeFileSync(path.join(out, `${c.id}.webp`), Buffer.from(b64, 'base64'));
}
await browser.close();
server.close();
console.log('Đã chụp', fs.readdirSync(out).length, 'chân dung vào public/assets/nhan_vat/');
