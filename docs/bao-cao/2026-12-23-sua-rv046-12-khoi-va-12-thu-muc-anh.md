# Báo Cáo 23/12/2026 — Hoàn Tất `RV-046`: Sửa `12` Khối Kiến Trúc Còn Tồn Đọng & `12` Thư Mục Ảnh Tham Chiếu

> **Ngày hoàn thành:** 23/12/2026 · **Máy thực hiện:** `MSI` · **Phạm vi:** Giải quyết trọn vẹn **`RV-046`** ([`2026-12-23-claude-duyet-lai-phan-neon.md`](../review-va-phan-bien/2026-12-23-claude-duyet-lai-phan-neon.md)):
> - Giữ nguyên hoàn toàn tượng Phật Bà Quan Âm **`da_nang_l2`** do Claude tạc (`11.608 tris · 343,4 KB`), khôi phục sạch `scripts/blender/statue_sculpt/` về nguyên trạng của Claude.
> - Tái dựng / tinh chỉnh **`12 / 12` khối kiến trúc & cảnh quan** ở Mục 2 (`dong_thap_l3`, `dak_lak_l3`, `lang_son_l3`, `ha_noi_l3`, `ninh_binh_l1`, `son_la_l1`, `can_tho_l3`, `thanh_hoa_l3`, `bac_ninh_l1`, `phu_tho_l3`, `vinh_long_l2`, `ca_mau_l3`).
> - Thay sạch **`12 / 12` thư mục ảnh tham chiếu sai/mờ** ở Mục 3 (`cuc_tay`, `nghe_an_l3`, `gia_lai_l3`, `phu_tho_l1`, `lam_dong_l2`, `tuyen_quang_l3`, `an_giang_l2`, `thai_nguyen_l1`, `hue_l2`, `son_la_l1`, `lang_son_l1`, `da_nang_l1`).
> - **Bản sao lưu mô hình, preview, ảnh & JSON cũ:** `archive/2026-12-23-rv046-cu/` *(chưa đóng gói `dist-pages`, chờ Thầy Vũ Hoàng Linh duyệt [`compare_rv046_12_models.png`](../../art/previews/landmarks/compare_rv046_12_models.png)).*

---

## 1. Kết Quả Tái Dựng `12` Khối Kiến Trúc (Mục 2) & Bảo Toàn `da_nang_l2`

Toàn bộ `12` khối đều được đối chiếu trực quan 4 góc với ảnh thật, gắn nhãn **`v3.1 (2026-12-23)`**, không dùng lại `stele_van_ly` ngoài `quang_ngai_l3` và không dùng `temple_roof()` cho khối sâu `D > W`:

| STT | Mã khối | Tên công trình | Trước → Sau (`tris`) | Trước → Sau (`KB`) | Kích thước chuẩn & `y0` | Thay đổi hình khối & vật liệu chính | Script nguồn |
|---|---|---|---|---|---|---|---|
| 0 | `da_nang_l2` *(Claude)* | Bán đảo Sơn Trà (Chùa Linh Ứng & Tượng Phật Bà) | `11.608` *(giữ nguyên; tracker cũ `2.508`)* | `343,4` *(giữ nguyên; tracker cũ `59,8`)* | `1.56×1.346×1.393` (`y0=0`) | **Giữ nguyên** tượng Phật Bà `dn_ba` do Claude dựng 23/12/2026; đã dọn sạch chỉnh sửa tạm trong `statue_sculpt/` | [`props.py`](../../scripts/blender/statue_sculpt/props.py) |
| 1 | `dong_thap_l3` | Lăng Cụ Phó bảng Nguyễn Sinh Sắc | `2.098 → 4.358` | `85,2 → 95,3` | `1.565×1.24×0.44` (`y0=0`) | Dựng lại hoàn toàn mái **9 cánh sen úp thấp**, 9 đỉnh chóp cánh hoa, gân quạt trần, 2 cột mặt tiền, lăng granit xanh đậm & đài phun | [`build_batch6_mekong_delta.py`](../../scripts/blender/build_batch6_mekong_delta.py) |
| 2 | `dak_lak_l3` | Bảo Tàng Thế Giới Cà Phê | `1.738 → 2.578` | `64,4 → 78,8` | `1.6×1.3×0.428` (`y0=0`) | Thay mái chữ A thẳng bằng **5 khối nhà dài vòm cong sống mái võng yên ngựa** qua `_coffee_longhouse_vault` + `world_uv` | [`build_arch_scenes_m1_d4.py`](../../scripts/blender/build_arch_scenes_m1_d4.py) |
| 3 | `lang_son_l3` | Cửa Khẩu Quốc Tế Hữu Nghị (Cổng Quốc Môn) | `3.268 → 3.338` | `151,4 → 89,6` | `1.561×1.266×0.544` (`y0=0`) | Đổi thân xanh sang **tòa nhà ngang xám trắng** vượt đường xe qua trụ V, **11 ô tròn**, mảng kính xám đậm, **mái đỏ nhọn giữa**, quốc huy vàng & **3 gò núi đá tự nhiên** | [`build_batch3b_northeast.py`](../../scripts/blender/build_batch3b_northeast.py) |
| 4 | `ha_noi_l3` | Tháp Rùa & Cầu Thê Húc (Hồ Hoàn Kiếm) | `7.012 → 7.267` | `380,4 → 431,2` | `1.56×1.24×0.641` (`y0=0`) | Chạy lại `normalize_landmark.py` với `--albedo-lift 0.85` (kéo sáng tông đá xám trắng theo ảnh thật) + đế Hồ Hoàn Kiếm & Cầu Thê Húc | [`normalize_landmark.py`](../../scripts/blender/normalize_landmark.py) |
| 5 | `ninh_binh_l1` | Tháp Phổ Minh | `4.592 → 6.808` | `323,7 → 222,5` | `1.48×1.24×1.291` (`y0=0`) | Chuyển sang **đá/gạch xám sẫm phong hóa**, mái hiên tối, ô cửa vòm tối và lan can đá xám | [`build_batch2_red_river_delta.py`](../../scripts/blender/build_batch2_red_river_delta.py) |
| 6 | `son_la_l1` | Cầu Pá Uôn | `4.926 → 4.914` | `207,2 → 211,7` | `1.56×1.24×0.845` (`y0=0`) | Đẩy 2 bờ núi ra biên mở rộng lòng hồ, nâng từ 2 trụ thành **5 trụ chữ H cao + 4 nhịp vòm đáy cong** | [`build_batch3a_northwest.py`](../../scripts/blender/build_batch3a_northwest.py) |
| 7 | `can_tho_l3` | Chợ Nổi Cái Răng & Cầu Đi Bộ Ninh Kiều | `3.208 → 4.864` | `137,4 → 192,5` | `1.6×1.28×0.358` (`y0=0`) | Bổ sung **Cầu đi bộ Ninh Kiều cong chữ S** có lan can, trụ cầu và **2 đài sen vàng phát sáng** cùng cụm ghe thuyền Chợ nổi | [`build_arch_scenes_m1_d3.py`](../../scripts/blender/build_arch_scenes_m1_d3.py) |
| 8 | `thanh_hoa_l3` | Cổng Nam Thành Nhà Hồ | `1.924 → 1.888` | `123,5 → 120,4` | `1.56×1.24×0.479` (`y0=0`) | Gỡ bỏ mảng cỏ rời `HoMossPatch_*` đè trên đỉnh tường thành | [`build_batch4_central.py`](../../scripts/blender/build_batch4_central.py) |
| 9 | `bac_ninh_l1` | Chùa Vĩnh Nghiêm | `4.260 → 3.308` | `126,9 → 103,9` | `1.58×1.28×0.558` (`y0=0`) | Đổi mái cam trơn sang ngói âm dương nâu đỏ `tex_vt_ngoi`, dùng `S.gable_roof` cho chái sâu (`D > W`) & `world_uv` | [`build_arch_scenes_m1_d4.py`](../../scripts/blender/build_arch_scenes_m1_d4.py) |
| 10 | `phu_tho_l3` | Đền Hùng (Cổng Đền & Đền Thượng) | `4.434 → 5.028` | `129,4 → 227,1` | `1.6×1.3×0.773` (`y0=0`) | Gán vân đá chạm `tex_vt_san` (hết trắng trơn), **câu đối chữ tối**, phù điêu vòm, **biển tên tối tầng trên** & mái sẫm `tex_mai_ngoi_sam` | [`build_arch_scenes_m2.py`](../../scripts/blender/build_arch_scenes_m2.py) |
| 11 | `vinh_long_l2` | Chùa Âng (Trà Vinh) | `2.320 → 2.368` | `91,0 → 95,3` | `1.56×1.24×0.57` (`y0=0`) | Sửa UV/góc lồi đầu hồi tam giác `_khmer_gable_roof` + gán vân chạm Khmer vàng xanh `tex_khmer_gable_ang` + thanh xà vàng | [`build_arch_scenes_m1_d2.py`](../../scripts/blender/build_arch_scenes_m1_d2.py) |
| 12 | `ca_mau_l3` | Chùa Xiêm Cán | `2.214 → 2.376` | `95,6 → 101,4` | `1.56×1.24×0.774` (`y0=0`) | Gán vân chạm Khmer vàng rực `tex_khmer_gable_xc` cho đầu hồi chính + hiên trước | [`build_arch_scenes_m1_d2.py`](../../scripts/blender/build_arch_scenes_m1_d2.py) |

Bảng đối chiếu tổng hợp 12 khối (ảnh thật cạnh render `3D Chính diện (-Y)` & `3D Nghiêng 3/4`): [`art/previews/landmarks/compare_rv046_12_models.png`](../../art/previews/landmarks/compare_rv046_12_models.png).

---

## 2. Kết Quả Sửa `12` Thư Mục Ảnh Tham Chiếu (Mục 3)

Thực thi [`tools/fix_rv046_refs.py`](../../tools/fix_rv046_refs.py) thay chính xác các slot ảnh sai/mờ (giữ nguyên các ảnh đã đúng trong thư mục), kiểm định trùng MD5 toàn cục trên **`321` tệp ảnh** (`0` trùng lặp) và đối chiếu trực quan 100% trên bảng tiếp xúc `D:\Dev_Cache\viet-nam-du-ky-ar\statue_work\refs_rv046_verify.jpg`:

| Thư mục (`art/references/landmarks/`) | Slot thay | Nội dung cũ bị loại | Ảnh thay mới đã kiểm định | Nguồn & bản quyền |
|---|---|---|---|---|
| `cuc_tay` (`refs=3`) | `ref_01..03` | Chưa có cột mốc số 0, có ảnh dài `1280×276` | Cận cảnh & toàn cảnh **Mốc số 0 A Pa Chải** (`VIỆT NAM 2005`, lăng trụ 3 mặt, sân lục giác trên đỉnh Khoan La San) | iVIVU Travel Guide (`commercialOk: false`) |
| `nghe_an_l3` (`refs=3`) | `ref_01..03` | Cổng chào Hoàng Trù, khu mộ bà Loan, biển công viên | **Nhà tranh 5 gian của Bác Hồ tại Làng Sen** (3 góc: hàng dâm bụt chính diện, sân gạch nghiêng, cổng tre mái lá) | Báo Nghệ An · Huy Thư (`commercialOk: false`) |
| `gia_lai_l3` (`refs=3`) | `ref_02..03` *(giữ `ref_01` Nhà rông)* | `UBND xã Đại Thắng.jpg` | **Quảng trường Đại Đoàn Kết Pleiku** (tượng đài Bác Hồ + phù điêu cánh sen + toàn cảnh trên cao) | iVIVU Travel Guide (`commercialOk: false`) |
| `phu_tho_l1` (`refs=3`) | `ref_03` *(giữ `ref_01..02` Tháp Bình Sơn)* | Văn bản sắc phong Hán Nôm | `File:Binh Son tower motif.jpg` — cận cảnh hoa văn gạch đất nung **Tháp Bình Sơn** | Wikimedia Commons (`commercialOk: true`) |
| `lam_dong_l2` (`refs=3`) | `ref_02` *(giữ `ref_01, 03` Ga Đà Lạt)* | `Dalat market, Vietnam.jpg` | `File:Ga Đà Lạt 2022.jpg` — chính diện 3 chóp mái nhọn **Ga Đà Lạt** | Wikimedia Commons (`commercialOk: true`) |
| `tuyen_quang_l3` (`refs=2`) | `ref_01` *(giữ `ref_02` Đình Tân Trào)* | Ảnh đồi cây chung TTXVN | `File:Đình Tân Trào.jpg` — nhà sàn mái cọ giữa bãi cỏ xanh | Wikimedia Commons (`commercialOk: true`) |
| `an_giang_l2` (`refs=3`) | `ref_03` *(giữ `ref_01..02` Miếu Bà)* | `Chùa Hang 2.jpg` | `File:Miếu Bà Chúa Xứ Núi Sam.jpg` — ngoại thất mái ngói xanh ban ngày | Wikimedia Commons (`commercialOk: true`) |
| `thai_nguyen_l1` (`refs=3`) | `ref_03` *(giữ `ref_01..02` mặt tiền bảo tàng)* | Mô hình tháp Chăm trong nhà | `File:Museum of Ethnic Culture Vietnam3 (fixed).jpg` — khu nhà sàn & cọn nước ngoài trời của Bảo tàng | Wikimedia Commons (`commercialOk: true`) |
| `hue_l2` (`refs=3`) | `ref_02` *(giữ `ref_01, 03` Chùa Thiên Mụ)* | Xe ô tô Hòa thượng Thích Quảng Đức | `File:Phước Duyên Tower, Thiên Mụ Pagoda, Huế.jpg` — toàn thân tháp 7 tầng bát giác | Wikimedia Commons (`commercialOk: true`) |
| `son_la_l1` (`refs=3`) | `ref_02..03` *(giữ `ref_01` Cầu Pá Uôn)* | Đường đèo & biển báo chào tạm biệt | Ảnh cầu trụ H cao kỷ lục bắc qua lòng hồ sông Đà Quỳnh Nhai ban ngày | Báo Dân Trí & iVIVU (`commercialOk: false`) |
| `lang_son_l1` (`refs=3`) | `ref_01..02` *(giữ `ref_03` Đền Kỳ Cùng)* | 2 ảnh đêm nhòe mờ | **Cầu Kỳ Cùng ban ngày** toàn cảnh & nhịp giàn thép trụ đá bắc qua sông Kỳ Cùng | Báo Tuổi Trẻ & VnExpress (`commercialOk: false`) |
| `da_nang_l1` (`refs=3`) | `ref_01..03` | Bàn thờ tối trong nhà & bờ đá vắng | Mặt tiền **Chùa Hải Tạng** + tượng Quan Âm, **Cổng Tam quan** & `File:Culaocham0001.JPG` **Cầu tàu Bãi Làng** | iVIVU (`commercialOk: false`) & Wikimedia Commons (`commercialOk: true`) |

---

## 3. Đề Xuất Thay Đổi So Với Bản Gốc

1. **Giữ nguyên 100% dữ liệu gameplay bản gốc:** Không chỉnh sửa `data/board.json`, `data/cards.json`, `data/board_graph.json`, `data/journey_cards.json`.
2. **Đồng bộ metadata 23/12/2026 qua [`tools/sync_rv046_metadata.py`](../../tools/sync_rv046_metadata.py):**
   - Cập nhật `tris`, `sizeKB` cho `110 / 110` công trình thực (gồm cả khớp lại số liệu `da_nang_l2` `11.608 tris / 343,4 KB` mà tracker cũ còn ghi `2.508 / 59,8 KB`), nâng `version >= 3` trên `landmark_models_manifest.json`, bảo toàn nguyên vẹn mục bản quyền CC0 `da_nang_l2` của Claude trong `data/asset_licenses.json`, giữ `reviewedAgainstPhoto: 99 / 110` (không tăng khống với `cuc_tay` và `nghe_an_l3` vì đợt này chỉ thay ảnh tham chiếu, không dựng lại khối).
   - Mở rộng texture Khmer trong [`make_textures.py`](../../scripts/blender/statue_sculpt/make_textures.py) (`khmer_textures()` xuất `tex_khmer_gable.png`, `tex_khmer_gable_ang.png`, `tex_khmer_gable_xc.png`).
3. **Cách khôi phục (Rollback) nếu cần:** Toàn bộ `13` `.glb` mục tiêu, `13` ảnh preview 4 góc, `3` file `data/*.json` và `12` thư mục ảnh gốc trước khi thực hiện `RV-046` được lưu nguyên trạng không ghi đè tại `archive/2026-12-23-rv046-cu/`.

---

## 4. Kết Quả 4 Cổng Kiểm Định Sau Chỉnh Sửa Cuối

1. `node scripts/audit_glb.mjs`: **`122 / 122 PASS` (`FAIL = 0`, `[audit_glb] MỌI MỤC ĐẠT 100%!`)**.
2. `node scripts/audit_licenses.mjs --allow-pending`: **`PASS`** (**`232 / 232`** hồ sơ khớp `100%` tài nguyên đĩa: `139 commercialOk=true`, `93` mục `commercialOk=false` gồm `51` card + `42` photo chờ xác minh nguồn trước phát hành thương mại).
3. `node scripts/audit_references.mjs --strict`: **`110 / 110 ĐẠT ĐỦ >= 2 ẢNH THẬT + SOURCE.JSON HỢP LỆ!`** (`321` ảnh tham chiếu, `0` cặp trùng lặp MD5 toàn cục, `reviewedAgainstPhoto: 99 / 110`).
4. `npm test`: **`102 / 102 PASS`** (`5 / 5 suites`, `fail = 0`, `skipped = 0`, `989,66 ms`).
5. **Kiểm tra xung đột OneDrive:** `0` tệp xung đột (`*-MSI.*`, `*-HoangLinh-PC.*`) ngoài `archive/`. Chưa build `dist-pages`, chờ Thầy Vũ Hoàng Linh duyệt hình đối chiếu [`compare_rv046_12_models.png`](../../art/previews/landmarks/compare_rv046_12_models.png).
