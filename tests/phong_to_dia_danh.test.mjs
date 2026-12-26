// Công trình trên mảnh tỉnh: cỡ, chỗ đứng theo số công trình đang có (Linh chốt 25/12/2026)
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { arrangeLandmarks, stepLandmarks, birthSlot, MOVE_SEC } from '../public/app/mapLandmarks.js';

const { provinces } = JSON.parse(fs.readFileSync(new URL('../data/province_lifted_layout.json', import.meta.url), 'utf8'));

const attr = (a, n) => ({
  array: a, count: a.length / n,
  getX: (i) => a[i * n], getY: (i) => a[i * n + 1], getZ: (i) => a[i * n + 2],
  setY(i, v) { a[i * n + 1] = v; }, setXYZ(i, x, y, z) { a.set([x, y, z], i * n); }
});
/** Pháp tuyến như trong .glb thật: Int8 chuẩn hoá, đan xen 4 byte một đỉnh. */
const packed = (nor) => {
  const count = nor.length / 3;
  const array = new Int8Array(count * 4);
  const a = {
    array, count,
    getX: (i) => array[i * 4] / 127, getY: (i) => array[i * 4 + 1] / 127, getZ: (i) => array[i * 4 + 2] / 127,
    setXYZ(i, x, y, z) { array.set([x, y, z].map((v) => Math.round(v * 127)), i * 4); }
  };
  for (let i = 0; i < count; i++) a.setXYZ(i, ...nor.slice(i * 3, i * 3 + 3));
  return a;
};
const group = () => ({
  userData: {},
  position: { x: 0, y: 0, z: 0, set(x, y, z) { Object.assign(this, { x, y, z }); } },
  scale: { v: 1, setScalar(v) { this.v = v; } }
});

/** Mảnh đất vuông gồ ghề 4 × 4, viền có thành đứng. */
function fakeProvince(layouts) {
  const pos = [];
  const uv = [];
  for (let x = -2; x <= 2.001; x += 0.1) for (let z = -2; z <= 2.001; z += 0.1) {
    pos.push(x, 0.3 + 0.15 * Math.sin(x * 5) * Math.cos(z * 4), z);
    uv.push(0.5, 0.5);
    if (Math.abs(x) > 1.99 || Math.abs(z) > 1.99) { pos.push(x, 0, z); uv.push(0.5, 1.5); }
  }
  // Đỉnh mặt trên ngửa lên, đỉnh thành quay ngang
  const nor = uv.flatMap((_, i) => (i % 2 ? [] : uv[i + 1] > 1 ? [1, 0, 0] : [0, 1, 0]));
  return {
    topY: 0.45, landmarkLayouts: layouts, landmarkSlots: null, mapLandmarks: [group(), group(), group()],
    mesh: { geometry: { attributes: { position: attr(Float32Array.from(pos), 3), normal: packed(nor), uv: attr(Float32Array.from(uv), 2) } } }
  };
}
const LAY = {
  1: [{ stage: 1, x: 0, z: 0, footprint: 1.2, maxHeight: 1 }],
  2: [{ stage: 1, x: -1, z: 0, footprint: 0.9, maxHeight: 1 }, { stage: 2, x: 0.8, z: 0, footprint: 1, maxHeight: 1 }]
};

describe('Phóng to công trình trên mảnh tỉnh', () => {
  it('34 tỉnh có đủ bố cục cho 1, 2, 3 công trình; càng ít công trình thì càng to', () => {
    assert.equal(Object.keys(provinces).length, 34);
    for (const [id, p] of Object.entries(provinces)) {
      for (const n of [1, 2, 3]) {
        const lay = p.landmarkLayouts?.[n];
        assert.deepEqual(lay?.map((s) => s.stage), [1, 2, 3].slice(0, n), `${id} thiếu bố cục ${n} công trình`);
        for (const s of lay) assert.ok(s.footprint > 0.25 && s.maxHeight > 0 && Number.isFinite(s.x + s.z), `${id} bố cục ${n} sai số`);
        for (let i = 1; i < n; i++) assert.ok(lay[i - 1].footprint < lay[i].footprint, `${id} bố cục ${n}: cỡ phải tăng theo bậc`);
      }
      const [a, b, c] = [1, 2, 3].map((n) => p.landmarkLayouts[n][0].footprint);
      assert.ok(a >= b && b >= c, `${id}: công trình bậc 1 không được to lên khi thêm công trình`);
      assert.ok(a >= p.landmarkSlots[0].footprint, `${id}: công trình đầu phải to hơn bản cũ`);
    }
  });

  it('công trình đứng gần vị trí thật, 102 công trình đều có toạ độ', () => {
    const { landmarks } = JSON.parse(fs.readFileSync(new URL('../data/landmark_coordinates.json', import.meta.url), 'utf8'));
    assert.equal(Object.keys(landmarks).length, 102);
    // Cùng phép chiếu với scripts/sa_ban/geo.py; hằng số dời gốc suy từ chính các bố cục (trung vị)
    const a = (-40 * Math.PI) / 180;
    const pts = [];
    for (const [id, p] of Object.entries(provinces)) {
      p.landmarkLayouts[3].forEach((s, i) => {
        const { lat, lon } = landmarks[`${id}_l${i + 1}`];
        const x = (lon - 105.6) * Math.cos((16 * Math.PI) / 180) * 5;
        const y = (16 - lat) * 5;
        pts.push([p.baseX + s.x - (x * Math.cos(a) - y * Math.sin(a)) * 0.54, p.baseZ + s.z - (x * Math.sin(a) + y * Math.cos(a)) * 0.54]);
      });
    }
    const med = (v) => [...v].sort((x, y) => x - y)[v.length >> 1];
    const [mx, mz] = [med(pts.map((q) => q[0])), med(pts.map((q) => q[1]))];
    const off = pts.map(([x, z]) => Math.hypot(x - mx, z - mz) * 41.2);
    assert.ok(med(off) < 25, `lệch trung vị ${med(off).toFixed(0)} km`);
    assert.ok(Math.max(...off) < 125, `lệch nhiều nhất ${Math.max(...off).toFixed(0)} km`);   // Phú Quốc: đảo nằm ngoài mảnh
  });

  it('lên bậc thì công trình cũ trượt sang chỗ mới, công trình đang mọc giữ hoạt ảnh', () => {
    const d = fakeProvince(LAY);
    arrangeLandmarks(d, 1);
    assert.equal(d.mapLandmarks[0].position.x, 0);
    assert.equal(d.mapLandmarks[0].scale.v, 1);
    assert.equal(d.layoutMove, null);
    const pop = { obj: d.mapLandmarks[1] };
    d.mapLandmarks[1].scale.v = 0.02;
    arrangeLandmarks(d, 2, { animate: true, pops: [pop] });
    assert.equal(d.mapLandmarks[0].position.x, 0, 'chưa được nhảy ngay sang chỗ mới');
    stepLandmarks(d, MOVE_SEC / 2, [pop]);
    assert.ok(d.mapLandmarks[0].position.x < -0.3 && d.mapLandmarks[0].position.x > -0.7);
    stepLandmarks(d, MOVE_SEC, [pop]);
    assert.equal(d.mapLandmarks[0].position.x, -1);
    assert.ok(Math.abs(d.mapLandmarks[0].scale.v - 0.75) < 1e-6);
    assert.equal(d.mapLandmarks[1].scale.v, 0.02, 'cỡ công trình đang mọc do hoạt ảnh dựng quyết định');
    assert.equal(pop.targetScale, 1);
    assert.equal(birthSlot(d, 2).footprint, 1);
    assert.equal(d.layoutMove, null);
  });

  it('nền dưới công trình phẳng, viền mảnh giữ nguyên, trả đất thì về đồi núi như cũ', () => {
    const d = fakeProvince(LAY);
    const { position } = d.mesh.geometry.attributes;
    const before = Float32Array.from(position.array);
    arrangeLandmarks(d, 1);
    const { normal } = d.mesh.geometry.attributes;
    const ys = [];
    for (let i = 0; i < position.count; i++) {
      const side = d.mesh.geometry.attributes.uv.getY(i) > 1;
      assert.deepEqual([normal.getX(i), normal.getY(i), normal.getZ(i)], side ? [1, 0, 0] : [0, 1, 0], 'pháp tuyến bị đọc sai');
      const [x, y, z] = [position.getX(i), position.getY(i), position.getZ(i)];
      if (Math.hypot(x, z) < 0.6) ys.push(y);
      if (Math.abs(x) > 1.99 || Math.abs(z) > 1.99) assert.equal(y, before[i * 3 + 1]);
    }
    assert.ok(Math.max(...ys) - Math.min(...ys) < 1e-4, 'nền chưa phẳng');
    assert.ok(Math.abs(d.mapLandmarks[0].position.y - ys[0]) < 0.01, 'công trình phải chạm đất');
    arrangeLandmarks(d, 0);
    assert.deepEqual(position.array, before);
  });
});
