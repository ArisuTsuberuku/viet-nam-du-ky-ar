# Dựng lại 10 khối tượng đài theo ảnh thật (22/12/2026)

**Người làm:** Claude (Cowork). **Yêu cầu của Thầy Linh:** các bức tượng vẫn kém và sai nhiều so với thật, cần dựng lại phần khó.

**Trạng thái:** đã thay trong thư mục dự án, bản cũ còn đủ ở `archive/2026-12-22-tuong-cu/`. **Chưa build `dist-pages`, chưa đưa lên web; chờ Thầy duyệt.**

## 1. Vì sao tượng cũ sai

Hàm `create_sculpted_figure_group_hd` ghép người từ ống, cầu và hộp. Cách này không tạo được vai, nếp áo, bàn tay và khuôn mặt, nên chỉnh tham số bao nhiêu cũng vẫn ra hình khối. Vì vậy tôi đổi cách làm thay vì chỉnh tiếp.

## 2. Cách làm mới

1. Dùng cơ thể người đúng giải phẫu (MakeHuman, CC0), đặt tư thế theo ảnh thật.
2. May quần áo rồi mô phỏng vải để có nếp gấp thật.
3. Tạc thành khối chi tiết, giảm lưới, giữ khoảng một phần tư số tam giác cho đầu, rồi nướng chi tiết vào normal map.
4. Dựng lại bệ và cảnh theo ảnh thật, gộp lưới để giảm số lần vẽ.

Mã nằm ở `scripts/blender/statue_sculpt/` (tạc tượng) và `scripts/blender/build_statue_scenes.py` (bệ và cảnh). Các hàm cũ trong `build_batch2`, `3a`, `3b`, `4`, `5` đã trỏ sang tệp mới, nên chạy lại batch không làm tượng cũ quay lại.

## 3. Số liệu

| Khối | Tam giác cũ | KB cũ | Tam giác mới | KB mới |
|---|---|---|---|---|
| `dien_bien_l3` | 5.968 | 158,4 | 9.289 | 420,5 |
| `dong_nai_l2` | 4.728 | 133,7 | 11.289 | 408,3 |
| `gia_lai_l2` | 5.600 | 194,8 | 11.256 | 397,3 |
| `hai_phong_l3` | 10.353 | 307,6 | 10.653 | 397,5 |
| `lai_chau_l3` | 5.566 | 154,4 | 10.781 | 425,0 |
| `lang_son_l2` | 4.696 | 193,1 | 8.698 | 438,1 |
| `nghe_an_l2` | 4.020 | 138,3 | 9.356 | 288,3 |
| `phu_tho_l2` | 8.002 | 279,6 | 11.981 | 436,5 |
| `quang_ngai_l3` | 5.229 | 163,7 | 8.069 | 374,6 |
| `tay_ninh_l3` | 4.456 | 122,3 | 11.911 | 344,8 |

Giới hạn là 12.000 tam giác và 450 KB. Mỗi khối còn 11–19 lưới, trước đây 37–97. Tổng dung lượng 10 khối tăng khoảng 2,0 MB vì có thêm normal map.

## 4. Đã kiểm tra

- `audit_glb.mjs`: 10/10 tệp đạt.
- Nạp cả 10 khối bằng Three.js 0.187 của dự án: hiển thị đúng, không có lỗi.
- So từng khối với ảnh thật và bản cũ.
- Trên máy MSI: `audit_glb` đạt toàn bộ, `audit_licenses --allow-pending` đạt 232/232 hồ sơ, `npm test` đạt 102/102.
- `build_statue_scenes.py` chạy được bằng Blender 5.1 trên máy MSI, ra đủ 10 khối. Bộ tạc tượng `statue_sculpt/` cũng đã chạy đủ 10 khối trên máy MSI qua `run.py`, số tam giác và kích thước khớp với bản đang dùng (lệch dưới 1%).

## 4b. Dựng lại lần hai `lang_son_l2`

Thầy Linh yêu cầu kiểm tra thêm các góc khác của đá Tô Thị và thành nhà Mạc. Bản đầu chỉ dựa vào vài ảnh nên sai ở mặt sau và ở cổng thành. Bản này đối chiếu khoảng 30 ảnh:

- Đá Tô Thị: đo lại đường viền, tách đầu, ngực, con và váy thành các phần riêng, mỗi phần có cỡ phiến đá riêng.
- Cổng thành: vòm cung, ụ giữa cao hơn, lỗ châu mai xuyên qua tường, bậc thang có lan can phía ngoài, đường lát đá và cây cau phía trong.
- Hai cánh tường leo theo sườn núi.

Cách làm chung cho các khối sau này: [`docs/09-huong-dan-tac-tuong-3d-chi-tiet.md`](../09-huong-dan-tac-tuong-3d-chi-tiet.md).

## 4c. Dựng lại lần hai `phu_tho_l2`

Bản đầu chưa có ảnh thật nên sai dáng: tay phải giơ ra trước, bệ là khối hộp. Bản này làm theo hai ảnh Thầy Linh gửi.

- Tượng: tay phải buông xuôi, ngón trỏ chỉ xuống, đầu cúi, chân trái bước nhẹ, có khối cuộn sóng sau chân. Bệ là khối đá đẽo có nước chảy ra phía trước và biển đồng ở mặt bên.
- Đồi Ông Tượng: sân tròn lát cánh hoa màu cam đất, lan can hoa văn, bậc thang rộng có cờ.
- Đập: mái đá đổ thoải có chữ "THỦY ĐIỆN HÒA BÌNH", tràn 6 cửa van đỏ, hàng cửa xả đáy, máng xả loang nâu, cẩu trục cam, vách đá lộ ở vai phải.
- Chưa làm giống: biểu trưng EVN trên mái đập (cố ý bỏ vì là nhãn hiệu) và ô sọc chéo sẫm ở mặt trước bệ (ảnh quá nhỏ, không rõ là gì).

## 5. Còn phải xem lại

- **Ba tượng Bác Hồ** (`nghe_an_l2`, `lai_chau_l3`, `phu_tho_l2`): cần Thầy duyệt khuôn mặt và dáng trước khi phát hành.
- Khuôn mặt ở các cụm nhiều người là khuôn mặt chung, không phải chân dung của từng tượng thật.
- Các khối hạng D còn lại, không phải tượng (`dong_thap_l1`, `ha_tinh_l3`, `cao_bang_l2`) đã dựng lại sau đó: [`2026-12-22-claude-dung-lai-4-khoi.md`](2026-12-22-claude-dung-lai-4-khoi.md).

## 6. Khôi phục bản cũ

Chép tệp trong `archive/2026-12-22-tuong-cu/` về đúng chỗ (`models/` → `public/models/landmarks/`, `previews/` → `art/previews/landmarks/`, `scripts/` → `scripts/blender/`, `data/` → `data/`).

## Đề xuất thay đổi so với bản gốc

Không đổi luật chơi, giá tiền hay thẻ bài. Chỉ thay mô hình, ảnh xem trước, hồ sơ giấy phép và số liệu của 10 khối.
