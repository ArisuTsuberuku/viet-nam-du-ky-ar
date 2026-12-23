# AGENTS.md — Điều Phối Đa Agent & Bộ Khung Kỷ Luật (Markdown Harness)

> **Dự án:** Việt Nam Du Ký AR — Sa Bàn Đa Nhánh Chữ S (*Web · Mobile · Máy tính bảng · AR*)
> **Repo chính thức (Đã chốt):** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR` *(thư mục `..\Monopoly` kế bên chỉ giữ ở chế độ đọc tham khảo)*
> **Chủ sở hữu & Người duyệt cuối:** Thầy Vũ Hoàng Linh
> **Kho tri thức đồng bộ liên tục:** `D:\OneDrive\Documents\Obsidian Vault\30-projects\20-Monopoly-Viet-3D\` (qua `python tools/sync_vault.py`)

---

## 1. Bản Đồ Đọc Tài Liệu Theo Nhiệm Vụ (Đọc Đúng File, Không Đoán Mò)

Trước khi thực hiện bất kỳ thay đổi nào, mọi Agent (**Antigravity**, **Claude Code**, **Cowork**) BẮT BUỘC mở đúng tài liệu gốc tương ứng:

| Khi làm việc liên quan tới... | Tài liệu bắt buộc đọc trước |
|---|---|
| Quy tắc kỹ thuật chung, môi trường Windows 2 máy, lệnh chạy | `CLAUDE.md` và `.agents/rules/system-rules.md` |
| Thứ tự giai đoạn (GĐ-0 → GĐ-7) và tiêu chí nghiệm thu bằng số | `docs/01-lo-trinh-phat-trien-game.md` và `TIEN_TRINH.md` |
| Luật chơi, đồ thị 54 Node đa nhánh (12 ô an toàn), Pop-up 3 cấp, Nội tại 6 vùng | `docs/02-dac-ta-gameplay-sa-ban-chu-s.md` |
| Dựng mô hình Blender (`bpy`), Weighted Normals, Bake, KTX2/Meshopt | `docs/03-quy-chuan-3d-blender-webgl.md` |
| **Tượng đài, hình người, tượng đá, vách đá (làm mới hoặc sửa)** | `docs/09-huong-dan-tac-tuong-3d-chi-tiet.md` |
| Cài đặt công cụ, MCP, hoặc tra cứu skill Three.js / R3F / Blender | `docs/04-cong-cu-va-repo-ai-game-dev.md` + `.agents/external-skills/` |
| **Review, Test, Phản biện, Hướng dẫn, Dùng thử & Cú pháp mẫu** | `docs/review-va-phan-bien/00-HUONG-DAN-VA-CU-PHAP-MAU.md` và `BAO-CAO-TONG-HOP-DE-NEON-SUA.md` |

---

## 2. Phân Công Đa Agent & Ranh Giới Trách Nhiệm (Mô Hình Neon Orchestrator)

| Vai trò | Phạm vi ghi chính | Nhiệm vụ cốt lõi |
|---|---|---|
| **Thầy Vũ Hoàng Linh** | Duyệt Spec, đề xuất sửa bản gốc, Gate GĐ-0..GĐ-7 | Chốt thiết kế, nghiệm thu cảm giác chơi & FPS thực tế trên Web / Máy tính bảng |
| **Antigravity Orchestrator (Gemini 4 Neon High) — NHÂN VẬT CHÍNH** | Toàn bộ repo `Viet_Nam_Du_Ky_AR` (`docs/`, `data/`, `src/`, `client/`, `scripts/`, `tools/`, `TIEN_TRINH.md`) + đồng bộ Obsidian | Trực tiếp thiết kế, lập trình Server/Client/Blender, viết toàn bộ tài liệu & báo cáo giai đoạn, tiếp nhận và sửa mọi mục `MO` từ Sổ cái Review/Phản biện, chạy `python tools/sync_vault.py` liên tục sang Obsidian |
| **Các Agent Độc lập (Claude Code / Cowork / Reviewer Agent khác)** | `docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md` | Đóng vai **Reviewer · Tester · Phản biện · Hướng dẫn · Dùng thử**. Kiểm tra độc lập, chạy test, bắt lỗi & đề xuất cải tiến theo đúng cú pháp mẫu (`[RV-XXX]`) để Agent Neon đọc và sửa; không sửa đè kiến trúc chính nếu chưa có chỉ định của thầy |

*(Lưu ý: Agent Neon là người trực tiếp xây dựng nhưng **không tự ký duyệt vượt Cổng Giai Đoạn** khi chưa qua kiểm thử định lượng, xử lý hết các mục `P0-Chan-Gate` từ Reviewer/Tester và được thầy Vũ Hoàng Linh đồng ý).*

---

## 3. Năm Cổng Kỷ Luật Bắt Buộc (5 Hard Gates)

1. **Gate Không Tự Ý Nhảy Giai Đoạn:** Chỉ làm đúng giai đoạn đang mở trong `TIEN_TRINH.md`. Tuyệt đối không viết code giai đoạn sau khi giai đoạn trước chưa qua kiểm thử và chưa được thầy duyệt.
2. **Gate Dữ Liệu Thuần & Minh Bạch Bản Gốc (`Pure Data-Driven`):** Cấm hardcode tên tỉnh, giá đất, tọa độ node, hay hệ số vùng miền trong code `.js`/`.ts`/`.tsx`. Tất cả phải đọc từ `data/board_graph.json` (đồ thị **54 Node** gồm 34 tỉnh + **4 Điểm Cực tách riêng** + 4 Sân bay + **12 Ô chức năng / Điểm dừng an toàn**) và `data/journey_cards.json`. Các file `data/board.json` và `data/cards.json` cũ là **bản gốc tham chiếu**: mọi đề xuất sửa giá tiền, thẻ bài hay thiết kế đồ thị cho phù hợp đều được phép tối ưu nhưng **bắt buộc ghi rõ đề xuất thay đổi trong báo cáo để thầy nắm và duyệt**.
3. **Gate Kiểm Toán 3D Bằng Con Số:** Không đưa bất kỳ file `.glb` nào vào `public/models/` nếu chưa qua `node scripts/audit_glb.mjs` đạt ngưỡng `<= 3.500 tris (LOD0)` / `<= 250 KB/tỉnh` (nén `Meshopt`/`KTX2` khi đóng gói production). Mọi loader 3D trên Client bắt buộc có **Fallback Khối Kiến Trúc Cách Điệu** để không bao giờ crash game.
4. **Gate Nền tảng & An Toàn Môi Trường:**
   - Phát hành **Web-Only (Desktop, Mobile, Tablet qua trình duyệt — không build APK)**, hỗ trợ đa người chơi theo **Mã phòng 4 ký tự**.
   - Kiểm tra `$env:COMPUTERNAME` trước khi gọi đường dẫn cứng (`HOANGLINH-PC` dùng `D:\Blender\blender.exe`; `MSI` dùng `D:\Blender Foundation\Blender 5.1\blender.exe`).
   - Không dùng `-Force` khi `Move-Item`/`Copy-Item`; không tự xoá các file xung đột `*-MSI.*` / `*-HoangLinh-PC.*` (phát hiện phải báo thầy).
5. **Gate Báo Cáo Liên Tục Vào Obsidian Vault (BẮT BUỘC SAU MỖI PHIÊN / MỖI TASK LỚN):**
   - Bước 1: Cập nhật trạng thái, số liệu đo đạc (Test pass, FPS, số tris, dung lượng) và câu hỏi mở vào `TIEN_TRINH.md`.
   - Bước 2: Nếu kết thúc một hạng mục lớn hoặc một Giai đoạn (GĐ-x), tạo file báo cáo chi tiết tại `docs/bao-cao/YYYY-MM-DD-<ten-hang-muc>.md` và khai báo thêm vào `tools/vault_map.json`.
   - Bước 3: Chạy lệnh đồng bộ tự động sang Obsidian Vault:
     ```powershell
     python tools/sync_vault.py
     ```
   - Bước 4: Xác nhận `python tools/sync_vault.py --check` trả về mã thoát `0` trước khi báo cáo hoàn thành cho thầy.
