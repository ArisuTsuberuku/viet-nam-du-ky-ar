import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const src = readFileSync(new URL('../public/app/scene3d.js', import.meta.url), 'utf8').replace(/\r\n/g, '\n');

test('nhiều nơi cùng đợi bàn cờ thì đều được báo ngay khi bàn cờ xong', async () => {
  // Lỗi tới bản 4.11.7: phòng và xe cộ cùng đợi, nơi gọi sau chiếm chỗ nên phòng luôn đợi hết 12 giây mới tải
  const body = src.match(/\n {2}_boardFirst\(ms\) \{\n([\s\S]*?)\n {2}\}\n/)[1];
  const scene = { _boardFirst: new Function('ms', body) };
  const room = scene._boardFirst(3000), cars = scene._boardFirst(3000);
  await new Promise((r) => setTimeout(r, 10));
  scene._starterPromise = Promise.resolve();
  scene._onTerrainStart(scene._starterPromise);
  const late = scene._boardFirst(3000);
  const t0 = performance.now();
  await Promise.all([room, cars, late]);
  assert.ok(performance.now() - t0 < 500);
});
