# CLAUDE.md — Quy Tắc Kỹ Thuật Cốt Lõi (Việt Nam Du Ký AR)

Chủ dự án: **Thầy Vũ Hoàng Linh** (GV Vật lí / Nhà phát triển EdTech & Game 3D).
Repo chính thức: **`Viet_Nam_Du_Ky_AR`** (`D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`, `..\Monopoly` chỉ giữ để đọc tham khảo).
Điều phối chính: **Antigravity Orchestrator (Gemini 4 Neon High)** viết nội dung, lập trình, sửa lỗi theo `docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md` và đồng bộ báo cáo liên tục sang Obsidian.
Ngôn ngữ bắt buộc: **Trả lời, kế hoạch, báo cáo, giao diện game và comment giải thích code bằng tiếng Việt**; tên biến, hàm, class, kiểu dữ liệu và JSON keys viết bằng **tiếng Anh chuẩn**.

> **Đọc trước khi làm việc:** `AGENTS.md` (phân công & 5 cổng kỷ luật) · `TIEN_TRINH.md` (trạng thái hiện tại) · `docs/01-lo-trinh-phat-trien-game.md` · `docs/02-dac-ta-gameplay-sa-ban-chu-s.md` · `docs/03-quy-chuan-3d-blender-webgl.md` · `docs/review-va-phan-bien/00-HUONG-DAN-VA-CU-PHAP-MAU.md`.

---

## 1. Quyết Định Kiến Trúc Đã Chốt (Không Tự Ý Đổi)

1. **Bố cục Bàn cờ (Phương án 1 — 54 Node giàu Điểm dừng an toàn):** Sa bàn **Đồ thị Có hướng Đa nhánh Địa hình Chữ S** (**54 Node**, kiểu *Pummel Party*), gồm **34 tỉnh thành mới**, **4 ô Điểm Cực Tổ Quốc tách riêng** (`cuc_bac`, `cuc_tay`, `cuc_dong`, `cuc_nam`), **4 Sân bay**, và **12 Ô Chức năng / Điểm dừng an toàn** (1 Khởi hành + 3 Cơ Hội + 3 Khí Vận + 2 Chợ Đặc Sản + 2 Trạm Dừng Chân Quỹ Lễ Hội + 1 Thuế Hạ Tầng); chia 3 Vòng miền (Bắc – Trung/Tây Nguyên – Nam) với 3 Ngã rẽ chính (`go_khoi_hanh`, `ninh_binh`, `tp_hcm`) và 11 cụm màu (2–4 tỉnh/cụm). Chu kỳ 1 vòng ~27.5 bước.
2. **Dữ liệu Bản Gốc Tham Chiếu (`board.json` & `cards.json`):** Bản vẽ cũ, giá tiền cũ và bộ thẻ Cơ hội/Khí vận cũ là **bản gốc có thể điều chỉnh** để cân bằng gameplay 54 Node. Mọi điều chỉnh giá tiền, thẻ bài hoặc thiết kế đều phải giải trình rõ ở mục **Đề xuất thay đổi so với bản gốc** trong báo cáo giai đoạn gửi thầy.
2. **Tiến hoá Mô hình 3D (3 Cấp Pop-up kiểu *ROKR Fortune Quest*):**
   - `Stage 0`: Đế cơ khí + địa hình nền mini đặc trưng tỉnh.
   - `Stage 1` (*Mua tỉnh*): Bánh răng xoay bật ngay mô hình Danh thắng chính + đèn LED màu chủ sở hữu.
   - `Stage 2` (*Khu du lịch sống*): Mở rộng cảnh quan chuyển động (*Monopoly Plus*).
   - `Stage 3` (*Kỳ quan Quốc gia*): Lên đèn lễ hội, **Khoá Độc Quyền** (miễn nhiễm mua đứt) + **+1 Điểm Di Sản**.
3. **Gameplay Đặc Sắc:** 6 Hệ Nội tại Vùng miền + Thẻ Hành Trình dùng trước khi quay (`PRE_ROLL`) + Tương tác vật lý quân cờ & Ngày/Đêm/Thời tiết (*New Monopoly 2024*) + 3 Điều kiện Thắng Nhanh (15–25 phút/ván).
4. **Kiến trúc Phần mềm (Web-Only — Không build APK):**
   - **Authoritative Server (Node.js + Native WebSocket RFC-6455 / Socket):** Server giữ 100% quyền sinh ngẫu nhiên, di chuyển trên đồ thị, kiểm tra tiền, nâng cấp, điều kiện thắng và quản lý **nhiều phòng chơi theo mã 4 ký tự** + Bot AI thử nghiệm.
   - **Frontend Web Responsive (Desktop + Mobile + Máy tính bảng):** Three.js ES Module (`0.187.0` cục bộ tại `public/vendor/three/`) + `GLTFLoader` + HUD chạm cảm ứng (`>= 48px`), hỗ trợ tạo/nhập mã phòng & khôi phục kết nối `reconnectToken`. **Chơi 100% trên trình duyệt Web, không đóng gói APK.**

---

## 2. Đặc Thù Môi Trường Windows Của Thầy (Cực Kỳ Quan Trọng)

1. **Bẫy ký tự `&` trong đường dẫn (`05_Du_An_Code_&_EdTech`):**
   - Trên Windows, các shim `.cmd` và lệnh `npx` thường bị vỡ vì dấu `&`.
   - **Cách chạy đúng:** Gọi trực tiếp qua `node` (ví dụ `node node_modules/vitest/vitest.mjs run`, `node node_modules/vite/bin/vite.js`) hoặc đóng gói vào `npm run ...`.
2. **Biến môi trường `npm` trên máy thầy:**
   - Khi cài đặt thư viện phát triển, **luôn thêm cờ `--include=dev`**:
     ```powershell
     npm install --include=dev
     ```
3. **Junction `node_modules` ngoài OneDrive:**
   - Để OneDrive không bị nghẽn khi đồng bộ hàng chục nghìn tệp thư viện, đặt `node_modules` qua junction sang `D:\Dev_Cache\monopoly-viet\node_modules`. Nếu sau `npm install` junction bị biến thành thư mục thường, chuyển ra `D:\Dev_Cache` và nối lại bằng `cmd /c mklink /J` (xóa junction chỉ dùng `cmd /c rmdir`, tuyệt đối không dùng `Remove-Item -Recurse`).
4. **Đường dẫn Blender theo Máy (`$env:COMPUTERNAME`):**
   - Máy `HOANGLINH-PC`: `D:\Blender\blender.exe` (Blender `5.1.2` — chú ý API Blender 5.x đã bỏ `mesh.use_auto_smooth`, dùng `shade_smooth()` + `BEVEL` + `WEIGHTED_NORMAL`).
   - Máy `MSI`: `D:\Blender Foundation\Blender 5.1\blender.exe`
5. **Chính sách phát hành (Web-Only):**
   - **Không build APK/Capacitor.** Toàn bộ game vận hành qua Web browser (Desktop, điện thoại, iPad/Tablet) với địa chỉ LAN/Online và mã phòng 4 ký tự.

---

## 3. Chuẩn Chất Lượng Mô Hình 3D & Hiệu Năng

- Mọi mô hình dựng từ Blender phải dùng **`Bevel + Weighted Normals + Auto Smooth`** kết hợp **Bake `Normal + AO + Curvature`** để bề mặt mịn, sang trọng, không lộ đa diện thô.
- Giới hạn cứng mỗi tỉnh: `LOD0 <= 3.500 tris`, `LOD1 <= 1.000 tris`, nén `gltfpack -cc` (`Meshopt`) + `.ktx2` (`<= 250 KB/file`).
- Cây node chuẩn bắt buộc trong `.glb`: `BASE_TERRAIN`, `GEAR_MECHANISM`, `LED_RING`, `STAGE_1`, `STAGE_2`, `STAGE_3`, `SHADOW_DECAL`, `ANCHOR_TOKEN_0..3`.
- Luôn có **Procedural Stylized Fallback** khi `.glb` chưa sẵn sàng và hỗ trợ **4 mức đồ hoạ (`Thấp / Vừa / Cao / Tự động`)** hướng tới 60 FPS trên máy tính bảng.

---

## 4. Quy Trình Kết Thúc Mọi Phiên Làm Việc (Báo Cáo Liên Tục Obsidian)

Không bao giờ kết thúc một hạng mục công việc mà quên 3 bước sau:
1. Chạy bộ kiểm thử tương ứng (`npm run sim:gd1` / `npm test` / `audit_glb.mjs`) và thu thập con số thực tế.
2. Ghi kết quả vào `TIEN_TRINH.md` (tạo báo cáo mới trong `docs/bao-cao/` + cập nhật `tools/vault_map.json` nếu hoàn thành mốc lớn; đồng thời nếu làm vai trò Reviewer/Tester/Phản biện thì ghi đúng cú pháp mẫu vào `docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md`).
3. Chạy đồng bộ sang Bộ não thứ 2 (Obsidian Vault tại `D:\OneDrive\Documents\Obsidian Vault`):
   ```powershell
   python tools/sync_vault.py
   ```
