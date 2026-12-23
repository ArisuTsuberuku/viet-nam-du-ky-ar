# Duyệt lại phần Neon sửa 76 khối và danh sách lỗi còn tồn đọng (RV-046)

Ngày 23/12/2026. Đối chiếu bằng mắt ảnh khối mới với ảnh thật; các audit tự động đều đạt nên không phát hiện được những lỗi dưới đây.

## 1. Đã sửa hôm nay (12 khối)

| Khối | Lỗi | Cách sửa |
|---|---|---|
| `lai_chau_l1` | Bia vua Lê Thái Tổ in chữ 萬里黃沙 của bia Hoàng Sa | Mặt bia khắc trung tính `tex_bia_khac`, đề chữ "BIA LÊ LỢI" |
| `thanh_hoa_l2` | Bia Lam Kinh cũng in nhầm chữ 萬里黃沙; ngói trơn | Mặt bia trung tính, ngói đỏ có vân |
| `tp_hcm_l3` | Tháp béo hình bậc thang có cỏ | 25 ống vuông mảnh dừng so le, kính có vạch tầng |
| `can_tho_l1` | Cầu thang đôi vỡ thành mảnh rời | Hai cánh cong liền khối, có tay vịn |
| `lao_cai_l1` | Mái hở, mái tháp lệch khỏi thân tháp | `gable_roof()` kín, tháp cao gấp đôi thân nhà, khe dọc dài |
| `tay_ninh_l2` | Mái thân nhà hở, tháp lùn | Mái hai dốc kín, hai tháp cao vượt mái |
| `quang_tri_l1` | Tường hồng, đài tưởng niệm đỏ | Tường đá xám có vân, đài xám |
| `nghe_an_l1`, `tuyen_quang_l1`, `phu_tho_l1` | Tường trơn | Vân đá ong, đá hộc có cây trùm nóc, gạch vàng cam có gờ giật cấp |
| `can_tho_l2`, `ha_tinh_l1` | Mái xanh lục; mái trắng xám | Ngói vàng; ngói đỏ |

Tiện ích mới trong `build_statue_scenes.py`: `world_uv(vật_liệu, k=…)` trải vân đều theo kích thước thật, gọi ngay trước `finish()`; `gable_roof(…)` cho mái hai dốc kín. **Không dùng `temple_roof` khi nhà sâu hơn rộng (D > W): mái sẽ hở ở giữa.**

## 2. Còn tồn đọng, theo thứ tự nên làm

1. ~~`da_nang_l2`~~ **đã xong 23/12**: tượng Phật Bà tạc lại (nhân vật `dn_ba` trong `statue_sculpt/props.py`, dựng lại bằng `run.py -- all da_nang_l2`), đài sen hai lớp cánh, trống mây chạm nổi. Nguồn lưới gốc CC0. Bản cũ ở `archive/2026-12-23-phat-ba-cu/`. Chờ thầy Linh duyệt.
2. **`dong_thap_l3`:** ảnh thật là mái cánh sen úp thấp, khối đang là vòm đứng.
3. **`dak_lak_l3`:** ảnh thật nóc cong lượn, khối là mái chữ A thẳng.
4. **`lang_son_l3`:** thân xanh dương; ảnh thật là nhà ngang dài xám trắng, giữa có mái đỏ nhọn.
5. **`ha_noi_l3`, `ninh_binh_l1`:** màu quá tối hoặc quá đỏ; thật là xám trắng và xám sẫm.
6. **`son_la_l1`** cầu mới có 2 trụ, quá ngắn. **`can_tho_l3`** không có Cầu đi bộ Ninh Kiều dù tên khối có.
7. **`thanh_hoa_l3`** mảng cỏ rời trên nóc; **`bac_ninh_l1`** ngói cam trơn (đổi sang `tex_vt_ngoi`); **`phu_tho_l3`** tháp giữa trắng trơn; **`vinh_long_l2`, `ca_mau_l3`** đầu hồi chưa có mảng chạm.

## 3. Ảnh tham chiếu còn sai nơi

`cuc_tay` (chưa có ảnh cột mốc), `nghe_an_l3`, `gia_lai_l3/ref_02`, `phu_tho_l1/ref_03`, `lam_dong_l2/ref_02`, `tuyen_quang_l3/ref_01`, `an_giang_l2/ref_03`, `thai_nguyen_l1/ref_03`, `hue_l2/ref_02`, `son_la_l1/ref_02` và `ref_03`, `lang_son_l1/ref_01` và `ref_02`, `da_nang_l1`. Vì vậy số `reviewedAgainstPhoto` 99/110 chưa có nghĩa là hình đã đúng.

## 4. Duyệt vòng hai sau khi Neon làm mục 2 và 3 (23/12, sáng)

12 khối mục 2 đạt yêu cầu về dáng và màu; 12 thư mục ảnh mục 3 đã đúng nơi, trừ `gia_lai_l3/ref_02`, `ref_03` là quảng trường, không phải nhà rông.

Claude sửa thêm 8 khối sai màu, bản cũ ở `archive/2026-12-23-cham-khmer-cu/`:

- Sáu cụm tháp Chăm trước cùng một màu nâu đỏ sẫm, nay theo ảnh thật: cam sáng cho `khanh_hoa_l1`, `lam_dong_l1`, `tay_ninh_l1`, `dak_lak_l1`; vàng xám cho `khanh_hoa_l3`; đỏ nâu cho `gia_lai_l1`. Tháp Lửa ở `khanh_hoa_l1` có mái kín.
- `vinh_long_l2`, `ca_mau_l3`: ngói cam đỏ sáng, tường chùa Âng vàng đậm.

Còn nhẹ: `dak_lak_l3` nóc mái còn nhọn đều, ảnh thật uốn dài hơn.

## 5. Quân cờ, sân bay, bàn chơi và mẫu ô chức năng (23/12, sáng)

- Đạt, giữ nguyên: 4 sân bay, 4 điểm cực, bàn chơi, vòng quay trống đồng, bản đồ 34 tỉnh.
- Dựng lại 4 quân cờ (cô gái áo dài, thuyền buồm, trống đồng, đèn lồng) và 3 mẫu ô (máy bay, thẻ Cơ hội, rương Khí vận); cờ ở ô điểm cực trước là ngũ giác, nay đúng sao vàng năm cánh; bịt đầu hồi hở của nhà cấp 1, 2.
- Tệp sinh: `scripts/blender/build_tokens_func_v2.py`, chạy sau script cũ. Đừng chạy script cũ một mình, sẽ ghi đè `tokens.glb` và `houses_kit.glb`.
- `scene3d.js`: chỉ nhuộm màu người chơi lên vật liệu `MAT_TOKEN_*`; vật liệu `MAT_FIX_*` giữ màu riêng.
- Bản cũ: `archive/2026-12-23-quan-co-cu/`. Chưa thử trong ván chơi, chưa lên web.
- `art/preset.json`: khai thêm 16 vật liệu mới (`MAT_FIX_*`, `MAT_KIT_*`) để `audit_glb` nhận.
- Lần 2 theo góp ý của Thầy: tạc lại cô gái áo dài (thân chít eo, hai tà xẻ, tay vịn nón, tay ôm sen) và rương Khí vận (ghép ván, nắp vòm rỗng, ổ khoá, xu trong lòng rương). Bốn điểm cực dùng khối 3D mới, `FUNC_EXTREME` chỉ là mẫu dự phòng. Bản lần 1 ở `archive/2026-12-23-quan-co-lan-1/`.
