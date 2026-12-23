# Tám nhân vật lịch sử: căn cứ trang phục và chỗ phỏng đoán

Dùng cho quân cờ trong game (`public/models/nhan_vat/`, mã dựng `scripts/nhan_vat/lich_su.py`). Người chơi là học sinh, nên mỗi nhân vật đều ghi rõ chỗ nào có tài liệu, chỗ nào do nhóm hình dung. **Danh sách và phần tiểu sử chờ Thầy Linh và giáo viên Lịch sử duyệt.**

Không nhân vật nào có hình vẽ đương thời được công nhận chắc chắn. Gương mặt tạo hình đầu to như bốn nhân vật phổ thông, không phải chân dung. Phần có màu người chơi (áo choàng, ngù mũ, khăn, áo bào của Nguyễn Trãi) đổi theo lượt chơi, không phải màu lịch sử.

| Nhân vật | Có tài liệu hoặc truyền thuyết | Phỏng đoán |
|---|---|---|
| **Trưng Trắc** (? – 43) | Thời Hai Bà nằm trong văn hoá Đông Sơn: tấm che ngực bằng đồng, gươm ngắn, vòng, mũ lông chim, hoa văn răng cưa và vòng tròn đều có hiện vật | Toàn bộ cách phối trên một người |
| **Bà Triệu** (226 – 248) | Truyền thuyết: áo giáp vàng, chít khăn vàng, đi guốc ngà, cưỡi voi trắng ([VTC News](https://vtcnews.vn/ba-trieu-mang-ho-gi-ar929865.html)); chuyện chép về sau, không phải ghi chép đương thời | Kiểu giáp, trâm, khoá đai đầu voi |
| **Ngô Quyền** (898 – 944) | Cọc gỗ bịt sắt ở trận Bạch Đằng 938 | Giáp phiến, khăn, búi tóc, râu |
| **Lý Thường Kiệt** (1019 – 1105) | Mũ trụ chỏm tròn che tai, giáp dài gợi từ [tượng Kim Cương thời Lý](https://kienthuc.net.vn/kho-tri-thuc/giai-ma-tuong-kim-cuong-chien-than-nghin-tuoi-cua-dai-viet-1421750.html); ông là hoạn quan nên không có râu | Tượng Kim Cương là hộ pháp nhà Phật, không phải quân phục. Bài thơ *Nam quốc sơn hà* chỉ tương truyền là của ông |
| **Trần Hưng Đạo** (1228? – 1300) | Quốc công Tiết chế; soạn *Hịch tướng sĩ*, *Binh thư yếu lược* | Giáp vảy, mũ trụ, râu dài theo hình ảnh quen thuộc của tượng đài đời sau |
| **Lê Lợi** (1385 – 1433) | Mũ xung thiên và hoàng bào là lễ phục vua thời Lê ([Wikipedia](https://en.wikipedia.org/wiki/Vietnamese_clothing)) | Hoa văn cụ thể, vân kiên. Gươm Thuận Thiên và rùa vàng là truyền thuyết Hồ Gươm |
| **Nguyễn Trãi** (1380 – 1442) | Tranh chân dung ở [Bảo tàng Lịch sử quốc gia](https://baotanglichsu.vn/en/Articles/3183/68497/nguyen-trai-a-national-hero-world-cultural-celebrity-1380-1442.html): mũ cánh chuồn, áo bào có rồng mây, râu tóc bạc, da hồng | Áo trong game chỉ giữ hoa văn mây; bút và cuộn giấy do nhóm thêm |
| **Quang Trung** (1753 – 1792) | Sách *Tây Sơn thuật lược* tả tóc hơi quăn; "áo vải cờ đào" trong thơ Lê Ngọc Hân | Chưa có [chân dung xác thực](https://doanhnhanplus.vn/hinh-anh-chan-dung-cua-vua-quang-trung-291443.html). Khăn đầu rìu, giáp vai, mặt trời vàng trên cờ là phỏng đoán |

Chữ trên cuộn thơ của Lý Thường Kiệt là bốn câu chữ Hán, đọc từ phải sang: 南國山河南帝居 / 截然定分在天書 / 如何逆虜來侵犯 / 汝等行看取敗虛.

## Dòng giới thiệu trong game

Nằm ở `data/characters.json`: `bio` (một, hai câu tiểu sử) và `costume` (căn cứ trang phục). Sửa chữ ở đó là đủ, không phải dựng lại mô hình.
