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
