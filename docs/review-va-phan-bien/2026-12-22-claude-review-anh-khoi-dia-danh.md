# Review 110 ảnh khối địa danh, đối chiếu với địa danh thật (22/12/2026)

> **Phạm vi:** `art/previews/landmarks/*.png` (110 ảnh: 102 địa danh, 4 điểm cực, 4 sân bay). Chỉ review, chưa sửa ảnh hay mô hình nào.
> **Người review:** Claude. **Người sửa:** Agent Neon, theo các mục `RV-034` đến `RV-040` trong [sổ cái](BAO-CAO-TONG-HOP-DE-NEON-SUA.md).
> **Thước đo:** nguyên tắc Thầy đã duyệt trong `docs/08`: *"Làm mô hình giống thật nhất theo ảnh thực tế ngoài đời, không làm sơ sài cho có."*

## 1. Kết luận

**Bộ khối này chưa nên dùng để dự thi.** 13 khối phải dựng lại và 37 khối sai đặc điểm chính. Hai nhóm này cộng lại là 50/110, gần một nửa. Nặng nhất là nhóm tượng: ba tượng Bác Hồ ghép thân một sĩ quan với đầu Bác, tượng Lê Đại Hành là lính đất nung nhà Tần, tượng Quang Trung là tượng Trần Hưng Đạo.

| Hạng | Ý nghĩa | Số khối |
|---|---|---|
| **A** | Nhận ra ngay, đúng đặc điểm chính | 12 |
| **B** | Nhận ra được, cần sửa chi tiết | 48 |
| **C** | Sai đặc điểm chính hoặc dùng khuôn chung | 37 |
| **D** | Sai bản chất, phải dựng lại | 13 |

Ba việc nên làm trước:

1. **Gỡ tạm 3 tượng Bác Hồ và tượng Bạch Đằng khỏi game** cho tới khi có bản dựng đúng (`RV-034`, `RV-035`).
2. **Tải ảnh thật trước khi dựng.** 30/110 khối không có ảnh thật nào trong dự án, trong đó có 6 khối hạng D (`RV-039`).
3. **Dựng riêng thay cho khuôn chung.** Bốn khuôn đang lặp ở 15 khối (`RV-037`).

Những khối làm tốt, nên lấy làm chuẩn: `hung_yen_l3`, `da_nang_l3`, `tp_hcm_l1`, `tp_hcm_l2`, `quang_ninh_l1`, `tuyen_quang_l2` và cả bốn điểm cực.

## 2. Cách đối chiếu và độ tin cậy

Tất cả 110 ảnh đều đã được xem ở góc trước và góc chéo, các ảnh nghi ngờ được phóng to thêm. Cột "Căn cứ" trong bảng chi tiết cho biết nhận xét dựa vào đâu:

| Căn cứ | Số khối | Mức tin cậy |
|---|---|---|
| Ảnh thật trong `art/references/landmarks/` | 69 | Cao |
| Báo hoặc tư liệu có link | 12 | Cao với chi tiết được trích, phần còn lại cần ảnh |
| Có ảnh thật nhưng chưa chụp đúng phần chính | 7 | Vừa |
| Chưa có ảnh thật | 22 | Thấp: nhận xét theo hiểu biết chung, **phải có ảnh thật trước khi sửa** |

Phần chưa kiểm tra: tệp `.glb`, hiệu năng và hình hiển thị trong game. Các con số tỉ lệ ở cột "Cách sửa" là ước lượng bằng mắt.

## 3. Mười ba khối phải dựng lại

![13 khối hạng D](img/rv034-13-khoi-can-dung-lai.jpg)

| Nhóm | Khối | Vấn đề |
|---|---|---|
| Tượng Bác Hồ | `phu_tho_l2`, `nghe_an_l2`, `lai_chau_l3` | Thân lấy từ mẫu sĩ quan (`prop_vn_officer`, tay đút túi quần), đầu lấy từ tượng bán thân. Sai tư thế, sai chất liệu ở cả ba nơi. |
| Danh tướng, chiến sĩ | `hai_phong_l3`, `gia_lai_l2`, `quang_ngai_l3`, `dien_bien_l3`, `dong_nai_l2` | Mượn nhân vật khác. Điện Biên và Đồng Xoài dùng chung một khối tượng nước ngoài. |
| Tín ngưỡng, truyền thuyết | `tay_ninh_l3`, `lang_son_l2` | Mượn tượng tôn giáo Trung Hoa. |
| Công trình, cảnh quan | `dong_thap_l1`, `ha_tinh_l3`, `cao_bang_l2` | Hình khối khác hẳn thực tế. |

Vì sao nhóm tượng đứng đầu: sản phẩm dạy Lịch sử cho học sinh và sẽ có giám khảo xem. Đặt lính nhà Tần vào chỗ vua Lê Đại Hành là lỗi kiến thức, không chỉ là lỗi đồ hoạ. Giấy phép CC BY cho phép dùng mẫu, nhưng không làm cho mẫu đúng nhân vật.

## 4. Lỗi lặp lại ở nhiều khối

### 4.1. Bốn khuôn dùng chung

![Các khối dùng chung khuôn](img/rv037-khuon-dung-lai.jpg)

| Khuôn | Khối đang dùng | Hậu quả |
|---|---|---|
| Tam quan ba vòm, mái đỏ sống trắng | `cao_bang_l1`, `ha_tinh_l1`, `ha_tinh_l2`, `lai_chau_l1`, `hai_phong_l2` | Che biển tên thì không phân biệt được năm nơi |
| Nhà mái dốc bốn phía | `ca_mau_l1`, `can_tho_l1`, `dong_thap_l2` | Mất nét riêng của ba ngôi nhà cổ |
| Chùa Khmer mái chóp vuông | `ca_mau_l3`, `can_tho_l2`, `vinh_long_l2` | Sai kiểu mái Khmer |
| Tháp Chăm gầy | `dak_lak_l1`, `khanh_hoa_l1`, `lam_dong_l1`, `gia_lai_l1` | Tháp nào cũng giống tháp nào |

Bốn sân bay cũng dùng chung một tháp điều khiển nâu sẫm.

### 4.2. Bộ phận nên làm lại một lần để dùng cho nhiều khối

| Bộ phận | Hiện tại | Cần đạt |
|---|---|---|
| Mái Khmer | Chóp vuông xếp tầng | Mái dốc nhiều lớp, đầu hồi tam giác nhọn, đuôi mái cong |
| Núi đá vôi | Nón cụt đỉnh phẳng, vân ngang | Vách đứng, đỉnh tròn hoặc nhọn không đều, cây phủ |
| Nước thác | Tấm phẳng sọc | Dải cong ôm mặt đá, bọt mềm ở chân |
| Mây | Cục trắng cứng nằm trên đất | Bỏ, hoặc dùng tấm mờ trong suốt |
| Thuyền | Thuyền chèo kiểu phương Tây | Ghe tam bản, xuồng ba lá, thuyền độc mộc, thuyền thúng theo vùng |
| Gạch Chăm | Vân như ván gỗ, chóp bạc to | Mạch gạch nhỏ, màu cam đất, chóp cùng màu |
| Ngói lưu ly xanh | Ra xanh da trời | Xanh lục |
| Tượng đồng | Vàng chói lẫn nâu trong cùng một cụm | Một màu đồng, độ bóng thấp |

### 4.3. Khối thừa hoặc lơ lửng

- `tuyen_quang_l1`: hai hàng gạch đỏ rời trên nóc cổng, một tấm đá xám lơ lửng cạnh cổng.
- `ninh_binh_l3`: nhũ đá trắng treo phía trên mái nhà.
- `thanh_hoa_l3`: bốn dầm đá trên nóc cổng.
- `quang_tri_l1`: đài tưởng niệm mọc lên trên nóc cổng thành.
- `quang_ninh_l2`: bậc thang đâm vào vách đá.
- `ha_noi_l1`: hồ hở một ô ở lối vào.

### 4.4. Ảnh chụp khối

Ảnh nền xám, ánh sáng phẳng, màu bạc, khối chỉ chiếm khoảng một nửa khung. Nên chụp lại với đèn chính lệch 45°, tăng tương phản và để khối chiếm khoảng 80% khung. Mỗi ảnh nên ghi tên địa danh và phiên bản.

## 5. Bảng chi tiết 110 khối

### Cà Mau

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `ca_mau_l1` | Nhà Công tử Bạc Liêu | **C** | Báo, tư liệu ([nguồn](https://baophapluat.vn/kham-pha-nha-cua-cong-tu-bac-lieu-post476833.html)) | Nguồn báo: hai tầng và một sân thượng, phong cách phương Tây. Ảnh khối đủ hai tầng và hàng vòm, nhưng đội mái dốc to che mất sân thượng, dùng chung khuôn mái với Nhà cổ Bình Thuỷ và Huỳnh Thuỷ Lê. | Bỏ mái dốc, làm sân thượng có lan can; thêm phào đắp và cột trắng ở mặt tiền. |
| `ca_mau_l2` | Cánh đồng Điện gió Bạc Liêu | **A** | Ảnh thật | Hàng tua-bin trắng trên biển và cầu dẫn đúng như ảnh thật. | Chỉ sửa lời giới thiệu (xem mục 6). |
| `ca_mau_l3` | Chùa Xiêm Cán | **C** | Chưa có ảnh thật | Dùng khuôn "chùa Khmer mái chóp". Chùa Khmer có mái dốc nhiều lớp, đầu hồi tam giác nhọn, sống mái dài chứ không phải mái tháp vuông. | Dùng bộ mái Khmer mới (mục 4.2), thêm rắn Naga ở lan can. |

### An Giang

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `an_giang_l1` | Cổng Tam Quan Rạch Giá | **C** | Ảnh thật | Ảnh thật: ba vòm cao thấp khác nhau, vòm giữa vượt hẳn lên, mỗi vòm đội một lầu mái nhỏ. Ảnh khối là một dãy nhà một tầng, ba vòm bằng nhau, mái vàng liền một dải. | Nâng vòm giữa lên khoảng 1,6 lần vòm bên, tách ba lầu mái riêng, để rỗng xuyên qua cả ba vòm. |
| `an_giang_l2` | Miếu Bà Chúa Xứ Núi Sam | **B** | Chưa có ảnh thật | Khối mái nhiều tầng đúng ý. Mái đang ra xanh da trời, trong khi lời giới thiệu ghi xanh ngọc. | Đổi vật liệu ngói sang xanh ngọc bích; tải ảnh thật rồi so lại số tầng mái. |
| `an_giang_l3` | Cầu Hôn & Tháp Đồng Hồ Phú Quốc | **B** | Chưa có ảnh thật | Hai nhánh cầu hở nhịp và tháp đồng hồ đều có, nhận ra được. Chi tiết còn đơn giản. | Tải ảnh thật, kiểm lại dáng hai nhánh cầu và màu tháp đồng hồ. |

### Cần Thơ

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `can_tho_l1` | Nhà cổ Bình Thủy | **C** | Chưa có ảnh thật | Hai cầu thang trước nhà là bậc thẳng, mặt tiền trơn; dùng chung khuôn mái dốc bốn phía. | Dựng cầu thang đôi uốn cong, hàng rào sắt, phào đắp mặt tiền; tải ảnh thật trước. |
| `can_tho_l2` | Chùa Dơi (Chùa Mã Tộc) | **C** | Ảnh thật | Ảnh thật: mái dốc nhiều lớp, đầu hồi tam giác nhọn hướng ra trước, hàng cột bao quanh chính điện. Ảnh khối là mái chóp vuông như kim tự tháp, không có hàng cột. | Dùng bộ mái Khmer mới, thêm hàng cột quanh chính điện và bệ viền xanh vàng. |
| `can_tho_l3` | Chợ Nổi Cái Răng & Cầu Đi Bộ Ninh Kiều | **C** | Ảnh thật | Ảnh thật: ghe tam bản, xuồng ba lá đuôi nhọn chất đầy hàng. Ảnh khối dùng thuyền chèo kiểu phương Tây, cây bẹo là quả cầu trên cọc, hoa sen trên cầu là khối vàng. | Làm một mẫu ghe tam bản có hàng hoá, cây bẹo là sào tre treo trái cây, sen có cánh rõ. |

### Vĩnh Long

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `vinh_long_l1` | Lò Gạch Cổ Mang Thít | **C** | Chưa có ảnh thật | Lò thành ống khói nón cao. Lời giới thiệu ghi hình nón cụt; lò Mang Thít thân bầu và to hơn. | Tăng bề ngang đáy, làm thân bầu, xếp 4–5 lò sát nhau. |
| `vinh_long_l2` | Chùa Âng (Trà Vinh) | **C** | Ảnh thật | Ảnh thật: mái đỏ cam dốc nhiều lớp, đầu hồi nhọn, các tháp nhỏ vàng quanh sân. Ảnh khối là mái chóp vuông ba tầng. | Dùng bộ mái Khmer mới, đổi tháp nhỏ sang vàng. |
| `vinh_long_l3` | Cầu Mỹ Thuận | **B** | Ảnh thật | Hai trụ và dây văng đúng. Cầu ngắn, dây mờ. | Kéo dài cầu, tăng độ dày dây để thấy ở khoảng cách chơi. |

### Đồng Tháp

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `dong_thap_l1` | Chùa Vĩnh Tràng | **D** | Ảnh thật | Ảnh thật: mặt tiền vàng nhạt dài, hai tầng, nhiều cột vòm, phào đắp dày, các tháp nhỏ kiểu Á trên nóc. Ảnh khối là nhà hộp ba vòm đội năm mái củ hành vàng và xanh, nhìn như thánh đường Hồi giáo. | Bỏ hết mái củ hành. Dựng mặt tiền dài hai tầng, hai khối đầu hồi nhô ra, dãy cột vòm, ba tháp nhỏ trên nóc. |
| `dong_thap_l2` | Nhà cổ Huỳnh Thủy Lê | **C** | Ảnh thật | Ảnh thật: tường trắng ngà, ba vòm cuốn viền đắp nổi dày, lan can và hàng tiện trên mái, nóc ngói cong hai đầu. Ảnh khối là nhà vàng trơn, mái dốc bốn phía màu nâu đỏ. | Đổi tường sang trắng ngà, thêm phào đắp quanh vòm, tường chắn mái, nóc thuyền cong. |
| `dong_thap_l3` | Lăng Cụ Phó bảng Nguyễn Sinh Sắc | **B** | Ảnh thật chưa đúng phần chính | Vòm cánh sen vươn lên đúng ý. Ảnh thật đang có chỉ chụp tượng trong nhà trưng bày. | Tải ảnh ngoài trời của mộ, đếm lại số cánh và số rồng. |

### Tây Ninh

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `tay_ninh_l1` | Tháp cổ Bình Thạnh | **B** | Chưa có ảnh thật | Tháp gạch vuông giật cấp nhận ra được. | Thay vân gạch; tải ảnh thật. |
| `tay_ninh_l2` | Tòa Thánh Tây Ninh | **C** | Ảnh thật | Ảnh thật: hai tháp cao vút nhiều tầng mái, mặt tiền trang trí dày, ban công, cột rồng. Ảnh khối là hai hộp vàng thấp, ba vòm lõm, một ô Thiên Nhãn to. | Tăng chiều cao tháp gấp đôi, thêm 3–4 gờ mái đỏ mỗi tháp, ban công giữa, hàng cột. |
| `tay_ninh_l3` | Tượng Phật Bà Tây Bổ Đà Sơn (Núi Bà Đen) | **D** | Báo, tư liệu ([nguồn](https://www.vietnamplus.vn/tay-ninh-tuong-phat-ba-bang-dong-voi-nhung-ky-luc-vo-tien-khoang-hau-post776076.vnp)) | Nguồn báo: tượng đồng đỏ đứng trên đài sen, tay trái cầm bình cam lộ dốc xuống, tay phải nâng lên bắt ấn. Ảnh khối là tượng Bồ Tát Trung Hoa thế kỷ 18 của một bảo tàng Mỹ, mạ vàng, dải lụa và cành hoa rườm rà. | Dựng lại theo ảnh thật, một màu đồng. Có thể lấy tượng Quan Âm Sơn Trà của chính dự án làm nền rồi sửa hai tay. |

### Đồng Nai

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `dong_nai_l1` | Văn Miếu Trấn Biên | **C** | Ảnh thật | Ảnh thật: toàn bộ mái ngói xanh lục, nhà chính nhiều tầng mái, hồ nước phía trước. Ảnh khối có cổng mái đỏ nâu, nhà sau mái xanh da trời. | Đổi toàn bộ ngói sang xanh lục, thêm hồ trước cổng, tách Khuê Văn Các. |
| `dong_nai_l2` | Tượng đài Chiến thắng Đồng Xoài | **D** | Chưa có ảnh thật | Dùng lại đúng khối tượng của Điện Biên L3 trên bệ gạch đỏ. Hai chiến thắng khác nhau đang dùng chung một bức tượng, và khối đó cũng không phải tượng Việt Nam. | Tìm ảnh tượng đài Đồng Xoài rồi dựng riêng. Chưa có ảnh thì tạm dùng phù điêu và cột đài, không đặt tượng người. |
| `dong_nai_l3` | Nhà Máy Thủy Điện Trị An | **B** | Chưa có ảnh thật | Đập tràn và nhà máy nhận ra được. | Tải ảnh thật để so số cửa xả. |

### TP. Hồ Chí Minh

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `tp_hcm_l1` | Chợ Bến Thành | **A** | Ảnh thật | Tháp đồng hồ, vòm cửa, chữ trên cửa đều đúng. | Không cần sửa. |
| `tp_hcm_l2` | Dinh Độc Lập | **A** | Ảnh thật | Mặt đứng rèm đá và các tầng đúng như ảnh ref_02. | Không cần sửa. |
| `tp_hcm_l3` | Tòa Tháp Landmark 81 | **B** | Ảnh thật | Khối ống giật cấp đúng ý. Khối quá mảnh, chân đế vụn. | Mở rộng thân dưới, làm lại chân đế thành khối thương mại liền. |

### Lâm Đồng

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `lam_dong_l1` | Tháp Chăm Pô Sah Inư | **B** | Chưa có ảnh thật | Nhóm tháp nhận ra được. | Thay vân gạch; tải ảnh thật. |
| `lam_dong_l2` | Ga Đà Lạt (Ga Xe Lửa Cổ) | **B** | Ảnh thật | Ba chóp mái nhọn, đồng hồ, hiên đón đều đúng. Đầu tàu chỉ là hai khối hộp. | Thay đầu tàu; thêm tường vàng và sọc đỏ dưới chân. |
| `lam_dong_l3` | Quảng Trường Lâm Viên (Nụ Hoa Atisô) | **C** | Ảnh thật | Ảnh thật: khối Dã Quỳ là vòm nhiều cánh vàng xếp chồng trên thân kính xanh. Ảnh khối là một cục vàng trơn úp xuống; nụ Atisô màu xanh dương. | Tách từng cánh vàng, thêm đế kính xanh; đổi Atisô sang xanh lá, có vảy cánh. |

### Đắk Lắk

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `dak_lak_l1` | Tháp Nhạn (Tuy Hòa) | **C** | Ảnh thật | Ảnh thật: thân vuông to, đồ sộ, gần nửa chiều cao là thân. Ảnh khối gầy và cao như ngọn bút, gạch ra vân ván gỗ, chóp bạc quá to. | Tăng bề ngang thân khoảng 1,6 lần, giảm chóp, thay vân gạch, thêm cửa giả. |
| `dak_lak_l2` | Tháp Nghinh Phong | **B** | Báo, tư liệu ([nguồn](https://tienphong.vn/thap-nghinh-phong-noi-gio-ve-ke-chuyen-dat-phu-troi-yen-post1586286.tpo)) | Hai cụm trụ lục giác đúng ý. Nguồn báo: hai tháp cao 35 m và 30 m, ốp granite, khe giữa có hai bức phù điêu. Ảnh khối một bên đen một bên xám và chèn tấm phát sáng ở khe. | Thống nhất một màu đá cho hai tháp, thay tấm sáng bằng khe hở có phù điêu. |
| `dak_lak_l3` | Bảo Tàng Thế Giới Cà Phê | **C** | Báo, tư liệu ([nguồn](https://znews.vn/nha-rong-da-la-mat-sang-chanh-o-bao-tang-ca-phe-buon-ma-thuot-post991730.html)) | Nguồn báo: đường cong theo nhà dài và sóng âm, bên ngoài chủ đạo màu trắng, cửa kính lớn. Ảnh khối là cụm mái nhọn đen xanh. | Dựng lại thành các khối mái cong liền màu sáng, mặt kính lớn ở đầu hồi. |

### Gia Lai

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `gia_lai_l1` | Tháp Đôi Quy Nhơn | **B** | Chưa có ảnh thật | Hai tháp song đôi nhận ra được. Gạch ra vân ván gỗ như các tháp khác. | Thay vân gạch; tải ảnh để đo tỉ lệ hai tháp. |
| `gia_lai_l2` | Bảo Tàng & Tượng Đài Hoàng Đế Quang Trung | **D** | Ảnh thật | Ảnh thật: vua đứng, tay phải giơ cao, tay trái giữ kiếm, áo choàng, bệ đá đen cao. Ảnh khối là tượng Trần Hưng Đạo mạ vàng, hai tay buông, mặt không rõ, bệ xanh. | Dựng riêng theo ảnh thật; tuyệt đối không dùng tượng Trần Hưng Đạo cho Quang Trung. Bệ đá đen cao bằng tượng. |
| `gia_lai_l3` | Nhà Rông Tây Nguyên & Quảng Trường Đại Đoàn Kết | **B** | Ảnh thật | Mái cao vút đúng dáng. Ảnh khối mái phẳng như tấm ván, ảnh thật mái cong phồng và phủ xuống gần sàn. | Uốn cong mặt mái, hạ mép mái; bổ sung khối đá chữ Quốc nếu giữ tên quảng trường. |

### Khánh Hoà

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `khanh_hoa_l1` | Tháp Chăm Po Klong Garai | **B** | Ảnh thật | Cụm tháp trên đồi đúng. Gạch ra vân ván gỗ, tháp Lửa mái yên ngựa chưa rõ. | Thay vân gạch, làm tháp có mái cong hình yên ngựa. |
| `khanh_hoa_l2` | Tháp Trầm Hương (Nha Trang) | **C** | Ảnh thật | Ảnh thật: các cánh lớn màu cam đất khép lại như búp, có khe kính dọc, chân là các khối cánh tròn. Ảnh khối là nón trắng dán vảy hồng, trên đỉnh là đèn hải đăng. | Dựng 4–6 cánh lớn khép vào nhau, màu cam đất, khe kính tối; bỏ đèn trên đỉnh. |
| `khanh_hoa_l3` | Quần Thể Tháp Bà Ponagar | **B** | Chưa có ảnh thật | Tháp chính và hàng cột nhận ra được. | Thay vân gạch; tải ảnh để so số cột. |

### Quảng Ngãi

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `quang_ngai_l1` | Nhà Thờ Gỗ Kon Tum | **C** | Ảnh thật | Ảnh thật: nhà thờ gỗ nâu đen, thân dài mái dốc cao, tháp nhọn mảnh, hiên cột vòm. Ảnh khối thấp, mái bẹt bốn phía, tháp là hộp vuông đội chóp. | Kéo dài thân, mái hai dốc cao, tháp mảnh nhiều nấc, gỗ nâu đen. |
| `quang_ngai_l2` | Cổng Tò Vò & Hải Đăng Đảo Lý Sơn | **B** | Báo, tư liệu ([nguồn](https://ibiblio.org/lighthouse/vnmc.htm)) | Cổng Tò Vò tốt. Danh bạ hải đăng thế giới ghi hải đăng Lý Sơn là tháp tròn màu trắng cao 45 m; ảnh khối sơn sọc đỏ trắng. | Sơn trắng toàn tháp, tăng chiều cao, thêm hai vòng ban công. |
| `quang_ngai_l3` | Tượng Đài Hải Đội Hoàng Sa Kiêm Quản Bắc Hải | **D** | Chưa có ảnh thật | Người giữa là tượng Trần Hưng Đạo mạ vàng, hai lính hai bên như ma-nơ-canh, bệ xanh dương. Lời giới thiệu ghi ba người trên mũi thuyền đá. | Dựng lại ba người liền khối bằng đá, trên mũi thuyền đá. Đây là tượng về chủ quyền nên cần ảnh thật trước khi dựng. |

### Đà Nẵng

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `da_nang_l1` | Cù Lao Chàm (Chùa Hải Tạng & Cầu Tàu) | **B** | Ảnh thật | Chùa cạnh biển, cầu tàu, thuyền đều có. Hai tầng mái chưa đối chiếu được với ảnh toàn cảnh chùa Hải Tạng. | Tìm ảnh toàn cảnh mặt trước chùa; thêm thúng chai. |
| `da_nang_l2` | Bán đảo Sơn Trà (Chùa Linh Ứng & Tượng Phật Bà) | **B** | Ảnh thật | Tượng và đài sen tốt. Ảnh thật: tay phải giơ bắt ấn, tay trái ngang bụng cầm bình. Ảnh khối chắp hai tay trước ngực. | Sửa tư thế hai tay; giữ nguyên phần còn lại. |
| `da_nang_l3` | Phố cổ Hội An (Chùa Cầu) | **A** | Ảnh thật | Dáng cầu, trụ đá, mái giữa nhô cao đều đúng. | Mái và tường sẫm, cũ hơn một chút. |

### Huế

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `hue_l1` | Cầu Trường Tiền | **B** | Ảnh thật | Đủ 6 nhịp. Vòm trong ảnh khối cao và nhọn, ảnh thật vòm thoải và dài hơn. | Hạ chiều cao vòm còn khoảng một nửa, sơn bạc sáng. |
| `hue_l2` | Tháp Phước Duyên (Chùa Thiên Mụ) | **B** | Ảnh thật | Đủ 7 tầng, dáng thon đúng. Ảnh thật tường gạch hồng xám, mái mỏng, sẫm; ảnh khối mái vàng chói, xoè rộng, tường nâu sẫm. | Thu mái mỏng lại, đổi màu ngói và tường theo ảnh. |
| `hue_l3` | Ngọ Môn & Lầu Ngũ Phụng (Đại Nội Huế) | **B** | Ảnh thật chưa đúng phần chính | Đài đá và lầu nhận ra được. Lầu là hộp đỏ kín, mái phụ ra xanh da trời. Ảnh thật chụp quá xa. | Tải ảnh chính diện; mở hàng cột tầng lầu, đổi ngói sang xanh lục. |

### Quảng Trị

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `quang_tri_l1` | Thành cổ Quảng Trị | **C** | Ảnh thật | Cổng thành đúng kiểu. Đài tưởng niệm phía sau mọc thẳng lên trên nóc cổng thành một khối lạ, lầu cổng có mái sọc trắng. | Kéo đài tưởng niệm lùi xa phía sau; lầu cổng nhỏ, tường xám như ảnh. |
| `quang_tri_l2` | Nghĩa trang Liệt sĩ Trường Sơn | **B** | Ảnh thật | Hàng mộ, vòng cung đỏ, cột đài đều có, trang nghiêm. | Dãn hàng mộ, dùng thông thay cây tán tròn. |
| `quang_tri_l3` | Hang Sơn Đoòng | **B** | Ảnh thật | Cửa hang lớn, nhũ đá, thảm xanh đúng ý. | Thêm luồng sáng rọi từ trên xuống, vì đó là hình ảnh nổi tiếng nhất. |

### Hà Tĩnh

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `ha_tinh_l1` | Khu Lưu Niệm Đại Thi Hào Nguyễn Du | **C** | Chưa có ảnh thật | Trùng khuôn tam quan mái đỏ, không nhận ra khu lưu niệm Nguyễn Du. | Dựng nhà thờ thấp mái ngói mũi hài, cây muỗm cổ thụ, tượng hoặc trang sách Kiều. |
| `ha_tinh_l2` | Cổng Vòm Chùa Hương Tích | **C** | Chưa có ảnh thật | Trùng khuôn tam quan mái đỏ; lời giới thiệu ghi cổng đá uốn cong. | Dựng cổng đá trên sườn núi, tải ảnh thật trước. |
| `ha_tinh_l3` | Tháp Chuông & Đài Tưởng Niệm Ngã Ba Đồng Lộc | **D** | Báo, tư liệu ([nguồn](https://baohatinh.vn/vong-mai-tieng-chuong-dong-loc-post251827.html)) | Nguồn báo: tháp chuông 7 tầng, cao 36,6 m, mặt bằng bát giác. Ảnh khối là chòi bốn cột hai mái, thấp hơn cả cột đài bên cạnh. Không có hình ảnh nào về mười cô gái. | Dựng tháp bát giác 7 tầng làm khối chính. Thêm mười ngôi mộ xếp hàng. |

### Nghệ An

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `nghe_an_l1` | Cổng Tiền Môn Thành Cổ Vinh | **B** | Ảnh thật | Ảnh ref_02 (đúng thành Vinh): tường đá ong, cổng vòm, lầu nhỏ hai tầng mái đen. Ảnh khối đúng bố cục, nhưng lầu to và mái đỏ sống trắng. Ảnh ref_01 là thành Long Hồ, Vĩnh Long, không phải Nghệ An. | Thu nhỏ lầu, đổi ngói đen; xoá ref_01. |
| `nghe_an_l2` | Tượng Đài Bác Hồ (Quảng Trường Vinh) | **D** | Báo, tư liệu ([nguồn](https://baonghean.vn/en/quang-truong-ho-chi-minh-va-tuong-dai-bac-ho-dia-chi-do-gop-phan-lan-toa-gia-tri-di-san-van-hoa-ho-chi-minh-10254067.html)) | Nguồn báo: tượng ghép từ 32 phiến đá granite Bình Định, tượng 12 m trên bệ 6 m. Ảnh khối là thân sĩ quan gắn đầu Bác, mạ vàng chói, hai tay như đút túi quần; lời giới thiệu lại ghi "giơ tay vẫy chào". | Dựng lại bằng đá granite xám sáng, đúng tư thế theo ảnh thật. Trong lúc chờ, gỡ khối này khỏi game. |
| `nghe_an_l3` | Nhà Tranh Làng Sen (Khu Di Tích Kim Liên) | **A** | Chưa có ảnh thật | Nhà tranh, hàng rào, tre đúng tinh thần. Khối tốt. | Tải ảnh thật để xác nhận. |

### Thanh Hoá

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `thanh_hoa_l1` | Cầu Hàm Rồng | **B** | Ảnh thật | Giàn thép và hai núi hai đầu đúng ý. | Đổi thép sang xám sẫm như ảnh. |
| `thanh_hoa_l2` | Chính Điện Cố Đô Lam Kinh | **C** | Ảnh thật chưa đúng phần chính | Tường sơn đỏ, trong khi lời giới thiệu ghi gỗ lim. Ảnh thật đang có là bia Vĩnh Lăng, không phải chính điện. | Đổi sang gỗ nâu, để lộ hàng cột; tải ảnh chính điện. |
| `thanh_hoa_l3` | Cổng Nam Thành Nhà Hồ | **B** | Ảnh thật | Ba vòm đá xanh đúng. Trên nóc có bốn dầm đá lạ, ba vòm bằng nhau. | Xoá bốn dầm, làm vòm giữa cao hơn, để đỉnh tường lở nhẹ. |

### Ninh Bình

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `ninh_binh_l1` | Tháp Phổ Minh | **B** | Ảnh thật | Đủ 14 tầng, dáng thon đúng. Màu các tầng xen kẽ đỏ và xám không theo quy luật. | Thống nhất màu gạch; ảnh thật cho thấy tháp sáng màu hơn. |
| `ninh_binh_l2` | Bảo Tháp 13 Tầng Chùa Bái Đính | **B** | Báo, tư liệu ([nguồn](https://baonghean.vn/en/bai-dinh-ninh-binh-hanh-trinh-len-bao-thap-cao-100m-10316084.html)) | Đủ 13 tầng mái. Nguồn báo: mặt bằng lục giác, bên ngoài ốp gạch Bát Tràng. Ảnh khối mái vàng kim loại. | Đổi thân sang gạch nâu đỏ, mái sẫm; tải ảnh chụp đúng tháp. |
| `ninh_binh_l3` | Hành Cung Vũ Lâm & Núi Đá Tràng An | **C** | Ảnh thật | Nhũ đá trắng treo lơ lửng trên mái nhà, thuỷ đình bị xây kín tường, núi nón cụt. Ảnh thật là vách núi dài phủ cây, nước rộng, nhiều thuyền. | Xoá nhũ đá, mở thoáng thuỷ đình, dùng bộ núi đá vôi mới. |

### Hưng Yên

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `hung_yen_l1` | Văn Miếu Xích Đằng | **C** | Ảnh thật | Ảnh thật: nghi môn xây vữa xám, hai tầng, có ban công và ba lầu mái nhỏ. Ảnh khối là nhà rộng hai lớp mái đỏ. | Dựng lại theo ảnh: ba cửa vòm tầng dưới, ban công, ba lầu mái nhỏ tầng trên. |
| `hung_yen_l2` | Đền Đa Hòa (Chử Đồng Tử) | **B** | Ảnh thật | Cổng cột và nhà mái đao sau hồ nhận ra được. | Giảm độ dày sống mái trắng; thêm sắc xanh nhạt của tường như ảnh. |
| `hung_yen_l3` | Gác Chuông Chùa Keo | **A** | Ảnh thật | Ba tầng mái, kết cấu gỗ để hở, tỉ lệ tốt. Một trong các khối đẹp nhất bộ. | Không cần sửa. |

### Hải Phòng

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `hai_phong_l1` | Nhà Hát Lớn Hải Phòng | **C** | Ảnh thật | Ảnh thật: mặt trước phẳng, cột áp tường, tường chắn mái có dòng chữ, cờ trên nóc. Ảnh khối có hiên cột đua ra, trán tường tam giác, mái đen có cửa sổ mái. | Bỏ hiên và trán tam giác, làm mặt phẳng ba cửa với cột áp tường, mái khuất sau tường. |
| `hai_phong_l2` | Đền Kiếp Bạc | **C** | Ảnh thật | Ảnh thật: nghi môn là bức tường xây ba cửa vòm có trụ hai bên, phía trên không có mái ngói. Ảnh khối là khuôn tam quan hai tầng mái đỏ. | Bỏ mái, dựng tường ba cửa có trụ biểu và bức đại tự. |
| `hai_phong_l3` | Bãi Cọc & Tượng Đài Bạch Đằng Giang | **D** | Báo, tư liệu ([nguồn](https://vntravellive.com/en/di-tich-bach-dang-giang-va-dau-an-ba-lan-giu-nuoc-d40167.html)) | Ba nhân vật lịch sử đang dùng: tượng Trần Hưng Đạo, một tượng gỗ chạm Trần Hưng Đạo (gán làm Ngô Quyền) và một lính đất nung nhà Tần (gán làm Lê Đại Hành). Ba tượng dính chung một bệ, một vàng hai nâu. Nguồn báo: tượng Trần Hưng Đạo tay cầm hịch. | Dựng ba dáng riêng, đặt ba bệ, một màu đồng. Bỏ ngay lính đất nung. |

### Quảng Ninh

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `quang_ninh_l1` | Bảo Tàng Quảng Ninh (Khối Than Đá) | **A** | Ảnh thật | Khối hộp kính đen và dòng chữ đúng như ảnh thật. | Không cần sửa. |
| `quang_ninh_l2` | Chùa Đồng Yên Tử | **C** | Báo, tư liệu ([nguồn](https://tienphong.vn/ngoi-chua-bang-dong-lon-nhat-chau-a-tren-dinh-yen-tu-post1899003.tpo)) | Nguồn báo: 4,6 × 3,6 m, cao 3,35 m, rất nhỏ; mái mũi hài, bốn góc đầu rồng. Ảnh khối là lầu lục giác hai tầng mái trên trụ đá, bậc thang cụt vào vách. | Dựng khối chữ nhật nhỏ, kiểm số lớp mái theo ảnh; làm đường lên liền mạch. |
| `quang_ninh_l3` | Hòn Trống Mái & Du Thuyền Vịnh Hạ Long | **C** | Chưa có ảnh thật | Hai hòn quá cao và mảnh, không ra dáng đôi gà. | Hạ thấp, phình thân, thu chân sát mặt nước; tải ảnh thật. |

### Hà Nội

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `ha_noi_l1` | Chùa Một Cột | **B** | Ảnh thật | Khối chùa đẹp, có hệ chống gỗ. Hồ quá to làm chùa bé, cầu thang là dải ngói đỏ, hồ hở một ô ở lối vào. | Thu hồ còn khoảng nửa bề ngang, làm bậc thang gạch có tường hai bên, vá ô hở. |
| `ha_noi_l2` | Khuê Văn Các (Văn Miếu – Quốc Tử Giám) | **C** | Ảnh thật | Ảnh thật: bốn trụ gạch vuông màu trắng, đứng thẳng; ngói nâu xám. Ảnh khối ngói đỏ chói, diềm cam, trụ xám nghiêng loe ra, sân trống trơn. | Dựng trụ thẳng màu trắng có câu đối, đổi ngói nâu xám, thêm hai bức tường gạch và giếng Thiên Quang. |
| `ha_noi_l3` | Tháp Rùa & Cầu Thê Húc (Hồ Hoàn Kiếm) | **C** | Ảnh thật | Cầu Thê Húc bắc thẳng ra đảo Tháp Rùa. Ngoài đời cầu nối bờ với đền Ngọc Sơn, còn Tháp Rùa đứng riêng giữa hồ, không có cầu. Ảnh thật tháp màu xám trắng; ảnh khối gần như đen. Cầu trong khối có ít trụ. | Tách hai đảo: đảo Ngọc có cầu và đền nhỏ, đảo Tháp Rùa riêng, không có cầu. Tháp xám trắng, cầu nhiều trụ hơn. |

### Bắc Ninh

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `bac_ninh_l1` | Chùa Vĩnh Nghiêm | **C** | Ảnh thật | Ảnh thật: dãy nhà gạch trần dài, thấp, đầu hồi bít đốc giật cấp. Ảnh khối là khuôn "tam quan mái đỏ" dùng chung, không có gác chuông hai tầng tám mái mà lời giới thiệu nhắc tới. | Dựng gác chuông làm khối chính, thêm dãy tiền đường gạch trần và đầu hồi giật cấp. |
| `bac_ninh_l2` | Tháp Hòa Phong (Chùa Dâu) | **C** | Ảnh thật | Ảnh thật: khối gạch vuông xám nâu, thân trơn, chóp bầu thấp, không có mái ngói. Ảnh khối có ba tầng mái đỏ xoè cong, thành ra tháp kiểu Trung Hoa. Chỉ nhận ra nhờ tấm biển. | Bỏ ba tầng mái xoè, thay bằng gờ gạch mỏng; làm chóp bầu; đổi gạch sang nâu xám; đặt sau dãy tiền thất mái dài như ảnh thật. |
| `bac_ninh_l3` | Đền Đô & Thủy Đình Quan Họ | **B** | Ảnh thật chưa đúng phần chính | Thuỷ đình trên hồ, hai tầng mái, nhận ra được. Ảnh thật đang có chụp sân đền, không chụp thuỷ đình nên chưa so được chi tiết. | Tải ảnh thuỷ đình; giảm độ dày sống mái trắng. |

### Phú Thọ

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `phu_tho_l1` | Tháp Bình Sơn | **B** | Ảnh thật | Đủ 11 tầng. Ảnh thật tháp vuông, gờ mái mỏng và thẳng, gạch vàng cam. Ảnh khối mái hơi vểnh góc, gạch đỏ, thêm chóp nhọn. | Làm gờ mái thẳng, đổi gạch vàng cam, bỏ chóp. |
| `phu_tho_l2` | Đập Thủy Điện Hòa Bình & Tượng Đài Bác Hồ | **D** | Ảnh thật ([nguồn](https://www.baohoabinh.com.vn/en/17/661/Uncle-Ho-m111nument-architectural-landmark-111n-Hoa-Binh-hydro112ower-plant.htm)) | Ảnh thật: thân đập chính là mái đá đổ thoải, có dòng chữ lớn; ảnh khối là đập bê tông nhiều cửa xả. Nguồn báo về tượng: cao 18 m kể cả bệ, tay chỉ xuống dòng sông. Ảnh khối là thân sĩ quan tay đút túi quần, mạ vàng, bệ gạch đỏ. | Dựng mái đập đá đổ, đập tràn ở một bên. Dựng lại tượng đúng tư thế chỉ tay, màu đá sáng. |
| `phu_tho_l3` | Đền Hùng (Cổng Đền & Đền Thượng) | **B** | Ảnh thật chưa đúng phần chính | Cổng và đền mái đao nhận ra được. Nhìn từ trước hai công trình chồng lên nhau. Ảnh thật đang có là Lăng Hùng Vương, không phải Cổng Đền. | Kéo xa hai công trình; tải ảnh Cổng Đền và Đền Thượng. |

### Thái Nguyên

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `thai_nguyen_l1` | Bảo Tàng Văn Hóa Các Dân Tộc Việt Nam | **B** | Ảnh thật chưa đúng phần chính | Nhà mái lớn, trống đồng nhận ra được. Ảnh thật đang có là một nhà sàn trong khuôn viên, không phải toà nhà chính. | Tải ảnh mặt trước bảo tàng rồi so lại. |
| `thai_nguyen_l2` | Khu Di Tích ATK Định Hóa | **B** | Chưa có ảnh thật | Nhà tưởng niệm trên đồi nhận ra được. | Tải ảnh thật để so. |
| `thai_nguyen_l3` | Đảo Bà Góa & Hồ Ba Bể | **C** | Ảnh thật | Ảnh thật: hồ rộng, núi thoải phủ rừng. Ảnh khối là hai nón đá cụt trọc, một tấm nâu nổi trên nước. | Dùng bộ núi mới phủ cây, mở rộng mặt hồ, thay tấm nâu bằng thuyền độc mộc. |

### Lạng Sơn

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `lang_son_l1` | Đền & Cầu Kỳ Cùng | **B** | Ảnh thật | Hai lầu vuông hai bên cổng đúng như ảnh thật, cầu đỏ rõ. | Thêm cửa sổ tròn và hoạ tiết đỏ trên lầu. |
| `lang_son_l2` | Thành Nhà Mạc & Nàng Tô Thị | **D** | Báo, tư liệu ([nguồn](https://vnexpress.net/dau-tich-thanh-nha-mac-tai-lang-son-3293194.html)) | Nàng Tô Thị đang dùng tượng "Songzi Niangniang", bà mụ tặng con trong tín ngưỡng Trung Hoa. Đây là khối đá hình người trên đỉnh núi, không phải tượng thờ. Thành nhà Mạc còn hai đoạn tường đá dài 65 m và 75 m; ảnh khối là một cổng vòm trên nón cụt. | Tạc khối đá thô gợi dáng mẹ bồng con, liền với đỉnh núi. Tường đá dài nối hai sườn núi, có lỗ châu mai. |
| `lang_son_l3` | Cửa Khẩu Quốc Tế Hữu Nghị (Cổng Quốc Môn) | **B** | Ảnh thật | Nhà cửa khẩu mái chữ V ngược nhận ra được. Ảnh thật chụp xa. | Tải ảnh chính diện, kiểm màu mái (ảnh xa cho thấy mái xanh sẫm, khối làm mái đỏ). |

### Cao Bằng

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `cao_bang_l1` | Chùa Phật Tích Trúc Lâm Bản Giốc | **C** | Chưa có ảnh thật | Trùng khuôn tam quan mái đỏ, không có dấu hiệu nào của chùa trên sườn núi. | Đặt chùa trên sườn dốc nhìn xuống thác, thêm bậc đá và tháp chuông theo ảnh thật. |
| `cao_bang_l2` | Thác Bản Giốc 3 Tầng | **D** | Ảnh thật | Ảnh thật: thác rộng, nhiều nhánh trắng xoá, cây xanh xen giữa, núi thấp phía xa. Ảnh khối là một trụ đá ba bậc, nước là các tấm phẳng sọc như mã vạch nổi trước đá, hai bên là hai nón cụt cao hơn thác. | Dựng lại: bề ngang khoảng 2,5 lần bề cao, 6–8 nhánh nước ôm mặt đá, cây xen giữa, hạ núi và đẩy ra sau, bè tre thay thuyền. |
| `cao_bang_l3` | Khu Di Tích Pác Bó (Hang Cốc Bó) | **C** | Ảnh thật chưa đúng phần chính | Suối và bàn đá có. Cửa hang lại là cổng xây có biển, núi là nón cụt, bàn đá thành bàn tròn công viên. Ảnh thật mới có dòng suối, chưa có cửa hang. | Cửa hang tự nhiên trong vách đá, bàn là phiến đá thô; tải ảnh cửa hang Cốc Bó. |

### Tuyên Quang

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `tuyen_quang_l1` | Thành Nhà Mạc Tuyên Quang | **C** | Ảnh thật | Ảnh thật: cổng vòm gạch đá rêu phong, nóc phẳng, không có lỗ châu mai. Ảnh khối có hai hàng gạch đỏ rời trên nóc và một tấm đá xám lơ lửng cạnh cổng. | Xoá các khối gạch rời và tấm lơ lửng; tường đá ong nâu xám có rêu. |
| `tuyen_quang_l2` | Dinh Thự Vua Mèo (Họ Vương) | **A** | Ảnh thật | Mái ngói xám nhiều lớp, tường đá, cổng nhỏ đều đúng. | Không cần sửa. |
| `tuyen_quang_l3` | Đình Tân Trào & Lán Nà Nưa | **B** | Ảnh thật | Đình mái lá, tre, cờ nhận ra được. | Xác nhận ảnh ref_01 đúng là đình Tân Trào; thêm cây đa. |

### Lào Cai

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `lao_cai_l1` | Nhà Thờ Đá Sa Pa | **B** | Ảnh thật | Tháp đá, cửa vòm, cây thông tốt. Ảnh thật: đỉnh tháp là mái hồi thấp; ảnh khối là chóp nhọn cao kiểu nhà thờ châu Âu. | Thay chóp nhọn bằng mái hồi, thêm khe vòm dọc thân tháp. |
| `lao_cai_l2` | Ga Cáp Treo Fansipan | **B** | Ảnh thật | Nhà ga vàng và cáp treo đúng ý. Cabin quá nhỏ, có tấm mây trắng nằm trên đất. | Phóng to cabin, bỏ tấm mây. |
| `lao_cai_l3` | Chóp Đỉnh Fansipan 3.143m & Đại Tượng Phật | **B** | Ảnh thật | Tượng Phật và chóp tam giác đều tốt, khối dễ nhận ra. Hai núi nón cụt ép sát hai bên. | Hạ núi xuống dưới, vì đây là đỉnh cao nhất. |

### Lai Châu

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `lai_chau_l1` | Đền Vua Lê Thái Tổ (Nậm Nhùn) | **C** | Chưa có ảnh thật | Trùng khuôn tam quan mái đỏ. Bia đá khắc thơ vua Lê, vốn là điểm riêng nhất, không nổi bật. | Đưa vách đá khắc chữ ra phía trước, thu nhỏ đền. |
| `lai_chau_l2` | Cầu Kính Rồng Mây (Đèo Ô Quy Hồ) | **C** | Chưa có ảnh thật | Mây là đĩa đá trắng cứng, núi nón cụt, cầu kính không đọc ra được. | Vách núi dựng đứng, thang máy kính áp vách, cầu vươn ra ngoài; bỏ mây đặc. |
| `lai_chau_l3` | Tượng Đài Bác Hồ Với Đồng Bào Lai Châu | **D** | Báo, tư liệu ([nguồn](https://tienphong.vn/uy-nghiem-tuong-dai-bac-ho-voi-dong-bao-cac-dan-toc-lai-chau-post1519067.tpo)) | Nguồn báo: tượng đá xanh Thanh Hoá, Bác đứng cùng đại diện lực lượng vũ trang, đồng bào Dao, Mông, Thái, Hà Nhì và các cháu thiếu nhi. Ảnh khối dùng thân tượng sĩ quan gắn đầu Bác, mạ vàng; sáu người quanh Bác trông như ma-nơ-canh gần như không có trang phục. | Dựng lại bằng đá xanh xám, trang phục dân tộc rõ khối, có trẻ em. Trong lúc chờ, gỡ khối này khỏi game. |

### Điện Biên

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `dien_bien_l1` | Cầu Mường Thanh | **B** | Chưa có ảnh thật | Cầu giàn thép đúng dạng. | Tải ảnh thật để so số nhịp và màu thép. |
| `dien_bien_l2` | Hầm Chỉ Huy Đờ Cát | **B** | Chưa có ảnh thật | Vòm hầm và bao cát nhận ra được. | Tải ảnh thật; làm rõ mái vòm thép. |
| `dien_bien_l3` | Tượng Đài Chiến Thắng Điện Biên Phủ (Đồi D1) | **D** | Ảnh thật | Ảnh thật: ba chiến sĩ đứng tựa lưng, một người giương lá cờ lớn bay ngang phía trên, một người bế em bé, một người cầm súng; cờ cũng bằng đồng. Ảnh khối là một khối vàng méo không đếm được người, thêm một lính lẻ đứng sau, cờ vải cắm rời. Khối gốc là tượng "Brothers in arms", hai lính dìu nhau. | Dựng riêng: ba người liền khối, em bé, cờ đồng bay ngang phía trên, bệ đá xanh hình khối vát cạnh. Một màu đồng nâu. |

### Sơn La

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `son_la_l1` | Cầu Pá Uôn | **B** | Ảnh thật | Trụ cao và nhịp cầu đúng. Ảnh khối cầu quá ngắn. | Thêm nhịp, nhịp giữa dài hơn. |
| `son_la_l2` | Di Tích Sơn La & Cây Đào Tô Hiệu | **C** | Ảnh thật | Ảnh thật: tường gạch đổ nát, nhà hai tầng phía sau, sân trống. Ảnh khối là lò gạch và chòi canh còn nguyên; cây đào chìm sau mái. | Dựng tường đổ nát, đưa cây đào Tô Hiệu ra giữa sân. |
| `son_la_l3` | Nhà Máy Thủy Điện Sơn La | **B** | Ảnh thật | Đập, cẩu trục màu cam đúng như ảnh. | Kiểm lại số cửa xả với lời giới thiệu (mục 6). |

### Điểm cực

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `cuc_bac` | Điểm Cực Bắc (Cột Cờ Lũng Cú) | **A** | Ảnh thật | Cột cờ bát giác, chân cột, cờ đúng. | Không cần sửa. |
| `cuc_nam` | Điểm Cực Nam (Mũi Cà Mau) | **A** | Ảnh thật | Biểu tượng con thuyền Mũi Cà Mau đúng dáng và chữ. | Xoay cờ để thấy ngôi sao ở góc trước. |
| `cuc_dong` | Điểm Cực Đông (Mũi Đôi — Hòn Đầu) | **A** | Ảnh thật | Bia đá tam giác khớp ảnh ref_01. | Chỉ sửa lời giới thiệu (mục 6). |
| `cuc_tay` | Điểm Cực Tây (A Pa Chải) | **A** | Ảnh thật | Cột mốc, quốc huy, sân đá hai màu đúng. | Không cần sửa. |

### Sân bay

| Khối | Địa danh | Hạng | Căn cứ | Nhận xét | Cách sửa |
|---|---|---|---|---|---|
| `sb_noi_bai` | Sân Bay Quốc Tế Nội Bài | **B** | Ảnh thật | Mái cam đất khớp ảnh. Tháp điều khiển nâu sẫm y hệt ba sân bay kia. | Đổi dáng và màu tháp. |
| `sb_da_nang` | Sân Bay Quốc Tế Đà Nẵng | **B** | Ảnh thật | Nhà ga kính nhận ra được. Tháp điều khiển trùng khuôn. | Đổi dáng và màu tháp. |
| `sb_cam_ranh` | Sân Bay Quốc Tế Cam Ranh | **B** | Ảnh thật | Mái lượn sóng đúng ý; ảnh thật có nhiều lớp sóng hơn. | Thêm lớp mái thứ hai; đổi tháp. |
| `sb_tan_son_nhat` | Sân Bay Quốc Tế Tân Sơn Nhất | **B** | Ảnh thật | Nhà ga nhận ra được. Tháp điều khiển trùng khuôn. | Đổi dáng và màu tháp. |

## 6. Lời giới thiệu cần sửa (`data/landmarks_lore.json`)

| Khối | Đang ghi | Vấn đề |
|---|---|---|
| `ca_mau_l2` | "trên mặt biển Tây" | Bờ biển Bạc Liêu nhìn ra Biển Đông. |
| `ha_tinh_l3` | "tháp chuông tám tầng hình búp sen" | [Báo Hà Tĩnh](https://baohatinh.vn/vong-mai-tieng-chuong-dong-loc-post251827.html): 7 tầng, 8 mái, hình bát giác, cao 36,6 m. |
| `lai_chau_l3` | "quần thể tượng đồng", "7 đại diện" | [Tiền Phong](https://tienphong.vn/uy-nghiem-tuong-dai-bac-ho-voi-dong-bao-cac-dan-toc-lai-chau-post1519067.tpo): đá xanh Thanh Hoá. Bài không nêu số người, cần đếm theo ảnh. |
| `phu_tho_l2` | "con đập bê tông đồ sộ" | Ảnh thật cho thấy thân đập chính là mái đá đổ. |
| `ha_noi_l1` | Mô tả "một cột đá", phần sự thật "cột trụ gỗ" | Hai câu mâu thuẫn. Cột là cột đá. |
| `ha_noi_l3` | Tháp "kết nối cùng" cầu Thê Húc | Dễ hiểu nhầm là cầu nối ra tháp. Viết rõ: cầu dẫn vào đền Ngọc Sơn, Tháp Rùa ở đảo riêng. |
| `ninh_binh_l2` | "mái cong mạ đồng vàng rực rỡ" | [Báo Nghệ An](https://baonghean.vn/en/bai-dinh-ninh-binh-hanh-trinh-len-bao-thap-cao-100m-10316084.html): bên ngoài ốp gạch Bát Tràng. |
| `cuc_dong` | "Chóp inox tam giác" | Ảnh thật trong dự án là bia đá. Cần thống nhất đang mô tả mốc nào. |
| `son_la_l3` | "12 cửa xả đáy" | Khối có khoảng 8 cửa. Cần tra lại số cửa rồi sửa một trong hai. |
| `nghe_an_l2` | "cao 18m" | Nên viết rõ: tượng 12 m trên bệ 6 m, theo [Báo Nghệ An](https://baonghean.vn/en/quang-truong-ho-chi-minh-va-tuong-dai-bac-ho-dia-chi-do-gop-phan-lan-toa-gia-tri-di-san-van-hoa-ho-chi-minh-10254067.html). |

Các câu "nhất", "đầu tiên", "lớn thứ tư thế giới" chưa được kiểm trong đợt này. Giáo viên Sử – Địa nên duyệt trước khi in.

## 7. Ảnh thật dùng để dựng

- **30 khối không có ảnh nào:** `an_giang_l2`, `an_giang_l3`, `ca_mau_l1`, `ca_mau_l3`, `can_tho_l1`, `cao_bang_l1`, `dak_lak_l2`, `dak_lak_l3`, `dien_bien_l1`, `dien_bien_l2`, `dong_nai_l2`, `dong_nai_l3`, `gia_lai_l1`, `ha_tinh_l1`, `ha_tinh_l2`, `ha_tinh_l3`, `hai_phong_l3`, `khanh_hoa_l3`, `lai_chau_l1`, `lai_chau_l2`, `lai_chau_l3`, `lam_dong_l1`, `nghe_an_l2`, `nghe_an_l3`, `quang_ngai_l3`, `quang_ninh_l2`, `quang_ninh_l3`, `tay_ninh_l1`, `thai_nguyen_l2`, `vinh_long_l1`.
- **Ảnh sai địa danh:** `nghe_an_l1/ref_01.jpg` có biển "Di tích Cửa Hữu thành Long Hồ", tức là ở Vĩnh Long.
- **Ảnh không chụp phần chính:** `quang_ngai_l2` (cổng huyện đảo), `tay_ninh_l3` (chỉ có dáng núi), `ninh_binh_l2` (không thấy bảo tháp), `ninh_binh_l3` (chỉ có cảnh sông núi), `thanh_hoa_l2` (bia Vĩnh Lăng), `phu_tho_l3` (Lăng Hùng Vương), `cao_bang_l3` (chỉ có suối), `thai_nguyen_l1` (nhà sàn), `bac_ninh_l3` (sân đền), `dong_thap_l3` (tượng trong nhà), `lang_son_l2` (chỉ có đỉnh núi), `hue_l3` (chụp quá xa).
- **Thiếu nguồn ảnh:** 61/80 thư mục có ảnh không ghi tác giả và giấy phép (60 thư mục không có `source.json`, `cuc_dong/source.json` để trống). Không đưa các ảnh này lên repo công khai khi chưa bổ sung.

## 8. Thứ tự sửa đề xuất

| Đợt | Việc | Số khối | Mục RV |
|---|---|---|---|
| 1 | Gỡ tạm 3 tượng Bác Hồ và tượng Bạch Đằng, tải ảnh thật cho 13 khối hạng D | 13 | `RV-034`, `RV-035`, `RV-039` |
| 2 | Dựng lại tượng và công trình hạng D, sửa Hồ Gươm và Toà Thánh Tây Ninh | 15 | `RV-034`–`RV-036` |
| 3 | Làm bộ phận dùng chung ở mục 4.2, rồi sửa các khối hạng C | 35 | `RV-037`, `RV-038` |
| 4 | Sửa lời giới thiệu, sửa chi tiết hạng B, chụp lại toàn bộ ảnh | 48 | `RV-038`, `RV-040` |

Mỗi khối làm xong nên có một ảnh ghép "ảnh thật cạnh ảnh khối" để Thầy duyệt, thay cho chỉ báo số tam giác và dung lượng. Báo cáo đợt trước ghi đạt hết phần kỹ thuật nhưng vẫn lọt 13 khối sai bản chất, vì không có bước nào hỏi "có giống không".
