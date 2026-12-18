# Báo Cáo Đợt 2 (18/12/2026): Chốt Ranh Giới OSM (`ODbL-1.0`), Bộ Thẻ Canva `DAHeDhD1c-4`, Vercel `vietnamduky.vercel.app` & Nhân Bản `Viet_Nam_Du_Ky_AR`

> **Dự án:** Việt Nam Du Ký AR — Sa Bàn Đa Nhánh Chữ S (`KN-AR · v4.6.1`)  
> **Người thực hiện:** Antigravity Orchestrator (Gemini 4 Neon High) · **Máy:** `MSI`  
> **Kho lưu trữ cũ (giữ chờ Thầy xoá):** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Monopoly Việt`  
> **Kho lưu trữ mới (đã nhân bản):** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`

---

## 1. Tóm tắt Kết quả Đạt được

| Hạng mục | Đầu việc đã hoàn tất | Kết quả / Số liệu kiểm chứng |
|---|---|---|
| **1. Ranh giới OSM + Natural Earth (`RV-030`, `RV-023`)** | Thay thế nguồn `Free-GIS-Data` chưa rõ phép bằng **OpenStreetMap `relation/49915` (`ODbL-1.0`)** lọc sạch `34/34` `admin_level=4`, cắt phần phình ranh giới biển 12 hải lý phía Tây `110.5°E` bằng **Natural Earth 1:10m (`Public Domain`)** trong `tools/fetch_osm_provinces_34.py`; tái tạo bản đồ địa hình & model Blender 3D | `tools/proto/build_s_map_svg.mjs`: `34` tỉnh, `56` nodes, `1.513` vertices, `minGap = 0,350`, **`ĐẠT 100% RÀNG BUỘC 2D!`**; `vietnam_relief_2048.webp` (`296,8 KB`), `vietnam_relief_bump_1024.webp` (`33,6 KB`); `audit_glb.mjs`: **`12/12 PASS`**; `audit_licenses.mjs --allow-pending`: **`29/122` `commercialOk: true`** (**`0` mục GIS/model còn chờ**, chỉ còn `93` ảnh/thẻ `card: 51, photo: 42`) |
| **2. Bộ thẻ Canva 56 trang (`DAHeDhD1c-4`)** | Nhân bản `DAHd9EkS1Ck` → **`DAHeDhD1c-4`** (`[v4.6] Việt Nam Du Ký AR — Full Bộ Thẻ & Tiền Xu Đông Sơn`, link xem: `https://www.canva.com/d/3XfnuLqxAIDkP3M`); chuyển đổi đủ 56 trang sang `"Việt Nam Du Ký AR"`, `"Xu Đông Sơn"`, `"Thẻ Hành Trình"`, `"Thẻ Lễ Hội"`, `"Bến Phà Chờ Gió"`, `"Vé Ưu Tiên Qua Phà"`; sửa 4 lỗi ngắt dòng `\n` & tràn chữ (sân bay, bìa bộ thẻ, bìa sách); xuất PNG trang `1..43` → WebP | `tools/import_canva_cards_webp.py`: xuất đủ **`43` thẻ `.webp` (`2.671,9 KB`)** vào `public/assets/cards/`; giữ `5` tờ tiền tự sinh `public/assets/money/money_*.webp`; cập nhật tham chiếu `DAHeDhD1c-4` trong `data/asset_licenses.json` (giữ `commercialOk: false` chờ thay ảnh gốc bên trong thẻ) |
| **3. Tự cấu hình Vercel & Đồng bộ Web Online** | Gắn trực tiếp tên miền **`vietnamduky.vercel.app`** (`verified: true`) cho dự án `motvongvietnam` (`prj_a6GEklkLM0gdhH4fnCbcqPEBTuL5`), thêm chuyển hướng `permanent` từ `motvongvietnam.vercel.app` → `vietnamduky.vercel.app` trong `vercel.json`, bật `commandForIgnoringBuildStep` bỏ qua nhánh `gh-pages`, cập nhật `README.md` | `npm test`: **`98 / 98 PASS`**; `simulate_economy.mjs`: **`4 / 4 Gate-1 PASS`** (`1,44%`); `dist-pages`: **`147` files / `8,82 MB`**; GitHub `main` `7d0586a` & `gh-pages` `2046032`; Vercel `dpl_8Ah3MmM1aEqAD4VwbaKPfHGB3SWz` `READY` (`gh-pages` tự động `CANCELED`); `web_fetch_vercel_url`: `https://motvongvietnam.vercel.app/` → **`308 Permanent Redirect`** → `https://vietnamduky.vercel.app/` (`200 OK`, `Việt Nam Du Ký`, `Xu`), `/api/health` → **`200 OK`** (`region: sin1`, `store: firebase-rtdb`), `brand.json` & `da_nang.webp` `200 OK`. *(Kiểm thử Chrome DevTools trực quan chưa chạy vì Chrome chưa bật `chrome://inspect/#remote-debugging`, `DevToolsActivePort ENOENT`.)* |
| **4. Nhân bản Thư mục Dự án Mới** | Nhân bản sạch sang **`...\Viet_Nam_Du_Ky_AR`** (`robocopy /E /XD node_modules __pycache__`), cài mới `npm install --include=dev`, chạy lại kiểm định độc lập trong thư mục mới; giữ nguyên `Monopoly Việt` ngoài vùng chạm | `robocopy`: **`741 / 741` file (`3,058 GB`, `FAILED: 0`, mã thoát `1`)**; kiểm thử ngay trong `Viet_Nam_Du_Ky_AR`: `npm test` **`98 / 98 PASS`**, `audit_glb.mjs` **`12 / 12 PASS`**, `audit_licenses.mjs --allow-pending` **`122 / 122`** (`29` verified / `93` pending), `sync_vault.py --check` **`35 / 35`** khớp 100% |

---

## 2. Chi tiết Kỹ thuật Ranh giới OSM & Canva `DAHeDhD1c-4`

### 2.1. Pipeline tái tạo ranh giới thẩm mĩ & chuẩn pháp lí (`RV-030`)
- **Script nguồn mở tái lập được:** [`tools/fetch_osm_provinces_34.py`](tools/fetch_osm_provinces_34.py) gọi Nominatim `osm.org` với cache cục bộ tại `D:\Dev_Cache\viet-nam-du-ky-ar\osm_provinces_nominatim_cache.json` (`polygon_threshold=0.0008`), kết hợp `ne_10m_land.geojson` + `ne_10m_minor_islands.geojson` (`Natural Earth 1:10m · Public Domain`) cắt sạch đa giác vùng biển 12 hải lý phía Tây `110.5°E` bằng `shapely`, tách giữ **Hoàng Sa (`10` đảo → `da_nang`)** và **Trường Sa (`16` đảo → `khanh_hoa`)**.
- **Độ gọn hình học & Blender 3D:**
  - `board_tabletop_56.glb`: `12.166 / 36.000 tris`, `461,8 KB` (`PASS`).
  - `board_rokr_48.glb`: `11.638 / 22.000 tris`, `435,2 KB` (`PASS`).
  - `vietnam_provinces_34.glb`: `17.012 / 18.000 tris`, `488,3 KB` (`PASS`).
  - `board_terrain_s.glb`: `2.562 / 18.000 tris`, `49,9 KB` (`PASS`).

### 2.2. Những điểm đã làm sạch trong Canva `DAHeDhD1c-4`
- Toàn bộ 34 trang tỉnh + 4 sân bay + 4 Điểm Cực chuyển đơn vị từ `k` sang **`Xu`** (giữ nguyên tên địa danh lịch sử như `Nhà Tù Sơn La & Cây Đào Tô Hiệu` hay `Côn Đảo`).
- Toàn bộ 4 trang lưới thẻ hành động (trang `45..48`) đổi tiêu đề sang **`Thẻ Lễ Hội` / `Thẻ Hành Trình`**, thay `đồng` → `Xu`, thay các tình huống nhạy cảm với học sinh (`VÀO TÙ`, `Lệnh bắt phu`, `Trốn vé tham quan`, `Kim Bài Miễn Tử`, `THOÁT TÙ MIỄN PHÍ`) sang chủ đề trải nghiệm di sản & giao thông an toàn (`BẾN PHÀ CHỜ GIÓ`, `VÉ ƯU TIÊN QUA PHÀ`, `Gặp gió lớn tại cảng`, `Quên đặt vé trước`).
- Toàn bộ 5 tờ tiền in (trang `52..56`) đổi sang **`VIỆT NAM DU KÝ AR · 34 TỈNH THÀNH`** và **`XU ĐÔNG SƠN · NGÂN HÀNG DI SẢN`**, gỡ bỏ `MONOPOLY`, `VNĐ`, `NGHÌN ĐỒNG`.

---

## 3. VIỆC CỦA THẦY SAU PHIÊN

1. Mở lại **Antigravity** tại thư mục dự án mới:
   `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`
2. Trong dự án **Claude**, cấp lại quyền truy cập cho thư mục mới **`...\Viet_Nam_Du_Ky_AR`**.
3. Khi đã mở Antigravity ở thư mục mới và kiểm tra mọi thứ ổn định, Thầy có thể **tạm dừng OneDrive rồi xoá thư mục cũ `Monopoly Việt`**.
4. Nếu muốn Agent chụp ảnh kiểm thử trực quan trên `https://vietnamduky.vercel.app/`, mở Google Chrome và bật remote debugging tại `chrome://inspect/#remote-debugging`.
5. Các nội dung hình ảnh bên trong `93` mục `commercialOk: false` (`51` thẻ + `42` ảnh) giao học sinh thay thế dần bằng ảnh tự chụp / nguồn CC0–CC BY có ghi công trước khi mang đi thi cấp quốc gia / thương mại hóa.
