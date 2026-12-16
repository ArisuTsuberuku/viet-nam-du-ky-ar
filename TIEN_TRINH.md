# Nhật Ký Tiến Trình — Monopoly Việt 3D (Sa Bàn Đa Nhánh Chữ S)

> **File nguồn sự thật về tiến độ dự án.** Mọi Agent sau mỗi phiên làm việc phải cập nhật bảng dưới đây và chạy `python tools/sync_vault.py` để đồng bộ sang Obsidian Vault (`30-projects/20-Monopoly-Viet-3D/`).

---

## 1. Các Quyết Định Thiết Kế Đã Chốt Với Thầy Vũ Hoàng Linh

| Ngày chốt | Hạng mục | Quyết định chính thức |
|---|---|---|
| **14/12/2026** | **Repo chính & Điểm Cực** | Chốt **`Monopoly Việt`** là repo chính thức (`..\Monopoly` chỉ đọc tham khảo). **4 Điểm Cực Tổ Quốc** tách riêng làm 4 ô đặc biệt độc lập trên sa bàn **54 Node** (34 tỉnh + 4 Điểm Cực + 4 Sân bay + 12 ô chức năng/an toàn). |
| **15/12/2026** | **Tái thiết kế toàn diện `v4.1.1` (Chốt M1–M2, Bàn 56 Ô Tabletop & Quay Chọn Lượt Đầu)** | Chốt `A1–A6` (`docs/05-ke-hoach-tai-thiet-ke-v4.md`): Bàn vuông `15×15` (`56` ô, 4 Playmat, Góc `14` Nhà Tù Côn Đảo 2 khu & Góc `28` Trạm Dừng Nghỉ Cao Tốc, 4 Điểm Cực giữa 4 cạnh `7, 21, 35, 49`), thang `1:1` (`1.500k` **đồng đều 4 ghế**, lương `+200k`, 5 mệnh giá `10k..500k`), cân bằng đi sau bằng **mỗi người quay Trống Đồng chọn thứ tự đi đầu (`openingOrderRoll`) — bỏ thẻ chiến thuật `seatOrderCards`**, qua Khởi Hành mở 1 quyền nâng **`Stage 0 → 1`** (hoặc Skip) & thẻ Cơ Hội nâng **`Stage 1 → 2`**, **7 thẻ đặc biệt** + **40 thẻ văn hóa Việt Nam** (bội `10k`), **102 địa danh** (`data/landmarks_lore.json`), và **3 dải ô chống che chữ xoay đều hướng ra ngoài**. |
| **15/12/2026** | **Chuẩn Hoá VFX, Đồng Bộ Nhịp Chơi Monopoly & Sửa Trống Đồng 6 Giờ (`v3.2.0`)** | Bỏ nền thẻ ảnh cũ khỏi mặt 48 ô 3D ROKR (chỉ giữ thẻ bưu thiếp `.webp` cho UI Inspector/Sổ Thẻ/Lightbox); dời kim chỉ Trống Đồng sang hướng **6 giờ** (`DRUM_SOUTH_POINTER`) & lật chữ số đứng thẳng để không bị `DRUM_KNOB` che; triển khai **`PresentationDirector` FIFO** đồng bộ animation trước UI + bộ hiệu ứng Monopoly (Máy bay 3D, Lật bài 3D, Dòng tiền bay, Số tiền cuộn mượt, `#tx-banner`, nút `⏩ Tua nhanh`). |
| **15/12/2026** | **Bàn 48 Ô Chặng 1 (4 Cực 4 Góc + Ảnh Thật + Quán Tính + UI Thẻ)** | Nâng cấp `board_graph.json v3.1.0`: đặt **4 Điểm Cực Tổ Quốc ở đúng 4 góc**, **Khởi Hành** (có Cổng Chào 3D) ở giữa cạnh Nam đối diện **Trạm Quỹ Lễ Hội** giữa cạnh Bắc; nén WebP 43 thẻ bưu thiếp & 51 ảnh địa danh (`2.34 MB`); vật lý thả bi + bi trôi quán tính; Camera điện ảnh bám sát + nút `👁️ Xem đối thủ` + ghim người chơi + Lightbox Thẻ Bưu Thiếp & Sổ Tài Sản. |
| **14/12/2026** | **Bố cục Bàn cờ (Bản nâng cấp ROKR 48 Ô)** | Chốt phương án nâng cấp **Bàn Vuông ROKR 48 Ô (13×13)** theo mẫu *Fortune Quest (EGM01)* + `RV-019`: 34 tỉnh + 4 Điểm Cực + 4 Sân bay + 6 ô chức năng, trung tâm là Biển Đông + đất liền Đông Dương + 34 mảnh tỉnh **bay nổi lơ lửng khi mua** + vòng xoay **Trống Đồng 14 ô** thay xúc xắc (`passGoSalary: 1750`, `maxRounds: 24`). |
| **14/12/2026** | **Mô hình Đa Agent & Review** | **Antigravity Orchestrator (Gemini 4 Neon High)** giữ vai trò chính viết nội dung, code & đồng bộ Obsidian. Tạo khu vực riêng tại `docs/review-va-phan-bien/` có cú pháp mẫu để các Agent Reviewer / Tester / Phản biện / Hướng dẫn / Dùng thử báo lỗi cho Neon sửa. |
| **14/12/2026** | **Bản gốc tham chiếu** | `data/board.json` và `data/cards.json` là bản gốc tham chiếu; cho phép tái cân bằng giá tiền, thẻ bài và đồ thị phù hợp Sa bàn 48 Node nhưng phải ghi rõ mục Đề xuất thay đổi trong báo cáo để thầy duyệt. |
| **14/12/2026** | **Cơ chế Mở khoá 3D** | Bỏ cơ chế 5 cấp nhà nhựa cũ; chuyển sang **Pop-up Cơ Khí 3 Cấp** lấy cảm hứng từ *ROKR Fortune Quest (EGM01)* — mua tỉnh là bật ngay mô hình Danh thắng 3D (Stage 1), nâng lên Khu du lịch sống (Stage 2) và Kỳ quan Quốc gia khoá độc quyền (Stage 3). |
| **14/12/2026** | **Phong cách Đồ hoạ & Tối ưu** | Dựng bằng **Blender** theo hướng **Smooth Stylized Diorama** (`Bevel + Weighted Normals + Bake Normal/AO/Curvature` + nén `Meshopt` & `KTX2`), nhìn mịn sang trọng không bị low-poly gấp khúc nhưng giữ **60 FPS** trên Web / Điện thoại / Máy tính bảng. |
| **14/12/2026** | **Bàn cờ sống & Nhịp ván** | Tích hợp Ngày/Đêm/Thời tiết & tương tác vật lý quân cờ (*Monopoly Plus & New Monopoly 2024*), Nội tại 6 Vùng miền, Thẻ Hành Trình trước lượt và 3 Điều kiện Thắng Nhanh (15–25 phút/ván). |
| **14/12/2026** | **Kỷ luật Đa Agent** | Áp dụng bộ Markdown Harness (`AGENTS.md`, `CLAUDE.md`, `docs/01..04`) + đồng bộ báo cáo tự động sang Obsidian bằng `tools/sync_vault.py`. |
| **14/12/2026** | **Nền tảng Phát hành & Ghép phòng** | Chốt phát hành **Web-Only hoàn toàn** (Desktop, Mobile, Tablet qua trình duyệt — **không build APK**), hỗ trợ đa người chơi theo **Mã phòng 4 ký tự** + Bot AI chơi thử. |

---

## 2. Bảng Theo Dõi 8 Giai Đoạn Phát Triển (GĐ-0 → GĐ-7)

| Giai đoạn | Tên giai đoạn | Trạng thái | Kết quả / Số liệu kiểm chứng | Báo cáo chi tiết |
|---|---|---|---|---|
| **M1 (`v4.1.1`)** | Chốt Spec `v4.1.1`, `102` mốc địa danh, Đồ thị `56` ô (`1.500k` đều, quay chọn lượt đầu `openingOrderRoll`), Engine + SocketServer + `7` thẻ đặc biệt + `40` thẻ VN | ✅ **Hoàn tất (`v4.1.1` — Đạt 100% Gate M1)** | **`79 / 79` tests PASS** (`375,79 ms`); `state_patch` max-load **`3.467 B`** (`< 4 KB`); `0,0155 ms/op`; 10.000 ván: `55,04` bước/vòng, `23,86` vòng/ván, `29,96/34` tỉnh (`11,03` S1+), chênh lệch 4 người chơi **`1,24%`** (`<= 6,0%`) | [Kế hoạch & Kết quả v4](docs/05-ke-hoach-tai-thiet-ke-v4.md) |
| **M2** | Bàn gỗ Tabletop `56` ô (`15×15`), 4 Playmat có UV, 3 dải chống che chữ hướng ra ngoài, Nhà Tù Côn Đảo song sắt 3D, Lồng Kính & Chip chủ | ✅ **Hoàn tất Chặng M2 (Chờ Thầy duyệt mở M3)** | **`12 / 12` GLB PASS** (`board_tabletop_56.glb`: `16.816 tris`, `634,3 KB`); Trình duyệt `?qa=1` **6/6 góc nhìn đạt** (`0` lỗi console / HTTP `>= 400`); Render Cycles `cad_cad` & Playmat UV kiểm định sạch | [Báo cáo Chặng M2](docs/bao-cao/2026-12-15-chang-m2-ban-co-56-o-tabletop-3-dai-va-nha-tu-con-dao.md) |
| **GĐ-0** | Chuẩn hóa Môi trường, Bộ Markdown Harness & Khu vực Review/Phản biện | ✅ **Hoàn tất (Đã chốt)** | Đã hoàn thiện Harness (`AGENTS.md`, `CLAUDE.md`, `docs/01..04`), khu vực `docs/review-va-phan-bien/` có cú pháp mẫu & đồng bộ Obsidian | [Báo cáo GĐ-0](docs/bao-cao/2026-12-14-khoi-tao-kien-truc-va-harness.md) |
| **GĐ-1** | Đồ thị `board_graph.json v3.1.0` (`48 Node`: 4 Cực tại 4 góc, 34 tỉnh, 4 Sân bay, 6 ô an toàn) & Mô phỏng 10.000 ván | ✅ **Hoàn tất (Đạt Gate-1 bàn ROKR 48 ô)** | 48/48 Node liên thông mạnh; 10.000 ván: `44.77` bước/vòng, `23.03` vòng/ván, `29.34` tỉnh 3D (`99.51%` >= 5 Kỳ Quan S3), lệch 4 ghế chỉ **`0.92%`** | [Báo cáo Chặng 1](docs/bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md) · [Báo cáo ROKR 48 Ô](docs/bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md) |
| **GĐ-2** | Authoritative Graph `GraphGameEngine` (Trống Đồng 14 ô + Đa nhánh) & `SocketServer` | ✅ **Hoàn tất kỹ thuật (Đạt 100% Gate-2)** | **`54/54` tests pass** (`283.34 ms`); payload tối đa **`3.803 bytes`** (`< 4 KB`); độ trễ **`0.0139 ms/action`** (`< 5 ms`) | [Báo cáo GĐ-2](docs/bao-cao/2026-12-14-gd2-graph-engine-va-socket-server.md) |
| **GĐ-3** | Pipeline Blender 5.1.2 (`board_rokr_48`, `vietnam_provinces_34`, `bronze_drum_wheel`, `houses_kit`) | ✅ **Hoàn tất Chặng 1 · Chờ mở Chặng 2 (Full đồ hoạ ảnh thật)** | **`11 / 11` `.glb` PASS** (`board_rokr_48`: `16.008 tris / 580.2 KB`; `vietnam_provinces_34`: `14.668 tris / 432.5 KB`; `bronze_drum_wheel`: `4.392 tris / 98.8 KB`; `houses_kit`: `2.988 tris / 85 KB`) | [Báo cáo Chặng 1](docs/bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md) |
| **GĐ-4** | Server Web + Client Three.js `0.187.0` ROKR 48 Ô (Quán tính bi, Camera bám sát, UI Thẻ Bưu Thiếp) | ✅ **Hoàn tất Chặng 1 & Đạt kiểm thử trình duyệt** | **`54 / 54` tests PASS**; `public/assets` nén WebP `2.34 MB` (`48/48` tile, `42/42` thẻ); Playtest `http://localhost:3001/?v=31`: `0` lỗi console, `0/50` HTTP fail, HUD 1 hàng (`30px`) | [Báo cáo Chặng 1](docs/bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md) |
| **GĐ-5** | Chặng 2 (Skill Blender + Full đồ hoạ Bàn, 4 Nhân vật, Nhà, 4 Cực, 4 Sân Bay) & Chặng 3 (34 Landmark tỉnh) | ⏳ **Chờ Thầy duyệt Chặng 1 để mở Chặng 2** | Mục tiêu: Skill `.agents/skills/blender-monopoly-diorama/SKILL.md` + render Cycles đối chiếu ảnh thật + phóng lớn Landmark trong ô | [Báo cáo Chặng 1](docs/bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md) |
| **GĐ-6** | AI Bot Chiến thuật Nâng cao, Âm thanh Cơ khí – Dân tộc & Hoàn thiện 4 Mức Đồ hoạ | ⏳ Chờ mở | Mục tiêu: `>= 55–60 FPS` ổn định trên Máy tính bảng | — |
| **GĐ-7** | Đóng gói Web PWA (`manifest.json`/Service Worker) & Playtest Đa Người Chơi LAN/Cloud (Không APK) | ⏳ Chờ mở | Mục tiêu: Cài PWA lên iPad/Android & đấu 4 người mượt qua Mã phòng 4 ký tự | — |

---

## 3. Nhật Ký Phiên Làm Việc (Mới nhất ở trên)

### Ngày 15/12/2026 — Phiên Chặng M2 & `v4.1.1`: Quay Chọn Lượt Đầu, Bàn Cờ Tabletop 56 Ô, 4 Playmat UV, 3 Dải Chống Che Chữ & Kiểm Chứng 6 Góc Nhìn
- **Đã thực hiện:**
  1. **Quay Trống Đồng chọn người đi đầu (`v4.1.1`, `generate_board_graph.mjs`, `GraphGameEngine.mjs`, `tests/*`):** Bỏ hoàn toàn `seatOrderCards`; trong `startGame()`, mỗi người quay 1 lần (`openingRolls`) xếp thứ tự đi đầu giảm dần; đồng thời chuẩn hóa hướng xoay `textRotBySide` (`0`, `π`, `+π/2`, `-π/2`) để toàn bộ nhãn 4 cạnh quay ra ngoài đúng chiều đọc.
  2. **Kho ảnh tham chiếu bàn chuẩn (`art/references/board_standard/`):** Lưu 4 ảnh tham chiếu (*Monopoly 2024* Top-Down / Perspective / Front & *ROKR Fortune Quest*) kèm phân tích kích thước tại `DESIGN_NOTES.md`.
  3. **Dựng mô hình Tabletop 56 ô trên Blender `5.1.2` (`scripts/blender/build_tabletop_board_56.py` → `public/models/board_tabletop_56.glb`):**
     - Mặt bàn gỗ sồi `128×128` + viền khảm đồng + **4 tấm Playmat ngoài 4 cạnh (`±34.4`)** có trải UV xoay đúng hướng người chơi.
     - Thân tủ vuông `52.8×52.8` (15 vòm cột mỗi cạnh), lòng biển `38×38`, `56` khay ô (`52` hốc Dải Trong `28%` sát sa bàn + `4` góc vuông `6.4×6.4`), và **Nhà Tù Côn Đảo 2 khu** có khối song sắt 3D `JAIL_CON_DAO_CELL`.
  4. **Nâng cấp Client Three.js (`public/app/scene3d.js`, `main.js`, `index.html`, `art/preset.json`):** Chia rõ 3 dải trên 52 ô cạnh (`28%` Lồng kính ROKR + nhà → `38%` làn đường trống cho quân cờ → `34%` 1 dải màu cụm + tên + giá), thêm **Chip Chủ Sở Hữu** gờ ngoài, tách vị trí đứng trong song sắt / Làn Thăm Di Tích cho `nha_tu_con_dao`, hỗ trợ chế độ Trống Đồng `bronze_drum_v4` & thanh QA `?qa=1` chuyển nhanh 6 góc camera.
  5. **Kiểm chứng toàn diện & Báo cáo ([`2026-12-15-chang-m2-ban-co-56-o-tabletop-3-dai-va-nha-tu-con-dao.md`](docs/bao-cao/2026-12-15-chang-m2-ban-co-56-o-tabletop-3-dai-va-nha-tu-con-dao.md)):**
     - `node --check`: `0` lỗi · `node --test`: **`79 / 79 PASS`** (`375,79 ms`, max `state_patch = 3.467 B`, `0,0155 ms/op`) · `audit_glb.mjs`: **`12 / 12 PASS`** (`board_tabletop_56.glb`: `16.816 tris / 634,3 KB`).
     - `simulate_economy.mjs` (10.000 ván `v4.1.1`): **`4 / 4 Gate-1 PASS`**, chênh lệch 4 người chơi chỉ còn **`1,24%`** (`24,99% / 25,56% / 24,32% / 25,13%`).
     - Trình duyệt `http://localhost:3001/?v=43&qa=1` (`1366×768`): `0` lỗi console, `0` HTTP `>= 400`, đã chụp và soi kiểm trực tiếp cả **6 góc nhìn** (`Top-Down`, `Nam`, `Tây`, `Bắc`, `Đông`, `Nhà Tù Côn Đảo`) xác nhận chữ 4 cạnh quay ra ngoài thẳng chiều, Playmat hiện khung UV sắc nét và không quân cờ nào che chữ.
     - Trạng thái Blender & MCP: `D:\Blender\blender.exe` (`5.1.2`) + `cad_cad/blender_studio_render` chạy tốt; `C:\Users\ADMIN\.local\bin\uvx.exe` đã có nhưng chưa vào `PATH`; `127.0.0.1:9876` vẫn `ECONNREFUSED` (chưa nhấn `Connect to MCP server` trong Blender GUI).
- **Bước kế tiếp (Chờ Thầy duyệt Chặng M2 để mở Chặng M3):**
  - Thực hiện **Chặng M3 (Đợt Mẫu Vàng 3D theo ảnh thật)**: lưu ảnh tham chiếu thật vào `art/references/<id>/`, dựng Blender chi tiết cho 4 Góc thật, 4 Nhân vật VN + 4 Phương tiện, 4 Điểm Cực, 4 Sân bay & 3 Tỉnh mẫu (*Quảng Trị, Đà Nẵng, Hà Nội*).

### Ngày 15/12/2026 — Phiên Chặng M1 (`v4.1.0`): Công Bằng Đi Sau Chuẩn Monopoly, Nâng Stage 1 Qua Khởi Hành / Stage 2 Từ Cơ Hội, 7 Thẻ Đặc Biệt & 40 Thẻ Văn Hóa Việt Nam
- **Đã thực hiện:**
  1. **Cân bằng đi sau chuẩn Monopoly (`scripts/generate_board_graph.mjs`, `GraphGameEngine.mjs`):** Bỏ bù tiền mặt → tất cả 4 ghế khởi điểm đúng **`1.500k` VNĐ**; bật `shuffleTurnOrderOnStart: true` (trộn ngẫu nhiên lượt đầu khi `startGame`) và cấp `seatOrderCards` theo ghế đi sau (`Ghế #2: build_discount_50`, `Ghế #3: choose_destination`, `Ghế #4: cả 2 thẻ`).
  2. **Nâng cấp từ xa phân tầng (`GraphGameEngine.mjs`, `SocketServer.mjs`, `public/app/main.js`):** Đi qua/dừng Khởi Hành mở 1 quyền nâng **`Stage 0 → Stage 1`** (trả tiền hoặc Skip); thẻ Cơ Hội **`remote_upgrade_stage2`** (2 lá) cho phép nâng từ xa **`Stage 1 → Stage 2`**.
  3. **Mở rộng bộ thẻ (`data/journey_cards.json v4.1.0`):** Gồm **7 thẻ đặc biệt** (`get_out_of_jail_free`, `choose_destination`, `remote_upgrade_stage2`, `toll_shield_half`, `free_flight_voucher`, `build_discount_50`, `tax_amnesty_shield`) cùng **20 thẻ Cơ Hội + 20 thẻ Khí Vận** chuẩn bội `10k` gắn câu chuyện văn hóa Việt Nam (*Vải thiều Lục Ngạn*, *Chợ nổi Cái Răng*, *Cà phê Buôn Ma Thuột*, *Gốm Bát Tràng*, *Pháo hoa Đà Nẵng*, *Hội đua Ghe Ngo*, *Ngói âm dương Phố cổ*…).
  4. **Kiểm tra Blender MCP & Kiểm chứng định lượng:**
     - `cad_cad / blender_studio_render`: **ĐÃ KẾT NỐI** (`check_only: true` → `ok: true`); `ahujasid/blender-mcp` (`127.0.0.1:9876`): **CHƯA KẾT NỐI** (`uvx` chưa cài & cổng `9876` chưa mở).
     - `node --test`: **`79 / 79 PASS`** (`386,38 ms`, `state_patch` max-load **`3.197 bytes`**, `0,0107 ms/op`).
     - `simulate_economy.mjs` (10.000 ván): **`4 / 4 Gate-1 PASS`** (`55,40` bước/vòng, `23,84` vòng/ván, `30,06/34` tỉnh `S0+`, `11,51` địa danh `S1+`, chênh lệch 4 ghế **`2,92%`**).
- **Bước kế tiếp (Chờ Thầy duyệt Chặng M1 `v4.1` để mở Chặng M2):**
  - Thực hiện **Chặng M2**: Dựng bàn gỗ `56` ô `15×15` trên Blender (Playmat 4 phía, 3 dải không che chữ hướng ra ngoài, Nhà Tù Côn Đảo 2 vùng & Lồng Kính ROKR).

### Ngày 15/12/2026 — Phiên Chặng M1 (`v4.0.0`): Tái Thiết Kế Toàn Diện Bàn 56 Ô, 102 Địa Danh Chuẩn & Luật Monopoly Đầy Đủ
- **Đã thực hiện:**
  1. **Đặc tả Tổng thể `M1 → M6` & Kho 102 Địa danh (`docs/05-ke-hoach-tai-thiet-ke-v4.md`, `data/landmarks_lore.json`):** Tổng hợp 6 quyết định `A1–A6` và rà soát chọn lọc 102 địa danh kiến trúc 3D cho 34 tỉnh theo thứ tự tăng dần mức độ nổi tiếng/lịch sử (`Quảng Trị`: *Thành cổ Quảng Trị → Nghĩa trang Liệt sĩ Trường Sơn → Hang Sơn Đoòng*; `Đà Nẵng`: *Cù Lao Chàm → Bán đảo Sơn Trà → Phố cổ Hội An*), kèm 12 công trình góc/Cực/Sân bay và lịch sử tóm tắt.
  2. **Đồ thị 56 Ô (`15×15`) & Bộ Thẻ Thang Gọn `1:1` (`scripts/generate_board_graph.mjs`, `data/board_graph.json`, `data/journey_cards.json`):** Chia tách 4 góc Monopoly (`0` Khởi Hành, `14` Nhà Tù Côn Đảo 2 vùng, `28` Trạm Dừng Nghỉ Cao Tốc, `42` Vào Tù), đưa 4 Điểm Cực ra đúng giữa 4 cạnh (`7, 21, 35, 49`), cấu hình `currency.multiplier: 1` (`1.500k`, lương `+200k`, mệnh giá `[10,20,50,100,500]`), Trống Đồng 14 ô có 2 ô Đôi (`12⭐`, `6⭐`), 3 thẻ giữ tay tích hợp (*Lệnh Đặc Xá*, *Hộ Chiếu Di Sản*, *Giấy Phép Đầu Tư*), và Lịch Thời tiết 12 Tháng / 4 Mùa.
  3. **Authoritative Engine, RoomManager, SocketServer & Tương thích Client `1:1` (`GraphGameEngine.mjs`, `RoomManager.mjs`, `SocketServer.mjs`, `art/preset.json`, `public/app/scene3d.js`, `public/app/main.js`):** Bổ sung đầy đủ pha `AUCTION`, `DEBT_RESOLVE`, Nhà Tù Côn Đảo (nộp bảo lãnh `50k`/thẻ/quay `12⭐`/ép trả lượt 3), Giao dịch P2P (`TRADE`), Thế chấp `50%` & Chuộc `55%`, Bán Địa danh `50%`, Sở hữu Stage `0 → 3`, nạp `landmarks_lore.json` trong `RoomManager`, kiểm tra nợ khi ép đóng bảo lãnh, và nâng cấp Bot AI tự đấu giá/phản hồi giao dịch/thoát tù.
  4. **Kiểm chứng định lượng Chặng M1 (`tests/*.mjs`, `simulate_economy.mjs`):**
     - `node --test` (3 bộ Engine, Room/Socket, WebSocket RFC-6455): **`72 / 72 PASS`** (`375,99 ms`), `state_patch` max-load **`3.009 bytes`** (`< 4.096 bytes`), hiệu năng **`0,0105 ms/op`**.
     - `simulate_economy.mjs` (10.000 ván): **`4 / 4 Gate-1 PASS`** (`54,64` bước/vòng, `23,83` vòng/ván, `30,09/34` tỉnh `S0+`, `8,24` địa danh `S1+`, `4,43` Kỳ quan `S3`, chênh lệch 4 ghế **`1,47%`** nhờ đề xuất `seatOrderBonus: [0, 50, 100, 150]` & `remoteUpgradeAllowanceOnGo: 2`).
- **Bước kế tiếp (Chờ Thầy duyệt Chặng M1 & cài Blender MCP / Plugin):**
  - Mở **Chặng M2**: Dựng lại bàn gỗ `56` ô `15×15` trên Blender (Playmat 4 phía, 3 dải chống che chữ hướng ra ngoài, Nhà Tù Côn Đảo 2 vùng & Lồng Kính ROKR).

### Ngày 15/12/2026 — Phiên v3.2.0: Nghiên Cứu Chuẩn Hiệu Ứng Monopoly, Sửa Trống Đồng 6 Giờ, Làm Sạch Ô 3D ROKR & Đồng Bộ Nhịp `PresentationDirector`
- **Đã thực hiện:**
  1. **Báo cáo Nghiên cứu & Thiết kế Tổng thể ([`2026-12-15-nghien-cuu-hieu-ung-va-ui-ux-monopoly-chuan.md`](docs/bao-cao/2026-12-15-nghien-cuu-hieu-ung-va-ui-ux-monopoly-chuan.md)):** Tổng hợp chuẩn mực nhịp chơi & phản hồi từ *Monopoly Plus / Monopoly 2024 / Monopoly GO!* và lập ma trận hiệu ứng 3D + UI + Web Audio cho 15+ hành động trong Monopoly Việt.
  2. **Làm sạch mặt 48 ô 3D ROKR (`public/app/scene3d.js`):** Bỏ hoàn toàn ảnh thẻ cũ trên mặt 48 ô 3D (trả lại thẻ giấy ngà ấm + thanh màu cụm + huy hiệu vector sắc nét, hết lặp chữ), đồng thời giữ nguyên 100% bộ thẻ bưu thiếp `.webp` trong Inspector, Sổ Tài Sản và Lightbox.
  3. **Sửa Trống Đồng hướng 6 giờ không khuất bi (`scripts/blender/build_rokr_board_48.py`, `animPresets.js`, `scene3d.js`):** Dời mũi tên đỏ sang hướng **6 giờ (`DRUM_SOUTH_POINTER`)**, xoay 180° chữ số trên mâm (`6`/`9` có gạch chân chuẩn), đặt góc dừng `targetAz = Math.PI` + vòng sáng hốc thắng, giúp nhìn rõ viên bi & con số trúng đứng thẳng ngay trước `DRUM_KNOB`.
  4. **Bộ hiệu ứng 3D + UI/UX & Hàng đợi `PresentationDirector` FIFO (`GraphGameEngine.mjs`, `animPresets.js`, `scene3d.js`, `main.js`, `index.html`, `style.css`):**
     - Tách trạng thái máy chủ khỏi dòng thời gian trình diễn: khoá `#action-bar` kèm nút `⏩ Tua nhanh` (lượt Bot mặc định `1.25×`), chỉ bật `#dice-banner` khi bi chốt, kích hoạt Qua Khởi Hành / Quá cảnh Hub đúng bước đi qua, mở Inspector sau khi đáp đất.
     - Bổ sung `AirplaneFlightRig3D` (bay sân bay có vệt mây contrail), `CardDrawRig3D` + `#event-card-modal` (lật thẻ 3D Cơ Hội / Khí Vận), `spawnBillStream` / `spawnBurstRing` / `SoundFX` mở rộng (`playAirplaneFlight`, `playCardFlip`, `playCashRegister`, `playPassGo`, `playTakeover`, `playAlert`, `playVictory`), `#tx-banner` không chặn và số tiền cuộn mượt trên thẻ người chơi.
  5. **Kiểm chứng:** `node --check` 0 lỗi; `audit_glb.mjs` **11/11 PASS**; `node --test` **54/54 PASS** (`273.63 ms`, max `state_patch = 3.803 bytes`); `simulate_economy.mjs` **4/4 Gate-1 PASS**; Playtest `http://localhost:3001/?v=32` (`1366×768`): `0` lỗi console, `0` HTTP errors `>= 400`, `.hud-top = 30px`, xác nhận qua ảnh thực tế cả trạng thái khoá lúc đang quay (`~989ms`), cận cảnh bi ô `11` ở góc 6 giờ (`2.542ms`) và hậu hạ cánh/mua đất/Lightbox.
- **Bước kế tiếp (Chờ Thầy duyệt mở Chặng 2):**
  - Thực hiện Chặng 2 (Skill `.agents/skills/blender-monopoly-diorama/SKILL.md` + đại tu Blender toàn diện Bàn chơi, 4 Nhân vật 3D Việt Nam, Nhà 3 cấp, 4 Điểm Cực & 4 Sân Bay theo ảnh thật) và Chặng 3 (34 Landmark tỉnh).

### Ngày 15/12/2026 — Phiên Chặng 1: 4 Điểm Cực Ở 4 Góc (`v3.1.0`), Bộ Thẻ Bưu Thiếp Ảnh Thật, Vật Lý Bi Quán Tính & Camera Bám Sát/Xem Đối Thủ
- **Đã thực hiện:**
  1. **Tài nguyên Bưu Thiếp & Ảnh Địa Danh Thật (`tools/import_legacy_cards_webp.py`):** Nén chỉ-đọc `43` thẻ + `51` ảnh texture từ `..\Monopoly` sang WebP (`public/assets/`: `48/48` tile, `42/42` thẻ + `airport_cover.webp`, tổng `2.34 MB`), xuất `public/assets/card_manifest.json`.
  2. **Đồ thị cân đối `v3.1.0` (`scripts/generate_board_graph.mjs` + `board_rokr_48.glb`):** Đưa 4 Điểm Cực (`cuc_nam`, `cuc_tay`, `cuc_bac`, `cuc_dong`) ra đúng 4 góc bát giác; đưa `go_khoi_hanh` (gắn Cổng Chào 3D) ra chính giữa cạnh Nam đối diện `tram_le_hoi_trung_tam` chính giữa cạnh Bắc. Cập nhật toàn bộ 54 tests (`tests/`).
  3. **Chống cache & Vật lý bi quán tính (`src/server/index.mjs`, `public/app/animPresets.js`):** Bật `Cache-Control: no-store` cho code/JSON/GLB; nâng cấp `BronzeDrumRig3D` + `SoundFX` với 4 pha vật lý (*thả bi -> quay mạnh -> mâm dừng trước & bi trôi quán tính qua vách ngăn -> nảy chốt ô*).
  4. **Ảnh thật 48 ô, Camera điện ảnh & UI/UX (`public/app/scene3d.js`, `index.html`, `style.css`, `main.js`):** Hiển thị ảnh thật 48 ô kèm `fitFontSize` tránh tràn; mặc định camera `🎥 Bám sát` + nút `👁️ Xem đối thủ` + bấm tên người chơi để ghim (`👁️ Đang bám`); bổ sung **Tiến Độ 3 Đường Thắng**, **Sổ Tài Sản Bưu Thiếp**, **Thẻ Bưu Thiếp Di Sản** kèm Lightbox phóng to thẻ gốc và thanh hướng dẫn pha.
  5. **Kiểm chứng:** `audit_glb.mjs` **11/11 PASS**; `node --test` **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`, latency `0.0139 ms/action`); `simulate_economy.mjs` **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, HUD 1 hàng (`30px`), quay bi + camera + Lightbox + Đêm lễ hội chuẩn 100%. Báo cáo chi tiết: [`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](docs/bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md).
- **Bước kế tiếp (Chờ Thầy duyệt Chặng 1 → Mở Chặng 2):**
  - Tạo skill `.agents/skills/blender-monopoly-diorama/SKILL.md` và đại tu **Full Đồ Hoạ Blender theo ảnh thật** (Bàn chơi ROKR sâu sắc hơn, 4 Nhân vật 3D Việt Nam, Nhà 3 cấp, 4 Điểm Cực & 4 Sân Bay phóng lớn trong ô), sau đó sang **Chặng 3** dựng 34 Landmark tỉnh theo ảnh thật.

### Ngày 14/12/2026 — Phiên Tái Thiết Kế Bàn Cờ ROKR 48 Ô (Blender 5.1.2), Trống Đồng 14 Ô & Sa Bàn 34 Tỉnh Nổi Lơ Lửng (`RV-019`)
- **Đã thực hiện:**
  1. **Đồ thị & Kinh tế 48 Ô (`data/board_graph.json v3.0.0`, `scripts/generate_board_graph.mjs`):** Chuyển đổi bố cục 13×13 theo chiều kim đồng hồ (34 tỉnh + 4 Điểm Cực + 4 Sân bay + 6 ô chức năng, bổ sung góc Đông Nam `tram_deo_ngang`), thay xúc xắc bằng vòng xoay **Trống Đồng 14 ô** (`[7, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, "BONUS", 3]`, tối đa `< 3` lần `BONUS` liên tiếp trong `GraphGameEngine.mjs`), nâng `passGoSalary: 1750` và `maxRounds: 24`. Mô phỏng 10.000 ván (`simulate_economy.mjs`) đạt 4/4 Gate-1 (`43.73` bước/vòng, `29.56/34` tỉnh, chênh lệch 4 ghế `0.62%`).
  2. **Bộ mô hình 3D Blender 5.1.2 (`scripts/blender/build_rokr_board_48.py`, `build_houses_kit.py`):** Dựng `board_rokr_48.glb` (hộp bát giác vòm cột 3D, lõi dưới Biển Đông đục rỗng, đất liền Đông Dương, 44 hốc ô đất, 4 góc, khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa`, 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`), `vietnam_provinces_34.glb` (34 mesh `PROV_*` chuyển màu + **bay nổi lơ lửng trong không trung** kèm nhà mini khi mua), `bronze_drum_wheel.glb` và `houses_kit.glb` (`HOUSE_STAGE_1..3` + biểu tượng chức năng).
  3. **Khắc phục đồ hoạ & kiểm chứng trình duyệt (`public/app/scene3d.js`, `animPresets.js`, `style.css`):** Áp dụng `makeGlbCanvasTexture` (`flipY = false`) cho toàn bộ texture glTF, làm dịu chói Biển Đông, gom `.hud-top` thành 1 hàng (`32px`) ở `1366×768`. Playtest trên `http://localhost:3001` (`0` lỗi console, `0/50` HTTP fail) xác nhận mọi chữ/số Trống Đồng, bài và Hoàng Sa/Trường Sa thẳng chiều, 7/34 tỉnh đã mua nhô lơ lửng rõ ở cả Ban ngày lẫn `🌙 Đêm lễ hội`.
  4. **Kiểm định kỹ thuật:** `audit_glb.mjs` đạt **`11/11 PASS`**; `node --test` đạt **`54/54 PASS`** (`245.72 ms`, max `state_patch = 3.803 bytes`); cập nhật `RV-019` → `DA-SUA` và lập báo cáo chi tiết tại [`docs/bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](docs/bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
- **Bước kế tiếp:**
  - Thầy Linh chơi thử bàn ROKR 48 ô tại `http://localhost:3001` và duyệt các đề xuất thay đổi (`48` ô, `tram_deo_ngang`, Trống Đồng 14 ô, `passGoSalary: 1750`, `maxRounds: 24`) để mở tiếp GĐ-5 (bộ danh thắng 34 tỉnh chi tiết) hoặc GĐ-6/GĐ-7.

### Ngày 14/12/2026 — Phiên Chặng A (Gate A): Bản Nháp SVG 2D Chữ S Chuẩn (`RV-018`) + Overlay Xúc Xắc (`RV-012`) + Nhãn/Đêm (`RV-011`) + Audit `MAT_*` (`RV-010`)
- **Đã thực hiện:**
  1. **Bản nháp SVG 2D Chữ S chuẩn (`RV-018` — CHƯA sửa `board_graph.json` cho tới khi Thầy duyệt Gate A):** Tải ranh giới 34 tỉnh sau sáp nhập 2025 (lưu cache `D:\Dev_Cache\monopoly-viet\gis\Provinces_2025.geojson`, phát hiện & sửa đúng attribute cho Đồng Tháp `Ma=31`), viết `tools/proto/build_s_map_svg.mjs` chạy Douglas–Peucker (`1.304` đỉnh → `data/vn_provinces_34_simplified.json`), phép biến dạng Cartogram đơn điệu + Polylabel (giảm chênh diện tích từ `9.35x -> 4.30x`, Polylabel min `r = 1.35`, `minGap = 0.350 >= 0.300`) và trang xem tương tác `public/proto/s-map.html` (`/proto/s-map.html`, đặt nhãn 8 hướng, khung `1366×768` / `1024×768` / `768×1024`, Hoàng Sa & Trường Sa).
  2. **Kiểm toán Vật liệu `MAT_*` (`RV-010`):** Bổ sung thư viện 32 vật liệu `materials` vào `art/preset.json` và kiểm tra tự động `ALLOWED_MATERIALS` trong `scripts/audit_glb.mjs` (`7/7 .glb` đạt `0` vật liệu lạ).
  3. **Dời Khay Xúc Xắc sang Overlay 3D Riêng (`RV-012`):** Tách `DiceRig3D` sang `diceScene` / `diceCamera` render đè qua `clearDepth()`, đặt gọn ở góc dưới-trái trên màn ngang / giữa-dưới trên màn dọc (`0%` đè ô đất).
  4. **Kẹp Nhãn CSS2D, Đêm Lễ Hội & Mây Rìa (`RV-011`):** Kẹp nhãn tránh `#players-dock`, `.side-panel` và mép màn hình; hạ ánh sáng đêm (`sunIntensity 0.42`, `hemiIntensity 0.26`), bổ sung 3 `PointLight` ấm + `InstancedMesh` đèn lồng Bloom + nút `🌓 Ngày/Đêm`; đẩy toàn bộ 4 mây rìa ra `z <= -18.8`.
- **Bước kế tiếp (Chờ Thầy duyệt Gate A):**
  - Thầy xem bản nháp SVG 2D tại `/proto/s-map.html` (và game 3D tại `/`) để chốt chọn **Chữ S chuẩn bản đồ (Cartogram)** hay **Giữ chữ S nằm ngang (giãn ×1.4)**. Sau Gate A sẽ mở **Chặng B: Ô Mẫu Vàng Lào Cai + Hoạt cảnh tích luỹ 3 cấp + `CINEMATIC_HOLD` (`RV-017`)**.

### Ngày 14/12/2026 — Phiên Đợt 1 Đại Tu Đồ Hoạ, Animation Presets & Đơn Vị Tiền `10k VNĐ` (`RV-001..005`, `RV-009`, `RV-010`)
- **Đã thực hiện (theo phê duyệt của Thầy & Review đồ hoạ của Claude Code):**
  1. **Preset & Ánh sáng (`art/preset.json` + `RV-005`, `RV-010`):** Chốt chủ đề *Sáng ấm ban ngày (nắng chiều dịu) + Đêm lễ hội mỗi vòng % 4*, bật `RoomEnvironment` (cho đồng kim loại bóng thực) và `EffectComposer` (`UnrealBloomPass` + `OutputPass`) bằng addons Three.js `0.187.0` nội bộ.
  2. **Dọn mây xám & Nhãn `CSS2DRenderer` (`RV-003`, `RV-004`):** Bỏ hoàn toàn 18 khối cầu mây xám che bàn; thay bằng bóng mây trượt UV nhẹ trên biển và 4 mây rìa ngoài bàn. Chuyển nhãn tên node sang `CSS2DObject` (`13px`), lọc ưu tiên ở Toàn cảnh và chống đè nhãn AABB 2D khi zoom gần.
  3. **Xúc xắc 3D, Nhảy từng ô & Juice (`public/app/animPresets.js`, `GraphGameEngine.mjs`, `RV-001`, `RV-002`, `RV-009`):** Thêm `lastMove.path` và `lastDice.seq` vào Engine (`state_patch` max `3.731 bytes < 4 KB`); dựng `DiceRig3D` lăn nảy khớp 100% số Server, quân cờ nhảy từng ô (`0.22s/bước`) kèm squash-stretch, lún ô, bóng dán, sóng `Ripple`, `ParticlePool` (240 hạt `InstancedMesh` cho bụi/xu bay/pháo hoa Stage 3), `SoundFX` Web Audio và Camera bám chân người chơi (`1 - exp(-k*dt)`), nút `Thu gọn/Mở` Nhật ký diễn biến.
  4. **Đơn vị tiền tệ `10k VNĐ`:** Quy đổi đồng bộ trên Engine, `board_graph.json`, `journey_cards.json`, HUD (`42.000k / 42 Tr`), bảng 3 cấp và chữ tiền bay.
  5. **Kiểm chứng:** `audit_glb.mjs` đạt `7/7 PASS`; `node --test` đạt `54/54 PASS` (`262.89 ms`); Playtest trình duyệt thật tại `http://localhost:3001` (phòng `5VPP`, `LU9W`): `0` lỗi JS console, `33/33` request HTTP 200.
- **Bước kế tiếp (Chờ Thầy xem bản Đợt 1 tại `http://localhost:3001` → Mở Đợt 2 & Đợt 3):**
  - **Đợt 2 (`RV-006`, `RV-007`, `RV-008`):** Tải asset preset CC0 (Kenney/KayKit/Poly Pizza), bake texture địa hình Việt Nam + đường lát đá + tuyến bay cong, phân tách hình khối 54 ô đất, prop tương tác vui trên sa bàn, và đại tu HUD trả lời rõ *Đang làm gì — Đang có gì — Sẽ làm gì*.
  - **Đợt 3:** Triển khai 3 Minigame Hội Làng đồng bộ WebSocket (*Đánh Trống Hội*, *Hứng Lộc 3 Miền*, *Đố Vui Địa Danh*).

### Ngày 14/12/2026 — Phiên GĐ-3 & GĐ-4: Pipeline Blender `bpy`, Native WebSocket RFC-6455 & Bản Chơi Thử Web 3D Sống (Gemini 4 Neon High)
- **Đã thực hiện:**
  1. Xây dựng pipeline Blender `5.1.2` Headless (`scripts/blender/lib_diorama.py` + `scripts/blender/build_sample_landmarks.py`) áp dụng `poly.use_smooth = True` + `BEVEL` + `WEIGHTED_NORMAL` xuất **7 file `.glb` chuẩn**: `cuc_bac.glb`, `ha_noi.glb`, `da_nang.glb`, `can_tho.glb`, `tp_hcm.glb`, `board_terrain_s.glb`, `tokens.glb`. Toàn bộ **7/7 đạt 100%** ngưỡng `scripts/audit_glb.mjs` (`1.064–1.504 tris/tỉnh`, `27.9–49.9 KB/file`).
  2. Triển khai Web Server không phụ thuộc gói ngoài (`src/server/index.mjs` + `src/server/NativeWsBridge.mjs` chuẩn RFC-6455), hỗ trợ thêm **Bot AI (`room:add_bot`)** trong `RoomManager.mjs` & `SocketServer.mjs`, và đóng gói Three.js `0.187.0` ESM cục bộ trong `public/vendor/three/`.
  3. Hoàn thiện Client 3D Living Board (`public/app/scene3d.js`, `main.js`, `wsClient.js`, `style.css`, `public/index.html`, `manifest.json`): sảnh Tạo/Vào phòng bằng **Mã 4 ký tự**, `reconnectToken`, 54 Node đồ thị + Fallback khối cách điệu cho các tỉnh chưa có `.glb`, Pop-up 3 cấp `easeOutBack`, mũi tên chọn nhánh 3D, mây bay `InstancedMesh` và HUD cảm ứng.
  4. Khắc phục lỗi test #51 (`options.rng` bị strip qua JSON) và lỗi treo hook `after()` (`dispose()` + `closeAll()` + `closeAllConnections?.()`), đạt **`54 / 54` tests PASS** (`258.89 ms`).
  5. Chạy server thật tại `http://localhost:3001` và kiểm thử trực tiếp trên trình duyệt: `0` lỗi JS console, `0` lỗi 404, tạo phòng `HDDY`, thêm Bot Trạng Tí, tung xúc xắc, chọn nhánh Hà Nội, mua Lạng Sơn mở Pop-up Stage 1, và Bot tự động hoàn thành lượt sang Vòng 2/20.
  6. Tổng hợp danh sách công trình phức tạp đề xuất thầy gửi mẫu `.blend`/`.glb` tham khảo trong báo cáo GĐ-3 & GĐ-4 trước khi bước sang GĐ-5.
- **Bước kế tiếp (Chờ thầy chơi thử nghiệm thu & gửi mẫu Blender tham khảo cho GĐ-5):**
  - Thầy mở `http://localhost:3001` (hoặc IP LAN trên điện thoại/iPad) chơi thử, góp ý cảm giác camera/UI/nhịp độ.
  - Nhận mẫu `.blend`/`.glb` tham khảo của thầy (nếu có), sau đó mở **GĐ-5**: sản xuất nốt 29 tỉnh + 3 Điểm Cực còn lại, Ngày/Đêm/Thời tiết chi tiết.

### Ngày 14/12/2026 — Phiên GĐ-1b & GĐ-2: Nâng Cấp Sa Bàn 54 Node An Toàn, Authoritative Graph Engine & Socket Server (Gemini 4 Neon High)
- **Đã thực hiện:**
  1. Theo góp ý của thầy Vũ Hoàng Linh, nâng cấp sa bàn từ 48 Node lên **54 Node** với **12 ô Chức năng / Điểm dừng an toàn** (`22.2%` bàn cờ): bổ sung 3 Cơ Hội, 3 Khí Vận, 2 Chợ Đặc Sản (`item_shop`), 2 Trạm Dừng Chân chia `50%` **Quỹ Lễ Hội Trung Tâm (`festivalPot`)**, và 1 Thuế Hạ Tầng đóng vào quỹ. Cập nhật `data/journey_cards.json` v2.0.0 gồm 3 deck (`journeyItems`, `chance`, `chest`).
  2. Chạy lại `simulate_economy.mjs` (10.000 ván trên sa bàn 54 Node): đạt **4/4 chỉ tiêu Gate-1** (`27.54` bước/vòng, `19.08` vòng/ván, `26.14` tỉnh 3D, `99.49%` >= 5 Kỳ Quan S3) và độ lệch thắng giữa 4 chiến thuật nhánh giảm mạnh xuống chỉ còn **`5.54%`**.
  3. Lập trình trọn bộ **GĐ-2 Authoritative Graph Server**: `src/engine/GraphBoard.mjs`, `src/engine/GraphGameEngine.mjs`, `src/server/RoomManager.mjs`, `src/server/SocketServer.mjs`, `src/server/index.mjs` (mã phòng 4 ký tự, `reconnectToken`, auto-resolve timeout, chống gian lận lượt/pha).
  4. Viết & chạy kiểm chứng **48 test cases** (`tests/gd2_graph_engine.test.mjs` & `tests/gd2_room_socket.test.mjs`): **`48/48` PASS**, gói tin `state_patch` nặng nhất chỉ **`3.450 bytes`** (`< 4 KB`), độ trễ trung bình **`0.0088 ms/action`** (`< 5 ms`).
- **Bước kế tiếp (Chờ Reviewer/Tester/Phản biện kiểm tra chéo & thầy duyệt mở GĐ-3):**
  - Xử lý toàn bộ mục `MO` (nếu có) từ Agent kiểm định trong `docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md`.
  - Khi thầy duyệt, chuyển sang **GĐ-3**: Pipeline Blender `bpy` Headless (`Weighted Normals + Bake`) & `audit_glb.mjs` + 3 mô hình mẫu 3 miền.

### Ngày 14/12/2026 — Phiên GĐ-1: Thiết Kế Đồ Thị 48 Node, Bộ Thẻ Hành Trình & Mô Phỏng 10.000 Ván (Gemini 4 Neon High)
- **Đã thực hiện:**
  1. Thiết lập khu vực kiểm định độc lập (`docs/review-va-phan-bien/00-HUONG-DAN-VA-CU-PHAP-MAU.md` & `BAO-CAO-TONG-HOP-DE-NEON-SUA.md`) và cập nhật mô hình **Antigravity Orchestrator (Gemini 4 Neon High)** vào Harness.
  2. Xây dựng `scripts/generate_board_graph.mjs` sinh `data/board_graph.json` (**48 Node**: 34 tỉnh mới, 4 Điểm Cực tách riêng, 4 Sân bay, 6 ô đặc biệt, 11 cụm màu) và `data/journey_cards.json` (6 Thẻ Hành Trình `PRE_ROLL` + 18 Sự kiện Lễ hội).
  3. Viết và chạy `scripts/simulate_economy.mjs` kiểm định toàn vẹn đồ thị (`100%` liên thông mạnh) và chạy **10.000 ván Monte Carlo** (seed `20261214`). Qua 3 lần tinh chỉnh, cả **4/4 chỉ tiêu Gate-1 đều PASS**: `24.85` bước/vòng, `18.27` vòng/ván, `26.40` mô hình 3D bật (`99.43%` ván có `>= 5` Kỳ Quan Stage 3), và độ lệch thắng giữa 4 chiến thuật nhánh chỉ `10.33%` (`<= 12%`).
  4. Tổng hợp đầy đủ các **Đề xuất thay đổi so với bản gốc** (tái cân bằng giá 34 tỉnh từ `130–1.210` về `360–720`, sửa typo Gia Lai/Quảng Ninh, tách địa danh trùng với 4 Điểm Cực) vào báo cáo GĐ-1.
- **Bước kế tiếp (khi Reviewer/Phản biện kiểm tra chéo và thầy duyệt mở GĐ-2):**
  - Xử lý các mục `MO` (nếu có) trong `BAO-CAO-TONG-HOP-DE-NEON-SUA.md`.
  - Khởi động **GĐ-2**: Lập trình `GraphBoard` & `Authoritative GameEngine` + `SocketServer` (Room 4 ký tự, Reconnect, `>= 45` unit tests).

### Ngày 14/12/2026 — Phiên Khởi Tạo Kiến Trúc, Lộ Trình & Harness (Antigravity)
- **Đã thực hiện:**
  1. Khảo sát 2 thư mục `Monopoly Việt` (dữ liệu 34 tỉnh thành mới `board.json`, `cards.json`, bộ thẻ `Ô dọc`/`Ô góc`, prototype 56 ô) và `Monopoly` (thử nghiệm R3F + Vite + `Claude-Code-Game-Studios-main`; phát hiện file xung đột `-MSI.gitignore` và giữ nguyên báo thầy).
  2. Phân tích 4 nguồn tham chiếu (*Pummel Party*, *ROKR Fortune Quest EGM01*, *Monopoly Plus*, *New Monopoly 2024*) và chốt **Phương án 1: Sa bàn Đa nhánh Địa hình Chữ S**.
  3. Xây dựng đầy đủ bộ tài liệu gốc trong `docs/`:
     - `docs/01-lo-trinh-phat-trien-game.md` (Lộ trình GĐ-0 → GĐ-7 có cổng nghiệm thu định lượng).
     - `docs/02-dac-ta-gameplay-sa-ban-chu-s.md` (Schema đồ thị node, Pop-up 3 cấp, 6 Nội tại vùng, Thẻ Hành Trình, 3 điều kiện thắng nhanh).
     - `docs/03-quy-chuan-3d-blender-webgl.md` (Thuật toán `Bevel + Weighted Normals`, High-to-Mid Bake, nén `Meshopt` + `KTX2`, cây node `.glb`).
     - `docs/04-cong-cu-va-repo-ai-game-dev.md` + `tools/fetch_agent_skills.ps1` (Tích hợp `three-agent-skills`, `threejs-skills`, `blender-mcp`, trích lọc `Claude-Code-Game-Studios`).
  4. Thiết lập bộ Markdown Harness (`AGENTS.md`, `CLAUDE.md`, `.agents/rules/system-rules.md`) và hệ thống đồng bộ báo cáo liên tục sang Obsidian Vault (`tools/sync_vault.py` + `tools/vault_map.json`).
- **Bước kế tiếp đề xuất (khi thầy duyệt mở GĐ-1):**
  - Chạy `tools/fetch_agent_skills.ps1` tải bộ skill 3D về `.agents/external-skills/`.
  - Thiết kế đồ thị chi tiết `data/board_graph.json` ánh xạ toàn bộ 34 tỉnh thành từ `data/board.json` lên 3 vòng miền chữ S và chạy mô phỏng cân bằng Monte Carlo 10.000 ván!
