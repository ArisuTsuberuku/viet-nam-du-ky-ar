/**
 * arMode.js — Chơi cả ván trên bàn in: hình camera làm nền, bàn giấy thay cho bàn gỗ.
 *
 * Luật, tiền, thẻ, phòng chơi vẫn là của ván online. Ở đây chỉ đổi cách nhìn: máy quay của cảnh 3D đứng đúng chỗ camera
 * điện thoại, phòng và mặt bàn 3D được cất đi, còn nhân vật, nhà, xu, bàn quay, thẻ thì đặt lên bàn giấy.
 * Không thấy bàn in thì tự về bàn 3D quen thuộc để ván không bị ngắt.
 */
import * as THREE from 'three';
import { BoardTracker, CAMERA_ERROR } from '../ar/tracker.js?v=2';

const SET_KEY = 'vndk-choi-ar';
const HOUSE_GROW = 1.45; // vừa khít bề ngang ô
const TOKEN_GROW = 1.7; // bàn in nhỏ hơn bàn 3D nhiều, nhân vật phải to hơn mới nhìn rõ qua điện thoại
/** Tên các công tắc, đúng thứ tự hiện trong bảng tuỳ chọn. */
export const AR_SWITCHES = [
  ['buildings', 'Nhà và công trình', true],
  ['owners', 'Biển chủ đất', true],
  ['tokens', 'Nhân vật', true],
  ['wheel', 'Bàn quay', true],
  ['map', 'Tỉnh đã mua nổi lên', true],
  ['coins', 'Xu và thẻ cạnh bàn', true],
  ['weather', 'Mưa nắng trên bản đồ', false],
  ['shadows', 'Bóng đổ xuống giấy', true]
];

export class ArMode {
  /** @param {import('./scene3d.js').MonopolyLivingScene} scene */
  constructor(scene, { onStatus = () => {}, onStop = () => {} } = {}) {
    this.scene = scene;
    this.onStatus = onStatus;
    this.onStop = onStop;
    this.on = false; // người chơi đang bật
    this.live = false; // đang thấy bàn in, cảnh nằm trên giấy
    this.setting = Object.fromEntries(AR_SWITCHES.map(([key, , value]) => [key, value]));
    try { Object.assign(this.setting, JSON.parse(localStorage.getItem(SET_KEY)) || {}); } catch { /* bị chặn bộ nhớ thì dùng mặc định */ }
    this._saved = new Map();
    this._grown = new Set();
    this._m = new THREE.Matrix4();
    this._scale = new THREE.Vector3();
  }

  set(key, value) {
    this.setting[key] = value;
    try { localStorage.setItem(SET_KEY, JSON.stringify(this.setting)); } catch { /* không lưu được cũng không sao */ }
  }

  /** Mở camera. Trả về lời báo lỗi, hoặc chuỗi rỗng khi đã mở được. */
  async start() {
    if (this.on) return '';
    try {
      this.spec ||= await (await fetch(new URL('../data/ar_board_spec.json', import.meta.url))).json();
      this.tracker = new BoardTracker(this.spec, {
        onEnd: () => this.stop('Camera đã tắt, ván chơi về bàn 3D.'),
        onFail: () => this.stop('Trình duyệt này chưa nhận được mốc trên bàn in. Ván chơi về bàn 3D.')
      });
      await this.tracker.open();
    } catch (e) {
      this.tracker?.close();
      return CAMERA_ERROR[e.name] || 'Trình duyệt này không mở được camera trên trang web. Hãy mở bằng Chrome hoặc Safari bản mới.';
    }
    const { video } = this.tracker;
    this.film = new THREE.VideoTexture(video);
    this.film.colorSpace = THREE.SRGBColorSpace;
    this.on = true;
    this.scene.ar = this;
    this.scene.opening.finish();
    navigator.wakeLock?.request('screen').then((lock) => { this.lock = lock; }).catch(() => {});
    // Vẽ thẳng dùng shader khác vẽ qua hậu kỳ: dịch sẵn để lúc bàn hiện ra không khựng
    this.scene.renderer.compileAsync(this.scene.scene, this.scene.camera).catch(() => {});
    this.onStatus('search', video);
    return '';
  }

  stop(why = '') {
    if (!this.on) return;
    this._leave();
    this.on = false;
    this.scene.ar = null;
    this.tracker.close();
    this.film.dispose();
    this.lock?.release().catch(() => {});
    this.lock = null;
    this.onStatus('off');
    this.onStop(why);
  }

  /** Gọi mỗi khung hình, trước khi đặt máy quay. */
  step(now) {
    this.tracker.step(now);
    const sees = this.tracker.sees(now);
    if (sees !== this.live) {
      if (sees) this._enter(); else this._leave();
      this.onStatus(sees ? 'live' : 'lost', this.tracker.video);
    }
    if (this.live) { this._dress(); this._aim(); }
  }

  _enter() {
    const s = this.scene;
    this.live = true;
    s.scene.background = this.film;
    s.scene.fog.density = 0;
    s.controls.enabled = false;
    s.cam.release();
    s.setWeatherAndRound(s._lastWeather, s._lastRound, s._lastMonth); // đổi sang ánh sáng ban ngày cho hợp với giấy
    const top = this.spec.sceneTransform.boardTopYUnits;
    // Bàn quay về đúng hình in, mọi thứ vốn nằm trong lòng tủ gỗ được nhấc lên mặt giấy
    const { spinner } = this.spec.court;
    if (s.drumRoot) {
      const size = new THREE.Box3().setFromObject(s.drumRoot).getSize(this._scale);
      const k = (spinner.r * 2) / Math.max(size.x, size.z, 1);
      this._drumScale = s.drumRoot.scale.x;
      s.drumRoot.scale.multiplyScalar(k);
      s.drumRoot.position.set(spinner.x, top, spinner.z);
      s.drumRig.attach(s.drumRoot, { x: spinner.x, y: top, z: spinner.z });
    }
    for (const d of s.provinceDiorama.values()) {
      d.seaWellY = top;
      d.shadowPlane.position.y = top + 0.03;
      d.haloPlane.position.y = top + 0.05;
    }
    this.paper ||= Object.assign(
      new THREE.Mesh(new THREE.PlaneGeometry(52.8, 52.8).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.38, depthWrite: false })),
      { receiveShadow: true, renderOrder: -1 }
    );
    this.paper.position.y = top;
    s.scene.add(this.paper);
    s._lastInsetShown = null;
  }

  _leave() {
    if (!this.live) return;
    const s = this.scene;
    this.live = false;
    s.scene.background = s.sky;
    s.scene.fog.density = 0.00042;
    s.setWeatherAndRound(s._lastWeather, s._lastRound, s._lastMonth);
    s.controls.enabled = true;
    for (const [o, seen] of this._saved) o.visible = seen;
    this._saved.clear();
    for (const v of s.nodeVisuals.values()) v.houseAnchor.scale.setScalar(1);
    for (const t of s.tokenVisuals.values()) {
      if (!this._grown.has(t.mesh)) continue;
      t.baseScale /= TOKEN_GROW;
      t.mesh.scale.setScalar(t.baseScale);
    }
    this._grown.clear();
    s.scene.remove(this.paper);
    if (this._drumScale) { s.drumRoot.scale.setScalar(this._drumScale); this._drumScale = 0; }
    s._applyLayoutHeightsToLoadedModels();
    s.camera.fov = s.preset.camera?.fov || 35;
    s.camera.up.set(0, 1, 0);
    s.onResize();
    const home = s._computeOverviewCamera();
    s.camera.position.set(...home.pos);
    s.controls.target.set(...home.target);
    s.setCameraMode(s._userCameraMode, false);
    s._lastInsetShown = null;
  }

  _hide(o, hidden) {
    if (!o) return;
    if (hidden) {
      if (!this._saved.has(o)) this._saved.set(o, o.visible);
      o.visible = false;
    } else if (this._saved.has(o)) {
      o.visible = this._saved.get(o);
      this._saved.delete(o);
    }
  }

  /** Cất phòng, bàn gỗ và những phần người chơi tắt. Làm mỗi khung vì nhiều khối tải xong muộn. */
  _dress() {
    const s = this.scene;
    const on = this.setting;
    for (const o of [s.stage?.room, s.tableProps?.root, s.boardTable, s.neighborLand, s.faces?.edge, s.faces?.corner]) this._hide(o, true);
    for (const b of s._sovereigntyStarBeacons) this._hide(b.grp, true); // bản đồ in đã có Hoàng Sa, Trường Sa
    this._hide(s.faces?.led, !on.owners);
    this._hide(s.weatherRig?.group, !on.weather);
    this._hide(s.drumRoot, !on.wheel);
    this._hide(s._playmatGroup, !on.coins);
    this._hide(this.paper, !on.shadows);
    for (const o of [s.coinRig.full, s.coinRig.inner, ...[...s.coinRig.banks.values()].map((b) => b.group)]) this._hide(o, !on.coins);
    for (const v of s.nodeVisuals.values()) {
      this._hide(v.houseAnchor, !on.buildings);
      v.houseAnchor.scale.setScalar(HOUSE_GROW);
      this._hide(v.ownerChip?.parent, !on.owners);
    }
    for (const t of s.tokenVisuals.values()) {
      this._hide(t.mesh, !on.tokens);
      this._hide(t.shadow, !on.tokens);
      if (this._grown.has(t.mesh)) continue; // đổi nhân vật giữa ván thì có khối mới
      this._grown.add(t.mesh);
      t.baseScale *= TOKEN_GROW;
      t.mesh.scale.setScalar(t.baseScale);
    }
    for (const d of s.provinceDiorama.values()) {
      const off = !on.map || !d.owned;
      this._hide(d.mesh, off);
      this._hide(d.shadowPlane, off);
      this._hide(d.haloPlane, off);
      this._hide(d.pillarMesh, off);
    }
  }

  /** Đặt máy quay 3D trùng camera thật: bàn 3D và bàn giấy chồng khít nhau. */
  _aim() {
    const { R, t } = this.tracker.pose;
    const { camera, container } = this.scene;
    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    const { f, cx, cy } = this.tracker.intrinsics(w, h);
    // Bàn trong hệ camera rồi đảo lại; mặt giấy ứng với độ cao mặt ô của bàn 3D
    this._m.set(R[0], -R[2], R[1], t[0], -R[3], R[5], -R[4], -t[1], -R[6], R[8], -R[7], -t[2], 0, 0, 0, 1).invert();
    this._m.decompose(camera.position, camera.quaternion, this._scale);
    camera.position.y += this.spec.sceneTransform.boardTopYUnits;
    camera.updateMatrixWorld();
    const { near, far } = camera;
    camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(h / (2 * f))); // các hiệu ứng canh theo góc nhìn này
    camera.projectionMatrix.set(
      (2 * f) / w, 0, 1 - (2 * cx) / w, 0,
      0, (2 * f) / h, (2 * cy) / h - 1, 0,
      0, 0, -(far + near) / (far - near), (-2 * far * near) / (far - near),
      0, 0, -1, 0
    );
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    // Hình camera phủ kín khung nhìn
    const { videoWidth: vw, videoHeight: vh } = this.tracker.video;
    const k = (w / h) / (vw / vh);
    this.film.repeat.set(Math.min(1, k), Math.min(1, 1 / k));
    this.film.offset.set((1 - this.film.repeat.x) / 2, (1 - this.film.repeat.y) / 2);
  }
}
