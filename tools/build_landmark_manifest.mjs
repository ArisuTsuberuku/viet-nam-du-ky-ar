#!/usr/bin/env node
/**
 * Quét các file .glb đã hoàn thành trong public/models/landmarks/ và public/models/specials/
 * để sinh data/landmark_models_manifest.json cho trình duyệt tải lười an toàn (0 HTTP 404).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');
const MODELS_DIR = path.join(REPO_ROOT, 'public', 'models');
const OUT_PATH = path.join(REPO_ROOT, 'data', 'landmark_models_manifest.json');

function inspectGlbStats(filePath) {
  const buf = fs.readFileSync(filePath);
  const magic = buf.readUInt32LE(0);
  if (magic !== 0x46546c67) {
    throw new Error(`Không phải glTF .glb hợp lệ: ${filePath}`);
  }
  const jsonLen = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.slice(20, 20 + jsonLen).toString('utf8'));
  const accessors = gltf.accessors || [];
  let triangles = 0;
  for (const mesh of gltf.meshes || []) {
    for (const prim of mesh.primitives || []) {
      const mode = prim.mode ?? 4;
      if (mode !== 4) continue;
      if (prim.indices !== undefined) {
        triangles += Math.floor((accessors[prim.indices]?.count || 0) / 3);
      } else if (prim.attributes?.POSITION !== undefined) {
        triangles += Math.floor((accessors[prim.attributes.POSITION]?.count || 0) / 3);
      }
    }
  }
  return {
    tris: triangles,
    sizeKB: +(buf.length / 1024).toFixed(1)
  };
}

function scanCategory(subDir) {
  const dir = path.join(MODELS_DIR, subDir);
  const out = {};
  if (!fs.existsSync(dir)) return out;
  const files = fs.readdirSync(dir).filter((f) => f.endsWith('.glb')).sort();
  for (const f of files) {
    const id = f.replace(/\.glb$/i, '');
    const fullPath = path.join(dir, f);
    const stats = inspectGlbStats(fullPath);
    out[id] = {
      url: `./models/${subDir}/${f}`,
      version: 2,
      tris: stats.tris,
      sizeKB: stats.sizeKB
    };
  }
  return out;
}

function main() {
  const landmarks = scanCategory('landmarks');
  const specials = scanCategory('specials');
  const manifest = {
    version: '1.0.0',
    updated: '2026-12-19',
    landmarks,
    specials
  };
  fs.writeFileSync(OUT_PATH, JSON.stringify(manifest, null, 2) + '\n', 'utf8');
  console.log(
    `[build_landmark_manifest] Đã xuất ${Object.keys(landmarks).length} landmarks + ${Object.keys(specials).length} specials -> ${OUT_PATH}`
  );
}

main();
