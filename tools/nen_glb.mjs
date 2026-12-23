/**
 * Nén mô hình .glb cho gói web: xếp lại lưới + nén Meshopt (KHR_meshopt_compression), tách ảnh vân
 * dùng chung ra ngoài để trình duyệt chỉ tải một lần, và tạo bản nhẹ cho máy yếu.
 *
 * Tệp gốc trong public/models/ KHÔNG bị sửa: Blender, script chụp thẻ và bộ kiểm toán vẫn đọc bản gốc.
 * tools/build_gh_pages.mjs gọi các hàm ở đây lúc đóng gói, nên khối mới dựng lại tự được nén.
 */
import crypto from 'node:crypto';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';

const EXT = 'KHR_meshopt_compression';
const COMP = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const ITEMS = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const NORM = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };

/** Số bit cần để bước lưới không thô hơn `step` với giá trị lớn nhất trong mảng. */
function bitsFor(array, step) {
  let max = step;
  for (const x of array) if (Math.abs(x) > max) max = Math.abs(x);
  return Math.min(24, Math.max(8, Math.ceil(Math.log2(max / step)) + 2));
}

const STATUE_MATERIAL = /_TUONG_|STATUE_PHU_THO_L2$|_PHAT$/;

export const hash8 = (buf) => crypto.createHash('sha256').update(buf).digest('hex').slice(0, 8);

export async function readyEncoders() {
  await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
}

export function parseGlb(buf) {
  if (buf.readUInt32LE(0) !== 0x46546c67) throw new Error('Không phải tệp .glb');
  const jsonLen = buf.readUInt32LE(12);
  const json = JSON.parse(buf.subarray(20, 20 + jsonLen).toString('utf8'));
  const bin = buf.subarray(20 + jsonLen + 8);
  return { json, bin };
}

/** Các ảnh nằm trong một tệp .glb (để đếm ảnh nào dùng chung giữa nhiều khối). */
export function listImages(buf) {
  const { json, bin } = parseGlb(buf);
  return (json.images || []).filter((im) => im.bufferView !== undefined).map((im) => {
    const v = json.bufferViews[im.bufferView];
    const data = bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
    return { name: im.name || 'anh', hash: hash8(data), data };
  });
}

function readAccessor({ json, bin }, idx) {
  const a = json.accessors[idx];
  const v = json.bufferViews[a.bufferView];
  if (a.sparse || v.extensions) throw new Error('Tệp nguồn phải là .glb chưa nén');
  const Arr = COMP[a.componentType];
  const n = ITEMS[a.type];
  const size = Arr.BYTES_PER_ELEMENT;
  const stride = v.byteStride || size * n;
  const start = (v.byteOffset || 0) + (a.byteOffset || 0);
  const out = new Arr(a.count * n);
  const dv = new DataView(bin.buffer, bin.byteOffset, bin.byteLength);
  const get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
  for (let i = 0; i < a.count; i++) for (let k = 0; k < n; k++) out[i * n + k] = dv[get](start + i * stride + k * size, true);
  return { array: out, items: n, componentType: a.componentType, normalized: !!a.normalized, type: a.type, count: a.count };
}

function toFloat(attr) {
  if (attr.componentType === 5126) return attr.array;
  const d = attr.normalized ? NORM[attr.componentType] : 1;
  return Float32Array.from(attr.array, (x) => x / d);
}

function remapAttr(attr, remap, unique) {
  const out = new attr.array.constructor(unique * attr.items);
  for (let i = 0; i < remap.length; i++) {
    const j = remap[i];
    if (j === 0xffffffff) continue;
    for (let k = 0; k < attr.items; k++) out[j * attr.items + k] = attr.array[i * attr.items + k];
  }
  return { ...attr, array: out, count: unique };
}

/** Bỏ đỉnh trùng khít mọi thuộc tính. */
function weld(prim) {
  const names = Object.keys(prim.attrs);
  const seen = new Map();
  const n = prim.attrs.POSITION.count;
  const remap = new Uint32Array(n);
  let next = 0;
  for (let i = 0; i < n; i++) {
    let key = '';
    for (const nm of names) {
      const a = prim.attrs[nm];
      for (let k = 0; k < a.items; k++) key += `${a.array[i * a.items + k]},`;
    }
    let j = seen.get(key);
    if (j === undefined) { j = next++; seen.set(key, j); }
    remap[i] = j;
  }
  if (next === n) return prim;
  const attrs = {};
  for (const nm of names) attrs[nm] = remapAttr(prim.attrs[nm], remap, next);
  return { ...prim, attrs, indices: prim.indices.map((x) => remap[x]) };
}

function simplify(prim, ratio, error) {
  const target = Math.max(12, Math.floor((prim.indices.length / 3) * ratio) * 3);
  if (prim.indices.length <= 90) return prim;
  const pos = toFloat(prim.attrs.POSITION);
  const extra = [['NORMAL', 0.35], ['TEXCOORD_0', 0.15], ['COLOR_0', 0.5]].filter(([nm]) => prim.attrs[nm]);
  const width = extra.reduce((s, [nm]) => s + prim.attrs[nm].items, 0);
  const count = prim.attrs.POSITION.count;
  const mix = new Float32Array(count * width);
  const weights = [];
  let off = 0;
  for (const [nm, w] of extra) {
    const a = prim.attrs[nm];
    const f = toFloat(a);
    for (let k = 0; k < a.items; k++) weights.push(w);
    for (let i = 0; i < count; i++) for (let k = 0; k < a.items; k++) mix[i * width + off + k] = f[i * a.items + k];
    off += a.items;
  }
  const [idx] = MeshoptSimplifier.simplifyWithAttributes(prim.indices, pos, 3, mix, width, weights, null, target, error, []);
  return idx.length >= 3 ? { ...prim, indices: idx } : prim;
}

function reorder(prim) {
  const [remap, unique] = MeshoptEncoder.reorderMesh(prim.indices, true, true);
  const attrs = {};
  for (const nm of Object.keys(prim.attrs)) attrs[nm] = remapAttr(prim.attrs[nm], remap, unique);
  return { ...prim, attrs };
}

/** Chuyển một thuộc tính thành luồng byte + cách mã hoá của Meshopt. */
function encodeAttr(name, attr, { posStep, normalBits }) {
  const { count, items, array } = attr;
  if (name === 'NORMAL') {
    // Pháp tuyến: 2 thành phần bát diện; độ dài luôn bằng 1 nên không sinh NaN làm đen khung hình
    const wide = normalBits > 8;
    const f = toFloat(attr);
    const src = new Float32Array(count * 4);
    for (let i = 0; i < count; i++) {
      const x = f[i * 3], y = f[i * 3 + 1], z = f[i * 3 + 2];
      const l = Math.hypot(x, y, z);
      if (l < 1e-6) src[i * 4 + 1] = 1;
      else { src[i * 4] = x / l; src[i * 4 + 1] = y / l; src[i * 4 + 2] = z / l; }
      src[i * 4 + 3] = 0;
    }
    return { key: 'N', bytes: MeshoptEncoder.encodeFilterOct(src, count, wide ? 8 : 4, normalBits), stride: wide ? 8 : 4, filter: 'OCTAHEDRAL', componentType: wide ? 5122 : 5120, normalized: true, type: 'VEC3' };
  }
  if (attr.componentType === 5126) {
    const stride = items * 4;
    const bits = bitsFor(array, name === 'POSITION' ? posStep : 1 / 16384);
    return { key: `F${items}${name[0]}`, bytes: MeshoptEncoder.encodeFilterExp(array, count, stride, bits, 'SharedComponent'), stride, filter: 'EXPONENTIAL', componentType: 5126, normalized: false, type: attr.type };
  }
  // Số nguyên: giữ nguyên giá trị, chỉ đệm cho tròn 4 byte
  const size = array.BYTES_PER_ELEMENT;
  const stride = Math.ceil((items * size) / 4) * 4;
  const per = stride / size;
  const padded = new array.constructor(count * per);
  for (let i = 0; i < count; i++) for (let k = 0; k < items; k++) padded[i * per + k] = array[i * items + k];
  return { key: `I${attr.componentType}${items}${name}`, bytes: new Uint8Array(padded.buffer), stride, componentType: attr.componentType, normalized: attr.normalized, type: attr.type };
}

/**
 * @param {Buffer} buf  tệp .glb gốc
 * @param {object} opt
 * @param {Map<string,string>} [opt.sharedUris]  mã ảnh -> đường dẫn tương đối của ảnh dùng chung
 * @param {boolean} [opt.lite]  bản nhẹ: giảm lưới và bỏ ảnh pháp tuyến
 * @param {number} [opt.posStep]  bước lưới toạ độ khi nguồn là số thực (đơn vị của mô hình)
 * @param {number} [opt.normalBits]  8 cho khối nhỏ, 12 cho mặt bàn và phòng (mặt bóng lớn dễ lộ bậc)
 */
export function compressGlb(buf, { sharedUris = new Map(), lite = false, ratio = 0.4, error = 0.01, posStep = 1 / 8192, normalBits = 8 } = {}) {
  const src = parseGlb(buf);
  const json = structuredClone(src.json);
  if (json.animations || json.skins) throw new Error('Chưa hỗ trợ nén mô hình có hoạt ảnh hoặc xương');

  if (lite) for (const m of json.materials || []) { delete m.normalTexture; delete m.occlusionTexture; }

  // 1. Lưới: gộp mọi primitive vào chung một luồng cho mỗi loại thuộc tính (ít JSON, nén tốt hơn)
  const streams = new Map();
  const accessors = [];
  const indexParts = { 5123: [], 5125: [] };
  const indexCount = { 5123: 0, 5125: 0 };
  const stats = { tris: 0, trisBefore: 0 };
  const done = new Map();
  for (const mesh of json.meshes || []) {
    for (const p of mesh.primitives) {
      if ((p.mode ?? 4) !== 4 || p.targets) throw new Error('Chỉ nén lưới tam giác không biến hình');
      const mat = json.materials?.[p.material];
      const usesTex = mat && /"(baseColorTexture|normalTexture|emissiveTexture|metallicRoughnessTexture|occlusionTexture)"/.test(JSON.stringify(mat));
      const key = JSON.stringify([p.attributes, p.indices, usesTex, p.material]);
      if (!done.has(key)) {
        const attrs = {};
        for (const [nm, ai] of Object.entries(p.attributes)) attrs[nm] = readAccessor(src, ai);
        if (lite && !usesTex) delete attrs.TEXCOORD_0;
        const n = attrs.POSITION.count;
        const indices = p.indices === undefined ? Uint32Array.from({ length: n }, (_, i) => i) : Uint32Array.from(readAccessor(src, p.indices).array);
        stats.trisBefore += indices.length / 3;
        let prim = weld({ attrs, indices });
        // Tượng người giữ nguyên lưới cả ở bản nhẹ: bớt tam giác làm sai nét mặt
        if (lite && !STATUE_MATERIAL.test(mat?.name || '')) prim = simplify(prim, ratio, error);
        prim = reorder(prim);
        const count = prim.attrs.POSITION.count;
        const newAttrs = {};
        for (const [nm, a] of Object.entries(prim.attrs)) {
          const e = encodeAttr(nm, a, { posStep, normalBits });
          if (!streams.has(e.key)) streams.set(e.key, { ...e, parts: [], count: 0 });
          const st = streams.get(e.key);
          const acc = { bufferView: e.key, componentType: e.componentType, count, type: e.type };
          if (st.count) acc.byteOffset = st.count * st.stride;
          if (e.normalized) acc.normalized = true;
          if (nm === 'POSITION') {
            const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
            for (let i = 0; i < count * 3; i++) { min[i % 3] = Math.min(min[i % 3], a.array[i]); max[i % 3] = Math.max(max[i % 3], a.array[i]); }
            acc.min = min; acc.max = max;
          }
          st.parts.push(e.bytes);
          st.count += count;
          newAttrs[nm] = accessors.push(acc) - 1;
        }
        const ct = count > 65535 ? 5125 : 5123;
        const acc = { bufferView: `X${ct}`, componentType: ct, count: prim.indices.length, type: 'SCALAR' };
        if (indexCount[ct]) acc.byteOffset = indexCount[ct] * (ct === 5123 ? 2 : 4);
        indexParts[ct].push(prim.indices);
        indexCount[ct] += prim.indices.length;
        stats.tris += prim.indices.length / 3;
        done.set(key, { attributes: newAttrs, indices: accessors.push(acc) - 1 });
      }
      Object.assign(p, done.get(key));
    }
  }

  // 2. Ảnh: chỉ giữ ảnh còn được vật liệu dùng; ảnh dùng chung thì trỏ ra tệp ngoài
  const usedTex = new Set();
  const walk = (o, fn) => { if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) { if (/Texture$/.test(k) && v?.index !== undefined) fn(v); walk(v, fn); } };
  walk(json.materials, (t) => usedTex.add(t.index));
  const texMap = new Map([...usedTex].sort((a, b) => a - b).map((i, j) => [i, j]));
  walk(json.materials, (t) => { t.index = texMap.get(t.index); });
  const oldTex = json.textures || [];
  json.textures = [...texMap.keys()].map((i) => oldTex[i]);
  const imgMap = new Map();
  const imgRef = (i) => { if (!imgMap.has(i)) imgMap.set(i, imgMap.size); return imgMap.get(i); };
  for (const t of json.textures) {
    if (t.source !== undefined) t.source = imgRef(t.source);
    for (const e of Object.values(t.extensions || {})) if (e.source !== undefined) e.source = imgRef(e.source);
  }

  const chunks = [];
  let offset = 0;
  const push = (bytes) => {
    const at = offset;
    chunks.push(bytes);
    offset += bytes.length;
    const pad = (4 - (offset % 4)) % 4;
    if (pad) { chunks.push(new Uint8Array(pad)); offset += pad; }
    return at;
  };
  const views = [];
  const viewIdx = new Map();
  let virtual = 0;
  const addCompressed = (key, bytes, count, stride, mode, filter) => {
    const enc = MeshoptEncoder.encodeGltfBuffer(bytes, count, stride, mode, 1);
    const at = push(enc);
    const view = { buffer: 1, byteOffset: virtual, byteLength: count * stride };
    const ext = { buffer: 0, byteOffset: at, byteLength: enc.length, byteStride: stride, count, mode };
    if (filter) ext.filter = filter;
    if (mode === 'ATTRIBUTES') view.byteStride = stride;
    view.extensions = { [EXT]: ext };
    virtual += Math.ceil((count * stride) / 4) * 4;
    viewIdx.set(key, views.push(view) - 1);
  };
  for (const [key, st] of streams) addCompressed(key, Buffer.concat(st.parts), st.count, st.stride, 'ATTRIBUTES', st.filter);
  for (const ct of [5123, 5125]) {
    if (!indexCount[ct]) continue;
    const Arr = COMP[ct];
    const all = new Arr(indexCount[ct]);
    let o = 0;
    for (const part of indexParts[ct]) { all.set(part, o); o += part.length; }
    addCompressed(`X${ct}`, new Uint8Array(all.buffer), all.length, Arr.BYTES_PER_ELEMENT, 'TRIANGLES');
  }
  for (const a of accessors) a.bufferView = viewIdx.get(a.bufferView);

  const oldImages = json.images || [];
  json.images = [...imgMap.keys()].map((i) => {
    const im = oldImages[i];
    if (im.bufferView === undefined) return im;
    const v = src.json.bufferViews[im.bufferView];
    const data = src.bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
    const uri = sharedUris.get(hash8(data));
    if (uri) return { uri, name: im.name };
    return { bufferView: views.push({ buffer: 0, byteOffset: push(data), byteLength: data.length }) - 1, mimeType: im.mimeType, name: im.name };
  });

  json.accessors = accessors;
  json.bufferViews = views;
  json.buffers = [{ byteLength: offset }, { byteLength: virtual, extensions: { [EXT]: { fallback: true } } }];
  for (const k of ['images', 'textures', 'samplers']) if (!json[k]?.length) delete json[k];
  const addExt = (field, name) => { json[field] = [...new Set([...(json[field] || []), name])]; };
  for (const f of ['extensionsUsed', 'extensionsRequired']) { addExt(f, EXT); addExt(f, 'KHR_mesh_quantization'); }
  delete json.asset.generator;

  const jsonBuf = Buffer.from(JSON.stringify(json));
  const jsonPad = Buffer.concat([jsonBuf, Buffer.alloc((4 - (jsonBuf.length % 4)) % 4, 0x20)]);
  const binBuf = Buffer.concat(chunks);
  const head = Buffer.alloc(20);
  head.writeUInt32LE(0x46546c67, 0);
  head.writeUInt32LE(2, 4);
  head.writeUInt32LE(20 + jsonPad.length + 8 + binBuf.length, 8);
  head.writeUInt32LE(jsonPad.length, 12);
  head.writeUInt32LE(0x4e4f534a, 16);
  const bh = Buffer.alloc(8);
  bh.writeUInt32LE(binBuf.length, 0);
  bh.writeUInt32LE(0x004e4942, 4);
  return { glb: Buffer.concat([head, jsonPad, bh, binBuf]), stats };
}
