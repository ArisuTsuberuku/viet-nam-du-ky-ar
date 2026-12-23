# Khai Báo Sử Dụng Công Cụ AI Trong Dự Án — Việt Nam Du Ký AR

> **Mục đích:** Tuân thủ quy định minh bạch về sử dụng trí tuệ nhân tạo (AI) trong hồ sơ dự thi *"Học sinh, sinh viên với ý tưởng khởi nghiệp" lần thứ IX (SV_STARTUP-IX)* (`RV-027`).
> **Nguyên tắc:** Ghi trung thực phần nào do AI hỗ trợ kỹ thuật, phần nào do nhóm học sinh và giáo viên hướng dẫn trực tiếp thực hiện, kiểm chứng và chịu trách nhiệm.

---

## 1. Các Công Cụ AI Đã Sử Dụng

| Công cụ / Mô hình | Vai trò sử dụng trong dự án | Phạm vi |
|---|---|---|
| **Google Antigravity / Gemini** *(tên hiển thị: Gemini 4 Neon)* | Hỗ trợ lập trình lõi trò chơi, máy chủ nhiều phòng, giao diện web 3D Three.js, script Blender dựng mô hình cơ sở, kiểm thử tự động và quy chuẩn tài liệu kỹ thuật | Toàn bộ mã nguồn phần mềm & công cụ đóng gói dưới sự chỉ đạo và kiểm duyệt của giáo viên hướng dẫn |
| **Claude (Anthropic)** | Hỗ trợ rà soát độc lập, phản biện pháp lý bản quyền, đối chiếu quy định Thông tư 17/2025/TT-BGDĐT và gợi ý kế hoạch kiểm thử | Tài liệu review & sổ cái kiểm tra chất lượng trong `docs/review-va-phan-bien/` |
| **Nano Banana (Image Generator trong Antigravity)** | Tạo ảnh ý tưởng sa bàn gỗ 3D và ảnh mẫu texture địa hình thử nghiệm cho nghiên cứu quy trình Blender | Chỉ dùng làm **ảnh tham chiếu ý tưởng** nội bộ tại `art/references/nano_banana_diorama/`, **không** đưa làm tài sản thương mại khi chưa có quyền sử dụng rõ ràng |
| **rembg (`bria-rmbg-2.0`) & Thử nghiệm Hunyuan3D-2** | Tách nền ảnh tham chiếu Wikimedia (`art/references/landmarks/`) và kiểm thử API miễn phí Image-to-3D trên Hugging Face Spaces | Chỉ dùng nội bộ để chuẩn bị ảnh tham chiếu; `Hunyuan3D-2` từ chối gọi ẩn danh nên **8 mô hình Đợt 1 đều dựng trực tiếp 100% bằng Blender 5.1.2** |

---

## 2. Phân Định Hạng Mục Thực Hiện

### A. Phần do AI hỗ trợ xây dựng (dưới sự thiết kế kiến trúc & nghiệm thu của Giáo viên hướng dẫn)
1. **Lõi logic trò chơi & đồng bộ nhiều người chơi:** `GraphBoardCore.mjs`, `GraphGameEngineCore.mjs`, `LocalClientCore.mjs`, `RoomManager.mjs`, `SocketServer.mjs`, `OnlineRoomService.mjs`, `OnlineRoomStore.mjs`.
2. **Giao diện Web 3D & công cụ kiểm toán:** `public/app/scene3d.js`, `public/app/main.js`, `public/app/animPresets.js`, `scripts/audit_glb.mjs`, `scripts/audit_licenses.mjs`, `scripts/simulate_economy.mjs`, `tests/*.test.mjs`.
3. **Pipeline xử lý dữ liệu & Blender:** `scripts/blender/*.py`, `tools/generate_vietnam_relief_map.py`, `tools/generate_money_cards.py`, `tools/generate_special_postcards.py`, `tools/build_gh_pages.mjs`.
4. **Mẫu ý tưởng sa bàn & nghiên cứu quy trình địa hình:** 4 ảnh tham chiếu `art/references/nano_banana_diorama/*.png` và tài liệu [`docs/07-nghien-cuu-nano-banana-sa-ban-va-dia-hinh-blender.md`](../07-nghien-cuu-nano-banana-sa-ban-va-dia-hinh-blender.md).

### B. Phần do Nhóm Học Sinh & Giáo Viên Hướng Dẫn trực tiếp thực hiện *(Học sinh điền và ký xác nhận trước khi nộp hồ sơ)*

| STT | Hạng mục công việc | Người thực hiện chính | Minh chứng lưu kèm (ngoài repo) | Trạng thái |
|---|---|---|---|---|
| 1 | Xác định ý tưởng, đối tượng hưởng lợi, mô hình kinh doanh, cấu trúc chi phí – doanh thu | *(Học sinh tự điền tên)* | Bản thuyết minh dự án, bảng tính tài chính | ⏳ Học sinh điền |
| 2 | Đối chiếu nội dung 34 tỉnh thành với SGK Lịch sử – Địa lí theo Thông tư 17/2025/TT-BGDĐT (ghi rõ tên SGK, lớp, số trang) | *(Học sinh + GV Sử–Địa duyệt)* | Bảng đối chiếu `data/learning_objectives.json` + phiếu duyệt của GV chuyên môn | ⏳ Học sinh điền |
| 3 | Phân loại nguồn ảnh Canva (`DAHd9EkS1Ck`), thay thế ảnh ngoài/chưa rõ nguồn bằng ảnh tự chụp / tranh tự vẽ / ảnh CC0/CC BY; gửi thư xin phép nguồn ranh giới 34 tỉnh (hoặc chuyển sang OpenStreetMap ODbL) | *(Học sinh tự điền tên)* | Email xin phép, ảnh gốc tự chụp, `data/asset_licenses.json` đạt 0 mục `commercialOk: false` | ⏳ Học sinh điền |
| 4 | Thiết kế nhận diện thương hiệu, logo **Việt Nam Du Ký AR**, bố cục bản in A1/A3 | *(Học sinh tự điền tên)* | File thiết kế gốc logo & bản in thử A3 | ⏳ Học sinh điền |
| 5 | Tổ chức chơi thử 2–3 lớp học, thu bài kiểm tra trước/sau 10 câu (ẩn danh) và đo kiểm 7 tiêu chí AR trên thiết bị thật | *(Học sinh tự điền tên)* | `docs/khoi-nghiep/do-kiem-ar.csv`, phiếu khảo sát ẩn danh, ảnh/video thử nghiệm | ⏳ Học sinh điền |
| 6 | Quay dựng video giới thiệu sản phẩm ≤ 3 phút (dùng nhạc miễn phí bản quyền / tự làm) và thuyết trình | *(Học sinh tự điền tên)* | File video thuyết trình & danh sách nhạc sử dụng | ⏳ Học sinh điền |

---

## 3. Cam Kết Kiểm Chứng Con Người

- Mọi thông tin lịch sử, địa lí và chủ quyền biển đảo (**Q.đ. Hoàng Sa (Việt Nam)**, **Q.đ. Trường Sa (Việt Nam)**) hiển thị trong sản phẩm đều được nhóm tác giả và giáo viên kiểm tra đối chiếu trước khi sử dụng trong giảng dạy và dự thi.
- Không đưa thông tin cá nhân của học sinh (số điện thoại, CCCD, chữ ký, tài khoản ngân hàng, bài làm có tên thật) vào kho mã nguồn công khai.
