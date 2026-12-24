/**
 * YearCalendar.mjs — Lịch năm: thời tiết từng vùng và lễ hội từng tháng làm đổi tiền tham quan, tiền thưởng.
 * Hàm thuần, dùng chung cho luật chơi (server, chơi một máy) và phần hiển thị trên trình duyệt.
 * Mọi con số, tên lễ hội nằm trong meta.yearCalendar của data/board_graph.json (scripts/build_year_calendar.mjs).
 */

const nationalOf = (cal, month) => cal.festivals.filter((f) => !f.nodeId && f.months.includes(month));

export function festivalsIn(cal, month) {
  return (cal?.festivals || []).filter((f) => f.months.includes(month));
}

export function festivalsAt(cal, nodeId, month) {
  return (cal?.festivals || []).filter((f) => f.nodeId === nodeId && f.months.includes(month));
}

export function zoneIdOf(cal, nodeId) {
  return Object.keys(cal?.zones || {}).find((id) => cal.zones[id].provinces.includes(nodeId)) || null;
}

/** Nơi bão đổ bộ trong tháng: mùa bão lùi dần từ Bắc vào Nam. */
export function landfallNode(cal, month) {
  return cal?.typhoon?.landfall?.[month] || null;
}

/** Thời tiết của một vùng trong tháng, đã tính cơn bão của ván chơi (weather === 'storm'). */
export function zoneCondition(cal, zoneId, month, weather) {
  const key = cal?.zones?.[zoneId]?.months[month - 1];
  if (!key) return null;
  if (weather !== 'storm') return key;
  if (zoneIdOf(cal, landfallNode(cal, month)) === zoneId) return 'bao';
  return key.startsWith('nang') ? 'nhieu_may' : key;
}

/** Mức cộng trừ của một kiểu thời tiết với một nội tại vùng: { pct, why }. */
export function weatherEffect(cal, conditionKey, trait) {
  const rule = cal?.rules?.weather?.[conditionKey];
  if (!rule) return { pct: 0, why: '' };
  return { pct: rule.pct, why: rule.why, ...(rule.byTrait?.[trait] || {}) };
}

/**
 * Tiền tham quan của một tỉnh trong tháng thay đổi bao nhiêu phần trăm và vì sao.
 * Trả về { pct, parts: [{ kind, icon, label, why, pct }] }; phần lễ hội đứng trước, thời tiết đứng sau.
 */
export function tollChange(cal, node, month, weather) {
  const parts = [];
  if (!cal || node?.type !== 'province') return { pct: 0, parts };
  const fests = festivalsAt(cal, node.id, month);
  if (fests.length) {
    parts.push({ kind: 'festival', icon: '🎏', label: fests[0].title, why: 'mở hội, đông khách', pct: cal.rules.festivalTollPct });
  }
  const key = zoneCondition(cal, zoneIdOf(cal, node.id), month, weather);
  if (key) {
    const { pct, why } = weatherEffect(cal, key, node.trait);
    const cond = cal.conditions[key];
    parts.push({ kind: 'weather', key, icon: cond.icon, label: cond.label, why, pct });
  }
  return { pct: parts.reduce((sum, p) => sum + p.pct, 0), parts };
}

/** Quà cho người dừng chân đúng nơi đang mở hội: { amount, festival } hoặc null. */
export function visitGift(cal, nodeId, month) {
  const [festival] = festivalsAt(cal, nodeId, month);
  return festival ? { amount: cal.rules.festivalVisitGift, festival } : null;
}

/** Tiền thưởng thêm khi qua Khởi Hành trong tháng có Tết của cả nước: { amount, festival } hoặc null. */
export function passGoGift(cal, month) {
  for (const festival of cal ? nationalOf(cal, month) : []) {
    const amount = cal.rules.passGoGifts[festival.id];
    if (amount) return { amount, festival };
  }
  return null;
}

export const signedPct = (pct) => `${pct > 0 ? '+' : pct < 0 ? '−' : ''}${Math.abs(pct)}%`;
