# Báo Cáo Hoàn Thành: Sản Xuất Đầy Đủ 110 / 110 Mô Hình 3D Kiến Trúc Thật — Việt Nam Du Ký AR

> **Ngày hoàn thành:** `21/12/2026` · **Máy thực thi:** `MSI` (`Blender 5.1.2` · `Node v22.14.0` · `Python 3.14.6`)
> **Repo chính thức:** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`
> **Kiến trúc:** Single-GLB Dual-Mode (`CORE_MAIN` tách lõi sa bàn · `ENV_SURROUND` ngoại cảnh Lồng kính)

---

## 1. Tóm Tắt Kết Quả Đạt Được (110 / 110 Công Trình Thật · 122 / 122 GLB PASS)

Hệ thống tài nguyên 3D của **Việt Nam Du Ký AR** đã hoàn thành **100% quy mô 110 công trình thật** trên phạm vi **34 tỉnh/thành phố × 3 cấp kỳ quan (102 models)** + **4 Điểm Cực Tổ Quốc (4 models)** + **4 Cảng Hàng Không Quốc Tế (4 models)**, nâng tổng số file `.glb` đạt chuẩn toàn dự án lên **`122 / 122 GLB PASS`** (gồm `12` GLB bàn cờ/quân cờ/nền tỉnh + `8` specials + `102` landmarks).

| Chỉ số kiểm định | Mục tiêu / Ngưỡng Gate | Kết quả thực tế (đo sau lần sửa cuối) | Trạng thái |
|---|---|---|---|
| **Manifest 3D (`build_landmark_manifest.mjs`)** | `102` landmarks + `8` specials (`110` models) | **`102 landmarks + 8 specials`** (`data/landmark_models_manifest.json`) | ✅ **Đạt 100%** |
| **Kiểm toán `.glb` (`audit_glb.mjs`)** | `<= 12.000` tris · `<= 450` KB · `y0 >= -0.05` · `MAT_*` | **`122 / 122 GLB PASS`** (`456–9.686` tris · `47,3–441,9` KB ở `110` mẫu thật) | ✅ **Đạt 100%** |
| **Cấu trúc `CORE_MAIN` & `ENV_SURROUND`** | `100%` model tách nhóm kép Lồng kính / Sa bàn | **`110 / 110`** có đủ `CORE_MAIN` & `ENV_SURROUND` không rỗng | ✅ **Đạt 100%** |
| **Bản quyền (`audit_licenses.mjs --allow-pending`)** | `100%` file trong `asset_licenses.json` | **`232 / 232`** hồ sơ (`139 commercialOk=true`, **`0` file 3D/GIS pending**) | ✅ **Đạt (`93` ảnh/thẻ chờ duyệt)** |
| **Kiểm thử tự động (`npm test`)** | Toàn bộ 5 suite (`102` test cases) | **`102 / 102 PASS`** (`0 fail`, `0 skipped`, `889,90 ms`) | ✅ **Đạt 100%** |
| **Đóng gói Web (`build_gh_pages.mjs`)** | Build sạch trọn bộ ra `dist-pages/` | **`259` files \| `22,32 MB`** | ✅ **Đạt 100%** |
| **Tracker sản xuất (`model_production_tracker.json`)** | Đủ `110` công trình (`9` Đợt 1 + `101` Đợt 1B–6) | `pilot_done: 9`, `done: 101` (**`110/110` công trình**); `planned: 12` là 12 asset nền | ✅ **Khớp 100%** |

---

## 2. Phân Bổ Sản Xuất Qua 6 Đợt (110 / 110 Công Trình)

| Đợt | Phạm vi địa lý / Loại công trình | Số model | Script Blender & Kitbash | Contact Sheet kiểm định trực quan |
|---|---|---:|---|---|
| **Đợt 1 (Thí điểm + Sketchfab CC BY)** | `cuc_bac`, `ha_noi_l1..3`, `da_nang_l2..3`, `tp_hcm_l1..3` | **9** | [`build_batch1_pilot.py`](scripts/blender/build_batch1_pilot.py) · [`normalize_landmark.py`](scripts/blender/normalize_landmark.py) | [`batch1_pilot_contact_sheet.png`](art/previews/landmarks/batch1_pilot_contact_sheet.png) |
| **Đợt 1B (Đặc biệt & Đà Nẵng–QT)** | `cuc_nam`, `cuc_tay`, `cuc_dong`, `sb_noi_bai`, `sb_da_nang`, `sb_cam_ranh`, `sb_tan_son_nhat`, `da_nang_l1`, `quang_tri_l1..3` | **11** | [`build_batch1b_specials_central.py`](scripts/blender/build_batch1b_specials_central.py) | [`batch1b_contact_sheet.png`](art/previews/landmarks/batch1b_contact_sheet.png) |
| **Đợt 2 (ĐB Sông Hồng & Trung Du)** | `phu_tho_l1..3`, `bac_ninh_l1..3`, `hung_yen_l1..3`, `hai_phong_l1..3`, `quang_ninh_l1..3`, `ninh_binh_l1..3` | **18** | [`build_batch2_red_river_delta.py`](scripts/blender/build_batch2_red_river_delta.py) | [`batch2_contact_sheet.png`](art/previews/landmarks/batch2_contact_sheet.png) |
| **Đợt 3A (Tây Bắc Bộ)** | `son_la_l1..3`, `dien_bien_l1..3`, `lai_chau_l1..3`, `lao_cai_l1..3` | **12** | [`build_batch3a_northwest.py`](scripts/blender/build_batch3a_northwest.py) | [`batch3a_contact_sheet.png`](art/previews/landmarks/batch3a_contact_sheet.png) |
| **Đợt 3B (Đông Bắc Bộ)** | `tuyen_quang_l1..3`, `cao_bang_l1..3`, `thai_nguyen_l1..3`, `lang_son_l1..3` | **12** | [`build_batch3b_northeast.py`](scripts/blender/build_batch3b_northeast.py) | [`batch3b_contact_sheet.png`](art/previews/landmarks/batch3b_contact_sheet.png) |
| **Đợt 4 (Bắc Trung Bộ & Duyên hải Nam Trung Bộ)** | `thanh_hoa_l1..3`, `nghe_an_l1..3`, `ha_tinh_l1..3`, `hue_l1..3`, `quang_ngai_l1..3`, `khanh_hoa_l1..3` | **18** | [`build_batch4_central.py`](scripts/blender/build_batch4_central.py) | [`batch4_contact_sheet.png`](art/previews/landmarks/batch4_contact_sheet.png) |
| **Đợt 5 (Đông Nam Bộ & Tây Nguyên)** | `tay_ninh_l1..3`, `dong_nai_l1..3`, `lam_dong_l1..3`, `dak_lak_l1..3`, `gia_lai_l1..3` | **15** | [`build_batch5_southeast_highlands.py`](scripts/blender/build_batch5_southeast_highlands.py) | [`batch5_contact_sheet.png`](art/previews/landmarks/batch5_contact_sheet.png) |
| **Đợt 6 (Đồng Bằng Sông Cửu Long)** | `ca_mau_l1..3`, `an_giang_l1..3`, `can_tho_l1..3`, `vinh_long_l1..3`, `dong_thap_l1..3` | **15** | [`build_batch6_mekong_delta.py`](scripts/blender/build_batch6_mekong_delta.py) | [`batch6_contact_sheet.png`](art/previews/landmarks/batch6_contact_sheet.png) |
| **TỔNG CỘNG** | **34 tỉnh × 3 cấp + 4 Điểm Cực + 4 Sân bay** | **110** | Kitbash chung: [`kitbash_vn_regions.py`](scripts/blender/kitbash_vn_regions.py) · [`kitbash_vn_arch.py`](scripts/blender/kitbash_vn_arch.py) | **8 Contact Sheets · 110 ảnh 4 góc (`440` render)** |

---

## 3. Chi Tiết Kiểm Định & Sửa Lỗi Trực Quan (Visual Inspection Loops)

Mỗi đợt sau khi xuất `.glb` đều render tự động **4 góc nhìn (`front`, `iso 3/4`, `side`, `back 3/4`)** bằng [`render_landmark_preview.py`](scripts/blender/render_landmark_preview.py), ghép contact sheet qua [`sync_model_registry.py`](tools/sync_model_registry.py) và soi trực tiếp cả contact sheet lẫn ảnh phóng lớn. Các lỗi hình học/thẩm mỹ đã phát hiện và khắc phục triệt để:

### Đợt 5 & Đợt 6 (`30` công trình cuối — `456–4.620` tris, `48,7–166,6` KB, `100% y0 = 0`)
1. **`ca_mau_l2` (Cánh đồng Điện gió Bạc Liêu · Lỗi nghiêm trọng góc cánh quạt):** Vị trí tâm cánh đặt theo `+sin(ba)` nhưng góc xoay Euler Y truyền `-ba` làm 3 cánh tuabin lệch khỏi trục rotor. Đã sửa chuẩn dấu `rotation=(0, ba, 0)` + bổ sung bầu chụp trục (`RotorSpinner`), 3 cánh tỏa đều `120°` gọn gàng.
2. **`vinh_long_l1` (Lò Gạch Cổ Mang Thít · Lỗi lẹm cửa lò):** Bệ đá nón cụt `r_base * 1.05` lấn nhẹ qua mặt trước hốc cửa `KilnMouth`. Đã dời cửa lò ra `ky - r_base * 1.01` và thêm mi gạch vòm phía trên (`KilnMouthLintel`).
3. **`tay_ninh_l2` (Tòa Thánh Tây Ninh):** Mặt tiền giữa 2 tháp chuông trước đây trống; đã bổ sung **3 cửa vòm Tam Đài**, ban công **Nghênh Phong**, biểu tượng **Thiên Nhãn** vàng–xanh và cửa sổ vòm hai bên hành lang.
4. **`lam_dong_l3` (Quảng Trường Lâm Viên Đà Lạt):** Thay chóp trơn bằng cụm **`HoaDaQuyGroup`** gồm bầu nhụy đồng + **`10` cánh hoa Dã Quỳ cong vàng rực** xoay quanh đài hoa nghiêng, đặt song hành bên **Nụ Hoa Atisô** kính xanh.
5. **`dak_lak_l3` (Bảo Tàng Thế Giới Cà Phê):** Chỉnh cao độ và khoảng cách `5` khối nhà dài Ê-đê giao nhau theo nhịp bậc thang rõ rệt để triệt tiêu tình trạng gờ nóc mái cắt xuyên giữa mái bên cạnh.
6. **`dong_nai_l3` (Nhà Máy Thủy Điện Trị An):** Chia hai khối đồi ven đập thành bờ taluy giật cấp kết hợp chóp núi xanh phía trước/sau hồ chứa thay cho vách hộp đứng.

### Các Đợt trước (Đợt 1B → Đợt 4) đã được chốt sạch trước đó
- **Đợt 1B:** Sửa biển GPS `cuc_nam`, gờ biển `cuc_tay`, hướng đỗ & bảng hiệu 4 sân bay, mũi đảo `da_nang_l1`, vách Karst 4 phía `quang_tri_l3`.
- **Đợt 2:** Sửa vòm 4 mặt `bac_ninh_l2`, Tam Quan 2 mặt (`phu_tho_l3`, `bac_ninh_l1`, `hung_yen_l1`, `hai_phong_l2`), kè kín hồ Đập Hòa Bình `phu_tho_l2`, mỏ Hòn Trống Mái `quang_ninh_l3`, mặt sau Nhà hát lớn `hai_phong_l1`, thuyền nan `ninh_binh_l3`.
- **Đợt 3 (`3A` & `3B`):** Chỉnh vị trí biển Fansipan & hào quang `lao_cai_l3`, dãy Karst hậu cảnh Thác Bản Giốc `cao_bang_l2`, vòm Hang Cốc Bó & cọc cầu `cao_bang_l3`.
- **Đợt 4:** Khắc phục lỗi `Blender children` sắp xếp theo chữ cái khiến hồ sen `nghe_an_l3` bị kéo lệch; kiểm chứng lại qua `nghe_an_l3.png`.

---

## 4. Ghi Nhận Thẳng Thắn & Bước Tiếp Theo Cho Dự Án

- **Đã đồng bộ sạch giữa 2 workspace:** Repo chính `Viet_Nam_Du_Ky_AR` và bản gương an toàn `Monopoly Việt` (loại trừ `.env`, `art/imports`, `art/raw_3d`, `.git`, `node_modules`, `dist-pages`) đều vượt qua `audit_glb.mjs` (**`122/122 PASS`**) và `npm test` (**`102/102 PASS`**).
- **Hạn mức bản quyền trước phát hành thương mại (`RV-023`):** Toàn bộ **`122 / 122` file 3D `.glb`** và ranh giới GIS đã đạt `commercialOk = true`; riêng **`93` mục thẻ Canva / ảnh tư liệu lịch sử** (`card: 51, photo: 42`) vẫn giữ `commercialOk = false` chờ rà soát nguồn gốc thương mại theo gate `audit_licenses.mjs` (không dùng `--allow-pending` khi phát hành chính thức).
- **Kiểm thử WebGL live trên trình duyệt:** Toàn bộ 110 ảnh 4 góc đã được soi trực quan ở bước render Blender; tuy nhiên chưa chạy quay/chụp trực tiếp toàn bộ `110` công trình trong headless Chrome WebGL ở phiên này — khuyến nghị Thầy test nhanh trên trình duyệt khi triển khai lên `vietnamduky.vercel.app` / GitHub Pages.
