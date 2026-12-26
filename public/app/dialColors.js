/**
 * dialColors.js — Màu các ô trên vòng quay, dùng chung cho trò chơi, trang quét /ar và bàn in (tools/print).
 * KHÔNG dùng cặp đỏ và đen: Thầy Linh yêu cầu tránh gợi tới bàn roulette (25/12/2026).
 * Bốn màu vải thổ cẩm đi lần lượt qua các ô thường, mỗi màu ba ô; ô được quay thêm thếp vàng.
 * hi, lo: mép trong và mép ngoài vành số; deep: chỗ tối của hốc bi.
 */
const DIAL_CYCLE = [
  { hi: '#2F66A8', lo: '#1D4680', deep: '#122B52', ink: '#FFFFFF' }, // chàm
  { hi: '#4F8A35', lo: '#356422', deep: '#203F14', ink: '#FFFFFF' }, // lá chuối
  { hi: '#7D4DA3', lo: '#59327A', deep: '#361D4C', ink: '#FFFFFF' }, // tím nếp cẩm
  { hi: '#15857F', lo: '#0C5E5B', deep: '#073A39', ink: '#FFFFFF' } // ngọc
];
const DIAL_BONUS = { hi: '#FFD766', lo: '#DDA02A', deep: '#8E5D10', ink: '#3A2405' };

/** Trả về màu của từng ô theo thứ tự trong segments. */
export function dialColors(segments, doubleSlots = [0, 3]) {
  let k = 0;
  return segments.map((raw, i) => (raw === 'BONUS' || doubleSlots.includes(i) ? DIAL_BONUS : DIAL_CYCLE[k++ % DIAL_CYCLE.length]));
}
