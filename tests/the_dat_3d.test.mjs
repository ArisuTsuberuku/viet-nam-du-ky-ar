/** Khung xem 3D trên thẻ đất: mọi công trình bấm được ở cột trái đều phải có khối 3D và hình dự phòng. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const json = (f) => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const { nodes } = json('data/board_graph.json');
const manifest = json('data/landmark_models_manifest.json');
const hasModel = (entry) => entry && fs.existsSync(path.join(ROOT, 'public', entry.url));

test('Ba công trình của mỗi tỉnh có khối 3D và hình nhỏ dự phòng', () => {
  const provinces = nodes.filter((n) => n.type === 'province');
  assert.equal(provinces.length, 34);
  for (const n of provinces) {
    assert.deepEqual(n.stages.map((s) => s.stage), [1, 2, 3], n.id);
    for (const s of n.stages) {
      assert.ok(hasModel(manifest.landmarks[s.modelKey]), `thiếu khối ${s.modelKey}`);
      assert.ok(fs.existsSync(path.join(ROOT, `public/assets/landmark_thumbs/${s.modelKey}.webp`)), `thiếu hình ${s.modelKey}`);
    }
  }
});

test('Ô không phải tỉnh cũng có khối 3D để xoay trên thẻ', () => {
  for (const n of nodes.filter((x) => x.type !== 'province')) assert.ok(hasModel(manifest.specials[n.id]), `thiếu khối ${n.id}`);
});
