# 06 — Dự Án Khởi Nghiệp "Việt Nam Du Ký AR" (Bàn Cờ In + AR Trên Điện Thoại)

> **Tên chốt (Thầy Linh, 17/12/2026):** **Việt Nam Du Ký AR** — *"Việt Nam Du Ký AR – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam"*. Khẩu hiệu gợi ý: "Mỗi ô một trang sử, mỗi tỉnh một trang địa". Thay tên cũ "Một vòng Việt Nam" (tên tệp này giữ nguyên để không vỡ liên kết).

> **Trạng thái:** Thầy Vũ Hoàng Linh chốt ngày **17/12/2026** — mở giai đoạn riêng **`KN-AR`** (Khởi nghiệp – AR).
> **Mục tiêu:** Dự thi *"Học sinh, sinh viên với ý tưởng khởi nghiệp" lần thứ IX* (SV_STARTUP-IX), lĩnh vực **Giáo dục, văn hóa, du lịch, tài chính và dịch vụ**. Hạn nộp hồ sơ cấp cơ sở lên cổng Đề án 1665: **trước 17:00 ngày 20/02/2027**.
> **Việc cần làm ngay:** các mục `RV-020` → `RV-028` trong `docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md`.

---

## 1. Tách Dự Án — Nguyên Tắc Chung

1. **Tên công khai duy nhất:** **"Việt Nam Du Ký"** (bản AR: **"Việt Nam Du Ký AR"**), Thầy chốt 17/12/2026, thay "Một vòng Việt Nam" (trùng tên ca khúc nổi tiếng của nhạc sĩ Đông Thiên Đức). Mọi chuỗi thương hiệu đọc từ `data/brand.json` (`RV-029`). Không dùng chữ "Monopoly", "Cờ tỷ phú" ở bất kỳ chỗ nào người dùng, giám khảo hoặc khách hàng nhìn thấy (giao diện, tiêu đề trang, manifest, README công khai, bản in, video, hồ sơ dự thi).
2. **Dùng chung lõi:** AR là một **chế độ hiển thị mới** của client hiện có, dùng lại nguyên `GraphGameEngineCore`, máy chủ authoritative, mã phòng 4 ký tự và dữ liệu `data/*.json`. **Không** viết lại luật chơi, **không** tạo engine thứ hai.
3. **Không phần cứng ở MVP:** không NFC, không ESP32, không bàn gỗ cơ khí pop-up. Các hướng này để sau 20/02/2027 (mục 8).
4. **Tài liệu khởi nghiệp** đặt tại `docs/khoi-nghiep/`. **Tuyệt đối không đưa dữ liệu cá nhân** (số điện thoại, CCCD, tài khoản ngân hàng của học sinh, bản đăng ký có chữ ký) vào repo, vì repo có bản công khai trên GitHub. Hồ sơ cá nhân lưu ở thư mục ngoài repo.
5. Các quyết định kiến trúc trong `CLAUDE.md` mục 1 (web-only, server authoritative, quy chuẩn 3D) **giữ nguyên**.

---

## 2. Sản Phẩm MVP (Kịp 20/02/2027)

| Thành phần | Mô tả |
|---|---|
| **Bàn cờ in** | Khổ **A1**, in giấy mờ (không cán bóng) dán lên tấm gỗ/formex. Có **1 mốc neo trung tâm** (≥ 15 × 15 cm) và **4 mốc phụ ở 4 góc**. Mỗi ô in hình minh hoạ tỉnh/ô chức năng (trang trí, không bắt buộc nhận diện). Bản thử nghiệm khổ **A3**. |
| **Chế độ AR (web)** | Mở bằng trình duyệt điện thoại (HTTPS), bật camera, quét bàn in → toàn bộ bàn 3D (56 ô, mô hình địa danh, quân cờ ảo, Trống Đồng) hiện khớp lên bàn thật. Chạm ô trên màn hình → Inspector tỉnh như bản hiện tại. |
| **Nhiều người chơi** | Mỗi người/nhóm một điện thoại, vào cùng mã phòng; ai cũng thấy cùng trạng thái ván, mỗi người nhìn từ góc ngồi của mình. |
| **Dự phòng** | Mất dấu bàn cờ > 1 giây hoặc máy không bật được camera → tự chuyển về **bàn 3D thường** (chế độ hiện có), ván không gián đoạn. |

---

## 3. Kiến Trúc Kỹ Thuật Chế Độ AR

### 3.1. Nguồn dữ liệu duy nhất cho bàn in ↔ bàn 3D
- Tạo **`data/ar_board_spec.json`** (tuân thủ Gate Pure Data-Driven):
  - Kích thước bàn in (mm), khổ giấy, DPI.
  - Vị trí, kích thước, ID của **mốc trung tâm** và **4 mốc góc** (mm, gốc toạ độ = tâm bàn in).
  - Phép biến đổi **toạ độ in (mm) ↔ toạ độ 3D (đơn vị scene)**: tỉ lệ, gốc, trục.
  - Toạ độ tâm 56 ô trên bản in, **suy ra từ `board_graph.json` + `layoutSpec`**, không nhập tay.
- Có unit test: mọi ô trong `board_graph.json` có toạ độ in; khoảng cách mép–mép giữa các ô in ≥ 2 mm; mốc không đè lên ô.

### 3.2. Theo dõi vị trí (tracking)
- **Mốc trung tâm là mốc neo chính**; 4 mốc góc dùng khi đưa máy sát một cạnh (trung tâm ra khỏi khung hình). Khi thấy nhiều mốc: lấy mốc có độ tin cậy cao nhất, hoặc trung bình có trọng số.
- **Lọc rung pose** bằng bộ lọc **1 Euro** (vị trí + quaternion). Ngưỡng mất dấu: > 1 s không thấy mốc nào → chuyển `ViewMode.BOARD_3D`.
- **Thư viện:** làm **spike tuần 1** so sánh 2 phương án rồi mới chọn (thầy duyệt kết quả):
  1. **MindAR.js** (nhận diện ảnh, tích hợp Three.js).
  2. **Mã ArUco** ở 4 góc + mốc trung tâm (js-aruco2 hoặc OpenCV.js).
  - Tiêu chí chọn: tỉ lệ nhận mốc, thời gian nhận lần đầu, độ rung, FPS, dung lượng tải, giấy phép mã nguồn mở cho phép dùng thương mại, còn được bảo trì.
  - Thư viện được chọn **vendor cục bộ** (giống `public/vendor/three/`), không tải từ CDN lúc chạy.
- **Không dùng WebXR `immersive-ar` làm đường chính** vì iOS Safari không hỗ trợ; nếu muốn, chỉ bật thêm trên Android Chrome như tuỳ chọn nâng cao, sau MVP.

### 3.3. Hiển thị & tương tác
- Thêm `ViewMode`: `BOARD_3D` (hiện có) | `AR`. Nút chuyển chế độ trên HUD (≥ 48 px).
- Trong AR: nền là video camera; scene bàn cờ gắn vào anchor; **tắt hậu kỳ nặng** (bloom, SSAO) và nền trời/địa hình bao quanh ở mức Tự động; giữ mô hình LOD theo quy chuẩn hiện hành.
- **Raycast chạm ô** → mở Inspector tỉnh, nút Mua/Nâng cấp như hiện tại. HUD HTML phủ lên trên camera, giữ nguyên `PresentationDirector`.
- Quân cờ và Trống Đồng là **vật thể ảo**; không có quân cờ vật lý trong MVP (tránh lệch trạng thái).

### 3.4. Mạng, HTTPS, quyền riêng tư
- Camera chỉ mở trên **HTTPS** (hoặc `localhost`). Bản AR chạy trên bản Vercel; đổi tên miền theo tên mới (ví dụ `vietnamduky.vercel.app` nếu còn trống), tên miền cũ `motvongvietnam.vercel.app` chuyển hướng sang tên mới. Bản LAN `http://192.168.x.x` chỉ dùng cho chế độ 3D thường.
- **Xử lý hình ảnh camera 100 % trên máy**, không gửi, không lưu, không ghi hình. Hiển thị dòng giải thích trước khi trình duyệt hỏi quyền camera.

### 3.5. Hiệu năng mục tiêu
- ≥ **30 FPS** liên tục 5 phút trên **2 máy chuẩn**: 1 iPhone và 1 Android tầm trung (thầy chọn máy cụ thể và ghi vào `TIEN_TRINH.md`).
- Tải lần đầu chế độ AR (thư viện + mốc) ≤ **3 MB** thêm so với bản hiện tại.

---

## 4. Xuất File In Bàn Cờ

- Script **`tools/export_print_board.mjs`**: đọc `board_graph.json` + `ar_board_spec.json` + ảnh minh hoạ đã có giấy phép → xuất **PDF và PNG** khổ A1 và A3, **300 dpi**, có lề chừa, vạch cắt.
- Mốc phải có **vùng trắng viền** (quiet zone) theo yêu cầu của thư viện được chọn; hoạ tiết mốc nhiều chi tiết, không lặp, độ tương phản cao.
- **Bản in bắt buộc thể hiện quần đảo Hoàng Sa và Trường Sa** (có nhãn), giống bàn 3D (`RV-024`).

---

## 5. Tiêu Chí Nghiệm Thu Giai Đoạn `KN-AR` (Đo Bằng Số)

| # | Tiêu chí | Ngưỡng đạt |
|---|---|---|
| 1 | Tỉ lệ nhận bàn cờ trong ≤ 2 s, 20 lần thử × 3 mức sáng (tối / đèn lớp học / gần cửa sổ) | ≥ 90 % mỗi mức |
| 2 | Sai lệch vị trí ô AR so với ô in, máy cách bàn 40–60 cm | ≤ 10 mm |
| 3 | FPS trên 2 máy chuẩn, 5 phút liên tục | ≥ 30 |
| 4 | Mất dấu / xoay máy / chuyển tab / khoá màn hình rồi mở lại | 0 crash, tự chuyển 3D thường và quay lại AR |
| 5 | 4 điện thoại cùng phòng chơi 1 ván đầy đủ | Trạng thái đồng bộ, 0 lỗi console |
| 6 | `npm test` (kể cả test mới cho `ar_board_spec.json`) | 100 % PASS |
| 7 | Rà chuỗi hiển thị (`RV-020`) và giấy phép tài nguyên (`RV-023`) | 0 vi phạm |

---

## 6. Lộ Trình 9 Tuần (17/12/2026 → 20/02/2027)

| Tuần | Mốc | Việc chính |
|---|---|---|
| 1 (đến 24/12) | **KN-AR-0** | Làm `RV-020` → `RV-024` (thương hiệu, thẻ, ô Côn Đảo, giấy phép, Hoàng Sa – Trường Sa). Spike MindAR vs ArUco, báo cáo số đo cho thầy chọn. |
| 2–3 | **KN-AR-1** | `ar_board_spec.json` + `export_print_board.mjs`; in thử A3; AR hiện bàn 3D khớp bàn in. |
| 4–5 | **KN-AR-2** | Tương tác đầy đủ trong AR (chạm ô, Inspector, quân cờ ảo, Trống Đồng), dự phòng 3D thường, lọc rung. |
| 6 | **KN-AR-3** | In A1, đo đủ 7 tiêu chí mục 5, sửa lỗi hiệu năng. |
| 7 | **KN-AR-4** | Học sinh tổ chức chơi thử 2–3 lớp, thu phiếu khảo sát (minh chứng hồ sơ). |
| 8–9 | **KN-AR-5** | Hỗ trợ quay video giới thiệu ≤ 3 phút, số liệu cho bản thuyết minh. Đóng băng tính năng từ 10/02/2027. |

Mỗi mốc kết thúc theo Gate 5 (cập nhật `TIEN_TRINH.md`, báo cáo `docs/bao-cao/`, `python tools/sync_vault.py`).

---

## 7. Phân Vai Cho Hồ Sơ Dự Thi

- **Học sinh (tác giả dự án):** thiết kế hoạ tiết bàn in và minh hoạ ô; kiểm chứng nội dung 34 tỉnh và thẻ văn hoá; tổ chức chơi thử, khảo sát giáo viên và học sinh; mô hình kinh doanh, bảng chi phí; thuyết trình và video.
- **Thầy (người hướng dẫn) và các Agent AI:** lõi kỹ thuật, AR, quy trình in.
- **Khai báo AI bắt buộc:** ghi rõ phần nào do AI hỗ trợ trong [`docs/khoi-nghiep/khai-bao-ai.md`](khoi-nghiep/khai-bao-ai.md) (`RV-027`).

---

## 8. Ngoài Phạm Vi MVP (Ghi Nhận Cho Sau 20/02/2027)

- Bàn gỗ khắc laser + mô hình pop-up cơ khí lắp ráp (bộ mở rộng theo vùng).
- Bàn cờ thông minh: ESP32 + cảm biến Hall + LED/servo, NFC.
- Chế độ lớp học: giáo viên mở phòng, câu hỏi theo chương trình Lịch sử – Địa lí, báo cáo (`RV-028`).
- Bán vật phẩm trong game cho người chơi lẻ: **chỉ sau khi có doanh nghiệp và giấy phép trò chơi G1** theo Nghị định 147/2024/NĐ-CP.

---

## 9. Bổ Sung 2026-12-17 — Tên, AR Bàn In, Mục Tiêu Sử – Địa, Bản Quyền

> Bản đầy đủ có bảng, nguồn và bằng chứng: [`review-va-phan-bien/2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md`](review-va-phan-bien/2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md). Việc cho Neon: `RV-029` → `RV-032`.

### 9.1. Tên thương hiệu — ĐÃ CHỐT "Việt Nam Du Ký AR" (17/12/2026)
- Mẫu tên đầy đủ trong hồ sơ: **"[Tên thương hiệu] – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam"**.
- Thầy chốt **Việt Nam Du Ký AR** ("du ký" = ghi chép hành trình: vừa đi qua 34 tỉnh vừa học Sử – Địa). Các phương án đã cân nhắc: Non Sông AR, Bản Đồ Sống AR, Hộ Chiếu Di Sản, S-Quest Việt Nam.
- Đăng ký nhãn hiệu cần kèm logo riêng vì "du ký" là cụm từ chung; tra trùng trên cổng của Cục Sở hữu trí tuệ trước khi nộp.
- Mọi chuỗi thương hiệu gom vào `data/brand.json` (`RV-029`); sau khi chốt: tra trùng nhãn hiệu (nhóm 9, 28, 41), đổi tên miền Vercel, logo, bản đăng ký.

### 9.2. AR trên bàn in — bổ sung cho mục 3–5 (`RV-031`)
- Bàn vuông 594 × 594 mm (A1) / 297 × 297 mm (A3); dải thừa có QR, **thước 100 mm**, mã phiên bản bản in; hệ số `printScaleCorrection`.
- **Mốc trung tâm bất đối xứng**, không dùng hoạ tiết Trống Đồng (đối xứng xoay); 4 mốc góc khác nhau.
- Tệp mốc sinh cùng bản in, khớp mã phiên bản.
- QR quét bằng **Zalo/Messenger** có thể mở trình duyệt trong ứng dụng không cấp camera → nhận diện và hướng dẫn mở Safari/Chrome; spike phải đo trường hợp này.
- MindAR 1.2.5 (MIT) không cập nhật từ 06/2024 → tính điểm bảo trì, khoá phiên bản, có phương án ArUco.
- Số đo 7 tiêu chí ghi vào `docs/khoi-nghiep/do-kiem-ar.csv` (học sinh đo).

### 9.3. Mục tiêu học Lịch sử – Địa lí (`RV-032`)
- Căn cứ: 34 tỉnh, thành từ 01/7/2025; **Thông tư 17/2025/TT-BGDĐT** (12/9/2025) sửa chương trình LS&ĐL tiểu học, THCS, Lịch sử 10, Địa lí; SGK liên quan biên soạn lại theo kế hoạch áp dụng từ năm học 2026–2027 → nhu cầu giáo cụ bản đồ mới (giá trị cốt lõi của sản phẩm).
- Gắn với: lớp 4 (địa phương em, các vùng tên mới), lớp 5 (lãnh thổ, biển đảo, Văn Lang – Âu Lạc, Phù Nam, Champa), lớp 6 (lịch sử cổ đại), lớp 8 (lãnh thổ và các tỉnh, thành phố, tự nhiên), lớp 9 (vùng kinh tế), chủ đề chung THCS (hai châu thổ, đô thị, chủ quyền Biển Đông), Lịch sử 10–11, Địa lí 12, giáo dục địa phương. **Học sinh đối chiếu với SGK đang dùng, ghi số trang.**
- Trong game: `learning_objectives.json`, tab "Học" ở Inspector tỉnh (sáp nhập từ tỉnh nào, vùng, di tích, đặc điểm địa lí), câu hỏi trên thẻ, "hộ chiếu vùng", thẻ chủ quyền Hoàng Sa – Trường Sa.
- Minh chứng: kiểm tra trước/sau 10 câu, 2–3 lớp, khảo sát ẩn danh.

### 9.4. Bản quyền, thương hiệu — phát hiện thêm (`RV-029`, `RV-030`)
- Tiền giấy in "MONOPOLY VIỆT" và "VNĐ"; "Cờ Tỷ Phú" ở manifest và biểu tượng giữa bàn; "ROKR" trong `landmarks_lore.json`; thẻ phạt còn sót ngoài `RV-022`.
- **Ranh giới 34 tỉnh lấy từ repo GitHub không có giấy phép** → xin phép tác giả hoặc thay nguồn có giấy phép (ví dụ OpenStreetMap).
- Font Windows nướng vào texture/bản in → Be Vietnam Pro (OFL).
- Ảnh Canva: được in trên sản phẩm bán nếu là thiết kế gốc, không in nguyên trạng; ảnh AI của Canva không thuộc giấy phép nội dung Canva → ghi nguồn từng ảnh (`RV-023`).
- Video dự thi không dùng bài "Một vòng Việt Nam" hay nhạc thương mại chưa xin phép.
- Repo công khai chứa ảnh Canva → cân nhắc chuyển riêng tư.
- Thoả thuận sở hữu trí tuệ trong nhóm (lưu ngoài repo).
