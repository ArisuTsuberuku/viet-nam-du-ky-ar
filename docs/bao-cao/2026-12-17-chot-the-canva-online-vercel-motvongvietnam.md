# Báo Cáo Chốt Bộ Thẻ Canva 56 Trang, Bật Luật Mặc Định & Triển Khai Online Vercel (`motvongvietnam`)

> **Ngày báo cáo:** 17/12/2026 (`HOANGLINH-PC`)  
> **Phiên bản:** `v4.4.0` (kế tiếp `v4.3.1`)  
> **Link chơi Online trực tiếp:** https://motvongvietnam.vercel.app/  
> **Trạng thái cổng giai đoạn:** ✅ **Hoàn tất trọn gói — Live trên Vercel `motvongvietnam` + Push nhánh `main` GitHub + Đồng bộ Obsidian Vault**

---

## 1. Chốt & Tích Hợp Bộ Thẻ + Tiền Canva 56 Trang (`DAHd9EkS1Ck`)

1. **Xuất & Ánh xạ tự động (`tools/import_canva_cards_webp.py`):**
   - Xuất trực tiếp 48 trang PNG từ thiết kế Canva `DAHd9EkS1Ck` (`1280×720`, quality `regular`) gồm 34 tỉnh/thành (`P1–P34`), bìa hàng không (`P35`), 4 Sân bay Quốc tế (`P36–P39`), 4 Điểm Cực Tổ Quốc (`P40–P43`) và 5 tờ tiền mới (`P52–P56`).
   - Nén WebP chất lượng cao đưa vào repo:
     - **`43` thẻ sở hữu (`public/assets/cards/*.webp`, max-width `960px`, tổng `2.773,1 KB`)** bao gồm `airport_cover.webp`, 34 tỉnh, 4 Sân bay (`sb_cam_ranh.webp` đã thay Cát Bi) và 4 Điểm Cực.
     - **`5` tờ tiền mới (`public/assets/money/money_<10|20|50|100|500>.webp`, max-width `768px`, tổng `80,3 KB`)**, đồng bộ ghi đè `public/assets/money_temp/` để tương thích các đường dẫn cũ.
     - Cập nhật [`public/assets/card_manifest.json`](../../public/assets/card_manifest.json) đủ `cardUrl` & `tileUrl` cho 48/48 ô, giữ nguyên ảnh vuông danh thắng `public/assets/tiles/*.webp`.
2. **Cập nhật Client (`public/app/scene3d.js`, `public/app/main.js`, `public/index.html`):**
   - Chuyển Playmat 3D trong `scene3d.js` sang tải `./assets/money/money_${denom}.webp?v=51` và nâng cache-buster `./assets/card_manifest.json?v=51`, `./scene3d.js?v=51`, `./app/main.js?v=51`.
   - Kiểm tra trực quan 5 ảnh WebP đầu ra (`tuyen_quang.webp`, `ha_noi.webp`, `sb_cam_ranh.webp`, `cuc_bac.webp`, `money_500.webp`): sắc nét, đúng bảng giá/công thức `×2 S0`, không cắt chữ.

---

## 2. Bật Mặc Định Luật Xác Nhận Thanh Toán & Đấu Giá Phá Sản

1. **WebSocket Room Server (`src/server/RoomManager.mjs`):**
   - Bật mặc định `confirmPaymentBeforeDeduct: true` (vào pha `PAYMENT_DUE` cho người chơi kiểm tra hóa đơn trước khi trừ tiền) và `auctionBankruptProperties: true` (mở Bảng Đấu Giá Thanh Lý tài sản người phá sản khi còn từ 2 đối thủ trở lên) trong `createRoom()`, vẫn cho phép ghi đè qua `engineOptions` khi cần.
2. **Đồng bộ trên Serverless Online & Local (`OnlineRoomService.mjs`, `LocalClientCore.mjs`):**
   - Cả 3 môi trường (`Local`, `WebSocket`, `Vercel Online`) đều thống nhất áp dụng mặc định 2 luật này.
   - Bổ sung kiểm thử hồi quy #21 trong [`tests/gd2_room_socket.test.mjs`](../../tests/gd2_room_socket.test.mjs) và cập nhật test benchmark #16 xử lý `CARD_PICK` / `PAYMENT_DUE`.

---

## 3. Kiến Trúc Chơi Online Đa Người Chơi trên Vercel (`motvongvietnam`)

1. **Snapshot Serialization trong Engine (`src/engine/GraphGameEngineCore.mjs`):**
   - Thêm `exportSnapshot()` và `importSnapshot(snap)` sao chép toàn vẹn 33+ trường trạng thái ván đấu + cờ luật để hàm Serverless nạp/lưu phòng không mất trạng thái giữa các lượt.
2. **Backend Serverless (`api/health.mjs`, `api/room.mjs`, `src/server/OnlineRoomStore.mjs`, `src/server/OnlineRoomService.mjs`):**
   - **`api/health.mjs`:** `GET /api/health` trả `{ ok: true, mode: "vercel-online", store, region }`.
   - **`api/room.mjs`:**
     - `POST /api/room`: xử lý Authoritative toàn bộ lệnh `room:create`, `room:join`, `room:reconnect`, `room:add_bot`, `room:bot_step` (có `expectedVersion` chống nhiều máy chạy trùng bước Bot) và toàn bộ lệnh trong ván (`game:start`, `turn:*`, `auction:*`, `property:*`, `trade:*`, `jail:*`).
     - `GET /api/room`: trả delta `statePatch` & `events` mới kể từ `sinceEventSeq` / `version`.
   - **`OnlineRoomStore.mjs`:** Tự động chọn kho lưu trữ TTL `14.400s` (4 giờ): ưu tiên `UPSTASH_REDIS_REST_URL`/`TOKEN` → `FIREBASE_RTDB_URL` → **`@vercel/functions` `getCache()` (`vercel-runtime-cache`, region `sin1`)** → bộ nhớ cục bộ khi chạy test.
3. **Client HTTP Đồng Bộ (`public/app/httpRoomClient.js`, `public/app/main.js`) & Cấu hình (`vercel.json`):**
   - `OnlineApiMonopolyClient` kiểm tra `./api/health`, tự poll delta mỗi `900 ms` (tạm dừng khi ẩn tab), hỗ trợ `sessionStorage` reconnect khi F5, `waitForPresentation` khóa Bot chờ hoạt ảnh 3D, nút sao chép link mời `?room=XXXX` điền sẵn mã phòng ở sảnh.
   - `vercel.json`: đặt `"framework": null`, `"buildCommand": "node tools/build_gh_pages.mjs --out dist-pages"`, `"outputDirectory": "dist-pages"`, `"regions": ["sin1"]`, bundle `data/*.json` vào `api/**/*.mjs`, và set `ssoProtection` chỉ bảo vệ `preview` để link production `https://motvongvietnam.vercel.app` mở công khai cho mọi người chơi.

---

## 4. Kết Quả Kiểm Chứng Kỹ Thuật & Live Production

| Hạng mục | Kết quả thực đo | Trạng thái |
|---|---|---|
| Kiểm tra cú pháp (`node --check`) | 10 file JS/MJS (`api/*`, `src/*`, `public/app/*`, `tools/*`) — `0` lỗi | ✅ PASS |
| Bộ test tự động (`npm test`, 4 suites) | **`92 / 92 PASS`** (`606,70 ms`, gồm `tests/vercel_online_api.test.mjs` & test #21) | ✅ PASS |
| Kiểm toán mô hình 3D (`audit_glb.mjs`) | **`12 / 12 PASS`** | ✅ PASS |
| Mô phỏng 10.000 ván (`simulate_economy.mjs`) | **`4 / 4 Gate-1 PASS`** (`1,44%` chênh 4 ghế) | ✅ PASS |
| Đóng gói Vercel / Pages (`dist-pages`) | **`150` files · `8,28 MB`** (`< 25 MB`) | ✅ PASS |
| Vercel Production (`dpl_EZsyoCZhxLhuQ4rzkUW7oAAxE4Kq`) | Build `4s` → `READY` · `get_runtime_errors` (1h): `0` lỗi | ✅ PASS |
| Kiểm thử API Live `motvongvietnam.vercel.app` | `GET /` `200`, `/api/health` `200` (`vercel-runtime-cache`, `sin1`), assets `200`; E2E 2 người (`room:create KQLA` → `room:join p2` → `game:start` → `GET delta` → `turn:roll` `11` bước tới `tay_ninh`) PASS 100% | ✅ PASS |
| Browser QA (`https://motvongvietnam.vercel.app/`) | **`0` console errors**, **`0 / 50` HTTP `>= 400`**; Sảnh hiển thị đúng badge `Chế độ Online Vercel`; bàn 3D + tiền Playmat + Lightbox thẻ Canva (`an_giang.webp?v=51`) hiển thị đầy đủ *(ghi nhận nhẹ z-index: Lightbox mở phía sau modal chi tiết ô nếu đang mở sẵn modal chi tiết)* | ✅ PASS |

---

## 5. Ghi Chú Vận Hành Nhanh
- **Mời bạn bè chơi Online 2–4 người:** Vào https://motvongvietnam.vercel.app/ → bấm **Tạo Phòng Mới** → bấm sao chép để lấy link dạng `https://motvongvietnam.vercel.app/?room=XXXX` gửi qua Zalo/Messenger.
- **Nâng cấp lưu trữ dài hạn (tùy chọn):** Hiện `vercel-runtime-cache` tại `sin1` hoạt động ổn định trong kiểm thử live E2E; nếu cần lưu phòng bền vững tuyệt đối qua nhiều lần redeploy/edge, chỉ cần thêm cặp biến môi trường `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN` (hoặc `FIREBASE_RTDB_URL`) trong Vercel Project Settings mà không cần sửa code.
