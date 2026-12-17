# Báo Cáo Kiểm Toán & Đề Xuất Chuẩn Hóa Nhịp Chơi (Pacing/Bot), Ma Trận Thao Tác–Hoạt Ảnh & Giao Diện UI/UX Monopoly Việt 3D

> **Ngày lập báo cáo:** 17/12/2026  
> **Trạng thái:** ⏳ **Chờ Thầy Vũ Hoàng Linh góp ý & chốt (`Q1–Q8`) trước khi sửa code**  
> **Phạm vi:** Rà soát thực tế toàn bộ mã nguồn hiện hành (`M2.5 / v4.2.0`), thống kê đầy đủ pha–lệnh–sự kiện trong Engine, đối chiếu 6 tựa/repo Monopoly thực tế (*Monopoly Plus*, *NEW MONOPOLY 2024*, *Marmalade MONOPOLY*, *Richup.io*, `Yakamozli/richman-3d`, `haskaomni/monopoly-3d`) và lập phương án đại tu nhịp chơi + UI/UX.  
> **Nguyên tắc thực hiện:** Mọi số liệu, dòng code, thời lượng và đánh giá đều trích từ mã nguồn và nguồn tham chiếu đã kiểm chứng trực tiếp — chưa chỉnh sửa file chạy (`src/`, `public/`, `data/`).

---

## Tóm Tắt Điều Hành (Executive Summary)

Sau phiên `16/12/2026` ([Báo cáo hoàn tất M2.5](2026-12-16-hoan-tat-m2-5-chon-the-san-bay-va-github-pages.md)), bản chơi thử đã khắc phục triệt để Z-fighting, lỗi font tiếng Việt, bổ sung chọn 1/5 thẻ `CARD_PICK` và phát hành bản web chạy độc lập trên GitHub Pages. Tuy nhiên khi trải nghiệm thực tế, game đang bộc lộ **2 điểm nghẽn lớn về cảm giác chơi**:

1. **Bot chạy quá nhanh, lượt trôi dồn và người chơi không đủ khoảng thở để hiểu chuyện gì vừa xảy ra:**
   - Lõi client và server đang bắn bước Bot theo đồng hồ cố định (`460 ms` ở `LocalMonopolyClient`, `950 ms` ở `SocketServer`) **mà không chờ hoạt ảnh 3D trình diễn xong**.
   - Các khoảng dừng giữa *đổi lượt → chốt số → đáp ô → giải quyết giao dịch* chỉ dài `0–680 ms` và bị nhân tốc độ `1,25×` ở lượt đối thủ; đặc biệt **22 / 39 loại sự kiện Engine** (trong đó có Nhà Tù Côn Đảo, Đấu Giá, Thế Chấp/Bán, Giao Dịch, Khai Cuộc chọn lượt đầu) đang rơi vào "khoảng trống `0 ms`" vì chưa có nhánh hoạt ảnh trong `PresentationDirector`.
2. **Giao diện HUD rối mắt ("4 bức tường UI"), kẹp chặt bàn cờ 3D vào giữa:**
   - Màn hình đang ghim vĩnh viễn **12 pill/nút** trên thanh trên + cột trái `258 px` (`3` khung chồng nhau) + cột phải `294 px` (`2` khung chồng nhau) — **tổng 2 cột hai bên ăn `552 px / 1366 px = 40,4%` chiều ngang** và `~86 px` chiều cao khi thanh trên xuống dòng.
   - Ngược lại, những màn hình tương tác quan trọng nhất của Monopoly (**Đấu giá**, **Quản lý Tài sản/Thế chấp**, **Giao dịch P2P**, **Dùng Thẻ đặc quyền**, **Thẻ Đất bật lớn khi đáp ô**) lại chưa có Modal chuyên dụng, đồng thời ảnh bưu thiếp cũ trong Inspector vẫn in bảng giá cũ lệch với bảng `S0..S3` `k VNĐ` mới.

---

## Phần 1 — Chẩn Đoán 5 Nguyên Nhân Gốc Khiến Bot Chạy Gấp & Thiếu Khoảng Chờ

### 1.1. Bảng 5 nguyên nhân từ mã nguồn thực tế

| # | Nguyên nhân gốc (Vị trí chính xác) | Cơ chế gây lỗi hiện tại | Tác động trực quan khi chơi |
|---|---|---|---|
| **1** | **Bắn `state_patch` mù theo timer cố định, không chờ hoạt ảnh** (`public/app/localClient.js#L31`, `#L116-123`; `src/server/SocketServer.mjs#L13`, `#L66-76`) | `LocalMonopolyClient` đặt `botStepDelayMs = 460` ms (`SocketServer` đặt `950` ms). Ngay khi engine xử lý xong bước trước, bộ đếm tự chạy bước tiếp theo **bất chấp Trống Đồng quay `2,92–3,10 s` + đi bộ `~1,2 s`**. | Một lượt Bot tốn `~4–5 s` diễn hoạt ảnh nhưng Bot 1, Bot 2, Bot 3 đã xử lý xong logic và **xả dồn `8–12` `state_patch`** vào `state.patchQueue`, rồi client phát liên hoàn không nghỉ giữa các Bot. |
| **2** | **Ép tua `1,25×` lượt Bot & thiếu khoảng thở giữa các nhịp** (`public/app/main.js#L609`, `#L642`, `#L798-884`; `public/app/scene3d.js#L2328`) | - `getSpeed = () => (state.skipRequested ? 4.8 : isOtherTurn ? 1.25 : 1.0)` làm mọi lượt Bot tự chạy nhanh hơn.<br>- Sau khi bi Trống Đồng chốt (`main.js#L642`) chỉ chờ **`280 ms`** (`224 ms` với Bot).<br>- Bước nhảy `0.17 s/ô` (`~136 ms/ô` với Bot) rồi chuyển ngay sang `NHỊP 4` (**`0 ms`** dừng nhìn ô đích).<br>- Giữa 2 `state_patch` trong `drainPatchQueue()` (`main.js#L523-534`) nghỉ **`0 ms`**, không có nhịp chuyển lượt. | Bi vừa dừng đã nhảy quân, quân vừa chạm ô đã nổ banner tiền/mua đất rồi vèo sang Bot kế tiếp, người chơi không kịp nhìn *ai đứng đâu, trả bao nhiêu, tại sao mất tiền*. |
| **3** | **22 / 39 loại sự kiện Engine trôi qua trong `0 ms`** (`public/app/main.js#L631-885` so với 39 loại `_pushEvent` trong `src/engine/GraphGameEngineCore.mjs`) | Chỉ **16 / 39** loại sự kiện có nhánh hiển thị hiệu ứng/delay (`roll`, `airport_fly`, `pass_go`, `hub_transit`, `draw_card`, `pay_toll`, `parking`, `tax`, `buy`, `upgrade`, `remote_upgrade`, `takeover`, `bankrupt`, `journey_card`, `bonus_turn`, `weather`) + `join`. **22 sự kiện v4.x** rơi khỏi `if/else if` (kể cả lỗi lệch tên: `main.js#L861` đang bắt `'liquidate'` trong khi Engine phát `'mortgage'`, `'unmortgage'`, `'sell_landmark'`; và `'jail_break_roll'` / `'jail_forced_bail'` / `'jail_stay'` không khớp `e.type === 'roll'` ở `#L637`). | Bot ra tù, đóng bảo lãnh, đấu giá, bỏ đấu giá, thắng đấu giá, thế chấp, chuộc, bán địa danh hay miễn thuế đều **lướt qua trong `0 ms`**, không banner, không âm thanh, không khoảng dừng. |
| **4** | **Ghi Nhật ký TRƯỚC khi diễn hoạt ảnh (`spoil` kết quả)** (`public/app/main.js#L735`) | Trong vòng lặp `NHỊP 4`, lệnh `appendLogEntry(ev)` nằm ở **dòng đầu tiên của vòng `for`** — chạy *trước* `await scene3d.playCardDraw()`, `#event-card-modal` và `waitPresentationMs()`. | Mắt nhìn sang Nhật ký đã thấy `"Bot mua/trúng thẻ..."` trước khi lá bài kịp lật hay tiền kịp bay. |
| **5** | **`#event-card-modal` tự đóng quá nhanh ngay cả ở lượt Người chơi** (`public/app/main.js#L401`) | `autoHold = Math.round((isChest \|\| card.action?.includes('jump') ? 2100 : 1850) / getSpeed())` áp dụng đồng loạt cho cả Người lẫn Bot (`~1,5–1,7 s` với Bot). | Người chơi mới đọc được nửa đoạn văn hóa Việt Nam trên thẻ Cơ Hội / Khí Vận thì bảng tự đóng và chuyển sang hành động tiếp theo. |

*(Lưu ý thêm phát hiện kỹ thuật nhỏ cần xử ở đợt sửa tới: `GraphGameEngineCore.mjs` phát sự kiện `branch_choice` khi người/bot chọn ngã rẽ và `main.js` hiện cũng bỏ trống; đồng thời `main.js#L1472` xóa sạch `els.journeyTray.innerHTML = ''` nên 6/7 loại Thẻ Đặc Quyền giữ tay hiện chưa có nút dùng `turn:use_card` cho người chơi.)*

---

### 1.2. Kiến trúc Nhịp chơi Chuẩn hóa đề xuất (*Presentation-Acknowledged Pacing*)

Tham khảo cách xử lý của `Yakamozli/richman-3d` (dùng hàng đợi tuần tự `async/await _chain` + `sleep()` giữa từng bước thay vì timer mù như `AI_DELAY = 700` trong `haskaomni/monopoly-3d`) và rút kinh nghiệm từ phản hồi cộng đồng về *Monopoly Plus* / *Monopoly 2024* (bị chê nặng vì không có nút điều chỉnh tốc độ):

1. **Đảo chiều đồng bộ ("Animation xong mới tới bước Bot tiếp theo"):**
   - Ở chế độ **Web Độc Lập (`LocalMonopolyClient`)**: sau khi gửi `state_patch`, client **không chạy đồng hồ 460 ms nữa**, mà đợi tín hiệu `presentation:idle` từ `PresentationDirector` (`main.js`), cộng thêm khoảng đệm chuyển bước **`450 ms`** (chia cho hệ số tốc độ) rồi mới gọi `_executeOneBotStep()`.
   - Ở chế độ **WebSocket nhiều người (`SocketServer`)**: khi phòng có Bot đang diễn lượt, máy chủ đặt thời gian chờ tối thiểu động theo hành động vừa xảy ra (lượt có quay+đi chờ ~`4.200 ms`, lượt chỉ đấu giá/mua đất chờ ~`1.400 ms`), hoặc nhận tín hiệu `client:anim_done` từ chủ phòng kèm trần timeout chống treo.
2. **Thêm công tắc 3 nấc Tốc Độ trên HUD (giải quyết điểm yếu của cả *Monopoly Plus* & *2024*):**
   - `🐢 0.8×` (**Chậm — Dễ xem**): Hợp thầy trình chiếu giảng dạy / người mới làm quen sa bàn 56 ô.
   - `▶️ 1.0×` (**Chuẩn — Mặc định**): Áp dụng đồng đều `1.0×` cho **cả Người chơi và Bot** (bỏ ép `1.25×` ngầm đối với Bot).
   - `⏩ 1.8×` (**Nhanh — Lướt Bot**): Khi người chơi đã quen luật và muốn đẩy nhanh các lượt Bot.
   - Giữ nút **`⏭️ Bỏ qua nhịp`** (`4.5×`) chỉ xuất hiện khi `animStage === 'busy'`.
3. **Tách chế độ đọc Modal giữa Người chơi và Bot:**
   - **Lượt Người chơi:** Hộp thoại Khai cuộc (`#turn-order-modal`), Thẻ sự kiện (`#event-card-modal`), Thẻ đáp đất (`#landing-deed-modal`) **KHÔNG tự đóng** — chờ người chơi đọc xong rồi bấm **`Tiếp tục`** (hoặc phím `Space`/`Enter`).
   - **Lượt Bot:** Tự giữ tối thiểu `1.800–2.400 ms` (tại tốc độ `1.0×`) để người chơi đọc kịp tiêu đề & số tiền trước khi tự đóng.
4. **4 Khoảng Thở Bắt Buộc trong 1 Lượt (tính ở `1.0×`):**
   - **Khoảng thở 1 — Bàn giao lượt (`Turn Handoff Hold`):** `650 ms` + banner đổi lượt ngắn gọn khi chuyển sang người/bot khác.
   - **Khoảng thở 2 — Chốt số Trống Đồng (`Post-Roll Hold`):** `650 ms` sau khi bi nảy xong hốc số và bật `#dice-banner`, rồi quân cờ mới bước đi.
   - **Khoảng thở 3 — Hạ cánh nhìn ô đích (`Land Dwell`):** `450 ms` sau khi quân cờ chạm ô cuối và camera ổn định góc, rồi mới mở Modal / thu tiền.
   - **Khoảng thở 4 — Chốt kết quả hành động (`Post-Event Hold`):** `650–850 ms` sau khi tiền cuộn xong / nhà nhô xong / tỉnh bay nổi xong mới mở khóa `#action-bar` hoặc nhường bước kế.

---

## Phần 2 — Bảng Chuẩn Hóa Toàn Bộ Thao Tác & Sự Kiện (11 Pha · 28 Lệnh · 39 Loại Sự Kiện)

### 2.1. Dòng thời gian chuẩn của một lượt hoàn chỉnh (`1.0×`)

```mermaid
sequenceDiagram
    participant C as "Engine / Server (Local hoặc WS)"
    participant P as "PresentationDirector (main.js)"
    participant S as "Scene 3D & Camera (scene3d.js)"
    participant U as "HUD & Modals (UI)"

    C->>P: "Gui state_patch (Trang thai moi)"
    P->>U: "Khoa #action-bar + Hien trang thai"
    P->>U: "Nhip 0: Banner Chuyen luot (650 ms)"
    P->>S: "Nhip 1: Camera Top-Down Trong Dong + Quay bi (2.920 ms)"
    S-->>P: "Chot so -> Bat #dice-banner + Ghi Log Roll"
    P->>P: "Khoang tho Post-Roll (650 ms)"
    P->>S: "Nhip 2: Camera Bam sat/POV + Nhay tung o (0.20s/o)"
    S-->>P: "Qua Khoi Hanh / Metro Hub: No phao / Ban xu dung buoc"
    P->>P: "Khoang tho Land Dwell nhin o dich (450 ms)"
    P->>U: "Nhip 3: Mo Modal ngu canh (Card Pick / Land Deed / Auction)"
    P->>S: "Nhip 4: Dien hoat anh ket qua (Nha moc / Tinh bay / Dong tien)"
    P->>U: "Ghi Log SAU hoat anh + Cuon so tien"
    P->>P: "Khoang tho Settlement (700 ms)"
    P->>C: "Gui presentation:idle (Cho phep buoc Bot tiep theo)"
```

### 2.2. Ma trận chuẩn hóa chi tiết 8 nhóm nghiệp vụ

#### Nhóm A — Phòng Chờ, Khai Cuộc & Vòng Lượt
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| `room:create`, `room:join`, `room:add_bot` · Event `join` | Chủ phòng tạo phòng, bạn bè vào bằng mã 4 ký tự hoặc thêm Bot AI | Hiện chỉ ghép danh sách trong `#lobby-modal`, không có âm thanh/nhảy badge | Âm thanh chuông nhẹ khi có người/Bot mới vào ghế | Tức thì (`0 ms` khóa) | Cập nhật danh sách ghế màu `#waiting-players-list`, ghi `eventsHistory` |
| `game:start` · Event `game_start` (`openingRolls`) | Chủ phòng bấm `🚀 Bắt Đầu Ván` (đủ `2–4` người/Bot) | **Đang `0 ms`**: bỏ qua bước trình chiếu `openingRolls`, không thấy ai quay được mấy bước để được đi đầu | Camera về góc Toàn cảnh bàn `56` ô; Cổng Khởi Hành sáng vàng; mở Modal Khai cuộc thả lần lượt **4 kết quả quay Trống Đồng chọn thứ tự lượt đầu** (`openingRolls`) + `SoundFX.playPassGo()` | **`2.200 ms`** (hoặc bấm `Bắt đầu ngay`) | Chốt thứ tự `Players[0..3]`, hiện tháng 1 (`☀️ Mùa Xuân`), chuyển `phase = PRE_ROLL`, ghi log `game_start` **sau khi đóng Modal Khai cuộc** |
| Chuyển người lượt kế (`turn:end` sang `PRE_ROLL`) | Kết thúc lượt người/Bot trước trong `endTurn()` | **`0 ms`**: chuyển thẳng không báo, Bot kế quay luôn | Camera xoay mượt về vị trí người sắp đi; tiếng chuông gõ nhẹ | **`650 ms`** (Turn Handoff Hold) | Banner giữa trên hiện `"Lượt của [Tên]"` (màu theo ghế), thẻ người chơi phát sáng viền vàng |
| `bonus_turn` | Quay trúng ô Đôi (`12⭐` hoặc `6⭐`) khi chưa quá `maxConsecutiveDoubles` | `txBanner` thoáng qua `320 ms`, dễ lọt giữa tiếng tiền | Vòng sao vàng bung quanh quân cờ (`spawnBurstRing`) + Camera giữ nguyên người chơi | **`750 ms`** | Thông báo `"★ Trúng Đôi — Thêm 1 lượt quay!"`, `phase` trở lại `PRE_ROLL` |
| `weather` | Sang vòng mới (`month` tăng `1..12`, đổi 4 mùa) | `showTxBanner` `320 ms` rất dễ bị nuốt khi Bot chạy gấp | Ánh sáng & bầu trời chuyển mượt (`Day/Storm/Night` trong `setWeatherAndRound`) + hạt mưa/nắng nhẹ `800 ms` | **`700 ms`** | Cập nhật `#hud-weather` + `#hud-round`, ghi log đổi mùa |

#### Nhóm B — Quay Trống Đồng, Ngã Rẽ & Di Chuyển Trên Sa Bàn
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| `turn:roll` (Bình thường) · Event `roll` | Người/Bot bấm `Quay Trống Đồng` ở `PRE_ROLL` | Đã có `BronzeDrumRig3D` nhưng Bot bị tua `1,25×` & nghỉ sau chốt chỉ `280 ms` | Camera nghiêng/Top-Down vào Trống Đồng → thả bi (`0.28s`) → mâm & bi quay quán tính (`2.00s`) → bi nảy hốc số ngẫu nhiên + vòng sáng vàng (`0.40s`) → âm thanh `playDrumSpin` + `playSlotTick` | Quay **`2.920–3.100 ms`** + **`650 ms`** Post-Roll Hold | Bật `#dice-banner` **chỉ sau khi bi chốt**, ghi log `roll` sau chốt; xác định `steps` & đường đi |
| Di chuyển từng bước (`lastMove.mode === 'walk'`) | Sau `roll`, `chooseBranch`, hoặc `useJourneyCard(choose_destination)` | `0.17 s/ô` hơi nhanh trên bàn 56 ô (`~136 ms` với Bot), chạm đích `0 ms` là bật ngay event | Camera `Bám sát` / `POV Nhân vật` chạy mượt đón đầu hướng cạnh; quân cờ nhảy parabol từng ô kèm co giãn `computeHopSquashScale`, bóng đổ co giãn, ô lún + gợn sóng màu ghế + ngũ cung `playHop` | **`210 ms / ô`** + **`450 ms`** Land Dwell tại ô đích | Quân đứng đúng `trackPos` (làn giữa 38% chống che chữ); chỉ mở Modal ô đích **sau 450 ms Land Dwell** |
| `turn:choose_branch` · Event `branch_choice` | Quân còn bước khi tới nút giao (`junction`) | Người chơi chưa thấy vạch sáng 2 nhánh trên sa bàn đủ rõ; Bot nhảy cóc `0 ms` ở `JUNCTION_CHOICE` | Camera giữ góc cao vùng ngã rẽ; phát sáng đường dẫn `Mũi tên nhánh`; Bot dừng `500 ms` chọn hướng để người thấy nhánh rẽ | Bot nghỉ **`600 ms`**; Người chờ bấm nút hoặc bấm mũi tên 3D | Phát log `branch_choice` rồi đi nốt số bước còn lại |
| `pass_go` (Đi ngang / dừng ô `0` Khởi Hành) | `stepNodeId === 'go_khoi_hanh'` trong lúc đi bộ | Đã bắt đúng nhịp `onStepLand` nhưng hay bị banner khác đè | Nổ vòng hạt & pháo sáng vàng ngay tại Cổng Chào 3D + `playPassGo` + tiền bay `spawnFloatingDom` | Bùng ngay tại bước chạm ô + **`550 ms`** nhấn nhẹ khi dừng hẳn | Cộng `+200k` (+ thưởng Điểm Cực), số tiền cuộn mượt; nếu đang chờ `REMOTE_UPGRADE` thì mở Modal nâng `S0→S1` |
| `hub_transit` (Quá cảnh Metro Hub) | Đi ngang qua ô đối thủ có `trait === 'metro_hub'` | Đã bắt trong `onStepLand`, cần làm rõ không bị trùng banner | Bắn tia xu/tiền xanh dương từ người đi sang chủ Hub ngay tại bước lướt ngang + `playCashRegister` | Trong bước đi + ghi log ngay lúc qua Hub | Trừ/cộng tiền cuộn đồng thời trên 2 thẻ người chơi |
| `turn:fly` · Event `airport_fly` | Tại Sân bay đã có chủ trong pha `AIRPORT_CHOICE` (hoặc thẻ Vé Bay 0đ) | Đã có `AirplaneFlightRig3D`, nhưng **khi Bot chọn không bay (`act-end`)** bị nhảy cóc `0 ms` | Cất cánh ngẩng mũi → bay vòng cung kèm vệt mây contrail → hạ cánh bụi đường băng (`AirplaneFlightRig3D`) + Camera bám máy bay + `playAirplaneFlight` | Bay **`1.550 ms`** + **`450 ms`** Land Dwell sau hạ cánh | Trừ vé khoảng cách (`0đ / 50% / 100%`), không nhận `+200k` qua Khởi Hành, đáp vào Sân bay đích và giữ `TURN_END` |

#### Nhóm C — Đất Đai, Công Trình 3 Cấp, Thuê & Mua Đứt
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| Dừng ở ô trả phí (`pay_toll`) | Vào Tỉnh / Sân bay / Điểm Cực thuộc sở hữu đối thủ (không thế chấp) | Tiền cuộn & banner chỉ đợi `580 ms` (`464 ms` Bot), không rõ công thức phí (nhất là Điểm Cực) | Camera giữ cận cảnh ô & đối thủ; bắn dòng tiền + cung đồng xu parabol đỏ từ người trả sang chủ đất (`spawnBillStream` + `spawnCoinArc`) + `playCashRegister` | **`1.100 ms`** (có hiện công thức trên thẻ đáp đất) | Hiển thị rõ công thức (`10k × bước × số Cực` / bảng `S0..S3`), cuộn tiền 2 bên, ghi log `pay_toll` **sau khi tiền bay xong** |
| Dừng tại ô đang thế chấp (`mortgaged_visit`) | Vào đất đối thủ đang bật cờ thế chấp (`m = 1`) | **Đang `0 ms`** (không banner, không dừng) | Ô đất nháy viền xám nhẹ + huy hiệu khóa thế chấp | **`650 ms`** | Banner thông báo `"Miễn phí — Đất đang thế chấp"`, ghi log `mortgaged_visit` |
| `turn:buy` · Event `buy` | Mua Tỉnh (`S0`), Điểm Cực (cắm cờ lồng kính) hoặc Sân Bay (lồng kính) ở `LAND_RESOLVE` | Đợi `620 ms`, mảnh tỉnh trên sa bàn mới bắt đầu nhô lên thì đã qua lượt Bot | Nhà / Cột cờ / Lồng kính ROKR bật `easeOutBack` (`0.65s`); **mảnh tỉnh trên Sa bàn sáng màu ghế và bay nổi lơ lửng**; chip `P1-ĐẤT` gắn mép ngoài ô; âm `playPopup` + `playProvinceLift` | **`1.050 ms`** | Giảm tiền cuộn, cập nhật dải chấm màu sở hữu trên thẻ người chơi, ghi log `buy` **sau khi tỉnh nổi** |
| `turn:upgrade`, `turn:remote_upgrade` · Events `upgrade`, `remote_upgrade` | Ghé lại tỉnh mình xây `S1→S3`, qua Khởi Hành nâng `S0→S1`, hoặc dùng thẻ nâng `S1→S2` | `620 ms` chưa kịp ngắm pháo hoa Kỳ Quan `Stage 3` và lồng kính ROKR bật sáng | Camera zoom nhẹ ô nâng cấp + mảnh tỉnh tương ứng; công trình mới nhô nảy `easeOutBack`; nếu **Stage 3**: bật lồng kính phát sáng + pháo hoa `spawnFireworks` + rung nhẹ camera | Stage 1–2: **`950 ms`** · Stage 3 Kỳ Quan: **`1.450 ms`** | Cập nhật bậc sao (`S1/S2/S3`), tăng tiền thuê, kiểm tra điều kiện thắng 5 Kỳ Quan 3 miền |
| `turn:takeover` · Event `takeover` | Mua đứt tỉnh đối thủ ở cấp `< 3` (`1,75×` giá gốc) | Đợi `680 ms`, quá ngắn cho một pha cướp đất lớn | Sóng xung kích đỏ-vàng `spawnBurstRing` + đổi màu LED ô & màu mảnh tỉnh sang chủ mới + dòng tiền lớn bay sang chủ cũ + rung nhẹ camera + `playTakeover` | **`1.250 ms`** | Chuyển quyền sở hữu, cuộn tiền 2 bên, hiện banner đặc biệt `⚡ Mua đứt` |

#### Nhóm D — Đấu Giá Công Khai (`AUCTION`)
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| `turn:decline_buy` · Event `auction_start` | Người/Bot từ chối mua ô vô chủ → chuyển sang `AUCTION` | **Chưa có Modal Đấu giá & `0 ms` delay**; người chơi không thấy ai đang đấu | Hiện `#auction-modal` giữa màn hình (2 cột: Thẻ đất + 4 ghế đấu giá); hiệu ứng gõ búa mở phiên | **`800 ms`** mở màn | Khóa ô đất đang đấu giá, highlight người có lượt trả giá đầu tiên (`currentBidderIdx`) |
| `auction:bid` · Event `auction_bid` | Người/Bot bấm trả giá (`+10k / +20k / +50k / +100k`) | **Đang `0 ms`**! Các Bot tự bid với nhau xong trong chớp mắt, người chơi chỉ thấy dòng log cuối | Nháy thẻ ghế của người vừa nâng giá + số tiền giá cao nhất nảy scale (`popInline`) + tiếng gõ chuông nhỏ | **`650 ms`** mỗi nhịp Bot bid | Cập nhật `currentBid`, `highestBidderId`, `% so với giá niêm yết` |
| `auction:pass` · Event `auction_pass` | Người/Bot rút khỏi phiên đấu giá | **Đang `0 ms`** | Làm mờ (dim) badge của người vừa rút + gắn nhãn `"Đã rút"` trên `#auction-modal` | **`450 ms`** (nếu là Bot) | Loại khỏi `activeBidders`; chuyển người kế hoặc chốt phiên |
| Kết thúc đấu giá (`auction_won`, `auction_end`) | Còn 1 người giữ giá cuối hoặc tất cả bỏ cuộc | **Đang `0 ms`** (mất luôn cảnh người thắng nhận tỉnh lơ lửng!) | Đập búa 3D (`🔨 CHỐT GIÁ!`) → nếu thắng: chạy ngay hiệu ứng bật nhà/cờ + mảnh tỉnh bay nổi & bắn tiền vào ngân hàng; nếu 0 ai mua: đóng êm | Thắng: **`1.300 ms`** · 0 ai mua: **`700 ms`** | Chuyển đất cho người thắng, trừ tiền cuộn, đóng `#auction-modal`, ghi log cuối |

#### Nhóm E — Rút Chọn 1/5 Thẻ Cơ Hội / Khí Vận & 7 Thẻ Đặc Quyền
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| Đáp ô Cơ Hội / Khí Vận → `CARD_PICK` (Chưa chọn) | Đáp ô `chance` hoặc `chest` → mở `pendingCardPick` | Bot tự bốc trong `0 ms` ở `main.js` — người chơi **không hề thấy Bot rút lá nào** | **Lượt Người:** Mở `#card-pick-modal` với 5 lá bài xáo quạt trong `0.6s`, chờ click lá `0..4`.<br>**Lượt Bot:** Hiện `#card-pick-modal` ở chế độ *"Bot đang chọn 1/5 lá..."* và sáng highlight lá Bot chọn trước khi lật | Người: **Chờ bấm** · Bot: **`900 ms`** xáo + chọn lá | Gửi `turn:pick_card` (`slotIndex`), chuyển sang `draw_card` |
| `turn:pick_card` · Event `draw_card` (và `cardJump`) | Mở lá bài đã chọn (tăng/giảm tiền, thưởng, sửa công trình, dịch chuyển `cardJump`, cấp thẻ giữ tay) | Lỗi `appendLogEntry` trước modal + modal tự đóng sau `1.85s` làm người chơi đọc không kịp | `CardDrawRig3D` nhấc lá từ chồng giữa bàn (`0.68s`) → lật 3D mở `#event-card-modal`:<br>- **Người chơi:** Chờ bấm `Tiếp tục` (`Space`/`Enter`).<br>- **Bot:** Giữ đọc tối thiểu **`2.200 ms`** (nhưng bấm tua được).<br>Sau khi đóng thẻ mới diễn dòng tiền / nhảy vòng cung `playCardJump` | Người: **Chờ bấm** · Bot: **`2.200 ms`** đọc + **`650 ms`** áp hiệu ứng | Áp tiền / Quỹ Lễ Hội / dịch chuyển ô / nhận thẻ đặc quyền; nếu nhảy tới ô mới sẽ đợi `450 ms` Land Dwell |
| `turn:use_card` · Event `journey_card` (và kích hoạt từ túi) | Đầu lượt `PRE_ROLL` dùng `choose_destination` / `remote_upgrade_stage2` / `toll_shield_half` / `build_discount_50` / `tax_amnesty_shield` / `free_flight_voucher` | **6/7 thẻ đặc quyền chưa có nút kích hoạt trên `main.js`** (`journeyTray` bị xóa rỗng!) | Sóng năng lượng xanh ngọc quanh quân cờ (`spawnBurstRing`) + mở Modal chọn ô đích (với `choose_destination` / `remote_upgrade_stage2`) + `playCardFlip` | **`750 ms`** (ngoài thời gian đi/nâng nếu có) | Tiêu thụ thẻ, gắn buff lượt (`tollDiscountFactor`, `buildDiscountFactor`, `taxExemptPending`, `hasFreeFlight`), hiện chip buff trên thẻ người chơi |

#### Nhóm F — Hệ Thống Nhà Tù Côn Đảo (`nha_tu_con_dao` & `vao_tu`)
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| `go_to_jail` (Đáp ô Vào Tù `42`, quay Đôi lần 3, hoặc Thẻ bắt vào tù) | Điều kiện vào tù trong `GraphGameEngineCore._sendToJail` | **Đang `0 ms`**, quân bị dịch tức thời không có cảnh bay vào song sắt | Camera zoom về Góc `14` Nhà Tù Côn Đảo; cảnh báo nhấp nháy đỏ (`playAlert`); quân cờ **bay vòng cung cao nhốt thẳng vào ô song sắt cam** `jailCellPos` + khóa song sắt sáng lên | **`1.250 ms`** | Đặt `inJail = true`, gắn badge `🔒 Tù (0/3)` trên thẻ người chơi, kết thúc lượt |
| `jail_stay` | Trong tù bấm `Quay Trống` nhưng không trúng `12⭐` (lượt 1 hoặc 2) | **Lỗi matching**: `NHỊP 1` chỉ tìm `e.type === 'roll'`, nên sau khi quay trượt bị trôi qua trong `0 ms` | Quay Trống Đồng như `roll` → chốt số khác `12⭐` → hiển thị `#tx-banner` màu xám-cam `"🔒 Chưa trúng 12⭐ (Lượt X/3)"` + rung nhẹ song sắt `playAlert` | Quay **`2.920 ms`** + **`750 ms`** báo ở lại tù | Tăng `jailTurns`, giữ nguyên vị trí trong song sắt |
| `jail_break_roll`, `jail_bail`, `jail_card_used`, `jail_forced_bail` | Thoát tù do trúng `12⭐`, đóng `50k` (`jail:pay_bail`), dùng *Lệnh Đặc Xá* (`jail:use_card`), hoặc ép nộp ở lượt 3 | **Toàn bộ `0 ms`**, không thấy quân bước từ song sắt ra Làn Thăm Di Tích | Quân nhảy nhẹ từ `jailCellPos` sang `jailVisitPos` + hào quang xanh lá (`spawnBurstRing`) + nếu đóng `50k`: bắn xu `50k` vào Quỹ Trạm Nghỉ giữa bàn + `playCoin(true)` | **`850 ms`** (+ quay/đi nếu có) | Đặt `inJail = false`, gỡ icon khóa, cho phép di chuyển hoặc quay |

#### Nhóm G — Tài Chính, Thuế, Trạm Dừng Nghỉ, Thế Chấp & Phá Sản
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| `parking`, `tax`, `tax_exempt` | Đáp ô `28` Trạm Dừng Nghỉ Cao Tốc (nhận 50% Quỹ) hoặc ô Thuế (đóng vào Quỹ) | `tax_exempt` đang **`0 ms`**; `parking`/`tax` chỉ chờ `520–540 ms` | - `parking`: Mưa xu vàng từ tâm Quỹ bay sang quân cờ + `playCoin(true)`.<br>- `tax`: Dòng xu đỏ từ quân cờ bay vào Quỹ + `playAlert`.<br>- `tax_exempt`: Khiên vàng lóe quanh quân cờ + banner xanh `"🛡️ Miễn 100% Thuế"` | **`850 ms`** (`tax_exempt`: `700 ms`) | Cập nhật Quỹ Lễ Hội `#hud-pot` và tiền cuộn |
| `property:mortgage`, `property:unmortgage`, `property:sell_landmark` · Events `mortgage`, `unmortgage`, `sell_landmark` | Quản lý tài sản lúc cần vốn hoặc trả nợ (`DEBT_RESOLVE`) | **Gãy khớp tên event!** `main.js#L861` chỉ nghe `'liquidate'` nên `mortgage`, `unmortgage`, `sell_landmark` đều **`0 ms`**, lại **chưa có UI cho người chơi chủ động Thế chấp / Chuộc / Bán** ngoài nợ | - `mortgage`: Ô đất ngả màu xám mờ + gắn tem `THẾ CHẤP`, tiền ngân hàng bay vào người + gợn sóng đỏ nhẹ.<br>- `unmortgage`: Gỡ tem xám, sáng lại màu chủ + tiền bay ra.<br>- `sell_landmark`: Hạ nhà/kỳ quan xuống 1 bậc + hạ bớt độ cao mảnh tỉnh trên sa bàn + tiền hồi vốn | **`750 ms`** | Cập nhật trạng thái `m` / `s` trong Sổ Tài Sản, cuộn tiền chính xác |
| `debt_warning`, `turn:declare_bankruptcy` · Events `debt_warning`, `bankrupt` | Tiền `< 0` sau khi trả phí/thuế hoặc tuyên bố phá sản | `debt_warning` **`0 ms`**; `bankrupt` dừng `540 ms` quá gấp | - `debt_warning`: Rung nhẹ camera + viền đỏ cảnh báo trên thẻ người âm tiền + `playAlert`.<br>- `bankrupt`: Tắt đèn LED toàn bộ ô người thua, hạ mảnh tỉnh về nền gỗ, mờ xám thẻ người chơi + `playAlert` | `debt_warning`: **`700 ms`** · `bankrupt`: **`1.400 ms`** | Chuyển quyền `DEBT_RESOLVE` (hoặc loại khỏi ván / chuyển tài sản cho chủ nợ) |

#### Nhóm H — Giao Dịch P2P (`TRADE`) & Vinh Danh Chiến Thắng (`GAME_OVER`)
| Thao tác / Lệnh / Event | Nguyên nhân kích hoạt | Hiện trạng đang thiếu / lỗi | Hoạt ảnh 3D + Camera + Âm thanh chuẩn hóa | Thời lượng & Khoảng chờ (`1×`) | Kết quả trạng thái & Phản hồi UI |
|---|---|---|---|---|---|
| `trade:propose`, `trade:respond`, `trade:cancel` · Events `trade_proposed`, `trade_rejected`, `trade_completed` | Người chơi đề nghị đổi tiền/đất/thẻ với đối thủ hoặc Bot phản hồi | **Chưa có hoàn toàn Modal Giao dịch trong `main.js`** và **`0 ms`** cho cả 3 event | - Đề nghị: Bật `#trade-modal` 2 cột cho người nhận (hoặc badge chờ Bot nghĩ `700 ms`).<br>- Chấp nhận (`trade_completed`): Bắn 2 luồng xu + chuyển màu đồng loạt các ô đất/mảnh tỉnh trao đổi + `playTakeover`.<br>- Từ chối: Thông báo nhẹ | Đề nghị/Từ chối: **`650 ms`** · Hoàn tất: **`1.200 ms`** | Cập nhật tiền, quyền sở hữu trên sa bàn & Sổ Tài Sản hai bên |
| Chiến thắng (`GAME_OVER`) | Đạt 5 Kỳ Quan 3 miền / 4 Điểm Cực / 2 Cụm màu / Sống sót cuối / Hết 24 vòng | Chuyển ngay sang `#winner-modal`, dễ che mất pháo hoa 3D nếu vừa kết thúc lượt | Nổ **3 đợt pháo hoa 3D liên hoàn** quanh quân cờ thắng & sa bàn (`playVictoryFx`) trong `1.200 ms` trước khi trượt mượt `#winner-modal` | **`1.200 ms`** ngắm pháo hoa + mở Modal Vinh danh | Hiển thị bảng vinh danh lý do thắng & tổng kết tài sản 4 người |

---

## Phần 3 — Nghiên Cứu Thực Tế Giao Diện Chuẩn Monopoly (So Sánh 6 Nguồn Đã Kiểm Chứng)

### 3.1. Chẩn đoán thực trạng rối mắt của `Monopoly Việt` hiện tại

Kiểm tra trực tiếp mã HTML/CSS (`public/index.html`, `public/app/style.css`) và ảnh chụp chơi thử thực tế (`final_step_11.png` tại khung `1366×768`) cho thấy giao diện đang mắc **4 "bức tường UI"** khiến người chơi không biết nhìn vào đâu:

1. **Thanh trên (`.hud-top`) nhồi 12 pill/nút cùng một hàng** (`public/index.html#L31-48`):
   - Bên trái (`5` pill): Phòng `4EJR`, `Vòng 2/24`, `Mở: 2/34 tỉnh`, `☀️ Nắng Đẹp`, `🎁 Quỹ: 100k (100k)`.
   - Bên phải (`7` nút): `Xem đối thủ`, `Giao diện Tối/Sáng`, `Tự động`, `Âm thanh`, `Cam`, `Đồ hoạ`, `Đổi phòng`.
   - Khi màn hình hẹp hơn `1180 px` (`style.css#L1227`), thanh trên bị vỡ thành 2 dòng đẩy cả 2 cột xuống `top: 86px`, che phủ phần mép trên bàn cờ.
2. **Cột trái cố định `.left-column` (`width: 258px`, `style.css#L433`) xếp 3 hộp chồng cao tới đáy:**
   - `#players-dock` (thẻ 2–4 người chơi) + `#victory-tracker` (3 thanh % tiến độ thắng) + `#portfolio-dock` (lưới ảnh bưu thiếp các ô đã mua). Khi lên đủ 4 người và mua 6–8 tỉnh, cột trái kéo dài kín dọc màn hình bên trái.
3. **Cột phải cố định `.side-panel` (`width: 294px`, `style.css#L637`) luôn chiếm trọn cạnh Đông bàn cờ:**
   - Gồm 2 hộp nặng vĩnh viễn: **Inspector ô đang chọn** (tiêu đề + ảnh bưu thiếp `122 px` + mô tả + `4` hàng giá `S0..S3`, cao `~340 px`) và **Nhật ký diễn biến** (`#event-log`, `10` dòng, cao `~185 px`).
   - **Điểm gây nhiễu trực tiếp đã nhìn thấy trong ảnh `final_step_11.png`:** Ảnh bưu thiếp cũ (*TP. Cần Thơ*) in sẵn bảng giá cũ ngay trong ảnh (`1.5M`, `500`...) nằm *ngay phía trên* bảng `S0..S3` mới (`Thu 10k / 35k / 85k / 175k`), khiến người chơi đọc **2 bộ số tiền mâu thuẫn nhau** trên cùng 1 khung!
   - **Cộng gộp 2 cột:** `258 px + 294 px + lề 20 px = 572 px / 1366 px` (**`41,9%`** chiều ngang màn hình, riêng thân 2 cột là **`40,4%`**) bị tường chữ & nút che kín, ép sa bàn 3D lọt thỏm vào khoảng trống hẹp ở giữa.
4. **Đáy màn hình & Nhãn 3D chồng chéo (`public/index.html#L99-103`, `public/app/scene3d.js#L1914`):**
   - Đáy màn hình ghép 3 lớp (`#phase-guide` + `#journey-tray` + `#action-bar`), đồng thời nhãn 3D `.node-label` của ô cạnh Nam (như `TP. Cần Thơ` trong `final_step_11.png`) chiếu thẳng lên vị trí sát mép trên `#phase-guide`.
   - Trong khi đó, **4 tính năng bắt buộc của Monopoly lại đang thiếu hẳn Modal trực quan:** `#auction-modal` (Đấu giá), `#trade-modal` (Giao dịch), `#property-manager-modal` (Thế chấp/Chuộc/Bán chủ động) và `#landing-deed-modal` (Thẻ đất phóng to theo ngữ cảnh khi đáp ô).

---

### 3.2. Bảng đối chiếu 6 tựa game & repo mã nguồn mở thật

| Nguồn tham chiếu (Đã kiểm chứng) | Cách bố trí HUD & Không gian 3D | Cách xử lý Nhịp & Tương tác đáng học | Sai lầm / Điểm yếu đã được xác nhận PHẢI TRÁNH |
|---|---|---|---|
| **1. Ubisoft *Monopoly Plus*** (2014 — Steam AppID `562810`) | Bàn 3D sống chiếm **~80–85% màn hình**. Góc trên-trái/phải chỉ hiện thông tin phòng/cài đặt tối giản; danh sách người chơi (Avatar + Tiền + Tài sản tóm tắt) neo gọn một rìa; thanh nút ngữ cảnh neo **góc dưới-phải** (`Quay`, `Quản lý`, `Đấu giá`). | - Thẻ Đất (`Title Deed`), **Đấu giá** (hiện Thẻ giữa + người giữ giá cao nhất + nút `+10/+50` + Pass) và **Giao dịch** đều bật dạng Modal giữa màn hình rồi **đóng sạch sau khi xong**.<br>- Hỗ trợ *Fast Mode* & *Speed Die* rút gọn độ dài ván. | Phàn nàn nhiều trên Reddit: thiếu nút chỉnh tốc độ AI (`Turbo AI`), hoạt ảnh bắt buộc lặp lại gây mất nhịp và phải chui qua nhiều menu con mới xem được đất đối thủ. |
| **2. Ubisoft *NEW MONOPOLY*** (2024 — Steam AppID `2929170` · Ảnh thực tế `art/references/board_standard/monopoly2024_*.jpg`) | Triển khai triệt để phong cách **Tabletop trên bàn gỗ sồi**: đặt **4 Playmat** ở ngoài bàn chứa tiền giấy & thẻ sở hữu ngay trên bàn 3D (`monopoly2024_topdown.jpg`); tối đa hóa độ rõ chữ (`>= 28 px` ở `1080p`), không phân biệt thông tin chỉ bằng màu (chuẩn Ubisoft Accessibility). | - Thiết kế Trade & Auction 2 cột trực quan hơn bản 2014.<br>- Cho phép người chơi bấm nút bỏ qua (`Skip`) phần di chuyển tự động khi cần. | Đánh giá *"Mostly Negative"* trên Steam/Reddit do **camera lượn quá đà gây chóng mặt**, **animation rườm rà ăn lẹm vào bộ đếm giờ lượt**, và **HUD che/ẩn tài sản đối thủ khó tra cứu nhanh**. |
| **3. Marmalade Game Studio *MONOPOLY*** (iOS / Android / PC) | Neo UI **sát mép** (*Non-Intrusive Edge Anchoring*), **không cột phải cố định**. Vùng đáy là thanh thao tác lớn chuẩn *Fitts's Law* cho cảm ứng. Được cộng đồng Reddit đánh giá cao nhất về độ sạch & dễ đọc. | **Hiển thị dải màu cụm đất sở hữu ngay trên mỗi thẻ người chơi** (liếc 1 giây biết ngay ai đang nắm cụm nào mà không cần mở menu con!). Chạm vào ô đất hoặc thẻ người chơi mới mở bảng chi tiết. | Giao diện phẳng kiểu mobile đôi khi thiếu cảm giác "sở hữu cơ khí/sa bàn 3D" — đây chính là chỗ *Monopoly Việt 3D* nổi trội nhờ sa bàn 34 tỉnh nổi lơ lửng & lồng kính ROKR. |
| **4. Richup.io** (Game web Monopoly phổ biến) | Màn hình rộng thoáng với **1 thanh rìa gọn bên phải hoặc trên** chứa danh sách người + tab Chat/Log; bàn vuông ở trung tâm luôn sạch sẽ, **không có bảng Inspector mở thường trực**. | Bấm vào bất kỳ ô nào trên bàn mới mở Pop-up Thẻ Đất; Đấu giá & Giao dịch thiết kế 2 bên rất nhanh gọn, hiển thị tổng giá trị cân bằng ngay khi kéo tiền/đất. | Với giao diện thuần 2D/phẳng, người chơi cần nhìn log chữ nhiều nếu thiếu ticker ngắn gọn nổi bật khi chuyển lượt. |
| **5. GitHub [`Yakamozli/richman-3d`](https://github.com/Yakamozli/richman-3d)** (Three.js 3D 52 ô, AI & Blind Card Pick — đã đọc trực tiếp `index.html`, `style.css`, `js/game.js`, `js/ai.js`, `js/ui.js`) | **0 cột phải!**<br>- `#topbar` trên cùng gồm 3 phần: Logo nhỏ + **1 `#turn-banner` trung tâm** + 5 nút icon nhỏ (`Cam`, `Nhạc`, `Luật`, `Tiếng`, `Chơi mới`).<br>- Bên trái: `#players` (`224 px`) và bên dưới là `#log` gọn (`224 px`, `max-height: 34vh`).<br>- Đáy giữa: `#controls` với khay thẻ + 2 nút lớn (`盖房 Xây`, `掷骰子 Quay`). | - **Giải quyết triệt để lỗi Bot chạy gấp** bằng chuỗi `this._chain = this._chain.then(async () => ...)` kết hợp `await this.sleep(450)` + `await this.hooks.scene.rollDice(...)` + `await this.moveForward(...)`: **tuyệt đối không chạy bước Bot sau trước khi hoạt ảnh bước trước resolve**.<br>- Dùng `modals` động (`showTileInfo`, `openPortfolio`, `pickCard` lật 3D CSS `.card-flip`) thay vì dán bảng vĩnh viễn che 3D. | Font nhỏ trên bảng log nếu chữ dài quá 2 dòng; không có nút chỉnh tốc độ `0.8× / 1× / 1.8×` trực tiếp ngoài HUD. |
| **6. GitHub [`haskaomni/monopoly-3d`](https://github.com/haskaomni/monopoly-3d)** (Vite + React + R3F + Three.js + Zustand — đã đọc trực tiếp `App.tsx`, `Hud.tsx`, `Modals.tsx`, `store.ts`) | **0 cột phải!**<br>- Trái: `.hud-left` chỉ chứa danh sách thẻ người chơi (tiền mặt + tổng tài sản + số thẻ miễn tù).<br>- Trên giữa: `.hud-top` **1 thanh duy nhất** báo Vòng + Lượt ai + Xúc xắc vừa tung + Ô đang đứng.<br>- Đáy giữa: `.action-bar` gồm **5 nút rõ ràng** (`Quay/Xong lượt`, `Thẻ`, `Giao dịch`, `Xây dựng/Quản lý`, `Túi đồ`). | Toàn bộ nghiệp vụ nặng tách gọn thành các Modal độc lập (`BuyModal`, `AuctionModal`, `CardToast`, `ManageModal`, `TradeModal`, `BackpackModal`) giúp Canvas 3D thoáng hoàn toàn ở mọi thời điểm chơi. | `store.ts` dùng `aiTimer = setTimeout(step, AI_DELAY)` (`AI_DELAY = 700` ms) chạy độc lập với Three.js — **đây chính là anti-pattern gây trôi nhanh giống hệt lỗi hiện tại của ta (`460 ms`)**. |

*(Ghi nhận thêm 3 repo web Monopoly khác đã kiểm tra cấu trúc: [`FatPaper-1874/mine-monopoly`](https://github.com/FatPaper-1874/mine-monopoly) ★553 tách Engine chạy trên Web Worker + UI overlay sạch; [`zhongyi-tong/monopoly`](https://github.com/zhongyi-tong/monopoly) ★161 dùng Three.js + WebSocket; [`lFandoriNl/monopoly`](https://github.com/lFandoriNl/monopoly) ★28 tổ chức tách module `board`, `players`, `modals` sạch theo chuẩn React).*

---

## Phần 4 — Đề Xuất Thiết Kế Lại UI/UX ("Clean Tabletop HUD")

Mục tiêu cốt lõi: **Giải phóng từ ~58% lên `>= 82%` diện tích màn hình cho Sa bàn 3D & 4 Playmat**, bỏ hoàn toàn cột phải cố định, giảm số phần tử luôn hiện từ `18+` xuống còn **3 vùng mép mỏng**, nhưng vẫn truy cập đủ 100% tính năng qua Modal ngữ cảnh đúng lúc.

### 4.1. Bố cục mới đề xuất (Wireframe ASCII)

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ [Vòng 2/24 · ☀️ · Quỹ 100k · 2/34t · 4EJR]   [ 🥁 Lượt: Bot Trạng Tí ]   [🎥 Cam] [▶️ 1.0×] [⚙️] │  <= HUD TOP (<= 38px, 3 cụm)
├───────────────┬────────────────────────────────────────────────────────────┤
│ ● Trạng Tí  🤖│                                                            │
│   1.160k      │                                                            │
│   ■■ □□ ■     │                                                            │
│───────────────│                  KHÔNG GIAN SA BÀN 3D                      │
│ ● Bạn (P1) ★  │           (CHIẾM >= 82% DIỆN TÍCH MÀN HÌNH)                │  <= CẠNH PHẢI: TRỐNG HOÀN TOÀN!
│   1.400k      │      Mở Landing Deed / Card Pick / Auction / Trade        │     (Bấm vào ô đất hoặc người chơi
│   ■■■ □       │           dạng POP-UP tập trung rồi đóng sạch!             │      mới mở Drawer/Modal gọn nhẹ)
├───────────────┘                                                            │
│ 📜 [2 dòng ticker sự kiện vừa xảy ra · Bấm 📜 để mở lịch sử 25 dòng]      │
│                                                                            │
│             ┌───────────────────────────────────────────────┐              │
│             │ [ 🥁 QUAY TRỐNG ĐỒNG ]  🗂️ Tài sản · 🤝 Đổi · 🎒 Thẻ (1) │  <= HUD BOTTOM (Fitts's Law)
│             └───────────────────────────────────────────────┘              │
└────────────────────────────────────────────────────────────────────────────┘
```

### 4.2. Chi tiết thay đổi từng vùng HUD (So sánh Trước → Sau)

1. **Thanh trên (`.hud-top` — từ 12 pill rút còn 3 cụm, cao `<= 38 px`, không rớt 2 dòng):**
   - **Cụm trái (1 pill gộp):** `Vòng 2/24 · ☀️ · Quỹ 100k · Mở 2/34` (+ mã phòng `4EJR` chỉ hiện khi đang chơi Multiplayer WS).
   - **Cụm giữa (`#turn-banner` thống nhất):** Thay thế hoàn toàn `#phase-guide` bị kẹp dưới đáy; hiển thị rõ lượt ai, pha hiện tại hoặc trạng thái quay/di chuyển với viền màu đúng người chơi đang đi.
   - **Cụm phải (3 nút chính):**
     - `🎥 Cam` (đổi 4 góc nhìn: `Bám sát` / `POV` / `Từ trên xuống` / `Toàn cảnh`),
     - `▶️ 1.0×` (bấm chuyển vòng **`0.8×` → `1.0×` → `1.8×`**),
     - `⚙️ Cài đặt` (mở Popover gọn chứa 6 tuỳ chọn ít bấm trong trận: *Giao diện Sáng/Tối*, *Ngày/Đêm*, *Âm thanh*, *Chất lượng đồ hoạ*, *Xem đối thủ*, *Đổi phòng*).
2. **Mép trái (`#players-dock`, thu gọn từ `258 px` → `214 px`, BỎ `#victory-tracker` & `#portfolio-dock` cố định):**
   - Mỗi thẻ người chơi hiển thị `4` thông tin thiết yếu (theo chuẩn *Marmalade*):
     1. Avatar/Chấm màu + Tên + icon trạng thái (`🤖`, `🔒 Tù`, `👁️ Đang bám`),
     2. Tiền mặt + delta `+ / -` nhấp nháy,
     3. **Hàng chấm màu cụm đất sở hữu mini** (`■■ □□` — nhìn 1 giây biết ai đang gần độc quyền cụm nào & đang cầm mấy Điểm Cực/Sân bay),
     4. Số sao/Kỳ quan `🏛️ X/5 S3 · 🚩 Y/4`.
   - **Tương tác:** Bấm vào thẻ của bất kỳ người chơi nào → mở **Sổ Tài Sản & Tiến Độ Thắng** của người đó (kèm nút ghim camera), không chiếm chỗ thường trực.
3. **Mép phải (`side-panel`): XÓA BỎ CỐ ĐỊNH (`0 px` thường trực):**
   - Giải phóng trọn bộ cạnh Đông bàn cờ và không gian xung quanh Playmat phía Đông.
   - Nhật ký diễn biến: chuyển thành **1 dải Ticker 2 dòng gọn ở góc dưới-trái** (hiển thị 2 hành động vừa diễn xong), kèm nút **`📜 Nhật ký`** bật ngăn kéo đọc 25 sự kiện gần nhất khi cần.
4. **Thanh hành động đáy (`.hud-bottom` — chuẩn Fitts's Law & `haskaomni/monopoly-3d`):**
   - Bỏ `#phase-guide` thừa phía trên nút quay; chỉ còn **1 hàng hành động sạch** gồm:
     - **Nút chính theo pha** (lớn, nổi bật): `🥁 Quay Trống Đồng` / `✅ Kết Thúc Lượt` / `🔓 Bảo lãnh 50k` / `🔀 Chọn hướng rẽ`.
     - **3 nút công cụ gọn luôn tầm tay:** `🗂️ Tài sản (số ô)` (mở Quản lý Thế chấp/Chuộc/Bán/Tiến độ), `🤝 Giao dịch`, `🎒 Thẻ (số lượng)` (kích hoạt các thẻ đặc quyền như *Hộ Chiếu Di Sản*, *Giấy Phép Bậc 2*, *Vé Bay 0đ*...).
   - Khi đang diễn hoạt ảnh (`animStage === 'busy'`): thu gọn thành pill trạng thái `⏳ Đang diễn...` + nút `⏭️ Bỏ qua nhịp`.

### 4.3. Hệ thống 6 Modal tập trung (mở đúng ngữ cảnh — đóng sạch sau xử lý)

| Modal | Khi nào mở | Cấu trúc nội dung chuẩn hóa |
|---|---|---|
| **1. `#landing-deed-modal` (Thẻ Ô Đáp Đất / Soi Ô)** | Tự bật khi người chơi **đáp xuống ô có thể hành động** (`LAND_RESOLVE`, `AIRPORT_CHOICE`, `REMOTE_UPGRADE`) **hoặc** khi bấm tay vào bất kỳ ô/tỉnh nào trên sa bàn | Dùng **1 phần ảnh cảnh quan phía trên** + **bảng giá `k VNĐ` đồng bộ 100% từ `board_graph.json`** (không còn ảnh in giá cũ gây lệch số liệu!). Hiện rõ 1 dòng tiêu đề ngữ cảnh: *Chưa có chủ (Mua X / Đấu giá)* · *Đất của bạn (Xây Bậc Y)* · *Đất đối thủ (Công thức phí thuê & nút Mua đứt)* · *Sân Bay (Danh sách 3 chặng bay & giá vé `0đ / 50% / 100%`)*. |
| **2. `#card-pick-modal` & `#event-card-modal`** | Khi đáp Cơ Hội / Khí Vận (`CARD_PICK`) | 5 lá úp xáo quạt → người bấm chọn (hoặc Bot highlight chọn) → lật 3D → Người chơi tự bấm `Tiếp tục` (`Space`/`Enter`); Bot tự giữ đủ `2.200 ms` rồi đóng. |
| **3. `#auction-modal` (Đấu Giá Công Khai)** | Khi từ chối mua ở `LAND_RESOLVE` (`AUCTION`) | Bố cục 2 cột kiểu *Monopoly Plus / 2024*: Trái là Thẻ đất + `% so với giá niêm yết`; Phải là 4 ghế đấu giá + Búa gõ + giá cao nhất hiện tại + nút nhanh **`+10k / +20k / +50k / +100k`** & **`✖️ Rút lui`**. |
| **4. `#property-manager-modal` (Sổ Tài Sản & Tài Chính)** | Bấm nút `🗂️ Tài sản`, bấm vào thẻ người chơi, hoặc khi rơi vào `DEBT_RESOLVE` | Gom 3 việc vào 1 nơi: (a) **Tiến độ 3 Đường thắng**, (b) Danh sách ô theo cụm màu có nút **Thế chấp (+50%)**, **Chuộc lại (55%)**, **Bán Địa danh (+50%)**, (c) Bấm vào ô sẽ bay camera `focusNode` tới mảnh tỉnh đó. |
| **5. `#trade-modal` (Giao Dịch P2P)** | Bấm nút `🤝 Giao dịch` hoặc nhận đề nghị `pendingTrade` | Giao diện 2 cột cân đối *(Bạn đưa ↔ Đối phương trả)* gồm Tiền mặt + Danh sách đất + Thẻ giữ tay, kèm thanh đánh giá chênh lệch giá trị. |
| **6. `#turn-order-modal` (Khai Cuộc Xếp Lượt)** | Ngay sau `game:start` | Trình bày lần lượt kết quả quay Trống Đồng chọn thứ tự đi đầu (`openingRolls`), làm nổi bật người quay lớn nhất đi đầu tiên (`#1`). |

### 4.4. Quy tắc sạch nhãn 3D & VFX
- **Nhãn `.node-label`:** Chỉ hiển thị cho tối đa `1` ô đang trỏ hoặc ô vừa đáp, và **tính vùng an toàn cách mép đáy `115 px`** (nếu hình chiếu nhãn rơi xuống vùng `#action-bar` thì tự động dịch lên hoặc ẩn tạm để không bao giờ che nút như `TP. Cần Thơ` ở ảnh `final_step_11.png`).
- **Tách thứ tự Banner:** Không để `#dice-banner` và `#tx-banner` nổi chồng lên nhau cùng lúc; `#tx-banner` chỉ xuất hiện ở `NHỊP 2/4` sau khi `#dice-banner` đã tắt hoặc nhường vị trí.

---

## Phần 5 — 8 Điểm Chốt Mời Thầy Vũ Hoàng Linh Comment Chỉnh Sửa (`Q1 → Q8`)

Thầy có thể comment trực tiếp ngay cột bên phải hoặc nhắn lại mã câu (`Q1..Q8`) để em chốt và bắt tay vào sửa code đúng ý thầy:

| Mã | Hạng mục | Phương án đề xuất mặc định | Lựa chọn thay thế | 💬 Comment của Thầy |
|---|---|---|---|---|
| **`Q1`** | **Tốc độ mặc định & Nấc tua Bot** | Mặc định **`1.0×` đồng đều cho cả Người và Bot** (bỏ tự tua `1.25×`); thêm nút đổi ngay trên HUD gồm 3 nấc **`0.8× / 1.0× / 1.8×`** + chỉ chạy bước Bot tiếp theo **sau khi animation trước đã diễn xong hoàn toàn**. | Giữ Bot mặc định nhanh hơn một chút (`1.2×`) hoặc thêm nấc siêu nhanh `2.5×` cho chế độ test nhanh. | |
| **`Q2`** | **Cách đóng Thẻ Cơ Hội / Khí Vận (`#event-card-modal`)** | **Lượt Người chơi:** Chờ bấm `Tiếp tục` (hoặc `Space`/`Enter`), không tự tắt.<br>**Lượt Bot:** Tự đóng sau `2.200 ms` (theo nấc tốc độ). | Cả Người và Bot đều tự đóng (tăng thời gian đọc lên `4.000 ms`) hoặc cả hai đều phải bấm. | |
| **`Q3`** | **Bỏ cột Inspector cố định bên phải** | Xóa cột `.side-panel` bên phải (`0 px` thường trực); bấm vào ô đất hoặc khi đáp ô mới bật **`#landing-deed-modal`** gọn giữa/lệch phải. | Giữ một thẻ mini rất nhỏ ở góc phải-trên (`<= 200 px`) và chỉ mở to khi bấm vào. | |
| **`Q4`** | **Gom thanh trên thành 3 cụm + Nút `⚙️ Cài đặt`** | Giữ 3 nút trên-phải (`🎥 Cam`, `⏩ Tốc độ`, `⚙️`), đưa 6 nút ít bấm (*Sáng/Tối*, *Ngày/Đêm*, *Âm thanh*, *Đồ hoạ*, *Xem đối thủ*, *Đổi phòng*) vào bảng Popover của `⚙️`. | Giữ thêm nút `🔊 Âm thanh` hoặc `🌓 Sáng/Tối` ra ngoài cạnh `⚙️` để bấm 1 chạm. | |
| **`Q5`** | **Thu gọn cột trái (Tài sản & Đường thắng)** | Chỉ giữ thẻ **2–4 người chơi kèm chấm màu cụm đất mini** (`214 px`); ẩn `#victory-tracker` & `#portfolio-dock` cố định sang Modal **`🗂️ Tài sản`** (mở khi bấm người chơi hoặc nút dưới đáy). | Giữ thanh tiến độ 3 đường thắng thu nhỏ 1 dòng (`28 px`) nằm ngay dưới danh sách người chơi. | |
| **`Q6`** | **Xử lý ảnh bưu thiếp cũ đang lệch bảng giá** | Cắt/chỉ dùng **phần ảnh cảnh quan thật** trên Thẻ Đất mới (`#landing-deed-modal`) và vẽ lại bảng giá `S0..S3` đồng nhất `100%` theo `k VNĐ` từ `board_graph.json`. | Vẫn giữ thêm nút *"Xem ảnh bưu thiếp gốc"* trong Lightbox để lưu niệm bộ thẻ cũ. | |
| **`Q7`** | **Mức độ hoạt ảnh cho Đấu giá, Nhà Tù & Khai cuộc** | Triển khai đủ hoạt ảnh cho tất cả 39 loại sự kiện theo Phần 2 (`openingRolls` đầu ván, bay vào song sắt Côn Đảo, nhịp từng cú bid/pass Đấu giá `450–650 ms`, Thế chấp/Chuộc/Bán). | Rút gọn riêng các bước `auction_bid` / `auction_pass` của Bot xuống `300 ms` để phiên đấu giá gọn hơn. | |
| **`Q8`** | **Lộ trình triển khai code sau khi chốt** | **Gom làm 2 đợt nối tiếp:**<br>- *Đợt 1:* Đồng bộ nhịp `Presentation-Acknowledged` + 3 nấc tốc độ + Dọn HUD `Clean Tabletop` + `#landing-deed-modal`, `#card-pick-modal`, `#auction-modal`, `#turn-order-modal` + sửa đủ nhánh event bị thiếu.<br>- *Đợt 2:* `#property-manager-modal` (Thế chấp/Chuộc/Bán), `#trade-modal` (Giao dịch P2P) và khay 7 Thẻ Đặc Quyền. | Triển khai trọn bộ cả Đợt 1 + Đợt 2 trong cùng 1 phiên rồi playtest 1 lần luôn. | |
