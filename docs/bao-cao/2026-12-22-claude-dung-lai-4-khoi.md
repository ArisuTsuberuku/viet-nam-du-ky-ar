# Dựng lại 4 khối sai nhất theo ảnh thật (22/12/2026)

**Người làm:** Claude (Cowork). **Căn cứ:** Thầy Linh chọn phương án "Làm 4 khối sai nhất trước" của `RV-043`.

**Trạng thái:** đã thay trong thư mục dự án, bản cũ còn đủ ở `archive/2026-12-22-4-khoi-cu/`. **Chưa build `dist-pages`, chưa đưa lên web; chờ Thầy duyệt.**

## 1. Số liệu

| Khối | Tên | Tam giác cũ | KB cũ | Tam giác mới | KB mới |
|---|---|---|---|---|---|
| `quang_ninh_l3` | Hòn Trống Mái & Du Thuyền Vịnh Hạ Long | 4.918 | 156,4 | 11.737 | 444,1 |
| `cao_bang_l2` | Thác Bản Giốc 3 Tầng | 11.316 | 330,2 | 11.396 | 445,3 |
| `ha_tinh_l3` | Tháp Chuông & Đài Tưởng Niệm Ngã Ba Đồng Lộc | 5.556 | 327,1 | 10.769 | 444,3 |
| `dong_thap_l1` | Chùa Vĩnh Tràng | 9.224 | 386,6 | 11.834 | 416,8 |

Giới hạn là 12.000 tam giác và 450 KB.

## 2. Đã làm giống những gì

- **`quang_ninh_l3`:** hai hòn đo theo đường viền trong ảnh, mỏ chụm vào nhau, chân đá thắt lại do nước bào, vân phiến đứng, khe nứt lớn, cây bám trên đỉnh. Có thuyền buồm nâu cánh vàng, tàu trắng, đò nan.
- **`cao_bang_l2`:** thác chính ba tầng rộng dần, thác phụ bên trái, nhánh phải, hồ xanh ngọc giữa các tầng, rừng phủ sườn, núi đá vôi phía xa, bè tre chở khách.
- **`ha_tinh_l3`:** tượng đài Chiến thắng có ba nhân vật trên cột đá trắng và các cụm khói mây, tường phù điêu cong; tháp chuông bát giác 7 tầng 8 mái trên đồi thông; khu mộ 10 cô gái có bình phong mái đỏ; hồ nước, thảm cỏ, đường.
- **`dong_thap_l1`:** mặt tiền năm gian vòm nhiều cánh, hai khối đầu hồi, tường chắn mái khảm sứ, tháp nhỏ giữa nóc, cầu thang đôi, ba lớp mái ngói; tượng Di Lặc ngồi, tay phải cầm chuỗi hạt; hai cổng khảm sành; tháp bảy tầng.

## 3. Chỗ rút gọn hoặc chưa chắc

- **Cách xếp 10 ngôi mộ (6 trước, 4 sau)** đọc từ một ảnh chụp trên cao độ nét thấp, chưa có nguồn viết xác nhận. Cần Thầy hoặc học sinh kiểm lại.
- Trong từng khối Đồng Lộc và Vĩnh Tràng, các công trình được kéo gần nhau cho vừa sa bàn; khoảng cách và tỉ lệ giữa chúng không đúng thực địa.
- Tháp chuông được phóng to so với đồi để nhìn rõ.
- Chưa dựng tượng Phật nằm và tượng Phật đứng ở chùa Vĩnh Tràng vì hết ngân sách tam giác.
- Khuôn mặt ba nhân vật ở Đồng Lộc là khuôn mặt chung, không phải chân dung.
- Mặt sau chùa Vĩnh Tràng không có ảnh, đang dựng theo suy đoán.
- `art/references/landmarks/quang_ninh_l3` không có ảnh hòn Trống Mái, và `cao_bang_l2/ref_01` chụp từ phía Trung Quốc. Nên thay ảnh tham chiếu.

## 4. Kiểm tra

Đã chạy trên máy MSI ngày 22/12/2026, sau khi thay tệp mới vào thư mục dự án:

| Kiểm tra | Kết quả |
|---|---|
| `audit_glb.mjs` | 122 mục PASS, mã thoát 0. Cả 4 khối dưới 12.000 tam giác và 450 KB |
| `audit_licenses.mjs --allow-pending` | PASS, mã thoát 0. Vẫn còn 93 mục `commercialOk=false` có từ trước |
| `npm test` | 102/102 đạt |
| Tạc lại 4 khối bằng Blender 5.1 (`run.py -- statue …`) | Mã thoát 0 |
| Dựng lại 4 cảnh bằng Blender 5.1, xuất ra thư mục thử | Mã thoát 0, số tam giác và dung lượng trùng với tệp đang dùng |

- `cao_bang_l2` in cảnh báo `CHECK` khi dựng cảnh vì 445,3 KB vượt ngưỡng nhắc 445 KB trong script. Giới hạn thật là 450 KB nên vẫn đạt, nhưng gần như không còn chỗ để thêm chi tiết.
- Lần tạc lại chỉ ghi vào thư mục làm việc `statue_work`, không ghi đè `art/statues/`. Chưa so từng điểm ảnh giữa hai lần tạc.
- Chưa build `dist-pages`, chưa đẩy GitHub, chưa đưa lên web, chưa thử trên điện thoại thật.

## 5. Chạy lại

```powershell
& $B --python-exit-code 1 -b -P scripts/blender/statue_sculpt/run.py -- textures
& $B --python-exit-code 1 -b -P scripts/blender/statue_sculpt/run.py -- all quang_ninh_l3 cao_bang_l2 ha_tinh_l3 dong_thap_l1
```

Chỉ sửa cảnh, không tạc lại: thay `all` bằng `scene`.

## 6. Khôi phục bản cũ

Chép tệp trong `archive/2026-12-22-4-khoi-cu/` về đúng chỗ (`models/` → `public/models/landmarks/`, `previews/` → `art/previews/landmarks/`, `scripts/` → `scripts/blender/`, `data/` → `data/`).

## Đề xuất thay đổi so với bản gốc

Không đổi luật chơi, giá tiền hay thẻ bài. Lời giới thiệu trong `data/landmarks_lore.json` về tháp chuông Đồng Lộc đang ghi "tám tầng hình búp sen"; đề xuất sửa thành bảy tầng, tám mái (`RV-044`), chưa tự sửa.
