# 08 — Kế Hoạch & Lịch Trình Sản Xuất Đầy Đủ 122 Mô Hình 3D Chuẩn (Đợt 0 → Đợt 7)

> **Ngày phê duyệt:** 19/12/2026 · **Chủ dự án & Người duyệt:** Thầy Vũ Hoàng Linh  
> **Nguyên tắc thẩm mỹ tối thượng:** *"Làm mô hình giống thật nhất theo ảnh thực tế ngoài đời, không làm sơ sài cho có. Mục tiêu giúp học sinh trải nghiệm địa lí và lịch sử thật qua sa bàn 3D & AR."*  
> **Tài liệu liên quan:** [`docs/03-quy-chuan-3d-blender-webgl.md`](03-quy-chuan-3d-blender-webgl.md) · [`docs/05-ke-hoach-tai-thiet-ke-v4.md`](05-ke-hoach-tai-thiet-ke-v4.md) · [`docs/07-nghien-cuu-nano-banana-sa-ban-va-dia-hinh-blender.md`](07-nghien-cuu-nano-banana-sa-ban-va-dia-hinh-blender.md) · [`data/model_production_tracker.json`](../data/model_production_tracker.json)

---

## 1. Kiểm Kê Tổng Khối Lượng: **122 Mô Hình 3D**

| Nhóm mô hình | Số lượng | Thành phần chi tiết (theo `data/landmarks_lore.json`) | Đường dẫn xuất chuẩn |
|---|---:|---|---|
| **A. 4 Ô Góc Bàn Cờ** | `4` | Cổng Khởi Hành (`go_khoi_hanh`), Bến Phà Chờ Gió (`ben_pha_cho_gio`), Trạm Dừng Nghỉ Cao Tốc (`tram_dung_nghi_cao_toc`), Trạm Lỡ Chuyến Phà (`lo_chuyen_pha`) | `public/models/specials/<id>.glb` |
| **B. 4 Điểm Cực Tổ Quốc** | `4` | Cột Cờ Lũng Cú (`cuc_bac`), Mũi Cà Mau (`cuc_nam`), Mốc A Pa Chải (`cuc_tay`), Mũi Đôi (`cuc_dong`) | `public/models/specials/<id>.glb` |
| **C. 4 Sân Bay Quốc Tế** | `4` | Nội Bài (`sb_noi_bai`), Đà Nẵng (`sb_da_nang`), Cam Ranh (`sb_cam_ranh`), Tân Sơn Nhất (`sb_tan_son_nhat`) | `public/models/specials/<id>.glb` |
| **D. 4 Quân Cờ + 4 Phương Tiện** | `8` | 4 Quân cờ bản sắc Việt Nam + Xe máy, Ô tô, Thuyền, Máy bay | `public/models/specials/<id>.glb` & `tokens.glb` |
| **E. 34 Tỉnh × 3 Cấp Địa Danh** | `102` | `L1` Khởi đầu (`34`) · `L2` Biểu tượng mở rộng (`34`) · `L3` Kỳ quan Lồng kính (`34`) | `public/models/landmarks/<province_id>_l<1..3>.glb` |
| **Tổng cộng** | **`122`** | — | **Theo dõi tại `data/model_production_tracker.json`** |

---

## 2. Quy Chuẩn Kỹ Thuật 2 Tầng LOD & Hệ Tọa Độ Chuẩn

### 2.1. Quy ước trục, tâm & kích thước khớp Lồng Kính bàn cờ + Sa bàn lõi (`CORE_MAIN`)
- **Hệ trục Blender (`bpy`):** `+Z` hướng lên trên, **`-Y` là mặt chính diện** (khi xuất glTF `export_yup=True` thành `+Z` quay ra ngoài cạnh bàn cờ), đáy mô hình đặt chính xác tại **`Z = 0.0`**, tâm ngang **`(0.0, 0.0)`**.
- **Phân tách bắt buộc 2 nhóm node trong cùng 1 tệp `.glb`:**
  - `CORE_MAIN`: Khối kiến trúc chính, dùng cho cả **Ô đất (bản đầy đủ)** và **Sa bàn 3D trung tâm (bản lõi tinh gọn khớp vào 3 ô tăng dần `L1 < L2 < L3` trong phần đất liền từng tỉnh)**.
  - `ENV_SURROUND`: Bệ đá/quảng trường, hồ sen, bờ kênh, vạch đường, cây cối xung quanh — tự động bật ở **Ô đất Lồng Kính** (mỗi ô chỉ hiện duy nhất `1` model ứng với Stage hiện tại) và tự động ẩn trên **Sa bàn Chữ S** để dành diện tích cho `3` kỳ quan cùng đứng gọn trên tỉnh.
- **Kích thước tối đa lọt khít Lồng Kính (`1.88 × 1.54 × 1.62`):**
  - **Ô thường (Tỉnh / Điểm Cực / Sân Bay):** Ngang `W (X) <= 1.66 m`, Sâu `D (Y_bl) <= 1.36 m`, Cao `H (Z_bl) <= 1.52 m`. Phân tầng chiều cao theo cấp: `L1: 0.85–1.25 m`, `L2: 1.05–1.40 m`, `L3 / Điểm Cực: 1.25–1.52 m`.
  - **Ô góc (`go_khoi_hanh`, `ben_pha_cho_gio`, `tram_dung_nghi_cao_toc`, `lo_chuyen_pha`):** `W <= 1.90 m, D <= 1.90 m, H <= 1.80 m`.

### 2.2. Ngân sách 2 Tầng LOD (Cân bằng Giống Thật & 60 FPS Mobile/Tablet)
| Tầng hiển thị | Mục đích | Tam giác tối đa | Dung lượng `.glb` | Định dạng & Texture |
|---|---|---:|---:|---|
| **`LOD_BOARD` (Mặc định trên bàn cờ & sa bàn)** | Tải động theo từng ô/tỉnh đã mua, giữ 60 FPS trên điện thoại & iPad | **`<= 12.000 tris`** *(kiến trúc chuẩn)* | **`<= 450 KB`** | `.glb` chuẩn glTF 2.0 + texture **`WebP <= 512×512`**, không yêu cầu decoder phụ |
| **`LOD_INSPECT` (Ngắm 360° & AR cận cảnh)** | Tải lười khi bấm xem chi tiết 360° / AR rồi `.dispose()` khi đóng | `8.000 – 25.000 tris` | `<= 1.000 KB` | Texture `1024×1024 WebP`, Bake Normal + AO |

---

## 3. Chiến Lược Kết Hợp Công Cụ 3D Miễn Phí & Blender (Sạch Bản Quyền)

| Công cụ | Hạn mức Free thực tế | Phân luồng áp dụng | Quy tắc bản quyền (`data/asset_licenses.json`) |
|---|---|---|---|
| **Sketchfab API (`CC BY` / `CC0`) + 3D Warehouse (`tools/fetch_sketchfab_landmark.py`)** | **Miễn phí tải `.glb` chuẩn qua Token cá nhân** | **Luồng ưu tiên 0 (~35–45% · 43–55 / 122 model):** Toàn bộ công trình di tích nổi tiếng đã có bản kiến trúc thật sẵn trên Sketchfab/3D Warehouse | **Chỉ nhận `price=null` + `CC BY / CC BY-SA / CC0` (`commercialOk: true`)**, lọc sạch tài khoản spam SEO, duyệt bắt buộc ảnh thumbnail & 4 góc trước khi đưa vào `public/models/`; ghi công đầy đủ tác giả & URL vào `asset_licenses.json` + `THIRD_PARTY_LICENSES.md` |
| **Blender 5.1.2 (`bpy` + Bộ Kitbash Kiến trúc Việt)** | **Không giới hạn (Local)** | **Luồng 1 (~30–40% · 36–48 / 122 model):** Các công trình đặc thù Việt Nam chưa có trên kho mở (Chùa Cầu, Chợ Bến Thành, Cột cờ Lũng Cú, 4 Ô Góc, 4 Sân bay, đế cảnh quan) & chuẩn hóa sạch toàn bộ model tải về (`normalize_landmark.py`) | **100% tự dựng (`tu-ve`, `commercialOk: true`)**, khai báo rõ là tài sản do nhóm thiết kế bằng Blender |
| **Hunyuan3D / Meshy (`CC BY 4.0`) + Blender Hybrid** | **HF Spaces (Free GPU) / Meshy 10 lượt/tháng** | **Luồng 2 (~20–30% · 24–36 / 122 model):** Tượng đài, phù điêu, hang động, thuyền ghe không có mô hình sẵn | Hậu kỳ retopo, chuẩn hóa kích thước & texture sạch trong Blender (`normalize_landmark.py`), ghi công đầy đủ nếu dùng Meshy Free (`CC BY 4.0`) |
| **Tripo 3D (Gói Free)** | `~200–300 credits/tháng` | **Chỉ dùng làm Blockout tham khảo hình khối** khi phác thảo | Gói Free chưa cấp quyền thương mại trọn gói → **không đưa file xuất thô vào bản phát hành**, phải dựng lại sạch trên Blender |

---

## 4. Kế Hoạch Thu Thập Ảnh Tham Chiếu & Quy Trình 5 Bước Chuẩn Hóa

### 4.1. Thu thập ảnh thật (`art/references/landmarks/<id>/`)
- Lưu ngoài `public/` để không tăng dung lượng gói Web/Pages.
- Nguồn ưu tiên:
  1. **Wikimedia Commons API (`tools/fetch_landmark_refs.py`)**: tự động tải 2–3 ảnh màu sắc nét (`CC0`, `Public Domain`, `CC BY`, `CC BY-SA`) theo từ khóa của từng công trình, lưu kèm `source.json` (URL, tác giả, giấy phép) — đồng thời tái dùng các ảnh đạt `CC0`/`CC BY` để thay dần các ảnh thẻ bưu thiếp đang chờ xác minh bản quyền.
  2. **Ảnh tự chụp của Thầy & Học sinh**: bổ sung cho địa phương gần, đạt 100% sở hữu trực tiếp.
- Trước khi chạy AI Image-to-3D, tách nền ảnh góc nghiêng 3/4 bằng `rembg` thành `input_clean.png` (không dây điện, không du khách che công trình).

### 4.2. Quy trình 5 bước sản xuất 1 model
1. **Bước 1 — Thu & xem ảnh thật (`3–5 phút`):** Tải `ref_01..03.jpg` và đối chiếu trực tiếp tỷ lệ tầng, mái, cột, màu gạch/ngói.
2. **Bước 2 — Thu nguồn Sketchfab `CC BY` hoặc dựng khối Blender (`15–30 phút`):** Tìm & tải bằng `tools/fetch_sketchfab_landmark.py` (duyệt ảnh thumbnail trước, loại rác SEO) hoặc dựng sạch bằng `kitbash_vn_arch.py` + Blender 5.1.2 (kết hợp Hunyuan3D/Meshy khi cần).
3. **Bước 3 — Chuẩn hóa tự động (`scripts/blender/normalize_landmark.py`):** Căn đáy `Z = 0.0`, xóa nền/skybox thừa (`--drop-names`), bỏ UV thừa & hàn đỉnh trùng (`remove_doubles`), decimate về `<= 11.800 tris`, ghép đế cảnh quan (`pond|stone|plaza|plaza_compact|hoan_kiem`), nén WebP `<= 440 KB`, xuất `.glb`.
4. **Bước 4 — Render 4 góc & Kiểm duyệt trực quan (`scripts/blender/render_landmark_preview.py`):** Xuất ảnh 4 góc + bảng đối chiếu ảnh thật (`contact sheet`) trong `art/previews/landmarks/`, kiểm tra trực tiếp bằng mắt; chưa đạt thì sửa ngay.
5. **Bước 5 — Kiểm toán & Lên bàn cờ (`audit_glb.mjs`, `audit_licenses.mjs`, `build_landmark_manifest.mjs`):** Đạt 100% các cổng kiểm toán, nạp lazy-load lên game và kiểm tra trên trình duyệt.

---

## 5. Lịch Trình Tạo Mô Hình Đầy Đủ (8 Đợt · 10 Tuần — Trọn 122 Model)

> - **Nhịp Thầy + AI (~12–15 model/tuần):** Hoàn tất trọn bộ trong **10 tuần**.
> - **Nhịp có nhóm 3–4 học sinh phụ trách thu ảnh & tách nền theo cụm vùng:** Rút ngắn còn **5–6 tuần**.

| Đợt | Thời gian dự kiến | Phạm vi sản xuất | Số model | Cột mốc nghiệm thu |
|---|---|---|---:|---|
| **Đợt 0** | **Tuần 1** | Hạ tầng Lazy-Load `scene3d.js` + `fetch_landmark_refs.py` + `normalize_landmark.py` + `render_landmark_preview.py` + `kitbash_vn_arch.py` + `build_landmark_manifest.mjs` | `0` *(hạ tầng)* | Bộ công cụ chạy thông suốt; tỉnh chưa có model vẫn giữ fallback an toàn, `0` lỗi 404 |
| **Đợt 1 (Mẫu Vàng · M3)** | **Tuần 2** | **Đã hoàn tất 9 công trình chuẩn thật (`5` Sketchfab `CC BY` + `4` Blender):** `cuc_bac`, `ha_noi_l1..l3`, `da_nang_l2..l3`, `tp_hcm_l1..l3` → mở rộng trọn **20 model lõi** (4 Góc, 4 Cực, 4 Sân Bay, 4 Quân cờ, 4 Phương tiện) + phần còn lại của **4 tỉnh 3 miền** (`da_nang_l1`, `quang_tri_l1..l3`) | **`32`** | Đạt `100%` độ nhận diện thật đối chiếu ảnh Wikimedia, chạy mượt trên sa bàn & hốc lồng kính |
| **Đợt 2** | **Tuần 3–4** | **Đồng Bằng Sông Hồng & Trung Du (6 tỉnh):** `hai_phong`, `quang_ninh`, `ninh_binh`, `bac_ninh`, `hung_yen`, `phu_tho` | **`18`** | Khép kín cụm Bắc Bộ đồng bằng – vịnh di sản (`50 / 122`) |
| **Đợt 3A** | **Tuần 5** | **Tây Bắc (4 tỉnh):** `lao_cai`, `dien_bien`, `lai_chau`, `son_la` | **`12`** | Khép kín vùng núi Tây Bắc & tượng đài lịch sử (`62 / 122`) |
| **Đợt 3B** | **Tuần 6** | **Đông Bắc (4 tỉnh):** `tuyen_quang`, `cao_bang`, `thai_nguyen`, `lang_son` | **`12`** | Hoàn tất **100% Miền Bắc** (`74 / 122`) |
| **Đợt 4** | **Tuần 7** | **Bắc Trung Bộ & Duyên Hải Nam Trung Bộ (6 tỉnh):** `thanh_hoa`, `nghe_an`, `ha_tinh`, `hue`, `quang_ngai`, `khanh_hoa` | **`18`** | Hoàn tất **100% Miền Trung** (`92 / 122`) |
| **Đợt 5** | **Tuần 8** | **Tây Nguyên & Đông Nam Bộ (5 tỉnh):** `lam_dong`, `dak_lak`, `gia_lai`, `dong_nai`, `tay_ninh` | **`15`** | Hoàn tất cụm Cao nguyên – Nhà Rông – Đông Nam Bộ (`107 / 122`) |
| **Đợt 6** | **Tuần 9** | **Đồng Bằng Sông Cửu Long (5 tỉnh):** `can_tho`, `an_giang`, `ca_mau`, `vinh_long`, `dong_thap` | **`15`** | Hoàn tất **100% 34/34 tỉnh (`122 / 122`)** |
| **Đợt 7 (Chốt Gate)** | **Tuần 10** | Tối ưu Atlas/LOD, chế độ Ngắm 360° (`M4`), địa hình 6 Biome, kiểm định 60 FPS Mobile/Tablet & hoàn thiện `100%` hồ sơ `asset_licenses.json` | `Audit` | `122/122 GLB PASS`, tải lần đầu `< 12 MB`, `>= 55–60 FPS`, đồng bộ Obsidian & Vercel |
