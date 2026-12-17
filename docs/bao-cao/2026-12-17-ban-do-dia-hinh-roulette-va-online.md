# Báo Cáo Cải Tiến Sa Bản Địa Hình 3D, Vật Lý Roulette 5 Pha, Chơi Online WS & 3 Thẻ Mẫu Canva

> **Ngày báo cáo:** 17/12/2026 (`MSI`)  
> **Phiên bản tiếp nối:** Đợt 1 (`v4.3.0`) → Hoàn thiện trực quan sa bàn, cơ khí quay bi & mẫu Canva đối chiếu  
> **Trạng thái cổng giai đoạn:** ✅ **Hoàn tất Phần A (Game & Kiểm thử + Push GitHub `main`/`gh-pages`) + Phần B (Full bộ thẻ & tiền Canva 56 trang `DAHd9EkS1Ck`)**  

---

## 1. Sa Bàn Bản Đồ Địa Hình 3D `-40°`, Không Khung Trắng & Phóng Đại Vị Tự `1,25×`

1. **Sinh bản đồ địa hình nổi & độ sâu Biển Đông (`tools/generate_vietnam_relief_map.py`):**
   - Xuất [`public/assets/vietnam_relief_2048.webp`](../../public/assets/vietnam_relief_2048.webp) (`269,0 KB`) và [`public/assets/vietnam_relief_bump_1024.webp`](../../public/assets/vietnam_relief_bump_1024.webp) (`28,0 KB`) với seed cố định `20261217`.
   - Áp dụng phối màu hypsometric + ridged fBM + hillshade Tây Bắc làm nổi rõ Hoàng Liên Sơn, Trường Sơn, Tây Nguyên và các đồng bằng sông Hồng / sông Cửu Long; thể hiện rõ thềm lục địa Biển Đông, sông Mê Kông, sông Hồng, Biển Hồ (Tonlé Sap), đảo Hải Nam tự nhiên và đường biên giới vàng kem.
   - Bỏ hoàn toàn khung vuông trắng cũ; đặt **Quần đảo Hoàng Sa** tại `(4.2, -12.2)` và **Quần đảo Trường Sa** tại `(15.6, -4.8)` với quầng san hô tự nhiên trên Biển Đông; các nhãn tiếng Việt xoay `+45°` để đọc thẳng từ góc `📷 Chéo`.
2. **Tối ưu đường chéo `-40°` & đồng bộ UV Blender (`scripts/blender/build_rokr_board_48.py`, `build_tabletop_board_56.py`):**
   - Định vị gốc ở góc `-40°` với `VN_DIAG_SCALE = 0,45` quanh tâm `(-1.2, 0.8)` qua hàm động `init_vn_diag_bounds(map_data)`, gán UV phẳng đồng nhất `assign_sea_planar_uv` cho 34 mảnh tỉnh `PROV_*`, `INDOCHINA_LAND`, `INDOCHINA_PLATEAU`, `HOANG_SA_ISLANDS`, `TRUONG_SA_ISLANDS` khớp `CENTER_SEA_WELL` (`[-18.95..18.95]`).
   - Dời 2 chồng thẻ sang góc mở Tây Nam: `CARD_CHANCE` ở `(-14.2, 8.2)` và `CARD_CHEST` ở `(-8.2, 14.2)` (đồng bộ `CardDrawRig3D.play`).
3. **Phóng đại vị tự đồng tâm `1,25×` khi nâng tỉnh (`public/app/scene3d.js`):**
   - Mỗi mảnh tỉnh giữ nguyên bản đồ địa hình + nhãn + bump (`flipY = false`), khi có chủ sẽ nâng lên theo 4 bậc (`+0.65 / +1.05 / +1.45 / +1.85`) và trượt đồng tâm theo phép vị tự `L = 1,25 × (B - (-1.2, 0.8))` (`scale` `0,45 → 0,5625`), giúp toàn bộ sa bàn sau khi sở hữu lớn hơn, dễ quan sát mà vẫn khớp khít không va chạm nhau hay chạm Trống Đồng / thành lòng biển (`margin >= 1,15` đơn vị).

---

## 2. Cơ Khí Trống Đồng Roulette 5 Pha & Camera Tự Phóng To Góc Cao

1. **Nâng cấp mô hình Trống Đồng (`scripts/blender/build_rokr_board_48.py` → `public/models/bronze_drum_wheel.glb`):**
   - Dời tâm Trống Đồng sang `DRUM_CENTER = (12.6, 0.62, -12.6)`.
   - Bổ sung **8 chướng ngại đồng (`DRUM_DEFLECTORS`)** hình thoi/xuồng xen kẽ dọc–ngang trên thành dốc `r = 3,915`, tăng chiều cao **14 vách ngăn** (`0,24 → 0,28`) và thêm vành đồng chặn bi trong `DRUM_INNER_CATCH_RING` (`r = 2,22`).
2. **Vật lý deterministic 5 pha & âm thanh (`public/app/animPresets.js`):**
   - Giữ mâm quay êm liên tục `W_IDLE = 0,24 rad/s` khi nghỉ; khi quay giải ngược chính xác để bi chạy vành ngoài ngược chiều mâm + phát âm ma sát lăn (`startBallRollHum` / `updateBallRollHum`), mất ly tâm xuống dốc tại `t2 = 1,55s`, **gõ trúng 1 trong 8 chướng ngại đồng** (`playDeflectorClack`), nảy 3 nhịp qua các vách ngăn (`playPocketBounce` + `playSlotTick`) dừng đúng hốc `targetSlot` máy chủ quyết định và lăn êm cùng `winGlowRing` bám đúng ô số, kèm tự xoay lăn theo đường đi (`_applyMarbleSelfRoll`).
3. **Auto-zoom góc cao & sửa HUD (`public/app/scene3d.js`, `index.html`, `style.css`, `main.js`):**
   - Nâng góc quay lên `y = h.drumCenterY + 18,8` (`19,42`, `z + 0,9`). Tự động zoom vào Vòng Quay Di Sản khi đang quay kể cả từ góc `📷 Chéo` hoặc `🗺️ Đỉnh`, giữ thêm `250 ms` khi chốt số rồi trượt mượt về lại góc cũ; bổ sung công tắc **`#btn-drum-zoom`** trong `⚙️ Cài đặt`.
   - Giới hạn `#qa-camera-bar` (`max-width: min(620px, calc(100vw - 240px))`) và đặt `.left-asset-drawer { z-index: 70; }` tránh đè thẻ `Người chơi 1` ở màn hình hẹp.

---

## 3. Chơi Online Nhiều Người Qua Mạng & Ổn Định WebSocket

1. **Cải tiến kỹ thuật đã thêm:**
   - **Heartbeat giữ kết nối (`src/server/NativeWsBridge.mjs`):** Server chủ động gửi frame Ping mỗi `25.000 ms` (`_heartbeatTimer.unref()` để tiến trình thoát sạch khi đóng/test), theo dõi `_isAlive` qua Pong/Ping/Text để dọn socket treo khi qua proxy cloud.
   - **Tăng thời gian chờ & tự thử lại (`public/app/main.js`):** Với máy chủ từ xa (hoặc tham số `?ws=`), đặt timeout `20.000 ms` + thử lại tự động `1` lần (`20.000 ms`) kèm thông báo đánh thức server trên `#lobby-mode-badge`, đồng thời giữ `3.500 ms` khi chạy cục bộ `localhost`.
2. **3 cách mở phòng chơi Online nhiều người (`Mã phòng 4 ký tự`):**
   - **Cùng mạng Wi-Fi / LAN:** Chạy `node src/server/index.mjs`, các máy điện thoại / iPad / laptop khác truy cập địa chỉ LAN (ví dụ máy `MSI` hiện log `http://10.10.0.214:3001`).
   - **Chơi qua Internet bằng Cloudflare Tunnel nhanh:** Mở song song `node src/server/index.mjs` và `cloudflared tunnel --url http://localhost:3001`, gửi link HTTPS được cấp cho bạn bè (hỗ trợ sẵn `/ws` cùng origin).
   - **Triển khai Server cố định trên Render.com (`render.yaml`):** Tạo Web Service từ repo GitHub sạch `monopoly-viet-3d` theo `render.yaml` có sẵn, sau đó người chơi mở web chính trên Render hoặc ghép nối qua tham số `?ws=wss://<ten-app>.onrender.com/ws`.
3. **Nếu up lên Vercel có chơi Online nhiều người với nhau được không? (Đối chiếu docs Vercel chính thức):**
   - **Nếu chỉ deploy bản tĩnh (`dist-pages`) lên Vercel:** Chơi được ngay chế độ **1 Người + 3 Bot AI** (giống GitHub Pages `https://arisutsuberuku.github.io/monopoly-viet-3d/`).
   - **Không chạy được ngay WebSocket phòng nhiều người trực tiếp trên Vercel:** Tài liệu chính thức của Vercel (`https://vercel.com/docs/functions/websockets` và `vercel-json` `maxDuration`) chỉ hỗ trợ WebSocket theo cơ chế Serverless Function (`upgradeWebSocket` + client tự reconnect khi function chạm `maxDuration`). Server hiện tại (`src/server/index.mjs` + `src/server/NativeWsBridge.mjs`) là tiến trình Node stateful giữ phòng trong RAM (`RoomManager`) và không dùng kho state dùng chung ngoài (như Redis), nên sẽ bị ngắt kết nối khi hết `maxDuration` và rơi phòng giữa các instance serverless.
   - **2 giải pháp thực tế:**
     - **Giữ nguyên code game (khuyến nghị ngay):** Chạy Frontend trên Vercel (hoặc GitHub Pages) + chạy Backend Node WS trên Render (`render.yaml`), mở game với tham số `?ws=wss://<ten-app>.onrender.com/ws`.
     - **Chạy 100% trên Vercel:** Cần refactor kết nối sang `@vercel/functions` `upgradeWebSocket`, đưa trạng thái phòng từ RAM `RoomManager` sang kho lưu trữ ngoài (ví dụ Upstash Redis) và bổ sung client reconnect/exponential backoff.

---

## 4. Bộ Thẻ Canva — Mẫu `DAHd8i98MK8` & Bản Hoàn Chỉnh 56 Trang `DAHd9EkS1Ck`

Đã giữ nguyên 100% hai bản gốc `DAHd6j4p4Mg`, `DAHO6GkS5So` và bản 3 trang mẫu Thầy đã chỉnh (`DAHd8i98MK8`, xem: `https://www.canva.com/d/NCN0FMgCFpDm1ls`). Sau đó nhân bản đầy đủ sang thiết kế **`DAHd9EkS1Ck`** (*`[v4.3.1] Cờ tỷ phú: Một vòng Việt Nam — Full Bộ Thẻ & Tiền Mới`*, **`56` trang**):

- **Link chỉnh sửa Canva (56 trang):** https://www.canva.com/d/TvTep9Da7d_EGeQ  
- **Link xem Canva (56 trang):** https://www.canva.com/d/u6z-DWHShDzttqf

| Nhóm trang | Phạm vi cập nhật & quy chuẩn đã kiểm tra trực quan | Lưu ý kỹ thuật |
|---|---|---|
| **1–34 — 34 Tỉnh/Thành** | Đúng 100% dữ liệu `data/board_graph.json` (`Giá`, `Phí qua`, 3 cấp `C1 / C2 / C3★`, thế chấp `50%`, bán công trình `50%`, chuộc `+10%`); chuẩn hóa công thức đủ cụm đất trống là **`×2 S0`** theo `GraphGameEngineCore.calculateToll`; tăng cỡ chữ bảng lên `35px` (chữ) / `37px` (số) | Đã đẩy cao bảng trên 5 trang dài chữ (`P16 Nghệ An`, `P19 Hà Tĩnh`, `P22 Đà Nẵng`, `P25 Gia Lai`, `P30 An Giang`) để không bị cắt mép dưới (`bottom <= 1046 px`) |
| **36–39 — 4 Sân bay Quốc tế** | Tân Sơn Nhất, Nội Bài, Đà Nẵng và **Cam Ranh** (đổi từ Cát Bi); `Mua: 200k`, `25k / 50k / 100k / 200k`, `Thế chấp (50%): 100k`, nhãn `45px` / số `44px`, bổ sung ghi chú quy tắc vé bay `5k/ô` (tối thiểu `40k`, chủ miễn phí / `-50%`) và danh sách sân bay kết nối | Trang `39 — Cam Ranh` hiện vẫn giữ ảnh nền Cát Bi cũ (cờ ghi chú chờ thay ảnh Cam Ranh nếu cần) |
| **40–43 — 4 Điểm Cực Tổ Quốc** | Chuẩn hóa tiêu đề chữ hoa (`ĐIỂM CỰC BẮC`, `ĐIỂM CỰC NAM`, `ĐIỂM CỰC TÂY`, `ĐIỂM CỰC ĐÔNG`), cập nhật đúng địa danh `Lũng Cú / Đất Mũi / A Pa Chải / Mũi Đôi`, giá `150k`, thế chấp `75k (+10%)`, phí `10k × bước × số Cực`, thưởng Khởi Hành `+25k / Cực`, thắng khi đủ 4 Cực (`41px`, `#111111`) | Giữ nguyên chữ script `"Vietnam"` vì font script gốc (`YAEDY9_L0nI`) thiếu dấu tiếng Việt |
| **52–56 — 5 Tờ Tiền Mới** | Bổ sung mới 5 trang kích thước `1920×1080` cho **`10k`, `20k`, `50k`, `100k`, `500k`** khớp bảng màu trong `tools/generate_temp_money_cards.py`, viền kép bo góc, huy hiệu bầu dục trung tâm và tên mệnh giá tiếng Việt | Đã kiểm tra ảnh render cả 5 trang (`10k–500k`), không tràn/xuống dòng chữ số |

---

## 5. Kết Quả Kiểm Chứng Tổng Hợp (Sau Lần Sửa Cuối)

| Hạng mục kiểm định | Kết quả thực đo | Trạng thái |
|---|---|---|
| Kiểm tra Python (`py_compile`) | `tools/generate_vietnam_relief_map.py`, `scripts/blender/build_rokr_board_48.py`, `build_tabletop_board_56.py` — `0` lỗi | ✅ PASS |
| Kiểm tra JS/MJS (`node --check`) | `NativeWsBridge.mjs`, `animPresets.js`, `scene3d.js`, `main.js` — `0` lỗi | ✅ PASS |
| Bộ test tự động (`npm test`, 3 suites) | **`88 / 88 PASS`** (`821,48 ms`, heartbeat `.unref()` thoát sạch không treo tiến trình) | ✅ PASS |
| Kiểm toán 3D (`node scripts/audit_glb.mjs`) | **`12 / 12 PASS`** (`board_tabletop_56.glb`: `14.812 / 36.000 tris`, `544,7 KB`; `vietnam_provinces_34.glb`: `14.668 / 18.000 tris`, `424,8 KB`; `bronze_drum_wheel.glb`: `5.160 / 8.000 tris`, `117,4 KB`) | ✅ PASS |
| Mô phỏng 10.000 ván (`simulate_economy.mjs`) | **`4 / 4 Gate-1 PASS`** (`56,26` bước/vòng, `23,73` vòng/ván, `29,83/34` tỉnh `S0+`, chênh 4 ghế **`1,44%`**) | ✅ PASS |
| Đóng gói GitHub Pages (`build_gh_pages.mjs`) | **`144` files · `7,06 MB`** (`< 25 MB`, đã bao gồm 2 ảnh địa hình `.webp`) | ✅ PASS |
| Browser QA (`?mode=local&qa=1&v=49` & `?v=50`) | **`0` console errors**, **`0` HTTP `>= 400`** (`vietnam_relief_2048.webp?v=50` & bump `200 OK`); đã nghiệm thu trực tiếp `final_step_107.png` (sa bàn `-40°`, không khung trắng, Đắk Lắk/Tuyên Quang nâng `1,25×`) và `final_step_119.png` (auto-zoom góc cao Vòng Quay + 8 chướng ngại đồng). Ở `860×720`, `#qa-camera-bar` cách `Người chơi 1` ~`12 px` (`overlap860 = false`) | ✅ PASS |

*(Ghi chú trung thực từ Browser QA: listener mạng của Playwright vẫn ghi nhận `3–4` request `.glb?v=49` bị gắn `net::ERR_ABORTED` thoáng qua dù server trả `200` và toàn bộ mô hình 3D tải đầy đủ; ngoài ra khi người dùng bấm thủ công nút góc trên `#qa-camera-bar`, chế độ giữ góc QA tạm khóa auto-zoom `60s` cho tới khi bấm lại `📷 Chéo` trên thanh HUD chính.)*

---

## 6. Mục Chờ Thầy Vũ Hoàng Linh Chốt

1. **GitHub (`main` + `gh-pages`):** Mã nguồn & build bản `v4.3.1` đã lên nhánh `main` (`5e674b5`) và `gh-pages` (`1d6ddcf`, live `https://arisutsuberuku.github.io/monopoly-viet-3d/`). Phần cập nhật tài liệu `TIEN_TRINH.md` & báo cáo này hiện đã đồng bộ Obsidian Vault — báo em nếu Thầy muốn push thêm commit tài liệu.
2. **Thẻ Canva `DAHd9EkS1Ck` (`56` trang):** Thầy kiểm tra lại nếu muốn thay ảnh nền **Cam Ranh** (trang 39) và quyết định có xuất bộ 56 thẻ Canva thành `.webp` thay ảnh thẻ trong `public/assets/` không.
3. **Cấu hình phòng Online WebSocket:** Có bật mặc định `confirmPaymentBeforeDeduct` & `auctionBankruptProperties` cho phòng WebSocket đa người chơi (`src/server/RoomManager.mjs`) hay tiếp tục giữ riêng ở chế độ Local.
