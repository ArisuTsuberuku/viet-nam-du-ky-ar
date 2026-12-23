# Bàn in A1, A3 và trang quét AR chạy thử (23/12/2026)

**Người làm:** Claude. **Căn cứ:** gói 5 của kế hoạch nâng cấp, các mục `RV-025`, `RV-026`, `RV-031` và phần bản in của `RV-024`.

**Trạng thái:** nằm ở nhánh `ban-in-va-ar-thu`. Trang `/ar` không có trong bản web chính, chờ Thầy Linh đồng ý. Chưa in thật, chưa thử trên điện thoại thật.

## 1. Đã có gì

| Phần | Tệp in | Nội dung |
|---|---|---|
| Bàn chơi | `vn34-ar-board-ban-choi-{A1,A3}-B1.pdf` | Bàn vuông 570 mm (A1) hoặc 285 mm (A3), 56 ô, bản đồ địa hình có Hoàng Sa, Trường Sa, vòng quay, 8 mốc quét; dải dưới có mã QR, cách chơi, thước 100 mm, ghi công |
| Thẻ | `vn34-ar-board-the-{A1,A3}-B1.pdf` | 108 lá 63 × 88 mm, in hai mặt, lật theo cạnh ngắn: 42 thẻ sở hữu, 40 thẻ Hành Trình và Lễ Hội, 14 thẻ vật phẩm, 4 thẻ hướng dẫn, 8 thẻ trống để học sinh tự viết |
| Xu | `vn34-ar-board-xu-{A1,A3}-B1.pdf` | 192 đồng xu đường kính 30 mm, đủ chia 1500 Xu cho mỗi người |

Lệnh xuất, chạy được trên máy có Chrome hoặc Edge, không cần cài thêm thư viện:

```powershell
node tools/export_print_board.mjs --size A1
node tools/export_print_board.mjs --size A3 --png
```

Tệp ra ở `dist-print/` (không đưa lên git). Chữ, giá, màu và vị trí ô đọc thẳng từ `data/board_graph.json`, nên đổi giá trong game rồi chạy lại là bản in đổi theo. Ảnh khối ở `art/print/khoi/` thì phải chụp lại khi mô hình 3D thay đổi (`scripts/cards/chup_khoi.py`, rồi `tools/print/hero_images.py`).

## 2. Kiểm tra bản in

- Cỡ trang đọc từ PDF đúng 594 × 841 mm và 297 × 420 mm. Ảnh nhỏ nhất đạt 300 dpi, chữ và mốc là nét vector, phông Be Vietnam Pro nhúng đủ.
- Mã QR đọc được từ bản kết xuất, dẫn tới `https://vietnamduky.vercel.app/ar?b=B1`.
- `tests/ar_print_board.test.mjs` 8/8: đủ 56 ô, ô cách nhau ít nhất 2 mm trên A1, mốc không đè lên phần khác, chữ không tràn, đủ 108 thẻ, mọi mô hình trên bản in được phép dùng thương mại.

## 3. Chọn cách nhận bàn

So trên 90 khung hình dựng bằng máy tính từ bản in A3 (cách 30 đến 100 cm, nghiêng, tối, mờ, tay che). Đây chưa phải số đo trên điện thoại thật.

| | Mốc ô vuông (js-aruco2, MIT) | Nhận ảnh bàn (MindAR 1.2.5, MIT) |
|---|---|---|
| Khung hình đặt đúng cả 56 ô | 81 % | 49 % |
| Lệch ô (trung vị) | 0,3 mm | 1,9 mm |
| Tải thêm (đã nén) | 21 KB | 373 KB |

Kết luận: dùng mốc ô vuông. Ở 30 và 60 cm mốc ô vuông đúng từ 94 % trở lên, càng xa càng giảm, nên hướng dẫn in trên bàn ghi 40 đến 70 cm.

## 4. Trang quét `/ar`

- Mở camera, nhận bàn, dựng công trình lên các ô gần tâm nhìn (tối đa 14 ô một lúc cho nhẹ máy), chạm ô để đọc thông tin và xem ba bậc, quay trống đồng ảo cùng bộ tính bi lăn với game chính (`public/ar/drum.js`), bi dừng đúng ô có số được báo.
- Mất dấu bàn quá 1 giây thì chuyển sang bàn 3D xem bằng tay. Không có camera vẫn xem được bàn 3D.
- Mở trong Zalo, Facebook thì nhắc mở bằng trình duyệt và có nút chép địa chỉ. Bản in cũ hơn trang web thì có thông báo.
- Hình camera chỉ xử lí trên máy, không gửi, không lưu; test số 8 chặn việc thêm mã gửi hình.
- Đã chạy thử bằng camera giả lập trên Chromium: công trình đặt đúng ô, chạm ô, quay trống, chuyển qua lại bàn 3D đều chạy, không có lỗi trang.

## 5. Học sinh cần đo

Thêm `do=1` vào địa chỉ trang (`/ar/?b=B1&do=1`) để hiện bảng đo. Bấm "Ghi một dòng" sau mỗi lần thử, "Chép bảng" rồi dán vào [`docs/khoi-nghiep/do-kiem-ar.csv`](../khoi-nghiep/do-kiem-ar.csv). Cột "lệch ô mm" phải tự đo bằng thước. Mục tiêu: 20 lần mỗi mức sáng, 3 mức sáng, trên 1 iPhone và 1 máy Android tầm trung.

## 6. Khác với đề bài trong sổ cái

- Bàn 570 và 285 mm thay vì 594 và 297 mm: máy in cần lề trắng và chỗ cho vạch cắt.
- 8 mốc nhỏ quanh bản đồ thay cho một mốc lớn ở tâm và 4 mốc góc: tay che một vài mốc vẫn còn mốc khác, và vòng quay được đặt ở giữa.
- Không có tệp `.mind` vì không chọn MindAR. Mã bản in nằm trong QR và `data/ar_board_spec.json`.
- Không có ô nhập hệ số tỉ lệ in: in to nhỏ đều thì AR tự khớp, chỉ khi hai cạnh lệch nhau mới sai ô. Hướng dẫn đo hai cạnh in ngay trên bàn.
- Trên khổ A3, ô vuông kiểm tra là 20 mm vì thiếu chỗ. Chỗ đặt chồng thẻ trên A3 nhỏ hơn lá thẻ, bàn ghi rõ là để thẻ cạnh bàn.

## 7. Còn vướng

1. Mã QR trên bản in chưa mở được cho tới khi `/ar` vào bản chính. Trong lúc thử, mở trang bằng link xem thử.
2. Chữ "Bạn có biết?" trên thẻ sở hữu lấy từ dữ kiện đã soát nguồn (`data/landmark_facts_verified.json`), giáo viên Sử – Địa chưa duyệt.
3. Mô hình sân bay có máy bay mang màu của Vietnam Airlines và Bamboo Airways. Mô hình được phép dùng, nhưng nhãn hiệu của hãng thì chưa xin phép; nên sơn lại trước khi bán.
4. Gói web chính đang ở 54,88 MB, sát ngưỡng 55 MB của công cụ đóng gói. Gộp nhánh nén khối 3D (`claude/tai-nhanh-dien-thoai`) trước thì còn khoảng 42 MB; trang `/ar` đã thử chạy được với khối nén đó.
