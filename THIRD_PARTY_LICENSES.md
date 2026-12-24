# Giấy Phép Mã Nguồn Mở & Tài Nguyên Bên Thứ Ba — Việt Nam Du Ký AR

Tệp này tổng hợp các thư viện, font chữ, dữ liệu và tài nguyên sử dụng trong dự án **Việt Nam Du Ký AR** (phục vụ mục `RV-023` và `RV-030`). Danh sách chi tiết từng tệp tài nguyên nằm trong [`data/asset_licenses.json`](data/asset_licenses.json) và được hiển thị ngay trong ứng dụng tại mục **📜 Ghi công & Giấy phép**.

---

## 1. Thư viện phần mềm & Font chữ (Đạt điều kiện thương mại)

| Thành phần | Phiên bản | Vị trí trong repo | Tác giả | Giấy phép |
|---|---|---|---|---|
| **Three.js** | `0.187.0` | `public/vendor/three/` | Three.js Authors | **MIT License** |
| **meshoptimizer (bộ giải nén)** | `three/examples 0.187.0` | `public/vendor/three/addons/libs/meshopt_decoder.module.js` | Arseny Kapoulkine | **MIT License** |
| **Be Vietnam Pro** | `1.0` | `art/fonts/BeVietnamPro-*.ttf` · `art/fonts/OFL.txt` | Gabriel Lam, Tony Le, Vietanh Nguyen (BetterGUI) | **SIL Open Font License 1.1** |
| **Express** | `^4.19.2` | `package.json` | TJ Holowaychuk & Express Contributors | **MIT License** |
| **CORS** | `^2.8.5` | `package.json` | Troy Goode & Contributors | **MIT License** |
| **Socket.IO** | `^4.7.5` | `package.json` | Guillermo Rauch & Socket.IO Contributors | **MIT License** |
| **js-aruco2** | `2.0.0` | `public/ar/vendor/js-aruco2/` (chỉ trang thử `/ar`) | Damiano Falcioni, Juan Mellado | **MIT License** |
| **qrcode-generator** | `2.0.4` | `tools/print/vendor/qrcode.mjs` (chỉ dùng khi xuất bản in) | Kazuhiko Arase | **MIT License** |
| **@vercel/functions** | `^4.0.3` | `package.json` | Vercel Inc. | **Apache-2.0** |

> **Công cụ phát triển (chỉ chạy ở môi trường dựng ngoại tuyến, không đóng gói vào client):** Blender (GPL-3.0, xuất `.glb`), Python Pillow (MIT-CMU / HPND), NumPy (BSD-3-Clause).

---

## 2. Dữ liệu địa lý & Tài nguyên đạt điều kiện thương mại

- **Ranh giới 34 tỉnh thành Việt Nam (ODbL 1.0 + Public Domain):** `data/vn_provinces_34_simplified.json`, `public/proto/s_map_prototype.svg`, `public/icons/*`, `public/favicon.ico`, `public/assets/vietnam_relief_2048.webp`, `public/assets/vietnam_relief_bump_1024.webp`, `public/models/{board_tabletop_56,board_rokr_48,vietnam_provinces_34}.glb` — trích ranh giới nội tỉnh từ **OpenStreetMap (`relation/49915`, ODbL 1.0)** cắt theo đường bờ biển thực tế của **Natural Earth 1:10m Land & Minor Islands (Public Domain)** qua `tools/fetch_osm_provinces_34.py` + `tools/proto/build_s_map_svg.mjs`, phối hợp tọa độ công khai quần đảo Hoàng Sa & Trường Sa. **Ghi công bắt buộc:** `© OpenStreetMap contributors (ODbL 1.0); Natural Earth 1:10m Land (Public Domain)`.
- **Bản đồ giữa bàn in (`art/print/ban_do_nen.jpg`, `ban_do_net.json`, `public/ar/ban_in.webp`):** độ cao và độ sâu từ **Terrain Tiles** của Mapzen trên AWS (SRTM, GMTED2010 của USGS; ETOPO1 của NOAA; phạm vi công cộng), đường bờ biển, sông, hồ **Natural Earth 1:10m (Public Domain)**, ranh giới tỉnh **OpenStreetMap (ODbL 1.0)**. Dựng bằng `tools/print/build_print_map.py`. Ghi công được in ở mép dưới tờ bàn và mặt sau thẻ hướng dẫn.
- **5 tờ tiền trò chơi hư cấu (`Xu Đông Sơn`):** `public/assets/money/money_{10,20,50,100,500}.webp` — sinh hoàn toàn bằng script [`tools/generate_money_cards.py`](tools/generate_money_cards.py) dùng font `Be Vietnam Pro (OFL)`, không dùng hình tiền thật hay đơn vị `VNĐ`.
- **9 mô hình 3D lõi tự dựng:** `board_terrain_s.glb` (sinh từ `data/board_graph.json` qua `build_sample_landmarks.py`), `bronze_drum_wheel.glb`, `houses_kit.glb`, `tokens.glb`, `cuc_bac.glb`, `ha_noi.glb`, `da_nang.glb`, `can_tho.glb`, `tp_hcm.glb` — dựng hoàn toàn bằng script Blender nội bộ.
- **3 công trình Đợt 1 tự dựng sạch hoàn toàn bằng Blender 5.1.2 (`Internal-Project`, `commercialOk: true`):** `public/models/specials/cuc_bac.glb` (Cột Cờ Lũng Cú), `public/models/landmarks/da_nang_l3.glb` (Chùa Cầu Hội An), `public/models/landmarks/tp_hcm_l1.glb` (Chợ Bến Thành).
- **3 công trình kiến trúc Đợt 1 từ Sketchfab (`CC BY 4.0`, chuẩn hóa & ghép cảnh quan trong Blender 5.1.2):**
  - `public/models/landmarks/ha_noi_l1.glb` — *"Chua_mot_cot"* by **pmquang87** (https://sketchfab.com/3d-models/chua-mot-cot-163964f2b42543e098118939029af406), licensed under **CC BY 4.0**.
  - `public/models/landmarks/ha_noi_l3.glb` — *"Tháp Rùa - Turtle Tower on Hoan Kiem Lake"* by **minhduc26119931** (https://sketchfab.com/3d-models/thap-rua-turtle-tower-on-hoan-kiem-lake-a22adcd051914e2e911debf0730cab28), licensed under **CC BY 4.0** (ghép cùng Gò Rùa & Cầu Thê Húc dựng nội bộ trong Blender 5.1.2).
  - `public/models/landmarks/tp_hcm_l2.glb` — *"Dinh Doc Lap Independence Palace"* by **Hoàng Huy** (https://sketchfab.com/3d-models/dinh-doc-lap-independence-palace-2c4905c6a1fd4fb18981886a77ba4fa9), licensed under **CC BY 4.0**.
- **10 khối tượng đài dựng lại ngày 22/12/2026 (`scripts/blender/statue_sculpt/`, `build_statue_scenes.py`):**
  - Cơ thể người gốc: **MakeHuman** base mesh, morph targets và rig (http://www.makehumancommunity.org), **CC0 1.0**, dùng cho `nghe_an_l2`, `phu_tho_l2`, `lai_chau_l3`, `hai_phong_l3`, `quang_ngai_l3`, `dien_bien_l3`, `dong_nai_l2`, `ha_tinh_l3`.
  - Đầu tượng của `nghe_an_l2.glb`, `phu_tho_l2.glb`, `lai_chau_l3.glb` — *"TUONG+BAC+HO"* by **vanchonxxx13** (https://sketchfab.com/3d-models/tuongbacho-08d6a987c39b4bc0849f3be7e274dc97), licensed under **CC BY 4.0** (đã chỉnh sửa).
  - `gia_lai_l2.glb` — *"Trần Hưng Đạo"* by **WaitingPony750** (https://sketchfab.com/3d-models/tran-hung-ao-fd66a9b3221f4711bd9e3d4120250af4), licensed under **CC BY 4.0** (đã chỉnh sửa thành tượng Quang Trung).
  - `tay_ninh_l3.glb` — *"1997.11 Standing Bodhisattva"* by **Cleveland Museum of Art** (https://sketchfab.com/3d-models/199711-standing-bodhisattva-1a57a0d6609145b486ed5b1d3e9ec7fb), **CC0** (đã chỉnh sửa).
  - `da_nang_l2.glb` — *"1997.11 Standing Bodhisattva"* by **Cleveland Museum of Art** (https://sketchfab.com/3d-models/199711-standing-bodhisattva-1a57a0d6609145b486ed5b1d3e9ec7fb), **CC0** (đã chỉnh sửa).
- **9 khối núi đá dựng lại ngày 22/12/2026 (`scripts/blender/statue_sculpt/terrains.py`):** `ninh_binh_l3`, `thai_nguyen_l3`, `cao_bang_l3`, `lai_chau_l2`, `quang_ninh_l2`, `thanh_hoa_l1`, `quang_tri_l3`, `lao_cai_l3`, `cuc_dong` sinh bằng mã, không còn dùng mẫu đá, thuyền, cây của Sketchfab. Ngoại lệ duy nhất:
  - Tượng Phật của `lao_cai_l3.glb` — *"3D model of a seated Buddha statue"* by **FrandProductions** (https://sketchfab.com/3d-models/3d-model-of-a-seated-buddha-statue-a98a99cf814842acbaa3c2497581ecb5), licensed under **CC BY 4.0** (đã cắt đế, giảm lưới, đổi màu đồng).
- **7 công trình biểu tượng Mức 1 Nhóm 1 dựng mới hoàn toàn ngày 22/12/2026 (`scripts/blender/build_arch_scenes_m1.py` + `scripts/blender/statue_sculpt/make_textures.py`, `Internal-Project`, `commercialOk: true`):** `ha_noi_l2` (Khuê Văn Các & Giếng Thiên Quang, thay thế mẫu Sketchfab cũ), `hue_l3` (Ngọ Môn & Lầu Ngũ Phụng), `khanh_hoa_l2` (Tháp Trầm Hương, không còn dùng prop cây cọ Sketchfab), `lam_dong_l3` (Quảng trường Lâm Viên), `hai_phong_l1` (Nhà hát lớn Hải Phòng), `quang_ngai_l1` (Nhà thờ gỗ Kon Tum), `bac_ninh_l2` (Tháp Hòa Phong & Tiền Đường Chùa Dâu).
- **41 công trình Mức 1 Đợt 2–4 (22 khối) & Mức 2 (19 khối) dựng mới hoàn toàn bằng mã ngày 22/12/2026 (`scripts/blender/build_arch_scenes_m1_d2.py`, `m1_d3.py`, `m1_d4.py`, `build_arch_scenes_m2.py`, `Internal-Project`, `commercialOk: true`):** Dựng thuần trong Blender 5.1.2 đối chiếu ảnh thật sau rà soát `RV-045` (gỡ bỏ toàn bộ prop Sketchfab cũ, kể cả `da_nang_l2.glb` và `tp_hcm_l3.glb`), kèm **28 công trình Mức 3** tinh chỉnh hình khối & vật liệu trong `scripts/blender/build_batch*.py` (giữ nguyên ghi công prop Sketchfab `CC BY 4.0` nơi còn dùng).

---

## 3. Tài nguyên đang chờ hoàn thiện hồ sơ pháp lý (`commercialOk: false`)

Theo quy tắc minh bạch (`RV-023`), các mục hình ảnh dưới đây **chưa đủ bằng chứng cấp phép thương mại** và được ghi trung thực trong `data/asset_licenses.json` để nhóm học sinh và giáo viên hướng dẫn hoàn tất trước khi thương mại hoá:

1. **43 thẻ Canva (`public/assets/cards/*.webp`):** Cần học sinh mở lại từng trang thiết kế trên Canva phân loại rõ ảnh nào là `canva-stock` (Canva Content License), `canva-ai` (không thuộc Canva Content License), hay ảnh ngoài cần thay thế.
2. **8 bưu thiếp ô đặc biệt (`public/assets/cards/{go_khoi_hanh,co_hoi,khi_van,thue_di_san,thue_thu_nhap,ben_pha_cho_gio,lo_chuyen_pha,tram_dung_nghi_cao_toc}.webp`):** Khung tem do nhóm tự dựng, nhưng ảnh nền di sản bên phải chưa có hồ sơ nguồn gốc/giấy phép → cần xác minh hoặc thay bằng ảnh tự chụp / CC0 / CC BY.
3. **42 ảnh ô vuông (`public/assets/tiles/*.webp`):** Ảnh địa danh các tỉnh/sân bay/điểm cực chưa ghi nguồn gốc → cần thay bằng ảnh tự chụp, tranh vẽ hoặc ảnh CC0 / CC BY có ghi công.
