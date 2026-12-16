# Báo Cáo Khởi Tạo Kiến Trúc, Lộ Trình & Bộ Markdown Harness (14/12/2026)

## 1. Bối Cảnh & Nút Thắt Ban Đầu
Qua rà soát bản thử nghiệm đầu tiên (bàn cờ vuông 56 ô, 5 cấp nâng cấp tuyến tính trong `data/board.json` và `src/GameEngine.js`), dự án có lợi thế rất lớn về kho nội dung văn hoá **34 tỉnh thành mới** nhưng gặp 3 rào cản cốt lõi khi áp luật Monopoly cổ điển:
1. **Mô hình 3D danh thắng bị giấu ở Cấp 5:** Trên bàn 56 ô, người chơi mất trung bình 8–10 lượt mới đi hết 1 vòng; xác suất dẫm lại đúng 1 ô tới 6 lần rất thấp khiến 90% mô hình 3D không kịp xuất hiện.
2. **Thiếu cá tính vùng miền trong cơ chế chơi:** Các tỉnh mới khác nhau ở con số giá mua và tiền thuê, chưa phản ánh đặc trưng địa lý (vịnh biển, cao nguyên đèo cao, cửa khẩu, miệt vườn sông nước, đô thị đầu tàu).
3. **Trải nghiệm trên Điện thoại & Máy tính bảng:** Khung vuông 56 ô để lại khoảng trống lớn và làm ô đất bị bé trên màn hình cảm ứng, đồng thời ván đấu chờ phá sản kéo dài 60–90 phút.

---

## 2. Phương Án Kiến Trúc Đã Chốt (Phương Án 1)

| Trụ cột | Nguồn cảm hứng | Giải pháp thiết kế cụ thể |
|---|---|---|
| **Bố cục Sa bàn & Di chuyển** | *Pummel Party* | Chuyển sang **Đồ thị Có hướng Đa nhánh Địa hình Chữ S (~40–44 Node)**: 3 vòng miền (Bắc – Trung/Tây Nguyên – Nam) + 4 Ngã rẽ chủ động + Tuyến Tàu/Máy bay Bắc–Nam. Giữ đủ 34 tỉnh nhưng rút chu kỳ vòng xuống **~22–26 bước**. |
| **Tiến hoá Mô hình 3D** | *ROKR Fortune Quest (EGM01)* | **Pop-up Cơ Khí 3 Cấp**: Đế địa hình mini sẵn từ đầu (Stage 0) → Mua tỉnh là bánh răng đẩy ngay Danh thắng 3D lên + viền LED (Stage 1) → Khu du lịch chuyển động (Stage 2) → Kỳ quan Quốc gia khoá độc quyền (Stage 3). Hỗ trợ đầu tư nâng cấp từ xa khi qua Hub. |
| **Thế giới Sống & Tương tác** | *Monopoly Plus & New Monopoly (2024)* | Chu kỳ Ngày – Đêm – Thời tiết tác động trực tiếp lên nhóm tỉnh Du lịch Biển; tàu xe/thuyền bè chạy bằng `InstancedMesh`; quân cờ vật lý húc bật đối thủ khi thu phí lớn. |
| **Chiến thuật & Nhịp ván** | *Pummel Party* + Boardgame hiện đại | **6 Hệ Nội Tại Vùng Miền** + **Thẻ Hành Trình** dùng trước khi quay (`PRE_ROLL`) + **3 Điều kiện Thắng Nhanh** gói gọn ván đấu trong **15–25 phút**. |
| **Đồ hoạ Blender Mịn 60 FPS** | AAA Mobile Diorama Pipeline | Dựng trong Blender với `Bevel + Weighted Normals + Auto Smooth` + Bake `Normal/AO/Curvature` từ High-Poly sang Mid-Poly (`<= 3.500 tris`), hậu kỳ nén `gltfpack -cc` (`Meshopt`) và `.ktx2` (`<= 250 KB/tỉnh`). |

---

## 3. Danh Mục Tài Liệu Harness & Công Cụ Đã Khởi Tạo

1. **Điều phối & Quy tắc Agent tại gốc Repo:**
   - [AGENTS.md](../../AGENTS.md) — Phân công đa agent, bản đồ đọc tài liệu và 5 cổng kỷ luật (Hard Gates).
   - [CLAUDE.md](../../CLAUDE.md) — Quy tắc kỹ thuật cốt lõi, xử lý bẫy ký tự `&` Windows, junction `node_modules` ngoài OneDrive và đường dẫn Blender trên 2 máy (`HOANGLINH-PC` & `MSI`).
   - `.agents/rules/system-rules.md` — Nâng cấp lên `v2.0` đồng bộ 100% với Phương án 1.
   - [TIEN_TRINH.md](../../TIEN_TRINH.md) — Bảng theo dõi sống của 8 giai đoạn `GĐ-0` → `GĐ-7`.
2. **Bộ Đặc tả Kỹ thuật & Lộ trình (`docs/`):**
   - [01-lo-trinh-phat-trien-game.md](../01-lo-trinh-phat-trien-game.md)
   - [02-dac-ta-gameplay-sa-ban-chu-s.md](../02-dac-ta-gameplay-sa-ban-chu-s.md)
   - [03-quy-chuan-3d-blender-webgl.md](../03-quy-chuan-3d-blender-webgl.md)
   - [04-cong-cu-va-repo-ai-game-dev.md](../04-cong-cu-va-repo-ai-game-dev.md)
3. **Công cụ Tự động hoá (`tools/`):**
   - `tools/fetch_agent_skills.ps1` — Tự động kéo `three-agent-skills`, `threejs-skills`, `threejs-agent-starter`, `blender-mcp` và trích lọc `Claude-Code-Game-Studios`.
   - `tools/sync_vault.py` & `tools/vault_map.json` — Đồng bộ tự động toàn bộ tiến trình và báo cáo vào Obsidian Vault (`30-projects/20-Monopoly-Viet-3D/`).

---

## 4. Các Điểm Cần Thầy Xác Nhận Để Mở GĐ-1
1. Thầy có muốn dùng luôn thư mục `Monopoly Việt` hiện tại làm repo chính (kèm junction `D:\Dev\monopoly-viet` không dấu phục vụ CLI/Mobile build), và giữ thư mục `Monopoly` bên cạnh làm kho tham khảo code R3F cũ không?
2. Ở GĐ-1 (Thiết kế đồ thị 34 tỉnh thành), thầy muốn giữ **4 Điểm Cực Tổ Quốc (Lũng Cú, A Pa Chải, Mũi Đôi, Đất Mũi)** là 4 ô độc lập trên các nhánh biên giới/hải đảo, hay tích hợp làm danh thắng Stage 3 bên trong 4 tỉnh tương ứng (Tuyên Quang, Điện Biên, Khánh Hoà, Cà Mau) để bàn cờ gọn hơn nữa (~38 Node)?
