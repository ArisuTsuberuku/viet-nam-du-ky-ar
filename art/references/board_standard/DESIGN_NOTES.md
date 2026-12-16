# Ghi Chú Tham Chiếu Bàn Cờ Tiêu Chuẩn — Chặng M2 (`Monopoly Việt 3D v4.1.1`)

Bộ 4 ảnh tham khảo chuẩn được lưu tại `art/references/board_standard/` làm thước đo đối chiếu cho script Blender `scripts/blender/build_tabletop_board_56.py` và renderer WebGL `public/app/scene3d.js`:

1. **`monopoly2024_topdown.jpg` — Góc nhìn Top-Down tổng thể (*Ubisoft Monopoly 2024*):**
   - Bàn chơi đặt trên **mặt bàn gỗ sồi ấm rộng**, xung quanh `4` cạnh đặt **`4` Playmat** gom tiền giấy và thẻ sở hữu gọn gàng.
   - Bàn cờ là **hình vuông chuẩn `4` góc vuông**, mỗi cạnh chữ & giá tiền của từng ô **xoay đều hướng ra ngoài cạnh tương ứng** để người chơi ngồi phía nào đọc thuận mắt phía đó.
   - **Chip Avatar chủ sở hữu** gắn gọn ngoài mép ô thay vì đè lên chữ hoặc mặt đất.

2. **`monopoly2024_perspective.jpg` — Góc nhìn chéo không gian sống & Nhà Tù 2 khu:**
   - Góc **Nhà Tù** phân chia rõ rệt **Ô vuông song sắt góc trong** (*Trong Tù*) và **Dải chữ L bên ngoài** (*Thăm Tù / Thăm Di Tích*), hoàn toàn không chồng lấn quân cờ.
   - Lòng giữa bàn cờ là mô hình **địa hình 3D sống động** nằm lọt gọn bên trong khung bàn, thấp vừa tầm để không che khuất dãy ô phía sau.

3. **`monopoly2024_front.jpg` — Góc nhìn chính diện & Khoảng sáng đọc thông tin:**
   - Nền ô đất sáng tương phản rõ với thanh màu cụm và dòng chữ + giá tiền rõ nét ngay cả từ góc nhìn nghiêng thấp của người chơi.

4. **`rokr_fortune_quest.jpg` — Kết cấu gỗ & Lồng Kính Cơ Khí (*ROKR Fortune Quest EGM01*):**
   - Hộp tủ bàn bằng gỗ hai tông màu ấm + gờ viền đồng thau + hành lang vòm cột + hốc trưng bày **Lồng Kính phát sáng** tại Dải Trong (`socketPos`) của các ô đất đạt cấp Kỳ quan (`Stage 3`), Sân bay và Điểm Cực; trung tâm kết nối vòng xoay **Trống Đồng 14 ô**.

---

## Quy chuẩn kích thước khớp `data/board_graph.json v4.1.1` (`15×15`, `56` ô)
- `TABLETOP_SURFACE`: mặt bàn gỗ rộng `128 × 128`, dày `1.8` (`z = -3.6..-1.8`).
- `PLAYMATS_4_SIDES`: `4` tấm Playmat (`26 × 10.5`) đặt ở tọa độ ngoài `±33.5` theo `4` cạnh Nam/Tây/Bắc/Đông.
- `BOARD_CABINET_56`: hộp tủ vuông `52.8 × 52.8` (`±26.4`), lòng biển trong `38 × 38` (`±19.0`), hành lang vòm cột ROKR `4` mặt + dải LED vàng ấm.
- `56` khay ô: `4` góc vuông `6.4 × 6.4` tại `(±22.2, ±22.2)` và `52` ô cạnh `2.923 × 6.4` phân tách chuẩn `3` dải (`28%` Dải Trong `socketPos`, `38%` Dải Giữa `trackPos`, `34%` Dải Ngoài `textPos`) + Chip chủ sở hữu tại `chipPos` (`±25.85`).
- `JAIL_CON_DAO_CELL`: đặt trên Góc `14` (`-22.2, +22.2`) tại vùng góc trong `jailCellPos` (`-21.3, +21.3`) với nền cam + song sắt 3D thật, tách rời dải chữ L `jailVisitPos` (`-23.7, +23.7`).
