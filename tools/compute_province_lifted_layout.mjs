/**
 * Bộ tính toán & kiểm toán hình học bố cục 34 mảnh tỉnh nổi trên sa bàn Việt Nam.
 * Đọc trực tiếp mesh 3D (vietnam_provinces_34.glb, board_tabletop_56.glb, bronze_drum_wheel.glb),
 * tính hệ số phóng to theo diện tích & tối ưu vị trí tách đều 0% chồng lấn, tránh Trống Đồng,
 * 2 quần đảo Hoàng Sa / Trường Sa, 2 khay thẻ và thành giếng biển.
 *
 * Xuất ra: data/province_lifted_layout.json
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');

const PROV_GLB = path.join(REPO_ROOT, 'public/models/vietnam_provinces_34.glb');
const BOARD_GLB = path.join(REPO_ROOT, 'public/models/board_tabletop_56.glb');
const DRUM_GLB = path.join(REPO_ROOT, 'public/models/bronze_drum_wheel.glb');
const OUT_JSON = path.join(REPO_ROOT, 'data/province_lifted_layout.json');

const DRUM_CENTER = { x: 9.6, z: -7.8 };
const MIN_REQUIRED_GAP = 0.45;

function readGlb(filePath) {
  const buf = fs.readFileSync(filePath);
  const jsonLen = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.slice(20, 20 + jsonLen).toString('utf8'));
  const bin = buf.slice(20 + jsonLen + 8);
  return { gltf, bin };
}

function measureNodeWorldBounds(gltf, bin, node) {
  if (node.mesh === undefined) return null;
  const prim = gltf.meshes[node.mesh]?.primitives?.[0];
  if (!prim) return null;
  const acc = gltf.accessors[prim.attributes.POSITION];
  const bv = gltf.bufferViews[acc.bufferView];
  const off = (bv.byteOffset || 0) + (acc.byteOffset || 0);
  const stride = bv.byteStride || 12;
  const t = node.translation || [0, 0, 0];
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (let i = 0; i < acc.count; i++) {
    const x = bin.readFloatLE(off + i * stride) + t[0];
    const z = bin.readFloatLE(off + i * stride + 8) + t[2];
    if (x < minX) minX = x;
    if (x > maxX) maxX = x;
    if (z < minZ) minZ = z;
    if (z > maxZ) maxZ = z;
  }
  return { minX, maxX, minZ, maxZ, cx: (minX + maxX) * 0.5, cz: (minZ + maxZ) * 0.5 };
}

function convexHull2D(pts) {
  const unique = [];
  const seen = new Set();
  for (const p of pts) {
    const k = `${p[0].toFixed(3)},${p[1].toFixed(3)}`;
    if (!seen.has(k)) {
      seen.add(k);
      unique.push(p);
    }
  }
  if (unique.length < 3) return unique;
  unique.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [];
  for (const p of unique) {
    while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop();
    lo.push(p);
  }
  const hi = [];
  for (let i = unique.length - 1; i >= 0; i--) {
    const p = unique[i];
    while (hi.length >= 2 && cross(hi[hi.length - 2], hi[hi.length - 1], p) <= 0) hi.pop();
    hi.push(p);
  }
  lo.pop();
  hi.pop();
  return lo.concat(hi);
}

function segDist2(ax, ay, bx, by, cx, cy, dx, dy) {
  const orient = (px, py, qx, qy, rx, ry) => (qx - px) * (ry - py) - (qy - py) * (rx - px);
  const o1 = orient(ax, ay, bx, by, cx, cy);
  const o2 = orient(ax, ay, bx, by, dx, dy);
  const o3 = orient(cx, cy, dx, dy, ax, ay);
  const o4 = orient(cx, cy, dx, dy, bx, by);
  if (((o1 > 0 && o2 < 0) || (o1 < 0 && o2 > 0)) && ((o3 > 0 && o4 < 0) || (o3 < 0 && o4 > 0))) {
    return 0;
  }
  const ptSeg = (px, py, x1, y1, x2, y2) => {
    const vx = x2 - x1;
    const vy = y2 - y1;
    const l2 = vx * vx + vy * vy;
    let t = l2 > 1e-12 ? ((px - x1) * vx + (py - y1) * vy) / l2 : 0;
    if (t < 0) t = 0;
    else if (t > 1) t = 1;
    const dx2 = px - (x1 + t * vx);
    const dy2 = py - (y1 + t * vy);
    return dx2 * dx2 + dy2 * dy2;
  };
  return Math.min(
    ptSeg(ax, ay, cx, cy, dx, dy),
    ptSeg(bx, by, cx, cy, dx, dy),
    ptSeg(cx, cy, ax, ay, bx, by),
    ptSeg(dx, dy, ax, ay, bx, by)
  );
}

function ptInTri(px, py, t) {
  const [a, b, c] = t;
  const s1 = (b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0]);
  const s2 = (c[0] - b[0]) * (py - b[1]) - (c[1] - b[1]) * (px - b[0]);
  const s3 = (a[0] - c[0]) * (py - c[1]) - (a[1] - c[1]) * (px - c[0]);
  return (s1 >= 0 && s2 >= 0 && s3 >= 0) || (s1 <= 0 && s2 <= 0 && s3 <= 0);
}

function extractProvinceGeometry(gltf, bin) {
  const provs = [];
  for (const n of gltf.nodes || []) {
    if (!n.name?.startsWith('PROV_') || n.mesh === undefined) continue;
    const id = n.name.slice(5);
    const prim = gltf.meshes[n.mesh].primitives[0];
    const posAcc = gltf.accessors[prim.attributes.POSITION];
    const bv = gltf.bufferViews[posAcc.bufferView];
    const off = (bv.byteOffset || 0) + (posAcc.byteOffset || 0);
    const stride = bv.byteStride || 12;

    const idxAcc = gltf.accessors[prim.indices];
    const ibv = gltf.bufferViews[idxAcc.bufferView];
    const ioff = (ibv.byteOffset || 0) + (idxAcc.byteOffset || 0);
    const isU32 = idxAcc.componentType === 5125;

    const verts = [];
    const topPts = [];
    for (let i = 0; i < posAcc.count; i++) {
      const x = bin.readFloatLE(off + i * stride);
      const y = bin.readFloatLE(off + i * stride + 4);
      const z = bin.readFloatLE(off + i * stride + 8);
      verts.push([x, y, z]);
      if (y > 0.05) topPts.push([x, z]);
    }

    const tris = [];
    const edgeCounts = new Map();
    let area = 0;
    let cxAcc = 0;
    let czAcc = 0;

    const vKey = (p) => `${p[0].toFixed(3)},${p[1].toFixed(3)}`;
    const addEdge = (p1, p2) => {
      const k1 = vKey(p1);
      const k2 = vKey(p2);
      if (k1 === k2) return;
      const key = k1 < k2 ? `${k1}|${k2}` : `${k2}|${k1}`;
      const prev = edgeCounts.get(key);
      if (prev) prev.count += 1;
      else edgeCounts.set(key, { a: p1, b: p2, count: 1 });
    };

    for (let i = 0; i < idxAcc.count; i += 3) {
      const ia = isU32 ? bin.readUInt32LE(ioff + i * 4) : bin.readUInt16LE(ioff + i * 2);
      const ib = isU32 ? bin.readUInt32LE(ioff + (i + 1) * 4) : bin.readUInt16LE(ioff + (i + 1) * 2);
      const ic = isU32 ? bin.readUInt32LE(ioff + (i + 2) * 4) : bin.readUInt16LE(ioff + (i + 2) * 2);
      if (verts[ia][1] > 0.05 && verts[ib][1] > 0.05 && verts[ic][1] > 0.05) {
        const p0 = [verts[ia][0], verts[ia][2]];
        const p1 = [verts[ib][0], verts[ib][2]];
        const p2 = [verts[ic][0], verts[ic][2]];
        tris.push([p0, p1, p2]);
        addEdge(p0, p1);
        addEdge(p1, p2);
        addEdge(p2, p0);
        const triArea = Math.abs((p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])) * 0.5;
        area += triArea;
        cxAcc += ((p0[0] + p1[0] + p2[0]) / 3) * triArea;
        czAcc += ((p0[1] + p1[1] + p2[1]) / 3) * triArea;
      }
    }

    const boundaryEdges = [];
    for (const item of edgeCounts.values()) {
      if (item.count === 1) boundaryEdges.push([item.a, item.b]);
    }

    const localCenterX = area > 1e-6 ? cxAcc / area : 0;
    const localCenterZ = area > 1e-6 ? czAcc / area : 0;
    const hull = convexHull2D(topPts);
    const baseX = n.translation ? n.translation[0] : 0;
    const baseZ = n.translation ? n.translation[2] : 0;
    const liftScale = +Math.max(1.1, Math.min(1.28, 1.38 - Math.sqrt(area) * 0.082)).toFixed(3);

    provs.push({
      id,
      baseX: +baseX.toFixed(4),
      baseZ: +baseZ.toFixed(4),
      area: +area.toFixed(4),
      liftScale,
      localCenterX: +localCenterX.toFixed(4),
      localCenterZ: +localCenterZ.toFixed(4),
      hull,
      tris,
      boundaryEdges,
      x: baseX,
      z: baseZ,
      tx: baseX,
      tz: baseZ
    });
  }
  return provs.sort((a, b) => a.id.localeCompare(b.id));
}

function getWorldBBox(p) {
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (const v of p.hull) {
    const wx = p.x + v[0] * p.liftScale;
    const wz = p.z + v[1] * p.liftScale;
    if (wx < minX) minX = wx;
    if (wx > maxX) maxX = wx;
    if (wz < minZ) minZ = wz;
    if (wz > maxZ) maxZ = wz;
  }
  return { minX, maxX, minZ, maxZ };
}

function truePolyInfo(pA, pB, bboxPad = 1.2) {
  const bA = getWorldBBox(pA);
  const bB = getWorldBBox(pB);
  if (
    bA.maxX + bboxPad < bB.minX ||
    bB.maxX + bboxPad < bA.minX ||
    bA.maxZ + bboxPad < bB.minZ ||
    bB.maxZ + bboxPad < bA.minZ
  ) {
    return { dist: 99, nx: 0, nz: 0 };
  }

  const sA = pA.liftScale;
  const sB = pB.liftScale;

  const tA = pA.tris.map((t) => [
    [pA.x + t[0][0] * sA, pA.z + t[0][1] * sA],
    [pA.x + t[1][0] * sA, pA.z + t[1][1] * sA],
    [pA.x + t[2][0] * sA, pA.z + t[2][1] * sA]
  ]);
  const tB = pB.tris.map((t) => [
    [pB.x + t[0][0] * sB, pB.z + t[0][1] * sB],
    [pB.x + t[1][0] * sB, pB.z + t[1][1] * sB],
    [pB.x + t[2][0] * sB, pB.z + t[2][1] * sB]
  ]);

  let hitX = 0;
  let hitZ = 0;
  let hitCount = 0;
  for (const a of tA) {
    const aMinX = Math.min(a[0][0], a[1][0], a[2][0]);
    const aMaxX = Math.max(a[0][0], a[1][0], a[2][0]);
    const aMinZ = Math.min(a[0][1], a[1][1], a[2][1]);
    const aMaxZ = Math.max(a[0][1], a[1][1], a[2][1]);
    for (const b of tB) {
      const bMinX = Math.min(b[0][0], b[1][0], b[2][0]);
      const bMaxX = Math.max(b[0][0], b[1][0], b[2][0]);
      const bMinZ = Math.min(b[0][1], b[1][1], b[2][1]);
      const bMaxZ = Math.max(b[0][1], b[1][1], b[2][1]);
      if (aMaxX < bMinX || bMaxX < aMinX || aMaxZ < bMinZ || bMaxZ < aMinZ) continue;
      let hit = false;
      for (const pt of a) {
        if (ptInTri(pt[0], pt[1], b)) { hitX += pt[0]; hitZ += pt[1]; hitCount += 1; hit = true; }
      }
      for (const pt of b) {
        if (ptInTri(pt[0], pt[1], a)) { hitX += pt[0]; hitZ += pt[1]; hitCount += 1; hit = true; }
      }
      if (!hit) {
        for (let i = 0; i < 3; i++) {
          const a1 = a[i];
          const a2 = a[(i + 1) % 3];
          for (let j = 0; j < 3; j++) {
            const b1 = b[j];
            const b2 = b[(j + 1) % 3];
            if (segDist2(a1[0], a1[1], a2[0], a2[1], b1[0], b1[1], b2[0], b2[1]) === 0) {
              hitX += (a1[0] + a2[0] + b1[0] + b2[0]) * 0.25;
              hitZ += (a1[1] + a2[1] + b1[1] + b2[1]) * 0.25;
              hitCount += 1;
            }
          }
        }
      }
    }
  }
  if (hitCount > 0) {
    return { dist: -1, contactX: hitX / hitCount, contactZ: hitZ / hitCount };
  }

  const eA = pA.boundaryEdges.map((e) => [
    [pA.x + e[0][0] * sA, pA.z + e[0][1] * sA],
    [pA.x + e[1][0] * sA, pA.z + e[1][1] * sA]
  ]);
  const eB = pB.boundaryEdges.map((e) => [
    [pB.x + e[0][0] * sB, pB.z + e[0][1] * sB],
    [pB.x + e[1][0] * sB, pB.z + e[1][1] * sB]
  ]);

  let minD2 = Infinity;
  let bestAx = 0, bestAz = 0, bestBx = 0, bestBz = 0;
  for (const [a1, a2] of eA) {
    for (const [b1, b2] of eB) {
      const d2 = segDist2(a1[0], a1[1], a2[0], a2[1], b1[0], b1[1], b2[0], b2[1]);
      if (d2 < minD2) {
        minD2 = d2;
        bestAx = (a1[0] + a2[0]) * 0.5;
        bestAz = (a1[1] + a2[1]) * 0.5;
        bestBx = (b1[0] + b2[0]) * 0.5;
        bestBz = (b1[1] + b2[1]) * 0.5;
      }
    }
  }
  return { dist: Math.sqrt(minD2), bestAx, bestAz, bestBx, bestBz };
}

function truePolyDist(pA, pB, bboxPad = 1.2) {
  return truePolyInfo(pA, pB, bboxPad).dist;
}

function segmentIntersectsRect(ax, az, bx, bz, rect) {
  const rectEdges = [
    [rect.minX, rect.minZ, rect.maxX, rect.minZ],
    [rect.maxX, rect.minZ, rect.maxX, rect.maxZ],
    [rect.maxX, rect.maxZ, rect.minX, rect.maxZ],
    [rect.minX, rect.maxZ, rect.minX, rect.minZ]
  ];
  for (const [rx1, rz1, rx2, rz2] of rectEdges) {
    if (segDist2(ax, az, bx, bz, rx1, rz1, rx2, rz2) === 0) return true;
  }
  return false;
}

function polyHitsBox(p, bx) {
  const bb = getWorldBBox(p);
  if (bb.maxX <= bx.minX || bb.minX >= bx.maxX || bb.maxZ <= bx.minZ || bb.minZ >= bx.maxZ) {
    return false;
  }
  const s = p.liftScale;
  for (const t of p.tris) {
    const w0 = [p.x + t[0][0] * s, p.z + t[0][1] * s];
    const w1 = [p.x + t[1][0] * s, p.z + t[1][1] * s];
    const w2 = [p.x + t[2][0] * s, p.z + t[2][1] * s];
    for (const [vx, vz] of [w0, w1, w2]) {
      if (vx > bx.minX && vx < bx.maxX && vz > bx.minZ && vz < bx.maxZ) return true;
    }
    const rPts = [
      [bx.minX, bx.minZ],
      [bx.maxX, bx.minZ],
      [bx.maxX, bx.maxZ],
      [bx.minX, bx.maxZ]
    ];
    for (const [rx, rz] of rPts) {
      if (ptInTri(rx, rz, [w0, w1, w2])) return true;
    }
    if (
      segmentIntersectsRect(w0[0], w0[1], w1[0], w1[1], bx) ||
      segmentIntersectsRect(w1[0], w1[1], w2[0], w2[1], bx) ||
      segmentIntersectsRect(w2[0], w2[1], w0[0], w0[1], bx)
    ) {
      return true;
    }
  }
  return false;
}

function polyHitsCircle(p, ob) {
  const s = p.liftScale;
  const r2 = ob.r * ob.r;
  for (const [v0, v1] of p.boundaryEdges) {
    const ax = p.x + v0[0] * s;
    const az = p.z + v0[1] * s;
    const bx = p.x + v1[0] * s;
    const bz = p.z + v1[1] * s;
    if (segDist2(ax, az, bx, bz, ob.x, ob.z, ob.x, ob.z) < r2) return true;
  }
  return false;
}

function readObstacles() {
  const board = readGlb(BOARD_GLB);
  const named = {};
  for (const n of board.gltf.nodes || []) {
    if (n.name && n.mesh !== undefined) {
      named[n.name] = measureNodeWorldBounds(board.gltf, board.bin, n);
    }
  }
  const sea = named.CENTER_SEA_WELL || { minX: -18.95, maxX: 18.95, minZ: -18.95, maxZ: 18.95 };
  const wellLimit = Math.min(Math.abs(sea.minX), Math.abs(sea.maxX), Math.abs(sea.minZ), Math.abs(sea.maxZ)) - 0.85;

  const padRect = (b, pad) => ({
    minX: +(b.minX - pad).toFixed(2),
    maxX: +(b.maxX + pad).toFixed(2),
    minZ: +(b.minZ - pad).toFixed(2),
    maxZ: +(b.maxZ + pad).toFixed(2)
  });

  const boxObstacles = [];
  if (named.HOANG_SA_ISLANDS) boxObstacles.push({ name: 'hoang_sa', ...padRect(named.HOANG_SA_ISLANDS, 0.72) });
  if (named.TRUONG_SA_ISLANDS) boxObstacles.push({ name: 'truong_sa', ...padRect(named.TRUONG_SA_ISLANDS, 0.72) });
  if (named.CARD_CHANCE_TRAY) boxObstacles.push({ name: 'deck_chance', ...padRect(named.CARD_CHANCE_TRAY, 0.45) });
  if (named.CARD_CHEST_TRAY) boxObstacles.push({ name: 'deck_chest', ...padRect(named.CARD_CHEST_TRAY, 0.45) });

  let drumRadius = 4.6;
  if (fs.existsSync(DRUM_GLB)) {
    const drum = readGlb(DRUM_GLB);
    let maxR = 0;
    for (const n of drum.gltf.nodes || []) {
      const b = measureNodeWorldBounds(drum.gltf, drum.bin, n);
      if (!b) continue;
      maxR = Math.max(maxR, Math.hypot(b.maxX, b.maxZ), Math.hypot(b.minX, b.minZ));
    }
    if (maxR > 2.5 && maxR < 7.0) drumRadius = maxR;
  }

  const circleObstacles = [{ name: 'drum', x: DRUM_CENTER.x, z: DRUM_CENTER.z, r: +(drumRadius + 0.75).toFixed(2) }];
  return { wellLimit: +wellLimit.toFixed(2), boxObstacles, circleObstacles };
}

function enforceObstaclesAndBounds(provs, obstacles) {
  const { wellLimit, boxObstacles, circleObstacles } = obstacles;
  for (const p of provs) {
    for (const ob of circleObstacles) {
      for (const v of p.hull) {
        const wx = p.x + v[0] * p.liftScale;
        const wz = p.z + v[1] * p.liftScale;
        const dx = wx - ob.x;
        const dz = wz - ob.z;
        const d = Math.hypot(dx, dz) || 0.01;
        if (d < ob.r) {
          const push = ob.r - d + 0.06;
          p.x += (dx / d) * push;
          p.z += (dz / d) * push;
        }
      }
      if (polyHitsCircle(p, ob)) {
        const pcx = p.x + p.localCenterX * p.liftScale;
        const pcz = p.z + p.localCenterZ * p.liftScale;
        const dx = pcx - ob.x;
        const dz = pcz - ob.z;
        const len = Math.hypot(dx, dz) || 0.1;
        p.x += (dx / len) * 0.4;
        p.z += (dz / len) * 0.4;
      }
    }

    for (const bx of boxObstacles) {
      for (const v of p.hull) {
        const wx = p.x + v[0] * p.liftScale;
        const wz = p.z + v[1] * p.liftScale;
        if (wx > bx.minX && wx < bx.maxX && wz > bx.minZ && wz < bx.maxZ) {
          const dL = wx - bx.minX;
          const dR = bx.maxX - wx;
          const dU = wz - bx.minZ;
          const dD = bx.maxZ - wz;
          const m = Math.min(dL, dR, dU, dD);
          if (m === dL) p.x -= dL + 0.08;
          else if (m === dR) p.x += dR + 0.08;
          else if (m === dU) p.z -= dU + 0.08;
          else p.z += dD + 0.08;
        }
      }
      if (polyHitsBox(p, bx)) {
        const pcx = p.x + p.localCenterX * p.liftScale;
        const pcz = p.z + p.localCenterZ * p.liftScale;
        const bxCx = (bx.minX + bx.maxX) * 0.5;
        const bxCz = (bx.minZ + bx.maxZ) * 0.5;
        const dx = pcx - bxCx;
        const dz = pcz - bxCz;
        const len = Math.hypot(dx, dz) || 0.1;
        p.x += (dx / len) * 0.42;
        p.z += (dz / len) * 0.42;
      }
    }

    const bb = getWorldBBox(p);
    if (bb.minX < -wellLimit) p.x += -wellLimit - bb.minX;
    if (bb.maxX > wellLimit) p.x -= bb.maxX - wellLimit;
    if (bb.minZ < -wellLimit) p.z += -wellLimit - bb.minZ;
    if (bb.maxZ > wellLimit) p.z -= bb.maxZ - wellLimit;
  }
}

function runSolver(provs, obstacles, targetGap = 0.65, totalIters = 280) {
  const baseCenters = provs.map((p) => ({
    bx: p.baseX + p.localCenterX,
    bz: p.baseZ + p.localCenterZ
  }));
  const cxAll = baseCenters.reduce((s, c) => s + c.bx, 0) / provs.length;
  const czAll = baseCenters.reduce((s, c) => s + c.bz, 0) / provs.length;

  provs.forEach((p, idx) => {
    const { bx, bz } = baseCenters[idx];
    const targetCx = bx + (bx - cxAll) * 0.22 - 1.1;
    const targetCz = bz + (bz - czAll) * 0.12;
    p.tx = targetCx - p.localCenterX * p.liftScale;
    p.tz = targetCz - p.localCenterZ * p.liftScale;
    p.x = bx - p.localCenterX * p.liftScale;
    p.z = bz - p.localCenterZ * p.liftScale;
  });

  for (let iter = 0; iter < totalIters; iter++) {
    const ramp = Math.min(1, (iter + 1) / 90);
    const activeGap = targetGap * (0.4 + 0.6 * ramp);
    const spring = iter < 130 ? 0.045 : iter < 200 ? 0.015 : 0.0;

    for (let i = 0; i < provs.length; i++) {
      for (let j = i + 1; j < provs.length; j++) {
        const a = provs[i];
        const b = provs[j];
        const info = truePolyInfo(a, b, activeGap + 0.18);
        const dist = info.dist;
        if (dist < activeGap) {
          const acx = a.x + a.localCenterX * a.liftScale;
          const acz = a.z + a.localCenterZ * a.liftScale;
          const bcx = b.x + b.localCenterX * b.liftScale;
          const bcz = b.z + b.localCenterZ * b.liftScale;
          let dx = bcx - acx;
          let dz = bcz - acz;
          if (info.bestAx !== undefined && dist >= 0) {
            dx = (bcx - acx) * 0.4 + (info.bestBx - info.bestAx) * 0.6;
            dz = (bcz - acz) * 0.4 + (info.bestBz - info.bestAz) * 0.6;
          }
          let len = Math.hypot(dx, dz);
          if (len < 0.01) {
            dx = baseCenters[j].bx - baseCenters[i].bx || 0.1;
            dz = baseCenters[j].bz - baseCenters[i].bz || 0.1;
            len = Math.hypot(dx, dz);
          }
          const rawPush = dist < 0 ? 0.28 : (activeGap - dist) * 0.48 + 0.035;
          const push = Math.min(0.32, rawPush);
          const nx = dx / len;
          const nz = dz / len;
          a.x -= nx * push;
          a.z -= nz * push;
          b.x += nx * push;
          b.z += nz * push;
        }
      }
    }

    if (spring > 0) {
      for (let idx = 0; idx < provs.length; idx++) {
        const p = provs[idx];
        p.x += (p.tx - p.x) * spring;
        p.z += (p.tz - p.z) * spring;
      }
    }

    enforceObstaclesAndBounds(provs, obstacles);
  }
}

function auditSolution(provs, obstacles) {
  const { wellLimit, boxObstacles, circleObstacles } = obstacles;
  let minGap = Infinity;
  let minPair = '';
  let overlaps = 0;
  let obsHits = 0;
  let outBounds = 0;
  let maxShift = 0;
  const overlapPairs = [];
  const obsList = [];

  for (let i = 0; i < provs.length; i++) {
    const p = provs[i];
    const ax0 = p.baseX + p.localCenterX;
    const az0 = p.baseZ + p.localCenterZ;
    const ax1 = p.x + p.localCenterX * p.liftScale;
    const az1 = p.z + p.localCenterZ * p.liftScale;
    const sh = Math.hypot(ax1 - ax0, az1 - az0);
    if (sh > maxShift) maxShift = sh;

    const bb = getWorldBBox(p);
    if (
      bb.minX < -wellLimit - 0.05 ||
      bb.maxX > wellLimit + 0.05 ||
      bb.minZ < -wellLimit - 0.05 ||
      bb.maxZ > wellLimit + 0.05
    ) {
      outBounds += 1;
    }

    for (const ob of circleObstacles) {
      if (polyHitsCircle(p, ob)) { obsHits += 1; obsList.push(`${p.id}->${ob.name}`); }
    }
    for (const bx of boxObstacles) {
      if (polyHitsBox(p, bx)) { obsHits += 1; obsList.push(`${p.id}->${bx.name}`); }
    }

    for (let j = i + 1; j < provs.length; j++) {
      const d = truePolyDist(p, provs[j], 2.5);
      if (d <= 0) { overlaps += 1; overlapPairs.push(`${p.id}<->${provs[j].id}`); }
      if (d < minGap) {
        minGap = d;
        minPair = `${p.id}<->${provs[j].id}`;
      }
    }
  }

  return {
    count: provs.length,
    overlaps,
    overlapPairs,
    obsList,
    minGap: +minGap.toFixed(3),
    minPair,
    obsHits,
    outBounds,
    maxShift: +maxShift.toFixed(2)
  };
}

function main() {
  const provGlb = readGlb(PROV_GLB);
  const provs = extractProvinceGeometry(provGlb.gltf, provGlb.bin);
  const obstacles = readObstacles();

  let audit = null;
  for (const targetGap of [0.68, 0.78, 0.88]) {
    runSolver(provs, obstacles, targetGap, 280);
    audit = auditSolution(provs, obstacles);
    if (audit.overlaps === 0 && audit.minGap >= MIN_REQUIRED_GAP && audit.obsHits === 0 && audit.outBounds === 0) {
      break;
    }
  }

  const scales = provs.map((p) => p.liftScale);
  const out = {
    meta: {
      version: '1.0.0',
      totalProvinces: audit.count,
      overlaps: audit.overlaps,
      minGap: audit.minGap,
      minPair: audit.minPair,
      obsHits: audit.obsHits,
      outBounds: audit.outBounds,
      maxShift: audit.maxShift,
      minScale: +Math.min(...scales).toFixed(3),
      maxScale: +Math.max(...scales).toFixed(3),
      wellLimit: obstacles.wellLimit
    },
    provinces: {}
  };

  for (const p of provs) {
    out.provinces[p.id] = {
      baseX: p.baseX,
      baseZ: p.baseZ,
      liftX: +p.x.toFixed(3),
      liftZ: +p.z.toFixed(3),
      liftScale: p.liftScale,
      localCenterX: p.localCenterX,
      localCenterZ: p.localCenterZ,
      area: p.area
    };
  }

  fs.writeFileSync(OUT_JSON, JSON.stringify(out, null, 2) + '\n', 'utf8');
  console.log('[compute_province_lifted_layout]', JSON.stringify(out.meta));

  if (audit.overlaps > 0 || audit.minGap < MIN_REQUIRED_GAP || audit.obsHits > 0 || audit.outBounds > 0) {
    console.error('[compute_province_lifted_layout] FAIL ngưỡng 0 chồng lấn:', audit);
    process.exit(1);
  }
}

main();
