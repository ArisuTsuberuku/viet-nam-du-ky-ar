# Báo Cáo Kỹ Thuật Hệ Thống Code Tạo Model 3D Blender — Việt Nam Du Ký AR

> **Ngày lập báo cáo:** 22/12/2026 (đo đạc trên máy `MSI`)
> **Phiên bản công cụ:** Blender `5.1.2` (Headless `bpy` + `bmesh` + `Pillow`) · Three.js WebGL · Pure Node.js GLTF Binary Inspector
> **Repo chính thức:** `Viet_Nam_Du_Ky_AR` (tại `scripts/blender/`, `scripts/`, `tools/`)
> **Tài liệu quy chuẩn liên quan:** [Quy chuẩn 3D Blender & WebGL](../03-quy-chuan-3d-blender-webgl.md) · [Kế hoạch Sản xuất 122 Model 3D](../08-ke-hoach-san-xuat-model-3d.md) · [Tiến trình Dự án](../../TIEN_TRINH.md)

---

## 1. Tóm Tắt Điều Hành (Executive Summary)

Hệ thống tạo mô hình 3D của dự án **Việt Nam Du Ký AR** được xây dựng hoàn toàn theo hướng **Code-first & Headless Automation** trên nền **Blender 5.1.2**, kết hợp với quy trình lai (**Blender Procedural + bmesh + Voxel Sculpt + Sketchfab `CC BY / BY-SA / CC0`**) để xuất tự động toàn bộ tài nguyên `.glb` đạt ngưỡng **60 FPS trên trình duyệt Desktop, Mobile và Máy tính bảng**.

Các chỉ số đo đạc trực tiếp trên mã nguồn và kho xuất bản ngày 22/12/2026:

| Hạng mục | Số liệu thực tế | Ghi chú kiểm chứng |
|---|---|---|
| **Tổng số script Blender** | **`21` file `.py`** | `16.896` dòng code · `935,6 KB` trong `scripts/blender/` |
| **Công cụ phụ trợ 3D (Node/Python)** | **`14` file** (trong `26` script của `scripts/` & `tools/`) | Kiểm toán `.glb`, bản quyền, ảnh thật, API Sketchfab, địa hình OSM & manifest |
| **Tổng số file `.glb` xuất bản** | **`122 / 122` PASS** | `12` file lõi + `8` công trình đặc biệt + `102` địa danh 34 tỉnh |
| **Tổng lượng hình học & dung lượng** | **`655.313` triangles · `28,11 MB`** | Trung bình công trình thật: `5.416 tris` · `245,0 KB` / file |
| **Cấu trúc node dùng chung** | **`110 / 110` tách chuẩn 2 lớp** | `CORE_MAIN` (Sa bàn trung tâm) + `ENV_SURROUND` (Lồng kính ô đất) |
| **Kiểm toán bản quyền & ảnh thật** | **`232 / 232` hồ sơ (`122/122` model 3D đã phân loại) · `110 / 110` refs** | `audit_glb.mjs`, `audit_licenses.mjs --allow-pending`, `audit_references.mjs` đều PASS |

---

## 2. Kiến Trúc Phân Tầng & Luồng Sản Xuất (Pipeline)

Toàn bộ quy trình từ dữ liệu bản đồ/ảnh thật đến hiển thị trên WebGL được tổ chức theo 5 tầng tách biệt, bảo đảm tái tạo được 100% bằng dòng lệnh không cần giao diện đồ họa:

```mermaid
flowchart TD
    IN1["Dữ liệu cấu trúc: data/board_graph.json, vn_provinces_34_simplified.json, art/preset.json"] --> LIB
    IN2["Tư liệu tham chiếu: art/references/ (436 files) & art/imports/sketchfab/ (32 thư mục CC BY)"] --> LIB
    IN2 --> NORM

    subgraph LIB["Tầng 1: Thư viện Lõi & Kitbash Blender (5 file · 5.655 dòng)"]
        L1["lib_diorama.py (Bevel, Weighted Normals, Chassis, GLB Export)"]
        L2["kitbash_vn_arch.py (Mái đao, vòm cuốn, cầu thang, PIL PBR)"]
        L3["kitbash_vn_highdetail.py (Import Sketchfab CC BY, WebP đa nấc)"]
        L4["kitbash_vn_hd_extra.py (52 tex, bmesh merge, Voxel Sculpt)"]
        L5["kitbash_vn_regions.py (Thư viện vùng miền đời đầu · kế thừa)"]
        L1 --> L2 --> L3 --> L4
        L2 --> L5
    end

    subgraph BLD["Tầng 2: Builder & Bộ Chuẩn Hóa (14 file · 10.845 dòng)"]
        B1["Builder Lõi 4 file: Bàn cờ 56, ROKR 48, 34 Tỉnh, Trống đồng, Kit nhà, Mẫu GĐ-3"]
        B2["Builder Địa danh 9 file: Pilot, 4 Điểm cực HD, Đợt 1B -> Đợt 6 (110 mẫu)"]
        NORM["normalize_landmark.py (Decimate, hàn đỉnh, ghép đế, nén WebP)"]
    end

    LIB --> B1
    LIB --> B2
    B1 --> OUTGLB["Kho xuất bản public/models/ (122 .glb · 28,11 MB)"]
    B2 --> OUTGLB
    NORM --> OUTGLB

    OUTGLB --> PREV["Tầng 3: render_landmark_preview.py (EEVEE 4 góc 960x960 + Compare Sheet)"]
    OUTGLB --> AUD["Tầng 4: Kiểm toán tự động (audit_glb, audit_licenses, audit_references)"]
    AUD --> MAN["build_landmark_manifest.mjs & sync_model_registry.py"]
    MAN --> WEB["Tầng 5: WebGL Client public/app/scene3d.js (Lazy-load + Lọc ENV_SURROUND)"]
```

---

## 3. Tổng Kiểm Toàn Bộ `21` Script Trong `scripts/blender/`

Các script được chia làm 4 nhóm chức năng với ranh giới import rõ ràng (tránh phụ thuộc vòng và bảo đảm các script đã kiểm định ở đợt trước không bị ảnh hưởng khi mở rộng tính năng ở đợt sau).

### 3.1. Nhóm A — Thư Viện Lõi & Kitbash Kiến Trúc (`5` file · `5.655` dòng · `264,0 KB`)

| File | Số dòng | Dung lượng | Import nội bộ | Hàm Public / Build | Vai trò chính |
|---|---:|---:|---|---|---|
| [`lib_diorama.py`](../../scripts/blender/lib_diorama.py) | `335` | `9,6 KB` | `—` | `1` build + `10` public | Lõi khởi tạo scene (`clear_scene`), vật liệu `make_pbr_mat`, `apply_smooth_diorama` (Bevel + Weighted Normals cho Blender 5.x), primitive `create_box`, `create_cylinder`, `create_torus_ring`, `create_gear`, khung đế `build_tile_chassis`, `export_glb`. |
| [`kitbash_vn_arch.py`](../../scripts/blender/kitbash_vn_arch.py) | `1.013` | `42,3 KB` | `lib_diorama` | `17` public + `15` texture PIL | Bộ phận kiến trúc Việt Nam bằng `bmesh`: mái đao cong 4 phía (`create_vn_curved_roof`), tường vòm khoét sâu (`create_arched_wall_panel`, `create_crisp_arched_wall`), lan can (`create_balustrade_segment`), bậc thang (`create_stepped_stairs`), cánh sen cong, cờ bay, hồ sen, cây tán hữu cơ. |
| [`kitbash_vn_highdetail.py`](../../scripts/blender/kitbash_vn_highdetail.py) | `1.306` | `60,7 KB` | `lib_diorama`, `kitbash_vn_arch` *(và tham chiếu `kitbash_vn_regions`)* | `14` public + `15` texture `512px`/biển hiệu | Chuẩn High-Detail cho Đợt 1B & các đợt sau: `import_sketchfab_prop` (dọn wrapper, lọc backdrop, decimate theo tỷ lệ, ép `MAT_SF_*`), `clone_prop_instance` (instancing giảm KB), `export_highdetail_glb` (nén WebP đa nấc `512px -> 192px -> 128px`), khối núi/đá/hang karst/sóng/nhà ga sân bay cong. |
| [`kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py) | `2.364` | `114,5 KB` | `lib_diorama`, `kitbash_vn_arch`, `kitbash_vn_highdetail` | `23` public + `52` texture `256px`/`512px` | Thư viện mở rộng lớn nhất cho Đợt 2–6 và sửa Review Vòng 5: bộ gộp lưới phẳng `compact_flat_meshes_in_group`, hàm xuất `export_hd_batch_glb`, nhập tượng `import_sculpted_statue_prop`, bộ điêu khắc nguyên khối `create_sculpted_figure_group_hd` (Voxel Remesh + Smooth + Decimate), cầu Bailey, thác Bản Giốc, karst Hạ Long, thuyền mộc, mái Khmer. |
| [`kitbash_vn_regions.py`](../../scripts/blender/kitbash_vn_regions.py) | `637` | `36,9 KB` | `lib_diorama`, `kitbash_vn_arch` | `18` public + `26` texture | Thư viện vùng miền đời đầu (tháp Chăm, chùa Khmer, nhà Rông, cầu thép/dây văng, đập thủy điện). Hiện phần lớn địa danh đã được nâng cấp sang `kitbash_vn_highdetail` và `kitbash_vn_hd_extra`; còn giữ một số tiện ích tương thích như `snap_scene_above_ground`. |

### 3.2. Nhóm B — Builder Lõi Bàn Cờ, Sa Bàn & Bộ Nhà (`4` file · `2.272` dòng · `106,4 KB`)

| File | Số dòng | Dung lượng | Hàm Build / Public | Đầu ra `.glb` (`public/models/`) | Mô tả chức năng |
|---|---:|---:|---|---|---|
| [`build_tabletop_board_56.py`](../../scripts/blender/build_tabletop_board_56.py) | `600` | `28,0 KB` | `build_tabletop_board_56` | `board_tabletop_56.glb` (`12.166 tris` · `461,8 KB`) | Dựng bàn cờ vuông `15×15` (`56` ô) trên mặt bàn gỗ sồi `180×180`, 4 Playmat có UV, hành lang vòm cột ROKR, `56` khay ô 3 dải, khu giam 3D Nhà tù Côn Đảo (`JAIL_CON_DAO_CELL`), lòng biển `CENTER_SEA_WELL` + Hoàng Sa / Trường Sa. |
| [`build_rokr_board_48.py`](../../scripts/blender/build_rokr_board_48.py) | `1.101` | `48,2 KB` | `4` build + `15` public | `board_rokr_48.glb` (`11.638 tris` · `435,2 KB`), `vietnam_provinces_34.glb` (`17.012 tris` · `488,3 KB`), `bronze_drum_wheel.glb` (`5.160 tris` · `117,4 KB`) | Sinh hộp bàn 48 ô vát góc 45°, bộ `34` mảnh tỉnh tách riêng theo ranh giới OSM (`PROV_<id>`) xoay chéo `-40°` với thuật toán làm mượt `dedup_and_smooth_chaikin`, và Trống Đồng roulette `DRUM_BASE` / `DRUM_ROTOR` / `DRUM_KNOB` / `DRUM_MARBLE`. |
| [`build_houses_kit.py`](../../scripts/blender/build_houses_kit.py) | `255` | `14,0 KB` | `4` build + `3` public | `houses_kit.glb` (`2.988 tris` · `85,0 KB`) | Bộ kit dự phòng/fallback chuẩn gồm `HOUSE_STAGE_1`, `HOUSE_STAGE_2`, `HOUSE_STAGE_3` và `4` biểu tượng ô chức năng (`FUNC_AIRPORT`, `FUNC_EXTREME`, `FUNC_CHANCE`, `FUNC_CHEST`). |
| [`build_sample_landmarks.py`](../../scripts/blender/build_sample_landmarks.py) | `316` | `16,1 KB` | `7` build + `1` main | `7` GLB gốc (`cuc_bac`, `ha_noi`, `da_nang`, `can_tho`, `tp_hcm`, `board_terrain_s`, `tokens`) | Bộ mô hình cơ sở từ GĐ-3 với cấu trúc 10 node khung cơ khí (`BASE_TERRAIN`, `GEAR_MECHANISM`, `LED_RING`, `STAGE_1..3`, `ANCHOR_TOKEN_0..3`). Trong runtime hiện tại `build_gh_pages.mjs` dùng `tokens.glb` (`1.320 tris / 27,9 KB`) cùng 4 file bàn/kit chính; 110 công trình thật đã thay thế toàn bộ danh thắng cấp tỉnh. |

### 3.3. Nhóm C — Builder `110` Công Trình Thật Theo Đợt (`9` file · `7.809` dòng · `512,0 KB`)

Tất cả `9` script thuộc Nhóm C đều hỗ trợ cờ CLI `--only <id1,id2,...>` để dựng lại nhanh từng công trình đơn lẻ khi tinh chỉnh hình học hoặc sửa lỗi review.

| File | Dòng | Dung lượng | Số hàm `build_*` | Props Sketchfab `CC BY` nhúng | Phạm vi đầu ra & Ghi chú thay thế |
|---|---:|---:|---:|---|---|
| [`build_batch1_pilot.py`](../../scripts/blender/build_batch1_pilot.py) | `1.142` | `60,4 KB` | `9` | `—` | Đợt 1 Pilot (`da_nang_l3`, `tp_hcm_l1` đang dùng trực tiếp; `ha_noi_l1..l3`, `tp_hcm_l3`, `da_nang_l2` đã nâng cấp qua Sketchfab + `normalize_landmark.py`; `cuc_bac` đã nâng cấp sang `build_extreme_points_hd.py`). |
| [`build_extreme_points_hd.py`](../../scripts/blender/build_extreme_points_hd.py) | `981` | `55,2 KB` | `4` *(+ `10` tex riêng)* | `SF_BOAT`, `SF_GRANITE_SCAN`, `SF_MANGROVE`, `SF_ROCKS_PACK`, `SF_TROPICAL` | Tái dựng chuẩn ảnh thật `4` Điểm Cực (`cuc_bac`, `cuc_nam`, `cuc_tay`, `cuc_dong`) trong `public/models/specials/`. |
| [`build_batch1b_specials_and_core.py`](../../scripts/blender/build_batch1b_specials_and_core.py) | `448` | `31,0 KB` | `8` | `SF_A321`, `SF_A330`, `SF_B787`, `SF_ATC`, `SF_BOAT`, `SF_PALM`, `SF_TROPICAL` | `4` Sân bay (`sb_noi_bai`, `sb_da_nang`, `sb_cam_ranh`, `sb_tan_son_nhat`), `da_nang_l1` (Cù Lao Chàm) & `quang_tri_l1..l3`. |
| [`build_batch2_red_river_delta.py`](../../scripts/blender/build_batch2_red_river_delta.py) | `1.326` | `94,2 KB` | `18` | `SF_ROCKS_PACK`, `SF_THD_CARVED`, `SF_TROPICAL` | `6` tỉnh ĐBSH & Trung du: `phu_tho`, `bac_ninh`, `hung_yen`, `hai_phong`, `quang_ninh`, `ninh_binh` (`18` mẫu). |
| [`build_batch3a_northwest.py`](../../scripts/blender/build_batch3a_northwest.py) | `886` | `57,9 KB` | `12` | `SF_BUDDHA`, `SF_ROCKS_PACK` | `4` tỉnh Tây Bắc: `son_la`, `dien_bien`, `lai_chau`, `lao_cai` (`12` mẫu). |
| [`build_batch3b_northeast.py`](../../scripts/blender/build_batch3b_northeast.py) | `659` | `50,1 KB` | `12` | `SF_ROCKS_PACK`, `SF_ROWBOAT`, `SF_TROPICAL` | `4` tỉnh Đông Bắc: `tuyen_quang`, `cao_bang`, `thai_nguyen`, `lang_son` (`12` mẫu). |
| [`build_batch4_central.py`](../../scripts/blender/build_batch4_central.py) | `860` | `61,2 KB` | `18` | `SF_ROCKS_PACK`, `SF_ROWBOAT`, `SF_TROPICAL` | `6` tỉnh Miền Trung: `thanh_hoa`, `nghe_an`, `ha_tinh`, `hue`, `quang_ngai`, `khanh_hoa` (`18` mẫu). |
| [`build_batch5_southeast_highlands.py`](../../scripts/blender/build_batch5_southeast_highlands.py) | `688` | `47,7 KB` | `15` | `SF_ROCKS_PACK`, `SF_TROPICAL` | `5` tỉnh ĐNB & Tây Nguyên: `tay_ninh`, `dong_nai`, `lam_dong`, `dak_lak`, `gia_lai` (`15` mẫu). |
| [`build_batch6_mekong_delta.py`](../../scripts/blender/build_batch6_mekong_delta.py) | `819` | `54,4 KB` | `15` | `SF_ROWBOAT`, `SF_TROPICAL` | `5` tỉnh ĐBSCL: `ca_mau`, `an_giang`, `can_tho`, `vinh_long`, `dong_thap` (`15` mẫu). |

> **Tổng phủ `110` công trình thật (`8` specials + `102` landmarks):** `9` script batch bao phủ `109` mẫu hiện hành (trừ phần ghi đè từ `pilot` sang `extreme_points_hd`/`normalize_landmark`), riêng **`tp_hcm_l2` (Dinh Độc Lập)** được chuẩn hóa trực tiếp từ nguồn Sketchfab `CC BY 4.0` bằng `normalize_landmark.py` cùng với các mẫu `ha_noi_l1..l3`, `tp_hcm_l3`, và kết hợp phần tượng/đế của `da_nang_l2`.

### 3.4. Nhóm D — Chuẩn Hóa Nguồn Ngoài, Render Kiểm Định & Khởi Thử (`3` file · `1.160` dòng · `53,1 KB`)

| File | Số dòng | Dung lượng | Số cờ CLI | Chức năng cốt lõi |
|---|---:|---:|---:|---|
| [`normalize_landmark.py`](../../scripts/blender/normalize_landmark.py) | `764` | `34,3 KB` | `23` cờ | Chuẩn hóa mô hình ngoài (Sketchfab/AI/Blender) sang chuẩn WebGL: dọn object/UV/vcol thừa, hàn đỉnh, cắt đáy/loại outlier, scale khớp khung lồng kính, decimate tự động về `<= 11.800 tris`, ghép 1 trong 7 kiểu đế cảnh quan, tách `CORE_MAIN`/`ENV_SURROUND`, nâng sáng albedo (`--albedo-lift`), đổi ảnh 1-kênh sang RGBA và nén WebP theo nấc `<= --max-kb`. |
| [`render_landmark_preview.py`](../../scripts/blender/render_landmark_preview.py) | `389` | `18,6 KB` | `10` cờ | Render `.glb` bằng `BLENDER_EEVEE` (`AgX`, `24` TAA samples, ánh sáng 3 điểm 45°) ra 4 góc `480×480` ghép thành ảnh `960×960` (`Chính diện · Nghiêng 3/4 · Bên phải · Sau 3/4`); chạy ở system Python với `--stamp-ids` (thêm banner tên địa danh & phiên bản thành `960×1004`), `--contact-sheet` và `--compare-ids` (đối chiếu ảnh thật cạnh render 3D). |
| [`test_headless.py`](../../scripts/blender/test_headless.py) | `7` | `0,3 KB` | `0` | Script kiểm tra nhanh môi trường Blender headless và in chuỗi `bpy.app.version_string`. |

---

## 4. Phân Tích Chuyên Sâu Các Cơ Chế Kỹ Thuật Cốt Lõi

### 4.1. Tương thích Blender 5.1.2 & Quy chuẩn Smooth Stylized Diorama
- **Loại bỏ `use_auto_smooth` (đã bỏ từ Blender 4.1+):** Hàm `apply_smooth_diorama` trong [`lib_diorama.py`](../../scripts/blender/lib_diorama.py) bật `poly.use_smooth = True`, gắn `BEVEL` (`limit_method = "ANGLE"`, `angle_limit = 32°`, `1–2` segments) rồi gắn `WEIGHTED_NORMAL` (`mode = "FACE_AREA"`, `weight = 50`). Toàn bộ exporter đều bật `export_yup=True`, `export_apply=True`.
- **An toàn dữ liệu khi chạy nhiều bước trong cùng scene:** Trong [`import_sculpted_statue_prop`](../../scripts/blender/kitbash_vn_hd_extra.py), hàm tự theo dõi chênh lệch `bpy.data.objects / meshes / armatures / materials / images` trước và sau import để dọn thủ công thay vì gọi `bpy.ops.outliner.orphans_purge()`, tránh rủi ro xóa nhầm các node/material vừa khởi tạo nhưng chưa gán xong.

### 4.2. Gộp Lưới Phẳng Bằng `bmesh` Thuần (`compact_flat_meshes_in_group` & `export_hd_batch_glb`)
Khi dựng công trình nhiều khối phẳng/tĩnh (tường gạch, bậc tam cấp, bệ đá, thanh lan can), nếu để hàng trăm `MESH` rời nhau thì JSON chunk của file `.glb` và số lượng draw call WebGL tăng rất nhanh. Ngược lại, gọi `bpy.ops.object.join()` kèm `transform_apply()` trên các object con lồng nhau trong Blender headless dễ gặp lỗi ngữ cảnh hoặc sai lệch `matrix_parent_inverse`.

Hàm [`compact_flat_meshes_in_group`](../../scripts/blender/kitbash_vn_hd_extra.py) giải quyết triệt để vấn đề này qua `export_hd_batch_glb`:
1. Duyệt cây con của `CORE_MAIN` và `ENV_SURROUND`, chỉ chọn các mesh đơn sở hữu (`data.users == 1`) có toàn bộ polygon phẳng (`not any(p.use_smooth ...)`), giữ nguyên các mesh đang dùng instancing (`users > 1`) hoặc mesh cong/điêu khắc.
2. Lấy lưới đã đánh giá modifier qua `evaluated_depsgraph_get()`, tính ma trận tương đối so với gốc nhóm (`rel_mat = grp_inv @ o.matrix_world`).
3. Hợp nhất toàn bộ đỉnh, mặt, chỉ số vật liệu (`slot_map`) và `UVMap` vào một `bmesh` duy nhất, tính lại pháp tuyến, rồi tạo đúng `1` object `CORE_FLAT_MERGED` / `ENV_FLAT_MERGED` và xóa mesh con cũ nếu `users == 0`.

### 4.3. Kiến Trúc Hai Nhóm `CORE_MAIN` / `ENV_SURROUND` & Tích Hợp WebGL
Theo thiết kế của dự án, **mỗi công trình thật chỉ lưu đúng `1` file `.glb`** nhưng hiển thị khác nhau ở 2 nơi trên bàn cờ ([`scene3d.js`](../../public/app/scene3d.js)):
- **Trong Lồng Kính trên ô đất:** hiển thị toàn bộ mô hình (`mapCoreOnly = false`), bao gồm cả mặt hồ, sân gạch, đường băng, đồi cây, thuyền bè.
- **Trên mảnh đất của 34 tỉnh ở Sa bàn trung tâm:** `_mountRealModelIntoSlot(..., { mapCoreOnly: true })` gọi `_stripSurroundForMap(inst)` để tự động gỡ node `ENV_SURROUND` (cùng các tiền tố `PLINTH_*`, `SURROUND_*` hoặc regex tên ngoại cảnh dự phòng) chỉ giữ lại **`CORE_MAIN`**, sau đó căn lại kích thước vừa khít hốc `landmarkSlots` (`L1 < L2 < L3`) của tỉnh đó. Kiểm tra nhị phân toàn kho hiện tại xác nhận **`110 / 110`** công trình thật đều có đủ cả 2 node `CORE_MAIN` và `ENV_SURROUND`.

### 4.4. Hệ Thống Sinh Texture PBR Tự Động & Đóng Gói WebP Đa Nấc
- Toàn bộ texture sinh bằng code Python (`Pillow`) được lưu đệm tại `art/tmp_tex/` (**`115` file · `0,73 MB`**), được tái sử dụng giữa các đợt chạy:
  - `kitbash_vn_arch.py`: `15` texture (mặt đồng hồ La Mã, cờ Tổ quốc 2:3, trống đồng, kính curtain wall, ngói Hội An, gạch rêu, biển hiệu Đợt 1).
  - `kitbash_vn_highdetail.py`: `15` texture (`512px` như `ashlar_stone_512.png`, `mossy_brick_512.png`, `karst_rock_512.png`, `runway_hd.png` và 7 biển hiệu Điểm cực/Sân bay).
  - `kitbash_vn_hd_extra.py`: `52` texture (`256px`/`512px` chuyên biệt từng vùng: ngói hoàng lưu ly, gạch Chăm, đá xanh Thành Nhà Hồ, đá bazan, mặt đập Hòa Bình `512px`, cửa chớp Pháp-Hoa, v.v.).
  - `build_extreme_points_hd.py`: `10` texture riêng cho 4 Điểm Cực (mặt cột mốc 3 thứ tiếng Việt–Trung–Lào tại A Pa Chải, cánh buồm Mũi Cà Mau, bia Mũi Đôi, trống đồng Lũng Cú).
  - `kitbash_vn_regions.py`: `26` texture vùng miền đời đầu.
- **Fallback Python hệ thống:** Vì Python nhúng sẵn trong Blender đôi khi chưa cài `Pillow`, `kitbash_vn_highdetail.py` (và các script cùng họ) kiểm tra `HAS_PIL`; nếu thiếu, tự gọi `subprocess.run(["python", "-c", ...])` bằng Python hệ thống để sinh đủ PNG vào `art/tmp_tex/` rồi mới load vào `bpy.data.images`.
- **Chiến lược nén WebP giữ trần `450 KB`:** `export_highdetail_glb` chạy vòng lặp hạ dần kích thước ảnh và chất lượng WebP qua 5 nấc `(512px, Q82) -> (384px, Q74) -> (256px, Q66) -> (256px, Q54) -> (192px, Q46)`. Nếu vẫn vượt `max_kb`, fallback khẩn cấp nén ảnh về `128px (Q42)` kèm `DECIMATE ratio=0.65` cho các mesh lớn không dùng chung dữ liệu (`> 800 tris`, `users == 1`).

### 4.5. Điêu Khắc Tượng Đài (`create_sculpted_figure_group_hd`) & Nhập Tượng/Prop Sketchfab
Để thay thế các khối trụ thô ở những công trình tượng đài Việt Nam, dự án phát triển 2 đường điêu khắc song hành trong `kitbash_vn_hd_extra.py` và `kitbash_vn_highdetail.py`:

1. **Điêu khắc khối liền giải phẫu bằng Blender (`create_sculpted_figure_group_hd`):**
   - Hỗ trợ dựng đơn tượng hoặc cụm nhiều nhân vật với 6 kiểu trang phục (`tunic` tách ống quần + nẹp cúc & ve cổ chữ V, `armor` ủng + giáp ngực + cầu vai, `robe`, `skirt`, `soldier` đứng tấn, và `ao_dai`), 6 kiểu mũ/đầu (`pith` mũ cối rộng vành, `helmet`, `crown`, `turban`, `conical`, chỏm tóc), đạo cụ (`sword`, `scroll`, `vase`, `rifle`, `baby`, `net`) và cờ đồng uốn lượn (`flag_cloth` hỗ trợ `tilt_z` & `taper_left` cho tượng đài Điện Biên Phủ).
   - Quy trình nối khối: Gộp toàn bộ `bmesh` thân + tay + đầu + áo choàng + cờ đồng → `REMESH (VOXEL)` → `SMOOTH (factor=0.30, iterations=2)` → `DECIMATE (COLLAPSE)` về `target_tris` → gắn thêm chi tiết sắc cạnh hậu-voxel (`crisp_attachments` như mũi giáo/kiếm) dùng chung vật liệu.
2. **Nhập tài nguyên Sketchfab `CC BY` (`import_sketchfab_prop` & `import_sculpted_statue_prop`):**
   - Gỡ wrapper `Sketchfab_model`, apply world transform, lọc rác theo `include_prefixes`/`drop_prefixes`.
   - `import_sculpted_statue_prop` xóa bỏ UV/Color Attributes thừa, hàn đỉnh trùng `remove_doubles` để nối kín các chunk glTF lượng tử hóa 16-bit, cho phép cắt theo tỷ lệ chiều cao `crop_z_min..max`, rồi `DECIMATE` 2 pass hoặc `VOXEL` remesh nếu đa chunk không hạ được lưới.

### 4.6. Pipeline Chuẩn Hóa `normalize_landmark.py` (`23` tham số CLI)
Phục vụ các mô hình tải trọn khối từ Sketchfab hoặc AI-to-3D (`ha_noi_l1..l3`, `tp_hcm_l2`, `tp_hcm_l3`, `da_nang_l2`):
1. **Dọn dẹp đầu vào:** xóa Camera/Light/Empty, tách multi-user, xóa backdrop (`--drop-names`, `--max-footprint`, `--trim-ground-z`, `--drop-tiny-outliers`).
2. **Cân chỉnh trục & đế:** xoay `--rot-z`, co tỷ lệ khớp khung `--max-w / --max-d / --max-h` (mặc định `1.60 × 1.28 × 1.48`), gắn 1 trong `7` kiểu đế cảnh quan (`--plinth`: `none`, `pond`, `pond_chua_mot_cot`, `stone`, `plaza`, `plaza_compact`, `hoan_kiem`) với độ lún `--sink-plinth`.
3. **Làm sạch lưới & giữ normal:** dọn UV/Color thừa (`_cleanup_mesh_attributes`), hàn đỉnh `--weld-dist`, chạy Planar Dissolve (`--planar-deg`) + Collapse Decimate về `--target-tris` (mặc định `10.200`, trần `11.800`), tùy chọn `--auto-smooth-deg` (mặc định `0` để giữ nguyên normal gốc không nhân đôi đỉnh).
4. **Tách `CORE_MAIN`/`ENV_SURROUND`:** đưa `PLINTH_*` và các mesh khớp `--surround-names` vào `ENV_SURROUND`; phần kiến trúc chính vào `CORE_MAIN`.
5. **Xử lý texture & nén 6 nấc:** `--strip-noncolor-maps` (bỏ normal/roughness khi nặng), `--albedo-lift` (nâng sáng texture sẫm như Tháp Rùa), tự chuyển ảnh 1-kênh 8-bit sang RGBA tránh lỗi xuất WebP của Blender, rồi lặp tối đa 6 nấc `(tex_size, Q82) -> (192px, Q50, trim 5600 tris)` cho tới khi đạt `<= --max-kb` (`440 KB`).

---

## 5. Hệ Sinh Thái Công Cụ Phụ Trợ Ngoài Blender (`14` script trong `scripts/` & `tools/`)

| Script | Dòng | Vai trò trong quy trình 3D |
|---|---:|---|
| [`scripts/audit_glb.mjs`](../../scripts/audit_glb.mjs) | `281` | Đọc trực tiếp header + JSON + accessor của file nhị phân `.glb` bằng pure Node.js; kiểm tra tris, KB, bounding box, mặt đáy `y0` (`[-0.18, 0.12]`), cây node bắt buộc và chuẩn tên material `MAT_*` / `PBR_*`. |
| [`scripts/audit_licenses.mjs`](../../scripts/audit_licenses.mjs) | `175` | Đối soát 100% file tài nguyên trên đĩa (`public/`, `art/fonts/`, GIS) với `data/asset_licenses.json` (`232` mục). |
| [`scripts/audit_references.mjs`](../../scripts/audit_references.mjs) | `116` | Kiểm tra `110` công trình active đều có `>= 2` ảnh thật + `source.json` hợp lệ trong `art/references/landmarks/` và đếm tiến độ `reviewedAgainstPhoto`. |
| [`tools/build_landmark_manifest.mjs`](../../tools/build_landmark_manifest.mjs) | `77` | Quét `public/models/landmarks/` (`102`) và `specials/` (`8`) sinh `data/landmark_models_manifest.json` để WebGL lazy-load an toàn `0` HTTP 404. |
| [`tools/sync_model_registry.py`](../../tools/sync_model_registry.py) | `227` | Đồng bộ tự động số tris, KB, node `CORE_MAIN`/`ENV_SURROUND`, bản quyền & dựng Contact Sheet theo Đợt. |
| [`tools/init_model_tracker.mjs`](../../tools/init_model_tracker.mjs) | `279` | Khởi tạo/cập nhật sổ theo dõi `122` mục 3D tại `data/model_production_tracker.json`. |
| [`tools/fetch_sketchfab_landmark.py`](../../tools/fetch_sketchfab_landmark.py) | `280` | Tìm & tải mô hình miễn phí `CC BY / BY-SA / CC0` qua Sketchfab API v3 (token lưu riêng tại `.env`), lọc từ khóa rác và lưu kèm `<uid>_meta.json`. |
| [`tools/fetch_landmark_refs.py`](../../tools/fetch_landmark_refs.py) | `703` | Thu thập ảnh tham chiếu chuẩn mở từ Wikipedia & Wikimedia Commons về `art/references/landmarks/`. |
| [`tools/fetch_press_refs.py`](../../tools/fetch_press_refs.py) | `277` | Thu thập ảnh báo chí Việt Nam chính thống chỉ dùng đối chiếu cục bộ (`commercialOk: false`, không đóng gói xuất bản). |
| [`tools/fetch_osm_provinces_34.py`](../../tools/fetch_osm_provinces_34.py) | `344` | Trích ranh giới 34 tỉnh/thành phố từ OpenStreetMap (`ODbL-1.0`, `relation/49915`) và cắt bờ biển theo Natural Earth 1:10m làm đầu vào cho `build_rokr_board_48.py`. |
| [`tools/generate_vietnam_relief_map.py`](../../tools/generate_vietnam_relief_map.py) | `664` | Sinh texture bản đồ địa hình nổi `2048×2048` xoay `-40°` khớp đồng trục với `vietnam_provinces_34.glb`. |
| [`tools/compute_province_lifted_layout.mjs`](../../tools/compute_province_lifted_layout.mjs) | `964` | Đọc trực tiếp mesh từ `vietnam_provinces_34.glb` và `board_tabletop_56.glb`, tính bố cục `34` tỉnh nổi `0` chồng lấn và 3 hốc `landmarkSlots` (`L1 < L2 < L3`). |
| [`tools/test_hf_hunyuan3d.py`](../../tools/test_hf_hunyuan3d.py) | `154` | Script R&D thử nghiệm tách nền `rembg` + gọi Hugging Face Space `Hunyuan3D-2 / 2.1` (chưa dùng trong luồng build chính thức). |
| [`tools/build_gh_pages.mjs`](../../tools/build_gh_pages.mjs) | `155` | Đóng gói `dist-pages` gồm 5 model runtime lõi + `landmarks/` + `specials/`, kiểm soát trần tổng gói `<= 55 MB` (hiện `259 files / 35,30 MB` theo nhật ký ngày 22/12/2026). |

---

## 6. Số Liệu Kiểm Toán Định Lượng Hiện Hành (`22/12/2026`)

Kết quả chạy trực tiếp `node scripts/audit_glb.mjs`, `node scripts/audit_references.mjs` và `node scripts/audit_licenses.mjs --allow-pending` trên toàn bộ kho xuất bản:

### 6.1. Thống Kê Hình Học & Dung Lượng `.glb` (`122 / 122 PASS`)

| Nhóm | Số file | Triangles (Min / Trung vị / TB / Max) | Tổng Triangles | Dung lượng (Min / TB / Max) | Tổng MB | Số Material (Min / TB / Max) | Ngưỡng trần kiểm toán |
|---|---:|---|---:|---|---:|---|---|
| **Root** (`public/models/*.glb`) | `12` | `1.064 / 2.033 / 4.960 / 17.012` | `59.522` | `27,9 / 152,8 / 488,3 KB` | `1,79 MB` | `1 / 8,2 / 15` | Riêng từng asset (`3.500–36.000 tris`, `250–1.800 KB`) |
| **Specials** (`specials/*.glb`) | `8` | `4.987 / 5.869 / 6.341 / 9.672` | `50.728` | `248,9 / 340,1 / 403,4 KB` | `2,66 MB` | `15 / 21,4 / 34` | `<= 12.000 tris` · `<= 450 KB` · Box `<= 2.15` |
| **Landmarks** (`landmarks/*.glb`) | `102` | `1.317 / 4.935 / 5.343 / 11.316` | `545.063` | `84,5 / 237,5 / 448,8 KB` | `23,66 MB` | `5 / 12,7 / 28` | `<= 12.000 tris` · `<= 450 KB` · Box `<= 2.00` |
| **Gộp Công trình thật (`specials + landmarks`)** | **`110`** | `1.317 / — / 5.416 / 11.316` | **`595.791`** | `84,5 / 245,0 / 448,8 KB` | **`26,32 MB`** | — | `y0` trong `[-0.18, 0.12]` · **`110/110`** đủ `CORE_MAIN` + `ENV_SURROUND` |
| **Toàn kho `public/models/`** | **`122`** | `1.064 – 17.012` | **`655.313`** | `27,9 – 488,3 KB` | **`28,11 MB`** | — | **PASS `100%`** |

### 6.2. Các Mẫu Biên Độ Cao & Thấp Nhất Trong Nhóm `102` Địa Danh

- **Top 5 địa danh nhiều Triangles nhất:**
  1. `landmarks/cao_bang_l2.glb` — `11.316 tris` · `330,2 KB`
  2. `landmarks/hung_yen_l1.glb` — `11.006 tris` · `447,7 KB`
  3. `landmarks/phu_tho_l3.glb` — `10.414 tris` · `408,0 KB`
  4. `landmarks/hai_phong_l3.glb` — `10.353 tris` · `307,6 KB`
  5. `landmarks/lai_chau_l1.glb` — `10.064 tris` · `368,4 KB`
- **Top 5 địa danh dung lượng KB lớn nhất:**
  1. `landmarks/da_nang_l1.glb` — `448,8 KB` · `9.346 tris` *(sát trần 450 KB)*
  2. `landmarks/hung_yen_l1.glb` — `447,7 KB` · `11.006 tris`
  3. `landmarks/tp_hcm_l2.glb` — `441,9 KB` · `5.636 tris`
  4. `landmarks/da_nang_l3.glb` — `436,2 KB` · `7.008 tris`
  5. `landmarks/hung_yen_l3.glb` — `432,2 KB` · `9.956 tris`
- **3 địa danh gọn nhẹ nhất:** `dak_lak_l2` (`1.317 tris / 97,4 KB`), `dak_lak_l3` (`1.376 tris / 88,1 KB`), `gia_lai_l3` (`1.468 tris / 84,5 KB`).

### 6.3. Phân Bổ Bản Quyền, Tư Liệu & Trạng Thái Tracker (`22/12/2026`)

- **Hồ sơ bản quyền `122` model 3D (`data/asset_licenses.json` · tổng `232/232` mục toàn kho, `0` model 3D thiếu giấy phép):**
  - `60` file: `Internal-Project (Blender 5.1.2)`
  - `27` file: `CC BY 4.0 (bổ sung Blender gốc dự án)`
  - `17` file: `CC BY 4.0 + Internal-Project (Blender 5.1.2)`
  - `8` file: `Internal-Project` (các mẫu lõi)
  - `5` file: `CC BY 4.0` (`ha_noi_l1`, `ha_noi_l2`, `ha_noi_l3`, `tp_hcm_l2`, `tp_hcm_l3`)
  - `3` file: `ODbL-1.0` (`board_rokr_48`, `board_tabletop_56`, `vietnam_provinces_34` có dữ liệu tỉnh OSM)
  - `1` file: `CC BY 4.0 + Internal-Project` (`da_nang_l2`)
  - `1` file: `self-owned`
- **Kiểm toán ảnh tham chiếu (`audit_references.mjs`):** **`110 / 110`** công trình active có đủ `>= 2` ảnh thật + `source.json` hợp lệ (`436` file · `103,40 MB` trong `art/references/`); tỷ lệ đã gắn cờ đối chiếu trực tiếp `reviewedAgainstPhoto`: **`21 / 110`** (Đợt 1–2 sửa Review Vòng 5).
- **Trạng thái `data/model_production_tracker.json` (`122` mục):** `101 done` + `9 pilot_done` (`= 110` công trình đã xuất) + **`12 planned`** (gồm các ô góc đặc biệt như `go_khoi_hanh` và nhóm quân cờ `token_*` riêng trong `specials/`).

---

## 7. Hướng Dẫn Vận Hành Nhanh (Windows PowerShell 5.1)

Bộ lệnh chuẩn tự động nhận diện đường dẫn Blender theo máy (`MSI` và `HOANGLINH-PC`):

```powershell
# 0. Chọn đúng đường dẫn Blender 5.1 theo máy
$BLENDER = if ($env:COMPUTERNAME -eq "MSI") {
    "D:\Blender Foundation\Blender 5.1\blender.exe"
} else {
    "D:\Blender\blender.exe"
}

# 1. Kiểm tra chế độ headless
& $BLENDER -b -P scripts/blender/test_headless.py; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 2. Dựng lại 1 hoặc vài công trình theo ID (ví dụ từ batch 4)
& $BLENDER --python-exit-code 1 -b -P scripts/blender/build_batch4_central.py -- --only ha_tinh_l3,hue_l1; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 3. Chuẩn hóa 1 model Sketchfab trực tiếp qua normalize_landmark.py
& $BLENDER --python-exit-code 1 -b -P scripts/blender/normalize_landmark.py -- `
  --input art/imports/sketchfab/tp_hcm_l2/2c4905c6a1fd4fb18981886a77ba4fa9.glb `
  --output public/models/landmarks/tp_hcm_l2.glb --plinth plaza_compact --max-kb 442

# 4. Render ảnh kiểm tra 4 góc (Blender) & đóng tiêu đề + đối chiếu ảnh thật (system Python)
& $BLENDER --python-exit-code 1 -b -P scripts/blender/render_landmark_preview.py -- `
  --glb public/models/landmarks/ha_tinh_l3.glb --out art/previews/landmarks/ha_tinh_l3.png
python scripts/blender/render_landmark_preview.py --stamp-ids ha_tinh_l3
python scripts/blender/render_landmark_preview.py --compare-ids ha_tinh_l3,hue_l1 `
  --compare-out art/previews/landmarks/compare_check.png --compare-title "DOI CHIEU 3D"

# 5. Chuỗi đồng bộ & kiểm toán 4 cổng bắt buộc
node tools/build_landmark_manifest.mjs; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
node scripts/audit_glb.mjs; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
node scripts/audit_licenses.mjs --allow-pending; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
node scripts/audit_references.mjs; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

---

## 8. Tồn Đọng Mở & Khuyến Nghị Kỹ Thuật Tiếp Theo

1. **Hoàn thiện `12` mục `planned` trong Tracker:** dựng riêng `4` ô góc đặc biệt (như `go_khoi_hanh`, trạm dừng nghỉ/nhà tù, ô chức năng mở rộng) và `8` quân cờ nhân vật/biểu tượng riêng lẻ (`token_*`) thay cho bộ `tokens.glb` chung.
2. **Đóng nốt Review Vòng 5 Đợt 3–4 (`RV-037`, `RV-038`):** tiếp tục đối chiếu ảnh thật nâng tỷ lệ `reviewedAgainstPhoto` từ `21 / 110` lên `110 / 110` theo từng đợt review.
3. **Giảm nợ kỹ thuật & tối ưu đóng gói dài hạn:**
   - Rà soát một số công trình có dung lượng sát ngưỡng `450 KB` (`da_nang_l1` `448,8 KB`, `hung_yen_l1` `447,7 KB`, `tp_hcm_l2` `441,9 KB`) để ưu tiên hạ nhẹ hoặc nén `Meshopt`/`KTX2` khi mở rộng bundle.
   - Đánh dấu deprecated hoặc gom gọn các hàm không còn dùng trong `kitbash_vn_regions.py` sau khi mọi địa danh đã chuyển sang `kitbash_vn_highdetail.py` + `kitbash_vn_hd_extra.py`.
