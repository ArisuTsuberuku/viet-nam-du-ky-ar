/** Ảnh mặt 56 ô là ảnh vẽ sẵn: đổi tên, giá, cụm trong board_graph.json mà quên vẽ lại thì báo ở đây. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = fs.readFileSync(path.join(ROOT, 'public/app/boardFacesLayout.js'), 'utf8');
const L = JSON.parse(src.slice(src.indexOf('{', src.indexOf('FACE_LAYOUT')), src.lastIndexOf('}') + 1));
const { nodes } = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/board_graph.json'), 'utf8'));

test('mặt ô vẽ sẵn khớp tên, giá, cụm của 56 ô', () => {
  assert.equal(nodes.length, 56);
  for (const n of nodes) {
    assert.equal(L.text[n.id], `${n.name}|${n.price || n.taxAmount || 0}|${n.cluster || n.type}`,
      `${n.id}: dữ liệu đã đổi, chạy lại scripts/board_faces (xem README ở đó)`);
    assert.ok(L.edge.tiles[n.id] || L.corner.tiles[n.id], `${n.id} chưa có mặt ô`);
  }
});

test('mỗi ô nằm gọn trong tờ ảnh, không đè ô khác, đủ tệp', () => {
  for (const [sheet, w, h] of [[L.edge, L.edge.w, L.edge.h], [L.corner, L.corner.size, L.corner.size]]) {
    const r = Object.values(sheet.tiles);
    for (const [i, [x, y]] of r.entries()) {
      assert.ok(x >= 0 && y >= 0 && x + w <= sheet.atlas && y + h <= sheet.atlas);
      for (const [x2, y2] of r.slice(i + 1)) assert.ok(Math.abs(x - x2) >= w || Math.abs(y - y2) >= h);
    }
  }
  for (const f of ['mat_o_canh', 'mat_o_canh_nhe', 'mat_o_canh_vang', 'mat_o_goc', 'mat_o_goc_nhe', 'mat_o_goc_vang']) {
    assert.ok(fs.statSync(path.join(ROOT, `public/assets/board/${f}.webp`)).size > 10_000, f);
  }
});
