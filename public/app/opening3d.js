/**
 * opening3d.js — Cảnh mở màn khi vào ván: từ cửa sổ nhìn ra Tháp Rùa, máy quay lướt vào bàn cờ,
 * các tỉnh nhún lần lượt từ Bắc vào Nam, ô vòng ngoài gợn theo rồi máy dừng ở góc chơi.
 *
 * Bấm, chạm hoặc nhấn phím bất kì để bỏ qua. Người bật "giảm chuyển động" không phải xem cảnh này.
 */
import * as THREE from 'three';

const FULL = 7.2;
const SHORT = 3.6;
const ease = (x) => x * x * x * (x * (x * 6 - 15) + 10);

export class OpeningShot {
  /** @param {import('./scene3d.js').MonopolyLivingScene} scene */
  constructor(scene) {
    this.scene = scene;
    this.active = false;
    this.played = 0;
    this._look = new THREE.Vector3();
    this._stop = () => this.finish();
  }

  canPlay() {
    const s = this.scene;
    return !s.cam.reduced && !document.hidden && Boolean(s.stage?.environment) && s.provinceDiorama.size > 0;
  }

  /** Trả về Promise, xong khi máy quay dừng hoặc người chơi bỏ qua. */
  play() {
    if (this.active) return this.done;
    if (!this.canPlay()) return Promise.resolve(false);
    const s = this.scene;
    const full = this.played++ === 0;
    this.T = full ? FULL : SHORT;
    this.t = 0;
    this.active = true;
    const end = s._computeOverviewCamera();
    const tall = s._viewFrame().aspect < 1;
    const P = full
      ? [[-2, 31, 62], [6, 29, 63], [27, 21, 60], [40, 13, 37]]
      : [[24, 24, 66], [40, 14, 40]];
    const L = full
      ? [[-94, 43, -2], [-84, 38, -6], [-20, 12, -8], [2, 2, -1]]
      : [[-6, 6, -4], [2, 2, -1]];
    if (tall) {
      for (const p of P) { p[0] *= 0.8; p[2] *= 1.12; }
      // Màn hình dọc: nhìn thấp hơn và thẳng vào ô cửa có Tháp Rùa
      if (full) { L[0] = [-112, 17, 26]; L[1] = [-100, 16, 15]; L[2] = [-20, 8, -4]; }
    }
    const vec = (list) => list.map((q) => new THREE.Vector3(...q));
    this.path = new THREE.CatmullRomCurve3([...vec(P), new THREE.Vector3(...end.pos)], false, 'centripetal');
    this.look = new THREE.CatmullRomCurve3([...vec(L), new THREE.Vector3(...end.target)], false, 'centripetal');
    this.end = end;
    // Lúc máy vào tới bàn thì sóng mới chạy
    const wave = this.T * (full ? 0.5 : 0.28);
    const list = [...s.provinceDiorama.values()].map((d) => ({ d, z: d.baseZ + (d.localCenterZ || 0) })).sort((a, b) => a.z - b.z);
    this.hops = list.map((o, i) => ({ at: wave + (i / Math.max(1, list.length - 1)) * this.T * 0.26, run: () => { o.d.vY = (o.d.vY || 0) + 6.2; } }));
    const tiles = [...s.nodeVisuals.values()];
    tiles.forEach((v, i) => this.hops.push({ at: wave + 0.2 + (i / tiles.length) * this.T * 0.3, run: () => { v.bounceTimer = 0.22; } }));
    this.hops.sort((a, b) => a.at - b.at);
    s.controls.enabled = false;
    s.soundFx.bank.duck(this.T * 0.8, 0.35);
    s.soundFx.playOpening();
    this._screen(full);
    this.apply();
    this.done = new Promise((res) => { this._res = res; });
    return this.done;
  }

  _screen(full) {
    document.body.classList.add('dang-mo-man');
    const el = (this.el = document.createElement('div'));
    el.className = 'mo-man';
    el.innerHTML = `${full ? '<div class="mo-man-ten"><b></b><span></span></div>' : ''}<button type="button" class="btn btn-ghost mo-man-bo">Bỏ qua</button>`;
    if (full) {
      const { name = '', tagline = '' } = this.scene.brand;
      el.querySelector('b').textContent = name;
      el.querySelector('span').textContent = tagline;
    }
    document.body.appendChild(el);
    el.addEventListener('pointerdown', this._stop);
    window.addEventListener('keydown', this._stop);
  }

  update(dt) {
    if (!this.active) return;
    this.t += dt;
    while (this.hops.length && this.hops[0].at <= this.t) this.hops.shift().run();
    this.apply();
    if (this.t >= this.T) this.finish();
  }

  apply() {
    const u = ease(Math.min(1, this.t / this.T));
    const cam = this.scene.camera;
    this.path.getPoint(u, cam.position);
    this.look.getPoint(Math.min(1, u * 1.04), this._look);
    cam.up.set(0, 1, 0);
    cam.lookAt(this._look);
  }

  finish() {
    if (!this.active) return;
    this.active = false;
    const s = this.scene;
    s.camera.position.set(...this.end.pos);
    s.controls.target.set(...this.end.target);
    s.controls.enabled = true;
    s.controls.update();
    window.removeEventListener('keydown', this._stop);
    document.body.classList.remove('dang-mo-man');
    const el = this.el;
    el.classList.add('xong');
    setTimeout(() => el.remove(), 450);
    this._res?.(true);
  }
}
