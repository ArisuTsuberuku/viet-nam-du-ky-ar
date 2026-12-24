import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { MeshoptDecoder } from 'meshoptimizer';
import { compressGlb, listImages, parseGlb, readyEncoders } from '../tools/nen_glb.mjs';
import { prefersLiteModels, textureLimits } from '../public/app/deviceTier.js';

const MODELS = path.join(path.dirname(fileURLToPath(import.meta.url)), '../public/models');
const read = (rel) => fs.readFileSync(path.join(MODELS, rel));
const EXT = 'KHR_meshopt_compression';

function triangles({ json }, matRe) {
  let n = 0;
  for (const m of json.meshes) for (const p of m.primitives) {
    if (!matRe || matRe.test(json.materials[p.material].name)) n += json.accessors[p.indices].count / 3;
  }
  return n;
}

function decodeView({ json, bin }, idx) {
  const e = json.bufferViews[idx].extensions[EXT];
  const out = new Uint8Array(e.count * e.byteStride);
  MeshoptDecoder.decodeGltfBuffer(out, e.count, e.byteStride, bin.subarray(e.byteOffset, e.byteOffset + e.byteLength), e.mode, e.filter);
  return out;
}

test('nén khối 3D: mọi khối nhỏ hơn 70% bản gốc, giữ đủ tam giác và cây node', async () => {
  await readyEncoders();
  await MeshoptDecoder.ready;
  const uses = new Map();
  const files = ['landmarks', 'specials'].flatMap((d) => fs.readdirSync(path.join(MODELS, d)).filter((f) => f.endsWith('.glb')).map((f) => `${d}/${f}`));
  for (const f of files) for (const h of new Set(listImages(read(f)).map((i) => i.hash))) uses.set(h, (uses.get(h) || 0) + 1);
  const sharedUris = new Map([...uses].filter(([, n]) => n > 1).map(([h]) => [h, `../chung/${h}.webp`]));
  for (const f of files) {
    const src = read(f);
    const { glb } = compressGlb(src, { sharedUris });
    const a = parseGlb(src);
    const b = parseGlb(glb);
    assert.ok(glb.length < src.length * 0.7, `${f}: ${glb.length} / ${src.length}`);
    assert.equal(triangles(b), triangles(a), `${f} đổi số tam giác`);
    assert.deepEqual(b.json.nodes, a.json.nodes, `${f} đổi cây node`);
    assert.deepEqual(b.json.materials.map((m) => m.name), a.json.materials.map((m) => m.name));
    const count = b.json.bufferViews.length;
    for (const acc of b.json.accessors) assert.ok(acc.bufferView < count);
    // Giải nén chỉ số đỉnh: không tam giác nào trỏ ra ngoài lưới của nó
    const idxView = b.json.accessors[b.json.meshes[0].primitives[0].indices].bufferView;
    const idx = decodeView(b, idxView);
    for (const m of b.json.meshes) for (const p of m.primitives) {
      const ia = b.json.accessors[p.indices];
      if (ia.bufferView !== idxView || ia.componentType !== 5123) continue;
      const arr = new Uint16Array(idx.buffer, ia.byteOffset || 0, ia.count);
      const max = b.json.accessors[p.attributes.POSITION].count;
      assert.ok(arr.every((i) => i < max), `${f} có chỉ số đỉnh vượt lưới`);
    }
  }
});

test('bản nhẹ: ít tam giác hơn, bỏ ảnh pháp tuyến, giữ nguyên lưới tượng người', async () => {
  await readyEncoders();
  const src = read('landmarks/nghe_an_l2.glb');
  const { glb } = compressGlb(src, { lite: true });
  const a = parseGlb(src);
  const b = parseGlb(glb);
  assert.ok(triangles(b) < triangles(a) * 0.85);
  assert.equal(triangles(b, /_TUONG_/), triangles(a, /_TUONG_/), 'Tượng Bác không được bớt tam giác');
  assert.ok(b.json.materials.every((m) => !m.normalTexture));
});

test('chọn bản nhẹ: điện thoại Android ít RAM, mạng chậm hoặc tiết kiệm dữ liệu', () => {
  const android = 'Mozilla/5.0 (Linux; Android 11; SM-A125F) Mobile';
  const iphone = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile';
  const pc = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)';
  assert.equal(prefersLiteModels({ userAgent: android, deviceMemory: 4 }, ''), true);
  assert.equal(prefersLiteModels({ userAgent: android, deviceMemory: 8 }, ''), false);
  assert.equal(prefersLiteModels({ userAgent: iphone, hardwareConcurrency: 4 }, ''), false);
  assert.equal(prefersLiteModels({ userAgent: pc, deviceMemory: 4 }, ''), false);
  assert.equal(prefersLiteModels({ userAgent: pc, connection: { effectiveType: '3g' } }, ''), true);
  assert.equal(prefersLiteModels({ userAgent: pc, connection: { saveData: true } }, ''), true);
  assert.equal(prefersLiteModels({ userAgent: android, deviceMemory: 2 }, '?ban=day'), false);
  assert.equal(prefersLiteModels({ userAgent: pc }, '?ban=nhe'), true);
});

test('ảnh vân: máy cảm ứng dùng ảnh thu nhỏ, điện thoại dùng ảnh mặt ô 2048, máy tính giữ nguyên', () => {
  const env = (coarse, width, height) => ({ matchMedia: () => ({ matches: coarse }), screen: { width, height } });
  assert.deepEqual(textureLimits(env(false, 1920, 1080), ''), { phone: false, max: Infinity });
  assert.deepEqual(textureLimits(env(true, 390, 844), ''), { phone: true, max: 1024 });
  assert.deepEqual(textureLimits(env(true, 844, 390), ''), { phone: true, max: 1024 });
  assert.deepEqual(textureLimits(env(true, 1280, 800), ''), { phone: false, max: 1024 });
  assert.deepEqual(textureLimits(env(true, 390, 844), '?ban=day'), { phone: false, max: Infinity });
});

test('Đứt mạng thì tự tải lại, tệp không tồn tại thì dừng ngay', async () => {
  const { fetchBody, withRetry } = await import('../public/app/netRetry.js');
  const nghi = [];
  const pause = async (ms) => { nghi.push(ms); };
  const ok = { ok: true, json: async () => ({ a: 1 }) };
  let lan = 0;
  const chapChon = async () => { lan++; if (lan === 1) throw new TypeError('mất mạng'); if (lan === 2) return { ok: false, status: 503 }; return ok; };
  assert.deepEqual(await fetchBody('x', 'json', { fetch: chapChon, pause }), { a: 1 });
  assert.equal(lan, 3);
  assert.deepEqual(nghi, [700, 1400]);
  lan = 0;
  await assert.rejects(fetchBody('x', 'json', { fetch: async () => { lan++; return { ok: false, status: 404 }; }, pause }), /404/);
  assert.equal(lan, 1);
  lan = 0;
  await assert.rejects(withRetry(async () => { lan++; throw new Error('hỏng'); }, { pause }), /hỏng/);
  assert.equal(lan, 4);
});
