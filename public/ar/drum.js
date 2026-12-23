/** drum.js — Bàn quay trống đồng của trang quét: vật liệu gỗ, đồng, sơn mài như game chính, bi lăn thật và dừng đúng ô. */
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { BronzeDrumRig3D } from '../app/wheelRig3d.js?v=60';

const FONT = "'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif";

function canvasTexture(size, paint) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  g.translate(size / 2, size / 2);
  paint(g, size / 2);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.flipY = false; // UV của tệp .glb
  t.anisotropy = 8;
  return t;
}

const star = (g, x, y, r) => {
  g.beginPath();
  for (let i = 0; i < 10; i++) {
    const a = (i * Math.PI) / 5;
    const q = i % 2 ? r * 0.45 : r;
    g.lineTo(x + q * Math.sin(a), y - q * Math.cos(a));
  }
  g.closePath();
  g.fill();
};

/** Mặt số: sơn son, sơn then xen kẽ, ô được quay thêm thếp vàng. Chữ to hơn game vì trên điện thoại bàn quay chỉ rộng vài trăm điểm ảnh. */
function dialTexture(segments, doubleSlots) {
  return canvasTexture(1536, (g, half) => {
    const u = half / 3.55; // một đơn vị mô hình
    const step = (Math.PI * 2) / segments.length;
    const ring = (r0, r1, a, stops) => {
      const f = g.createRadialGradient(0, 0, r0 * u, 0, 0, r1 * u);
      stops.forEach((c, i) => f.addColorStop(i / (stops.length - 1), c));
      g.beginPath();
      g.arc(0, 0, r1 * u, a, a + step);
      g.arc(0, 0, r0 * u, a + step, a, true);
      g.closePath();
      g.fillStyle = f;
      g.fill();
    };
    segments.forEach((_, i) => {
      const a = (i - 0.5) * step - Math.PI / 2;
      const [hi, lo, deep] = doubleSlots.includes(i) ? ['#FFD970', '#D99A24', '#8E5D10'] : i % 2 ? ['#C22A20', '#8E1812', '#4E0D0A'] : ['#2B2420', '#171210', '#0D0A09'];
      ring(2.84, 3.56, a, [hi, lo]);
      ring(2.05, 2.86, a, [deep, lo, deep]);
    });
    g.strokeStyle = '#F0C558';
    g.lineWidth = 0.03 * u;
    segments.forEach((_, i) => {
      const a = (i - 0.5) * step - Math.PI / 2;
      g.beginPath();
      g.moveTo(Math.cos(a) * 2.84 * u, Math.sin(a) * 2.84 * u);
      g.lineTo(Math.cos(a) * 3.55 * u, Math.sin(a) * 3.55 * u);
      g.stroke();
    });
    for (const r of [2.88, 3.51]) {
      g.beginPath();
      g.arc(0, 0, r * u, 0, Math.PI * 2);
      g.stroke();
    }
    g.textAlign = 'center';
    g.textBaseline = 'alphabetic';
    segments.forEach((v, i) => {
      const dbl = doubleSlots.includes(i);
      g.save();
      g.rotate(i * step + Math.PI); // số ở mép gần người xem đọc xuôi
      g.translate(0, 3.2 * u);
      g.fillStyle = dbl ? '#5E0F0C' : '#FFF4D8';
      g.font = `800 ${Math.round((dbl ? 0.5 : 0.6) * u)}px ${FONT}`;
      g.fillText(String(v), 0, (dbl ? 0.12 : 0.215) * u);
      if (v === 6 || v === 9) g.fillRect(-0.15 * u, (dbl ? 0.165 : 0.25) * u, 0.3 * u, 0.034 * u);
      if (dbl) star(g, 0, 0.255 * u, 0.115 * u);
      g.restore();
    });
  });
}

/** Mặt núm vặn: ngôi sao mặt trời 14 cánh. */
const sunTexture = () => canvasTexture(512, (g) => {
  g.fillStyle = '#B88040';
  g.fillRect(-256, -256, 512, 512);
  g.strokeStyle = '#3E240E';
  g.lineWidth = 7;
  for (const r of [246, 224, 188]) { g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.stroke(); }
  g.beginPath();
  for (let i = 0; i < 28; i++) {
    const a = (i * Math.PI) / 14 - Math.PI / 2;
    const r = i % 2 ? 52 : 182;
    g.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  g.closePath();
  g.fillStyle = '#F2C658';
  g.fill();
  g.stroke();
});

/** Tải và gắn vật liệu. Trả về { group, rig }; group cao đúng mặt bàn, bán kính theo spec. */
export async function loadDrum({ loader, renderer, base, dice, radius, shadowTex }) {
  const [{ scene }] = await Promise.all([
    loader.loadAsync(new URL('models/bronze_drum_wheel.glb', base).href),
    document.fonts.load(`800 40px ${FONT}`, '0123456789').catch(() => {})
  ]);
  const pm = new THREE.PMREMGenerator(renderer);
  const env = pm.fromScene(new RoomEnvironment(), 0.03).texture; // chỉ dùng cho bàn quay, công trình giữ nguyên ánh sáng
  pm.dispose();

  const textures = new THREE.TextureLoader();
  const tex = (name, { srgb = false, flipY = true } = {}) => {
    const t = textures.load(new URL(`assets/materials/${name}.webp`, base).href);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.flipY = flipY;
    t.anisotropy = 4;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    return t;
  };
  const std = (o) => new THREE.MeshStandardMaterial({ envMap: env, ...o });
  const bronze = (kind) => {
    const orm = tex(`trong_${kind}_orm`, { flipY: false });
    return std({ color: new THREE.Color(1.22, 1.13, 1.0), map: tex(`trong_${kind}_mau`, { srgb: true, flipY: false }), normalMap: tex(`trong_${kind}_n`, { flipY: false }), normalScale: new THREE.Vector2(1, -1), roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 0.9, envMapIntensity: 1.25 });
  };
  const brass = std({ color: 0xf0bd55, metalness: 1, roughness: 0.28, envMapIntensity: 1.3 });
  const dial = std({ map: dialTexture(dice.segments, dice.doubleSlots), roughness: 0.32, metalness: 0.05, envMapIntensity: 0.7 });
  const byName = {
    DRUM_BODY: bronze('than'),
    DRUM_RIM_TOP: bronze('vanh'),
    DRUM_CENTER_CONE: bronze('mat'),
    DRUM_BOWL_WOOD: std({ color: 0xb5683a, map: tex('go_min_mau', { srgb: true }), normalMap: tex('go_min_n'), normalScale: new THREE.Vector2(0.3, 0.3), roughness: 0.42, envMapIntensity: 0.9 }),
    DRUM_DIAL_PLATE: dial,
    DRUM_POCKETS: dial,
    DRUM_SUN_FACE: std({ map: sunTexture(), roughness: 0.36, metalness: 0.6 }),
    DRUM_MARBLE: std({ color: 0xf6f8fb, metalness: 1, roughness: 0.06, envMapIntensity: 1.6 })
  };
  scene.traverse((o) => {
    if (!o.isMesh) return;
    if (byName[o.name]) o.material = byName[o.name];
    else if (o.material?.name === 'MAT_BRASS_TRIM') o.material = brass;
    else { o.material = o.material.clone(); o.material.envMap = env; }
  });

  const s = radius / 5.02;
  scene.scale.setScalar(s);
  const group = new THREE.Group();
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(radius * 2.7, radius * 2.7), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.set(radius * 0.08, 0.015, radius * 0.06);
  group.add(shadow, scene);
  const rig = new BronzeDrumRig3D();
  rig.attach(scene, { x: 0, y: 0, z: 0 });
  return { group, rig };
}
