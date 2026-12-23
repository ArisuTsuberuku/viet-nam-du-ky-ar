import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { createGltfLoader, prefersLiteModels, LOAD_PRIORITY } from './modelLoader.js?v=63';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import {
  AirplaneFlightRig3D,
  BronzeDrumRig3D,
  CardDrawRig3D,
  DiceRig3D,
  ParticlePool,
  SoundFX,
  dampFactor,
  drawDeckEmblemVector
} from './animPresets.js?v=64';
import { Terrain3D } from './terrain3d.js?v=68';
import { guardBloom, guardOutput } from './postGuard.js?v=68';
import { CameraDirector, fitDistance, hopPose, poseToken, stepBuild, BUILD_SEC } from './motion3d.js?v=60';
import { paintDeckCard } from './deckCard.js?v=60';
import { Stage3D, applyBoxUV, mergeByMaterial, flattenPlainMaterials, addShadowProxy } from './stage3d.js?v=62';
import { CoinTable3D, SEATS, FELT_TOP_Y } from './coins3d.js?v=60';
import { WeatherRig3D } from './weather3d.js?v=64';
import { CharacterRig, makeFootRing } from './characters3d.js?v=64';
import { TravelRig, MODES, chooseMode } from './travel3d.js?v=64';

// Kẹp ánh phản xạ quá gắt trên đồng/gỗ bóng để không loé trắng cả cạnh bàn khi nắng chiếu nghiêng
THREE.ShaderChunk.lights_fragment_end += `
#ifdef STANDARD
  reflectedLight.directSpecular = min(reflectedLight.directSpecular, vec3(1.15));
  reflectedLight.indirectSpecular = min(reflectedLight.indirectSpecular, vec3(1.7));
#endif`;

const DEFAULT_PRESET = {
  currency: { multiplier: 1 },
  palette: {
    sky_day: '#F3E6CF',
    fog_day: '#EFE0C4',
    sky_night: '#182038',
    fog_night: '#182038',
    sky_storm: '#4A5B70',
    fog_storm: '#4A5B70',
    land_low: '#6FA359',
    land_high: '#4B7A3E',
    sea_shallow: '#59B2C4',
    sea_deep: '#2D6C8F',
    wood: '#8A5A34',
    wood_light: '#C99A63',
    brass: '#D8A23A',
    players: ['#F5B82E', '#2BB3C0', '#3FAE6A', '#E0533D']
  },
  light: {
    day: { sunColor: '#FFE3BC', sunIntensity: 2.5, hemiSky: '#FFF4E2', hemiGround: '#8A6F52', hemiIntensity: 0.82, envIntensity: 0.55, exposure: 0.98 },
    night: { sunColor: '#FFD2A0', sunIntensity: 1.25, hemiSky: '#6C7BB0', hemiGround: '#5A3A20', hemiIntensity: 0.95, envIntensity: 1.1, exposure: 1.08 },
    storm: { sunColor: '#B9CBE0', sunIntensity: 1.15, hemiSky: '#A9BACB', hemiGround: '#55504A', hemiIntensity: 0.95, envIntensity: 0.42, exposure: 0.94 }
  },
  post: { bloomThreshold: 1.25, bloomStrength: 0.16, bloomRadius: 0.3 },
  camera: {
    fov: 35,
    overviewPos: [42, 42, 42],
    overviewTarget: [0, 1.0, 0],
    followOffset: [0, 14, 16],
    actionOffset: [0, 9.5, 11.5]
  }
};

// Cỡ mẫu 3D trên ô chức năng (mẫu dựng theo khay 1,56 x 1,24; chừa đường quân cờ đi)
const SPECIAL_MODEL_SCALE = { go: 1.45, chest: 1.36, chance: 1.36, tax: 1.36, parking: 1.36, go_to_jail: 1.36, jail: 1.0, airport: 1.02, extreme_point: 1.02 };
const TYPE_ACCENT = {
  go: '#C8102E',
  chance: '#D92D4B',
  chest: '#2D6C8F',
  airport: '#0E7490',
  extreme_point: '#B45309',
  parking: '#15803D',
  jail: '#D97706',
  go_to_jail: '#991B1B',
  tax: '#475569'
};

const TYPE_ICON = {
  go: '★',
  chance: '🎒',
  chest: '🏮',
  airport: '✈',
  extreme_point: '⚑',
  parking: 'P',
  jail: '⛵',
  go_to_jail: '⚓',
  tax: '🪙'
};

const DRUM_CENTER = { x: 12.6, y: 0.62, z: -12.6 };
const DRUM_SEGMENTS_FALLBACK = [12, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, 5, 3];
const FONT_STACK = "'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif";

/** Hộp phẳng 2 nhóm vật liệu [mặt bên, mặt trên] thay cho 6 nhóm của BoxGeometry: giảm 4 lệnh vẽ mỗi tấm. */
function slabGeometry(w, h, d) {
  const g = new THREE.BoxGeometry(w, h, d);
  const src = g.index.array;
  const idx = new Uint16Array(36);
  let n = 0;
  for (let f = 0; f < 6; f++) {
    if (f === 2) continue;
    for (let k = 0; k < 6; k++) idx[n++] = src[f * 6 + k];
  }
  for (let k = 0; k < 6; k++) idx[n++] = src[12 + k];
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.clearGroups();
  g.addGroup(0, 30, 0);
  g.addGroup(30, 6, 1);
  return g;
}

/** Như slabGeometry nhưng một vật liệu: mặt bên lấy màu kem tại điểm (u, v) của ảnh mặt trên, bớt một lượt vẽ mỗi tấm. */
function slabGeometryOneMat(w, h, d, u, v) {
  const g = new THREE.BoxGeometry(w, h, d);
  const uv = g.attributes.uv;
  for (let i = 0; i < uv.count; i++) if (i < 8 || i > 11) uv.setXY(i, u, v);
  g.clearGroups();
  return g;
}

function shortTileName(name) {
  return String(name || '')
    .replace('TP. Hồ Chí Minh', 'TP. HCM')
    .replace('TP. Cần Thơ', 'Cần Thơ')
    .replace('Sân Bay Quốc Tế ', 'SB ')
    .replace('Điểm Cực ', 'Cực ')
    .replace('Trạm Dừng Nghỉ Cao Tốc', 'Trạm Nghỉ')
    .replace('Trạm Quỹ Lễ Hội', 'Quỹ Lễ Hội')
    .replace('Trạm Dừng Chân ', 'Trạm ')
    .replace('Bến Phà Chờ Gió', 'Bến Phà')
    .replace('Lỡ Chuyến Phà', 'Lỡ Phà')
    .replace(' — Cột Mốc Km 0', '')
    .replace(/^Thẻ Hành Trình.*$/, 'Hành Trình')
    .replace(/^Thẻ Lễ Hội.*$/, 'Lễ Hội')
    .replace(/ \(.*\)/, '')
    .trim();
}

function wrapTextLines(ctx, text, maxW) {
  const words = text.split(' ');
  const lines = [];
  let cur = '';
  for (const w of words) {
    const test = cur ? `${cur} ${w}` : w;
    if (ctx.measureText(test).width > maxW && cur) {
      lines.push(cur);
      cur = w;
    } else {
      cur = test;
    }
  }
  if (cur) lines.push(cur);
  return lines;
}

function drawRoundedRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function makeCanvasTexture(w, h, drawFn) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  drawFn(ctx, w, h);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function makeGlbCanvasTexture(w, h, drawFn) {
  const tex = makeCanvasTexture(w, h, drawFn);
  // glTF 2.0 dung goc UV top-left, CanvasTexture mac dinh flipY=true se bi lat nguoc tren .glb
  tex.flipY = false;
  tex.needsUpdate = true;
  return tex;
}

function createBlobShadowTexture(rgbaInner = 'rgba(15, 23, 42, 0.52)') {
  return makeCanvasTexture(64, 64, (ctx) => {
    const g = ctx.createRadialGradient(32, 32, 4, 32, 32, 30);
    g.addColorStop(0, rgbaInner);
    g.addColorStop(1, 'rgba(15, 23, 42, 0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 64, 64);
  });
}

function createSeaWellTexture() {
  return makeGlbCanvasTexture(1024, 1024, (ctx, w, h) => {
    // Nền biển Đông xanh lam ấm dần vào bờ Việt Nam
    const grad = ctx.createRadialGradient(w * 0.42, h * 0.5, 40, w * 0.58, h * 0.52, w * 0.65);
    grad.addColorStop(0, '#8AD0DF');
    grad.addColorStop(0.55, '#59B2C4');
    grad.addColorStop(1, '#2D6C8F');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    // Vệt nông ven dải chữ S phía Tây
    const coastGlow = ctx.createRadialGradient(w * 0.34, h * 0.48, 20, w * 0.34, h * 0.48, w * 0.36);
    coastGlow.addColorStop(0, 'rgba(191, 240, 247, 0.38)');
    coastGlow.addColorStop(1, 'rgba(191, 240, 247, 0)');
    ctx.fillStyle = coastGlow;
    ctx.fillRect(0, 0, w, h);

    // Sóng nước Đông Sơn mờ thanh lịch
    ctx.strokeStyle = 'rgba(255, 250, 240, 0.22)';
    ctx.lineWidth = 2.5;
    for (let y = 26; y < h; y += 52) {
      for (let x = ((y / 52) % 2) * 44; x < w; x += 88) {
        ctx.beginPath();
        ctx.arc(x, y, 24, Math.PI * 1.08, Math.PI * 1.92);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(x, y, 13, Math.PI * 1.12, Math.PI * 1.88);
        ctx.stroke();
      }
    }
  });
}

/** Mặt số bàn quay: sơn son và sơn then xen kẽ, ô đặc biệt thếp vàng; hốc bi cùng màu ô. */
function createDrumDialTexture(segments = DRUM_SEGMENTS_FALLBACK, doubleSlots = [0, 3]) {
  const doubleSet = new Set(Array.isArray(doubleSlots) ? doubleSlots : [0, 3]);
  const size = 1536;
  return makeGlbCanvasTexture(size, size, (ctx) => {
    const c = size / 2;
    const u = c / 3.55; // 1 đơn vị mô hình = u điểm ảnh
    ctx.translate(c, c);
    const step = (Math.PI * 2) / segments.length;
    const ring = (r0, r1, a0, a1) => {
      ctx.beginPath();
      ctx.arc(0, 0, r1 * u, a0, a1);
      ctx.arc(0, 0, r0 * u, a1, a0, true);
      ctx.closePath();
    };
    segments.forEach((raw, i) => {
      const special = raw === 'BONUS' || doubleSet.has(i);
      const a0 = i * step - Math.PI / 2 - step / 2;
      const g = ctx.createRadialGradient(0, 0, 2.84 * u, 0, 0, 3.55 * u);
      const [k0, k1] = special ? ['#F6CF62', '#C98B1E'] : i % 2 ? ['#A3231C', '#7C1410'] : ['#26211D', '#14100E'];
      g.addColorStop(0, k0);
      g.addColorStop(1, k1);
      ring(2.84, 3.56, a0, a0 + step);
      ctx.fillStyle = g;
      ctx.fill();
      // hốc bi: cùng màu, tối dần về đáy cho rõ độ sâu
      const p = ctx.createRadialGradient(0, 0, 2.1 * u, 0, 0, 2.86 * u);
      p.addColorStop(0, special ? '#8E5D10' : i % 2 ? '#4E0D0A' : '#0D0A09');
      p.addColorStop(0.55, special ? '#D9A036' : i % 2 ? '#8C1B15' : '#231D19');
      p.addColorStop(1, special ? '#8E5D10' : i % 2 ? '#4E0D0A' : '#0D0A09');
      ring(2.05, 2.86, a0, a0 + step);
      ctx.fillStyle = p;
      ctx.fill();
    });
    // chỉ vàng giữa các ô và hai vành
    ctx.strokeStyle = '#E8B94C';
    ctx.lineWidth = 0.024 * u;
    segments.forEach((_, i) => {
      const a = (i - 0.5) * step - Math.PI / 2;
      ctx.beginPath();
      ctx.moveTo(Math.cos(a) * 2.84 * u, Math.sin(a) * 2.84 * u);
      ctx.lineTo(Math.cos(a) * 3.55 * u, Math.sin(a) * 3.55 * u);
      ctx.stroke();
    });
    for (const r of [2.885, 3.48]) {
      ctx.beginPath();
      ctx.arc(0, 0, r * u, 0, Math.PI * 2);
      ctx.stroke();
    }
    segments.forEach((raw, i) => {
      const special = raw === 'BONUS' || doubleSet.has(i);
      const label = raw === 'BONUS' ? '★12' : String(raw);
      ctx.save();
      ctx.rotate(i * step);
      ctx.translate(0, -(special ? 3.24 : 3.2) * u);
      // Xoay 180° để ô nằm ở mép trước (6 giờ) đọc xuôi chiều
      ctx.rotate(Math.PI);
      ctx.fillStyle = special ? '#5E0F0C' : '#FFF1CF';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = `800 ${Math.round((special ? 0.4 : 0.47) * u)}px ${FONT_STACK}`;
      ctx.fillText(label, 0, 0);
      if (label === '6' || label === '9') ctx.fillRect(-0.12 * u, 0.2 * u, 0.24 * u, 0.035 * u);
      if (special && raw !== 'BONUS') {
        ctx.font = `800 ${Math.round(0.15 * u)}px ${FONT_STACK}`;
        ctx.fillText('★ ĐÔI', 0, 0.255 * u);
      }
      ctx.restore();
    });
  });
}

function createDrumSunTexture() {
  return makeGlbCanvasTexture(512, 512, (ctx) => {
    ctx.translate(256, 256);
    ctx.fillStyle = '#B88040';
    ctx.fillRect(-256, -256, 512, 512);
    ctx.strokeStyle = '#3E240E';
    ctx.lineWidth = 7;
    for (const r of [246, 224, 188]) {
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.beginPath();
    for (let i = 0; i < 28; i++) {
      const a = (i * Math.PI) / 14 - Math.PI / 2;
      const rr = i % 2 ? 52 : 182;
      ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
    }
    ctx.closePath();
    ctx.fillStyle = '#F2C658';
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(0, 0, 36, 0, Math.PI * 2);
    ctx.fillStyle = '#4A2C12';
    ctx.fill();
  });
}

function createCardFaceTexture(title, symbol, bgHex) {
  return makeGlbCanvasTexture(560, 776, (ctx, w, h) => {
    ctx.scale(w / 560, h / 776);
    paintDeckCard(ctx, title, symbol, bgHex);
  });
}

function createArchipelagoChartTexture(title, subtitle) {
  return makeGlbCanvasTexture(512, 384, (ctx, w, h) => {
    const grad = ctx.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, '#E3F4F8');
    grad.addColorStop(1, '#C5E6EF');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    ctx.strokeStyle = 'rgba(45, 108, 143, 0.25)';
    ctx.lineWidth = 2;
    ctx.strokeRect(14, 14, w - 28, h - 28);
    ctx.beginPath();
    ctx.moveTo(w / 2, 18);
    ctx.lineTo(w / 2, h - 18);
    ctx.moveTo(18, h / 2);
    ctx.lineTo(w - 18, h / 2);
    ctx.stroke();

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#9F1239';
    ctx.font = `800 38px ${FONT_STACK}`;
    ctx.fillText(title, w / 2, 42);
    ctx.fillStyle = '#4A2C12';
    ctx.font = `700 26px ${FONT_STACK}`;
    ctx.fillText(subtitle, w / 2, h - 30);
  });
}

function fitFontSize(ctx, text, maxW, startPx, minPx = 22) {
  let px = startPx;
  while (px > minPx) {
    ctx.font = `800 ${px}px ${FONT_STACK}`;
    if (ctx.measureText(text).width <= maxW) break;
    px -= 2;
  }
  return px;
}

/** Thảm người chơi 33,2 × 10,2: nỉ xanh rêu, viền chỉ vàng, ba khay khớp hai vách đồng. */
function createPlaymatTexture(currencyLabel = 'Xu Đông Sơn') {
  const W = 2048;
  const H = 632;
  return makeGlbCanvasTexture(W, H, (ctx) => {
    const k = W / 33.2;
    const g = ctx.createRadialGradient(W / 2, H / 2, 80, W / 2, H / 2, W * 0.56);
    g.addColorStop(0, '#24594A');
    g.addColorStop(1, '#143A30');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = 'rgba(226, 178, 84, 0.78)';
    ctx.lineWidth = 5;
    drawRoundedRect(ctx, 22, 22, W - 44, H - 44, 26);
    ctx.stroke();
    ctx.lineWidth = 2;
    drawRoundedRect(ctx, 34, 34, W - 68, H - 68, 18);
    ctx.stroke();

    const tray = (u0, u1, title) => {
      const x0 = (u0 + 16.6) * k;
      const x1 = (u1 + 16.6) * k;
      const cx = (x0 + x1) / 2;
      ctx.strokeStyle = 'rgba(226, 178, 84, 0.34)';
      ctx.lineWidth = 2.5;
      drawRoundedRect(ctx, x0, 58, x1 - x0, H - 116, 16);
      ctx.stroke();
      ctx.font = `700 25px ${FONT_STACK}`;
      const tw = ctx.measureText(title).width + 40;
      ctx.fillStyle = '#1C4A3D';
      ctx.fillRect(cx - tw / 2, 46, tw, 26);
      ctx.fillStyle = 'rgba(245, 222, 170, 0.82)';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(title, cx, 60);
      return cx;
    };
    tray(-15.5, -4.9, 'SỔ BẤT ĐỘNG SẢN');
    tray(-3.9, 6.7, `NGÂN QUỸ · ${String(currencyLabel || 'Xu Đông Sơn').toUpperCase()}`);
    tray(7.7, 15.5, 'THẺ GIỮ TAY');

    // mặt trời Đông Sơn thêu chìm giữa khay sổ và khay thẻ
    for (const [u, r] of [[-10.2, 120], [11.6, 110]]) {
      ctx.save();
      ctx.translate((u + 16.6) * k, H * 0.55);
      ctx.strokeStyle = 'rgba(226, 178, 84, 0.16)';
      ctx.lineWidth = 3;
      for (const q of [1, 0.88, 0.6]) {
        ctx.beginPath();
        ctx.arc(0, 0, r * q, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.beginPath();
      for (let i = 0; i < 28; i++) {
        const a = (i * Math.PI) / 14;
        const rr = i % 2 ? r * 0.18 : r * 0.55;
        ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
      }
      ctx.closePath();
      ctx.stroke();
      ctx.restore();
    }
  });
}

function drawTileVectorEmblem(ctx, type, cx, cy, r, accentHex) {
  ctx.save();
  ctx.fillStyle = accentHex;
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = '#FACC15';
  ctx.lineWidth = 3;
  ctx.stroke();

  ctx.fillStyle = '#FFFDF5';
  ctx.strokeStyle = '#FFFDF5';
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  if (type === 'airport') {
    // Biểu tượng máy bay vector rõ nét
    ctx.translate(cx, cy);
    ctx.beginPath();
    ctx.moveTo(0, -r * 0.62);
    ctx.lineTo(r * 0.14, -r * 0.12);
    ctx.lineTo(r * 0.62, r * 0.18);
    ctx.lineTo(r * 0.62, r * 0.34);
    ctx.lineTo(r * 0.12, r * 0.18);
    ctx.lineTo(r * 0.10, r * 0.48);
    ctx.lineTo(r * 0.30, r * 0.62);
    ctx.lineTo(0, r * 0.54);
    ctx.lineTo(-r * 0.30, r * 0.62);
    ctx.lineTo(-r * 0.10, r * 0.48);
    ctx.lineTo(-r * 0.12, r * 0.18);
    ctx.lineTo(-r * 0.62, r * 0.34);
    ctx.lineTo(-r * 0.62, r * 0.18);
    ctx.lineTo(-r * 0.14, -r * 0.12);
    ctx.closePath();
    ctx.fill();
  } else if (type === 'extreme_point') {
    // Ngôi sao 5 cánh Tổ quốc
    ctx.translate(cx, cy);
    ctx.beginPath();
    for (let k = 0; k < 10; k++) {
      const a = k * (Math.PI / 5) - Math.PI / 2;
      const rr = k % 2 === 0 ? r * 0.62 : r * 0.27;
      if (k === 0) ctx.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
      else ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
    }
    ctx.closePath();
    ctx.fill();
  } else if (type === 'chance') {
    drawDeckEmblemVector(ctx, 'backpack', cx, cy, r * 0.62);
  } else if (type === 'chest') {
    drawDeckEmblemVector(ctx, 'lantern', cx, cy, r * 0.62);
  } else if (type === 'jail' || type === 'go_to_jail') {
    // Thuyền phà qua sông (Bến Phà Chờ Gió / Lỡ Chuyến Phà)
    ctx.translate(cx, cy);
    ctx.beginPath();
    ctx.moveTo(-r * 0.58, r * 0.12);
    ctx.lineTo(r * 0.58, r * 0.12);
    ctx.lineTo(r * 0.40, r * 0.40);
    ctx.lineTo(-r * 0.40, r * 0.40);
    ctx.closePath();
    ctx.fill();
    ctx.fillRect(-r * 0.32, -r * 0.24, r * 0.64, r * 0.30);
    ctx.strokeStyle = '#FACC15';
    ctx.lineWidth = Math.max(2, r * 0.09);
    ctx.beginPath();
    ctx.moveTo(-r * 0.54, r * 0.54);
    ctx.quadraticCurveTo(0, r * 0.44, r * 0.54, r * 0.54);
    ctx.stroke();
  } else {
    const ch = TYPE_ICON[type] || '★';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `900 ${Math.round(r * 1.25)}px ${FONT_STACK}`;
    ctx.fillText(ch, cx, cy + 2);
  }
  ctx.restore();
}

function createTrackLaneTexture(node, accentHex) {
  return makeCanvasTexture(320, 260, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#F5ECD8');
    g.addColorStop(1, '#EADBC0');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    // Đường chỉ đồng mảnh phân tách gọn với hốc Dải Trong (không lặp màu cụm gây rối mắt)
    ctx.fillStyle = '#9A7B52';
    ctx.fillRect(0, 0, w, 5);

    // Vạch kẻ làn đường giữa Dải Giữa (không chữ để quân cờ đứng thoáng)
    ctx.strokeStyle = 'rgba(138, 90, 52, 0.30)';
    ctx.lineWidth = 3;
    ctx.setLineDash([16, 14]);
    ctx.beginPath();
    ctx.moveTo(16, h * 0.52);
    ctx.lineTo(w - 16, h * 0.52);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.strokeStyle = 'rgba(138, 90, 52, 0.24)';
    ctx.lineWidth = 3;
    ctx.strokeRect(4, 8, w - 8, h - 12);

    // Biểu tượng mờ chìm cho ô đặc biệt trên làn đường
    if (node.type !== 'province') {
      ctx.save();
      ctx.globalAlpha = 0.20;
      drawTileVectorEmblem(ctx, node.type, w * 0.5, h * 0.54, 42, accentHex);
      ctx.restore();
    }
  });
}

function createOuterTextStripTexture(node, accentHex, priceLabel) {
  return makeCanvasTexture(420, 310, (ctx, w, h) => {
    const bg = ctx.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, '#FEF8E8');
    bg.addColorStop(1, '#EFE0BE');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Dải màu cụm vùng đơn duy nhất, đậm nét phía trên Dải Ngoài
    const barH = 56;
    ctx.fillStyle = accentHex;
    ctx.fillRect(0, 0, w, barH);
    ctx.fillStyle = '#EAB308';
    ctx.fillRect(0, barH, w, 4);

    // Khung viền ngoài rõ nét
    ctx.strokeStyle = '#5C3A16';
    ctx.lineWidth = 6;
    ctx.strokeRect(3, 3, w - 6, h - 6);

    const isSpecial = node.type !== 'province';
    if (isSpecial) {
      drawTileVectorEmblem(ctx, node.type, w * 0.5, 29, 21, '#23150A');
    }

    const shortName = shortTileName(node.name);
    const maxW = w - 28;
    let fontPx = shortName.length > 11 ? 45 : 54;
    ctx.font = `800 ${fontPx}px ${FONT_STACK}`;
    let lines = wrapTextLines(ctx, shortName, maxW);
    if (lines.length > 2) {
      fontPx = 38;
      ctx.font = `800 ${fontPx}px ${FONT_STACK}`;
      lines = wrapTextLines(ctx, shortName, maxW).slice(0, 2);
    }
    for (const ln of lines) {
      fontPx = Math.min(fontPx, fitFontSize(ctx, ln, maxW, fontPx, 30));
    }

    const lh = fontPx * 1.12;
    const textMidY = 152;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `800 ${fontPx}px ${FONT_STACK}`;
    ctx.fillStyle = '#1E1207';
    lines.forEach((ln, idx) => {
      const ly = textMidY + (idx - (lines.length - 1) * 0.5) * lh;
      ctx.fillText(ln, w * 0.5, ly);
    });

    const bottomTag = priceLabel
      || (node.type === 'chance'
        ? 'RÚT THẺ'
        : node.type === 'chest'
          ? 'RÚT THẺ'
          : 'AN TOÀN');

    const pillW = w - 44;
    const pillH = 50;
    const pillY = h - 14 - pillH;
    ctx.fillStyle = node.type === 'province' ? '#23150A' : accentHex;
    drawRoundedRect(ctx, 22, pillY, pillW, pillH, 12);
    ctx.fill();
    ctx.strokeStyle = 'rgba(253, 246, 227, 0.85)';
    ctx.lineWidth = 2.5;
    ctx.stroke();

    ctx.fillStyle = '#FFFFFF';
    ctx.font = `800 32px ${FONT_STACK}`;
    ctx.fillText(bottomTag, w * 0.5, pillY + pillH * 0.5 + 1);
  });
}

function createOwnerChipTexture(tag, accentHex, mortgaged = false) {
  return makeCanvasTexture(256, 84, (ctx, w, h) => {
    ctx.fillStyle = mortgaged ? '#475569' : accentHex;
    drawRoundedRect(ctx, 2, 2, w - 4, h - 4, 14);
    ctx.fill();

    if (mortgaged) {
      ctx.strokeStyle = 'rgba(248, 250, 252, 0.28)';
      ctx.lineWidth = 8;
      for (let x = -h; x < w + h; x += 26) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x + h, h);
        ctx.stroke();
      }
    }

    ctx.strokeStyle = '#FFFDF5';
    ctx.lineWidth = 4;
    drawRoundedRect(ctx, 5, 5, w - 10, h - 10, 11);
    ctx.stroke();

    ctx.fillStyle = '#FFFFFF';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `800 34px ${FONT_STACK}`;
    ctx.fillText(tag, w * 0.5, h * 0.5 + 1);
  });
}

function createCornerFaceTexture56(node, accentHex) {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    const grad = ctx.createRadialGradient(w * 0.5, h * 0.5, 20, w * 0.5, h * 0.5, w * 0.56);
    grad.addColorStop(0, '#FEF8E6');
    grad.addColorStop(1, '#E6CAA0');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    ctx.strokeStyle = accentHex;
    ctx.lineWidth = 14;
    drawRoundedRect(ctx, 12, 12, w - 24, h - 24, 18);
    ctx.stroke();

    ctx.strokeStyle = '#7A4E24';
    ctx.lineWidth = 3;
    drawRoundedRect(ctx, 24, 24, w - 48, h - 48, 12);
    ctx.stroke();

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    if (node.type === 'jail') {
      // Khu Neo Phà nằm ở góc phần tư Trên-Phải
      const cx0 = 205;
      const cy1 = 305;
      ctx.fillStyle = '#0E7490';
      ctx.fillRect(cx0, 26, w - cx0 - 26, cy1 - 26);
      ctx.strokeStyle = '#23150A';
      ctx.lineWidth = 6;
      ctx.strokeRect(cx0, 26, w - cx0 - 26, cy1 - 26);
      drawTileVectorEmblem(ctx, 'jail', (cx0 + w - 26) * 0.5, 152, 46, '#0F4C5C');

      // Làn chữ L Dạo Bến bên Trái
      ctx.save();
      ctx.translate(108, 174);
      ctx.rotate(-Math.PI / 2);
      ctx.fillStyle = '#23150A';
      ctx.font = `800 36px ${FONT_STACK}`;
      ctx.fillText('DẠO BẾN', 0, 0);
      ctx.restore();

      ctx.fillStyle = '#0E7490';
      ctx.font = `800 22px ${FONT_STACK}`;
      ctx.fillText('CHỜ CHUYẾN PHÀ', 340, 336);

      ctx.fillStyle = '#23150A';
      ctx.font = `800 34px ${FONT_STACK}`;
      ctx.fillText('BẾN PHÀ CHỜ GIÓ', 298, 384);

      drawRoundedRect(ctx, 168, 424, 260, 48, 12);
      ctx.fillStyle = '#15803D';
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = `800 23px ${FONT_STACK}`;
      ctx.fillText('AN TOÀN (0 XU)', 298, 449);
      return;
    }

    if (node.type === 'go') {
      // Góc Khởi Hành: xoay chéo -45° hướng ra ngoài góc Đông-Nam
      ctx.save();
      ctx.translate(256, 256);
      ctx.rotate(-Math.PI / 4);
      ctx.scale(0.84, 0.84);
      ctx.translate(-256, -256);

      drawTileVectorEmblem(ctx, 'go', 256, 114, 42, '#C8102E');

      ctx.fillStyle = '#C8102E';
      ctx.font = `800 50px ${FONT_STACK}`;
      ctx.fillText('KHỞI HÀNH', 256, 204);

      ctx.fillStyle = '#5C3A16';
      ctx.font = `800 25px ${FONT_STACK}`;
      ctx.fillText('CỘT MỐC KM 0', 256, 248);

      // Họa tiết sóng gợn & la bàn dẫn hướng bản sắc (thay mũi tên đỏ cổ điển)
      ctx.strokeStyle = '#B45309';
      ctx.lineWidth = 8;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(116, 324);
      ctx.quadraticCurveTo(186, 302, 256, 324);
      ctx.quadraticCurveTo(326, 346, 396, 324);
      ctx.stroke();
      ctx.fillStyle = '#0F766E';
      ctx.font = `800 21px ${FONT_STACK}`;
      ctx.fillText('← HÀNH TRÌNH 34 TỈNH', 256, 358);

      drawRoundedRect(ctx, 88, 396, 336, 48, 12);
      ctx.fillStyle = '#23150A';
      ctx.fill();
      ctx.fillStyle = '#FACC15';
      ctx.font = `800 22px ${FONT_STACK}`;
      ctx.fillText('LƯƠNG +200 XU • NÂNG S1', 256, 421);
      ctx.restore();
      return;
    }

    if (node.type === 'parking') {
      ctx.save();
      ctx.translate(256, 256);
      ctx.rotate(-Math.PI / 4);
      ctx.scale(0.84, 0.84);
      ctx.translate(-256, -256);
      drawTileVectorEmblem(ctx, 'parking', w * 0.5, 136, 56, accentHex);
      ctx.fillStyle = '#14532D';
      ctx.font = `800 44px ${FONT_STACK}`;
      ctx.fillText('TRẠM DỪNG NGHỈ', w * 0.5, 256);
      ctx.fillStyle = '#5C3A16';
      ctx.font = `800 26px ${FONT_STACK}`;
      ctx.fillText('CAO TỐC BẮC - NAM', w * 0.5, 310);
      drawRoundedRect(ctx, 96, 368, 320, 52, 14);
      ctx.fillStyle = accentHex;
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = `800 26px ${FONT_STACK}`;
      ctx.fillText('NHẬN QUỸ LỄ HỘI', w * 0.5, 395);
      ctx.restore();
      return;
    }

    // go_to_jail -> Lỡ Chuyến Phà: xoay +45° hướng ra ngoài góc Đông-Bắc
    ctx.save();
    ctx.translate(256, 256);
    ctx.rotate(Math.PI / 4);
    ctx.scale(0.84, 0.84);
    ctx.translate(-256, -256);
    drawTileVectorEmblem(ctx, 'go_to_jail', w * 0.5, 136, 56, accentHex);
    ctx.fillStyle = '#7F1D1D';
    ctx.font = `800 44px ${FONT_STACK}`;
    ctx.fillText('LỠ CHUYẾN PHÀ', w * 0.5, 256);
    ctx.fillStyle = '#5C3A16';
    ctx.font = `800 25px ${FONT_STACK}`;
    ctx.fillText('VỀ BẾN PHÀ CHỜ GIÓ', w * 0.5, 310);
    drawRoundedRect(ctx, 76, 368, 360, 52, 14);
    ctx.fillStyle = accentHex;
    ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `800 22px ${FONT_STACK}`;
    ctx.fillText('CHỜ PHÀ (0 LƯƠNG)', w * 0.5, 395);
    ctx.restore();
  });
}

/**
 * Cảnh 3D Bàn Cờ 56 Ô Thủ Công Mỹ Nghệ + Sa Bàn Việt Nam 34 Tỉnh Lơ Lửng + Trống Đồng 14 Ô.
 */
export class MonopolyLivingScene {
  constructor(container, callbacks = {}) {
    this.container = container;
    this.callbacks = callbacks;
    this.preset = callbacks.preset || DEFAULT_PRESET;
    this.brand = callbacks.brand || {};
    this.currencyMult = this.preset.currency?.multiplier ?? 1;
    this.currencyShort = this.brand.currencyShort || 'Xu';
    this.currencyLabel = this.brand.currencyName || this.preset.currency?.label || 'Xu Đông Sơn';
    this.playerHex = (this.preset.palette?.players || DEFAULT_PRESET.palette.players).map(
      (hex) => new THREE.Color(hex).getHex()
    );

    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    const camCfg = this.preset.camera || DEFAULT_PRESET.camera;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(this.preset.palette.sky_day);
    this.scene.fog = new THREE.FogExp2(this.preset.palette.fog_day, 0.00042);

    this.camera = new THREE.PerspectiveCamera(camCfg.fov || 35, w / h, 0.5, 900);
    this.camera.position.set(...(camCfg.overviewPos || [0, 62, 54]));

    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      logarithmicDepthBuffer: true,
      powerPreference: 'high-performance'
    });
    this.renderer.setSize(w, h);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.98;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.autoUpdate = false;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    container.innerHTML = '';
    container.appendChild(this.renderer.domElement);

    // Nhãn CSS2DRenderer gọn cho ô đang chọn/hover (không che bàn)
    this.labelRenderer = new CSS2DRenderer();
    this.labelRenderer.setSize(w, h);
    this.labelRenderer.domElement.style.position = 'absolute';
    this.labelRenderer.domElement.style.top = '0';
    this.labelRenderer.domElement.style.left = '0';
    this.labelRenderer.domElement.style.pointerEvents = 'none';
    this.labelRenderer.domElement.style.zIndex = '5';
    container.appendChild(this.labelRenderer.domElement);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.07;
    this.controls.maxPolarAngle = Math.PI / 2.15;
    this.controls.minPolarAngle = 0.04;
    this.controls.minDistance = 4.2;
    this.controls.maxDistance = 212;
    this.controls.target.set(...(camCfg.overviewTarget || [0, 0.5, 1.0]));
    this.cam = new CameraDirector(this.camera, this.controls);

    this.gltfLoader = createGltfLoader();
    this._glbQueue = [];
    this._glbActive = 0;
    this.liteModels = prefersLiteModels();
    this.raycaster = new THREE.Raycaster();
    this.raycaster.params.Line.threshold = 0.08;
    this.pointer = new THREE.Vector2();

    this.nodeVisuals = new Map();
    this._tileHitMeshes = [];
    this._provinceHitMeshes = [];
    this._hoveredNodeId = null;
    this._sovereigntyStarBeacons = [];
    this._sovereigntyGlowMats = [];
    this.provinceDiorama = new Map();
    this.provinceGroup = null;
    this.kitTemplates = {};
    this.tokenVisuals = new Map();
    this.tokenTemplates = [];
    this.characterTemplates = new Map();
    this._chosenCharacters = new Map();
    this.popAnimations = [];
    this.ripples = [];
    this.cabinetLedMats = [];
    this.houseLedMats = [];
    this._chipTexCache = new Map();
    this.drumDialMesh = null;
    this.drumRoot = null;
    this.cloudShadowTex = null;

    this.boardMeta = null;
    this.boardNodes = [];
    this.inspectedNodeId = 'go_khoi_hanh';
    this.cardManifest = {};
    this.landmarkManifest = { landmarks: {}, specials: {} };
    this._landmarkGlbCache = new Map();
    this._packedLandmarks = new Map();
    this._liftedLayoutData = null;
    this._liftedLayoutPromise = null;
    this.sovereigntyLabels = [];
    this.archipelagoAnchors = new Map();

    this.cameraMode = 'overview';
    this._userCameraMode = 'overview';
    this.spectateOthers = true;
    this.pinnedPlayerId = null;
    this._activePlayerId = null;
    this._rollingPlayerId = null;
    this._flyingPlayerId = null;
    this._speedMultiplier = 1.0;
    this._desiredStaticCam = false;
    this._staticCamTarget = new THREE.Vector3(0, 1.0, 0);
    this._staticCamPos = new THREE.Vector3(42, 42, 42);
    this._lookFlat = new THREE.Vector3();
    this._povForwardDir = new THREE.Vector3(-1, 0, 0);
    this._provinceFocusTarget = new THREE.Vector3();
    this._provinceFocusUntil = 0;
    this._drumCamTarget = new THREE.Vector3(DRUM_CENTER.x, 1.42, DRUM_CENTER.z);
    this._drumCamPos = new THREE.Vector3(DRUM_CENTER.x, 19.42, DRUM_CENTER.z + 0.9);
    this.autoZoomDrum = true;
    this._wasDrumZooming = false;
    this._drumZoomReturnAt = 0;
    this._savedCamBeforeDrum = null;
    this._playmatGroup = new THREE.Group();
    this.scene.add(this._playmatGroup);
    this._playmatInteractiveTargets = [];
    this._playmatCardTexCache = new Map();
    this._playmatCardImgCache = new Map();
    this._playmatStateSignature = '';
    this._playmatPulseAnims = [];
    this._userCameraHoldUntil = 0;
    this._actionHoldUntil = 0;
    this._preFocusState = null;
    this._preFocusHoldUntil = 0;
    this._preFocusTarget = new THREE.Vector3();
    this._preFocusCamPos = new THREE.Vector3();
    this.followTargetPos = new THREE.Vector3(0, 2.0, 21.1);
    this._shakeTime = 0;

    this.quality = 'medium';
    this.useComposer = true;
    this.timeOverride = 'auto';
    this._lastWeather = 'sunny';
    this._lastRound = 1;
    this._hasInitialSynced = false;
    this._lastDiceSeq = 0;
    this._lastMoveSeq = 0;
    this._pendingDicePlayerId = null;

    this._blobShadowTex = createBlobShadowTexture();
    this._haloTex = createBlobShadowTexture('rgba(255, 255, 255, 0.82)');
    this.soundFx = new SoundFX();

    this._setupEnvironmentAndPost(w, h);
    this._setupLighting();
    this._setupTabletop();
    this._setupDiceOverlayScene(w, h);

    this.diceRig = new DiceRig3D(this.diceScene, this.preset.palette);
    this.drumRig = new BronzeDrumRig3D(this.soundFx);
    this.particlePool = new ParticlePool(this.scene, this.stage.tex('troi', { srgb: true, flipY: false }));
    this._buildFx = {
      particlePool: this.particlePool,
      soundFx: this.soundFx,
      getWorld: (obj) => obj.getWorldPosition(new THREE.Vector3())
    };
    this.weatherRig = new WeatherRig3D(this.scene, this.stage, { particlePool: this.particlePool, soundFx: this.soundFx });
    this.weatherRig.onChange = (info) => this.callbacks.onAlmanac?.(info);
    this.coinRig = new CoinTable3D(this.scene, this.stage, {
      particlePool: this.particlePool,
      soundFx: this.soundFx,
      fontStack: FONT_STACK
    });
    this.airplaneRig = new AirplaneFlightRig3D(this.scene, this.particlePool, this.soundFx);
    this.travel = new TravelRig(this.scene, {
      particlePool: this.particlePool,
      soundFx: this.soundFx,
      loadModel: (url) => this._boardFirst(9000).then(() => this._loadGlb(url, LOAD_PRIORITY.prefetch))
    });
    this.travel.prepare();
    this.cardDrawRig = new CardDrawRig3D(this.scene, this.particlePool, this.soundFx);

    this._bindInteractions();
    this.setQuality('medium');
    this.setWeatherAndRound('sunny', 1);

    this._clock = new THREE.Clock();
    this._projVec = new THREE.Vector3();
    this._desiredCam = new THREE.Vector3();
    this._animate = this._animate.bind(this);
    this._animate();
  }

  _setupEnvironmentAndPost(w, h) {
    try {
      const pmrem = new THREE.PMREMGenerator(this.renderer);
      this._envTarget = pmrem.fromScene(new RoomEnvironment(), 0.04);
      this.scene.environment = this._envTarget.texture;
      this.scene.environmentIntensity = this.preset.light?.day?.envIntensity ?? 0.72;
      pmrem.dispose();
    } catch {
      this._envTarget = null;
    }

    try {
      const post = this.preset.post || DEFAULT_PRESET.post;
      // Khử răng cưa 4x ngay trong khung vẽ trung gian (trước đây cạnh gỗ, song cửa bị răng cưa)
      const composerTarget = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 });
      this.composer = new EffectComposer(this.renderer, composerTarget);
      this.renderPass = new RenderPass(this.scene, this.camera);
      this.bloomPass = new UnrealBloomPass(
        new THREE.Vector2(w, h),
        post.bloomStrength ?? 0.34,
        post.bloomRadius ?? 0.32,
        post.bloomThreshold ?? 0.95
      );
      this.outputPass = new OutputPass();
      guardBloom(this.bloomPass);
      guardOutput(this.outputPass);
      this.composer.addPass(this.renderPass);
      this.composer.addPass(this.bloomPass);
      this.composer.addPass(this.outputPass);
    } catch {
      this.composer = null;
    }
  }

  _setupLighting() {
    const day = this.preset.light?.day || DEFAULT_PRESET.light.day;
    this.hemiLight = new THREE.HemisphereLight(
      new THREE.Color(day.hemiSky),
      new THREE.Color(day.hemiGround),
      day.hemiIntensity
    );
    this.scene.add(this.hemiLight);

    this.dirLight = new THREE.DirectionalLight(new THREE.Color(day.sunColor), day.sunIntensity);
    this.dirLight.position.set(-42, 48, -26);
    this.dirLight.castShadow = true;
    this.dirLight.shadow.mapSize.set(2048, 2048);
    this.dirLight.shadow.bias = -0.00045;
    this.dirLight.shadow.normalBias = 0.025;
    this.dirLight.shadow.camera.near = 6;
    this.dirLight.shadow.camera.far = 140;
    const d = 46;
    this.dirLight.shadow.camera.left = -d;
    this.dirLight.shadow.camera.right = d;
    this.dirLight.shadow.camera.top = d;
    this.dirLight.shadow.camera.bottom = -d;
    this.scene.add(this.dirLight);

    this.fillLight = new THREE.DirectionalLight(0xfff1dc, 0.26);
    this.fillLight.position.set(32, 32, 34);
    this.scene.add(this.fillLight);

    // Đèn vàng ấm rọi Sa bàn Việt Nam & Trống đồng vào ban đêm
    this.nightLights = [
      [-6.5, 6.2, -5.0],
      [-5.5, 6.2, 8.5],
      [8.6, 6.5, 0.2]
    ].map(([x, y, z]) => {
      const pl = new THREE.PointLight(0xffb454, 0, 26, 1.0);
      pl.position.set(x, y, z);
      this.scene.add(pl);
      return pl;
    });
  }

  /** Phòng Đông Dương quanh bàn: tải sau bàn cờ và sa bàn để không giành đường mạng của chúng. */
  _setupTabletop() {
    this.stage = new Stage3D(this.scene, this.renderer);
    this.stage.onEnv = () => {
      const env = this.stage.environment;
      if (!env) return;
      this.scene.environment = env;
      if (this.diceScene) this.diceScene.environment = env;
    };
    this._roomPromise = this.stage
      .loadRoom((url) => this._boardFirst(12000).then(() => this._loadGlb(url, LOAD_PRIORITY.room)))
      .then(() => this.setWeatherAndRound(this._lastWeather, this._lastRound))
      .catch(() => null);
  }

  _setupDiceOverlayScene(w, h) {
    this.diceScene = new THREE.Scene();
    this.diceCamera = new THREE.PerspectiveCamera(32, w / Math.max(1, h), 0.1, 45);
    if (this._envTarget) {
      this.diceScene.environment = this._envTarget.texture;
      this.diceScene.environmentIntensity = 0.85;
    }
    const dHemi = new THREE.HemisphereLight(0xfff4e0, 0x3b2f24, 0.9);
    const dDir = new THREE.DirectionalLight(0xffe8c2, 1.8);
    dDir.position.set(4, 9, 6);
    this.diceScene.add(dHemi, dDir);
    this._updateDiceCameraLayout(w, h);
  }

  _updateDiceCameraLayout(w, h) {
    if (!this.diceCamera) return;
    const aspect = w / Math.max(1, h);
    const tx = aspect > 1.1 ? 4.4 : 0.0;
    const ty = aspect > 1.1 ? 1.85 : 2.3;
    this.diceCamera.aspect = aspect;
    this.diceCamera.position.set(tx, 9.6, 10.4);
    this.diceCamera.lookAt(tx, ty, 0);
    this.diceCamera.updateProjectionMatrix();
  }

  /** Màn hình dọc hẹp bề ngang nên máy lùi thêm để vẫn thấy vài ô phía trước. */
  _portraitK() {
    const { aspect } = this._viewFrame();
    return aspect < 1 ? Math.min(1.5, 0.92 / Math.max(0.42, aspect) ** 0.6) : 1;
  }

  /**
   * Tự hạ hoặc nâng độ phân giải theo tốc độ khung hình thật của máy (điện thoại yếu vẫn mượt).
   * Chỉ đổi khi lệch rõ và đều trong khoảng 2 giây, để hình không nhấp nháy.
   */
  _adaptResolution(rawDt) {
    if (rawDt <= 0 || rawDt > 0.25 || document.hidden) return;
    this._frameAvg = THREE.MathUtils.lerp(this._frameAvg ?? 1 / 60, rawDt, 0.04);
    this._adaptT = (this._adaptT || 0) + rawDt;
    if (this._adaptT < 2.2) return;
    const max = this._maxPixelRatio || 1;
    const cur = this.renderer.getPixelRatio();
    let next = cur;
    if (this._frameAvg > 1 / 34) next = Math.max(Math.min(0.8, max), cur * 0.86);
    else if (this._frameAvg < 1 / 55 && cur < max && !this._adaptDown) next = Math.min(max, cur * 1.1);
    this._adaptT = 0;
    if (Math.abs(next - cur) < 0.02) return;
    if (next < cur) this._adaptDown = true;
    this.renderer.setPixelRatio(next);
    this.composer?.setPixelRatio(next);
  }

  setQuality(level) {
    this.quality = level;
    this._adaptDown = false;
    if (level === 'low') {
      this.renderer.setPixelRatio(1);
      this.renderer.shadowMap.enabled = false;
      this.dirLight.castShadow = false;
      this.useComposer = false;
    } else if (level === 'medium') {
      this.renderer.setPixelRatio(Math.min(1.5, window.devicePixelRatio || 1));
      this.renderer.shadowMap.enabled = true;
      this.dirLight.castShadow = true;
      this.useComposer = Boolean(this.composer);
    } else {
      this.renderer.setPixelRatio(Math.min(2.0, window.devicePixelRatio || 1));
      this.renderer.shadowMap.enabled = true;
      this.dirLight.castShadow = true;
      this.useComposer = Boolean(this.composer);
    }
    this._maxPixelRatio = this.renderer.getPixelRatio();
    this.composer?.setPixelRatio(this._maxPixelRatio);
    this.onResize();
  }

  _getLayoutHeights() {
    const ls = this.boardMeta?.layoutSpec || {};
    return {
      seaWellY: ls.seaWellY ?? 0.55,
      provinceRestY: ls.provinceRestY ?? 0.72,
      drumCenterY: ls.drumCenterY ?? 0.62,
      ringRaise: ls.ringRaise ?? 1.95,
      tileTopY: ls.tileTopY ?? 2.45,
      socketFloorY: ls.socketFloorY ?? 2.34
    };
  }

  _getProvinceLiftY(stage = 0) {
    const tileTopY = this._getLayoutHeights().tileTopY ?? 2.45;
    if (stage >= 3) return tileTopY + 3.0;
    if (stage === 2) return tileTopY + 2.3;
    if (stage === 1) return tileTopY + 1.7;
    return tileTopY + 1.1;
  }

  _applyLayoutHeightsToLoadedModels() {
    const h = this._getLayoutHeights();
    this._drumCamTarget.set(DRUM_CENTER.x, h.drumCenterY + 0.8, DRUM_CENTER.z);
    this._drumCamPos.set(DRUM_CENTER.x, h.drumCenterY + 18.8, DRUM_CENTER.z + 0.9);

    if (this.drumRoot) {
      this.drumRoot.position.y = h.drumCenterY;
      this.drumRig?.attach(this.drumRoot, { ...DRUM_CENTER, y: h.drumCenterY });
    }

    for (const d of this.provinceDiorama.values()) {
      d.restY = h.provinceRestY;
      d.seaWellY = h.seaWellY;
      if (!d.owned) {
        d.currentY = h.provinceRestY;
        d.targetY = h.provinceRestY;
        d.mesh.position.y = h.provinceRestY;
      } else {
        d.targetY = this._getProvinceLiftY(d.stage);
      }
      if (d.shadowPlane) d.shadowPlane.position.y = h.seaWellY + 0.03;
      if (d.haloPlane) d.haloPlane.position.y = h.seaWellY + 0.055;
    }
  }

  _getFocusTokenForPov(movingPlayerId = null) {
    if (this.pinnedPlayerId && this.tokenVisuals.has(this.pinnedPlayerId)) {
      return this.tokenVisuals.get(this.pinnedPlayerId);
    }
    if (movingPlayerId && this.tokenVisuals.has(movingPlayerId)) {
      return this.tokenVisuals.get(movingPlayerId);
    }
    if (this._activePlayerId && this.tokenVisuals.has(this._activePlayerId)) {
      return this.tokenVisuals.get(this._activePlayerId);
    }
    const localId = this.callbacks.getLocalPlayerId?.();
    if (localId && this.tokenVisuals.has(localId)) {
      return this.tokenVisuals.get(localId);
    }
    return this.tokenVisuals.values().next().value || null;
  }

  _computeBoardForwardDir(nodeId) {
    const vis = this.nodeVisuals.get(nodeId);
    const nextId = vis?.node?.nextNodes?.[0];
    const nextVis = nextId ? this.nodeVisuals.get(nextId) : null;
    if (vis && nextVis) {
      const dx = nextVis.node.coords.x - vis.node.coords.x;
      const dz = nextVis.node.coords.z - vis.node.coords.z;
      const len = Math.hypot(dx, dz);
      if (len > 0.01) {
        return new THREE.Vector3(dx / len, 0, dz / len);
      }
    }
    return new THREE.Vector3(-1, 0, 0);
  }

  /** Phần màn hình bị giao diện che (tỉ lệ 0..1), để đặt bàn cờ vào giữa vùng còn trống. */
  setUiInsets({ top = 0, bottom = 0 } = {}) {
    this._uiInset = { top, bottom };
    if (['overview', 'topdown'].includes(this.cameraMode)) this.setCameraMode(this.cameraMode, false);
  }

  _viewFrame() {
    const w = this.container?.clientWidth || window.innerWidth || 1280;
    const h = this.container?.clientHeight || window.innerHeight || 720;
    const inset = this._uiInset || { top: 0.05, bottom: 0.05 };
    return { w, h, aspect: w / Math.max(1, h), padTop: inset.top + 0.012, padBottom: inset.bottom + 0.012, fov: this.camera?.fov || 35 };
  }

  /** Lùi máy đúng khoảng cách để các điểm nằm trọn trong khung, rồi dời tâm về giữa vùng trống. */
  _framePoints(points, dir, { target = [0, 1, 0], padX = 0.02, shift = null } = {}) {
    const f = this._viewFrame();
    const t = new THREE.Vector3(...target);
    let d = 100;
    for (let i = 0; i < 3; i++) {
      d = fitDistance(points, t, dir, { ...f, padX });
      const visH = 2 * d * Math.tan(THREE.MathUtils.degToRad(f.fov / 2));
      const want = ((f.padBottom - f.padTop) / 2) * visH;
      if (shift) t.set(...target).addScaledVector(shift, -want);
    }
    return { pos: t.clone().addScaledVector(dir, d).toArray(), target: t.toArray() };
  }

  _computeOverviewCamera() {
    const { aspect } = this._viewFrame();
    // Ngang: nhìn chéo góc như ngồi cạnh bàn. Dọc: quay thẳng cạnh Nam để bàn cờ choán hết bề ngang.
    const portrait = THREE.MathUtils.clamp((1.2 - aspect) / 0.4, 0, 1);
    const az = THREE.MathUtils.lerp(Math.PI / 4, 0, portrait);
    // Màn hình càng dẹt thì hạ máy thấp hơn để bàn cờ lớn thêm
    const flat = THREE.MathUtils.clamp((aspect - 1.75) / 0.4, 0, 1);
    const el = THREE.MathUtils.degToRad(THREE.MathUtils.lerp(35.3 - 5.5 * flat, 63, portrait));
    const dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
    const e = 27.6;
    const pts = [[-e, 0, -e], [e, 0, -e], [-e, 0, e], [e, 0, e], [-e, 2.6, -e], [e, 2.6, -e]].map((q) => new THREE.Vector3(...q));
    // Thấy luôn chồng xu trên hai thảm gần; màn hình thấp thì ưu tiên bàn cờ lớn
    if (portrait < 0.5 && this._viewFrame().h > 540) pts.push(new THREE.Vector3(2, 0, 35), new THREE.Vector3(35, 0, 2));
    return this._framePoints(pts, dir, { target: [0, 1, 0], shift: new THREE.Vector3(-Math.sin(az), 0, -Math.cos(az)).multiplyScalar(1 / Math.sin(el)) });
  }

  _computeTopDownCamera() {
    const { aspect } = this._viewFrame();
    const el = THREE.MathUtils.degToRad(87);
    const dir = new THREE.Vector3(0, Math.sin(el), Math.cos(el));
    const ex = aspect < 1 ? 27.6 : 34;
    const ez = aspect < 1 ? 34 : 28.4;
    const pts = [[-ex, 1, -ez], [ex, 1, -ez], [-ex, 1, ez], [ex, 1, ez]].map((q) => new THREE.Vector3(...q));
    return this._framePoints(pts, dir, { target: [0, 1.5, 0], shift: new THREE.Vector3(0, 0, -1) });
  }

  setCameraMode(mode, isUserClick = true) {
    this.cameraMode = mode;
    if (isUserClick) {
      this._userCameraMode = mode;
      this._userCameraHoldUntil = 0;
      this._wasDrumZooming = false;
      this._savedCamBeforeDrum = null;
      this._drumZoomReturnAt = 0;
      this._preFocusState = null;
      this._preFocusHoldUntil = 0;
    }
    if (mode === 'topdown') {
      const td = this._computeTopDownCamera();
      this._desiredStaticCam = true;
      this._provinceFocusUntil = 0;
      this._smoothFocusUntil = 0;
      this._actionHoldUntil = 0;
      this._staticCamTarget.set(...td.target);
      this._staticCamPos.set(...td.pos);
    } else if (mode === 'overview') {
      const ov = this._computeOverviewCamera();
      this._desiredStaticCam = true;
      this._provinceFocusUntil = 0;
      this._smoothFocusUntil = 0;
      this._actionHoldUntil = 0;
      this._staticCamTarget.set(...ov.target);
      this._staticCamPos.set(...ov.pos);
    } else {
      this._desiredStaticCam = false;
      if (mode === 'pov') {
        const focusTv = this._getFocusTokenForPov();
        if (focusTv) {
          this._povForwardDir.copy(this._computeBoardForwardDir(focusTv.nodeId));
        }
      } else {
        this.focusPlayerSmooth(this._activePlayerId || this.callbacks.getLocalPlayerId?.());
      }
    }
  }

  /**
   * Đặt nhanh góc camera chuẩn để kiểm thử trực quan bàn 56 ô từ nhiều góc.
   */
  setDebugCameraView(view = 'topdown') {
    const td = this._computeTopDownCamera();
    const ov = this._computeOverviewCamera();
    const views = {
      topdown: td,
      overview: ov,
      drum: { pos: [DRUM_CENTER.x, 19.4, DRUM_CENTER.z + 0.9], target: [DRUM_CENTER.x, 1.4, DRUM_CENTER.z] },
      south: { pos: [0, 21, 41], target: [0, 1.8, 22] },
      west: { pos: [-41, 21, 0], target: [-22, 1.8, 0] },
      north: { pos: [0, 21, -41], target: [0, 1.8, -22] },
      east: { pos: [41, 21, 0], target: [22, 1.8, 0] },
      jail: { pos: [-29, 13, 29], target: [-22.2, 2.4, 22.2] }
    };
    const v = views[view] || views.topdown;
    this.cameraMode = view === 'topdown' ? 'topdown' : 'overview';
    this._userCameraMode = this.cameraMode;
    this._desiredStaticCam = false;
    this._wasDrumZooming = false;
    this._savedCamBeforeDrum = null;
    this._drumZoomReturnAt = 0;
    this._actionHoldUntil = 0;
    this._provinceFocusUntil = 0;
    this._preFocusState = null;
    this._userCameraHoldUntil = performance.now() + 60000;
    this.camera.position.set(...v.pos);
    this.controls.target.set(...v.target);
    this.controls.update();
    return { view, pos: v.pos, target: v.target };
  }

  setSpectateOthers(enabled) {
    this.spectateOthers = Boolean(enabled);
  }

  setAutoZoomDrum(enabled) {
    this.autoZoomDrum = Boolean(enabled);
  }

  setPinnedPlayer(playerId) {
    this.pinnedPlayerId = playerId || null;
    if (this.pinnedPlayerId) {
      const keepPov = this._userCameraMode === 'pov';
      this.cameraMode = keepPov ? 'pov' : 'cinematic';
      this._userCameraMode = this.cameraMode;
      this._desiredStaticCam = false;
      this._userCameraHoldUntil = 0;
      const tv = this.tokenVisuals.get(this.pinnedPlayerId);
      if (tv) {
        this.followTargetPos.copy(tv.mesh.position);
        if (keepPov) this._povForwardDir.copy(this._computeBoardForwardDir(tv.nodeId));
      }
    }
  }

  focusNode(nodeId) {
    const d = this.provinceDiorama.get(nodeId);
    const vis = this.nodeVisuals.get(nodeId);
    if (d && d.owned) {
      this._provinceFocusTarget.copy(d.mesh.position).setY(d.currentY + 0.3);
      this._provinceFocusUntil = performance.now() + 1200;
    } else if (vis) {
      this._provinceFocusTarget.set(vis.node.coords.x, 2.2, vis.node.coords.z);
      this._provinceFocusUntil = performance.now() + 1200;
    }
  }

  /** Đưa máy tới mảnh tỉnh trên bản đồ (bấm lễ hội trong bảng lịch). */
  lookAtProvince(id) {
    const d = this.provinceDiorama.get(id);
    if (!d) return;
    const t = new THREE.Vector3(d.curX + (d.localCenterX || 0), d.currentY + 0.6, d.curZ + (d.localCenterZ || 0));
    if (['overview', 'topdown'].includes(this.cameraMode)) {
      this._staticCamTarget.copy(t);
      this._staticCamPos.set(t.x + 3.5, t.y + 11.5, t.z + 12.5 * this._portraitK());
      this._desiredStaticCam = true;
    } else {
      this._provinceFocusTarget.copy(t);
      this._provinceFocusUntil = performance.now() + 3200;
    }
  }

  _shouldFollowPlayer(playerId) {
    if (!playerId) return false;
    if (this.pinnedPlayerId) return playerId === this.pinnedPlayerId;
    const localId = this.callbacks.getLocalPlayerId?.();
    if (localId && playerId === localId) return true;
    return Boolean(this.spectateOthers);
  }

  _syncTileHighlightVisuals() {
    for (const [id, vis] of this.nodeVisuals.entries()) {
      const inspected = id === this.inspectedNodeId;
      const hovered = !inspected && id === this._hoveredNodeId;
      const show = inspected || hovered;
      vis.labelDiv.classList.toggle('is-active', inspected);
      vis.labelDiv.style.opacity = inspected ? '1' : hovered ? '0.92' : '0';
      vis.labelDiv.style.visibility = show ? 'visible' : 'hidden';
      if (vis.selectRing) {
        vis.selectRing.visible = show;
        if (vis.selectRingMat) {
          vis.selectRingMat.color.setHex(inspected ? 0x38bdf8 : 0xfacc15);
          vis.selectRingMat.opacity = inspected ? 0.94 : 0.72;
        }
      }
    }
    for (const [pid, d] of this.provinceDiorama.entries()) {
      d.isHoveredOrSelected = pid === this.inspectedNodeId || pid === this._hoveredNodeId;
    }
  }

  _setHoveredNode(nodeId) {
    const next = nodeId || null;
    if (this._hoveredNodeId === next) return;
    this._hoveredNodeId = next;
    this._syncTileHighlightVisuals();
  }

  setInspectedNode(nodeId) {
    this.inspectedNodeId = nodeId;
    this.weatherRig?.setClearProvince(nodeId);
    this._syncTileHighlightVisuals();
  }

  setTimeOverride(mode) {
    this.timeOverride = mode;
    this.setWeatherAndRound(this._lastWeather, this._lastRound);
  }

  setWeatherAndRound(weather, round, month = null) {
    this._lastWeather = weather || 'sunny';
    this._lastRound = round || 1;
    this._lastMonth = month || this._lastMonth || ((this._lastRound - 1) % 12) + 1;
    const isNight =
      this.timeOverride === 'night' ||
      (this.timeOverride === 'auto' && this._lastRound % 4 === 0);
    const pal = this.preset.palette;
    const lights = this.preset.light || DEFAULT_PRESET.light;

    let lCfg = lights.day;
    let skyHex = pal.sky_day;
    let fogHex = pal.fog_day;

    if (this.timeOverride !== 'night' && weather === 'storm' && this.timeOverride !== 'day') {
      lCfg = lights.storm;
      skyHex = pal.sky_storm;
      fogHex = pal.fog_storm;
    } else if (isNight) {
      lCfg = lights.night;
      skyHex = pal.sky_night;
      fogHex = pal.fog_night;
    }

    this.scene.background.set(skyHex);
    this.scene.fog.color.set(fogHex);
    this.dirLight.color.set(lCfg.sunColor);
    this.dirLight.intensity = lCfg.sunIntensity;
    this.hemiLight.color.set(lCfg.hemiSky);
    this.hemiLight.groundColor.set(lCfg.hemiGround);
    this.hemiLight.intensity = lCfg.hemiIntensity;
    this.scene.environmentIntensity = lCfg.envIntensity;
    this.renderer.toneMappingExposure = lCfg.exposure;

    // Nắng theo mùa: tháng 4–8 gắt và vàng hơn, tháng 11–2 dịu và xanh hơn
    const season = Math.cos(((this._lastMonth - 6) / 12) * Math.PI * 2);
    if (lCfg === lights.day) {
      this.dirLight.intensity *= 1 + 0.1 * season;
      this.dirLight.color.lerp(new THREE.Color(season > 0 ? 0xffd08a : 0xeaf0ff), Math.abs(season) * 0.3);
    }
    this._baseHemi = this.hemiLight.intensity;
    this.stage?.setMood({
      night: isNight,
      storm: weather === 'storm' && !isNight && this.timeOverride !== 'day',
      heat: lCfg === lights.day ? Math.max(0, season) : 0
    });
    this.weatherRig?.setState({ month: this._lastMonth, weather, night: isNight });
    if (this.particlePool?.uniforms) this.particlePool.uniforms.uLight.value = isNight ? 0.5 : 1;
    this.stage?.onEnv?.();
    if (this.fillLight) {
      this.fillLight.intensity = isNight ? 0.08 : (weather === 'storm' ? 0.18 : 0.26);
    }
    if (this.nightLights) {
      this.nightLights.forEach((pl) => {
        pl.intensity = isNight ? 13.5 : 0;
      });
    }
    this.cabinetLedMats.forEach((mat) => {
      mat.emissiveIntensity = isNight ? 1.65 : 0.45;
    });
    this.houseLedMats.forEach((mat) => {
      mat.emissiveIntensity = isNight ? 1.9 : 0.95;
    });
    if (this.bloomPass) {
      this.bloomPass.strength = isNight ? 0.42 : (this.preset.post?.bloomStrength ?? 0.14);
    }
  }

  async _loadCardManifest() {
    if (Object.keys(this.cardManifest).length > 0) return;
    try {
      const res = await fetch('./assets/card_manifest.json?v=62');
      if (res.ok) {
        const raw = await res.json();
        const norm = (u) => {
          if (typeof u !== 'string' || !u) return u;
          const rel = u.startsWith('/') ? `.${u}` : u;
          return rel.includes('?') ? rel : `${rel}?v=62`;
        };
        const normalized = {};
        for (const [k, v] of Object.entries(raw || {})) {
          normalized[k] = {
            ...v,
            cardUrl: norm(v?.cardUrl),
            tileUrl: norm(v?.tileUrl)
          };
        }
        this.cardManifest = normalized;
      }
    } catch {
      this.cardManifest = {};
    }
  }

  _loadManifests() {
    this._manifestsPromise ||= Promise.all([this._loadCardManifest(), this._loadLandmarkManifest()]);
    return this._manifestsPromise;
  }

  async _loadLandmarkManifest() {
    try {
      const res = await fetch('./data/landmark_models_manifest.json?v=62');
      if (res.ok) {
        const data = await res.json();
        this.landmarkManifest = {
          landmarks: data?.landmarks || {},
          specials: data?.specials || {}
        };
      }
    } catch {
      this.landmarkManifest = { landmarks: {}, specials: {} };
    }
  }

  _getLandmarkTemplate(url, priority = LOAD_PRIORITY.landmark) {
    if (!url) return Promise.resolve(null);
    if (this._landmarkGlbCache.has(url)) {
      // Khối đang chờ tải trước mà nay cần ngay thì đẩy lên đầu hàng
      const waiting = this._glbQueue.find((j) => j.url === url);
      if (waiting && waiting.priority > priority) { waiting.priority = priority; this._pumpGlbQueue(); }
      return this._landmarkGlbCache.get(url);
    }
    const p = this._loadGlb(url, priority)
      .then((gltf) => {
        const root = gltf?.scene;
        if (!root) return null;
        root.traverse((c) => {
          if (!c.isMesh) return;
          c.castShadow = true;
          c.receiveShadow = true;
          const mName = c.material?.name || '';
          if (mName === 'MAT_LED_WARM' || mName === 'MAT_SKY_LED' || mName === 'MAT_BEACON_RED') {
            c.material = c.material.clone();
            this.houseLedMats.push(c.material);
          }
        });
        return root;
      })
      .catch(() => null);
    this._landmarkGlbCache.set(url, p);
    return p;
  }

  _stripSurroundForMap(root) {
    if (!root) return false;
    const SURROUND_RE = /(^|_)(plinth|plaza|parkground|canal|bank|bankslope|bankquay|roadstrip|seastrip|basehill|sontrahill|templecourtyard|templehall|templedoor|linhungroof|pond|linhchieu|crosswalk|bonsai|pot_|trunk_|topiary|tree|water|lake|island|road|ground|curb|grass|mountainstairs|hoiantree|sontratree|hilltree)/i;
    const toRemove = [];
    let totalMeshes = 0;
    root.traverse((obj) => {
      if (obj.isMesh) totalMeshes++;
      if (obj === root) return;
      const nm = obj.name || '';
      if (
        nm === 'ENV_SURROUND' ||
        nm.startsWith('ENV_SURROUND') ||
        nm.startsWith('PLINTH_') ||
        nm.startsWith('SURROUND_') ||
        SURROUND_RE.test(nm)
      ) {
        toRemove.push(obj);
      }
    });
    if (toRemove.length === 0) return false;
    const removeSet = new Set(toRemove);
    let survivingMeshes = 0;
    root.traverse((obj) => {
      if (!obj.isMesh) return;
      let cur = obj;
      let dropped = false;
      while (cur && cur !== root) {
        if (removeSet.has(cur)) {
          dropped = true;
          break;
        }
        cur = cur.parent;
      }
      if (!dropped) survivingMeshes++;
    });
    if (totalMeshes > 0 && survivingMeshes === 0) return false;
    for (const obj of toRemove) {
      obj.parent?.remove(obj);
    }
    return true;
  }

  _createFittedProceduralLandmark(houseKey, fitFootprint = 0.45, fitMaxHeight = 0.85, nodeId = '') {
    const inst = this._cloneKit(houseKey);
    inst.position.set(0, 0, 0);
    inst.rotation.set(0, 0, 0);
    inst.scale.setScalar(1);
    inst.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(inst);
    if (!box.isEmpty()) {
      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());
      let s = fitFootprint > 0 ? fitFootprint / Math.max(size.x, size.z, 0.05) : 0.35;
      if (fitMaxHeight > 0) {
        s = Math.min(s, fitMaxHeight / Math.max(size.y, 0.05));
      }
      inst.scale.setScalar(s);
      inst.position.set(-center.x * s, -box.min.y * s, -center.z * s);
    }
    inst.traverse((c) => {
      if (nodeId) c.userData.nodeId = nodeId;
    });
    return inst;
  }

  async _mountRealModelIntoSlot(container, url, targetScale = 1.0, nodeId = '', options = {}) {
    if (!container || !url) return false;
    const mapCoreOnly = !!options?.mapCoreOnly;
    const fitFootprint = Number(options?.fitFootprint || 0);
    const fitMaxHeight = Number(options?.fitMaxHeight || 0);
    const pendingKey = `${url}|${mapCoreOnly ? 'core' : 'full'}|${fitFootprint || targetScale}|${fitMaxHeight}`;
    if (container.userData.mountedRealKey === pendingKey) return true;
    container.userData.pendingModelUrl = url;
    container.userData.pendingModelKey = pendingKey;
    const tpl = await this._getLandmarkTemplate(url, options?.priority);
    if (!tpl || container.userData.pendingModelKey !== pendingKey) return false;
    while (container.children.length > 0) {
      container.remove(container.children[0]);
    }
    // Lược cảnh quan (nếu đặt lên bản đồ) rồi gộp lưới theo vật liệu; làm một lần, các lần sau dùng chung
    const packedKey = `${url}|${mapCoreOnly ? 'core' : 'full'}`;
    if (!this._packedLandmarks.has(packedKey)) {
      const src = tpl.clone(true);
      if (mapCoreOnly) this._stripSurroundForMap(src);
      flattenPlainMaterials(src);
      this._packedLandmarks.set(packedKey, addShadowProxy(mergeByMaterial(src)));
    }
    const inst = this._packedLandmarks.get(packedKey).clone(true);
    if (mapCoreOnly) {
      inst.position.set(0, 0, 0);
      inst.rotation.set(0, 0, 0);
      inst.scale.setScalar(1);
      inst.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(inst);
      if (!box.isEmpty()) {
        const size = box.getSize(new THREE.Vector3());
        const center = box.getCenter(new THREE.Vector3());
        let s = fitFootprint > 0
          ? fitFootprint / Math.max(size.x, size.z, 0.05)
          : targetScale;
        if (fitMaxHeight > 0) {
          s = Math.min(s, fitMaxHeight / Math.max(size.y, 0.05));
        }
        inst.scale.setScalar(s);
        inst.position.set(-center.x * s, -box.min.y * s, -center.z * s);
      } else {
        inst.scale.setScalar(targetScale);
      }
    } else {
      inst.scale.setScalar(targetScale);
    }
    inst.traverse((c) => {
      if (nodeId) c.userData.nodeId = nodeId;
    });
    container.add(inst);
    container.userData.mountedRealUrl = url;
    container.userData.mountedRealKey = pendingKey;
    return true;
  }

  async _loadLiftedProvinceLayout() {
    if (this._liftedLayoutData) return this._liftedLayoutData;
    if (this._liftedLayoutPromise) return this._liftedLayoutPromise;
    this._liftedLayoutPromise = fetch('./data/province_lifted_layout.json?v=61')
      .then((res) => (res.ok ? res.json() : null))
      .catch(() => null)
      .then((data) => {
        if (data?.provinces) this._liftedLayoutData = data;
        return this._liftedLayoutData;
      });
    return this._liftedLayoutPromise;
  }

  async loadBoard(boardGraph) {
    this.boardMeta = boardGraph.meta;
    this.boardNodes = boardGraph.nodes;

    await Promise.all([
      this._loadManifests(),
      this._loadLiftedProvinceLayout(),
      this._loadTerrainGlb(),
      this._loadHousesKitGlb(),
      this._loadTokenTemplatesGlb()
    ]);

    this._applyLayoutHeightsToLoadedModels();

    if (this.drumDialMesh && this.boardMeta?.dice?.segments) {
      const updatedDial = createDrumDialTexture(
        this.boardMeta.dice.segments,
        this.boardMeta.dice.doubleSlots || [0, 3]
      );
      this.drumDialMesh.material.map?.dispose();
      this.drumDialMesh.material.map = updatedDial;
      this.drumDialMesh.material.needsUpdate = true;
    }

    this._buildBoardTiles56();
    this._syncWeatherAnchors();
    this.setInspectedNode(this.inspectedNodeId);
    this.setWeatherAndRound(this._lastWeather, this._lastRound);
  }

  /** Chờ bàn cờ và sa bàn tải xong (tối đa `ms`), dùng cho những thứ hiện sau cũng được. */
  _boardFirst(ms) {
    return new Promise((resolve) => {
      const t = setTimeout(resolve, ms);
      // Đợi hết lượt khởi tạo rồi mới nối vào, vì phòng được gọi trước khi bàn cờ bắt đầu tải
      setTimeout(() => {
        const board = this._starterPromise || new Promise((r) => { this._onTerrainStart = r; });
        board.then(() => { clearTimeout(t); resolve(); }, resolve);
      }, 0);
    });
  }

  /**
   * Tải một khối 3D theo thứ tự ưu tiên: bàn cờ, quân cờ trước; phòng và ô xa quân cờ sau.
   * Chỉ mở vài đường tải cùng lúc để thứ cần trước không bị chia băng thông với thứ cần sau.
   */
  _loadGlb(url, priority = LOAD_PRIORITY.board) {
    return new Promise((resolve, reject) => {
      this._glbQueue.push({ url, priority, resolve, reject });
      this._pumpGlbQueue();
    });
  }

  _pumpGlbQueue() {
    while (this._glbActive < 6 && this._glbQueue.length) {
      let best = 0;
      for (let i = 1; i < this._glbQueue.length; i++) if (this._glbQueue[i].priority < this._glbQueue[best].priority) best = i;
      const job = this._glbQueue[best];
      // Hàng hoá không gấp chỉ dùng tối đa 4 đường, chừa chỗ cho khối vừa mua
      if (job.priority >= LOAD_PRIORITY.special && this._glbActive >= 4) return;
      this._glbQueue.splice(best, 1);
      this._glbActive++;
      const done = () => { this._glbActive--; this._pumpGlbQueue(); };
      // Chỉ giữ đường tải trong lúc truyền dữ liệu; giải nén và dựng lưới chạy ngoài hàng đợi
      fetch(job.url)
        .then((res) => {
          if (!res.ok) throw new Error(`${job.url}: ${res.status}`);
          return res.arrayBuffer();
        })
        .finally(done)
        .then((buf) => this.gltfLoader.parseAsync(buf, THREE.LoaderUtils.extractUrlBase(job.url)))
        .then(job.resolve, job.reject);
    }
  }

  /** Địa chỉ khối theo danh mục; máy yếu dùng bản nhẹ. Đã chọn bản nào thì giữ bản đó cả ván. */
  _modelUrl(entry) {
    if (!entry?.url) return '';
    entry.chosenUrl ||= this.liteModels && entry.lite ? entry.lite : `${entry.url}?v=${entry.version || 1}`;
    return entry.chosenUrl;
  }

  /** Quân cờ vừa bắt đầu đi: tải trước khối của ô sắp tới để mua xong là hiện ngay. */
  _prefetchLandmarkAt(nodeId) {
    const vis = this.nodeVisuals.get(nodeId);
    if (vis?.node?.type !== 'province') return;
    const next = Math.min(3, (vis.stageLevel || 0) + 1);
    const url = this._modelUrl(this.landmarkManifest?.landmarks?.[`${nodeId}_l${next}`]);
    if (url) this._getLandmarkTemplate(url, LOAD_PRIORITY.prefetch);
  }

  /** Ô chức năng gần quân cờ được tải trước; lúc đầu ván mọi quân ở ô Khởi Hành. */
  _specialPriority(node) {
    const total = this.boardNodes.length || 56;
    const at = [...this.tokenVisuals.values()].map((tv) => this.nodeVisuals.get(tv.nodeId)?.node?.boardIndex).filter(Number.isFinite);
    const from = at.length ? at : [0];
    const steps = Math.min(...from.map((i) => Math.abs((node.boardIndex || 0) - i)).map((d) => Math.min(d, total - d)));
    return LOAD_PRIORITY.special + steps / 100;
  }

  async _loadTerrainGlb() {
    if (this._terrainPromise) return this._terrainPromise;
    this._terrainLoaded = true;
    this._terrainPromise = Promise.all([
      this._loadBoardTableBase(),
      this._loadVietnamDioramaGlb(),
      this._loadBronzeDrumGlb()
    ]);
    // Người chơi còn đang ở sảnh: tải luôn quân cờ và nhà mẫu để bấm "Chơi" là vào bàn ngay
    this._starterPromise = Promise.all([this._terrainPromise, this._loadTokenTemplatesGlb(), this._loadHousesKitGlb(), this._loadManifests()]);
    this._onTerrainStart?.(this._starterPromise);
    return this._terrainPromise;
  }

  /** Bộ vật liệu sa bàn (tạo khi cần); máy tính có thẻ đồ hoạ rời dùng ảnh 4096. */
  _getTerrain() {
    if (!this.terrain) {
      const mobile = matchMedia?.('(pointer: coarse)')?.matches;
      this.terrain = new Terrain3D(this.renderer, { high: !mobile && this.quality !== 'low' && (navigator.deviceMemory || 8) >= 8 });
    }
    return this.terrain;
  }

  _createGoldStarBeacon(center) {
    const grp = new THREE.Group();
    grp.position.set(center.x, Math.max(center.y + 0.16, 0.74), center.z);

    const starShape = new THREE.Shape();
    const outerR = 0.56;
    const innerR = 0.24;
    for (let i = 0; i < 10; i++) {
      const r = i % 2 === 0 ? outerR : innerR;
      const a = (Math.PI * i) / 5 - Math.PI / 2;
      const sx = Math.cos(a) * r;
      const sy = Math.sin(a) * r;
      if (i === 0) starShape.moveTo(sx, sy);
      else starShape.lineTo(sx, sy);
    }
    starShape.closePath();

    const starGeo = new THREE.ExtrudeGeometry(starShape, { depth: 0.1, bevelEnabled: false });
    starGeo.rotateX(-Math.PI / 2);
    const starMat = new THREE.MeshStandardMaterial({
      color: 0xfacc15,
      emissive: 0xd97706,
      emissiveIntensity: 0.55,
      metalness: 0.6,
      roughness: 0.25
    });
    const starMesh = new THREE.Mesh(starGeo, starMat);
    starMesh.castShadow = false;
    grp.add(starMesh);

    const haloGeo = new THREE.RingGeometry(0.62, 0.78, 28);
    haloGeo.rotateX(-Math.PI / 2);
    const haloMat = new THREE.MeshBasicMaterial({
      color: 0xfde047,
      transparent: true,
      opacity: 0.55,
      side: THREE.DoubleSide,
      depthWrite: false
    });
    const haloMesh = new THREE.Mesh(haloGeo, haloMat);
    haloMesh.position.y = -0.02;
    grp.add(haloMesh);

    this.scene.add(grp);
    this._sovereigntyStarBeacons.push({ grp, haloMesh, haloMat });
    this._sovereigntyGlowMats.push(haloMat);
    return grp;
  }

  _attachSovereigntyLabels(archipelagoMeshes) {
    for (const item of this.sovereigntyLabels) {
      item.anchor?.parent?.remove(item.anchor);
    }
    for (const sb of this._sovereigntyStarBeacons) {
      this.scene.remove(sb.grp);
      sb.grp.traverse((o) => {
        if (o.isMesh) {
          o.geometry?.dispose();
          o.material?.dispose();
        }
      });
    }
    this._sovereigntyStarBeacons = [];
    this._sovereigntyGlowMats = [];
    this.sovereigntyLabels = [];
    this.archipelagoAnchors.clear();

    const defs = [
      { key: 'HOANG_SA_ISLANDS', text: 'Q.đ. Hoàng Sa (Việt Nam)' },
      { key: 'TRUONG_SA_ISLANDS', text: 'Q.đ. Trường Sa (Việt Nam)' }
    ];
    for (const d of defs) {
      const mesh = archipelagoMeshes.get(d.key);
      if (!mesh) continue;
      mesh.updateWorldMatrix(true, false);
      const box = new THREE.Box3().setFromObject(mesh);
      const center = new THREE.Vector3();
      box.getCenter(center);

      this._createGoldStarBeacon(center);

      const div = document.createElement('div');
      div.className = 'sovereignty-label';
      div.textContent = d.text;
      const obj = new CSS2DObject(div);
      obj.position.set(center.x, Math.max(center.y + 0.72, 1.32), center.z);
      this.scene.add(obj);
      this.archipelagoAnchors.set(d.key, { mesh, anchor: obj, div, text: d.text });
      this.sovereigntyLabels.push({ key: d.key, anchor: obj, div, text: d.text });
    }
  }

  getSovereigntyMarkersStatus() {
    const rect = this.renderer.domElement.getBoundingClientRect();
    const minTop = rect.width <= 640 ? 94 : 56;
    const maxBottom = Math.max(minTop + 40, rect.height - 134);
    const insetEl = document.getElementById('sovereignty-inset');
    const insetVisible = Boolean(insetEl && !insetEl.classList.contains('hidden'));
    const hudZones = [];
    for (const sel of ['.hud-top', '#players-dock', '#ticker-dock', '#action-bar', '#phase-guide']) {
      const el = document.querySelector(sel);
      if (!el || el.classList.contains('hidden')) continue;
      const r = el.getBoundingClientRect();
      if (r.width > 0 && r.height > 0) hudZones.push(r);
    }
    const intersectsHud = (r) =>
      hudZones.some((hz) => r.left < hz.right && r.right > hz.left && r.top < hz.bottom && r.bottom > hz.top);

    return this.sovereigntyLabels.map((item) => {
      const wp = item.anchor.position.clone();
      const proj = wp.project(this.camera);
      const sx = (proj.x * 0.5 + 0.5) * rect.width;
      const sy = (-proj.y * 0.5 + 0.5) * rect.height;
      const vx = rect.left + sx;
      const vy = rect.top + sy;
      const virtualRect = {
        left: vx - 80,
        right: vx + 80,
        top: vy - 12,
        bottom: vy + 12
      };
      const hudOverlap = intersectsHud(virtualRect);
      const in3dView =
        proj.z >= -1 &&
        proj.z <= 1 &&
        sx >= 82 &&
        sx <= rect.width - 82 &&
        sy >= minTop &&
        sy <= maxBottom &&
        !hudOverlap;
      const chipSelector =
        item.key === 'HOANG_SA_ISLANDS' ? '[data-inset-arch="hoang_sa"]' : '[data-inset-arch="truong_sa"]';
      const chipEl = insetVisible && insetEl ? insetEl.querySelector(chipSelector) : null;
      const chipOk = Boolean(chipEl && chipEl.textContent?.trim() === item.text);
      return {
        key: item.key,
        text: item.text,
        inView: in3dView,
        in3dView,
        insetVisible: chipOk,
        visible: in3dView || chipOk,
        hudOverlap,
        x: Math.round(sx),
        y: Math.round(sy)
      };
    });
  }

  _updateSovereigntyOverlay() {
    if (!this.sovereigntyLabels.length) return;
    const status = this.getSovereigntyMarkersStatus();
    const bothIn3d = status.length >= 2 && status.every((s) => s.in3dView);
    const forceInset = ['cinematic', 'pov'].includes(this.cameraMode);
    const showInset = forceInset || !bothIn3d;

    for (const sl of this.sovereigntyLabels) {
      if (!sl.div) continue;
      sl.div.style.visibility = showInset ? 'hidden' : 'visible';
      sl.div.style.opacity = showInset ? '0' : '1';
      sl.div.style.marginTop = '0px';
    }

    if (this._lastInsetShown !== showInset) {
      this._lastInsetShown = showInset;
      this.callbacks.onSovereigntyStatus?.({ showInset, bothIn3d, markers: status });
    }
  }

  async _loadBoardTableBase() {
    const terrain = this._getTerrain();
    const playmatTex = createPlaymatTexture(this.currencyLabel);
    const chanceTex = createCardFaceTexture('HÀNH TRÌNH', 'backpack', '#C8102E');
    const chestTex = createCardFaceTexture('LỄ HỘI', 'lantern', '#2D6C8F');

    try {
      const gltf = await this._loadGlb('./models/board_tabletop_56.glb?v=61');
      const archipelagoMeshes = new Map();
      gltf.scene.traverse((obj) => {
        if (!obj.isMesh) return;
        obj.castShadow = true;
        obj.receiveShadow = true;

        if (obj.name === 'JAIL_BARS_MESH') {
          obj.visible = false;
          obj.castShadow = false;
          obj.receiveShadow = false;
          return;
        }

        if (obj.name === 'TABLETOP_SLAB') {
          obj.castShadow = false;
          applyBoxUV(obj, 72, { mitre: false });
          obj.material = this.stage.plankWood();
        } else if (['CABINET_WOOD_DARK', 'INNER_WALL_WOOD', 'TILE_FRAMES_56'].includes(obj.name)) {
          applyBoxUV(obj, 9);
          obj.material = this.stage.fineWood({ color: 0x9a7058 });
        } else if (['CABINET_DECK_RING', 'COLONNADE_ARCHES', 'CARD_CHANCE_TRAY', 'CARD_CHEST_TRAY', 'PLAYMATS_WOOD_FRAME'].includes(obj.name)) {
          applyBoxUV(obj, 8);
          obj.material = this.stage.fineWood({ color: 0xe0b890 });
        } else if (obj.name === 'TILE_SOCKETS_FLOOR') {
          applyBoxUV(obj, 7);
          obj.material = this.stage.fineWood({ color: 0xcaa07c });
        } else if (obj.material?.name === 'MAT_BRASS_TRIM') {
          applyBoxUV(obj, 6);
          obj.material = this.stage.brass();
        } else if (obj.name === 'PLAYMATS_FELT_PAD') {
          obj.castShadow = false;
          obj.material = this.stage.felt(playmatTex);
          {
            const pos = obj.geometry.attributes.position;
            const uv1 = new Float32Array(pos.count * 2);
            for (let i = 0; i < pos.count; i++) {
              uv1[i * 2] = pos.getX(i) / 3;
              uv1[i * 2 + 1] = pos.getZ(i) / 3;
            }
            obj.geometry.setAttribute('uv1', new THREE.BufferAttribute(uv1, 2));
          }
        } else if (obj.name === 'CENTER_SEA_WELL') {
          obj.castShadow = false;
          obj.material = terrain.sea();
        } else if (obj.name === 'INDOCHINA_LAND' || obj.name === 'INDOCHINA_PLATEAU') {
          obj.visible = false; // thay bằng đất láng giềng dựng từ số liệu độ cao (sa_ban_nen.glb)
          obj.castShadow = false;
        } else if (obj.name === 'HOANG_SA_ISLANDS' || obj.name === 'TRUONG_SA_ISLANDS') {
          obj.material = terrain.land();
          archipelagoMeshes.set(obj.name, obj);
        } else if (obj.name === 'CARD_CHANCE_TOP') {
          obj.material = new THREE.MeshStandardMaterial({ map: chanceTex, roughness: 0.84, metalness: 0.0, envMapIntensity: 0.20, side: THREE.DoubleSide });
        } else if (obj.name === 'CARD_CHEST_TOP') {
          obj.material = new THREE.MeshStandardMaterial({ map: chestTex, roughness: 0.84, metalness: 0.0, envMapIntensity: 0.20, side: THREE.DoubleSide });
        } else if (obj.material?.name === 'MAT_LED_WARM') {
          obj.material = obj.material.clone();
          obj.castShadow = false;
          this.cabinetLedMats.push(obj.material);
        } else if (obj.material) {
          obj.material = obj.material.clone();
          if ((obj.material.metalness || 0) >= 0.45) {
            obj.material.roughness = Math.max(obj.material.roughness ?? 0.35, 0.44);
            obj.material.envMapIntensity = 0.48;
          } else {
            obj.material.roughness = Math.max(obj.material.roughness ?? 0.70, 0.80);
            obj.material.metalness = Math.min(obj.material.metalness ?? 0.0, 0.03);
            obj.material.envMapIntensity = 0.24;
          }
          if (obj.name === 'JAIL_CELL_PAD') {
            obj.material.color.setHex(0x6495ab);
            obj.castShadow = false;
          }
        }
      });
      this.scene.add(gltf.scene);
      this._attachSovereigntyLabels(archipelagoMeshes);
      this._loadGlb('./models/sa_ban_nen.glb?v=61').then((nen) => {
        const mat = terrain.land({ normal: 0.9, env: 0.22 });
        nen.scene.traverse((o) => {
          if (!o.isMesh) return;
          o.material = mat;
          o.castShadow = false;
          o.receiveShadow = true;
          o.raycast = () => {};
        });
        nen.scene.position.y = this._getLayoutHeights().seaWellY;
        this.scene.add(nen.scene);
        this.neighborLand = nen.scene;
      }).catch(() => {
        gltf.scene.traverse((o) => { if (o.name.startsWith('INDOCHINA')) o.visible = true; });
      });
    } catch {
      // Fallback an toàn giữ cấu trúc hộp bàn 52.8 x 52.8
      const fallback = new THREE.Mesh(
        new THREE.BoxGeometry(52.8, 1.55, 52.8),
        new THREE.MeshStandardMaterial({ color: this.preset.palette.wood, roughness: 0.65 })
      );
      fallback.position.y = 0.775;
      fallback.receiveShadow = true;
      this.scene.add(fallback);
    }
  }

  async _loadVietnamDioramaGlb() {
    if (this.provinceGroup) return;
    try {
      const [gltf, liftedData] = await Promise.all([
        this._loadGlb('./models/vietnam_provinces_34.glb?v=61'),
        this._loadLiftedProvinceLayout()
      ]);
      const root = gltf.scene;
      this.provinceGroup = root;
      this._provinceHitMeshes = [];
      const terrain = this._getTerrain();

      let phaseIdx = 0;
      root.traverse((obj) => {
        if (!obj.isMesh || !obj.name.startsWith('PROV_')) return;
        const pid = obj.name.slice(5);
        obj.castShadow = true;
        obj.receiveShadow = true;

        const mat = terrain.land();
        obj.material = mat;
        obj.userData.nodeId = pid;
        this._provinceHitMeshes.push(obj);

        const edgesGeo = terrain.rimLines(obj.geometry);
        const edgeMat = new THREE.LineBasicMaterial({ color: 0xfff0c2, transparent: true, opacity: 0.45 });
        const edges = new THREE.LineSegments(edgesGeo, edgeMat);
        obj.add(edges);

        obj.geometry.computeBoundingBox();
        const bb = obj.geometry.boundingBox;
        const topY = bb ? bb.max.y : 0.38;
        const halfW = bb ? (bb.max.x - bb.min.x) * 0.5 : 0.8;
        const halfD = bb ? (bb.max.z - bb.min.z) * 0.5 : 0.8;
        const bbCx = bb ? (bb.min.x + bb.max.x) * 0.5 : 0;
        const bbCz = bb ? (bb.min.z + bb.max.z) * 0.5 : 0;
        const spanW = Math.min(halfW * 2, halfD * 2);
        const spreadRadius = Math.max(0.75, Math.hypot(halfW, halfD) * 0.68);
        const liftedEntry = liftedData?.provinces?.[pid] || null;
        const localCenterX = liftedEntry?.localCenterX ?? bbCx;
        const localCenterZ = liftedEntry?.localCenterZ ?? bbCz;
        const liftScale = liftedEntry?.liftScale ?? 1.14;

        // Nổi lên và tách theo bố cục kiểm toán 0 chồng lấn để dễ quan sát cả 34 tỉnh
        const baseX = obj.position.x;
        const baseZ = obj.position.z;
        const ringSize = Math.max(1.25, Math.min(2.6, spanW * 1.15));

        const hSpec = this._getLayoutHeights();
        const shadowMat = new THREE.MeshBasicMaterial({
          map: this._blobShadowTex,
          transparent: true,
          opacity: 0,
          depthWrite: false,
          polygonOffset: true,
          polygonOffsetFactor: -1,
          polygonOffsetUnits: -1
        });
        const shadowPlane = new THREE.Mesh(new THREE.PlaneGeometry(ringSize * 1.25, ringSize * 1.25), shadowMat);
        shadowPlane.rotation.x = -Math.PI / 2;
        shadowPlane.position.set(baseX + localCenterX, hSpec.seaWellY + 0.03, baseZ + localCenterZ);
        shadowPlane.visible = false;
        this.scene.add(shadowPlane);

        const haloMat = new THREE.MeshBasicMaterial({
          map: this._haloTex,
          color: 0xf5b82e,
          transparent: true,
          opacity: 0,
          depthWrite: false,
          polygonOffset: true,
          polygonOffsetFactor: -2,
          polygonOffsetUnits: -2
        });
        const haloPlane = new THREE.Mesh(new THREE.PlaneGeometry(ringSize, ringSize), haloMat);
        haloPlane.rotation.x = -Math.PI / 2;
        haloPlane.position.set(baseX + localCenterX, hSpec.seaWellY + 0.055, baseZ + localCenterZ);
        haloPlane.visible = false;
        this.scene.add(haloPlane);

        // Trụ hào quang thanh gọn nối tâm địa lý gốc với mảnh tỉnh nhô cao phóng to
        const pillarMat = terrain.liftBeam();
        const pillarMesh = new THREE.Mesh(terrain.liftBeamGeometry(), pillarMat);
        pillarMesh.raycast = () => {};
        pillarMesh.position.set(baseX + localCenterX, hSpec.seaWellY + 0.5, baseZ + localCenterZ);
        pillarMesh.visible = false;
        this.scene.add(pillarMesh);

        const restY = hSpec.provinceRestY;
        obj.position.y = restY;

        this.provinceDiorama.set(pid, {
          id: pid,
          mesh: obj,
          mat,
          edgeMat,
          shadowPlane,
          shadowMat,
          haloPlane,
          haloMat,
          pillarMesh,
          pillarMat,
          seaWellY: hSpec.seaWellY,
          baseX,
          baseZ,
          curX: baseX,
          curZ: baseZ,
          liftX: liftedEntry?.liftX ?? baseX,
          liftZ: liftedEntry?.liftZ ?? baseZ,
          liftScale,
          localCenterX,
          localCenterZ,
          halfW,
          halfD,
          spreadRadius,
          liftT: 0,
          restY,
          currentY: restY,
          targetY: restY,
          topY,
          mapUv: Terrain3D.centerUv(obj.geometry),
          slotY: [0, 1, 2].map((i) => {
            const sl = liftedEntry?.landmarkSlots?.[i];
            return sl ? Terrain3D.groundY(obj.geometry, sl.x, sl.z, sl.footprint * 0.42) : topY;
          }),
          spanW,
          phase: phaseIdx++ * 0.65,
          owned: false,
          ownerIdx: -1,
          stage: 0,
          mapLandmarks: [null, null, null],
          landmarkSlots: Array.isArray(liftedEntry?.landmarkSlots) ? liftedEntry.landmarkSlots : null,
          isHoveredOrSelected: false
        });
      });

      this._computeLiftedProvinceLayout();
      this.scene.add(root);
      this._syncWeatherAnchors();
    } catch {
      this.provinceGroup = null;
    }
  }

  /** Gắn thời tiết vào 34 mảnh tỉnh và các ô tỉnh quanh bàn. */
  _syncWeatherAnchors() {
    if (!this.provinceDiorama.size || !this.nodeVisuals.size || !this.weatherRig) return;
    const out = { x: 0, y: 0, z: 0 };
    const provinces = Array.from(this.provinceDiorama.values()).map((d) => ({
      id: d.id,
      uv: d.mapUv,
      r: THREE.MathUtils.clamp(Math.sqrt((d.halfW || 1) * (d.halfD || 1)) * 0.95, 0.72, 1.7),
      get: () => {
        const k = d.owned ? d.liftScale || 1.14 : 1;
        out.x = d.curX + (d.localCenterX || 0) * k;
        out.y = d.currentY + (d.topY || 0.3) * k + (d.owned && d.stage > 0 ? 0.55 : 0);
        out.z = d.curZ + (d.localCenterZ || 0) * k;
        return out;
      }
    }));
    const tiles = [];
    const top = this._getLayoutHeights().tileTopY;
    for (const v of this.nodeVisuals.values()) {
      if (v.node.type !== 'province') continue;
      const p = v.node.socketPos || v.node.coords;
      tiles.push({ id: v.node.id, x: p.x, y: top + 0.05, z: p.z });
    }
    this.weatherRig.setAnchors(provinces, tiles);
  }

  _computeLiftedProvinceLayout() {
    const list = Array.from(this.provinceDiorama.values());
    if (!list.length) return;

    const layoutProvs = this._liftedLayoutData?.provinces || null;
    const missing = [];
    for (const d of list) {
      const entry = layoutProvs?.[d.id];
      if (entry && typeof entry.liftX === 'number' && typeof entry.liftZ === 'number') {
        d.liftX = entry.liftX;
        d.liftZ = entry.liftZ;
        if (typeof entry.liftScale === 'number') d.liftScale = entry.liftScale;
        if (typeof entry.localCenterX === 'number') d.localCenterX = entry.localCenterX;
        if (typeof entry.localCenterZ === 'number') d.localCenterZ = entry.localCenterZ;
        if (Array.isArray(entry.landmarkSlots) && entry.landmarkSlots.length === 3) d.landmarkSlots = entry.landmarkSlots;
      } else {
        missing.push(d);
      }
    }
    if (!missing.length) return;

    const cx = list.reduce((s, d) => s + d.baseX, 0) / list.length;
    const cz = list.reduce((s, d) => s + d.baseZ, 0) / list.length;
    const spread = 1.15;
    const states = list.map((d) => {
      const tx = cx + (d.baseX - cx) * spread;
      const tz = cz + (d.baseZ - cz) * spread;
      return { d, tx, tz, lx: tx, lz: tz };
    });

    const obstacles = [
      { x: DRUM_CENTER.x, z: DRUM_CENTER.z, r: 5.5 },
      { x: 7.3, z: -7.7, r: 2.2 },
      { x: 15.6, z: -4.8, r: 2.8 },
      { x: -14.2, z: 8.2, r: 2.8 },
      { x: -8.2, z: 14.2, r: 2.8 }
    ];

    for (let iter = 0; iter < 32; iter++) {
      for (let i = 0; i < states.length; i++) {
        for (let j = i + 1; j < states.length; j++) {
          const a = states[i];
          const b = states[j];
          let dx = b.lx - a.lx;
          let dz = b.lz - a.lz;
          let dist = Math.hypot(dx, dz);
          if (dist < 1e-4) {
            dx = b.d.baseX - a.d.baseX || 0.1;
            dz = b.d.baseZ - a.d.baseZ || 0.1;
            dist = Math.hypot(dx, dz);
          }
          const minGap = (a.d.spreadRadius + b.d.spreadRadius) * 0.96 + 0.35;
          if (dist < minGap) {
            const push = (minGap - dist) * 0.5;
            const nx = dx / dist;
            const nz = dz / dist;
            a.lx -= nx * push;
            a.lz -= nz * push;
            b.lx += nx * push;
            b.lz += nz * push;
          }
        }
      }

      for (const s of states) {
        s.lx += (s.tx - s.lx) * 0.1;
        s.lz += (s.tz - s.lz) * 0.1;
        for (const ob of obstacles) {
          const dx = s.lx - ob.x;
          const dz = s.lz - ob.z;
          const dist = Math.hypot(dx, dz) || 0.01;
          const need = ob.r + s.d.spreadRadius * 0.65;
          if (dist < need) {
            const push = need - dist;
            s.lx += (dx / dist) * push;
            s.lz += (dz / dist) * push;
          }
        }
        const maxX = Math.max(8, 17.8 - s.d.halfW * 1.08);
        const maxZ = Math.max(8, 17.8 - s.d.halfD * 1.08);
        s.lx = Math.max(-maxX, Math.min(maxX, s.lx));
        s.lz = Math.max(-maxZ, Math.min(maxZ, s.lz));
      }
    }

    const missingSet = new Set(missing.map((d) => d.id));
    for (const s of states) {
      if (missingSet.has(s.d.id)) {
        s.d.liftX = s.lx;
        s.d.liftZ = s.lz;
        s.d.liftScale = s.d.liftScale || 1.12;
      }
    }
  }

  getLiftedProvinceSpreadStats() {
    const list = Array.from(this.provinceDiorama.values());
    const meta = this._liftedLayoutData?.meta || null;
    if (list.length < 2) {
      return {
        count: list.length,
        minBaseDist: 0,
        minLiftDist: 0,
        maxShift: 0,
        minTrueGap: meta?.minGap ?? null,
        overlaps: meta?.overlaps ?? null,
        minScale: meta?.minScale ?? null,
        maxScale: meta?.maxScale ?? null,
        minPair: meta?.minPair || ''
      };
    }
    let minBaseDist = Infinity;
    let minLiftDist = Infinity;
    let maxShift = 0;
    let minPair = '';
    for (let i = 0; i < list.length; i++) {
      const a = list[i];
      const ax0 = a.baseX + (a.localCenterX || 0);
      const az0 = a.baseZ + (a.localCenterZ || 0);
      const ax1 = a.liftX + (a.localCenterX || 0) * (a.liftScale || 1);
      const az1 = a.liftZ + (a.localCenterZ || 0) * (a.liftScale || 1);
      const sh = Math.hypot(ax1 - ax0, az1 - az0);
      if (sh > maxShift) maxShift = sh;
      for (let j = i + 1; j < list.length; j++) {
        const b = list[j];
        const bx0 = b.baseX + (b.localCenterX || 0);
        const bz0 = b.baseZ + (b.localCenterZ || 0);
        const bx1 = b.liftX + (b.localCenterX || 0) * (b.liftScale || 1);
        const bz1 = b.liftZ + (b.localCenterZ || 0) * (b.liftScale || 1);
        const db = Math.hypot(ax0 - bx0, az0 - bz0);
        const dl = Math.hypot(ax1 - bx1, az1 - bz1);
        if (db < minBaseDist) minBaseDist = db;
        if (dl < minLiftDist) {
          minLiftDist = dl;
          minPair = `${a.id}<->${b.id}`;
        }
      }
    }
    return {
      count: list.length,
      minBaseDist: +minBaseDist.toFixed(2),
      minLiftDist: +minLiftDist.toFixed(2),
      maxShift: +maxShift.toFixed(2),
      minTrueGap: meta?.minGap ?? null,
      overlaps: meta?.overlaps ?? null,
      minScale: meta?.minScale ?? null,
      maxScale: meta?.maxScale ?? null,
      minPair: meta?.minPair || minPair
    };
  }

  showcaseBatch1Pilot(stageOverrides = {}) {
    const ownership = {
      cuc_bac: { o: 'p1', s: 1, m: false },
      ha_noi: { o: 'p2', s: stageOverrides.ha_noi ?? 3, m: false },
      da_nang: { o: 'p3', s: stageOverrides.da_nang ?? 3, m: false },
      tp_hcm: { o: 'p4', s: stageOverrides.tp_hcm ?? 3, m: false }
    };
    const players = [
      { id: 'p1', colorIdx: 0 },
      { id: 'p2', colorIdx: 1 },
      { id: 'p3', colorIdx: 2 },
      { id: 'p4', colorIdx: 3 }
    ];
    this.syncOwnership(ownership, players, { animateNew: false });
    for (const d of this.provinceDiorama.values()) {
      d.liftT = d.owned ? 1 : 0;
      d.currentY = d.owned ? d.targetY : d.restY;
      d.curX = d.owned ? d.liftX : d.baseX;
      d.curZ = d.owned ? d.liftZ : d.baseZ;
      d.mesh.position.set(d.curX, d.currentY, d.curZ);
      d.mesh.scale.setScalar(d.owned ? (d.liftScale || 1.14) : 1);
    }
    return Object.keys(ownership);
  }

  previewOwnedProvincesForQa(provinceIds = []) {
    const idSet = new Set(Array.isArray(provinceIds) ? provinceIds : []);
    const ownership = {};
    const players = [
      { id: 'p1', colorIdx: 0 },
      { id: 'p2', colorIdx: 1 },
      { id: 'p3', colorIdx: 2 },
      { id: 'p4', colorIdx: 3 }
    ];
    let idx = 0;
    for (const id of idSet) {
      ownership[id] = { o: `p${(idx % 4) + 1}`, s: (idx % 3) + 1, m: false };
      idx += 1;
    }
    this.syncOwnership(ownership, players, { animateNew: false });
    for (const d of this.provinceDiorama.values()) {
      d.liftT = d.owned ? 1 : 0;
      d.currentY = d.owned ? d.targetY : d.restY;
      d.curX = d.owned ? d.liftX : d.baseX;
      d.curZ = d.owned ? d.liftZ : d.baseZ;
      d.mesh.position.set(d.curX, d.currentY, d.curZ);
      d.mesh.scale.setScalar(d.owned ? (d.liftScale || 1.14) : 1);
    }
    return this.getLiftedProvinceSpreadStats();
  }

  async _loadBronzeDrumGlb() {
    try {
      const gltf = await this._loadGlb('./models/bronze_drum_wheel.glb?v=60');
      const drumRoot = gltf.scene;
      this.drumRoot = drumRoot;
      const drumY = this._getLayoutHeights().drumCenterY;
      drumRoot.position.set(DRUM_CENTER.x, drumY, DRUM_CENTER.z);

      const dialTex = createDrumDialTexture(
        this.boardMeta?.dice?.segments || DRUM_SEGMENTS_FALLBACK,
        this.boardMeta?.dice?.doubleSlots || [0, 3]
      );
      const sunTex = createDrumSunTexture();
      const dialMat = new THREE.MeshStandardMaterial({ map: dialTex, roughness: 0.34, metalness: 0.05 });

      drumRoot.traverse((obj) => {
        if (!obj.isMesh) return;
        obj.castShadow = true;
        obj.receiveShadow = true;
        const mat = {
          DRUM_BODY: () => this.stage.drumBronze('than'),
          DRUM_RIM_TOP: () => this.stage.drumBronze('vanh'),
          DRUM_CENTER_CONE: () => this.stage.drumBronze('mat'),
          DRUM_BOWL_WOOD: () => this.stage.fineWood({ color: 0xb5784a, rough: 0.62, normal: 0.3, env: 1 }),
          DRUM_DIAL_PLATE: () => dialMat,
          DRUM_POCKETS: () => dialMat,
          DRUM_SUN_FACE: () => new THREE.MeshStandardMaterial({ map: sunTex, roughness: 0.36, metalness: 0.72 }),
          DRUM_MARBLE: () => new THREE.MeshStandardMaterial({ color: 0xf2f4f7, metalness: 1, roughness: 0.08 })
        }[obj.name];
        if (mat) obj.material = mat();
        else if (obj.material?.name === 'MAT_BRASS_TRIM') obj.material = this.stage.brass({ color: 0xe0b04c, rough: 0.85 });
        if (obj.name === 'DRUM_DIAL_PLATE') this.drumDialMesh = obj;
      });

      this.scene.add(drumRoot);
      this.drumRig.attach(drumRoot, { ...DRUM_CENTER, y: drumY });
    } catch {
      // Fallback sẽ dùng DiceRig3D ở góc
    }
  }

  async _loadHousesKitGlb() {
    if (this._housesPromise) return this._housesPromise;
    if (Object.keys(this.kitTemplates).length > 0) return;
    this._housesPromise = (async () => {
      try {
        const gltf = await this._loadGlb('./models/houses_kit.glb?v=51');
        const names = [
          'HOUSE_STAGE_1',
          'HOUSE_STAGE_2',
          'HOUSE_STAGE_3',
          'FUNC_AIRPORT',
          'FUNC_EXTREME',
          'FUNC_CHANCE',
          'FUNC_CHEST'
        ];
        for (const n of names) {
          const found = gltf.scene.getObjectByName(n);
          if (found) {
            found.traverse((c) => {
              if (c.isMesh) {
                c.castShadow = true;
                c.receiveShadow = true;
                if (c.material?.name === 'MAT_LED_WARM') {
                  c.material = c.material.clone();
                  this.houseLedMats.push(c.material);
                }
              }
            });
            found.position.set(0, 0, 0);
            const packed = mergeByMaterial(found);
            packed.name = n;
            this.kitTemplates[n] = packed;
          }
        }
      } catch {
        this.kitTemplates = {};
      }
    })();
    return this._housesPromise;
  }

  _cloneKit(key) {
    const tpl = this.kitTemplates[key];
    if (tpl) return tpl.clone(true);
    // Fallback hình khối tinh gọn nếu thiếu kit
    const grp = new THREE.Group();
    const box = new THREE.Mesh(
      new THREE.BoxGeometry(0.9, 0.7, 0.9),
      new THREE.MeshStandardMaterial({ color: 0xfef3c7, roughness: 0.55 })
    );
    box.position.y = 0.35;
    box.castShadow = true;
    const roof = new THREE.Mesh(
      new THREE.ConeGeometry(0.8, 0.45, 4),
      new THREE.MeshStandardMaterial({ color: 0xc8102e, roughness: 0.5 })
    );
    roof.position.y = 0.92;
    roof.rotation.y = Math.PI / 4;
    grp.add(box, roof);
    return grp;
  }

  /** Danh sách nhân vật (data/characters.json) và bốn người mặc định; thiếu tệp thì dùng quân cờ cũ tokens.glb. */
  async _loadTokenTemplatesGlb() {
    if (this._tokensPromise) return this._tokensPromise;
    this._tokensPromise = (async () => {
      try {
        const res = await fetch('./data/characters.json?v=64');
        this.characters = await res.json();
        await Promise.all(this.characters.characters.slice(0, 4).map((c) => this._loadCharacter(c.id)));
      } catch {
        this.characters = null;
        await this._loadLegacyTokens();
      }
    })();
    return this._tokensPromise;
  }

  async _loadLegacyTokens() {
    try {
      const gltf = await this._loadGlb('./models/tokens.glb?v=62');
      for (let i = 0; i < 4; i++) {
        const obj = gltf.scene.getObjectByName(`TOKEN_${i}`);
        if (!obj) continue;
        obj.traverse((c) => {
          if (!c.isMesh) return;
          c.castShadow = true;
          if (c.material && !c.material.name.startsWith('MAT_FIX_')) c.material.color.setHex(this.playerHex[i % 4]);
        });
        this.tokenTemplates[i] = obj;
      }
    } catch {
      this.tokenTemplates = [];
    }
  }

  /** Tải một nhân vật theo mã (một lần), trả { def, node }. */
  _loadCharacter(id) {
    this._charPromises ||= new Map();
    if (!this._charPromises.has(id)) {
      const def = this.characters?.characters.find((c) => c.id === id);
      if (!def) return Promise.reject(new Error(`Không có nhân vật ${id}`));
      this._charPromises.set(id, this._loadGlb(`./models/nhan_vat/${def.file}?v=${def.version || 64}`).then((gltf) => {
        const node = gltf.scene.getObjectByName('NV') || gltf.scene;
        const entry = { def, node };
        this.characterTemplates.set(id, entry);
        return entry;
      }));
    }
    return this._charPromises.get(id);
  }

  /** Dựng quân cờ từ mẫu nhân vật: áo mang màu người chơi, chân có vòng màu. */
  _buildCharacter(entry, playerIdx) {
    const hex = this.playerHex[playerIdx % 4];
    const root = entry.node.clone(true);
    const own = new Map();
    root.traverse((c) => {
      if (!c.isMesh) return;
      c.castShadow = true;
      c.receiveShadow = true;
      c.raycast = () => {};
      if (!c.material.name.startsWith('MAT_CHU')) return;
      if (!own.has(c.material)) {
        const m = c.material.clone();
        m.color.setHex(hex);
        own.set(c.material, m);
      }
      c.material = own.get(c.material);
    });
    const grp = new THREE.Group();
    grp.add(root);
    const ring = makeFootRing(hex);
    ring.position.y = 0.03;
    grp.add(ring);
    grp.scale.setScalar(this.characters.scale || 1.25);
    return { grp, rig: new CharacterRig(root, entry.def), ring, dispose: () => { own.forEach((m) => m.dispose()); ring.geometry.dispose(); ring.material.dispose(); } };
  }

  /**
   * Đổi nhân vật của một người chơi. Gọi được cả trước khi bàn dựng xong; chỉ đổi hình, không đổi luật.
   * characterId là mã trong data/characters.json. Trả false nếu không có mã đó.
   */
  async setPlayerCharacter(playerId, characterId) {
    await this._loadTokenTemplatesGlb();
    if (!this.characters?.characters.some((c) => c.id === characterId)) return false;
    this._chosenCharacters.set(playerId, characterId);
    const entry = await this._loadCharacter(characterId);
    const tv = this.tokenVisuals.get(playerId);
    if (!tv || tv.characterId === characterId || this._chosenCharacters.get(playerId) !== characterId) return true;
    const made = this._buildCharacter(entry, tv.idx);
    made.grp.position.copy(tv.mesh.position);
    made.grp.quaternion.copy(tv.mesh.quaternion);
    made.grp.visible = tv.mesh.visible;
    this.scene.remove(tv.mesh);
    tv.dispose?.();
    this.scene.add(made.grp);
    Object.assign(tv, { mesh: made.grp, rig: made.rig, ring: made.ring, dispose: made.dispose, characterId, baseScale: made.grp.scale.x });
    return true;
  }

  /** Biểu cảm ngắn của nhân vật: 'cheer' (mừng) hoặc 'sad' (tiếc). */
  setEmote(playerId, name, sec = 1.5) {
    this.tokenVisuals.get(playerId)?.rig?.play(name, sec);
  }

  /** Tủ kính trưng bày: nóc là kính trong để nhìn từ trên xuống vẫn thấy công trình (bản cũ nóc đồng đặc che kín). */
  _createGlassDomeShowcase(boxW = 1.84, boxD = 1.54, boxH = 1.58, nodeId = '') {
    const key = `${boxW}|${boxD}|${boxH}`;
    this._domeGeoCache ||= new Map();
    if (!this._domeGeoCache.has(key)) {
      const parts = new THREE.Group();
      const mat = new THREE.MeshBasicMaterial();
      const bar = (w, h, d, x, y, z) => {
        const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
        m.position.set(x, y, z);
        parts.add(m);
      };
      const hw = boxW * 0.5;
      const hd = boxD * 0.5;
      const t = 0.042;
      for (const sx of [-1, 1]) {
        for (const sz of [-1, 1]) {
          bar(t, boxH, t, sx * hw, boxH * 0.5, sz * hd);
          const ball = new THREE.Mesh(new THREE.SphereGeometry(0.052, 10, 8), mat);
          ball.position.set(sx * hw, boxH + 0.03, sz * hd);
          parts.add(ball);
        }
        bar(t, t, boxD, sx * hw, boxH, 0);
        bar(t * 1.5, 0.05, boxD + t, sx * hw, 0.025, 0);
        bar(boxW, t, t, 0, boxH, sx * hd);
        bar(boxW + t, 0.05, t * 1.5, 0, 0.025, sx * hd);
      }
      const rim = mergeByMaterial(parts).children[0].geometry;
      this._domeGeoCache.set(key, { rim, glass: new THREE.BoxGeometry(boxW - 0.03, boxH - 0.03, boxD - 0.03) });
    }
    const geos = this._domeGeoCache.get(key);
    const grp = new THREE.Group();
    const rimMat = new THREE.MeshStandardMaterial({ color: 0xd8a23a, roughness: 0.3, metalness: 0.95 });
    this._domeGlassMat ||= new THREE.MeshStandardMaterial({
      color: 0xeaf6ff,
      transparent: true,
      opacity: 0.1,
      roughness: 0.04,
      metalness: 0.0,
      depthWrite: false
    });
    const glass = new THREE.Mesh(geos.glass, this._domeGlassMat);
    glass.position.y = boxH * 0.5 + 0.01;
    glass.castShadow = false;
    glass.userData.nodeId = nodeId;
    const rim = new THREE.Mesh(geos.rim, rimMat);
    rim.castShadow = true;
    rim.userData.nodeId = nodeId;
    grp.add(rim, glass);
    grp.userData.rimMat = rimMat;
    return grp;
  }

  _buildBoardTiles56() {
    for (const vis of this.nodeVisuals.values()) {
      this.scene.remove(vis.group);
    }
    this.nodeVisuals.clear();
    this._tileHitMeshes = [];

    const sideMatTemplate = new THREE.MeshStandardMaterial({ color: 0xeadac0, roughness: 0.84, metalness: 0.01, envMapIntensity: 0.22 });
    const tileHitMat = new THREE.MeshBasicMaterial({
      transparent: true,
      opacity: 0,
      depthWrite: false,
      colorWrite: false
    });
    tileHitMat.visible = false; // chỉ dùng để bắt chuột, không tốn lượt vẽ
    const hSpec = this._getLayoutHeights();
    const { ringRaise, tileTopY, socketFloorY } = hSpec;

    for (const node of this.boardNodes) {
      const group = new THREE.Group();
      group.position.set(node.coords.x, 0, node.coords.z);
      group.userData.nodeId = node.id;

      const lay = node.layout || { isCorner: false, width: 2.923, depth: 6.4, side: 2, textRotY: 0 };
      const nodeRotY = lay.textRotY ?? node.coords.rotationY ?? 0;
      const clusterCol = node.cluster && this.boardMeta?.clusters?.[node.cluster]
        ? this.boardMeta.clusters[node.cluster].color
        : TYPE_ACCENT[node.type] || '#8A5A34';
      const tileAmount = node.price || (node.type === 'tax' ? -(node.taxAmount || 100) : 0);
      const priceLabel = tileAmount ? `${(tileAmount * this.currencyMult).toLocaleString('vi-VN')} ${this.currencyShort}` : '';

      let ledMat = null;
      let selectRing = null;
      let selectRingMat = null;
      let ownerChip = null;
      let ownerChipSideMat = null;

      const hitGeo = new THREE.PlaneGeometry(Math.max(1.2, (lay.width || 2.92) - 0.08), Math.max(1.2, (lay.depth || 6.4) - 0.08));
      hitGeo.rotateX(-Math.PI / 2);
      const hitMesh = new THREE.Mesh(hitGeo, tileHitMat);
      hitMesh.position.y = (lay.isCorner ? ringRaise + 0.40 : tileTopY + 0.02);
      hitMesh.userData = { nodeId: node.id, hitKind: 'tile' };
      group.add(hitMesh);
      this._tileHitMeshes.push(hitMesh);

      if (lay.isCorner) {
        // Ô góc vuông 6.4 x 6.4 (tách cao độ sạch khỏi khay gỗ 2.27 và JAIL_CELL_PAD 2.40)
        const plateSize = (lay.width || 6.4) - 0.34;
        const tex = createCornerFaceTexture56(node, clusterCol);
        const plate = new THREE.Mesh(
          slabGeometry(plateSize, 0.06, plateSize),
          [sideMatTemplate, new THREE.MeshStandardMaterial({
              map: tex,
              roughness: 0.90,
              metalness: 0.0,
              envMapIntensity: 0.20,
              polygonOffset: true,
              polygonOffsetFactor: -1,
              polygonOffsetUnits: -1
            })]
        );
        plate.position.y = ringRaise + 0.355;
        plate.rotation.y = nodeRotY;
        plate.receiveShadow = true;
        plate.userData.nodeId = node.id;
        group.add(plate);

        selectRingMat = new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.94 });
        selectRing = new THREE.LineSegments(
          new THREE.EdgesGeometry(new THREE.BoxGeometry(plateSize + 0.14, 0.06, plateSize + 0.14)),
          selectRingMat
        );
        selectRing.position.y = tileTopY - 0.02;
        selectRing.visible = false;
        group.add(selectRing);
      } else {
        // 52 Ô cạnh chia 3 dải chống chồng chéo + Chip Chủ Sở Hữu trên gờ ngoài (cao độ chuẩn tileTopY=2.45):
        const spanW = Math.min(lay.width, lay.depth) - 0.14;
        const faceGroup = new THREE.Group();
        faceGroup.rotation.y = nodeRotY;
        group.add(faceGroup);

        // 1. Dải Giữa (Track Lane - 38%) dành riêng cho quân cờ di chuyển
        const trackTex = createTrackLaneTexture(node, clusterCol);
        const trackMesh = new THREE.Mesh(
          slabGeometryOneMat(spanW, 0.06, 2.26, 0.06, 0.3),
          new THREE.MeshStandardMaterial({
            map: trackTex,
            roughness: 0.90,
            metalness: 0.0,
            envMapIntensity: 0.20,
            polygonOffset: true,
            polygonOffsetFactor: -1,
            polygonOffsetUnits: -1
          })
        );
        trackMesh.position.set(0, tileTopY - 0.03, -0.20);
        trackMesh.receiveShadow = true;
        trackMesh.userData.nodeId = node.id;
        faceGroup.add(trackMesh);

        // 2. Dải LED phân cách giữa Track & Nhãn chữ
        ledMat = new THREE.MeshStandardMaterial({
          color: 0x334155,
          emissive: 0x1e293b,
          emissiveIntensity: 0.14,
          roughness: 0.3
        });
        const ledBar = new THREE.Mesh(new THREE.BoxGeometry(spanW - 0.06, 0.07, 0.12), ledMat);
        ledBar.position.set(0, tileTopY - 0.02, 1.00);
        ledBar.userData.nodeId = node.id;
        faceGroup.add(ledBar);

        // 3. Dải Ngoài (Text & Price Strip - 34%) luôn quay mặt ra ngoài bàn để đọc rõ
        const textTex = createOuterTextStripTexture(node, clusterCol, priceLabel);
        const textMesh = new THREE.Mesh(
          slabGeometryOneMat(spanW, 0.07, 2.06, 0.036, 0.74),
          new THREE.MeshStandardMaterial({
            map: textTex,
            roughness: 0.90,
            metalness: 0.0,
            envMapIntensity: 0.20,
            polygonOffset: true,
            polygonOffsetFactor: -1,
            polygonOffsetUnits: -1
          })
        );
        textMesh.position.set(0, tileTopY - 0.025, 2.10);
        textMesh.receiveShadow = true;
        textMesh.userData.nodeId = node.id;
        faceGroup.add(textMesh);

        // 4. Chip Chủ Sở Hữu đặt gọn trên mép tủ ngoài (chipPos.y = 2.35 > gờ đồng tủ 2.24)
        ownerChipSideMat = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.4 });
        const initChipTex = createOwnerChipTexture('P1', '#F5B82E', false);
        ownerChip = new THREE.Mesh(
          slabGeometry(2.26, 0.14, 0.68),
          [ownerChipSideMat, new THREE.MeshStandardMaterial({ map: initChipTex, roughness: 0.45 })]
        );
        ownerChip.position.set(0, node.chipPos?.y ?? (ringRaise + 0.40), 3.65);
        ownerChip.castShadow = true;
        ownerChip.receiveShadow = true;
        ownerChip.visible = false;
        ownerChip.userData.nodeId = node.id;
        faceGroup.add(ownerChip);

        selectRingMat = new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.94 });
        selectRing = new THREE.LineSegments(
          new THREE.EdgesGeometry(new THREE.BoxGeometry(lay.width - 0.06, 0.06, lay.depth - 0.06)),
          selectRingMat
        );
        selectRing.position.y = tileTopY + 0.04;
        selectRing.visible = false;
        group.add(selectRing);
      }

      // Khung chứa nhà / công trình trong hốc Dải Trong (socketPos)
      const sockX = (node.socketPos?.x ?? node.coords.x) - node.coords.x;
      const sockZ = (node.socketPos?.z ?? node.coords.z) - node.coords.z;
      const sockY = node.socketPos?.y ?? socketFloorY;

      const houseAnchor = new THREE.Group();
      houseAnchor.position.set(sockX, sockY, sockZ);
      houseAnchor.rotation.y = nodeRotY;
      group.add(houseAnchor);

      const stageMeshes = [null, null, null];
      let glassDome = null;

      if (node.type === 'province') {
        const stageTileScales = [0.84, 0.92, 1.00];
        [1, 2, 3].forEach((lv, idx) => {
          const stageGrp = new THREE.Group();
          const m = this._cloneKit(`HOUSE_STAGE_${lv}`);
          m.userData.nodeId = node.id;
          stageGrp.add(m);
          stageGrp.scale.setScalar(stageTileScales[idx]);
          stageGrp.visible = false;
          stageGrp.userData.nodeId = node.id;
          houseAnchor.add(stageGrp);
          stageMeshes[idx] = stageGrp;
        });
        glassDome = this._createGlassDomeShowcase(1.88, 1.54, 1.62, node.id);
        glassDome.visible = false;
        houseAnchor.add(glassDome);
      } else if (node.type === 'go') {
        const specialSlot = new THREE.Group();
        const gate = this._createGoGateMesh();
        gate.userData.nodeId = node.id;
        specialSlot.add(gate);
        houseAnchor.add(specialSlot);
        const realSpec = this.landmarkManifest?.specials?.[node.id];
        if (realSpec?.url) {
          this._mountRealModelIntoSlot(specialSlot, this._modelUrl(realSpec), SPECIAL_MODEL_SCALE.go, node.id, { priority: this._specialPriority(node) });
        }
      } else if (['airport', 'extreme_point', 'chance', 'chest'].includes(node.type)) {
        const keyMap = {
          airport: 'FUNC_AIRPORT',
          extreme_point: 'FUNC_EXTREME',
          chance: 'FUNC_CHANCE',
          chest: 'FUNC_CHEST'
        };
        const specialSlot = new THREE.Group();
        const m = this._cloneKit(keyMap[node.type]);
        m.scale.setScalar(node.type === 'extreme_point' ? 1.25 : 0.95);
        m.userData.nodeId = node.id;
        specialSlot.add(m);
        houseAnchor.add(specialSlot);
        const realSpec = this.landmarkManifest?.specials?.[node.id];
        if (realSpec?.url) {
          this._mountRealModelIntoSlot(specialSlot, this._modelUrl(realSpec), SPECIAL_MODEL_SCALE[node.type] || 1.02, node.id, { priority: this._specialPriority(node) });
        }
        if (node.type === 'airport' || node.type === 'extreme_point') {
          glassDome = this._createGlassDomeShowcase(1.88, 1.54, 1.66, node.id);
          glassDome.visible = false; // chỉ hiện khi đã có người mua
          houseAnchor.add(glassDome);
        }
      } else {
        // Ô thuế và ba ô góc còn lại: chỉ đặt mẫu 3D khi manifest có khai
        const realSpec = this.landmarkManifest?.specials?.[node.id];
        if (realSpec?.url) {
          const specialSlot = new THREE.Group();
          houseAnchor.add(specialSlot);
          this._mountRealModelIntoSlot(specialSlot, this._modelUrl(realSpec), SPECIAL_MODEL_SCALE[node.type] || 1.0, node.id, { priority: this._specialPriority(node) });
        }
      }

      // Nhãn CSS2D gọn chỉ hiện khi chọn/hover ô
      const labelDiv = document.createElement('div');
      labelDiv.className = `node-label${node.type === 'extreme_point' ? ' is-extreme' : ''}`;
      labelDiv.textContent = node.name;
      labelDiv.style.opacity = '0';
      labelDiv.style.visibility = 'hidden';
      const labelObj = new CSS2DObject(labelDiv);
      labelObj.position.set(0, 3.2, 0);
      group.add(labelObj);

      this.scene.add(group);
      this.nodeVisuals.set(node.id, {
        node,
        group,
        hitMesh,
        baseY: 0,
        bounceTimer: 0,
        ledMat,
        selectRing,
        selectRingMat,
        ownerChip,
        ownerChipSideMat,
        chipKey: '',
        glassDome,
        labelDiv,
        labelObj,
        houseAnchor,
        stages: stageMeshes,
        stageLevel: 0
      });
    }
  }

  _createGoGateMesh() {
    const grp = new THREE.Group();
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xd8a23a, roughness: 0.28, metalness: 0.85 });
    const redMat = new THREE.MeshStandardMaterial({ color: 0xc8102e, roughness: 0.42 });
    const ledMat = new THREE.MeshStandardMaterial({
      color: 0xffd166,
      emissive: 0xffb703,
      emissiveIntensity: 1.25,
      roughness: 0.25
    });
    this.houseLedMats.push(ledMat);

    // Hai trụ cổng chào + bệ đá + mái vòm đồng-đỏ
    for (const px of [-0.72, 0.72]) {
      const col = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.14, 1.32, 8), brassMat);
      col.position.set(px, 0.66, 0);
      col.castShadow = true;
      grp.add(col);
      const cap = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), ledMat);
      cap.position.set(px, 1.38, 0);
      grp.add(cap);
    }
    const beam = new THREE.Mesh(new THREE.BoxGeometry(1.76, 0.22, 0.34), redMat);
    beam.position.set(0, 1.26, 0);
    beam.castShadow = true;
    const roof = new THREE.Mesh(new THREE.ConeGeometry(0.95, 0.42, 4), redMat);
    roof.position.set(0, 1.62, 0);
    roof.rotation.y = Math.PI / 4;
    roof.scale.set(1.25, 1, 0.55);
    const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.18, 0), ledMat);
    star.position.set(0, 1.88, 0);
    grp.add(beam, roof, star);
    return grp;
  }

  _spawnRipple(pos, colorHex = 0xf5b82e) {
    const geo = new THREE.RingGeometry(0.45, 0.66, 24);
    geo.rotateX(-Math.PI / 2);
    const mat = new THREE.MeshBasicMaterial({
      color: colorHex,
      transparent: true,
      opacity: 0.88,
      side: THREE.DoubleSide
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(pos.x, pos.y + 0.08, pos.z);
    this.scene.add(mesh);
    this.ripples.push({ mesh, mat, geo, t: 0, duration: 0.55 });
  }

  /**
   * Đồng bộ tức thời (không animation) cho lần vào phòng / khôi phục kết nối.
   */
  syncStateImmediate(statePatch) {
    if (!statePatch) return;
    this._activePlayerId = statePatch.currentPlayerId || null;
    this.setWeatherAndRound(statePatch.weather, statePatch.round || 1, statePatch.month || (((statePatch.round || 1) - 1) % 12) + 1);
    const players = statePatch.players || [];
    this._ensurePlayerTokens(players);
    this.syncOwnership(statePatch.ownership || {}, players, { animateNew: false });

    players.forEach((p, idx) => {
      const tv = this.tokenVisuals.get(p.id);
      if (!tv) return;
      this._stopToken(tv);
      tv.inJail = Boolean(p.inJail);
      const target = this._getTokenWorldPos(p.nodeId, idx, p);
      tv.mesh.position.copy(target);
      tv.shadow.position.set(target.x, target.y + 0.025, target.z);
      tv.nodeId = p.nodeId;
    });

    this._hasInitialSynced = true;
    this._lastDiceSeq = statePatch.lastDice?.seq || 0;
    this._lastMoveSeq = statePatch.lastMove?.seq || 0;
    const active = players.find((p) => p.id === statePatch.currentPlayerId);
    if (active) {
      this.followTargetPos.copy(this._getTokenWorldPos(active.nodeId, players.indexOf(active), active));
    }
    this.syncPlaymatProps(statePatch);
  }

  syncState(statePatch) {
    this.syncStateImmediate(statePatch);
  }

  _ensurePlayerTokens(players = []) {
    players.forEach((p, idx) => {
      if (!this.tokenVisuals.has(p.id)) {
        const made = this._createPlayerTokenMesh(idx, p.id);
        const mesh = made.grp;
        const startPos = this._getTokenWorldPos(p.nodeId, idx, p);
        mesh.position.copy(startPos);
        this.scene.add(mesh);

        const shadow = new THREE.Mesh(
          new THREE.PlaneGeometry(0.84, 0.84),
          new THREE.MeshBasicMaterial({
            map: this._blobShadowTex,
            transparent: true,
            depthWrite: false,
            polygonOffset: true,
            polygonOffsetFactor: -2,
            polygonOffsetUnits: -2
          })
        );
        shadow.rotation.x = -Math.PI / 2;
        shadow.position.set(startPos.x, startPos.y + 0.025, startPos.z);
        this.scene.add(shadow);

        this.tokenVisuals.set(p.id, {
          mesh,
          shadow,
          rig: made.rig,
          ring: made.ring,
          dispose: made.dispose,
          characterId: made.characterId,
          trip: null,
          baseScale: mesh.scale.x,
          nodeId: p.nodeId,
          inJail: Boolean(p.inJail),
          idx,
          hopQueue: [],
          activeHop: null,
          walkPaused: false,
          onStepLand: null,
          onWalkDone: null
        });
      }
      const tv = this.tokenVisuals.get(p.id);
      tv.inJail = Boolean(p.inJail);
      tv.mesh.visible = !p.bankrupt && this._flyingPlayerId !== p.id;
      tv.shadow.visible = !p.bankrupt && this._flyingPlayerId !== p.id;
    });
  }

  /**
   * Đồng bộ sở hữu nhà 3 cấp & 34 mảnh tỉnh nổi lơ lửng trên Sa bàn Việt Nam.
   */
  syncOwnership(ownership = {}, players = [], { animateNew = true, focusPlayerId = null, skipCoinArc = false } = {}) {
    this._ensurePlayerTokens(players);

    for (const [nodeId, vis] of this.nodeVisuals.entries()) {
      const own = ownership[nodeId];
      const d = this.provinceDiorama.get(nodeId);

      if (!own) {
        if (vis.stageLevel !== 0) {
          vis.stageLevel = 0;
          if (vis.node.type === 'province') {
            vis.stages.forEach((st) => {
              if (st) st.visible = false;
            });
          }
        }
        if (vis.ledMat) {
          vis.ledMat.color.setHex(0x334155);
          vis.ledMat.emissive.setHex(0x1e293b);
          vis.ledMat.emissiveIntensity = 0.14;
        }
        if (vis.ownerChip) {
          vis.ownerChip.visible = false;
          vis.chipKey = '';
        }
        if (vis.glassDome) {
          vis.glassDome.visible = false;
          vis.glassDome.userData.rimMat?.color.setHex(0xd8a23a);
        }
        if (d && d.owned) {
          d.owned = false;
          d.ownerIdx = -1;
          d.stage = 0;
          d.targetY = d.restY;
          if (d.pillarMesh) d.pillarMesh.visible = false;
          if (d.mapLandmarks) d.mapLandmarks.forEach((ml) => { if (ml) ml.visible = false; });
        }
        continue;
      }

      const pIdx = Math.max(0, players.findIndex((p) => p.id === own.o));
      const colorHex = this.playerHex[pIdx % this.playerHex.length];
      const playerStyleHex = this.preset.palette?.players?.[pIdx % 4] || '#F5B82E';

      if (vis.ledMat) {
        vis.ledMat.color.setHex(colorHex);
        vis.ledMat.emissive.setHex(colorHex);
        vis.ledMat.emissiveIntensity = own.s >= 3 ? 2.2 : 1.35;
      }

      if (vis.ownerChip) {
        const pCode = `P${pIdx + 1}`;
        const tag = own.m
          ? 'CẦM CỐ'
          : vis.node.type === 'province'
            ? own.s === 0
              ? `${pCode}•ĐẤT`
              : `${pCode}•S${own.s}`
            : pCode;
        const cKey = `${pIdx}|${tag}|${own.m ? 1 : 0}`;
        if (vis.chipKey !== cKey) {
          let chipTex = this._chipTexCache.get(cKey);
          if (!chipTex) {
            chipTex = createOwnerChipTexture(tag, playerStyleHex, Boolean(own.m));
            this._chipTexCache.set(cKey, chipTex);
          }
          vis.ownerChip.material[1].map = chipTex;
          vis.ownerChip.material[1].needsUpdate = true;
          vis.ownerChipSideMat?.color.setHex(own.m ? 0x475569 : colorHex);
          vis.chipKey = cKey;
        }
        vis.ownerChip.visible = true;
      }

      if (vis.glassDome) {
        const showDome = vis.node.type === 'province' ? own.s >= 1 : true;
        if (showDome && !vis.glassDome.visible && animateNew) vis.domeT = 0;
        vis.glassDome.visible = showDome;
        if (vis.glassDome.userData.rimMat) {
          vis.glassDome.userData.rimMat.color.setHex(own.m ? 0x64748b : (own.s >= 3 ? 0xfbbf24 : colorHex));
          if (vis.glassDome.userData.rimMat.emissive) {
            vis.glassDome.userData.rimMat.emissive.setHex(!own.m && own.s >= 3 ? 0xd97706 : 0x000000);
            vis.glassDome.userData.rimMat.emissiveIntensity = !own.m && own.s >= 3 ? 0.45 : 0.0;
          }
        }
      }

      // Đồng bộ mảnh tỉnh nổi cao thẳng đứng trên Sa bàn Việt Nam (không dịch ngang)
      if (d) {
        const hSpec = this._getLayoutHeights();
        const justUnlockedOrUpgraded = !d.owned || d.ownerIdx !== pIdx || own.s > d.stage;
        const targetLift = this._getProvinceLiftY(own.s);
        d.owned = true;
        d.ownerIdx = pIdx;
        d.stage = own.s;
        d.targetY = targetLift;
        d.shadowPlane.visible = true;
        d.haloPlane.visible = true;
        d.haloMat.color.setHex(colorHex);
        if (d.pillarMesh) {
          d.pillarMesh.visible = true;
          d.pillarMat.uniforms.uColor.value.setHex(colorHex);
        }

        // Trên sa bàn 3D trung tâm: hiển thị ĐỒNG THỜI toàn bộ công trình từ Stage 1..own.s (chỉ lấy lõi kiến trúc chính, kích thước tăng dần L1 < L2 < L3 khớp vừa lòng tỉnh)
        if (!Array.isArray(d.mapLandmarks)) {
          d.mapLandmarks = [null, null, null];
        }
        const fallbackSpan = Math.min(0.45, (d.spanW || 1.2) * 0.28);
        const defaultSlots = [
          { stage: 1, x: (d.localCenterX || 0) - fallbackSpan, z: (d.localCenterZ || 0) + 0.12, footprint: 0.36, maxHeight: 0.48 },
          { stage: 2, x: (d.localCenterX || 0) + fallbackSpan, z: (d.localCenterZ || 0) - 0.12, footprint: 0.48, maxHeight: 0.78 },
          { stage: 3, x: d.localCenterX || 0, z: d.localCenterZ || 0, footprint: 0.62, maxHeight: 1.20 },
        ];
        const slots = (Array.isArray(d.landmarkSlots) && d.landmarkSlots.length === 3) ? d.landmarkSlots : defaultSlots;

        [1, 2, 3].forEach((lv, idx) => {
          const slot = slots[idx] || defaultSlots[idx];
          const isUnlocked = lv <= own.s;
          let slotGrp = d.mapLandmarks[idx];
          if (!isUnlocked) {
            if (slotGrp) slotGrp.visible = false;
            return;
          }
          const houseKey = `HOUSE_STAGE_${lv}`;
          const realLandmark = this.landmarkManifest?.landmarks?.[`${nodeId}_l${lv}`];
          const targetUrl = this._modelUrl(realLandmark);
          const desiredKey = targetUrl
            ? `REAL_${targetUrl}|${slot.footprint}|${slot.maxHeight}`
            : `KIT_${houseKey}|${slot.footprint}|${slot.maxHeight}`;
          if (!slotGrp || slotGrp.userData.kitKey !== desiredKey) {
            if (slotGrp) d.mesh.remove(slotGrp);
            slotGrp = new THREE.Group();
            slotGrp.add(this._createFittedProceduralLandmark(houseKey, slot.footprint, slot.maxHeight, nodeId));
            slotGrp.position.set(slot.x, (d.slotY?.[idx] ?? d.topY) + 0.004, slot.z);
            slotGrp.userData.kitKey = desiredKey;
            slotGrp.userData.nodeId = nodeId;
            d.mesh.add(slotGrp);
            d.mapLandmarks[idx] = slotGrp;
            if (targetUrl) {
              this._mountRealModelIntoSlot(slotGrp, targetUrl, 1.0, nodeId, {
                mapCoreOnly: true,
                fitFootprint: slot.footprint,
                fitMaxHeight: slot.maxHeight,
              });
            }
          }
          slotGrp.position.set(slot.x, (d.slotY?.[idx] ?? d.topY) + 0.004, slot.z);
          slotGrp.visible = true;
        });

        if (justUnlockedOrUpgraded && animateNew && this._hasInitialSynced) {
          const kScale = d.liftScale || 1.14;
          const tilePos = new THREE.Vector3(vis.node.coords.x, hSpec.tileTopY + 0.15, vis.node.coords.z);
          const provWorld = new THREE.Vector3(
            (d.liftX ?? d.baseX) + (d.localCenterX || 0) * kScale,
            targetLift + 0.3,
            (d.liftZ ?? d.baseZ) + (d.localCenterZ || 0) * kScale
          );
          if (!skipCoinArc) {
            this.particlePool.spawnCoinArc(tilePos, provWorld, 10);
          }
          this.soundFx.playProvinceLift();
          this._spawnRipple(
            new THREE.Vector3(d.baseX + (d.localCenterX || 0), hSpec.seaWellY + 0.06, d.baseZ + (d.localCenterZ || 0)),
            colorHex
          );
          const followPid = focusPlayerId || players[pIdx]?.id;
          const isStaticCam = ['overview', 'topdown'].includes(this.cameraMode) || ['overview', 'topdown'].includes(this._userCameraMode);
          if (!isStaticCam && this._shouldFollowPlayer(followPid)) {
            this._provinceFocusTarget.copy(provWorld);
            this._provinceFocusUntil = performance.now() + 1150;
          }
        }
      }

      // Đồng bộ nhà Blender tiêu chuẩn trong khe hốc ô vòng ngoài (chỉ 1 model đầy đủ ứng với stage hiện tại) + nạp lười mô hình thật nếu có
      const stageTileScales = [0.84, 0.92, 1.00];
      if (vis.node.type === 'province' && own.s >= 1) {
        const realEntry = this.landmarkManifest?.landmarks?.[`${nodeId}_l${own.s}`];
        const stageGrp = vis.stages[own.s - 1];
        if (realEntry?.url && stageGrp) {
          const targetUrl = this._modelUrl(realEntry);
          if (stageGrp.userData.pendingModelUrl !== targetUrl) {
            this._mountRealModelIntoSlot(stageGrp, targetUrl, 1.0, nodeId, { mapCoreOnly: false });
          }
        }
      }
      if (vis.node.type === 'province' && own.s !== vis.stageLevel) {
        const prev = vis.stageLevel;
        vis.stageLevel = own.s;
        const activeTileScale = stageTileScales[Math.max(0, Math.min(2, own.s - 1))] || 0.92;

        vis.stages.forEach((stObj, idx) => {
          if (!stObj) return;
          const isCurrentTier = own.s >= 1 && idx + 1 === own.s;
          stObj.visible = isCurrentTier;
          if (animateNew && isCurrentTier && own.s > prev && this._hasInitialSynced) {
            stObj.scale.setScalar(0.02);
            this.popAnimations.push({
              obj: stObj,
              targetScale: activeTileScale,
              t: 0,
              duration: BUILD_SEC,
              colorHex: this.playerHex[Math.max(0, players.findIndex((q) => q.id === own.o)) % this.playerHex.length]
            });
          } else if (isCurrentTier) {
            stObj.position.y = 0;
            stObj.scale.setScalar(activeTileScale);
          }
        });

        if (animateNew && own.s > prev && this._hasInitialSynced) {
          this.soundFx.playPopup(own.s);
          const fxPos = new THREE.Vector3(vis.node.socketPos?.x ?? vis.node.coords.x, 2.2, vis.node.socketPos?.z ?? vis.node.coords.z);
          this.particlePool.spawnDust(fxPos, 14, 0xfde047);
          this._spawnRipple(fxPos, colorHex);
          this.callbacks.onFloatingText?.(
            fxPos.clone().add(new THREE.Vector3(0, 1.3, 0)),
            `🏛️ Stage ${own.s}!`,
            'popup'
          );
          if (own.s >= 3) {
            this.particlePool.spawnFireworks(fxPos, 32);
            this._shakeTime = 0.18;
          }
        }
      }
    }
  }

  /**
   * Đối soát chốt trạng thái cuối cùng sau khi chuỗi hoạt ảnh hoàn tất.
   */
  syncFinalState(statePatch) {
    if (!statePatch) return;
    this._activePlayerId = statePatch.currentPlayerId || null;
    this.setWeatherAndRound(statePatch.weather, statePatch.round || 1, statePatch.month || (((statePatch.round || 1) - 1) % 12) + 1);
    const players = statePatch.players || [];
    this.syncOwnership(statePatch.ownership || {}, players, { animateNew: false });
    players.forEach((p, idx) => {
      const tv = this.tokenVisuals.get(p.id);
      if (tv) {
        const nextJail = Boolean(p.inJail);
        const posChanged = tv.nodeId !== p.nodeId || tv.inJail !== nextJail;
        tv.inJail = nextJail;
        tv.mesh.visible = !p.bankrupt && this._flyingPlayerId !== p.id;
        tv.shadow.visible = tv.mesh.visible;
        if (!this._tokenBusy(tv) && this._flyingPlayerId !== p.id && posChanged) {
          const target = this._getTokenWorldPos(p.nodeId, idx, p);
          tv.mesh.position.copy(target);
          tv.shadow.position.set(target.x, target.y + 0.025, target.z);
          tv.nodeId = p.nodeId;
        }
      }
    });
    if (statePatch.lastDice?.seq) this._lastDiceSeq = Math.max(this._lastDiceSeq, statePatch.lastDice.seq);
    if (statePatch.lastMove?.seq) this._lastMoveSeq = Math.max(this._lastMoveSeq, statePatch.lastMove.seq);
    this.syncPlaymatProps(statePatch);
  }

  focusPlayerSmooth(playerId) {
    if (!playerId) return;
    const tv = this.tokenVisuals.get(playerId);
    if (!tv) return;
    this.followTargetPos.copy(tv.mesh.position);
    const isStaticCam = ['overview', 'topdown'].includes(this.cameraMode) || ['overview', 'topdown'].includes(this._userCameraMode);
    if (!isStaticCam && performance.now() > this._userCameraHoldUntil) {
      this._desiredStaticCam = false;
      this._provinceFocusUntil = 0;
      this._smoothFocusUntil = performance.now() + 1100;
    }
  }

  getDrumWorldPos() {
    return this._drumCamTarget.clone();
  }

  getDeckWorldPos(deck = 'chance') {
    const seaY = this._getLayoutHeights().seaWellY ?? 0.55;
    return deck === 'chest' ? new THREE.Vector3(-8.2, seaY + 0.6, 14.2) : new THREE.Vector3(-14.2, seaY + 0.6, 8.2);
  }

  getTileWorldPos(nodeId) {
    const vis = this.nodeVisuals.get(nodeId);
    const tileY = this._getLayoutHeights().tileTopY ?? 2.45;
    if (!vis) return new THREE.Vector3(0, tileY, 0);
    return new THREE.Vector3(vis.node.coords.x, tileY + 0.2, vis.node.coords.z);
  }

  getProvinceWorldPos(nodeId) {
    const d = this.provinceDiorama.get(nodeId);
    if (!d) return this.getTileWorldPos(nodeId);
    const k = d.owned ? THREE.MathUtils.lerp(1, d.liftScale || 1.14, d.liftT ?? 1) : 1;
    const px = (d.owned ? (d.curX ?? d.liftX ?? d.baseX) : d.baseX) + (d.localCenterX || 0) * k;
    const pz = (d.owned ? (d.curZ ?? d.liftZ ?? d.baseZ) : d.baseZ) + (d.localCenterZ || 0) * k;
    return new THREE.Vector3(px, d.owned ? d.targetY : d.restY + 0.5, pz);
  }

  getPlayerPlaymatMoneyPos(playerId) {
    return this.coinRig?.bankPoint(playerId) ?? null;
  }

  /** Cập nhật ngay chồng xu của một người trong lúc diễn hoạt ảnh. */
  setPlayerCash(playerId, cash) {
    this.coinRig?.setCash(playerId, cash);
  }

  /** Nơi đồng xu rơi xuống trước mặt quân cờ. */
  _coinDropPos(playerId, nodeId = null) {
    const vis = nodeId ? this.nodeVisuals.get(nodeId) : null;
    const top = this._getLayoutHeights().tileTopY + 0.12;
    if (vis) return new THREE.Vector3(vis.node.coords.x, top, vis.node.coords.z);
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    if (!tv) return null;
    const p = tv.mesh.position;
    const len = Math.hypot(p.x, p.z) || 1;
    return new THREE.Vector3(p.x - (p.x / len) * 1.7, top, p.z - (p.z / len) * 1.7);
  }

  panCameraBeforeAction(worldTarget, { playerId = null, mode = 'tile', speedMult = 1.0, maxWaitMs = 360 } = {}) {
    const isStaticCam = ['overview', 'topdown'].includes(this.cameraMode) || ['overview', 'topdown'].includes(this._userCameraMode);
    if (
      !worldTarget ||
      isStaticCam ||
      performance.now() <= this._userCameraHoldUntil ||
      (playerId && !this._shouldFollowPlayer(playerId))
    ) {
      return Promise.resolve();
    }

    if (this._preFocusState?.resolve) {
      this._preFocusState.resolve();
      this._preFocusState = null;
    }

    this._desiredStaticCam = false;
    this._provinceFocusUntil = 0;

    if (mode === 'drum') {
      this._preFocusTarget.copy(this._drumCamTarget);
      this._preFocusCamPos.copy(this._drumCamPos);
    } else if (mode === 'deck') {
      this._preFocusTarget.set(worldTarget.x, worldTarget.y + 0.6, worldTarget.z);
      this._preFocusCamPos.set(worldTarget.x + 8.5, 16.5, worldTarget.z + 9.5);
    } else if (mode === 'province') {
      this._preFocusTarget.copy(worldTarget);
      this._preFocusCamPos.set(worldTarget.x - 1.5, Math.max(15.2, worldTarget.y + 10.2), worldTarget.z + 14.5);
    } else {
      this.followTargetPos.copy(worldTarget);
      this._preFocusTarget.copy(worldTarget);
      const outDir = new THREE.Vector3(worldTarget.x, 0, worldTarget.z);
      if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
      else outDir.normalize();
      if (this.cameraMode === 'pov') {
        const fwd = this._povForwardDir.clone().setY(0);
        if (fwd.lengthSq() < 0.01) fwd.set(-1, 0, 0);
        else fwd.normalize();
        this._preFocusCamPos.copy(worldTarget).addScaledVector(fwd, -7.2).addScaledVector(outDir, 2.2);
        this._preFocusCamPos.y = Math.max(6.2, worldTarget.y + 4.2);
      } else {
        this._preFocusCamPos.set(
          worldTarget.x + outDir.x * 11.2,
          Math.max(12.2, worldTarget.y + 11.0),
          worldTarget.z + outDir.z * 11.2 + 4.2
        );
      }
    }

    if (
      this.controls.target.distanceTo(this._preFocusTarget) < 2.0 &&
      this.camera.position.distanceTo(this._preFocusCamPos) < 3.5
    ) {
      this._preFocusHoldUntil = performance.now() + 160;
      return Promise.resolve();
    }

    return new Promise((resolve) => {
      this._preFocusState = {
        t: 0,
        maxSec: Math.max(0.14, maxWaitMs / 1000 / Math.max(0.5, speedMult)),
        resolve
      };
    });
  }

  playPurchasePaymentFx(playerId, nodeId, amount = 0, speedMult = 1.0) {
    this.setSpeedMultiplier(speedMult);
    const absAmt = Math.abs(Math.round(Number(amount) || 0));
    const vis = nodeId ? this.nodeVisuals.get(nodeId) : null;
    const hSpec = this._getLayoutHeights();
    const socketTarget = vis
      ? new THREE.Vector3(
          vis.node.socketPos?.x ?? vis.node.coords.x,
          hSpec.tileTopY + 0.35,
          vis.node.socketPos?.z ?? vis.node.coords.z
        )
      : new THREE.Vector3(0, hSpec.tileTopY + 0.35, 0);

    if (absAmt > 0) {
      this.soundFx.playCashRegister();
      // Tiền từ thảm người mua rơi xuống ô, rồi hất tiếp vào mảnh tỉnh trên bản đồ
      const d = nodeId ? this.provinceDiorama.get(nodeId) : null;
      const stops = [{ playerId }, { pos: socketTarget }];
      if (d) stops.push({ pos: this.getProvinceWorldPos(nodeId) });
      this.coinRig?.transfer(stops, { amount: absAmt, accentHex: 0xfacc15 });
      this.callbacks.onMoneyFloat?.(socketTarget.clone().add(new THREE.Vector3(0, 1.6, 0)), -absAmt);
    }
    return Promise.resolve();
  }

  setSpeedMultiplier(mult = 1.0) {
    this._speedMultiplier = Math.max(0.5, mult);
    this.drumRig.setSpeedMultiplier(this._speedMultiplier);
    this.coinRig?.setSpeedMultiplier(this._speedMultiplier);
    this.airplaneRig.setSpeedMultiplier(this._speedMultiplier);
    this.cardDrawRig.setSpeedMultiplier(this._speedMultiplier);
  }

  playDiceRoll(dice, playerId, speedMult = 1.0) {
    this.setSpeedMultiplier(speedMult);
    if (!dice || dice.byCard) return Promise.resolve();

    const rollerTv = this.tokenVisuals.get(playerId);
    if (rollerTv) this.followTargetPos.copy(rollerTv.mesh.position);
    this._rollingPlayerId = playerId;

    return new Promise((resolve) => {
      if ((dice.mode === 'bronze_drum_v4' || dice.mode === 'bronze_drum_14') && this.drumRig.root) {
        this.soundFx.playDrumSpin(Boolean(dice.bonusTriggered));
        this.drumRig.spinTo(
          dice.slotIndex,
          dice.numberSlotIndex,
          Boolean(dice.bonusTriggered),
          () => {
            this._rollingPlayerId = null;
            resolve();
          },
          speedMult
        );
      } else {
        this.soundFx.playDiceRattle();
        this.diceRig.rollTo(dice.die1, dice.die2, () => {
          this._rollingPlayerId = null;
          resolve();
        });
      }
    });
  }

  /** Một khung hình của chuyến đi: đặt nhân vật theo xe hoặc theo bước chân. */
  _stepTrip(pid, tv, dt) {
    const o = this.travel.step(tv.trip, dt, { rows: tv.rig?.def.boat === 'row' });
    tv.mesh.position.copy(o.pos);
    poseToken(tv.mesh, (tv.pose ||= {}), Math.sin(o.yaw), Math.cos(o.yaw), 0, dt, 16);
    if (o.roll) tv.mesh.rotateZ(o.roll);
    tv.rig?.update(dt, o.state, { move: o.move / tv.baseScale, tilt: o.roll });
    const foot = tv.trip.mode === 'bo';
    if (tv.ring) tv.ring.visible = foot;
    tv.shadow.visible = tv.mesh.visible;
    tv.shadow.position.set(o.pos.x, (foot ? o.pos.y : tv.trip.route.p[0].y) + 0.025, o.pos.z);
    tv.shadow.scale.setScalar(foot ? 1 : 1.7);
    if (this._shouldFollowPlayer(pid)) this.followTargetPos.copy(o.pos);
    if (!o.done) return;
    tv.trip = null;
    if (tv.ring) tv.ring.visible = true;
    tv.shadow.scale.setScalar(1);
    this.particlePool.spawnDust(tv.mesh.position, 6, 0xfef3c7);
    const doneCb = tv.onWalkDone;
    tv.onWalkDone = null;
    doneCb?.();
  }

  _tokenBusy(tv) {
    return Boolean(tv.trip || tv.activeHop || tv.hopQueue.length);
  }

  /** Dừng mọi chuyển động đang dở của một quân cờ. */
  _stopToken(tv) {
    tv.hopQueue.length = 0;
    tv.activeHop = null;
    if (tv.trip) this.travel.cancel(tv.trip);
    tv.trip = null;
    if (tv.ring) tv.ring.visible = true;
    tv.mesh.scale.setScalar(tv.baseScale);
  }

  /** Điểm giữa làn đi của một ô: lệch ra phía ngoài để không giẫm lên quân đang đứng. */
  _lanePos(nodeId) {
    const vis = this.nodeVisuals.get(nodeId);
    const p = this._getTokenWorldPos(nodeId, 0);
    if (!vis) return p;
    const n = vis.node;
    const lay = n.layout || {};
    const c = n.coords;
    if (lay.isCorner) {
      const k = n.type === 'jail' ? 2.15 : 1.5;
      return p.set(c.x + Math.sign(c.x) * k, p.y, c.z + Math.sign(c.z) * k);
    }
    const base = n.trackPos || c;
    if (lay.side % 2 === 0) return p.set(base.x, p.y, base.z + Math.sign(base.z) * 0.78);
    return p.set(base.x + Math.sign(base.x) * 0.78, p.y, base.z);
  }

  /** Phương tiện sẽ dùng cho một lượt đi: { mode, icon, label }. */
  describeTravel(playerId, path = []) {
    const mode = chooseMode(this.tokenVisuals.get(playerId)?.nodeId, path);
    return { mode, ...MODES[mode] };
  }

  playTokenWalk(playerId, path, { speedMult = 1.0, onStepLand = null } = {}) {
    this.setSpeedMultiplier(speedMult);
    const tv = this.tokenVisuals.get(playerId);
    if (!tv || !Array.isArray(path) || path.length === 0) {
      return Promise.resolve();
    }
    this._prefetchLandmarkAt(path[path.length - 1]);

    this.followTargetPos.copy(tv.mesh.position);
    if (tv.onWalkDone) {
      const prevResolve = tv.onWalkDone;
      tv.onWalkDone = null;
      prevResolve();
    }
    this._stopToken(tv);
    const mode = chooseMode(tv.nodeId, path);
    const last = path.length - 1;
    const points = [tv.mesh.position.clone(), ...path.map((id, i) => (i === last ? this._getTokenWorldPos(id, tv.idx) : this._lanePos(id)))];
    return new Promise((resolve) => {
      tv.onWalkDone = resolve;
      tv.trip = this.travel.start(points, mode, {
        hex: this.playerHex[tv.idx % 4],
        seed: tv.idx * 1.7,
        onStep: (i) => {
          tv.nodeId = path[i];
          const vis = this.nodeVisuals.get(path[i]);
          if (vis) vis.bounceTimer = 0.22;
          if (i === last) this._spawnRipple(points[i + 1].clone().setY(points[i + 1].y + 0.02), this.playerHex[tv.idx % 4]);
          this.soundFx.playHop(i);
          return onStepLand?.(path[i], i);
        }
      });
      if (performance.now() > this._userCameraHoldUntil && !['overview', 'topdown'].includes(this._userCameraMode)) {
        this.cameraMode = this._userCameraMode === 'pov' ? 'pov' : 'cinematic';
        this._actionHoldUntil = performance.now() + (tv.trip.route.len / tv.trip.M.speed) * 1000 / speedMult + 1700 / speedMult;
      }
    });
  }

  playGoToJail(playerId, fromNodeId, jailNodeId = 'ben_pha_cho_gio', speedMult = 1.0) {
    this.setSpeedMultiplier(speedMult);
    const tv = this.tokenVisuals.get(playerId);
    if (!tv) return Promise.resolve();

    this.soundFx.playAlert();
    this._shakeTime = 0.16;
    const fromVis = fromNodeId ? this.nodeVisuals.get(fromNodeId) : null;
    if (fromVis) {
      this._spawnRipple(new THREE.Vector3(fromVis.node.coords.x, 2.5, fromVis.node.coords.z), 0xef4444);
    }
    this.followTargetPos.copy(tv.mesh.position);
    if (performance.now() > this._userCameraHoldUntil && !['overview', 'topdown'].includes(this._userCameraMode)) {
      this.cameraMode = this._userCameraMode === 'pov' ? 'pov' : 'cinematic';
      this._actionHoldUntil = performance.now() + 950 / speedMult;
    }

    return new Promise((resolve) => {
      this._stopToken(tv);
      tv.walkPaused = false;
      tv.inJail = true;
      tv.onStepLand = null;
      tv.onWalkDone = resolve;
      tv.hopQueue.push({
        targetNodeId: jailNodeId,
        stepIdx: 0,
        duration: 0.72,
        arcHeight: 4.5,
        isFly: true
      });
    });
  }

  playBankruptFx(playerId) {
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    if (!tv) return;
    const pos = tv.mesh.position.clone();
    this.soundFx.playAlert();
    this._shakeTime = 0.22;
    this._spawnRipple(pos, 0xef4444);
    this.particlePool.spawnDust(pos, 18, 0xef4444);
    this._stopToken(tv);
    tv.walkPaused = false;
    tv.mesh.visible = false;
    tv.shadow.visible = false;
  }

  playAirportFlight(playerId, fromNodeId, toNodeId, speedMult = 1.0) {
    this.setSpeedMultiplier(speedMult);
    const tv = this.tokenVisuals.get(playerId);
    if (!tv) return Promise.resolve();
    this._prefetchLandmarkAt(toNodeId);

    const fromPos = this._getTokenWorldPos(fromNodeId, tv.idx);
    const toPos = this._getTokenWorldPos(toNodeId, tv.idx);
    this._flyingPlayerId = playerId;
    tv.mesh.visible = false;
    tv.shadow.visible = false;

    if (performance.now() > this._userCameraHoldUntil && !['overview', 'topdown'].includes(this._userCameraMode)) {
      this.cameraMode = this._userCameraMode === 'pov' ? 'pov' : 'cinematic';
      this._actionHoldUntil = performance.now() + 1800 / speedMult;
    }

    return new Promise((resolve) => {
      this.airplaneRig.fly(fromPos, toPos, {
        speedMult,
        onDone: () => {
          this._flyingPlayerId = null;
          tv.mesh.position.copy(toPos);
          tv.shadow.position.set(toPos.x, toPos.y + 0.025, toPos.z);
          tv.nodeId = toNodeId;
          tv.mesh.visible = true;
          tv.shadow.visible = true;
          this.followTargetPos.copy(toPos);
          this._spawnRipple(new THREE.Vector3(toPos.x, toPos.y + 0.02, toPos.z), this.playerHex[tv.idx % 4]);
          this.soundFx.playHop(4);
          resolve();
        }
      });
    });
  }

  playCardDraw(deck = 'chance', speedMult = 1.0) {
    this.setSpeedMultiplier(speedMult);
    return new Promise((resolve) => {
      this.cardDrawRig.play(deck, this.camera, { speedMult, onDone: resolve });
    });
  }

  playCardJump(playerId, fromNodeId, toNodeId, speedMult = 1.0) {
    this.setSpeedMultiplier(speedMult);
    const tv = this.tokenVisuals.get(playerId);
    if (!tv || !toNodeId || fromNodeId === toNodeId) return Promise.resolve();

    return new Promise((resolve) => {
      tv.onStepLand = null;
      tv.onWalkDone = resolve;
      tv.hopQueue.push({
        targetNodeId: toNodeId,
        stepIdx: 0,
        duration: 0.56,
        arcHeight: 3.6,
        isFly: true
      });
    });
  }

  playMoneyTransfer({ fromPlayerId = null, toPlayerId = null, amount = 0, anchorNodeId = null, colorHex = 0x22c55e }) {
    const absAmt = Math.abs(Math.round(Number(amount) || 0));
    if (absAmt === 0) return;

    this.soundFx.playCashRegister();
    const fromTv = fromPlayerId ? this.tokenVisuals.get(fromPlayerId) : null;
    const toTv = toPlayerId ? this.tokenVisuals.get(toPlayerId) : null;
    const nodeVis = anchorNodeId ? this.nodeVisuals.get(anchorNodeId) : null;
    const bankPos = nodeVis
      ? new THREE.Vector3(nodeVis.node.coords.x, 2.2, nodeVis.node.coords.z)
      : new THREE.Vector3(DRUM_CENTER.x, 2.0, DRUM_CENTER.z);

    if (fromTv && toTv && fromPlayerId !== toPlayerId) {
      // Từ thảm người trả → rơi xuống ô thu phí → tới thảm người nhận
      const stops = [{ playerId: fromPlayerId }];
      if (nodeVis) stops.push({ pos: this._coinDropPos(fromPlayerId, anchorNodeId) });
      stops.push({ playerId: toPlayerId });
      this.coinRig?.transfer(stops, { amount: absAmt, accentHex: colorHex });
      this.callbacks.onMoneyFloat?.(fromTv.mesh.position.clone().add(new THREE.Vector3(0, 1.5, 0)), -absAmt);
      this.callbacks.onMoneyFloat?.(toTv.mesh.position.clone().add(new THREE.Vector3(0, 1.7, 0)), absAmt);
      this.setEmote(fromPlayerId, 'sad', 1.6);
      this.setEmote(toPlayerId, 'cheer', 1.7);
      return;
    }

    if (toTv && Number(amount) >= 0) {
      this.coinRig?.transfer([{ pos: bankPos }, { pos: this._coinDropPos(toPlayerId) }, { playerId: toPlayerId }], { amount: absAmt, accentHex: 0x22c55e });
      this.callbacks.onMoneyFloat?.(toTv.mesh.position.clone().add(new THREE.Vector3(0, 1.6, 0)), absAmt);
      return;
    }

    if (fromTv) {
      this.coinRig?.transfer(
        [{ playerId: fromPlayerId }, { pos: nodeVis ? this._coinDropPos(fromPlayerId, anchorNodeId) : bankPos }],
        { amount: absAmt, accentHex: 0xf43f5e }
      );
      this.callbacks.onMoneyFloat?.(fromTv.mesh.position.clone().add(new THREE.Vector3(0, 1.5, 0)), -absAmt);
      return;
    }

    this.callbacks.onMoneyFloat?.(bankPos.clone().add(new THREE.Vector3(0, 1.5, 0)), Number(amount));
  }

  playPassGoFx(playerId, totalGain = 0) {
    const goVis = this.nodeVisuals.get('go_khoi_hanh');
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    const pos = goVis
      ? new THREE.Vector3(goVis.node.coords.x, 2.2, goVis.node.coords.z)
      : tv
        ? tv.mesh.position.clone()
        : new THREE.Vector3(0, 2.2, 21);

    this.soundFx.playPassGo();
    this.particlePool.spawnBurstRing(pos, 0xfacc15, 22);
    this.particlePool.spawnFireworks(pos, 18);
    this._spawnRipple(pos, 0xfacc15);
    this.setEmote(playerId, 'cheer', 1.6);
    if (tv && totalGain > 0) {
      this.coinRig?.transfer([{ pos }, { playerId }], { amount: totalGain, accentHex: 0xfacc15 });
    }
    if (totalGain > 0) {
      this.callbacks.onMoneyFloat?.((tv ? tv.mesh.position : pos).clone().add(new THREE.Vector3(0, 1.8, 0)), totalGain);
    }
  }

  playFestivalPotFx(playerId, amount = 0, isGain = true) {
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    const potPos = new THREE.Vector3(0, 1.9, 0);
    const tokenPos = tv ? tv.mesh.position.clone() : new THREE.Vector3(0, 2.1, -21);
    const absAmt = Math.abs(Math.round(Number(amount) || 0));

    if (isGain) {
      this.soundFx.playCoin(true);
      this.coinRig?.transfer([{ pos: potPos }, { pos: this._coinDropPos(playerId) }, { playerId }], { amount: absAmt || 100, accentHex: 0x22c55e });
      if (absAmt > 0) {
        this.callbacks.onMoneyFloat?.(tokenPos.clone().add(new THREE.Vector3(0, 1.7, 0)), absAmt);
      }
    } else {
      this.soundFx.playAlert();
      this.coinRig?.transfer([{ playerId }, { pos: this._coinDropPos(playerId) }, { pos: potPos }], { amount: absAmt || 100, accentHex: 0xf43f5e });
      if (absAmt > 0) {
        this.callbacks.onMoneyFloat?.(tokenPos.clone().add(new THREE.Vector3(0, 1.6, 0)), -absAmt);
      }
    }
  }

  playTakeoverFx(nodeId, buyerId, oldOwnerId, amount = 0) {
    const vis = nodeId ? this.nodeVisuals.get(nodeId) : null;
    const pos = vis ? new THREE.Vector3(vis.node.coords.x, 2.2, vis.node.coords.z) : new THREE.Vector3(0, 2.2, 0);
    this.soundFx.playTakeover();
    this.particlePool.spawnBurstRing(pos, 0xf43f5e, 24);
    this._spawnRipple(pos, 0xf43f5e);
    this._shakeTime = 0.22;
    this.playMoneyTransfer({
      fromPlayerId: buyerId,
      toPlayerId: oldOwnerId,
      amount: Math.abs(amount),
      anchorNodeId: nodeId,
      colorHex: 0xf59e0b
    });
  }

  playLiquidateFx(nodeId, playerId, recovered = 0) {
    const vis = nodeId ? this.nodeVisuals.get(nodeId) : null;
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    const pos = vis
      ? new THREE.Vector3(vis.node.coords.x, 2.2, vis.node.coords.z)
      : new THREE.Vector3(DRUM_CENTER.x, 2.2, DRUM_CENTER.z);
    this.soundFx.playAlert();
    this._shakeTime = 0.14;
    this._spawnRipple(pos, 0xef4444);
    if (recovered > 0) {
      if (tv) {
        this.coinRig?.transfer([{ pos }, { playerId }], { amount: recovered, accentHex: 0x22c55e });
      }
      this.callbacks.onMoneyFloat?.((tv ? tv.mesh.position : pos).clone().add(new THREE.Vector3(0, 1.5, 0)), recovered);
    }
  }

  playUnmortgageFx(nodeId, playerId, cost = 0) {
    const vis = nodeId ? this.nodeVisuals.get(nodeId) : null;
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    const toPos = vis
      ? new THREE.Vector3(vis.node.coords.x, 2.2, vis.node.coords.z)
      : new THREE.Vector3(DRUM_CENTER.x, 2.2, DRUM_CENTER.z);
    const absCost = Math.abs(Math.round(Number(cost) || 0));
    this.soundFx.playCashRegister();
    if (absCost > 0) {
      if (tv) {
        this.coinRig?.transfer([{ playerId }, { pos: this._coinDropPos(playerId, nodeId) || toPos }], { amount: absCost, accentHex: 0xfacc15 });
      }
      this.callbacks.onMoneyFloat?.(toPos.clone().add(new THREE.Vector3(0, 1.5, 0)), -absCost);
    }
  }

  playVictoryFx(winnerId) {
    const tv = winnerId ? this.tokenVisuals.get(winnerId) : null;
    const winPos = tv ? tv.mesh.position.clone() : new THREE.Vector3(0, 2.4, 0);
    const centerPos = new THREE.Vector3(-2.5, 2.5, 0);
    this.soundFx.playVictory();
    this.particlePool.spawnFireworks(winPos, 40);
    this.particlePool.spawnFireworks(centerPos, 40);
    setTimeout(() => {
      this.particlePool.spawnFireworks(centerPos.clone().add(new THREE.Vector3(4, 0.5, -4)), 34);
    }, 350);
    setTimeout(() => {
      this.particlePool.spawnFireworks(centerPos.clone().add(new THREE.Vector3(-4, 0.5, 4)), 34);
    }, 700);
  }

  triggerMoneyJuice(nodeId, deltaAmount, ownerPlayerId = null, actorPlayerId = null) {
    const targetVis = nodeId ? this.nodeVisuals.get(nodeId) : null;
    const actorTv = actorPlayerId ? this.tokenVisuals.get(actorPlayerId) : null;
    const worldAnchor = targetVis
      ? new THREE.Vector3(targetVis.node.coords.x, 2.5, targetVis.node.coords.z)
      : actorTv
        ? actorTv.mesh.position.clone()
        : new THREE.Vector3(0, 2, 0);

    if (deltaAmount !== 0) {
      this.soundFx.playCoin(deltaAmount > 0);
      this.callbacks.onMoneyFloat?.(worldAnchor.clone().add(new THREE.Vector3(0, 1.4, 0)), deltaAmount);
    }

    if (ownerPlayerId && actorPlayerId && ownerPlayerId !== actorPlayerId) {
      const fromTv = this.tokenVisuals.get(actorPlayerId);
      const toTv = this.tokenVisuals.get(ownerPlayerId);
      if (fromTv && toTv) {
        this.particlePool.spawnBillStream(fromTv.mesh.position, toTv.mesh.position, 10, 0x22c55e);
      }
    }
  }

  projectWorldToScreen(worldPos) {
    const rect = this.renderer.domElement.getBoundingClientRect();
    const v = worldPos.clone().project(this.camera);
    if (v.z > 1) return null;
    return {
      x: (v.x * 0.5 + 0.5) * rect.width,
      y: (-v.y * 0.5 + 0.5) * rect.height
    };
  }

  _getPlaymatDeedTexture(node, level = 0, mortgaged = false) {
    const key = `${node.id}:${level}:${mortgaged ? 1 : 0}`;
    if (this._playmatCardTexCache.has(key)) {
      return this._playmatCardTexCache.get(key);
    }
    const accent = node.color || this.boardMeta?.clusters?.[node.cluster]?.color || TYPE_ACCENT[node.type] || '#334155';
    const manifestEntry = this.cardManifest?.[node.id] || {};
    const imgUrl = manifestEntry.cardUrl || manifestEntry.tileUrl || '';

    let tex = null;
    tex = makeCanvasTexture(384, 216, (ctx, w, h) => {
      const drawOverlay = () => {
        ctx.strokeStyle = mortgaged ? '#64748B' : '#E7D6B8';
        ctx.lineWidth = 5;
        ctx.strokeRect(2.5, 2.5, w - 5, h - 5);

        if (mortgaged) {
          ctx.fillStyle = 'rgba(15, 23, 42, 0.50)';
          ctx.fillRect(0, 0, w, h);
        }

        const badge = mortgaged
          ? 'CẦM CỐ'
          : level > 0
            ? `S${level}`
            : node.type === 'airport'
              ? 'SB'
              : node.type === 'extreme_point'
                ? 'CỰC'
                : '';
        if (badge) {
          ctx.font = `800 18px ${FONT_STACK}`;
          const tw = Math.ceil(ctx.measureText(badge).width) + 18;
          drawRoundedRect(ctx, w - tw - 10, 10, tw, 28, 7);
          ctx.fillStyle = mortgaged ? 'rgba(153, 27, 27, 0.92)' : 'rgba(15, 23, 42, 0.88)';
          ctx.fill();
          ctx.strokeStyle = mortgaged ? '#FCA5A5' : '#FACC15';
          ctx.lineWidth = 2;
          ctx.stroke();
          ctx.fillStyle = mortgaged ? '#FEE2E2' : '#FDE68A';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(badge, w - tw * 0.5 - 10, 24);
        }
      };

      // Vẽ tạm trong lúc ảnh bưu thiếp tải xong
      ctx.fillStyle = mortgaged ? '#334155' : '#FAF1DE';
      ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = accent;
      ctx.fillRect(0, 0, w, 46);
      ctx.fillStyle = '#1E140B';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = `800 22px ${FONT_STACK}`;
      ctx.fillText(shortTileName(node.name), w * 0.5, h * 0.52);
      drawOverlay();

      if (imgUrl && typeof Image !== 'undefined') {
        let img = this._playmatCardImgCache.get(imgUrl);
        if (!img) {
          img = new Image();
          img.crossOrigin = 'anonymous';
          img.src = imgUrl;
          this._playmatCardImgCache.set(imgUrl, img);
        }
        const paintImg = () => {
          // Tren tham the rat nho: chi lay phan tranh ben phai cua buu thiep va ghi ten that to
          const u = img.naturalWidth / 960;
          ctx.clearRect(0, 0, w, h);
          ctx.drawImage(img, 404 * u, 92 * u, 552 * u, 311 * u, 0, 0, w, h);
          ctx.fillStyle = accent;
          ctx.fillRect(0, h - 58, w, 58);
          ctx.fillStyle = 'rgba(20, 12, 6, 0.35)';
          ctx.fillRect(0, h - 58, w, 58);
          ctx.fillStyle = '#FFF8E8';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          const label = shortTileName(node.name);
          let px = 34;
          do {
            ctx.font = `800 ${px}px ${FONT_STACK}`;
            px -= 2;
          } while (px > 18 && ctx.measureText(label).width > w - 28);
          ctx.fillText(label, w * 0.5, h - 29);
          drawOverlay();
          if (tex) tex.needsUpdate = true;   // anh da co san trong bo nho dem thi ham chay truoc khi tex duoc gan
        };
        if (img.complete && img.naturalWidth > 0) {
          paintImg();
        } else {
          img.addEventListener('load', paintImg, { once: true });
        }
      }
    });
    this._playmatCardTexCache.set(key, tex);
    return tex;
  }

  _getPlaymatHeldTexture(label = 'THẺ GIỮ TAY', tone = '#0369A1') {
    const key = `held:${label}:${tone}`;
    if (this._playmatCardTexCache.has(key)) {
      return this._playmatCardTexCache.get(key);
    }
    const tex = makeCanvasTexture(192, 268, (ctx, w, h) => {
      ctx.fillStyle = tone;
      ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = '#FACC15';
      ctx.lineWidth = 8;
      drawRoundedRect(ctx, 8, 8, w - 16, h - 16, 12);
      ctx.stroke();
      ctx.fillStyle = '#FFFDF5';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const lines = wrapTextLines(ctx, label, w - 34).slice(0, 3);
      ctx.font = `800 22px ${FONT_STACK}`;
      lines.forEach((ln, idx) => {
        ctx.fillText(ln, w * 0.5, h * 0.5 + (idx - (lines.length - 1) * 0.5) * 30);
      });
    });
    this._playmatCardTexCache.set(key, tex);
    return tex;
  }

  _clearPlaymatProps() {
    while (this._playmatGroup.children.length > 0) {
      const child = this._playmatGroup.children[0];
      this._playmatGroup.remove(child);
      child.traverse((obj) => {
        if (obj.isMesh) {
          obj.geometry?.dispose();
          if (Array.isArray(obj.material)) {
            obj.material.forEach((m) => m?.dispose());
          } else {
            obj.material?.dispose();
          }
        }
      });
    }
    this._playmatInteractiveTargets = [];
    this._playmatPulseAnims = [];
  }

  syncPlaymatProps(statePatch) {
    if (!statePatch || !Array.isArray(statePatch.players)) return;
    const players = statePatch.players;
    const ownership = statePatch.ownership || {};
    // Tiền: chồng xu có hoạt ảnh riêng, không dựng lại cả thảm khi số dư đổi
    this.coinRig?.syncPlayers(players, (_p, i) => `#${this.playerHex[i % this.playerHex.length].toString(16).padStart(6, '0')}`);
    const sig = JSON.stringify({
      p: players.map((p) => [p.id, p.bankrupt ? 1 : 0, (p.cards || p.heldCards || []).length]),
      o: Object.entries(ownership).sort((a, b) => a[0].localeCompare(b[0])).map(([k, v]) => [k, v?.o || '', v?.s || 0, v?.m ? 1 : 0])
    });
    if (sig === this._playmatStateSignature) return;
    this._playmatStateSignature = sig;

    this._clearPlaymatProps();

    const woodEdgeColor = 0xe7d6b8;

    players.slice(0, 4).forEach((p, idx) => {
      if (p.bankrupt) return;
      const spec = SEATS[idx % 4];
      const matRoot = new THREE.Group();
      matRoot.position.set(spec.x, FELT_TOP_Y, spec.z);
      matRoot.rotation.y = spec.rotY;
      this._playmatGroup.add(matRoot);

      const edgeMat = new THREE.MeshStandardMaterial({ color: woodEdgeColor, roughness: 0.84, metalness: 0.0, envMapIntensity: 0.20 });

      // 1. Khay Trái (lu ∈ [-15.9 .. -4.9]): Sổ Bất Động Sản dưới dạng Bưu Thiếp ngang 16:9 thật
      const ownedList = Object.entries(ownership)
        .filter(([, own]) => own && own.o === p.id)
        .map(([nodeId, own]) => ({ node: this.nodeVisuals.get(nodeId)?.node, nodeId, own }))
        .filter((item) => item.node);

      const dense = ownedList.length > 12;
      const cols = dense ? 5 : 4;
      const rows = Math.max(1, Math.ceil(Math.min(20, ownedList.length) / cols));
      const colStep = dense ? 2.08 : 2.58;
      const rowStep = dense ? 1.26 : 1.54;
      const cardW = dense ? 1.92 : 2.36;
      const cardD = dense ? 1.10 : 1.34;
      const startU = dense ? -14.56 : -14.27;

      ownedList.slice(0, 20).forEach((item, ci) => {
        const col = ci % cols;
        const row = Math.floor(ci / cols);
        const lu = startU + col * colStep;
        const ld = 0.72 + (row - (rows - 1) * 0.5) * rowStep;
        const cardH = 0.045;
        const faceTex = this._getPlaymatDeedTexture(item.node, item.own.s, item.own.m);
        const faceMat = new THREE.MeshStandardMaterial({ map: faceTex, roughness: 0.86, metalness: 0.0, envMapIntensity: 0.18 });
        const cardMesh = new THREE.Mesh(
          slabGeometry(cardW, cardH, cardD),
          [edgeMat, faceMat]
        );
        const baseY = cardH * 0.5;
        cardMesh.position.set(lu, baseY, ld);
        cardMesh.rotation.y = ((ci % 3) - 1) * 0.015;
        cardMesh.castShadow = true;
        cardMesh.receiveShadow = true;
        cardMesh.userData = {
          playmatAction: 'card',
          nodeId: item.nodeId,
          playerId: p.id,
          baseY
        };
        matRoot.add(cardMesh);
        this._playmatInteractiveTargets.push(cardMesh);
      });

      // 2. Khay Giữa (lu ∈ [-3.9 .. +6.7]): các chồng Xu Đông Sơn, xem coins3d.js

      // 3. Khay Phải (lu ∈ [+7.8 .. +15.8]): Thẻ Giữ Tay (7 thẻ đặc biệt từ journey_cards.json)
      const HELD_CARD_VISUALS = {
        get_out_of_jail_free: { label: 'VÉ ƯU TIÊN PHÀ', tone: '#B45309' },
        choose_destination: { label: 'CHỌN ĐÍCH ĐẾN', tone: '#0369A1' },
        remote_upgrade_stage2: { label: 'NÂNG TỪ XA S2', tone: '#15803D' },
        toll_shield_half: { label: 'GIẢM 50% PHÍ', tone: '#0E7490' },
        free_flight_voucher: { label: 'VÉ BAY MIỄN PHÍ', tone: '#1D4ED8' },
        build_discount_50: { label: 'GIẢM 50% XÂY', tone: '#7C3AED' },
        tax_amnesty_shield: { label: 'MIỄN THUẾ', tone: '#0F766E' }
      };
      const rawCards = p.cards || p.heldCards || [];
      const heldItems = rawCards.map((cid) => {
        if (cid && typeof cid === 'object') return { label: cid.title || 'THẺ GIỮ TAY', tone: '#0369A1' };
        return HELD_CARD_VISUALS[cid] || { label: String(cid || 'THẺ GIỮ TAY').toUpperCase(), tone: '#0369A1' };
      });
      heldItems.slice(0, 6).forEach((hc, hi) => {
        const col = hi % 3;
        const row = Math.floor(hi / 3);
        const lu = 9.0 + col * 2.25;
        const ld = heldItems.length > 3 ? (row === 0 ? -1.4 : 1.4) : 0;
        const hCard = 0.06;
        const hMat = new THREE.MeshStandardMaterial({
          map: this._getPlaymatHeldTexture(hc.label, hc.tone),
          roughness: 0.4
        });
        const heldMesh = new THREE.Mesh(
          slabGeometry(1.75, hCard, 2.45),
          [edgeMat, hMat]
        );
        const baseY = hCard * 0.5;
        heldMesh.position.set(lu, baseY, ld);
        heldMesh.castShadow = true;
        heldMesh.userData = {
          playmatAction: 'held',
          playerId: p.id,
          label: hc.label,
          baseY
        };
        matRoot.add(heldMesh);
        this._playmatInteractiveTargets.push(heldMesh);
      });

      edgeMat.dispose();
    });
  }

  _createPlayerTokenMesh(idx, playerId = null) {
    const want = this._chosenCharacters.get(playerId);
    const entry = this.characterTemplates.get(want) || this.characterTemplates.get(this.characters?.characters[idx % 4]?.id);
    if (entry) return { ...this._buildCharacter(entry, idx), characterId: entry.def.id };
    if (this.tokenTemplates[idx]) {
      const clone = this.tokenTemplates[idx].clone(true);
      clone.scale.setScalar(1.25);
      return { grp: clone, rig: null };
    }
    const mesh = new THREE.Mesh(
      new THREE.ConeGeometry(0.32, 0.85, 12),
      new THREE.MeshStandardMaterial({ color: this.playerHex[idx % 4], roughness: 0.3 })
    );
    mesh.position.y = 0.42;
    mesh.castShadow = true;
    return { grp: mesh, rig: null };
  }

  _getTokenWorldPos(nodeId, playerIdx, playerObj = null) {
    const { ringRaise, tileTopY } = this._getLayoutHeights();
    const cornerTopY = ringRaise + 0.39;
    const edgeTopY = tileTopY + 0.01;
    const vis = this.nodeVisuals.get(nodeId);
    if (!vis) return new THREE.Vector3(0, edgeTopY, 0);
    const n = vis.node;
    const lay = n.layout || {};
    const slot = playerIdx % 4;

    if (n.type === 'jail' || n.id === 'ben_pha_cho_gio') {
      if (playerObj?.inJail && n.jailCellPos) {
        const cellOff = [
          [-0.44, -0.44],
          [0.44, -0.44],
          [0.44, 0.44],
          [-0.44, 0.44]
        ][slot];
        return new THREE.Vector3(n.jailCellPos.x + cellOff[0], tileTopY - 0.04, n.jailCellPos.z + cellOff[1]);
      }
      const lLane = [
        [n.coords.x - 2.05, n.coords.z + 2.05],
        [n.coords.x - 0.65, n.coords.z + 2.25],
        [n.coords.x - 2.25, n.coords.z + 0.45],
        [n.coords.x + 1.05, n.coords.z + 2.25]
      ][slot];
      return new THREE.Vector3(lLane[0], cornerTopY, lLane[1]);
    }

    const base = n.trackPos || n.tokenPos || n.coords;
    if (lay.isCorner) {
      const cOff = n.type === 'go'
        ? [
            [1.05, 0.95],
            [1.45, -0.85],
            [-0.75, 1.35],
            [0.15, 1.45]
          ][slot]
        : [
            [-0.85, -0.85],
            [0.85, -0.85],
            [0.85, 0.85],
            [-0.85, 0.85]
          ][slot];
      return new THREE.Vector3(n.coords.x + cOff[0], cornerTopY, n.coords.z + cOff[1]);
    }

    const offsetSlot = slot - 1.5;
    let ox = 0;
    let oz = 0;
    if (lay.side % 2 === 0) {
      ox = offsetSlot * 0.48;
    } else {
      oz = offsetSlot * 0.48;
    }
    return new THREE.Vector3(base.x + ox, edgeTopY, base.z + oz);
  }

  _pickBoardTarget(clientX, clientY) {
    const dom = this.renderer.domElement;
    const rect = dom.getBoundingClientRect();
    if (!rect.width || !rect.height) return null;
    this.pointer.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    this.pointer.y = -((clientY - rect.top) / rect.height) * 2 + 1;
    this.raycaster.setFromCamera(this.pointer, this.camera);

    // Tầng 1: Prop tương tác trên 4 Playmat (chỉ kiểm tra mesh đang hiển thị)
    const playmatTargets = [...(this._playmatInteractiveTargets || []), ...(this.coinRig?.hitTargets || [])];
    if (playmatTargets.length > 0) {
      const visiblePm = playmatTargets.filter((m) => m.visible);
      if (visiblePm.length > 0) {
        const pmHits = this.raycaster.intersectObjects(visiblePm, false);
        if (pmHits.length > 0) {
          return { kind: 'playmat', hitMesh: pmHits[0].object };
        }
      }
    }

    // Tầng 2: Ô bàn cờ (mặt hitMesh khít ô) + Chip chủ đang hiện + 34 mảnh tỉnh (strict recursive=false)
    const candidates = [...this._tileHitMeshes, ...this._provinceHitMeshes];
    for (const vis of this.nodeVisuals.values()) {
      if (vis.ownerChip && vis.ownerChip.visible) candidates.push(vis.ownerChip);
    }
    if (!candidates.length) return null;
    const hits = this.raycaster.intersectObjects(candidates, false);
    for (const h of hits) {
      const ud = h.object?.userData;
      if (ud?.nodeId) {
        return { kind: ud.hitKind === 'tile' ? 'tile' : 'province', nodeId: ud.nodeId };
      }
    }
    return null;
  }

  _bindInteractions() {
    const dom = this.renderer.domElement;
    const activePointers = new Map();
    let primaryPointerId = null;
    let hadMultiTouch = false;
    let downX = 0;
    let downY = 0;
    let maxMove = 0;
    let lastHoverTs = 0;

    this.controls.addEventListener('start', () => {
      this._desiredStaticCam = false;
      this._userCameraHoldUntil = performance.now() + 3000;
    });

    dom.addEventListener('pointerdown', (e) => {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      this.soundFx.unlock();
      activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (activePointers.size > 1) {
        hadMultiTouch = true;
      } else {
        primaryPointerId = e.pointerId;
        hadMultiTouch = false;
        downX = e.clientX;
        downY = e.clientY;
        maxMove = 0;
      }
    });

    dom.addEventListener('pointermove', (e) => {
      if (e.pointerId === primaryPointerId) {
        const d = Math.hypot(e.clientX - downX, e.clientY - downY);
        if (d > maxMove) maxMove = d;
      }
      if (e.pointerType === 'mouse' && e.buttons === 0) {
        const now = performance.now();
        if (now - lastHoverTs < 45) return;
        lastHoverTs = now;
        const picked = this._pickBoardTarget(e.clientX, e.clientY);
        dom.style.cursor = picked ? 'pointer' : '';
        this._setHoveredNode(picked && picked.kind !== 'playmat' ? picked.nodeId : null);
      }
    });

    dom.addEventListener('pointerleave', () => {
      dom.style.cursor = '';
      this._setHoveredNode(null);
    });

    const clearPointer = (e) => {
      activePointers.delete(e.pointerId);
      if (activePointers.size === 0) {
        primaryPointerId = null;
      }
    };

    dom.addEventListener('pointercancel', clearPointer);

    dom.addEventListener('pointerup', (e) => {
      const isPrimary = e.pointerId === primaryPointerId;
      const moveDist = Math.max(maxMove, Math.hypot(e.clientX - downX, e.clientY - downY));
      const clickThresh = e.pointerType === 'touch' ? 14 : 9;
      const multi = hadMultiTouch;
      clearPointer(e);

      if (!isPrimary || multi || moveDist > clickThresh) return;
      const picked = this._pickBoardTarget(e.clientX, e.clientY);
      if (!picked) return;

      if (picked.kind === 'playmat') {
        const hitMesh = picked.hitMesh;
        const ud = hitMesh.userData || {};
        this.soundFx.playWoodTap?.();
        if (ud.playmatAction === 'money') this.coinRig?.poke(ud.playerId);
        else this._playmatPulseAnims.push({ mesh: hitMesh, baseY: ud.baseY ?? hitMesh.position.y, t: 0, duration: 0.42 });
        if (ud.playmatAction === 'card' && ud.nodeId) {
          this.setInspectedNode(ud.nodeId);
          this.callbacks.onPlaymatCardClick?.(ud.nodeId, ud.playerId);
          return;
        }
        if (ud.playmatAction === 'money') {
          this.callbacks.onPlaymatMoneyClick?.(ud.playerId, ud.denom, ud.count);
          return;
        }
        if (ud.playmatAction === 'held') {
          this.callbacks.onPlaymatHeldClick?.(ud.playerId, ud.label);
          return;
        }
        return;
      }

      if (picked.nodeId) {
        const vis = this.nodeVisuals.get(picked.nodeId);
        if (vis) vis.bounceTimer = 0.16;
        this.soundFx.playWoodTap?.();
        this.setInspectedNode(picked.nodeId);
        this.callbacks.onNodeInspect?.(picked.nodeId);
      }
    });

    window.addEventListener('resize', () => this.onResize());
  }

  onResize() {
    const w = this.container.clientWidth || window.innerWidth;
    const h = this.container.clientHeight || window.innerHeight;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
    this.labelRenderer.setSize(w, h);
    this._updateDiceCameraLayout(w, h);
    if (this.cameraMode === 'topdown') {
      const td = this._computeTopDownCamera();
      this._staticCamTarget.set(...td.target);
      this._staticCamPos.set(...td.pos);
    } else if (this.cameraMode === 'overview') {
      const ov = this._computeOverviewCamera();
      this._staticCamTarget.set(...ov.target);
      this._staticCamPos.set(...ov.pos);
    }
    this._lastInsetShown = null;
    this._updateSovereigntyOverlay();
    if (this.composer) this.composer.setSize(w, h);
    if (this.bloomPass) this.bloomPass.setSize(w, h);
  }

  _updateVietnamDiorama(dt, elapsed) {
    const lerpf = dampFactor(6.0, dt);
    const tmpUnowned = new THREE.Color(0xffffff);
    const tmpOwned = new THREE.Color();
    const tmpTint = new THREE.Color();

    const upVec = new THREE.Vector3(0, 1, 0);
    const beamVec = new THREE.Vector3();
    const beamQuat = new THREE.Quaternion();

    for (const d of this.provinceDiorama.values()) {
      const targetLiftT = d.owned ? 1 : 0;
      d.liftT = THREE.MathUtils.lerp(d.liftT || 0, targetLiftT, lerpf);
      const k = THREE.MathUtils.lerp(1, d.liftScale || 1.14, d.liftT);

      const bob = d.owned ? Math.sin(elapsed * 2.1 + d.phase) * 0.085 : 0;
      const desiredY = d.targetY + bob + (d.isHoveredOrSelected && !d.owned ? 0.14 : 0);
      d.currentY = THREE.MathUtils.lerp(d.currentY, desiredY, lerpf);

      // Tách nhẹ vị trí X/Z theo tỷ lệ liftT (bố cục kiểm toán 0 chồng lấn)
      const curX = THREE.MathUtils.lerp(d.baseX, d.liftX ?? d.baseX, d.liftT);
      const curZ = THREE.MathUtils.lerp(d.baseZ, d.liftZ ?? d.baseZ, d.liftT);
      d.curX = curX;
      d.curZ = curZ;

      const baseCx = d.baseX + (d.localCenterX || 0);
      const baseCz = d.baseZ + (d.localCenterZ || 0);
      const curCx = curX + (d.localCenterX || 0) * k;
      const curCz = curZ + (d.localCenterZ || 0) * k;

      d.mesh.position.set(curX, d.currentY, curZ);
      d.mesh.scale.setScalar(k);

      d.shadowPlane.position.x = curCx;
      d.shadowPlane.position.z = curCz;
      d.haloPlane.position.x = baseCx;
      d.haloPlane.position.z = baseCz;

      if (d.owned || d.liftT > 0.01) {
        const liftRatio = Math.min(1, Math.max(0, (d.currentY - d.restY) / 3.4));
        d.shadowPlane.visible = true;
        d.shadowMat.opacity = 0.52 * liftRatio;
        d.shadowPlane.scale.setScalar(k * (0.95 + liftRatio * 0.22));
        d.haloPlane.visible = d.owned;
        d.haloMat.opacity = d.owned ? (0.38 + 0.14 * Math.sin(elapsed * 3.0 + d.phase)) * liftRatio : 0;
        d.haloPlane.scale.setScalar(k);
        if (d.pillarMesh) {
          const seaFloor = (d.seaWellY ?? 0.55) + 0.05;
          beamVec.set(curCx - baseCx, Math.max(0.05, d.currentY - seaFloor), curCz - baseCz);
          const len = beamVec.length();
          d.pillarMesh.visible = true;
          d.pillarMesh.position.set((baseCx + curCx) * 0.5, (seaFloor + d.currentY) * 0.5, (baseCz + curCz) * 0.5);
          if (len > 1e-4) {
            beamVec.divideScalar(len);
            beamQuat.setFromUnitVectors(upVec, beamVec);
            d.pillarMesh.quaternion.copy(beamQuat);
          }
          const wide = THREE.MathUtils.clamp(Math.min(d.halfW || 1, d.halfD || 1) * 0.8, 0.45, 1.3) * k;
          d.pillarMesh.scale.set(wide, len, wide);
          d.pillarMat.uniforms.uOpacity.value = 0.62 * liftRatio;
        }
      } else {
        d.shadowPlane.visible = false;
        d.haloPlane.visible = false;
        if (d.pillarMesh) d.pillarMesh.visible = false;
      }

      if (d.owned) {
        const tilt = 0.014;
        d.mesh.rotation.x = Math.sin(elapsed * 1.4 + d.phase) * tilt;
        d.mesh.rotation.z = Math.cos(elapsed * 1.2 + d.phase) * tilt;
        const hex = this.playerHex[Math.max(0, d.ownerIdx) % this.playerHex.length];
        tmpTint.setHex(hex);
        tmpOwned.setHex(0xffffff).lerp(tmpTint, 0.1); // giữ màu địa hình, màu chủ sở hữu nằm ở vách và viền
        d.mat.userData.owner?.value.set(tmpTint.r, tmpTint.g, tmpTint.b, d.liftT);
        d.mat.color.lerp(tmpOwned, lerpf);
        d.mat.emissive.setHex(hex);
        d.mat.emissiveIntensity = d.isHoveredOrSelected ? 0.16 : d.stage >= 3 ? 0.07 : 0.03;
        d.edgeMat.color.setHex(d.isHoveredOrSelected ? 0xffffff : 0xffe39a);
        d.edgeMat.opacity = 0.95;
      } else {
        d.mesh.rotation.x = THREE.MathUtils.lerp(d.mesh.rotation.x, 0, lerpf);
        d.mesh.rotation.z = THREE.MathUtils.lerp(d.mesh.rotation.z, 0, lerpf);
        d.mat.color.lerp(tmpUnowned, lerpf);
        if (d.mat.userData.owner) d.mat.userData.owner.value.w = d.liftT;
        d.mat.emissive.setHex(d.isHoveredOrSelected ? 0xf5b82e : 0x000000);
        d.mat.emissiveIntensity = d.isHoveredOrSelected ? 0.22 : 0;
        d.edgeMat.color.setHex(d.isHoveredOrSelected ? 0x38bdf8 : 0xfff0c2);
        d.edgeMat.opacity = d.isHoveredOrSelected ? 1.0 : 0.45;
      }
    }
  }

  _animate() {
    this._rafId = requestAnimationFrame(this._animate);
    const rawDt = this._clock.getDelta();
    const dt = Math.min(0.05, rawDt);
    this._adaptResolution(rawDt);
    const elapsed = this._clock.elapsedTime;
    const now = performance.now();

    // 1. Nhô nảy nhà trong khe ô vòng ngoài & độ lún nảy ô
    for (const vis of this.nodeVisuals.values()) {
      if (vis.domeT !== undefined && vis.domeT < 1) {
        // Tủ kính chụp xuống từ trên cao, nảy nhẹ một nhịp khi vừa mua
        vis.domeT = Math.min(1, vis.domeT + dt / 0.75);
        const u = vis.domeT;
        const fall = Math.min(1, u / 0.6);
        vis.glassDome.position.y = u < 0.6 ? 2.6 * (1 - fall * fall) : 0.16 * Math.sin(((u - 0.6) / 0.4) * Math.PI) * (1 - u);
        vis.glassDome.scale.setScalar(u < 0.6 ? 0.9 + 0.1 * fall : 1);
        if (u >= 1) vis.glassDome.position.y = 0;
      }
      if (vis.bounceTimer > 0) {
        vis.bounceTimer = Math.max(0, vis.bounceTimer - dt);
        const bp = 1 - vis.bounceTimer / 0.22;
        vis.group.position.y = vis.baseY - Math.sin(bp * Math.PI) * 0.08;
      } else {
        vis.group.position.y = vis.baseY;
      }
    }

    for (let i = this.popAnimations.length - 1; i >= 0; i--) {
      if (stepBuild(this.popAnimations[i], dt, this._buildFx)) this.popAnimations.splice(i, 1);
    }

    // 2. Cập nhật Sa bàn Việt Nam 34 tỉnh nổi lơ lửng + Trống đồng quay bi + Xu Đông Sơn + Máy bay + Bài 3D + Hạt + Xúc xắc fallback
    this._updateVietnamDiorama(dt, elapsed);
    this.stage?.update(dt);
    if (this.weatherRig) {
      this.weatherRig.update(dt, this.camera, this.controls.target);
      this.terrain?.update(dt, this.stage?.mix || 0, this.weatherRig.engineWeather === 'storm', this.weatherRig);
      if (this._baseHemi) this.hemiLight.intensity = this._baseHemi * (1 + 1.1 * (this.weatherRig.flash || 0) * (this._lastWeather === 'storm' ? 1 : 0.35));
    }
    this.drumRig.update(dt);
    this.coinRig?.update(dt);
    this.airplaneRig.update(dt);
    this.cardDrawRig.update(dt);
    this.diceRig.update(dt);
    this.particlePool.update(dt);

    if (this._sovereigntyStarBeacons?.length) {
      this._sovereigntyStarBeacons.forEach((sb, idx) => {
        const pulse = 1 + 0.14 * Math.sin(elapsed * 2.8 + idx * 1.4);
        sb.haloMesh.scale.setScalar(pulse);
        sb.haloMat.opacity = 0.42 + 0.24 * Math.sin(elapsed * 2.8 + idx * 1.4);
      });
    }

    for (let i = this._playmatPulseAnims.length - 1; i >= 0; i--) {
      const pm = this._playmatPulseAnims[i];
      pm.t += dt;
      const p = Math.min(1, pm.t / pm.duration);
      pm.mesh.position.y = pm.baseY + Math.sin(p * Math.PI) * 0.42;
      if (p >= 1) {
        pm.mesh.position.y = pm.baseY;
        this._playmatPulseAnims.splice(i, 1);
      }
    }

    // 3. Quân cờ: đi bộ, đi tàu xe, hoặc nhảy bổng (thẻ đưa đi, vào Bến Phà Chờ Gió)
    let anyTokenMoving = false;
    let movingPlayerId = null;
    const tdt = dt * (this._speedMultiplier || 1.0);
    this.travel.light = this.stage ? 1 - 0.45 * this.stage.mix : 1;
    for (const [pid, tv] of this.tokenVisuals.entries()) {
      if (tv.trip) {
        anyTokenMoving = true;
        movingPlayerId = pid;
        this._stepTrip(pid, tv, tdt);
        continue;
      }
      if (!tv.activeHop && !tv.hopQueue.length) {
        // Đứng yên thì quay mặt ra ngoài bàn, phía người chơi
        const q = tv.mesh.position;
        const ax = Math.abs(q.x) > Math.abs(q.z) ? Math.sign(q.x) : 0;
        poseToken(tv.mesh, (tv.pose ||= {}), ax, ax ? 0 : Math.sign(q.z) || 1, 0, dt, 5);
      }
      if (tv.rig && tv.mesh.visible) {
        tv.rig.update(dt, tv.activeHop ? 'air' : tv.inJail ? 'sad' : pid === this._activePlayerId ? 'active' : 'idle');
      }
      if (!tv.activeHop && !tv.walkPaused && tv.hopQueue.length > 0) {
        const next = tv.hopQueue.shift();
        const fromPos = tv.mesh.position.clone();
        const toPos = this._getTokenWorldPos(next.targetNodeId, tv.idx, {
          inJail: tv.inJail && (next.targetNodeId === 'ben_pha_cho_gio' || next.targetNodeId === 'nha_tu_con_dao')
        });
        tv.activeHop = { ...next, fromPos, toPos, t: 0 };
        tv.nodeId = next.targetNodeId;
      }

      if (tv.activeHop) {
        anyTokenMoving = true;
        movingPlayerId = pid;
        const hop = tv.activeHop;
        hop.t += dt * (this._speedMultiplier || 1.0);
        const p = Math.min(1, hop.t / hop.duration);
        const pose = hopPose(p);
        tv.mesh.position.lerpVectors(hop.fromPos, hop.toPos, pose.k);
        const groundY = tv.mesh.position.y;
        const arc = pose.h * hop.arcHeight;
        tv.mesh.position.y += arc;
        const spread = hop.isFly ? 0.5 : 1;
        tv.mesh.scale.set(
          tv.baseScale * (1 + (pose.sx - 1) * spread),
          tv.baseScale * (1 + (pose.sy - 1) * spread),
          tv.baseScale * (1 + (pose.sx - 1) * spread)
        );
        poseToken(tv.mesh, (tv.pose ||= {}), hop.toPos.x - hop.fromPos.x, hop.toPos.z - hop.fromPos.z, pose.lean, dt * (this._speedMultiplier || 1), 20);

        tv.shadow.position.set(tv.mesh.position.x, groundY + 0.025, tv.mesh.position.z);
        tv.shadow.scale.setScalar(Math.max(0.45, 1 + arc * 0.10));
        tv.shadow.material.opacity = Math.max(0.25, 1 - arc * 0.42);
        if (this._shouldFollowPlayer(pid)) {
          this.followTargetPos.copy(tv.mesh.position);
        }

        if (p >= 1) {
          tv.mesh.position.copy(hop.toPos);
          tv.mesh.scale.setScalar(tv.baseScale);
          tv.shadow.position.set(hop.toPos.x, hop.toPos.y + 0.025, hop.toPos.z);
          tv.shadow.scale.setScalar(1);
          tv.shadow.material.opacity = 1;

          const landedVis = this.nodeVisuals.get(hop.targetNodeId);
          if (landedVis) {
            landedVis.bounceTimer = 0.22;
            this._spawnRipple(new THREE.Vector3(hop.toPos.x, hop.toPos.y + 0.02, hop.toPos.z), this.playerHex[tv.idx % 4]);
          }
          this.particlePool.spawnDust(hop.toPos, hop.isFly ? 14 : 6, 0xfef3c7);
          this.soundFx.playHop(hop.stepIdx);
          const stepCb = tv.onStepLand;
          const stepNode = hop.targetNodeId;
          const stepIdx = hop.stepIdx;
          tv.activeHop = null;

          if (stepCb) {
            const maybePromise = stepCb(stepNode, stepIdx);
            if (maybePromise && typeof maybePromise.then === 'function') {
              tv.walkPaused = true;
              maybePromise.finally(() => {
                tv.walkPaused = false;
                if (tv.hopQueue.length === 0 && !tv.activeHop && tv.onWalkDone) {
                  const doneCb = tv.onWalkDone;
                  tv.onWalkDone = null;
                  tv.onStepLand = null;
                  doneCb();
                }
              });
            }
          }
          if (!tv.walkPaused && tv.hopQueue.length === 0 && tv.onWalkDone) {
            const doneCb = tv.onWalkDone;
            tv.onWalkDone = null;
            tv.onStepLand = null;
            doneCb();
          }
        }
      }
    }

    // 4. Vòng sóng lan tỏa (Ripple)
    for (let i = this.ripples.length - 1; i >= 0; i--) {
      const r = this.ripples[i];
      r.t += dt;
      const p = Math.min(1, r.t / r.duration);
      r.mesh.scale.setScalar(1 + p * 1.6);
      r.mat.opacity = 0.88 * (1 - p);
      if (p >= 1) {
        this.scene.remove(r.mesh);
        r.geo.dispose();
        r.mat.dispose();
        this.ripples.splice(i, 1);
      }
    }

    // 5. Camera Tự Zoom Vòng Quay + 4 Chế Độ: Đỉnh / Chéo / POV / Theo dõi
    const isStaticCam = ['overview', 'topdown'].includes(this.cameraMode) || ['overview', 'topdown'].includes(this._userCameraMode);

    if (this._preFocusState && (isStaticCam || now <= this._userCameraHoldUntil)) {
      const resolvePre = this._preFocusState.resolve;
      this._preFocusState = null;
      resolvePre?.();
    }

    const wantDrumZoom =
      !isStaticCam &&
      this.autoZoomDrum &&
      this.drumRig.isSpinning() &&
      now > this._userCameraHoldUntil &&
      this._shouldFollowPlayer(this._rollingPlayerId);

    if (wantDrumZoom) {
      if (!this._wasDrumZooming) {
        this._savedCamBeforeDrum = null;
        this._wasDrumZooming = true;
        this._drumZoomReturnAt = 0;
        this._desiredStaticCam = false;
      }
      this.cam.follow(this._drumCamPos, this._drumCamTarget, 4.6, dt);
    } else if (this._wasDrumZooming) {
      this._wasDrumZooming = false;
      this._drumZoomReturnAt = 0;
      this._savedCamBeforeDrum = null;
    }

    if (isStaticCam) {
      if (this._desiredStaticCam) {
        this.cam.follow(this._staticCamPos, this._staticCamTarget, 3.8, dt);
        if (this.camera.position.distanceTo(this._staticCamPos) < 0.05 && this.controls.target.distanceTo(this._staticCamTarget) < 0.05) {
          this._desiredStaticCam = false;
        }
      }
    } else if (!wantDrumZoom && (this._preFocusState || now < this._preFocusHoldUntil) && now > this._userCameraHoldUntil) {
      this.cam.follow(this._preFocusCamPos, this._preFocusTarget, 9, dt);
      if (this._preFocusState) {
        this._preFocusState.t += dt;
        const arrived =
          this.controls.target.distanceTo(this._preFocusTarget) < 2.0 &&
          this.camera.position.distanceTo(this._preFocusCamPos) < 3.6;
        if (arrived || this._preFocusState.t >= this._preFocusState.maxSec) {
          const resolvePre = this._preFocusState.resolve;
          this._preFocusState = null;
          this._preFocusHoldUntil = now + 160;
          resolvePre?.();
        }
      }
    } else if (this.cameraMode === 'pov' && now > this._userCameraHoldUntil) {
      const focusTv = this._getFocusTokenForPov(movingPlayerId);
      if (this.airplaneRig.isFlying() && this._shouldFollowPlayer(this._flyingPlayerId)) {
        const planePos = this.airplaneRig.getFocusPosition();
        const dir = new THREE.Vector3(0, 0, 1).applyQuaternion(this.airplaneRig.group.quaternion).setY(0);
        if (dir.lengthSq() < 0.01) dir.set(0, 0, 1);
        else dir.normalize();
        const targetPos = planePos.clone().addScaledVector(dir, 5.5);
        this._desiredCam.copy(planePos).addScaledVector(dir, -6.2);
        this._desiredCam.y = planePos.y + 2.4;
        this.cam.follow(this._desiredCam, targetPos, 5.2, dt, { crane: 0 });
      } else if (this.drumRig.isSpinning() && this._shouldFollowPlayer(this._rollingPlayerId)) {
        this.cam.follow(this._drumCamPos, this._drumCamTarget, 4.6, dt);
      } else if (focusTv) {
        const tokenPos = focusTv.mesh.position;
        let stepDir;
        if (focusTv.trip?.out) {
          stepDir = new THREE.Vector3(Math.sin(focusTv.trip.out.yaw), 0, Math.cos(focusTv.trip.out.yaw));
        } else if (focusTv.activeHop) {
          stepDir = new THREE.Vector3(
            focusTv.activeHop.toPos.x - focusTv.activeHop.fromPos.x,
            0,
            focusTv.activeHop.toPos.z - focusTv.activeHop.fromPos.z
          );
        } else {
          stepDir = this._computeBoardForwardDir(focusTv.nodeId);
        }
        if (stepDir.lengthSq() > 0.01) {
          stepDir.normalize();
          this._povForwardDir.lerp(stepDir, dampFactor(6.0, dt)).normalize();
        }
        const outDir = new THREE.Vector3(tokenPos.x, 0, tokenPos.z);
        if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
        else outDir.normalize();

        const lookTarget = tokenPos.clone().addScaledVector(this._povForwardDir, 6.5);
        lookTarget.y = tokenPos.y + 0.85;

        this._desiredCam
          .copy(tokenPos)
          .addScaledVector(this._povForwardDir, -5.6)
          .addScaledVector(outDir, 1.25);
        this._desiredCam.y = Math.max(4.8, tokenPos.y + 3.0);
        this.cam.follow(this._desiredCam, lookTarget, 5, dt, { targetRate: 6.5 });
      }
    } else if (!['overview', 'topdown'].includes(this.cameraMode) && now > this._userCameraHoldUntil) {
      if (this.drumRig.isSpinning() && this._shouldFollowPlayer(this._rollingPlayerId)) {
        this.cam.follow(this._drumCamPos, this._drumCamTarget, 4.6, dt);
      } else if (this.airplaneRig.isFlying() && this._shouldFollowPlayer(this._flyingPlayerId)) {
        const planePos = this.airplaneRig.getFocusPosition();
        this._desiredCam.set(planePos.x * 0.72, Math.max(11.5, planePos.y + 6.4), planePos.z * 0.8 + 14.5 * this._portraitK());
        this.cam.follow(this._desiredCam, planePos, 3.6, dt, { targetRate: 5.6 });
      } else if (anyTokenMoving && this._shouldFollowPlayer(movingPlayerId)) {
        const outDir = new THREE.Vector3(this.followTargetPos.x, 0, this.followTargetPos.z);
        if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
        else outDir.normalize();
        const pk = this._portraitK();
        this._desiredCam.set(
          this.followTargetPos.x + outDir.x * 10.2 * pk,
          Math.max(11.4, this.followTargetPos.y + 10.6 * pk),
          this.followTargetPos.z + outDir.z * 10.2 * pk + 4.0
        );
        // Nhìn dưới chân quân cờ, không nhấp nhô theo từng bước nhảy
        this._lookFlat.copy(this.followTargetPos);
        this._lookFlat.y = 2.6;
        this.cam.follow(this._desiredCam, this._lookFlat, 4, dt, { targetRate: 6 });
      } else if (now < this._provinceFocusUntil) {
        this._desiredCam.set(
          this._provinceFocusTarget.x - 1.5,
          13.8,
          this._provinceFocusTarget.z + 13.5
        );
        this.cam.follow(this._desiredCam, this._provinceFocusTarget, 3.8, dt);
      } else if (now < (this._smoothFocusUntil || 0)) {
        const aspect = (this.container?.clientWidth || window.innerWidth || 1280) / Math.max(1, this.container?.clientHeight || window.innerHeight || 720);
        const camBack = aspect < 1.1 ? 14.5 : 11.2;
        const outDir = new THREE.Vector3(this.followTargetPos.x, 0, this.followTargetPos.z);
        if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
        else outDir.normalize();
        const seaAwareSmooth = this.followTargetPos.clone().lerp(new THREE.Vector3(9, 1.2, -5), 0.28);
        this._desiredCam.set(
          this.followTargetPos.x + outDir.x * camBack,
          Math.max(13.8, this.followTargetPos.y + camBack * 1.12),
          this.followTargetPos.z + outDir.z * camBack + 4.2
        );
        this.cam.follow(this._desiredCam, seaAwareSmooth, 4.2, dt);
      } else if (this.pinnedPlayerId && this.tokenVisuals.has(this.pinnedPlayerId)) {
        const pinPos = this.tokenVisuals.get(this.pinnedPlayerId).mesh.position;
        const outDir = new THREE.Vector3(pinPos.x, 0, pinPos.z);
        if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
        else outDir.normalize();
        const aspect = (this.container?.clientWidth || window.innerWidth || 1280) / Math.max(1, this.container?.clientHeight || window.innerHeight || 720);
        const camBack = aspect < 1.1 ? 14.2 : 11.0;
        const seaAwareTarget = pinPos.clone().lerp(new THREE.Vector3(9, 1.2, -5), 0.30);
        this._desiredCam.set(
          pinPos.x + outDir.x * camBack,
          Math.max(13.8, pinPos.y + camBack * 1.12),
          pinPos.z + outDir.z * camBack + 4.4
        );
        this.cam.follow(this._desiredCam, seaAwareTarget, 3.2, dt);
      }
    }

    this.controls.update();
    if (this._shakeTime > 0) {
      this._shakeTime = Math.max(0, this._shakeTime - dt);
      this.cam.beginShake(this._shakeTime, 0.22, elapsed);
    }

    // Bóng đổ: cập nhật mỗi khung khi có chuyển động lớn, còn lại 3 khung một lần cho nhẹ máy
    this._shadowFrame = ((this._shadowFrame || 0) + 1) % 3;
    if (this._shadowFrame === 0 || anyTokenMoving || this.drumRig.isSpinning() || this.airplaneRig.isFlying()) {
      this.renderer.shadowMap.needsUpdate = true;
    }

    if (this.useComposer && this.composer) {
      this.composer.render();
    } else {
      this.renderer.render(this.scene, this.camera);
    }
    if (this.diceRig.group.visible) {
      const prevAutoClear = this.renderer.autoClear;
      this.renderer.autoClear = false;
      this.renderer.clearDepth();
      this.renderer.render(this.diceScene, this.diceCamera);
      this.renderer.autoClear = prevAutoClear;
    }
    this.labelRenderer.render(this.scene, this.camera);
    this.cam.endShake();

    // Kẹp nhẹ nhãn CSS2D tên ô đang chọn/hover (không làm trượt nhãn quần đảo chủ quyền)
    const viewH = this.container.clientHeight || window.innerHeight;
    const viewW = this.container.clientWidth || window.innerWidth;
    const minTop = 54;
    const maxBottom = Math.max(minTop + 40, viewH - 130);
    for (const vis of this.nodeVisuals.values()) {
      const div = vis.labelDiv;
      if (!div || div.style.visibility === 'hidden') continue;
      div.style.marginTop = '0px';
      div.style.marginLeft = '0px';
      const rect = div.getBoundingClientRect();
      if (rect.right > viewW - 6 && rect.left < viewW) div.style.marginLeft = `${Math.round((viewW - 6 - rect.right) * 2)}px`;
      else if (rect.left < 6 && rect.right > 0) div.style.marginLeft = `${Math.round((6 - rect.left) * 2)}px`;
      if (rect.top < minTop) {
        div.style.marginTop = `${Math.round(minTop - rect.top)}px`;
      } else if (rect.bottom > maxBottom) {
        div.style.marginTop = `${Math.round(maxBottom - rect.bottom)}px`;
      }
    }
    this._updateSovereigntyOverlay();
  }
}
