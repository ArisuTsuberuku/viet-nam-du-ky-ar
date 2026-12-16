# Báo Cáo Hoàn Tất Chặng M2.5 (`v4.2.0`), Sửa Lỗi Đồ Hoạ 3D/Font & Phát Hành Web Online GitHub Pages

> **Ngày báo cáo:** 16/12/2026  
> **Máy thực hiện phần đầu M2.5:** `HOANGLINH-PC` (Backend Engine, Socket, Blender bàn `180×180`, 3 tests M2.5)  
> **Máy hoàn thiện & phát hành:** `MSI` (Frontend M2.5, Engine Core thuần trình duyệt, Fix Z-fighting & Font Việt, Giao diện Sáng/Tối, Camera POV/Top-Down, GitHub Pages & Đồng bộ Obsidian)  
> **Trạng thái cổng giai đoạn:** ✅ **Hoàn tất 100% Chặng M2.5 (`v4.2.0`) & Bật Web Online** *(Sẵn sàng chuyển sang Chặng M3 trên `HOANGLINH-PC`)*  
> **Link chơi Online (GitHub Pages):** https://arisutsuberuku.github.io/monopoly-viet-3d/  
> **Kho mã nguồn GitHub (công khai):** https://github.com/ArisuTsuberuku/monopoly-viet-3d

---

## 1. Tổng Hợp Phần Việc Đã Làm Trên 2 Máy (M2.5 — `v4.2.0`)

### 1.1. Phần đã hoàn thành trước đó tại máy nhà (`HOANGLINH-PC`, tối 15/12/2026)
- **Pha Chọn Thẻ `CARD_PICK` (`src/engine/GraphGameEngine.mjs`, `RoomManager.mjs`, `SocketServer.mjs`):** Đáp vào ô Cơ Hội / Khí Vận sẽ rút ngẫu nhiên 5 lá úp (`pendingCardPick`) và mở pha `CARD_PICK` chờ người chơi gửi `turn:pick_card` (`slotIndex`), thay vì tự áp dụng ngay.
- **Luật Điểm Cực & Sân Bay `v4.2.0` (`scripts/generate_board_graph.mjs`, `data/board_graph.json`):**
  - Tiền thuê **Điểm Cực** tính theo công thức `10k × số bước quay × số Cực sở hữu`.
  - **Sân Bay:** Chỉ cho phép bay khi sân bay đang có chủ & không thế chấp; giá vé tính theo khoảng cách ô (`5k/ô`, tối thiểu `40k`); chủ sở hữu bay `0đ` nội mạng hoặc `50%` tới sân bay khác; bay qua Khởi Hành **không** nhận `+200k`.
- **Nâng cấp Blender `build_tabletop_board_56.py` → `board_tabletop_56.glb`:** Mở rộng mặt bàn `TABLETOP_SLAB` `180×180` và thêm vòm cột `COLONNADE_ARCHES` (`16.912 tris`, `639,4 KB`), nâng số test tự động lên `82/82 PASS`.

### 1.2. Phần hoàn thiện nốt & khắc phục triệt để tại máy `MSI` (16/12/2026)
1. **Hoàn thiện Frontend cho Chặng M2.5 (`public/index.html`, `public/app/style.css`, `public/app/main.js`):**
   - Bổ sung modal chọn 1 trong 5 lá bài úp **`#card-pick-modal`** (2 theme `? CƠ HỘI` / `♦ KHÍ VẬN`, khóa chống bấm đúp, kèm 5 nút chọn nhanh trên `#action-bar` và nhãn hiệu ứng đầy đủ trong `#event-card-modal`).
   - Bổ sung hàm `estimateAirportFareUi()` hiển thị rõ **khoảng cách (ô) & giá vé** trên từng nút bay Sân bay (`AIRPORT_CHOICE`) + vô hiệu hóa khi không đủ tiền; cập nhật Inspector chi tiết cho **Điểm Cực** và **Sân Bay** từ `boardGraph.meta.economy`.
2. **Tách lõi Engine thuần trình duyệt & Chế độ Chơi Online Không Cần Server (`LocalMonopolyClient`):**
   - Tách `src/engine/GraphBoardCore.mjs` và `src/engine/GraphGameEngineCore.mjs` không dùng `node:fs`/`node:path`/`node:url`; giữ `GraphBoard.mjs` và `GraphGameEngine.mjs` làm wrapper mỏng cho Node.js tương thích ngược 100%.
   - Cập nhật `src/server/index.mjs` phục vụ thêm `/data/*.json`, `/engine/*.mjs` (chống path traversal) và bổ sung error handler cho `fs.createReadStream` tránh crash server khi đọc file trên OneDrive.
   - Tạo `public/app/localClient.js` (`LocalMonopolyClient`) chạy thẳng `GraphGameEngineCore` + Bot AI ngay trên trình duyệt (kích hoạt tự động trên `github.io`, qua `?mode=local`, hoặc fallback khi chưa bật WebSocket server), bổ sung nút **`⚡ Chơi Ngay (1 Người + 3 Bot AI)`** và chuyển toàn bộ đường dẫn `public/` sang tương đối (`./...`) để chạy mượt trên subpath `/monopoly-viet-3d/`.
3. **Diệt triệt để Z-fighting 3D (Biển Đông trung tâm & 56 ô bàn cờ):**
   - Trong `scripts/blender/build_tabletop_board_56.py` (xuất lại bằng Blender `5.1.2` trên `MSI`): hạ mặt sàn đáy `CABINET_WOOD_DARK` từ `0.55` xuống **`0.48`** (loại bỏ 100% các sọc gỗ nâu xé ngang mặt Biển Đông `0.55`), tách cao độ sạch cho `PLAYMATS_WOOD_FRAME`/`FELT_PAD`, `CABINET_BRASS_TRIMS`, `INNER_WALL_*`, `INDOCHINA_LAND`/`PLATEAU`, `HOANG_SA`/`TRUONG_SA` và `CARD_*_TRAY`.
   - Trong `public/app/scene3d.js` & `public/app/animPresets.js`: đồng bộ 100% cao độ từ `boardMeta.layoutSpec` (`seaWellY: 0.55`, `provinceRestY: 0.72`, `drumCenterY: 0.62`, `ringRaise: 1.95`, `tileTopY: 2.45`, `socketFloorY: 2.34`), nâng `camera.near = 0.5`, bật `logarithmicDepthBuffer: true` và `polygonOffset` cho mặt ô, bóng đổ, vòng halo.
4. **Sửa lỗi Font Tiếng Việt, Thêm Giao diện Sáng/Tối & Camera POV/Từ Trên Xuống:**
   - Nhúng Google Fonts **`Be Vietnam Pro`** (`400..800`) vào `index.html`, đổi `--font-ui` & `FONT_STACK`, bỏ `font-weight: 900` (tránh faux-bold làm bể dấu ghép trên Windows), tăng `line-height` cho `.modal-title`, và đợi `document.fonts.ready` (timeout `900ms`) trước khi vẽ text Canvas2D.
   - Thêm nút **`#btn-theme`** (HUD) và **`#btn-theme-lobby`** (Sảnh) chuyển đổi tức thời **Giao diện Sáng / Tối** qua CSS variables (`:root[data-theme="light"]`), lưu vào `localStorage`.
   - Nới giới hạn `OrbitControls` (`minPolarAngle = 0.04`, `minDistance = 4.2`) và nâng cấp `#btn-camera` thành **4 chế độ**: `🎥 Cam: Bám sát` → `🧭 Cam: POV Nhân vật` (góc nhìn sau vai dọc làn đường đi của quân cờ) → `🗺️ Cam: Từ trên xuống` → `📷 Cam: Toàn cảnh`.

---

## 2. Kết Quả Kiểm Chứng Định Lượng & Trình Duyệt Thực Tế

| Hạng mục kiểm định | Kết quả thực đo | Trạng thái |
|---|---|---|
| Kiểm tra cú pháp JS/MJS (`node --check`) | 8 tệp trọng tâm (`main.js`, `scene3d.js`, `animPresets.js`, `wsClient.js`, `localClient.js`, `GraphBoardCore.mjs`, `GraphGameEngineCore.mjs`, `server/index.mjs`) — `0` lỗi | ✅ PASS |
| Bộ test tự động (`npm test`, 3 suites) | **`85 / 85 PASS`** (`833,92 ms`, bổ sung 3 test M2.5 cho Browser-Core, `/data`+`/engine` routes & `LocalClient`) | ✅ PASS |
| Kiểm toán tài nguyên 3D (`node scripts/audit_glb.mjs`) | **`12 / 12 PASS`** (`board_tabletop_56.glb`: `16.912 / 36.000 tris`, `639,4 / 1.800 KB`, đủ node & `15 MAT_*`) | ✅ PASS |
| Mô phỏng kinh tế (`node scripts/simulate_economy.mjs`, 10.000 ván) | **`4 / 4 Gate-1 PASS`**: `56,26` bước/vòng, `23,73` vòng/ván, `29,83/34` tỉnh `S0+`, chênh lệch 4 ghế **`1,44%`** (`<= 6,0%`) | ✅ PASS |
| Đóng gói GitHub Pages (`tools/build_gh_pages.mjs`) | **`136` files · `6,69 MB`** (kèm 5 `.glb` runtime, JSON, Core Engine, WebP) | ✅ PASS |
| Trình duyệt Localhost (`http://localhost:3001/?v=45` & `?mode=local&v=46`) | **`0` console errors**, **`0` HTTP `>= 400`**, test thành công `CARD_PICK` (5 lá úp), Sáng/Tối, POV Nhân vật, Từ trên xuống, và xác nhận **hết 100% sọc Z-fighting trên Biển Đông** | ✅ PASS |
| Trình duyệt Live Online (`https://arisutsuberuku.github.io/monopoly-viet-3d/`) | **`0` console errors**, **`0` HTTP `>= 400`**, vào phòng `5WHG` (1 người + 3 Bot), quay & mua `TP. Hồ Chí Minh`, đổi Sáng/Tối, POV & Từ trên xuống sạch **0 Z-fighting** | ✅ PASS |

---

## 3. Bàn Giao Cho Máy Nhà `HOANGLINH-PC` (Tránh Xung Đột OneDrive)

1. **Trạng thái công việc:** Chặng **M2.5 (`v4.2.0`) đã hoàn tất 100%** (cả Backend, Blender, Frontend, Test, GitHub Pages và báo cáo). Không còn phần nào làm dở.
2. **Xung đột OneDrive:** Đã kiểm tra **0** tệp xung đột `*-MSI.*` hoặc `*-HoangLinh-PC.*` trong `Monopoly Việt`.
3. **Kiến trúc Git an toàn (KHÔNG đặt `.git` trong OneDrive):**
   - Thư mục gốc trên OneDrive **`Monopoly Việt` không chứa `.git`**.
   - Bản repo Git được đồng bộ sạch ra ngoài OneDrive tại `D:\Dev\monopoly-viet-3d` (trên máy `MSI`, `233` files / `38,19 MB`, không chứa `Ô dọc*`, `Ô góc*`, `PRESET/`, `node_modules/`), đã push nhánh **`main`** và nhánh **`gh-pages`** lên `https://github.com/ArisuTsuberuku/monopoly-viet-3d`.
4. **Thao tác kiểm tra khi mở lại trên `HOANGLINH-PC` (chờ OneDrive ✓ xanh trước khi làm tiếp Chặng M3):**
   ```powershell
   npm test
   node scripts/audit_glb.mjs
   python tools/sync_vault.py --check
   ```
   *(Lưu ý: Khi chỉnh sửa xong trên `HOANGLINH-PC` và muốn cập nhật lại bản chơi online GitHub Pages, chỉ cần chạy `node tools/sync_github_repo.mjs --target D:\Dev\monopoly-viet-3d`, `node tools/build_gh_pages.mjs --out D:\Dev\monopoly-viet-3d-pages`, rồi commit/push 2 nhánh từ ngoài OneDrive).*
