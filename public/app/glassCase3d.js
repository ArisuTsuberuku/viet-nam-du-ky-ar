/**
 * Tủ kính trưng bày của ô đã có chủ: kính cong bo góc, gân đồng mảnh, bệ hai bậc tráng men màu chủ đất.
 * Hình khối dùng chung cho mọi ô cùng cỡ; mỗi ô chỉ riêng một vật liệu viền để đổi màu.
 */
import * as THREE from 'three';

const PROFILE = [[0, 1], [0.74, 1], [0.82, 0.985], [0.89, 0.93], [0.945, 0.82], [0.98, 0.64], [1, 0.4]];
const SEG = 5;

function ring(hw, hd, r, y) {
  const p = [];
  for (const [sx, sz, a0] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) {
    for (let i = 0; i <= SEG; i++) {
      const a = (a0 + i / SEG) * Math.PI / 2;
      p.push([sx * (hw - r) + Math.cos(a) * r, y, sz * (hd - r) + Math.sin(a) * r]);
    }
  }
  return p;
}

function build(w, d, h) {
  const hw = w / 2; const hd = d / 2; const r0 = 0.2;
  // kính
  const gp = []; const gi = []; const n = 4 * (SEG + 1); const y0 = 0.09;
  PROFILE.forEach(([t, s]) => ring(hw * s, hd * s, r0 * s, y0 + (h - y0) * t).forEach((p) => gp.push(...p)));
  gp.push(0, h + 0.012, 0);
  for (let k = 0; k < PROFILE.length - 1; k++) for (let i = 0; i < n; i++) { const j = (i + 1) % n; const a = k * n; gi.push(a + i, a + n + i, a + j, a + j, a + n + i, a + n + j); }
  const last = (PROFILE.length - 1) * n; for (let i = 0; i < n; i++) gi.push(last + i, last + n, last + (i + 1) % n);
  const glass = new THREE.BufferGeometry();
  glass.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); glass.setIndex(gi); glass.computeVertexNormals();

  // viền: gân đồng + bệ men
  const pos = []; const nor = []; const gold = []; const idx = [];
  const add = (geo, isGold) => {
    const g = geo.index ? geo : geo; const base = pos.length / 3; const P = g.attributes.position; const N = g.attributes.normal;
    for (let i = 0; i < P.count; i++) { pos.push(P.getX(i), P.getY(i), P.getZ(i)); nor.push(N.getX(i), N.getY(i), N.getZ(i)); gold.push(isGold); }
    const I = g.index; if (I) for (let i = 0; i < I.count; i++) idx.push(base + I.getX(i)); else for (let i = 0; i < P.count; i++) idx.push(base + i);
    geo.dispose();
  };
  const loopTube = (pts, rad) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), true, 'catmullrom', 0.12), 56, rad, 5, true);
  const step = (hwS, hdS, y1, y2, rr) => {
    const s = new THREE.Shape(); const pts = ring(hwS, hdS, rr, 0); pts.forEach(([x, , z], i) => (i ? s.lineTo(x, z) : s.moveTo(x, z))); s.closePath();
    const hole = new THREE.Path(); ring(hw - 0.07, hd - 0.07, r0 * 0.7, 0).forEach(([x, , z], i) => (i ? hole.lineTo(x, z) : hole.moveTo(x, z))); hole.closePath(); s.holes.push(hole);
    const g = new THREE.ExtrudeGeometry(s, { depth: y2 - y1, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 1 });
    g.rotateX(-Math.PI / 2); g.translate(0, y1, 0); return g;
  };
  add(step(hw + 0.055, hd + 0.055, 0.004, 0.05, r0 + 0.05), 0);
  add(step(hw + 0.02, hd + 0.02, 0.056, 0.092, r0 + 0.02), 0);
  add(loopTube(ring(hw + 0.03, hd + 0.03, r0 + 0.03, 0.054), 0.013), 1);
  add(loopTube(ring(hw + 0.004, hd + 0.004, r0, 0.102), 0.012), 1);
  add(loopTube(ring(hw * 0.4, hd * 0.4, r0 * 0.4, h + 0.002), 0.011), 1);
  for (const [sx, sz] of [[1, 1], [-1, 1], [-1, -1], [1, -1]]) {
    const pts = PROFILE.map(([t, s]) => { const r = r0 * s; const k = Math.SQRT1_2 * r; return new THREE.Vector3(sx * (hw * s - r + k), y0 + (h - y0) * t, sz * (hd * s - r + k)); });
    add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 18, 0.0125, 5, false), 1);
  }
  const rim = new THREE.BufferGeometry();
  rim.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); rim.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); rim.setAttribute('aGold', new THREE.Float32BufferAttribute(gold, 1)); rim.setIndex(idx);
  return { glass, rim };
}

const cache = new Map();
let glassMat = null;

function getGlassMaterial() {
  if (glassMat) return glassMat;
  glassMat = new THREE.MeshStandardMaterial({ color: 0xf2fbff, transparent: true, opacity: 1, roughness: 0.05, metalness: 0, envMapIntensity: 1.1, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
  glassMat.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `
float fr = pow(1. - clamp(abs(dot(normalize(vViewPosition), normal)), 0., 1.), 2.6);
vec3 shine = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
diffuseColor.a = clamp(.035 + fr * .34 + dot(shine, vec3(.42)), 0., .82);
outgoingLight = mix(vec3(.80, .92, .95), vec3(1.), fr) * .55 + shine * 1.6;
#include <opaque_fragment>`);
  };
  glassMat.customProgramCacheKey = () => 'glass-case';
  return glassMat;
}

export function createGlassCase(w, d, h, nodeId) {
  const key = `${w}|${d}|${h}`;
  if (!cache.has(key)) cache.set(key, build(w, d, h));
  const geo = cache.get(key);
  const rimMat = new THREE.MeshStandardMaterial({ color: 0xd8a23a, roughness: 0.3, metalness: 0.2, envMapIntensity: 0.9 });
  rimMat.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aGold; varying float vGold;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGold = aGold;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vGold;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, vec3(.78, .52, .19), vGold);')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = mix(metalnessFactor, .95, vGold);');
  };
  rimMat.customProgramCacheKey = () => 'glass-case-rim';
  const group = new THREE.Group();
  const rim = new THREE.Mesh(geo.rim, rimMat); rim.receiveShadow = true;
  const glass = new THREE.Mesh(geo.glass, getGlassMaterial()); glass.renderOrder = 3;
  rim.userData.nodeId = nodeId; glass.userData.nodeId = nodeId;
  group.add(rim, glass);
  group.userData.rimMat = rimMat;
  return group;
}
