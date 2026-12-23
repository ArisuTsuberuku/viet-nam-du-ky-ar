/**
 * Dựng ngân hàng câu hỏi Lịch sử – Địa lí từ các tệp chữ dễ sửa trong tools/quiz_bank/.
 * Chạy: node scripts/build_quiz_bank.mjs  →  data/quiz_bank.json
 * Tệp nguồn dùng dấu | để ngăn cột; quy ước cột ghi ở đầu từng tệp.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SOURCE_DIR = path.join(ROOT, 'tools', 'quiz_bank');
const OUTPUT_FILE = path.join(ROOT, 'data', 'quiz_bank.json');

const readJson = (file) => JSON.parse(fs.readFileSync(path.join(ROOT, 'data', file), 'utf8'));
const readLines = (file) => fs.readFileSync(path.join(SOURCE_DIR, file), 'utf8')
  .split(/\r?\n/).filter((line) => line.trim() && !line.startsWith('#'));

/* Bộ sinh ngẫu nhiên có hạt giống cố định để mỗi lần dựng cho cùng một kết quả. */
let seed = 2026;
function random() {
  seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
function shuffle(list) {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

function fail(message, row) {
  throw new Error(`[quiz_bank] ${message}: ${Array.isArray(row) ? row.join('|').slice(0, 160) : row}`);
}

/* Rải đều vị trí đáp án A, B, C, D: mỗi lượt bốn câu dùng đủ bốn vị trí. */
let answerSlots = [];
function placeAnswer(correct, wrong) {
  if (new Set([correct, ...wrong]).size !== 4) fail('Cần 4 phương án khác nhau', [correct, ...wrong]);
  if (!answerSlots.length) answerSlots = shuffle([0, 1, 2, 3]);
  const answerIndex = answerSlots.pop();
  const options = shuffle(wrong);
  options.splice(answerIndex, 0, correct);
  return { options, answerIndex };
}

function permutations(list) {
  if (list.length < 2) return [list];
  return list.flatMap((item, i) => permutations([...list.slice(0, i), ...list.slice(i + 1)]).map((rest) => [item, ...rest]));
}

const formatNumber = (value, isYear = false) => {
  const text = String(Number(value.toFixed(2))).split('.');
  // Riêng năm (1998) viết liền; các số khác tách nhóm ba chữ số.
  if (!isYear) text[0] = text[0].replace(/\B(?=(\d{3})+$)/g, '.');
  return text.join(',');
};

/* Phương án nhiễu của câu số lấy từ lỗi hay gặp: nhầm một bậc đổi đơn vị, quên nhân đôi, tính lệch chục. */
function numericDistractors(value, unit) {
  const isDuration = ['năm', 'tuổi', 'thế kỉ', ''].includes(unit);
  const pool = isDuration
    ? [value + 10, value - 10, value + 20, value + 5, value - 1]
    : [value * 10, value / 10, value * 2, value / 2, value * 1.5];
  if (unit === '°C') pool.splice(0, pool.length, 38.8, 33.2, 24.2);
  if (unit === '%') pool.splice(0, pool.length, 1.7, 7, 27);
  if (unit === 'lần' || unit === 'giờ') pool.splice(0, pool.length, value * 2, value + 1, value - 1 || value + 2, value + 0.5);
  if (unit === 'năm' && value < 13) pool.splice(0, pool.length, value + 10, value + 2, value - 2);
  if (unit === 'năm' && value > 300) pool.splice(0, pool.length, value + 100, value - 100, value + 200);
  if (unit === 'thế kỉ') pool.splice(0, pool.length, 8, 10, 120);
  const usable = [...new Set(pool.filter((n) => n > 0 && n !== value).map((n) => formatNumber(n, unit === '')))];
  return shuffle(usable.slice(0, 4)).slice(0, 3);
}

const SUBJECTS = { S: 'history', D: 'geography' };
const TYPES = { C: 'choice', T: 'true_false', G: 'riddle', X: 'order', N: 'match', S: 'number' };

/* Nhãn ghi sau dấu +: câu rèn kĩ năng, câu tích hợp hoặc hiểu biết địa phương, không bám một bài cụ thể. */
const SKILLS = { doc: 'reading_sources', gdcd: 'integrated_civics', dp: 'local_knowledge' };
const sgk = JSON.parse(fs.readFileSync(path.join(SOURCE_DIR, 'sgk_lessons.json'), 'utf8'));

/* Mã "7S11.13+doc": lớp 7, môn Sử, bài 11 và 13 trong sách, nhãn đọc tư liệu. */
function baseFields(starText, code) {
  const star = Number(starText);
  const match = /^([6-9])([SD])(\d+(?:\.\d+)*)?(?:\+(\w+))?$/.exec(code || '');
  if (![1, 2, 3].includes(star) || !match) fail('Sai sao/lớp/môn/bài', [starText, code]);
  const [, grade, subjectCode, lessonText, skillCode] = match;
  const lessonNumbers = lessonText ? lessonText.split('.') : [];
  const titles = sgk.lessons[grade + subjectCode];
  if (lessonNumbers.some((number) => !titles[number])) fail('Bài không có trong mục lục sách', [starText, code]);
  if (skillCode && !SKILLS[skillCode]) fail('Nhãn kĩ năng lạ', [starText, code]);
  if (!lessonNumbers.length && !skillCode) fail('Câu cần có số bài hoặc nhãn', [starText, code]);
  return {
    star,
    grade: Number(grade),
    subject: SUBJECTS[subjectCode],
    ...(lessonNumbers.length ? { lesson: lessonNumbers.join(', ') } : {}),
    ...(skillCode ? { skill: SKILLS[skillCode] } : {})
  };
}

function parseSeriesRow(row) {
  const base = { ...baseFields(row[0], row[1]), type: TYPES[row[2]] };
  if (row[2] === 'C' || row[2] === 'G') {
    if (row.length !== 9) fail('Câu chọn cần 9 cột', row);
    const [question, ...lines] = row[3].split(';;');
    return { ...base, question, ...(lines.length ? { lines } : {}), ...placeAnswer(row[4], row.slice(5, 8)), explanation: row[8] };
  }
  if (row[2] === 'T') {
    if (row.length !== 6 || !['Đ', 'S'].includes(row[4])) fail('Câu đúng/sai cần 6 cột', row);
    return { ...base, question: `Đúng hay sai? ${row[3]}`, options: ['Đúng', 'Sai'], answerIndex: row[4] === 'Đ' ? 0 : 1, explanation: row[5] };
  }
  if (row[2] === 'X') {
    if (row.length !== 6) fail('Câu xếp thứ tự cần 6 cột', row);
    const items = row[4].split(' > ');
    if (items.length < 3) fail('Câu xếp thứ tự cần từ 3 ý', row);
    let shown = shuffle(items);
    while (shown.every((item, i) => item === items[i])) shown = shuffle(items);
    const label = (order) => order.join(' → ');
    const correct = items.map((item) => shown.indexOf(item) + 1);
    const wrong = shuffle(permutations(correct).filter((order) => label(order) !== label(correct))).slice(0, 3);
    return { ...base, question: row[3], lines: shown.map((item, i) => `${i + 1}. ${item}`), ...placeAnswer(label(correct), wrong.map(label)), explanation: row[5] };
  }
  if (row[2] === 'N') {
    if (row.length !== 6) fail('Câu nối cần 6 cột', row);
    const pairs = row[4].split(' ; ').map((pair) => pair.split('='));
    if (pairs.length !== 3 || pairs.some((pair) => pair.length !== 2)) fail('Câu nối cần 3 cặp', row);
    const letters = ['a', 'b', 'c'];
    const right = shuffle(pairs.map((pair) => pair[1]));
    const label = (order) => order.map((letter, i) => `${i + 1}–${letter}`).join(', ');
    const correct = pairs.map((pair) => letters[right.indexOf(pair[1])]);
    const wrong = shuffle(permutations(letters).filter((order) => label(order) !== label(correct))).slice(0, 3);
    return {
      ...base,
      question: row[3],
      lines: [...pairs.map((pair, i) => `${i + 1}. ${pair[0]}`), ...right.map((text, i) => `${letters[i]}. ${text}`)],
      ...placeAnswer(label(correct), wrong.map(label)),
      explanation: row[5]
    };
  }
  if (row[2] === 'S') {
    if (row.length !== 8) fail('Câu số cần 8 cột', row);
    const value = Number(row[4].replace(',', '.'));
    if (!Number.isFinite(value)) fail('Đáp án câu số không hợp lệ', row);
    const withUnit = (text) => (row[5] === '%' ? `${text}%` : `${text} ${row[5]}`.trim());
    return {
      ...base,
      question: row[3],
      ...placeAnswer(withUnit(formatNumber(value, row[5] === '')), numericDistractors(value, row[5]).map(withUnit)),
      explanation: row[7]
    };
  }
  return fail('Không rõ dạng câu', row);
}

const graph = readJson('board_graph.json');
const nodeById = new Map(graph.nodes.map((node) => [node.id, node]));

/* 1. Bộ câu hỏi theo ô đất: thẻ tư liệu + 3 câu cơ bản, riêng tỉnh có thêm 9 câu đa dạng. */
const tiles = {};
let current = null;
const addTileQuestion = (question) => {
  const tile = tiles[current];
  const number = String(tile.questions.length + 1).padStart(2, '0');
  tile.questions.push({ id: `${current}_${number}`, ...question });
};
for (const line of readLines('tiles.txt')) {
  if (line.startsWith('@')) {
    current = line.slice(1).trim();
    if (!nodeById.has(current) || tiles[current]) fail('Ô không có trên bàn cờ hoặc bị lặp', line);
    tiles[current] = { facts: [], questions: [] };
  } else if (line.startsWith('- ')) {
    tiles[current].facts.push(line.slice(2).trim());
  } else {
    const row = line.split('|');
    if (row.length !== 8) fail('Câu của ô cần 8 cột', row);
    addTileQuestion({
      ...baseFields(row[0], row[1]), type: 'choice', basedOnFacts: true, question: row[2], ...placeAnswer(row[3], row.slice(4, 7)), explanation: row[7]
    });
  }
}
for (const file of ['series_1.txt', 'series_2.txt']) {
  for (const line of readLines(file)) {
    if (line.startsWith('@')) {
      current = line.slice(1).trim();
      if (!tiles[current]) fail('Tỉnh chưa có trong tiles.txt', line);
    } else addTileQuestion(parseSeriesRow(line.split('|')));
  }
}

/* 2. Câu hỏi theo bài học, dùng khi một ô đã hết câu riêng. */
const lessons = readLines('lessons.txt').map((line) => {
  const row = line.split('|');
  if (row.length !== 10) fail('Câu theo bài cần 10 cột', row);
  const relatedNodes = row[9].split(',').map((id) => id.trim()).filter(Boolean);
  if (relatedNodes.some((id) => !nodeById.has(id))) fail('Ô liên quan không tồn tại', row);
  return {
    id: row[0], ...baseFields(row[1], row[0].slice(0, 2) + row[2].replaceAll(', ', '.')), type: 'choice', question: row[3], ...placeAnswer(row[4], row.slice(5, 8)), explanation: row[8], relatedNodes
  };
});

/* 3. Câu hỏi gắn với thẻ Hành Trình / Lễ Hội có cộng hoặc trừ Xu. */
const decks = readJson('journey_cards.json');
const cardIds = new Set([...decks.chance, ...decks.chest].map((card) => card.id));
const cards = {};
for (const line of readLines('cards.txt')) {
  const row = line.split('|');
  if (row.length !== 10 || !cardIds.has(row[0])) fail('Câu của thẻ sai cột hoặc sai mã thẻ', row);
  cards[row[0]] = {
    id: `card_${row[0]}`, direction: row[1] === 'trả' ? 'pay' : 'receive', ...baseFields(row[2], row[3]), type: 'choice', question: row[4], ...placeAnswer(row[5], row.slice(6, 9)), explanation: row[9]
  };
}

/* 4. Kiểm tra chung trước khi ghi. */
const everything = [...Object.values(tiles).flatMap((tile) => tile.questions), ...lessons, ...Object.values(cards)];
const seenText = new Set();
for (const question of everything) {
  const text = [question.question, ...(question.lines || [])].join('\n');
  if (seenText.has(text)) fail('Câu hỏi bị lặp', question.id);
  seenText.add(text);
  if (new Set(question.options).size !== question.options.length) fail('Phương án bị lặp', question.id);
  if (!question.options[question.answerIndex] || !question.explanation) fail('Thiếu đáp án hoặc giải thích', question.id);
}
for (const node of graph.nodes.filter((item) => item.type === 'province')) {
  const list = tiles[node.id]?.questions || [];
  if (list.length !== 12) fail('Tỉnh chưa đủ 12 câu', `${node.id} (${list.length})`);
  for (const star of [1, 2, 3]) if (list.filter((q) => q.star === star).length !== 4) fail('Tỉnh chưa đủ 4 câu mỗi mức sao', node.id);
  for (const subject of ['history', 'geography']) if (list.filter((q) => q.subject === subject).length < 3) fail(`Tỉnh có dưới 3 câu ${subject}`, node.id);
}
const banned = /nhà tù|cơ hội|khí vận|monopoly/i;
const output = JSON.stringify({
  version: '2026-12-24',
  textbookSeries: sgk.series,
  reviewStatus: 'Chờ giáo viên Lịch sử – Địa lí duyệt',
  tiles, lessons, cards
}, null, 1);
if (banned.test(output)) fail('Có chữ không được dùng trong game', output.match(banned)[0]);
fs.writeFileSync(OUTPUT_FILE, `${output}\n`);

const count = (key) => everything.reduce((acc, q) => ({ ...acc, [q[key]]: (acc[q[key]] || 0) + 1 }), {});
const choices = everything.filter((q) => q.options.length === 4);
const longest = choices.filter((q) => q.options.every((option, i) => i === q.answerIndex || option.length < q.options[q.answerIndex].length)).length;
console.log(`Tổng ${everything.length} câu: ${Object.values(tiles).reduce((n, t) => n + t.questions.length, 0)} câu theo ô, ${lessons.length} câu theo bài, ${Object.keys(cards).length} câu thẻ.`);
console.log('Dạng', count('type'), 'Môn', count('subject'), 'Lớp', count('grade'), 'Sao', count('star'));
const byLesson = everything.filter((q) => q.lesson).length;
console.log(`Có số bài theo sách ${sgk.series}: ${byLesson}/${everything.length} câu.`);
console.log(`Đáp án dài nhất trong ${longest}/${choices.length} câu.`);
