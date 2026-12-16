# Báo Cáo GĐ-2: Nâng Cấp Sa Bàn 54 Node An Toàn, Authoritative Graph Engine & Socket Server (14/12/2026)

> **Người thực hiện:** Antigravity Orchestrator (Gemini 4 Neon High)
> **Trạng thái GĐ-2:** 🟢 **Hoàn tất kỹ thuật — Đạt 100% Gate-2 (Sẵn sàng chờ Reviewer / Tester / Phản biện kiểm tra chéo & Thầy duyệt mở GĐ-3)**
> **Lệnh tái lập toàn bộ kiểm chứng:**
> ```powershell
> node scripts/generate_board_graph.mjs; node scripts/simulate_economy.mjs
> node --test tests/gd2_graph_engine.test.mjs tests/gd2_room_socket.test.mjs
> ```

---

## 1. Nâng Cấp Sa Bàn Lên 54 Node (12 Ô Chức Năng / Điểm Dừng An Toàn = 22.2%)

Tiếp thu chỉ đạo của thầy Vũ Hoàng Linh về việc **bổ sung đủ điểm dừng an toàn ("điểm thở") theo phong cách *Pummel Party*** khi bàn cờ về cuối ván có nhiều ô bị mua, sa bàn đã được nâng cấp từ 48 Node lên **54 Node** (`data/board_graph.json` v2.0.0) và bộ 3 deck thẻ (`data/journey_cards.json` v2.0.0):

| Loại Ô (`type`) | Số lượng | Phân bổ & Vai trò chiến thuật |
|---|---|---|
| `province` | **34** | 34 tỉnh thành mới (11 cụm màu), Pop-up 3 cấp (`Stage 1..3`). Không đặt quá 3–4 ô thu tiền liên tiếp. |
| `extreme_point` | **4** | 4 Điểm Cực Tổ Quốc tách riêng (`cuc_tay`, `cuc_bac`, `cuc_dong`, `cuc_nam`). |
| `airport` | **4** | Nội Bài, Đà Nẵng, Cam Ranh, Tân Sơn Nhất (bay xuôi chiều liên miền). |
| `go` | **1** | `go_khoi_hanh` — Ngã rẽ #1, nhận lương `+1.150 VNĐ` + mở đầu tư từ xa. |
| `chance` *(an toàn)* | **3** | `co_hoi_bac` (1A), `co_hoi_trung` (2A), `co_hoi_nam` (3B) — 0 phí, rút từ 12 lá **Cơ Hội**. |
| `chest` *(an toàn)* | **3** | `khi_van_bac` (1B), `khi_van_trung` (2B), `khi_van_nam` (3B) — 0 phí, rút từ 12 lá **Khí Vận**. |
| `item_shop` *(an toàn)* | **2** | `cho_dac_san_bac` (1A), `cho_dac_san_nam` (3A) — 0 phí, tặng ngay 1 Thẻ Hành Trình `PRE_ROLL` (hoặc `+200 VNĐ` nếu đầy tay). |
| `parking` *(an toàn)* | **2** | `tram_dung_chan_tay_nguyen` (2B), `tram_dung_chan_cuu_long` (3B) — 0 phí, nhận `+200 VNĐ` + **`50%` Quỹ Lễ Hội Trung Tâm**. |
| `tax` | **1** | `thue_tai_san` (3A) — đóng `5%` tiền mặt (tối đa `350 VNĐ`) chảy thẳng vào **Quỹ Lễ Hội Trung Tâm**. |

### Kết quả Mô phỏng lại 10.000 Ván trên Sa bàn 54 Node (`seed = 20261214`)
- **Kiểm định Đồ thị:** `54` Nodes | `34` Tỉnh thành | `4` Điểm Cực riêng | `4` Sân bay | `12` Ô chức năng an toàn | `11` Cụm màu | Liên thông mạnh `100%`.
- **Chu kỳ trung bình 1 vòng:** **`27.54` bước** *(Gate: `22.0 – 28.0`)* → ✅ **PASS**
- **Thời lượng trung bình 1 ván:** **`19.08` vòng/ván** *(Gate: `13.5 – 20.5`)* → ✅ **PASS**
- **Mật độ mô hình 3D cuối ván:** **`26.14` tỉnh** bật mô hình `Stage 1+`, TB **`12.38` Kỳ Quan Stage 3**, **`99.49%`** ván có `>= 5` Kỳ Quan Stage 3 → ✅ **PASS**
- **Cân bằng 4 chiến thuật nhánh (cải thiện rõ rệt nhờ bổ sung ô an toàn & Chợ Đặc Sản):**
  - `Bot-0 (1A-2B-3A)`: **`22.84%`**
  - `Bot-1 (1B-2A-3B)`: **`25.75%`**
  - `Bot-2 (1A-2A-3A)`: **`23.03%`**
  - `Bot-3 (1B-2B-3B)`: **`28.38%`**
  - Độ lệch max–min giảm từ `10.33%` (bản 48 Node) xuống chỉ còn **`5.54%`** (`<= 12%`) → ✅ **PASS**

---

## 2. Kiến Trúc Module GĐ-2 (Authoritative Graph Server)

Toàn bộ mã nguồn mới viết theo chuẩn ES Modules (`.mjs`), tách bạch hoàn toàn Logic — Phòng chơi — Mạng Socket — 3D:

1. **`src/engine/GraphBoard.mjs`**:
   - Nạp thuần `data/board_graph.json`, cung cấp truy vấn node, cụm màu, nội tại vùng miền, ngã rẽ và kiểm tra liên thông mạnh.
2. **`src/engine/GraphGameEngine.mjs`**:
   - Máy trạng thái hữu hạn 8 pha: `WAITING` → `PRE_ROLL` → `JUNCTION_CHOICE` → `LAND_RESOLVE` → `AIRPORT_CHOICE` → `REMOTE_UPGRADE` → `TURN_END` → `GAME_OVER`.
   - Hỗ trợ PRNG xác định (`options.rng`), 6 Thẻ Hành Trình `PRE_ROLL`, 12 lá Cơ Hội + 12 lá Khí Vận gắn liền `festivalPot`, 6 Nội tại vùng miền, Chu kỳ thời tiết 3 vòng, Thanh lý tài sản ưu tiên giữ Stage 3, và 4 Điều kiện chiến thắng.
   - Đóng gói `getFullSync()` (gửi 1 lần lúc vào phòng) và `getStatePatch()` (gửi mỗi bước/lượt, loại bỏ dữ liệu tĩnh của 54 node).
3. **`src/server/RoomManager.mjs` & `src/server/SocketServer.mjs` & `src/server/index.mjs`**:
   - Tạo & quản lý nhiều phòng đồng thời với **Mã phòng 4 ký tự** dễ nhập trên điện thoại/tablet (`ABCDEFGHJKLMNPQRSTUVWXYZ23456789`).
   - Bảo vệ kết nối di động bằng **`reconnectToken`**: khi tắt màn hình/rớt mạng (`disconnect`), ghế & tài sản được giữ nguyên; `room:reconnect` khôi phục đúng người chơi và vô hiệu hóa socket cũ.
   - Tích hợp `handleJunctionTimeout()` và `handleTurnTimeout()` để phòng không bao giờ bị treo nếu một người chơi mất kết nối.
   - Tập sự kiện Socket.io chuẩn: `room:create`, `room:join`, `room:reconnect`, `game:start`, `turn:use_card`, `turn:roll`, `turn:choose_branch`, `turn:buy`, `turn:upgrade`, `turn:takeover`, `turn:fly`, `turn:remote_upgrade`, `turn:end`.

---

## 3. Kết Quả Kiểm Chứng & Đo Lường Gate-2

| Hạng mục kiểm định | Yêu cầu Gate-2 | Số liệu đo thực tế | Kết quả |
|---|---|---|---|
| **Bộ Test Tự động (`tests/gd2_graph_engine.test.mjs` & `tests/gd2_room_socket.test.mjs`)** | `>= 45` test cases, pass `100%` | **`48 / 48` tests pass** (`10` suites, `0` fail, `87.77 ms`) | ✅ **PASS** |
| **Kích thước gói tin `state_patch` (trường hợp nặng nhất: 4 người + 42 ô đã có chủ + 3 thẻ/người)** | `< 4.096 bytes` (`4 KB`) | **`3.450 bytes`** | ✅ **PASS** |
| **Độ trễ xử lý hành động trên Engine (`1.000` actions benchmark)** | `< 5.0 ms / action` | **`8.78 ms / 1.000 actions`** (`0.0088 ms / action`) | ✅ **PASS** |

---

## 4. Trạng Thái Chờ Review Độc Lập Trước Khi Mở GĐ-3
Theo đúng chỉ đạo của thầy Vũ Hoàng Linh, toàn bộ mã nguồn GĐ-2 và bản thiết kế 54 Node đã hoàn tất và đồng bộ sang Obsidian Vault. Mời các Agent kiểm định độc lập (**Reviewer · Tester · Phản biện · Hướng dẫn · Dùng thử**) kiểm tra chéo và ghi phát hiện (nếu có) theo cú pháp mẫu vào [`BAO-CAO-TONG-HOP-DE-NEON-SUA.md`](../review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md) để **Antigravity Orchestrator (Gemini 4 Neon High)** rà soát cùng lúc trước khi bước sang **GĐ-3 (Pipeline Blender `bpy` Headless & Nén `Meshopt`/`KTX2`)**.
