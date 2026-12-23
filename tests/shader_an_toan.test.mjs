/**
 * Chặn lỗi trắng màn hình (RV-053): một điểm ảnh NaN bị quầng sáng nhân thành mảng che cả bàn chơi.
 * Nguồn hay gặp nhất là pow() của số âm khi biến nội suy vượt ra ngoài mép tam giác (khử răng cưa 4x).
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const APP = path.join(ROOT, 'public/app');
const read = (f) => fs.readFileSync(path.join(APP, f), 'utf8');

/** Lấy đối số thứ nhất của mỗi lời gọi pow( trong shader (bỏ qua Math.pow). */
function powBases(src) {
  const out = [];
  for (const m of src.matchAll(/(^|[^.\w])pow\s*\(/g)) {
    let i = m.index + m[0].length, depth = 0, s = '';
    for (; i < src.length; i++) {
      const c = src[i];
      if (depth === 0 && (c === ',' || c === ')')) break;
      if (c === '(') depth++;
      if (c === ')') depth--;
      s += c;
    }
    out.push(s.trim());
  }
  return out;
}

test('pow() trong shader chỉ nhận cơ số chắc chắn không âm', () => {
  // Tên đã kẹp về [0, 1] hoặc là màu lấy từ ảnh
  const SAFE = [/^clamp\(/, /^max\(/, /^abs\(/, /^1\.\s*-\s*clamp\(/, /^vf$/, /^c$/, /^disc\.rgb$/];
  let seen = 0;
  for (const f of fs.readdirSync(APP).filter((x) => x.endsWith('.js'))) {
    for (const base of powBases(read(f))) {
      seen++;
      assert.ok(SAFE.some((r) => r.test(base)), `${f}: pow(${base}, …) có thể nhận số âm và sinh NaN`);
    }
  }
  assert.ok(seen >= 3, 'phải đọc được các lời gọi pow trong shader');
  assert.match(read('terrain3d.js'), /float vf = clamp\(vF, 0\., 1\.\)/);
});

test('khâu hậu kỳ luôn có lưới chặn điểm ảnh hỏng', () => {
  const s = read('scene3d.js');
  assert.match(s, /guardBloom\(this\.bloomPass\)/);
  assert.match(s, /guardOutput\(this\.outputPass\)/);
});

test('lưới chặn khớp với shader của bản three đang dùng', async () => {
  const dir = path.join(ROOT, 'public/vendor/three/addons/shaders');
  const hp = fs.readFileSync(path.join(dir, 'LuminosityHighPassShader.js'), 'utf8');
  const out = fs.readFileSync(path.join(dir, 'OutputShader.js'), 'utf8');
  assert.ok(hp.includes('vec4 texel = texture2D( tDiffuse, vUv );'));
  assert.ok(out.includes('gl_FragColor = texture2D( tDiffuse, vUv );'));
  assert.ok(hp.includes('void main() {') && out.includes('void main() {'));
});
