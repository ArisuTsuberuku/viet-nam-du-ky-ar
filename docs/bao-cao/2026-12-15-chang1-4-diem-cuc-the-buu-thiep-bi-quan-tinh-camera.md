# Báo Cáo Chặng 1 — Bàn ROKR 48 Ô Cân Đối (4 Điểm Cực Ở 4 Góc), Thẻ Bưu Thiếp Ảnh Thật, Vật Lý Bi Quán Tính & Camera Bám Sát/Xem Đối Thủ

> **Ngày hoàn thành:** 15/12/2026  
> **Người thực hiện:** Antigravity Orchestrator (Gemini 4 Neon High)  
> **Phạm vi:** Hoàn tất trọn vẹn **Chặng 1** theo phê duyệt 3 Chặng của Thầy Vũ Hoàng Linh. Chặng 2 (*Skill Blender + Full đồ hoạ Bàn, 4 Nhân vật 3D, Nhà, 4 Điểm Cực & 4 Sân bay theo ảnh thật*) và Chặng 3 (*34 Landmark tỉnh theo ảnh thật*) đang sẵn sàng chờ thầy duyệt mở tiếp.

---

## 1. Các Hạng Mục Đã Hoàn Thành Ở Chặng 1

### A. Nén WebP Bộ 43 Thẻ Bưu Thiếp & 51 Ảnh Địa Danh Thật (`tools/import_legacy_cards_webp.py`)
- Đọc **chỉ-đọc** toàn bộ ảnh gốc từ `..\Monopoly\cards\*.png` (43 file) và `..\Monopoly\texture\*.png` (51 file), chuẩn hóa tên Unicode tiếng Việt (không phân biệt `Hòa/Hoà`, `Hóa/Hoá`), nén sang định dạng `.webp`:
  - `public/assets/cards/<nodeId>.webp` (max width `720px`, `quality=82`): đủ **42/42** thẻ mua được + `airport_cover.webp`.
  - `public/assets/tiles/<nodeId>.webp` (`320×320`, `quality=80`): đủ **48/48** ô trên bàn cờ.
  - `public/assets/card_manifest.json`: ánh xạ đủ 48 node.
  - **Tổng dung lượng cả bộ tài nguyên `public/assets/`:** chỉ **`2.34 MB`**.

### B. Tái Cấu Trúc 48 Ô Cân Đối — 4 Điểm Cực Ở Đúng 4 Góc Bát Giác (`data/board_graph.json v3.1.0`)
- **`0` (Giữa cạnh Nam — `side=2, slot=5`):** **Khởi Hành — Hello Việt Nam** (`go_khoi_hanh`), gắn **Cổng Chào 3D ROKR** và đối xứng trực diện với **Trạm Quỹ Lễ Hội** (`tram_le_hoi_trung_tam`, `24` — giữa cạnh Bắc).
- **4 Điểm Cực trấn đúng 4 góc vát 45°:**
  - `6` (SW): **Điểm Cực Nam (Đất Mũi)** (`cuc_nam`)
  - `18` (NW): **Điểm Cực Tây (A Pa Chải)** (`cuc_tay`)
  - `30` (NE): **Điểm Cực Bắc (Lũng Cú)** (`cuc_bac`)
  - `42` (SE): **Điểm Cực Đông (Mũi Đôi)** (`cuc_dong`)
- **44 ô cạnh (11 ô/cạnh):** 34 tỉnh sắp thuận chiều địa lý + 4 Sân bay mỗi cạnh 1 sân (`SB Tân Sơn Nhất`, `SB Nội Bài`, `SB Đà Nẵng`, `SB Cam Ranh`) + 2 `Cơ Hội` + 2 `Khí Vận`.
- Đã xuất lại `board_rokr_48.glb` bằng **Blender 5.1.2** (`scripts/blender/build_rokr_board_48.py`).

### C. Chống Cache & Vật Lý Thả Bi Quán Tính (`src/server/index.mjs`, `public/app/animPresets.js`)
- `src/server/index.mjs`: thiết lập `Cache-Control: no-store` cho `.html/.js/.css/.json/.glb` (dứt điểm lỗi cache trình duyệt làm lật ảnh `? CƠ HỘI`) và `max-age=86400` cho ảnh `.webp/.png/.jpg`.
- `BronzeDrumRig3D` + `SoundFX` (`playMarbleDrop`, `playSlotTick`):
  1. **Pha 1 (`0..0.28s`) — Thả bi:** Bi rơi từ trên mép ống đồng xuống vành ngoài kèm 1 cú nảy chạm đồng.
  2. **Pha 2 (`0.28..1.05s`) — Đẩy quay mạnh:** Mâm Trống Đồng quay ngược chiều kim đồng hồ, bi tăng tốc thuận chiều trên rãnh ngoài.
  3. **Pha 3 (`1.05..2.28s`) — Mâm chậm trước, Bi lăn theo quán tính:** Mâm dừng trước ở `2.02s`, viên bi tiếp tục trôi mượt theo hàm quán tính C1, xoắn vào mặt nón và va qua từng vách ngăn 14 ô (gõ *tạch-tạch* thưa dần) cho tới đúng ô kết quả Server.
  4. **Pha 4 (`2.28..2.68s`) — Nảy chốt ô:** Bi nảy tắt dần trong đáy ô trúng.

### D. Ảnh Thật 48 Ô, Sửa Lỗi Text & Camera Điện Ảnh + Xem Đối Thủ (`public/app/scene3d.js`)
- Gắn ảnh `.webp` thật phủ trọn mặt 48 ô + 4 góc với `fitFontSize` co chữ tự động tránh đè nhãn giá, rút gọn sạch tên (`TP. HCM`, `Cần Thơ`, `SB ...`, `Cực ...`, `Cơ Hội`, `Khí Vận`).
- Đặt Cổng Chào 3D tại Khởi Hành, phóng to `FUNC_EXTREME` (`1.45×`) tại cả 4 góc và tăng nhẹ tỷ lệ nhà trong hốc (`1.08–1.12×`).
- **Camera điện ảnh mặc định (`cinematic`):** tự zoom sát Trống Đồng khi quay bi → bám sát góc 3/4 theo quân cờ đang nhảy → liếc mượt sang mảnh tỉnh vừa bay lơ lửng; hỗ trợ **nút `👁️ Xem đối thủ: BẬT/TẮT`** và **bấm vào tên bất kỳ người chơi nào để ghim/bỏ ghim camera (`👁️ Đang bám`)**.

### E. Nâng Cấp UI/UX, Thẻ Bưu Thiếp Ảnh Thật & Sổ Tài Sản (`public/index.html`, `style.css`, `main.js`)
- Thanh HUD trên giữ gọn **1 hàng duy nhất (`height=30px` ở `1366×768`)** với nút `👁️ Xem đối thủ: BẬT` và `🎥 Bám sát`.
- Cột trái bổ sung **Tiến Độ 3 Đường Thắng (`#victory-tracker`)** và **Sổ Tài Sản Bưu Thiếp (`#portfolio-dock`)** xếp mini-card ảnh `.webp` theo màu cụm & sao cấp độ (bấm vào từng mini-card để nhảy camera & xem chi tiết).
- Cột phải hiển thị **Thẻ Bưu Thiếp Di Sản (`#deed-card-preview`)** kèm nút **`🔍 Phóng to Thẻ`** mở modal `#card-lightbox` xem trọn tấm thẻ ảnh thật thầy thiết kế cùng bảng giá 3 cấp hiện hành.
- Đáy màn hình bổ sung thanh hướng dẫn pha `#phase-guide`.

---

## 2. Kết Quả Kiểm Chứng Sau Sửa Đổi Cuối

- **`node --check` 3 file JS client:** Không lỗi cú pháp.
- **`node scripts/audit_glb.mjs`:** **11 / 11 PASS** (`board_rokr_48.glb` `16.008 / 22.000` tris / `580.2 KB`, `vietnam_provinces_34.glb` `14.668` tris / `432.5 KB`, `bronze_drum_wheel.glb` `4.392` tris / `98.8 KB`, `houses_kit.glb` `2.988` tris / `85 KB`).
- **`node --test` (11 suites):** **54 / 54 PASS** (`0` fail, `0` skipped, `283.34 ms`); max `state_patch = 3.803 bytes < 4.096 bytes`; latency `1.000` actions = `13.90 ms` (`0.0139 ms/action`).
- **`node scripts/simulate_economy.mjs` (10.000 ván):** **4 / 4 Gate-1 PASS**:
  - Chu kỳ TB: **`44.77` bước/vòng** | Thời lượng TB: **`23.03` vòng/ván**
  - Sa bàn mở trung bình: **`29.34 / 34` tỉnh**, `11.56` Kỳ Quan S3, **`99.51%`** ván có `>= 5` Kỳ Quan S3
  - Cân bằng 4 ghế: `24.53% / 25.45% / 24.67% / 25.35%` (**chênh lệch `0.92% <= 6.0%`**)
- **Kiểm thử trình duyệt (`http://localhost:3001/?v=31`, `1366×768`):** `0` lỗi console, `0/50` HTTP fail (50/50 tài nguyên `.webp` trả `200`), HUD trên cao `30px` 1 hàng duy nhất, ảnh cận cảnh Trống Đồng, `? CƠ HỘI` thẳng chiều, ghim `👁️ Đang bám` Bot, Sổ Thẻ `.webp`, Lightbox `Cà Mau` và toàn cảnh `🌙 Đêm lễ hội` (4 Điểm Cực ở 4 góc + 6 tỉnh lơ lửng) đạt 100%.

---

## 3. Lộ Trình Chặng Tiếp Theo (Chờ Thầy Duyệt Mở)

1. **Chặng 2 — Skill Blender & Full Đồ Hoạ (theo ảnh thật):**
   - Tạo skill chuyên biệt `.agents/skills/blender-monopoly-diorama/SKILL.md` tích hợp chuẩn dựng PBR, `bmesh`, Weighted Normals và Cycles render đối chiếu 4 góc cạnh ảnh thật.
   - Dựng lại toàn diện và phóng lớn đáng kể trong ô: **Bàn chơi ROKR chi tiết sâu**, **4 Nhân vật/Quân cờ Việt Nam 3D**, **Nhà gỗ/biệt thự/lầu vàng 3 cấp sắc nét**, **4 Điểm Cực Tổ Quốc** (Cột cờ Lũng Cú, Mũi tàu Đất Mũi, Hải đăng Mũi Đôi, Cột mốc A Pa Chải) và **4 Sân Bay**.
2. **Chặng 3 — 34 Landmark Danh Thắng Từng Tỉnh:**
   - Sản xuất bộ 34 công trình danh thắng biểu tượng bám ảnh thật từ `..\Monopoly\texture\` (Tháp Rùa, Chùa Thiên Mụ, Cầu Rồng, Landmark 81, Đền Hùng, Vịnh Hạ Long...) hiển thị nổi bật trên ô đất và trên mảnh tỉnh bay lơ lửng.
