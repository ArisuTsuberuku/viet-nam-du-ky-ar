# Bộ 12 nhân vật và bảng chọn nhân vật — 23/12/2026

Nhánh `claude/nhan-vat-lich-su`, đã ghép với main 4.8.0. Kiểm thử: `npm test` 119/119, kiểm toán khối 3D và giấy phép đều đạt. Thêm 8 nhân vật lịch sử vào bốn nhân vật phổ thông đã có và làm phần chọn ở sảnh. Không đổi luật chơi, đồ thị bàn cờ.

## Đã làm

- **Tám người:** Trưng Trắc, Bà Triệu, Ngô Quyền, Lý Thường Kiệt, Trần Hưng Đạo, Lê Lợi, Nguyễn Trãi, Quang Trung. Mã dựng `scripts/nhan_vat/lich_su.py`, cùng bộ khớp với `nhan_vat.py`. Căn cứ trang phục: `docs/12-nhan-vat-lich-su-can-cu-trang-phuc.md`.
- **Bảng chọn ở sảnh** (`public/app/characterPicker.js`): 12 ô, có tên, năm sinh năm mất, tiểu sử ngắn, căn cứ trang phục. Máy nhớ lựa chọn lần trước. Ở phòng chờ vẫn đổi được.
- **Luật giữ chỗ ở máy chủ:** mỗi nhân vật một người dùng; bot đang giữ thì nhường. Sự kiện `player:character`, chỉ nhận khi ván chưa bắt đầu. Chạy cả ba kiểu chơi: trên máy, WebSocket, online.
- Chân dung tròn viền màu người chơi thay chấm màu ở danh sách người chơi. Ảnh chụp từ mô hình bằng `scripts/nhan_vat/chan_dung.mjs`.
- `scripts/nhan_vat/sdf.py`: gộp đỉnh trùng khi ghi tệp, sửa đường nối ảnh khi hoa văn lặp nhiều vòng.

## Số đo

| Nhân vật | Tam giác (trần 18.000) | KB (trần 360) |
|---|---|---|
| Trưng Trắc | 14.928 | 276 |
| Bà Triệu | 15.990 | 317 |
| Ngô Quyền | 17.614 | 322 |
| Lý Thường Kiệt | 16.860 | 358 |
| Trần Hưng Đạo | 17.700 | 347 |
| Lê Lợi | 16.400 | 307 |
| Nguyễn Trãi | 12.860 | 233 |
| Quang Trung | 17.710 | 315 |

`state_patch` phải dưới 2.048 byte nên máy chủ gửi nhân vật bằng số thứ tự (`char`), không gửi mã chữ. Thứ tự trong `data/characters.json` vì vậy phải khớp `CHARACTER_IDS`; `tests/nhan_vat.test.mjs` canh việc này.

## Còn lại

- Thầy duyệt danh sách và hình; giáo viên Lịch sử duyệt `bio`, `costume`.
- Kiểu mừng trang nghiêm (`cheer: "salute"`) đã khai cho 8 người, chờ thêm động tác trong `characters3d.js`.
- Chưa thử trên điện thoại thật.
