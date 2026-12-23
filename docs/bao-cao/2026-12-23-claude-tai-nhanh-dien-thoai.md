# Tải game nhanh hơn trên điện thoại (gói 2) — 23/12/2026

Nhánh `claude/tai-nhanh-dien-thoai`, dựa trên main `8532b61` (v4.7.0). Không đổi luật chơi, máy chủ, đồ thị bàn cờ.

## Số đo trước và sau

Đo bằng Chromium trên máy chủ giả lập (HTTP/2, brotli cho tệp chữ), chặn băng thông, tắt phần vẽ để chỉ tính thời gian tải và giải nén. Chưa đo trên điện thoại thật.

| Mục | Trước | Sau |
|---|---|---|
| Khối 3D trong gói web | 44,4 MB | 18,7 MB |
| Dữ liệu tải cho tới khi yên mạng ở bàn chơi | 11,9 MB | 6,8 MB (bản nhẹ 6,3–6,5 MB) |
| Mạng 9 Mbps: mở trang tới lúc bàn chơi sẵn sàng | 6,5 giây | 4,1 giây |
| Mạng 9 Mbps: tải xong cả phòng và mọi ô chức năng | 11,5 giây | 7,7 giây |
| Mạng 1,6 Mbps: bàn chơi sẵn sàng | 29,2 giây | 15,6 giây |
| Mạng 1,6 Mbps: tải xong hết | 61,0 giây | 36,6 giây (bản nhẹ 33,8) |
| Ảnh trên GPU khi có 3 tỉnh cấp 3 | 490 | 277 |

So 124 khối gốc và khối nén ở cùng góc máy: lệch trung bình lớn nhất 0,05/255, không điểm ảnh nào lệch quá 40/255. Bản nhẹ ít hơn 34% tam giác.

## Cách làm

- `tools/nen_glb.mjs`: nén Meshopt lúc đóng gói web. **Tệp gốc trong `public/models/` không đổi**, nên Blender, script chụp thẻ và kiểm toán vẫn dùng như cũ; khối mới dựng lại tự được nén.
- 41 ảnh vân có mặt ở từ hai khối trở lên (gạch, ngói, lá, đá...) tách ra `models/chung/`, tải một lần và lên GPU một lần.
- `tools/build_gh_pages.mjs`: rút gọn three.js, chèn `modulepreload`, ghi mã nội dung vào danh mục khối để trình duyệt không dùng bản cũ.
- `public/app/scene3d.js`: hàng đợi tải theo ưu tiên: bàn cờ và quân cờ, khối vừa mua, khối ô sắp tới, ô chức năng gần quân cờ, rồi phòng và ô xa. Quân cờ bắt đầu đi thì khối của ô đích được tải trước.
- `public/app/deviceTier.js`: Android từ 4 GB RAM trở xuống, mạng 2G/3G hoặc bật tiết kiệm dữ liệu thì dùng bản nhẹ. Thử tay bằng `?ban=nhe` hoặc `?ban=day`.
- Bản nhẹ giữ nguyên lưới tượng người. Lần thử đầu tiên làm mất vài hàng mộ ở nghĩa trang Trường Sơn, nên đã tắt việc bỏ vật nhỏ.

## Lưu ý khi phát hành

- Cần `npm install --include=dev` (thêm `meshoptimizer`, `esbuild`). Thiếu thì gói vẫn đóng bằng tệp gốc và in cảnh báo.
- Chạy `node src/server/index.mjs` trên máy vẫn dùng tệp gốc chưa nén.

## Còn lại

- `public/assets/materials/` (khoảng 2 MB lúc vào bàn) giờ là phần nặng nhất, thuộc phạm vi `stage3d.js` nên chưa đụng.
- `vercel.json` cho đệm `/models` 1 ngày. Tệp khối đã có mã nội dung trong địa chỉ nên có thể tăng lên 1 năm cho `models/landmarks`, `models/specials`, `models/nhe`, `models/chung`.
