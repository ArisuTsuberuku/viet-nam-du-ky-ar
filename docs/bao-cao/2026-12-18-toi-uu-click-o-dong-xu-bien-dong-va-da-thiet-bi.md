# Báo Cáo 18/12/2026 (Đợt 3) — Tối Ưu Click Ô 3D, Đồng Xu Đông Sơn Chậm Rõ, Sơ Đồ Biển Đông Chữ S + 2 Ngôi Sao, Bố Cục 34 Tỉnh Nổi 0 Chồng Lấn, Bỏ Phí Quá Cảnh & Đa Thiết Bị (`v4.6.2`)

> **Ngày cập nhật:** 18/12/2026 · **Thư mục chính thức:** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`
> **Kiểm duyệt cuối:** Thầy Vũ Hoàng Linh

---

## 1. Tóm Tắt Các Hạng Mục Đã Hoàn Thành

| Hạng mục | Thay đổi chính | Tệp liên quan |
|---|---|---|
| **1. Sửa triệt để lỗi bấm nhầm ô bàn cờ 3D** | Tạo mặt phẳng hitbox `_tileHitMeshes` (`lay.width - 0.08` × `lay.depth - 0.08`) nằm đúng mặt ô và tập `_provinceHitMeshes` cho 34 mảnh tỉnh; đặt `raycaster.params.Line.threshold = 0.08`; chuyển sang `_pickBoardTarget()` dùng `intersectObjects(candidates, false)` không raycast đè vào `LineSegments` hay mesh ẩn (`glassDome`, `stageMeshes`). Bổ sung hover ring + nhãn xem trước và phân biệt chạm 1 ngón vs pinch-zoom 2 ngón. | `public/app/scene3d.js` |
| **2. Tối ưu hiển thị & tương tác thẻ vùng (`Deed Modal`)** | Chống nháy ảnh cũ khi đổi ô liên tiếp (`setDeedPhotoSmooth` với seq preload); thêm nút duyệt nhanh `‹` / `›`, bấm ra nền ngoài / phím `Escape` để đóng; giữ modal mở chế độ chỉ đọc khi Bot đang đi; bọc `.deed-modal-body` cuộn mượt trong modal + sticky `.deed-modal-actions`; sửa lề `.deed-tabs` / `.learn-panel` và độ tương phản ở giao diện Sáng. | `public/index.html`, `public/app/style.css`, `public/app/main.js` |
| **3. Đồng xu Đông Sơn 3D chậm, rõ & đồng bộ nhịp animation** | Xây dựng `createDongSonCoinTexture()` (256×256 trống đồng 12 tia mặt trời + vành chấm nổi) và `CoinTransferRig3D` (`InstancedMesh` 96 xu, bán kính `0.42`, bay `1.18s` ở `1.0×`, `stagger = 0.085s`, quỹ đạo vòng cung cao, hỗ trợ `0.8× / 1.0× / 1.8×` & `⏩ Tua nhanh`). Nâng cấp `.float-money` dạng viên nang tối dễ đọc (`2.05s`, kẹp mép màn hình), cuộn số dư `680 ms`, sửa trùng text `100 Xu (100 Xu)`, và cân chỉnh độ trễ giữa quay trống đồng → di chuyển → trả/nhận xu → nổi tỉnh/nhà. | `public/app/animPresets.js`, `public/app/scene3d.js`, `public/app/main.js`, `public/app/style.css` |
| **4. Chuẩn hóa Biển Đông dáng Việt Nam chữ S + 2 ngôi sao vàng** | Cập nhật SVG `#sovereignty-inset` (`viewBox="0 0 220 132"`) chuẩn dáng đất liền Việt Nam chữ S kèm 2 ngôi sao 5 cánh vàng phát sáng cho Hoàng Sa & Trường Sa (giữ nguyên nhãn `Q.đ. Hoàng Sa (Việt Nam)` và `Q.đ. Trường Sa (Việt Nam)`). Trên 3D thêm 2 mốc ngôi sao 5 cánh vàng + vòng hào quang (`_createGoldStarBeacon`), tự ẩn nhãn CSS2D trên 3D khi inset góc phải bật để tránh trùng hoặc đè lên Trống Đồng. | `public/index.html`, `public/app/scene3d.js`, `public/app/style.css` |
| **5. Sửa luật phí quá cảnh (`hub_transit` 15 Xu)** | Đề xuất & thực thi theo yêu cầu của Thầy: đi ngang qua ô Đô thị Đầu tàu (`metro_hub` như TP.HCM, Hà Nội, Hải Phòng, Cần Thơ) **không bị trừ 15 Xu**; người chơi chỉ trả phí tham quan chuẩn khi dừng chân đúng ô đó (`_resolveLanding`). *(Đề xuất sửa từ bản gốc `hubTransitFee: 15` → `0`.)* | `src/engine/GraphGameEngineCore.mjs`, `data/board_graph.json`, `scripts/generate_board_graph.mjs`, `tests/gd2_graph_engine.test.mjs` |
| **6. Bố cục 34 tỉnh nổi phóng to & 0% chồng lấn 3D** | Tạo `tools/compute_province_lifted_layout.mjs` trích lưới tam giác & biên ngoài 34 mesh `PROV_*` từ `vietnam_provinces_34.glb`, phóng to theo diện tích (`1.10× – 1.277×`) và giải tách hình học chính xác khỏi Trống Đồng, Hoàng Sa, Trường Sa, 2 khay thẻ và thành giếng biển (`±18.1`), xuất `data/province_lifted_layout.json`. Tích hợp vào `scene3d.js`, `src/server/index.mjs`, `tools/build_gh_pages.mjs` và nút `🧩 Tách tỉnh QA` (bật cả 34/34 tỉnh). | `tools/compute_province_lifted_layout.mjs`, `data/province_lifted_layout.json`, `public/app/scene3d.js`, `public/app/main.js`, `src/server/index.mjs`, `tools/build_gh_pages.mjs` |
| **7. Responsive toàn diện Desktop, Tablet & Điện thoại** | Sửa selector chết `.hud-center-controls` → `.hud-center-cluster`; bổ sung `viewport-fit=cover`, `100dvh`, `env(safe-area-inset-*)`; biến dải người chơi thành lưới `2×2` dưới HUD ở màn hình dọc `<= 640px`; thêm bố cục lưới 2 cột cho `.deed-modal-card` ở màn hình ngang thấp (`max-height: 540px`); cập nhật framing camera Overview/Top-Down cho màn hình dọc (`maxDistance = 225`, cập nhật cả `overview` trong `onResize()`) và đồng bộ vị trí `#sovereignty-inset` theo chiều cao `.hud-bottom`. | `public/index.html`, `public/app/style.css`, `public/app/scene3d.js`, `public/app/main.js` |

---

## 2. Kết Quả Kiểm Chứng Định Lượng

| Hạng mục kiểm chứng | Kết quả | Chi tiết số đo |
|---|---|---|
| Kiểm tra cú pháp JS (`node --check`) | **PASS (5/5 tệp)** | `animPresets.js`, `scene3d.js`, `main.js`, `GraphGameEngineCore.mjs`, `compute_province_lifted_layout.mjs` — `exit 0` |
| Bộ test tự động (`npm test`) | **`101 / 101 PASS`** | `5` suites (`1.034,12 ms`), gồm Test 53 (bỏ quá cảnh đi ngang), Test 6 (UX/xu 3D/Biển Đông/CSS đa thiết bị), Test 7 (`34` tỉnh nổi `0` chồng lấn) |
| Kiểm toán bố cục 34 tỉnh (`compute_province_lifted_layout.mjs`) | **PASS (`0` chồng lấn)** | `totalProvinces = 34` · `overlaps = 0` · `minGap = 0.681` (`ha_tinh<->hue`) · `obsHits = 0` · `outBounds = 0` · `scale = 1.100–1.277×` |
| Mô phỏng kinh tế 10.000 ván (`simulate_economy.mjs`) | **`4 / 4 Gate-1 PASS`** | `56,26` bước/vòng (`44–58`) · `23,73` vòng/ván (`12–24,5`) · `29,83/34` tỉnh (`>= 22`) · chênh lệch 4 ghế **`1,44%`** (`<= 6,0%`) |
| Kiểm toán tài nguyên 3D (`audit_glb.mjs`) | **`12 / 12 GLB PASS`** | Tất cả GLB giữ nguyên chuẩn tris/dung lượng |
| Kiểm toán bản quyền (`audit_licenses.mjs --allow-pending`) | **`122 / 122 PASS`** | `29` mục thương mại hợp lệ, `93` mục `card/photo` chờ thay ảnh |
| Đóng gói tĩnh (`build_gh_pages.mjs --out dist-pages`) | **PASS** | `148` tệp (`8,86 MB`), bao gồm `dist-pages/data/province_lifted_layout.json` |
| Đồng bộ Obsidian Vault (`sync_vault.py --check`) | **PASS** | `exit 0` sau khi đồng bộ |

---

## 3. Đề Xuất Thay Đổi So Với Bản Gốc Để Thầy Nắm

1. **Bỏ thu phí quá cảnh 15 Xu khi đi ngang (`hubTransitFee: 15 -> 0`):** Theo phản hồi trực tiếp từ quá trình chơi thử của Thầy, các ô Đô thị Đầu tàu (`metro_hub`: `can_tho`, `tp_hcm`, `ha_noi`, `hai_phong`) không trừ 15 Xu khi người chơi chỉ đi lướt qua mà chỉ thu phí tham quan khi người chơi dừng chân đúng ô đó. Mô phỏng 10.000 ván xác nhận ván đấu vẫn giữ trọn độ cân bằng `4/4 Gate-1` (`1,44%` chênh lệch giữa 4 ghế).
2. **Phóng to & tách rời 34 mảnh tỉnh nổi trên sa bàn (`data/province_lifted_layout.json`):** Các tỉnh được phóng đại đồng đều (`1,045×`, phóng to toàn bản đồ `1,15×`, `strict_s_shape`) và giải tách khỏi mặt tiếp xúc để dù toàn bộ 34/34 tỉnh cùng nhô lên vẫn giữ đúng hình chữ S Việt Nam và khe thoáng tối thiểu `0,24` đơn vị, không cắt hay đè model 3D lên nhau hay lên Trống Đồng / Hoàng Sa / Trường Sa.

---

## 4. Bổ Sung Đợt 3.1 (`v4.6.3`) — Khung Bản Đồ Nhỏ Chuẩn Mini Việt Nam & Bố Cục 34 Tỉnh Nổi Chuẩn Chữ S

- **Chuẩn hóa khung Biển Đông mini (`#sovereignty-inset`, `viewBox="0 0 240 144"`):**
  - Trích trực tiếp đường bờ biển đất liền Việt Nam (`155` đỉnh) cùng Phú Quốc, Côn Đảo, Cát Bà, Cô Tô từ `data/vn_provinces_34_simplified.json` (`rawPolys` nguồn OSM + Natural Earth) thay cho nét vẽ tay trước đó (`public/index.html`).
  - Thay ký tự emoji cờ (dễ hiện chữ `VN` trên Windows/Edge) bằng icon cờ đỏ sao vàng SVG (`vn-flag-icon`), đặt 2 ngôi sao vàng 5 cánh và 2 nút `Q.đ. Hoàng Sa (Việt Nam)` / `Q.đ. Trường Sa (Việt Nam)` tách hoàn toàn sang vùng biển mở bên phải để không chạm đất liền ở cả desktop (`242px`), tablet (`218px`) lẫn mobile (`184px` / `182px` ngang) (`public/app/style.css`, nâng `?v=58`).
- **Tối ưu bố cục nổi 34 tỉnh giữ nguyên hình chữ S (`tools/compute_province_lifted_layout.mjs` v2.0.0):**
  - Sửa đúng tâm Trống Đồng `DRUM_CENTER = { x: 12.6, z: -12.6 }` khớp `public/app/scene3d.js`, nâng cấp hàm `segClosest` tìm khoảng cách cạnh–cạnh chính xác và thêm lực giữ vector cặp tỉnh láng giềng (`detectBaseNeighbors`) quanh tâm phóng đồng dạng `mapZoom = 1.15`, `liftScale = 1.045`.
  - Kết quả kiểm toán mới nhất: `totalProvinces = 34`, `mode = "strict_s_shape"`, `overlaps = 0`, `minGap = 0.24` (`dak_lak<->gia_lai`), `obsHits = 0`, `outBounds = 0`, `rmsShapeDev = 1.318`, `maxShift = 4.15`, `wellLimit = 18.85` (nằm trọn trong giếng biển `±18.95`).
  - Kiểm chứng lại sau chỉnh sửa cuối: `npm test` đạt **`101 / 101 PASS`** (`887,19 ms`), `audit_licenses.mjs --allow-pending` đạt **`122 / 122 PASS`**, `build_gh_pages.mjs --out dist-pages` xuất **`148` tệp (`8,87 MB`)**.
