# Báo Cáo GĐ-3 & GĐ-4: Pipeline Blender 3D, Web Server Zero-Dependency & Bản Chơi Thử Web 3D (14/12/2026)

> **Người thực hiện:** Antigravity Orchestrator (Gemini 4 Neon High)
> **Trạng thái GĐ-3 & GĐ-4:** ✅ **Hoàn tất bản chơi thử Web 3D có mô hình Blender `.glb` chuẩn (Chờ Thầy chơi thử nghiệm thu & gửi mẫu Blender tham khảo trước khi mở GĐ-5)**
> **Lệnh tái lập toàn bộ kiểm chứng:**
> ```powershell
> # 1. Xuất lại 7 mô hình 3D mẫu bằng Blender 5.1.2 (HOANGLINH-PC)
> & "D:\Blender\blender.exe" -b -P scripts/blender/build_sample_landmarks.py
>
> # 2. Kiểm toán 7 file .glb + chạy 54 test cases (GĐ-2 + GĐ-4)
> node scripts/audit_glb.mjs; if ($LASTEXITCODE -eq 0) { node --test tests/gd2_graph_engine.test.mjs tests/gd2_room_socket.test.mjs tests/gd4_ws_multiplayer.test.mjs }
>
> # 3. Khởi động bản chơi thử Web 3D
> node src/server/index.mjs
> ```

---

## 1. Kiến Trúc Bản Chơi Thử Web-Only (Zero-Dependency)

Theo chỉ đạo của thầy Vũ Hoàng Linh (**chơi hoàn toàn trên Web Desktop/Mobile/Tablet, không build APK, hỗ trợ đa người chơi theo phòng mã 4 ký tự**), toàn bộ hệ thống GĐ-3 & GĐ-4 đã được dựng hoàn chỉnh và chạy độc lập không phụ thuộc gói `npm` cài ngoài:

1. **Web Server & WebSocket Chuẩn RFC-6455 (`src/server/index.mjs` + `src/server/NativeWsBridge.mjs`):**
   - Dùng trực tiếp module `node:http` và `node:crypto` của Node.js `v24.14.1` để phục vụ file tĩnh, kiểm tra sức khỏe `/health`, và cầu nối WebSocket RFC-6455 (`/ws`) tương thích hoàn toàn với `SocketServer.mjs` và `RoomManager.mjs`.
   - Hỗ trợ đa phòng chơi độc lập bằng **mã phòng 4 ký tự**, giữ ghế tự động khi rớt mạng bằng `reconnectToken`, và bổ sung nút **🤖 Thêm Bot AI (`room:add_bot`)** giúp 1 người vẫn chơi thử trọn vẹn chu trình ngay trên trình duyệt.
2. **Three.js `0.187.0` Nội Bộ (`public/vendor/three/`):**
   - Tích hợp sẵn bản ESM `three.module.js`, `three.core.js` cùng `OrbitControls.js`, `GLTFLoader.js`, `BufferGeometryUtils.js`, `SkeletonUtils.js` qua `<script type="importmap">`, bảo đảm tải offline/LAN tức thì không phụ thuộc CDN ngoài.
3. **Client 3D Living Board & HUD Cảm Ứng (`public/app/`):**
   - `public/app/scene3d.js`: Nạp `board_terrain_s.glb`, `tokens.glb` (4 quân cờ: Nón lá, Thuyền buồm, Trống đồng, Đèn lồng) và 5 `.glb` danh thắng mẫu; dựng 54 Node đồ thị đa nhánh, đường nối nhánh, mũi tên chỉ hướng 3D ở ngã rẽ, mây trôi (`THREE.InstancedMesh`), hiệu ứng Pop-up 3 cấp với hàm `easeOutBack` khi mua/nâng cấp đất, và nút đổi 3 mức đồ hoạ (`Thấp` / `Vừa` / `Cao`). Còn lại các tỉnh chưa có `.glb` riêng đều có **Fallback Khối Kiến Trúc Cách Điệu** khớp màu cụm & owner-ring.
   - `public/app/wsClient.js` & `public/app/main.js` & `public/app/style.css`: Sảnh tạo/nhập mã phòng 4 ký tự, lưu `sessionStorage` theo tab để `room:reconnect` khi F5, thanh `HUD` trên, dock 4 người chơi bên trái, bảng chi tiết 3 cấp bên phải, khay Thẻ Hành Trình và thanh hành động cảm ứng phía dưới.

---

## 2. Kết Quả Kiểm Toán Mô Hình Blender `.glb` (`GĐ-3`)

Tất cả 7 file `.glb` được sinh tự động bằng Blender `5.1.2` (`scripts/blender/lib_diorama.py` + `scripts/blender/build_sample_landmarks.py` theo chuẩn *Smooth Stylized Diorama*: `poly.use_smooth = True` + `BEVEL` + `WEIGHTED_NORMAL` modifier `FACE_AREA`) và kiểm toán bằng `node scripts/audit_glb.mjs`:

| File `.glb` | Nội dung / Địa danh | Số Tam giác (Ngưỡng) | Dung lượng (Ngưỡng) | Cấu trúc Node (`STAGE_1..3` / `TOKEN_0..3`) | Kết quả |
|---|---|---|---|---|---|
| `cuc_bac.glb` | Điểm Cực Bắc — Cột cờ Lũng Cú | **`1.348`** (`<= 3.500`) | **`33.1 KB`** (`<= 250 KB`) | ĐỦ | ✅ **PASS** |
| `ha_noi.glb` | Hà Nội — Tháp Rùa, Cầu Thê Húc, Khuê Văn Các | **`1.348`** (`<= 3.500`) | **`35.7 KB`** (`<= 250 KB`) | ĐỦ | ✅ **PASS** |
| `da_nang.glb` | Đà Nẵng — Phố cổ Hội An & Cầu Rồng | **`1.412`** (`<= 3.500`) | **`35.4 KB`** (`<= 250 KB`) | ĐỦ | ✅ **PASS** |
| `can_tho.glb` | TP. Cần Thơ — Bến Ninh Kiều, Chợ nổi & Đài sen | **`1.504`** (`<= 3.500`) | **`35.3 KB`** (`<= 250 KB`) | ĐỦ | ✅ **PASS** |
| `tp_hcm.glb` | TP. Hồ Chí Minh — Chợ Bến Thành & Landmark 81 | **`1.064`** (`<= 3.500`) | **`28.7 KB`** (`<= 250 KB`) | ĐỦ | ✅ **PASS** |
| `board_terrain_s.glb` | Sa bàn địa hình chữ S nội suy theo 54 Node | **`2.562`** (`<= 18.000`) | **`49.9 KB`** (`<= 1.200 KB`) | ĐỦ | ✅ **PASS** |
| `tokens.glb` | Bộ 4 quân cờ Việt Nam bo mượt | **`1.320`** (`<= 4.000`) | **`27.9 KB`** (`<= 250 KB`) | ĐỦ | ✅ **PASS** |

---

## 3. Kết Quả Kiểm Chứng Tự Động & Chơi Thử Trên Trình Duyệt (`GĐ-4`)

### A. Kiểm định Automated Tests (`54 / 54 PASS`)
- Chạy đồng thời 3 bộ test (`tests/gd2_graph_engine.test.mjs`, `tests/gd2_room_socket.test.mjs`, `tests/gd4_ws_multiplayer.test.mjs`):
  - **Tổng kết:** **`54 / 54` tests PASS** (`11` suites, `0` fail, `258.89 ms`).
  - Các test mới GĐ-4 (`#49` → `#54`): xác thực HTTP MIME chuẩn (`text/html`, `javascript`, `model/gltf-binary`), 2 client thật tạo/nhập mã phòng 4 ký tự qua WebSocket RFC-6455, trọn chu trình lượt `start -> roll -> choose_branch -> buy -> end`, Bot AI tự động đi hết lượt trả lại vòng 2 cho người chơi, `room:reconnect` khôi phục đúng ghế sau rớt mạng, và chặn sai mã phòng / guest bấm thêm Bot.
- **Sự cố đã xử lý trong phiên:** Trước đó test #51 bị lỗi do client gửi `options: { rng }` là hàm JS bị `JSON.stringify` lược bỏ khi qua WebSocket, kéo theo `after()` bị treo ở `httpServer.close()` do keep-alive HTTP và socket chưa giải phóng. Đã bổ sung `dispose()` trong `SocketServer.mjs`, `closeAll()` trong `NativeWsBridge.mjs`, `closeAllConnections?.()` và `try/finally` trong `tests/gd4_ws_multiplayer.test.mjs` — sau khi sửa thoát gọn với exit code `0`.

### B. Kết quả Chơi Thử Trực Tiếp Trên Trình Duyệt (`http://localhost:3001`)
Đã xác minh trực tiếp qua trình duyệt thật (`1280x800`):
- **Tải tài nguyên & Console:** `0` lỗi JS console, `0` lỗi HTTP 404 (tải đủ cả Three.js vendor và 7 file `.glb`), khung canvas 3D hiển thị đầy đủ sa bàn chữ S, viền gỗ nâu, biển xanh, mây trôi, 54 Node màu theo cụm và đường nối nhánh.
- **Luồng chơi thử đã chạy thông suốt:**
  1. Tạo phòng nhận mã **`HDDY`** → Thêm **Bot Trạng Tí** → Bắt đầu ván.
  2. Người chơi 1 tung xúc xắc `7` bước → dừng tại ngã rẽ chọn hướng vào Hà Nội → hạ cánh **Lạng Sơn** (`440 đ`) → bấm mua thành công (`3.760 đ`, bật khối Pop-up Stage 1 & quân cờ vàng trên sa bàn, bảng phải hiển thị `S1: Ải Chi Lăng`).
  3. Bấm kết thúc lượt → **Bot Trạng Tí** tự động tung `4` bước, rẽ hướng Phú Thọ, mua **Điện Biên** (`-460 đ`, còn `3.740 đ`, bật Pop-up Stage 1 & quân cờ xanh ngọc) rồi chuyển sang **`Vòng 2/20`** về lại lượt người chơi 1.

---

## 4. Hướng Dẫn Mở & Chơi Thử Nhiều Người Theo Mã Phòng

1. **Mở trên máy tính này (`HOANGLINH-PC`):**
   - Server đang chạy nền tại: **`http://localhost:3001`**
   - Nếu sau này cần tự khởi động lại trong PowerShell từ thư mục `Monopoly Việt`:
     ```powershell
     node src/server/index.mjs
     ```
2. **Chơi trên Điện thoại / iPad (cùng mạng Wi-Fi LAN):**
   - Mở trình duyệt Safari/Chrome truy cập một trong hai địa chỉ LAN của máy chủ (khớp card mạng đang dùng):
     - `http://192.168.0.240:3001`
     - `http://192.168.0.106:3001`
   - *(Lưu ý: Nếu điện thoại không truy cập được từ ngoài máy tính, cần mở Windows Firewall cho inbound TCP port `3001`).*
3. **Cách ghép phòng 2–4 người chơi:**
   - **Người 1 (Chủ phòng):** Nhập tên → bấm **Tạo Phòng Mới** → lấy **Mã phòng 4 ký tự** (ví dụ `HDDY`) gửi cho bạn chơi, hoặc bấm **Thêm Bot AI** nếu chơi thử một mình.
   - **Người 2–4:** Mở web trên tab khác hoặc trên điện thoại/iPad → nhập **Mã phòng 4 ký tự** → bấm **Vào Phòng** → chờ Chủ phòng bấm **Bắt Đầu Ván**.

---

## 5. Chuẩn Bị GĐ-5: Danh Sách Mẫu Blender Tham Khảo Đề Xuất Thầy Gửi (Nếu Có)

Theo dặn dò của thầy (*"đến giai đoạn build 3d mà cần các mẫu blender tham khảo thì báo tôi"*): Hiện 5 tỉnh mẫu + sa bàn + quân cờ đã dựng bằng procedural `bpy` nhẹ và đạt chuẩn. Tuy nhiên để **GĐ-5 (Sản xuất 34 Danh thắng Tỉnh thành)** đạt độ đẹp cao nhất cho các công trình kiến trúc phức tạp có mái cong, cầu vòm hoặc tượng đài đặc trưng Việt Nam, em đề xuất danh sách công trình ưu tiên nếu thầy có sẵn file `.blend` / `.glb` tham khảo (hoặc muốn tinh chỉnh thẩm mỹ riêng):

### A. Nhóm Ưu Tiên Cao (Kiến trúc mái cong, điêu khắc, cầu phức tạp)
| Khu vực | Tỉnh / Điểm Cực (`id`) | Công trình cần độ chi tiết cao (theo `board_graph.json`) |
|---|---|---|
| **Miền Bắc** | `ha_noi` — Hà Nội | Tháp Rùa, Cầu Thê Húc, Khuê Văn Các / Văn Miếu |
| **Miền Bắc** | `cuc_bac` — Cực Bắc | Cột cờ Lũng Cú & trống đồng trang trí |
| **Miền Bắc** | `quang_ninh` — Quảng Ninh | Hòn Trống Mái / Vịnh Hạ Long (cụm đảo đá vôi) |
| **Miền Bắc** | `ninh_binh` — Ninh Bình | Quần thể Tràng An / Chùa Bái Đính |
| **Miền Trung** | `hue` — Huế | Ngọ Môn — Kinh thành Huế & Chùa Thiên Mụ |
| **Miền Trung** | `da_nang` — Đà Nẵng | Cầu Rồng (thân rồng uốn lượn) & Phố cổ Hội An |
| **Miền Trung** | `khanh_hoa` — Khánh Hòa | Tháp Bà Ponagar (kiến trúc tháp Chăm giật cấp) |
| **Tây Nguyên** | `gia_lai` — Gia Lai | Nhà Rông Tây Nguyên (mái cao dốc đặc trưng) |
| **Tây Nguyên** | `dak_lak` — Đắk Lắk | Bảo tàng Thế giới Cà phê |
| **Miền Nam** | `tp_hcm` — TP. Hồ Chí Minh | Chợ Bến Thành (mái ngói + tháp đồng hồ) & Landmark 81 |
| **Miền Nam** | `tay_ninh` — Tây Ninh | Đỉnh Núi Bà Đen & chùa/tượng đỉnh núi |
| **Miền Nam** | `can_tho` — TP. Cần Thơ | Thuyền Chợ nổi Cái Răng & Cầu đi bộ Ninh Kiều |
| **Miền Nam** | `cuc_nam` — Điểm Cực Nam | Tượng đài Con tàu Mũi Cà Mau & Cột mốc GPS 0001 |

### B. Quy Chuẩn Nhanh Nếu Thầy Gửi Mẫu `.blend` / `.glb` Tham Khảo
1. **Định dạng:** `.blend` (ưu tiên để Agent chạy script `bpy` tách tầng `STAGE_1/2/3` & tối ưu) hoặc `.glb`.
2. **Tỉ lệ & Tâm:** Tâm đáy công trình đặt gần gốc `(0, 0, 0)`, kích thước vừa khít trên đĩa ô đất bán kính `~0.85 m` (hoặc script của Agent sẽ tự normalize scale về `1.5m x 1.5m`).
3. **Ngân sách Poly sau tối ưu:** Sau khi Agent xử lý `Weighted Normals` + dọn lưới, mục tiêu cuối mỗi file tỉnh `<= 3.500 tris` (`LOD0`) và `<= 250 KB` để giữ `60 FPS` mượt trên điện thoại & máy tính bảng.
4. *(Nếu thầy không gửi file ngoài cho một số tỉnh, Agent vẫn tiếp tục dựng đồng bộ toàn bộ 34 tỉnh + 3 Điểm Cực còn lại bằng pipeline Blender `bpy` theo đúng style Smooth Diorama hiện tại).*
