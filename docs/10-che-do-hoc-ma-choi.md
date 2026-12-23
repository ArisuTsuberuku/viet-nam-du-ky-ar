# Chế độ "Học mà chơi": trả lời câu hỏi thay tiền

Bật ở sảnh, chọn mức lớp và độ dài ván. Ván thường không đổi luật.

## 1. Luật chơi

| Tình huống | Ván thường | Học mà chơi |
|---|---|---|
| Dừng ở ô chưa có chủ | Mua hoặc đấu giá bằng Xu | Cả bàn đọc thẻ tư liệu, mỗi người tự chọn câu 1, 2 hoặc 3 sao. Đúng câu nhiều sao nhất được đất, không tốn Xu |
| Bằng số sao | | Người vừa dừng ở ô, rồi người ít đất hơn, rồi thứ tự lượt |
| Đúng nhưng không được đất | | Thưởng 30 Xu |
| Dừng ở đất người khác, ô thuế | Trả đủ | Đúng câu 1, 2, 3 sao giảm 10, 50, 100 Xu. Sai thì nộp đủ, không phạt thêm. Chủ đất luôn nhận đủ, ngân hàng trả thay phần giảm |
| Thẻ bắt nộp Xu | Nộp đủ | Trả lời câu của thẻ, đúng thì giảm theo số sao |
| Thẻ cho Xu | Nhận đủ | Đúng nhận đủ, chưa đúng nhận một nửa |
| Mua đứt, đấu giá phá sản | Có | Không có. Đất của người phá sản trở lại bàn cờ |

Vốn 400 Xu, qua Khởi Hành 50 Xu, giá xây gấp 3 lần. Ván 8 vòng cho một tiết học, hoặc 24 vòng.
Chơi qua mạng có 90 giây cho mỗi lượt hỏi. Tốc độ trả lời không tính điểm.

Đáp án chỉ rời máy chủ sau khi mọi người đã chốt. Chơi một mình trên máy thì tệp câu hỏi nằm trong trình duyệt, người biết kĩ thuật có thể mở xem.

## 2. Sửa bộ câu hỏi

1. Sửa các tệp chữ trong `tools/quiz_bank/`. Mỗi câu có mã bài, ví dụ `7S11` là lớp 7, Lịch sử, Bài 11 sách Kết nối tri thức (`D` là Địa lí). Câu không bám bài cụ thể ghi nhãn: `+doc` đọc tư liệu, `+gdcd` tích hợp GDCD, `+dp` hiểu biết địa phương. Mục lục sách ở `tools/quiz_bank/sgk_lessons.json`; trường dùng bộ sách khác thì thay tệp này và sửa mã bài.
2. Chạy `npm run build:quiz`. Lệnh này kiểm tra đủ câu, đủ mức sao, không trùng, rồi ghi `data/quiz_bank.json`.
3. Xuất bảng cho giáo viên duyệt: `python tools/quiz_bank/export_review_xlsx.py <tệp.xlsx>`. Thêm đường dẫn tới `quiz_bank.json` bản cũ để có trang liệt kê câu đã đổi.

## 3. Mã nguồn

- `src/engine/QuizMode.mjs`: toàn bộ luật, là lớp phủ lên `GraphGameEngineCore`.
- `public/app/quiz.js`, `public/app/quiz.css`: giao diện. `main.js` chỉ gọi vào.
- Lệnh mới từ máy khách: `quiz:answer {star, answerIndex}` (`star: 0` là bỏ qua) và `quiz:expire` khi hết giờ.
- `tests/quiz_mode.test.mjs`: kiểm thử luật.
