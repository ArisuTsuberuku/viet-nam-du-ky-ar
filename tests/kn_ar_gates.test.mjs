import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { GraphBoard } from '../src/engine/GraphBoard.mjs';
import { GraphGameEngine } from '../src/engine/GraphGameEngine.mjs';
import { migrateNodeId } from '../src/engine/GraphBoardCore.mjs';
import { loadBrand, buildWebManifest, injectBrandHtml } from '../tools/generate_brand_manifest.mjs';
import { runLicenseAudit } from '../scripts/audit_licenses.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

const FORBIDDEN_UI_RE = /monopoly|cờ tỷ phú|rokr|cơ hội|khí vận|nhà tù|vào tù|đặc xá|áp giải|vnđ|pummel/gi;
const ALLOWED_CODE_IDENTIFIERS = [
  'MonopolyLivingScene',
  'MonopolyWsClient',
  'LocalMonopolyClient',
  'OnlineApiMonopolyClient',
  'createMonopolyWebServer',
  'monopoly_viet_3d_vercel_session_v1',
  'monopoly_viet_3d_local_session_v1',
  'monopoly_viet_3d_session_v2',
  '__monopolyScene',
  "'monopoly_viet'",
  'board_rokr_48.glb'
];

function stripAllowedIdentifiers(text) {
  let out = String(text || '');
  for (const id of ALLOWED_CODE_IDENTIFIERS) {
    out = out.split(id).join(' ');
  }
  return out;
}

function walkFiles(relDir, exts) {
  const out = [];
  const abs = path.join(ROOT, relDir);
  if (!fs.existsSync(abs)) return out;
  const st = fs.statSync(abs);
  if (st.isFile()) return [relDir];
  for (const ent of fs.readdirSync(abs, { withFileTypes: true })) {
    const childRel = path.posix.join(relDir.replace(/\\/g, '/'), ent.name);
    if (ent.isDirectory()) {
      if (childRel === 'public/vendor') continue;
      out.push(...walkFiles(childRel, exts));
    } else if (ent.isFile() && exts.has(path.extname(ent.name).toLowerCase())) {
      out.push(childRel);
    }
  }
  return out;
}

describe('KN-AR Gates — Kiểm định thương hiệu, chủ quyền biển đảo, bản quyền & học liệu', () => {
  it('1. [RV-029/020/021/027] brand.json là nguồn duy nhất, manifest sinh động và 0 chuỗi cấm hiển thị người dùng', () => {
    const brand = loadBrand();
    assert.equal(brand.name, 'Việt Nam Du Ký');
    assert.equal(brand.arName, 'Việt Nam Du Ký AR');
    assert.equal(brand.currencyName, 'Xu Đông Sơn');
    assert.ok(brand.fullProjectName.includes('Việt Nam Du Ký AR'));
    assert.equal(brand.tagline, 'Mỗi ô một trang sử, mỗi tỉnh một trang địa');

    const manifest = buildWebManifest(brand);
    assert.equal(manifest.name, brand.name);
    assert.equal(manifest.short_name, brand.shortName);
    const htmlIn = '<title>Old</title>';
    assert.ok(injectBrandHtml(htmlIn, brand).includes(brand.name));

    const pkg = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8'));
    assert.equal(pkg.name, 'viet-nam-du-ky-ar');

    const boardGraph = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/board_graph.json'), 'utf8'));
    assert.equal(boardGraph.meta.boardMode, 'VN34_56_TABLETOP_DIORAMA');

    const textExts = new Set(['.js', '.mjs', '.html', '.css', '.json', '.md', '.svg', '.txt']);
    const scanDirs = ['public', 'src', 'data', 'README.md'];
    const violations = [];
    const brandLeakFiles = [];

    for (const rootItem of scanDirs) {
      for (const rel of walkFiles(rootItem, textExts)) {
        const raw = fs.readFileSync(path.join(ROOT, rel), 'utf8');
        const cleaned = rel === 'README.md' ? raw : stripAllowedIdentifiers(raw);
        const lines = cleaned.split(/\r?\n/);
        lines.forEach((line, idx) => {
          FORBIDDEN_UI_RE.lastIndex = 0;
          const m = line.match(FORBIDDEN_UI_RE);
          if (m) {
            violations.push(`${rel}:${idx + 1} -> ${m.join(', ')}`);
          }
        });
        if (
          rel !== 'data/brand.json' &&
          rel !== 'data/asset_licenses.json' &&
          rel !== 'README.md' &&
          (rel.startsWith('public/') || rel.startsWith('src/') || rel.startsWith('data/'))
        ) {
          if (raw.includes('Việt Nam Du Ký')) {
            brandLeakFiles.push(rel);
          }
        }
      }
    }

    assert.deepEqual(violations, [], `Còn chuỗi cấm hiển thị:\n${violations.join('\n')}`);
    assert.deepEqual(brandLeakFiles, [], `Chuỗi "Việt Nam Du Ký" phải đọc từ data/brand.json, không cứng trong: ${brandLeakFiles.join(', ')}`);
  });

  it('2. [RV-022] Migration ID cũ -> Bến Phà Chờ Gió / Lỡ Chuyến Phà và giữ nguyên địa danh Côn Đảo trong landmarks_lore.json', () => {
    assert.equal(migrateNodeId('nha_tu_con_dao'), 'ben_pha_cho_gio');
    assert.equal(migrateNodeId('vao_tu'), 'lo_chuyen_pha');

    const boardData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/board_graph.json'), 'utf8'));
    const cardsData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/journey_cards.json'), 'utf8'));
    const loreData = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/landmarks_lore.json'), 'utf8'));

    const board = new GraphBoard(boardData);
    assert.equal(board.getNode('nha_tu_con_dao')?.id, 'ben_pha_cho_gio');
    assert.equal(board.getNode('vao_tu')?.id, 'lo_chuyen_pha');

    const engine = new GraphGameEngine(boardData, cardsData, { landmarksLore: loreData });
    engine.importSnapshot({
      phase: 'ROLL',
      players: [{ id: 'p1', name: 'A', nodeId: 'nha_tu_con_dao', money: 1500, heldCards: [] }],
      ownership: { ha_noi: { o: 'p1', s: 1, m: false } },
      lastMove: { fromNodeId: 'vao_tu', path: ['vao_tu', 'nha_tu_con_dao'] }
    });
    assert.equal(engine.players[0].nodeId, 'ben_pha_cho_gio');
    assert.equal(engine.lastMove.fromNodeId, 'lo_chuyen_pha');
    assert.deepEqual(engine.lastMove.path, ['lo_chuyen_pha', 'ben_pha_cho_gio']);

    const loreStr = JSON.stringify(loreData);
    assert.ok(loreStr.includes('Côn Đảo'), 'Địa danh Côn Đảo phải được giữ trong landmarks_lore.json');
  });

  it('3. [RV-024] Chủ quyền Hoàng Sa & Trường Sa có đủ mesh GLB, texture bản đồ và nhãn chuẩn ở mọi chế độ', () => {
    const glbPath = path.join(ROOT, 'public/models/board_tabletop_56.glb');
    const buf = fs.readFileSync(glbPath);
    const jsonLen = buf.readUInt32LE(12);
    const gltf = JSON.parse(buf.slice(20, 20 + jsonLen).toString('utf8'));
    const nodeNames = new Set((gltf.nodes || []).map((n) => n.name));
    assert.ok(nodeNames.has('HOANG_SA_ISLANDS'));
    assert.ok(nodeNames.has('TRUONG_SA_ISLANDS'));

    const reliefPath = path.join(ROOT, 'public/assets/vietnam_relief_2048.webp');
    assert.ok(fs.existsSync(reliefPath) && fs.statSync(reliefPath).size > 50000);

    const reliefPy = fs.readFileSync(path.join(ROOT, 'tools/generate_vietnam_relief_map.py'), 'utf8');
    assert.ok(reliefPy.includes('Q.đ. Hoàng Sa') && reliefPy.includes('(Việt Nam)'));
    assert.ok(reliefPy.includes('Q.đ. Trường Sa') && reliefPy.includes('(Việt Nam)'));

    const sceneJs = fs.readFileSync(path.join(ROOT, 'public/app/scene3d.js'), 'utf8');
    assert.ok(sceneJs.includes('Q.đ. Hoàng Sa (Việt Nam)'));
    assert.ok(sceneJs.includes('Q.đ. Trường Sa (Việt Nam)'));

    const indexHtml = fs.readFileSync(path.join(ROOT, 'public/index.html'), 'utf8');
    assert.ok(indexHtml.includes('Q.đ. Hoàng Sa (Việt Nam)'));
    assert.ok(indexHtml.includes('Q.đ. Trường Sa (Việt Nam)'));
  });

  it('4. [RV-030 & RV-023] Font Be Vietnam Pro (OFL) thay thế font Windows và asset_licenses.json phủ 100% tài nguyên', () => {
    assert.ok(fs.existsSync(path.join(ROOT, 'art/fonts/OFL.txt')));
    assert.ok(fs.existsSync(path.join(ROOT, 'art/fonts/BeVietnamPro-Bold.ttf')));
    const reliefPy = fs.readFileSync(path.join(ROOT, 'tools/generate_vietnam_relief_map.py'), 'utf8');
    assert.equal(/segoeui|tahoma|arial|C:\\\\Windows/i.test(reliefPy), false);

    const audit = runLicenseAudit({ allowPending: true });
    assert.equal(audit.coverageOk, true, `Thiếu/sai hồ sơ: missing=${audit.missingEntries.length}, orphan=${audit.orphanEntries.length}`);
    assert.ok(audit.totalDiskAssets >= 120);
  });

  it('5. [RV-032] Lược đồ learning_objectives.json hợp lệ, đủ 3 tỉnh mẫu + 2 quần đảo và câu hỏi trỏ đúng mã mục tiêu', () => {
    const lo = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/learning_objectives.json'), 'utf8'));
    assert.ok(Array.isArray(lo.objectives) && lo.objectives.length >= 5);
    const maSet = new Set();
    for (const o of lo.objectives) {
      assert.ok(o.ma && o.lop && o.mon && o.noiDung && o.nguon, `Mục tiêu thiếu trường bắt buộc: ${JSON.stringify(o)}`);
      maSet.add(o.ma);
    }

    assert.ok(Array.isArray(lo.archipelagos));
    const archIds = new Set(lo.archipelagos.map((a) => a.id));
    assert.ok(archIds.has('hoang_sa') && archIds.has('truong_sa'));
    for (const a of lo.archipelagos) {
      assert.ok(Array.isArray(a.objectiveCodes) && a.objectiveCodes.length >= 1);
      for (const c of a.objectiveCodes) assert.ok(maSet.has(c), `Mã không tồn tại: ${c}`);
    }

    for (const pid of ['lao_cai', 'da_nang', 'an_giang']) {
      const p = lo.provinces?.[pid];
      assert.ok(p, `Thiếu tỉnh mẫu ${pid}`);
      assert.ok(p.sapNhap && p.vung && p.vungKinhTe && p.trungTamHanhChinh && p.giapRanh && p.diTich && p.dacDiemDiaLi);
      assert.ok(Array.isArray(p.objectiveCodes) && p.objectiveCodes.length >= 1);
      for (const c of p.objectiveCodes) assert.ok(maSet.has(c));
      assert.ok(p.cauHoiNhanh && maSet.has(p.cauHoiNhanh.objectiveCode));
      assert.equal(p.cauHoiNhanh.options.length, 4);
      assert.ok(p.cauHoiNhanh.answerIndex >= 0 && p.cauHoiNhanh.answerIndex < 4);
    }
  });

  it('6. [UX-Polish] Tách hitbox click ô 3D chính xác, đồng xu Đông Sơn 3D chậm rõ, Biển Đông chữ S + 2 sao & CSS đa thiết bị', () => {
    const sceneJs = fs.readFileSync(path.join(ROOT, 'public/app/scene3d.js'), 'utf8');
    assert.ok(sceneJs.includes('_tileHitMeshes'));
    assert.ok(sceneJs.includes('_provinceHitMeshes'));
    assert.ok(sceneJs.includes('_pickBoardTarget'));
    assert.ok(sceneJs.includes('CoinTable3D'));
    assert.ok(sceneJs.includes('_createGoldStarBeacon'));
    assert.ok(sceneJs.includes('province_lifted_layout.json'));

    const coinJs = fs.readFileSync(path.join(ROOT, 'public/app/coins3d.js'), 'utf8');
    assert.ok(coinJs.includes('export class CoinTable3D'));
    const [, legMax, legMin, legPer] = coinJs.match(/c\.T = Math\.min\(([\d.]+), ([\d.]+) \+ dist \* ([\d.]+)\)/).map(Number);
    // Xu trả tiền đi ít nhất hai chặng (thảm người trả → ô đất → thảm người nhận), cộng lại phải bay chậm rõ >= 1.1s
    assert.ok(2 * Math.min(legMax, legMin + 10 * legPer) >= 1.1, 'Đồng xu Đông Sơn 3D phải bay chậm rõ >= 1.1s');

    const indexHtml = fs.readFileSync(path.join(ROOT, 'public/index.html'), 'utf8');
    assert.ok(indexHtml.includes('viewport-fit=cover'));
    assert.ok(indexHtml.includes('viewBox="0 0 240 144"'), 'Sơ đồ Biển Đông SVG phải dùng viewBox 240x144 chuẩn hình mini Việt Nam');
    assert.ok(indexHtml.includes('vn-flag-icon'), 'Khung Biển Đông phải có cờ đỏ sao vàng SVG');
    assert.ok(indexHtml.includes('Q.đ. Hoàng Sa (Việt Nam)'));
    assert.ok(indexHtml.includes('Q.đ. Trường Sa (Việt Nam)'));
    const starMatches = indexHtml.match(/<polygon[\s\S]*?fill="#facc15"/g) || [];
    assert.equal(starMatches.length, 2, 'Sơ đồ Biển Đông SVG phải có đúng 2 ngôi sao vàng Hoàng Sa & Trường Sa');

    const css = fs.readFileSync(path.join(ROOT, 'public/app/style.css'), 'utf8');
    assert.equal(css.includes('.hud-center-controls'), false, 'Không còn selector chết .hud-center-controls');
    assert.ok(css.includes('.hud-center-cluster'));
    assert.ok(css.includes('100dvh'));
    assert.ok(css.includes('max-width: 640px'));
    assert.ok(css.includes('max-height: 540px'));
  });

  it('7. [3D-Layout] Bố cục 34 tỉnh nổi phóng to chuẩn chữ S đạt 0% chồng lấn, tránh vật cản và đủ khe ranh giới', () => {
    const boardGraph = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/board_graph.json'), 'utf8'));
    const boardProvs = boardGraph.nodes.filter((n) => n.type === 'province').map((n) => n.id).sort();
    const layout = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/province_lifted_layout.json'), 'utf8'));

    assert.equal(layout.meta.totalProvinces, 34);
    assert.equal(layout.meta.overlaps, 0);
    assert.ok(layout.meta.minGap >= 0.20, `Khe ranh giới nhỏ nhất giữa 2 tỉnh phải >= 0.20 (hiện tại ${layout.meta.minGap})`);
    assert.equal(layout.meta.obsHits, 0);
    assert.equal(layout.meta.outBounds, 0);
    assert.equal(layout.meta.mode, 'strict_s_shape');
    assert.ok(
      typeof layout.meta.rmsShapeDev === 'number' && layout.meta.rmsShapeDev <= 1.8,
      `Độ lệch hình chữ S RMS phải <= 1.8 (hiện tại ${layout.meta.rmsShapeDev})`
    );

    const layoutIds = Object.keys(layout.provinces || {}).sort();
    assert.deepEqual(layoutIds, boardProvs);
    for (const pid of layoutIds) {
      const entry = layout.provinces[pid];
      assert.ok(typeof entry.liftX === 'number' && typeof entry.liftZ === 'number');
      assert.ok(
        entry.liftScale >= 1.03 && entry.liftScale <= 1.15,
        `${pid} cần hệ số phóng to đồng đều [1.03, 1.15] (hiện tại ${entry.liftScale})`
      );
    }
  });

  it('8. [3D-Showcase & Map-Core] 34 tỉnh có đủ 3 landmarkSlots tăng dần không chồng lấn, 9 GLB Đợt 1 tách CORE_MAIN/ENV_SURROUND & scene3d tách chế độ Lồng kính / Sa bàn', () => {
    const layout = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/province_lifted_layout.json'), 'utf8'));
    const provIds = Object.keys(layout.provinces || {});
    assert.equal(provIds.length, 34);

    for (const pid of provIds) {
      const slots = layout.provinces[pid].landmarkSlots;
      assert.ok(Array.isArray(slots) && slots.length === 3, `${pid} thiếu landmarkSlots (3 hốc)`);
      assert.deepEqual(slots.map((s) => s.stage), [1, 2, 3], `${pid} phải có đủ stage 1, 2, 3`);
      for (const s of slots) {
        assert.ok(typeof s.x === 'number' && typeof s.z === 'number', `${pid} stage ${s.stage} thiếu x/z`);
        assert.ok(s.footprint >= 0.20, `${pid} stage ${s.stage} footprint phải >= 0.20 (hiện tại ${s.footprint})`);
        assert.ok(s.maxHeight > 0, `${pid} stage ${s.stage} maxHeight phải > 0`);
      }
      assert.ok(
        slots[0].footprint < slots[1].footprint && slots[1].footprint < slots[2].footprint,
        `${pid} footprint phải tăng dần L1 < L2 < L3: ${slots.map((s) => s.footprint).join(', ')}`
      );
      assert.ok(
        slots[0].maxHeight < slots[1].maxHeight && slots[1].maxHeight < slots[2].maxHeight,
        `${pid} maxHeight phải tăng dần L1 < L2 < L3: ${slots.map((s) => s.maxHeight).join(', ')}`
      );
      for (let i = 0; i < 3; i++) {
        for (let j = i + 1; j < 3; j++) {
          const dist = Math.hypot(slots[i].x - slots[j].x, slots[i].z - slots[j].z);
          assert.ok(
            0.5 * (slots[i].footprint + slots[j].footprint) <= dist * 1.001,
            `${pid} slot ${i + 1} chồng lấn slot ${j + 1} (dist=${dist.toFixed(3)})`
          );
        }
      }
    }

    const sceneJs = fs.readFileSync(path.join(ROOT, 'public/app/scene3d.js'), 'utf8');
    for (const token of ['_stripSurroundForMap', 'mapCoreOnly', 'ENV_SURROUND', 'mapLandmarks']) {
      assert.ok(sceneJs.includes(token), `scene3d.js thiếu ${token}`);
    }
    assert.ok(
      /vis\.node\.type === 'province' \? own\.s >= 1 : true/.test(sceneJs),
      'scene3d.js cần bật vis.glassDome từ own.s >= 1 cho ô tỉnh'
    );
    assert.ok(
      /specialSlot\.visible = false;/.test(sceneJs) && /if \(vis\.ownedSlot && !vis\.ownedSlot\.visible\)/.test(sceneJs),
      'Khối sân bay, điểm cực chỉ được hiện khi đã có người mua (Thầy Linh yêu cầu 23/12 và 24/12/2026)'
    );

    const glbPaths = [
      ...fs.readdirSync(path.join(ROOT, 'public/models/specials'))
        .filter((f) => f.endsWith('.glb'))
        .sort()
        .map((f) => path.join(ROOT, 'public/models/specials', f)),
      ...fs.readdirSync(path.join(ROOT, 'public/models/landmarks'))
        .filter((f) => f.endsWith('.glb'))
        .sort()
        .map((f) => path.join(ROOT, 'public/models/landmarks', f))
    ];
    assert.ok(glbPaths.length >= 9, `Phải có ít nhất 9 GLB công trình thật, hiện tại ${glbPaths.length}`);
    for (const fp of glbPaths) {
      const buf = fs.readFileSync(fp);
      const jlen = buf.readUInt32LE(12);
      const gltf = JSON.parse(buf.slice(20, 20 + jlen).toString('utf8'));
      const nodes = gltf.nodes || [];
      const coreNode = nodes.find((n) => n.name === 'CORE_MAIN');
      const envNode = nodes.find((n) => n.name === 'ENV_SURROUND');
      const name = path.basename(fp);
      assert.ok(coreNode && Array.isArray(coreNode.children) && coreNode.children.length > 0, `${name} thiếu CORE_MAIN có phần tử con`);
      assert.ok(envNode && Array.isArray(envNode.children) && envNode.children.length > 0, `${name} thiếu ENV_SURROUND có phần tử con`);
    }
  });
});
