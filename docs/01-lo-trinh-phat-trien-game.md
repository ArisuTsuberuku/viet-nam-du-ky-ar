# Lộ Trình Phát Triển Game Đầy Đủ — Monopoly Việt 3D (Sa Bàn Đa Nhánh Chữ S)

> **Tầm nhìn sản phẩm:** Trò chơi Cờ Tỷ Phú 3D Bản Sắc Việt Nam chạy mượt 60 FPS trên **Web, Điện thoại cảm ứng và Máy tính bảng**, kết hợp:
> 1. **Bố cục Đồ thị Đa nhánh Địa hình Chữ S (~40 Node)** lấy cảm hứng từ *Pummel Party* (rút ngắn 1 vòng từ 56 bước xuống ~22–26 bước, chủ động rẽ nhánh chiến thuật).
> 2. **Cơ cấu Pop-up Danh Thắng 3 Cấp** lấy cảm hứng từ *ROKR Fortune Quest (EGM01)* (mua đất là bánh răng bật ngay mô hình 3D danh thắng từ lòng bàn cờ kèm đèn LED hắt sáng).
> 3. **Thế giới Bàn cờ sống (Living Board)** lấy cảm hứng từ *Monopoly Plus & New Monopoly (2024)* (Ngày/Đêm/Thời tiết vùng miền, tàu xe chuyển động, tương tác vật lý húc quân cờ).
> 4. **Mô hình Blender 3D Mịn Sang Trọng (Smooth Mid-Poly + Baked Normal/AO + KTX2/Meshopt)** — không bị đa diện thô (faceted low-poly) nhưng siêu nhẹ cho thiết bị cảm ứng.

---

## Tổng quan 8 Giai Đoạn (GĐ-0 → GĐ-7)

```mermaid
flowchart LR
    GD0["GĐ-0: Harness & Môi trường"] --> GD1["GĐ-1: Đồ thị Node & Cân bằng Kinh tế"]
    GD1 --> GD2["GĐ-2: Authoritative Graph Server"]
    GD1 --> GD3["GĐ-3: Pipeline Blender 3D & Nén GPU"]
    GD2 --> GD4["GĐ-4: Client 3D Living Board & Cảm ứng"]
    GD3 --> GD4
    GD4 --> GD5["GĐ-5: Sản xuất 34 Danh thắng & VFX"]
    GD5 --> GD6["GĐ-6: AI Bot, Âm thanh & Tối ưu 4 mức"]
    GD6 --> GD7["GĐ-7: Web Responsive PWA & Triển khai Online Phòng Chơi (Không build APK)"]
```

> **Nguyên tắc cổng kiểm soát (Hard Gate):** Kết thúc mỗi giai đoạn, Agent bắt buộc ghi báo cáo có số liệu đo thực tế vào `docs/bao-cao/`, cập nhật `TIEN_TRINH.md`, chạy `python tools/sync_vault.py` sang Obsidian Vault và **chờ thầy Vũ Hoàng Linh duyệt** trước khi sang giai đoạn kế tiếp.

---

## Chi tiết từng Giai đoạn & Tiêu chí Nghiệm thu bằng Con số

### GĐ-0: Chuẩn hóa Môi trường, Harness Đa Agent & Đồng bộ Obsidian (Hiện tại)
- **Mục tiêu:** Thiết lập kỷ luật làm việc cho Antigravity + Claude Code, tránh bẫy đường dẫn Windows (`&`, dấu tiếng Việt, OneDrive `node_modules`) và kết nối báo cáo tự động vào Obsidian.
- **Hạng mục công việc:**
  - Thiết lập bộ Markdown Harness (`AGENTS.md`, `CLAUDE.md`, `.agents/rules/system-rules.md`, bộ `docs/01..04`).
  - Thiết lập junction `node_modules` ra ngoài OneDrive (`D:\Dev_Cache\monopoly-viet\node_modules`) và script tải các bộ Agent Skills 3D chuẩn (`tools/fetch_agent_skills.ps1`).
  - Thiết lập `tools/sync_vault.py` + `tools/vault_map.json` đồng bộ tự động vào `Obsidian Vault/30-projects/20-Monopoly-Viet-3D/`.
- **Tiêu chí nghiệm thu (Gate 0):**
  - `python tools/sync_vault.py --check` báo khớp 100% không lỗi link.
  - Kiểm tra `D:\Blender\blender.exe --version` (trên `HOANGLINH-PC`) hoặc `D:\Blender Foundation\Blender 5.1\blender.exe` (trên `MSI`) chạy headless thành công.

---

### GĐ-1: Thiết kế Đồ thị Sa Bàn Đa Nhánh (`board_graph.json`) & Mô phỏng Cân bằng Kinh tế
- **Mục tiêu:** Chuyển hóa dữ liệu 34 tỉnh thành từ `data/board.json` cũ (56 ô tuyến tính, 5 cấp) sang **Đồ thị Có hướng Đa nhánh (~40–44 Node, 3 cấp Pop-up)** và kiểm chứng toán học trước khi dựng 3D.
- **Hạng mục công việc:**
  - Xây dựng `data/board_graph.json` gồm tọa độ 3D `(x, y_elevation, z)`, danh sách cạnh nối `nextNodes[]`, phân bổ 34 tỉnh vào **3 Vòng miền + 4 Ngã rẽ chiến thuật (Junctions) + Tuyến Đường bay/Tàu Cao Tốc Bắc–Nam**.
  - Rút gọn 5 cấp nâng cấp cũ thành **3 cấp Pop-up tinh hoa** (`Stage 1: Danh thắng mở khóa`, `Stage 2: Khu du lịch sống`, `Stage 3: Kỳ quan Quốc gia`), gắn **6 Hệ Nội Tại Vùng Miền** và bộ **Thẻ Hành Trình** (`data/journey_cards.json`).
  - Viết script **Monte Carlo Balance Simulator** (`scripts/simulate_economy.mjs`) chạy tự động **10.000 ván đấu 4 Bot** để tinh chỉnh giá đất, tiền thưởng qua Hub, tỉ lệ nâng cấp từ xa.
- **Tiêu chí nghiệm thu (Gate 1):**
  - Chu kỳ trung bình hoàn thành 1 vòng Bắc – Nam – Bắc: **22 – 26 bước** (khoảng 3,5 – 4 lượt đổ xúc xắc).
  - Thời lượng trung bình 1 ván (4 người): **16 – 22 lượt/người** (~15–22 phút thực tế).
  - Trong `>= 80%` số ván mô phỏng, trên bàn cờ xuất hiện ít nhất **12 mô hình Cấp 1–2** và **>= 5 Kỳ Quan Cấp 3** trước khi ván kết thúc (chấm dứt triệt để lỗi "mô hình 3D không kịp xuất hiện").
  - Không có nhánh nào có tỉ lệ thắng lệch quá `55%` (cân bằng giữa nhánh Tây Bắc/Đông Bắc và Trường Sơn/Ven Biển).

---

### GĐ-2: Authoritative Graph GameEngine & Socket.io Multiplayer Server
- **Mục tiêu:** Lập trình máy chủ quyền lực tuyệt đối (Server is King) điều khiển đồ thị node, không phụ thuộc giao diện 3D.
- **Hạng mục công việc:**
  - Thiết kế `src/engine/GraphBoard.ts` (hoặc `.js` chuẩn ES/CommonJS thống nhất): duyệt đồ thị, tạm dừng chờ người chơi chọn hướng khi đi tới `Junction Node` (còn dư bước đi), tính phí quá cảnh khi đi ngang `Hub Đô Thị`.
  - Thiết kế `src/engine/GameEngine.ts`: máy trạng thái lượt chơi chặt chẽ (`PRE_ROLL_ITEM` → `SPIN_ROLL` → `MOVING_BRANCH_CHOICE` → `LAND_ACTION` → `HUB_REMOTE_UPGRADE` → `END_TURN`), xử lý 6 Nội tại Vùng miền, Thời tiết bàn cờ và 3 Điều kiện Thắng Nhanh.
  - Tầng mạng `src/server/SocketServer.ts`: quản lý phòng (Room Code 4 ký tự tiện nhập trên điện thoại/iPad), Reconnect tự động khi điện thoại tắt màn hình tạm thời, chống gian lận gói tin từ client.
- **Tiêu chí nghiệm thu (Gate 2):**
  - Bộ Unit Test & Integration Test (`vitest` / `node --test`) đạt **100% pass** với `>= 45 test cases` (bao gồm các ca biên: rẽ nhánh khi còn dư bước, phá sản dây chuyền, khoá độc quyền Cấp 3, đứt mạng kết nối lại).
  - Payload mỗi gói tin `state_patch` `< 4 KB`, độ trễ xử lý một hành động trên server `< 5 ms`.

---

### GĐ-3: Pipeline Blender Python (`bpy`) Tự động & Chuẩn hóa Nén GPU (`KTX2` + `Meshopt`)
- **Mục tiêu:** Xây dựng dây chuyền sản xuất mô hình 3D "Mịn như High-Poly nhưng nhẹ như Mobile Game" và kiểm định tự động bằng script.
- **Hạng mục công việc:**
  - Viết thư viện Python `scripts/blender/lib_diorama.py` chạy headless trên Blender: tự động tạo đế bánh răng cơ khí kiểu *ROKR Fortune Quest*, áp dụng công thức **`Bevel (2 segs) + Weighted Normals + Auto Smooth`**, và script **Bake High-to-Mid Poly (`Normal + AO + Curvature`)**.
  - Viết pipeline hậu kỳ `scripts/build_assets.mjs`: gọi `gltf-transform` và `gltfpack -cc` nén hình học `EXT_meshopt_compression` + nén vân bề mặt `.ktx2`, sinh đồng thời `LOD0` và `LOD1`.
  - Viết trình kiểm toán `scripts/audit_glb.mjs` (tương tự `kiem-glb.mjs` của `tnvl3D`): tự động từ chối bất kỳ file `.glb` nào vượt ngưỡng tam giác, thiếu node `STAGE_1..3` hoặc sai tâm mặt đáy `(0,0,0)`.
  - Dựng thử **Sa bàn nền Địa hình Chữ S 3D** + **3 danh thắng mẫu đại diện 3 miền** (VD: *Cột cờ Lũng Cú - Tuyên Quang*, *Cầu Rồng - Đà Nẵng*, *Chợ nổi / Bến Ninh Kiều - Cần Thơ*).
- **Tiêu chí nghiệm thu (Gate 3):**
  - 100% mô hình mẫu đạt `"MỌI MỤC ĐẠT"` qua `audit_glb.mjs`: `LOD0 <= 3.500 tris`, `LOD1 <= 1.000 tris`, dung lượng file `.glb` sau nén `<= 250 KB/tỉnh`.
  - Chụp ảnh render đối chiếu ở góc zoom gần: mép cạnh bo mượt nhờ `Weighted Normals`, không thấy vết gấp khúc đa diện thô.

---

### GĐ-4: Client 3D "Living Board", Cơ cấu Pop-up Cơ khí & Giao diện Cảm ứng (Web / Mobile / Tablet)
- **Mục tiêu:** Hợp nhất kiến trúc **Vite + React 19 + TypeScript + React Three Fiber (R3F) + Zustand** để dựng bàn cờ sống 3D tương tác mượt trên cả chuột lẫn màn hình cảm ứng.
- **Hạng mục công việc:**
  - Hệ thống Sa bàn & Node 3D: vẽ đường nối uốn lượn theo độ cao địa hình, mũi tên phát sáng 3D tại Ngã rẽ (`Junction`) để người chơi chạm chọn hướng trực tiếp trên mặt bàn 3D.
  - Hoạt ảnh **Mechanical Pop-up (*Fortune Quest*)**: khi mua/nâng cấp, nắp sập mở ra, bánh răng xoay, danh thắng trồi lên theo đường cong đàn hồi (`spring physics`), vòng đèn LED dưới chân đổi màu theo chủ đất.
  - Cụm **Vòng quay Bi lăn / Xúc xắc Cơ khí Vật lý** + **Graceful Degradation Fallback** (nếu `.glb` đang tải hoặc thiếu, tự vẽ khối kiến trúc cách điệu theo màu vùng miền, tuyệt đối không crash).
  - Hệ thống **Camera Kép (Dual-State Cinema Camera)**: góc toàn cảnh *Diorama Tilt-Shift* 45° và góc *Action Tracking* tự lướt theo quân cờ; hỗ trợ thao tác cảm ứng 1 ngón lia bàn, 2 ngón zoom, nút "Về toàn cảnh" 1 chạm.
  - HUD Tối giản cho Mobile/Tablet: vùng bấm `>= 48x48 px`, khay Thẻ Hành Trình vuốt ngang dưới đáy, bảng 4 người chơi gọn ở 4 góc không che sa bàn.
- **Tiêu chí nghiệm thu (Gate 4):**
  - Chơi trọn vẹn 1 ván 2–4 người từ đầu đến màn vinh danh chiến thắng trên trình duyệt máy tính và máy tính bảng (hoặc giả lập cảm ứng Mobile).
  - Không rò rỉ bộ nhớ WebGL (`renderer.info.memory.geometries` không tăng luỹ tiến sau 30 lượt đi).

---

### GĐ-5: Sản xuất Hàng loạt 34 Danh thắng Tỉnh thành & Thế giới Sống (*Monopoly 2024*)
- **Mục tiêu:** Phủ kín 34 tỉnh thành + 4 Điểm Cực bằng mô hình 3D đặc trưng và thổi hồn "Living Board".
- **Hạng mục công việc:**
  - Sản xuất theo **3 Đợt kiểm soát chất lượng**:
    - *Đợt 5A (12 tỉnh Bắc Bộ)*: Núi đá vôi, ruộng bậc thang, vịnh Hạ Long, Khuê Văn Các...
    - *Đợt 5B (11 tỉnh Trung Bộ & Tây Nguyên)*: Phố cổ đèn lồng, Cầu Rồng, Nhà Rông, Đồi thông Đà Lạt...
    - *Đợt 5C (11 tỉnh Nam Bộ)*: Landmark/Bến Thành, Chợ nổi ghe thuyền, Rừng đước Mũi Cà Mau, Phú Quốc...
  - Bổ sung lớp **Living Environment (`InstancedMesh`)**: Tàu hoả Thống Nhất chạy dọc sườn núi, máy bay lượn giữa các sân bay, thuyền buồm trên vịnh, mây trôi đỉnh đèo.
  - Chu kỳ **Ngày – Hoàng hôn – Đêm Lễ Hội & Thời tiết vùng miền** (chuyển màu HDRI/Directional Light + bật kênh `Emissive` làm sáng rực cửa sổ, đèn lồng, đèn LED chân đế vào ban đêm).
  - Tương tác vật lý quân cờ (*New Monopoly 2024*): Quân cờ Việt Nam (Vespa cổ, Nón Lá, Trâu Vàng, Xích Lô) nhảy parabol và **húc văng quân đối thủ** khi thu tiền thuê lớn.
- **Tiêu chí nghiệm thu (Gate 5):**
  - Tổng dung lượng toàn bộ gói tài nguyên 3D của 34 tỉnh tải lần đầu `< 12 MB` (nhờ tải lười theo vùng + nén `Meshopt`/`KTX2`).
  - Tổng Draw Calls ở góc nhìn toàn bàn `< 80 draw calls`.

---

### GĐ-6: AI Bot Chiến thuật, Âm thanh Cơ khí – Dân tộc & Tối ưu 4 Mức Đồ hoạ
- **Mục tiêu:** Cho phép chơi đơn (Solo đấu Bot thông minh) hoặc thêm Bot vào phòng thiếu người, hoàn thiện âm thanh và đảm bảo máy tính bảng phổ thông chạy mát, mượt.
- **Hạng mục công việc:**
  - **AI Bot 3 cấp độ (Dễ / Vừa / Khó)**: Bot biết tính toán kỳ vọng tiền thuê ở 2 nhánh trước khi chọn ngã rẽ, biết giữ *Thẻ Hành Trình* để né ô Kỳ Quan Cấp 3 của người chơi và ưu tiên gom đủ cụm vùng miền.
  - **Thiết kế Âm thanh (Web Audio Spatial / Howler.js)**: tiếng lạch cạch cơ khí của vòng quay bi và bánh răng đẩy mô hình (*Fortune Quest*), kèm âm hưởng nhạc cụ vùng miền ngắn (sáo trúc Tây Bắc, đàn bầu/nhã nhạc miền Trung, đờn ca tài tử Nam Bộ) khi mở khoá Kỳ Quan Cấp 3.
  - **4 Mức Đồ hoạ (`Thấp / Vừa / Cao / Tự động`)**: tự động hạ độ phân giải DPR, tắt Tilt-Shift Post-processing và chuyển sang `LOD1` cố định nếu FPS trung bình 3 giây tụt xuống `< 45 FPS`.
- **Tiêu chí nghiệm thu (Gate 6):**
  - Máy tính bảng tầm trung / điện thoại tầm trung giữ ổn định **`>= 55–60 FPS`** suốt ván 20 phút ở mức *Tự động / Vừa*, không bị văng trình duyệt Safari/Chrome Mobile.

---

### GĐ-7: Đóng gói Phát hành Web Hoàn Toàn (Desktop · Mobile · Tablet PWA — Không build APK) & Playtest
- **Mục tiêu:** Đưa game ra sản phẩm Web chơi mượt trực tiếp trên trình duyệt máy tính, điện thoại và máy tính bảng (hỗ trợ cài PWA ra màn hình chính, **không build APK/Capacitor**), chơi đa người qua phòng mã 4 ký tự hoặc LAN/Online.
- **Hạng mục công việc:**
  - Cấu hình **Web Responsive & PWA (`manifest.json`)**: hỗ trợ xoay ngang/dọc linh hoạt, nút chạm `>= 48px`, cache sẵn mô hình `.glb` để tải lại tức thì trên Safari iPad/Chrome Android.
  - Hoàn thiện **Sảnh Phòng Đa Người Chơi (Room Code 4 ký tự)**: tạo phòng, nhập mã phòng từ điện thoại/máy khác trên cùng mạng LAN hoặc Internet, mời thêm Bot AI nếu thiếu người, tự khôi phục phiên khi tắt màn hình (`reconnectToken`).
  - Hỗ trợ chế độ **Pass-and-Play (Chuyền tay 1 Máy tính bảng)** ngay trong trình duyệt.
- **Tiêu chí nghiệm thu (Gate 7):**
  - Bản Web chạy hoàn chỉnh không cần cài đặt app; tạo và nhập mã phòng thành công từ 2 thiết bị/tab trở lên với FPS mượt mà.
  - Hồ sơ bàn giao tổng kết và nhật ký bài học kỹ thuật đồng bộ đầy đủ vào Obsidian Vault.
