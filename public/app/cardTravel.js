/**
 * cardTravel.js — Thẻ đưa nhân vật đi đâu, bằng đường nào.
 *
 * Chỉ là phần nhìn: ô đích, tiền qua Khởi Hành do máy chủ quyết định. Ở đây tính lại đường đi trên vòng bàn cờ
 * để nhân vật đi bộ, đi tàu, thuyền, ô tô như lượt quay thường; xa hơn một lượt quay thì đi máy bay.
 */

/** Số quay lớn nhất là 12. Xa hơn 12 ô, không lượt quay nào tới được, thì đi máy bay. */
export const FAR_STEPS = 12;

const isFar = (steps) => steps > FAR_STEPS;

/** Các ô đi qua (không gồm ô xuất phát) khi bước từ ô thứ a tới ô thứ b theo chiều dir. */
function ringPath(ids, a, b, dir) {
  const n = ids.length;
  const path = [];
  for (let i = a; i !== b;) path.push(ids[(i = (i + dir + n) % n)]);
  return path;
}

/**
 * Chuyến đi do thẻ rút gây ra. nodes: danh sách ô theo thứ tự vòng bàn cờ (thứ tự này máy chủ cũng dùng).
 * Trả { toId, path, fly } hoặc null nếu thẻ không đưa đi đâu.
 */
export function planCardTrip(card, fromId, nodes = [], jailId = null) {
  const ids = nodes.map((n) => n.id);
  const n = ids.length;
  const a = ids.indexOf(fromId);
  if (!card || a < 0) return null;

  if (card.action === 'move_relative') {
    const steps = Number(card.steps || -3); // giống máy chủ: thiếu số bước thì lùi 3
    const b = (((a + steps) % n) + n) % n;
    const path = ringPath(ids, a, b, Math.sign(steps));
    return path.length ? { toId: ids[b], path, fly: isFar(path.length) } : null;
  }

  const isJail = card.action === 'go_to_jail';
  const isGo = card.action === 'jump_to_go_with_card';
  if (!isJail && !isGo && card.action !== 'jump_to_node') return null;
  const b = ids.indexOf(isJail ? jailId : card.targetNodeId);
  if (b < 0 || b === a) return null;

  let dir = 1;
  if (isJail) dir = Math.sign(b - a); // thẻ ghi "không qua Khởi Hành"
  else if (isGo) dir = (b - a + n) % n <= n / 2 ? 1 : -1; // về Khởi Hành thì đi phía nào gần hơn
  const path = ringPath(ids, a, b, dir);
  // Thẻ "Chuyến Bay Gấp" đưa tới sân bay thì gần mấy cũng bay
  const byAir = card.action === 'jump_to_node' && nodes[b].type === 'airport';
  return { toId: ids[b], path, fly: byAir || isFar(path.length) };
}

/** Thẻ Chọn Đích Đến: máy chủ đã cho sẵn đường đi từng ô, chỉ cần biết có quá xa không. */
export function isFarWalk(path = []) {
  return isFar(path.length);
}
