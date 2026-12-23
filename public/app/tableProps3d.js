/**
 * tableProps3d.js — Đồ bày ở bốn góc mặt bàn gỗ, ngoài khung bàn cờ: khay trà men lam, bản đồ và la bàn, đèn dầu, sổ tay.
 *
 * Bốn cụm nằm gọn trong một tệp (public/models/do_ban.glb, dựng bằng scripts/blender/room/do_ban.py). Bóng đổ xuống bàn đã
 * nướng sẵn theo hướng đèn chính của trò chơi nên không tốn thêm bóng đổ thời gian thực. Phần động: hơi nước ấm trà,
 * kim la bàn chỉ hướng bắc của sa bàn và rung nhẹ, ngọn đèn dầu thắp khi trời tối.
 */
import * as THREE from 'three';

const VER = 'v=1';
const SCALE = 75; // một mét ngoài đời bằng 75 đơn vị, cùng tỉ lệ với căn phòng
const TOP_Y = 0.08; // mặt trên tấm bàn gỗ
const SPOTS = { TRA: [42, 41], THAM_HIEM: [-42, 41], DEN: [-41, -41], SO_TAY: [41, -41] };
const OWNER = { KIM: 'THAM_HIEM', KINH_LUP: 'THAM_HIEM', KINH_DEN: 'DEN', LUA: 'DEN' };
const FLAME = new THREE.Vector3(-0.03, 0.112, -0.03);
const SPOUT = new THREE.Vector3(0.077, 0.092, 0.029);
const SHADOW_SPAN = 0.4;

const STEAM_VERT = /* glsl */ `
#include <common>
#include <logdepthbuf_pars_vertex>
varying vec2 vUv;
void main() {
  vUv = uv;
  vec4 mvPosition = modelViewMatrix * vec4(0., position.y, 0., 1.);
  mvPosition.x += position.x;
  gl_Position = projectionMatrix * mvPosition;
  #include <logdepthbuf_vertex>
}`;
const STEAM_FRAG = /* glsl */ `
#include <common>
#include <logdepthbuf_pars_fragment>
varying vec2 vUv;
uniform float uTime, uLight;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float n2(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1.)), f.x), f.y);
}
void main() {
  #include <logdepthbuf_fragment>
  vec2 u = clamp(vUv, 0., 1.);
  float x = u.x - .5 + ((n2(vec2(u.y * 3.2 - uTime * .42, 1.3)) - .5) * .9 + (n2(vec2(u.y * 7. - uTime * .8, 5.7)) - .5) * .3) * u.y;
  float body = smoothstep(.06 + .24 * u.y, 0., abs(x));
  float wisp = mix(.25, 1., n2(vec2(x * 8. + 4., u.y * 5. - uTime * .95)));
  float top = 1. - u.y;
  gl_FragColor = vec4(vec3(.96, .97, 1.) * uLight, body * wisp * smoothstep(0., .10, u.y) * top * top * .42);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

function glowTexture() {
  const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 });
  const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [k, a] of [[0, 1], [0.12, 0.62], [0.3, 0.27], [0.55, 0.09], [0.8, 0.02], [1, 0]]) r.addColorStop(k, `rgba(255,255,255,${a})`);
  g.fillStyle = r;
  g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

export class TableProps3D {
  constructor(scene, stage) {
    this.scene = scene;
    this.stage = stage;
    this.root = new THREE.Group();
    this.root.name = 'TABLE_PROPS';
    this.lit = 0;
    this.lamp = { uLampPos: { value: new THREE.Vector3() }, uLampCol: { value: new THREE.Color(0, 0, 0) } };
  }

  async load(gltfLoad) {
    const gltf = await gltfLoad(`./models/do_ban.glb?${VER}`);
    const solid = this._solidMaterial();
    const glass = this._glassMaterial();
    this.flameMat = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false });
    const groups = {};
    for (const [name, [x, z]] of Object.entries(SPOTS)) {
      const g = (groups[name] = new THREE.Group());
      g.position.set(x, TOP_Y, z);
      g.scale.setScalar(SCALE);
      this.root.add(g);
    }
    for (const m of [...gltf.scene.children]) {
      const home = groups[OWNER[m.name] || m.name];
      if (!home) continue;
      m.traverse((o) => {
        if (!o.isMesh) return;
        o.material = { BAN_KINH: glass, BAN_LUA: this.flameMat }[o.material.name] || solid;
        o.castShadow = false;
        o.receiveShadow = false;
        o.raycast = () => {};
      });
      if (m.name === 'KIM') this.needle = m;
      if (m.name === 'LUA') {
        this.flame = new THREE.Group();
        this.flame.position.copy(FLAME);
        m.position.sub(FLAME);
        this.flame.add(m);
        home.add(this.flame);
      } else home.add(m);
    }
    this._addShadows();
    this._addGlow(groups.DEN);
    this._addSteam(groups.TRA);
    this.scene.add(this.root);
    this.root.updateMatrixWorld(true);
    this.flame.getWorldPosition(this.lamp.uLampPos.value);
    this.ready = true;
    this.update(0, 0);
    return this.root;
  }

  /** Màu đỉnh mang màu sơn (căn bậc hai) và độ bóng: kênh alpha dưới 0,5 là kim loại, trên 0,5 là men, gỗ, giấy. */
  _solidMaterial() {
    const m = new THREE.MeshStandardMaterial({
      map: this.stage.tex('do_ban', { srgb: true, flipY: false, ver: VER }),
      vertexColors: true,
      side: THREE.DoubleSide,
      roughness: 1,
      metalness: 0
    });
    const u = this.lamp;
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, u);
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec3 uLampPos; uniform vec3 uLampCol;')
        .replace('#include <color_fragment>', 'diffuseColor.rgb *= vColor.rgb * vColor.rgb;')
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vColor.a < 0.5 ? vColor.a * 2.0 : vColor.a * 2.0 - 1.0, 0.06, 1.0);')
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vColor.a < 0.5 ? 1.0 : 0.0;')
        .replace(
          '#include <lights_fragment_end>',
          `#include <lights_fragment_end>
          vec3 toLamp = (viewMatrix * vec4(uLampPos, 1.0)).xyz + vViewPosition;
          float lampD2 = dot(toLamp, toLamp);
          reflectedLight.directDiffuse += diffuseColor.rgb * uLampCol * clamp(dot(normal, toLamp) / sqrt(lampD2 + 0.001), 0.0, 1.0) * 26.0 / (lampD2 + 26.0);`
        );
    };
    m.customProgramCacheKey = () => 'table-prop';
    return m;
  }

  /** Kính bóng đèn và kính lúp: gần như trong suốt ở giữa, sáng lên ở rìa. */
  _glassMaterial() {
    const m = new THREE.MeshStandardMaterial({ color: 0xf4fbff, roughness: 0.05, metalness: 0, transparent: true, depthWrite: false, envMapIntensity: 1.5 });
    m.onBeforeCompile = (sh) => {
      sh.fragmentShader = sh.fragmentShader.replace(
        '#include <opaque_fragment>',
        `float rim = 1.0 - abs(dot(normal, normalize(vViewPosition)));
        diffuseColor.a = clamp(0.05 + 0.6 * rim * rim * rim + dot(reflectedLight.directSpecular, vec3(0.33)), 0.0, 0.9);
        #include <opaque_fragment>`
      );
    };
    m.customProgramCacheKey = () => 'table-glass';
    return m;
  }

  _addShadows() {
    const pos = [], uv = [], idx = [];
    Object.values(SPOTS).forEach(([x, z], i) => {
      const h = (SHADOW_SPAN * SCALE) / 2;
      const u0 = (i % 2) / 2, v0 = i < 2 ? 0.5 : 0;
      pos.push(x - h, 0, z + h, x + h, 0, z + h, x + h, 0, z - h, x - h, 0, z - h);
      uv.push(u0, v0, u0 + 0.5, v0, u0 + 0.5, v0 + 0.5, u0, v0 + 0.5);
      idx.push(4 * i, 4 * i + 1, 4 * i + 2, 4 * i, 4 * i + 2, 4 * i + 3);
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    this.shadowMat = new THREE.MeshBasicMaterial({
      map: this.stage.tex('do_ban_bong', { srgb: true, ver: VER }),
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -2
    });
    const mesh = new THREE.Mesh(g, this.shadowMat);
    mesh.position.y = TOP_Y + 0.012;
    mesh.renderOrder = 1;
    mesh.raycast = () => {};
    this.root.add(mesh);
  }

  _addGlow(home) {
    const map = glowTexture();
    const additive = { map, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 };
    this.halo = new THREE.Sprite(new THREE.SpriteMaterial({ ...additive, color: 0xffa648 }));
    this.halo.position.copy(FLAME).setY(FLAME.y + 0.012);
    this.halo.scale.setScalar(0.3);
    this.halo.raycast = () => {};
    this.pool = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ ...additive, color: 0xff8a2c }));
    this.pool.rotation.x = -Math.PI / 2;
    this.pool.position.set(FLAME.x, 0.0003, FLAME.z);
    this.pool.scale.setScalar(0.62);
    this.pool.renderOrder = 2;
    this.pool.raycast = () => {};
    home.add(this.halo, this.pool);
  }

  _addSteam(home) {
    const g = new THREE.PlaneGeometry(4.6, 11).translate(0, 5.5, 0);
    this.steamU = { uTime: { value: 0 }, uLight: { value: 1 } };
    this.steam = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: STEAM_VERT, fragmentShader: STEAM_FRAG, uniforms: this.steamU, transparent: true, depthWrite: false }));
    // Tấm hơi nước tự quay về máy quay trong shader nên không nhận tỉ lệ của cụm
    this.steam.position.copy(SPOUT).multiplyScalar(SCALE).add(home.position);
    this.steam.frustumCulled = false;
    this.steam.renderOrder = 9;
    this.steam.raycast = () => {};
    this.root.add(this.steam);
  }

  update(dt, elapsed) {
    if (!this.ready) return;
    const night = this.stage.mix || 0;
    this.lit += ((night > 0.5 ? 1 : 0) - this.lit) * Math.min(1, dt * 1.6);
    if (this.lit < 0.002) this.lit = 0;
    const flick = 0.9 + 0.06 * Math.sin(elapsed * 9.1) + 0.04 * Math.sin(elapsed * 23.7 + 1.3);
    const k = this.lit * flick;
    this.flame.visible = this.halo.visible = this.pool.visible = this.lit > 0;
    this.flame.scale.set(0.92 + 0.08 * flick, this.lit * (0.8 + 0.25 * flick), 0.92 + 0.08 * flick);
    this.flameMat.color.setRGB(3.4 * flick, 1.75 * flick, 0.55 * flick);
    this.flameMat.opacity = this.lit;
    this.halo.material.opacity = 0.55 * k;
    this.pool.material.opacity = 0.34 * k;
    this.lamp.uLampCol.value.setRGB(1.25 * k, 0.62 * k, 0.2 * k);
    this.shadowMat.opacity = 1 - 0.3 * night;
    this.steamU.uTime.value = elapsed % 1000;
    this.steamU.uLight.value = 1 - 0.62 * night;
    // Đầu đỏ của kim chỉ về phía bắc sa bàn (âm trục z)
    if (this.needle) this.needle.rotation.y = Math.PI / 2 + 0.05 * Math.sin(elapsed * 1.7) + 0.03 * Math.sin(elapsed * 4.3 + 0.6);
  }
}
