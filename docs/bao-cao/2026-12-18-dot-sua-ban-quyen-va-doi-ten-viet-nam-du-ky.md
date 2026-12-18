# Báo Cáo Đợt Sửa Bản Quyền, Thương Hiệu, Chủ Quyền & Đổi Tên Việt Nam Du Ký AR (`2026-12-18`)

> **Dự án:** **Việt Nam Du Ký AR** – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam.
> **Khẩu hiệu:** *"Mỗi ô một trang sử, mỗi tỉnh một trang địa."*
> **Giai đoạn:** `KN-AR` (Phần A → B → C → D) · **Máy thực hiện:** `MSI`
> **Repo công khai mới:** `https://github.com/ArisuTsuberuku/viet-nam-du-ky-ar` · **GitHub Pages:** `https://arisutsuberuku.github.io/viet-nam-du-ky-ar/`

---

## 1. Bảng Tổng Hợp Các Mục `RV` Trong Đợt Sửa (`RV-020` → `RV-033`)

| Mã RV | Đã làm | Bằng chứng lệnh / số đo thực tế | Còn lại / Bàn giao |
|---|---|---|---|
| **RV-020** | Gỡ toàn bộ `"Monopoly"`, `"Cờ Tỷ Phú"` khỏi mọi chuỗi người dùng thấy (`index.html`, `main.js`, `src/server/index.mjs`, `README.md`), nạp tên từ `data/brand.json`; đổi `meta.boardMode` → `"VN34_56_TABLETOP_DIORAMA"`. | `npm test` `98/98 PASS` (`tests/kn_ar_gates.test.mjs` subtest 1 PASS); quét `dist-pages` = `0` chuỗi cấm người dùng thấy; Playtest QA `localhost:3001` & live GitHub Pages hiện `"Việt Nam Du Ký"`. | Đã xong phần Web & build tĩnh. |
| **RV-021** | Đổi hiển thị `"Cơ Hội"` → `"Thẻ Hành Trình"`, `"Khí Vận"` → `"Thẻ Lễ Hội"` (giữ nguyên khoá JSON `chance`, `community`); thay `?`/`♦` bằng ba lô (`backpack`) và đèn lồng (`lantern`) trên chồng thẻ 3D & ô; dời 6 tile cũ sang `archive/public/assets/tiles/`, khớp `card_manifest.json` 56 ô. | `tests/kn_ar_gates.test.mjs` subtest 1 PASS; ảnh Browser QA `1366×768` (`step_23_shot_1_qa_1366_overview.png`) thấy chồng bài 3D `"HÀNH TRÌNH"` / `"LỄ HỘI"` và `0` từ cũ. | Khi xuất bộ thẻ in mới ở `RV-026`, cần cập nhật nhãn tương ứng trên Canva `DAHd9EkS1Ck`. |
| **RV-022** | Đổi `nha_tu_con_dao` → `ben_pha_cho_gio` (`"Bến Phà Chờ Gió"`), `vao_tu` → `lo_chuyen_pha` (`"Lỡ Chuyến Phà"`), `get_out_of_jail_free` → `"Vé Ưu Tiên Qua Phà"`; gỡ `"tù"`, `"áp giải"`, `"đặc xá"` ở `ch_01`, `ch_12`, `main.js`, `scene3d.js`, `GraphGameEngineCore.mjs`, `generate_special_postcards.py`, `build_tabletop_board_56.py`; thêm `migrateNodeId()` & migration `importSnapshot()`; giữ nguyên địa danh Côn Đảo trong `data/landmarks_lore.json`. | `tests/kn_ar_gates.test.mjs` subtest 2 PASS (`migrateNodeId` + `importSnapshot` + `Côn Đảo`); `node scripts/simulate_economy.mjs` `4/4 Gate-1 PASS` (`56,26` bước/vòng, lệch ghế `1,44%` — cơ chế giữ nguyên). | Đã xong. |
| **RV-023** | Tạo `data/asset_licenses.json`, `scripts/audit_licenses.mjs`, `THIRD_PARTY_LICENSES.md` và modal `📜 Ghi công & Giấy phép`. Ghi trung thực mọi tài nguyên chưa rõ nguồn là `source: "chua-ro"`, `commercialOk: false` (không bịa nguồn). | `node scripts/audit_licenses.mjs --allow-pending` PASS (`122/122` phủ 100%, gồm `21` `commercialOk: true` và `101` `commercialOk: false`); không cờ trả mã thoát `1` đúng kỳ vọng (`card: 51, photo: 42, texture: 2, vector: 1, data: 1, model: 4`). | Học sinh tự chụp / tìm nguồn CC rõ phép thay thế `101` mục `commercialOk: false` (Mục 3). |
| **RV-024** | Bắt buộc node `HOANG_SA_ISLANDS`, `TRUONG_SA_ISLANDS` trong `scripts/audit_glb.mjs`; giữ nhãn `"Q.đ. Hoàng Sa (Việt Nam)"`, `"Q.đ. Trường Sa (Việt Nam)"` trên texture, nhãn 3D và thêm widget `#sovereignty-inset` (`🇻🇳 Biển Đông · Chủ quyền`) tự bật khi mất nhãn 3D / ở góc cận cảnh. | `node scripts/audit_glb.mjs` `12/12 PASS`; `kn_ar_gates.test.mjs` subtest 3 PASS; Browser QA 4 chế độ camera (`overview`, `topdown`, `cinematic`, `pov`) × `1366×768` & `768×1024`: `8/8` đều hiển thị `HS` và `TS` (`3D`, `Inset`, hoặc `3D+Inset`, `0 OFF`). | Phần thể hiện trên bản in A1/A3 gắn với `RV-026` ở phiên AR tiếp theo. |
| **RV-027** | Gỡ toàn bộ `"ROKR"`, `"Monopoly"`, `"Pummel"` khỏi `README.md`; tạo `docs/khoi-nghiep/khai-bao-ai.md` và liên kết từ `docs/06-...md` & `README.md`. | `tests/kn_ar_gates.test.mjs` subtest 1 PASS (`0` chuỗi cấm trong `README.md`). | Học sinh điền phần tự thực hiện vào bảng trong `khai-bao-ai.md`. |
| **RV-029** | Tạo `data/brand.json` + `tools/generate_brand_manifest.mjs`; tạo `tools/generate_money_cards.py` sinh lại 5 tờ tiền `"Xu Đông Sơn"` (`public/assets/money/money_*.webp`), xoá `money_temp/`; bỏ `"ROKR"` trong `data/landmarks_lore.json`; dời tệp cũ (`data_full*.json`, `board.json`, `cards.json`, `GameEngine.js`, `client.js`, `Render3D.js`, 6 ảnh tile cũ) sang `archive/`; đổi `package.json` `name` → `"viet-nam-du-ky-ar"`. | `tests/kn_ar_gates.test.mjs` subtest 1 PASS (`brand.json` là nguồn tên thương hiệu UI duy nhất, `0` chuỗi `"MONOPOLY"`/`"VNĐ"` trong build `dist-pages`). | Đã xong. |
| **RV-030** | Đặt `Be Vietnam Pro` (`OFL.txt` + 7 `.ttf`) vào `art/fonts/`; sửa `tools/generate_vietnam_relief_map.py` nạp font từ `art/fonts/` (bỏ font Windows); sinh lại `vietnam_relief_2048.webp` (`292,0 KB`) và `vietnam_relief_bump_1024.webp` (`33,5 KB`). Giữ nguyên `data/vn_provinces_34_simplified.json` và ghi `commercialOk: false`. | `tests/kn_ar_gates.test.mjs` subtest 4 PASS; kiểm tra trực quan `vietnam_relief_2048.webp` xác nhận dấu tiếng Việt sắc nét, đủ 2 quần đảo. | Thầy chọn hướng xin phép tác giả `Free-GIS-Data` hoặc chuyển sang OSM ODbL. |
| **RV-032** *(nền)* | Tạo lược đồ `data/learning_objectives.json` (TT 17/2025/TT-BGDĐT) + dữ liệu mẫu 3 tỉnh (`lao_cai`, `da_nang`, `an_giang`) + 2 quần đảo (`hoang_sa`, `truong_sa`); bổ sung tab `📚 Học` + câu hỏi nhanh trong Inspector. | `tests/kn_ar_gates.test.mjs` subtest 5 PASS; Browser QA `📚 Đà Nẵng QA` hiển thị `TT 17/2025`, `Q.đ. Hoàng Sa (Việt Nam)` và phản hồi đúng đáp án `B. Thành phố Đà Nẵng`. | Học sinh + GV Sử–Địa hoàn thiện nội dung 31 tỉnh còn lại & câu hỏi gắn thẻ bài. |
| **RV-033** | Sync & push `main` (`9d1d50c`), `gh repo rename` → `ArisuTsuberuku/viet-nam-du-ky-ar`, đổi thư mục sạch → `D:\Dev\viet-nam-du-ky-ar`, deploy `gh-pages` (`6588456`), cập nhật `README.md`, `render.yaml`, `tools/sync_github_repo.mjs`, cập nhật sẵn đường dẫn `Viet_Nam_Du_Ky_AR` trong cấu hình/script, giữ nguyên Obsidian `subdir`/tên note trong `vault_map.json`, viết `tools/doi_ten_thu_muc_du_an.ps1` (`-DryRun`). | Trang live `https://arisutsuberuku.github.io/viet-nam-du-ky-ar/` trạng thái `built`, kiểm thử trình duyệt `0` console error / `0` HTTP `>= 400`; `tools/doi_ten_thu_muc_du_an.ps1 -DryRun` PASS toàn bộ kiểm tra. | B4 Vercel (`MSI` đang `Logged out`) & Thầy chạy script đổi tên thư mục sau khi đóng Antigravity. |

*(Lưu ý: `RV-025`, `RV-026`, `RV-031` về AR/in ấn và `RV-028` chế độ lớp học sau `20/02` giữ nguyên trạng thái `MO`, chưa triển khai trong đợt này theo đúng chỉ đạo.)*

---

## 2. Hai Yêu Cầu Bổ Sung Trong Phiên

1. **Tách khoảng cách các khối tỉnh 3D khi nâng lên (`public/app/scene3d.js`):**
   - Triển khai `_computeLiftedProvinceLayout()`, `getLiftedProvinceSpreadStats()`, `previewOwnedProvincesForQa()`, kết hợp cột trụ xiên (`pillarMesh`) nối chính xác từ nền bàn đồ gốc tới vị trí tỉnh nổi và giảm hệ số phóng to (`scaleBoost = 0.02 + 0.015 * stage`).
   - Kiểm chứng định lượng trên 34 tỉnh (`🧩 Tách tỉnh QA`, viewport `1366×768`): khoảng cách tâm tối thiểu tăng từ **`1.02` → `1.99`** (dịch chuyển tối đa **`<= 4.15`** đơn vị scene), giúp quan sát các tỉnh liền kề ở đồng bằng không còn đè lấp nhau.
2. **Nghiên cứu Nano Banana cho sa bàn, texture tỉnh & địa hình sông núi Blender ([`docs/07-nghien-cuu-nano-banana-sa-ban-va-dia-hinh-blender.md`](../07-nghien-cuu-nano-banana-sa-ban-va-dia-hinh-blender.md)):**
   - Tạo và kiểm tra trực quan 4 ảnh mẫu lưu tại `art/references/nano_banana_diorama/`:
     - `01_diorama_concept_vietnam_s.jpg` (`673 KB`): phác thảo tổng thể sa bàn 3D.
     - `02_tex_lao_cai_mountain_pad.jpg` (`878 KB`): texture địa hình đồi núi phía Bắc chừa nền phẳng đặt công trình 3 cấp.
     - `03_tex_da_nang_coastal_pad.jpg` (`768 KB`): texture ven biển – sông Hàn Miền Trung có bệ phẳng cho địa danh.
     - `04_tex_an_giang_delta_pad.jpg` (`846 KB`): texture sông nước Cửu Long chừa vùng phẳng đặt công trình & landmark đặc trưng.

---

## 3. Tài Nguyên Đang Chờ Xác Minh Nguồn Gốc (`commercialOk: false` — `101 / 122`)

Theo đúng nguyên tắc trung thực của `RV-023`, toàn bộ `101` tệp chưa có giấy phép thương mại rõ ràng trong [`data/asset_licenses.json`](../../data/asset_licenses.json) được giữ trạng thái `commercialOk: false`:

- **`51` thẻ bưu thiếp (`public/assets/cards/*.webp`):** ghi `source: "chua-ro"` (gồm bộ thẻ xuất từ thiết kế Canva `DAHd9EkS1Ck` và các thẻ bổ sung — cần kiểm tra lại bản quyền từng ảnh thành phần trong Canva / thay ảnh có giấy phép rõ).
- **`42` ảnh nền ô (`public/assets/tiles/*.webp`):** ghi `source: "chua-ro"` (ảnh tham khảo trước đó, cần thay bằng ảnh tự chụp hoặc ảnh CC0/CC-BY).
- **`1` tệp ranh giới GIS (`data/vn_provinces_34_simplified.json`):** nguồn `https://github.com/nguyenduy1133/Free-GIS-Data` chưa có tệp `LICENSE` SPDX; không tự ý thay nguồn để chờ Thầy chọn phương án.
- **`7` tệp phái sinh trực tiếp từ ranh giới GIS trên (`phai-sinh`):** `public/assets/vietnam_relief_2048.webp`, `public/assets/vietnam_relief_bump_1024.webp`, `public/proto/s_map_prototype.svg`, và 4 mô hình sa bàn/bàn `.glb` (`board_rokr_48.glb`, `board_tabletop_56.glb`, `board_terrain_s.glb`, `vietnam_provinces_34.glb`).

---

## 4. Tổng Hợp Kết Quả Kiểm Định Toàn Phiên

- **Bộ test tự động (`npm test`):** **`98 / 98 PASS`**, `5 / 5` suites PASS (`gd2_graph_engine`, `gd2_room_socket`, `gd4_ws_multiplayer`, `vercel_online_api`, `kn_ar_gates`), `0` failed, `0` skipped. *(Đã khắc phục flake `LAND_RESOLVE` trong `tests/vercel_online_api.test.mjs` bằng helper `finishPlayerTurn`.)*
- **Mô phỏng kinh tế (`node scripts/simulate_economy.mjs`):** **`4 / 4 Gate-1 PASS`** (`56,26` bước/vòng, `23,73` vòng/ván, `29,83 / 34` tỉnh, chênh lệch 4 ghế `1,44%`).
- **Kiểm toán 3D (`node scripts/audit_glb.mjs`):** **`12 / 12 PASS`** (đã bắt buộc `HOANG_SA_ISLANDS` & `TRUONG_SA_ISLANDS`).
- **Kiểm toán giấy phép (`node scripts/audit_licenses.mjs --allow-pending`):** phủ **`122 / 122`** tài nguyên (`21` đạt thương mại, `101` chờ xác minh).
- **Đóng gói tĩnh & quét chuỗi cấm (`node tools/build_gh_pages.mjs --out dist-pages`):** **`147` tệp / `8,97 MB`**, **`0`** chuỗi cấm người dùng thấy ngoài `vendor/` và các định danh JS kỹ thuật hợp lệ.
- **Kiểm thử trình duyệt QA (`http://localhost:3001/?mode=local&qa=1`):** `0` ConsoleErrors trên HUD, `0` HTTP `>= 400`, cả 4 chế độ camera (`overview`, `topdown`, `cinematic`, `pov`) × 2 kích thước (`1366×768` & `768×1024`) đều hiển thị Hoàng Sa / Trường Sa (`0 OFF`), HUD `.hud-top` tự xuống 2 dòng gọn trên `768×1024` không tràn nút `🔊 / ⛶ / ⚙️`.
- **Kiểm thử bản live GitHub Pages (`https://arisutsuberuku.github.io/viet-nam-du-ky-ar/`):** trang tải hoàn chỉnh `"Việt Nam Du Ký"`, `0` ConsoleErrors HUD, `0` HTTP `>= 400`.

---

## VIỆC CỦA THẦY

1. **Chạy script đổi tên thư mục dự án (SAU khi đóng Antigravity):**
   - Đóng hoàn toàn **Antigravity**, VS Code / các tiến trình Node; bấm khay hệ thống **tạm dừng đồng bộ OneDrive** (2 giờ).
   - Mở PowerShell ngoài thư mục (ví dụ `D:\`) và chạy:
     ```powershell
     powershell -ExecutionPolicy Bypass -File "D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Monopoly Việt\tools\doi_ten_thu_muc_du_an.ps1"
     ```
   - Script sẽ tự đổi `Monopoly Việt` → `Viet_Nam_Du_Ky_AR`, kiểm tra `node_modules`, chạy lại `npm test` và `python tools/sync_vault.py --check`, rồi bật lại đồng bộ OneDrive.
2. **Mở lại Antigravity ở thư mục mới:**
   - Mở thư mục `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR` (toàn bộ `AGENTS.md`, `CLAUDE.md`, `.agents/rules/system-rules.md` đã được cập nhật sẵn sang tên mới).
3. **Cấp lại quyền thư mục cho Claude (Cowork / Claude Code):**
   - Trong project của Claude, cấp lại quyền truy cập cho thư mục mới `...\Viet_Nam_Du_Ky_AR` (riêng Obsidian Vault và thư mục hồ sơ `Dự án HS Startup Viet_Nam_Du_Ky_AR` không đổi tên).
4. **Hoàn tất B4 trên Vercel (do máy `MSI` đang `Logged out`) & Canva `DAHd9EkS1Ck`:**
   - Trên Vercel Dashboard dự án `motvongvietnam`: thêm tên miền `vietnamduky.vercel.app`, cấu hình chuyển hướng `motvongvietnam.vercel.app` → `vietnamduky.vercel.app`, và kiểm tra kết nối Git Integration trỏ đúng về `ArisuTsuberuku/viet-nam-du-ky-ar`.
   - Khi xuất bản in bộ thẻ từ Canva `DAHd9EkS1Ck`, cập nhật lại tiêu đề `"Cơ Hội / Khí Vận"` thành `"Thẻ Hành Trình / Thẻ Lễ Hội"`.
5. **Chốt nguồn ranh giới 34 tỉnh & thay thế 101 tài nguyên chưa rõ nguồn (`RV-030` & `RV-023`):**
   - Quyết định hướng pháp lý cho `data/vn_provinces_34_simplified.json`: liên hệ xin phép tác giả `Free-GIS-Data` bằng văn bản hay chuyển sang sinh lại ranh giới từ `OpenStreetMap` (ODbL).
   - Giao nhóm học sinh tự chụp ảnh địa danh hoặc chọn ảnh có giấy phép CC0/CC-BY rõ ràng thay cho `101` mục đang ghi `commercialOk: false` trong `data/asset_licenses.json` trước khi thương mại hóa.
