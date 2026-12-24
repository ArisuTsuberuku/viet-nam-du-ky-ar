/**
 * stageReady.js — Chuẩn bị xong cả cảnh rồi mới mở màn vào ván.
 *
 * Trước đây ván chạy ngay khi có bàn cờ: phòng, đồ trên bàn, khối ở ô chức năng hiện dần trong lúc bot đã quay, và mỗi thứ
 * hiện ra lần đầu lại làm khựng hình vì card đồ hoạ phải dịch shader, nhận ảnh vân ngay lúc đó. Ở đây mọi việc ấy làm sau
 * tấm màn chờ. Luôn có giới hạn thời gian và nút "Vào luôn", mạng yếu không bao giờ bị kẹt.
 */
import * as THREE from 'three';
import { imagesSettled } from './textureRetry.js?v=2';

const LIMIT = 25000; // quá mức này thì vào ván, phần còn thiếu hiện dần như trước
const SKIP_AFTER = 6000;
const pause = (ms) => new Promise((done) => { setTimeout(done, ms); });
const frame = () => new Promise((done) => {
  // Thẻ trình duyệt bị ẩn thì không có khung hình nào, đừng đợi mãi
  const t = setTimeout(done, 400);
  requestAnimationFrame(() => { clearTimeout(t); done(performance.now()); });
});

/** Mọi ảnh vân đang dùng trong cảnh, kể cả ảnh nằm trong tham số shader riêng. */
export function texturesOf(root) {
  const out = new Set();
  const add = (v) => { if (v?.isTexture && !v.isRenderTargetTexture) out.add(v); };
  root.traverse((o) => {
    for (const m of [o.material, o.customDepthMaterial].flat()) {
      if (!m) continue;
      for (const v of Object.values(m)) add(v);
      for (const u of Object.values(m.uniforms || {})) [u?.value].flat().forEach(add);
    }
  });
  return [...out];
}

/** Dịch sẵn shader, đưa sẵn ảnh vân và lưới lên card đồ hoạ, rồi đợi hình chạy đều. */
async function warmUp(scene, live) {
  const { renderer, camera } = scene;
  const target = scene.useComposer && scene.composer ? scene.composer.readBuffer : null;
  const before = renderer.getRenderTarget();
  renderer.setRenderTarget(target); // shader vẽ vào khung trung gian khác shader vẽ thẳng ra màn hình
  let compiled;
  try { compiled = renderer.compileAsync(scene.scene, camera); } finally { renderer.setRenderTarget(before); }
  await Promise.race([compiled, pause(8000)]);
  let t0 = performance.now();
  for (const t of texturesOf(scene.scene)) {
    if (!live()) return;
    const img = t.image;
    if (!t.version || !img || (img instanceof HTMLImageElement && !img.complete)) continue;
    renderer.initTexture(t);
    if (performance.now() - t0 > 12) { await pause(0); t0 = performance.now(); }
  }
  // Vẽ một lượt cả những thứ đang nằm ngoài khung nhìn (phần phòng sau lưng máy quay)
  const hidden = [];
  scene.scene.traverse((o) => { if (o.frustumCulled && (o.isMesh || o.isPoints || o.isLine)) { o.frustumCulled = false; hidden.push(o); } });
  scene.setCovered(false);
  await frame();
  await frame();
  hidden.forEach((o) => { o.frustumCulled = true; });
  const end = performance.now() + 1500;
  let last = await frame(), smooth = 0;
  while (live() && smooth < 5 && performance.now() < end) {
    const now = await frame();
    smooth = now - last < 45 ? smooth + 1 : 0;
    last = now;
  }
}

/** Việc cần xong trước khi mở màn. Việc nào hỏng thì bỏ qua, không giữ người chơi lại. */
export async function prepareStage(scene, { onStep = () => {}, live = () => true } = {}) {
  const jobs = [
    ['Dọn phòng, kê bàn', scene._roomPromise],
    ['Bày đồ lên bàn', scene._propsPromise],
    ['Mời người chơi vào chỗ', scene.playersReady()],
    ['Dựng các ô trên bàn cờ', scene.specialsReady()]
  ];
  let done = 0;
  const total = jobs.length + 2;
  onStep(jobs[0][0], 0);
  const left = new Set(jobs.map(([name]) => name));
  await Promise.all(jobs.map(([name, job]) => Promise.resolve(job).catch(() => null).then(() => {
    left.delete(name);
    onStep([...left][0] || 'Treo tranh, trải bản đồ', ++done / total);
  })));
  await imagesSettled();
  if (!live()) return;
  onStep('Lên đèn', ++done / total);
  await warmUp(scene, live);
  onStep('Mời vào bàn', 1);
}

/** Tấm màn chờ che kín khung 3D. */
export class StageCurtain {
  constructor(brandName) { this.brandName = brandName; }

  open(scene) {
    if (this.el) return;
    this.scene = scene;
    scene?.setCovered(true);
    const el = (this.el = document.createElement('div'));
    el.className = 'man-cho';
    el.setAttribute('role', 'status');
    el.innerHTML = '<b></b><div class="man-cho-thanh"><i></i></div><span></span><button type="button" class="btn btn-ghost" hidden>Vào luôn</button>';
    el.querySelector('b').textContent = this.brandName() || '';
    this.step('Bày bàn cờ', 0.04);
    document.body.appendChild(el);
  }

  step(text, ratio) {
    if (!this.el) return;
    this.el.querySelector('span').textContent = `${text}…`;
    this.el.querySelector('i').style.transform = `scaleX(${Math.max(0.04, ratio)})`;
  }

  /** Đợi cảnh xong rồi vén màn; người chơi bấm "Vào luôn" hoặc hết giờ thì vào ngay. */
  async wait(scene, limit = LIMIT) {
    this.open(scene);
    let live = true;
    const button = this.el.querySelector('button');
    const skipTimer = setTimeout(() => { button.hidden = false; }, SKIP_AFTER);
    let limitTimer;
    try {
      await Promise.race([
        prepareStage(scene, { onStep: (t, r) => live && this.step(t, r), live: () => live }),
        new Promise((done) => { button.onclick = done; limitTimer = setTimeout(done, limit); })
      ]);
    } catch (e) {
      console.warn('Chuẩn bị cảnh chưa trọn, vẫn vào ván', e);
    } finally {
      live = false;
      clearTimeout(skipTimer);
      clearTimeout(limitTimer);
      this.close();
    }
  }

  close() {
    const { el } = this;
    if (!el) return;
    this.el = null;
    this.scene?.setCovered(false);
    el.classList.add('xong');
    setTimeout(() => el.remove(), 450);
  }
}
