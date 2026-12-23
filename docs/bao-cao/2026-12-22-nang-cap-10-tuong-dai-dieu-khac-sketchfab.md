# Báo Cáo Hoàn Thành — Nâng Cấp 10 Tượng Đài Điêu Khắc Thật (`22/12/2026`)

> **Tình trạng:** ✅ **Hoàn tất 10 / 10 công trình có tượng thủ công (`122 / 122 GLB PASS` · `dist-pages = 35,50 MB`)**
> **Máy thực thi:** `MSI` (Blender 5.1.2 · `D:\Blender Foundation\Blender 5.1\blender.exe`)
> **Bảng đối chiếu trực quan:** [`statues_hd_upgrade_contact_sheet.png`](../../art/previews/landmarks/statues_hd_upgrade_contact_sheet.png) · [`batch2_contact_sheet.png`](../../art/previews/landmarks/batch2_contact_sheet.png) · [`batch3a_contact_sheet.png`](../../art/previews/landmarks/batch3a_contact_sheet.png) · [`batch3b_contact_sheet.png`](../../art/previews/landmarks/batch3b_contact_sheet.png) · [`batch4_contact_sheet.png`](../../art/previews/landmarks/batch4_contact_sheet.png) · [`batch5_contact_sheet.png`](../../art/previews/landmarks/batch5_contact_sheet.png)

---

## 1. Bối Cảnh & Giải Pháp Kỹ Thuật

Sau phản hồi *"Các bức tượng nói chung vẫn không ổn lắm"*, đã rà soát toàn bộ `110` công trình và xác định đúng **`10` mẫu** vẫn dùng khối trụ / tượng mannequin ghép thủ công (`create_sculpted_hero_statue` và các trụ `ToThi*`), kém sắc nét hơn hẳn `da_nang_l2` và `lao_cai_l3`.

- **Hạ tầng dùng chung mới trong [`scripts/blender/kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py):**
  - `import_sculpted_statue_prop(...)`: Nhập tượng điêu khắc thật từ Sketchfab (`CC BY / CC BY-SA / CC0`), xoay tư thế xương theo trục thế giới (`_rotate_pose_bone_world_axis` — bất biến với bone roll của Rigify/glTF để hạ tay tự nhiên khỏi T-pose), xóa sạch toàn bộ `UVMap` / `color_attributes` thừa (tránh phình vertex seam khi dùng 1 vật liệu đồng/đá thuần), cắt bệ/cổ theo tỷ lệ Z, hàn đỉnh chunk glTF 16-bit, `VOXEL` remesh tùy chọn (`allow_voxel_remesh`) + `DECIMATE` 2 lượt về đúng ngân sách tam giác.
  - `create_uncle_ho_statue_hd(...)`: Ghép phần **thân áo kaki 4 túi chuẩn Việt Nam** (`prop_vn_officer`, cắt sạch tại `crop_z_max=0.855`) với **đầu & cổ tượng Bác Hồ thật** (`prop_bac_ho_bust`, cắt tại `crop_z_min=0.50`, tỷ lệ đầu:thân `1:7.2`), phủ thống nhất 1 vật liệu đồng nguyên khối (`allow_voxel_remesh=False`, hàn seam nhẹ + `DECIMATE` lần 2 giữ thân liền mượt không vỡ hình).
- **Quy chuẩn vật liệu:** Gỡ sạch texture ngoài nặng nề của file quét 3D gốc để phủ đồng/đá đồng bộ với sa bàn, giữ `dist-pages` chỉ tăng **`+0,97 MB`** (`34,53 → 35,50 MB`) cho trọn `10` cụm tượng đài cấp bảo tàng.

---

## 2. Bảng Chi Tiết `10 / 10` Công Trình Tượng Đài Đã Nâng Cấp

| # | Mã ID | Công trình | Đợt | Tris sau | KB sau | Kích thước (`y0=0`) | Tượng điêu khắc thật sử dụng (`CC BY / BY-SA`) |
|---:|---|---|---|---:|---:|---|---|
| 1 | `tay_ninh_l3` | Tượng Phật Bà Tây Bổ Đà Sơn (Núi Bà Đen) | 5 | `7.334` | `312,9` | `1.56×1.252×1.176` | `prop_bodhisattva_standing` (*Minneapolis Institute of Art*, `CC BY-SA 4.0`) + hào quang vàng gọn sát vương miện |
| 2 | `phu_tho_l2` | Đập Thủy Điện Hòa Bình & Tượng Đài Bác Hồ | 2 | `8.736` | `321,2` | `1.56×1.265×1.26` | `prop_vn_officer` + `prop_bac_ho_bust` (`CC BY 4.0`) + `prop_rocks_pack` |
| 3 | `nghe_an_l2` | Tượng Đài Bác Hồ (Quảng Trường Vinh) | 4 | `4.232` | `148,3` | `1.56×1.24×0.915` | `prop_vn_officer` + `prop_bac_ho_bust` (`CC BY 4.0`) |
| 4 | `lai_chau_l3` | Tượng Đài Bác Hồ Với Đồng Bào Lai Châu | 3a | `8.362` | `211,7` | `1.56×1.24×0.86` | `prop_vn_officer` + `prop_bac_ho_bust` (`CC BY 4.0`) + 6 nhân vật `prop_vn_woman_rig` / `prop_vn_man_rig` (`CC BY-SA 4.0`, đã hạ tay) |
| 5 | `hai_phong_l3` | Bãi Cọc & Tượng Đài Bạch Đằng Giang | 2 | `8.837` | `324,8` | `1.67×1.24×0.899` | *Trần Hưng Đạo* (`prop_tran_hung_dao`) + *Ngô Quyền* (`prop_tran_hung_dao_carved`) + *Lê Đại Hành* (`prop_asian_warrior`) (`CC BY 4.0`) + `prop_rocks_pack` |
| 6 | `gia_lai_l2` | Bảo Tàng & Tượng Đài Hoàng Đế Quang Trung | 5 | `9.437` | `262,4` | `1.56×1.24×0.858` | `prop_tran_hung_dao` (`CC BY 4.0`, giáp trụ & áo choàng) + kiếm đồng đeo gọn bên hông |
| 7 | `dien_bien_l3` | Tượng Đài Chiến Thắng Điện Biên Phủ (Đồi D1) | 3a | `8.115` | `229,1` | `1.56×1.268×1.17` | `prop_brothers_in_arms` (cắt bệ nền) + `prop_soldier_rifle` (`CC BY 4.0`) bên lá cờ Quyết Chiến |
| 8 | `dong_nai_l2` | Tượng Đài Chiến Thắng Đồng Xoài | 5 | `8.724` | `224,3` | `1.56×1.24×0.795` | `prop_brothers_in_arms` + 2× `prop_soldier_rifle` (`CC BY 4.0`) dưới vòm bê tông trắng |
| 9 | `quang_ngai_l3` | Tượng Đài Hải Đội Hoàng Sa Kiêm Quản Bắc Hải | 4 | `8.409` | `277,6` | `1.56×1.24×0.83` | `prop_tran_hung_dao_carved` (chỉ hướng Biển Đông) + 2× `prop_vn_man_rig` (`CC BY-SA 4.0`, giáo & bia chủ quyền) + `prop_rocks_pack` |
| 10 | `lang_son_l2` | Thành Nhà Mạc & Nàng Tô Thị | 3b | `5.156` | `274,8` | `1.56×1.24×1.03` | `prop_mother_child_asian` (`CC BY 4.0`, đá phong hóa đứng tự nhiên trên đỉnh *Hòn Vọng Phu*) + `prop_rocks_pack` |

---

## 3. Lỗi Kỹ Thuật Đã Phát Hiện & Sửa Triệt Để Trong Vòng Kiểm Định

1. **Vỡ vỏ mỏng ở 3 tượng Bác Hồ (`phu_tho_l2`, `nghe_an_l2`, `lai_chau_l3`):** `VOXEL` remesh khiến `prop_vn_officer` (3 shell glTF mở) bị rách thành bụi rời trong khi đầu Bác Hồ nổi phía trên → Đã tắt `allow_voxel_remesh` cho `create_uncle_ho_statue_hd`, bổ sung `dissolve_degenerate` và `validate(clean_customdata=True)` để thân liền khối hoàn toàn.
2. **Phình dung lượng do `5` lớp `TEXCOORD_0..4` thừa (`671–832 KB`):** Phân tích nhị phân GLB phát hiện `UncleHo*_Body_Mesh` còn giữ 5 UV map và `8.751` đỉnh rời → Xóa toàn bộ `uv_layers` và `color_attributes` trước khi gộp/decimate, đồng thời bổ sung bước hàn seam nhẹ + `DECIMATE` lần 2 khi `allow_voxel_remesh=False`. Kết quả giảm mạnh:
   - `phu_tho_l2.glb`: `832,1 KB / 12.179 tris` → **`321,2 KB / 8.736 tris`** (`-510,9 KB`)
   - `lai_chau_l3.glb`: `756,7 KB / 12.650 tris` → **`211,7 KB / 8.362 tris`** (`-545,0 KB`)
   - `nghe_an_l2.glb`: `671,9 KB / 7.679 tris` → **`148,3 KB / 4.232 tris`** (`-523,6 KB`)
3. **Tinh chỉnh phụ:** Kéo `QuanAmHalo` sát về `y=0.15` (`tay_ninh_l3`) và áp kiếm `QT_Sword` gọn vào hông giáp (`gia_lai_l2`). Toàn bộ `10 / 10` ảnh 4 góc đã kiểm tra trực quan sạch sẽ.

---

## 4. Nguồn Bản Quyền Sketchfab Bổ Sung (`data/asset_licenses.json`)

*(Chuỗi attribution nguyên văn được lưu đầy đủ trong `data/asset_licenses.json` cho từng file `.glb`)*:
- `prop_bodhisattva_standing`: *"Bodhisattva, one of a pair, 18th C CE"* — Minneapolis Institute of Art (`CC BY-SA 4.0`)
- `prop_bac_ho_bust`: *"TUONG+BAC+HO"* — `vanchonxxx13` (`CC BY 4.0`)
- `prop_vn_officer`: *"Si Quan Bo Doi T Mac Quan Phuc"* — `Dung.Anh.Trieu` (`CC BY 4.0`)
- `prop_tran_hung_dao`: *"Trần Hưng Đạo"* — `WaitingPony750` (`CC BY 4.0`)
- `prop_tran_hung_dao_carved`: *"TRAN HUNG DAO"* — `hi` (`CC BY 4.0`)
- `prop_asian_warrior`: *"Terracotta Warrior"* — `Abrazafarolas` (`CC BY 4.0`)
- `prop_brothers_in_arms`: *"Brothers in arms"* — `FelixMatveev` (`CC BY 4.0`)
- `prop_soldier_rifle`: *"Soldier holding a rifle"* — `jordipeco` (`CC BY 4.0`)
- `prop_vn_woman_rig`: *"Vietnamese Woman (Basic Rig)"* — `drmanhtan21` (`CC BY-SA 4.0`)
- `prop_vn_man_rig`: *"Vietnamese Man (Basic Rig)"* — `drmanhtan21` (`CC BY-SA 4.0`)
- `prop_mother_child_asian`: *"送子娘娘 Songzi Niangniang 竹根雕 Bamboo root Carving"* — HUNNU Culture Heritage Digital Center (`CC BY 4.0`)

---

## 5. Kết Quả 5 Cổng Kiểm Định Cuối

| Cổng kiểm định | Kết quả thực tế |
|---|---|
| `node tools/build_landmark_manifest.mjs` | **`102 landmarks + 8 specials`** (`MANIFEST_RC=0`) |
| `node scripts/audit_glb.mjs` | **`PASS=122 FAIL=0`** (10/10 tượng mới: **`4.232–9.437 tris · 148,3–324,8 KB · y0=0`**, `GLB_RC=0`) |
| `node scripts/audit_licenses.mjs --allow-pending` | **`232 / 232`** (`139 commercialOk=true`, `0` 3D/GIS pending, `93` thẻ/ảnh chờ, `LIC_RC=0`) |
| `npm test` | **`102 / 102 PASS`** (`901,95 ms`, `TEST_RC=0`) |
| `node tools/build_gh_pages.mjs` | **`259 files | 35.50 MB`** (chỉ `+0,97 MB` so với trước; dư **`19,50 MB`** dưới ngưỡng `55 MB`, `PAGES_RC=0`) |
| Quét xung đột OneDrive (`*-MSI.*`, `*-HoangLinh-PC.*`) | **`0` file xung đột** (`CONFLICT_COUNT=0`) |
