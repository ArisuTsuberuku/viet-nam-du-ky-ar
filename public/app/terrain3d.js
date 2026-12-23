/**
 * terrain3d.js — Vật liệu và phép đo cho sa bàn dựng từ số liệu độ cao thật.
 *
 * Ảnh do scripts/sa_ban/ sinh sẵn: màu, pháp tuyến, và ảnh phụ (R = độ nước, G = độ nhám, B = đèn thành phố).
 * Dải 1/32 cuối ảnh là vân lớp đất đá cho vách tỉnh, nên mọi UV bản đồ đều co theo trục đứng 31/32.
 */
import * as THREE from 'three';

const VER = 'v=61';
const MAP_V = 31 / 32;

export class Terrain3D {
  constructor(renderer, { high = false } = {}) {
    this.renderer = renderer;
    this.high = high;
    this.uniforms = {
      uTime: { value: 0 }, uCity: { value: 0 }, uWave: { value: 1 }, uPhu: { value: null }, uSunGlint: { value: new THREE.Color(1, 0.96, 0.86) }
    };
    this._tex = null;
  }

  textures() {
    if (this._tex) return this._tex;
    const loader = new THREE.TextureLoader();
    const aniso = Math.min(8, this.renderer?.capabilities?.getMaxAnisotropy?.() || 4);
    const load = (file, srgb = false) => {
      const t = loader.load(`./assets/${file}?${VER}`);
      t.flipY = false;
      t.wrapS = THREE.RepeatWrapping;
      t.repeat.set(1, MAP_V);
      t.anisotropy = aniso;
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      return t;
    };
    const color = load('sa_ban_mau_2048.webp', true);
    this._tex = { color, normal: load('sa_ban_phap_2048.webp'), aux: load('sa_ban_phu_1024.webp') };
    this.uniforms.uPhu.value = this._tex.aux;
    if (this.high) {
      // Máy khoẻ: thay bằng ảnh 4096 khi tải xong, trong lúc chờ vẫn có bản 2048
      loader.load(`./assets/sa_ban_mau_4096.webp?${VER}`, (big) => {
        color.dispose();
        color.image = big.image;
        color.needsUpdate = true;
      });
    }
    return this._tex;
  }

  /** Vật liệu mặt đất (tỉnh, láng giềng, đảo): thêm đèn thành phố ban đêm. */
  land({ normal = 1, env = 0.3 } = {}) {
    const { color, normal: n } = this.textures();
    const m = new THREE.MeshStandardMaterial({
      map: color, normalMap: n, normalScale: new THREE.Vector2(normal, normal), roughness: 0.92, metalness: 0, envMapIntensity: env, emissive: 0x000000, emissiveIntensity: 0
    });
    this._patch(m, false);
    return m;
  }

  /** Mặt biển: màu theo tầng độ sâu, sóng lăn tăn chạy theo gió, lấp lánh nắng. */
  sea() {
    const { color, normal: n } = this.textures();
    const m = new THREE.MeshStandardMaterial({
      map: color, normalMap: n, normalScale: new THREE.Vector2(1, 1), roughness: 1, metalness: 0, envMapIntensity: 0.75
    });
    this._patch(m, true);
    return m;
  }

  _patch(m, sea) {
    const U = this.uniforms;
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vSaBan;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvSaBan = uv;');
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', `#include <common>
varying vec2 vSaBan; uniform sampler2D uPhu; uniform float uTime, uCity, uWave; uniform vec3 uSunGlint;
vec4 phuSaBan(){ return vSaBan.y > 1. ? vec4(0.,.9,0.,1.) : texture2D(uPhu, vSaBan*vec2(1.,${MAP_V})); }
float songH(vec2 p){ float t=uTime; return sin(p.x*2.1+p.y*1.3+t*.55)*.5 + sin(p.x*-1.6+p.y*3.2-t*.7)*.35 + sin(p.x*5.3+p.y*4.1+t*1.15)*.16 + sin(p.x*-7.9+p.y*6.4-t*1.5)*.09; }`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
vec4 phu = phuSaBan(); float nuoc = smoothstep(.35,.75,phu.r); roughnessFactor = mix(roughnessFactor, ${sea ? '.30' : '.38'}, nuoc);`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
${sea ? `{ vec2 p = vSaBan*37.9; float e=.06; float h=songH(p*1.7), hx=songH((p+vec2(e,0.))*1.7), hz=songH((p+vec2(0.,e))*1.7);
  float xa = smoothstep(70., 18., length(vViewPosition));
  vec3 w = normalize(vec3(-(hx-h)/e, 1./(.052*uWave*xa+1e-4), -(hz-h)/e));
  normal = normalize(mix(normal, normalize(normal*2. + (viewMatrix*vec4(w,0.)).xyz*1.0), nuoc)); }` : ''}`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
totalEmissiveRadiance += vec3(1.,.70,.34)*phu.b*phu.b*uCity*2.6;
${sea ? 'totalEmissiveRadiance += diffuseColor.rgb*.045*nuoc;' : ''}`);
    };
    m.customProgramCacheKey = () => (sea ? 'sa-ban-bien' : 'sa-ban-dat');
  }

  /** Viền trên của mảnh tỉnh, lấy từ các cạnh vách (đỉnh vách trên có v ≈ 1,0035). */
  rimLines(geometry) {
    const p = geometry.attributes.position;
    const uv = geometry.attributes.uv;
    const idx = geometry.index;
    const out = [];
    const top = (i) => uv.getY(i) > 1.001 && uv.getY(i) < 1.0045;
    for (let i = 0; i < idx.count; i += 3) {
      const t = [idx.getX(i), idx.getX(i + 1), idx.getX(i + 2)];
      const on = t.filter(top);
      if (on.length !== 2 || t.some((v) => uv.getY(v) <= 1.001)) continue;
      for (const v of on) out.push(p.getX(v), p.getY(v) + 0.006, p.getZ(v));
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(out, 3));
    return g;
  }

  /** Độ cao mặt đất lớn nhất trong vòng tròn (để đặt công trình không bị lún vào núi). */
  static groundY(geometry, x, z, r) {
    const p = geometry.attributes.position;
    const uv = geometry.attributes.uv;
    let hi = -Infinity;
    let near = 0.19;
    let nd = Infinity;
    for (let i = 0; i < p.count; i++) {
      if (uv.getY(i) > 1) continue;
      const d = Math.hypot(p.getX(i) - x, p.getZ(i) - z);
      if (d < r && p.getY(i) > hi) hi = p.getY(i);
      if (d < nd) { nd = d; near = p.getY(i); }
    }
    return Math.max(hi, near);
  }

  update(dt, night, storm) {
    const U = this.uniforms;
    U.uTime.value += dt * (storm ? 1.9 : 1);
    U.uWave.value += ((storm ? 2.6 : 1) - U.uWave.value) * (1 - Math.exp(-dt));
    U.uCity.value = night;
  }
}
