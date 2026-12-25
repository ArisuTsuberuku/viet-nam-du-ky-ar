// Máy quay chế độ Theo dõi và POV: chuyển cảnh phải liền mạch, không xoay ngang khi nhìn xuống bàn quay.
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { OrbitRig, toOrbit, fromOrbit, decay5, blendSeconds } from '../public/app/cameraRig.js';

const DT = 1 / 60;
const v = (x, y, z) => ({ x, y, z });
const angDeg = (a, b) => (Math.acos(Math.min(1, Math.max(-1, a.x * b.x + a.y * b.y + a.z * b.z))) * 180) / Math.PI;

/** Chạy một chuỗi cảnh [giây, pos, target, opts], trả về vị trí máy và hướng nhìn từng khung. */
function run(start, shots) {
  const rig = new OrbitRig();
  rig.reset(...start);
  const frames = [];
  for (const [sec, pos, target, opts] of shots) {
    for (let i = 0; i < Math.round(sec / DT); i++) {
      rig.step(pos, target, DT, opts);
      const p = v(), t = v();
      fromOrbit(rig.out, p, t);
      const d = Math.hypot(t.x - p.x, t.y - p.y, t.z - p.z);
      frames.push({ p, t, yaw: rig.out[3], f: v((t.x - p.x) / d, (t.y - p.y) / d, (t.z - p.z) / d) });
    }
  }
  return frames;
}

function stats(fr) {
  let turn = 0, acc = 0;
  for (let i = 1; i < fr.length; i++) turn = Math.max(turn, angDeg(fr[i].f, fr[i - 1].f) / DT);
  for (let i = 2; i < fr.length; i++) {
    const a = ['x', 'y', 'z'].map((k) => (fr[i].p[k] - 2 * fr[i - 1].p[k] + fr[i - 2].p[k]) / DT / DT);
    acc = Math.max(acc, Math.hypot(...a));
  }
  return { turn, acc };
}

// Góc thật trong ván: quân ở cạnh Bắc, bàn quay, quân ở cạnh Nam
const NORTH = [v(-4, 13, -26), v(-4, 2.6, -20)];
const SOUTH = [v(6, 13, 34), v(6, 2.6, 20)];
const DRUM = [v(12.6, 19.4, -11.7), v(12.6, 1.42, -12.6)];

describe('Máy quay Theo dõi và POV', () => {
  it('quỹ đạo đổi qua đổi lại không sai lệch', () => {
    const p = v(), t = v();
    fromOrbit(toOrbit(...SOUTH), p, t);
    for (const k of ['x', 'y', 'z']) {
      assert.ok(Math.abs(p[k] - SOUTH[0][k]) < 1e-9);
      assert.ok(Math.abs(t[k] - SOUTH[1][k]) < 1e-9);
    }
  });

  it('phần lệch khi đổi cảnh bắt đầu đúng vị trí, vận tốc và dừng êm', () => {
    assert.equal(decay5(5, -2, 1, 1.5, 0), 5);
    assert.ok(Math.abs((decay5(5, -2, 1, 1.5, 1e-5) - 5) / 1e-5 + 2) < 1e-3);
    assert.ok(Math.abs(decay5(5, -2, 1, 1.5, 1.4999)) < 1e-6);
    assert.equal(decay5(5, -2, 1, 1.5, 2), 0);
  });

  it('lên bàn quay rồi về lại quân cờ: tới đúng góc, không xoay ngang, không giật', () => {
    const fr = run(NORTH, [[4, ...DRUM, { shot: 'trong', keepYaw: true }], [4, ...NORTH, { shot: 'nguoi:1' }]]);
    const yaw0 = toOrbit(...NORTH)[3];
    for (const f of fr) assert.ok(Math.abs(f.yaw - yaw0) < 0.02, 'máy không được xoay ngang khi nâng lên nhìn bàn quay');
    const { turn, acc } = stats(fr);
    assert.ok(turn < 120, `xoay tối đa ${turn.toFixed(0)}°/s`);
    assert.ok(acc < 400, `gia tốc tối đa ${acc.toFixed(0)}`);
    const end = fr.at(-1);
    assert.ok(Math.hypot(end.p.x - NORTH[0].x, end.p.y - NORTH[0].y, end.p.z - NORTH[0].z) < 0.05);
  });

  it('bị đổi cảnh giữa chừng vẫn liền mạch, xoay theo đường ngắn', () => {
    const fr = run(NORTH, [[0.5, ...SOUTH, { shot: 'nguoi:2' }], [0.4, ...DRUM, { shot: 'trong', keepYaw: true }], [3, ...SOUTH, { shot: 'nguoi:2' }]]);
    const { turn, acc } = stats(fr);
    assert.ok(turn < 260, `xoay tối đa ${turn.toFixed(0)}°/s`);
    assert.ok(acc < 900, `gia tốc tối đa ${acc.toFixed(0)}`);
    assert.ok(Math.abs(fr.at(-1).yaw - fr[0].yaw) <= Math.PI + 0.1);
  });

  it('đi xa lâu hơn đi gần, ván tua nhanh thì máy cũng nhanh theo', () => {
    assert.ok(blendSeconds(40, 2, 0.5) > blendSeconds(5, 0, 0) + 0.8);
    assert.ok(blendSeconds(40, 2, 0.5, 2) < blendSeconds(40, 2, 0.5) * 0.51);
  });
});

describe('Rút thẻ', () => {
  it('Diễn xong phải báo xong, nếu không cả ván đứng lại ở lượt rút thẻ', async () => {
    const { readFileSync } = await import('node:fs');
    const THREE = await import('../public/vendor/three/three.core.js');
    const src = readFileSync(new URL('../public/app/motion3d.js', import.meta.url), 'utf8');
    const head = src.match(/const clamp = [\s\S]*?const smooth = .*\n/)[0];
    const size = src.match(/const CARD_W = .*\n(?:const CARD_H = .*\n)?/)[0];
    const cls = src.match(/export class CardDrawRig3D \{[\s\S]*?\n\}\n/)[0].replace('export ', 'return ');
    const Rig = new Function('THREE', 'makeDeckCardTexture', `${head}${size}${cls}`)(THREE, () => null);
    for (const camera of [null, new THREE.PerspectiveCamera(45, 1.6, 0.1, 500)]) {
      camera?.position.set(0, 40, 40);
      camera?.lookAt(0, 0, 0);
      const rig = new Rig(new THREE.Scene());
      let done = 0;
      rig.play('chance', camera, { speedMult: 1, onDone: () => done++ });
      for (let i = 0; i < 180; i++) {
        rig.update(1 / 60);
        assert.ok(Number.isFinite(rig.uBend.value), 'độ cong của thẻ phải là số');
      }
      assert.equal(done, 1);
    }
  });
});

describe('Dựng công trình ở ô đất gốc', () => {
  it('đợi máy quay từ sa bàn về rồi mới dựng, và luôn dựng xong', async () => {
    const { readFileSync } = await import('node:fs');
    const src = readFileSync(new URL('../public/app/motion3d.js', import.meta.url), 'utf8');
    const spring = src.match(/export const spring01 = [\s\S]*?\n\};\n/)[0].replace('export ', '');
    const knock = src.match(/const KNOCK = .*\nconst TOP_OUT = .*\n/)[0];
    const fn = src.match(/export function stepBuild\([\s\S]*?\n\}\n/)[0].replace('export ', 'return ');
    const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
    const smooth = (x) => { const t = clamp(x, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); };
    const stepBuild = new Function('clamp', 'smooth', 'BUILD_SEC', `${spring}${knock}${fn}`)(clamp, smooth, 1.9);
    const vec = () => ({ x: 0, y: 0, z: 0, set() {}, setScalar(v) { this.x = v; } });
    const run = (delay) => {
      let t = 0; let startedAt = null;
      const a = { obj: { scale: vec(), position: vec(), rotation: vec() }, scaffold: false, t: 0, duration: 1.9, delay, targetScale: 1, onStart: () => { startedAt = t; } };
      while (t < 10 && !stepBuild(a, 1 / 60)) t += 1 / 60;
      return { startedAt, end: t, scale: a.obj.scale.x };
    };
    const now = run(0);
    const later = run(1.4);
    assert.ok(now.startedAt < 0.05 && Math.abs(now.end - 1.9) < 0.1);
    assert.ok(Math.abs(later.startedAt - 1.4) < 0.05, `bắt đầu lúc ${later.startedAt}`);
    assert.ok(Math.abs(later.end - 3.3) < 0.1 && later.scale === 1);
  });
});
