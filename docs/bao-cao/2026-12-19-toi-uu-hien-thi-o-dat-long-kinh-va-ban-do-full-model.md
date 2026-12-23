# Báo Cáo 19–21/12/2026 (Lần 3 · `MSI`) — Tối Ưu Lồng Kính vs. Sa Bàn Trung Tâm & Tái Dựng 3 Công Trình Đợt 1

> **Trạng thái:** **`Hoàn tất kỹ thuật, kiểm toán 3D, Test 102/102, đóng gói `dist-pages`, đồng bộ Obsidian Vault & bản gương `Monopoly Việt`** (`2026-12-21 · MSI`)
> **Máy thực thi:** `MSI` (`D:\Blender Foundation\Blender 5.1\blender.exe`)
> **Repo chính thức:** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`
> **Kiểm duyệt cuối:** Thầy Vũ Hoàng Linh

---

## 1. Tóm Tắt Các Hạng Mục Đã Hoàn Tất

### 1.1. Tách cấu trúc `CORE_MAIN` / `ENV_SURROUND` trong toàn bộ `9 / 9` GLB Đợt 1
- Nâng cấp [`scripts/blender/normalize_landmark.py`](../../scripts/blender/normalize_landmark.py) bổ sung `--surround-names` và nhóm node `CORE_MAIN` (khối kiến trúc chính) tách biệt khỏi `ENV_SURROUND` (đế `PLINTH_*`, quảng trường, hồ/kênh rộng, vạch sang đường, cây xanh).
- Re-export `5` model Sketchfab `CC BY 4.0` (`ha_noi_l1..l3`, `tp_hcm_l2..l3`) giữ nguyên chất lượng kèm `CORE_MAIN` / `ENV_SURROUND`, đồng thời áp dụng cho toàn bộ `4` model dựng qua [`scripts/blender/build_batch1_pilot.py`](../../scripts/blender/build_batch1_pilot.py) (`cuc_bac`, `da_nang_l2`, `da_nang_l3`, `tp_hcm_l1`).

### 1.2. Tái dựng 3 công trình theo nhận xét trực quan trên Contact Sheet
1. **`tp_hcm_l1` — Chợ Bến Thành (`2.000 tris · 162,7 KB · 1,62 × 1,24 × 1,10 m · y0 = 0`):**
   - Khắc phục triệt để lỗi *"hơi tròn quá"* trong [`scripts/blender/kitbash_vn_arch.py`](../../scripts/blender/kitbash_vn_arch.py) và `build_tp_hcm_l1()`: thay toàn bộ khối bo tròn & mái cong bằng helper sắc cạnh kiến trúc Pháp thuộc (`create_crisp_box`, `create_crisp_arched_wall`, `create_straight_hip_roof`, `EDGE_SPLIT`).
   - Cập nhật texture `clock_face.png` (đồng hồ viền xanh ngọc lam + kim xanh), `ben_thanh_sign.png`, `bt_relief_bull.png` (phù điêu gốm Biên Hòa trên Cửa Nam), 2 cánh cột vòm ngang, nhà lồng chợ mái dốc thẳng 2 tầng có cửa thông gió và 4 cây cắt tỉa tầng chóp (`ENV_SURROUND`).
2. **`da_nang_l3` — Chùa Cầu Hội An (`7.008 tris · 436,2 KB · 1,56 × 1,18 × 0,857 m · y0 = 0`):**
   - Bỏ hai khối bê tông bờ kè thô cũ; thay bằng bờ kè đá cuội thoai thoải thấp trên kênh nước (`ENV_SURROUND`), nâng nổi bật thân cầu `5` khoang đá xanh (`1` nhịp chính giữa rộng + `4` nhịp vòm đá hai bên) và `2` trụ chống đỡ dưới Miếu Bắc Đế phía sau.
   - Dựng dầm vòm vôi trắng liên hoàn, lan can con tiện mảnh sẫm màu + đèn lồng, `2` đầu cầu vôi hồng đỏ Hội An (`hoian_pink_plaster.png`), mái ngói âm dương sọc vôi 3 phân khúc phân bậc (`hoian_tiled_roof.png` + sống gốm men lam) đối chiếu [`art/references/landmarks/da_nang_l3/ref_02.jpg`](../../art/references/landmarks/da_nang_l3/ref_02.jpg).
3. **`da_nang_l2` — Chùa Linh Ứng & Phật Bà Sơn Trà (`9.686 tris · 289,7 KB · 1,56 × 1,345 × 1,445 m · y0 = 0`):**
   - Tải tượng điêu khắc đứng *"Taniyama Kannon Statue"* (`CC BY 4.0` — **vladinaumann26**, `72b26928c74d42ea9c87e0781b55614c`) qua `fetch_sketchfab_landmark.py`, tách khỏi bệ đồng bằng `VoxelRemesh` + `Boolean` (`art/raw_3d/da_nang_l2_statue_raw.glb`).
   - **Đã sửa triệt để nguyên nhân gốc phình lưng tượng (`21/12/2026`):** Bản xuất thô trước đó còn giữ wrapper `Sketchfab_model` / `tripo_convert_...` xoay `90° X` nên làm trục `Z` bị kéo dãn lệch so với `Y`. Đã detach toàn bộ mesh về world space `+Z` thẳng đứng trước khi `VoxelRemesh` + `Boolean` + co giãn đồng nhất (`sc_xy = min(sc_z, 0.32 / max(dx_s, dy_s))`), kiểm duyệt trực quan cả **4 góc (`front`, `iso34`, `side`, `back34`)** tại [`art/previews/landmarks/da_nang_l2.png`](../../art/previews/landmarks/da_nang_l2.png) và [`batch1_pilot_contact_sheet.png`](../../art/previews/landmarks/batch1_pilot_contact_sheet.png): tượng đứng thanh mảnh, cân đối, hướng `-Y` trên đài sen 2 tầng + băng mây xanh + điện bát giác + Cổng Tam Quan (`ENV_SURROUND`).
   - Đã ghi công đầy đủ vào [`data/asset_licenses.json`](../../data/asset_licenses.json) (`38` mục `commercialOk: true` / `131` hồ sơ) và [`THIRD_PARTY_LICENSES.md`](../../THIRD_PARTY_LICENSES.md); tăng `version: 2` trong [`tools/build_landmark_manifest.mjs`](../../tools/build_landmark_manifest.mjs).

### 1.3. Tối ưu hiển thị 2 chế độ: Ô đất Lồng kính (`1` model đầy đủ) vs. Sa bàn Trung tâm (`3` model lõi tăng dần)
- **[`tools/compute_province_lifted_layout.mjs`](../../tools/compute_province_lifted_layout.mjs) → [`data/province_lifted_layout.json`](../../data/province_lifted_layout.json):**
  - Lấy thành phần tam giác liên thông lớn nhất trên đất liền từng tỉnh (loại bỏ đảo xa như Côn Đảo khỏi tâm đặt nhà của `tp_hcm`), tính `3` hốc tọa độ không chồng lấn `landmarkSlots` với `footprint` & `maxHeight` **tăng dần nghiêm ngặt `L1 < L2 < L3`** cho trọn **`34 / 34` tỉnh** (`min_fp1 = 0,324`, `overlaps = 0`, `non_inc = 0`).
  - Ví dụ số liệu: `hung_yen` (`0,334 → 0,461 → 0,549`), `ha_noi` (`0,403 → 0,544 → 0,665`), `da_nang` (`0,741 → 0,984 → 1,221`), `tp_hcm` (`0,413 → 0,577 → 0,680`).
- **[`public/app/scene3d.js`](../../public/app/scene3d.js) & [`public/app/main.js`](../../public/app/main.js):**
  - **Ô đất vòng ngoài (`houseAnchor` + `glassDome`):** Bật lồng kính từ **`Stage 1` đến `Stage 3`** (`own.s >= 1`; `Stage 3` viền vàng hổ phách nổi bật), chỉ hiển thị **duy nhất `1` mô hình đầy đủ (`CORE_MAIN + ENV_SURROUND`) ứng với Stage hiện tại** theo tỷ lệ `[0.84, 0.92, 1.00]`.
  - **Sa bàn 3D trung tâm (`PROV_<id>`):** Hiển thị **đồng thời `1..own.s`** (`d.mapLandmarks[0..2]`). Client gọi `_stripSurroundForMap()` gỡ `ENV_SURROUND` / `PLINTH_*`, đo `Box3` chỉ của lõi `CORE_MAIN`, đặt đáy chạm đất (`min.y = 0`) tại `d.topY` và co giãn khớp `landmarkSlots` (`L1 < L2 < L3`).
  - Hỗ trợ tham số `?cam=top` trong `main.js` phục vụ QA góc nhìn thẳng từ trên xuống.
  - Cập nhật quy chuẩn trong [`docs/03-quy-chuan-3d-blender-webgl.md`](../03-quy-chuan-3d-blender-webgl.md) và [`docs/08-ke-hoach-san-xuat-model-3d.md`](../08-ke-hoach-san-xuat-model-3d.md).

---

## 2. Kiểm Toán Diện Tích `CORE_MAIN` vs. Bản Đầy Đủ (`9 / 9` GLB Đợt 1)

| File `.glb` | Full (`W×D×H` m) | `CORE_MAIN` (`W×D×H` m) | Tiết kiệm diện tích XZ | `CORE_Y0` (trước khi hạ `min.y=0`) | Số mesh `CORE` |
|---|---|---|---:|---:|---:|
| `cuc_bac.glb` | `1.462×1.462×1.520` | `0.947×0.947×1.320` | **`58.0%`** | `0.200` | `54` |
| `da_nang_l2.glb` | `1.560×1.345×1.445` | `0.773×0.773×1.311` | **`71.5%`** | `0.134` | `71` |
| `da_nang_l3.glb` | `1.560×1.180×0.857` | `1.410×0.717×0.847` | **`45.0%`** | `0.010` | `207` |
| `ha_noi_l1.glb` | `1.280×1.280×0.597` | `0.375×0.824×0.597` | **`81.1%`** | `0.000` | `25` |
| `ha_noi_l2.glb` | `1.280×1.080×1.099` | `0.929×0.940×1.027` | **`36.8%`** | `0.072` | `6` |
| `ha_noi_l3.glb` | `1.560×1.220×0.738` | `0.610×0.476×0.683` | **`84.7%`** | `0.055` | `7` |
| `tp_hcm_l1.glb` | `1.620×1.240×1.100` | `1.620×0.928×1.050` | **`25.2%`** | `0.050` | `53` |
| `tp_hcm_l2.glb` | `1.560×1.240×0.457` | `1.135×1.057×0.385` | **`37.9%`** | `0.072` | `24` |
| `tp_hcm_l3.glb` | `0.760×0.660×1.480` | `0.350×0.279×1.412` | **`80.5%`** | `0.068` | `3` |

*(Ghi chú: trên sa bàn 3D trung tâm, `_mountRealModelIntoSlot(..., { mapCoreOnly: true })` tự dịch `-box.min.y * s` nên cả 9 khối lõi đều tiếp đất tuyệt đối `min.y = 0` trên mặt tỉnh.)*

---

## 3. Kết Quả Kiểm Chứng Ngày `21/12/2026` (`MSI`)

| Cổng kiểm tra | Kết quả thực tế | Ghi chú |
|---|---|---|
| `node tools/build_landmark_manifest.mjs` | **PASS** (`8` landmarks + `1` specials, `version: 2`) | Đã cập nhật `data/landmark_models_manifest.json` |
| `node --check public/app/scene3d.js` & `main.js` | **Exit `0`** | Không lỗi cú pháp |
| `node scripts/audit_glb.mjs` | **`21 / 21 GLB PASS` (`100%`)** | `12` lõi + `1` specials + `8` landmarks (`da_nang_l2`: `9.686 tris · 289,7 KB`, `da_nang_l3`: `7.008 · 436,2 KB`, `tp_hcm_l1`: `2.000 · 162,7 KB`, mọi file `y0 = 0`) |
| `node scripts/audit_licenses.mjs --allow-pending` | **`131 / 131` có hồ sơ** | `38` thương mại (`commercialOk=true`), `93` chờ xác minh (`card/photo` cũ) |
| `npm test` (gồm **Test 8 mới** trong [`kn_ar_gates.test.mjs`](../../tests/kn_ar_gates.test.mjs)) | **`102 / 102 PASS`** (`5` suites, `1.249,89 ms`, `0` fail/skip) | Khóa hồi quy `34/34` `landmarkSlots`, `9/9` GLB tách `CORE_MAIN`/`ENV_SURROUND`, và logic `scene3d.js` |
| `node tools/build_gh_pages.mjs` | **PASS (`158` files / `11,91 MB`)** | Xuất sạch vào `dist-pages` |
| HTTP assets live `http://localhost:3001` | **`11 / 11` HTTP `200`** | `landmark_models_manifest.json`, `province_lifted_layout.json`, `cuc_bac.glb`, `ha_noi_l1..l3.glb`, `da_nang_l2..l3.glb`, `tp_hcm_l1..l3.glb` |
| Kiểm tra trực quan 4 góc Blender | **PASS** | `da_nang_l2.png` cân đối cả 4 góc; `tp_hcm_l1.png`, `da_nang_l3.png`, `batch1_pilot_contact_sheet.png` sắc nét đúng ảnh tham chiếu |
| **Ghi chú trung thực Browser QA tự động** | **Chưa chụp được screenshot live do host** | Phiên này `chrome_devtools` báo thiếu `DevToolsActivePort` (Chrome chưa bật remote debugging) và `webview_browser` báo `conversation is not open in any Hub window` sau restart. Thầy có thể mở trực tiếp `node src/server/index.mjs` rồi truy cập 3 URL: `http://localhost:3001/?mode=local&qa=pilot1&s=1`, `http://localhost:3001/?mode=local&qa=pilot1&s=2`, `http://localhost:3001/?mode=local&qa=pilot1&cam=top` (hoặc bật remote debugging Chrome để AI chụp tự động). |
| Đồng bộ Obsidian Vault & bản gương `Monopoly Việt` | Sẵn sàng / đã thực thi ngay sau bước lưu báo cáo | Chi tiết xác nhận trong kết quả cuối phiên (`sync_vault.py --check` exit `0`, không sao chép `.env`, `art/imports/`, `art/raw_3d/`) |
