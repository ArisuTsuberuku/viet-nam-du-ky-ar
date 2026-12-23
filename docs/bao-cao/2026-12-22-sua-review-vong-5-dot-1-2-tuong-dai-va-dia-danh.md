# Báo Cáo Sửa Review Vòng 5 · Đợt 1 & Đợt 2 (21 Công Trình Trọng Điểm · `RV-034..040`)

> **Ngày:** 22/12/2026 (`MSI`) · **Trạng thái:** Hoàn tất kỹ thuật & kiểm định trực quan Đợt 1–2 — **Đang chờ Thầy Vũ Hoàng Linh duyệt 2 bảng đối chiếu `Ảnh thật | 3D` trước khi sang Đợt 3 (`RV-037`) & Đợt 4.**
> **Bảng đối chiếu đính kèm:**
> - [`compare_rv034_rv035_10_statues.png`](../../art/previews/landmarks/compare_rv034_rv035_10_statues.png) — 10 tượng đài (`RV-034`, `RV-035`)
> - [`compare_rv036_rv038_11_arch_bugs.png`](../../art/previews/landmarks/compare_rv036_rv038_11_arch_bugs.png) — 11 công trình kiến trúc, cảnh quan & lỗi kỹ thuật (`RV-036`, `RV-038`)

---

## 1. Tổng Quan Phạm Vi Đã Sửa (Đợt 1 & Đợt 2)

1. **`RV-040` (`DA_SUA`) — 10 lời giới thiệu trong [`data/landmarks_lore.json`](../../data/landmarks_lore.json):** Đã sửa toàn bộ 10 mục sai/mâu thuẫn thực tế (Điện gió Bạc Liêu biển Đông, Tháp chuông Đồng Lộc 7 tầng, Tượng Bác Hồ Lai Châu đá xanh Thanh Hóa, Chùa Một Cột thống nhất cột trụ, v.v.).
2. **`RV-039` (`DA_SUA`) — Kho ảnh tham chiếu thật `110 / 110` (`art/references/landmarks/`):**
   - Nâng cấp [`tools/fetch_landmark_refs.py`](../../tools/fetch_landmark_refs.py) (retry HTTP 429, hỗ trợ `en.wikipedia.org`, ngưỡng màu `0.038`, sửa `REJECT_TITLE_RE`, không xóa nhầm khi giữ ảnh cũ) và bổ sung [`tools/fetch_press_refs.py`](../../tools/fetch_press_refs.py) cho các di tích địa phương từ nguồn báo chí chính thống (`commercialOk: false, usage: "local-modeling-reference-only"` — không đóng gói ra repo phát hành hay thư mục gương).
   - Cập nhật [`data/model_production_tracker.json`](../../data/model_production_tracker.json): `hasReference=true` & `refCount >= 2` cho **`110 / 110`** công trình active; **`reviewedAgainstPhoto=true` (`21 / 110`)** cho toàn bộ 21 mẫu Đợt 1–2 đã soi ảnh đối chiếu.
   - `node scripts/audit_references.mjs --strict`: **`110 / 110`** đạt chuẩn `>= 2` ảnh + `source.json` hợp lệ *(ghi chú nhỏ: tại `quang_ngai_l3`, `ref_01.jpg` là ảnh 3 tráng sĩ Hoàng Sa rất nét, `ref_02.jpg` là ảnh đoàn lễ viếng trước cổng di tích do ảnh báo chí khác cùng URL trùng hash)*.
3. **`RV-034` (`DA_SUA`) & `RV-035` (`DA_SUA`) — 10 tượng đài điêu khắc lại chuẩn từng nhân vật:**
   - Gỡ bỏ hoàn toàn hàm `create_uncle_ho_statue_hd` và toàn bộ các prop Sketchfab mượn sai nhân vật/văn hóa (`prop_vn_officer`, `prop_bac_ho_bust`, `prop_vn_man_rig`, `prop_vn_woman_rig`, `prop_bodhisattva_standing`, `prop_mother_child_asian`, `prop_asian_warrior`, `prop_tran_hung_dao`, `prop_brothers_in_arms`, `prop_soldier_rifle`).
   - Xây dựng trình điêu khắc `bmesh` + Voxel Remesh thống nhất [`create_sculpted_figure_group_hd`](../../scripts/blender/kitbash_vn_hd_extra.py) (tách ống quần dưới áo đại cán, ve cổ áo, gân áo giáp + ủng, mũ cối vành rộng, cờ đồng uốn chéo `tilt_z`, thống nhất một vật liệu đồng hoặc đá cho từng cụm).
   - Kết quả từng mẫu:
     - `phu_tho_l2`: Đập đá đổ Hòa Bình chữ `THỦY ĐIỆN HÒA BÌNH` + 3 khoang xả + tượng Bác Hồ đá granite sáng giơ tay hướng sông Đà (`prop_rocks_pack` CC BY 4.0).
     - `nghe_an_l2`: Tượng Bác Hồ đá granite Bình Định (tỷ lệ tượng:bệ ~ `2,4:1`), biển Quảng trường HCM Vinh (`plq_vinh_uncle`), phù điêu núi Chung đá sáng (`138,3 KB`).
     - `lai_chau_l3`: Cụm 7 nhân vật đá xanh Thanh Hóa nguyên khối (`154,4 KB`).
     - `hai_phong_l3`: 3 bệ đá riêng, đồng hun mờ thống nhất; giữ `prop_tran_hung_dao_carved` (`CC BY 4.0`) cho Trần Hưng Đạo ở giữa, điêu khắc riêng Ngô Quyền bên trái & Lê Đại Hành bên phải + 16 cọc Bạch Đằng (`307,6 KB`).
     - `gia_lai_l2`: Tượng Hoàng đế Quang Trung giáp trụ đồng hun tay phải giơ chào, tay trái đặt đốc kiếm trên bệ đá đen bóng & bảo tàng Tây Sơn (`194,8 KB`).
     - `quang_ngai_l3`: Bệ mũi thuyền đá sa thạch, bia `Vạn lý Hoàng Sa` & bia chỉ dụ Minh Mạng 1836 thuôn phía sau + 3 dân binh sa thạch nguyên khối (`163,7 KB`).
     - `dien_bien_l3`: 3 chiến sĩ mũ cối đội hình tách nhịp + em bé dân tộc Thái + lá cờ đồng bay chéo sống động (`158,4 KB`).
     - `dong_nai_l2`: Tháp vút granite ~21m trên vòm 3 chân + 3 chiến sĩ mũ cối + 2 cánh cung phù điêu (`133,7 KB`).
     - `tay_ninh_l3`: Cải biến phôi `da_nang_l2_statue_raw.glb` (`Taniyama Kannon Statue`, `CC BY 4.0`) sang đồng đỏ mờ thống nhất kèm vương miện, hào quang nhỏ, bắt ấn & bình cam lộ trên đài sen đá đen (`122,3 KB`).
     - `lang_son_l2`: Thay hoàn toàn tượng ngoại bằng khối đá vôi tự nhiên Hòn Vọng Phu cắm chắc xuống đỉnh núi Tô Thị 1 chỏm & Thành Nhà Mạc (`193,1 KB`).
4. **`RV-036` (`DA_SUA`) & `RV-038` (Đợt 2 hoàn tất — `DANG_SUA` cho Đợt 3/4) — 11 công trình kiến trúc, cảnh quan & bộ render:**
   - Nâng cấp [`render_landmark_preview.py`](../../scripts/blender/render_landmark_preview.py): đèn chính lệch 45°, khung gần ~80%, `--stamp-ids`, `--compare-ids`.
   - Bổ sung bộ dùng chung trong `kitbash_vn_hd_extra.py`: `create_karst_peak_hd`, `create_waterfall_curtain_hd`, `create_vn_boat_hd` (`be_tre`, `xuong_ba_la`...), bỏ `prop_rowboat` Tây Âu khỏi `cao_bang_l2` và `ninh_binh_l3`.
   - Sửa trọn 11 mẫu: `dong_thap_l1` (mặt tiền 2 tầng 7 vòm kiểu La Mã + 3 cổ lầu mái ngói, bỏ 5 vòm củ hành), `ha_noi_l3` (tách đảo Tháp Rùa khỏi Cầu Thê Húc dẫn vào Đền Ngọc Sơn, đá xám rêu chuẩn), `ha_tinh_l3` (Tháp chuông bát giác 7 tầng mái đỏ + 10 phần mộ trắng + obelisk `327,1 KB`), `cao_bang_l2` (Thác Bản Giốc 3 tầng 9 dải thác mặt trước + 2 bè tre `330,2 KB`), `tay_ninh_l2` (`214,6 KB`), `tuyen_quang_l1` (tường phẳng gạch cổ không răng cưa `150,9 KB`), `ninh_binh_l3` (Thủy Đình 4 mặt cột son thoáng, bỏ nhũ đá & thuyền Tây Âu `343,3 KB`), `thanh_hoa_l3` (Cổng Nam 3 cuốn đá xanh `108,3 KB`), `quang_tri_l1` (tách cổng thành với đài 81 ngày đêm `295,8 KB`), `quang_ninh_l2` (bỏ 3 cục mây, kéo lộ bậc thang & dây xích nối liền, Chùa Đồng 1 tầng mái cong `234,0 KB`), `ha_noi_l1` (`364,9 KB`).

---

## 2. Kết Quả 6 Cổng Kiểm Toán & Dữ Liệu

| Cổng kiểm tra | Lệnh chạy | Kết quả đo được |
|---|---|---|
| **Manifest 3D** | `node tools/build_landmark_manifest.mjs` | `102 landmarks + 8 specials` (`110` công trình thật) |
| **Hình học GLB** | `node scripts/audit_glb.mjs` | **`122 / 122 PASS`** (100% dưới 12.000 tris & 450 KB, `y0=0`) |
| **Giấy phép** | `node scripts/audit_licenses.mjs --allow-pending` | **`232 / 232` đạt độ phủ** (`139 commercialOk=true`, `0` model 3D/GIS pending, `93` thẻ/ảnh chờ) |
| **Ảnh tham chiếu** | `node scripts/audit_references.mjs --strict` | **`110 / 110 PASS`** (`>= 2` ảnh + `source.json` hợp lệ; `reviewedAgainstPhoto: 21/110`) |
| **Bộ Test Tự Động** | `npm test` | **`102 / 102 PASS`** (`5` suites, `0` lỗi, `919,08 ms`) |
| **Đóng gói Pages & OneDrive** | `node tools/build_gh_pages.mjs` | **`259 files / 35,30 MB`** (`<= 55 MB`); **`0` tệp xung đột** `-(MSI\|HoangLinh-PC).*` |

---

## 3. Việc Còn Lại Sau Khi Thầy Duyệt Đợt 1–2

- **Đợt 3 (`RV-037`):** Tách khuôn mái Khmer (`ca_mau_l3`, `can_tho_l2`, `vinh_long_l2`), Đền Kiếp Bạc / Văn Miếu (`hai_phong_l2`, `cao_bang_l1`, `ha_tinh_l1`, `ha_tinh_l2`, `lai_chau_l1`), chùa miền Tây (`ca_mau_l1`, `can_tho_l1`, `dong_thap_l2`), tháp Chăm (`dak_lak_l1`, `khanh_hoa_l1`, `lam_dong_l1`, `gia_lai_l1`) và 4 sân bay.
- **Đợt 4 (`RV-038` còn lại):** Xử lý các mẫu hạng B còn lại (`dak_lak_l2` giữ nguyên cụm đá bất đối xứng theo nhận xét thực tế, chỉnh `quang_ngai_l2` màu trắng ngọn hải đăng, kiểm tra `an_giang_l3`/`kien_giang`, gạch Chăm/ngói xanh lục) và render lại đồng bộ toàn bộ 110 ảnh.
