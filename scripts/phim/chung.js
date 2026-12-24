// chung.js: đường dẫn và phông chữ dùng chung. Đổi bằng biến môi trường PHIM_DIR (nơi để khung hình), PHIM_URL, PHIM_FONT.
const fs = require('fs');
const os = require('os');
const path = require('path');

const REPO = path.resolve(__dirname, '../..');
const DIR = process.env.PHIM_DIR || path.join(os.tmpdir(), 'phim');
const URL = process.env.PHIM_URL || 'http://localhost:3001';
const FONT = process.env.PHIM_FONT || path.join(DIR, 'font/package/files');
const ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--mute-audio'];

const VUNG = [
  ['latin', 'U+0000-00FF,U+2000-206F,U+20AC'],
  ['vietnamese', 'U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB']
];

/** Phông Be Vietnam Pro nhúng thẳng, để quay không cần mạng. */
function fontCss() {
  let css = '';
  for (const w of [400, 500, 600, 700, 800]) for (const [ten, vung] of VUNG) {
    const b64 = fs.readFileSync(path.join(FONT, `be-vietnam-pro-${ten}-${w}-normal.woff2`)).toString('base64');
    css += `@font-face{font-family:'Be Vietnam Pro';font-weight:${w};src:url(data:font/woff2;base64,${b64}) format('woff2');unicode-range:${vung}}`;
  }
  return css;
}

module.exports = { REPO, DIR, URL, FONT, ARGS, fontCss };
