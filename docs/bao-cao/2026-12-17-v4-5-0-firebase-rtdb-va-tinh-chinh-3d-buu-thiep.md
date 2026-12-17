# Báo Cáo Triển Khai Firebase RTDB, Nâng Cấp 3D Sa Bàn, Bưu Thiếp 56 Ô & Tinh Chỉnh Camera/Hoạt Ảnh (`v4.5.0`)

> **Ngày báo cáo:** 17/12/2026 (`HOANGLINH-PC`)  
> **Phiên bản:** `v4.5.1` (bổ sung tối ưu độ nhạy bấm & RTDB Singapore kế tiếp `v4.5.0`)  
> **Link chơi Online trực tiếp:** https://motvongvietnam.vercel.app/  
> **Trạng thái cổng giai đoạn:** ✅ **Hoàn tất trọn gói — Bot Local 0ms + Firebase RTDB Singapore (`sin1` ↔ `asia-southeast1`) · Live Vercel `motvongvietnam` · Push `main` (`3557fdd`) · Đồng bộ Obsidian Vault**

---

## 1. Hạ Tầng Firebase Realtime Database & Tối Ưu Gói Spark Free

1. **Khởi tạo & Bảo mật RTDB (`motvongvietnam-game`):**
   - Kích hoạt Realtime Database tại `https://motvongvietnam-game-default-rtdb.firebaseio.com` (`us-central1`, gói Spark Free).
   - Triển khai Realtime Database Security Rules khóa chặt quyền đọc/ghi công khai ở nhánh gốc (`GET .../rooms.json` xác thực trực tiếp trả HTTP **`401 Permission denied`**); mọi thao tác đọc/ghi chỉ thực hiện phía Server Vercel qua biến môi trường mã hóa **`FIREBASE_RTDB_URL`** và **`FIREBASE_RTDB_SECRET`** (`production`, `preview`, `development`).
2. **Tối ưu cấu trúc lưu trữ & băng thông (`OnlineRoomStore.mjs`, `OnlineRoomService.mjs`, `httpRoomClient.js`):**
   - **`FirebaseRtdbRoomStore` (`OnlineRoomStore.mjs`):** Ưu tiên dùng `FIREBASE_RTDB_URL` trước bộ nhớ tạm/cache; lưu gọn trạng thái phòng dưới dạng `snapshotJson` qua lệnh multi-path `PATCH` đồng thời cập nhật node `rooms/<CODE>` và node siêu nhẹ `meta/<CODE>` (`version`, `updatedAt`, `expiresAt`, `shouldBotAct`).
   - **Cơ chế Poll nhanh không tốn băng thông (`getMeta()`):** API `GET /api/room` kiểm tra `meta/<CODE>` trước; nếu `version` chưa đổi thì trả ngay `{ hasUpdates: false }` mà không tải `snapshotJson`. Kết hợp nhịp poll thích ứng trên Client (`1.500 ms` khi đang đấu, `2.500 ms` khi chờ, `6.000 ms` khi ẩn tab và **dừng hẳn khi `GAME_OVER`**).
   - **Giới hạn & Dọn rác TTL tự động (`_maybeGcExpired`):** Chặn tối đa `15` sự kiện gần nhất lưu trong snapshot; TTL **`12 giờ` (`43.200s`)** cho phòng chờ/đang chơi và rút xuống **`30 phút` (`1.800s`)** sau `GAME_OVER`; chu kỳ quét dọn lười `30 phút`.
3. **Đối chiếu hạn mức Spark Free & thực đo Live:**

| Thông số Spark Free | Giới hạn miễn phí | Thực đo & Ước tính vận hành thực tế |
|---|---|---|
| **Dung lượng lưu trữ** | `1 GB` | Thực đo phòng `9XXR`: **`2.821 bytes`** (~`2,8 KB/phòng`) + `meta` tí hon; sức chứa lý thuyết > `100.000` phòng đồng thời (cộng dọn TTL 12h/30p) |
| **Băng thông tải xuống** | `10 GB / tháng` | Chỉ poll nhánh `meta` khi không có biến động; ước tính ~`3–5 MB` cho cả ván 4 người ~25 phút → đủ **`~2.000–3.000+` ván/tháng** trong hạn mức Free |
| **1. Kết nối đồng thời** | `100` concurrent | Client dùng REST HTTP ngắn qua Serverless Functions nên không giữ socket treo dài trên RTDB |

---

## 5. Cập Nhật `v4.5.1`: Chạy Bot Ở Local, Chuyển RTDB Về Singapore (`asia-southeast1`) & Phản Hồi Bấm Tức Thì

1. **Nguyên nhân trễ bấm trên bản `v4.5.0`:**
   - Khi mở `motvongvietnam.vercel.app`, kể cả nút `⚡ Chơi Ngay (1 Người + 3 Bot AI)` cũng đi vòng qua Vercel (`sin1`) ↔ Firebase RTDB ở Mỹ (`us-central1`) + `await _maybeGcExpired()`, gây độ trễ `540–1.027 ms` mỗi thao tác; đồng thời UI chưa khóa/đóng modal ngay tại thời điểm `0 ms` nhấn nút và camera trước hoạt ảnh đợi tối đa `560 ms`.
2. **Các tối ưu đã triển khai trong `v4.5.1`:**
   - **Tách Bot chơi đơn về trình duyệt (`public/app/main.js`, `public/index.html`):** Nút `⚡ Chơi Ngay (1 Người + 3 Bot AI · Siêu mượt)` chủ động đóng phiên Online (nếu có) và khởi chạy `LocalMonopolyClient` với `0 ms` độ trễ mạng, không phát sinh request `/api/room`; các nút `✨ Tạo Phòng Mới` và `🚪 Vào Phòng` vẫn dùng Firebase RTDB Online nhiều người.
   - **Chuyển Firebase RTDB về Singapore (`motvongvietnam-sg`, `asia-southeast1`):** Tạo database `motvongvietnam-sg-default-rtdb` tại `asia-southeast1` cùng cụm `sin1` của Vercel, deploy rules khóa nhánh gốc (`401 Permission denied`) và cập nhật cặp biến môi trường mã hóa trên Vercel (không ghi secret ra repo/tài liệu).
   - **GC chạy nền không chặn phản hồi (`src/server/OnlineRoomStore.mjs`, `tests/vercel_online_api.test.mjs`):** Dùng `waitUntil` của `@vercel/functions` đưa `_maybeGcExpired()` ra chạy nền sau khi phản hồi client; bổ sung kiểm thử `waitUntilImpl`.
   - **Phản hồi bấm tức thì `0 ms` & độ nhạy 3D (`public/app/main.js`, `public/app/style.css`, `public/app/scene3d.js`):** Khóa chống bấm đúp (`state.actionInFlight` + `.btn.is-pending`), phát tiếng chạm gỗ ngay lúc click, đóng ngay modal mua/thuê tại `0 ms` ở chế độ bám sát (`sendAction`), giảm ngưỡng chờ `panCameraBeforeAction` từ `560 ms` → `300 ms` (`dampFactor 14,5`) và nới ngưỡng chạm ô 3D `8 px` → `14 px`.
3. **So sánh độ trễ thực đo trực tiếp (Mỹ `us-central1` vs Singapore `asia-southeast1` + `waitUntil`):**

| Thao tác / Chỉ số | Trước (`us-central1` + `await` GC) | Sau (`asia-southeast1` + `waitUntil`) | Ghi chú kiểm chứng |
|---|---|---|---|
| `⚡ Chơi Ngay` (`LocalMonopolyClient`) | ~`3,5–4s` (qua API Online) | **`0` request `/api/room`** (`0 ms` mạng) | QA trình duyệt `?qa=451c`: `0` request API |
| `POST /api/room` `room:create` | `878 ms` | **`479 ms`** (`397 ms` trên trình duyệt) | Gồm khởi tạo & tạo 2 node `rooms/` + `meta/` |
| `POST /api/room` `room:add_bot` | `760 – 1.027 ms` | **`108 – 114 ms`** | Nhanh hơn **7–9 lần** |
| `POST /api/room` `game:start` | `540 ms` | **`114 ms`** | Nhanh hơn **4,7 lần** |
| `GET /api/room` trùng version | `325 ms` | **`103 ms`** (`hasUpdates: false`) | Poll qua `meta/<CODE>` không đọc snapshot |
| Kiểm thử cục bộ (`3557fdd`) & QA | `93 / 93 PASS` | **`93 / 93 PASS`** (`624,13 ms`) · `12/12` GLB · `158` files / `9,06 MB` · QA **`0`** console / `>= 400` | Đạt 100% (`?qa=451c`, `?qa=451d`, dọn `DYF5` & `HDGE`) |

---

## 2. Tinh Chỉnh Sa Bàn 3D, Ánh Sáng Lì, Nổi Khối Tỉnh & Camera Đỉnh (`scene3d.js`, `preset.json`, Blender)

1. **Mở rộng bản đồ Việt Nam & Bỏ tên tỉnh trên mặt 3D (`generate_vietnam_relief_map.py`, `build_rokr_board_48.py`, `build_tabletop_board_56.py`):**
   - Tăng tỷ lệ bản đồ nổi `VN_SCALE_BASE` từ `0,45` lên **`0,54`** tại tâm `(-0.6, 0.5)`, nắn lại sông ngòi/đường biên Đông Dương và xóa bỏ toàn bộ 34 nhãn chữ tỉnh khỏi texture 3D để không bị cắt/chìm font, đồng thời lấp cân đối 2 góc chéo Tây Bắc & Đông Nam. Dời nhãn `BIỂN ĐÔNG` sang `(11.6, -6.1)`.
   - Tái tạo texture `vietnam_relief_2048.webp` (`292,6 KB`), `vietnam_relief_bump_1024.webp` (`33,5 KB`) và biên dịch lại qua `D:\Blender\blender.exe` cho `vietnam_provinces_34.glb` (`14.668 tris`, `424,8 KB`) và `board_tabletop_56.glb` (`14.812 tris`, `544,8 KB`).
2. **Nổi khối đất sở hữu cao & thẳng đứng tại chỗ (`scene3d.js`):**
   - Xóa dịch chuyển ngang (`liftX`/`liftZ`), giữ nguyên tọa độ gốc `(baseX, baseZ)` của tỉnh trên bản đồ Việt Nam.
   - Đẩy cao hẳn chiều đứng `_getProvinceLiftY` theo cấp công trình (`3,55 / 4,15 / 4,75 / 5,45`), phóng nhẹ tại chỗ `1 + (0,07 + 0,02 × stage) × liftT`, bổ sung cột ánh sáng thẳng đứng `pillarMesh` bên dưới mảnh đất giúp tạo cảm giác thành tựu sở hữu rõ rệt.
3. **Ánh sáng lì giảm lóa bóng & Khung nhìn `🗺️ Đỉnh` chuẩn vuông trọn bàn (`art/preset.json`, `scene3d.js`):**
   - Chỉnh `day.envIntensity: 0,24`, `sunIntensity: 0,96`, `hemiIntensity: 0,84`, `bloomStrength: 0,14` và chuẩn hóa `MeshStandardMaterial` `roughness` `0,80–0,94` để triệt tiêu độ bóng lóa ở góc Chéo & Đỉnh.
   - Sửa lỗi `_computeTopDownCamera()` trước đó đặt `tz + 0,02` (`< minPolarAngle 0,04` làm `OrbitControls` kẹp theo góc phương vị 45° và HUD che góc dưới): nâng độ cao tính toán `camY` (`108..152`), giữ độ lệch `zOff >= 5,8`, dịch tâm nhẹ (`tx = -2,8`, `tz = 2,2`) để nhìn thẳng vuông vức trọn cả 4 góc (gồm `Khởi Hành`) phía trên thanh HUD đáy. Khóa hoàn toàn auto-zoom ở chế độ `overview` (Chéo) và `topdown` (Đỉnh).

---

## 3. Hoàn Thiện Bưu Thiếp 56/56 Ô, Sổ Bất Động Sản 3D & Nhịp Chơi/Đấu Giá

1. **8 Bưu thiếp ô đặc biệt chuẩn tem di sản & Phủ 56/56 ô (`tools/generate_special_postcards.py`, `card_manifest.json`):**
   - Sinh 8 ảnh nền di sản Việt Nam 16:9 bằng Nano Banana và ghép khung tem đục răng cưa đồng bộ bố cục Canva (`960×540` WebP, supersample `1920×1080`, sửa ký tự Unicode `Ô 12 điểm` trên thẻ tù): `go_khoi_hanh.webp` (`92,5 KB`), `co_hoi.webp` (`73,7 KB`), `khi_van.webp` (`71,1 KB`), `thue_thu_nhap.webp` (`94,5 KB`), `thue_di_san.webp` (`80,5 KB`), `nha_tu_con_dao.webp` (`120 KB`), `vao_tu.webp` (`118,6 KB`), `tram_dung_nghi_cao_toc.webp` (`90,6 KB`) — tổng `741,5 KB`.
   - `public/assets/card_manifest.json` (`59` mục) đã ánh xạ đủ **`56 / 56` ô (`MISSING = 0`)**.
2. **Modal bưu thiếp trực tiếp & Playmat `SỔ BẤT ĐỘNG SẢN` 16:9 (`index.html`, `style.css`, `main.js`, `scene3d.js`):**
   - Bấm vào bất kỳ ô nào trên bàn 3D mở thẳng bưu thiếp 16:9 (bấm trực tiếp lên ảnh để phóng to Lightbox, bỏ nút thừa `#btn-deed-lightbox`). Dời `.deed-modal-hero-badges` xuống nền tối `.deed-modal-head` bên dưới ảnh để chữ nhãn không bị chìm vào viền tem trắng của bưu thiếp.
   - Nâng cấp mặt bàn Playmat 3D khu **`SỔ BẤT ĐỘNG SẢN`** để hiển thị chính thẻ bưu thiếp 16:9 thật của từng tỉnh/Sân bay/Điểm cực đã mua.
3. **Thứ tự Camera/Tiền bay, Hoạt ảnh Rút thẻ 3 Pha & Làm chậm Đấu Giá Bot (`animPresets.js`, `LocalClientCore.mjs`, `SocketServer.mjs`, `httpRoomClient.js`):**
   - Thực thi `panCameraBeforeAction` và `playPurchasePaymentFx` trong chuỗi mua/nâng đất ở chế độ bám sát (`cinematic`/`pov`): **camera tới trước → tiền bay vào → mới nâng nhà & nhô khối đất tỉnh**.
   - Nâng cấp `CardDrawRig3D` 3 pha (`1,04s`) quay billboard hướng về camera kết hợp hiệu ứng lật/ánh sáng `.event-card-3d` trên modal thẻ Cơ Hội / Khí Vận.
   - Tăng thời gian chờ Bot trong pha `AUCTION` để người chơi kịp theo dõi: **`1.650 ms`** (Local/HTTP), **`1.850 ms`** (`SocketServer`) và nhịp cập nhật UI **`850 ms`**, kèm chống nhấp nháy modal giữa các lần trả giá.

---

## 4. Kết Quả Kiểm Chứng Tổng Hợp

| Hạng mục | Kết quả thực đo sau chỉnh sửa cuối (`2538f71`) | Trạng thái |
|---|---|---|
| Kiểm tra cú pháp (`py_compile` & `node --check`) | Python generator + `node --check` toàn bộ file `.js`/`.mjs` sửa đổi — `0` lỗi | ✅ PASS |
| Bộ kiểm thử tự động (`npm test`, 4 suites) | **`93 / 93 PASS`** (`615,31 ms`, `0` fail, `0` skip — gồm bài test mới #4 cho `FirebaseRtdbRoomStore`) | ✅ PASS |
| Kiểm toán mô hình 3D (`node scripts/audit_glb.mjs`) | **`12 / 12 PASS`** (`board_tabletop_56.glb`: `14.812 tris / 544,8 KB`, `vietnam_provinces_34.glb`: `14.668 tris / 424,8 KB`) | ✅ PASS |
| Đóng gói tĩnh (`node tools/build_gh_pages.mjs --out dist-pages`) | **`158` files · `9,05 MB`** | ✅ PASS |
| Đồng bộ & Push GitHub (`main`) | `271` files (`40,84 MB`, mọi file `< 50 MB`) · Push `a02fafd` → `2538f71` thành công | ✅ PASS |
| Vercel Production (`dpl_EksnZsSr8NvKMmesS2HTacRu63bv`) | `state: "READY"` · `GET /api/health` trả `{"ok":true,"mode":"vercel-online","store":"firebase-rtdb","region":"sin1"}` | ✅ PASS |
| Firebase RTDB Security & E2E `/api/room` | `GET .../rooms.json` trả **`401 Permission denied`**; luồng `room:create` → `add_bot` → `start` → `bot_step` (`9XXR`, `2.821 B`) + poll trùng version (`hasUpdates: false`) PASS, đã dọn phòng test | ✅ PASS |
| Trình duyệt QA Live (`?qa=450` & `?qa=451`, `1440×900`) | **`0` `console.error` / `pageerror`**, **`0 / 50` HTTP `>= 400`**; ảnh xác nhận 8/8 bưu thiếp đặc biệt HTTP `200`, góc Đỉnh vuông trọn 4 góc trên HUD, modal bưu thiếp nhãn rõ trên nền tối, nổi khối 3D thẳng kèm cột sáng & Playmat 16:9 | ✅ PASS |
