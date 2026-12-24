#!/usr/bin/env node
/** Xuất bàn in, thẻ và xu của bản AR ra PDF đúng khổ (và ảnh PNG 300 dpi nếu cần).
 *
 *  node tools/export_print_board.mjs --size A1            bàn, thẻ, xu khổ A1
 *  node tools/export_print_board.mjs --size A3 --what board
 *  Khổ giấy: A1, A2, A3, A4 (khai ở data/ar_board_spec.json)
 *  Tuỳ chọn: --what board|cards|coins|all, --out thư-mục (mặc định dist-print), --png (cần pdftoppm), --html (chỉ ghi HTML)
 *
 *  Không cài thêm thư viện: dùng Chrome hoặc Edge có sẵn trên máy ở chế độ không giao diện.
 *  Nếu không tự tìm thấy, đặt biến môi trường CHROME_PATH. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import { htmlDocument, repo } from './print/svg.mjs';
import { boardSheet, brand, spec } from './print/board_sheet.mjs';
import { cardSheets } from './print/cards_sheet.mjs';
import { coinSheets } from './print/coins_sheet.mjs';
import { collectCredits } from './print/credits.mjs';

const arg = (name, dflt) => { const i = process.argv.indexOf(`--${name}`); return i < 0 ? dflt : process.argv[i + 1]; };
const has = (name) => process.argv.includes(`--${name}`);

function findChrome() {
  const env = process.env;
  const list = [env.CHROME_PATH,
    ...['PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'].filter((k) => env[k]).flatMap((k) => [path.join(env[k], 'Google/Chrome/Application/chrome.exe'), path.join(env[k], 'Microsoft/Edge/Application/msedge.exe')]),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/opt/pw-browsers/chromium', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
  const found = list.find((p) => p && fs.existsSync(p) && fs.statSync(p).isFile());
  if (!found) throw new Error('Không tìm thấy Chrome hoặc Edge. Hãy đặt biến môi trường CHROME_PATH trỏ tới tệp chạy của trình duyệt.');
  return found;
}

function printPdf(html, pdf) {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'in-ban-'));
  try {
    execFileSync(findChrome(), ['--headless', '--disable-gpu', ...(process.getuid?.() === 0 ? ['--no-sandbox'] : []), '--no-first-run', '--allow-file-access-from-files', `--user-data-dir=${profile}`, '--no-pdf-header-footer', '--virtual-time-budget=20000', `--print-to-pdf=${pdf}`, pathToFileURL(html).href], { stdio: ['ignore', 'ignore', 'pipe'], timeout: 240000 });
  } finally {
    fs.rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  }
}

const size = String(arg('size', 'A1')).toUpperCase();
if (!spec.sheets[size]) throw new Error(`Khổ giấy không hỗ trợ: ${size}. Chọn ${Object.keys(spec.sheets).join(', ')}.`);
const what = arg('what', 'all');
const out = path.resolve(arg('out', repo('dist-print')));
fs.mkdirSync(out, { recursive: true });

const credits = collectCredits();
const jobs = [];
if (what === 'all' || what === 'board') { const b = boardSheet(size, credits.text); jobs.push({ key: 'ban-choi', title: 'Bàn chơi', pages: b.pages, issues: b.issues, w: spec.sheets[size].widthMm, h: spec.sheets[size].heightMm }); }
if (what === 'all' || what === 'cards') { const c = cardSheets(size, credits.text); jobs.push({ key: 'the', title: 'Thẻ', ...c }); }
if (what === 'all' || what === 'coins') { const c = coinSheets(size); jobs.push({ key: 'xu', title: 'Xu', ...c }); }

let bad = 0;
for (const j of jobs) {
  const base = path.join(out, `${brand.neutralCode}-${j.key}-${size}-${spec.printVersion}`);
  fs.writeFileSync(`${base}.html`, htmlDocument({ title: `${brand.arName} · ${j.title} khổ ${size} · ${spec.printVersion}`, widthMm: j.w, heightMm: j.h, pages: j.pages }));
  for (const i of j.issues) { bad++; console.warn('CẢNH BÁO', i); }
  if (has('html')) { console.log(`${base}.html`); continue; }
  printPdf(`${base}.html`, `${base}.pdf`);
  fs.rmSync(`${base}.html`);
  if (has('png')) execFileSync('pdftoppm', ['-r', String(spec.dpi), '-png', `${base}.pdf`, base], { stdio: 'inherit' });
  console.log(`${base}.pdf · ${j.pages.length} trang ${j.w}×${j.h} mm · ${(fs.statSync(`${base}.pdf`).size / 1048576).toFixed(1)} MB`);
}
if (bad && has('strict')) process.exitCode = 1;
