# Prompt Giao Việc Cho Neon — Phiên Tiếp Theo (Đợt Sửa Một Lượt "Việt Nam Du Ký AR")

> Thầy Linh sao chép **nguyên khối trong khung dưới** và gửi cho Neon (Antigravity). Soạn ngày 2026-12-17.

```text
Neon, phiên này làm MỘT ĐỢT SỬA TẬP TRUNG cho dự án khởi nghiệp, giai đoạn KN-AR.
Tên thương hiệu đã chốt: "Việt Nam Du Ký" (bản web) / "Việt Nam Du Ký AR" (bản có bàn in).
Tên dự án đầy đủ: "Việt Nam Du Ký AR – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam".
Khẩu hiệu: "Mỗi ô một trang sử, mỗi tỉnh một trang địa".

BƯỚC 0 — ĐỌC TRƯỚC KHI SỬA
1. CLAUDE.md, AGENTS.md (quy tắc, Gate, quy chuẩn).
2. docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md (đặc tả KN-AR, mục 9 bổ sung).
3. docs/khoi-nghiep/2026-12-17-bao-cao-viet-nam-du-ky-ar-dinh-huong.md (định hướng web + AR song song).
4. docs/review-va-phan-bien/2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md (bằng chứng, bảng B1–B15).
5. docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md, các mục RV-020 → RV-032.

BƯỚC 1 — SỬA THEO THỨ TỰ (một lượt, xong mục nào điền ngay khối Phan-hoi-cua-Neon của mục đó)
1. RV-029 trước tiên: tạo data/brand.json (name "Việt Nam Du Ký", arName "Việt Nam Du Ký AR",
   fullProjectName, tagline, currencyName "Xu Đông Sơn"). Mọi chuỗi thương hiệu trong index.html,
   manifest.json (sinh bằng script), thông điệp server, biểu tượng giữa bàn đọc từ tệp này.
   Sinh lại 5 tờ tiền (bỏ "MONOPOLY", "VNĐ", "đồng"), xoá money_temp/, sửa "ROKR" trong landmarks_lore.json,
   chuyển tệp cũ không dùng (data_full*.json, data/board.json, data/cards.json, src/GameEngine.js,
   public/client.js, public/Render3D.js nếu không còn nạp) vào archive/ ngoài bản build.
2. RV-020: gỡ "Monopoly", "Cờ Tỷ Phú" khỏi mọi chuỗi người dùng thấy; boardMode → VN34_56_TABLETOP_DIORAMA.
3. RV-021: đổi tên hiển thị "Cơ Hội" → "Thẻ Hành Trình", "Khí Vận" → "Thẻ Lễ Hội"; GIỮ NGUYÊN khoá JSON
   (chance, community/chest, type); thay biểu tượng "?"/"♦" bằng biểu tượng riêng (ba lô / đèn lồng).
4. RV-022: ô "Nhà Tù Côn Đảo" → "Bến Phà Chờ Gió", "Vào Tù Côn Đảo" → "Lỡ Chuyến Phà",
   "Lệnh Đặc Xá" → "Vé Ưu Tiên Qua Phà"; bỏ mọi chữ "tù", "áp giải", "đặc xá" (gồm ch_12, main.js,
   scene3d.js, GraphGameEngineCore.mjs, generate_special_postcards.py); đổi id có migration + test;
   Côn Đảo chỉ còn là địa danh tôn vinh lịch sử. Giữ nguyên cơ chế.
5. RV-030: nạp font Be Vietnam Pro (OFL) từ art/fonts/ thay font Windows trong
   tools/generate_vietnam_relief_map.py; sinh lại 2 texture bản đồ. Dữ liệu ranh giới
   (data/vn_provinces_34_simplified.json) ghi commercialOk:false trong asset_licenses.json —
   KHÔNG tự thay nguồn khi Thầy chưa chọn hướng (xin phép tác giả hay đổi sang OpenStreetMap).
6. RV-023: tạo data/asset_licenses.json + scripts/audit_licenses.mjs + màn "Ghi công" +
   THIRD_PARTY_LICENSES.md. KHÔNG bịa nguồn ảnh: ảnh chưa rõ nguồn ghi source "chua-ro",
   commercialOk:false và liệt kê vào TIEN_TRINH.md cho học sinh xác minh.
7. RV-024: kiểm tra + test tự động Hoàng Sa, Trường Sa (nhãn "Q.đ. Hoàng Sa (Việt Nam)",
   "Q.đ. Trường Sa (Việt Nam)") ở 4 chế độ camera, 1366×768 và 768×1024.
8. RV-027: gỡ "ROKR", "Monopoly", "Pummel" khỏi README công khai; tạo docs/khoi-nghiep/khai-bao-ai.md.
9. Nếu còn thời gian: RV-032 phần nền (lược đồ data/learning_objectives.json + test,
   tab "Học" ở Inspector với dữ liệu mẫu 3 tỉnh Lào Cai, Đà Nẵng, An Giang). Nội dung thật do học sinh viết.

KHÔNG LÀM TRONG PHIÊN NÀY
- Không tích hợp AR vào client chính (RV-025, RV-026, RV-031 là phiên sau, bắt đầu bằng spike).
- Không làm chế độ lớp học (RV-028).
- Không đổi luật chơi, kinh tế, khoá JSON engine. Không đổi tên thư mục repo, CLAUDE.md, AGENTS.md.
- Không đổi tên repo GitHub, thư mục D:\Dev\..., ghi chú Obsidian (RV-033 làm sau, khi Thầy duyệt).
- Không đưa dữ liệu cá nhân học sinh vào repo. Không tự thay nguồn ranh giới tỉnh.

KIỂM TRA TRƯỚC KHI BÁO XONG
- npm test 100 % PASS; node scripts/simulate_economy.mjs đạt Gate-1; node scripts/audit_glb.mjs PASS.
- Tìm không phân biệt hoa thường "monopoly|cờ tỷ phú|rokr|cơ hội|khí vận|nhà tù|vào tù|đặc xá|áp giải|vnđ"
  trong public/ (trừ vendor/), src/, data/, README.md và bản build mới = 0 chuỗi người dùng thấy.
- Tìm "Việt Nam Du Ký" trong mã nguồn chỉ ra data/brand.json (không tính bản build).
- node scripts/audit_licenses.mjs chạy được và in danh sách mục commercialOk:false.
- Playtest trình duyệt 1366×768: 0 lỗi console; ảnh chụp tab trình duyệt, màn chào, bàn 3D có biểu tượng thẻ mới,
  tờ tiền mới, Hoàng Sa – Trường Sa.
- Build lại dist-pages/ và bản Vercel. Nếu có quyền, thêm tên miền theo tên mới (ví dụ vietnamduky.vercel.app)
  và chuyển hướng motvongvietnam.vercel.app; nếu không có quyền, ghi việc này vào TIEN_TRINH.md cho Thầy.

KẾT THÚC PHIÊN (Gate 5)
- Cập nhật TIEN_TRINH.md, viết báo cáo docs/bao-cao/<ngày>-dot-sua-ban-quyen-viet-nam-du-ky.md
  (bảng: mã RV, đã làm, bằng chứng số đo/lệnh, còn lại), thêm báo cáo vào tools/vault_map.json,
  chạy python tools/sync_vault.py rồi python tools/sync_vault.py --check.
- Cuối báo cáo liệt kê rõ việc cần Thầy/học sinh quyết hoặc làm (nguồn ranh giới, ảnh chưa rõ nguồn,
  tên miền, biểu tượng thẻ).
```
