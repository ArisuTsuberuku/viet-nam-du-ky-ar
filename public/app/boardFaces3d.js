/**
 * Mặt 56 ô: một lưới duy nhất cho 52 ô cạnh, một cho 4 ô góc, một cho 52 thanh đèn báo chủ đất.
 * Tranh, chữ và thếp vàng nằm sẵn trong hai tờ ảnh ở assets/board (sinh bởi scripts/board_faces).
 * Mỗi ô vẫn nhún, sáng viền và đổi màu đèn riêng nhờ bảng số uTile* theo chỉ số ô.
 */
import * as THREE from 'three';
import { FACE_LAYOUT } from './boardFacesLayout.js';
import { RetryTextureLoader } from './textureRetry.js?v=1';

const MAX = 56;
const { edge: EDGE, corner: CORNER } = FACE_LAYOUT;

/** Tấm bìa bo góc, vát mép: mặt trên lấy uv theo ô ảnh, cạnh dùng lại màu mép ảnh. */
function slab(out, { cx, cz, rot, w, z0, z1, top, h, r, rect, idx }) {
  const d = z1 - z0; const zc = (z0 + z1) / 2; const cos = Math.cos(rot); const sin = Math.sin(rot); const bevel = Math.min(0.022, h * 0.4);
  const ring = (inset, y) => {
    const pts = []; const hw = w / 2 - inset; const hd = d / 2 - inset; const rr = Math.max(0.01, r - inset);
    for (const [sx, sz, a0] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) {
      for (let i = 0; i <= 3; i++) {
        const a = (a0 + i / 3) * Math.PI / 2;
        pts.push([sx * (hw - rr) + Math.cos(a) * rr, y, sz * (hd - rr) + Math.sin(a) * rr, Math.cos(a), Math.sin(a)]);
      }
    }
    return pts;
  };
  const push = (p, ny, side) => {
    const [x, y, z, nx, nz] = p; const lz = z + zc; const k = ny >= 1 ? 0 : Math.sqrt(1 - ny * ny);
    out.pos.push(cx + x * cos + lz * sin, y, cz - x * sin + lz * cos);
    out.nor.push((nx * cos + nz * sin) * k, ny, (-nx * sin + nz * cos) * k);
    const u = Math.min(0.998, Math.max(0.002, x / w + 0.5)); const v = Math.min(0.998, Math.max(0.002, z / d + 0.5));
    out.uv.push((rect[0] + u * rect[2]) / rect[4], 1 - (rect[1] + v * rect[3]) / rect[4]);
    out.local.push(x, z, w / 2, d / 2); out.meta.push(idx, side);
    return out.pos.length / 3 - 1;
  };
  const inner = ring(bevel, top); const outer = ring(0, top - bevel); const low = ring(0, top - h); const n = inner.length;
  const c = push([0, top, 0, 0, 0], 1, 0); const a = inner.map((p) => push(p, 1, 0));
  const b0 = inner.map((p) => push(p, 0.8, 0.5)); const b1 = outer.map((p) => push(p, 0.45, 0.7));
  const s0 = outer.map((p) => push(p, 0, 1)); const s1 = low.map((p) => push(p, 0, 1));
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    out.idx.push(c, a[j], a[i], b0[i], b0[j], b1[i], b1[i], b0[j], b1[j], s0[i], s0[j], s1[i], s1[i], s0[j], s1[j]);
  }
}

const buffers = () => ({ pos: [], nor: [], uv: [], local: [], meta: [], idx: [] });
function toGeometry(o) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(o.pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(o.nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(o.uv, 2));
  g.setAttribute('aLocal', new THREE.Float32BufferAttribute(o.local, 4));
  g.setAttribute('aTile', new THREE.Float32BufferAttribute(o.meta, 2));
  g.setIndex(o.idx);
  return g;
}

export class BoardFaces {
  constructor({ nodes, heights, lite = false, anisotropy = 8, isMobile = false }) {
    this.group = new THREE.Group();
    this.index = new Map();
    this.uniforms = {
      uTileLift: { value: new Float32Array(MAX) },
      uTileGlow: { value: Array.from({ length: MAX }, () => new THREE.Vector4()) },
      uTileLed: { value: Array.from({ length: MAX }, () => new THREE.Vector4()) },
      uTime: { value: 0 }
    };
    this._glow = Array.from({ length: MAX }, () => 0);
    this._c = new THREE.Color();
    const edge = buffers(); const corner = buffers(); const led = buffers();
    nodes.forEach((node, i) => {
      this.index.set(node.id, i);
      const lay = node.layout || {}; const rot = lay.textRotY ?? node.coords.rotationY ?? 0; const base = { cx: node.coords.x, cz: node.coords.z, rot, idx: i };
      if (lay.isCorner) {
        const [x, y] = CORNER.tiles[node.id]; const s = CORNER.unit;
        slab(corner, { ...base, w: s, z0: -s / 2, z1: s / 2, top: heights.ringRaise + 0.385, h: 0.06, r: 0.1, rect: [x, y, CORNER.size, CORNER.size, CORNER.atlas] });
      } else {
        const [x, y] = EDGE.tiles[node.id]; const w = Math.min(lay.width, lay.depth) - 0.14;
        slab(edge, { ...base, w, z0: EDGE.zTop, z1: EDGE.zBottom, top: heights.tileTopY + 0.004, h: 0.075, r: 0.09, rect: [x, y, EDGE.w, EDGE.h, EDGE.atlas] });
        slab(led, { ...base, w: w - 0.1, z0: 0.945, z1: 1.055, top: heights.tileTopY + 0.034, h: 0.05, r: 0.05, rect: [0, 0, 1, 1, 1] });
      }
    });
    this.edge = this._face(toGeometry(edge), 'mat_o_canh', { lite, anisotropy, roughness: 0.78, env: 0.3 });
    this.corner = this._face(toGeometry(corner), 'mat_o_goc', { lite, anisotropy, roughness: 0.56, env: 0.42 });
    this.led = this._ledMesh(toGeometry(led));
    this.group.add(this.edge, this.corner, this.led);
  }

  _texture(name, srgb, anisotropy) {
    const t = new RetryTextureLoader().load(`./assets/board/${name}.webp`);
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = anisotropy;
    return t;
  }

  _face(geometry, name, { lite, anisotropy, roughness, env }) {
    const mat = new THREE.MeshStandardMaterial({ map: this._texture(lite ? `${name}_nhe` : name, true, anisotropy), roughness, metalness: 0, envMapIntensity: env });
    const gold = { value: this._texture(`${name}_vang`, false, Math.min(4, anisotropy)) };
    this._patch(mat, {
      uniforms: { uGold: gold },
      head: 'uniform sampler2D uGold;\nfloat gFoil;\n',
      afterMap: 'gFoil = texture2D(uGold, vMapUv).r * step(vSide, .6);\ndiffuseColor.rgb *= mix(1., .74, smoothstep(.55, 1., vSide));\ndiffuseColor.rgb = mix(diffuseColor.rgb, vec3(.93, .69, .30), gFoil * .9);\n',
      rough: 'roughnessFactor = mix(roughnessFactor, .40, gFoil);\n',
      metal: 'metalnessFactor = mix(metalnessFactor, .92, gFoil);\n',
      glow: true
    });
    const mesh = new THREE.Mesh(geometry, mat);
    mesh.receiveShadow = true;
    return mesh;
  }

  _ledMesh(geometry) {
    const mat = new THREE.MeshStandardMaterial({ color: 0x8a6a3c, roughness: 0.42, metalness: 0.55, envMapIntensity: 0.5 });
    this._patch(mat, {
      uniforms: {}, head: '',
      afterMap: 'diffuseColor.rgb = mix(diffuseColor.rgb, vLed.rgb, step(.01, vLed.a));\n',
      rough: '', metal: 'metalnessFactor *= 1. - step(.01, vLed.a);\n',
      glow: false,
      emissive: 'totalEmissiveRadiance += vLed.rgb * vLed.a * (.86 + .14 * sin(uTime * 2.2 + vTile * 1.7));\n'
    });
    const mesh = new THREE.Mesh(geometry, mat);
    mesh.receiveShadow = true;
    return mesh;
  }

  _patch(mat, { uniforms, head, afterMap, rough, metal, glow, emissive = '' }) {
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.uniforms, uniforms);
      s.vertexShader = s.vertexShader
        .replace('#include <common>', `#include <common>
attribute vec4 aLocal; attribute vec2 aTile;
uniform float uTileLift[${MAX}]; uniform vec4 uTileGlow[${MAX}]; uniform vec4 uTileLed[${MAX}];
varying vec4 vLocal; varying float vSide; varying float vTile; varying vec4 vGlow; varying vec4 vLed;`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
int tileI = int(aTile.x + .5); transformed.y += uTileLift[tileI];
vLocal = aLocal; vSide = aTile.y; vTile = aTile.x; vGlow = uTileGlow[tileI]; vLed = uTileLed[tileI];`);
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', `#include <common>
varying vec4 vLocal; varying float vSide; varying float vTile; varying vec4 vGlow; varying vec4 vLed; uniform float uTime;
${head}`)
        .replace('#include <map_fragment>', `#include <map_fragment>\n${afterMap}`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${rough}`)
        .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${metal}`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${emissive}${glow ? `
if (vGlow.a > .002) {
  vec2 q = vLocal.zw - abs(vLocal.xy); float e = min(q.x, q.y);
  float rim = .7 * exp(-e * 7.) + smoothstep(.09, .03, e);
  totalEmissiveRadiance += vGlow.rgb * vGlow.a * rim * (.82 + .18 * sin(uTime * 4.));
}` : ''}`);
    };
    mat.customProgramCacheKey = () => `board-face-${glow ? 1 : 0}`;
  }

  /** Đèn báo chủ đất; hex = null thì trả về thanh đồng chưa bật. */
  setLed(id, hex, intensity = 0) {
    const v = this.uniforms.uTileLed.value[this.index.get(id)];
    if (!v) return;
    if (hex == null) { v.set(0, 0, 0, 0); return; }
    this._c.setHex(hex);
    v.set(this._c.r, this._c.g, this._c.b, intensity);
  }

  setLift(id, y) {
    const i = this.index.get(id);
    if (i != null) this.uniforms.uTileLift.value[i] = y;
  }

  /** Viền sáng quanh ô; level = 0 thì tắt dần. */
  setGlow(id, hex, level) {
    const i = this.index.get(id);
    if (i == null) return;
    this._glow[i] = level;
    if (level > 0) { this._c.setHex(hex); const v = this.uniforms.uTileGlow.value[i]; v.x = this._c.r; v.y = this._c.g; v.z = this._c.b; }
  }

  update(dt, elapsed) {
    this.uniforms.uTime.value = elapsed;
    const k = 1 - Math.exp(-dt * 10); const g = this.uniforms.uTileGlow.value;
    for (let i = 0; i < MAX; i++) if (g[i].w !== this._glow[i]) { g[i].w += (this._glow[i] - g[i].w) * k; if (Math.abs(g[i].w - this._glow[i]) < 0.004) g[i].w = this._glow[i]; }
  }

  dispose() {
    for (const m of [this.edge, this.corner, this.led]) { m.geometry.dispose(); m.material.map?.dispose(); m.material.dispose(); }
  }
}
