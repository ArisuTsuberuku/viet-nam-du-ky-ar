// Kiểm thử bàn in và trang quét /ar (RV-025, RV-026, RV-031)
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { spec, board, tilePlacement, markerCells, boardSheet, siteUrl, missingHeroes } from '../tools/print/board_sheet.mjs';
import { cardList } from '../tools/print/cards_sheet.mjs';
import { collectCredits } from '../tools/print/credits.mjs';
import { markerCorners, estimateBoardPose, projectPoint, imageToBoard } from '../public/ar/boardPose.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MM_A1 = spec.sheets.A1.mmPerUnit;

/** Hình chữ nhật thẳng trục của một ô trên mặt bàn. */
const tileBox = (node) => {
  const p = tilePlacement(node);
  const turned = Math.abs(p.rot % 180) === 90;
  const [w, h] = turned ? [p.h, p.w] : [p.w, p.h];
  return [p.x - w / 2, p.z - h / 2, p.x + w / 2, p.z + h / 2];
};
const gap = (a, b) => Math.max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3]);

describe('Bàn in và trang quét /ar', () => {
  it('1. Đủ 56 ô có toạ độ in, nằm trọn trong bàn và cách nhau ít nhất 2 mm trên khổ A1', () => {
    assert.equal(board.nodes.length, 56);
    assert.deepEqual(missingHeroes(), []);
    const boxes = board.nodes.map((n) => [n.id, tileBox(n)]);
    const half = spec.sheets.A1.boardMm / 2 / MM_A1;
    for (const [id, b] of boxes) assert.ok(Math.max(...b.map(Math.abs)) < half, `Ô ${id} tràn ra ngoài bàn`);
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const mm = gap(boxes[i][1], boxes[j][1]) * MM_A1;
      assert.ok(mm >= spec.tile.minGapMmA1 - 0.01, `${boxes[i][0]} và ${boxes[j][0]} chỉ cách ${mm.toFixed(2)} mm`);
    }
  });

  it('2. Mốc và vùng trắng quanh mốc không đè lên ô, chồng thẻ, vòng quay hay mốc khác', () => {
    const quiet = (m) => { const h = (m.size / 2) * (1 + spec.markers.quietCells / 3); return [m.x - h, m.z - h, m.x + h, m.z + h]; };
    const box = (r) => [r.x - r.w / 2, r.z - r.h / 2, r.x + r.w / 2, r.z + r.h / 2];
    const { decks, spinner, title, insetTruongSa } = spec.court;
    const blocks = [...board.nodes.map(tileBox), ...decks.map(box), box(title), box(insetTruongSa), box({ x: spinner.x, z: spinner.z, w: spinner.r * 2, h: spinner.r * 2 })];
    const quiets = spec.markers.items.map(quiet);
    quiets.forEach((q, i) => {
      blocks.forEach((b) => assert.ok(gap(q, b) >= 0, `Mốc ${i} đè lên phần khác của bàn`));
      quiets.forEach((o, j) => i === j || assert.ok(gap(q, o) > 0, `Mốc ${i} đè mốc ${j}`));
    });
  });

  it('3. Mã mốc khác nhau ít nhất 6 bit ở mọi góc xoay, không mốc nào đối xứng', () => {
    const turn = (g) => g.map((_, r) => g.map((row, c) => g[5 - c][r]));
    const diff = (a, b) => a.flat().reduce((s, v, i) => s + (v !== b.flat()[i]), 0);
    const cells = spec.markers.items.map((m) => markerCells(m.code));
    cells.forEach((a, i) => cells.forEach((b, j) => {
      let q = b;
      for (let k = 0; k < 4; k++) { if (i !== j || k) assert.ok(diff(a, q) >= spec.markers.minHamming, `Mốc ${i} và ${j} dễ nhầm khi xoay ${k * 90}°`); q = turn(q); }
    }));
  });

  it('4. Tìm lại đúng vị trí bàn từ ảnh các mốc, kể cả khi chỉ còn 2 mốc', () => {
    const [width, height] = [1280, 720];
    const K = { f: 1090, cx: 640, cy: 360 };
    const t = 0.9; // nghiêng khoảng 52 độ
    const pose = { R: [1, 0, 0, 0, Math.cos(t), -Math.sin(t), 0, Math.sin(t), Math.cos(t)], t: [1, 0, 85] };
    const see = (ids) => spec.markers.items.filter((m) => ids.includes(m.id)).map((m) => ({ id: m.id, corners: markerCorners(m).map(([x, z]) => projectPoint(pose, K, x, z).slice(0, 2)) }));
    for (const ids of [[0, 1, 2, 3, 4, 5, 6, 7], [0, 3], [2, 5, 6]]) {
      const found = estimateBoardPose(see(ids), spec.markers.items, { width, height, focal: K.f });
      assert.ok(found, `Không tìm được bàn với mốc ${ids}`);
      for (const n of board.nodes) {
        const [x, y] = projectPoint(pose, K, n.coords.x, n.coords.z);
        const [bx, bz] = imageToBoard(found.H, x, y);
        assert.ok(Math.hypot(bx - n.coords.x, bz - n.coords.z) < 0.05, `Ô ${n.id} lệch khi chỉ thấy mốc ${ids}`);
      }
    }
    assert.equal(estimateBoardPose([], spec.markers.items, { width, height }), null);
  });

  it('5. Tờ bàn có Hoàng Sa, Trường Sa, thước 100 mm, mã bản in và không tràn chữ', () => {
    const credits = collectCredits();
    assert.deepEqual(Object.keys(spec.sheets), ['A1', 'A2', 'A3', 'A4']);
    for (const size of Object.keys(spec.sheets)) {
      const sheet = boardSheet(size, credits);
      const text = JSON.stringify(sheet).replace(/<[^>]+>/g, ' ');
      for (const word of ['HOÀNG SA', 'TRƯỜNG SA', '100 mm', spec.printVersion]) assert.ok(text.toUpperCase().includes(word.toUpperCase()), `Khổ ${size} thiếu "${word}"`);
      assert.deepEqual(sheet.issues ?? [], []);
      const { widthMm, heightMm, mmPerUnit, boardMm, boardCenterMm: [cx, cy] } = spec.sheets[size];
      assert.ok(Math.abs(boardMm / mmPerUnit - 570 / 11) < 1e-6, `Khổ ${size}: cỡ bàn không khớp tỉ lệ`);
      for (const edge of [cx, cy, widthMm - cx, heightMm - cy]) assert.ok(edge - boardMm / 2 >= 5, `Khổ ${size}: vạch cắt cách mép giấy dưới 5 mm, máy in thường sẽ mất nét`);
    }
    assert.match(siteUrl, /^https:\/\/.+\/ar\?b=B\d+$/);
  });

  it('6. Bộ thẻ đủ 108 lá, mọi mô hình trên bản in được phép dùng thương mại', () => {
    const credits = collectCredits();
    assert.ok(credits.list.length > 0 && credits.text.includes('OpenStreetMap'));
    const issues = [];
    assert.equal(cardList(credits, issues).length, 108);
    assert.deepEqual(issues, []);
  });

  it('7. Trang chủ có lối vào trang quét và gói web có đủ tệp của trang đó', () => {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'vndk-ar-'));
    try {
      execFileSync(process.execPath, ['tools/build_gh_pages.mjs', '--out', tmp], { cwd: ROOT, stdio: 'pipe' });
      const href = /id="link-ar"[^>]*href="([^"]+)"/.exec(fs.readFileSync(path.join(tmp, 'index.html'), 'utf8'))?.[1];
      assert.ok(href && fs.existsSync(path.join(tmp, href)), 'Trang chủ thiếu lối vào trang quét');
      for (const f of ['data/ar_board_spec.json', 'data/characters.json', 'art/preset.json', 'app/wheelRig3d.js', 'app/dialColors.js', 'app/characters3d.js', 'app/modelLoader.js', 'app/deviceTier.js', 'app/netRetry.js', ...fs.readdirSync(path.join(ROOT, 'public/ar'), { recursive: true }).map((x) => path.join('ar', x))]) {
        assert.ok(fs.existsSync(path.join(tmp, f)), `Gói web thiếu ${f}`);
      }
    } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
  });

  it('8. Trang /ar xử lí hình camera ngay trên máy, không gửi đi đâu', () => {
    const src = ['main.js', 'boardScene.js', 'markerWorker.js', 'boardPose.js', 'drum.js', 'players.js', 'index.html'].map((f) => fs.readFileSync(path.join(ROOT, 'public/ar', f), 'utf8')).join('\n');
    assert.equal(/sendBeacon|XMLHttpRequest|WebSocket|method:\s*['"]POST|MediaRecorder|toDataURL|toBlob/.test(src), false);
    // Mỗi công tắc trong bảng Cài đặt phải có mặc định trong mã, và ngược lại
    const inPage = [...src.matchAll(/data-set="(\w+)"/g)].map((m) => m[1]).sort();
    const inCode = [...src.match(/const setting = \{([^}]+)\}/)[1].matchAll(/(\w+):/g)].map((m) => m[1]).sort();
    assert.deepEqual(inPage, inCode);
    assert.equal(/src=["']https?:|from\s+["']https?:|importScripts\(["']https?:/.test(src), false);
  });

  it('9. Chơi cả ván trên bàn in: có nút ở sảnh và Cài đặt, hình camera không rời máy, luật vẫn của ván online', () => {
    const read = (f) => fs.readFileSync(path.join(ROOT, 'public', f), 'utf8');
    const page = read('index.html');
    for (const id of ['btn-ar-lobby', 'btn-ar']) assert.ok(page.includes(`id="${id}"`), `Thiếu nút ${id}`);
    const src = ['ar/tracker.js', 'app/arMode.js', 'app/arUi.js'].map(read).join('\n');
    assert.equal(/sendBeacon|XMLHttpRequest|WebSocket|method:\s*['"]POST|MediaRecorder|toDataURL|toBlob|netClient|sendAction/.test(src), false);
    // Mỗi công tắc phải thật sự điều khiển một thứ trong cảnh
    const keys = [...src.match(/AR_SWITCHES = \[([\s\S]+?)\n\];/)[1].matchAll(/\['(\w+)'/g)].map((m) => m[1]);
    assert.ok(keys.length >= 8);
    for (const key of keys) assert.ok(src.includes(`!on.${key}`), `Công tắc ${key} chưa có tác dụng`);
    // Trang quét dẫn tới ván đầy đủ và sảnh hiểu địa chỉ đó
    assert.ok(read('ar/index.html').includes('index.html?ban-in=1') && src.includes("has('ban-in')"));
  });
});
