# Prompt Giao Việc Cho Neon — Phiên Tiếp Theo (Bản 2: Sửa Một Lượt + Chuyển Thư Mục, Đổi Tên Công Khai)

> Thầy Linh sao chép **nguyên khối trong khung dưới** và gửi cho Neon (Antigravity). Soạn 2026-12-17, bản 2 thay bản 1 cùng ngày.
> Thầy đã duyệt (17/12/2026): đổi tên thư mục dự án, repo GitHub và tên miền sang "Việt Nam Du Ký AR".

```text
Neon, phiên này có 4 PHẦN, làm đúng thứ tự A → B → C → D. Giai đoạn KN-AR.
Tên đã chốt: "Việt Nam Du Ký" (web) / "Việt Nam Du Ký AR" (bản in + AR).
Tên dự án: "Việt Nam Du Ký AR – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam".
Khẩu hiệu: "Mỗi ô một trang sử, mỗi tỉnh một trang địa".
Thầy đã duyệt: đổi tên thư mục dự án, repo GitHub, tên miền (RV-033).

ĐỌC TRƯỚC: CLAUDE.md, AGENTS.md; docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md (mục 9);
docs/khoi-nghiep/2026-12-17-bao-cao-viet-nam-du-ky-ar-dinh-huong.md;
docs/khoi-nghiep/ke-hoach-doi-ten-thu-muc-repo-ten-mien.md;
docs/review-va-phan-bien/2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md;
sổ cái docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md mục RV-020 → RV-033.
Xong mục RV nào, điền ngay khối Phan-hoi-cua-Neon của mục đó.

═══ PHẦN A — SỬA NỘI DUNG MỘT LƯỢT (làm trong thư mục hiện tại "Monopoly Việt") ═══
A1. RV-029: tạo data/brand.json (name "Việt Nam Du Ký", arName "Việt Nam Du Ký AR", fullProjectName, tagline,
    currencyName "Xu Đông Sơn"). index.html, manifest.json (sinh bằng script), thông điệp server, biểu tượng giữa bàn
    đọc tên từ tệp này. Sinh lại 5 tờ tiền (bỏ "MONOPOLY", "VNĐ", "đồng"), xoá money_temp/. Sửa "ROKR" trong
    landmarks_lore.json. Chuyển tệp cũ không dùng (data_full*.json, data/board.json, data/cards.json, src/GameEngine.js,
    public/client.js, public/Render3D.js nếu không còn nạp) vào archive/ ngoài bản build. package.json name → "viet-nam-du-ky-ar".
A2. RV-020: gỡ "Monopoly", "Cờ Tỷ Phú" khỏi mọi chuỗi người dùng thấy; boardMode → VN34_56_TABLETOP_DIORAMA.
A3. RV-021: tên hiển thị "Cơ Hội" → "Thẻ Hành Trình", "Khí Vận" → "Thẻ Lễ Hội"; GIỮ NGUYÊN khoá JSON;
    thay biểu tượng "?"/"♦" bằng biểu tượng riêng (ba lô / đèn lồng).
A4. RV-022: "Nhà Tù Côn Đảo" → "Bến Phà Chờ Gió", "Vào Tù Côn Đảo" → "Lỡ Chuyến Phà", "Lệnh Đặc Xá" → "Vé Ưu Tiên Qua Phà";
    bỏ mọi chữ "tù", "áp giải", "đặc xá" (cả ch_12, main.js, scene3d.js, GraphGameEngineCore.mjs,
    generate_special_postcards.py); đổi id có migration + test; giữ nguyên cơ chế; Côn Đảo chỉ còn là địa danh.
A5. RV-030: font Be Vietnam Pro (OFL) đặt ở art/fonts/ thay font Windows trong tools/generate_vietnam_relief_map.py;
    sinh lại 2 texture bản đồ. Ranh giới tỉnh: ghi commercialOk:false, KHÔNG tự thay nguồn.
A6. RV-023: data/asset_licenses.json + scripts/audit_licenses.mjs + màn "Ghi công" + THIRD_PARTY_LICENSES.md.
    KHÔNG bịa nguồn: ảnh chưa rõ ghi source "chua-ro", commercialOk:false, liệt kê vào TIEN_TRINH.md.
A7. RV-024: test tự động Hoàng Sa, Trường Sa (nhãn "Q.đ. Hoàng Sa (Việt Nam)", "Q.đ. Trường Sa (Việt Nam)"),
    4 chế độ camera, 1366×768 và 768×1024.
A8. RV-027: gỡ "ROKR", "Monopoly", "Pummel" khỏi README công khai; tạo docs/khoi-nghiep/khai-bao-ai.md.
A9. Nếu còn thời gian: RV-032 phần nền (lược đồ data/learning_objectives.json + test, tab "Học" ở Inspector,
    dữ liệu mẫu 3 tỉnh Lào Cai, Đà Nẵng, An Giang).
Kiểm tra Phần A: npm test 100 % PASS; simulate_economy.mjs đạt Gate-1; audit_glb.mjs PASS;
tìm không phân biệt hoa thường "monopoly|cờ tỷ phú|rokr|cơ hội|khí vận|nhà tù|vào tù|đặc xá|áp giải|vnđ" trong public/
(trừ vendor/), src/, data/, README.md, bản build = 0 chuỗi người dùng thấy; playtest 1366×768 0 lỗi console, chụp ảnh.

═══ PHẦN B — ĐỔI TÊN CÔNG KHAI (RV-033) ═══
B1. Đồng bộ bản sạch sang D:\Dev\monopoly-viet-3d như quy trình cũ, commit, push nhánh main.
B2. Đổi tên repo GitHub: gh repo rename viet-nam-du-ky-ar --repo ArisuTsuberuku/monopoly-viet-3d
    (gh đã cài ở C:\Program Files\GitHub CLI). Nếu gh chưa đăng nhập hoặc bị từ chối: DỪNG B2–B4,
    ghi vào TIEN_TRINH.md để Thầy đổi tên trên github.com, làm tiếp phần C.
B3. Đổi tên thư mục bản sạch: D:\Dev\monopoly-viet-3d → D:\Dev\viet-nam-du-ky-ar; git remote set-url origin
    https://github.com/ArisuTsuberuku/viet-nam-du-ky-ar.git; git fetch để kiểm tra.
    Bản gh-pages: build dist-pages, đẩy nhánh gh-pages của repo mới (thư mục D:\Dev\monopoly-viet-3d-pages hiện không còn;
    tạo D:\Dev\viet-nam-du-ky-ar-pages nếu cần). Kiểm tra https://arisutsuberuku.github.io/viet-nam-du-ky-ar/ 0 lỗi console.
B4. Vercel (npx vercel, nếu đã đăng nhập): thêm tên miền vietnamduky.vercel.app vào dự án motvongvietnam (nếu còn trống),
    đặt motvongvietnam.vercel.app chuyển hướng sang tên mới, kiểm tra Vercel vẫn nhận commit từ repo đã đổi tên.
    Không có quyền → ghi vào TIEN_TRINH.md cho Thầy.
B5. Cập nhật README.md (link Pages, Vercel mới), render.yaml (name), mọi đường dẫn D:\Dev\monopoly-viet-3d trong
    AGENTS.md / TIEN_TRINH.md (phần quy trình đang dùng; lịch sử cũ giữ nguyên).

═══ PHẦN C — CHUẨN BỊ CHUYỂN THƯ MỤC DỰ ÁN (KHÔNG tự đổi tên thư mục đang mở) ═══
Thư mục mới: D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR
(không dấu; hồ sơ đăng ký đã ở thư mục riêng "Dự án HS Startup Viet_Nam_Du_Ky_AR", KHÔNG gộp vào repo).
C1. Sửa sẵn đường dẫn tuyệt đối "…\Monopoly Việt" → "…\Viet_Nam_Du_Ky_AR" trong AGENTS.md, .agents/rules/system-rules.md,
    CLAUDE.md (nếu có), các script trong tools/ và scripts/ (tìm cả "Monopoly Việt" trong đường dẫn). Không sửa nội dung
    lịch sử trong docs/bao-cao/.
C2. tools/vault_map.json: chỉ đổi project_label thành "Việt Nam Du Ký AR (bàn cờ in + AR)". GIỮ NGUYÊN subdir
    "30-projects/20-Monopoly-Viet-3D" và mọi tên ghi chú "Monopoly-Viet-…" (đổi sẽ gãy wikilink Obsidian).
C3. Viết tools/doi_ten_thu_muc_du_an.ps1 cho Thầy chạy SAU khi đóng Antigravity:
    - Dùng -LiteralPath ở mọi lệnh (đường dẫn có "&" và dấu tiếng Việt).
    - Kiểm tra: thư mục đích chưa tồn tại; không có tiến trình node.exe/Antigravity đang giữ tệp trong thư mục;
      nhắc tạm dừng OneDrive.
    - Rename-Item "Monopoly Việt" → "Viet_Nam_Du_Ky_AR".
    - Kiểm tra node_modules (hiện là reparse point; CLAUDE.md nói junction sang D:\Dev_Cache\monopoly-viet\node_modules
      nhưng đường dẫn đó hiện KHÔNG tồn tại): nếu npm test lỗi do thiếu thư viện → npm install --include=dev.
    - Chạy npm test, python tools/sync_vault.py --check; in kết quả PASS/FAIL rõ ràng.
    - In hướng dẫn cuối: mở lại Antigravity ở thư mục mới; trong dự án Claude cấp lại quyền thư mục mới.
C4. Chạy thử script với tham số -DryRun để chứng minh các kiểm tra chạy đúng, KHÔNG đổi tên thật.

═══ PHẦN D — KẾT THÚC PHIÊN (Gate 5) ═══
D1. Cập nhật TIEN_TRINH.md; viết docs/bao-cao/<ngày>-dot-sua-ban-quyen-va-doi-ten-viet-nam-du-ky.md
    (bảng: mã RV, đã làm, bằng chứng lệnh/số đo, còn lại); thêm vào tools/vault_map.json;
    python tools/sync_vault.py rồi python tools/sync_vault.py --check.
D2. Cuối báo cáo ghi "VIỆC CỦA THẦY": (1) đóng Antigravity, chạy tools/doi_ten_thu_muc_du_an.ps1;
    (2) mở lại Antigravity ở thư mục Viet_Nam_Du_Ky_AR; (3) cấp lại quyền thư mục mới cho Claude;
    (4) các việc B2/B4 nếu bị dừng; (5) nguồn ranh giới tỉnh, ảnh chưa rõ nguồn.

KHÔNG LÀM: tích hợp AR (RV-025, RV-026, RV-031 phiên sau); chế độ lớp học (RV-028); đổi luật chơi/kinh tế/khoá JSON;
đổi tên ghi chú hay thư mục Obsidian; đưa dữ liệu cá nhân học sinh vào repo; tự thay nguồn ranh giới tỉnh;
tự đổi tên thư mục "Monopoly Việt" khi đang mở nó.
```
