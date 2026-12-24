# Chế độ "Học mà chơi": trả lời câu hỏi thay tiền

Bật ở sảnh, chọn mức lớp và độ dài ván. Ván thường không đổi luật.

## 1. Luật chơi

| Tình huống | Ván thường | Học mà chơi |
|---|---|---|
| Dừng ở ô chưa có chủ | Mua hoặc đấu giá bằng Xu | Cả bàn đọc thẻ tư liệu, chọn câu 1, 2 hoặc 3 sao. Ai cũng thấy người khác đang chọn mức nào và đổi được đến khi tự chốt. Mọi người chốt xong thì câu hỏi mới mở. Đúng câu nhiều sao nhất được đất, không tốn Xu |
| Hoà ở mức sao cao nhất | | Những người hoà trả lời thêm câu khó hơn 1 sao (đã 3 sao thì câu 3 sao khác), tối đa 3 câu. Ai là người duy nhất trả lời đúng thì được đất. Không ai đúng thì cả nhóm đi tiếp |
| Vẫn hoà sau 3 câu phân định | | Ai trả lời đúng câu cuối nhanh hơn. Nếu không ai đúng: người vừa dừng ở ô, rồi người ít đất hơn, rồi thứ tự lượt |
| Đúng nhưng không được đất | | Thưởng 30 Xu |
| Dừng ở đất người khác, ô thuế | Trả đủ | Đúng câu 1, 2, 3 sao giảm 10, 50, 100 Xu. Sai thì nộp đủ, không phạt thêm. Chủ đất luôn nhận đủ, ngân hàng trả thay phần giảm |
| Thẻ bắt nộp Xu | Nộp đủ | Trả lời câu của thẻ, đúng thì giảm theo số sao |
| Thẻ cho Xu | Nhận đủ | Đúng nhận đủ, chưa đúng nhận một nửa |
| Mua đứt, đấu giá phá sản | Có | Không có. Đất của người phá sản trở lại bàn cờ |

Vốn 400 Xu, qua Khởi Hành 50 Xu, giá xây gấp 3 lần. Ván 8 vòng cho một tiết học, hoặc 24 vòng.
Tiền tham quan cũng thay đổi theo lễ hội, thời tiết như ván thường, quà nhỏ hơn: dừng nơi mở hội 10 Xu, Tết qua Khởi Hành thêm 15 Xu, Trung thu 10 Xu.
Chơi qua mạng có 60 giây để chọn mức sao và 90 giây cho mỗi câu. Hết giờ chọn thì lấy mức đang chọn. Tốc độ chỉ dùng để phân định câu cuối cùng, đo trên máy người chơi từ lúc thấy câu hỏi nên mạng chậm không bị thiệt.

Đáp án chỉ rời máy chủ sau khi mọi người đã chốt. Chơi một mình trên máy thì tệp câu hỏi nằm trong trình duyệt, người biết kĩ thuật có thể mở xem.

## 2. Sửa bộ câu hỏi

1. Sửa các tệp chữ trong `tools/quiz_bank/`. Mỗi câu có mã bài, ví dụ `7S11` là lớp 7, Lịch sử, Bài 11 sách Kết nối tri thức (`D` là Địa lí). Câu không bám bài cụ thể ghi nhãn: `+doc` đọc tư liệu, `+gdcd` tích hợp GDCD, `+dp` hiểu biết địa phương. Mục lục sách ở `tools/quiz_bank/sgk_lessons.json`; trường dùng bộ sách khác thì thay tệp này và sửa mã bài.
2. Chạy `npm run build:quiz`. Lệnh này kiểm tra đủ câu, đủ mức sao, không trùng, rồi ghi `data/quiz_bank.json`.
3. Xuất bảng cho giáo viên duyệt: `python tools/quiz_bank/export_review_xlsx.py <tệp.xlsx>`. Thêm đường dẫn tới `quiz_bank.json` bản cũ để có trang liệt kê câu đã đổi.

## 3. Mã nguồn

- `src/engine/QuizMode.mjs`: toàn bộ luật, là lớp phủ lên `GraphGameEngineCore`.
- `public/app/quiz.js`, `public/app/quiz.css`: giao diện. `main.js` chỉ gọi vào.
- Lệnh mới từ máy khách: `quiz:pick {star, lock}` để chọn và chốt mức sao, `quiz:answer {star, answerIndex, elapsedMs}` (`star: 0` là bỏ qua) và `quiz:expire` khi hết giờ.
- `tests/quiz_mode.test.mjs`: kiểm thử luật.
