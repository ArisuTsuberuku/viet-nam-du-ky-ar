# Bàn in A1 đến A4 và trang quét AR chạy thử (23/12/2026, thêm A2 và A4 ngày 24/12)

**Người làm:** Claude. **Căn cứ:** gói 5 của kế hoạch nâng cấp, các mục `RV-025`, `RV-026`, `RV-031` và phần bản in của `RV-024`.

**Trạng thái:** Thầy Linh duyệt ngày 24/12/2026, trang `/ar` nằm trong bản web chính và có lối vào ở trang chủ. Chưa in thật, chưa thử trên điện thoại thật.

## 1. Đã có gì

| Phần | Tệp in | Nội dung |
|---|---|---|
| Bàn chơi | `vn34-ar-board-ban-choi-{A1,A2,A3,A4}-B1.pdf` | Bàn vuông 570 mm (A1), 399 mm (A2), 285 mm (A3) hoặc 199,5 mm (A4, kèm tờ hướng dẫn thứ hai), 56 ô, bản đồ địa hình có Hoàng Sa, Trường Sa, vòng quay, 8 mốc quét; dải dưới có mã QR, cách chơi, thước 100 mm, ghi công |
| Thẻ | `vn34-ar-board-the-{A1,A2,A3,A4}-B1.pdf` | 108 lá 63 × 88 mm, in hai mặt, lật theo cạnh ngắn: 42 thẻ sở hữu, 40 thẻ Hành Trình và Lễ Hội, 14 thẻ vật phẩm, 4 thẻ hướng dẫn, 8 thẻ trống để học sinh tự viết |
| Xu | `vn34-ar-board-xu-{A1,A2,A3,A4}-B1.pdf` | 192 đồng xu đường kính 30 mm, đủ chia 1500 Xu cho mỗi người |

Lệnh xuất, chạy được trên máy có Chrome hoặc Edge, không cần cài thêm thư viện:

```powershell
node tools/export_print_board.mjs --size A1
node tools/export_print_board.mjs --size A2
node tools/export_print_board.mjs --size A3 --png
node tools/export_print_board.mjs --size A4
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

- Lối vào: nút "Quét bàn in bằng camera (AR)" ở sảnh trang chủ, hoặc mã QR trên bàn in.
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

1. Mã QR trên bản in mở thẳng trang `/ar` của bản web chính từ 24/12/2026, chưa thử quét bằng điện thoại thật.
2. Chữ "Bạn có biết?" trên thẻ sở hữu lấy từ dữ kiện đã soát nguồn (`data/landmark_facts_verified.json`), giáo viên Sử – Địa chưa duyệt.
3. Mô hình sân bay có máy bay mang màu của Vietnam Airlines và Bamboo Airways. Mô hình được phép dùng, nhưng nhãn hiệu của hãng thì chưa xin phép; nên sơn lại trước khi bán.
4. Trang `/ar` tính vào dung lượng gói web (khoảng 46 MB, ngưỡng 55 MB).

## Bổ sung 24/12: khổ A4 và A2

Thầy Linh yêu cầu có bản in từ A4 đến A2. Bốn khổ dùng chung một bản vẽ và chung mốc quét, nên phiên bản vẫn là B1.

| Khổ | Cạnh bàn | Cự li quét ghi trên bàn | Ghi chú |
|---|---|---|---|
| A1 | 570 mm | 40 đến 70 cm | Đặt vừa hai xấp thẻ trên bàn |
| A2 | 399 mm | 50 đến 90 cm | Xấp thẻ để cạnh bàn |
| A3 | 285 mm | 40 đến 70 cm | Xấp thẻ để cạnh bàn |
| A4 | 199,5 mm | 25 đến 45 cm | Hai tờ: tờ 1 có bàn, cách quét, thước; tờ 2 có chú giải cụm tỉnh, cách quay, ghi công |

- Vạch cắt của mọi khổ cách mép giấy ít nhất 5 mm để máy in thường không mất nét (có kiểm thử).
- Thẻ (63 × 88 mm) và xu (30 mm) giữ nguyên cỡ thật ở mọi khổ, chỉ khác số lá trên một tờ: A4 xếp được 8 thẻ hoặc 40 xu.
- Nhận mốc khổ A4 trên khung hình dựng bằng máy tính, kể cả tối, loá, tay che 30%: đúng 18/18 khung ở 30 cm, 14/18 ở 45 cm, 11/18 ở 60 cm. Vì vậy bàn A4 ghi cự li 25 đến 45 cm. Chưa đo trên điện thoại và bản in thật.
- Trên A4, ô chỉ rộng khoảng 11 mm, chữ nhỏ nhất trên ô khoảng 3 đến 4 điểm. Khổ này hợp để thử quét AR hoặc phát cho từng học sinh, chưa hợp để chơi cả nhóm.
- Đã chụp lại 11 ảnh ô có khối 3D vừa sửa (4 sân bay, 3 điểm cực, Hà Nội, An Giang, Đồng Nai, Sơn La) và xuất lại cả bốn khổ, để bản in khớp với trò chơi.
- Sửa chữ tên trên nóc 4 sân bay: khối cũ cắt mất dấu của chữ Ấ, Ẵ, còn ảnh chụp thì chồng cả chữ mặt sau. Đã dựng lại khối (`san_bay.py`, số tam giác giữ nguyên), sửa `chup_khoi.py`, ghép lại 4 thẻ và 4 hình ô trong trò chơi.
- Ghi công trên bản in đã bỏ các mô hình máy bay của hãng thật, vì khối sân bay mới tự dựng bằng mã và máy bay chỉ mang tên địa danh. Dòng giấy phép của 4 sân bay và 3 điểm cực trong `data/asset_licenses.json` đã sửa theo.

## Bổ sung 24/12: thử thật trên điện thoại Android, bản in A4 đen trắng

Thầy Linh quét bằng điện thoại: trang nhận được bàn A4 in đen trắng, khối nằm đúng ô kể cả khi nhìn xéo từ cạnh bên. Thiếu hai thứ: chỉ thấy khoảng 14 khối, và quay xong không có nhân vật để đi.

- **Đủ 56 ô.** Trang cũ chỉ giữ 14 khối quanh giữa khung hình để nhẹ máy. Nay dùng bộ nạp chung với trò chơi (ảnh vân giống nhau chỉ lên GPU một lần), thu ảnh vân về 512, gộp các mảng chỉ có màu. Cả bàn tải khoảng 6 MB, 56 khối còn khoảng 750 lệnh vẽ thay vì hơn 1.000. Máy vẽ dưới 22 hình/giây ba giây liền thì trang tự hạ độ nét hình 3D.
- **Nhân vật** (`public/ar/players.js`): 1 đến 4 người, quay xong nhân vật đi từng ô đúng số bước; múi có sao thì giữ lượt; ô Lỡ Chuyến Phà đưa về Bến Phà Chờ Gió. Chạm một ô rồi bấm “Đặt … vào ô này” để chuyển quân khi thẻ yêu cầu. Tải lại trang vẫn nhớ chỗ đứng.
- **Cài đặt:** bật tắt riêng mô hình, bàn quay, nhân vật, thông tin khi chạm ô. Tắt bàn quay thì người chơi quay bằng bút và ghim rồi bấm số bước.
- Chưa làm trong AR: tiền, mua đất, luật chờ ở bến phà, nối phòng online.
- Đã thử bằng camera giả lập trên Chromium. Bản mới chưa thử lại trên điện thoại thật.

## Bổ sung 24/12, bản 4.12.0: chơi cả ván trên bàn in

Thầy Linh yêu cầu (11:49): mua đất, xây công trình, rút thẻ ngay trên bàn in, bàn giấy thay cho bàn gỗ của bản online.

- **Cách làm:** không viết luật riêng cho AR. Ván online chạy như cũ (luật, tiền, thẻ, phòng 2 đến 4 người, bot, Học mà chơi), chỉ đổi cách nhìn: hình camera làm nền, máy quay 3D đứng đúng chỗ camera điện thoại, phòng và bàn gỗ được cất đi. Nhân vật, nhà, biển chủ đất, xu, thẻ bay, bàn quay và mảnh tỉnh đã mua nằm trên giấy.
- **Mở:** ở sảnh bật “Chơi trên bàn in (AR)” rồi vào ván như thường; hoặc giữa ván vào Cài đặt; hoặc từ trang `/ar` (mã QR trên bàn in) chọn “Chơi cả ván”. Địa chỉ `?ban-in=1` bật sẵn nút ở sảnh.
- **Tuỳ chọn trong ván:** nhà và công trình, biển chủ đất, nhân vật, bàn quay, tỉnh đã mua nổi lên, xu và thẻ cạnh bàn, mưa nắng, bóng đổ. Máy nhớ lựa chọn.
- **Mất dấu bàn quá 1,2 giây:** tự về bàn 3D để ván không bị ngắt, có khung camera nhỏ để ngắm lại; thấy bàn thì trở về bàn giấy.
- **Nhiều người:** mỗi người mở cùng mã phòng trên điện thoại của mình và cùng nhìn một bàn giấy.
- Nhóm chơi bằng xu, thẻ giấy vẫn dùng trang `/ar` như cũ.
- Hình camera chỉ xử lí trên máy, không gửi, không lưu (`tests/ar_print_board.test.mjs` mục 9).
- **Mã:** `public/ar/tracker.js` (camera, dò mốc), `public/app/arMode.js` (ghép vào cảnh 3D), `public/app/arUi.js` và `ar.css` (nút, bảng công tắc). `scene3d.js` chỉ thêm chỗ móc, tắt AR thì mọi thứ như trước. Khi bật AR, hậu kỳ quầng sáng được bỏ qua.
- **Đã thử** bằng camera giả lập trên Chromium: nhiều vòng có người và bot, quay, đi, mua đất, đấu giá, rút thẻ; đặt sẵn nhà ba cấp ở nửa số tỉnh; mất dấu rồi thấy lại; tắt AR trở về đúng bàn 3D. **Chưa thử trên điện thoại thật**, nhất là độ mượt và độ nóng máy.
