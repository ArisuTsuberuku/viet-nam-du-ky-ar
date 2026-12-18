# Giấy Phép Mã Nguồn Mở & Tài Nguyên Bên Thứ Ba — Việt Nam Du Ký AR

Tệp này tổng hợp các thư viện, font chữ, dữ liệu và tài nguyên sử dụng trong dự án **Việt Nam Du Ký AR** (phục vụ mục `RV-023` và `RV-030`). Danh sách chi tiết từng tệp tài nguyên nằm trong [`data/asset_licenses.json`](data/asset_licenses.json) và được hiển thị ngay trong ứng dụng tại mục **📜 Ghi công & Giấy phép**.

---

## 1. Thư viện phần mềm & Font chữ (Đạt điều kiện thương mại)

| Thành phần | Phiên bản | Vị trí trong repo | Tác giả | Giấy phép |
|---|---|---|---|---|
| **Three.js** | `0.187.0` | `public/vendor/three/` | Three.js Authors | **MIT License** |
| **Be Vietnam Pro** | `1.0` | `art/fonts/BeVietnamPro-*.ttf` · `art/fonts/OFL.txt` | Gabriel Lam, Tony Le, Vietanh Nguyen (BetterGUI) | **SIL Open Font License 1.1** |
| **Express** | `^4.19.2` | `package.json` | TJ Holowaychuk & Express Contributors | **MIT License** |
| **CORS** | `^2.8.5` | `package.json` | Troy Goode & Contributors | **MIT License** |
| **Socket.IO** | `^4.7.5` | `package.json` | Guillermo Rauch & Socket.IO Contributors | **MIT License** |
| **@vercel/functions** | `^4.0.3` | `package.json` | Vercel Inc. | **Apache-2.0** |

> **Công cụ phát triển (chỉ chạy ở môi trường dựng ngoại tuyến, không đóng gói vào client):** Blender (GPL-3.0, xuất `.glb`), Python Pillow (MIT-CMU / HPND), NumPy (BSD-3-Clause).

---

## 2. Dữ liệu địa lý & Tài nguyên đạt điều kiện thương mại

- **Ranh giới 34 tỉnh thành Việt Nam (ODbL 1.0 + Public Domain):** `data/vn_provinces_34_simplified.json`, `public/proto/s_map_prototype.svg`, `public/assets/vietnam_relief_2048.webp`, `public/assets/vietnam_relief_bump_1024.webp`, `public/models/{board_tabletop_56,board_rokr_48,vietnam_provinces_34}.glb` — trích ranh giới nội tỉnh từ **OpenStreetMap (`relation/49915`, ODbL 1.0)** cắt theo đường bờ biển thực tế của **Natural Earth 1:10m Land & Minor Islands (Public Domain)** qua `tools/fetch_osm_provinces_34.py` + `tools/proto/build_s_map_svg.mjs`, phối hợp tọa độ công khai quần đảo Hoàng Sa & Trường Sa. **Ghi công bắt buộc:** `© OpenStreetMap contributors (ODbL 1.0); Natural Earth 1:10m Land (Public Domain)`.
- **5 tờ tiền trò chơi hư cấu (`Xu Đông Sơn`):** `public/assets/money/money_{10,20,50,100,500}.webp` — sinh hoàn toàn bằng script [`tools/generate_money_cards.py`](tools/generate_money_cards.py) dùng font `Be Vietnam Pro (OFL)`, không dùng hình tiền thật hay đơn vị `VNĐ`.
- **9 mô hình 3D tự dựng:** `board_terrain_s.glb` (sinh từ `data/board_graph.json` qua `build_sample_landmarks.py`), `bronze_drum_wheel.glb`, `houses_kit.glb`, `tokens.glb`, `cuc_bac.glb`, `ha_noi.glb`, `da_nang.glb`, `can_tho.glb`, `tp_hcm.glb` — dựng hoàn toàn bằng script Blender nội bộ.

---

## 3. Tài nguyên đang chờ hoàn thiện hồ sơ pháp lý (`commercialOk: false`)

Theo quy tắc minh bạch (`RV-023`), các mục hình ảnh dưới đây **chưa đủ bằng chứng cấp phép thương mại** và được ghi trung thực trong `data/asset_licenses.json` để nhóm học sinh và giáo viên hướng dẫn hoàn tất trước khi thương mại hoá:

1. **43 thẻ Canva (`public/assets/cards/*.webp`):** Cần học sinh mở lại từng trang thiết kế trên Canva phân loại rõ ảnh nào là `canva-stock` (Canva Content License), `canva-ai` (không thuộc Canva Content License), hay ảnh ngoài cần thay thế.
2. **8 bưu thiếp ô đặc biệt (`public/assets/cards/{go_khoi_hanh,co_hoi,khi_van,thue_di_san,thue_thu_nhap,ben_pha_cho_gio,lo_chuyen_pha,tram_dung_nghi_cao_toc}.webp`):** Khung tem do nhóm tự dựng, nhưng ảnh nền di sản bên phải chưa có hồ sơ nguồn gốc/giấy phép → cần xác minh hoặc thay bằng ảnh tự chụp / CC0 / CC BY.
3. **42 ảnh ô vuông (`public/assets/tiles/*.webp`):** Ảnh địa danh các tỉnh/sân bay/điểm cực chưa ghi nguồn gốc → cần thay bằng ảnh tự chụp, tranh vẽ hoặc ảnh CC0 / CC BY có ghi công.
