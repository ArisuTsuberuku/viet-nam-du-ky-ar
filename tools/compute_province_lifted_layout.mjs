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

const DRUM_CENTER = { x: 12.6, z: -12.6 };
const MIN_REQUIRED_GAP = 0.20;
const UNIFORM_LIFT_SCALE = 1.045;
const MAP_ZOOM_FACTOR = 1.15;
const MAP_SHIFT_X = 0.65;
const MAP_SHIFT_Z = -0.25;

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

function segClosest(ax, ay, bx, by, cx, cy, dx, dy) {
  const orient = (px, py, qx, qy, rx, ry) => (qx - px) * (ry - py) - (qy - py) * (rx - px);
  const o1 = orient(ax, ay, bx, by, cx, cy);
  const o2 = orient(ax, ay, bx, by, dx, dy);
  const o3 = orient(cx, cy, dx, dy, ax, ay);
  const o4 = orient(cx, cy, dx, dy, bx, by);
  if (((o1 > 0 && o2 < 0) || (o1 < 0 && o2 > 0)) && ((o3 > 0 && o4 < 0) || (o3 < 0 && o4 > 0))) {
    return { d2: 0, px: (ax + bx) * 0.5, py: (ay + by) * 0.5, qx: (cx + dx) * 0.5, qy: (cy + dy) * 0.5 };
  }
  const ptSeg = (px, py, x1, y1, x2, y2) => {
    const vx = x2 - x1;
    const vy = y2 - y1;
    const l2 = vx * vx + vy * vy;
    let t = l2 > 1e-12 ? ((px - x1) * vx + (py - y1) * vy) / l2 : 0;
    if (t < 0) t = 0;
    else if (t > 1) t = 1;
    const qx = x1 + t * vx;
    const qy = y1 + t * vy;
    const dx2 = px - qx;
    const dy2 = py - qy;
    return { d2: dx2 * dx2 + dy2 * dy2, qx, qy };
  };
  let best = null;
  const tryCand = (px, py, qx, qy, d2) => {
    if (!best || d2 < best.d2) best = { d2, px, py, qx, qy };
  };
  let r = ptSeg(ax, ay, cx, cy, dx, dy);
  tryCand(ax, ay, r.qx, r.qy, r.d2);
  r = ptSeg(bx, by, cx, cy, dx, dy);
  tryCand(bx, by, r.qx, r.qy, r.d2);
  r = ptSeg(cx, cy, ax, ay, bx, by);
  tryCand(r.qx, r.qy, cx, cy, r.d2);
  r = ptSeg(dx, dy, ax, ay, bx, by);
  tryCand(r.qx, r.qy, dx, dy, r.d2);
  return best;
}

function segDist2(ax, ay, bx, by, cx, cy, dx, dy) {
  return segClosest(ax, ay, bx, by, cx, cy, dx, dy).d2;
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
    let lMinX = Infinity, lMaxX = -Infinity, lMinZ = Infinity, lMaxZ = -Infinity;
    const boundPts = boundaryEdges.length > 0 ? boundaryEdges.flat() : hull;
    for (const v of boundPts) {
      if (v[0] < lMinX) lMinX = v[0];
      if (v[0] > lMaxX) lMaxX = v[0];
      if (v[1] < lMinZ) lMinZ = v[1];
      if (v[1] > lMaxZ) lMaxZ = v[1];
    }
    const baseX = n.translation ? n.translation[0] : 0;
    const baseZ = n.translation ? n.translation[2] : 0;
    const liftScale = UNIFORM_LIFT_SCALE;

    provs.push({
      id,
      baseX: +baseX.toFixed(4),
      baseZ: +baseZ.toFixed(4),
      area: +area.toFixed(4),
      liftScale,
      localCenterX: +localCenterX.toFixed(4),
      localCenterZ: +localCenterZ.toFixed(4),
      lMinX,
      lMaxX,
      lMinZ,
      lMaxZ,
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
  return {
    minX: p.x + p.lMinX * p.liftScale,
    maxX: p.x + p.lMaxX * p.liftScale,
    minZ: p.z + p.lMinZ * p.liftScale,
    maxZ: p.z + p.lMaxZ * p.liftScale
  };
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

  let best = null;
  for (const [a1, a2] of pA.boundaryEdges) {
    const ax1 = pA.x + a1[0] * sA;
    const az1 = pA.z + a1[1] * sA;
    const ax2 = pA.x + a2[0] * sA;
    const az2 = pA.z + a2[1] * sA;
    const aMinX = ax1 < ax2 ? ax1 : ax2;
    const aMaxX = ax1 > ax2 ? ax1 : ax2;
    const aMinZ = az1 < az2 ? az1 : az2;
    const aMaxZ = az1 > az2 ? az1 : az2;
    if (
      aMaxX + bboxPad < bB.minX ||
      bB.maxX + bboxPad < aMinX ||
      aMaxZ + bboxPad < bB.minZ ||
      bB.maxZ + bboxPad < aMinZ
    ) {
      continue;
    }
    for (const [b1, b2] of pB.boundaryEdges) {
      const bx1 = pB.x + b1[0] * sB;
      const bz1 = pB.z + b1[1] * sB;
      const bx2 = pB.x + b2[0] * sB;
      const bz2 = pB.z + b2[1] * sB;
      const r = segClosest(ax1, az1, ax2, az2, bx1, bz1, bx2, bz2);
      if (r.d2 === 0) return { dist: -1 };
      if (!best || r.d2 < best.d2) best = r;
    }
  }

  if (!(bA.maxX < bB.minX || bB.maxX < bA.minX || bA.maxZ < bB.minZ || bB.maxZ < bA.minZ)) {
    if (pA.boundaryEdges.length > 0 && pB.tris.length > 0) {
      const ptAx = pA.x + pA.boundaryEdges[0][0][0] * sA;
      const ptAz = pA.z + pA.boundaryEdges[0][0][1] * sA;
      for (const t of pB.tris) {
        const wt = [
          [pB.x + t[0][0] * sB, pB.z + t[0][1] * sB],
          [pB.x + t[1][0] * sB, pB.z + t[1][1] * sB],
          [pB.x + t[2][0] * sB, pB.z + t[2][1] * sB]
        ];
        if (ptInTri(ptAx, ptAz, wt)) return { dist: -1 };
      }
    }
    if (pB.boundaryEdges.length > 0 && pA.tris.length > 0) {
      const ptBx = pB.x + pB.boundaryEdges[0][0][0] * sB;
      const ptBz = pB.z + pB.boundaryEdges[0][0][1] * sB;
      for (const t of pA.tris) {
        const wt = [
          [pA.x + t[0][0] * sA, pA.z + t[0][1] * sA],
          [pA.x + t[1][0] * sA, pA.z + t[1][1] * sA],
          [pA.x + t[2][0] * sA, pA.z + t[2][1] * sA]
        ];
        if (ptInTri(ptBx, ptBz, wt)) return { dist: -1 };
      }
    }
  }

  if (!best) return { dist: 99 };
  return {
    dist: Math.sqrt(best.d2),
    bestAx: best.px,
    bestAz: best.py,
    bestBx: best.qx,
    bestBz: best.qy
  };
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

function detectBaseNeighbors(provs) {
  const saved = provs.map((p) => ({ x: p.x, z: p.z, s: p.liftScale }));
  for (const p of provs) {
    p.x = p.baseX;
    p.z = p.baseZ;
    p.liftScale = 1.0;
  }
  const pairs = [];
  for (let i = 0; i < provs.length; i++) {
    for (let j = i + 1; j < provs.length; j++) {
      if (truePolyDist(provs[i], provs[j], 0.12) <= 0.08) {
        pairs.push([i, j]);
      }
    }
  }
  provs.forEach((p, idx) => {
    p.x = saved[idx].x;
    p.z = saved[idx].z;
    p.liftScale = saved[idx].s;
  });
  return pairs;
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
  const wellLimit = Math.min(Math.abs(sea.minX), Math.abs(sea.maxX), Math.abs(sea.minZ), Math.abs(sea.maxZ)) - 0.10;

  const padRect = (b, pad) => ({
    minX: +(b.minX - pad).toFixed(2),
    maxX: +(b.maxX + pad).toFixed(2),
    minZ: +(b.minZ - pad).toFixed(2),
    maxZ: +(b.maxZ + pad).toFixed(2)
  });

  const boxObstacles = [];
  if (named.HOANG_SA_ISLANDS) boxObstacles.push({ name: 'hoang_sa', ...padRect(named.HOANG_SA_ISLANDS, 0.30) });
  if (named.TRUONG_SA_ISLANDS) boxObstacles.push({ name: 'truong_sa', ...padRect(named.TRUONG_SA_ISLANDS, 0.30) });
  if (named.CARD_CHANCE_TRAY) boxObstacles.push({ name: 'deck_chance', ...padRect(named.CARD_CHANCE_TRAY, 0.20) });
  if (named.CARD_CHEST_TRAY) boxObstacles.push({ name: 'deck_chest', ...padRect(named.CARD_CHEST_TRAY, 0.20) });

  let drumRadius = 4.95;
  if (fs.existsSync(DRUM_GLB)) {
    const drum = readGlb(DRUM_GLB);
    let maxExtent = 0;
    for (const n of drum.gltf.nodes || []) {
      const b = measureNodeWorldBounds(drum.gltf, drum.bin, n);
      if (!b) continue;
      maxExtent = Math.max(maxExtent, Math.abs(b.maxX), Math.abs(b.minX), Math.abs(b.maxZ), Math.abs(b.minZ));
    }
    if (maxExtent >= 4.2 && maxExtent <= 5.5) drumRadius = maxExtent;
  }

  const circleObstacles = [{ name: 'drum', x: DRUM_CENTER.x, z: DRUM_CENTER.z, r: +(drumRadius + 0.20).toFixed(2) }];
  return { wellLimit: +wellLimit.toFixed(2), boxObstacles, circleObstacles };
}

function enforceObstaclesAndBounds(provs, obstacles) {
  const { wellLimit, boxObstacles, circleObstacles } = obstacles;
  let hadViolation = false;
  for (const p of provs) {
    for (const ob of circleObstacles) {
      if (polyHitsCircle(p, ob)) {
        hadViolation = true;
        const pcx = p.x + p.localCenterX * p.liftScale;
        const pcz = p.z + p.localCenterZ * p.liftScale;
        const dx = pcx - ob.x;
        const dz = pcz - ob.z;
        const len = Math.hypot(dx, dz) || 0.1;
        p.x += (dx / len) * 0.08;
        p.z += (dz / len) * 0.08;
      }
    }

    for (const bx of boxObstacles) {
      if (polyHitsBox(p, bx)) {
        hadViolation = true;
        const pcx = p.x + p.localCenterX * p.liftScale;
        const pcz = p.z + p.localCenterZ * p.liftScale;
        const bxCx = (bx.minX + bx.maxX) * 0.5;
        const bxCz = (bx.minZ + bx.maxZ) * 0.5;
        const dx = pcx - bxCx;
        const dz = pcz - bxCz;
        const len = Math.hypot(dx, dz) || 0.1;
        p.x += (dx / len) * 0.08;
        p.z += (dz / len) * 0.08;
      }
    }

    const bb = getWorldBBox(p);
    if (bb.minX < -wellLimit) { hadViolation = true; p.x += -wellLimit - bb.minX; }
    if (bb.maxX > wellLimit) { hadViolation = true; p.x -= bb.maxX - wellLimit; }
    if (bb.minZ < -wellLimit) { hadViolation = true; p.z += -wellLimit - bb.minZ; }
    if (bb.maxZ > wellLimit) { hadViolation = true; p.z -= bb.maxZ - wellLimit; }
  }
  return hadViolation;
}

function runSolver(provs, obstacles, neighborPairs, targetGap = 0.25, totalIters = 360) {
  let bMinX = Infinity, bMaxX = -Infinity, bMinZ = Infinity, bMaxZ = -Infinity;
  const baseCenters = provs.map((p) => {
    for (const v of p.hull) {
      const wx = p.baseX + v[0];
      const wz = p.baseZ + v[1];
      if (wx < bMinX) bMinX = wx;
      if (wx > bMaxX) bMaxX = wx;
      if (wz < bMinZ) bMinZ = wz;
      if (wz > bMaxZ) bMaxZ = wz;
    }
    return {
      bx: p.baseX + p.localCenterX,
      bz: p.baseZ + p.localCenterZ
    };
  });
  const mapCx = (bMinX + bMaxX) * 0.5;
  const mapCz = (bMinZ + bMaxZ) * 0.5;

  provs.forEach((p, idx) => {
    const { bx, bz } = baseCenters[idx];
    const tcx = mapCx + MAP_SHIFT_X + MAP_ZOOM_FACTOR * (bx - mapCx);
    const tcz = mapCz + MAP_SHIFT_Z + MAP_ZOOM_FACTOR * (bz - mapCz);
    p.tcx = tcx;
    p.tcz = tcz;
    p.tx = tcx - p.localCenterX * p.liftScale;
    p.tz = tcz - p.localCenterZ * p.liftScale;
    p.x = p.tx;
    p.z = p.tz;
  });

  const dxAcc = new Array(provs.length).fill(0);
  const dzAcc = new Array(provs.length).fill(0);

  for (let iter = 0; iter < totalIters; iter++) {
    const spring = iter < 120 ? 0.25 : iter < 180 ? 0.10 : iter < 215 ? 0.03 : 0.0;
    dxAcc.fill(0);
    dzAcc.fill(0);
    let anyBad = false;

    for (let i = 0; i < provs.length; i++) {
      for (let j = i + 1; j < provs.length; j++) {
        const a = provs[i];
        const b = provs[j];
        const info = truePolyInfo(a, b, targetGap + 0.14);
        const dist = info.dist;
        if (dist < targetGap) {
          anyBad = true;
          const bxVec = b.tcx - a.tcx;
          const bzVec = b.tcz - a.tcz;
          const bLen = Math.hypot(bxVec, bzVec) || 1.0;
          const bxU = bxVec / bLen;
          const bzU = bzVec / bLen;

          let vx = bxU;
          let vz = bzU;
          let push = 0.075;
          if (dist >= 0 && info.bestAx !== undefined) {
            const nvx = info.bestBx - info.bestAx;
            const nvz = info.bestBz - info.bestAz;
            const nLen = Math.hypot(nvx, nvz);
            if (nLen > 1e-4) {
              vx = (nvx / nLen) * 0.65 + bxU * 0.35;
              vz = (nvz / nLen) * 0.65 + bzU * 0.35;
            }
            push = (targetGap - dist) * 0.45 + 0.005;
          } else {
            const acx = a.x + a.localCenterX * a.liftScale;
            const acz = a.z + a.localCenterZ * a.liftScale;
            const bcx = b.x + b.localCenterX * b.liftScale;
            const bcz = b.z + b.localCenterZ * b.liftScale;
            const cvx = bcx - acx;
            const cvz = bcz - acz;
            const cLen = Math.hypot(cvx, cvz) || 1.0;
            vx = (cvx / cLen) * 0.4 + bxU * 0.6;
            vz = (cvz / cLen) * 0.4 + bzU * 0.6;
            push = 0.075;
          }

          const len = Math.hypot(vx, vz) || 1.0;
          const nx = vx / len;
          const nz = vz / len;
          dxAcc[i] -= nx * push;
          dzAcc[i] -= nz * push;
          dxAcc[j] += nx * push;
          dzAcc[j] += nz * push;
        }
      }
    }

    if (iter < 205) {
      const edgeK = iter < 120 ? 0.14 : 0.05;
      for (const [i, j] of neighborPairs) {
        const a = provs[i];
        const b = provs[j];
        const txIj = b.tcx - a.tcx;
        const tzIj = b.tcz - a.tcz;
        const cxIj = (b.x + b.localCenterX * b.liftScale) - (a.x + a.localCenterX * a.liftScale);
        const czIj = (b.z + b.localCenterZ * b.liftScale) - (a.z + a.localCenterZ * a.liftScale);
        const errX = (cxIj - txIj) * edgeK * 0.5;
        const errZ = (czIj - tzIj) * edgeK * 0.5;
        dxAcc[i] += errX;
        dzAcc[i] += errZ;
        dxAcc[j] -= errX;
        dzAcc[j] -= errZ;
      }
    }

    for (let idx = 0; idx < provs.length; idx++) {
      const p = provs[idx];
      p.x += dxAcc[idx] + (p.tx - p.x) * spring;
      p.z += dzAcc[idx] + (p.tz - p.z) * spring;
    }

    const hadObsOrBound = enforceObstaclesAndBounds(provs, obstacles);
    if (!anyBad && !hadObsOrBound && iter >= 225) {
      break;
    }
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
  let maxShapeDev = 0;
  let shapeDevSqSum = 0;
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
    const dev = Math.hypot(ax1 - p.tcx, az1 - p.tcz);
    if (dev > maxShapeDev) maxShapeDev = dev;
    shapeDevSqSum += dev * dev;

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
      const d = truePolyDist(p, provs[j], 1.8);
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
    maxShift: +maxShift.toFixed(2),
    maxShapeDev: +maxShapeDev.toFixed(2),
    rmsShapeDev: +Math.sqrt(shapeDevSqSum / provs.length).toFixed(3)
  };
}

function ptSegDist2(px, pz, ax, az, bx, bz) {
  const dx = bx - ax;
  const dz = bz - az;
  const len2 = dx * dx + dz * dz;
  if (len2 <= 1e-12) return (px - ax) * (px - ax) + (pz - az) * (pz - az);
  let t = ((px - ax) * dx + (pz - az) * dz) / len2;
  if (t < 0) t = 0;
  else if (t > 1) t = 1;
  const qx = ax + t * dx;
  const qz = az + t * dz;
  return (px - qx) * (px - qx) + (pz - qz) * (pz - qz);
}

function computeLandmarkSlotsForProvince(p) {
  const tris = p.tris || [];
  if (tris.length === 0) {
    return [
      { stage: 1, x: +(p.localCenterX - 0.35).toFixed(3), z: +p.localCenterZ.toFixed(3), footprint: 0.34, maxHeight: 0.46 },
      { stage: 2, x: +p.localCenterX.toFixed(3), z: +p.localCenterZ.toFixed(3), footprint: 0.46, maxHeight: 0.74 },
      { stage: 3, x: +(p.localCenterX + 0.35).toFixed(3), z: +p.localCenterZ.toFixed(3), footprint: 0.60, maxHeight: 1.17 },
    ];
  }

  const vKey = (pt) => `${Math.round(pt[0] * 1000)}_${Math.round(pt[1] * 1000)}`;
  const triVertKeys = tris.map((t) => [vKey(t[0]), vKey(t[1]), vKey(t[2])]);
  const triAreas = tris.map((t) => {
    const [a, b, c] = t;
    return 0.5 * Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]));
  });

  const vToTris = new Map();
  triVertKeys.forEach((ks, idx) => {
    for (const k of ks) {
      if (!vToTris.has(k)) vToTris.set(k, []);
      vToTris.get(k).push(idx);
    }
  });

  // Phân tách các thành phần liên thông theo vùng diện tích -> chỉ lấy phần đất liền lớn nhất (tránh đảo nhỏ như Côn Đảo)
  const visited = new Uint8Array(tris.length);
  let mainTrisIdx = [];
  let mainArea = -1;
  for (let i = 0; i < tris.length; i++) {
    if (visited[i]) continue;
    const comp = [];
    let compArea = 0;
    const stack = [i];
    visited[i] = 1;
    while (stack.length > 0) {
      const cur = stack.pop();
      comp.push(cur);
      compArea += triAreas[cur];
      for (const vk of triVertKeys[cur]) {
        for (const nb of vToTris.get(vk) || []) {
          if (!visited[nb]) {
            visited[nb] = 1;
            stack.push(nb);
          }
        }
      }
    }
    if (compArea > mainArea) {
      mainArea = compArea;
      mainTrisIdx = comp;
    }
  }

  const mainTris = mainTrisIdx.map((idx) => tris[idx]);
  const edgeMap = new Map();
  for (const idx of mainTrisIdx) {
    const t = tris[idx];
    const ks = triVertKeys[idx];
    for (let e = 0; e < 3; e++) {
      const n = (e + 1) % 3;
      const ka = ks[e];
      const kb = ks[n];
      const ek = ka < kb ? `${ka}|${kb}` : `${kb}|${ka}`;
      const cur = edgeMap.get(ek);
      if (cur) cur.count += 1;
      else edgeMap.set(ek, { count: 1, seg: [t[e], t[n]] });
    }
  }

  const bEdges = [];
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (const t of mainTris) {
    for (const [x, z] of t) {
      if (x < minX) minX = x;
      if (x > maxX) maxX = x;
      if (z < minZ) minZ = z;
      if (z > maxZ) maxZ = z;
    }
  }
  for (const e of edgeMap.values()) {
    if (e.count === 1) bEdges.push(e.seg);
  }
  const activeEdges = bEdges.length > 0 ? bEdges : p.boundaryEdges;

  const gridN = 28;
  const pts = [];
  for (let ix = 0; ix < gridN; ix++) {
    const tx = minX + ((ix + 0.5) / gridN) * (maxX - minX);
    for (let iz = 0; iz < gridN; iz++) {
      const tz = minZ + ((iz + 0.5) / gridN) * (maxZ - minZ);
      let inside = false;
      for (const t of mainTris) {
        if (ptInTri(tx, tz, t)) {
          inside = true;
          break;
        }
      }
      if (!inside) continue;
      let minD2 = Infinity;
      for (const [ea, eb] of activeEdges) {
        const d2 = ptSegDist2(tx, tz, ea[0], ea[1], eb[0], eb[1]);
        if (d2 < minD2) minD2 = d2;
      }
      pts.push({ x: tx, z: tz, c: Math.sqrt(minD2) });
    }
  }

  // Fallback bổ sung tâm tam giác nếu tỉnh quá hẹp không bắt được lưới
  if (pts.length < 3) {
    for (const t of mainTris) {
      const tx = (t[0][0] + t[1][0] + t[2][0]) / 3;
      const tz = (t[0][1] + t[1][1] + t[2][1]) / 3;
      let minD2 = Infinity;
      for (const [ea, eb] of activeEdges) {
        const d2 = ptSegDist2(tx, tz, ea[0], ea[1], eb[0], eb[1]);
        if (d2 < minD2) minD2 = d2;
      }
      pts.push({ x: tx, z: tz, c: Math.sqrt(minD2) });
    }
  }

  pts.sort((a, b) => b.c - a.c);
  const p3 = pts[0] || { x: p.localCenterX, z: p.localCenterZ, c: 0.40 };

  // L2: ưu tiên khoảng trống rộng vừa đủ xa L3
  let p2 = p3;
  let best2 = -1;
  for (const pt of pts) {
    const d3 = Math.hypot(pt.x - p3.x, pt.z - p3.z);
    if (d3 < 0.25) continue;
    const sc = Math.min(pt.c, d3 * 0.56);
    if (sc > best2) {
      best2 = sc;
      p2 = pt;
    }
  }

  // L1: điểm có độ thoáng lớn nhất cách xa cả L3 và L2
  let p1 = p2;
  let best1 = -1;
  for (const pt of pts) {
    const d3 = Math.hypot(pt.x - p3.x, pt.z - p3.z);
    const d2 = Math.hypot(pt.x - p2.x, pt.z - p2.z);
    if (d3 < 0.22 || d2 < 0.22) continue;
    const sc = Math.min(pt.c, d3 * 0.54, d2 * 0.54);
    if (sc > best1) {
      best1 = sc;
      p1 = pt;
    }
  }

  const picked = [p1, p2, p3];
  const dists = [
    [0, Math.hypot(p1.x - p2.x, p1.z - p2.z), Math.hypot(p1.x - p3.x, p1.z - p3.z)],
    [0, 0, Math.hypot(p2.x - p3.x, p2.z - p3.z)],
    [0, 0, 0],
  ];
  dists[1][0] = dists[0][1];
  dists[2][0] = dists[0][2];
  dists[2][1] = dists[1][2];

  const scaleRef = Math.min(Math.max(Math.sqrt(Math.max(mainArea, 0.4)) * 0.42, 0.44), 1.40);
  const ratios = [0.68, 0.88, 1.12];
  const fp = picked.map((pt, i) => Math.min(scaleRef * ratios[i], Math.max(pt.c * 1.58, 0.22)));

  // Đảm bảo 3 công trình tách rời hoàn toàn khỏi biên & không đè lên nhau
  for (let pass = 0; pass < 4; pass++) {
    for (let i = 0; i < 3; i++) {
      for (let j = i + 1; j < 3; j++) {
        const maxSum = dists[i][j] * 1.88;
        const curSum = fp[i] + fp[j];
        if (curSum > maxSum && curSum > 1e-4) {
          const factor = maxSum / curSum;
          fp[i] *= factor;
          fp[j] *= factor;
        }
      }
    }
    // Ép thứ tự kích thước tăng dần L1 < L2 < L3 nghiêm ngặt
    fp[2] = Math.max(0.24, fp[2]);
    fp[1] = Math.min(fp[1], +(fp[2] * 0.85).toFixed(4));
    fp[0] = Math.min(fp[0], +(fp[1] * 0.83).toFixed(4));
  }

  // Làm tròn cuối và đảm bảo r_i + r_j <= dist * 0.96 & fp[0] < fp[1] < fp[2]
  const fpOut = [
    +Math.max(0.20, fp[0]).toFixed(3),
    +Math.max(0.22, fp[1]).toFixed(3),
    +Math.max(0.25, fp[2]).toFixed(3),
  ];
  if (fpOut[1] >= fpOut[2]) fpOut[1] = +(fpOut[2] - 0.03).toFixed(3);
  if (fpOut[0] >= fpOut[1]) fpOut[0] = +(fpOut[1] - 0.03).toFixed(3);

  const heightFactors = [1.35, 1.60, 1.95];
  return [0, 1, 2].map((idx) => ({
    stage: idx + 1,
    x: +picked[idx].x.toFixed(3),
    z: +picked[idx].z.toFixed(3),
    footprint: fpOut[idx],
    maxHeight: +(fpOut[idx] * heightFactors[idx]).toFixed(3),
  }));
}

function main() {
  const provGlb = readGlb(PROV_GLB);
  const provs = extractProvinceGeometry(provGlb.gltf, provGlb.bin);
  const neighborPairs = detectBaseNeighbors(provs);
  const obstacles = readObstacles();

  let audit = null;
  for (const targetGap of [0.25, 0.24, 0.26, 0.27, 0.28, 0.23, 0.29, 0.30]) {
    runSolver(provs, obstacles, neighborPairs, targetGap, 360);
    audit = auditSolution(provs, obstacles);
    if (audit.overlaps === 0 && audit.minGap >= MIN_REQUIRED_GAP && audit.obsHits === 0 && audit.outBounds === 0) {
      break;
    }
  }

  const scales = provs.map((p) => p.liftScale);
  const out = {
    meta: {
      version: '2.0.0',
      mode: 'strict_s_shape',
      mapZoom: MAP_ZOOM_FACTOR,
      totalProvinces: audit.count,
      overlaps: audit.overlaps,
      minGap: audit.minGap,
      minPair: audit.minPair,
      obsHits: audit.obsHits,
      outBounds: audit.outBounds,
      maxShift: audit.maxShift,
      maxShapeDev: audit.maxShapeDev,
      rmsShapeDev: audit.rmsShapeDev,
      minScale: +Math.min(...scales).toFixed(3),
      maxScale: +Math.max(...scales).toFixed(3),
      wellLimit: obstacles.wellLimit
    },
    provinces: {}
  };

  // Bố cục theo số công trình do scripts/sa_ban/xep_cong_trinh.py tính: giữ lại, tính lại sau nếu mảnh tỉnh đổi hình
  const prev = fs.existsSync(OUT_JSON) ? JSON.parse(fs.readFileSync(OUT_JSON, 'utf8')).provinces : {};
  for (const p of provs) {
    out.provinces[p.id] = {
      baseX: p.baseX,
      baseZ: p.baseZ,
      liftX: +p.x.toFixed(3),
      liftZ: +p.z.toFixed(3),
      liftScale: p.liftScale,
      localCenterX: p.localCenterX,
      localCenterZ: p.localCenterZ,
      area: p.area,
      landmarkSlots: computeLandmarkSlotsForProvince(p),
      landmarkLayouts: prev?.[p.id]?.landmarkLayouts,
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
