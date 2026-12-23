/** deckCard.js — Mặt lưng thẻ Hành Trình / Lễ Hội vẽ bằng nét (dùng chung cho xấp bài và lá bài bay). */
import * as THREE from 'three';

export function drawDeckEmblemVector(ctx, kind, cx, cy, r = 46) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  if (kind === 'backpack') {
    // Biểu tượng Ba lô Du hành (Thẻ Hành Trình)
    ctx.strokeStyle = '#FFFDF5';
    ctx.fillStyle = '#FDE68A';
    ctx.lineWidth = Math.max(3, r * 0.11);
    // Quai xách trên
    ctx.beginPath();
    ctx.arc(0, -r * 0.52, r * 0.22, Math.PI, 0, false);
    ctx.stroke();

    // Thân ba lô bo tròn
    const bw = r * 1.04;
    const bh = r * 1.18;
    const x = -bw * 0.5;
    const y = -bh * 0.38;
    const rr = r * 0.22;
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.arcTo(x + bw, y, x + bw, y + bh, rr);
    ctx.arcTo(x + bw, y + bh, x, y + bh, rr);
    ctx.arcTo(x, y + bh, x, y, rr);
    ctx.arcTo(x, y, x + bw, y, rr);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Đường nắp & túi trước
    ctx.beginPath();
    ctx.moveTo(x + 2, -r * 0.02);
    ctx.quadraticCurveTo(0, r * 0.12, x + bw - 2, -r * 0.02);
    ctx.stroke();

    ctx.fillStyle = '#B91C1C';
    ctx.strokeStyle = '#FFFDF5';
    ctx.fillRect(-r * 0.30, r * 0.14, r * 0.60, r * 0.34);
    ctx.strokeRect(-r * 0.30, r * 0.14, r * 0.60, r * 0.34);

    // Khóa đồng giữa nắp
    ctx.fillStyle = '#FFFDF5';
    ctx.fillRect(-r * 0.08, -r * 0.02, r * 0.16, r * 0.20);
  } else {
    // Biểu tượng Đèn lồng Hội An (Thẻ Lễ Hội)
    ctx.strokeStyle = '#FEF3C7';
    ctx.lineWidth = Math.max(3, r * 0.09);
    // Dây treo trên
    ctx.beginPath();
    ctx.moveTo(0, -r * 0.85);
    ctx.lineTo(0, -r * 0.54);
    ctx.stroke();

    // Chụp đèn trên
    ctx.fillStyle = '#F59E0B';
    ctx.fillRect(-r * 0.24, -r * 0.56, r * 0.48, r * 0.12);

    // Bầu đèn lồng phát sáng
    ctx.fillStyle = '#FDE68A';
    ctx.beginPath();
    ctx.ellipse(0, 0, r * 0.52, r * 0.48, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#FFFDF5';
    ctx.stroke();

    // Nan đèn cong dọc
    ctx.strokeStyle = '#0E7490';
    ctx.lineWidth = Math.max(2, r * 0.06);
    ctx.beginPath();
    ctx.ellipse(0, 0, r * 0.24, r * 0.46, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, -r * 0.46);
    ctx.lineTo(0, r * 0.46);
    ctx.stroke();

    // Chụp đèn dưới & tua rua
    ctx.fillStyle = '#F59E0B';
    ctx.fillRect(-r * 0.20, r * 0.44, r * 0.40, r * 0.11);
    ctx.strokeStyle = '#FDE68A';
    ctx.lineWidth = Math.max(2, r * 0.07);
    for (const dx of [-0.12, 0, 0.12]) {
      ctx.beginPath();
      ctx.moveTo(r * dx, r * 0.55);
      ctx.lineTo(r * dx, r * 0.84);
      ctx.stroke();
    }
  }
  ctx.restore();
}

/** Lưng thẻ: nền sơn mài, viền chữ công, tia mặt trời Đông Sơn và huy hiệu. */
export function paintDeckCard(g, title, emblemKind, bgHex, accentHex = '#F2C14E') {
  const W = 560;
  const H = 776;
  const base = new THREE.Color(bgHex);
  const css = (k, l = 0) => `#${base.clone().multiplyScalar(k).lerp(new THREE.Color(1, 1, 1), l).getHexString()}`;
  const cx = W / 2;
  const cy = H * 0.43;

  const bg = g.createRadialGradient(cx, cy, 40, cx, cy, H * 0.72);
  bg.addColorStop(0, css(1.25));
  bg.addColorStop(0.55, css(0.72));
  bg.addColorStop(1, css(0.30));
  g.fillStyle = bg;
  g.fillRect(0, 0, W, H);

  // Vân sóng nước chìm
  g.strokeStyle = 'rgba(255,240,205,0.075)';
  g.lineWidth = 2.4;
  for (let row = 0; row * 26 < H + 60; row++) {
    for (let x = (row % 2) * 30 - 30; x < W + 60; x += 60) {
      for (const r of [28, 20, 12]) { g.beginPath(); g.arc(x, row * 26, r, Math.PI, 0); g.stroke(); }
    }
  }

  // Tia mặt trời toả sau huy hiệu
  g.save();
  g.translate(cx, cy);
  g.fillStyle = accentHex;
  g.globalAlpha = 0.20;
  for (let i = 0; i < 28; i++) {
    g.rotate((Math.PI * 2) / 28);
    g.beginPath(); g.moveTo(-9, -158); g.lineTo(9, -158); g.lineTo(0, i % 2 ? -226 : -262); g.fill();
  }
  g.restore();

  // Khung ngoài: hai nét vàng kẹp dải chữ công
  const gold = g.createLinearGradient(0, 0, W, H);
  gold.addColorStop(0, '#fff0bf'); gold.addColorStop(0.28, accentHex); gold.addColorStop(0.55, '#8a5f1d'); gold.addColorStop(0.78, accentHex); gold.addColorStop(1, '#ffe9ac');
  g.strokeStyle = gold;
  g.lineWidth = 7;
  g.beginPath(); g.roundRect(17, 17, W - 34, H - 34, 22); g.stroke();
  g.lineWidth = 3;
  g.beginPath(); g.roundRect(50, 50, W - 100, H - 100, 10); g.stroke();
  const key = (x, y, a) => {
    g.save(); g.translate(x, y); g.rotate(a);
    g.beginPath(); g.moveTo(-14, 8); g.lineTo(-14, -8); g.lineTo(8, -8); g.lineTo(8, 3); g.lineTo(-5, 3); g.lineTo(-5, -2); g.stroke();
    g.restore();
  };
  g.lineWidth = 3;
  const nx = 14; const ny = 20;
  for (let i = 0; i < nx; i++) { const x = 62 + ((W - 124) * (i + 0.5)) / nx; key(x, 34, 0); key(x, H - 34, Math.PI); }
  for (let i = 0; i < ny; i++) { const y = 62 + ((H - 124) * (i + 0.5)) / ny; key(34, y, -Math.PI / 2); key(W - 34, y, Math.PI / 2); }

  // Huy hiệu tròn viền chấm nổi
  g.fillStyle = css(0.38);
  g.beginPath(); g.arc(cx, cy, 146, 0, 7); g.fill();
  g.strokeStyle = gold; g.lineWidth = 8; g.beginPath(); g.arc(cx, cy, 146, 0, 7); g.stroke();
  g.lineWidth = 2.5; g.beginPath(); g.arc(cx, cy, 118, 0, 7); g.stroke();
  g.fillStyle = accentHex;
  for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2; g.beginPath(); g.arc(cx + Math.cos(a) * 132, cy + Math.sin(a) * 132, 4.2, 0, 7); g.fill(); }
  drawDeckEmblemVector(g, emblemKind, cx, cy, 88);

  // Bảng tên
  const by = H * 0.79;
  g.fillStyle = css(0.24);
  g.strokeStyle = gold; g.lineWidth = 4;
  g.beginPath(); g.moveTo(86, by); g.lineTo(112, by - 44); g.lineTo(W - 112, by - 44); g.lineTo(W - 86, by); g.lineTo(W - 112, by + 44); g.lineTo(112, by + 44); g.closePath(); g.fill(); g.stroke();
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.font = "800 50px 'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif";
  g.fillStyle = '#fff3cf';
  g.fillText(title, cx, by + 3);
}

export function makeDeckCardTexture(...args) {
  const c = document.createElement('canvas');
  c.width = 560;
  c.height = 776;
  paintDeckCard(c.getContext('2d'), ...args);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}
