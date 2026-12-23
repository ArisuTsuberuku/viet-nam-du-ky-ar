/** Gom ghi công bắt buộc cho mọi mô hình xuất hiện trên bản in, chặn mô hình không được dùng thương mại. */
import { readJson } from './svg.mjs';

export function collectCredits() {
  const board = readJson('data/board_graph.json');
  const byKey = new Map(readJson('data/asset_licenses.json').assets.filter((a) => a.file.endsWith('.glb')).map((a) => [a.file.split('/').pop().replace('.glb', ''), a]));
  const keys = board.nodes.flatMap((x) => (x.type === 'province' ? x.stages.map((s) => s.modelKey) : [x.id]));
  const found = new Map();
  for (const key of keys) {
    const a = byKey.get(key);
    if (!a) throw new Error(`Mô hình ${key} chưa có dòng giấy phép trong data/asset_licenses.json`);
    if (a.commercialOk !== true) throw new Error(`Mô hình ${key} không được phép dùng thương mại (${a.license}), không thể đưa lên bản in`);
    for (const m of a.attribution.matchAll(/"([^"]+)" by ([^(]+?) \((https:[^)]+)\)/g)) found.set(m[3], { title: m[1], author: m[2], url: m[3] });
  }
  const list = [...found.values()].sort((a, b) => a.title.localeCompare(b.title));
  return {
    list,
    text: `Ranh giới tỉnh: © OpenStreetMap contributors, giấy phép ODbL 1.0. Đường bờ biển, sông: Natural Earth (phạm vi công cộng). Độ cao, độ sâu: Terrain Tiles của Mapzen trên AWS (SRTM, GMTED2010, ETOPO1). Phông chữ: Be Vietnam Pro (SIL OFL 1.1). Mô hình do nhóm dự án dựng; một số chi tiết lấy từ Sketchfab theo giấy phép CC BY 4.0, đã chỉnh sửa: ${list.map((c) => `“${c.title}” của ${c.author}`).join('; ')}. Bản đồ mang tính minh họa cho trò chơi, không dùng thay bản đồ hành chính.`
  };
}
