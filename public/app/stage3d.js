/**
 * stage3d.js — Không gian phòng và vật liệu PBR cho bàn chơi.
 * Phòng Đông Dương dựng bằng scripts/blender/room/ (ánh sáng ngày/đêm nướng sẵn vào lightmap),
 * vân gỗ, gạch bông, nỉ, đồng sinh bằng mã ở scripts/textures/ rồi nướng thành ảnh tĩnh.
 */
import * as THREE from 'three';
import { shrinkTexture, textureLimits } from './deviceTier.js?v=64';
import { fetchBody } from './netRetry.js?v=1';
import { RetryTextureLoader } from './textureRetry.js?v=2';

const MAT_DIR = './assets/materials/';
const VER = 'v=60';
/** Căn phòng dựng lại ở bản 4.9.1: đổi riêng mã này để trình duyệt tải ảnh và mô hình phòng mới. */
const ROOM_VER = 'v=72';

/** Trải UV theo hộp trong hệ toạ độ thế giới; thớ gỗ chạy dọc cạnh bàn như ghép mộng chéo góc. */
export function applyBoxUV(mesh, scale = 6, { mitre = true } = {}) {
  let geo = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry.clone();
  const pos = geo.attributes.position;
  const nor = geo.attributes.normal;
  const uv = new Float32Array(pos.count * 2);
  for (let i = 0; i < pos.count; i += 3) {
    let nx = 0, ny = 0, nz = 0, cx = 0, cz = 0;
    for (let k = 0; k < 3; k++) {
      nx += nor.getX(i + k); ny += nor.getY(i + k); nz += nor.getZ(i + k);
      cx += pos.getX(i + k); cz += pos.getZ(i + k);
    }
    nx = Math.abs(nx); ny = Math.abs(ny); nz = Math.abs(nz);
    const alongZ = mitre && Math.abs(cx) > Math.abs(cz);
    for (let k = 0; k < 3; k++) {
      const x = pos.getX(i + k), y = pos.getY(i + k), z = pos.getZ(i + k);
      let u, v;
      if (ny >= nx && ny >= nz) { u = alongZ ? z : x; v = alongZ ? x : z; }
      else if (nx >= nz) { u = z; v = y; }
      else { u = x; v = y; }
      uv[(i + k) * 2] = u / scale;
      uv[(i + k) * 2 + 1] = v / scale;
    }
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  mesh.geometry = geo;
  return geo;
}

export class Stage3D {
  constructor(scene, renderer) {
    this.scene = scene;
    this.renderer = renderer;
    this.loader = new RetryTextureLoader();
    this.texMax = textureLimits().max;
    this.aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy?.() || 1);
    this._tex = new Map();
    this.room = null;
    this.mix = 0;
    this.mixTarget = 0;
    this.uniforms = {
      uNight: { value: 0 },
      uDayGain: { value: 1 },
      uNightGain: { value: 1 },
      uTint: { value: new THREE.Color(1, 1, 1) },
      uLmNight: { value: null },
      uPropDay: { value: 1 },
      uPropNight: { value: 1 }
    };
    this._tintTarget = new THREE.Color(1, 1, 1);
    this._envDay = null;
    this._envNight = null;
  }

  /**
   * Đồ vật nhỏ trong phòng (sách, bình gốm, cánh chớp, cây, đèn): ánh sáng ngày/đêm nướng theo đỉnh (_lmd, _lmn)
   * nên không loang lổ như ảnh lightmap; hoa văn men lam, gáy sách ở tấm ghép do_vat.webp.
   * Alpha của màu đỉnh: 0–0,5 là kim loại (độ nhám = 2a), 0,5–1 là phi kim (độ nhám = 2a − 1).
   */
  _propMaterial() {
    const m = new THREE.MeshStandardMaterial({
      map: this.tex('do_vat', { srgb: true, flipY: false, ver: ROOM_VER }),
      vertexColors: true,
      side: THREE.DoubleSide,
      roughness: 1,
      metalness: 0,
      envMapIntensity: 0.75
    });
    const u = this.uniforms;
    m.onBeforeCompile = (sh) => {
      for (const k of ['uNight', 'uPropDay', 'uPropNight', 'uTint']) sh.uniforms[k] = u[k];
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec3 _lmd; attribute vec3 _lmn; varying vec3 vBaked; uniform float uNight; uniform float uPropDay; uniform float uPropNight; uniform vec3 uTint;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvBaked = mix(_lmd * _lmd * uPropDay * uTint, _lmn * _lmn * uPropNight, uNight);');
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vBaked;')
        .replace('#include <color_fragment>', 'diffuseColor.rgb *= vColor.rgb * vColor.rgb;')
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vColor.a < 0.5 ? vColor.a * 2.0 : vColor.a * 2.0 - 1.0;')
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vColor.a < 0.5 ? 1.0 : 0.0;')
        .replace(
          '#include <lights_fragment_end>',
          `#include <lights_fragment_end>
          vec3 baked = max(vBaked, vec3(0.0));
          reflectedLight.directDiffuse = vec3(0.0);
          reflectedLight.directSpecular = vec3(0.0);
          reflectedLight.indirectDiffuse = material.diffuseColor * baked;
          reflectedLight.indirectSpecular *= clamp(dot(baked, vec3(0.6)), 0.0, 1.0);`
        );
    };
    m.customProgramCacheKey = () => 'room-prop';
    return m;
  }

  tex(name, { srgb = false, repeat = 1, flipY = true, channel = 0, ver = VER } = {}) {
    const key = `${name}|${repeat}|${flipY}|${channel}`;
    if (this._tex.has(key)) return this._tex.get(key);
    const t = this.loader.load(`${MAT_DIR}${name}.webp?${ver}`, (x) => shrinkTexture(x, this.texMax));
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.setScalar(repeat);
    t.flipY = flipY;
    t.channel = channel;
    t.anisotropy = this.aniso;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    this._tex.set(key, t);
    return t;
  }

  /** Mặt bàn ván ghép: vân, khe ván, độ bóng lấy từ ảnh nướng sẵn. */
  plankWood({ repeat = 1, color = 0xffffff, normal = 0.8, env = 0.62 } = {}) {
    return new THREE.MeshStandardMaterial({
      color,
      map: this.tex('go_ban_mau', { srgb: true, repeat }),
      normalMap: this.tex('go_ban_n', { repeat }),
      normalScale: new THREE.Vector2(normal, normal),
      roughnessMap: this.tex('go_ban_orm', { repeat }),
      roughness: 1.0,
      metalness: 0,
      envMapIntensity: env
    });
  }

  /** Gỗ mịn thớ thẳng cho khung, khay, nẹp. */
  fineWood({ color = 0xffffff, normal = 0.55, env = 0.6, rough = 1.0 } = {}) {
    return new THREE.MeshStandardMaterial({
      color,
      map: this.tex('go_min_mau', { srgb: true }),
      normalMap: this.tex('go_min_n'),
      normalScale: new THREE.Vector2(normal, normal),
      roughnessMap: this.tex('go_min_orm'),
      roughness: rough,
      metalness: 0,
      envMapIntensity: env
    });
  }

  brass({ color = 0xd9a441, rough = 1.0, normal = 0.35, env = 1.0, plain = 0 } = {}) {
    // plain > 0: đồng đánh bóng đều cho nẹp mảnh, không dùng ảnh xước vì kéo dài sẽ giống thớ gỗ
    if (plain) return new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: plain, envMapIntensity: env });
    return new THREE.MeshStandardMaterial({
      color,
      metalness: 1,
      roughness: rough,
      roughnessMap: this.tex('dong_orm'),
      normalMap: this.tex('dong_n'),
      normalScale: new THREE.Vector2(normal, normal),
      envMapIntensity: env
    });
  }

  /** Nỉ mặt thảm: hoa văn in ở lớp UV chính, sợi nỉ lặp ở lớp uv1. */
  felt(map) {
    const n = this.tex('ni_n', { flipY: false, channel: 1 });
    return new THREE.MeshStandardMaterial({
      map,
      normalMap: n,
      normalScale: new THREE.Vector2(0.28, -0.28),
      roughness: 0.96,
      metalness: 0
    });
  }

  /** Đồng Đông Sơn có hoa văn (thân trống, vành, mặt nón) theo ảnh nướng sẵn `trong_*`. */
  drumBronze(kind, { normal = 0.9, gain = 1.45 } = {}) {
    const o = { flipY: false };
    return new THREE.MeshStandardMaterial({
      color: new THREE.Color(gain, gain * 0.97, gain * 0.9),
      map: this.tex(`trong_${kind}_mau`, { srgb: true, ...o }),
      normalMap: this.tex(`trong_${kind}_n`, o),
      normalScale: new THREE.Vector2(normal, -normal),
      roughnessMap: this.tex(`trong_${kind}_orm`, o),
      metalnessMap: this.tex(`trong_${kind}_orm`, o),
      roughness: 1,
      metalness: 0.92
    });
  }

  _roomMaterial(params, lmDay) {
    const m = new THREE.MeshStandardMaterial({ metalness: 0, roughness: 0.7, envMapIntensity: 0.5, ...params });
    m.lightMap = lmDay;
    const u = this.uniforms;
    m.onBeforeCompile = (sh) => {
      sh.uniforms.uNight = u.uNight;
      sh.uniforms.uDayGain = u.uDayGain;
      sh.uniforms.uNightGain = u.uNightGain;
      sh.uniforms.uTint = u.uTint;
      sh.uniforms.uLmNight = u.uLmNight;
      sh.fragmentShader = sh.fragmentShader
        .replace(
          '#include <common>',
          '#include <common>\nuniform float uNight; uniform float uDayGain; uniform float uNightGain; uniform vec3 uTint; uniform sampler2D uLmNight;'
        )
        .replace(
          '#include <lights_fragment_end>',
          `#include <lights_fragment_end>
          vec3 bakedDay = lightMapTexel.rgb * uDayGain * uTint;
          vec3 bakedNight = uNight > 0.001 ? texture2D(uLmNight, vLightMapUv).rgb * uNightGain : vec3(0.0);
          vec3 baked = mix(bakedDay, bakedNight, uNight);
          reflectedLight.directDiffuse = vec3(0.0);
          reflectedLight.directSpecular = vec3(0.0);
          reflectedLight.indirectDiffuse = material.diffuseColor * baked;
          reflectedLight.indirectSpecular *= clamp(dot(baked, vec3(0.6)), 0.0, 1.0);`
        );
    };
    m.customProgramCacheKey = () => 'room-baked';
    return m;
  }

  async loadRoom(gltfLoad) {
    const [gltf, meta] = await Promise.all([
      gltfLoad(`./models/room_dong_duong.glb?${ROOM_VER}`),
      fetchBody(`${MAT_DIR}phong_lightmap.json?${ROOM_VER}`, 'json')
    ]);
    const lm = (k) => {
      const t = this.loader.load(`${MAT_DIR}phong_lm_${k}.webp?${ROOM_VER}`, (x) => shrinkTexture(x, this.texMax));
      t.channel = 1;
      t.flipY = false;
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 2;
      return t;
    };
    const day = lm('ngay');
    this.uniforms.uDayGain.value = meta.ngay;
    this.uniforms.uNightGain.value = meta.dem;
    this.uniforms.uPropDay.value = meta.dinh_ngay;
    this.uniforms.uPropNight.value = meta.dinh_dem;
    this.uniforms.uLmNight.value = day;
    this._loadNight = () => {
      if (this._nightReq) return;
      this._nightReq = true;
      this.uniforms.uLmNight.value = lm('dem');
    };
    const wood = { map: this.tex('go_min_mau', { srgb: true }), normalMap: this.tex('go_min_n'), roughnessMap: this.tex('go_min_orm'), roughness: 1.0 };
    const mats = {
      PH_GACH: () => this._roomMaterial({ map: this.tex('gach_mau', { srgb: true }), normalMap: this.tex('gach_n'), roughnessMap: this.tex('gach_orm'), roughness: 1.0, envMapIntensity: 0.9 }, day),
      PH_GO: () => this._roomMaterial({ ...wood, color: new THREE.Color(0.62, 0.42, 0.33) }, day),
      PH_GO_DAM: () => this._roomMaterial({ ...wood, color: new THREE.Color(0.3, 0.17, 0.13) }, day),
      PH_VUA: () => this._roomMaterial({ map: this.tex('vua_mau', { srgb: true }), normalMap: this.tex('vua_n'), color: 0xe6c98c, roughness: 0.95, envMapIntensity: 0.1 }, day),
      PH_TRAN: () => this._roomMaterial({ map: this.tex('vua_mau', { srgb: true }), color: 0xefe6d0, roughness: 0.95, envMapIntensity: 0.1 }, day),
      PH_MAU: () => this._propMaterial(),
      // Ảnh theo quy ước glTF (gốc trên trái) nên không lật dọc
      PH_TRANH: () => this._roomMaterial({ map: this.tex('tranh', { srgb: true, flipY: false, ver: ROOM_VER }), roughness: 0.6, envMapIntensity: 0.3 }, day),
      PH_NGOAI: () => (this.skyMat = new THREE.MeshBasicMaterial({ map: this.tex('ngoai', { srgb: true, flipY: false, ver: ROOM_VER }) })),
      PH_DEN: () => (this.lampMat = new THREE.MeshBasicMaterial({ vertexColors: true }))
    };
    const root = gltf.scene;
    root.traverse((o) => {
      if (!o.isMesh) return;
      const name = o.material?.name;
      if (mats[name]) o.material = mats[name]();
      o.castShadow = false;
      o.receiveShadow = false;
      o.matrixAutoUpdate = false;
      o.updateMatrix();
      o.raycast = () => {};
    });
    root.scale.setScalar(75);
    root.position.y = -56.17;
    root.updateMatrixWorld(true);
    this.room = root;
    this.scene.add(root);
    this._applyMix();
    await this._captureEnv();
    return root;
  }

  /** Chụp chính căn phòng làm môi trường phản chiếu cho đồng, gỗ bóng, bi thép, xu. */
  async _captureEnv() {
    const waitTex = (t) => new Promise((res) => {
      const t0 = performance.now();
      const tick = () => (t?.image?.width || performance.now() - t0 > 9000 ? res() : setTimeout(tick, 60));
      tick();
    });
    const list = [];
    this.room.traverse((o) => { if (o.isMesh) for (const k of ['map', 'lightMap']) if (o.material[k]) list.push(o.material[k]); });
    await Promise.all(list.map(waitTex));
    const keep = this.mix;
    const shoot = (night) => {
      this.mix = night;
      this._applyMix(true);
      const sc = new THREE.Scene();
      const parent = this.room.parent;
      sc.add(this.room);
      const pm = new THREE.PMREMGenerator(this.renderer);
      const tm = this.renderer.toneMapping;
      this.renderer.toneMapping = THREE.NoToneMapping;
      const rt = pm.fromScene(sc, 0.012, 1, 900, { size: 256, position: new THREE.Vector3(0, 6, 0) });
      this.renderer.toneMapping = tm;
      parent.add(this.room);
      pm.dispose();
      return rt.texture;
    };
    this._envDay = shoot(0);
    this._shootNight = () => {
      if (this._envNight) return;
      const cur = this.mix;
      this._envNight = shoot(1);
      this.mix = cur;
      this._applyMix();
    };
    this.mix = keep;
    this._applyMix();
    this.onEnv?.();
  }

  get environment() {
    return (this.mixTarget > 0.5 && this._envNight) || this._envDay;
  }

  setMood({ night = false, storm = false, heat = 0 } = {}) {
    this.mixTarget = night ? 1 : 0;
    this._tintTarget.set(storm ? '#8d9aa8' : '#ffffff');
    if (!storm && heat > 0) this._tintTarget.lerp(new THREE.Color('#ffe2b4'), heat * 0.6);
    if (night && this._loadNight) {
      this._loadNight();
      const t = this.uniforms.uLmNight.value;
      const go = () => {
        if (!this._envDay) return setTimeout(go, 200);
        if (t.image?.width) { this._shootNight(); this.onEnv?.(); } else setTimeout(go, 120);
      };
      go();
    }
  }

  _applyMix(capture = false) {
    const k = this.mix;
    this.uniforms.uNight.value = k;
    const t = this.uniforms.uTint.value;
    if (this.skyMat) {
      const g = THREE.MathUtils.lerp(capture ? 4.2 : 0.95, capture ? 0.25 : 0.09, k);
      this.skyMat.color.setRGB(g * t.r * (1 - 0.55 * k), g * t.g * (1 - 0.3 * k), g * t.b);
    }
    if (this.lampMat) this.lampMat.color.setScalar(THREE.MathUtils.lerp(0.62, capture ? 9 : 2.3, k));
  }

  update(dt) {
    const f = 1 - Math.exp(-2.2 * dt);
    const t = this.uniforms.uTint.value;
    const moving = Math.abs(this.mix - this.mixTarget) > 0.002 || Math.abs(t.r - this._tintTarget.r) + Math.abs(t.b - this._tintTarget.b) > 0.004;
    if (!moving) return;
    this.mix += (this.mixTarget - this.mix) * f;
    if (Math.abs(this.mix - this.mixTarget) < 0.003) this.mix = this.mixTarget;
    t.lerp(this._tintTarget, f);
    this._applyMix();
  }
}

/** Gộp các lưới con cùng vật liệu của một mô hình thành một lưới (225 lệnh vẽ → ~13), giữ nguyên hình. */
export function mergeByMaterial(root) {
  root.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const rel = new THREE.Matrix4();
  const buckets = new Map();
  const extras = [];
  root.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(o.material) || !o.visible) {
      if (o !== root && (o.isLine || o.isPoints || o.isLight || (o.isMesh && o.visible))) extras.push(o);
      return;
    }
    const g = o.geometry;
    const names = Object.keys(g.attributes).filter((n) => ['position', 'normal', 'uv', 'uv1', 'color'].includes(n)).sort();
    const sig = `${o.material.uuid}|${o.castShadow ? 1 : 0}|${names.map((n) => `${n}${g.attributes[n].itemSize}`).join()}`;
    if (!buckets.has(sig)) buckets.set(sig, { mat: o.material, cast: o.castShadow, recv: o.receiveShadow, names, items: [] });
    buckets.get(sig).items.push({ g, m: rel.multiplyMatrices(inv, o.matrixWorld).clone() });
  });
  const out = new THREE.Group();
  out.name = root.name || 'MERGED';
  const v = new THREE.Vector3();
  for (const b of buckets.values()) {
    let nv = 0, ni = 0;
    for (const it of b.items) { nv += it.g.attributes.position.count; ni += it.g.index ? it.g.index.count : it.g.attributes.position.count; }
    const geo = new THREE.BufferGeometry();
    const arr = {};
    for (const n of b.names) arr[n] = new Float32Array(nv * b.items[0].g.attributes[n].itemSize);
    const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
    let ov = 0, oi = 0;
    for (const it of b.items) {
      const cnt = it.g.attributes.position.count;
      const nm = new THREE.Matrix3().getNormalMatrix(it.m);
      const flip = it.m.determinant() < 0;
      for (const n of b.names) {
        const a = it.g.attributes[n];
        const sz = a.itemSize;
        const dst = arr[n];
        for (let i = 0; i < cnt; i++) {
          if (n === 'position') { v.fromBufferAttribute(a, i).applyMatrix4(it.m); dst[(ov + i) * 3] = v.x; dst[(ov + i) * 3 + 1] = v.y; dst[(ov + i) * 3 + 2] = v.z; }
          else if (n === 'normal') { v.fromBufferAttribute(a, i).applyMatrix3(nm).normalize(); if (!(v.lengthSq() > 0.25)) v.set(0, 1, 0); dst[(ov + i) * 3] = v.x; dst[(ov + i) * 3 + 1] = v.y; dst[(ov + i) * 3 + 2] = v.z; }
          else for (let k = 0; k < sz; k++) dst[(ov + i) * sz + k] = a.getComponent(i, k);
        }
      }
      const src = it.g.index;
      const m = src ? src.count : cnt;
      for (let i = 0; i < m; i += 3) {
        const a = src ? src.getX(i) : i, c1 = src ? src.getX(i + 1) : i + 1, c2 = src ? src.getX(i + 2) : i + 2;
        idx[oi++] = ov + a; idx[oi++] = ov + (flip ? c2 : c1); idx[oi++] = ov + (flip ? c1 : c2);
      }
      ov += cnt;
    }
    for (const n of b.names) geo.setAttribute(n, new THREE.BufferAttribute(arr[n], b.items[0].g.attributes[n].itemSize));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, b.mat);
    mesh.name = b.mat.name || 'MERGED';
    mesh.castShadow = b.cast;
    mesh.receiveShadow = b.recv;
    out.add(mesh);
  }
  for (const o of extras) {
    const c = o.clone(false);
    c.matrix.multiplyMatrices(inv, o.matrixWorld);
    c.matrix.decompose(c.position, c.quaternion, c.scale);
    out.add(c);
  }
  return out;
}

const PLAIN_CLASSES = {
  metal: { roughness: 0.34, metalness: 0.62 },
  gloss: { roughness: 0.34, metalness: 0.03 },
  matte: { roughness: 0.72, metalness: 0.0 }
};
const plainMats = new Map();

/**
 * Gom các vật liệu trơn (không ảnh, không phát sáng, không trong suốt) về ba nhóm dùng chung cho mọi khối,
 * đưa màu vào màu đỉnh. Nhờ vậy mỗi khối chỉ còn một lượt vẽ cho mỗi nhóm thay vì mỗi màu một lượt.
 */
export function flattenPlainMaterials(root) {
  root.traverse((o) => {
    if (!o.isMesh || Array.isArray(o.material)) return;
    const m = o.material;
    if (!m.isMeshStandardMaterial || m.map || m.normalMap || m.emissiveMap || m.transparent || m.alphaTest > 0) return;
    if (m.emissive && m.emissive.getHex() !== 0 && m.emissiveIntensity > 0) return;
    const cls = m.metalness > 0.35 ? 'metal' : m.roughness < 0.46 ? 'gloss' : 'matte';
    const key = `${cls}|${m.side}`;
    if (!plainMats.has(key)) {
      const shared = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, side: m.side, ...PLAIN_CLASSES[cls] });
      shared.name = `MAT_PLAIN_${cls.toUpperCase()}`;
      shared.envMapIntensity = m.envMapIntensity;
      plainMats.set(key, shared);
    }
    const src = o.geometry;
    const n = src.attributes.position.count;
    const col = new Float32Array(n * 3);
    const c = m.vertexColors ? src.attributes.color : null;
    for (let i = 0; i < n; i++) {
      col[i * 3] = m.color.r * (c ? c.getX(i) : 1);
      col[i * 3 + 1] = m.color.g * (c ? c.getY(i) : 1);
      col[i * 3 + 2] = m.color.b * (c ? c.getZ(i) : 1);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', src.attributes.position);
    g.setAttribute('normal', src.attributes.normal);
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    if (src.index) g.setIndex(src.index);
    o.geometry = g;
    o.material = plainMats.get(key);
  });
  return root;
}

const shadowProxyMat = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false });
shadowProxyMat.name = 'MAT_SHADOW_PROXY';

/** Lưới chỉ có mặt trong lượt vẽ bóng; ở lượt vẽ chính số đỉnh bằng 0. */
class ShadowProxy extends THREE.Mesh {
  onBeforeShadow() { this.geometry.setDrawRange(0, Infinity); }
  onAfterShadow() { this.geometry.setDrawRange(0, 0); }
}

/** Thay việc từng lưới con đổ bóng bằng một lưới gộp chỉ có vị trí đỉnh (lưới lá cắt theo ảnh vẫn tự đổ bóng). */
export function addShadowProxy(group) {
  const casters = group.children.filter((o) => o.isMesh && o.castShadow && !(o.material.alphaTest > 0) && !o.material.transparent);
  if (casters.length < 3) return group;
  let nv = 0, ni = 0;
  for (const o of casters) { nv += o.geometry.attributes.position.count; ni += o.geometry.index.count; }
  const pos = new Float32Array(nv * 3);
  const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let ov = 0, oi = 0;
  for (const o of casters) {
    pos.set(o.geometry.attributes.position.array, ov * 3);
    const src = o.geometry.index.array;
    for (let i = 0; i < src.length; i++) idx[oi++] = src[i] + ov;
    ov += o.geometry.attributes.position.count;
    o.castShadow = false;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeBoundingSphere();
  g.computeBoundingBox();
  g.setDrawRange(0, 0);
  const proxy = new ShadowProxy(g, shadowProxyMat);
  proxy.raycast = () => {};
  proxy.name = 'SHADOW_PROXY';
  proxy.castShadow = true;
  proxy.receiveShadow = false;
  group.add(proxy);
  return group;
}
