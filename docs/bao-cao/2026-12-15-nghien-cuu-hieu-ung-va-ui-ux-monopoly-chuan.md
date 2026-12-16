# Báo Cáo Nghiên Cứu & Triển Khai v3.2.0 — Chuẩn Hoá Hiệu Ứng 3D, UI/UX & Đồng Bộ Nhịp Chơi Monopoly

> **Ngày lập báo cáo:** 15/12/2026  
> **Người thực hiện:** Antigravity Orchestrator (Gemini 4 Neon High)  
> **Phạm vi:** Nghiên cứu chuẩn mực hiệu ứng & UI/UX từ các tựa Monopoly số hàng đầu (*Monopoly Plus*, *Monopoly 2024*, *Monopoly GO!*) và khắc phục triệt để các vấn đề thầy Vũ Hoàng Linh ghi nhận ở bản chơi thử `v3.1.0`.

---

## 1. Phân Tích Chuẩn UI/UX & Nhịp Chơi Monopoly Hiện Đại

Qua khảo sát trải nghiệm của *Monopoly Plus*, *Monopoly (2024)* và *Monopoly GO!*, điểm làm nên cảm giác "đã tay, mượt mắt, dễ đọc" của một game cờ tỉ phú số nằm ở **3 nguyên tắc thiết kế cốt lõi**:

### 1.1. Tách Bạch Trạng Thái Máy Chủ (Authoritative State) & Dòng Thời Gian Trình Diễn (Presentation Timeline)
- **Sai lầm phổ biến ở bản `v3.1.0`:** Ngay khi WebSocket nhận `state_patch`, client cập nhật ngay tức thì số tiền trên thẻ người chơi, bảng Inspector ô đích, nhật ký sự kiện và các nút hành động (`Mua đất`, `Kết thúc lượt`...) **trong khi Trống Đồng vẫn đang quay và quân cờ còn chưa rời ô xuất phát**. Điều này gây cảm giác "biết trước kết quả" (spoil), lệch nhịp hình ảnh với âm thanh và khó theo dõi tiền vừa tăng/giảm vì lý do gì.
- **Chuẩn Monopoly số:** Server vẫn giữ vai trò chốt trạng thái nhanh, nhẹ, xác thực tức thì (`< 4 KB/patch`), nhưng **Client PHẢI đưa mọi `state_patch` vào Hàng đợi Trình diễn Tuần tự (`PresentationDirector` FIFO)** và chỉ hé lộ từng mảnh thông tin đúng khoảnh khắc hiệu ứng chạm điểm chốt:
  1. **Nhịp 0 — Khoá điều khiển (`Lock Action Bar`):** Ẩn/khoá nút hành động lượt mới, hiển thị thanh trạng thái mượt (ví dụ `"🥁 Thầy Linh đang quay Trống Đồng..."`) kèm nút **`⏩ Tua nhanh`** cho phép người chơi lướt nhanh khi muốn xem lượt Bot gọn gàng.
  2. **Nhịp 1 — Quay Trống Đồng & Hé lộ bước (`Spin -> Reveal`):** Camera zoom cận xuống rìa **6 giờ** của Trống Đồng → bi rơi, mâm dừng, bi trôi quán tính nảy vào hốc → **đúng khoảnh khắc bi chốt số mới bật banner kết quả (`#dice-banner`) và ghi nhật ký bước quay**.
  3. **Nhịp 2 — Di chuyển & Sự kiện giữa đường (`Move -> Mid-path Triggers`):** Quân cờ nhảy từng bước (hoặc Máy bay 3D cất cánh bay vòng cung). Khi quân **vừa chạm qua `Khởi Hành`** mới nổ pháo vàng nhận lương; khi **vừa băng qua `Metro Hub`** mới bắn dòng tiền quá cảnh giữa hai người chơi.
  4. **Nhịp 3 — Chạm ô đích & Diễn hoạt cảnh sự kiện (`Land -> Event Choreography`):** Chỉ sau khi quân đáp chân xuống ô đích, bảng Inspector bên phải mới chuyển sang ô đó và lần lượt diễn hiệu ứng tương ứng (Lật thẻ bài 3D, Dòng tiền thuê nhà, Dựng nhà Pop-up + Nâng mảnh tỉnh lơ lửng, Mua đứt, Trạm Quỹ Lễ Hội...).
  5. **Nhịp 4 — Mở khóa hành động theo ngữ cảnh (`Context Actions`):** Sau khi mọi hoạt cảnh hạ cánh/giao dịch hoàn tất mới mở nút `Mua`, `Nâng cấp`, `Mua đứt`, `Bay Sân Bay` hoặc `Xong lượt`, bảo đảm **nhịp chạm đơn gọn gàng (Single-Tap Cadence)** và không bao giờ hiển thị nút sai pha.

### 1.2. Phân Tầng Phản Hồi (Feedback Hierarchy) — Tránh Rác Màn Hình Nhưng Vẫn Giàu Kịch Tính
| Tầng phản hồi | Loại sự kiện | Hình thức thể hiện chuẩn | Mục đích UX |
|---|---|---|---|
| **Tầng 1 — Nhẹ / Không chặn** | Qua Khởi Hành, quá cảnh Hub, đóng thuế, nhận quỹ lễ hội, mua/nâng cấp ô đất, dùng Thẻ Hành Trình | Thanh `#tx-banner` nổi ở phía trên-giữa (`1.8–2.4s`), chữ số bay 3D tại ô đất (`+X` / `-X`), **số tiền cuộn mượt (`rolling counter`)** trên thẻ người chơi, nháy `+ / -` ngắn | Người chơi nắm ngay *"ai vừa trả ai bao nhiêu, vì ô nào"* mà không phải bấm đóng pop-up liên tục |
| **Tầng 2 — Nổi bật có nhịp nghỉ** | Bốc thẻ **Cơ Hội (`?`)** hoặc **Khí Vận (`♦`)** | Lá bài 3D nhấc từ chồng bài giữa sa bàn, xoay lật giữa không trung → mở mượt **Modal Thẻ Bài 3D (`#event-card-modal`)** tự đọc sau `~2.2s` (hoặc chạm để tiếp tục ngay) trước khi áp tiền / nhảy ô | Tạo khoảnh khắc hồi hộp đúng chất *Monopoly Plus*, tách rõ bước rút bài khỏi bước dịch chuyển |
| **Tầng 3 — Kịch tính / Trọng đại** | Mua **Kỳ Quan Stage 3**, **Mua Đứt (`Takeover`)**, **Bán tài sản trả nợ / Phá sản**, **Chiến Thắng** | Pháo hoa 3D, rung nhẹ camera, sóng hào quang đôi, hộp thoại vinh danh | Ghi dấu bước ngoặt định đoạt cục diện trận đấu |

### 1.3. Nhịp Lượt Đối Thủ & Khả Năng Tùy Biến
- Lượt của đối thủ / Bot mặc định chạy tốc độ **`1.25×`** để ván 4 người luôn sôi nổi nhưng không rề rà.
- Thanh hành động đáy màn hình khi đang trình diễn luôn có nút **`⏩ Tua nhanh`** (`4.5×`) để người chơi chủ động cắt ngắn ngay hoạt ảnh nếu cần.
- Thanh HUD trên cùng giữ cố định **1 hàng duy nhất** (`<= 34px` ở `1366×768`) theo đúng quy tắc tối giản không gian sa bàn 3D.

---

## 2. Ma Trận Hiệu Ứng 3D + Âm Thanh + UI Cho Mọi Hoạt Động (15+ Hành Động)

| # | Hành động / Sự kiện | Hiệu ứng 3D trên Sa bàn | Hiệu ứng UI / HUD | Âm thanh (`SoundFX`) |
|---|---|---|---|---|
| 1 | **Quay Trống Đồng (`roll`)** | Camera zoom sát **góc 6 giờ** không vướng `DRUM_KNOB`; thả bi đồng rơi -> mâm quay -> bi trôi quán tính qua vách đồng -> nảy hốc số có **vòng sáng vàng nhấp nháy** | `#action-bar` khóa với `"🥁 Đang quay Trống Đồng..."`; chỉ bật `#dice-banner` & nhật ký **sau khi bi chốt** | Trống đồng rền + bi rơi chạm vành + tiếng *tạch-tạch* thưa dần (`playMarbleDrop`, `playSlotTick`) |
| 2 | **Đi bộ từng bước (`walk`)** | Quân cờ bật nhảy `computeHopSquashScale` từng ô (`0.16s/ô`), bóng mờ co giãn, mặt ô lún nhẹ + vòng sóng màu người chơi + bụi nhẹ | Nhật ký & camera bám sát từng bước chân | Nhạc ngũ cung tăng bậc theo từng bước (`playHop`) |
| 3 | **Bay Sân Bay (`airport_fly`)** | **Máy bay 3D (`AirplaneFlightRig3D`)** xuất phát từ sân bay nguồn: ngẩng mũi cất cánh → bay vòng cung nghiêng cánh kèm **dải vệt mây (`spawnContrail`)** nối đuôi → hạ cánh nhẹ tại sân bay đích kèm bụi đường băng; Camera điện ảnh bám theo máy bay | Thanh trạng thái `"✈️ Đang bay tới..."`, `#tx-banner` xanh lam thông báo vé & chặng bay, trừ tiền vé mượt | Tiếng động cơ lướt êm tăng -> hạ cao độ (`playAirplaneFlight`) |
| 4 | **Qua Khởi Hành (`pass_go`)** | Nổ **vòng hạt vàng (`spawnBurstRing`)** & tia sáng tại Cổng Chào 3D ngay khi bước chạm ô `0` | `#tx-banner` vàng kim `🎉 Qua Khởi Hành +17.500k+`, số tiền cuộn tăng, chữ nổi `+...` | Hợp âm 5 nốt ngũ cung rộn ràng (`playPassGo`) |
| 5 | **Quá cảnh Metro Hub (`hub_transit`)** | Bắn **dòng tiền/xu 3D (`spawnBillStream`)** từ quân người đi sang quân chủ Hub đúng bước lướt ngang | `#tx-banner` báo phí quá cảnh + tiền cuộn 2 người chơi ngay tại bước đó | Leng keng thu tiền (`playCashRegister`) |
| 6 | **Rút bài Cơ Hội / Khí Vận (`draw_card`)** | **Lá bài 3D (`CardDrawRig3D`)** từ đúng chồng `CARD_CHANCE` hoặc `CARD_CHEST` nhấc lên, xoay lật ngửa 180° bay về camera | **Modal Lật Thẻ 3D (`#event-card-modal`)** hiện tên & nội dung lá bài; nếu thẻ dịch chuyển ô sẽ nhảy vòng cung **sau khi đóng thẻ** | Tiếng lướt lá bài + chuông mở (`playCardFlip`) |
| 7 | **Trả phí tham quan (`pay_toll`)** | **Dòng tiền & xu 3D (`spawnBillStream` + `spawnCoinArc`)** bay theo đường parabol từ người nộp sang chủ đất, bật sóng tại ô đất | `#tx-banner` đỏ-vàng `"💸 [A] trả [số tiền] cho [B]"`, số tiền cuộn `(-)`/`(+)` trên 2 thẻ người chơi | Tiếng máy tính tiền *cha-ching* (`playCashRegister`) |
| 8 | **Đóng thuế hạ tầng (`tax`)** | Bắn dòng xu đỏ-vàng từ quân cờ người nộp bay vào **Quỹ Lễ Hội giữa bàn** (`(0, 2.2, 0)`) | `#tx-banner` báo thuế, cập nhật `🎁 Quỹ` tăng lên tức thì | Âm cảnh báo trầm nhẹ (`playAlert`) |
| 9 | **Nhận Quỹ Lễ Hội (`parking`)** | Cơn mưa xu vàng từ tâm bàn bay tỏa sang quân cờ người nghỉ chân tại ô `24` | `#tx-banner` xanh ngọc cộng tiền, `🎁 Quỹ` giảm tương ứng | Tiếng xu vui (`playCoin(true)`) |
| 10 | **Mua đất Stage 1 (`buy`)** | Nhà Stage 1 nhô nảy `easeOutBack` trong hốc ô, mảnh tỉnh tương ứng trên **Sa bàn Việt Nam** phát sáng chuyển màu & **bay nổi lơ lửng**, tia xu bay vào sa bàn | `#tx-banner` xanh ngọc, cập nhật `🗺️ Mở: X/34 tỉnh`, Tiến độ 3 Đường thắng & Sổ Tài Sản | Âm đàn tranh + Pop-up Stage 1 (`playPopup`, `playProvinceLift`) |
| 11 | **Nâng cấp Stage 2–3 (`upgrade`, `remote_upgrade`, `free_upgrade`)** | Công trình Stage 2/3 bật trồi lên kèm bụi vàng; Stage 3 bắn **Pháo hoa 3D** + rung nhẹ camera + mảnh tỉnh bay cao hơn | Chữ nổi `🏛️ Stage 2/3!`, cập nhật dấu sao trên Sổ Tài Sản & Tiến độ Kỳ Quan | Âm Pop-up nâng cấp (`playPopup(stage)`) |
| 12 | **Mua đứt chiến thuật (`takeover`)** | Vòng sóng đỏ-vàng `spawnBurstRing` tại ô & mảnh tỉnh, dòng tiền lớn bay sang chủ cũ, đổi màu LED + mảnh tỉnh sang chủ mới, rung nhẹ camera | `#tx-banner` cam-đỏ `"⚡ [A] mua đứt [tỉnh] từ [B]!"`, tiền 2 bên cuộn song song | Tiếng trống trầm + đồng vang (`playTakeover`) |
| 13 | **Dùng Thẻ Hành Trình (`journey_card`)** | Sóng năng lượng xanh ngọc quanh quân cờ kích hoạt trước lượt | `#tx-banner` báo hiệu lực thẻ (Xe Limo, Tàu +4, Giảm 50% phí, Vé bay...) | Chuông lật thẻ (`playCardFlip`) |
| 14 | **Bán tài sản trả nợ / Phá sản (`liquidate`, `bankrupt`)** | Hạ mảnh tỉnh đang bay về mặt nền, tắt đèn LED ô đất, rung nhẹ camera | `#tx-banner` cảnh báo đỏ, cập nhật tiền hồi vốn hoặc làm mờ người phá sản | Âm báo 2 nốt trầm (`playAlert`) |
| 15 | **Chiến thắng (`win`)** | 3 đợt **pháo hoa 3D** quanh quân cờ thắng & trung tâm sa bàn **chỉ sau khi lượt cuối diễn xong** | Mở `#winner-modal` vinh danh lý do chiến thắng (Kỳ Quan / 4 Cực / 2 Cụm / Phá sản / Hết vòng) | Nhạc chiến thắng 6 nốt (`playVictory`) |
| 16 | **Định hướng mở rộng (Giao dịch / Đấu giá)** | Khi bổ sung cơ chế thương lượng đổi thẻ hoặc đấu giá đất vô chủ ở GĐ mở rộng: ghép **đường nối 2 chiều** + **búa gõ 3D** vào đúng hàng đợi `PresentationDirector` | Hộp thoại đề nghị tối giản 2 nút (*Chấp nhận / Từ chối*), không che khu vực Trống Đồng | Nhịp búa đấu giá gõ đồng |

---

## 3. Giải Pháp Sửa 3 Lỗi Trực Quan Của Bản v3.1.0

1. **Làm sạch mặt ô 3D trên bàn cờ (Bỏ ảnh thẻ cũ trên 48 ô 3D):**
   - Trong `v3.1.0`, việc dán texture cũ từ `..\Monopoly\texture\*.png` (vốn đã chứa chữ in sẵn như *"CƠ HỘI"*, tên tỉnh...) lên mặt ô 3D gây lặp chữ và rối mắt.
   - Ở `v3.2.0`, 48 ô 3D sử dụng lại **thiết kế thẻ ROKR tối giản cao cấp**: nền giấy ngà ấm có viền đôi đồng mảnh, dải màu cụm rõ nét, huy hiệu vector sắc sảo (Cờ Cực, Máy bay, Chấm hỏi Cơ Hội, Kim cương Khí Vận, Ngôi sao Khởi Hành), chữ đậm co giãn chuẩn xác **không bao giờ lặp chữ**. Bộ 43 Thẻ Bưu Thiếp WebP chất lượng cao được giữ nguyên vẹn cho **Bảng Thẻ Bưu Thiếp Di Sản (`#deed-card-preview`)**, **Sổ Tài Sản (`#portfolio-dock`)** và **Lightbox phóng to (`#card-lightbox`)**.
2. **Sửa lỗi Trống Đồng bị trục giữa che mất bi & số (`6 giờ` phía trước):**
   - Nguyên nhân gốc: ở `v3.1.0`, mũi tên đỏ `DRUM_NORTH_POINTER` nằm ở hướng **12 giờ** (`+Y` Blender / `-Z` Three.js), trùng trục khuất phía sau cụm trục quay `DRUM_KNOB` cao khi nhìn từ góc 3/4 phía Nam.
   - Giải pháp triệt để:
     - Dựng lại `bronze_drum_wheel.glb` bằng Blender 5.1.2 (`scripts/blender/build_rokr_board_48.py`), dời mũi tên đỏ sang vị trí **6 giờ (mép trước sát camera: `DRUM_SOUTH_POINTER` tại `-Y` Blender / `+Z` Three.js)**.
     - Trong `BronzeDrumRig3D` (`animPresets.js`), đặt góc dừng tuyệt đối của hốc trúng là **`targetAz = Math.PI`** (`endRotorY = (slotTheta - Math.PI) + kTarget * 2π`), đưa viên bi thép và ô trúng nằm **chính giữa phía trước `DRUM_KNOB`**, kèm vòng sáng đồng-vàng nhấp nháy quanh hốc trúng.
     - Trong `createDrumDialTexture` (`scene3d.js`), xoay lật `Math.PI` khi vẽ từng con số & gạch chân `6`/`9` để khi ô dừng tại vị trí 6 giờ, con số **đứng thẳng đúng chiều đọc của người chơi**.
3. **Đồng bộ nhịp giữa Server, Animation 3D và UI/HUD:**
   - Bổ sung `cardsCatalog.chance` + `cardsCatalog.chest` vào `getFullSync()` (0 byte cộng thêm cho `state_patch`), tách `lastMove.cardJump` khỏi đường đi bộ trong `GraphGameEngine.mjs`, và triển khai `PresentationDirector` FIFO tại `public/app/main.js` phối hợp các hàm `Promise` từ `public/app/scene3d.js`.

---

## 4. Kết Quả Kiểm Chứng Sau Triển Khai v3.2.0

- **Kiểm tra cú pháp JS (`node --check`):** 0 lỗi trên cả `GraphGameEngine.mjs`, `animPresets.js`, `scene3d.js`, `main.js`.
- **Kiểm toán GLB (`node scripts/audit_glb.mjs`):** **11 / 11 PASS** (dựng lại thành công bằng Blender 5.1.2 với `DRUM_SOUTH_POINTER` ở hướng 6 giờ: `bronze_drum_wheel.glb` `4.392 / 8.000 tris`, `98.8 / 500 KB`; `board_rokr_48.glb` `16.008 / 22.000 tris`, `580.2 KB`; `vietnam_provinces_34.glb` `14.668 tris`, `432.5 KB`).
- **Unit & Integration Tests (`node --test`, 11 suites):** **54 / 54 PASS** (`0` fail, `0` skipped, `273.6312 ms`); kích thước tối đa **`state_patch = 3.803 bytes`** (`< 4.096 bytes`); độ trễ **`1.000` actions = `17.04 ms`** (`0.0170 ms/action < 5 ms`).
- **Mô phỏng kinh tế 10.000 ván (`node scripts/simulate_economy.mjs`):** **4 / 4 Gate-1 PASS** (`44.77` bước/vòng, `23.03` vòng/ván, `29.34 / 34` tỉnh mở 3D, `11.56` Kỳ Quan S3, **`99.51%`** ván có `>= 5` S3, chênh lệch 4 ghế **`0.92% <= 6.0%`**).
- **Playtest Trình duyệt thật (`http://localhost:3001/?v=32`, `1366×768`, phòng `CD9Z` — `Thầy Linh` vs `Bot Trạng Tí`):**
  - `0` lỗi Console; `0` HTTP errors `>= 400` (`33/33` requests khởi tạo & toàn bộ 5 file `.glb?v=32` + thẻ `.webp` trả HTTP 200); `.hud-top` giữ **1 hàng duy nhất (`30px`)**.
  - **Đồng bộ nhịp giữa animation & UI (chụp tại `~989ms` đang quay):** `#action-bar` khoá đúng ở `"⏳ 🥁 Thầy Linh đang quay Trống Đồng..."` + nút `"⏩ Tua nhanh"`, `#dice-banner` ẩn, Inspector & Nhật ký **chưa hé lộ kết quả** trước khi bi chốt và quân đáp ô.
  - **Trống Đồng góc 6 giờ (chụp cận cảnh tại `2.542ms`):** Mũi tên đỏ `DRUM_SOUTH_POINTER` ở mép dưới 6 giờ, viên bi thép nằm rõ trong ô số **`11`**, con số đứng thẳng, **100% không bị `DRUM_KNOB` che**.
  - **Mặt ô 3D ROKR tối giản + Bưu Thiếp WebP trong UI:** 48 ô 3D sạch sẽ, không còn nền thẻ cũ hay lặp chữ; mua `Lâm Đồng` & `An Giang` thấy ngay `#tx-banner`, `Sổ Thẻ`, `#deed-card-preview`, `#card-lightbox` WebP và 2 mảnh tỉnh bay nổi lơ lửng kèm nhà Blender.
