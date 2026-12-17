# Báo Cáo Hoàn Tất Đợt 1 (`v4.3.0`): Chuẩn Hóa Nhịp Chơi, Clean Tabletop HUD, Bản Đồ Chéo `-45°` & Playmat 3D

> **Ngày báo cáo:** 17/12/2026  
> **Máy khởi tạo & viết code chính (đêm `01:13–01:42`):** `HOANGLINH-PC` (Engine `PAYMENT_DUE` & Thanh lý Phá sản, `LocalClientCore`, `SocketServer` dynamic pacing, Blender bản đồ chéo `-45°` & Playmat Z-layer, 5 thẻ tiền gỗ tạm, Clean Tabletop HUD & 4 Modal)  
> **Máy kiểm toán, hoàn thiện & đồng bộ Obsidian:** `MSI` (Đối soát diff, sửa 9 lỗi cụ thể + 3 điểm tinh chỉnh UI/network, thêm test hồi quy #16, QA trình duyệt & đồng bộ Obsidian Vault)  
> **Trạng thái cổng giai đoạn:** ✅ **Hoàn tất Đợt 1 (`v4.3.0`) — Sẵn sàng đồng bộ GitHub & chuyển sang Đợt 2 khi Thầy duyệt**  
> **Phạm vi đối chiếu:** Kế thừa trực tiếp phương án tại [Báo cáo kiểm toán & thiết kế UI/UX (`2026-12-17`)](2026-12-17-chuan-hoa-nhip-choi-hoat-anh-va-ui-ux-monopoly.md).

---

## 1. Tổng Hợp Các Hạng Mục Đợt 1 Đã Triển Khai

### 1.1. Đồng bộ Nhịp chơi (*Presentation-Acknowledged Pacing*), Pha `PAYMENT_DUE` & Thanh lý Phá sản
1. **Lõi Client trình duyệt tách riêng (`src/engine/LocalClientCore.mjs`, `public/app/localClient.js`, `src/server/index.mjs`, `tools/build_gh_pages.mjs`):**
   - Tách `LocalMonopolyClient` thành module độc lập `LocalClientCore.mjs` (không phụ thuộc DOM, test trực tiếp được trên cả Node.js lẫn trình duyệt).
   - Bổ sung cơ chế **`waitForPresentation`** + `notifyPresentationIdle()` khóa bước Bot tiếp theo cho tới khi `PresentationDirector` trình diễn xong toàn bộ hoạt ảnh, kết hợp `speedMult` (`0.8× / 1.0× / 1.8×`) áp dụng đồng đều cho Người chơi và Bot.
   - Bật sẵn `confirmPaymentBeforeDeduct: true` và `auctionBankruptProperties: true` cho chế độ Local (`LocalMonopolyClient`).
2. **Engine `PAYMENT_DUE` & Đấu giá Thanh lý Phá sản (`src/engine/GraphGameEngineCore.mjs`, `RoomManager.mjs`, `SocketServer.mjs`):**
   - Khi `confirmPaymentBeforeDeduct` bật, dừng ở ô trả phí/thuế sẽ mở pha `PAYMENT_DUE` (`pendingPayment` kèm công thức tính phí) chờ lệnh `turn:pay_fee` (`confirmPendingPayment`) trước khi trừ tiền.
   - Cho phép tuyên bố phá sản bất kỳ lúc nào (`declareBankruptcy`); khi `auctionBankruptProperties` bật và còn từ 2 đối thủ sống sót trở lên, toàn bộ tài sản của người phá sản được đưa vào `bankruptSaleQueue` mở **Bảng Sale Đấu Giá** với giá khởi điểm `50%` giá gốc (`isBankruptSale: true`, `startPrice`).
   - Chuẩn hóa `SocketServer` với `dynamicBotPacing` (`1.300–4.200 ms` tùy sự kiện `roll`/`airport_fly`/`draw_card`/`AUCTION`), xử lý `turn:pay_fee` và truyền `turn_event` theo thứ tự.
   - Lưu ý tương thích ngược: phòng WebSocket đa người chơi (`RoomManager.mjs`) vẫn giữ mặc định `confirmPaymentBeforeDeduct: false` và `auctionBankruptProperties: false` để không làm gãy luồng WS hiện tại; chỉ chế độ Local bật mặc định.

### 1.2. Đại tu Sa bàn Blender, Vòng Quay Di Sản & Playmat 3D Tương Tác
1. **Bản đồ 34 tỉnh xoay chéo `-45°` (`scripts/blender/build_rokr_board_48.py` → `public/models/vietnam_provinces_34.glb`):**
   - Chuyển sang `rawPolys`/`centerRaw` với phép biến đổi `raw_diag_to_blender_xy` xoay `-45°` dọc đường chéo bàn cờ (Miền Bắc hướng góc Tây-Bắc, Mũi Cà Mau hướng góc Đông-Nam), bổ sung tham số `--only vietnam`.
2. **Bàn Tabletop 56 ô & Lòng Biển Đông (`scripts/blender/build_tabletop_board_56.py` → `public/models/board_tabletop_56.glb`):**
   - Tối ưu còn **`14.312 tris` / `546,2 KB`**; tách cao độ chuẩn cho `PLAYMATS_WOOD_FRAME`, `PLAYMATS_FELT_PAD` và nẹp đồng chia 3 khay; điều chỉnh đường bờ `INDOCHINA_LAND`/`PLATEAU`, xoay `45°` 2 chồng bài `CARD_CHANCE`/`CARD_CHEST` và 2 khung `HOANG_SA`/`TRUONG_SA` dùng `raw` có lọc ring `clean_island_rings`.
3. **Vòng Quay Di Sản 360° & Playmat 3D (`art/preset.json`, `public/app/animPresets.js`, `public/app/scene3d.js`, `tools/generate_temp_money_cards.py`):**
   - Dời tâm Vòng Quay Di Sản (`DRUM_CENTER`) về góc Đông-Bắc `(11.8, 0.62, -11.6)`, ẩn kim chỉ Nam cố định `DRUM_SOUTH_POINTER`, quay dừng ngẫu nhiên `360°` và đặt bi tại mép trong `r = 2.38` tránh che mặt số, nâng độ nhẵn mặt đĩa `roughness: 0.72`.
   - Bổ sung góc camera toàn cảnh mới `[42, 42, 42]`, xoay chéo chữ ở 3 góc `Khởi Hành`, `Trạm Dừng Nghỉ`, `Vào Tù!`, ghi rõ `THĂM TÙ` ở Nhà Tù Côn Đảo, dùng `EdgesGeometry` cho vòng chọn ô, kẹp nhãn CSS2D trong khoảng `[54, viewH - 130]`, thêm `playCardShuffle`, `playWoodTap`, `playGavel`, `playGoToJail`, `playBankruptFx`, `focusPlayerSmooth`, `walkPaused` cho `onStepLand` async.
   - Sinh 5 ảnh thẻ tiền gỗ tạm `public/assets/money_temp/money_{10,20,50,100,500}.webp` và dựng trực tiếp trên 4 Playmat 3D (`syncPlaymatProps`) gồm 3 khay tương tác click được (`Sổ Bất Động Sản`, `5 cọc tiền mặt`, `Thẻ giữ tay`).

### 1.3. Giao diện "Clean Tabletop HUD" & 4 Modal Ngữ Cảnh (`public/index.html`, `style.css`, `main.js`)
- Gỡ bỏ hoàn toàn cột phải cố định `.side-panel` và khung `#victory-tracker`/`#portfolio-dock` thường trực; gom thanh trên `.hud-top` thành **3 cụm gọn (`36 px` cao)** tích hợp công tắc **`0.8× / 1.0× / 1.8×`**, **`Chéo / Theo dõi / Đỉnh`**, nút âm thanh, toàn màn hình và popover **`⚙️ Cài đặt`** (chứa POV, Theo dõi đối thủ, Giao diện Sáng/Tối, Ánh sáng, Đồ họa, Đổi phòng, **`🏳️ Tuyên Bố Phá Sản`**).
- Bổ sung ngăn kéo tài sản `#left-asset-drawer` (mở khi bấm thẻ người chơi, hỗ trợ Xem / Bán cấp / Thế chấp / Chuộc), ticker 2 dòng + ngăn kéo nhật ký `#event-log-drawer` ở góc dưới-trái, và 4 Modal ngữ cảnh:
  1. `#turn-order-modal` (hiển thị kết quả quay mở màn xếp lượt đầu),
  2. `#card-pick-modal` (xào riffle 1 xấp bài rồi rút lá trên cùng),
  3. `#landing-deed-modal` (chi tiết ô, bảng giá `k VNĐ` đồng nhất, phiếu thanh toán `PAYMENT_DUE`),
  4. `#auction-modal` (đấu giá chuẩn & đấu giá thanh lý tài sản phá sản), cùng `#confirm-bankrupt-modal`.
- Hợp nhất luồng `pendingTurnEvents` và chỉ ghi log / trừ tiền / hiện banner **sau khi** hoạt ảnh tương ứng đã chạy xong.

---

## 2. Các Lỗi Phát Hiện Qua Kiểm Toán & Đã Khắc Phục Trên `MSI`

Khi đối soát toàn bộ mã nguồn Đợt 1 từ `HOANGLINH-PC` trước khi nghiệm thu, đã phát hiện và sửa triệt để **9 lỗi kỹ thuật + 3 điểm tinh chỉnh từ QA trình duyệt**:

| # | Vị trí | Lỗi phát hiện | Cách khắc phục đã áp dụng |
|---|---|---|---|
| **1** | `public/app/main.js` (`renderTurnOrderModal`) | Đọc `r.id` thay vì `r.playerId` (khiến không hiện nhãn `(Bạn)`) và hiển thị `null điểm` khi `shuffleTurnOrder: false` | Sửa sang `(r.playerId \|\| r.id) === state.playerId` và hiển thị `'Theo thứ tự'` khi `r.roll == null` |
| **2** | `public/app/main.js` (`NHỊP 1`) | Chỉ tìm `e.type === 'roll'`, bỏ sót kết quả quay trong tù (`jail_break_roll`, `jail_stay`, `jail_forced_bail`) | Bắt đủ 4 loại sự kiện quay và bật `#tx-banner` kết quả ra/ở lại tù ngay sau khi bi chốt |
| **3** | `public/app/main.js` (`NHỊP 2–4`) | `move.mode === 'jail'` rơi vào nhánh `else` khiến quân đi bộ dọc đường rồi lại bay `playGoToJail` lần 2 khi rút thẻ áp giải | Tách nhánh `else if (move.mode === 'jail')`, bỏ qua highlight bước `NHỊP 3` khi vào tù, và đánh dấu `handledIds` cho `go_to_jail` ngay trong nhánh `draw_card` |
| **4** | `public/app/main.js` (`NHỊP 4`) | Chỉ nghe `ev.type === 'liquidate'`, bỏ lỡ `mortgage`, `unmortgage`, `sell_landmark` của Engine | Khớp đủ `['liquidate', 'mortgage', 'unmortgage', 'sell_landmark', 'bankrupt']` kèm hiệu ứng thu/chi tiền và cập nhật sa bàn đúng |
| **5** | `public/app/main.js` (`NHỊP 4`) | Lệch tên sự kiện `'auction_win'` trong khi Engine phát `'auction_won'` | Đổi sang `'auction_won'`, trừ tiền người thắng đấu giá và giữ nhịp ngắm công trình bật lên (`750 ms`) |
| **6** | `public/app/main.js` (`renderAuctionModal`) | Ở Đấu giá Thanh lý (`startPrice >= 50`, `currentBid === 0`), nút `+50k` bị trùng giá với nút `Trả minNextBid` | Tính `baseBid = auc.highestBidderId ? auc.currentBid : minNextBid` để `bid50`/`bid100` luôn tách bậc rõ |
| **7** | `public/app/main.js`, `public/index.html` | Còn 2 chỗ dùng `font-weight: 900` gây faux-bold dễ bể dấu tiếng Việt trên Windows | Hạ toàn bộ về `font-weight: 800` theo chuẩn font `Be Vietnam Pro` |
| **8** | `public/app/scene3d.js` (`syncPlaymatProps`) | Khay thẻ giữ tay 3D mới map 3 ID (trong đó 2 ID lệch tên: `half_toll_voucher`, `remote_upgrade_s2`) | Đồng bộ bảng map `HELD_CARD_VISUALS` đủ cả **7 ID thẻ đặc biệt** từ `data/journey_cards.json` |
| **9** | `src/engine/GraphGameEngineCore.mjs` + `tests/gd4_ws_multiplayer.test.mjs` | Nếu một người đang trong `activeBidders` tuyên bố phá sản giữa phiên đấu giá, `currentBidderIdx` có thể lệch nếu `bIdx < currentBidderIdx` và phiên không tự chốt khi chỉ còn 1 người giữ giá cao nhất | Chỉnh `currentBidderIdx`, xử lý nối tiếp `bankruptSaleQueue`/`bankruptSaleResume` khi phá sản giữa `AUCTION`, gọi `_finalizeAuction()` khi đủ điều kiện kết thúc và bổ sung **test hồi quy #16** |
| **10–12** | `public/app/main.js`, `style.css`, `index.html` *(sau QA trình duyệt)* | (a) `fetch` dư ở `bootstrap()` tạo 1 `net::ERR_ABORTED` trên `.glb`; (b) `#action-bar` chạm nhẹ rìa phải `#ticker-dock` ở khung webview `~862px`; (c) `#qa-camera-bar` che nút `✕ Đóng` của ngăn kéo trái khi bật `?qa=1` | (a) Gọi thẳng `scene3d._loadTerrainGlb()`; (b) Thu `ticker-dock` còn `272px` và giới hạn `.action-bar` ở desktop `min(720px, calc(100vw - 584px))`; (c) Neo `#qa-camera-bar` sang góc trên-phải |

---

## 3. Kết Quả Kiểm Chứng Định Lượng & Trình Duyệt

*(Lưu ý phạm vi chạy kiểm định: `audit_glb.mjs` và `simulate_economy.mjs` chạy trên bộ `.glb`/JSON hiện hành trước 3 tinh chỉnh nhỏ chỉ chạm `public/app/main.js`, `style.css`, `index.html`; toàn bộ `node --check`, `npm test`, `build_gh_pages` dry-run và QA trình duyệt `?v=48` chạy sau lần sửa code cuối.)*

| Hạng mục kiểm định | Kết quả thực đo | Trạng thái |
|---|---|---|
| Kiểm tra cú pháp JS/MJS (`node --check`) | `src/engine/GraphGameEngineCore.mjs`, `LocalClientCore.mjs`, `RoomManager.mjs`, `SocketServer.mjs`, `server/index.mjs`, `public/app/*.js`, `tools/build_gh_pages.mjs`, `tests/gd4_ws_multiplayer.test.mjs` — `0` lỗi | ✅ PASS |
| Kiểm tra cú pháp Python (`python -m py_compile`) | `build_tabletop_board_56.py`, `build_rokr_board_48.py`, `generate_temp_money_cards.py` — `0` lỗi | ✅ PASS |
| Bộ test tự động (`npm test`, 3 suites) | **`88 / 88 PASS`** (`1.008,98 ms`; bổ sung test hồi quy #16 `BankruptInAuction`), `state_patch max-load = 3.553 bytes` (`< 4.096 bytes`), `0,0043 ms/op` | ✅ PASS |
| Kiểm toán tài nguyên 3D (`node scripts/audit_glb.mjs`) | **`12 / 12 PASS`** (`board_tabletop_56.glb`: `14.312 / 36.000 tris`, `546,2 / 1.800 KB`; `vietnam_provinces_34.glb`: `14.668 / 18.000 tris`, `432,5 / 900 KB`) | ✅ PASS |
| Mô phỏng kinh tế (`node scripts/simulate_economy.mjs`, 10.000 ván) | **`4 / 4 Gate-1 PASS`**: `56,26` bước/vòng, `23,73` vòng/ván, `29,83/34` tỉnh `S0+`, chênh lệch 4 người chơi **`1,44%`** (`<= 6,0%`) | ✅ PASS |
| Đóng gói GitHub Pages dry-run (`tools/build_gh_pages.mjs`) | **`142` files · `6,75 MB`** (`< 25 MB`), đã có `engine/LocalClientCore.mjs` & 5 ảnh `assets/money_temp/money_*.webp` | ✅ PASS |
| Trình duyệt QA (`http://localhost:3001/?mode=local&qa=1&v=47` & `?v=48`) | **`0` console errors**, **`0` HTTP `>= 400`** (`49/49` requests `200 OK`, hết `ERR_ABORTED`), HUD trên 1 hàng (`36px`), `#ticker-dock` tách `#action-bar` (`12px`), 3D bản đồ `-45°` / Hoàng Sa / Trường Sa / Vòng Quay / 4 Playmat **0 Z-fighting**, nhịp Bot chờ quay & di chuyển xong mới cập nhật ticker | ✅ PASS |

*(Ghi chú nhỏ từ QA trong khung hẹp `?qa=1`: Trên độ rộng render webview `~862px`, thanh `#qa-camera-bar` dù đã neo góc trên-phải vẫn có chiều ngang `606,9 px` nên chạm tới nút `✕ Đóng` của `#left-asset-drawer` khi mở đồng thời; trên màn hình desktop `1366px` thanh QA nằm từ `x ≈ 743px` trở sang phải nên tách hoàn toàn khỏi ngăn kéo `x <= 526px`, và người chơi bình thường không bật `?qa=1`.)*

---

## 4. Lưu Ý Bàn Giao & Phần Việc Đợt 2

1. **Trạng thái Git & GitHub Pages:** Thư mục Git ngoài OneDrive `D:\Dev\monopoly-viet-3d` và bản live trên GitHub (`main` / `gh-pages`) hiện vẫn đang giữ ở commit **`0027e10`** (ngày `16/12/2026`), **chưa đồng bộ đè** bản Đợt 1 này để chờ Thầy kiểm tra và duyệt trước khi push.
2. **Tệp xung đột OneDrive ngoài dự án:** Trong repo `Monopoly Việt` có **0** tệp xung đột `*-MSI*`/`*-HoangLinh-PC*`. Trong Obsidian Vault có 1 tệp xung đột từ công cụ AutoSortDownloads ở thư mục khác (`30-projects/05-Quy-Hoach-OneDrive/Bao-Cao-Trang-Thai-AutoSort-Lien-Tuc-HoangLinh-PC.md`) — được giữ nguyên theo quy tắc an toàn để báo Thầy tự xử lý.
3. **Phạm vi mở tiếp cho Đợt 2:**
   - Triển khai **`#trade-modal`** (Giao dịch P2P hai cột) và **khay kích hoạt 7 Thẻ Đặc Quyền** (`turn:use_card`) cho người chơi.
   - Thay thế 5 thẻ tiền gỗ tạm (`money_temp`) bằng bộ thẻ tiền thiết kế chuẩn (Canva) khi Thầy chốt mẫu.
   - Quyết định có bật mặc định `confirmPaymentBeforeDeduct` & `auctionBankruptProperties` cho phòng WebSocket đa người chơi (`RoomManager.mjs`) hay tiếp tục giữ ở chế độ Local trước.
   - Tiếp tục mở **Chặng M3 (Đợt Mẫu Vàng 3D theo ảnh thật)** cho 4 góc, 4 nhân vật, nhà 3 cấp và các tỉnh mẫu.
