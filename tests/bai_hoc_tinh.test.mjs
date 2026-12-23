import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const read = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const data = JSON.parse(read('data/province_lessons.json'));
const graph = JSON.parse(read('data/board_graph.json'));
const nodes = Array.isArray(graph.nodes) ? graph.nodes : Object.values(graph.nodes);
const provinceIds = new Set(nodes.filter((n) => n.type === 'province').map((n) => n.id));

describe('Bài học của tỉnh và trang tài liệu /hoc', () => {
  it('Mỗi bài đủ phần, đúng mã tỉnh, có nguồn', () => {
    const entries = Object.entries(data.provinces);
    assert.ok(entries.length >= 1);
    for (const [id, l] of entries) {
      assert.ok(provinceIds.has(id), `Mã tỉnh lạ: ${id}`);
      assert.ok(l.intro, id);
      for (const [key, min] of [['quickFacts', 5], ['geography', 3], ['timeline', 4], ['people', 1], ['textbook', 4], ['words', 3], ['sources', 3]])
        assert.ok(Array.isArray(l[key]) && l[key].length >= min, `${id}: thiếu ${key}`);
      for (const s of l.sources) assert.match(s.url, /^https:\/\//);
    }
  });

  it('Mỗi bài SGK ghi đủ lớp, môn, số bài, mức nhắc tới, tóm tắt, câu hỏi và gợi ý', () => {
    for (const [id, l] of Object.entries(data.provinces)) {
      for (const t of l.textbook) {
        assert.ok([6, 7, 8, 9].includes(t.grade) && ['history', 'geography'].includes(t.subject) && t.lesson > 0, id);
        assert.ok(['direct', 'related'].includes(t.mention), id);
        assert.ok(t.lessonTitle && t.summary && t.question && t.hint, `${id}: ${t.lessonTitle}`);
      }
    }
  });

  it('Máy chủ và gói web đều phát trang tài liệu', () => {
    assert.ok(read('src/server/index.mjs').includes("'province_lessons.json'"));
    const build = read('tools/build_gh_pages.mjs');
    assert.ok(build.includes("'province_lessons.json'") && build.includes("'public/hoc'"));
  });
});
