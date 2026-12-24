/**
 * Máy yếu hoặc mạng chậm thì dùng bản nhẹ (ít tam giác hơn, không có ảnh pháp tuyến).
 * Thử tay: thêm ?ban=nhe hoặc ?ban=day vào địa chỉ.
 */
export function prefersLiteModels(nav = navigator, search = location.search) {
  const forced = new URLSearchParams(search).get('ban');
  if (forced === 'nhe') return true;
  if (forced === 'day') return false;
  const net = nav.connection;
  if (net?.saveData || /(^|-)(2g|3g)$/.test(net?.effectiveType || '')) return true;
  if (!/Android|Mobile/i.test(nav.userAgent || '')) return false;
  // iPhone không khai deviceMemory và đều đủ mạnh; điện thoại Android từ 4 GB RAM trở xuống tính là yếu
  if (nav.deviceMemory !== undefined) return nav.deviceMemory <= 4;
  return /Android/i.test(nav.userAgent || '') && (nav.hardwareConcurrency || 8) <= 4;
}

/**
 * Ảnh vân vừa cỡ máy. Một ảnh 4096×4096 chiếm khoảng 89 MB bộ nhớ đồ hoạ dù màn hình chỉ rộng vài trăm điểm;
 * điện thoại dùng quá nhiều thì trình duyệt thu lại thẻ đồ hoạ và màn hình đen.
 * phone: điện thoại, dùng ảnh mặt ô bản 2048. max: cạnh dài nhất của ảnh vân phòng, bàn, bản đồ.
 */
export function textureLimits(env = globalThis, search = globalThis.location?.search || '') {
  const forced = new URLSearchParams(search).get('ban');
  if (forced === 'day') return { phone: false, max: Infinity };
  if (forced === 'nhe') return { phone: true, max: 1024 };
  const touch = Boolean(env.matchMedia?.('(pointer: coarse)')?.matches);
  if (!touch) return { phone: false, max: Infinity };
  const short = Math.min(env.screen?.width || 9999, env.screen?.height || 9999);
  return { phone: short < 600, max: 1024 };
}

/** Thu ảnh của một texture về cạnh dài nhất là max. Gọi ngay khi ảnh tải xong, trước lần vẽ đầu. */
export function shrinkTexture(t, max) {
  const im = t?.image;
  const w = im?.naturalWidth || im?.width || 0;
  const h = im?.naturalHeight || im?.height || 0;
  const k = max / Math.max(w, h, 1);
  if (!(k < 1) || t.isCompressedTexture || t.isDataTexture) return t;
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(w * k));
  c.height = Math.max(1, Math.round(h * k));
  const g = c.getContext('2d');
  if (!g) return t;
  g.imageSmoothingQuality = 'high';
  g.drawImage(im, 0, 0, c.width, c.height);
  t.image = c;
  t.needsUpdate = true;
  return t;
}
