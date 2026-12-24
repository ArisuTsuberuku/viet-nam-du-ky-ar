/**
 * terrain3d.js — Vật liệu và phép đo cho sa bàn dựng từ số liệu độ cao thật.
 *
 * Ảnh do scripts/sa_ban/ sinh sẵn: màu, pháp tuyến, và ảnh phụ (R = độ nước, G = độ nhám, B = đèn thành phố).
 * Dải 1/32 cuối ảnh là vân lớp đất đá cho vách tỉnh, nên mọi UV bản đồ đều co theo trục đứng 31/32.
 */
import * as THREE from 'three';
import { shrinkTexture, textureLimits } from './deviceTier.js?v=64';
import { RetryTextureLoader } from './textureRetry.js?v=1';

const VER = 'v=61';
const MAP_V = 31 / 32;

export class Terrain3D {
  constructor(renderer, { high = false } = {}) {
    this.renderer = renderer;
    this.high = high;
    this.uniforms = {
      uTime: { value: 0 }, uCity: { value: 0 }, uWave: { value: 1 }, uPhu: { value: null }, uSunGlint: { value: new THREE.Color(1, 0.96, 0.86) },
      uTroi: { value: null }, uGio: { value: new THREE.Vector2(0.4, 0.14) }, uDem: { value: 0 }
    };
    this._tex = null;
  }

  textures() {
    if (this._tex) return this._tex;
    const loader = new RetryTextureLoader();
    const aniso = Math.min(8, this.renderer?.capabilities?.getMaxAnisotropy?.() || 4);
    const { max } = textureLimits();
    const load = (file, srgb = false) => {
      // Màu bản đồ giữ nguyên cỡ để chữ và đường biên rõ; ảnh pháp tuyến thu nhỏ trên máy cảm ứng
      const t = loader.load(`./assets/${file}?${VER}`, srgb ? undefined : (x) => shrinkTexture(x, max));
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
    const own = m.userData.owner = { value: new THREE.Vector4(1, 1, 1, 0) }; // màu chủ sở hữu và mức nhô lên của mảnh tỉnh
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U, { uChu: own });
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vSaBan;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvSaBan = uv;');
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', `#include <common>
varying vec2 vSaBan; uniform sampler2D uPhu; uniform float uTime, uCity, uWave; uniform vec3 uSunGlint; uniform sampler2D uTroi; uniform vec2 uGio; uniform float uDem; uniform vec4 uChu;
float hMay(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float nMay(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hMay(i),hMay(i+vec2(1,0)),f.x),mix(hMay(i+vec2(0,1)),hMay(i+vec2(1,1)),f.x),f.y); }
vec4 phuSaBan(){ return vSaBan.y > 1. ? vec4(0.,.9,0.,1.) : texture2D(uPhu, vSaBan*vec2(1.,${MAP_V})); }
float songH(vec2 p){ float t=uTime; return sin(p.x*2.1+p.y*1.3+t*.55)*.5 + sin(p.x*-1.6+p.y*3.2-t*.7)*.35 + sin(p.x*5.3+p.y*4.1+t*1.15)*.16 + sin(p.x*-7.9+p.y*6.4-t*1.5)*.09; }`)
        // Thời tiết trên mặt đất: hơi nóng rung nhẹ, đất ướt sẫm và bóng, bóng mây trôi, tuyết trên vùng cao
        .replace('#include <map_fragment>', `vec4 troi = vSaBan.y > 1. ? vec4(0.) : texture2D(uTroi, vSaBan);
vec2 rung = troi.b*(1.-uDem)*.00042*vec2(sin(vSaBan.y*620.+uTime*3.1), cos(vSaBan.x*540.-uTime*2.7));
diffuseColor *= texture2D(map, vMapUv + rung);
{ vec2 mp = vSaBan*9.5 - uGio*uTime*.11; float bong = nMay(mp)*.62 + nMay(mp*2.1+3.7)*.38;
  bong = smoothstep(.56-.34*troi.r, .80-.22*troi.r, bong)*(1.-.75*troi.b)*step(vSaBan.y,1.);
  diffuseColor.rgb *= 1. - bong*(.20+.22*troi.r)*(1.-.6*uDem);
  diffuseColor.rgb *= mix(vec3(1.), vec3(.66,.72,.78), max(troi.g*.8, troi.r*.45));
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(1.22,1.10,.80)+vec3(.018,.010,0.), troi.b*(1.-uDem));
  float tuyet = troi.a*smoothstep(.45,.62, nMay(vSaBan*300.)*.5+nMay(vSaBan*90.)*.5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86,.90,.96), tuyet*.85); }
// Vách mảnh tỉnh đã có chủ mang màu người chơi, vẫn thấy vân lớp đất đá
if (vSaBan.y > 1.) { float l = dot(diffuseColor.rgb, vec3(.3,.6,.1)); diffuseColor.rgb = mix(diffuseColor.rgb, uChu.rgb*(.28+2.6*l), .86*uChu.w); }`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
roughnessFactor *= 1. - .45*troi.g;
vec4 phu = phuSaBan(); float nuoc = smoothstep(.35,.75,phu.r); roughnessFactor = mix(roughnessFactor, ${sea ? '.30' : '.38'}, nuoc);`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
${sea ? `{ vec2 p = vSaBan*37.9; float e=.06; float h=songH(p*1.7), hx=songH((p+vec2(e,0.))*1.7), hz=songH((p+vec2(0.,e))*1.7);
  float xa = smoothstep(70., 18., length(vViewPosition));
  vec3 w = normalize(vec3(-(hx-h)/e, 1./(.052*uWave*xa+1e-4), -(hz-h)/e));
  normal = normalize(mix(normal, normalize(normal*2. + (viewMatrix*vec4(w,0.)).xyz*1.0), nuoc)); }` : ''}`)
        // Nắng rọi mặt nước chỉ thành ánh lấp lánh, không loá trắng cả vùng biển
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
{ vec2 g = vSaBan*260.; float lap = smoothstep(.60,.82, nMay(g+vec2(uTime*.9,-uTime*.5))*.6 + nMay(g*1.9-vec2(uTime*.7,uTime*1.1))*.4);
  reflectedLight.directSpecular = mix(reflectedLight.directSpecular, min(reflectedLight.directSpecular, vec3(1.))*(.07+.55*lap), nuoc); }`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
totalEmissiveRadiance += vec3(1.,.70,.34)*phu.b*phu.b*uCity*2.6;
${sea ? 'totalEmissiveRadiance += diffuseColor.rgb*.045*nuoc;' : ''}`);
    };
    m.customProgramCacheKey = () => (sea ? 'sa-ban-bien' : 'sa-ban-dat');
  }

  liftBeamGeometry() {
    return this._beamGeo ||= new THREE.CylinderGeometry(1, 0.62, 1, 28, 1, true);
  }

  /** Cột sáng mềm nối chỗ khuyết trên sa bàn với mảnh tỉnh đang nhô lên: tan ở hai mép, bụi sáng bay lên. */
  liftBeam() {
    return new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
      uniforms: { uColor: { value: new THREE.Color(0xf5b82e) }, uOpacity: { value: 0 }, uTime: this.uniforms.uTime },
      vertexShader: `#include <common>
#include <logdepthbuf_pars_vertex>
varying vec2 vUv; varying float vF;
void main(){ vUv = uv; vec4 mv = modelViewMatrix*vec4(position,1.); vec3 n = normalize(normalMatrix*vec3(normal.x,0.,normal.z)); vF = abs(dot(n, normalize(-mv.xyz))); gl_Position = projectionMatrix*mv;
#include <logdepthbuf_vertex>
}`,
      fragmentShader: `#include <common>
#include <logdepthbuf_pars_fragment>
varying vec2 vUv; varying float vF; uniform vec3 uColor; uniform float uOpacity, uTime;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
void main(){
  #include <logdepthbuf_fragment>
  // Khử răng cưa 4x nội suy vF ra ngoài mép tam giác nên vF có thể âm; pow của số âm là NaN trên card thật
  float vf = clamp(vF, 0., 1.); float soft = pow(vf, 2.2); float ends = smoothstep(0.,.16,vUv.y)*smoothstep(1.,.45,vUv.y);
  vec2 g = vec2(vUv.x*30., vUv.y*15.-uTime*.8); vec2 id = floor(g); vec2 f = fract(g)-.5; float r = h(id);
  float bui = step(.80,r)*smoothstep(.20,.0,length(f*vec2(1.,.75)+vec2(r-.9,0.)));
  vec3 c = mix(uColor, vec3(1.,.93,.72), .35);
  gl_FragColor = vec4(c*(soft*.30+bui*vf*1.3)*ends*uOpacity, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`
    });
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

  /** Tâm mảnh tỉnh trên ảnh sa bàn (để biết tỉnh nằm ở đâu trên bản đồ thời tiết). */
  static centerUv(geometry) {
    const uv = geometry.attributes.uv;
    const b = [1, 1, 0, 0];
    for (let i = 0; i < uv.count; i++) {
      const u = uv.getX(i), v = uv.getY(i);
      if (v > 1) continue;
      b[0] = Math.min(b[0], u); b[1] = Math.min(b[1], v); b[2] = Math.max(b[2], u); b[3] = Math.max(b[3], v);
    }
    return { u: (b[0] + b[2]) / 2, v: (b[1] + b[3]) / 2 };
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

  /** Bản đồ thời tiết trống, dùng khi chưa có hoặc đã tắt thời tiết. */
  _blank() {
    if (!this._blankTex) {
      this._blankTex = new THREE.DataTexture(new Uint8Array(4), 1, 1, THREE.RGBAFormat);
      this._blankTex.needsUpdate = true;
    }
    return this._blankTex;
  }

  update(dt, night, storm, rig) {
    const U = this.uniforms;
    U.uDem.value = night;
    if (rig?.weatherMap) { U.uTroi.value = rig.enabled ? rig.weatherMap : this._blank(); U.uGio.value.copy(rig.uniforms.uWind.value); } else U.uTroi.value ||= this._blank();
    U.uTime.value += dt * (storm ? 1.9 : 1);
    U.uWave.value += ((storm ? 2.6 : 1) - U.uWave.value) * (1 - Math.exp(-dt));
    U.uCity.value = night;
  }
}
