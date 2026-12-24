/**
 * weather3d.js — Thời tiết và lễ hội trên bản đồ, theo vùng khí hậu và tháng của ván chơi.
 *
 * Chỉ để nhìn: không đổi luật, không đổi tiền. Lịch nằm ở assets/weather_calendar.json.
 * Mỗi tỉnh là một "ô trời"; toàn bộ mây, mưa, sương, nắng, cánh hoa, đèn lồng, bông tuyết vẽ bằng
 * MỘT lệnh vẽ (tấm phẳng nhân bản, chuyển động tính trong GPU), trạng thái từng ô đọc từ một ảnh dữ liệu.
 * Cả bản đồ chỉ có MỘT mặt trời, treo trên vùng nắng nhất và rọi tia xuống các tỉnh đang nắng gắt;
 * đất ướt, đất nắng, bóng mây do chính vật liệu sa bàn vẽ từ "bản đồ thời tiết" (weatherMap).
 */
import * as THREE from 'three';
import { fetchBody } from './netRetry.js?v=1';

const KIND = { cloud: 0, mist: 1, beam: 2, bit: 4, rain: 5 };
const MAP = 48; // bản đồ thời tiết phủ sa bàn (ô), truyền cho mặt đất để đổi màu đất ướt, đất nắng
const PER_CELL = [[KIND.mist, 2], [KIND.beam, 1], [KIND.cloud, 4], [KIND.rain, 20], [KIND.bit, 9]];
const BIT = { none: 0, dao: 1, mai: 2, den: 3, tuyet: 4 };
const N_FOCUS = 6;
const lerp = THREE.MathUtils.lerp;

const VERT = /* glsl */ `
precision highp float;
#include <common>
#include <logdepthbuf_pars_vertex>
attribute float aCell; attribute float aKind; attribute vec4 aRnd;
uniform sampler2D uCells; uniform float uTime; uniform vec2 uWind; uniform float uFlash; uniform float uFlashCell; uniform float uMapCells; uniform vec3 uSun; uniform vec3 uSunDir;
varying vec2 vUv; varying float vKind; varying float vAlpha; varying float vDark; varying float vAdd; varying float vFlash; varying vec2 vQ; varying float vLow;
mat2 rot(float a){ float c=cos(a), s=sin(a); return mat2(c,-s,s,c); }
void main(){
  int ci = int(aCell+.5);
  vec4 A = texelFetch(uCells, ivec2(ci,0), 0);   // x y z bán kính
  vec4 B = texelFetch(uCells, ivec2(ci,1), 0);   // mây xám mưa sương
  vec4 C = texelFetch(uCells, ivec2(ci,2), 0);   // nắng gắt, loại hạt, lượng hạt, độ cao mây
  float s = A.w, H = C.w, t = uTime;
  vec3 p = A.xyz; vec2 q = position.xy; float size = 0.; vec2 cellUv = vec2(0.); float a = 0.;
  vQ = q; vKind = aKind; vDark = B.y; vAdd = 0.; vFlash = (abs(aCell-uFlashCell)<.5 ? uFlash : uFlash*.22);
  float onMap = step(aCell+.5, uMapCells);   // ô trên bản đồ: mây nhỏ và thưa hơn để không che địa hình
  vec3 wp; bool flatY = false; bool upright = false;
  if (aKind < .5) {                       // mây tích: trôi theo gió qua cả vùng, tan ở cuối đường rồi hiện lại đầu gió
    float vis = smoothstep(aRnd.w-.18, aRnd.w+.12, B.x);
    float go = fract(aRnd.x + t*(.010+.012*aRnd.y)*(.5+length(uWind)));
    float edge = smoothstep(0.,.22,go)*smoothstep(1.,.78,go);
    float big = mix(.42, 1.25, aRnd.y*aRnd.y);
    vec2 w = normalize(uWind+vec2(1e-3)); vec2 across = vec2(-w.y, w.x);
    vec2 off = w*(go-.5)*mix(2.0,4.2,onMap)*s + across*(aRnd.z-.5)*mix(1.7,2.3,onMap)*s;
    wp = p + vec3(off.x, H+(aRnd.w-.4)*1.0*s, off.y);
    size = s*big*(.35+.65*vis)*(.55+.45*edge)*(1.+.12*B.y)*mix(1.,.78,onMap); a = vis*edge*mix(.84,.95,B.y);
    if (fract(aRnd.z*7.3) > .5) q.x = -q.x;
    cellUv = vec2(floor(fract(aRnd.z*3.7)*2.99), 0.);
  } else if (aKind < 1.5) {               // sương là mặt đất
    wp = p + vec3((aRnd.x-.5)*1.7*s+sin(t*.08+aRnd.y*6.28)*.6*s, .34+.30*aRnd.y, (aRnd.z-.5)*1.5*s);
    size = s*(1.7+.9*aRnd.x); q.y *= .5; a = B.w*mix(.60,.40,onMap); cellUv = vec2(3.,0.);
  } else if (aKind < 3.5) {               // tia nắng: từ mặt trời chung rọi xuống tỉnh nắng gắt
    vec3 from = onMap > .5 ? uSun : p + uSunDir*7.;
    vec3 to = p + vec3((aRnd.x-.5)*.5*s, 0., (aRnd.z-.5)*.5*s);
    float k = position.y*.5+.5; vec3 dir = to-from;
    vec3 side = normalize(cross(dir, cameraPosition-mix(to,from,k)));
    wp = mix(to, from, k) + side*position.x*mix(1.05*s, .16, k);
    a = C.x*(.115+.035*sin(t*(.5+.4*aRnd.y)+aRnd.x*6.28))*mix(1.,.8,onMap); size = -1.; vAdd = 1.;
  } else if (aKind < 4.5) {               // cánh hoa, đèn lồng, bông tuyết
    float k = C.y; float up = k>2.5&&k<3.5 ? 1. : 0.;
    float f = fract(t*mix(.085,.055,up)*(.7+.6*aRnd.y)+aRnd.x);
    float y = mix((1.-f)*(H+.2), .3+f*(H+1.7), up);
    float sw = t*(.8+aRnd.z)+aRnd.w*6.28;
    wp = p + vec3((aRnd.z-.5)*2.1*s+sin(sw)*.20, y, (aRnd.w-.5)*1.9*s+cos(sw*.8)*.18);
    size = mix(.15,.36,up)*(.75+.5*aRnd.y)*(k>3.5?.72:1.)*mix(.8,1.,s); if(up<.5) q = rot(sw)*q;
    a = step(.5,k)*C.z*smoothstep(0.,.10,f)*smoothstep(1.,.86,f);
    cellUv = vec2(k<2.5?2.:3., 1.); vAdd = up*.35;
    vUv = (vec2(position.x*.25+.25 + ((k>1.5&&k<2.5)||k>3.5 ? .5 : 0.), .5-position.y*.5) + cellUv)/vec2(4.,2.);
  } else if (aKind < 5.5) {               // hạt mưa
    float heavy = smoothstep(.2,.8,B.z);
    float sp = mix(1.5,3.3,heavy)*(.85+.3*aRnd.y);
    float f = fract(t*sp/max(H,.5)+aRnd.w);
    float y = (1.-f)*H; vec3 dir = normalize(vec3(uWind.x*.34,-1.,uWind.y*.34));
    wp = p + vec3((aRnd.x-.5)*2.2*s,0.,(aRnd.z-.5)*2.0*s) + vec3(0.,y,0.) - vec3(dir.x,0.,dir.z)*y;
    vec3 side = normalize(cross(dir, cameraPosition-wp));
    float len = mix(.13,.42,heavy);
    wp += dir*position.y*len + side*position.x*mix(.010,.017,heavy);
    a = step(aRnd.y*.96, B.z)*mix(.42,.62,heavy)*smoothstep(0.,.06,f); size = -1.; upright = true;
  }
  if (aKind < 3.5) vUv = (vec2(position.x*.5+.5, .5-position.y*.5)+cellUv)/vec2(4.,2.);
  else if (aKind > 4.5) vUv = vec2(0.);
  vec4 mv = viewMatrix*vec4(wp,1.);
  if (size > 0.) mv.xy += q*size;
  vLow = aKind > .5 && aKind < 1.5 ? wp.y + q.y*size*viewMatrix[1][1] - p.y : 9.;
  // mây sát ống kính thì mờ đi để không che quân cờ
  if (aKind < 3.5) a *= smoothstep(5.,13.,-mv.z);
  vAlpha = a;
  gl_Position = projectionMatrix*mv;
  #include <logdepthbuf_vertex>
  if (a < .004) gl_Position = vec4(2.,2.,2.,1.);
}`;

const FRAG = /* glsl */ `
precision highp float;
#include <common>
#include <logdepthbuf_pars_fragment>
uniform sampler2D uAtlas; uniform vec3 uLight; uniform float uGain;
varying vec2 vUv; varying float vKind; varying float vAlpha; varying float vDark; varying float vAdd; varying float vFlash; varying vec2 vQ; varying float vLow;
void main(){
  #include <logdepthbuf_fragment>
  vec4 o;
  if (vKind > 1.5 && vKind < 3.5) {       // tia nắng: đậm giữa, tan ở hai mép và ở chân
    float e = 1.-abs(vQ.x); e *= e*(.75+.25*sin(vQ.x*9.+vQ.y*2.)); float k = vQ.y*.5+.5;
    o = vec4(vec3(1.,.70,.28)*1.15, e*vAlpha*smoothstep(0.,.22,k)*smoothstep(1.,.86,k)*mix(.75,1.5,k));
  } else if (vKind > 4.5) {
    float e = smoothstep(1.,.3,abs(vQ.x))*smoothstep(1.,.2,abs(vQ.y)); o = vec4(vec3(.72,.86,1.)*uLight*1.15, e*vAlpha);
  } else {
    vec4 tx = texture2D(uAtlas, vUv); vec3 c = tx.rgb;
    if (vKind < .5) { c *= mix(vec3(1.05,1.03,1.), vec3(.36,.40,.48), vDark); c = c*uLight + vec3(.75,.85,1.)*vFlash; }
    else if (vKind < 1.5) c *= uLight*vec3(.97,1.,1.04);
    else if (vKind > 3.5) c = pow(c,vec3(1.5))*mix(uLight, vec3(1.5), vAdd*2.);
    // sương mỏng dần khi chạm đất nên không còn vệt cắt ngang ở chân núi
    o = vec4(c, tx.a*vAlpha*smoothstep(.02,.55,vLow));
  }
  if (o.a < .004) discard;
  gl_FragColor = vec4(o.rgb*uGain, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb*o.a, o.a*(1.-vAdd));
}`;

const TYPHOON_FRAG = /* glsl */ `
precision highp float;
#include <common>
#include <logdepthbuf_pars_fragment>
varying vec2 vUv; uniform float uTime; uniform float uAlpha; uniform vec3 uLight; uniform float uFlash;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; }
void main(){
  #include <logdepthbuf_fragment>
  vec2 p = vUv*2.-1.; float r = length(p); if (r>1.) discard;
  float th = atan(p.y,p.x);
  // Bắc bán cầu: xoáy ngược chiều kim đồng hồ nhìn từ trên, gần mắt bão quay nhanh hơn
  float w = th - uTime*(.55+.42/(r+.35)) + 2.6*log(r+.06);
  vec2 q = vec2(cos(w),sin(w))*r;
  float f = fbm(q*4.2+3.)*.6 + fbm(q*9.)*.4;
  float arm = .5+.5*cos(2.*(th - uTime*.62 + 3.1*log(r+.05)));
  float wall = smoothstep(.055,.13,r);
  float d = wall*(smoothstep(1.,.22,r)*(.35+.95*arm*f*1.5) + smoothstep(.34,.12,r)*.85);
  float a = clamp(d*1.35-.16,0.,1.)*smoothstep(1.,.80,r);
  float hgt = f*.6+arm*.4; vec3 c = mix(vec3(.46,.52,.60),vec3(1.02),smoothstep(.2,.85,hgt+ .25*p.y))*uLight + uFlash*.5;
  gl_FragColor = vec4(c,a*uAlpha);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/** Mặt trời (ngày) hoặc trăng (đêm) duy nhất của bản đồ. */
const SUN_VERT = /* glsl */ `
#include <common>
#include <logdepthbuf_pars_vertex>
varying vec2 vQ; uniform float uSize;
void main(){ vQ = position.xy*2.; vec4 mv = modelViewMatrix*vec4(0.,0.,0.,1.); mv.xy += position.xy*uSize; gl_Position = projectionMatrix*mv;
#include <logdepthbuf_vertex>
}`;
const SUN_FRAG = /* glsl */ `
precision highp float;
#include <common>
#include <logdepthbuf_pars_fragment>
varying vec2 vQ; uniform sampler2D uAtlas; uniform float uTime, uK, uHot, uNight;
void main(){
  #include <logdepthbuf_fragment>
  vec2 p = vQ*2.4; float r = length(p); float th = atan(p.y,p.x);
  float aa = uTime*.10; vec2 q = mat2(cos(aa),-sin(aa),sin(aa),cos(aa))*p;
  float pulse = 1.+.03*sin(uTime*1.3);
  vec4 disc = r < .98*1.41 && max(abs(q.x),abs(q.y)) < .98 ? texture2D(uAtlas, (vec2(q.x,-q.y)*.5+.5)*vec2(.25,.5)+vec2(0.,.5)) : vec4(0.);
  vec3 dc = pow(disc.rgb,vec3(1.45))*1.55;
  float ray = .5+.5*sin(th*7.+uTime*.21)*sin(th*11.-uTime*.16+1.3);
  float halo = exp(-r*1.25*pulse)*1.05 + exp(-max(r-.7,0.)*2.1)*.30*ray;
  halo *= smoothstep(2.4,1.2,r)*(.55+.45*uHot);
  vec3 sunC = mix(vec3(1.,.80,.42)*halo, dc, disc.a); float sunA = max(disc.a, 0.);
  // trăng lưỡi liềm dịu
  float m = smoothstep(.62,.60,r); float cut = smoothstep(.56,.60,length(p-vec2(.26,.12)));
  float mg = exp(-r*1.7)*.5*smoothstep(2.4,1.2,r);
  vec3 moonC = mix(vec3(.55,.68,1.)*mg, vec3(1.05,1.02,.90), m*cut); float moonA = m*cut;
  vec3 c = mix(sunC, moonC, uNight); float a = mix(sunA, moonA, uNight);
  gl_FragColor = vec4(c*uK, a*uK);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

function flagTexture() {
  // Cờ hội ngũ sắc: năm ô vuông lồng nhau, diềm răng cưa
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 128, 128);
  g.fillStyle = '#C8102E';
  g.beginPath();
  const teeth = 9;
  const step = 128 / teeth;
  g.moveTo(0, 8);
  for (let i = 0; i < teeth; i++) { g.lineTo((i + 0.5) * step, 0); g.lineTo((i + 1) * step - 0.1, 8); }
  g.lineTo(120, 8);
  for (let i = 0; i < teeth; i++) { g.lineTo(128, (i + 0.5) * step); g.lineTo(120, (i + 1) * step); }
  g.lineTo(120, 120);
  for (let i = teeth; i > 0; i--) { g.lineTo((i - 0.5) * step, 128); g.lineTo((i - 1) * step, 120); }
  g.closePath();
  g.fill();
  [['#1F5FBF', 9], ['#F7F4E8', 21], ['#1E8A4C', 33], ['#FFD23F', 45], ['#D3202A', 55]].forEach(([col, m]) => {
    g.fillStyle = col;
    g.fillRect(m, m, 128 - 2 * m, 128 - 2 * m);
  });
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export class WeatherRig3D {
  constructor(scene, stage, { particlePool = null, soundFx = null } = {}) {
    this.scene = scene;
    this.particlePool = particlePool;
    this.soundFx = soundFx;
    this.enabled = true;
    this.calendar = null;
    this.month = 1;
    this.engineWeather = 'sunny';
    this.night = false;
    this.provinces = [];
    this.tiles = [];
    this.cells = [];
    this.festivals = [];
    this.flags = [];
    this._time = 0;
    this._slow = 0;
    this._bolt = null;
    this._nextBolt = 4;
    this._nextWork = 2;
    this.flash = 0;
    this.onChange = null;
    this.atlas = stage.tex('troi', { srgb: true, flipY: false });
    this.group = new THREE.Group();
    this.group.name = 'WEATHER_RIG';
    scene.add(this.group);
    this._ready = fetchBody('./assets/weather_calendar.json?v=60', 'json')
      .then((c) => { this.calendar = c; this._index(); this._apply(); })
      .catch(() => null);
  }

  _index() {
    this.zoneOf = new Map();
    for (const [zid, z] of Object.entries(this.calendar?.zones || {})) {
      z.provinces.forEach((p, i) => this.zoneOf.set(p, { zid, z, i }));
    }
  }

  /** provinces: [{id, get(): {x,y,z}, r}], tiles: [{id, x, y, z}] */
  setAnchors(provinces, tiles) {
    this.provinces = provinces;
    this.tiles = tiles;
    const n = provinces.length + N_FOCUS;
    this.cells = Array.from({ length: n }, (_, i) => ({
      id: provinces[i]?.id || null, focus: i >= provinces.length, a: 0, x: 0, y: 0, z: 0, r: provinces[i]?.r || 0.7,
      cur: { cloud: 0, dark: 0, rain: 0, mist: 0, sun: 0, bit: 0, amt: 0 }, to: { cloud: 0, dark: 0, rain: 0, mist: 0, sun: 0, bit: 0, amt: 0 }
    }));
    // Nơi các tỉnh nhỏ nằm sát nhau (đồng bằng Bắc Bộ, Nam Bộ) thì mỗi tỉnh ít mây hơn để còn nhìn thấy đất
    const at = provinces.map((p) => ({ ...p.get() }));
    provinces.forEach((p, i) => {
      const near = at.reduce((s, q, j) => s + (j !== i ? Math.max(0, 1 - Math.hypot(q.x - at[i].x, q.z - at[i].z) / 3.2) : 0), 0);
      this.cells[i].thin = 1 / (1 + 0.16 * near);
      this.cells[i].uv = p.uv || null;
    });
    this.mapData ||= new Uint8Array(MAP * MAP * 4);
    if (!this.weatherMap) {
      this.weatherMap = new THREE.DataTexture(this.mapData, MAP, MAP, THREE.RGBAFormat);
      this.weatherMap.magFilter = this.weatherMap.minFilter = THREE.LinearFilter;
      this.weatherMap.needsUpdate = true;
    }
    this.data = new Float32Array(n * 3 * 4);
    this.cellTex = new THREE.DataTexture(this.data, n, 3, THREE.RGBAFormat, THREE.FloatType);
    this.cellTex.needsUpdate = true;
    this._buildSprites(n);
    this._apply();
  }

  _buildSprites(n) {
    if (this.mesh) { this.group.remove(this.mesh); this.mesh.geometry.dispose(); }
    const list = [];
    let seed = 7;
    const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    for (const [kind, count] of PER_CELL) {
      for (let c = 0; c < n; c++) for (let k = 0; k < count; k++) list.push([c, kind, rnd(), rnd(), rnd(), (k + 0.15 + rnd() * 0.7) / count]);
    }
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('aCell', new THREE.InstancedBufferAttribute(Float32Array.from(list, (v) => v[0]), 1));
    g.setAttribute('aKind', new THREE.InstancedBufferAttribute(Float32Array.from(list, (v) => v[1]), 1));
    g.setAttribute('aRnd', new THREE.InstancedBufferAttribute(Float32Array.from(list.flatMap((v) => v.slice(2))), 4));
    g.instanceCount = list.length;
    this.uniforms = {
      uCells: { value: this.cellTex }, uAtlas: { value: this.atlas }, uTime: { value: 0 }, uWind: { value: new THREE.Vector2(0.35, 0.12) },
      uLight: { value: new THREE.Color(1, 1, 1) }, uFlash: { value: 0 }, uFlashCell: { value: -1 }, uMapCells: { value: this.provinces.length }, uGain: { value: 1 },
      uSun: { value: new THREE.Vector3(0, 6, 0) }, uSunDir: { value: new THREE.Vector3(-42, 48, -26).normalize() }
    };
    const m = new THREE.ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, uniforms: this.uniforms, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation
    });
    this.mesh = new THREE.Mesh(g, m);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 8;
    this.mesh.raycast = () => {};
    this.group.add(this.mesh);

    if (!this.sun) {
      this.sunU = { uAtlas: { value: this.atlas }, uTime: { value: 0 }, uK: { value: 0 }, uHot: { value: 0 }, uNight: { value: 0 }, uSize: { value: 3 } };
      this.sun = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
        vertexShader: SUN_VERT, fragmentShader: SUN_FRAG, uniforms: this.sunU, transparent: true, depthWrite: false,
        blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation
      }));
      this.sun.frustumCulled = false;
      this.sun.renderOrder = 7.5;
      this.sun.raycast = () => {};
      this.sun.position.set(0, 6, 0);
      this.group.add(this.sun);
    }

    if (!this.typhoon) {
      this.tyUniforms = { uTime: { value: 0 }, uAlpha: { value: 0 }, uLight: this.uniforms.uLight, uFlash: this.uniforms.uFlash };
      const geo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
      this.typhoon = new THREE.Mesh(geo, new THREE.ShaderMaterial({
        vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nvarying vec2 vUv;\nvoid main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.);\n#include <logdepthbuf_vertex>\n}',
        fragmentShader: TYPHOON_FRAG, uniforms: this.tyUniforms, transparent: true, depthWrite: false, side: THREE.DoubleSide
      }));
      this.typhoon.scale.setScalar(10.5);
      this.typhoon.renderOrder = 7;
      this.typhoon.visible = false;
      this.typhoon.raycast = () => {};
      this.group.add(this.typhoon);
      this.tyUniforms.uLight = this.typhoon.material.uniforms.uLight = this.uniforms.uLight;
    } else {
      this.typhoon.material.uniforms.uLight = this.uniforms.uLight;
      this.typhoon.material.uniforms.uFlash = this.uniforms.uFlash;
    }
  }

  setState({ month, weather, night }) {
    const m = Math.min(12, Math.max(1, Number(month) || 1));
    const changed = m !== this.month || weather !== this.engineWeather;
    this.month = m;
    this.engineWeather = weather || 'sunny';
    this.night = Boolean(night);
    if (changed || !this._applied) this._apply();
  }

  /** Điều kiện của một tỉnh trong tháng (đã tính bão của ván chơi). */
  conditionOf(provinceId) {
    const z = this.zoneOf?.get(provinceId);
    if (!z) return null;
    let key = z.z.months[this.month - 1];
    if (this.engineWeather === 'storm') {
      const land = this.landfall();
      const lz = this.zoneOf.get(land)?.zid;
      if (z.zid === lz) key = 'bao';
      else if (key.startsWith('nang')) key = 'nhieu_may';
    } else if (key === 'bao') key = 'mua_rao';
    return key;
  }

  landfall() {
    const map = this.calendar?.typhoon?.landfall || {};
    if (map[this.month]) return map[this.month];
    const ks = Object.keys(map).map(Number);
    const k = ks.sort((a, b) => Math.abs(a - this.month) - Math.abs(b - this.month))[0];
    return map[k];
  }

  _apply() {
    if (!this.calendar || !this.cells.length) return;
    this._applied = true;
    const cal = this.calendar;
    this.festivals = cal.festivals.filter((f) => f.months.includes(this.month));
    const national = this.festivals.find((f) => !f.nodeId);
    const byNode = new Map(this.festivals.filter((f) => f.nodeId).map((f) => [f.nodeId, f]));
    this._byNode = byNode;
    this._national = national;
    for (const c of this.cells) this._target(c);
    this._syncFlags();
    this.onChange?.(this.summary());
  }

  _target(c) {
    const to = c.to;
    if (!c.id) { to.cloud = to.rain = to.mist = to.sun = to.amt = 0; return; }
    const z = this.zoneOf.get(c.id);
    const cond = this.calendar.conditions[this.conditionOf(c.id)];
    if (!z || !cond) return;
    const j = 0.86 + 0.28 * ((z.i * 0.37 + z.zid.length * 0.13) % 1);
    to.cloud = Math.min(1, cond.cloud * j);
    to.dark = cond.dark;
    to.rain = cond.rain;
    to.mist = cond.mist * j;
    // Nắng gắt chỉ làm sáng đất và có tia nắng; mặt trời là một cái chung cho cả bản đồ (xem _updateSun)
    to.sun = cond.sun ? 1 : 0;
    c.fair = cond.sun ? 1 : cond.rain || cond.mist || cond.cloud > 0.5 ? 0 : 0.45;
    if (!c.focus) to.cloud *= c.thin ?? 1;
    const f = this._byNode.get(c.id);
    const snow = this.calendar.snow?.months.includes(this.month) && this.calendar.snow.provinces.includes(c.id);
    let bit = BIT.none;
    if (snow) bit = BIT.tuyet;
    else if (f?.kind === 'den' || (this._national?.kind === 'den' && (c.focus || z.i % 3 === 0))) bit = BIT.den;
    else if (f?.kind === 'hoa' || (this._national?.kind === 'hoa' && (c.focus || z.i % 2 === 0))) bit = ['tay_bac', 'dong_bac', 'dong_bang_bac_bo', 'bac_trung_bo'].includes(z.zid) ? BIT.dao : BIT.mai;
    if (bit !== BIT.none) c.cur.bit = bit;
    to.bit = bit;
    to.amt = bit === BIT.none ? 0 : 1;
    c.thunder = cond.thunder || 0;
  }

  _syncFlags() {
    const want = this.festivals.filter((f) => f.nodeId && this.provinces.some((p) => p.id === f.nodeId));
    while (this.flags.length < want.length) {
      this._flagTex ||= flagTexture();
      this._poleGeo ||= new THREE.CylinderGeometry(0.022, 0.03, 1.7, 6).translate(0, 0.85, 0);
      this._poleMat ||= new THREE.MeshStandardMaterial({ color: 0xb8893a, roughness: 0.45, metalness: 0.6 });
      const g = new THREE.Group();
      const pole = new THREE.Mesh(this._poleGeo, this._poleMat);
      const cloth = new THREE.Mesh(
        new THREE.PlaneGeometry(0.92, 0.92, 9, 1).translate(0.48, 1.22, 0),
        new THREE.MeshStandardMaterial({ map: this._flagTex, side: THREE.DoubleSide, alphaTest: 0.4, roughness: 0.8 })
      );
      cloth.castShadow = pole.castShadow = true;
      cloth.userData.base = cloth.geometry.attributes.position.array.slice();
      g.add(pole, cloth);
      this.group.add(g);
      this.flags.push({ g, cloth, phase: this.flags.length * 1.7, grow: 0, id: null });
    }
    this.flags.forEach((fl, i) => {
      const f = want[i];
      if (fl.id !== (f?.nodeId || null)) fl.grow = 0;
      fl.id = f?.nodeId || null;
      fl.g.visible = Boolean(f);
    });
  }

  /** Tóm tắt cho giao diện: tháng, thời tiết từng vùng, lễ hội. */
  summary() {
    if (!this.calendar) return null;
    const zones = Object.entries(this.calendar.zones).map(([id, z]) => {
      const key = this.conditionOf(z.provinces[0]);
      const c = this.calendar.conditions[key];
      return { id, name: z.name, key, label: c.label, icon: c.icon };
    });
    return { month: this.month, storm: this.engineWeather === 'storm', landfall: this.engineWeather === 'storm' ? this.landfall() : null, zones, festivals: this.festivals };
  }

  setEnabled(on) {
    this.enabled = Boolean(on);
    this.group.visible = this.enabled;
  }

  /** Tỉnh đang được xem kĩ thì mây tan bớt. */
  setClearProvince(id) { this.clearId = id || null; }

  _assignFocus(target, camDist) {
    // Sáu ô tỉnh gần chỗ đang nhìn nhất có thời tiết thu nhỏ ngay trên ô
    const base = this.provinces.length;
    const near = camDist < 46
      ? this.tiles.map((t) => ({ t, d: Math.hypot(t.x - target.x, t.z - target.z) })).filter((o) => o.d < 9).sort((a, b) => a.d - b.d).slice(0, N_FOCUS).map((o) => o.t)
      : [];
    const keep = new Set(near.map((t) => t.id));
    const slots = this.cells.slice(base);
    for (const c of slots) if (c.id && !keep.has(c.id)) c.want = null; else c.want = c.id;
    for (const t of near) {
      if (slots.some((c) => c.id === t.id)) continue;
      const free = slots.find((c) => (!c.id || c.want === null) && c.a < 0.03);
      if (!free) continue;
      free.id = free.want = t.id;
      free.x = t.x; free.y = t.y; free.z = t.z; free.r = 0.62;
      this._target(free);
      Object.assign(free.cur, free.to);
    }
  }

  _strike(cell) {
    const top = cell.h;
    const pts = [];
    let x = 0, z = 0;
    const n = 9;
    for (let i = 0; i <= n; i++) {
      pts.push([x, top * (1 - i / n), z]);
      x += (Math.random() - 0.5) * 0.42 * cell.r;
      z += (Math.random() - 0.5) * 0.3 * cell.r;
    }
    const pos = [];
    const quad = (a, b, w) => pos.push(a[0] - w, a[1], a[2], a[0] + w, a[1], a[2], b[0] + w * 0.8, b[1], b[2], a[0] - w, a[1], a[2], b[0] + w * 0.8, b[1], b[2], b[0] - w * 0.8, b[1], b[2]);
    for (let i = 0; i < n; i++) quad(pts[i], pts[i + 1], 0.045 * (1 - i / n) + 0.014);
    let p = pts[3];
    for (let i = 0; i < 4; i++) { const q = [p[0] + 0.22 * cell.r, p[1] - top * 0.09, p[2] + 0.05]; quad(p, q, 0.018 - i * 0.003); p = q; }
    if (!this._bolt) {
      this._bolt = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 6, 8), side: THREE.DoubleSide, transparent: true, depthWrite: false }));
      this._bolt.renderOrder = 9;
      this._bolt.frustumCulled = false;
      this._bolt.raycast = () => {};
      this.group.add(this._bolt);
    }
    this._bolt.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    this._bolt.position.set(cell.x, cell.y, cell.z);
    this._boltT = 0;
    this.uniforms.uFlashCell.value = this.cells.indexOf(cell);
    if (this._time - (this._lastThunder || -99) > 9) {
      this._lastThunder = this._time;
      this.soundFx?.playThunder?.(cell.focus ? 0.5 : 0.28);
    }
  }

  /** Bản đồ thời tiết theo UV sa bàn: R = mây và u ám, G = mưa ướt, B = nắng gắt, A = tuyết. */
  _paintMap() {
    const src = this.cells.filter((c) => !c.focus && c.uv);
    if (!src.length) return;
    const D = this.mapData;
    for (let y = 0; y < MAP; y++) {
      for (let x = 0; x < MAP; x++) {
        const u = (x + 0.5) / MAP;
        const v = (y + 0.5) / MAP;
        let w = 0.02, r = 0, g = 0, b = 0, s = 0;
        for (const c of src) {
          const d2 = (c.uv.u - u) ** 2 + (c.uv.v - v) ** 2;
          if (d2 > 0.03) continue;
          const k = Math.exp(-d2 / 0.0022);
          w += k; r += k * Math.max(c.cur.dark, c.cur.cloud * 0.35); g += k * c.cur.rain; b += k * c.cur.sun;
          if (c.cur.bit === BIT.tuyet) s += k * c.cur.amt;
        }
        const o = (y * MAP + x) * 4;
        D[o] = 255 * Math.min(1, r / w); D[o + 1] = 255 * Math.min(1, g / w); D[o + 2] = 255 * Math.min(1, b / w); D[o + 3] = 255 * Math.min(1, s / w);
      }
    }
    this.weatherMap.needsUpdate = true;
  }

  /** Mặt trời chung: trôi về phía vùng nắng nhất, lặn khi bão hoặc khi không nơi nào nắng; ban đêm thành trăng. */
  _updateSun(dt, storm) {
    let w = 0, x = 0, y = 0, z = 0, hot = 0;
    for (const c of this.cells) {
      if (c.focus || !c.id) continue;
      const k = (c.fair || 0) ** 2;
      w += k; x += k * c.x; y += k * c.y; z += k * c.z; hot = Math.max(hot, c.cur.sun);
    }
    const show = w > 0.05 && !storm ? 1 : 0;
    const U = this.sunU;
    const e = 1 - Math.exp(-0.8 * dt);
    U.uK.value = lerp(U.uK.value, show, 1 - Math.exp(-1.4 * dt));
    U.uHot.value = lerp(U.uHot.value, hot, e);
    U.uNight.value = lerp(U.uNight.value, this.night ? 1 : 0, 1 - Math.exp(-1.2 * dt));
    U.uTime.value = this._time;
    U.uSize.value = 3.4 + 1.2 * U.uHot.value;
    if (show) {
      // Treo lệch về phía nguồn sáng của căn phòng (tây bắc) nên bóng đổ và tia nắng khớp nhau
      const to = this._sunTo ||= new THREE.Vector3();
      to.set(x / w - 3.4, y / w + 5.4, z / w - 2.6);
      if (!this._sunSet) { this.sun.position.copy(to); this._sunSet = true; } else this.sun.position.lerp(to, e);
    }
    this.sun.visible = U.uK.value > 0.01;
    this.uniforms.uSun.value.copy(this.sun.position);
  }

  update(dt, camera, target) {
    if (!this.enabled || !this.cells.length || !this.mesh) return;
    this._time += dt;
    const t = this._time;
    const camDist = camera.position.distanceTo(target);
    this._slow -= dt;
    if (this._slow <= 0) {
      this._slow = 0.25;
      this._assignFocus(target, camDist);
      this._paintMap();
    }
    this._updateSun(dt, this.engineWeather === 'storm');

    const storm = this.engineWeather === 'storm';
    const U = this.uniforms;
    U.uTime.value = t;
    this._windK = lerp(this._windK ?? 0.4, storm ? 1.35 : 0.4, 1 - Math.exp(-dt));
    U.uWind.value.set(-this._windK * (0.9 + 0.2 * Math.sin(t * 0.7)), this._windK * 0.35);
    const L = U.uLight.value;
    const f = 1 - Math.exp(-2 * dt);
    const [r, g, b] = this.night ? [0.3, 0.36, 0.56] : storm ? [0.78, 0.82, 0.9] : [1, 0.98, 0.95];
    L.r = lerp(L.r, r, f); L.g = lerp(L.g, g, f); L.b = lerp(L.b, b, f);

    const k = 1 - Math.exp(-1.6 * dt);
    const D = this.data;
    const n = this.cells.length;
    const thunder = [];
    for (let i = 0; i < n; i++) {
      const c = this.cells[i];
      if (!c.focus) {
        const p = this.provinces[i].get();
        c.x = p.x; c.y = p.y; c.z = p.z;
        c.a = lerp(c.a, c.id === this.clearId ? 0.22 : 1, 1 - Math.exp(-4 * dt));
        c.h = 2.0 + 0.35 * ((i * 0.37) % 1);
      } else {
        c.a = lerp(c.a, c.want ? 1 : 0, 1 - Math.exp(-5 * dt));
        c.h = 2.05;
        if (!c.want && c.a < 0.03) c.id = null;
      }
      const u = c.cur, v = c.to;
      for (const key of ['cloud', 'dark', 'rain', 'mist', 'sun', 'amt']) u[key] += (v[key] - u[key]) * k;
      if (c.id && c.thunder && u.rain > 0.5) thunder.push(c);
      const o = i * 4;
      D[o] = c.x; D[o + 1] = c.y; D[o + 2] = c.z; D[o + 3] = c.r;
      const o1 = o + n * 4;
      D[o1] = u.cloud * c.a; D[o1 + 1] = u.dark; D[o1 + 2] = u.rain * c.a; D[o1 + 3] = u.mist * c.a;
      const o2 = o + n * 8;
      D[o2] = this.night ? 0 : u.sun * c.a; D[o2 + 1] = u.bit; D[o2 + 2] = u.amt * c.a; D[o2 + 3] = c.h;
    }
    this.cellTex.needsUpdate = true;

    // Sét
    this._nextBolt -= dt;
    if (this._nextBolt <= 0) {
      this._nextBolt = 2.6 + Math.random() * 5.5;
      if (thunder.length) this._strike(thunder[Math.floor(Math.random() * thunder.length)]);
    }
    if (this._bolt) {
      this._boltT = (this._boltT ?? 9) + dt;
      const q = this._boltT;
      const on = q < 0.07 || (q > 0.12 && q < 0.2);
      this._bolt.visible = on;
      if (on) this._bolt.rotation.y = Math.atan2(camera.position.x - this._bolt.position.x, camera.position.z - this._bolt.position.z);
      this.flash = q < 0.4 ? (on ? 1 : 0.35) * (1 - q / 0.4) : 0;
      U.uFlash.value = this.flash;
    }

    // Bão ngoài Biển Đông đi vào đất liền
    const ty = this.typhoon;
    const land = storm ? this.cells.find((c) => c.id === this.landfall() && !c.focus) : null;
    this._tyK = lerp(this._tyK ?? 0, land ? 1 : 0, 1 - Math.exp(-0.9 * dt));
    ty.visible = this._tyK > 0.02;
    if (ty.visible) {
      if (land) this._tyLand = land;
      const L0 = this._tyLand;
      const cyc = (t % 34) / 34;
      const e = cyc * cyc * (3 - 2 * cyc);
      const z0 = Math.max(L0.z + 2.5, -1.5);
      ty.position.set(lerp(14.5, L0.x + 2.2, e), L0.y + 3.4, lerp(z0, Math.max(L0.z, -5.5), e));
      const fade = Math.min(1, cyc / 0.12) * Math.min(1, (1 - cyc) / 0.16);
      this.tyUniforms.uAlpha.value = this._tyK * fade * 0.94;
      this.tyUniforms.uTime.value = t;
      ty.scale.setScalar(9.2 + 1.2 * Math.sin(cyc * Math.PI));
    }

    // Cờ hội
    for (const fl of this.flags) {
      if (!fl.id) continue;
      const c = this.cells.find((q) => q.id === fl.id && !q.focus);
      if (!c) continue;
      fl.grow = Math.min(1, fl.grow + dt * 1.4);
      const s = 1 + 2.2 * (fl.grow - 1) ** 3 + 1.2 * (fl.grow - 1) ** 2;
      fl.g.scale.setScalar(Math.max(0.01, s));
      fl.g.position.set(c.x - 0.2, c.y, c.z);
      fl.g.rotation.y = -0.35;
      const pos = fl.cloth.geometry.attributes.position;
      const base = fl.cloth.userData.base;
      for (let i = 0; i < pos.count; i++) {
        const x = base[i * 3];
        const w = x * 0.16;
        pos.array[i * 3 + 2] = Math.sin(x * 6.4 - t * (4.2 + this._windK * 2) + fl.phase) * w;
        pos.array[i * 3 + 1] = base[i * 3 + 1] - x * x * 0.06 + Math.sin(x * 4 - t * 3.1 + fl.phase) * w * 0.25;
      }
      pos.needsUpdate = true;
      fl.nTick = (fl.nTick || 0) + 1;
      if (fl.nTick % 4 === 0) fl.cloth.geometry.computeVertexNormals();
    }

    // Pháo hoa ở nơi có lễ bắn pháo hoa
    this._nextWork -= dt;
    if (this._nextWork <= 0) {
      this._nextWork = 1.6 + Math.random() * 2.2;
      const spots = this.festivals.filter((x) => x.kind === 'phao_hoa' || (x.id === 'tet' && this.month === 2));
      if (spots.length && this.particlePool) {
        const s = spots[Math.floor(Math.random() * spots.length)];
        const pool = s.nodeId ? this.cells.filter((c) => c.id === s.nodeId) : this.cells.filter((c) => !c.focus);
        const c = pool[Math.floor(Math.random() * pool.length)];
        if (c) this.particlePool.spawnFireworkShell?.({ x: c.x, y: c.y + 0.3, z: c.z }, { height: 3.4 + Math.random() * 1.2, scale: 0.75 });
      }
    }
  }
}
