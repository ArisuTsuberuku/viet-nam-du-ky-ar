/**
 * fx3d.js — Hệ hạt: tàn lửa, khói bụi, giấy màu, pháo hoa. Một lệnh vẽ cho tất cả.
 * Chuyển động có trọng lực và lực cản tỉ lệ vận tốc; quả pháo bay lên rồi mới nổ thành chùm cầu.
 */
import * as THREE from 'three';

const MAX = 1100;
const SPARK = 0;
const SMOKE = 1;
const PAPER = 2;

const VERT = /* glsl */ `
#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec4 aPos; attribute vec4 aCol; attribute vec4 aVel; attribute vec2 aKind;
varying vec2 vQ; varying vec4 vCol; varying float vKind; varying float vLit;
void main(){
  vQ = position.xy; vCol = aCol; vKind = aKind.x; vLit = 1.;
  vec4 mv = viewMatrix*vec4(aPos.xyz,1.);
  vec2 q = position.xy*aPos.w;
  if (aKind.x < .5) {                 // tàn lửa kéo dài theo vận tốc
    vec3 v = mat3(viewMatrix)*aVel.xyz; float sp = length(v.xy); vec2 d = sp>1e-3 ? v.xy/sp : vec2(0.,1.);
    float len = aPos.w*(1.+min(5.,sp*aVel.w)); mv.xy += d*position.y*len + vec2(-d.y,d.x)*position.x*aPos.w;
  } else if (aKind.x < 1.5) {
    float c=cos(aKind.y), s=sin(aKind.y); mv.xy += mat2(c,-s,s,c)*q;
  } else {                            // giấy màu lật trong không khí
    float c=cos(aKind.y), s=sin(aKind.y); float f = cos(aKind.y*2.3+aVel.w*9.); vLit = .55+.45*abs(f);
    mv.xy += mat2(c,-s,s,c)*vec2(q.x, q.y*.62*f);
  }
  gl_Position = projectionMatrix*mv;
  #include <logdepthbuf_vertex>
}`;

const FRAG = /* glsl */ `
precision highp float;
#include <common>
#include <logdepthbuf_pars_fragment>
uniform sampler2D uAtlas; uniform float uLight;
varying vec2 vQ; varying vec4 vCol; varying float vKind; varying float vLit;
void main(){
  #include <logdepthbuf_fragment>
  vec4 o; float add = 0.;
  if (vKind < .5) { float r = length(vQ); float core = smoothstep(1.,.0,r); core *= core; o = vec4(vCol.rgb*(1.+1.6*core*core), core*vCol.a); add = .9; }
  else if (vKind < 1.5) { vec4 t = texture2D(uAtlas, vec2((vQ.x*.42+.5+3.)/4., (.5-vQ.y*.5)/2.)); float r = smoothstep(1.,.2,length(vQ)); o = vec4(vCol.rgb*uLight*(.85+.15*vQ.y), max(t.a,.25)*r*vCol.a); }
  else o = vec4(vCol.rgb*uLight*vLit, vCol.a);
  if (o.a < .004) discard;
  // Chỉnh màu trước rồi mới nhân độ trong: khi vẽ thẳng (không hậu kỳ) mây, khói không bị cháy sáng
  gl_FragColor = vec4(o.rgb, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb*o.a, o.a*(1.-add));
}`;

const SHELL_COLORS = [
  [0xffd25e, 0xff7a2f], [0xff5a6e, 0xffd9a0], [0x6fd8ff, 0xffffff], [0x7dffa8, 0xffe37a], [0xe08bff, 0xffc4f0], [0xffc23c, 0xffc23c]
];

export class ParticlePool {
  constructor(scene, atlas = null) {
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    g.setIndex([0, 1, 2, 0, 2, 3]);
    const mk = (n) => new THREE.InstancedBufferAttribute(new Float32Array(MAX * n), n).setUsage(THREE.DynamicDrawUsage);
    this.a = { pos: mk(4), col: mk(4), vel: mk(4), kind: mk(2) };
    g.setAttribute('aPos', this.a.pos);
    g.setAttribute('aCol', this.a.col);
    g.setAttribute('aVel', this.a.vel);
    g.setAttribute('aKind', this.a.kind);
    g.instanceCount = 0;
    this.uniforms = { uAtlas: { value: atlas }, uLight: { value: 1 } };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, uniforms: this.uniforms, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor
    }));
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 10;
    this.mesh.raycast = () => {};
    scene.add(this.mesh);
    this.items = [];
    this.free = [];
    this._c = new THREE.Color();
  }

  _add(o) {
    if (this.items.length >= MAX) return null;
    const p = this.free.pop() || {};
    Object.assign(p, { kind: SPARK, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, r: 1, g: 1, b: 1, alpha: 1, size: 0.1, grow: 0, life: 0, max: 1, drag: 0, grav: 9.8, rot: 0, spin: 0, stretch: 0.05, floor: null, trail: 0, end: null, fade: 0.55, twinkle: 0 }, o);
    this.items.push(p);
    return p;
  }

  _rgb(hex, gain = 1) {
    this._c.setHex(hex);
    return { r: this._c.r * gain, g: this._c.g * gain, b: this._c.b * gain };
  }

  /** Bụi khói loang sát mặt bàn khi quân cờ, khối nhà chạm xuống. */
  spawnDust(pos, count = 12, colorHex = 0xfef3c7) {
    const n = Math.max(2, Math.round(count * 0.7));
    const c = this._rgb(colorHex);
    const y0 = (pos.y ?? 0) + 0.1;
    for (let i = 0; i < n; i++) {
      const a = (Math.PI * 2 * i) / n + Math.random() * 0.7;
      const s = 1.5 + Math.random() * 1.6;
      this._add({
        kind: SMOKE, x: pos.x + Math.cos(a) * 0.2, y: y0, z: pos.z + Math.sin(a) * 0.2,
        vx: Math.cos(a) * s, vy: 0.35 + Math.random() * 0.5, vz: Math.sin(a) * s,
        r: c.r * 0.9, g: c.g * 0.88, b: c.b * 0.84, alpha: 0.34, size: 0.16 + Math.random() * 0.14, grow: 0.85,
        max: 0.55 + Math.random() * 0.35, drag: 4.2, grav: 0, rot: Math.random() * 6, spin: Math.random() - 0.5, fade: 0.1
      });
    }
  }

  /** Vòng tàn lửa văng ngang: có trọng lực, nảy nhẹ trên mặt bàn. */
  spawnBurstRing(pos, colorHex = 0xfacc15, count = 20) {
    const y = pos.y ?? 0;
    for (let i = 0; i < count; i++) {
      const a = (Math.PI * 2 * i) / count + Math.random() * 0.25;
      const s = 2.4 + Math.random() * 2.6;
      const c = this._rgb(i % 3 === 0 ? 0xfff0b0 : colorHex, 1.6);
      this._add({
        x: pos.x, y: y + 0.18, z: pos.z, vx: Math.cos(a) * s, vy: 2.2 + Math.random() * 2.6, vz: Math.sin(a) * s,
        ...c, size: 0.05 + Math.random() * 0.045, max: 0.5 + Math.random() * 0.4, drag: 1.5, grav: 11, stretch: 0.5, floor: y + 0.03, fade: 0.45
      });
    }
  }

  /** Một quả pháo hoa: bay lên có đuôi lửa, tới đỉnh mới nổ. */
  spawnFireworkShell(pos, { height = 4.5, scale = 1, delay = 0 } = {}) {
    const T = 0.62 + height * 0.05;
    const grav = 7;
    const pal = SHELL_COLORS[Math.floor(Math.random() * SHELL_COLORS.length)];
    this._add({
      x: pos.x, y: pos.y ?? 0, z: pos.z, vx: (Math.random() - 0.5) * 0.8, vy: height / T + 0.5 * grav * T, vz: (Math.random() - 0.5) * 0.8,
      ...this._rgb(0xffd9a0, 2), size: 0.06 * scale, max: T, life: -delay, grav, stretch: 0.35, trail: 1, fade: 1,
      end: (p) => this._explode(p, pal, scale)
    });
  }

  _explode(p, pal, scale) {
    const willow = Math.random() < 0.3;
    const n = Math.round((willow ? 54 : 62) * Math.min(1, 0.55 + scale * 0.45));
    const sp = (willow ? 3.4 : 4.6) * scale;
    for (let i = 0; i < n; i++) {
      // phân bố đều trên mặt cầu (xoắn Fibonacci)
      const k = 1 - (2 * (i + 0.5)) / n;
      const r = Math.sqrt(1 - k * k);
      const a = i * 2.39996;
      const s = sp * (0.9 + Math.random() * 0.2) * (i % 4 === 0 ? 0.55 : 1);
      this._add({
        x: p.x, y: p.y, z: p.z, vx: Math.cos(a) * r * s, vy: k * s, vz: Math.sin(a) * r * s,
        ...this._rgb(i % 4 === 0 ? pal[1] : pal[0], 2.4), size: 0.075 * scale * (willow ? 0.8 : 1), max: (willow ? 1.7 : 1.15) + Math.random() * 0.4,
        drag: willow ? 2.1 : 2.4, grav: willow ? 2.4 : 1.7, stretch: willow ? 0.7 : 0.32, fade: 0.35, twinkle: 1
      });
    }
    this._add({ x: p.x, y: p.y, z: p.z, ...this._rgb(pal[1], 3), size: 0.9 * scale, max: 0.16, grav: 0, fade: 0 });
    this.onExplode?.(p);
  }

  /** Vài quả pháo liên tiếp cộng giấy màu, giữ chữ ký cũ. */
  spawnFireworks(pos, count = 34) {
    const n = Math.max(1, Math.round(count / 13));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + Math.random();
      this.spawnFireworkShell(
        { x: pos.x + Math.cos(a) * 1.1, y: pos.y ?? 0, z: pos.z + Math.sin(a) * 1.1 },
        { height: 4.4 + Math.random() * 2.2, scale: 0.9, delay: i * 0.16 }
      );
    }
    this.spawnConfetti(pos, Math.round(count * 0.8));
  }

  spawnConfetti(pos, count = 26) {
    const cols = [0xe8323c, 0xffc62e, 0x2f8f5b, 0x2f7fd1, 0xf4f0e2];
    for (let i = 0; i < count; i++) {
      const a = Math.random() * Math.PI * 2;
      const s = 0.8 + Math.random() * 2.6;
      this._add({
        kind: PAPER, x: pos.x, y: (pos.y ?? 0) + 0.6, z: pos.z, vx: Math.cos(a) * s, vy: 5 + Math.random() * 4.5, vz: Math.sin(a) * s,
        ...this._rgb(cols[i % cols.length]), alpha: 1, size: 0.07 + Math.random() * 0.04, max: 1.7 + Math.random() * 0.9, drag: 1.9, grav: 7.5,
        rot: Math.random() * 6, spin: 5 + Math.random() * 9, stretch: Math.random(), fade: 0.8, floor: (pos.y ?? 0) + 0.02
      });
    }
  }

  spawnContrail(pos) {
    this._add({
      kind: SMOKE, x: pos.x + (Math.random() - 0.5) * 0.12, y: pos.y, z: pos.z + (Math.random() - 0.5) * 0.12, vx: (Math.random() - 0.5) * 0.2, vy: 0.1, vz: (Math.random() - 0.5) * 0.2,
      r: 0.95, g: 0.98, b: 1, alpha: 0.4, size: 0.12, grow: 0.45, max: 0.95, drag: 0.6, grav: -0.15, rot: Math.random() * 6, fade: 0.1
    });
  }

  /** Một cuộn khói: ống khói tàu hoả, bụi sau bánh xe. */
  spawnSmoke(pos, { size = 0.2, rise = 1, life = 1, color = 0xffffff, alpha = 0.42 } = {}) {
    this._add({
      kind: SMOKE, ...this._rgb(color), x: pos.x + (Math.random() - 0.5) * 0.06, y: pos.y, z: pos.z + (Math.random() - 0.5) * 0.06,
      vx: (Math.random() - 0.5) * 0.35, vy: rise * (0.8 + Math.random() * 0.4), vz: (Math.random() - 0.5) * 0.35,
      alpha, size: size * (0.7 + Math.random() * 0.4), grow: size * 2.6, max: life * (0.8 + Math.random() * 0.4), drag: 1.6, grav: -0.1, rot: Math.random() * 6, spin: Math.random() - 0.5, fade: 0.08
    });
  }

  /** Vệt sáng nối hai điểm (nâng cấp, nhận thưởng). */
  spawnCoinArc(fromPos, toPos, count = 8, colorHex = 0xffd257) {
    for (let i = 0; i < count; i++) {
      const T = 0.62;
      const g = 14;
      this._add({
        x: fromPos.x, y: fromPos.y + 0.6, z: fromPos.z, vx: (toPos.x - fromPos.x) / T, vy: (toPos.y - fromPos.y) / T + 0.5 * g * T, vz: (toPos.z - fromPos.z) / T,
        ...this._rgb(colorHex, 1.8), size: 0.07, max: T, life: -i * 0.04, grav: g, stretch: 0.12, trail: 0.4, fade: 0.9
      });
    }
  }

  spawnBillStream(fromPos, toPos, count = 12, colorHex = 0x22c55e) {
    this.spawnCoinArc(fromPos, toPos, count, colorHex);
  }

  update(dt) {
    const list = this.items;
    const geo = this.mesh.geometry;
    if (!list.length) {
      if (geo.instanceCount) geo.instanceCount = 0;
      return;
    }
    const { pos, col, vel, kind } = this.a;
    let n = 0;
    for (let i = list.length - 1; i >= 0; i--) {
      const p = list[i];
      p.life += dt;
      if (p.life < 0) continue;
      const u = p.life / p.max;
      if (u >= 1) {
        list[i] = list[list.length - 1];
        list.pop();
        const end = p.end;
        p.end = null;
        end?.(p);
        this.free.push(p);
        continue;
      }
      const k = Math.exp(-p.drag * dt);
      p.vx *= k;
      p.vz *= k;
      p.vy = p.vy * k - p.grav * dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.z += p.vz * dt;
      p.rot += p.spin * dt;
      if (p.floor !== null && p.y < p.floor) {
        p.y = p.floor;
        p.vy = p.kind === PAPER ? 0 : -p.vy * 0.35;
        p.vx *= 0.6;
        p.vz *= 0.6;
        if (p.kind === PAPER) p.spin = 0;
      }
      if (p.trail && Math.random() < p.trail) {
        this._add({ x: p.x, y: p.y, z: p.z, vx: (Math.random() - 0.5) * 0.5, vy: -0.4, vz: (Math.random() - 0.5) * 0.5, r: p.r, g: p.g * 0.75, b: p.b * 0.5, size: p.size * 0.6, max: 0.28, grav: 2, drag: 2, stretch: 0.1 });
      }
    }
    for (const p of list) {
      if (p.life < 0 || n >= MAX) continue;
      const u = p.life / p.max;
      const f = u < p.fade ? 1 : 1 - (u - p.fade) / (1 - p.fade || 1);
      const tw = p.twinkle && u > 0.55 ? 0.55 + 0.45 * Math.sin(p.life * 60 + p.x * 40) : 1;
      const o = n * 4;
      pos.array[o] = p.x; pos.array[o + 1] = p.y; pos.array[o + 2] = p.z; pos.array[o + 3] = p.size + p.grow * p.life * (1 - 0.4 * u);
      col.array[o] = p.r; col.array[o + 1] = p.g; col.array[o + 2] = p.b; col.array[o + 3] = p.alpha * f * tw * (p.kind === SMOKE ? Math.min(1, p.life * 14) : 1);
      vel.array[o] = p.vx; vel.array[o + 1] = p.vy; vel.array[o + 2] = p.vz; vel.array[o + 3] = p.stretch;
      kind.array[n * 2] = p.kind; kind.array[n * 2 + 1] = p.rot;
      n++;
    }
    geo.instanceCount = n;
    for (const at of [pos, col, vel, kind]) {
      at.clearUpdateRanges();
      at.addUpdateRange(0, n * at.itemSize);
      at.needsUpdate = true;
    }
  }
}
