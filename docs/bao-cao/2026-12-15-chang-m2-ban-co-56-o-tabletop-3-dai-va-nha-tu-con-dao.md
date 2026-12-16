# Báo Cáo Chặng M2 & Cân Bằng `v4.1.1`: Bàn Cờ Tabletop 56 Ô, 4 Playmat, 3 Dải Chống Che Chữ, Nhà Tù Côn Đảo 2 Khu & Quay Chọn Lượt Đầu

> **Ngày báo cáo:** 15/12/2026  
> **Người thực hiện:** Antigravity Orchestrator (`Gemini 4 Neon High`)  
> **Trạng thái cổng giai đoạn:** ✅ **Đạt 100% tiêu chí kỹ thuật Chặng M2 & `v4.1.1`** *(Chờ Thầy Vũ Hoàng Linh nghiệm thu trực quan và duyệt mở Chặng M3 — Đợt Mẫu Vàng 3D theo ảnh thật)*

---

## 1. Tổng Kết Các Quyết Định & Nâng Cấp Trong Phiên

### 1.1. Tinh chỉnh `v4.1.1`: Bỏ Thẻ Bù Đi Sau → Mỗi Người Quay Trống Đồng Chọn Lượt Đầu
Theo chỉ đạo mới nhất của Thầy:
- **Loại bỏ hoàn toàn `seatOrderCards`:** Toàn bộ 4 ghế đều khởi điểm công bằng **đúng `1.500k` VNĐ** và **`0` thẻ ưu tiên**, giữ đúng tinh thần Monopoly chuẩn.
- **Quay chọn thứ tự lượt đầu (`openingOrderRoll: true`):** Trong `GraphGameEngine.startGame()`, mỗi người chơi quay Trống Đồng chọn thứ tự giảm dần (có vòng quay phụ phân thắng bại khi hòa điểm). Kết quả được ghi vào `openingRolls` (gửi ngay trong `statePatch` đầu ván) và log rõ trên nhật ký diễn biến.
- **Sửa hướng xoay chữ `textRotBySide` trên 4 cạnh (`scripts/generate_board_graph.mjs`):**
  - Cạnh Nam (`side 2`): `0` · Cạnh Bắc (`side 0`): `Math.PI` · Cạnh Đông (`side 1`): `+Math.PI / 2` · Cạnh Tây (`side 3`): `-Math.PI / 2` — đảm bảo mọi ô quay mặt thẳng ra phía người chơi ngồi tại cạnh tương ứng khi áp `rotation.y = node.layout.textRotY`.

### 1.2. Kết Quả Kiểm Tra Blender & MCP Trên Máy `HOANGLINH-PC`
- **`D:\Blender\blender.exe`:** Phiên bản **`Blender 5.1.2`** (build `2026-05-19`), chạy headless tạo `.glb` và audit ổn định.
- **`cad_cad / blender_studio_render`:** **Đang kết nối & hoạt động tốt** (render Cycles kiểm chứng trực quan trước khi chạy trình duyệt).
- **`uvx.exe` & `ahujasid/blender-mcp` (cổng TCP `127.0.0.1:9876`):**
  - File `C:\Users\ADMIN\.local\bin\uvx.exe` **đã có trên máy** (`Test-Path -> True`), nhưng thư mục `C:\Users\ADMIN\.local\bin` **chưa nằm trong `PATH` hệ thống** (`uvx_on_path: false`).
  - Cổng **`127.0.0.1:9876`** hiện vẫn trả về **`ECONNREFUSED`** do add-on `blender-mcp` chưa được nhấn kết nối trong giao diện Blender GUI. *(Chặng M2 đã dùng `Blender 5.1.2` + `cad_cad/blender_studio_render` hoàn thiện toàn bộ mô hình và render kiểm tra độc lập; trước khi sang M3 có thể bật nút `Connect to MCP server` trong Blender nếu muốn điều khiển live Viewport).*

---

## 2. Bộ Ảnh Tham Chiếu & Mô Hình Blender 56 Ô Chuẩn Tabletop

### 2.1. Kho Ảnh Tham Chiếu (`art/references/board_standard/`)
- `monopoly2024_topdown.jpg` (`344.953 B`), `monopoly2024_perspective.jpg` (`411.661 B`), `monopoly2024_front.jpg` (`25.375 B`), `rokr_fortune_quest.jpg` (`386.033 B`) và tài liệu đối chiếu `DESIGN_NOTES.md`.

### 2.2. Kiến Trúc `board_tabletop_56.glb` (`scripts/blender/build_tabletop_board_56.py`)
- **Kích thước chuẩn `15×15` (`data/board_graph.json v4.1.1`):**
  - Tủ bàn ngoài **`52.8 × 52.8`**, lòng biển giữa **`38 × 38`**, dải 56 ô sâu **`6.4`**, mặt đất đặt bàn gỗ sồi **`128 × 128`** (`TABLETOP_SLAB`, khảm đồng `TABLETOP_BRASS_INLAY`).
  - **4 Playmat (`PLAYMATS_4_SIDES`):** Bố trí cân xứng ở 4 cạnh ngoài (`±34.4`), đã tách mặt nỉ `PLAYMATS_FELT_PAD` và trải **UV xoay theo đúng hướng ngồi 4 phía** để hiển thị rõ vùng đặt `SỔ BẤT ĐỘNG SẢN` và `TIỀN MẶT (k VNĐ)`.
  - **4 Góc vuông chuẩn Monopoly (`6.4 × 6.4`):** `0` Khởi Hành (có Cổng Chào 3D + mũi tên đỏ tách khỏi pill), `14` **Nhà Tù Côn Đảo** có mô hình 3D `JAIL_CON_DAO_CELL` (*nền cam + hàng song sắt thép góc trong tách hẳn làn chữ L Thăm Di Tích*), `28` Trạm Dừng Nghỉ Cao Tốc, `42` Vào Tù Côn Đảo.
  - **52 Ô cạnh chia 3 dải + Chip ngoài (`0%` che chữ):**
    1. **Dải Trong (`28%`, `socketPos`):** Hốc khay đồng `TILE_SOCKETS_FLOOR/BRASS` chứa nhà 3 cấp (`HOUSE_STAGE_1..3`), Sân bay, Cột cờ Cực & Lồng kính ROKR (`_createGlassDomeShowcase`).
    2. **Dải Giữa (`38%`, `trackPos`):** Làn đường đá kem trống thoáng (`createTrackLaneTexture`) dành riêng cho quân cờ đứng & di chuyển.
    3. **Dải Ngoài (`34%`, `textPos`):** 1 dải màu cụm đơn sắc nét phía trên + tên tỉnh đậm + bảng giá (`createOuterTextStripTexture`), xoay đều hướng ra ngoài theo `node.layout.textRotY`.
    4. **Gờ Ngoài (`chipPos`):** Gắn **Chip Chủ Sở Hữu** (`P1•ĐẤT` / `P2•S1..3` / `CẦM CỐ` kèm đèn LED cạnh).
- **Thông số kiểm toán `board_tabletop_56.glb`:** **`16.816 / 36.000 tris`** · **`634.3 / 1.800 KB`** · Đủ toàn bộ node & `15` vật liệu `MAT_*` chuẩn (`12 / 12` `.glb` toàn dự án đạt `audit_glb.mjs`).

---

## 3. Kết Quả Kiểm Định Định Lượng & Trình Duyệt 6 Góc Nhìn

| Hạng mục kiểm định | Kết quả thực đo | Ngưỡng đạt |
|---|---|---|
| Kiểm tra cú pháp JS (`node --check`) | `scene3d.js` & `main.js` — `0` lỗi (`exit 0`) | `0` lỗi |
| Bộ Test tự động (`node --test`, 3 suites) | **`79 / 79 PASS`** (`0` fail, `0` skip, `375,79 ms`), `state_patch` max `3.467 B`, `0,0155 ms/op` | `100% PASS` · `< 4.096 B` |
| Mô phỏng Monte Carlo (`simulate_economy.mjs`, 10.000 ván) | **`4 / 4 Gate-1 PASS`**: `55,04` bước/vòng, `23,86` vòng/ván, `29,96/34` tỉnh `S0+` (`11,03` S1+), chênh lệch 4 người chơi **`1,24%`** (`24,99% / 25,56% / 24,32% / 25,13%`) | `4/4 PASS` · lệch `<= 6%` |
| Kiểm toán 3D (`node scripts/audit_glb.mjs`) | **`12 / 12 PASS`** (`board_tabletop_56.glb`: `16.816 tris`, `634.3 KB`) | `<= 36.000 tris` · `<= 1.800 KB` |
| Trình duyệt thực (`http://localhost:3001/?v=43&qa=1`, `1366×768`) | **`0` lỗi console**, **`0` HTTP `>= 400`** (cả 5 `.glb` tải `200`, ghi chú 2 request preload bị hủy `ERR_ABORTED` khi điều hướng/tải song song trước khi deduplicate xong), phòng `V44H`: quay mở màn `11 -> 7`, mua Sân bay Tân Sơn Nhất (lồng kính + chip `P1`), Vĩnh Long (nổi xanh ngọc + chip `P2•ĐẤT`), Lâm Đồng (chip `P1•ĐẤT`) | `0` lỗi console / HTTP |
| **Ảnh kiểm chứng 6 góc nhìn (`#qa-camera-bar`)** | Đã chụp và đọc kiểm tra đủ 6 góc: `Top-Down`, `Cạnh Nam`, `Cạnh Tây`, `Cạnh Bắc`, `Cạnh Đông`, và cận cảnh `Nhà Tù Côn Đảo` (`final_step_31.png` xác nhận bởi host) → 100% chữ 4 cạnh quay ra ngoài thẳng chiều, 4 Playmat hiện khung chữ rõ nét, quân cờ đứng trọn trong Dải Giữa không che tên/giá, Khu Giam Côn Đảo tách bạch khỏi làn chữ L `THĂM DI TÍCH` | `6/6` góc đạt |

---

## 4. Đề Xuất & Điểm Chờ Thầy Duyệt Để Sang Chặng M3

1. **Nghiệm thu Chặng M2 (`v4.1.1`):** Xác nhận giữ cơ chế quay Trống Đồng chọn người đi đầu (bỏ `seatOrderCards`, chênh lệch 4 ghế còn `1,24%`), bố cục 56 ô 3 dải + 4 Playmat + Nhà Tù Côn Đảo 2 khu tại `http://localhost:3001/?qa=1`.
2. **Chuẩn bị Chặng M3 (Đợt Mẫu Vàng 3D theo ảnh thật):**
   - Tải/chụp ảnh thật vào `art/references/<id>/` và dựng Blender chi tiết cho: 4 Góc thật, 4 Nhân vật Việt Nam + 4 Phương tiện, 4 Điểm Cực, 4 Sân bay & 3 Tỉnh mẫu (*Quảng Trị, Đà Nẵng, Hà Nội*).
   - Nếu Thầy muốn Neon điều khiển trực tiếp cửa sổ Blender GUI ở M3, chỉ cần bật **Connect to MCP server** (cổng `9876`) trong Blender và thêm `C:\Users\ADMIN\.local\bin` vào `PATH` (hiện Blender headless `5.1.2` + `cad_cad/blender_studio_render` vẫn dựng và render Cycles bình thường).
