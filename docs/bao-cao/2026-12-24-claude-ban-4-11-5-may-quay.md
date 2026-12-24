# Bản 4.11.5: máy quay Theo dõi và POV chuyển cảnh mượt

Thầy Linh báo ngày 24/12/2026: chuyển góc nhìn giữa người chơi, vùng đất, vòng quay chưa mượt; ở POV, khi xoay máy thì tâm xoay chưa phải người chơi.

## Nguyên nhân

1. Máy quay và điểm nhìn chạy thẳng, mỗi thứ một tốc độ. Khi lên trên bàn quay, máy đi qua ngay phía trên điểm nhìn nên hình lật ngang trong vài khung hình.
2. Mỗi việc (chờ, đi, dừng, mua đất) có một góc riêng hơi khác nhau, nên máy bị giật qua lại dù người chơi đứng yên.
3. Đổi cảnh là lao đi ngay, hết giờ là đứng khựng. Bấm chọn một ô cũng làm máy dừng 3 giây.
4. Ở POV, điểm nhìn đặt trước mặt nhân vật 6,5 đơn vị, nên kéo xoay là xoay quanh khoảng trống đó.

## Cách sửa

- `public/app/cameraRig.js` (mới): mô tả máy quay bằng điểm nhìn, hướng, độ cao, khoảng cách. Đổi cảnh thì phần lệch tan dần theo đa thức bậc 5, liền cả vị trí, vận tốc, gia tốc. Đi xa thì lùi và nâng máy một nhịp, thời gian 0,6 đến 2,1 giây tuỳ quãng đường.
- Bàn quay, vùng đất, chồng thẻ: giữ hướng đang đứng, chỉ dời và nâng máy, không xoay ngang.
- Mọi việc của cùng một người chơi dùng chung một góc máy.
- POV: tâm nhìn là thân nhân vật. Kéo xoay thì xoay quanh nhân vật, nhân vật đi thì tâm đi theo. Góc tự chọn được giữ tới khi nhân vật di chuyển hoặc có cảnh mới; bấm lại nút POV để về góc mặc định.
- Bấm chọn ô không còn làm máy dừng. Thẻ rút bay bám theo máy quay.
- Màn hình dọc: lùi máy để bàn quay nằm trọn bề ngang.
- Đổi độ phân giải tự động đợi máy quay dừng.

## Số đo

Cùng một kịch bản (3 người: quay, đi, mua đất, rút thẻ, bay, ghim), 60 khung mỗi giây, đồng hồ ảo:

| | Theo dõi trước | Theo dõi sau | POV trước | POV sau |
|---|---|---|---|---|
| Tốc độ xoay hình lớn nhất (độ/giây) | 2.756 | 175 | 2.927 | 179 |
| Gia tốc xoay lớn nhất (độ/giây²) | 67.404 | 502 | 83.066 | 514 |
| Gia tốc máy lớn nhất (đơn vị/giây²) | 8.788 | 360 | 8.975 | 401 |

Kéo xoay ở POV: nhân vật đứng yên nằm đúng giữa khung ở mọi góc; đang đi thì lệch dưới 10% nửa bề ngang khung. Cả kịch bản (hai lượt đi, một chuyến bay) dài thêm 1,6 đến 2 giây trên 31 giây vì máy đi êm hơn.

`npm test` 174/174. Đã chơi thử ván với bot ở 1280×720 và 390×844 bằng trình duyệt giả lập. Chưa thử máy thật.
