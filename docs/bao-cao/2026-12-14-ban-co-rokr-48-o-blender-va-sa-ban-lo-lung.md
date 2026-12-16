# Báo Cáo Thiết Kế Lại Bàn Cờ ROKR 48 Ô (Blender 5.1.2), Trống Đồng 14 Ô & Sa Bàn 34 Tỉnh Nổi Lơ Lửng

> **Ngày hoàn thành:** 14/12/2026  
> **Người thực hiện:** Antigravity Orchestrator (Gemini 4 Neon High)  
> **Theo chỉ đạo của Thầy Vũ Hoàng Linh & kết quả dùng thử `RV-019`:** Tự do sáng tạo bàn cờ 48 ô chuẩn phong cách **ROKR Fortune Quest (EGM01)** bằng **Blender 5.1.2**, trung tâm là **Biển Đông + đất liền Đông Dương + Sa bàn Việt Nam 34 tỉnh**, cứ mỗi tỉnh được mua sẽ chuyển màu rực rỡ và **nhô lên lơ lửng trong không khí**, các ngôi nhà chuẩn Blender dựng gọn trong hốc ô đất và trên tỉnh nổi, kèm vòng xoay **Trống Đồng 14 ô** thay thế xúc xắc.

---

## 1. Kiến Trúc Tổng Thể Bàn Cờ ROKR 48 Ô (`board_rokr_48`)

### A. Kết cấu hộp gỗ – đồng thau 8 cạnh (`scripts/blender/build_rokr_board_48.py`)
1. **Thân hộp ROKR bát giác (`BOARD_CABINET`, `BOARD_TRIM_BRASS`, `COLONNADE_ARCHES`):**
   - Kích thước ngoài `50.4 × 50.4` đơn vị, vát 45° tại 4 góc (`cornerChamfer: 3.2`), đáy kín kết hợp rãnh lồng sân giữa (`courtyardSize: 36 × 36`), bậc hành lang nâng cao `ringRaise: 1.55` (`tileTopY: 2.05`), hốc nhà tụt chuẩn (`socketFloorY: 1.94`) và hàng cột vòm 3D bao quanh cả 4 cạnh + 4 góc.
   - Đã đục rỗng lõi `CABINET_WOOD_DARK` bên dưới mặt nước Biển Đông (`z, x ∈ [-18, +18]`) để không bao giờ che khuất hoặc cắt ngang sa bàn khi quan sát nghiêng.
2. **44 Ô cạnh + 4 Ô góc = 48 Node (`TILE_FRAMES_44`, `TILE_SOCKETS_44`, `CORNER_PLATFORMS_4`):**
   - Mỗi cạnh có đúng `11` ô (`edgeSlotsPerSide: 11`, chiều sâu `6.2`), khay viền đồng thau lồi nhẹ bảo vệ nhãn tên, hốc vuông khoét lõm chứa chính xác nhà `houses_kit.glb`.
   - 4 ô góc bát giác: **Khởi Hành** (Tây Bắc), **Điểm Cực Bắc — Lũng Cú** (Đông Bắc), **Trạm Đèo Ngang** (Đông Nam — ô nghỉ/an toàn mới bổ sung cho cân xứng hình vuông) và **Trạm Tây Nguyên** (Tây Nam).
3. **Khu Trung Tâm Biển Đông & Đất Liền (`CENTER_SEA_WELL`, `INDOCHINA_LANDMASS`, `HOANG_SA_CHART`, `TRUONG_SA_CHART`, `CARD_CHANCE_STACK`, `CARD_CHEST_STACK`):**
   - Lòng giếng Biển Đông rộng `36 × 36` đặt thấp gọn trong khung sân trong, phủ họa tiết sóng Đông Sơn mịn và giảm phản chiếu chói (`roughness: 0.44`, `clearcoat: 0.22`).
   - Khối đất liền Đông Dương (`INDOCHINA_LANDMASS`) ôm dải biên giới Tây – Bắc tạo bối cảnh địa lý liền mạch cho dải chữ S.
   - Hai ô khung chủ quyền **Q.đ. Hoàng Sa (TP. Đà Nẵng)** và **Q.đ. Trường Sa (tỉnh Khánh Hòa)** gắn cố định ở Biển Đông bằng khung đồng thau.
   - Hai chồng thẻ 3D **`? CƠ HỘI`** và **`♦ KHÍ VẬN`** đặt đối xứng hai bên Trống Đồng.

### B. Sa bàn 34 tỉnh sau sáp nhập 2025 nổi lơ lửng (`vietnam_provinces_34.glb`)
- Xuất từ dữ liệu ranh giới đơn giản hóa `data/vn_provinces_34_simplified.json` thành **34 mesh tách riêng (`PROV_<id>`)** với tâm pivot đặt đúng trung tâm từng tỉnh để client điều khiển độc lập vị trí Y, màu sắc, emissive và ngôi nhà mini.
- **Trạng thái chưa mua:** Màu đất trầm hòa hợp đất liền, nằm sát nền sa bàn.
- **Trạng thái đã mua / nâng cấp:** Tự động chuyển màu rực rỡ theo người chơi, **bay nổi lơ lửng lên độ cao trong không trung (`hoverY`)** có dao động nhịp thở nhẹ + bóng đổ mềm bên dưới, đồng thời gắn mô hình **nhà mini 3 cấp Blender** ngay trên đỉnh tỉnh nổi; khi cầm cố hạ thấp và phủ xám; khi phá sản trở lại trạng thái trầm.

### C. Bộ nhà chuẩn Blender (`houses_kit.glb`) & Trống Đồng 14 Ô (`bronze_drum_wheel.glb`)
- **`houses_kit.glb` (`2.988` tris, `85 KB`):**
  - `HOUSE_STAGE_1`: Nhà gỗ Việt cột hiên + mái ngói dốc + ống khói/bậc thềm.
  - `HOUSE_STAGE_2`: Biệt thự mái đôi chữ L / song lập tinh xảo.
  - `HOUSE_STAGE_3`: Bảo tháp / Kỳ quan đỉnh đồng phát sáng nhẹ (`MAT_GLOW_GOLD`).
  - Các biểu tượng chức năng riêng: `FUNC_AIRPORT_PLANE`, `FUNC_CHANCE_SCROLL`, `FUNC_CHEST_COFFER`, `FUNC_EXTREME_OBELISK`, `FUNC_CORNER_GATE`.
- **`bronze_drum_wheel.glb` (`4.392` tris, `98.8 KB`):**
  - Mâm xoay Trống Đồng Đông Sơn 14 ô quanh mặt trời 14 cánh ở tâm, kim chỉ đồng + bi thép lăn vào rãnh khe số (`7, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, BONUS, 3`), vành ngoài khắc 12 chim Lạc sải cánh.
  - Sửa đúng chuẩn **glTF UV (`flipY = false`)** qua helper `makeGlbCanvasTexture` trong `public/app/scene3d.js`, đảm bảo mọi chữ số trên Trống Đồng, chữ `? CƠ HỘI`, `♦ KHÍ VẬN` và `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` hiển thị **thẳng chiều 100%, không bị lật dọc hay soi gương**.

---

## 2. Đề Xuất Thay Đổi So Với Bản Gốc & Đặc Tả 54 Node Trước Đây (Xin Thầy Duyệt)

Thực hiện **Gate 2** về tính minh bạch bản gốc, các điều chỉnh sau đã được triển khai để bàn vuông ROKR 48 ô cân bằng kinh tế và đạt cảm giác chơi tốt nhất:

| Hạng mục | Bản trước (54 Node / `data/board.json`) | Bản mới ROKR 48 Ô (`board_graph.json v3.0.0`) | Lý do kỹ thuật & Gameplay |
|---|---|---|---|
| **Số lượng & Hình dạng** | 54 Node đa nhánh chữ S, có 3 Ngã rẽ | **48 Node (13×13)** đi xuôi chiều kim đồng hồ: `34` tỉnh + `4` Điểm Cực + `4` Sân bay + `6` ô chức năng | Vừa khít chuẩn 11 ô/cạnh + 4 góc như mẫu ROKR Fortune Quest; đọc rõ mọi ô và toàn bản đồ cùng lúc ở `1366×768` mà không bị chồng nhãn hay đè đường cắt ngang đất liền (`RV-019`) |
| **Ô góc thứ 4 mới** | Không có ô góc Đông Nam riêng | Thêm **`tram_deo_ngang`** (*Trạm Đèo Ngang — An toàn*) ở góc Đông Nam (`node 24`) | Cân xứng 4 góc bàn vuông, bổ sung thêm điểm dừng an toàn nghỉ chân |
| **Cơ chế gieo bước** | Tung 2 xúc xắc (`2–12`) | **Vòng xoay Trống Đồng 14 ô** (`[7, 5, 9, 6, 11, 7, 4, 8, 6, 10, 7, 8, "BONUS", 3]`) | Thay xúc xắc bằng Trống Đồng trung tâm đúng ý Thầy; phân phối tập trung vùng `6–8`, ô `🥁 BONUS` cho đi bằng lần quay tiếp theo + thưởng 1 lượt thêm (tối đa 2 lần liên tiếp để chống lặp vô hạn) |
| **Lương Khởi Hành & Số vòng** | `passGoSalary: 1100`, `maxRounds: 20` | **`passGoSalary: 1750`**, **`maxRounds: 24`** | Do chu kỳ 1 vòng tăng từ `27.54` lên `43.73` bước (~6,2 lượt/vòng), tăng lương qua Khởi Hành và nâng trần `24` vòng giúp tốc độ mở sa bàn vẫn đạt **`29.56/34` tỉnh** và **`99.36%`** ván có `>= 5` Kỳ Quan Stage 3 |

*(Ghi chú: Engine `GraphGameEngine.mjs` vẫn giữ nguyên khả năng hỗ trợ ngã rẽ `JUNCTION_CHOICE` cho đồ thị đa nhánh thông qua dữ liệu nạp, không xóa bỏ tính năng cốt lõi).*

---

## 3. Kết Quả Kiểm Chứng Bằng Số & Trực Quan

### A. Kiểm toán 3D (`node scripts/audit_glb.mjs`) — **11 / 11 PASS (`0` vật liệu lạ)**
- `board_rokr_48.glb`: **`16.008 / 22.000` tris** | **`580.2 / 1500 KB`** | `11 MAT_*` chuẩn | Đủ node `BOARD_CABINET`, `COLONNADE_ARCHES`, `TILE_FRAMES_44`, `CENTER_SEA_WELL`, `INDOCHINA_LANDMASS`, `HOANG_SA_CHART`, `TRUONG_SA_CHART`...
- `vietnam_provinces_34.glb`: **`14.668 / 18.000` tris** | **`432.5 / 900 KB`** | Đủ `34` mesh `PROV_*`
- `bronze_drum_wheel.glb`: **`4.392 / 8.000` tris** | **`98.8 / 500 KB`** | `7 MAT_*` chuẩn
- `houses_kit.glb`: **`2.988 / 6.000` tris** | **`85 / 400 KB`** | `12 MAT_*` chuẩn

### B. Unit Tests & Socket (`node --test`) — **54 / 54 PASS (`245.72 ms`)**
- Toàn bộ 11 suite (`GĐ-2A`..`GĐ-2J`, `GĐ-4`) qua `tests/gd2_graph_engine.test.mjs`, `tests/gd2_room_socket.test.mjs`, `tests/gd4_ws_multiplayer.test.mjs`: **`54 pass, 0 fail, 0 skipped`**.
- Max-load `state_patch`: **`3.803 bytes`** (`< 4.096 bytes`); độ trễ xử lý `1.000` actions: **`13.89 ms`** (**`0.0139 ms/action < 5 ms`**).

### C. Mô phỏng kinh tế 10.000 ván (`node scripts/simulate_economy.mjs`) — **4 / 4 Gate-1 PASS**
- Chu kỳ trung bình 1 vòng: **`43.73` bước** (ngưỡng `38.0 – 50.0`)
- Thời lượng trung bình 1 ván: **`23.26` vòng/ván** (ngưỡng `12.0 – 24.5`)
- Trung bình tỉnh mở mô hình 3D (S1+): **`29.56 / 34` tỉnh** (ngưỡng `>= 20.0`)
- Trung bình Kỳ Quan (S3): **`11.42` kỳ quan** | Tỉ lệ ván có `>= 5` Kỳ Quan S3: **`99.36%`** (ngưỡng `>= 85.0%`)
- Cân bằng 4 ghế: **`25.10% / 24.62% / 25.04% / 25.24%`** (**chênh lệch chỉ `0.62% <= 6.0%`**)

### D. Kiểm thử Trình duyệt Thật (`http://localhost:3001`, viewport `1366×768`)
- **`0` lỗi console**, **`0 / 50` request HTTP thất bại**.
- HUD trên `.hud-top` cao **`32px`** nằm gọn **1 hàng duy nhất**, không che dock người chơi hay nút hành động bên dưới.
- Ảnh chụp cận cảnh & toàn cảnh `🌙 Đêm lễ hội` xác nhận: mọi số Trống Đồng 14 ô, chữ `? CƠ HỘI`, `♦ KHÍ VẬN`, `Q.đ. Hoàng Sa`, `Q.đ. Trường Sa` **thẳng chiều 100%**; 7/34 tỉnh đã mua nhô lơ lửng kèm nhà Blender; ánh sáng dịu, Biển Đông hết đốm chói trắng.
