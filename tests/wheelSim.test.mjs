import test from 'node:test';
import assert from 'node:assert/strict';
import { WHEEL, findSpin, simulateSpin, rotorAngle } from '../public/app/wheelSim.js';

function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

test('bàn quay: bi vật lí dừng đúng ô máy chủ báo, cho cả 14 ô', () => {
  const random = seeded(20261223);
  for (let slot = 0; slot < WHEEL.SLOTS; slot++) {
    const spin = findSpin(slot, random() * Math.PI * 2, { random });
    assert.ok(spin, `ô ${slot} phải tìm được quỹ đạo`);
    assert.equal(spin.slot, slot);
    assert.ok(spin.tEnd > 2.3 && spin.tEnd < 4.3);
    // điểm cuối của quỹ đạo nằm trong hốc, trên đáy, giữa hai vách
    const n = spin.samples.length;
    const [x, y, z] = spin.samples.slice(n - 3);
    const r = Math.hypot(x, z);
    assert.ok(r > WHEEL.FRET.r0 && r < WHEEL.FRET.r1 && y < WHEEL.FRET.top);
    const phi = Math.atan2(x, -z) + rotorAngle(spin.sp, spin.tEnd);
    const step = (Math.PI * 2) / WHEEL.SLOTS;
    const d = Math.atan2(Math.sin(phi - slot * step), Math.cos(phi - slot * step));
    assert.ok(Math.abs(d) < step / 2);
  }
});

test('bàn quay: bi không bao giờ xuyên lòng chảo và cùng tham số cho cùng quỹ đạo', () => {
  const p = { rot0: 1.2, dW: 6.4, tau: 2.1, az0: 0.7, v0: 61, seed: 77 };
  const a = simulateSpin(p);
  const b = simulateSpin(p);
  assert.ok(a && b);
  assert.deepEqual(a.samples, b.samples);
  for (let i = 0; i < a.samples.length; i += 3) {
    const r = Math.hypot(a.samples[i], a.samples[i + 2]);
    assert.ok(r < 4.45 && a.samples[i + 1] > 0.9 && a.samples[i + 1] < 3);
  }
});
