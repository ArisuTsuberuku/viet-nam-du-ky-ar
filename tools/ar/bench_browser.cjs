/** So hai cách nhận mốc trên khung hình giả lập (RV-025): mốc vuông (js-aruco2 + boardPose.js) và MindAR.
 *  node tools/ar/bench_browser.cjs --frames thư-mục --method aruco|mindar [--mindar thư-mục-dist] [--target ảnh.png] [--limit N] */
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i < 0 ? d : process.argv[i + 1]; };
const ROOT = path.resolve(__dirname, '..', '..');
const MOUNT = { '/repo/': ROOT, '/frames/': path.resolve(arg('frames')), '/mindar/': path.resolve(arg('mindar', '.')), '/target/': path.dirname(path.resolve(arg('target', './x'))) };
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png' };
const server = http.createServer((q, r) => {
  const url = decodeURIComponent(q.url.split('?')[0]);
  if (url === '/') { r.setHeader('content-type', 'text/html'); r.end('<!doctype html><meta charset=utf-8>'); return; }
  const m = Object.keys(MOUNT).find((k) => url.startsWith(k));
  const f = m && path.join(MOUNT[m], url.slice(m.length));
  if (!f || !fs.existsSync(f)) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', TYPES[path.extname(f)] || 'application/octet-stream');
  fs.createReadStream(f).pipe(r);
});

(async () => {
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.error('LỖI', e.message));
  page.on('console', (m) => { if (process.env.VERBOSE) console.error(m.text()); });
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  const method = arg('method', 'aruco');
  const res = await page.evaluate(async ({ method, limit, detectWidth, targetName }) => {
    const pose = await import('/repo/public/ar/boardPose.js');
    const spec = await (await fetch('/repo/data/ar_board_spec.json')).json();
    const board = await (await fetch('/repo/data/board_graph.json')).json();
    const set = await (await fetch('/frames/frames.json')).json();
    const { width: W, height: H } = set;
    const img = async (u) => { const i = new Image(); i.src = u; await i.decode(); return i; };
    const cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    const g = cv.getContext('2d', { willReadFrequently: true });
    let find;
    if (method === 'aruco') {
      for (const s of ['cv.js', 'aruco.js']) await new Promise((ok, no) => { const e = document.createElement('script'); e.src = `/repo/public/ar/vendor/js-aruco2/${s}`; e.onload = ok; e.onerror = no; document.head.append(e); });
      await new Promise((ok) => { const e = document.createElement('script'); e.src = '/repo/public/ar/markerWorker.js'; e.onload = ok; document.head.append(e); });
      MarkerFinder.setup(spec.markers);
      const dw = detectWidth;
      const small = document.createElement('canvas');
      small.width = dw; small.height = Math.round((dw * H) / W);
      const sg = small.getContext('2d', { willReadFrequently: true });
      find = async () => {
        sg.drawImage(cv, 0, 0, small.width, small.height);
        const d = sg.getImageData(0, 0, small.width, small.height);
        const t0 = performance.now();
        const m = MarkerFinder.detect(d);
        const p = pose.estimateBoardPose(m, spec.markers.items, { width: small.width, height: small.height });
        const ms = performance.now() - t0;
        if (!p) return { ms, n: m.length };
        const k = W / small.width;
        const HH = pose.homographyFromPose(p, p.K);
        return { ms, rms: p.rms, n: m.length, edge: Math.max(...m.map((q) => Math.hypot(q.corners[0][0] - q.corners[1][0], q.corners[0][1] - q.corners[1][1]))), map: (x, y) => pose.applyHomography(HH, x, y).map((v) => v * k), f: p.focalEstimate ? p.focalEstimate * k : null, raw: (x, y) => pose.applyHomography(p.H, x, y).map((v) => v * k) };
      };
    } else {
      await import('/mindar/mindar-image.prod.js');
      const { Compiler, Controller } = window.MINDAR.IMAGE;
      const t = await img(`/target/${targetName}`);
      const c = new Compiler();
      const t1 = performance.now();
      await c.compileImageTargets([t], () => {});
      const buf = c.exportData();
      console.log('biên dịch ảnh mốc', Math.round(performance.now() - t1), 'ms', buf.byteLength, 'byte');
      const ctl = new Controller({ inputWidth: W, inputHeight: H, maxTrack: 1, onUpdate: () => {} });
      const { dimensions } = ctl.addImageTargetsFromBuffer(buf.slice().buffer);
      const [tw] = dimensions[0];
      const half = spec.sheets.A3.boardMm / 2 / spec.sheets.A3.mmPerUnit;
      const P = ctl.projectionTransform;
      find = async () => {
        const t0 = performance.now();
        const { featurePoints } = await ctl.detect(cv);
        let { modelViewTransform: M } = await ctl.match(featurePoints, 0);
        const detectMs = performance.now() - t0;
        if (M) for (let i = 0; i < 3 && M; i++) { const tr = await ctl.track(cv, M, 0); M = await ctl.trackUpdate(M, tr); }
        const ms = performance.now() - t0;
        if (!M) return { ms: detectMs, n: featurePoints.length };
        const map = (x, y) => { const u = ((x + half) / (2 * half)) * tw; const v = ((y + half) / (2 * half)) * tw; const q = M.map((r) => r[0] * u + r[1] * v + r[3]); const s = P.map((r) => r[0] * q[0] + r[1] * q[1] + r[2] * q[2]); return [s[0] / s[2], s[1] / s[2]]; };
        return { ms, n: featurePoints.length, map, raw: map };
      };
    }
    const out = [];
    for (const f of set.frames.slice(0, limit)) {
      g.drawImage(await img(`/frames/${f.file}`), 0, 0);
      const r = await find();
      const K = { f: f.f, cx: W / 2, cy: H / 2 };
      const Htrue = pose.homographyFromPose({ R: f.R, t: f.t }, K);
      const row = { ...f, R: undefined, t: undefined, ms: r.ms, n: r.n, ok: false };
      if (r.map) {
        const errs = (fn) => board.nodes.map((q) => { const p = fn(q.coords.x, q.coords.z); const b = pose.imageToBoard(Htrue, p[0], p[1]); return Math.hypot(b[0] - q.coords.x, b[1] - q.coords.z); }).sort((a, b) => a - b);
        const e = errs(r.map);
        row.med = e[28]; row.max = e[55]; row.rawMax = errs(r.raw)[55]; row.f2 = r.f; row.edge = r.edge; row.rms = r.rms;
        row.ok = row.max < 1.46; // Mọi ô lệch dưới nửa bề rộng ô
      }
      out.push(row);
    }
    return out;
  }, { method, limit: Number(arg('limit', 999)), detectWidth: Number(arg('detect', 960)), targetName: path.basename(arg('target', 'x')) });
  await browser.close();
  server.close();
  const mid = (a) => a.sort((x, y) => x - y)[Math.floor(a.length / 2)] ?? NaN;
  const show = (name, rows) => {
    const got = rows.filter((r) => r.med != null);
    console.log(`${name.padEnd(24)} n=${String(rows.length).padStart(2)}  thấy ${String(got.length).padStart(2)}  đúng ${String(rows.filter((r) => r.ok).length).padStart(2)} (${Math.round((100 * rows.filter((r) => r.ok).length) / rows.length)}%)  lệch giữa ${mid(got.map((r) => r.med)).toFixed(3)} ô xa nhất ${mid(got.map((r) => r.max)).toFixed(3)} đv  ${mid(rows.map((r) => r.ms)).toFixed(0)} ms`);
  };
  show('Tất cả', res);
  for (const key of ['distCm', 'tilt', 'light', 'cover']) for (const v of [...new Set(res.map((r) => r[key]))]) show(`${key}=${v}`, res.filter((r) => r[key] === v));
  if (arg('json')) fs.writeFileSync(arg('json'), JSON.stringify(res));
  if (process.env.VERBOSE) for (const r of res.filter((q) => !q.ok)) console.log(r.file, r.distCm, r.tilt, r.light, r.cover, 'mốc', r.n, 'max', r.max?.toFixed(2), 'raw', r.rawMax?.toFixed(2));
})();
