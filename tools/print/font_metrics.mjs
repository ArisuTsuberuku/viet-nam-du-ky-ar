/** Đo bề rộng chữ từ tệp TTF (bảng cmap + hmtx) để tự chọn cỡ chữ vừa khung, không cần thư viện ngoài. */
import fs from 'node:fs';

export function loadFont(file) {
  const b = fs.readFileSync(file);
  const tables = {};
  for (let i = 0; i < b.readUInt16BE(4); i++) {
    const p = 12 + i * 16;
    tables[b.toString('latin1', p, p + 4)] = b.readUInt32BE(p + 8);
  }
  const unitsPerEm = b.readUInt16BE(tables.head + 18);
  const numHM = b.readUInt16BE(tables.hhea + 34);
  let sub = 0;
  let format = 0;
  for (let i = 0; i < b.readUInt16BE(tables.cmap + 2); i++) {
    const o = tables.cmap + b.readUInt32BE(tables.cmap + 4 + i * 8 + 4);
    const f = b.readUInt16BE(o);
    if (f === 12 || (f === 4 && format !== 12)) { sub = o; format = f; }
  }
  const glyph = (cp) => {
    if (format === 12) {
      for (let i = 0, n = b.readUInt32BE(sub + 12); i < n; i++) {
        const o = sub + 16 + i * 12;
        const s = b.readUInt32BE(o);
        if (cp >= s && cp <= b.readUInt32BE(o + 4)) return b.readUInt32BE(o + 8) + cp - s;
      }
      return 0;
    }
    const seg = b.readUInt16BE(sub + 6) / 2;
    for (let i = 0; i < seg; i++) {
      const end = b.readUInt16BE(sub + 14 + i * 2);
      if (cp > end) continue;
      const start = b.readUInt16BE(sub + 16 + seg * 2 + i * 2);
      if (cp < start) return 0;
      const delta = b.readInt16BE(sub + 16 + seg * 4 + i * 2);
      const ro = sub + 16 + seg * 6 + i * 2;
      const r = b.readUInt16BE(ro);
      if (!r) return (cp + delta) & 0xffff;
      const g = b.readUInt16BE(ro + r + (cp - start) * 2);
      return g ? (g + delta) & 0xffff : 0;
    }
    return 0;
  };
  const cache = new Map();
  const adv = (cp) => {
    if (!cache.has(cp)) {
      const g = glyph(cp);
      cache.set(cp, g ? b.readUInt16BE(tables.hmtx + Math.min(g, numHM - 1) * 4) / unitsPerEm : null);
    }
    return cache.get(cp);
  };
  return {
    /** Bề rộng chuỗi ở cỡ chữ size (cùng đơn vị với size). */
    width: (text, size = 1) => [...text.normalize('NFC')].reduce((s, c) => s + (adv(c.codePointAt(0)) ?? 0.6), 0) * size,
    missing: (text) => [...text.normalize('NFC')].filter((c) => c.trim() && adv(c.codePointAt(0)) === null)
  };
}
