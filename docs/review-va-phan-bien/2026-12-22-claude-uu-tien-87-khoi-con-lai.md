# Thứ tự ưu tiên chỉnh 87 khối địa danh còn lại

- **Ngày:** 22/12/2026
- **Người làm:** Claude (Cowork) - Review
- **Yêu cầu:** Thầy Linh: "sắp xếp ưu tiên mức độ cần chỉnh của các model còn lại"
- **Phạm vi:** 110 khối trừ 23 khối đã dựng lại hôm nay (`RV-041`, `RV-043`). Chỉ xếp hạng, chưa sửa khối nào.

## 1. Kết quả

| Mức | Nghĩa | Số khối | Cách làm |
|---|---|---|---|
| 1 | Sai dáng chính, nhìn khó nhận ra hoặc nhầm sang nơi khác | 29 | Dựng lại phần chính |
| 2 | Nhận ra được nhưng sai một đặc điểm lớn (màu, tỉ lệ, đỉnh tháp, tư thế) | 19 | Sửa một bộ phận |
| 3 | Đúng dáng, còn chi tiết nhỏ | 28 | Tinh chỉnh, Neon làm được |
| 4 | Giữ nguyên | 11 | Không sửa |

Cách xếp: mức sai so với ảnh thật quyết định khối nằm ở mức nào. Trong cùng một mức, địa danh quen thuộc với học sinh và khối đã có ảnh thật được đưa lên trước. Khối dùng chung bộ phận được xếp liền nhau để làm một lần. Độ quen thuộc là đánh giá của Claude, Thầy có thể đổi thứ tự.

So với bản [`review sáng 22/12`](2026-12-22-claude-review-anh-khoi-dia-danh.md):
- Nâng lên mức 1: `hue_l3` và `gia_lai_l1`, vì nay có ảnh thật rõ và thấy sai dáng chính.
- Hạ xuống: `tay_ninh_l2`, `tuyen_quang_l1`, `quang_tri_l1` (mức 2) và `ha_noi_l3` (mức 3), vì Neon đã sửa lỗi nặng nhất sau review.

## 2. Mức 1: 29 khối

### Đợt 1: biểu tượng quen thuộc nhất, đã có ảnh

| STT | Khối | Địa danh | Cần chỉnh |
|---|---|---|---|
| 1 | `ha_noi_l2` | Khuê Văn Các | Bốn trụ đứng thẳng màu trắng có câu đối, ngói nâu xám, cửa sổ tròn; thêm giếng Thiên Quang. |
| 2 | `hue_l3` | Ngọ Môn | Đài đá hình chữ U, lầu dài hai tầng có hàng cột hở, mái giữa vàng, mái bên xanh lục. Khối hiện tại chỉ như một cổng nhỏ. (Nâng từ B) |
| 3 | `khanh_hoa_l2` | Tháp Trầm Hương | Cánh lớn màu cam đất khép như búp, khe kính tối; bỏ đèn trên đỉnh và lớp vảy hồng. |
| 4 | `lam_dong_l3` | Quảng trường Lâm Viên | Từng cánh dã quỳ vàng xếp lớp trên đế kính; nụ atisô xanh lá có vảy cánh. |
| 5 | `hai_phong_l1` | Nhà hát lớn Hải Phòng | Mặt trước phẳng, cột áp tường, ba cửa, tường chắn mái có cờ; bỏ hiên cột, trán tam giác và mái đen. |
| 6 | `quang_ngai_l1` | Nhà thờ gỗ Kon Tum | Thân dài mái dốc cao, gỗ nâu đen, hiên cột vòm bao quanh, tháp mảnh nhiều nấc. |
| 7 | `bac_ninh_l2` | Tháp Hòa Phong | Khối gạch vuông trơn, chóp bầu thấp, đứng sau dãy tiền thất mái dài; bỏ ba tầng mái xoè. |

### Đợt 2: chùa Khmer và tháp Chăm

Làm một bộ mái Khmer dùng cho ba chùa, và một bộ gạch và thân tháp Chăm dùng cho hai tháp dưới đây cùng bốn tháp ở mức 2 (`khanh_hoa_l3`, `khanh_hoa_l1`, `lam_dong_l1`, `tay_ninh_l1`). Ba chùa phải khác nhau về màu, hàng cột và sân; không để thành khuôn chung mới.

| STT | Khối | Địa danh | Cần chỉnh |
|---|---|---|---|
| 8 | `vinh_long_l2` | Chùa Âng | Bộ mái Khmer: mái dốc nhiều lớp, đầu hồi tam giác nhọn, sống mái dài; tháp nhỏ màu vàng. |
| 9 | `can_tho_l2` | Chùa Dơi | Bộ mái Khmer, hàng cột bao quanh chính điện, viền xanh vàng. |
| 10 | `ca_mau_l3` | Chùa Xiêm Cán | Bộ mái Khmer màu đỏ hồng, tháp nhọn giữa nóc, đầu hồi chạm. |
| 11 | `dak_lak_l1` | Tháp Nhạn | Thân vuông to, đồ sộ, các tầng thu dần; vân gạch thật thay vân ván gỗ; chóp nhỏ. |
| 12 | `gia_lai_l1` | Tháp Đôi Quy Nhơn | Thân vuông cao, mái cong thành khối đặc; bỏ các vòng tròn xếp chồng như nón. (Nâng từ B) |

### Đợt 3: công trình còn lại đã có ảnh

| STT | Khối | Địa danh | Cần chỉnh |
|---|---|---|---|
| 13 | `an_giang_l1` | Cổng Tam quan Rạch Giá | Vòm giữa cao vượt, ba lầu mái tách rời, ba vòm rỗng xuyên qua. |
| 14 | `hung_yen_l1` | Văn miếu Xích Đằng | Nghi môn vữa xám hai tầng, ba cửa vòm, ban công, ba lầu mái nhỏ. |
| 15 | `hai_phong_l2` | Đền Kiếp Bạc | Tường xây ba cửa vòm, trụ biểu hai bên, không có mái ngói. |
| 16 | `dong_thap_l2` | Nhà cổ Huỳnh Thủy Lê | Tường trắng ngà, ba vòm có phào đắp, tường chắn mái, nóc thuyền cong. |
| 17 | `dong_nai_l1` | Văn miếu Trấn Biên | Toàn bộ ngói xanh lục, nhà chính nhiều lớp mái, hồ nước phía trước. |
| 18 | `can_tho_l1` | Nhà cổ Bình Thủy | Tường vàng, vòm có phù điêu, cửa chớp xanh lục, cầu thang đôi uốn cong. |
| 19 | `can_tho_l3` | Chợ nổi Cái Răng | Ghe bầu, ghe tam bản chở trái cây, cây bẹo là sào tre treo hàng. |
| 20 | `son_la_l2` | Nhà tù Sơn La, cây đào Tô Hiệu | Tường gạch đổ nát, nhà hai tầng phía sau, cây đào giữa sân. |
| 21 | `cao_bang_l1` | Chùa Trúc Lâm Bản Giốc | Lầu hai lớp mái trên sân đá cao nhìn ra núi, tượng Quan Âm trắng. |

### Đợt 4: phải có ảnh thật trước khi dựng

| STT | Khối | Địa danh | Cần chỉnh |
|---|---|---|---|
| 22 | `ca_mau_l1` | Nhà Công tử Bạc Liêu | Bỏ mái dốc, làm sân thượng có lan can. Cần ảnh mặt tiền. |
| 23 | `bac_ninh_l1` | Chùa Vĩnh Nghiêm | Gác chuông hai tầng tám mái, dãy nhà gạch trần. Cần ảnh gác chuông. |
| 24 | `thanh_hoa_l2` | Chính điện Lam Kinh | Gỗ nâu, hàng cột hở, nhà ba nếp. Cần ảnh chính điện. |
| 25 | `ha_tinh_l1` | Khu lưu niệm Nguyễn Du | Nhà thờ thấp, cây cổ thụ. Cần ảnh toàn cảnh. |
| 26 | `ha_tinh_l2` | Chùa Hương Tích | Cổng đá trên sườn núi. Cần ảnh cổng. |
| 27 | `lai_chau_l1` | Đền vua Lê Thái Tổ | Bia đá khắc thơ làm điểm chính, đền thu nhỏ. Cần ảnh đền và bia. |
| 28 | `dak_lak_l3` | Bảo tàng Thế giới Cà phê | Các khối mái cong sáng màu, kính lớn ở đầu hồi. Cần ảnh ngoài trời. |
| 29 | `vinh_long_l1` | Lò gạch Mang Thít | Lò thân bầu, to, xếp sát nhau. Cần ảnh dãy lò. |

## 3. Mức 2: 19 khối

| STT | Khối | Địa danh | Cần chỉnh |
|---|---|---|---|
| 30 | `lao_cai_l1` | Nhà thờ đá Sa Pa | Đỉnh tháp mái hồi thấp thay chóp nhọn; đá màu vàng nhạt. |
| 31 | `tay_ninh_l2` | Tòa thánh Tây Ninh | Neon đã nâng hai tháp. Còn thiếu thân nhà dài nhiều lớp mái, tháp chưa đủ thanh. (Hạ từ C) |
| 32 | `da_nang_l2` | Tượng Phật Bà Sơn Trà | Tay phải bắt ấn, tay trái cầm bình; hiện chắp hai tay. |
| 33 | `hue_l2` | Tháp Phước Duyên | Mái mỏng và sẫm, tường gạch hồng xám; hiện mái vàng chói. |
| 34 | `tp_hcm_l3` | Landmark 81 | Thân dưới to hơn, khối thương mại liền thay các mảnh vụn ở chân. |
| 35 | `khanh_hoa_l3` | Tháp Bà Ponagar | Tháp chính cao, mái bậc; vân gạch thật; làm chung với bộ tháp Chăm. |
| 36 | `khanh_hoa_l1` | Tháp Po Klong Garai | Vân gạch thật, tháp Lửa mái cong hình yên ngựa. |
| 37 | `lam_dong_l1` | Tháp Pô Sah Inư | Thân thấp, to; vân gạch thật. |
| 38 | `tay_ninh_l1` | Tháp cổ Bình Thạnh | Vân gạch thật, tỉ lệ thân. Cần ảnh. |
| 39 | `tuyen_quang_l1` | Thành nhà Mạc Tuyên Quang | Neon đã bỏ các khối rời. Tường còn đỏ tươi, bậc thang mới quá; ảnh thật là gạch đá nâu xám, rêu. (Hạ từ C) |
| 40 | `quang_tri_l1` | Thành cổ Quảng Trị | Neon đã tách đài tưởng niệm. Lầu cổng thật chỉ là khối xám nhỏ, không có mái ngói cong. (Hạ từ C) |
| 41 | `nghe_an_l1` | Cổng thành cổ Vinh | Thu nhỏ lầu, ngói đen, tường đá ong nâu. |
| 42 | `gia_lai_l3` | Nhà rông Tây Nguyên | Mái cong phồng, phủ xuống gần sàn. |
| 43 | `phu_tho_l1` | Tháp Bình Sơn | Gờ mái thẳng, gạch vàng cam, bỏ chóp nhọn, bệ nhiều bậc. |
| 44 | `quang_ngai_l2` | Cổng Tò Vò và hải đăng Lý Sơn | Hải đăng sơn trắng, cao hơn; bỏ sọc đỏ. |
| 45 | `ninh_binh_l2` | Tháp chùa Bái Đính | Thân gạch nâu đỏ, mái sẫm; bỏ màu vàng kim loại. |
| 46 | `dak_lak_l2` | Tháp Nghinh Phong | Hai cụm trụ cùng màu đá, khe hở có phù điêu. |
| 47 | `phu_tho_l3` | Đền Hùng | Tách Cổng Đền và Đền Thượng, sửa mặt đền theo ảnh. |
| 48 | `hue_l1` | Cầu Trường Tiền | Hạ vòm còn khoảng một nửa, sơn bạc sáng. |

## 4. Mức 3: 28 khối

| STT | Khối | Địa danh | Cần chỉnh |
|---|---|---|---|
| 49 | `an_giang_l2` | Miếu Bà Chúa Xứ | Đổi ngói xanh da trời sang xanh ngọc. |
| 50 | `quang_tri_l2` | Nghĩa trang Trường Sơn | Dãn hàng mộ, thay cây tròn bằng thông. |
| 51 | `lang_son_l3` | Cửa khẩu Hữu Nghị | Kiểm lại màu mái theo ảnh chính diện. |
| 52 | `lao_cai_l2` | Ga cáp treo Fansipan | Nhà ga dài màu vàng, cabin to hơn, bỏ tấm mây. |
| 53 | `lam_dong_l2` | Ga Đà Lạt | Thay đầu tàu hai khối hộp. |
| 54 | `son_la_l1` | Cầu Pá Uôn | Cầu dài hơn, nhịp giữa rộng hơn. |
| 55 | `vinh_long_l3` | Cầu Mỹ Thuận | Cầu dài hơn, dây văng dày hơn. |
| 56 | `ha_noi_l1` | Chùa Một Cột | Neon đã thu hồ. Còn bậc thang màu đỏ hồng, ảnh thật là xám nâu. |
| 57 | `ha_noi_l3` | Tháp Rùa và cầu Thê Húc | Neon đã tách cầu khỏi đảo Tháp Rùa, đúng thực tế. Cầu còn ngắn, ít trụ. (Hạ từ C) |
| 58 | `thanh_hoa_l3` | Cổng Nam thành nhà Hồ | Neon đã xoá dầm lạ. Đỉnh tường nên lở nhẹ, đá to hơn. |
| 59 | `ninh_binh_l1` | Tháp Phổ Minh | Thống nhất màu gạch các tầng. |
| 60 | `hung_yen_l2` | Đền Đa Hòa | Giảm sống mái trắng, tường xanh nhạt. |
| 61 | `bac_ninh_l3` | Đền Đô, thủy đình | Giảm sống mái trắng. Cần ảnh thủy đình. |
| 62 | `dong_thap_l3` | Lăng cụ Nguyễn Sinh Sắc | Kiểm số cánh vòm. Cần ảnh gần. |
| 63 | `da_nang_l1` | Cù Lao Chàm | Kiểm mặt chùa Hải Tạng, thêm thúng chai. |
| 64 | `an_giang_l3` | Cầu Hôn, tháp đồng hồ | Kiểm dáng hai nhánh cầu. Cần ảnh. |
| 65 | `lang_son_l1` | Đền và cầu Kỳ Cùng | Thêm hoạ tiết đỏ trên hai lầu. |
| 66 | `tuyen_quang_l3` | Đình Tân Trào, lán Nà Nưa | Đình lợp lá không tường, thêm cây đa. |
| 67 | `thai_nguyen_l1` | Bảo tàng Văn hóa các dân tộc | Cần ảnh mặt trước để so. |
| 68 | `thai_nguyen_l2` | ATK Định Hóa | Cần ảnh nhà tưởng niệm để so. |
| 69 | `dong_nai_l3` | Thủy điện Trị An | Đếm lại số cửa xả. Cần ảnh. |
| 70 | `son_la_l3` | Thủy điện Sơn La | Đếm lại số cửa xả. |
| 71 | `dien_bien_l1` | Cầu Mường Thanh | Kiểm số nhịp, màu thép. Cần ảnh. |
| 72 | `dien_bien_l2` | Hầm Đờ Cát | Làm rõ vòm thép. Cần ảnh. |
| 73 | `sb_noi_bai` | Sân bay Nội Bài | Tháp điều khiển đang giống hệt ba sân bay kia. |
| 74 | `sb_tan_son_nhat` | Sân bay Tân Sơn Nhất | Tháp điều khiển màu sáng, dáng riêng. |
| 75 | `sb_da_nang` | Sân bay Đà Nẵng | Tháp điều khiển dáng riêng. |
| 76 | `sb_cam_ranh` | Sân bay Cam Ranh | Thêm lớp mái sóng thứ hai, tháp điều khiển dáng riêng. |

## 5. Mức 4: giữ nguyên 11 khối

Chợ Bến Thành (`tp_hcm_l1`), Dinh Độc Lập (`tp_hcm_l2`), Gác chuông chùa Keo (`hung_yen_l3`), Chùa Cầu (`da_nang_l3`), Bảo tàng Quảng Ninh (`quang_ninh_l1`), Dinh họ Vương (`tuyen_quang_l2`), Nhà tranh làng Sen (`nghe_an_l3`), Điện gió Bạc Liêu (`ca_mau_l2`), Cột cờ Lũng Cú (`cuc_bac`), Mũi Cà Mau (`cuc_nam`), A Pa Chải (`cuc_tay`).

## 6. Ảnh tham chiếu đang sai, cần xử lí trước khi sửa khối

Lần tải ảnh lúc 10–11 giờ ngày 22/12 (`RV-039`, đang ghi `DA_SUA`) đủ số lượng nhưng nhiều ảnh sai nơi. Kiểm bằng tên tệp gốc trong `source.json`, mã MD5 và xem ảnh:

- **26 trong 87 thư mục không có ảnh nào cho thấy phần chính của địa danh:** `an_giang_l3`, `bac_ninh_l1`, `bac_ninh_l3`, `ca_mau_l1`, `cuc_tay`, `dak_lak_l1`, `dak_lak_l2`, `dak_lak_l3`, `dien_bien_l1`, `dien_bien_l2`, `dong_nai_l3`, `hai_phong_l2`, `hue_l3`, `lai_chau_l1`, `lam_dong_l3`, `lang_son_l1`, `lang_son_l3`, `nghe_an_l1`, `nghe_an_l3`, `quang_ngai_l2`, `quang_ninh_l1`, `son_la_l1`, `tay_ninh_l1`, `thai_nguyen_l1`, `thanh_hoa_l2`, `vinh_long_l1`.
- **Ví dụ:** `bac_ninh_l1` là chùa Vĩnh Nghiêm ở TP.HCM, không phải Bắc Giang; `cuc_tay` là ảnh một cậu bé trong chiến dịch quân sự ở Afghanistan; `nghe_an_l3` có trang kinh Koran; `son_la_l3/ref_01` là nhà tù Alcatraz.
- **Một ảnh dùng cho nhiều nơi:** ảnh thành nhà Hồ nằm ở 8 thư mục, ảnh Ngọ Môn ở 7 thư mục (nhưng không có trong thư mục Ngọ Môn `hue_l3`), ảnh đền Ngọc Sơn ở 5 thư mục.
- **11 ảnh đúng của lần trước đã bị ghi đè:** `hai_phong_l2`, `nghe_an_l1`, `quang_ninh_l1`, `lang_son_l1`, `lang_son_l3`, `bac_ninh_l1`, `dak_lak_l1`, `lam_dong_l3`, `tuyen_quang_l3`, `cuc_tay`, `son_la_l1`. Claude còn giữ bản sao 11 ảnh này trong thư mục tệp của dự án trên Claude (`dung-lai-tuong/anh-that-cu/`).

Neon không dùng ảnh trong 26 thư mục trên để sửa khối cho đến khi thay đúng ảnh.
