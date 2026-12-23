# Soát thông tin lịch sử, địa lí của 102 địa danh (23/12/2026)

- **Người yêu cầu:** Thầy Vũ Hoàng Linh. **Người soát:** Claude. **Sổ cái:** `RV-048`, `RV-049`, `RV-050`.
- **Phạm vi:** `data/landmarks_lore.json` (102 địa danh và 9 ô đặc biệt), `data/board_graph.json`, `data/journey_cards.json`, `data/learning_objectives.json`, tab Học trong `public/app/main.js`.

## 1. Kết quả

- 32 trong 102 địa danh có ý sai và đã sửa. 65 địa danh được làm rõ hoặc thêm số liệu. 5 địa danh giữ nguyên câu chữ.
- 2 ô đặc biệt có ý sai và đã sửa: `cuc_bac` và `cuc_tay`.
- Có 259 dữ kiện đủ nguồn để viết câu hỏi và 62 ý chưa chắc, không dùng làm câu hỏi. Cả hai nhóm nằm trong `data/landmark_facts_verified.json`.
- `npm test` đạt 104/104. Tệp `board_graph.json` sinh lại bằng `npm run build:graph`; so với bản cũ chỉ khác chữ ở `desc`, `category` và `noteChange`, không khác giá, phí hay luật.
- Bản cũ của 5 tệp nằm ở `archive/2026-12-23-soat-dia-danh-cu/`. Chưa build `dist-pages`, chưa đưa lên web.

## 2. Giới hạn của lần soát

- Phần lớn nguồn là báo chí, trang du lịch và Wikipedia. Chưa có hồ sơ xếp hạng di tích gốc.
- Nhiều dữ kiện mới có một nguồn.
- Giáo viên Sử – Địa cần duyệt lần cuối trước khi phát hành. Bảng duyệt dạng Excel có cột "GV Sử – Địa duyệt" nằm trong thư mục dự án chung.

## 3. Lỗi ở mức hệ thống

1. **Người chơi chưa bao giờ thấy phần dữ kiện (`fact`).** `main.js` chỉ hiện tên địa danh ở tab Học. Xem `RV-049`.
2. **Tab Học ghi sai cho các tỉnh hợp nhất.** Câu mặc định là "Giữ đơn vị hành chính cấp tỉnh…", trong khi 23 tỉnh, thành là kết quả hợp nhất. Đã sửa bằng cách điền `noteChange` cho cả 34 tỉnh, kèm vùng theo Nghị quyết 306/NQ-CP ngày 5/10/2025.
3. **`board_graph.json` chưa sinh lại sau `RV-040`.** Vì vậy 9 lời giới thiệu trong ván chơi vẫn là bản cũ. Đã sinh lại.
4. **Ninh Bình nằm trong cụm "Bắc Trung Bộ".** Vùng chính thức là Đồng bằng sông Hồng. Đây là cụm tính độc quyền nên chưa tự sửa. Xem `RV-050`.
5. **Hai thẻ Lễ Hội sai:** `kv_20` ghi Hội An bên sông Hàn (đúng là sông Thu Bồn); `kv_13` ghép đua ghe ngo với Tết, trong khi đua ghe ngo thuộc lễ Ok Om Bok khoảng tháng 10 âm lịch. Đã sửa tiêu đề. Ý về Ok Om Bok là hiểu biết chung, chưa tra nguồn.

## 4. Quy ước khi viết thêm nội dung

- Từ 1/7/2025 không còn cấp "thành phố thuộc tỉnh". Viết "Rạch Giá", "Vinh", không viết "thành phố Rạch Giá", "thành phố Vinh".
- Địa danh thuộc tỉnh cũ thì ghi kiểu "(Hà Giang cũ, nay thuộc Tuyên Quang)".
- Tránh "duy nhất", "cổ nhất", "lớn nhất" nếu không có nguồn và mốc thời gian.
- Mỗi dữ kiện mới phải kèm `sources`.

## 5. Chi tiết từng địa danh

### Cà Mau

Hợp nhất từ Cà Mau và Bạc Liêu (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.

- **`ca_mau_l1` Nhà Công tử Bạc Liêu** — Sửa lỗi sai.
  - Giới thiệu cũ: Ngôi biệt thự Pháp cổ xây dựng năm 1919 gắn liền giai thoại hào phóng nổi danh Nam Kỳ lục tỉnh. Hình khối mặt tiền vòm cong đối xứng và hàng hiên cột trắng rất dễ nhận diện.
  - Giới thiệu mới: Ngôi biệt thự kiểu Pháp xây năm 1919 gắn liền giai thoại hào phóng nổi danh Nam Kỳ lục tỉnh. Mặt tiền vòm cong đối xứng và hàng hiên cột trắng rất dễ nhận diện.
  - Dữ kiện cũ: Xây dựng hoàn toàn bằng vật liệu chở từ Pháp sang vào đầu thế kỷ XX.
  - Dữ kiện mới: Phần lớn vật liệu xây nhà được chở từ Pháp sang, theo bản vẽ của một kĩ sư người Pháp.
  - Sai: "Xây dựng hoàn toàn bằng vật liệu chở từ Pháp": nguồn chỉ nói phần lớn.
  - Nguồn: <https://thanhnien.vn/tham-nha-cong-tu-bac-lieu-185121698.htm>
- **`ca_mau_l2` Cánh đồng Điện gió Bạc Liêu** — Giữ nguyên.
  - Chưa chắc: Danh hiệu "đầu tiên của Đồng bằng sông Cửu Long" mới có nguồn Wikipedia tiếng Việt.
  - Nguồn: <https://dtinews.dantri.com.vn/print/20121005085109463.htm>
- **`ca_mau_l3` Chùa Xiêm Cán** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Khởi công năm 1887, là một trong những ngôi chùa Khmer lớn nhất vùng cực Nam.
  - Dữ kiện mới: Khởi công năm 1887, là một trong những ngôi chùa Khmer lớn và đẹp nhất Nam Bộ.
  - Nguồn: <https://www.vietnamplus.vn/chiem-nguong-ve-dep-an-tuong-cua-ngoi-chua-kien-truc-khmer-o-bac-lieu-post862544.vnp>

### An Giang

Hợp nhất từ An Giang và Kiên Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.

- **`an_giang_l1` Cổng Tam Quan Rạch Giá** — Sửa lỗi sai.
  - Giới thiệu cũ: Cổng tam quan bề thế mang phong cách cổ truyền làm biểu tượng cửa ngõ thành phố biển Rạch Giá. Ba vòm cổng lớn cùng mái ngói uốn lượn nổi bật trên tuyến trục chính.
  - Giới thiệu mới: Cổng tam quan bề thế phong cách cổ truyền, biểu tượng cửa ngõ đô thị biển Rạch Giá. Ba cửa cổng cùng hai tầng mái ngói uốn lượn nổi bật trên tuyến trục chính.
  - Dữ kiện cũ: Công trình biểu tượng tiêu biểu của đô thị biển Tây tỉnh An Giang sau sáp nhập.
  - Dữ kiện mới: Xây năm 1955, là biểu tượng quen thuộc của Rạch Giá (tỉnh Kiên Giang cũ, nay thuộc An Giang).
  - Sai: Gọi "thành phố Rạch Giá": từ 1/7/2025 không còn cấp thành phố thuộc tỉnh.
  - Nguồn: <https://mia.vn/cam-nang-du-lich/den-cong-tam-quan-rach-gia-kham-pha-kien-truc-doc-nhat-vo-nhi-11732>
- **`an_giang_l2` Miếu Bà Chúa Xứ Núi Sam** — Làm rõ, bổ sung.
  - Phân loại cũ: Di tích tâm linh Quốc gia
  - Phân loại mới: Di tích tâm linh Núi Sam
  - Dữ kiện cũ: Lễ hội Vía Bà Chúa Xứ Núi Sam được UNESCO ghi danh Di sản văn hóa phi vật thể đại diện nhân loại.
  - Dữ kiện mới: Lễ hội Vía Bà Chúa Xứ Núi Sam được UNESCO ghi danh Di sản văn hóa phi vật thể đại diện của nhân loại ngày 4/12/2024.
  - Chưa chắc: Hạng xếp di tích của riêng ngôi miếu.
  - Nguồn: <https://daidoanket.vn/ly-ky-cau-chuyen-luu-truyen-ve-mieu-ba-chua-xu-nui-sam-10296091.html> ; <https://daibieunhandan.vn/di-san-le-hoi-via-ba-chua-xu-nui-sam-duoc-unesco-ghi-danh-10353756.html>
- **`an_giang_l3` Cầu Hôn & Tháp Đồng Hồ Phú Quốc** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Biểu tượng du lịch biển đảo mới của Việt Nam tại đặc khu Phú Quốc.
  - Dữ kiện mới: Cầu Hôn khánh thành ngày 22/12/2023; hai nhánh cầu không chạm nhau mà cách nhau 30 cm.
  - Nguồn: <https://vnexpress.net/cau-hon-di-vao-hoat-dong-4692322.html>

### TP. Cần Thơ

Hợp nhất từ Cần Thơ, Sóc Trăng và Hậu Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.

- **`can_tho_l1` Nhà cổ Bình Thủy** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngôi nhà gỗ năm gian mặt tiền kiểu Pháp cổ của dòng họ Dương xây dựng từ năm 1870. Hàng rào sắt, cầu thang đôi và mái ngói âm dương tạo hình khối cân đối.
  - Giới thiệu mới: Ngôi nhà cổ mặt tiền kiểu Pháp của dòng họ Dương, xây dựng từ năm 1870. Hàng rào sắt, cầu thang đôi và mái ngói âm dương tạo hình khối cân đối.
  - Chưa chắc: Số gian của ngôi nhà ("năm gian").
  - Nguồn: <https://www.vietnamplus.vn/kham-pha-kien-truc-phap-co-trong-ngoi-nha-gan-150-tuoi-o-can-tho-post395704.vnp>
- **`can_tho_l2` Chùa Dơi (Chùa Mã Tộc)** — Sửa lỗi sai.
  - Giới thiệu cũ: Ngôi chùa Khmer cổ kính gần 500 năm tuổi với mái cong chạm trổ rồng rắn uy nghi giữa khuôn viên rợp bóng cây. Từng chi tiết chánh điện nổi bật sắc vàng son đặc trưng.
  - Giới thiệu mới: Ngôi chùa Khmer cổ kính hơn 450 năm tuổi với mái cong chạm trổ rồng rắn uy nghi giữa khuôn viên rợp bóng cây. Từng chi tiết chánh điện nổi bật sắc vàng son đặc trưng.
  - Dữ kiện cũ: Khởi dựng từ thế kỷ XVI, là điểm tựa văn hóa Khmer lâu đời vùng sông Hậu.
  - Dữ kiện mới: Hình thành từ năm 1569, là Di tích nghệ thuật cấp Quốc gia từ năm 1999 (Sóc Trăng cũ, nay thuộc Cần Thơ).
  - Sai: "Gần 500 năm tuổi": tính từ 1569 mới khoảng 457 năm.
  - Nguồn: <https://vnexpress.net/chua-doi-o-soc-trang-4059264.html>
- **`can_tho_l3` Chợ Nổi Cái Răng & Cầu Đi Bộ Ninh Kiều** — Sửa lỗi sai.
  - Giới thiệu cũ: Cụm thuyền ghe treo cây bẹo tấp nập bên cầu đi bộ chữ S rực sáng ánh sen trên bến Ninh Kiều. Kết hợp nét sinh hoạt chợ nổi trăm năm và kiến trúc đô thị Tây Đô.
  - Giới thiệu mới: Ghe thuyền treo cây bẹo rao hàng trên chợ nổi Cái Răng, cùng cầu đi bộ Ninh Kiều hình chữ S rực ánh đèn sen. Hai nơi cách xa nhau, được ghép chung trên một mô hình.
  - Dữ kiện cũ: Văn hóa Chợ Nổi Cái Răng là Di sản văn hóa phi vật thể Quốc gia.
  - Dữ kiện mới: Văn hóa Chợ nổi Cái Răng là Di sản văn hóa phi vật thể Quốc gia từ năm 2016.
  - Sai: Chợ nổi nằm "bên cầu đi bộ Ninh Kiều": hai nơi cách nhau nhiều cây số.
  - Chưa chắc: Khoảng cách từ bến Ninh Kiều đến chợ nổi (các nguồn ghi khác nhau).
  - Nguồn: <https://www.vietnamplus.vn/cho-noi-cai-rang-net-doc-dao-trong-van-hoa-song-nuoc-can-tho-post806275.vnp>

### Vĩnh Long

Hợp nhất từ Vĩnh Long, Bến Tre và Trà Vinh (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.

- **`vinh_long_l1` Lò Gạch Cổ Mang Thít** — Sửa lỗi sai.
  - Dữ kiện cũ: Làng nghề gốm đỏ Mang Thít có lịch sử hơn một thế kỷ bên dòng Tiền Giang - Cổ Chiên.
  - Dữ kiện mới: Làng nghề gạch gốm hơn trăm năm tuổi bên sông Cổ Chiên, thời cực thịnh có hơn 3.000 lò.
  - Sai: "Dòng Tiền Giang - Cổ Chiên": tên sông là Cổ Chiên, một nhánh của sông Tiền.
  - Nguồn: <https://vnexpress.net/lang-gach-gom-tram-nam-o-vinh-long-4805154.html>
- **`vinh_long_l2` Chùa Âng (Trà Vinh)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngôi chùa Khmer cổ hơn 1.000 năm tuổi cạnh Ao Bà Om với cổng tháp nhọn chạm khắc thần Kaynor và chánh điện mái chồng tầng.
  - Giới thiệu mới: Ngôi chùa Khmer cổ cạnh Ao Bà Om, tương truyền có từ năm 990, nổi bật với cổng tháp nhọn chạm khắc và chánh điện mái chồng tầng.
  - Dữ kiện cũ: Di tích lịch sử - văn hóa cấp Quốc gia lưu giữ văn hóa Phật giáo Nam tông lâu đời.
  - Dữ kiện mới: Chánh điện ngày nay được xây lại năm 1842; chùa lưu giữ văn hóa Phật giáo Nam tông Khmer lâu đời.
  - Chưa chắc: Tên hình chạm trên cổng ("thần Kaynor").
  - Nguồn: <https://www.vietnamplus.vn/tra-vinh-tham-ngoi-chua-co-nghin-nam-cua-nguoi-khmer-o-viet-nam-post1041883.vnp>
- **`vinh_long_l3` Cầu Mỹ Thuận** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Khánh thành năm 2000, là cây cầu dây văng đầu tiên của Việt Nam bắc qua sông Mê Kông.
  - Dữ kiện mới: Khánh thành ngày 21/5/2000, là cây cầu dây văng đầu tiên của Việt Nam.
  - Chưa chắc: Chiều dài cầu (1.535 m hay 1.560 m).
  - Nguồn: <https://mia.vn/cam-nang-du-lich/kham-pha-cau-my-thuan-cau-day-vang-dau-tien-tai-viet-nam-5309> ; <https://en.wikipedia.org/wiki/M%E1%BB%B9_Thu%E1%BA%ADn_Bridge>

### Đồng Tháp

Hợp nhất từ Đồng Tháp và Tiền Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Cửu Long.

- **`dong_thap_l1` Chùa Vĩnh Tràng** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Là ngôi chùa lớn và nổi tiếng nhất vùng Mỹ Tho - sông Tiền.
  - Dữ kiện mới: Khởi dựng đầu thế kỷ XIX, là Di tích cấp Quốc gia từ năm 1984 ở Mỹ Tho (Tiền Giang cũ, nay thuộc Đồng Tháp).
  - Chưa chắc: "Lớn nhất Mỹ Tho".
  - Nguồn: <https://www.vietnamplus.vn/kham-pha-chua-vinh-trang-tuyet-tac-kien-truc-giao-thoa-a-au-o-nam-bo-post1141699.vnp>
- **`dong_thap_l2` Nhà cổ Huỳnh Thủy Lê** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Xây dựng năm 1895 và được xếp hạng Di tích lịch sử - văn hóa Quốc gia.
  - Dữ kiện mới: Xây dựng năm 1895, là Di tích cấp Quốc gia từ năm 2009 ở Sa Đéc.
  - Nguồn: <https://nhandan.vn/ve-dep-kien-truc-nha-co-huynh-thuy-le-post812367.html>
- **`dong_thap_l3` Lăng Cụ Phó bảng Nguyễn Sinh Sắc** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Nơi an nghỉ của thân sinh Chủ tịch Hồ Chí Minh, khánh thành năm 1977.
  - Dữ kiện mới: Nơi an nghỉ của cụ Nguyễn Sinh Sắc, thân sinh Chủ tịch Hồ Chí Minh; là Di tích Quốc gia đặc biệt từ tháng 9/2025.
  - Chưa chắc: Năm khánh thành 1977.
  - Chưa chắc: Hình dáng "chín rồng ôm ấp" cánh sen.
  - Nguồn: <https://www.sggp.org.vn/mo-cu-pho-bang-nguyen-sinh-sac-duoc-xep-hang-di-tich-quoc-gia-dac-biet-post829000.html>

### Tây Ninh

Hợp nhất từ Tây Ninh và Long An (từ 01/7/2025). Thuộc vùng Đông Nam Bộ.

- **`tay_ninh_l1` Tháp cổ Bình Thạnh** — Sửa lỗi sai.
  - Giới thiệu cũ: Ngọn tháp gạch nung hơn 1.000 năm tuổi với khối vuông giật cấp và cửa giả vòm nhọn mang dấu ấn văn hóa Chămpa - Óc Eo hiếm hoi còn nguyên vẹn tại Nam Bộ.
  - Giới thiệu mới: Ngọn tháp gạch nung hơn 1.000 năm tuổi với khối vuông giật cấp và cửa giả, một trong số ít tháp cổ thuộc văn hóa Óc Eo còn lại ở Nam Bộ.
  - Sai: "Dấu ấn văn hóa Chămpa": nguồn xếp tháp vào văn hóa Óc Eo.
  - Nguồn: <https://www.vietnamplus.vn/thap-co-binh-thanh-chung-nhan-hon-nghin-nam-van-hoa-oc-eo-tren-dat-tay-ninh-post1139333.vnp>
- **`tay_ninh_l2` Tòa Thánh Tây Ninh** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Khởi công năm 1933 theo bản thiết kế kết hợp tam giáo đặc sắc của đạo Cao Đài.
  - Dữ kiện mới: Tòa thánh của đạo Cao Đài, dài gần 100 m, cột bê tông cốt tre; phần lớn được xây trong thập niên 1930–1940.
  - Chưa chắc: Năm khởi công (1931 hay 1933) và năm khánh thành 1955.
  - Nguồn: <https://vnexpress.net/qua-trinh-xay-toa-thanh-tay-ninh-gan-100-nam-truoc-4816661.html>
- **`tay_ninh_l3` Tượng Phật Bà Tây Bổ Đà Sơn (Núi Bà Đen)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Đạt kỷ lục Tượng Phật Bà bằng đồng cao nhất châu Á tọa lạc trên đỉnh núi.
  - Dữ kiện mới: Đúc từ hơn 170 tấn đồng đỏ, được ghi nhận là tượng Phật Bà bằng đồng cao nhất châu Á tọa lạc trên đỉnh núi.
  - Nguồn: <https://baovanhoa.vn/du-lich/it-ai-biet-viet-nam-so-huu-cong-trinh-bang-170-tan-dong-do-lap-ky-luc-chau-a-223694.html>

### Đồng Nai

Hợp nhất từ Đồng Nai và Bình Phước (từ 01/7/2025). Thuộc vùng Đông Nam Bộ.

- **`dong_nai_l1` Văn Miếu Trấn Biên** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Chúa Nguyễn Phúc Chu cho lập năm 1715 để tôn vinh truyền thống hiếu học phương Nam.
  - Dữ kiện mới: Chúa Nguyễn Phúc Chu cho lập năm 1715; bị quân Pháp phá năm 1861 và được khôi phục trong những năm 1998–2002.
  - Chưa chắc: Màu ngói và các chi tiết mặt bằng.
  - Nguồn: <https://en.wikipedia.org/wiki/Tr%E1%BA%A5n_Bi%C3%AAn_Temple_of_Literature>
- **`dong_nai_l2` Tượng đài Chiến thắng Đồng Xoài** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Ghi dấu Chiến dịch Đồng Xoài lịch sử năm 1965.
  - Dữ kiện mới: Ghi dấu chiến thắng Đồng Xoài tháng 6/1965 (Bình Phước cũ, nay thuộc Đồng Nai).
  - Nguồn: <https://www.qdnd.vn/xa-hoi/chinh-sach/am-vang-dong-xoai-647211>
- **`dong_nai_l3` Nhà Máy Thủy Điện Trị An** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Công trình hợp tác Việt - Xô khởi công năm 1984 và hòa lưới điện năm 1988.
  - Dữ kiện mới: Công trình hợp tác Việt - Xô khởi công năm 1984, bắt đầu phát điện năm 1988, công suất 400 MW.
  - Nguồn: <https://en.wikipedia.org/wiki/Tr%E1%BB%8B_An_Dam>

### TP. Hồ Chí Minh

Hợp nhất từ TP. Hồ Chí Minh, Bình Dương và Bà Rịa – Vũng Tàu (từ 01/7/2025). Thuộc vùng Đông Nam Bộ.

- **`tp_hcm_l1` Chợ Bến Thành** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngôi chợ biểu tượng hơn trăm năm với tháp đồng hồ cửa Nam ba mặt đồng hồ cùng mái vòm ngói đỏ đặc trưng giữa trung tâm Sài Gòn.
  - Giới thiệu mới: Ngôi chợ biểu tượng hơn trăm năm với tháp đồng hồ ở cửa Nam cùng mái ngói đỏ đặc trưng giữa trung tâm Sài Gòn.
  - Dữ kiện cũ: Khánh thành năm 1914, là hình ảnh quen thuộc bậc nhất của TP. Hồ Chí Minh.
  - Dữ kiện mới: Xây dựng trong những năm 1912–1914, là hình ảnh quen thuộc bậc nhất của TP. Hồ Chí Minh.
  - Chưa chắc: Số mặt đồng hồ ("ba mặt").
  - Nguồn: <https://plo.vn/cho-ben-thanh-mien-ky-uc-dac-biet-cua-do-thi-sai-gon-tphcm-post758369.html>
- **`tp_hcm_l2` Dinh Độc Lập** — Sửa lỗi sai.
  - Giới thiệu cũ: Công trình kiến trúc hiện đại với mặt đứng rèm hoa đá chữ Cát (吉), ban công tầng cao và khoảng sân cỏ rộng gắn với ngày thống nhất đất nước 30/4/1975.
  - Giới thiệu mới: Công trình kiến trúc hiện đại có mặt bằng hình chữ Cát (吉), rèm hoa đá cách điệu đốt trúc và khoảng sân cỏ rộng, gắn với ngày thống nhất đất nước 30/4/1975.
  - Dữ kiện cũ: Do kiến trúc sư Ngô Viết Thụ thiết kế, hoàn thành năm 1966.
  - Dữ kiện mới: Do kiến trúc sư Ngô Viết Thụ thiết kế, khởi công năm 1962 và khánh thành ngày 31/10/1966.
  - Sai: Rèm hoa đá "chữ Cát": chữ Cát là hình của mặt bằng, còn rèm đá là hình đốt trúc.
  - Nguồn: <https://dinhdoclap.gov.vn/en/?p=409>
- **`tp_hcm_l3` Tòa Tháp Landmark 81** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Tòa nhà cao nhất Việt Nam tạo hình bó tre truyền thống gồm 25 ống khối cao dần chạm đỉnh 461,2m bên bờ sông Sài Gòn.
  - Giới thiệu mới: Tòa nhà cao nhất Việt Nam, lấy cảm hứng từ bó tre truyền thống với các khối ống cao dần lên tới đỉnh hơn 461 m bên bờ sông Sài Gòn.
  - Chưa chắc: "25 ống khối".
  - Nguồn: <https://en.wikipedia.org/wiki/Landmark_81>

### Lâm Đồng

Hợp nhất từ Lâm Đồng, Đắk Nông và Bình Thuận (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.

- **`lam_dong_l1` Tháp Chăm Pô Sah Inư** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Một trong những cụm tháp Chăm cổ xưa nhất còn tồn tại tại duyên hải Nam Trung Bộ.
  - Dữ kiện mới: Xây khoảng cuối thế kỷ VIII – đầu thế kỷ IX, là một trong những cụm tháp Chăm cổ còn lại (Bình Thuận cũ, nay thuộc Lâm Đồng).
  - Nguồn: <https://mia.vn/cam-nang-du-lich/giai-thoai-thap-cham-poshanu-va-net-kien-truc-dac-sac-noi-day-12122> ; <https://baolamdong.vn/nhon-nhip-du-khach-den-thap-po-sah-inu-382108.html>
- **`lam_dong_l2` Ga Đà Lạt (Ga Xe Lửa Cổ)** — Sửa lỗi sai.
  - Giới thiệu cũ: Nhà ga cổ nhất Đông Dương nổi bật với ba chóp mái nhọn cách điệu ba đỉnh núi Langbiang cùng mặt đồng hồ cổ điển và đầu tàu hơi nước.
  - Giới thiệu mới: Nhà ga từng được khen là đẹp nhất Đông Dương, nổi bật với ba chóp mái nhọn gợi hình núi Langbiang cùng mặt đồng hồ cổ điển và đầu tàu hơi nước.
  - Dữ kiện cũ: Khởi công năm 1932, từng gắn với tuyến đường sắt răng cưa leo núi hiếm có trên thế giới.
  - Dữ kiện mới: Khởi công năm 1932, hoàn thành năm 1938; từng gắn với tuyến đường sắt răng cưa leo núi hiếm có trên thế giới.
  - Sai: "Nhà ga cổ nhất Đông Dương": nguồn chỉ nói "đẹp nhất"; nhiều ga xây trước năm 1932.
  - Nguồn: <https://nhandan.vn/doc-dao-kien-truc-ga-da-lat-post968689.html> ; <https://en.wikipedia.org/wiki/Da_Lat_station>
- **`lam_dong_l3` Quảng Trường Lâm Viên (Nụ Hoa Atisô)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Khánh thành năm 2016, trở thành biểu tượng kiến trúc trẻ trung của thành phố ngàn hoa.
  - Dữ kiện mới: Khối hoa dã quỳ cao 17 m, nụ atisô cao 15 m, là biểu tượng trẻ trung của Đà Lạt.
  - Chưa chắc: Năm khánh thành 2016 (nguồn là bài báo viết trước khi hoàn thành).
  - Nguồn: <https://tuoitre.vn/xay-quang-truong-lam-vien-da-lat-xong-du-111-ti-983047.htm>

### Đắk Lắk

Hợp nhất từ Đắk Lắk và Phú Yên (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.

- **`dak_lak_l1` Tháp Nhạn (Tuy Hòa)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngọn tháp Chăm cao 23,5m xây dựng cuối thế kỷ XI trên đỉnh núi Nhạn bên cầu Đà Rằng với mái chóp bốn tầng thu nhỏ dần.
  - Giới thiệu mới: Ngọn tháp Chăm cao hơn 23 m trên núi Nhạn, gần cầu Đà Rằng, với mái nhiều tầng thu nhỏ dần.
  - Chưa chắc: Thế kỷ xây tháp (XI hay XII).
  - Chưa chắc: Số tầng mái.
  - Nguồn: <https://plo.vn/can-canh-di-tich-quoc-gia-dac-biet-thap-nhan-o-dak-lak-post890809.html>
- **`dak_lak_l2` Tháp Nghinh Phong** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Hai cụm cột đá bazan xếp lớp lấy cảm hứng từ Gành Đá Đĩa và truyền thuyết Trăm trứng nở trăm con tạo khe gió đón bình minh.
  - Giới thiệu mới: Hai cột đá cao 35 m và 30 m tượng trưng cho Lạc Long Quân và Âu Cơ, lấy cảm hứng từ Gành Đá Đĩa và tạo khe gió đón bình minh.
  - Nguồn: <https://nhandan.vn/quang-truong-thap-nghinh-phong-phu-yen-dat-giai-canh-quan-do-thi-chau-a-nam-2023-post783184.html>
- **`dak_lak_l3` Bảo Tàng Thế Giới Cà Phê** — Sửa lỗi sai.
  - Giới thiệu cũ: Cụm năm khối mái vòm uốn lượn lấy cảm hứng từ hình dáng Nhà Dài truyền thống Tây Nguyên tại thủ phủ cà phê Buôn Ma Thuột.
  - Giới thiệu mới: Cụm khối mái cong lấy cảm hứng từ Nhà Dài truyền thống Tây Nguyên tại thủ phủ cà phê Buôn Ma Thuột.
  - Dữ kiện cũ: Lưu giữ hàng chục nghìn hiện vật về lịch sử văn hóa cà phê nhân loại.
  - Dữ kiện mới: Mở cửa năm 2018, lưu giữ hơn 11.000 hiện vật về lịch sử và văn hóa cà phê.
  - Sai: "Hàng chục nghìn hiện vật": nguồn ghi hơn 11.000.
  - Chưa chắc: Số khối nhà ("năm khối").
  - Nguồn: <https://en.wikipedia.org/wiki/The_World_Coffee_Museum>

### Gia Lai

Hợp nhất từ Gia Lai và Bình Định (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.

- **`gia_lai_l1` Tháp Đôi Quy Nhơn** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Cặp hai ngọn tháp Chăm đứng song hành xây dựng từ cuối thế kỷ XII với thân vuông bo góc mềm và bộ mái cong nhiều tầng độc đáo.
  - Giới thiệu mới: Hai ngọn tháp Chăm đứng song hành, xây khoảng cuối thế kỷ XII – đầu thế kỷ XIII, tháp lớn cao 20 m, bộ mái cong độc đáo.
  - Dữ kiện cũ: Mang phong cách chuyển tiếp Chămpa - Khmer hiếm có tại Quy Nhơn.
  - Dữ kiện mới: Mang dấu ấn nghệ thuật Khmer trong kiến trúc Chămpa, hiếm có ở Quy Nhơn (Bình Định cũ, nay thuộc Gia Lai).
  - Nguồn: <https://www.vietnamplus.vn/can-canh-net-kien-truc-co-kinh-cua-thap-doi-champa-giua-long-thanh-pho-quy-nhon-post936098.vnp>
- **`gia_lai_l2` Bảo Tàng & Tượng Đài Hoàng Đế Quang Trung** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Tượng đồng Hoàng đế Quang Trung uy nghi trên đỉnh đài đá cùng điện thờ Tam kiệt Tây Sơn lưu dấu hào khí khởi nghĩa thế kỷ XVIII.
  - Giới thiệu mới: Tượng Hoàng đế Quang Trung uy nghi trên bệ cao cùng điện thờ Tây Sơn Tam Kiệt, lưu dấu hào khí khởi nghĩa thế kỷ XVIII.
  - Dữ kiện cũ: Đặt ngay trên quê hương phong trào Tây Sơn tại vùng đất võ Bình Định - Gia Lai.
  - Dữ kiện mới: Trong khu di tích còn cây me hơn 300 tuổi và giếng nước cổ của nhà Tây Sơn; Đền thờ Tây Sơn Tam Kiệt là Di tích Quốc gia đặc biệt từ năm 2014.
  - Chưa chắc: Chất liệu tượng Quang Trung ("tượng đồng").
  - Nguồn: <https://baovanhoa.vn/di-san/ve-bao-tang-quang-trung-tham-cay-me-gieng-co-cua-nha-tay-son-13686.html> ; <https://mia.vn/cam-nang-du-lich/bao-tang-quang-trung-quy-nhon-14148>
- **`gia_lai_l3` Nhà Rông Tây Nguyên & Quảng Trường Đại Đoàn Kết** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Mái nhà Rông truyền thống cao vút hình lưỡi rìu vươn lên trời xanh bên cụm tượng đài và núi đá chữ Quốc tạo hình bản sắc Tây Nguyên.
  - Giới thiệu mới: Mái nhà Rông truyền thống cao vút hình lưỡi rìu bên Quảng trường Đại Đoàn Kết ở Pleiku, nơi đặt tượng Bác Hồ với các dân tộc Tây Nguyên và phù điêu đá.
  - Dữ kiện cũ: Không gian bảo tồn văn hóa Cồng chiêng Tây Nguyên — Di sản UNESCO.
  - Dữ kiện mới: Không gian văn hóa cồng chiêng Tây Nguyên được UNESCO vinh danh năm 2005; tượng Bác Hồ ở quảng trường bằng đồng, cao 10,8 m.
  - Chưa chắc: "Núi đá chữ Quốc": nguồn chỉ nói bức phù điêu đá.
  - Nguồn: <https://nhandan.vn/noi-the-hien-tinh-than-dai-doan-ket-cac-dan-toc-tay-nguyen-post743363.html> ; <https://en.wikipedia.org/wiki/Space_of_gong_culture>

### Phú Thọ

Hợp nhất từ Phú Thọ, Vĩnh Phúc và Hòa Bình (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.

- **`phu_tho_l1` Tháp Bình Sơn** — Sửa lỗi sai.
  - Phân loại cũ: Bảo tháp gạch cổ thời Trần
  - Phân loại mới: Tháp gạch cổ thời Lý – Trần
  - Giới thiệu cũ: Ngọn bảo tháp đất nung 11 tầng cao 16,5m còn nguyên vẹn từ thời Lý–Trần với toàn bộ bề mặt ốp gạch hoa văn rồng và lá đề.
  - Giới thiệu mới: Ngọn tháp đất nung cao 16,5 m từ thời Lý – Trần, nay còn 11 tầng và một tầng bệ, bề mặt ốp gạch trang trí hoa văn. Phần chóp tháp đã mất.
  - Dữ kiện cũ: Di tích Quốc gia đặc biệt hơn 700 năm tuổi với 13.200 viên gạch nung lắp ghép không vữa.
  - Dữ kiện mới: Di tích Quốc gia đặc biệt, xây bằng khoảng 13.200 viên gạch nung (Vĩnh Phúc cũ, nay thuộc Phú Thọ).
  - Sai: "Còn nguyên vẹn": phần chóp đã vỡ, tháp đã mất một số tầng.
  - Chưa chắc: Cách ghép gạch "không vữa" (nguồn ghi khác nhau: mộng chốt, đổ chì).
  - Chưa chắc: Số tầng ban đầu.
  - Nguồn: <https://baovanhoa.vn/van-hoa/phat-huy-gia-tri-di-tich-quoc-gia-dac-biet-thap-binh-son-gan-voi-phat-trien-du-lich-98547.html> ; <https://mia.vn/cam-nang-du-lich/thap-binh-son-vinh-phuc-20798>
- **`phu_tho_l2` Đập Thủy Điện Hòa Bình & Tượng Đài Bác Hồ** — Sửa lỗi sai.
  - Giới thiệu cũ: Con đập đá đổ đồ sộ kết hợp hệ thống đập tràn bê tông chắn ngang dòng sông Đà cùng Tượng đài Bác Hồ bằng đá sáng cao 18 m chỉ tay xuống dòng sông trên đồi Ông Tượng.
  - Giới thiệu mới: Con đập đá đổ đồ sộ kết hợp hệ thống đập tràn bê tông chắn ngang sông Đà, cùng Tượng đài Bác Hồ bằng bê tông granite cao 18 m chỉ tay xuống dòng sông trên đồi Ông Tượng.
  - Dữ kiện cũ: Khởi công năm 1979, từng là nhà máy thủy điện lớn nhất Đông Nam Á suốt nhiều thập kỷ.
  - Dữ kiện mới: Khởi công năm 1979, hoàn thành năm 1994, công suất 1.920 MW; là nhà máy thủy điện lớn nhất Việt Nam cho tới khi có thủy điện Sơn La năm 2012.
  - Sai: Tượng "bằng đá": nguồn ghi bê tông granite cường độ cao.
  - Sai: "Lớn nhất suốt nhiều thập kỷ": 1994–2012 là 18 năm.
  - Nguồn: <https://en.baohoabinh.com.vn/17/661/Uncle-Ho-m111nument-architectural-landmark-111n-Hoa-Binh-hydro112ower-plant.htm> ; <https://en.wikipedia.org/wiki/H%C3%B2a_B%C3%ACnh_Dam>
- **`phu_tho_l3` Đền Hùng (Cổng Đền & Đền Thượng)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Cổng đền hai tầng tám mái cổ kính dưới chân núi Nghĩa Lĩnh dẫn qua hàng trăm bậc đá lên Đền Thượng linh thiêng.
  - Giới thiệu mới: Cổng đền hai tầng cổ kính dưới chân núi Nghĩa Lĩnh dẫn qua hàng trăm bậc đá lên Đền Thượng linh thiêng ở vị trí cao nhất.
  - Dữ kiện cũ: Tín ngưỡng thờ cúng Hùng Vương ở Phú Thọ là Di sản văn hóa phi vật thể đại diện của nhân loại.
  - Dữ kiện mới: Tín ngưỡng thờ cúng Hùng Vương ở Phú Thọ được UNESCO ghi danh Di sản văn hóa phi vật thể đại diện của nhân loại năm 2012.
  - Chưa chắc: Tổng số bậc đá.
  - Chưa chắc: "Tám mái" của cổng đền.
  - Nguồn: <https://vnexpress.net/cam-nang-du-lich-den-hung-4595429.html> ; <https://ich.unesco.org/en/RL/00735>

### Sơn La

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.

- **`son_la_l1` Cầu Pá Uôn** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Đạt kỷ lục Việt Nam là cây cầu có trụ cầu cao nhất cả nước.
  - Dữ kiện mới: Được xác lập kỷ lục cầu có trụ cao nhất Việt Nam năm 2015.
  - Chưa chắc: Chiều cao trụ chính xác (gần 100 m).
  - Nguồn: <https://en.wikipedia.org/wiki/Pa_Uon_Bridge>
- **`son_la_l2` Di Tích Sơn La & Cây Đào Tô Hiệu** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Di tích Quốc gia đặc biệt nơi rèn luyện nhiều nhà lãnh đạo cách mạng tiền bối.
  - Dữ kiện mới: Nơi thực dân Pháp lập ra năm 1908 để giam giữ tù chính trị; nay là Di tích Quốc gia đặc biệt.
  - Nguồn: <https://nhandan.vn/di-tich-nha-tu-son-la-post767250.html> ; <https://nhandan.vn/ocop/bieu-tuong-sang-ngoi-ve-y-chi-cach-mang-post903309.html> ; <https://vietnamnet.vn/en/son-la-prison-a-special-national-relic-527708.html>
- **`son_la_l3` Nhà Máy Thủy Điện Sơn La** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Hệ thống đập trọng lực bê tông đầm lăn đồ sộ với 12 cửa xả đáy cùng 6 khoang xả mặt tạo hình bậc thang hùng vĩ trên thượng nguồn sông Đà.
  - Giới thiệu mới: Đập trọng lực bê tông đầm lăn cao 138 m với 12 khoang xả sâu và 6 khoang xả mặt tạo hình bậc thang hùng vĩ trên sông Đà.
  - Nguồn: <https://vietnamnet.vn/nhung-ky-luc-o-thuy-dien-son-la-102008.html> ; <https://en.wikipedia.org/wiki/S%C6%A1n_La_Dam>

### Điện Biên

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.

- **`dien_bien_l1` Cầu Mường Thanh** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Cây cầu giàn thép bắc qua sông Nậm Rốm nơi bộ đội ta xung phong vào trung tâm tập đoàn cứ điểm chiều 7/5/1954.
  - Giới thiệu mới: Cây cầu sắt bắc qua sông Nậm Rốm, nơi bộ đội ta xung phong vào trung tâm tập đoàn cứ điểm chiều 7/5/1954.
  - Dữ kiện cũ: Cầu dã chiến bằng thép vẫn được bảo tồn nguyên vẹn giữa lòng thành phố Điện Biên Phủ.
  - Dữ kiện mới: Cầu lắp ghép dài 40 m, rộng 5 m, do quân Pháp xây năm 1953, nay vẫn được bảo tồn ở Điện Biên Phủ.
  - Nguồn: <https://special.nhandan.vn/Muong-Thanh-cay-cau-lich-su/index.html>
- **`dien_bien_l2` Hầm Chỉ Huy Đờ Cát** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Căn hầm bán âm mái vòm thép lợp bao cát và ván gỗ từng là sở chỉ huy tập đoàn cứ điểm Điện Biên Phủ năm 1954.
  - Giới thiệu mới: Căn hầm bán âm dài 20 m, rộng 8 m, chia bốn gian, từng là sở chỉ huy tập đoàn cứ điểm Điện Biên Phủ năm 1954.
  - Dữ kiện cũ: Nơi lá cờ Quyết chiến Quyết thắng tung bay chiều ngày 7/5/1954.
  - Dữ kiện mới: 17 giờ 30 phút ngày 7/5/1954, tướng Đờ Cát (De Castries) bị bắt sống tại đây.
  - Chưa chắc: Kết cấu mái hầm ("vòm thép, bao cát, ván gỗ").
  - Nguồn: <https://www.vietnamplus.vn/can-canh-di-tich-ham-de-castries-dau-an-ghi-lai-chien-thang-lich-su-hao-hung-post942530.vnp>
- **`dien_bien_l3` Tượng Đài Chiến Thắng Điện Biên Phủ (Đồi D1)** — Sửa lỗi sai.
  - Dữ kiện cũ: Cao 16,6m bằng đồng nặng hơn 220 tấn, khánh thành dịp kỷ niệm 50 năm Chiến thắng Điện Biên Phủ.
  - Dữ kiện mới: Cả bệ cao 16,2 m, đúc bằng khoảng 220 tấn đồng, khánh thành ngày 30/4/2004 nhân 50 năm Chiến thắng Điện Biên Phủ.
  - Sai: "Cao 16,6 m": 12,6 + 3,6 = 16,2 m.
  - Nguồn: <https://nhandan.vn/post-800818.html> ; <https://vietnam.vnanet.vn/english/dien-bien-phu-victory-monument/17837.html>

### Lai Châu

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.

- **`lai_chau_l1` Đền Vua Lê Thái Tổ (Nậm Nhùn)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngôi đền cổ kính với mái đao cong hai tầng bảo vệ tấm bia đá khắc bài thơ chữ Hán của vua Lê Lợi trên vách đá sông Đà năm 1431.
  - Giới thiệu mới: Ngôi đền cổ kính bảo vệ tấm bia khắc bài thơ chữ Hán của vua Lê Lợi năm 1431, vốn nằm trên vách đá bên sông Đà.
  - Dữ kiện cũ: Bia cổ Lê Lợi là Bảo vật Quốc gia khẳng định chủ quyền vùng biên viễn Tây Bắc.
  - Dữ kiện mới: Bia Lê Lợi là Bảo vật Quốc gia từ năm 2016; năm 2012 bia được dời khoảng 500 m để tránh ngập lòng hồ thủy điện.
  - Nguồn: <https://vietnamnews.vn/life-style/423963/two-stelae-named-national-treasures.html> ; <https://baophapluat.vn/chiem-bai-bao-vat-quoc-gia-o-den-tho-le-loi-lai-chau-post352888.html>
- **`lai_chau_l2` Cầu Kính Rồng Mây (Đèo Ô Quy Hồ)** — Giữ nguyên.
  - Chưa chắc: Tình trạng mở cửa: có thông báo tạm dừng dự kiến từ 1/10/2026.
  - Nguồn: <https://nguoiquansat.vn/cau-kinh-cao-nhat-viet-nam-sap-tam-dung-hoat-dong-316550.html>
- **`lai_chau_l3` Tượng Đài Bác Hồ Với Đồng Bào Lai Châu** — Giữ nguyên.
  - Nguồn: <https://tuoitre.vn/lai-chau-dat-nhieu-thanh-tuu-sau-70-nam-hoc-tap-va-lam-theo-thu-bac-ho-20231212195507458.htm>

### Lào Cai

Hợp nhất từ Lào Cai và Yên Bái (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.

- **`lao_cai_l1` Nhà Thờ Đá Sa Pa** — Làm rõ, bổ sung.
  - Phân loại cũ: Kiến trúc đá Gothic cổ điển
  - Phân loại mới: Kiến trúc đá Gothic – La Mã
  - Giới thiệu cũ: Ngôi thánh đường xây hoàn toàn bằng đá đẽo ghép vôi cát từ năm 1926 với tháp chuông nhọn vươn cao giữa phố núi sương mù.
  - Giới thiệu mới: Ngôi thánh đường xây bằng đá đẽo từ thời Pháp thuộc, tháp chuông vươn cao giữa phố núi sương mù.
  - Dữ kiện cũ: Một trong những công trình kiến trúc đá nguyên vẹn nhất tại vùng cao Tây Bắc.
  - Dữ kiện mới: Công trình kiến trúc đá tiêu biểu của Sa Pa, mang phong cách Gothic – La Mã.
  - Chưa chắc: Năm xây: các nguồn ghi 1895, 1925–1935 hoặc 1926.
  - Chưa chắc: Chiều cao tháp chuông và khối lượng quả chuông.
  - Nguồn: <https://baolaocai.vn/nha-tho-da-co-diem-du-lich-hap-dan-cua-sa-pa-post350972.html>
- **`lao_cai_l2` Ga Cáp Treo Fansipan** — Sửa lỗi sai.
  - Phân loại cũ: Kiến trúc ga đường sắt leo núi
  - Phân loại mới: Kiến trúc ga cáp treo
  - Dữ kiện cũ: Tuyến cáp treo đạt hai kỷ lục Guinness thế giới khi khai trương năm 2016.
  - Dữ kiện mới: Khánh thành ngày 2/2/2016 với hai kỷ lục Guinness: cáp treo ba dây dài nhất (6.292,5 m) và có độ chênh hai ga lớn nhất (1.410 m) thế giới.
  - Sai: Phân loại "ga đường sắt leo núi": đây là ga cáp treo.
  - Nguồn: <https://vnexpress.net/fansipan-khanh-thanh-tuyen-cap-treo-3-day-dai-nhat-the-gioi-3351824.html>
- **`lao_cai_l3` Chóp Đỉnh Fansipan 3.143m & Đại Tượng Phật** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Điểm cao nhất Việt Nam và ba nước Đông Dương ở độ cao 3.143m.
  - Dữ kiện mới: Điểm cao nhất Việt Nam và ba nước Đông Dương; con số quen thuộc là 3.143 m, đo lại năm 2019 là 3.147,3 m.
  - Chưa chắc: Hỏi "Fansipan cao bao nhiêu mét": sách ghi 3.143 m, số đo mới 3.147,3 m, nên tránh dùng làm câu hỏi.
  - Nguồn: <https://baolaocai.vn/do-cao-chinh-xac-cua-dinh-fansipan-la-31473-met-post665611.html>

### Tuyên Quang

Hợp nhất từ Tuyên Quang và Hà Giang (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.

- **`tuyen_quang_l1` Thành Nhà Mạc Tuyên Quang** — Sửa lỗi sai.
  - Giới thiệu cũ: Tường thành đá ong hình vuông xây dựng cuối thế kỷ XVI bên dòng sông Lô với các cổng vòm gạch cổ rêu phong.
  - Giới thiệu mới: Tường thành xây bằng gạch, hình vuông, mỗi cạnh dài 275 m bên dòng sông Lô với các cổng vòm cổ rêu phong.
  - Dữ kiện cũ: Công trình quân sự quan trọng trấn giữ vùng thượng du sông Lô thế kỷ XVI.
  - Dữ kiện mới: Tường cao 3–3,5 m; gắn với nhà Mạc thế kỷ XVI, từng trấn giữ vùng thượng du sông Lô.
  - Sai: "Tường thành đá ong": nguồn ghi xây bằng gạch.
  - Chưa chắc: Năm xây chính xác.
  - Nguồn: <https://baophapluat.vn/phen-dau-thep-co-ben-dong-song-lo-chi-con-trong-hoai-niem-post207935.html>
- **`tuyen_quang_l2` Dinh Thự Vua Mèo (Họ Vương)** — Sửa lỗi sai.
  - Giới thiệu cũ: Quần thể dinh thự ba tầng bằng đá xanh, gỗ quý và ngói âm dương tựa lưng vào đồi thông hình mai rùa ở Đồng Văn.
  - Giới thiệu mới: Quần thể dinh thự hai tầng bằng đá xanh, gỗ quý và ngói âm dương giữa thung lũng Sà Phìn ở Đồng Văn.
  - Dữ kiện cũ: Khởi công đầu thế kỷ XX tại thung lũng Sà Phìn, Di tích kiến trúc nghệ thuật Quốc gia.
  - Dữ kiện mới: Khởi công đầu thế kỷ XX, xây trong khoảng 8 năm (Hà Giang cũ, nay thuộc Tuyên Quang).
  - Sai: "Ba tầng": nguồn ghi hai tầng.
  - Nguồn: <https://vov.vn/nha-dep/dinh-thu-ho-vuong-huyen-thoai-vung-cao-nguyen-da-dong-van-804118.vov>
- **`tuyen_quang_l3` Đình Tân Trào & Lán Nà Nưa** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Di tích lịch sử Quốc gia đặc biệt — cái nôi của Tổng khởi nghĩa Cách mạng Tháng Tám.
  - Dữ kiện mới: Ngày 16 và 17/8/1945, Quốc dân Đại hội họp tại đình Tân Trào, ngay trước Tổng khởi nghĩa.
  - Nguồn: <https://nhandan.vn/ve-noi-dien-ra-quoc-dan-dai-hoi-tan-trao-post762305.html>

### Cao Bằng

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.

- **`cao_bang_l1` Chùa Phật Tích Trúc Lâm Bản Giốc** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Ngôi chùa đầu tiên được xây dựng nơi vùng biên cương Đông Bắc Cao Bằng.
  - Dữ kiện mới: Khởi công tháng 6/2013 trên núi Phia Nhằm, bên thác Bản Giốc.
  - Chưa chắc: Danh hiệu "ngôi chùa đầu tiên nơi biên cương phía Bắc" (báo viết theo lời giới thiệu).
  - Nguồn: <https://vnexpress.net/ngoi-chua-ben-thac-ban-gioc-3118057.html>
- **`cao_bang_l2` Thác Bản Giốc 3 Tầng** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Thác nước tự nhiên lớn thứ tư thế giới trong các thác nằm trên đường biên giới quốc gia.
  - Dữ kiện mới: Thác nằm trên biên giới Việt Nam – Trung Quốc, lớn thứ tư thế giới trong các thác nằm trên đường biên giới quốc gia.
  - Nguồn: <https://en.wikipedia.org/wiki/Ban_Gioc%E2%80%93Detian_Falls>
- **`cao_bang_l3` Khu Di Tích Pác Bó (Hang Cốc Bó)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Nơi Chủ tịch Hồ Chí Minh đặt chân về Tổ quốc sau 30 năm tìm đường cứu nước (28/1/1941).
  - Dữ kiện mới: Ngày 28/1/1941, Bác Hồ về nước qua mốc 108 sau 30 năm đi tìm đường cứu nước, rồi ở và làm việc tại Pác Bó.
  - Nguồn: <https://nhandan.vn/85-nam-ngay-bac-ho-tro-ve-to-quoc-mo-ra-thoi-ky-moi-cua-cach-mang-viet-nam-post939544.html>

### Thái Nguyên

Hợp nhất từ Thái Nguyên và Bắc Kạn (từ 01/7/2025). Thuộc vùng Trung du và miền núi phía Bắc.

- **`thai_nguyen_l1` Bảo Tàng Văn Hóa Các Dân Tộc Việt Nam** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Bảo tàng cấp Quốc gia đặt tại trung tâm Thủ đô Gió ngàn Thái Nguyên.
  - Dữ kiện mới: Bảo tàng cấp quốc gia, thành lập năm 1960, đặt tại trung tâm Thái Nguyên.
  - Nguồn: <https://baovanhoa.vn/van-hoa/ky-niem-65-nam-ngay-thanh-lap-bao-tang-van-hoa-cac-dan-toc-viet-nam-189907.html>
- **`thai_nguyen_l2` Khu Di Tích ATK Định Hóa** — Sửa lỗi sai.
  - Giới thiệu cũ: Nhà tưởng niệm Chủ tịch Hồ Chí Minh trên đỉnh đèo De thiết kế theo dáng chùa cổ cùng khu lán Tỉn Keo giữa rừng vầu.
  - Giới thiệu mới: Nhà tưởng niệm Chủ tịch Hồ Chí Minh trên đèo De cùng khu lán Tỉn Keo giữa rừng vầu, nơi Trung ương ở và làm việc trong kháng chiến chống Pháp.
  - Dữ kiện cũ: An toàn khu Trung ương trong suốt 9 năm kháng chiến chống thực dân Pháp.
  - Dữ kiện mới: Ngày 6/12/1953, tại Tỉn Keo, Bộ Chính trị quyết định mở Chiến dịch Điện Biên Phủ.
  - Sai: "Suốt 9 năm kháng chiến": Bác về Định Hóa từ tháng 5/1947.
  - Chưa chắc: Nhà tưởng niệm "theo dáng chùa cổ".
  - Nguồn: <https://nhandan.vn/ky-niem-75-nam-ngay-bac-ho-ve-atk-dinh-hoa-post698066.html>
- **`thai_nguyen_l3` Đảo Bà Góa & Hồ Ba Bể** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Một trong 20 hồ nước ngọt đặc biệt của thế giới cần được bảo vệ, thuộc Vườn Quốc gia Ba Bể.
  - Dữ kiện mới: Hồ rộng khoảng 450 ha ở độ cao gần 150 m; Vườn quốc gia Ba Bể là khu Ramsar (đất ngập nước quan trọng quốc tế) từ năm 2011 (Bắc Kạn cũ, nay thuộc Thái Nguyên).
  - Chưa chắc: "Một trong 20 hồ nước ngọt đặc biệt của thế giới": chỉ thấy nhắc lại trên báo, chưa thấy nguồn gốc.
  - Nguồn: <https://nhandan.vn/ho-ba-be-thien-duong-xanh-tren-nui-post960391.html> ; <https://daibieunhandan.vn/vuon-quoc-gia-ba-be-khu-ramsar-thu-3-cua-viet-nam-10096313.html>

### Lạng Sơn

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Trung du và miền núi phía Bắc.

- **`lang_son_l1` Đền & Cầu Kỳ Cùng** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Sông Kỳ Cùng là dòng sông hiếm hoi ở Việt Nam chảy theo hướng ngược từ Đông Nam lên Tây Bắc.
  - Dữ kiện mới: Sông Kỳ Cùng chảy ngược theo hướng Đông Nam – Tây Bắc rồi sang Trung Quốc, nhập với sông Bằng Giang.
  - Nguồn: <https://vnexpress.net/song-ky-cung-chay-nguoc-thuoc-tinh-nao-3619808-p2.html>
- **`lang_son_l2` Thành Nhà Mạc & Nàng Tô Thị** — Sửa lỗi sai.
  - Giới thiệu cũ: Hai đoạn tường thành đá nối sườn núi Phai Vệ và dãy núi đá vôi có khối tượng đá Nàng Tô Thị bồng con chờ chồng.
  - Giới thiệu mới: Hai đoạn tường thành đá nối các ngọn núi đá vôi gần núi Tô Thị, nơi có khối đá Nàng Tô Thị bồng con chờ chồng.
  - Dữ kiện cũ: Xây dựng cuối thế kỷ XVI bằng đá khối ghép mạch dọc thung lũng Lạng Sơn.
  - Dữ kiện mới: Thành xây khoảng cuối thế kỷ XVI, nay còn khoảng 300 m tường đá hộc cao chừng 4 m.
  - Sai: "Nối sườn núi Phai Vệ": thành nằm giữa núi Tô Thị, Lô Cốt, Mạc Kính Cung.
  - Nguồn: <https://vnexpress.net/dau-tich-thanh-nha-mac-tai-lang-son-3293194.html>
- **`lang_son_l3` Cửa Khẩu Quốc Tế Hữu Nghị (Cổng Quốc Môn)** — Giữ nguyên.
  - Nguồn: <https://mia.vn/cam-nang-du-lich/cua-khau-huu-nghi-lang-son-21441>

### Bắc Ninh

Hợp nhất từ Bắc Ninh và Bắc Giang (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.

- **`bac_ninh_l1` Chùa Vĩnh Nghiêm** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngôi đại danh lam cổ tự thế kỷ XI gồm cổng tam quan, tòa tiền đường, gác chuông hai tầng tám mái lưu giữ kho mộc bản quý giá.
  - Giới thiệu mới: Ngôi chùa cổ gồm cổng tam quan, tòa tiền đường, gác chuông hai tầng tám mái, lưu giữ kho mộc bản quý giá của Phật giáo Trúc Lâm.
  - Dữ kiện cũ: Kho mộc bản chùa Vĩnh Nghiêm được UNESCO công nhận Di sản Tư liệu khu vực châu Á - Thái Bình Dương.
  - Dữ kiện mới: Kho hơn 3.000 mộc bản được UNESCO ghi danh Di sản tư liệu khu vực châu Á – Thái Bình Dương năm 2012; năm 2025 chùa thuộc quần thể Di sản Thế giới Yên Tử – Vĩnh Nghiêm – Côn Sơn, Kiếp Bạc.
  - Chưa chắc: Chùa có từ "thế kỷ XI".
  - Nguồn: <https://www.vietnamplus.vn/moc-ban-chua-vinh-nghiem-luu-giu-lan-toa-tinh-hoa-tu-tuong-phat-giao-truc-lam-post1153943.vnp> ; <https://nhandan.vn/ocop/unesco-ghi-danh-quan-the-di-tich-va-danh-thang-yen-tu-vinh-nghiem-con-son-kiep-bac-vao-danh-muc-di-san-the-gioi-post893341.html>
- **`bac_ninh_l2` Tháp Hòa Phong (Chùa Dâu)** — Làm rõ, bổ sung.
  - Phân loại cũ: Ngọn tháp gạch cổ nhất vùng Kinh Bắc
  - Phân loại mới: Ngọn tháp gạch cổ xứ Kinh Bắc
  - Dữ kiện cũ: Chùa Dâu có lịch sử từ thế kỷ II–III, gắn liền với hệ thống Tứ Pháp Kinh Bắc.
  - Dữ kiện mới: Tháp vốn có chín tầng, nay còn ba tầng, cao khoảng 17 m; chùa Dâu gắn liền với hệ thống Tứ Pháp.
  - Chưa chắc: Chùa Dâu có từ thế kỷ II–III.
  - Chưa chắc: Tháp "cổ nhất vùng Kinh Bắc": tháp được xây lại thế kỷ XVIII.
  - Nguồn: <https://kienthuc.net.vn/kho-tri-thuc/ba-toa-bao-thap-co-xua-cuc-noi-tieng-cua-manh-dat-bac-ninh-1743372.html> ; <https://en.wikipedia.org/wiki/D%C3%A2u_Temple>
- **`bac_ninh_l3` Đền Đô & Thủy Đình Quan Họ** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Di tích Quốc gia đặc biệt gắn với Chiếu dời đô năm 1010 của vua Lý Thái Tổ.
  - Dữ kiện mới: Khu lăng mộ và đền thờ các vị vua triều Lý là Di tích Quốc gia đặc biệt từ năm 2014; Lý Công Uẩn là vị vua đầu tiên của triều Lý.
  - Nguồn: <https://mia.vn/cam-nang-du-lich/kham-pha-den-do-bac-ninh-15038> ; <https://nhandan.vn/le-hoi-den-do-huong-ve-nguon-coi-post693318.html>

### Hà Nội

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Đồng bằng sông Hồng.

- **`ha_noi_l1` Chùa Một Cột** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngôi chùa bằng gỗ dựng trên một cột trụ đá vươn lên giữa hồ Linh Chiểu tựa đóa hoa sen nở từ năm 1049 thời Lý Thái Tông.
  - Giới thiệu mới: Ngôi chùa bằng gỗ dựng trên một cột đá vươn lên giữa hồ tựa đóa sen nở, khởi dựng năm 1049 thời vua Lý Thái Tông.
  - Dữ kiện cũ: Biểu tượng kiến trúc độc đáo với kết cấu hệ xà gỗ chồng khung đỡ toàn bộ đài sen trên một cột trụ đá.
  - Dữ kiện mới: Năm 1954 chùa bị quân Pháp phá trước khi rút khỏi Hà Nội, sau đó được dựng lại; cột đá đường kính 1,2 m.
  - Chưa chắc: Năm dựng lại (1955).
  - Nguồn: <https://nhandan.vn/toa-sen-mot-cot-post498677.html> ; <https://www.vietnamplus.vn/chua-mot-cot-bieu-tuong-cua-thu-do-ha-noi/17108.vnp>
- **`ha_noi_l2` Khuê Văn Các (Văn Miếu – Quốc Tử Giám)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Xây dựng năm 1805 trong Văn Miếu Quốc Tử Giám — trường đại học đầu tiên của Việt Nam.
  - Dữ kiện mới: Xây năm 1805 thời Nguyễn; từ năm 1997 là biểu tượng chính thức của Hà Nội.
  - Nguồn: <https://www.vietnamplus.vn/khue-van-cac-hon-cot-van-hien-cua-thu-do-nghin-nam-tuoi-post1145743.vnp>
- **`ha_noi_l3` Tháp Rùa & Cầu Thê Húc (Hồ Hoàn Kiếm)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Quần thể di tích trung tâm gắn với truyền thuyết vua Lê Thái Tổ trả gươm thần.
  - Dữ kiện mới: Tháp Rùa ba tầng xây năm 1886; hồ gắn với truyền thuyết vua Lê Thái Tổ trả gươm thần.
  - Nguồn: <https://mia.vn/cam-nang-du-lich/ve-tham-thap-rua-bieu-tuong-du-lich-tam-linh-giua-long-ha-noi-2911>

### Hưng Yên

Hợp nhất từ Hưng Yên và Thái Bình (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.

- **`hung_yen_l1` Văn Miếu Xích Đằng** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Khởi dựng từ thế kỷ XVII, trùng tu lớn năm 1839 với 9 tấm bia tiến sĩ cổ.
  - Dữ kiện mới: Trùng tu lớn năm 1839; lưu giữ 9 tấm bia ghi danh 161 vị đại khoa.
  - Chưa chắc: Năm khởi dựng (thế kỷ XVII hay đầu thế kỷ XVIII).
  - Nguồn: <https://www.vietnamplus.vn/van-mieu-xich-dang-dau-an-khoa-bang-tren-dat-hung-yen-post1141055.vnp>
- **`hung_yen_l2` Đền Đa Hòa (Chử Đồng Tử)** — Sửa lỗi sai.
  - Giới thiệu cũ: Ngôi đền cổ kính hai tầng mái đao cong hình con thuyền rồng thờ Đức Thánh Chử Đồng Tử — một trong Tứ Bất Tử Việt Nam.
  - Giới thiệu mới: Ngôi đền có 18 nóc nhà, mái đao cong, bên sông Hồng, thờ Đức Thánh Chử Đồng Tử — một trong Tứ Bất Tử Việt Nam.
  - Dữ kiện cũ: Lưu giữ chiếc nón và cây gậy thần trong truyền thuyết tình yêu Tiên Dung bên sông Hồng.
  - Dữ kiện mới: Tiến sĩ Chu Mạnh Trinh đứng ra dựng lại đền năm 1894; đền còn giữ đôi lọ Bách Thọ quý.
  - Sai: "Lưu giữ chiếc nón và cây gậy thần": nón và gậy là chi tiết trong truyền thuyết và lễ rước.
  - Nguồn: <https://tuoitre.vn/den-chu-dong-tu---linh-thieng-mot-tinh-yeu-107896.htm> ; <https://mia.vn/cam-nang-du-lich/den-chu-dong-tu-tien-dung-hung-yen-17962>
- **`hung_yen_l3` Gác Chuông Chùa Keo** — Sửa lỗi sai.
  - Giới thiệu cũ: Gác chuông gỗ lim ba tầng mười hai mái cao gần 12m ghép hoàn toàn bằng mộng gỗ không dùng đinh sắt bên dòng sông Hồng.
  - Giới thiệu mới: Gác chuông gỗ ba tầng mười hai mái cao 11,04 m, ghép hoàn toàn bằng mộng, không dùng đinh kim loại.
  - Dữ kiện cũ: Kiệt tác kiến trúc thế kỷ XVII đứng đầu danh sách Di tích Quốc gia đặc biệt đồng bằng Bắc Bộ.
  - Dữ kiện mới: Chùa dựng trong những năm 1630–1632, là Di tích Quốc gia đặc biệt từ năm 2012 (Thái Bình cũ, nay thuộc Hưng Yên).
  - Sai: "Cao gần 12 m": số đo là 11,04 m.
  - Sai: "Đứng đầu danh sách Di tích quốc gia đặc biệt": không có cách xếp hạng này.
  - Nguồn: <https://www.vietnamplus.vn/gac-chuong-chua-keo-kien-truc-go-dac-sac-gan-400-nam-tuoi-tai-hung-yen-post1145533.vnp>

### Hải Phòng

Hợp nhất từ Hải Phòng và Hải Dương (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.

- **`hai_phong_l1` Nhà Hát Lớn Hải Phòng** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Tòa nhà hát mặt tiền cột Corinth cân đối, mái vòm Baroque và quảng trường hoa phượng đỏ ngay trung tâm Hải Phòng.
  - Giới thiệu mới: Tòa nhà hát kiểu châu Âu với mặt tiền cân đối bên quảng trường rợp hoa phượng đỏ ngay trung tâm Hải Phòng.
  - Dữ kiện cũ: Hoàn thành năm 1912, là một trong ba nhà hát lớn xây dựng thời Pháp tại Việt Nam.
  - Dữ kiện mới: Xây trong những năm 1904–1912, là một trong những nhà hát lớn thời Pháp thuộc ở Việt Nam.
  - Chưa chắc: Chi tiết "cột Corinth, mái vòm Baroque".
  - Chưa chắc: "Một trong ba nhà hát lớn".
  - Nguồn: <https://vnexpress.net/nha-hat-tay-o-hai-phong-3326556.html>
- **`hai_phong_l2` Đền Kiếp Bạc** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Nơi đặt đại bản doanh Vạn Kiếp trong cuộc kháng chiến chống quân Nguyên-Mông thế kỷ XIII.
  - Dữ kiện mới: Nơi Trần Hưng Đạo lập phủ đệ và qua đời; năm 2025 thuộc quần thể Di sản Thế giới Yên Tử – Vĩnh Nghiêm – Côn Sơn, Kiếp Bạc (Hải Dương cũ, nay thuộc Hải Phòng).
  - Nguồn: <https://vnexpress.net/5-di-tich-hai-phong-thuoc-quan-the-di-san-the-gioi-moi-4913494.html> ; <https://nhandan.vn/ocop/unesco-ghi-danh-quan-the-di-tich-va-danh-thang-yen-tu-vinh-nghiem-con-son-kiep-bac-vao-danh-muc-di-san-the-gioi-post893341.html>
- **`hai_phong_l3` Bãi Cọc & Tượng Đài Bạch Đằng Giang** — Sửa lỗi sai.
  - Giới thiệu cũ: Cụm ba tượng đồng Ngô Quyền, Lê Hoàn, Trần Hưng Đạo hướng về bãi cọc gỗ lim dựng giữa lòng cửa sông Bạch Đằng.
  - Giới thiệu mới: Ba tượng đồng Ngô Quyền, Lê Hoàn, Trần Hưng Đạo cao 11 m bên bãi cọc dựng mô phỏng trận địa xưa trên sông Bạch Đằng.
  - Sai: Bãi cọc gỗ lim thật "giữa lòng sông": đây là 180 cọc mô phỏng.
  - Nguồn: <https://daidoanket.vn/tranh-luan-xung-quanh-di-tich-bach-dang-giang-bai-1-bach-dang-la-bach-dang-nao-10123824.html>

### Quảng Ninh

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Đồng bằng sông Hồng.

- **`quang_ninh_l1` Bảo Tàng Quảng Ninh (Khối Than Đá)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Khối hộp lập phương kính đen bóng mô phỏng hòn than đá quý giá soi bóng bên bờ vịnh Hạ Long.
  - Giới thiệu mới: Khối nhà kính đen bóng lấy cảm hứng từ hòn than đá, soi bóng bên bờ vịnh Hạ Long.
  - Dữ kiện cũ: Công trình kiến trúc hiện đại biểu trưng cho truyền thống vùng mỏ Quảng Ninh.
  - Dữ kiện mới: Do kiến trúc sư người Tây Ban Nha Salvador Perez Arroyo thiết kế, khánh thành tháng 10/2013.
  - Nguồn: <https://vietnamnews.vn/sunday/features/1095452/provincial-pride-showcased-at-quang-ninh-museum.html>
- **`quang_ninh_l2` Chùa Đồng Yên Tử** — Sửa lỗi sai.
  - Giới thiệu cũ: Ngôi chùa đúc hoàn toàn bằng đồng nguyên khối hình đài sen tọa lạc trên đỉnh núi Yên Tử cao 1.068m quanh năm mây phủ.
  - Giới thiệu mới: Ngôi chùa bằng đồng tọa lạc trên đỉnh núi Yên Tử cao 1.068 m quanh năm mây phủ.
  - Dữ kiện cũ: Đạt kỷ lục Ngôi chùa bằng đồng lớn nhất châu Á tọa lạc ở độ cao trên 1.000m.
  - Dữ kiện mới: Nặng khoảng 70 tấn, ghép từ hơn 3.500 chi tiết đồng, khánh thành ngày 30/1/2007.
  - Sai: "Đồng nguyên khối": chùa ghép từ hơn 3.500 chi tiết.
  - Chưa chắc: Kỷ lục "lớn nhất châu Á".
  - Nguồn: <https://tuoitre.vn/chua-dong-moi-tren-dinh-thieng-yen-tu-184753.htm> ; <https://nhandan.vn/ocop/unesco-ghi-danh-quan-the-di-tich-va-danh-thang-yen-tu-vinh-nghiem-con-son-kiep-bac-vao-danh-muc-di-san-the-gioi-post893341.html>
- **`quang_ninh_l3` Hòn Trống Mái & Du Thuyền Vịnh Hạ Long** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Di sản Thiên nhiên Thế giới được UNESCO nhiều lần vinh danh.
  - Dữ kiện mới: UNESCO ghi danh Di sản Thiên nhiên Thế giới năm 1994 và 2000; năm 2023 mở rộng thành Vịnh Hạ Long – Quần đảo Cát Bà.
  - Nguồn: <https://baodautu.vn/vinh-ha-long--quan-dao-cat-ba-chinh-thuc-la-di-san-thien-nhien-the-gioi-d198775.html> ; <https://en.wikipedia.org/wiki/List_of_World_Heritage_Sites_in_Vietnam>

### Ninh Bình

Hợp nhất từ Ninh Bình, Hà Nam và Nam Định (từ 01/7/2025). Thuộc vùng Đồng bằng sông Hồng.

- **`ninh_binh_l1` Tháp Phổ Minh** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Lưu giữ xá lị Phật hoàng Trần Nhân Tông, là Di tích Quốc gia đặc biệt.
  - Dữ kiện mới: Tháp cao 19,51 m, hai tầng dưới bằng đá, các tầng trên bằng gạch (Nam Định cũ, nay thuộc Ninh Bình).
  - Chưa chắc: Tháp lưu giữ xá lị vua Trần Nhân Tông.
  - Nguồn: <https://tienphong.vn/ngoi-chua-thap-co-gan-800-nam-tuoi-luu-giu-bao-vat-quoc-gia-post1624943.tpo>
- **`ninh_binh_l2` Bảo Tháp 13 Tầng Chùa Bái Đính** — Giữ nguyên.
  - Nguồn: <https://mia.vn/cam-nang-du-lich/chua-bai-dinh-chon-tu-tap-an-yen-giua-non-cao-trung-diep-3047>
- **`ninh_binh_l3` Hành Cung Vũ Lâm & Núi Đá Tràng An** — Sửa lỗi sai.
  - Phân loại cũ: Di sản Kép Thế giới
  - Phân loại mới: Di sản Hỗn hợp Thế giới
  - Dữ kiện cũ: Di sản Văn hóa và Thiên nhiên Thế giới kép duy nhất tại Đông Nam Á.
  - Dữ kiện mới: UNESCO ghi danh năm 2014, là di sản hỗn hợp (văn hóa và thiên nhiên) đầu tiên của Việt Nam và Đông Nam Á.
  - Sai: "Duy nhất tại Đông Nam Á": nguồn ghi là "đầu tiên".
  - Nguồn: <https://nhandan.vn/post-806814.html>

### Thanh Hóa

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.

- **`thanh_hoa_l1` Cầu Hàm Rồng** — Sửa lỗi sai.
  - Phân loại cũ: Cây cầu vòm thép anh hùng
  - Phân loại mới: Cây cầu thép anh hùng
  - Giới thiệu cũ: Cây cầu giàn thép vòm uốn cong bắc qua sông Mã nối hai sườn núi Ngọc - núi Rồng gắn liền biểu tượng bất khuất bảo vệ giao thông miền Bắc.
  - Giới thiệu mới: Cây cầu thép hai nhịp bắc qua sông Mã, nối núi Ngọc với núi Rồng, gắn với tinh thần bất khuất bảo vệ giao thông miền Bắc.
  - Dữ kiện cũ: Đứng vững qua hàng trăm trận đánh bảo vệ tuyến đường chi viện miền Nam 1965–1972.
  - Dữ kiện mới: Cầu khánh thành ngày 19/5/1964, hứng chịu nhiều đợt đánh phá, bị đánh sập tháng 10/1972 và được khôi phục năm 1973.
  - Sai: "Cầu vòm thép": cầu vòm là cây cầu cũ xây năm 1904; cầu 1964 là cầu dầm hai nhịp.
  - Sai: "Đứng vững" suốt 1965–1972: cầu bị đánh sập năm 1972.
  - Chưa chắc: Năm cầu cũ (1904) bị phá: 1945 hay 1946.
  - Nguồn: <https://viettimes.vn/cau-ham-rong-bi-danh-sap-nhu-the-nao-post155778.html> ; <https://en.wikipedia.org/wiki/Thanh_Hoa_Bridge>
- **`thanh_hoa_l2` Chính Điện Cố Đô Lam Kinh** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Tòa chính điện bằng gỗ lim xây dựng trên nền ba cấp chữ Công theo kiến trúc cổ Lam Sơn quê hương anh hùng Lê Lợi.
  - Giới thiệu mới: Tòa chính điện gỗ được phục dựng trên nền cũ theo bố cục chữ Công, ở Lam Sơn quê hương vua Lê Lợi.
  - Dữ kiện cũ: Khu di tích Quốc gia đặc biệt tưởng niệm Thái tổ Lê Lợi và cuộc khởi nghĩa Lam Sơn.
  - Dữ kiện mới: Phục dựng từ năm 2010, mở cửa đón khách tháng 4/2022; Lam Kinh là Di tích Quốc gia đặc biệt từ năm 2012.
  - Nguồn: <https://www.vietnamplus.vn/kham-pha-lam-kinh-dau-an-co-do-suc-song-di-san-xu-thanh-post1144874.vnp> ; <https://vietnamnet.vn/en/lam-kinh-s-golden-throne-room-restored-after-centuries-of-ruin-2413211.html>
- **`thanh_hoa_l3` Cổng Nam Thành Nhà Hồ** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ba vòm cổng cuốn bằng những khối đá xanh nặng hàng chục tấn ghép khít không vữa sừng sững giữa cánh đồng xứ Thanh từ năm 1397.
  - Giới thiệu mới: Ba vòm cổng cuốn bằng những khối đá nặng hàng chục tấn ghép khít, sừng sững giữa cánh đồng xứ Thanh từ năm 1397.
  - Dữ kiện cũ: Kỳ tích kiến trúc đá lớn duy nhất còn lại ở Đông Nam Á được UNESCO công nhận năm 2011.
  - Dữ kiện mới: Hồ Quý Ly cho xây năm 1397; UNESCO ghi danh Di sản Thế giới năm 2011.
  - Chưa chắc: Khối lượng phiến đá nặng nhất (24 tấn hay 26,7 tấn).
  - Chưa chắc: "Duy nhất còn lại ở Đông Nam Á".
  - Nguồn: <https://vnexpress.net/thanh-nha-ho-cong-trinh-doc-nhat-vo-nhi-tai-viet-nam-2198740.html> ; <https://nhandan.vn/ve-voi-di-san-xu-thanh-post921888.html> ; <https://en.wikipedia.org/wiki/List_of_World_Heritage_Sites_in_Vietnam>

### Nghệ An

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.

- **`nghe_an_l1` Cổng Tiền Môn Thành Cổ Vinh** — Sửa lỗi sai.
  - Giới thiệu cũ: Cổng gạch cổ xây bằng đá ong và gạch vồ thời Nguyễn vòm cuốn vững chãi nhìn ra hào nước xanh quanh thành cổ Nghệ An.
  - Giới thiệu mới: Cổng thành cổ thời Nguyễn vòm cuốn vững chãi nhìn ra hào nước. Thành có sáu cạnh và ba cổng: Tiền, Tả, Hữu.
  - Dữ kiện cũ: Khởi dựng thời vua Gia Long năm 1804 bằng đá ong Nam Đàn.
  - Dữ kiện mới: Thành đắp bằng đất năm 1804 thời Gia Long, được xây lại kiên cố năm 1831 thời Minh Mạng.
  - Sai: "Khởi dựng năm 1804 bằng đá ong": năm 1804 thành đắp bằng đất.
  - Chưa chắc: Vật liệu lần xây 1831 (đá ong hay gạch).
  - Nguồn: <https://tienphong.vn/thanh-co-222-nam-tuoi-truoc-ngay-trung-tu-post1902354.tpo> ; <https://vnexpress.net/tan-tich-thanh-co-vinh-3304878.html>
- **`nghe_an_l2` Tượng Đài Bác Hồ (Quảng Trường Vinh)** — Sửa lỗi sai.
  - Dữ kiện cũ: Đặt tại Quảng trường Hồ Chí Minh trung tâm thành phố Vinh, khánh thành năm 2003.
  - Dữ kiện mới: Đặt tại Quảng trường Hồ Chí Minh ở Vinh, khánh thành năm 2003.
  - Sai: Gọi "thành phố Vinh": từ 1/7/2025 không còn cấp thành phố thuộc tỉnh.
  - Chưa chắc: Toàn bộ số liệu dựa trên một nguồn báo Nghệ An có sẵn trong kho; chưa đọc lại ở lần soát này.
- **`nghe_an_l3` Nhà Tranh Làng Sen (Khu Di Tích Kim Liên)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Nơi lưu giữ nguyên vẹn không gian tuổi thơ của Chủ tịch Hồ Chí Minh tại Nam Đàn.
  - Dữ kiện mới: Dân làng Sen góp quỹ công dựng ngôi nhà để mừng cụ Nguyễn Sinh Sắc, thân sinh Bác Hồ, đỗ Phó bảng năm 1901.
  - Chưa chắc: Thời gian Bác Hồ sống ở ngôi nhà này.
  - Nguồn: <https://vnexpress.net/ngoi-nha-la-5-gian-don-hang-trieu-khach-ghe-tham-o-nghe-an-3838472.html>

### Hà Tĩnh

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.

- **`ha_tinh_l1` Khu Lưu Niệm Đại Thi Hào Nguyễn Du** — Làm rõ, bổ sung.
  - Phân loại cũ: Di tích danh nhân văn hóa thế giới
  - Phân loại mới: Di tích danh nhân văn hóa
  - Dữ kiện cũ: Tôn vinh Đại thi hào Nguyễn Du — Danh nhân văn hóa thế giới được UNESCO vinh danh.
  - Dữ kiện mới: UNESCO ra nghị quyết vinh danh Nguyễn Du năm 2013; khu lưu niệm là Di tích Quốc gia đặc biệt từ năm 2012.
  - Chưa chắc: Cây muỗm cổ thụ và kiểu mái ngói mũi hài.
  - Nguồn: <https://hatinh.gov.vn/vi/page/du-lich/diem-den/khu-di-tich-quoc-gia-dac-biet-dai-thi-hao-nguyen-du>
- **`ha_tinh_l2` Cổng Vòm Chùa Hương Tích** — Sửa lỗi sai.
  - Giới thiệu cũ: Ngôi chùa cổ trên đỉnh núi Hồng Lĩnh có cổng tam quan đá uốn cong soi bóng giữa mây ngàn núi Hồng.
  - Giới thiệu mới: Ngôi chùa cổ ở lưng chừng dãy Hồng Lĩnh, có cổng tam quan uốn cong giữa mây ngàn núi Hồng.
  - Sai: "Trên đỉnh núi Hồng Lĩnh": chùa ở lưng chừng dãy núi.
  - Nguồn: <https://hatinh.gov.vn/vi/page/du-lich/diem-den/chua-huong-tich-mien-an-yen-giua-dai-ngan-hong-linh>
- **`ha_tinh_l3` Tháp Chuông & Đài Tưởng Niệm Ngã Ba Đồng Lộc** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Biểu tượng bất tử của tuyến đường huyết mạch Trường Sơn chi viện miền Nam.
  - Dữ kiện mới: Mười nữ thanh niên xung phong hi sinh tại đây ngày 24/7/1968 khi giữ tuyến đường chi viện miền Nam.
  - Chưa chắc: Số tầng, số mái và chiều cao tháp chuông: mới dựa trên một nguồn báo có sẵn trong kho.
  - Nguồn: <https://hatinh.gov.vn/vi/page/du-lich/diem-den/nga-ba-dong-loc>

### Quảng Trị

Hợp nhất từ Quảng Trị và Quảng Bình (từ 01/7/2025). Thuộc vùng Bắc Trung Bộ.

- **`quang_tri_l1` Thành cổ Quảng Trị** — Sửa lỗi sai.
  - Giới thiệu cũ: Tòa thành hình vuông kiến trúc Vauban bằng gạch cổ cùng Đài tưởng niệm trung tâm hình cây hương và 81 ngọn đèn tri ân bên dòng Thạch Hãn.
  - Giới thiệu mới: Tòa thành hình vuông xây bằng gạch cổ cùng Đài tưởng niệm trung tâm bên dòng Thạch Hãn; đài cũng là ngôi mộ chung của các chiến sĩ.
  - Dữ kiện cũ: Chứng nhân 81 ngày đêm mùa hè đỏ lửa năm 1972 bảo vệ Thành cổ Quảng Trị.
  - Dữ kiện mới: Thành xây trong những năm 1809–1837; mùa hè năm 1972 diễn ra 81 ngày đêm chiến đấu bảo vệ Thành cổ.
  - Sai: "81 ngọn đèn tri ân": nguồn nói một cây đèn cao 8,1 m tượng trưng 81 ngày đêm.
  - Nguồn: <https://vnexpress.net/thanh-co-quang-tri-xua-va-nay-4938680.html>
- **`quang_tri_l2` Nghĩa trang Liệt sĩ Trường Sơn** — Sửa lỗi sai.
  - Giới thiệu cũ: Tượng đài chính bằng đá trắng vút cao hình tượng bàn tay nâng niu trên đỉnh đồi Bến Tắt hướng nhìn hàng vạn phần mộ dọc dãy Trường Sơn.
  - Giới thiệu mới: Tượng đài chính dáng ba chân kiềng vút cao trên đồi Bến Tắt, giữa hàng nghìn phần mộ dọc dãy Trường Sơn.
  - Dữ kiện cũ: Nơi quy tụ yên nghỉ của hơn 10.200 anh hùng liệt sĩ hy sinh trên tuyến đường Trường Sơn.
  - Dữ kiện mới: Nơi yên nghỉ của 10.263 liệt sĩ, xây dựng từ năm 1975 đến năm 1977.
  - Sai: "Hàng vạn phần mộ": con số là 10.263.
  - Sai: Tượng "bàn tay nâng niu": nguồn tả thế ba chân kiềng.
  - Nguồn: <https://special.nhandan.vn/nghiatrang_truongson/index.html> ; <https://www.vietnamplus.vn/khong-gian-kien-truc-dac-biet-giua-dai-ngan-truong-son-post1126068.vnp>
- **`quang_tri_l3` Hang Sơn Đoòng** — Làm rõ, bổ sung.
  - Phân loại cũ: Kỳ quan hang động lớn nhất thế giới
  - Phân loại mới: Hang động lớn nhất thế giới
  - Dữ kiện cũ: Hang động tự nhiên lớn nhất hành tinh được công bố tại Phong Nha - Kẻ Bàng năm 2009.
  - Dữ kiện mới: Được đoàn thám hiểm hang động Anh khảo sát năm 2009, xác định là hang có thể tích lớn nhất thế giới (khoảng 38,5 triệu m³); ở Phong Nha - Kẻ Bàng (Quảng Bình cũ, nay thuộc Quảng Trị).
  - Chưa chắc: Năm Hồ Khanh tìm thấy hang (1990 hay 1991).
  - Nguồn: <https://en.wikipedia.org/wiki/Hang_S%C6%A1n_%C4%90o%C3%B2ng> ; <https://vnexpress.net/5-dieu-ky-thu-o-son-doong-2930170.html>

### Huế

Giữ nguyên đơn vị hành chính cấp tỉnh trong đợt sắp xếp năm 2025. Thuộc vùng Bắc Trung Bộ.

- **`hue_l1` Cầu Trường Tiền** — Sửa lỗi sai.
  - Dữ kiện cũ: Xây dựng năm 1899 do hãng Eiffel thiết kế, gắn liền lịch sử cố đô Huế hơn 125 năm.
  - Dữ kiện mới: Khởi công năm 1899, do hãng Schneider et Cie và Letellier của Pháp xây dựng; cầu dài hơn 400 m.
  - Sai: "Do hãng Eiffel thiết kế": đây là lời đồn, hãng xây cầu là Schneider et Cie và Letellier.
  - Chưa chắc: Năm khánh thành (cuối 1900 hay 1901).
  - Nguồn: <https://www.historicvietnam.com/debunking-the-eiffel-myth/> ; <https://en.wikipedia.org/wiki/Truong_Tien_Bridge>
- **`hue_l2` Tháp Phước Duyên (Chùa Thiên Mụ)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Vua Thiệu Trị cho xây năm 1844, là biểu tượng không chính thức của cố đô Huế.
  - Dữ kiện mới: Vua Thiệu Trị cho xây năm 1844; chùa Thiên Mụ do chúa Nguyễn Hoàng lập năm 1601.
  - Nguồn: <https://vnexpress.net/chua-hon-400-nam-tuoi-o-hue-luu-giu-hai-bao-vat-quoc-gia-5151342.html> ; <https://www.wikiwand.com/vi/Ch%C3%B9a_Thi%C3%AAn_M%E1%BB%A5>
- **`hue_l3` Ngọ Môn & Lầu Ngũ Phụng (Đại Nội Huế)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Cổng thành năm cửa chữ U bằng đá xanh thanh lịch đỡ tòa Lầu Ngũ Phụng lợp ngói thanh lưu ly và hoàng lưu ly uy nghi.
  - Giới thiệu mới: Cổng thành chữ U có năm lối đi, nền đài bằng gạch và đá đỡ tòa Lầu Ngũ Phụng lợp ngói lưu ly vàng và xanh uy nghi.
  - Dữ kiện cũ: Trung tâm Quần thể Di tích Cố đô Huế được UNESCO ghi danh Di sản Thế giới năm 1993.
  - Dữ kiện mới: Ngọ Môn xây năm 1833 thời vua Minh Mạng; Quần thể di tích Cố đô Huế là Di sản Thế giới từ năm 1993.
  - Nguồn: <https://wikiwand.com/vi/Ng%E1%BB%8D_M%C3%B4n_(Ho%C3%A0ng_th%C3%A0nh_Hu%E1%BA%BF)> ; <https://en.wikipedia.org/wiki/List_of_World_Heritage_Sites_in_Vietnam>

### Đà Nẵng

Hợp nhất từ Đà Nẵng và Quảng Nam (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.

- **`da_nang_l1` Cù Lao Chàm (Chùa Hải Tạng & Cầu Tàu)** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Đảo tiền tiêu gắn liền với con đường tơ lụa trên biển và khu dự trữ sinh quyển thế giới.
  - Dữ kiện mới: Cụm tám đảo ngoài khơi Hội An, là Khu dự trữ sinh quyển thế giới từ năm 2009; chùa Hải Tạng dựng năm 1758 (Quảng Nam cũ, nay thuộc Đà Nẵng).
  - Nguồn: <https://www.vietnamplus.vn/cu-lao-cham-tu-hon-dao-di-san-den-vung-loi-sinh-hoc-ven-bien-post1042508.vnp> ; <https://vietnamnet.vn/ngoi-chua-4-khong-o-cu-lao-cham-2528229.html> ; <https://vnexpress.net/cam-nang-du-lich-cu-lao-cham-4751193.html>
- **`da_nang_l2` Bán đảo Sơn Trà (Chùa Linh Ứng & Tượng Phật Bà)** — Sửa lỗi sai.
  - Dữ kiện cũ: Tượng Phật Quan Âm cao nhất Việt Nam đứng trên ngọn đồi xanh ven biển Đà Nẵng.
  - Dữ kiện mới: Tượng cao 67 m, từng nổi tiếng là tượng Phật Bà cao nhất Việt Nam trước khi có những pho tượng cao hơn ở Tây Ninh và Quảng Ngãi.
  - Sai: "Tượng Phật Quan Âm cao nhất Việt Nam": tượng ở Tây Ninh cao 72 m, ở Quảng Ngãi cao 125 m.
  - Chưa chắc: Chiều cao 67 m của tượng Sơn Trà: con số phổ biến nhưng lần này chưa đọc nguồn riêng.
  - Nguồn: <https://www.vietnamplus.vn/den-quang-ngai-chiem-bai-tuong-phat-quan-am-cao-nhat-viet-nam-post1141878.vnp>
- **`da_nang_l3` Phố cổ Hội An (Chùa Cầu)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Cây cầu gỗ có mái che uốn cong Nhật - Việt - Hoa bắc qua lạch sông Hoài giữa dãy nhà cổ tường vàng rêu phong.
  - Giới thiệu mới: Cây cầu có mái che do thương nhân Nhật Bản xây khoảng cuối thế kỷ XVI – đầu thế kỷ XVII, bắc qua lạch sông Hoài giữa dãy nhà cổ tường vàng rêu phong.
  - Dữ kiện cũ: Đô thị cổ thương cảng quốc tế thế kỷ XVI–XVIII được UNESCO công nhận Di sản Thế giới năm 1999.
  - Dữ kiện mới: Thương cảng quốc tế xưa, được UNESCO ghi danh Di sản Thế giới năm 1999 (Quảng Nam cũ, nay thuộc Đà Nẵng).
  - Nguồn: <https://vnexpress.net/khanh-thanh-trung-tu-chua-cau-4777443.html> ; <https://en.wikipedia.org/wiki/Japanese_Bridge> ; <https://en.wikipedia.org/wiki/List_of_World_Heritage_Sites_in_Vietnam>

### Quảng Ngãi

Hợp nhất từ Quảng Ngãi và Kon Tum (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.

- **`quang_ngai_l1` Nhà Thờ Gỗ Kon Tum** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Hoàn thành năm 1918 kết hợp kiến trúc Roman châu Âu với nhà sàn Tây Nguyên.
  - Dữ kiện mới: Xây từ năm 1913 đến 1918, kết hợp kiến trúc Roman châu Âu với nhà sàn Ba Na (Kon Tum cũ, nay thuộc Quảng Ngãi).
  - Nguồn: <https://en.nhandan.vn/unique-architecture-of-kon-tum-wooden-church-post93467.html> ; <https://en.vietnamplus.vn/hundred-year-old-wooden-cathedral-in-kon-tum-post220640.vnp>
- **`quang_ngai_l2` Cổng Tò Vò & Hải Đăng Đảo Lý Sơn** — Sửa lỗi sai.
  - Giới thiệu cũ: Vòm đá nham thạch núi lửa tự nhiên uốn cong bên ngọn hải đăng trắng sừng sững trên đảo tiền tiêu Lý Sơn.
  - Giới thiệu mới: Vòm đá núi lửa tự nhiên cao khoảng 2,5 m bên bờ biển Lý Sơn, cùng ngọn hải đăng của đảo tiền tiêu.
  - Dữ kiện cũ: Vòm đá hình thành từ dòng dung nham núi lửa Giếng Tiền hàng triệu năm trước.
  - Dữ kiện mới: Vòm đá hình thành từ dung nham núi lửa khoảng 3.000–4.000 năm trước, là Di tích Quốc gia từ tháng 9/2025.
  - Sai: "Hàng triệu năm trước": nguồn ghi khoảng 3.000–4.000 năm.
  - Nguồn: <https://www.sggp.org.vn/thang-canh-cong-to-vo-dac-khu-ly-son-duoc-xep-hang-di-tich-quoc-gia-post812339.html> ; <https://znews.vn/tuyet-tac-nui-lua-4000-nam-o-ly-son-thanh-di-tich-quoc-gia-post1584095.html>
- **`quang_ngai_l3` Tượng Đài Hải Đội Hoàng Sa Kiêm Quản Bắc Hải** — Sửa lỗi sai.
  - Dữ kiện cũ: Ghi công đội hùng binh Hoàng Sa vâng lệnh triều đình đi đo đạc, cắm mốc chủ quyền từ thế kỷ XVII.
  - Dữ kiện mới: Đội Hoàng Sa hoạt động từ thế kỷ XVII thời chúa Nguyễn đến giữa thế kỷ XIX, đi đo đạc, cắm mốc, dựng bia chủ quyền.
  - Sai: "Vâng lệnh triều đình từ thế kỷ XVII": khi đó là thời các chúa Nguyễn.
  - Nguồn: <https://vnexpress.net/tuong-niem-hai-doi-hoang-sa-2227738.html>

### Khánh Hòa

Hợp nhất từ Khánh Hòa và Ninh Thuận (từ 01/7/2025). Thuộc vùng Duyên hải Nam Trung Bộ và Tây Nguyên.

- **`khanh_hoa_l1` Tháp Chăm Po Klong Garai** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Cụm ba ngọn tháp gạch đỏ thẫm dựng trên đồi Trầu với tháp chính cao 20,5m chạm khắc hình tượng nhảy múa tinh tế.
  - Giới thiệu mới: Cụm ba ngọn tháp gạch đỏ thẫm (tháp chính, tháp cổng, tháp lửa) trên đồi Trầu, tháp chính cao hơn 20 m, chạm khắc tinh tế.
  - Dữ kiện cũ: Xây dựng cuối thế kỷ XIII, Di tích Quốc gia đặc biệt tại vùng Nam Khánh Hòa (Ninh Thuận cũ).
  - Dữ kiện mới: Xây khoảng cuối thế kỷ XIII – đầu thế kỷ XIV, là Di tích Quốc gia đặc biệt (Ninh Thuận cũ, nay thuộc Khánh Hòa).
  - Chưa chắc: Năm được xếp hạng Di tích quốc gia đặc biệt.
  - Nguồn: <https://tienphong.vn/ve-dep-co-kinh-cua-thap-po-klong-garai-hon-700-tuoi-tren-doi-trau-post1825982.html>
- **`khanh_hoa_l2` Tháp Trầm Hương (Nha Trang)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Ngọn tháp sáu tầng cánh hoa hồng cam cách điệu ngọn hải đăng và nụ trầm tỏa hương ngay trên quảng trường biển Nha Trang.
  - Giới thiệu mới: Ngọn tháp sáu tầng màu hồng ngay trên quảng trường biển Nha Trang, tầng trên cùng có dáng lõi trầm hương.
  - Dữ kiện cũ: Biểu tượng văn hóa đặc trưng tôn vinh sản vật gỗ trầm và yến sào Khánh Hòa.
  - Dữ kiện mới: Mở cửa cuối năm 2008, là biểu tượng tôn vinh sản vật trầm hương của Khánh Hòa.
  - Chưa chắc: Năm xây và năm mở cửa (mới có một nguồn: 2006, 12/2008).
  - Nguồn: <https://mia.vn/cam-nang-du-lich/thap-tram-huong-trai-tim-cua-vinh-bien-nha-trang-thay-ao-moi-12103>
- **`khanh_hoa_l3` Quần Thể Tháp Bà Ponagar** — Làm rõ, bổ sung.
  - Dữ kiện cũ: Xây dựng từ thế kỷ VIII–XIII để thờ nữ thần Thiên Y A Na — Thánh mẫu xứ sở.
  - Dữ kiện mới: Xây trong thế kỷ VIII–XIII để thờ nữ thần Ponagar (Thiên Y A Na); là Di tích Quốc gia đặc biệt từ tháng 1/2025.
  - Nguồn: <https://nhandan.vn/thap-ba-ponagar-di-san-ngan-nam-duoc-vinh-danh-di-tich-quoc-gia-dac-biet-post857184.html>

### Ô đặc biệt

- **`cuc_bac` Điểm Cực Bắc (Cột Cờ Lũng Cú)** — Sửa lỗi sai.
  - Giới thiệu cũ: Tháp đá bát giác cao 34,85m gắn trống đồng dưới chân đỉnh núi Rồng giương cao lá cờ đỏ sao vàng 54m² biểu trưng 54 dân tộc.
  - Giới thiệu mới: Tháp cờ hình bát giác cao 34,85 m, chân tháp gắn trống đồng, trên đỉnh núi Rồng giương cao lá cờ đỏ sao vàng 54 m² biểu trưng 54 dân tộc.
  - Dữ kiện cũ: Khởi dựng từ thời Lý Thường Kiệt bảo vệ phên dậu cực Bắc Hà Giang - Tuyên Quang.
  - Dữ kiện mới: Tương truyền có từ thời Lý, cột cờ hiện nay khánh thành năm 2010; điểm cực Bắc thật cách cột cờ khoảng 3 km (Hà Giang cũ, nay thuộc Tuyên Quang).
  - Sai: "Khởi dựng từ thời Lý Thường Kiệt": chỉ là tương truyền từ thời Lý.
  - Chưa chắc: Gốc tích cột cờ thời Lý (tương truyền).
  - Nguồn: <https://baolaocai.vn/cot-co-quoc-gia-lung-cu-nay-thuoc-tinh-tuyen-quang-viec-tiep-don-du-khach-se-linh-hoat-nhanh-chong-hon-truoc-post647819.html> ; <https://mia.vn/cam-nang-du-lich/cot-co-lung-cu-dau-an-thieng-thieng-noi-dia-dau-to-quoc-3458>
- **`cuc_tay` Điểm Cực Tây (A Pa Chải)** — Sửa lỗi sai.
  - Giới thiệu cũ: Cột mốc đá hoa cương ba mặt hình chóp tam giác trên đỉnh Khoang La San tại ngã ba biên giới Việt Nam - Lào - Trung Quốc.
  - Giới thiệu mới: Cột mốc đá hoa cương ba mặt trên đỉnh Khoan La San tại ngã ba biên giới Việt Nam - Lào - Trung Quốc.
  - Dữ kiện cũ: Độ cao 1.864m — nơi một tiếng gà gáy ba nước cùng nghe.
  - Dữ kiện mới: Ngã ba biên giới trên đỉnh Khoan La San cao hơn 1.866 m, được ví là nơi một tiếng gà gáy ba nước cùng nghe.
  - Sai: "Độ cao 1.864 m": nguồn ghi hơn 1.866 m.
  - Chưa chắc: Độ cao chính xác của đỉnh.
  - Nguồn: <https://www.sggp.org.vn/4-cuc-cua-to-quoc-post675518.html> ; <https://nhandan.vn/len-cot-moc-so-0-tren-dinh-khoan-la-san-post806402.html>
- **`cuc_nam` Điểm Cực Nam (Mũi Cà Mau)** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Biểu tượng Con tàu hướng ra Biển Đông và Cột cờ Đất Mũi bằng đá đỏ nơi tận cùng cực Nam đất liền Việt Nam.
  - Giới thiệu mới: Biểu tượng Con tàu hướng ra Biển Đông và cột cờ Đất Mũi ở tận cùng cực Nam đất liền Việt Nam.
  - Dữ kiện cũ: Vĩ độ 8°37′30″ Bắc — nơi duy nhất trên đất liền thấy mặt trời mọc ở Biển Đông và lặn ở Biển Tây.
  - Dữ kiện mới: Vĩ độ 8°37′30″ Bắc — nơi có thể ngắm mặt trời mọc ở Biển Đông và lặn ở Biển Tây.
  - Chưa chắc: "Nơi duy nhất" thấy mặt trời mọc và lặn trên biển.
  - Chưa chắc: Chất liệu cột cờ ("đá đỏ").
  - Nguồn: <https://www.sggp.org.vn/4-cuc-cua-to-quoc-post675518.html>
- **`cuc_dong` Điểm Cực Đông (Mũi Đôi — Hòn Đầu)** — Giữ nguyên.
  - Nguồn: <https://www.sggp.org.vn/4-cuc-cua-to-quoc-post675518.html>
- **`con_dao_di_tich` Khu Di Tích Lịch Sử Quốc Gia Đặc Biệt Côn Đảo** — Giữ nguyên.
  - Nguồn: <https://nhandan.vn/post-921638.html>
- **`sb_noi_bai` Sân Bay Quốc Tế Nội Bài** — Làm rõ, bổ sung.
  - Giới thiệu cũ: Nhà ga T2 mái cánh chim sải dài kết hợp tháp không lưu biểu tượng cửa ngõ bầu trời miền Bắc trong lồng kính trưng bày.
  - Giới thiệu mới: Nhà ga T2 mái cong sải dài kết hợp tháp không lưu, biểu tượng cửa ngõ bầu trời miền Bắc trong lồng kính trưng bày.
  - Chưa chắc: Hình tượng "cánh chim": nguồn chỉ nói ý tưởng về khoảng không và ánh sáng tự nhiên.
  - Nguồn: <https://nhandan.vn/can-canh-nha-ga-hanh-khach-t2-san-bay-noi-bai-post221895.html>
- **`sb_tan_son_nhat` Sân Bay Quốc Tế Tân Sơn Nhất** — Giữ nguyên.
  - Chưa chắc: "Nhộn nhịp nhất Việt Nam": đúng tới cuối 2026, cần xem lại khi sân bay Long Thành khai thác (dự kiến 2027).
  - Nguồn: <https://vietnamnet.vn/en/long-thanh-airport-opening-delayed-until-2027-construction-ministry-2586709.html>
- **`sb_cam_ranh` Sân Bay Quốc Tế Cam Ranh** — Giữ nguyên.
  - Nguồn: <https://vnexpress.net/4-000-ty-dong-xay-nha-ga-hinh-to-yen-san-bay-cam-ranh-3465122.html>
- **`sb_da_nang` Sân Bay Quốc Tế Đà Nẵng** — Giữ nguyên.
  - Chưa chắc: Hình tượng "cánh hải âu": chưa tra nguồn.
