/** Thẻ đất tự luân phiên công trình cấp 1, 2, 3 và nhường quyền ngay khi người chơi tự chọn. */
import test from 'node:test';
import assert from 'node:assert/strict';
import { StageTour, DWELL_MS } from '../public/app/stageTour.js';

function setup() {
  const seen = [];
  const env = { seen, status: 'run', timer: null, delay: 0 };
  env.tour = new StageTour({
    show: async (s) => { seen.push(s); },
    preload: async () => null,
    status: () => env.status,
    setTimer: (f, ms) => { env.timer = f; env.delay = ms; return f; },
    clearTimer: () => { env.timer = null; }
  });
  env.tick = async () => { const f = env.timer; env.timer = null; await f?.(); };
  return env;
}

test('Tự đi hết ba cấp rồi quay vòng', async () => {
  const e = setup();
  await e.tour.open(3);
  assert.equal(e.delay, DWELL_MS);
  for (let i = 0; i < 4; i++) await e.tick();
  assert.deepEqual(e.seen, [1, 2, 3, 1, 2]);
});

test('Mỗi lần mở thẻ bắt đầu từ một cấp khác', async () => {
  const e = setup();
  for (let i = 0; i < 4; i++) await e.tour.open(3);
  assert.deepEqual(e.seen, [1, 2, 3, 1]);
});

test('Người chơi tự chọn thì dừng, kể cả khi lượt chuyển đang chờ', async () => {
  const e = setup();
  await e.tour.open(3);
  const pending = e.timer;
  e.tour.stop();
  await pending();
  e.tour.resume();
  assert.deepEqual(e.seen, [1]);
  assert.equal(e.timer, null);
});

test('Bị che thì đợi, đóng thẻ thì nghỉ và mở lại thì đi tiếp', async () => {
  const e = setup();
  await e.tour.open(3);
  e.status = 'wait';
  await e.tick();
  assert.ok(e.timer);
  e.status = 'closed';
  await e.tick();
  assert.equal(e.timer, null);
  assert.deepEqual(e.seen, [1]);
  e.status = 'run';
  e.tour.resume();
  await e.tick();
  assert.deepEqual(e.seen, [1, 2]);
});

test('Ô không có cấp, hoặc máy đặt giảm chuyển động, thì không tự chuyển', async () => {
  const e = setup();
  await e.tour.open(0);
  assert.equal(e.timer, null);
  await e.tour.open(3, { auto: false });
  assert.equal(e.timer, null);
  assert.deepEqual(e.seen, [0, 1]);
});
