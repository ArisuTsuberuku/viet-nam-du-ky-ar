/** players.js — Nhân vật trên bàn in: đứng ở mép ngoài của ô, đi từng ô theo số vừa quay, lần lượt từng người. */
import * as THREE from 'three';
import { CharacterRig, makeFootRing } from '../app/characters3d.js?v=64';

const LANE = 24.2;        // Đường đi chạy trên phần chữ của ô, phía ngoài hàng công trình
const SIZE = 3.8;         // To hơn trong trò chơi để nhìn rõ trên bàn in nhỏ
const STEP_SEC = 0.42;
const SPOT = [[-0.68, 0.4], [0.68, 0.4], [-0.68, -0.75], [0.68, -0.75]]; // Chỗ đứng riêng khi nhiều người chung ô
const SAVE_KEY = 'vndk-ar-nguoi-choi';

export class Players {
  constructor({ root, board, characters, colors, loader, base, shadowTex, yawOf }) {
    Object.assign(this, { root, board, characters, colors, loader, base, shadowTex, yawOf });
    this.list = [];
    this.turn = 0;
    this.visible = true;
    this.jail = board.nodes.findIndex((n) => n.type === 'jail');
    this.marker = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.8, 4).rotateX(Math.PI), new THREE.MeshStandardMaterial({ color: '#f0d28a', emissive: '#c9973a', emissiveIntensity: 0.6, roughness: 0.5 }));
    this.marker.visible = false;
    root.add(this.marker);
  }

  get current() { return this.list[this.turn]; }

  static saved() { try { return JSON.parse(sessionStorage.getItem(SAVE_KEY)); } catch { return null; } }
  _save() { try { sessionStorage.setItem(SAVE_KEY, JSON.stringify({ at: this.list.map((p) => p.at), turn: this.turn })); } catch { /* Trình duyệt chặn bộ nhớ thì chỉ mất phần nhớ chỗ khi tải lại trang */ } }

  /** Bày số người chơi lên bàn; from là chỗ đứng đã nhớ (khi tải lại trang), không có thì đứng ở Khởi Hành. */
  setCount(count, from = null) {
    for (const p of this.list) this.root.remove(p.grp);
    this.list = Array.from({ length: count }, (_, i) => {
      const def = this.characters.characters[i];
      const at = from?.at?.[i];
      const p = { i, def, name: def.name, at: Number.isInteger(at) && this.board.nodes[at] ? at : 0, grp: new THREE.Group(), path: null, yaw: 0 };
      const shadow = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 0.85), new THREE.MeshBasicMaterial({ map: this.shadowTex, transparent: true, depthWrite: false }));
      shadow.rotation.x = -Math.PI / 2;
      shadow.position.y = 0.012;
      const ring = makeFootRing(this.colors[i]);
      ring.position.y = 0.02;
      p.grp.add(shadow, ring);
      p.grp.scale.setScalar(SIZE);
      p.grp.visible = this.visible;
      this.root.add(p.grp);
      this._place(p);
      this._loadBody(p);
      return p;
    });
    this.turn = Math.min(from?.turn || 0, count - 1);
    this._save();
  }

  async _loadBody(p) {
    try {
      const { scene } = await this.loader.loadAsync(new URL(`models/nhan_vat/${p.def.file}?v=${p.def.version || 64}`, this.base).href);
      const body = scene.getObjectByName('NV') || scene;
      body.traverse((o) => { if (o.isMesh && o.material.name.startsWith('MAT_CHU')) { o.material = o.material.clone(); o.material.color.set(this.colors[p.i]); } });
      p.rig = new CharacterRig(body, p.def);
      p.grp.add(body);
    } catch (e) { console.warn('Chưa tải được nhân vật', p.def.id, e); }
  }

  /** Chỗ đứng ở một ô, theo đơn vị bàn: đi một mình thì đứng giữa ô, có bạn cùng ô thì mỗi người một góc. */
  spot(index, i = -1) {
    const node = this.board.nodes[index];
    const { x, z } = node.coords;
    const [a, b] = SPOT[i] || [0, 0];
    if (node.layout.isCorner) return new THREE.Vector3(Math.sign(x) * LANE + a * 0.9, 0.02, Math.sign(z) * LANE + b);
    const yaw = this.yawOf(node); // Mặt ô quay ra ngoài bàn: hướng (sin, cos)
    const [ox, oz] = [Math.sin(yaw), Math.cos(yaw)];
    const base = Math.abs(ox) > 0.5 ? [Math.sign(ox) * LANE, z] : [x, Math.sign(oz) * LANE];
    return new THREE.Vector3(base[0] + oz * a + ox * b, 0.02, base[1] - ox * a + oz * b);
  }

  _rest(p) { return this.spot(p.at, this.list.some((o) => o !== p && !o.path && o.at === p.at) ? p.i : -1); }

  _place(p) {
    p.grp.position.copy(this.spot(p.at, p.i));
    p.yaw = this.yawOf(this.board.nodes[p.at]);
    p.grp.rotation.y = p.yaw;
  }

  /** Đi đúng số bước theo chiều kim đồng hồ; hứa hẹn xong khi đứng lại, trả về ô vừa tới. */
  async walk(p, steps) {
    const size = this.board.nodes.length;
    const stops = Array.from({ length: steps }, (_, k) => this.spot((p.at + k + 1) % size));
    await this._go(p, stops, false);
    p.at = (p.at + steps) % size;
    p.path = null;
    let node = this.board.nodes[p.at];
    if (node.type === 'go_to_jail' && this.jail >= 0) { // Lỡ Chuyến Phà: về thẳng Bến Phà Chờ Gió, không đi qua Khởi Hành
      await new Promise((ok) => { setTimeout(ok, 700); });
      await this._go(p, [this.spot(this.jail)], true);
      p.at = this.jail;
      p.path = null;
      node = this.board.nodes[p.at];
      p.rig?.play('sad');
    } else p.rig?.play('cheer');
    this._save();
    return node;
  }

  /** Đặt quân thẳng vào một ô (khi thẻ bảo đi chỗ khác, hoặc sửa cho khớp quân thật). */
  async put(p, index) {
    if (p.path) return;
    await this._go(p, [this.spot(index)], true);
    p.at = index;
    p.path = null;
    this._save();
  }

  setVisible(on) { this.visible = on; for (const p of this.list) p.grp.visible = on; }

  next() { this.turn = (this.turn + 1) % this.list.length; this._save(); }

  _go(p, stops, fly) {
    const from = p.grp.position.clone();
    return new Promise((done) => { p.path = { stops: [from, ...stops], t: 0, sec: fly ? 1.1 : STEP_SEC * stops.length, fly, done }; });
  }

  update(dt, now) {
    for (const p of this.list) {
      let move = 0;
      let want = this.yawOf(this.board.nodes[p.at]);
      const q = p.path;
      if (q) {
        q.t = Math.min(1, q.t + dt / q.sec);
        const n = q.stops.length - 1;
        const s = q.fly ? q.t * q.t * (3 - 2 * q.t) : q.t;
        const k = Math.min(n - 1, Math.floor(s * n));
        const [a, b] = [q.stops[k], q.stops[k + 1]];
        const old = p.grp.position.clone();
        p.grp.position.lerpVectors(a, b, s * n - k);
        if (q.fly) p.grp.position.y += Math.sin(Math.PI * q.t) * 6;
        else move = Math.hypot(p.grp.position.x - old.x, p.grp.position.z - old.z) / SIZE;
        want = Math.atan2(b.x - a.x, b.z - a.z);
        if (q.t >= 1 && q.done) { q.done(); q.done = null; }
      } else p.grp.position.lerp(this._rest(p), Math.min(1, dt * 5));
      const turn = Math.atan2(Math.sin(want - p.yaw), Math.cos(want - p.yaw));
      p.yaw += turn * Math.min(1, dt * 10);
      p.grp.rotation.y = p.yaw;
      p.rig?.update(dt, q ? (q.fly ? 'air' : 'walk') : p === this.current ? 'active' : 'idle', { move });
    }
    const c = this.current;
    this.marker.visible = Boolean(c) && this.visible;
    if (c) {
      this.marker.position.copy(c.grp.position);
      this.marker.position.y += 4.7 + Math.sin(now / 260) * 0.18;
      this.marker.rotation.y = now / 700;
    }
  }
}
