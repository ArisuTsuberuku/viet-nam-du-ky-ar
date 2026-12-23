# Báo Cáo 22/12/2026 — Dựng Lại 7 Biểu Tượng Mức 1 · Nhóm 1 Theo Ảnh Thật (`RV-045`)

> **Ngày hoàn thành:** 22/12/2026 · **Máy thực hiện:** `MSI` · **Giai đoạn:** Kiểm thử & chuẩn hóa mô hình 3D (`RV-045` — Mức 1, Nhóm 1: 7 biểu tượng quen thuộc nhất)
> **Bảng đối chiếu 4 góc vs ảnh thật:** [`art/previews/landmarks/compare_m1_nhom1_7_icons.png`](../../art/previews/landmarks/compare_m1_nhom1_7_icons.png)
> **Bản sao lưu mô hình/dữ liệu cũ:** `archive/2026-12-22-nhom1-cu/` *(chưa build `dist-pages`, chờ Thầy Vũ Hoàng Linh duyệt hình trước khi sang Nhóm 2)*

---

## 1. Phạm Vi Công Việc Đã Thực Hiện

Áp dụng quy trình [`docs/09-huong-dan-tac-tuong-3d-chi-tiet.md`](../09-huong-dan-tac-tuong-3d-chi-tiet.md) và thứ tự ưu tiên trong [`docs/review-va-phan-bien/2026-12-22-claude-uu-tien-87-khoi-con-lai.md`](../review-va-phan-bien/2026-12-22-claude-uu-tien-87-khoi-con-lai.md) (`RV-045`), đã rà soát lại toàn bộ thư mục ảnh tham chiếu và dựng mới hoàn toàn **7 mô hình Mức 1 · Nhóm 1** bằng Blender `5.1.2` trong [`scripts/blender/build_arch_scenes_m1.py`](../../scripts/blender/build_arch_scenes_m1.py) và [`scripts/blender/statue_sculpt/make_textures.py`](../../scripts/blender/statue_sculpt/make_textures.py), giữ nguyên tách 2 nhóm node `CORE_MAIN` / `ENV_SURROUND`, `y0 = 0`, `<= 12.000 tris`, `<= 450 KB`.

### A. Sửa Thư Mục Ảnh Tham Chiếu (`art/references/landmarks/`)

- `hue_l3`: Thay 3 ảnh nhầm địa danh (Chùa Thiên Mụ, Điện Thái Hòa, Hồ Tịnh Tâm) bằng **5 ảnh thật Ngọ Môn & Lầu Ngũ Phụng** (`refCount: 5`).
- `lam_dong_l3`: Thay 3 ảnh nhầm (Ga Đà Lạt) bằng **6 ảnh thật Quảng trường Lâm Viên** gồm ảnh Hoa Dã Quỳ, cận cảnh Nụ Atisô trong hồ nước và góc nhìn trên cao (`refCount: 6`).
- `ha_noi_l2`: Giữ `ref_01..03`, bổ sung ảnh thấy rõ Giếng Thiên Quang phía sau thành `ref_04` (`refCount: 4`).
- `khanh_hoa_l2`: Giữ `ref_01`, thay ảnh bãi biển bằng 3 ảnh cận/toàn cảnh Tháp Trầm Hương (`refCount: 4`).
- `hai_phong_l1`: Sắp lại ảnh 3/4 ban ngày làm `ref_01`, ảnh chính diện làm `ref_02`, đủ 4 góc (`refCount: 4`).
- `quang_ngai_l1`: Đưa 2 ảnh ngoại thất toàn cảnh Nhà thờ Gỗ Kon Tum lên `ref_01..02`, giữ ảnh chi tiết hiên/cửa sổ ở `ref_03..05` (`refCount: 5`).
- `bac_ninh_l2`: Giữ ảnh mặt trước Chùa Dâu (`ref_01`), bổ sung ảnh cận Tháp Hòa Phong thấy 4 trụ góc vôi trắng và gờ gạch (`ref_02`), giữ Tiền Đường (`ref_03`) và bổ sung toàn cảnh (`ref_04`) (`refCount: 4`).

### B. So Sánh Mô Hình Cũ vs Mới (Đo Tại `public/models/landmarks/`)

| Mã công trình | Tên địa danh | Cũ (`tris / KB`) | Mới (`tris / KB`) | Kích thước bounding (`y0`) | Bản quyền mới | Tóm tắt sửa hình khối theo ảnh thật |
|---|---|---|---|---|---|---|
| `ha_noi_l2` | **Khuê Văn Các** (Văn Miếu) | `6.861 / 424,0 KB` | **`4.694 / 171,7 KB`** | `1.56×1.24×0.95 (y0=0)` | `Internal-Project` *(thay mẫu Sketchfab cũ)* | 4 trụ vôi trắng đắp nổi đứng thẳng, gác son 4 cửa tròn 8 nan rỗng xuyên thấu, hoành phi `KHUÊ VĂN CÁC`, 2 tầng 8 mái ngói nâu xám cổ, tường gạch có cổng vòm & **Giếng Thiên Quang** phía sau |
| `hue_l3` | **Ngọ Môn & Lầu Ngũ Phụng** | `8.350 / 343,0 KB` | **`7.738 / 253,6 KB`** | `1.56×1.24×0.545 (y0=0)` | `Internal-Project` | Đài chữ U gạch vồ nằm ngang (`tex_nm_da`) có oculus + 2 cửa vòm Tả/Hữu Dịch Môn; tường giữa đá xám với **3 cửa chữ nhật**; lầu giữa **Hoàng Lưu Ly** vàng rộng cao nhất, 2 bên & 2 cánh **Thanh Lưu Ly** xanh lục; cầu Trung Đạo có lan can con tiện |
| `khanh_hoa_l2` | **Tháp Trầm Hương** | `2.662 / 120,1 KB` | **`5.082 / 136,6 KB`** | `1.56×1.24×1.12 (y0=0)` | `Internal-Project` *(bỏ prop cọ Sketchfab)* | 5 cánh lớn màu cam đất cuộn xoắn quanh lõi kính xanh tối thấy sàn tầng, 5 cánh trong + chóp búp sen múi cam đất (bỏ đèn sáng & vảy hồng), 5 cụm sóng mây mịn chân tháp, tường `THÁP TRẦM HƯƠNG` tách gọn bên phải bậc thang |
| `lam_dong_l3` | **Quảng trường Lâm Viên** | `2.814 / 91,2 KB` | **`2.494 / 142,5 KB`** | `1.56×1.24×0.479 (y0=0)` | `Internal-Project` | **Hoa Dã Quỳ** nghiêng rộng với 12 cánh kính lưới vàng xếp lớp quanh giếng trời kính xanh sâu & chân kính xanh đậm; **Nụ Atisô** giọt nước nghiêng trái đặt trong hồ tròn, 6 dải kính xoắn ốc bậc thang xen vàng lục và xanh ngọc |
| `hai_phong_l1` | **Nhà hát lớn Hải Phòng** | `8.484 / 284,4 KB` | **`6.464 / 151,9 KB`** | `1.56×1.24×0.746 (y0=0)` | `Internal-Project` | Bỏ hiên nhô, bỏ trán tam giác tổng & bỏ mái Mansard đen; dựng mặt tiền phẳng vàng ấm tân cổ điển với **4 cột trắng áp tường**, 3 cửa trệt, 3 cửa sổ ban công đỏ & trán riêng, attic `NHÀ HÁT THÀNH PHỐ` + cờ đỏ, 2 cánh có mái hiên sắt tối, thêm 5 gian cửa sổ mặt sau |
| `quang_ngai_l1` | **Nhà thờ gỗ Kon Tum** | `2.036 / 114,5 KB` | **`4.125 / 149,7 KB`** | `1.56×1.24×1.142 (y0=0)` | `Internal-Project` | Nền nhà sàn & bậc thang rộng, thân gỗ cà chít + tầng lấy sáng trắng + mái ngói nâu dốc đứng, cửa sổ hoa hồng UV phẳng + 5 vòm mù dưới hoa hồng, 2 hành lang cột vòm với **4 mái đầu hồi phụ nhô ngang** mỗi bên, tháp chuông gỗ mảnh 2 nấc & chóp cao |
| `bac_ninh_l2` | **Tháp Hòa Phong** (Chùa Dâu) | `7.272 / 331,8 KB` | **`3.328 / 132,8 KB`** | `1.56×1.24×0.992 (y0=0)` | `Internal-Project` | Bổ sung dãy **Tiền Đường 9 gian 1 mái** dài phía trước sân trục đá xám; dựng Tháp Hòa Phong phía sau bằng gạch mộc nâu ấm 3 tầng vuông chắc nịch, **4 trụ góc vôi trắng**, gờ gạch giật cấp (không mái xòe giữa tầng), bia `HÒA PHONG`, 4 kìm góc trắng, chóp bầu gạch thấp, nhìn xuyên qua 4 vòm thấy chuông đồng treo |

### C. File Script & Dữ Liệu Đã Cập Nhật

- Mới: [`scripts/blender/build_arch_scenes_m1.py`](../../scripts/blender/build_arch_scenes_m1.py)
- Mở rộng texture: [`scripts/blender/statue_sculpt/make_textures.py`](../../scripts/blender/statue_sculpt/make_textures.py) (`kvc_textures`, `nm_textures`, `th_textures`, `lv_textures`, `hp_textures`, `kt_textures`, `dau_textures`, sinh 20 ảnh `tex_*.png` tại `art/statues/`).
- Đăng ký & chuyển hướng lệnh dựng: [`scripts/blender/build_statue_scenes.py`](../../scripts/blender/build_statue_scenes.py), [`scripts/blender/build_batch1_pilot.py`](../../scripts/blender/build_batch1_pilot.py), [`scripts/blender/build_batch2_red_river_delta.py`](../../scripts/blender/build_batch2_red_river_delta.py), [`scripts/blender/build_batch4_central.py`](../../scripts/blender/build_batch4_central.py), [`scripts/blender/build_batch5_southeast_highlands.py`](../../scripts/blender/build_batch5_southeast_highlands.py).
- Cập nhật số liệu, dấu phiên bản `v3.0 (2026-12-22)` và bản quyền nội bộ `commercialOk: true`: [`data/landmark_models_manifest.json`](../../data/landmark_models_manifest.json), [`data/model_production_tracker.json`](../../data/model_production_tracker.json), [`data/asset_licenses.json`](../../data/asset_licenses.json), [`THIRD_PARTY_LICENSES.md`](../../THIRD_PARTY_LICENSES.md).

---

## 2. Đề Xuất Thay Đổi So Với Bản Gốc

1. **Không thay đổi dữ liệu bản gốc sa bàn (`data/board.json`, `data/cards.json`, `data/board_graph.json`, `data/journey_cards.json`):** Toàn bộ cân bằng kinh tế, thẻ bài, giá đất giữ nguyên 100%.
2. **Chuyển nguồn bản quyền 2 model sang tự dựng hoàn toàn (`Internal-Project`, `commercialOk: true`):**
   - `ha_noi_l2.glb`: Trước đây dùng model Sketchfab `CC BY 4.0` của tác giả `Jinxzz0192`; nay tự dựng sạch bằng Blender `5.1.2` kèm Giếng Thiên Quang (đã bỏ dòng ghi công cũ ở mục 6 công trình Sketchfab trong `THIRD_PARTY_LICENSES.md`, cập nhật còn 5 công trình).
   - `khanh_hoa_l2.glb`: Trước đây mượn cây cọ từ `prop_tropical_plants` (`CC BY 4.0`); nay tự sinh cây dừa bằng `S.create_palm` nên không còn phụ thuộc tài nguyên bên thứ ba.
3. **Nâng cấp script chuyển hướng tại các file `build_batch*.py`:** 7 hàm dựng cũ trong `build_batch1_pilot.py`, `build_batch2_red_river_delta.py`, `build_batch4_central.py`, `build_batch5_southeast_highlands.py` nay chuyển tiếp trực tiếp sang `build_arch_scenes_m1.py` để tránh ghi đè ngược khi chạy lại batch cũ.

---

## 3. Kết Quả Kiểm Toán & Kiểm Thử Sau Chỉnh Sửa Cuối

1. `node scripts/audit_glb.mjs`: **Đạt `100%` (`[audit_glb] MỌI MỤC ĐẠT 100%!`)**, toàn bộ 7 mô hình mới đều `2.494–7.738 tris <= 12.000`, `132,8–253,6 KB <= 450 KB`, `y0 = 0`, đủ 2 nhóm node `CORE_MAIN`/`ENV_SURROUND`.
2. `node scripts/audit_licenses.mjs --allow-pending`: **`PASS` (`232/232` hồ sơ ghi nhận, `139` mục `commercialOk=true`, `93` thẻ/ảnh chờ xác minh)**.
3. `node scripts/audit_references.mjs --strict`: **`110/110 ĐẠT ĐỦ >= 2 ẢNH THẬT + SOURCE.JSON HỢP LỆ!`** (`reviewedAgainstPhoto: 36/110`).
4. `npm test`: **`102 / 102` PASS (`5 / 5` suites, `0` fail, `925,88 ms`)**.

---

## 4. Hướng Dẫn Khôi Phục Bản Cũ (`archive/2026-12-22-nhom1-cu/`)

Mọi mô hình `.glb`, ảnh preview `.png` và 3 tệp JSON trước khi sửa đều được lưu nguyên trạng tại `archive/2026-12-22-nhom1-cu/{models,previews,data}/`. Để hoàn nguyên toàn bộ 7 công trình về bản cũ:

```powershell
Set-Location 'd:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR'
Copy-Item 'archive\2026-12-22-nhom1-cu\models\*.glb' 'public\models\landmarks\' -Force
Copy-Item 'archive\2026-12-22-nhom1-cu\previews\*.png' 'art\previews\landmarks\' -Force
Copy-Item 'archive\2026-12-22-nhom1-cu\data\*.json' 'data\' -Force
```

*(Ghi chú: Thầy xem [`compare_m1_nhom1_7_icons.png`](../../art/previews/landmarks/compare_m1_nhom1_7_icons.png) để duyệt 7 biểu tượng Nhóm 1 trước khi tiếp tục **Nhóm 2: Chùa Khmer & Tháp Chăm** gồm `tra_vinh_l1`, `can_tho_l1`, `ca_mau_l1`, `dak_lak_l1`, `gia_lai_l1`.)*
