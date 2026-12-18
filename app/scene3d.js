import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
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
  CoinTransferRig3D,
  DiceRig3D,
  ParticlePool,
  SoundFX,
  computeHopSquashScale,
  dampFactor,
  drawDeckEmblemVector,
  easeOutBack
} from './animPresets.js?v=57';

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
    day: { sunColor: '#FFE6C4', sunIntensity: 0.96, hemiSky: '#FFF6E8', hemiGround: '#7A634A', hemiIntensity: 0.84, envIntensity: 0.24, exposure: 0.94 },
    night: { sunColor: '#4E6AA8', sunIntensity: 0.42, hemiSky: '#1E2B4D', hemiGround: '#120E0B', hemiIntensity: 0.30, envIntensity: 0.16, exposure: 0.88 },
    storm: { sunColor: '#B7CBE0', sunIntensity: 0.88, hemiSky: '#9CB0C4', hemiGround: '#46515C', hemiIntensity: 0.72, envIntensity: 0.22, exposure: 0.90 }
  },
  post: { bloomThreshold: 1.35, bloomStrength: 0.14, bloomRadius: 0.24 },
  camera: {
    fov: 35,
    overviewPos: [42, 42, 42],
    overviewTarget: [0, 1.0, 0],
    followOffset: [0, 14, 16],
    actionOffset: [0, 9.5, 11.5]
  }
};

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

function createWoodTableTexture() {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#6D4424';
    ctx.fillRect(0, 0, w, h);
    for (let i = 0; i < 65; i++) {
      ctx.strokeStyle = i % 2 ? '#4D2D15' : '#85552E';
      ctx.globalAlpha = 0.14;
      ctx.lineWidth = 1.5 + (i % 4);
      const y = (i / 65) * h;
      ctx.beginPath();
      ctx.moveTo(0, y);
      for (let x = 0; x <= w; x += 32) {
        ctx.lineTo(x, y + Math.sin(x * 0.02 + i) * 5);
      }
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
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

function createDrumRimTexture() {
  return makeGlbCanvasTexture(1024, 1024, (ctx) => {
    const c = 512;
    ctx.translate(c, c);
    ctx.fillStyle = '#B88040';
    ctx.fillRect(-c, -c, 1024, 1024);

    ctx.strokeStyle = '#3E240E';
    ctx.lineWidth = 4;
    for (const r of [504, 490, 456, 444]) {
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.stroke();
    }

    // Vành răng cưa
    for (let i = 0; i < 84; i++) {
      const a = (i * Math.PI) / 42;
      ctx.beginPath();
      ctx.moveTo(Math.cos(a) * 488, Math.sin(a) * 488);
      ctx.lineTo(Math.cos(a + Math.PI / 84) * 472, Math.sin(a + Math.PI / 84) * 472);
      ctx.lineTo(Math.cos(a + Math.PI / 42) * 488, Math.sin(a + Math.PI / 42) * 488);
      ctx.stroke();
    }

    // 12 chim Lạc bay quanh vành trống
    ctx.fillStyle = '#3E240E';
    for (let i = 0; i < 12; i++) {
      ctx.save();
      ctx.rotate((i * Math.PI) / 6);
      ctx.translate(0, -462);
      ctx.scale(1.45, 1.45);
      ctx.beginPath();
      ctx.moveTo(-20, 0);
      ctx.quadraticCurveTo(-5, -8, 12, -3);
      ctx.lineTo(28, -14);
      ctx.lineTo(20, 0);
      ctx.lineTo(28, 12);
      ctx.lineTo(12, 3);
      ctx.quadraticCurveTo(-5, 8, -20, 0);
      ctx.fill();
      ctx.restore();
    }
  });
}

function createDrumDialTexture(segments = DRUM_SEGMENTS_FALLBACK, doubleSlots = [0, 3]) {
  const doubleSet = new Set(Array.isArray(doubleSlots) ? doubleSlots : [0, 3]);
  return makeGlbCanvasTexture(1024, 1024, (ctx) => {
    const c = 512;
    ctx.translate(c, c);
    const segCount = segments.length;
    const step = (Math.PI * 2) / segCount;

    segments.forEach((raw, i) => {
      const isDouble = raw === 'BONUS' || doubleSet.has(i);
      const a0 = i * step - Math.PI / 2 - step / 2;
      ctx.beginPath();
      ctx.arc(0, 0, 512, a0, a0 + step);
      ctx.arc(0, 0, 310, a0 + step, a0, true);
      ctx.closePath();
      ctx.fillStyle = isDouble ? '#B8142E' : i % 2 ? '#DF9E38' : '#F4D078';
      ctx.fill();
      ctx.strokeStyle = '#5C3A16';
      ctx.lineWidth = 4;
      ctx.stroke();
    });

    segments.forEach((raw, i) => {
      const isDouble = raw === 'BONUS' || doubleSet.has(i);
      const label = raw === 'BONUS' ? '★12' : String(raw);
      const am = i * step - Math.PI / 2;
      ctx.save();
      ctx.rotate(am + Math.PI / 2);
      ctx.translate(0, -412);
      // Xoay 180° để khi hốc trúng dừng ở vị trí 6 giờ (mép trước), con số & gạch chân 6/9 đứng thẳng đúng chiều đọc
      ctx.rotate(Math.PI);
      ctx.fillStyle = isDouble ? '#FFFDF5' : '#2B1D10';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = `800 82px ${FONT_STACK}`;
      ctx.fillText(label, 0, isDouble ? -6 : 0);
      if (label === '6' || label === '9') {
        ctx.fillRect(-24, 44, 48, 8);
      }
      if (isDouble) {
        ctx.fillStyle = '#FACC15';
        ctx.font = `800 28px ${FONT_STACK}`;
        ctx.fillText('★ ĐÔI', 0, 52);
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
  return makeGlbCanvasTexture(384, 512, (ctx, w, h) => {
    ctx.fillStyle = bgHex;
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#F2C14E';
    ctx.lineWidth = 12;
    drawRoundedRect(ctx, 18, 18, w - 36, h - 36, 18);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(255,255,255,0.35)';
    ctx.lineWidth = 3;
    drawRoundedRect(ctx, 34, 34, w - 68, h - 68, 12);
    ctx.stroke();

    if (symbol === 'backpack' || symbol === 'lantern') {
      ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
      ctx.beginPath();
      ctx.arc(w / 2, h * 0.42, 102, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#F2C14E';
      ctx.lineWidth = 5;
      ctx.stroke();
      drawDeckEmblemVector(ctx, symbol, w / 2, h * 0.42, 74);
    } else {
      ctx.fillStyle = '#FFFDF5';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = `800 175px ${FONT_STACK}`;
      ctx.fillText(symbol, w / 2, h * 0.42);
    }
    ctx.fillStyle = '#FFFDF5';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `800 44px ${FONT_STACK}`;
    ctx.fillText(title, w / 2, h * 0.78);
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

function createOakTableTexture() {
  return makeGlbCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#8B5A32';
    ctx.fillRect(0, 0, w, h);
    const plankH = h / 4;
    for (let p = 0; p < 4; p++) {
      const y0 = p * plankH;
      ctx.fillStyle = p % 2 === 0 ? 'rgba(120, 74, 38, 0.32)' : 'rgba(165, 112, 65, 0.22)';
      ctx.fillRect(0, y0, w, plankH);
      ctx.strokeStyle = 'rgba(62, 34, 14, 0.45)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(0, y0);
      ctx.lineTo(w, y0);
      ctx.stroke();
    }
    for (let i = 0; i < 90; i++) {
      ctx.strokeStyle = i % 2 ? 'rgba(72, 39, 16, 0.16)' : 'rgba(196, 144, 88, 0.13)';
      ctx.lineWidth = 1.2 + (i % 3);
      const y = (i / 90) * h;
      ctx.beginPath();
      ctx.moveTo(0, y);
      for (let x = 0; x <= w; x += 24) {
        ctx.lineTo(x, y + Math.sin(x * 0.025 + i * 0.7) * 4);
      }
      ctx.stroke();
    }
  });
}

function createPlaymatTexture(currencyLabel = 'Xu Đông Sơn') {
  return makeGlbCanvasTexture(512, 256, (ctx, w, h) => {
    const grad = ctx.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, '#1E2C36');
    grad.addColorStop(1, '#141F27');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    ctx.strokeStyle = 'rgba(216, 162, 58, 0.55)';
    ctx.lineWidth = 4;
    drawRoundedRect(ctx, 10, 10, w - 20, h - 20, 14);
    ctx.stroke();

    // 3 khay khớp chính xác 2 vách đồng (div_u = -4.4 -> 0.367, +7.2 -> 0.717)
    ctx.strokeStyle = 'rgba(216, 162, 58, 0.24)';
    ctx.setLineDash([7, 5]);
    ctx.lineWidth = 2;
    drawRoundedRect(ctx, 18, 22, w * 0.33, h - 44, 10);
    ctx.stroke();
    drawRoundedRect(ctx, w * 0.382, 22, w * 0.32, h - 44, 10);
    ctx.stroke();
    drawRoundedRect(ctx, w * 0.73, 22, w * 0.235, h - 44, 10);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = 'rgba(245, 224, 179, 0.32)';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = `800 13px ${FONT_STACK}`;
    ctx.fillText('SỔ BẤT ĐỘNG SẢN', w * 0.195, h * 0.17);
    ctx.fillText(`NGÂN QUỸ (${String(currencyLabel || 'XU ĐÔNG SƠN').toUpperCase()})`, w * 0.542, h * 0.17);
    ctx.fillText('THẺ GIỮ TAY', w * 0.848, h * 0.17);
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
          : node.type === 'tax'
            ? (node.taxAmount ? `-${node.taxAmount}k` : '-100k')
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
    this.scene.fog = new THREE.FogExp2(this.preset.palette.fog_day, 0.0042);

    this.camera = new THREE.PerspectiveCamera(camCfg.fov || 35, w / h, 0.5, 320);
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
    this.controls.maxDistance = 225;
    this.controls.target.set(...(camCfg.overviewTarget || [0, 0.5, 1.0]));

    this.gltfLoader = new GLTFLoader();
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
    this._povForwardDir = new THREE.Vector3(-1, 0, 0);
    this._provinceFocusTarget = new THREE.Vector3();
    this._provinceFocusUntil = 0;
    this._drumCamTarget = new THREE.Vector3(DRUM_CENTER.x, 1.42, DRUM_CENTER.z);
    this._drumCamPos = new THREE.Vector3(DRUM_CENTER.x, 19.42, DRUM_CENTER.z + 0.9);
    this.autoZoomDrum = true;
    this._wasDrumZooming = false;
    this._drumZoomReturnAt = 0;
    this._savedCamBeforeDrum = null;
    this._reliefColorTex = null;
    this._reliefBumpTex = null;
    this._playmatGroup = new THREE.Group();
    this.scene.add(this._playmatGroup);
    this._playmatInteractiveTargets = [];
    this._playmatMoneyTexCache = new Map();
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
    this.particlePool = new ParticlePool(this.scene);
    this.coinRig = new CoinTransferRig3D(this.scene, this.particlePool, this.soundFx);
    this.airplaneRig = new AirplaneFlightRig3D(this.scene, this.particlePool, this.soundFx);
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
      this.composer = new EffectComposer(this.renderer);
      this.renderPass = new RenderPass(this.scene, this.camera);
      this.bloomPass = new UnrealBloomPass(
        new THREE.Vector2(w, h),
        post.bloomStrength ?? 0.34,
        post.bloomRadius ?? 0.32,
        post.bloomThreshold ?? 0.95
      );
      this.outputPass = new OutputPass();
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

  _setupTabletop() {
    const woodTex = createWoodTableTexture();
    woodTex.wrapS = THREE.RepeatWrapping;
    woodTex.wrapT = THREE.RepeatWrapping;
    woodTex.repeat.set(5, 5);
    const table = new THREE.Mesh(
      new THREE.PlaneGeometry(240, 240),
      new THREE.MeshStandardMaterial({ map: woodTex, roughness: 0.84, metalness: 0.01, envMapIntensity: 0.22 })
    );
    table.rotation.x = -Math.PI / 2;
    table.position.y = -4.50;
    table.receiveShadow = true;
    this.scene.add(table);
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

  setQuality(level) {
    this.quality = level;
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

  _computeOverviewCamera() {
    const camCfg = this.preset.camera || DEFAULT_PRESET.camera;
    const basePos = camCfg.overviewPos || [42, 42, 42];
    const baseTarget = camCfg.overviewTarget || [0, 1.0, 0];
    const w = this.container?.clientWidth || window.innerWidth || 1280;
    const h = this.container?.clientHeight || window.innerHeight || 720;
    const aspect = w / Math.max(1, h);
    const scale = aspect < 1.15 ? Math.min(2.05, 1.24 / Math.max(0.42, aspect)) : 1.0;
    const targetZ = aspect < 0.75 ? 2.4 : aspect < 1.0 ? 0.8 : (baseTarget[2] ?? 0);
    return {
      pos: [basePos[0] * scale, basePos[1] * scale, basePos[2] * scale],
      target: [baseTarget[0] ?? 0, baseTarget[1] ?? 1.0, targetZ]
    };
  }

  _computeTopDownCamera() {
    const w = this.container?.clientWidth || window.innerWidth || 1280;
    const h = this.container?.clientHeight || window.innerHeight || 720;
    const aspect = w / Math.max(1, h);
    const halfFov = THREE.MathUtils.degToRad((this.camera?.fov || 35) * 0.5);
    const tanHalf = Math.tan(halfFov);
    const needYVert = 35.8 / tanHalf;
    const needYHoriz = 32.5 / (tanHalf * Math.max(0.40, aspect));
    const camY = Math.max(108, Math.min(215, Math.max(needYVert, needYHoriz)));
    const tx = aspect >= 1.2 ? -2.8 : 0;
    const tz = aspect >= 1.0 ? 2.2 : aspect < 0.85 ? 1.8 : 1.2;
    const zOff = Math.max(5.8, (camY - 1.5) * 0.052);
    return {
      pos: [tx, camY, tz + zOff],
      target: [tx, 1.5, tz]
    };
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
    this._syncTileHighlightVisuals();
  }

  setTimeOverride(mode) {
    this.timeOverride = mode;
    this.setWeatherAndRound(this._lastWeather, this._lastRound);
  }

  setWeatherAndRound(weather, round) {
    this._lastWeather = weather || 'sunny';
    this._lastRound = round || 1;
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
      const res = await fetch('./assets/card_manifest.json?v=56');
      if (res.ok) {
        const raw = await res.json();
        const norm = (u) => {
          if (typeof u !== 'string' || !u) return u;
          const rel = u.startsWith('/') ? `.${u}` : u;
          return rel.includes('?') ? rel : `${rel}?v=56`;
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

  async _loadLiftedProvinceLayout() {
    if (this._liftedLayoutData) return this._liftedLayoutData;
    if (this._liftedLayoutPromise) return this._liftedLayoutPromise;
    this._liftedLayoutPromise = fetch('./data/province_lifted_layout.json?v=58')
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
      this._loadCardManifest(),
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
    this.setInspectedNode(this.inspectedNodeId);
    this.setWeatherAndRound(this._lastWeather, this._lastRound);
  }

  _loadGlb(url) {
    return new Promise((resolve, reject) => {
      this.gltfLoader.load(url, (gltf) => resolve(gltf), undefined, (err) => reject(err));
    });
  }

  async _loadTerrainGlb() {
    if (this._terrainPromise) return this._terrainPromise;
    this._terrainLoaded = true;
    this._terrainPromise = Promise.all([
      this._loadBoardTableBase(),
      this._loadVietnamDioramaGlb(),
      this._loadBronzeDrumGlb()
    ]);
    return this._terrainPromise;
  }

  _getReliefTextures() {
    if (!this._reliefColorTex) {
      const loader = new THREE.TextureLoader();
      const maxAniso = this.renderer?.capabilities?.getMaxAnisotropy?.() || 4;
      const colorTex = loader.load('./assets/vietnam_relief_2048.webp?v=56');
      colorTex.flipY = false;
      colorTex.colorSpace = THREE.SRGBColorSpace;
      colorTex.anisotropy = Math.min(8, maxAniso);
      this._reliefColorTex = colorTex;

      const bumpTex = loader.load('./assets/vietnam_relief_bump_1024.webp?v=56');
      bumpTex.flipY = false;
      bumpTex.anisotropy = Math.min(4, maxAniso);
      this._reliefBumpTex = bumpTex;
    }
    return { colorTex: this._reliefColorTex, bumpTex: this._reliefBumpTex };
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
    const seaTex = createSeaWellTexture();
    const { colorTex: reliefColor, bumpTex: reliefBump } = this._getReliefTextures();
    const oakTex = createOakTableTexture();
    oakTex.wrapS = THREE.RepeatWrapping;
    oakTex.wrapT = THREE.RepeatWrapping;
    oakTex.repeat.set(4, 4);
    const playmatTex = createPlaymatTexture(this.currencyLabel);
    const chanceTex = createCardFaceTexture('HÀNH TRÌNH', 'backpack', '#C8102E');
    const chestTex = createCardFaceTexture('LỄ HỘI', 'lantern', '#2D6C8F');

    try {
      const gltf = await this._loadGlb('./models/board_tabletop_56.glb?v=56');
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
          obj.material = new THREE.MeshStandardMaterial({
            map: oakTex,
            roughness: 0.82,
            metalness: 0.01,
            envMapIntensity: 0.24
          });
        } else if (obj.name === 'PLAYMATS_FELT_PAD') {
          obj.castShadow = false;
          obj.material = new THREE.MeshStandardMaterial({
            map: playmatTex,
            roughness: 0.94,
            metalness: 0.0,
            envMapIntensity: 0.14
          });
        } else if (obj.name === 'CENTER_SEA_WELL') {
          obj.castShadow = false;
          obj.material = new THREE.MeshStandardMaterial({
            map: reliefColor || seaTex,
            bumpMap: reliefBump,
            bumpScale: 0.14,
            color: 0xffffff,
            roughness: 0.88,
            metalness: 0.01,
            envMapIntensity: 0.22,
            side: THREE.DoubleSide
          });
        } else if (obj.name === 'INDOCHINA_LAND' || obj.name === 'INDOCHINA_PLATEAU') {
          obj.castShadow = false;
          obj.material = new THREE.MeshStandardMaterial({
            map: reliefColor,
            bumpMap: reliefBump,
            bumpScale: 0.12,
            color: 0xffffff,
            roughness: 0.88,
            metalness: 0.01,
            envMapIntensity: 0.24,
            side: THREE.DoubleSide
          });
        } else if (obj.name === 'HOANG_SA_ISLANDS' || obj.name === 'TRUONG_SA_ISLANDS') {
          obj.material = new THREE.MeshStandardMaterial({
            map: reliefColor,
            bumpMap: reliefBump,
            bumpScale: 0.10,
            color: 0xffffff,
            roughness: 0.86,
            metalness: 0.01,
            envMapIntensity: 0.24
          });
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
        this._loadGlb('./models/vietnam_provinces_34.glb?v=56'),
        this._loadLiftedProvinceLayout()
      ]);
      const root = gltf.scene;
      this.provinceGroup = root;
      this._provinceHitMeshes = [];
      const { colorTex: reliefColor, bumpTex: reliefBump } = this._getReliefTextures();

      let phaseIdx = 0;
      root.traverse((obj) => {
        if (!obj.isMesh || !obj.name.startsWith('PROV_')) return;
        const pid = obj.name.slice(5);
        obj.castShadow = true;
        obj.receiveShadow = true;

        const mat = new THREE.MeshStandardMaterial({
          map: reliefColor,
          bumpMap: reliefBump,
          bumpScale: 0.18,
          color: 0xffffff,
          roughness: 0.86,
          metalness: 0.01,
          envMapIntensity: 0.24,
          emissive: 0x000000,
          emissiveIntensity: 0
        });
        obj.material = mat;
        obj.userData.nodeId = pid;
        this._provinceHitMeshes.push(obj);

        const edgesGeo = new THREE.EdgesGeometry(obj.geometry, 28);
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
        const pillarMat = new THREE.MeshBasicMaterial({
          color: 0xf5b82e,
          transparent: true,
          opacity: 0,
          depthWrite: false,
          side: THREE.DoubleSide
        });
        const pillarMesh = new THREE.Mesh(
          new THREE.CylinderGeometry(Math.max(0.14, ringSize * 0.12), Math.max(0.22, ringSize * 0.18), 1, 14, 1, true),
          pillarMat
        );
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
          spanW,
          phase: phaseIdx++ * 0.65,
          owned: false,
          ownerIdx: -1,
          stage: 0,
          miniHouse: null,
          isHoveredOrSelected: false
        });
      });

      this._computeLiftedProvinceLayout();
      this.scene.add(root);
    } catch {
      this.provinceGroup = null;
    }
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
      { x: 4.2, z: -12.2, r: 2.6 },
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
      const gltf = await this._loadGlb('./models/bronze_drum_wheel.glb?v=49');
      const drumRoot = gltf.scene;
      this.drumRoot = drumRoot;
      const drumY = this._getLayoutHeights().drumCenterY;
      drumRoot.position.set(DRUM_CENTER.x, drumY, DRUM_CENTER.z);

      const rimTex = createDrumRimTexture();
      const dialTex = createDrumDialTexture(
        this.boardMeta?.dice?.segments || DRUM_SEGMENTS_FALLBACK,
        this.boardMeta?.dice?.doubleSlots || [0, 3]
      );
      const sunTex = createDrumSunTexture();

      drumRoot.traverse((obj) => {
        if (!obj.isMesh) return;
        obj.castShadow = true;
        obj.receiveShadow = true;
        if (obj.name === 'DRUM_SOUTH_POINTER') {
          // Ẩn mũi tên cố định hướng Nam vì Vòng Quay Di Sản dừng ngẫu nhiên 360°
          obj.visible = false;
        } else if (obj.name === 'DRUM_RIM_TOP') {
          obj.material = new THREE.MeshStandardMaterial({ map: rimTex, roughness: 0.34, metalness: 0.72, side: THREE.DoubleSide });
        } else if (obj.name === 'DRUM_DIAL_PLATE') {
          obj.material = new THREE.MeshStandardMaterial({ map: dialTex, roughness: 0.72, metalness: 0.08, side: THREE.DoubleSide });
          this.drumDialMesh = obj;
        } else if (obj.name === 'DRUM_SUN_FACE') {
          obj.material = new THREE.MeshStandardMaterial({ map: sunTex, roughness: 0.36, metalness: 0.72, side: THREE.DoubleSide });
        } else if (obj.name === 'DRUM_CENTER_CONE' || obj.material?.name === 'MAT_BRONZE_DRUM') {
          obj.material = obj.material.clone();
          obj.material.roughness = 0.46;
        }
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
        const gltf = await this._loadGlb('./models/houses_kit.glb?v=49');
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
            this.kitTemplates[n] = found;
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

  async _loadTokenTemplatesGlb() {
    if (this._tokensPromise) return this._tokensPromise;
    this._tokensPromise = (async () => {
      try {
        const gltf = await this._loadGlb('./models/tokens.glb?v=49');
        for (let i = 0; i < 4; i++) {
          const obj = gltf.scene.getObjectByName(`TOKEN_${i}`);
          if (obj) {
            obj.traverse((c) => {
              if (c.isMesh) {
                c.castShadow = true;
                if (c.material) {
                  c.material.color.setHex(this.playerHex[i % 4]);
                }
              }
            });
            this.tokenTemplates[i] = obj;
          }
        }
      } catch {
        this.tokenTemplates = [];
      }
    })();
    return this._tokensPromise;
  }

  _createGlassDomeShowcase(boxW = 1.84, boxD = 1.54, boxH = 1.58, nodeId = '') {
    const grp = new THREE.Group();
    const rimMat = new THREE.MeshStandardMaterial({
      color: 0xd8a23a,
      roughness: 0.28,
      metalness: 0.84
    });
    const glassMat = new THREE.MeshPhysicalMaterial({
      color: 0xe0f2fe,
      transparent: true,
      opacity: 0.22,
      roughness: 0.08,
      metalness: 0.05,
      depthWrite: false
    });

    const glass = new THREE.Mesh(
      new THREE.BoxGeometry(boxW - 0.05, boxH - 0.06, boxD - 0.05),
      glassMat
    );
    glass.position.y = boxH * 0.5 + 0.02;
    glass.castShadow = false;
    glass.userData.nodeId = nodeId;
    grp.add(glass);

    const hw = boxW * 0.5;
    const hd = boxD * 0.5;
    for (const [px, pz] of [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]]) {
      const col = new THREE.Mesh(new THREE.BoxGeometry(0.06, boxH, 0.06), rimMat);
      col.position.set(px, boxH * 0.5, pz);
      col.userData.nodeId = nodeId;
      grp.add(col);
    }

    const capFrame = new THREE.Mesh(new THREE.BoxGeometry(boxW + 0.08, 0.06, boxD + 0.08), rimMat);
    capFrame.position.y = boxH + 0.02;
    const finial = new THREE.Mesh(new THREE.OctahedronGeometry(0.11, 0), rimMat);
    finial.position.y = boxH + 0.14;
    grp.add(capFrame, finial);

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
      const priceLabel = node.price ? `${(node.price * this.currencyMult).toLocaleString('vi-VN')} ${this.currencyShort}` : '';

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
          new THREE.BoxGeometry(plateSize, 0.06, plateSize),
          [
            sideMatTemplate,
            sideMatTemplate,
            new THREE.MeshStandardMaterial({
              map: tex,
              roughness: 0.90,
              metalness: 0.0,
              envMapIntensity: 0.20,
              polygonOffset: true,
              polygonOffsetFactor: -1,
              polygonOffsetUnits: -1
            }),
            sideMatTemplate,
            sideMatTemplate,
            sideMatTemplate
          ]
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
          new THREE.BoxGeometry(spanW, 0.06, 2.26),
          [
            sideMatTemplate,
            sideMatTemplate,
            new THREE.MeshStandardMaterial({
              map: trackTex,
              roughness: 0.90,
              metalness: 0.0,
              envMapIntensity: 0.20,
              polygonOffset: true,
              polygonOffsetFactor: -1,
              polygonOffsetUnits: -1
            }),
            sideMatTemplate,
            sideMatTemplate,
            sideMatTemplate
          ]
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
          new THREE.BoxGeometry(spanW, 0.07, 2.06),
          [
            sideMatTemplate,
            sideMatTemplate,
            new THREE.MeshStandardMaterial({
              map: textTex,
              roughness: 0.90,
              metalness: 0.0,
              envMapIntensity: 0.20,
              polygonOffset: true,
              polygonOffsetFactor: -1,
              polygonOffsetUnits: -1
            }),
            sideMatTemplate,
            sideMatTemplate,
            sideMatTemplate
          ]
        );
        textMesh.position.set(0, tileTopY - 0.025, 2.10);
        textMesh.receiveShadow = true;
        textMesh.userData.nodeId = node.id;
        faceGroup.add(textMesh);

        // 4. Chip Chủ Sở Hữu đặt gọn trên mép tủ ngoài (chipPos.y = 2.35 > gờ đồng tủ 2.24)
        ownerChipSideMat = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.4 });
        const initChipTex = createOwnerChipTexture('P1', '#F5B82E', false);
        ownerChip = new THREE.Mesh(
          new THREE.BoxGeometry(2.26, 0.14, 0.68),
          [
            ownerChipSideMat,
            ownerChipSideMat,
            new THREE.MeshStandardMaterial({ map: initChipTex, roughness: 0.45 }),
            ownerChipSideMat,
            ownerChipSideMat,
            ownerChipSideMat
          ]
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
        [1, 2, 3].forEach((lv, idx) => {
          const m = this._cloneKit(`HOUSE_STAGE_${lv}`);
          m.scale.setScalar(lv === 3 ? 0.96 : 0.94);
          m.visible = false;
          m.userData.nodeId = node.id;
          houseAnchor.add(m);
          stageMeshes[idx] = m;
        });
        glassDome = this._createGlassDomeShowcase(1.88, 1.54, 1.62, node.id);
        glassDome.visible = false;
        houseAnchor.add(glassDome);
      } else if (node.type === 'go') {
        const gate = this._createGoGateMesh();
        gate.userData.nodeId = node.id;
        houseAnchor.add(gate);
      } else if (['airport', 'extreme_point', 'chance', 'chest'].includes(node.type)) {
        const keyMap = {
          airport: 'FUNC_AIRPORT',
          extreme_point: 'FUNC_EXTREME',
          chance: 'FUNC_CHANCE',
          chest: 'FUNC_CHEST'
        };
        const m = this._cloneKit(keyMap[node.type]);
        m.scale.setScalar(node.type === 'extreme_point' ? 1.25 : 0.95);
        m.userData.nodeId = node.id;
        houseAnchor.add(m);
        if (node.type === 'airport' || node.type === 'extreme_point') {
          glassDome = this._createGlassDomeShowcase(1.88, 1.54, 1.66, node.id);
          glassDome.visible = node.type === 'airport';
          houseAnchor.add(glassDome);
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
    this.setWeatherAndRound(statePatch.weather, statePatch.round || 1);
    const players = statePatch.players || [];
    this._ensurePlayerTokens(players);
    this.syncOwnership(statePatch.ownership || {}, players, { animateNew: false });

    players.forEach((p, idx) => {
      const tv = this.tokenVisuals.get(p.id);
      if (!tv) return;
      tv.hopQueue.length = 0;
      tv.activeHop = null;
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
        const mesh = this._createPlayerTokenMesh(idx);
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
          baseScale: this.tokenTemplates[idx] ? 1.25 : 1.0,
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
          vis.glassDome.visible = vis.node.type === 'airport';
          vis.glassDome.userData.rimMat?.color.setHex(0xd8a23a);
        }
        if (d && d.owned) {
          d.owned = false;
          d.ownerIdx = -1;
          d.stage = 0;
          d.targetY = d.restY;
          if (d.pillarMesh) d.pillarMesh.visible = false;
          if (d.miniHouse) d.miniHouse.visible = false;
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
          vis.ownerChip.material[2].map = chipTex;
          vis.ownerChip.material[2].needsUpdate = true;
          vis.ownerChipSideMat?.color.setHex(own.m ? 0x475569 : colorHex);
          vis.chipKey = cKey;
        }
        vis.ownerChip.visible = true;
      }

      if (vis.glassDome) {
        const showDome = vis.node.type === 'province' ? own.s >= 3 : true;
        vis.glassDome.visible = showDome;
        vis.glassDome.userData.rimMat?.color.setHex(own.m ? 0x64748b : colorHex);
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
          d.pillarMat.color.setHex(colorHex);
        }

        // Chỉ gắn mô hình địa danh khi đã nâng cấp từ Stage 1 trở lên (Stage 0 là đất trống)
        if (own.s >= 1) {
          const houseKey = `HOUSE_STAGE_${Math.min(3, own.s)}`;
          if (!d.miniHouse || d.miniHouse.userData.kitKey !== houseKey) {
            if (d.miniHouse) d.mesh.remove(d.miniHouse);
            const mini = this._cloneKit(houseKey);
            const miniScale = Math.max(0.28, Math.min(0.46, d.spanW * 0.44));
            mini.scale.setScalar(miniScale);
            mini.position.set(d.localCenterX || 0, d.topY, d.localCenterZ || 0);
            mini.userData.kitKey = houseKey;
            d.mesh.add(mini);
            d.miniHouse = mini;
          }
          d.miniHouse.visible = true;
        } else if (d.miniHouse) {
          d.miniHouse.visible = false;
        }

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

      // Đồng bộ nhà Blender tiêu chuẩn trong khe hốc ô vòng ngoài
      if (vis.node.type === 'province' && own.s !== vis.stageLevel) {
        const prev = vis.stageLevel;
        vis.stageLevel = own.s;

        vis.stages.forEach((stObj, idx) => {
          if (!stObj) return;
          const isCurrentTier = own.s >= 1 && idx + 1 === own.s;
          stObj.visible = isCurrentTier;
          if (animateNew && isCurrentTier && own.s > prev && this._hasInitialSynced) {
            stObj.position.y = -0.85;
            stObj.scale.setScalar(0.1);
            this.popAnimations.push({
              obj: stObj,
              targetScale: own.s === 3 ? 0.96 : 0.94,
              t: 0,
              duration: 0.65
            });
          } else if (isCurrentTier) {
            stObj.position.y = 0;
            stObj.scale.setScalar(own.s === 3 ? 0.96 : 0.94);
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
    this.setWeatherAndRound(statePatch.weather, statePatch.round || 1);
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
        if (!tv.activeHop && tv.hopQueue.length === 0 && this._flyingPlayerId !== p.id && posChanged) {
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
    const seatSpecs = [
      { x: 0.0, z: 34.4 },
      { x: -34.4, z: 0.0 },
      { x: 0.0, z: -34.4 },
      { x: 34.4, z: 0.0 }
    ];
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    if (tv) {
      const sp = seatSpecs[tv.idx % 4];
      return new THREE.Vector3(sp.x, 0.55, sp.z);
    }
    return null;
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
    const tv = playerId ? this.tokenVisuals.get(playerId) : null;
    const playmatPos = this.getPlayerPlaymatMoneyPos(playerId);
    const fromPos = tv ? tv.mesh.position.clone() : (playmatPos || socketTarget.clone().add(new THREE.Vector3(0, 0.5, 4)));

    if (absAmt > 0) {
      this.soundFx.playCashRegister();
      this.coinRig?.spawnTransfer(fromPos, socketTarget, { amount: absAmt, accentHex: 0xfacc15 });
      if (playmatPos) {
        this.coinRig?.spawnTransfer(playmatPos, socketTarget, { count: 4, duration: 1.06, stagger: 0.075, accentHex: 0x22c55e });
      }
      const d = nodeId ? this.provinceDiorama.get(nodeId) : null;
      if (d) {
        const provStart = new THREE.Vector3(d.baseX, d.restY + 0.8, d.baseZ);
        const branchDelay = Math.max(120, Math.round(420 / Math.max(0.5, speedMult)));
        setTimeout(() => {
          this.coinRig?.spawnTransfer(socketTarget, provStart, { count: 5, duration: 0.96, stagger: 0.07, arcHeight: 4.2, accentHex: 0xfacc15 });
        }, branchDelay);
      }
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

  playTokenWalk(playerId, path, { speedMult = 1.0, onStepLand = null } = {}) {
    this.setSpeedMultiplier(speedMult);
    const tv = this.tokenVisuals.get(playerId);
    if (!tv || !Array.isArray(path) || path.length === 0) {
      return Promise.resolve();
    }

    this.followTargetPos.copy(tv.mesh.position);
    if (performance.now() > this._userCameraHoldUntil && !['overview', 'topdown'].includes(this._userCameraMode)) {
      this.cameraMode = this._userCameraMode === 'pov' ? 'pov' : 'cinematic';
      this._actionHoldUntil = performance.now() + (path.length * 300) / speedMult + 750;
    }

    return new Promise((resolve) => {
      if (tv.onWalkDone) {
        const prevResolve = tv.onWalkDone;
        tv.onWalkDone = null;
        prevResolve();
      }
      tv.walkPaused = false;
      tv.onStepLand = onStepLand;
      tv.onWalkDone = resolve;
      path.forEach((targetNodeId, i) => {
        tv.hopQueue.push({
          targetNodeId,
          stepIdx: i,
          duration: 0.29,
          arcHeight: 0.54,
          isFly: false
        });
      });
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
      tv.hopQueue.length = 0;
      tv.activeHop = null;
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
    tv.hopQueue.length = 0;
    tv.activeHop = null;
    tv.walkPaused = false;
    tv.mesh.visible = false;
    tv.shadow.visible = false;
  }

  playAirportFlight(playerId, fromNodeId, toNodeId, speedMult = 1.0) {
    this.setSpeedMultiplier(speedMult);
    const tv = this.tokenVisuals.get(playerId);
    if (!tv) return Promise.resolve();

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
      this.coinRig?.spawnTransfer(fromTv.mesh.position, toTv.mesh.position, { amount: absAmt, accentHex: colorHex });
      this.callbacks.onMoneyFloat?.(fromTv.mesh.position.clone().add(new THREE.Vector3(0, 1.5, 0)), -absAmt);
      this.callbacks.onMoneyFloat?.(toTv.mesh.position.clone().add(new THREE.Vector3(0, 1.7, 0)), absAmt);
      return;
    }

    if (toTv && Number(amount) >= 0) {
      this.coinRig?.spawnTransfer(bankPos, toTv.mesh.position, { amount: absAmt, accentHex: 0x22c55e });
      this.callbacks.onMoneyFloat?.(toTv.mesh.position.clone().add(new THREE.Vector3(0, 1.6, 0)), absAmt);
      return;
    }

    if (fromTv) {
      this.coinRig?.spawnTransfer(fromTv.mesh.position, bankPos, { amount: absAmt, accentHex: 0xf43f5e });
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
    if (tv && totalGain > 0) {
      this.coinRig?.spawnTransfer(pos, tv.mesh.position, { count: 8, duration: 1.12, accentHex: 0xfacc15 });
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
      this.coinRig?.spawnTransfer(potPos, tokenPos, { amount: absAmt || 100, accentHex: 0x22c55e });
      if (absAmt > 0) {
        this.callbacks.onMoneyFloat?.(tokenPos.clone().add(new THREE.Vector3(0, 1.7, 0)), absAmt);
      }
    } else {
      this.soundFx.playAlert();
      this.coinRig?.spawnTransfer(tokenPos, potPos, { amount: absAmt || 100, accentHex: 0xf43f5e });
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
        this.coinRig?.spawnTransfer(pos, tv.mesh.position, { amount: recovered, accentHex: 0x22c55e });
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
        this.coinRig?.spawnTransfer(tv.mesh.position, toPos, { amount: absCost, accentHex: 0xfacc15 });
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

  _getPlaymatMoneyTexture(denom) {
    if (this._playmatMoneyTexCache.has(denom)) {
      return this._playmatMoneyTexCache.get(denom);
    }
    const loader = new THREE.TextureLoader();
    const tex = loader.load(`./assets/money/money_${denom}.webp?v=55`);
    tex.colorSpace = THREE.SRGBColorSpace;
    this._playmatMoneyTexCache.set(denom, tex);
    return tex;
  }

  _getPlaymatDeedTexture(node, level = 0, mortgaged = false) {
    const key = `${node.id}:${level}:${mortgaged ? 1 : 0}`;
    if (this._playmatCardTexCache.has(key)) {
      return this._playmatCardTexCache.get(key);
    }
    const accent = node.color || TYPE_ACCENT[node.type] || '#334155';
    const manifestEntry = this.cardManifest?.[node.id] || {};
    const imgUrl = manifestEntry.cardUrl || manifestEntry.tileUrl || '';

    const tex = makeCanvasTexture(384, 216, (ctx, w, h) => {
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
          ctx.clearRect(0, 0, w, h);
          ctx.drawImage(img, 3, 3, w - 6, h - 6);
          drawOverlay();
          tex.needsUpdate = true;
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
    const sig = JSON.stringify({
      p: players.map((p) => [p.id, Math.round(p.money ?? p.cash ?? 0), p.bankrupt ? 1 : 0, (p.cards || p.heldCards || []).length]),
      o: Object.entries(ownership).sort((a, b) => a[0].localeCompare(b[0])).map(([k, v]) => [k, v?.o || '', v?.s || 0, v?.m ? 1 : 0])
    });
    if (sig === this._playmatStateSignature) return;
    this._playmatStateSignature = sig;

    this._clearPlaymatProps();

    const seatSpecs = [
      { x: 0.0, z: 34.4, rotY: 0.0 },
      { x: -34.4, z: 0.0, rotY: -Math.PI / 2 },
      { x: 0.0, z: -34.4, rotY: Math.PI },
      { x: 34.4, z: 0.0, rotY: Math.PI / 2 }
    ];
    const feltTopY = 0.242;
    const woodEdgeColor = 0xe7d6b8;

    const decomposeCash = (cash) => {
      let rem = Math.max(0, Math.floor((Number(cash) || 0) / 10) * 10);
      const counts = { 500: 0, 100: 0, 50: 0, 20: 0, 10: 0 };
      if (rem <= 0) return counts;
      for (const [d, targetN] of [[10, 4], [20, 3], [50, 2], [100, 3]]) {
        for (let i = 0; i < targetN; i++) {
          if (rem >= d * 2) {
            counts[d] += 1;
            rem -= d;
          }
        }
      }
      for (const d of [500, 100, 50, 20, 10]) {
        const n = Math.floor(rem / d);
        counts[d] += n;
        rem -= n * d;
      }
      return counts;
    };

    const moneySlots = [
      { denom: 500, u: -2.2, d: -1.65 },
      { denom: 100, u: 1.4, d: -1.65 },
      { denom: 50, u: 5.0, d: -1.65 },
      { denom: 20, u: -0.4, d: 1.75 },
      { denom: 10, u: 3.4, d: 1.75 }
    ];

    players.slice(0, 4).forEach((p, idx) => {
      if (p.bankrupt) return;
      const spec = seatSpecs[idx % 4];
      const matRoot = new THREE.Group();
      matRoot.position.set(spec.x, feltTopY, spec.z);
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
          new THREE.BoxGeometry(cardW, cardH, cardD),
          [edgeMat.clone(), edgeMat.clone(), faceMat, edgeMat.clone(), edgeMat.clone(), edgeMat.clone()]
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

      // 2. Khay Giữa (lu ∈ [-3.9 .. +6.7]): 5 cọc Thẻ Tiền Gỗ tạm (.webp 512x256)
      const pMoney = p.money ?? p.cash ?? 0;
      const stacks = decomposeCash(pMoney);
      for (const slot of moneySlots) {
        const count = stacks[slot.denom] || 0;
        if (count <= 0) continue;
        const visLayers = Math.min(12, Math.max(1, count));
        const stackH = 0.045 + visLayers * 0.032;
        const mTex = this._getPlaymatMoneyTexture(slot.denom);
        const topMat = new THREE.MeshStandardMaterial({ map: mTex, roughness: 0.86, metalness: 0.0, envMapIntensity: 0.18 });
        const stackMesh = new THREE.Mesh(
          new THREE.BoxGeometry(2.95, stackH, 1.48),
          [edgeMat.clone(), edgeMat.clone(), topMat, edgeMat.clone(), edgeMat.clone(), edgeMat.clone()]
        );
        const baseY = stackH * 0.5;
        stackMesh.position.set(slot.u, baseY, slot.d);
        stackMesh.castShadow = true;
        stackMesh.receiveShadow = true;
        stackMesh.userData = {
          playmatAction: 'money',
          denom: slot.denom,
          count,
          cash: pMoney,
          playerId: p.id,
          baseY
        };
        matRoot.add(stackMesh);
        this._playmatInteractiveTargets.push(stackMesh);
      }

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
          new THREE.BoxGeometry(1.75, hCard, 2.45),
          [edgeMat.clone(), edgeMat.clone(), hMat, edgeMat.clone(), edgeMat.clone(), edgeMat.clone()]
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

  _createPlayerTokenMesh(idx) {
    if (this.tokenTemplates[idx]) {
      const clone = this.tokenTemplates[idx].clone(true);
      clone.scale.setScalar(1.25);
      return clone;
    }
    const mesh = new THREE.Mesh(
      new THREE.ConeGeometry(0.32, 0.85, 12),
      new THREE.MeshStandardMaterial({ color: this.playerHex[idx % 4], roughness: 0.3 })
    );
    mesh.position.y = 0.42;
    mesh.castShadow = true;
    return mesh;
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
    if (this._playmatInteractiveTargets?.length > 0) {
      const visiblePm = this._playmatInteractiveTargets.filter((m) => m.visible);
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
        this._playmatPulseAnims.push({ mesh: hitMesh, baseY: ud.baseY ?? hitMesh.position.y, t: 0, duration: 0.42 });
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
          d.pillarMesh.scale.set(k, len, k);
          d.pillarMat.opacity = 0.18 * liftRatio;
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
        tmpOwned.setHex(0xffffff).lerp(tmpTint, 0.55);
        d.mat.color.lerp(tmpOwned, lerpf);
        d.mat.emissive.setHex(hex);
        d.mat.emissiveIntensity = d.isHoveredOrSelected ? 0.36 : d.stage >= 3 ? 0.22 : 0.14;
        d.edgeMat.color.setHex(d.isHoveredOrSelected ? 0xffffff : 0xfff3c4);
        d.edgeMat.opacity = 0.95;
      } else {
        d.mesh.rotation.x = THREE.MathUtils.lerp(d.mesh.rotation.x, 0, lerpf);
        d.mesh.rotation.z = THREE.MathUtils.lerp(d.mesh.rotation.z, 0, lerpf);
        d.mat.color.lerp(tmpUnowned, lerpf);
        d.mat.emissive.setHex(d.isHoveredOrSelected ? 0xf5b82e : 0x000000);
        d.mat.emissiveIntensity = d.isHoveredOrSelected ? 0.22 : 0;
        d.edgeMat.color.setHex(d.isHoveredOrSelected ? 0x38bdf8 : 0xfff0c2);
        d.edgeMat.opacity = d.isHoveredOrSelected ? 1.0 : 0.45;
      }
    }
  }

  _animate() {
    this._rafId = requestAnimationFrame(this._animate);
    const dt = Math.min(0.05, this._clock.getDelta());
    const elapsed = this._clock.elapsedTime;
    const now = performance.now();

    // 1. Nhô nảy nhà trong khe ô vòng ngoài & độ lún nảy ô
    for (const vis of this.nodeVisuals.values()) {
      if (vis.bounceTimer > 0) {
        vis.bounceTimer = Math.max(0, vis.bounceTimer - dt);
        const bp = 1 - vis.bounceTimer / 0.22;
        vis.group.position.y = vis.baseY - Math.sin(bp * Math.PI) * 0.08;
      } else {
        vis.group.position.y = vis.baseY;
      }
    }

    for (let i = this.popAnimations.length - 1; i >= 0; i--) {
      const a = this.popAnimations[i];
      a.t += dt;
      const progress = Math.min(1, a.t / a.duration);
      const e = easeOutBack(progress);
      a.obj.position.y = -0.85 * (1 - Math.min(1, progress * 1.15));
      a.obj.scale.setScalar((a.targetScale || 0.96) * Math.max(0.1, e));
      if (progress >= 1) {
        a.obj.position.y = 0;
        a.obj.scale.setScalar(a.targetScale || 0.96);
        this.popAnimations.splice(i, 1);
      }
    }

    // 2. Cập nhật Sa bàn Việt Nam 34 tỉnh nổi lơ lửng + Trống đồng quay bi + Xu Đông Sơn + Máy bay + Bài 3D + Hạt + Xúc xắc fallback
    this._updateVietnamDiorama(dt, elapsed);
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

    // 3. Quân cờ nhảy từng ô
    let anyTokenMoving = false;
    let movingPlayerId = null;
    for (const [pid, tv] of this.tokenVisuals.entries()) {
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
        tv.mesh.position.lerpVectors(hop.fromPos, hop.toPos, p);
        const arc = Math.sin(p * Math.PI) * hop.arcHeight;
        tv.mesh.position.y += arc;

        const [sx, sy, sz] = computeHopSquashScale(p, tv.baseScale);
        tv.mesh.scale.set(sx, sy, sz);

        const groundY = THREE.MathUtils.lerp(hop.fromPos.y, hop.toPos.y, p);
        tv.shadow.position.set(tv.mesh.position.x, groundY + 0.025, tv.mesh.position.z);
        tv.shadow.scale.setScalar(Math.max(0.45, 1 - arc * 0.22));
        if (this._shouldFollowPlayer(pid)) {
          this.followTargetPos.copy(tv.mesh.position);
        }

        if (p >= 1) {
          tv.mesh.position.copy(hop.toPos);
          tv.mesh.scale.setScalar(tv.baseScale);
          tv.shadow.position.set(hop.toPos.x, hop.toPos.y + 0.025, hop.toPos.z);
          tv.shadow.scale.setScalar(1);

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
      const fDrum = dampFactor(5.4, dt);
      this.controls.target.lerp(this._drumCamTarget, fDrum);
      this.camera.position.lerp(this._drumCamPos, fDrum);
    } else if (this._wasDrumZooming) {
      this._wasDrumZooming = false;
      this._drumZoomReturnAt = 0;
      this._savedCamBeforeDrum = null;
    }

    if (isStaticCam) {
      if (this._desiredStaticCam) {
        const f = dampFactor(5.2, dt);
        this.controls.target.lerp(this._staticCamTarget, f);
        this.camera.position.lerp(this._staticCamPos, f);
        if (this.camera.position.distanceTo(this._staticCamPos) < 0.25) {
          this._desiredStaticCam = false;
        }
      }
    } else if (!wantDrumZoom && (this._preFocusState || now < this._preFocusHoldUntil) && now > this._userCameraHoldUntil) {
      const fPre = dampFactor(10.5, dt);
      this.controls.target.lerp(this._preFocusTarget, fPre);
      this.camera.position.lerp(this._preFocusCamPos, fPre);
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
        this.controls.target.lerp(targetPos, dampFactor(5.5, dt));
        this._desiredCam.copy(planePos).addScaledVector(dir, -6.2);
        this._desiredCam.y = planePos.y + 2.4;
        this.camera.position.lerp(this._desiredCam, dampFactor(4.5, dt));
      } else if (this.drumRig.isSpinning() && this._shouldFollowPlayer(this._rollingPlayerId)) {
        const fDrum = dampFactor(5.2, dt);
        this.controls.target.lerp(this._drumCamTarget, fDrum);
        this.camera.position.lerp(this._drumCamPos, fDrum);
      } else if (focusTv) {
        const tokenPos = focusTv.mesh.position;
        let stepDir;
        if (focusTv.activeHop) {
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
        this.controls.target.lerp(lookTarget, dampFactor(6.5, dt));

        this._desiredCam
          .copy(tokenPos)
          .addScaledVector(this._povForwardDir, -5.6)
          .addScaledVector(outDir, 1.25);
        this._desiredCam.y = Math.max(4.8, tokenPos.y + 3.0);
        this.camera.position.lerp(this._desiredCam, dampFactor(5.0, dt));
      }
    } else if (!['overview', 'topdown'].includes(this.cameraMode) && now > this._userCameraHoldUntil) {
      if (this.drumRig.isSpinning() && this._shouldFollowPlayer(this._rollingPlayerId)) {
        const fDrum = dampFactor(5.0, dt);
        this.controls.target.lerp(this._drumCamTarget, fDrum);
        this.camera.position.lerp(this._drumCamPos, fDrum);
      } else if (this.airplaneRig.isFlying() && this._shouldFollowPlayer(this._flyingPlayerId)) {
        const planePos = this.airplaneRig.getFocusPosition();
        const fAir = dampFactor(5.2, dt);
        this.controls.target.lerp(planePos, fAir);
        this._desiredCam.set(planePos.x, Math.max(15.2, planePos.y + 9.2), planePos.z + 15.8);
        this.camera.position.lerp(this._desiredCam, dampFactor(3.8, dt));
      } else if (anyTokenMoving && this._shouldFollowPlayer(movingPlayerId)) {
        const fTarget = dampFactor(6.5, dt);
        const fCam = dampFactor(4.0, dt);
        const outDir = new THREE.Vector3(this.followTargetPos.x, 0, this.followTargetPos.z);
        if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
        else outDir.normalize();
        this.controls.target.lerp(this.followTargetPos, fTarget);
        this._desiredCam.set(
          this.followTargetPos.x + outDir.x * 10.2,
          Math.max(11.4, this.followTargetPos.y + 10.6),
          this.followTargetPos.z + outDir.z * 10.2 + 4.0
        );
        this.camera.position.lerp(this._desiredCam, fCam);
      } else if (now < this._provinceFocusUntil) {
        const fProv = dampFactor(4.2, dt);
        this.controls.target.lerp(this._provinceFocusTarget, fProv);
        this._desiredCam.set(
          this._provinceFocusTarget.x - 1.5,
          13.8,
          this._provinceFocusTarget.z + 13.5
        );
        this.camera.position.lerp(this._desiredCam, fProv);
      } else if (now < (this._smoothFocusUntil || 0)) {
        const aspect = (this.container?.clientWidth || window.innerWidth || 1280) / Math.max(1, this.container?.clientHeight || window.innerHeight || 720);
        const camBack = aspect < 1.1 ? 14.5 : 11.2;
        const fTarget = dampFactor(4.8, dt);
        const outDir = new THREE.Vector3(this.followTargetPos.x, 0, this.followTargetPos.z);
        if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
        else outDir.normalize();
        const seaAwareSmooth = this.followTargetPos.clone().lerp(new THREE.Vector3(9, 1.2, -5), 0.28);
        this.controls.target.lerp(seaAwareSmooth, fTarget);
        this._desiredCam.set(
          this.followTargetPos.x + outDir.x * camBack,
          Math.max(13.8, this.followTargetPos.y + camBack * 1.12),
          this.followTargetPos.z + outDir.z * camBack + 4.2
        );
        this.camera.position.lerp(this._desiredCam, fTarget);
      } else if (this.pinnedPlayerId && this.tokenVisuals.has(this.pinnedPlayerId)) {
        const pinPos = this.tokenVisuals.get(this.pinnedPlayerId).mesh.position;
        const outDir = new THREE.Vector3(pinPos.x, 0, pinPos.z);
        if (outDir.lengthSq() < 0.04) outDir.set(0, 0, 1);
        else outDir.normalize();
        const aspect = (this.container?.clientWidth || window.innerWidth || 1280) / Math.max(1, this.container?.clientHeight || window.innerHeight || 720);
        const camBack = aspect < 1.1 ? 14.2 : 11.0;
        const fPin = dampFactor(3.4, dt);
        const seaAwareTarget = pinPos.clone().lerp(new THREE.Vector3(9, 1.2, -5), 0.30);
        this.controls.target.lerp(seaAwareTarget, fPin);
        this._desiredCam.set(
          pinPos.x + outDir.x * camBack,
          Math.max(13.8, pinPos.y + camBack * 1.12),
          pinPos.z + outDir.z * camBack + 4.4
        );
        this.camera.position.lerp(this._desiredCam, fPin);
      }
    }

    if (this._shakeTime > 0) {
      this._shakeTime = Math.max(0, this._shakeTime - dt);
      const mag = (this._shakeTime / 0.18) * 0.2;
      this.camera.position.x += (Math.random() - 0.5) * mag;
      this.camera.position.y += (Math.random() - 0.5) * mag;
    }

    this.controls.update();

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

    // Kẹp nhẹ nhãn CSS2D tên ô đang chọn/hover (không làm trượt nhãn quần đảo chủ quyền)
    const viewH = this.container.clientHeight || window.innerHeight;
    const minTop = 54;
    const maxBottom = Math.max(minTop + 40, viewH - 130);
    for (const vis of this.nodeVisuals.values()) {
      const div = vis.labelDiv;
      if (!div || div.style.visibility === 'hidden') continue;
      div.style.marginTop = '0px';
      const rect = div.getBoundingClientRect();
      if (rect.top < minTop) {
        div.style.marginTop = `${Math.round(minTop - rect.top)}px`;
      } else if (rect.bottom > maxBottom) {
        div.style.marginTop = `${Math.round(maxBottom - rect.bottom)}px`;
      }
    }
    this._updateSovereigntyOverlay();
  }
}
