import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { AudioBank, SAMPLE_MAP } from '../public/app/audioBank.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIR = path.join(ROOT, 'public/assets/audio');
const cfg = JSON.parse(fs.readFileSync(path.join(DIR, 'am_thanh.json'), 'utf8'));
const seconds = (f) => (fs.statSync(path.join(DIR, `${f}.mp3`)).size * 8) / 80000;

test('mọi tiếng trong SAMPLE_MAP có trong am_thanh.json và nằm trong tệp mp3', () => {
  const len = seconds('hieu_ung');
  for (const [name, [at, dur]] of Object.entries(cfg.sfx)) assert.ok(at > cfg.mark && dur > 0 && at + dur <= len + 0.2, name);
  const args = { playHop: [0, 6, 13], playPopup: [1, 2, 3], playCoin: [true, false], playVehicleStart: ['tau', 'thuyen', 'oto', 'bo'] };
  for (const [fn, map] of Object.entries(SAMPLE_MAP)) {
    for (const a of args[fn] || [undefined]) {
      const hit = map(a);
      if (hit) assert.ok(cfg.sfx[hit[0]], `${fn}(${a}) → ${hit[0]}`);
    }
  }
});

test('mỗi hàm trong SAMPLE_MAP có tiếng thay thế trong SoundFX', () => {
  const s = fs.readFileSync(path.join(ROOT, 'public/app/animPresets.js'), 'utf8');
  for (const fn of Object.keys(SAMPLE_MAP)) assert.match(s, new RegExp(`\\n  ${fn}\\(`), fn);
});

test('nhạc nền đủ dài để lặp và cả ba tệp dưới 650 KB', () => {
  for (const [name, m] of Object.entries(cfg.music)) assert.ok(seconds(name) >= m.loop + m.lead * 1.5, name);
  for (const f of ['nhac_ngay', 'nhac_dem', 'hieu_ung']) assert.ok(fs.statSync(path.join(DIR, `${f}.mp3`)).size < 650 * 1024, f);
});

test('chưa tải xong thì play trả về false để dùng tiếng thay thế, tắt tiếng thì không phát', () => {
  const b = new AudioBank();
  assert.equal(b.play('xay'), false);
  b.cfg = cfg;
  b.sfx = {};
  b.enabled = false;
  assert.equal(b.play('xay'), true);
});
