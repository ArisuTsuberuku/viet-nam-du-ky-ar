/** Hoạ tiết nền cho 11 cụm tỉnh và các ô chức năng: hình học đơn giản, vẽ bằng nét trên ô gạch lặp. */
const P = (d, w = 1.6, extra = '') => `<path d="${d}" fill="none" stroke="C" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;
const D = (d) => `<path d="${d}" fill="C"/>`;
const O = (x, y, r, w = 1.5) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="C" stroke-width="${w}"/>`;
const B = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="C"/>`;

/** id: [rộng, cao, nội dung] ; chữ C được thay bằng màu nét. */
export const MOTIFS = {
  // vảy sóng biển đảo
  phu_quoc_dat_mui: [32, 16, [0, 32].map((x) => [15, 10, 5].map((r) => O(x, 16, r)).join('')).join('') + [15, 10, 5].map((r) => O(16, 8, r) + O(16, 24, r)).join('')],
  // tàu lá dừa nước
  song_tien_song_hau: [28, 32, P('M14 0V32M14 4L3 14M14 4L25 14M14 12L3 22M14 12L25 22M14 20L3 30M14 20L25 30M14 28L10 32M14 28L18 32')],
  // gạch bông gió Sài Gòn
  dong_nam_bo: [32, 32, P('M16 0C24 8 24 8 32 16C24 24 24 24 16 32C8 24 8 24 0 16C8 8 8 8 16 0Z') + P('M16 6C18 12 20 14 26 16C20 18 18 20 16 26C14 20 12 18 6 16C12 14 14 12 16 6Z', 1.2) + B(0, 0, 3) + B(32, 0, 3) + B(0, 32, 3) + B(32, 32, 3)],
  // thổ cẩm Tây Nguyên: thoi và răng cưa
  tay_nguyen: [32, 32, D('M16 4L24 16L16 28L8 16Z') + P('M0 0L8 10L0 20M32 0L24 10L32 20M0 32L6 24M32 32L26 24', 1.8) + D('M0 14L4 16L0 18ZM32 14L28 16L32 18Z')],
  // khăn piêu Thái: ô chéo có móc
  tay_bac: [36, 36, P('M18 2L34 18L18 34L2 18Z') + P('M18 9V27M9 18H27M18 9H22V13M27 18V22H23M18 27H14V23M9 18V14H13', 1.7) + B(0, 0, 2.6) + B(36, 0, 2.6) + B(0, 36, 2.6) + B(36, 36, 2.6)],
  // xoắn ốc của người Mông, Dao
  viet_bac: [40, 24, P('M10 12a2 2 0 1 1 2 2a5 5 0 1 1 5-5a8 8 0 1 1-8-5M30 12a2 2 0 1 0-2 2a5 5 0 1 0-5-5', 1.6) + P('M0 24L5 18L10 24M20 24L25 18L30 24M10 24L15 18L20 24M30 24L35 18L40 24', 1.2)],
  // núi đá vôi trên mặt vịnh
  dong_bac: [44, 28, P('M2 18C5 6 9 4 12 9C15 2 20 4 22 18M24 18C26 9 30 7 33 12C35 8 40 9 42 18') + P('M0 23Q5.5 20 11 23T22 23T33 23T44 23', 1.2) + P('M0 27Q5.5 24 11 27T22 27T33 27T44 27', .9)],
  // cánh sen và mây thời Lý
  thu_do_kinh_bac: [40, 32, P('M20 28C12 22 12 12 20 4C28 12 28 22 20 28Z') + P('M20 28C8 28 3 20 4 11C11 12 16 18 20 28C24 18 29 12 36 11C37 20 32 28 20 28') + P('M0 31Q10 27 20 31T40 31', 1.1)],
  // vòng tròn tiếp tuyến Đông Sơn
  bac_trung_bo: [32, 32, O(8, 8, 6) + B(8, 8, 2.2) + O(24, 24, 6) + B(24, 24, 2.2) + P('M13.6 5.8L18.4 26.2M29.6 21.8L32 11M0 11L2.4 26M2.4 26L2 32M0 32L0 30M18.4 26.2L18 32M13.6 5.8L14 0M29.6 21.8L30 32M2.4 5.6L2 0', 1.2)],
  // hồi văn cung đình Huế
  con_duong_di_san: [32, 32, P('M0 28H28V4H6V21H21V11H13V16M32 28H28', 2)],
  // cánh lửa tháp Chăm
  nam_trung_bo: [32, 32, P('M16 30C6 26 6 14 16 2C26 14 26 26 16 30Z') + P('M16 24C12 21 12 16 16 10C20 16 20 21 16 24Z', 1.3) + P('M0 30C0 20 4 16 0 6M32 30C32 20 28 16 32 6', 1.3) + P('M0 31H32', 1.4)],
  // đường mây nối các điểm đến
  chance: [48, 32, P('M0 24Q12 6 24 16T48 24', 1.6, 'stroke-dasharray="1 5"') + B(24, 16, 3) + O(24, 16, 6.5, 1.2) + P('M44 6l4 4M48 6l-4 4M0 6l0 0', 1.4)],
  // đèn hoa đăng
  chest: [36, 32, P('M18 3C10 8 10 20 18 25C26 20 26 8 18 3ZM18 3V25M18 25V31M13 28H23') + B(0, 16, 2) + B(36, 16, 2)],
  // vệt mây dưới cánh bay
  airport: [48, 24, P('M4 8H26M10 14H40M0 20H18M30 20H48M34 4H46', 1.8)],
  // vòng độ kinh tuyến
  extreme_point: [32, 32, P('M16 0V32M0 16H32M4 4L28 28M28 4L4 28', 1) + O(16, 16, 9) + D('M16 4L19 16L16 28L13 16Z')],
  // tiền xưa lỗ vuông
  tax: [32, 32, O(16, 16, 12) + O(16, 16, 9.5, 1) + P('M12.5 12.5H19.5V19.5H12.5Z') + B(0, 0, 2) + B(32, 0, 2) + B(0, 32, 2) + B(32, 32, 2)]
};

export function motifPattern(key, id, color, scale = 1, extra = '') {
  const [w, h, body] = MOTIFS[key];
  return `<pattern id="${id}" width="${w}" height="${h}" patternUnits="userSpaceOnUse" patternTransform="scale(${scale}) ${extra}">${body.replaceAll('"C"', `"${color}"`)}</pattern>`;
}
