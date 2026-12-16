# Hướng Dẫn & Cú Pháp Mẫu Cho Reviewer / Tester / Phản Biện / Hướng Dẫn / Dùng Thử

> **Mục đích:** Thiết lập một cổng kiểm định độc lập, chuẩn hóa cú pháp để bất kỳ Agent kiểm định nào (**Claude Code**, **Cowork**, hoặc một phiên Agent độc lập) khi đọc dự án hoặc chạy thử sản phẩm đều ghi kết quả vào một **Sổ cái tập trung** duy nhất:
> [`docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md`](BAO-CAO-TONG-HOP-DE-NEON-SUA.md).
>
> **Antigravity Orchestrator (Gemini 4 Neon High)** giữ vai trò **Nhân vật chính (Lead Orchestrator & Builder)** sẽ đọc trực tiếp sổ cái này, tiến hành sửa lỗi/cải tiến, cập nhật trạng thái xử lý và đồng bộ lại sang Obsidian Vault.

---

## 1. Năm Vai Trò Kiểm Định Độc Lập

Mỗi mục báo cáo bắt buộc gắn đúng 1 trong 5 nhãn vai trò sau:

| Nhãn Vai Trò | Nhiệm Vụ Trọng Tâm | Đầu Vào Đọc Chính |
|---|---|---|
| `REVIEW` | Kiểm toán kiến trúc, code sạch, phát hiện rò rỉ VRAM, hardcode giá/tên tỉnh, hoặc sai lệch giữa code với Spec (`docs/02`, `docs/03`). | `AGENTS.md`, `CLAUDE.md`, mã nguồn `src/`, `client/`, `scripts/` |
| `TEST` | Chạy unit test, test ca biên (đứt mạng, phá sản dây chuyền, rẽ nhánh hết bước), đo hiệu năng thực tế (FPS, Draw Calls, kích thước `.glb`). | `scripts/`, `tests/`, `package.json`, build web thực tế |
| `PHAN-BIEN` | Phản biện thiết kế gameplay, cân bằng kinh tế, tỉ lệ thắng giữa các nhánh sa bàn, khả năng khai thác lỗ hổng luật chơi. | `docs/02-dac-ta-gameplay-sa-ban-chu-s.md`, `data/*.json`, báo cáo mô phỏng |
| `HUONG-DAN` | Gợi ý kỹ thuật tối ưu mới hơn (Three.js/R3F, shader, Blender `bpy`, UX cảm ứng Mobile/iPadOS) kèm dẫn chứng kỹ thuật rõ ràng. | `docs/03-quy-chuan-3d-blender-webgl.md`, `docs/04-cong-cu-va-repo-ai-game-dev.md` |
| `DUNG-THU` | Đóng vai người chơi thật (chưa biết luật trước) trải nghiệm Web / Điện thoại / Máy tính bảng: chấm điểm độ dễ hiểu HUD, kích thước nút chạm, độ mượt camera và cảm giác "đã tay" của Pop-up 3D. | Giao diện chạy thực tế, màn hình Playtest, `TIEN_TRINH.md` |

---

## 2. Thang Phân Loại Mức Độ Ưu Tiên

| Nhãn Mức Độ | Ý Nghĩa | Quy Tắc Xử Lý Của Agent Neon |
|---|---|---|
| `P0-Chan-Gate` | Lỗi nghiêm trọng (crash game, sai luật tính tiền, rò rỉ VRAM nặng, vượt ngưỡng tris/KB, lệch cân bằng nặng). **Chặn vượt Gate.** | Bắt buộc sửa ngay trước khi đóng giai đoạn hiện tại. |
| `P1-Quan-Trong` | Lỗi logic biên, bất tiện lớn trên cảm ứng Mobile/Tablet, nút bấm nhỏ `< 48px`, cảnh báo kiểm toán. | Ưu tiên sửa trong phiên sửa lỗi hiện tại hoặc đầu giai đoạn kế tiếp. |
| `P2-Cai-Thien` | Đề xuất nâng cấp trải nghiệm, làm đẹp animation, tối ưu thêm FPS, cải tiến cân bằng nhỏ. | Cân nhắc đưa vào backlog hoặc sửa ngay nếu ít rủi ro. |
| `P3-Goi-Y` | Ý tưởng mở rộng cho tương lai (chế độ chơi phụ, skin bàn cờ, hiệu ứng phụ). | Ghi nhận lại cho GĐ-5..GĐ-7, không làm xao nhãng Gate hiện tại. |

---

## 3. Quy Trình Phối Hợp 4 Bước (Giữa Agent Kiểm Định & Agent Neon)

1. **Bước 1 — Tiếp nhận ngữ cảnh:** Đọc `TIEN_TRINH.md` và báo cáo giai đoạn mới nhất trong `docs/bao-cao/` (chỉ đánh giá đúng phạm vi giai đoạn đang mở hoặc đã hoàn thành).
2. **Bước 2 — Kiểm tra thực chứng:** Chạy test, đọc code, thử nghiệm mô hình/UI hoặc chạy kịch bản phản biện. **Mọi nhận xét bắt buộc kèm bằng chứng cụ thể** (số dòng code, con số đo được, log console hoặc bước tái hiện). Không viết nhận xét cảm tính chung chung.
3. **Bước 3 — Ghi vào Sổ cái tập trung:** Thêm mục mới (đánh số tăng dần `[RV-001]`, `[RV-002]`...) vào [`BAO-CAO-TONG-HOP-DE-NEON-SUA.md`](BAO-CAO-TONG-HOP-DE-NEON-SUA.md) đúng 100% **Cú pháp Mẫu ở Mục 4** bên dưới và cập nhật thêm 1 dòng vào **Bảng Tổng Hợp Đầu File**. Sau đó chạy `python tools/sync_vault.py` để đồng bộ lên Obsidian.
4. **Bước 4 — Agent Neon xử lý & Đóng vòng phản hồi:**
   - Agent Neon đọc tất cả các mục có trạng thái `MO`, tiến hành sửa code/dữ liệu/3D và chạy kiểm chứng lại.
   - Agent Neon điền vào khối `Phan-hoi-cua-Neon`, đổi `Trang-thai` thành `DA_SUA` (hoặc `TU_CHOI_CO_LY_DO` nếu đề xuất đi ngược lại Spec đã chốt).
   - Ở lần kiểm tra tiếp theo, Agent Reviewer xác nhận lại bằng chứng sửa và đổi thành `DA_XAC_NHAN`.

---

## 4. Cú Pháp Mẫu Bắt Buộc (Copy-Paste Nguyên Khối Khi Báo Cáo)

Các Agent khác **KHÔNG TỰ ĐỔI TÊN TRƯỜNG** để Agent Neon (và script tự động nếu có) đọc chính xác 100%:

```markdown
### [RV-XXX] [<VAI-TRO: REVIEW|TEST|PHAN-BIEN|HUONG-DAN|DUNG-THU>] [<MUC-DO: P0-Chan-Gate|P1-Quan-Trong|P2-Cai-Thien|P3-Goi-Y>] <Tiêu đề ngắn gọn vấn đề>
- **Ngay:** YYYY-MM-DD
- **Giai-doan:** GD-X
- **Agent-bao-cao:** <Tên Agent / Phiên làm việc, ví dụ: Claude Code - Reviewer>
- **File-lien-quan:** `đường/dẫn/từ/gốc/repo#L10-L25`
- **Mo-ta-va-bang-chung:**
  Mô tả chi tiết lỗi, lỗ hổng gameplay hoặc điểm cần cải thiện. Bắt buộc kèm log lệnh, con số đo được hoặc các bước tái hiện cụ thể.
- **De-xuat-sua:**
  Phương án sửa cụ thể hoặc gợi ý hướng giải quyết tối ưu.
- **Tieu-chi-dat:**
  Điều kiện định lượng để coi là đã xử lý xong (ví dụ: test case X pass, tris <= 3500, lệch thắng < 5%).
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`
  - **Da-xu-ly:** *(Để trống — Agent Neon sẽ điền sau khi sửa)*
  - **Bang-chung-kiem-lai:** *(Để trống — Agent Neon sẽ điền log/kết quả kiểm chứng sau khi sửa)*
```

### Bảng Trạng Thái Chuẩn (`Trang-thai`)
- `MAU`: Chỉ dùng cho mục `[RV-000]` làm ví dụ minh họa.
- `MO`: Vấn đề mới phát hiện, đang chờ Agent Neon xử lý.
- `DANG_SUA`: Agent Neon đang tiến hành khắc phục.
- `DA_SUA`: Agent Neon đã sửa xong và gắn bằng chứng kiểm lại, chờ Reviewer xác nhận.
- `TU_CHOI_CO_LY_DO`: Agent Neon giải thích lý do giữ nguyên (phải dẫn chiếu tới Spec hoặc chỉ số đo được).
- `DA_XAC_NHAN`: Reviewer/Tester đã kiểm tra lại và xác nhận đạt.
