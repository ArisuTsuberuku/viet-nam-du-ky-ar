/**
 * travel3d.js — Cách nhân vật đi từ ô này sang ô khác: đi bộ, tàu hoả, thuyền, ô tô.
 *
 * Chỉ là phần nhìn. Đường đi, số bước và ô dừng do máy chủ quyết định; ở đây chỉ chọn phương tiện hợp địa lí
 * rồi cho chạy liền một mạch theo đường cong qua tâm các ô, báo lại từng ô đi qua đúng như cách nhảy cũ.
 */
import * as THREE from 'three';

/** Kiểu địa lí của từng tỉnh: nơi tàu hoả đi qua, miền sông nước, miền núi đi ô tô. */
const LAND = {
  ray: ['ha_noi', 'bac_ninh', 'thai_nguyen', 'lang_son', 'phu_tho', 'lao_cai', 'hung_yen', 'hai_phong', 'ninh_binh', 'thanh_hoa', 'nghe_an', 'ha_tinh', 'quang_tri', 'hue', 'da_nang', 'quang_ngai', 'khanh_hoa', 'dong_nai', 'tp_hcm'],
  nuoc: ['ca_mau', 'an_giang', 'can_tho', 'vinh_long', 'dong_thap', 'quang_ninh'],
  nui: ['tay_ninh', 'lam_dong', 'dak_lak', 'gia_lai', 'son_la', 'dien_bien', 'lai_chau', 'tuyen_quang', 'cao_bang']
};
const KIND = new Map(Object.entries(LAND).flatMap(([k, l]) => l.map((p) => [p, k])));
export const WALK_MAX = 3;

export const MODES = {
  bo: { icon: '🚶', label: 'đi bộ', speed: 3.5, accel: 16, beat: 0.7, ribbon: 3, width: 0.5 },
  tau: { icon: '🚆', label: 'đi tàu hoả', speed: 9.6, accel: 15, beat: 1.05, ribbon: 0, width: 0.98 },
  thuyen: { icon: '⛵', label: 'đi thuyền', speed: 7.8, accel: 12, beat: 3.6, ribbon: 1, width: 1.75 },
  oto: { icon: '🚙', label: 'đi ô tô', speed: 9.0, accel: 17, beat: 0.62, ribbon: 2, width: 1.25 }
};

/** Chọn phương tiện: gần thì đi bộ; xa thì theo địa lí của đa số tỉnh trên đường đi. */
export function chooseMode(fromId, path) {
  if (path.length <= WALK_MAX) return 'bo';
  const n = { ray: 0, nuoc: 0, nui: 0 };
  [fromId, ...path].forEach((id, i, a) => {
    const k = KIND.get(id);
    if (k) n[k] += i === 0 || i === a.length - 1 ? 1.4 : 1;
  });
  if (n.nuoc > n.ray && n.nuoc >= n.nui) return 'thuyen';
  if (n.ray > n.nui) return 'tau';
  return 'oto';
}

const RIBBON_FRAG = /* glsl */ `
#include <common>
#include <logdepthbuf_pars_fragment>
varying vec2 vP; uniform float uHead, uTail, uTime, uLight, uFade; uniform int uKind; uniform vec3 uColor;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float box(float x, float a, float b){ float w=fwidth(x)+1e-4; return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x)); }
void main(){
  #include <logdepthbuf_fragment>
  float x = vP.x, s = vP.y, ax = abs(x);       // x: ngang -1..1, s: quãng đường
  float on = smoothstep(uTail-.7,uTail+.25,s)*(1.-smoothstep(uHead-.35,uHead+.45,s))*uFade;
  vec3 c = vec3(1.); float a = 0.;
  if (uKind == 0) {                            // đường sắt: đá ba lát, tà vẹt gỗ, hai thanh ray
    float g = n(vec2(x*9., s*9.))*.6+n(vec2(x*23.,s*23.))*.4;
    a = smoothstep(1.,.80,ax+(g-.5)*.22)*.92; c = mix(vec3(.23,.21,.19),vec3(.52,.49,.44),g);
    float tv = box(fract(s/.30),.22,.68)*step(ax,.80); c = mix(c, vec3(.30,.17,.09)*(.75+.5*n(vec2(x*3.,s*30.))), tv); a = max(a, tv);
    float r = box(ax,.50,.60); c = mix(c, vec3(.78,.80,.84), r); c = mix(c, vec3(.98), box(ax,.535,.565)*.6); a = max(a, r);
  } else if (uKind == 1) {                     // dòng nước: mép bọt, gợn sóng, vệt rẽ sau thuyền
    float e = n(vec2(s*1.6, x*1.5+uTime*.3))*.20 + n(vec2(s*4.+uTime*.7, x*3.))*.09;
    float k = ax + e - .12; a = smoothstep(.96,.86,k)*.93;
    float w = n(vec2(x*3.+uTime*.35, s*2.4-uTime*.9))*.55+n(vec2(x*7.-uTime*.5, s*6.-uTime*1.4))*.45;
    c = mix(vec3(.012,.16,.23), vec3(.05,.38,.44), w); c = mix(c, vec3(.22,.62,.62), smoothstep(.62,.86,k)*.7);
    c = mix(c, vec3(.85,.97,.97), smoothstep(.80,.90,k)*.8 + smoothstep(.76,.82,w)*.22);
    float d = uTail + 1.3 - s; float dd = max(0.,d); float wx = abs(ax - dd*.30 - .08 + (n(vec2(s*3.,x*2.+uTime))-.5)*.12); float wk = smoothstep(.10+.03*dd,0.,wx)*step(0.,d)*exp(-dd*.65); c = mix(c, vec3(.9,1.,1.), wk*.55*(.5+n(vec2(s*8.,x*8.))));
  } else if (uKind == 2) {                     // đường nhựa: hai mép sơn trắng, vạch đứt giữa
    float g = n(vec2(x*30.,s*24.)); a = smoothstep(1.,.965,ax)*.95; c = vec3(.085,.082,.08)*(.75+.5*g);
    c = mix(c, vec3(.92,.90,.84), box(ax,.84,.90)); c = mix(c, vec3(.98,.80,.30), box(ax,-1.,.045)*box(fract(s/.95),.18,.68));
  } else {                                     // đi bộ: dấu chấm vàng dẫn đường
    float q = fract(s/.46)-.5; float d = length(vec2(x*.5, q*.46)); a = smoothstep(.125,.105,d)*.95; c = mix(vec3(1.,.97,.88), uColor*.8, smoothstep(.085,.07,d));
  }
  gl_FragColor = vec4(c*uLight, a*on);
  if (gl_FragColor.a < .01) discard;
  #include <colorspace_fragment>
}`;

const _v = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _e = new THREE.Euler();
const SUB = 14;
const easeOutBack = (x) => { const u = Math.min(1, x) - 1; return 1 + 2.3 * u * u * u + 1.3 * u * u; };

/** Đường cong trơn qua các ô, tra theo quãng đường; kéo dài thẳng ở hai đầu cho đoàn tàu. */
class Route {
  constructor(points) {
    const c = new THREE.CatmullRomCurve3(points, false, 'centripetal', 0.5);
    this.n = points.length - 1;
    this.p = [];
    this.s = [0];
    for (let i = 0; i <= this.n * SUB; i++) {
      this.p.push(c.getPoint(i / (this.n * SUB)));
      if (i) this.s.push(this.s[i - 1] + this.p[i].distanceTo(this.p[i - 1]));
    }
    this.len = this.s[this.s.length - 1];
    this.stops = Array.from({ length: this.n + 1 }, (_, i) => this.s[i * SUB]);
  }

  at(s, out) {
    const P = this.p;
    const S = this.s;
    const last = P.length - 1;
    let i = 1;
    if (s >= this.len) i = last;
    else { let lo = 1; let hi = last; while (lo < hi) { const m = (lo + hi) >> 1; if (S[m] < s) lo = m + 1; else hi = m; } i = lo; }
    const a = P[i - 1];
    const b = P[i];
    const k = (s - S[i - 1]) / Math.max(1e-6, S[i] - S[i - 1]); // ngoài 0..1 khi s vượt hai đầu: ngoại suy thẳng
    return out.set(a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * Math.min(1, Math.max(0, k)), a.z + (b.z - a.z) * k);
  }

  yaw(s, d = 0.35) {
    const a = this.at(s - d, new THREE.Vector3());
    const b = this.at(s + d, _v);
    return Math.atan2(b.x - a.x, b.z - a.z);
  }

  strip(width, pad) {
    const from = -pad;
    const n = Math.ceil((this.len + pad * 2) / 0.16);
    const pos = [];
    const vp = [];
    const idx = [];
    const p = new THREE.Vector3();
    for (let i = 0; i <= n; i++) {
      const s = from + ((this.len + pad * 2) * i) / n;
      this.at(s, p);
      const y = this.yaw(s, 0.2);
      for (const k of [-1, 1]) {
        pos.push(p.x + Math.cos(y) * k * width * 0.5, p.y + 0.035, p.z - Math.sin(y) * k * width * 0.5);
        vp.push(k, s);
      }
      if (i < n) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('aP', new THREE.Float32BufferAttribute(vp, 2));
    g.setIndex(idx);
    return g;
  }
}

export class TravelRig {
  constructor(scene, { particlePool, soundFx, loadModel }) {
    this.scene = scene;
    this.fx = particlePool;
    this.sound = soundFx;
    this.loadModel = loadModel;
    this.kit = null;
    this.light = 1;
    this.leaving = [];
  }

  /** Tải khối xe một lần, gọi sớm khi rảnh để lượt đầu không phải chờ. */
  prepare() {
    return this._ready ||= this.loadModel('./models/xe_co.glb?v=64').then((g) => {
      this.kit = {};
      for (const o of g.scene.children) this.kit[o.name] = o;
    }).catch(() => { this._ready = null; });
  }

  _clone(name, hex) {
    const o = this.kit[name].clone(true);
    const u = { root: new THREE.Group(), wheels: [], seat: null, smoke: null, sail: null };
    const mats = new Map();
    o.traverse((c) => {
      if (/BANH_\d$/.test(c.name)) u.wheels.push(c);
      if (c.name.endsWith('_CHO')) u.seat = c.position.clone();
      if (c.name.endsWith('_KHOI')) u.smoke = c.position.clone();
      if (c.name.endsWith('_BUOM')) u.sail = c;
      if (!c.isMesh) return;
      c.castShadow = true;
      c.receiveShadow = true;
      c.raycast = () => {};
      if (c.material.name.startsWith('MAT_CHU') && !c.material.name.startsWith('MAT_CHUHIEU')) {
        if (!mats.has(c.material)) { const m = c.material.clone(); m.color.setHex(hex); mats.set(c.material, m); }
        c.material = mats.get(c.material);
      }
    });
    u.root.add(o);
    u.body = o;
    u.mats = [...mats.values()];
    return u;
  }

  /**
   * Bắt đầu một chuyến. points: vị trí đứng ở ô xuất phát và từng ô trên đường.
   * hooks: onStep(i) → có thể trả Promise để dừng lại tại ô đó (thu phí, qua Khởi hành); onDone().
   */
  start(points, mode, { hex = 0xffffff, onStep, onDone, seed = 0 } = {}) {
    if (mode !== 'bo' && !this.kit) mode = 'bo';
    const M = MODES[mode];
    const route = new Route(points);
    const T = { mode, M, route, s: 0, v: 0, t: 0, phase: mode === 'bo' ? 'run' : 'board', step: 0, onStep, onDone, hold: false, units: [], hex, seat: new THREE.Vector3(), yaw: route.yaw(0), roll: 0, puff: 0, moved: 0, seed };
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, side: THREE.DoubleSide,
      uniforms: { uHead: { value: 0 }, uTail: { value: -3 }, uTime: { value: 0 }, uLight: { value: this.light }, uFade: { value: 1 }, uKind: { value: M.ribbon }, uColor: { value: new THREE.Color(hex) } },
      vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec2 aP; varying vec2 vP;\nvoid main(){ vP = aP; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.);\n#include <logdepthbuf_vertex>\n}',
      fragmentShader: RIBBON_FRAG
    });
    T.ribbon = new THREE.Mesh(route.strip(M.width, mode === 'tau' ? 3 : 1.6), mat);
    T.ribbon.renderOrder = 2;
    T.ribbon.raycast = () => {};
    this.scene.add(T.ribbon);
    const add = (name, off, scale) => {
      const u = this._clone(name, hex);
      u.off = off;
      u.k = scale;
      u.root.scale.setScalar(0.001);
      this.scene.add(u.root);
      T.units.push(u);
      return u;
    };
    if (mode === 'tau') { T.car = add('TAU_TOA', 0, 1.18); add('TAU_DAU', 1.52, 1.18); }
    if (mode === 'oto') T.car = add('O_TO', 0, 1.22);
    if (mode === 'thuyen') T.car = add('THUYEN', 0.36, 1.16);
    if (mode !== 'bo') this.sound?.playVehicleStart?.(mode);
    return T;
  }

  /** Đặt từng xe lên đường cong, xoay theo hướng chạy, quay bánh, lắc theo mặt đường. */
  _place(T, dt, grow) {
    const { route, M } = T;
    for (const u of T.units) {
      const s = T.s + u.off;
      const p = route.at(s, u.root.position);
      const yaw = route.yaw(s, 0.45);
      const turn = Math.atan2(Math.sin(yaw - (u.yaw ?? yaw)), Math.cos(yaw - (u.yaw ?? yaw))) / Math.max(dt, 1e-3);
      u.yaw = yaw;
      u.turn = THREE.MathUtils.lerp(u.turn || 0, THREE.MathUtils.clamp(turn, -5, 5), 1 - Math.exp(-9 * dt));
      const w = T.t + T.seed;
      const sp = T.v / M.speed;
      const acc = THREE.MathUtils.clamp((T.v - (u.v0 ?? T.v)) / Math.max(dt, 1e-3) / M.accel, -1, 1);
      u.v0 = T.v;
      u.pitch = THREE.MathUtils.lerp(u.pitch || 0, -acc * 0.05, 1 - Math.exp(-8 * dt));
      let roll = 0;
      let pitch = u.pitch;
      let y = 0.045;
      if (T.mode === 'thuyen') {
        roll = Math.sin(w * 2.3) * 0.055 - u.turn * 0.03;
        pitch += Math.sin(w * 3.1 + 0.7) * 0.045 - sp * 0.05;
        y = -0.03 + Math.sin(w * 2.7) * 0.025;
      } else if (T.mode === 'oto') {
        roll = -u.turn * 0.035 + Math.sin(w * 31) * 0.006 * sp;
        y += Math.abs(Math.sin(w * 17)) * 0.018 * sp;
      } else {
        roll = Math.sin(w * 13 + u.off) * 0.010 * sp;
        y += Math.abs(Math.sin(w * 13 + u.off)) * 0.010 * sp;
      }
      p.y += y;
      _e.set(pitch, yaw, roll, 'YXZ');
      u.root.quaternion.setFromEuler(_e);
      u.root.scale.setScalar(Math.max(0.001, u.k * grow));
      for (const b of u.wheels) b.rotation.x += (T.moved / (Math.max(0.05, b.position.y) * u.k));
      if (u.sail) { u.sail.rotation.y = 0.16 * Math.sin(w * 1.1) + u.turn * 0.08; u.sail.scale.x = 0.75 + 0.55 * sp + 0.06 * Math.sin(w * 4); }
    }
    if (T.car) {
      T.car.root.updateMatrixWorld(true);
      T.seat.copy(T.car.seat).applyMatrix4(T.car.root.matrixWorld);
      _q.copy(T.car.root.quaternion);
    }
  }

  /** Khói tàu, bụi xe, bọt nước. */
  _puff(T, dt) {
    T.puff -= dt;
    if (T.puff > 0 || !this.fx || T.v < 0.6) return;
    const u = T.units[T.units.length - 1];
    if (T.mode === 'bo') return;
    if (T.mode === 'tau') {
      T.puff = 0.075;
      const e = u.smoke.clone().applyMatrix4(u.root.matrixWorld);
      this.fx.spawnSmoke ? this.fx.spawnSmoke(e, { size: 0.34, rise: 1.5, life: 1.1, color: 0xf1efe9 }) : this.fx.spawnDust(e, 1, 0xffffff);
    } else if (T.mode === 'oto') {
      T.puff = 0.11;
      const e = u.smoke.clone().applyMatrix4(u.root.matrixWorld);
      this.fx.spawnSmoke ? this.fx.spawnSmoke(e, { size: 0.22, rise: 0.35, life: 0.7, color: 0xd9c3a0 }) : this.fx.spawnDust(e, 1, 0xd9c3a0);
    } else {
      T.puff = 0.16;
      this.fx.spawnDust(this.fx && T.route.at(T.s + 1.1, new THREE.Vector3()), 2, 0xdff6ff);
    }
  }

  /**
   * Một khung hình. Trả { pos, yaw, state, move, roll, done } cho nhân vật.
   * out.state là động tác: walk | sit | row | air.
   */
  step(T, dt, { rows = false } = {}) {
    T.t += dt;
    const U = T.ribbon.material.uniforms;
    U.uTime.value = T.t;
    U.uLight.value = this.light;
    const R = T.route;
    const out = T.out ||= { pos: new THREE.Vector3(), yaw: 0, state: 'walk', move: 0, roll: 0, scale: 1, done: false, dirX: 0, dirZ: 1 };
    out.done = false;
    T.moved = 0;
    if (T.phase === 'run') {
      const goal = R.len;
      const stop = T.hold ? T.s : goal;
      const want = T.hold ? 0 : Math.min(T.M.speed, Math.sqrt(2 * T.M.accel * Math.max(0, stop - T.s)) + 0.25);
      T.v += THREE.MathUtils.clamp(want - T.v, -T.M.accel * (T.hold ? 4 : 1.6) * dt, T.M.accel * dt);
      if (T.mode === 'bo') T.v = T.hold ? 0 : Math.max(T.v, Math.min(2.4, T.M.speed));
      const s0 = T.s;
      T.s = Math.min(goal, T.s + T.v * dt);
      T.moved = T.s - s0;
      const beat = Math.floor(T.s / T.M.beat);
      if (beat !== T.beat) { T.beat = beat; this.sound?.playVehicleBeat?.(T.mode, beat, T.v / T.M.speed); }
      // Đi qua tâm ô nào thì báo ô đó, đúng thứ tự
      while (!T.hold && T.step < R.n && T.s >= R.stops[T.step + 1] - (T.step + 1 === R.n ? 0.012 : 0)) {
        T.step += 1;
        const r = T.onStep?.(T.step - 1);
        if (r && typeof r.then === 'function') { T.hold = true; r.finally(() => { T.hold = false; }); }
      }
      if (T.step >= R.n && !T.hold) { T.phase = T.mode === 'bo' ? 'end' : 'alight'; T.t1 = 0; T.v = 0; }
    }
    U.uHead.value = T.mode === 'bo' ? Math.min(R.len - 0.35, T.t * 14) : Math.min(R.len + (T.mode === 'tau' ? 2.6 : 1.4), -1 + T.t * 15 + T.s);
    U.uTail.value = T.s - (T.mode === 'tau' ? 1.4 : T.mode === 'bo' ? -0.3 : 1.1);

    if (T.mode === 'bo') {
      R.at(T.s, out.pos);
      out.yaw = R.yaw(T.s, 0.3);
      out.state = T.hold ? 'idle' : 'walk';
      out.move = T.moved;
      out.roll = 0;
      if (T.phase === 'end') { out.done = true; this._drop(T); }
      return out;
    }

    // Ngồi thấp hơn điểm đặt chân: hông nhân vật chạm mặt ghế
    const stand = rows && T.mode === 'thuyen';
    const seatDrop = stand ? 0.06 : -0.40;
    if (T.phase === 'board') {
      const p = Math.min(1, T.t / 0.46);
      this._place(T, dt, easeOutBack(Math.min(1, p * 1.5)));
      R.at(0, out.pos);
      const k = THREE.MathUtils.smoothstep(p, 0.35, 1);
      out.pos.lerp(_v.copy(T.seat).add(new THREE.Vector3(0, seatDrop, 0)), k);
      out.pos.y += Math.sin(k * Math.PI) * 0.75;
      out.state = k <= 0 ? 'idle' : k < 0.75 ? 'air' : stand ? 'row' : 'sit';
      out.yaw = R.yaw(0);
      if (p >= 1) { T.phase = 'run'; T.v = 1; }
      return out;
    }
    if (T.phase === 'alight') {
      T.t1 += dt;
      const p = Math.min(1, T.t1 / 0.5);
      const shrink = p < 0.45 ? 1 : 1 - ((p - 0.45) / 0.55) ** 2;
      this._place(T, dt, shrink);
      const k = THREE.MathUtils.smoothstep(p, 0, 0.8);
      out.pos.copy(T.seat).add(_v.set(0, seatDrop, 0)).lerp(R.at(R.len, new THREE.Vector3()), k);
      out.pos.y += Math.sin(k * Math.PI) * 0.8;
      out.state = p < 0.85 ? 'air' : 'idle';
      out.yaw = R.yaw(R.len);
      U.uFade.value = 1 - p;
      if (p >= 1) { out.done = true; this._drop(T); }
      return out;
    }
    this._place(T, dt, 1);
    this._puff(T, dt);
    out.pos.copy(T.seat).add(_v.set(0, seatDrop, 0));
    out.yaw = T.car.yaw;
    out.roll = (T.car.turn || 0) * 0.05;
    out.state = stand ? 'row' : 'sit';
    out.move = T.moved;
    return out;
  }

  /** Bỏ chuyến giữa chừng (đồng bộ lại, phá sản). */
  cancel(T) { if (T) this._drop(T); }

  _drop(T) {
    if (T.dropped) return;
    T.dropped = true;
    for (const u of T.units) {
      if (T.phase === 'alight') this.fx?.spawnDust?.(u.root.position, 8, T.mode === 'thuyen' ? 0xdff6ff : 0xfff3d6);
      this.scene.remove(u.root);
      u.mats.forEach((m) => m.dispose());
    }
    this.scene.remove(T.ribbon);
    T.ribbon.geometry.dispose();
    T.ribbon.material.dispose();
  }
}
