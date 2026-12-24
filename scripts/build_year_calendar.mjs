/**
 * Ghép lịch thời tiết, lễ hội (public/assets/weather_calendar.json) với mức cộng trừ tiền
 * rồi ghi vào meta của data/board_graph.json. Chạy: npm run build:calendar
 * Muốn đổi con số thì sửa CALENDAR_RULES, đổi lễ hội hoặc thời tiết thì sửa scripts/weather/build_weather_calendar.py.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GRAPH_PATH = path.join(ROOT, 'data/board_graph.json');

export const CALENDAR_RULES = {
  festivalTollPct: 50,
  festivalVisitGift: 30,
  passGoGifts: { tet: 50, trung_thu: 30 },
  // Miệt vườn quen sống với mùa mưa nên mưa, dông, bão không làm giảm tiền tham quan (nội tại đã có từ trước).
  weather: {
    nang: { pct: 10, why: 'trời đẹp, đông khách' },
    nang_gat: {
      pct: -10,
      why: 'nắng nóng, ít người đi',
      byTrait: {
        coastal_heritage: { pct: 30, why: 'cao điểm du lịch biển' },
        mekong_orchard: { pct: -10, why: 'mùa khô, nước mặn lấn sâu' }
      }
    },
    nhieu_may: { pct: 0, why: '' },
    suong: { pct: 0, why: '', byTrait: { highland_pass: { pct: 25, why: 'mùa săn mây' } } },
    ret: { pct: -10, why: 'trời rét, vắng khách' },
    mua_phun: { pct: 0, why: '' },
    mua_rao: { pct: -10, why: 'mưa nhiều', byTrait: { mekong_orchard: { pct: 0, why: 'miệt vườn quen mùa mưa' } } },
    dong: { pct: -10, why: 'mưa dông', byTrait: { mekong_orchard: { pct: 0, why: 'miệt vườn quen mùa mưa' } } },
    mua_lon: { pct: -20, why: 'mưa lớn, đi lại khó', byTrait: { mekong_orchard: { pct: 0, why: 'mùa nước nổi, chợ vẫn đông' } } },
    bao: { pct: -40, why: 'bão đổ bộ, đóng cửa tham quan', byTrait: { mekong_orchard: { pct: 0, why: 'miệt vườn ít bão' } } }
  }
};

export const CALENDAR_SEASONS = [
  { id: 'spring', name: 'Mùa Xuân (Tháng 1–3)', months: [1, 2, 3], weather: 'sunny', desc: 'Mùa trẩy hội: nơi nào mở hội thì tiền tham quan tăng.' },
  { id: 'summer', name: 'Mùa Hè Biển Đảo (Tháng 4–7)', months: [4, 5, 6, 7], weather: 'sunny', desc: 'Cao điểm du lịch biển, nhiều nơi khác nắng gắt hoặc mưa dông.' },
  { id: 'autumn', name: 'Mùa Thu Mưa Bão (Tháng 8–10)', months: [8, 9, 10], weather: 'storm', desc: 'Bão đổ bộ lùi dần từ Bắc vào miền Trung, vùng có bão vắng khách.' },
  { id: 'winter', name: 'Mùa Đông Cao Nguyên (Tháng 11–12)', months: [11, 12], weather: 'sunny', desc: 'Mùa săn mây ở vùng cao, miền Trung còn mưa lớn.' }
];

export const TRAIT_LABELS = {
  coastal_heritage: 'Biển & Di sản (nắng gắt mùa hè là cao điểm: +30% tiền tham quan)',
  highland_pass: 'Cao nguyên & Đỉnh đèo (mùa săn mây +25% tiền tham quan, nhận Thẻ khi xây Kỳ quan)',
  mekong_orchard: 'Miệt vườn Sông nước (Nâng cấp -20%, cộng hưởng +20%/tỉnh, mưa bão không giảm tiền)'
};

export function buildYearCalendar() {
  const cal = JSON.parse(fs.readFileSync(path.join(ROOT, 'public/assets/weather_calendar.json'), 'utf8'));
  return {
    rules: CALENDAR_RULES,
    conditions: Object.fromEntries(Object.entries(cal.conditions).map(([k, c]) => [k, { label: c.label, icon: c.icon }])),
    zones: cal.zones,
    typhoon: { landfall: cal.typhoon.landfall },
    festivals: cal.festivals.map(({ id, title, nodeId, months, when }) => ({ id, title, ...(nodeId ? { nodeId } : {}), months, when }))
  };
}

/** Áp lịch năm vào meta của đồ thị (dùng cả trong generate_board_graph.mjs). */
export function applyYearCalendar(meta) {
  meta.calendarSeasons = CALENDAR_SEASONS;
  Object.assign(meta.traits, TRAIT_LABELS);
  for (const old of ['weatherCycleRounds', 'coastalSunMultiplier', 'coastalStormMultiplier']) delete meta.economy[old];
  meta.yearCalendar = buildYearCalendar();
  return meta;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const graph = JSON.parse(fs.readFileSync(GRAPH_PATH, 'utf8'));
  applyYearCalendar(graph.meta);
  fs.writeFileSync(GRAPH_PATH, JSON.stringify(graph, null, 2) + '\n', 'utf8');
  console.log(`[build_year_calendar] ${graph.meta.yearCalendar.festivals.length} lễ hội, ${Object.keys(graph.meta.yearCalendar.zones).length} vùng khí hậu.`);
}
