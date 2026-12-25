// Đo hình bao thật của 102 khối công trình (sau khi lược cảnh quan) và hình mảnh 34 tỉnh, làm đầu vào cho xep_cong_trinh.py.
// Chạy: npm start (cổng 3001), rồi NODE_PATH=$(npm root -g) node scripts/sa_ban/do_khoi_cong_trinh.cjs <tệp ra.json>
const { chromium } = require('playwright');
const fs = require('fs');
const { ARGS, URL } = require('../phim/chung.js');

(async () => {
  const out = process.argv[2];
  if (!out) throw new Error('thiếu tên tệp ra');
  const browser = await chromium.launch({ args: ARGS });
  const page = await browser.newPage({ viewport: { width: 320, height: 240 } });
  await page.route(/fonts\.g/, (r) => r.abort());
  await page.goto(`${URL}/?qa=pilot1&s=3&ban=day`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__monopolyScene?.provinceDiorama.size > 30, null, { timeout: 180000 });
  const data = await page.evaluate(async () => {
    const s = window.__monopolyScene;
    s.renderer.render = () => {};
    if (s.composer) s.composer.render = () => {};
    const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const hull = (pts) => {
      const P = pts.map((q) => [+q[0].toFixed(3), +q[2].toFixed(3)]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      const half = (Q) => {
        const r = [];
        for (const q of Q) {
          while (r.length > 1 && cross(r[r.length - 2], r[r.length - 1], q) <= 0) r.pop();
          r.push(q);
        }
        r.pop();
        return r;
      };
      return half(P).concat(half(P.slice().reverse()));
    };
    const res = { box: {}, prov: {} };
    for (const [id, d] of s.provinceDiorama) {
      const a = d.mesh.geometry.attributes.position;
      const u = d.mesh.geometry.attributes.uv;
      res.prov[id] = {
        pos: Array.from(a.array, (v) => +v.toFixed(4)),
        uvy: Array.from({ length: a.count }, (_, i) => +u.getY(i).toFixed(4)),
        idx: [...d.mesh.geometry.index.array]
      };
      for (const lv of [1, 2, 3]) {
        const key = `${id}_l${lv}`;
        const box = new s.scene.constructor();
        await s._mountRealModelIntoSlot(box, s.modelUrlFor(key), 1, id, { mapCoreOnly: true, fitFootprint: 1, fitMaxHeight: 0 });
        box.updateMatrixWorld(true);
        const v = new s.camera.position.constructor();
        const pts = [];
        box.traverse((m) => {
          if (!m.isMesh || m.material?.name === 'MAT_SHADOW_PROXY') return;
          const p = m.geometry.attributes.position;
          for (let i = 0; i < p.count; i++) {
            v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld);
            pts.push([v.x, v.y, v.z]);
          }
        });
        if (!pts.length) throw new Error(`không tải được khối ${key}`);
        res.box[key] = { h: +(Math.max(...pts.map((q) => q[1])) - Math.min(...pts.map((q) => q[1]))).toFixed(3), hull: hull(pts) };
      }
    }
    return res;
  });
  fs.writeFileSync(out, JSON.stringify(data));
  console.log(Object.keys(data.box).length, 'khối,', Object.keys(data.prov).length, 'tỉnh');
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
