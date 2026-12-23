# Báo Cáo 22/12/2026 — Hoàn Tất Mức 1 (Đợt 2–4), Mức 2 & Mức 3 (`RV-045`)

> **Ngày hoàn thành:** 22/12/2026 · **Máy thực hiện:** `MSI` · **Phạm vi:** Rà soát sạch `26` thư mục ảnh tham chiếu (`RV-045`) + dựng lại / tinh chỉnh **`69` công trình** (`22` khối Mức 1 Đợt 2–4 + `19` khối Mức 2 + `28` khối Mức 3), nối tiếp **`7` biểu tượng Mức 1 Nhóm 1** đã dựng trước đó (`76 / 76` khối Mức 1–3 hoàn tất; giữ nguyên `11` khối Mức 4 và `23` khối `RV-041/043`).
> **Bản sao lưu mô hình, preview & dữ liệu cũ:** `archive/2026-12-22-m1d2-m3-cu/` *(chưa đóng gói `dist-pages`, chờ Thầy Vũ Hoàng Linh duyệt hình đối chiếu).*

---

## 1. Phạm Vi & Kết Quả Thực Hiện Theo Đợt (`69` Khối + `26` Thư Mục Ảnh)

### A. Sửa Thư Mục Ảnh Tham Chiếu (`RV-045` / `RV-039`)

- Thực thi [`tools/fix_rv045_refs.py`](../../tools/fix_rv045_refs.py) làm sạch/bổ sung **26 thư mục ảnh tham chiếu** sai địa danh hoặc thiếu góc ngoại thất chính diện, bảo toàn ảnh đúng cũ khi nạp thêm nguồn Wikimedia Commons & nguồn tham chiếu ngoài (`commercialOk: false`, `usage: "reference-only-non-bundled"` cho ảnh ngoài Wikimedia).
- Kiểm định toàn kho **`110` thư mục (`320` tệp ảnh)** bằng `node scripts/audit_references.mjs --strict` và quét MD5 toàn cục: **`110 / 110 ĐẠT`**, **`0` cặp trùng lặp MD5 giữa các thư mục**.

### B. Tổng Hợp Số Liệu Hình Học & Dung Lượng `69` Khối Mới (Đo Tại `public/models/`)

| Đợt nâng cấp | Số khối | Script nguồn | Số tam giác (`tris`) | Dung lượng `.glb` | Bảng đối chiếu ảnh thật |
|---|---|---|---|---|---|
| **Mức 1 · Đợt 2** (Chùa Khmer & Tháp Chăm) | **5** (`vinh_long_l2`, `can_tho_l2`, `ca_mau_l3`, `dak_lak_l1`, `gia_lai_l1`) | [`build_arch_scenes_m1_d2.py`](../../scripts/blender/build_arch_scenes_m1_d2.py) | `1.982–2.538` (TB `2.234`) | `75,6–102,3 KB` (tổng `0,43 MB`) | [`compare_m1_nhom2_khmer_cham.png`](../../art/previews/landmarks/compare_m1_nhom2_khmer_cham.png) |
| **Mức 1 · Đợt 3** (9 công trình đã có ảnh thật) | **9** (`an_giang_l1`, `hung_yen_l1`, `hai_phong_l2`, `dong_thap_l2`, `dong_nai_l1`, `can_tho_l1`, `can_tho_l3`, `son_la_l2`, `cao_bang_l1`) | [`build_arch_scenes_m1_d3.py`](../../scripts/blender/build_arch_scenes_m1_d3.py) | `1.164–5.026` (TB `3.330`) | `57,2–147,4 KB` (tổng `0,97 MB`) | [`compare_m1_nhom3_9_arch.png`](../../art/previews/landmarks/compare_m1_nhom3_9_arch.png) |
| **Mức 1 · Đợt 4** (8 công trình bổ sung ảnh thật) | **8** (`ca_mau_l1`, `bac_ninh_l1`, `thanh_hoa_l2`, `ha_tinh_l1`, `ha_tinh_l2`, `lai_chau_l1`, `dak_lak_l3`, `vinh_long_l1`) | [`build_arch_scenes_m1_d4.py`](../../scripts/blender/build_arch_scenes_m1_d4.py) | `1.738–5.596` (TB `3.096`) | `64,4–147,3 KB` (tổng `0,76 MB`) | [`compare_m1_nhom4_8_arch.png`](../../art/previews/landmarks/compare_m1_nhom4_8_arch.png) |
| **Mức 2** (Sửa 1 sai sót lớn / bộ phận chính) | **19** (`lao_cai_l1`, `tay_ninh_l2`, `da_nang_l2`, `hue_l2`, `tp_hcm_l3`, `khanh_hoa_l3`, `khanh_hoa_l1`, `lam_dong_l1`, `tay_ninh_l1`, `tuyen_quang_l1`, `quang_tri_l1`, `nghe_an_l1`, `gia_lai_l3`, `phu_tho_l1`, `quang_ngai_l2`, `ninh_binh_l2`, `dak_lak_l2`, `phu_tho_l3`, `hue_l1`) | [`build_arch_scenes_m2.py`](../../scripts/blender/build_arch_scenes_m2.py) | `1.040–6.676` (TB `2.774`) | `36,4–183,2 KB` (tổng `1,65 MB`) | [`compare_m2_19_landmarks.png`](../../art/previews/landmarks/compare_m2_19_landmarks.png) |
| **Mức 3** (Tinh chỉnh chi tiết, màu & bố cục) | **28** (`ha_noi_l1`, `ha_noi_l3`, `sb_*` × 4, `da_nang_l1`, `quang_tri_l2`, `bac_ninh_l3`, `hung_yen_l2`, `ninh_binh_l1`, `son_la_l1`, `son_la_l3`, `dien_bien_l1`, `dien_bien_l2`, `lao_cai_l2`, `tuyen_quang_l3`, `thai_nguyen_l1`, `thai_nguyen_l2`, `lang_son_l1`, `lang_son_l3`, `thanh_hoa_l3`, `dong_nai_l3`, `lam_dong_l2`, `an_giang_l2`, `an_giang_l3`, `vinh_long_l3`, `dong_thap_l3`) | [`normalize_landmark.py`](../../scripts/blender/normalize_landmark.py) · [`kitbash_vn_highdetail.py`](../../scripts/blender/kitbash_vn_highdetail.py) · [`build_batch1..6`](../../scripts/blender/) | `1.780–9.498` (TB `5.198`) | `85,2–420,8 KB` (tổng `7,07 MB`) | [`compare_m3_a_14.png`](../../art/previews/landmarks/compare_m3_a_14.png) · [`compare_m3_b_14.png`](../../art/previews/landmarks/compare_m3_b_14.png) |

Toàn bộ `69` ảnh preview 4 góc đã được đóng nhãn **`v3.0 (2026-12-22)`** và kiểm tra trực quan, bao gồm các ca đã chỉnh sửa bổ sung sau soi bảng đối chiếu:
- `da_nang_l1.glb`: giảm kích thước texture prop thuyền & tối ưu lưới từ `465,4 KB` xuống **`420,8 KB`** (`8.968 tris`), giữ 3 thuyền thúng chai đặc trưng.
- `an_giang_l3.glb`: uốn hai nhánh Cầu Hôn vươn từ bờ kè ra vịnh, tách rõ khe hôn giữa hai mũi tròn (**`3.009 tris / 197,5 KB`**).
- `cao_bang_l1`, `ha_tinh_l2`, `lai_chau_l1`, `khanh_hoa_l1`, `lam_dong_l1`, `phu_tho_l3`: thu gọn bán kính gò núi đá `create_sculpted_rock_mound` nằm gọn trong khung `<= 2,0m` (`122/122` PASS `audit_glb`).
- `ha_noi_l1` & `ha_noi_l3`: giữ kiến trúc gốc Sketchfab chuẩn hóa qua [`normalize_landmark.py`](../../scripts/blender/normalize_landmark.py) (bảo toàn nhóm `CORE_MAIN`/`ENV_SURROUND` và hình khối Chùa Một Cột / Tháp Rùa), đổi bậc thang Chùa Một Cột sang đá xám và nối liền bờ Tây – Cầu Thê Húc (`6.788 tris / 380,4 KB`).

---

## 2. Đề Xuất Thay Đổi So Với Bản Gốc

1. **Giữ nguyên 100% dữ liệu gameplay & bảng giá bản gốc:** Không chỉnh sửa `data/board.json`, `data/cards.json`, `data/board_graph.json`, `data/journey_cards.json`.
2. **Chuyển `41` công trình Mức 1 Đợt 2–4 & Mức 2 sang tự dựng hoàn toàn (`Internal-Project`, `commercialOk: true`):** Đồng bộ tại [`tools/sync_m1_m3_metadata.py`](../../tools/sync_m1_m3_metadata.py), [`data/asset_licenses.json`](../../data/asset_licenses.json) và [`THIRD_PARTY_LICENSES.md`](../../THIRD_PARTY_LICENSES.md) — bao gồm cả `da_nang_l2.glb` và `tp_hcm_l3.glb` (rút khỏi danh sách phụ thuộc Sketchfab; mục Sketchfab công trình Đợt 1 còn `ha_noi_l1.glb`, `ha_noi_l3.glb`, `tp_hcm_l2.glb`). Các khối Mức 3 giữ nguyên ghi công prop Sketchfab `CC BY 4.0` nơi còn sử dụng.
3. **Chuyển tiếp `builders` trong `build_batch2..6.py`:** Bổ sung `_delegate_scene` ở các script batch cũ để trỏ về `build_arch_scenes_m1_d2..d4` và `build_arch_scenes_m2`, tránh ghi đè ngược mô hình mới.
4. **Cách khôi phục (Rollback) nếu cần:** Toàn bộ `69` file `.glb`, `69` ảnh preview và `3` file JSON (`landmark_models_manifest.json`, `model_production_tracker.json`, `asset_licenses.json`) trước khi chỉnh sửa được lưu nguyên trạng tại `archive/2026-12-22-m1d2-m3-cu/`.

---

## 3. Kết Quả 4 Cổng Kiểm Định Sau Chỉnh Sửa Cuối

1. `node scripts/audit_glb.mjs`: **`122 / 122 PASS` (`FAIL = 0`, `[audit_glb] MỌI MỤC ĐẠT 100%!`)** — toàn bộ `110` công trình thật (`8 specials + 102 landmarks`) và `12` file lõi đều đạt ngưỡng `tris <= 12.000`, `sizeKB <= 450 KB`, khung kích thước và `y0 = 0`.
2. `node scripts/audit_licenses.mjs --allow-pending`: **`PASS`** (**`232 / 232`** hồ sơ khớp `100%` tài nguyên đĩa: **`139`** `commercialOk=true`, **`93`** thẻ Canva/ảnh ô đất chờ xác minh như cũ).
3. `node scripts/audit_references.mjs --strict` + kiểm tra MD5: **`110 / 110 ĐẠT ĐỦ >= 2 ẢNH THẬT + SOURCE.JSON HỢP LỆ!`**, **`320`** tệp ảnh tham chiếu, **`0`** trùng lặp MD5 toàn cục, **`reviewedAgainstPhoto: 99 / 110`**.
4. `npm test`: **`102 / 102 PASS` (`5 / 5` suites, `0` fail, `1005,48 ms`)**.
