import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');

const ROOT_FILES = [
  '.gitignore',
  'AGENTS.md',
  'CLAUDE.md',
  'TIEN_TRINH.md',
  'README.md',
  'THIRD_PARTY_LICENSES.md',
  'render.yaml',
  'vercel.json',
  'package.json',
  'package-lock.json'
];

const CLEAN_DIRS = ['api', 'src', 'data', 'scripts', 'tests', 'tools', 'docs'];

const PUBLIC_FILES = ['index.html'];
const PUBLIC_SUBDIRS = ['app', 'assets', 'models', 'vendor', 'proto'];

const MAX_FILE_BYTES = 50 * 1024 * 1024;
const BLOCKED_NAME_RE = /^\.env(?:\.|$)|\.(?:zip|blend\d*|blend@|blend-tmp|blend-block|pyc)$/i;

function parseTargetArg() {
  const idx = process.argv.indexOf('--target');
  if (idx !== -1 && process.argv[idx + 1]) {
    return path.resolve(process.cwd(), process.argv[idx + 1]);
  }
  return 'D:\\Dev\\viet-nam-du-ky-ar';
}

function assertSafeTarget(targetDir) {
  const normTarget = path.resolve(targetDir).toLowerCase();
  const normRepo = path.resolve(REPO_ROOT).toLowerCase();
  if (normTarget === normRepo || normTarget.startsWith(normRepo + path.sep)) {
    throw new Error('Không được đồng bộ Git vào bên trong thư mục OneDrive gốc!');
  }
  if (normTarget.includes('onedrive')) {
    throw new Error('Thư mục Git bắt buộc phải nằm ngoài OneDrive (ví dụ D:\\Dev\\viet-nam-du-ky-ar).');
  }
}

function cleanTargetExceptGit(targetDir) {
  if (!fs.existsSync(targetDir)) {
    fs.mkdirSync(targetDir, { recursive: true });
    return;
  }
  for (const entry of fs.readdirSync(targetDir, { withFileTypes: true })) {
    if (entry.name === '.git') continue;
    fs.rmSync(path.join(targetDir, entry.name), { recursive: true, force: true });
  }
}

function copyFilteredDir(srcDir, dstDir) {
  if (!fs.existsSync(srcDir)) return;
  fs.mkdirSync(dstDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    if (entry.name === '__pycache__' || entry.name === 'node_modules' || entry.name === '.git') continue;
    if (/-MSI\.|-HoangLinh-PC\./i.test(entry.name)) continue;
    if (BLOCKED_NAME_RE.test(entry.name)) continue;

    const srcPath = path.join(srcDir, entry.name);
    const dstPath = path.join(dstDir, entry.name);
    if (entry.isDirectory()) {
      copyFilteredDir(srcPath, dstPath);
    } else if (entry.isFile()) {
      const sz = fs.statSync(srcPath).size;
      if (sz >= MAX_FILE_BYTES) continue;
      fs.copyFileSync(srcPath, dstPath);
    }
  }
}

function auditTargetDir(targetDir) {
  let files = 0;
  let bytes = 0;
  const walk = (cur) => {
    for (const entry of fs.readdirSync(cur, { withFileTypes: true })) {
      if (entry.name === '.git') continue;
      const p = path.join(cur, entry.name);
      if (entry.isDirectory()) {
        walk(p);
      } else if (entry.isFile()) {
        if (entry.name === '.env' || /^\.env\./i.test(entry.name)) {
          throw new Error(`Phát hiện tệp bí mật không được phép: ${p}`);
        }
        const sz = fs.statSync(p).size;
        if (sz >= MAX_FILE_BYTES) {
          throw new Error(`Tệp vượt quá 50 MB: ${p} (${(sz / (1024 * 1024)).toFixed(2)} MB)`);
        }
        files += 1;
        bytes += sz;
      }
    }
  };
  walk(targetDir);
  return { files, bytes };
}

function main() {
  const targetDir = parseTargetArg();
  assertSafeTarget(targetDir);
  cleanTargetExceptGit(targetDir);

  for (const fileName of ROOT_FILES) {
    const srcFile = path.join(REPO_ROOT, fileName);
    if (fs.existsSync(srcFile)) {
      fs.copyFileSync(srcFile, path.join(targetDir, fileName));
    }
  }

  for (const dirName of CLEAN_DIRS) {
    copyFilteredDir(path.join(REPO_ROOT, dirName), path.join(targetDir, dirName));
  }

  // art/ (giữ preset.json, fonts/, previews/, references/)
  const artSrc = path.join(REPO_ROOT, 'art');
  const artDst = path.join(targetDir, 'art');
  fs.mkdirSync(artDst, { recursive: true });
  if (fs.existsSync(path.join(artSrc, 'preset.json'))) {
    fs.copyFileSync(path.join(artSrc, 'preset.json'), path.join(artDst, 'preset.json'));
  }
  copyFilteredDir(path.join(artSrc, 'fonts'), path.join(artDst, 'fonts'));
  copyFilteredDir(path.join(artSrc, 'previews'), path.join(artDst, 'previews'));
  copyFilteredDir(path.join(artSrc, 'references'), path.join(artDst, 'references'));

  // public/ (chỉ đồng bộ các thành phần web v4.2, bỏ textures/ & proto3d/ cũ)
  const pubSrc = path.join(REPO_ROOT, 'public');
  const pubDst = path.join(targetDir, 'public');
  fs.mkdirSync(pubDst, { recursive: true });
  for (const f of PUBLIC_FILES) {
    if (fs.existsSync(path.join(pubSrc, f))) {
      fs.copyFileSync(path.join(pubSrc, f), path.join(pubDst, f));
    }
  }
  for (const sub of PUBLIC_SUBDIRS) {
    copyFilteredDir(path.join(pubSrc, sub), path.join(pubDst, sub));
  }

  const stats = auditTargetDir(targetDir);
  const mb = (stats.bytes / (1024 * 1024)).toFixed(2);
  console.log(`[sync_github_repo] Đã đồng bộ sạch sang: ${targetDir}`);
  console.log(`[sync_github_repo] Tổng số file (ngoài .git): ${stats.files} | Dung lượng: ${mb} MB | Mọi file < 50 MB.`);
}

main();
