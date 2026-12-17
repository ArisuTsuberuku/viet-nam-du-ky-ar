# Báo Cáo Dự Án "Việt Nam Du Ký AR" — Chốt Tên, Hiện Trạng Và Định Hướng AR Song Song Bản Web Độc Lập

> **Ngày:** 2026-12-17 · **Soạn:** Claude (Cowork) theo yêu cầu Thầy Vũ Hoàng Linh
> **Tên chốt:** **Việt Nam Du Ký AR** — *"Việt Nam Du Ký AR – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam"*. Khẩu hiệu gợi ý: **"Mỗi ô một trang sử, mỗi tỉnh một trang địa"**.
> **Tài liệu liên quan:** đặc tả [`docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md`](../06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md) · review [`2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md`](../review-va-phan-bien/2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md) · sổ cái [`BAO-CAO-TONG-HOP-DE-NEON-SUA.md`](../review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md) (`RV-020` → `RV-032`) · prompt giao việc [`PROMPT-NEON-phien-tiep-theo.md`](PROMPT-NEON-phien-tiep-theo.md)

---

## 1. Những Gì Đã Chốt Ngày 17/12/2026

| Hạng mục | Quyết định |
|---|---|
| Tên thương hiệu | **Việt Nam Du Ký** (bản web) / **Việt Nam Du Ký AR** (bản có bàn in). Thay "Một vòng Việt Nam" vì trùng tên ca khúc nổi tiếng của nhạc sĩ Đông Thiên Đức. |
| Cuộc thi | "Học sinh, sinh viên với ý tưởng khởi nghiệp" lần thứ IX, lĩnh vực Giáo dục, văn hóa, du lịch, tài chính và dịch vụ; hạn nộp cấp cơ sở trước 17:00 ngày 20/02/2027. |
| Sản phẩm MVP | Bàn cờ in A1/A3 + điện thoại quét thấy sa bàn 3D; nhiều người chơi cùng phòng; dự phòng về bàn 3D thường. Không phần cứng. |
| Giá trị cốt lõi | Học Lịch sử, Địa lí theo **bản đồ 34 tỉnh thành** (từ 01/7/2025) và chương trình đã sửa bởi **Thông tư 17/2025/TT-BGDĐT**. |
| Bản đăng ký | Đã đổi tên dự án trong bản đăng ký; tệp đổi tên thành `Mau_dang_ky_Viet_Nam_Du_Ky_AR.docx`, chuyển vào thư mục hồ sơ riêng `05_Du_An_Code_&_EdTech\Dự án HS Startup Viet_Nam_Du_Ky_AR\Ho_so_dang_ky\` (ngoài repo, không đồng bộ Obsidian/GitHub). |
| Đổi tên thư mục, repo, tên miền | Chỉ đổi tên công khai (repo GitHub, Pages, Vercel), giữ tên thư mục nội bộ — kế hoạch [`ke-hoach-doi-ten-thu-muc-repo-ten-mien.md`](ke-hoach-doi-ten-thu-muc-repo-ten-mien.md) (`RV-033`), làm sau phiên sửa của Neon. |

## 2. Hiện Trạng Ngắn Gọn

- **Đã có:** game web 3D chạy được trên trình duyệt (bàn 56 ô, sa bàn 34 tỉnh, Trống Đồng thay xúc xắc, nhiều người chơi qua mã phòng, máy chủ quyết định trạng thái), bộ thẻ, bản Vercel.
- **Chưa có:** chế độ AR, bản in, lớp nội dung học tập, hồ sơ giấy phép tài nguyên.
- **Đang chặn hồ sơ (P0):** tên và dấu hiệu Monopoly còn trong giao diện, tiền giấy, thẻ; dữ liệu ranh giới 34 tỉnh chưa có giấy phép; ảnh chưa ghi nguồn; Hoàng Sa, Trường Sa chưa có kiểm tra tự động. Toàn bộ đã ghi trong sổ cái và được gom vào **một phiên làm việc của Neon** (mục 6).

---

## 3. Định Hướng Tương Lai: AR Chạy Song Song Với Bản Web Độc Lập

### 3.1. Ý tưởng
Một sản phẩm, **hai cách chơi chạy song song**, dùng chung luật chơi, dữ liệu và máy chủ:

| | **Việt Nam Du Ký (Web)** | **Việt Nam Du Ký AR** |
|---|---|---|
| Cần gì | Chỉ trình duyệt (máy tính, điện thoại, TV/máy chiếu lớp học) | Bàn cờ in + điện thoại có camera |
| Vai trò thị trường | **Cửa vào miễn phí**: ai cũng thử được, giáo viên chiếu lên lớp, lan truyền nhanh | **Sản phẩm bán được**: bộ bàn in/hộp quà, trải nghiệm "sa bàn hiện hình" quanh bàn |
| Người dùng chính | Học sinh tự học ở nhà, lớp học có máy chiếu, người chơi từ xa | Nhóm bạn, gia đình, câu lạc bộ, giờ hoạt động trải nghiệm, khách du lịch |
| Khi lỗi | — | Mất dấu > 1 s → tự về chế độ Web, ván không gián đoạn |

**Phòng chơi hỗn hợp:** cùng một mã phòng, người ngồi quanh bàn in chơi bằng AR, bạn ở xa chơi bằng Web. Máy chủ chỉ thấy "người chơi", không phân biệt cách hiển thị. Đây là điểm khác biệt khi thuyết trình: *mua một bàn in, cả lớp hoặc cả gia đình ở xa vẫn chơi chung được*.

### 3.2. Nguyên tắc kiến trúc
```
                ┌──────────────────────────────────────────┐
                │  Máy chủ authoritative (mã phòng 4 ký tự) │
                │  GraphGameEngineCore + data/*.json        │
                └───────────────┬──────────────────────────┘
                                │  cùng giao thức trạng thái
          ┌─────────────────────┴─────────────────────┐
          │                                           │
┌─────────▼──────────┐                     ┌──────────▼──────────┐
│ Lối vào Web  "/"   │                     │ Lối vào AR  "/ar"   │
│ ViewMode.BOARD_3D  │◄── tự chuyển khi ───┤ ViewMode.AR         │
│ không tải thư viện │    mất dấu / không   │ tải lười thư viện AR│
│ AR                 │    có camera         │ + tệp mốc bản in    │
└────────────────────┘                     └─────────────────────┘
          ▲                                           ▲
          └──────── HUD, Inspector, PresentationDirector dùng chung ─┘
```
1. **Một lõi duy nhất:** không có engine thứ hai, không nhánh mã riêng cho AR. Khác biệt chỉ nằm ở lớp hiển thị (`ViewMode`).
2. **Hai lối vào độc lập:** `/` (Web) không bao giờ tải thư viện AR, giữ nhẹ và nhanh; `/ar` (QR trên bàn in mở thẳng vào đây) tải lười thư viện AR và tệp mốc. Cả hai nhận `?room=XXXX` để vào thẳng phòng.
3. **Thương hiệu một chỗ:** mọi tên, khẩu hiệu, đơn vị tiền đọc từ `data/brand.json`.
4. **Bản in sinh từ dữ liệu:** `ar_board_spec.json` + `export_print_board.mjs` sinh bản in, tệp mốc và mã phiên bản cùng lúc.
5. **Kiểm thử ngang nhau (parity):** mỗi tính năng gameplay mới phải chạy được ở cả hai chế độ; thêm test tự động "cùng chuỗi sự kiện → cùng trạng thái" cho hai lối vào.
6. **Ngân sách tải:** Web giữ như hiện tại; AR cộng thêm tối đa 3 MB (docs/06 mục 3.5).
7. **Quyền riêng tư:** khung hình camera xử lý 100 % trên máy, không gửi, không lưu.

### 3.3. Lộ trình sau MVP

| Giai đoạn | Thời gian | Mục tiêu | Việc chính |
|---|---|---|---|
| **1. MVP dự thi** | 17/12/2026 → 20/02/2027 | Hồ sơ cấp cơ sở | `RV-020` → `RV-032` (trừ `RV-028`); AR + bản in A1/A3; đo 7 tiêu chí; chơi thử 2–3 lớp, kiểm tra trước/sau |
| **2. Lớp học** | 03 → 05/2027 | Giáo viên dùng được | Chế độ lớp học (`RV-028`), chế độ trình chiếu, phòng hỗn hợp Web + AR, gói nội dung giáo dục địa phương mẫu cho 1 tỉnh, thử nghiệm 3–5 trường |
| **3. Sản phẩm bán** | 06 → 12/2027 | Có doanh thu đầu tiên | Bộ hộp (bàn in + thẻ + hướng dẫn), bản cài như ứng dụng (PWA) chạy ngoại tuyến, đăng ký nhãn hiệu nhóm 9, 28, 41, lập hộ kinh doanh/doanh nghiệp; tuỳ chọn WebXR trên Android |
| **4. Mở rộng** | 2028 | Đa dạng hoá | Bàn gỗ khắc laser, mô hình lắp ráp theo vùng; bàn thông minh (ESP32, NFC); hợp tác bảo tàng, khu di tích, sở du lịch; chủ đề "Du ký" mới (ví dụ các triều đại, di sản thế giới tại Việt Nam) |

### 3.4. Mô hình doanh thu gợi ý (để học sinh phát triển)
- **B2C:** bản Web miễn phí giới hạn; bán bộ bàn in/hộp quà (thêm mở khoá nội dung).
- **B2B trường học:** bản quyền theo năm học kèm chế độ lớp học và báo cáo.
- **B2G:** gói nội dung giáo dục địa phương theo tỉnh cho Sở/Phòng Giáo dục.
- **Du lịch, văn hoá:** phiên bản quà lưu niệm theo vùng, hợp tác điểm di tích.
- Bán vật phẩm trong game cho người chơi lẻ chỉ khi đã có doanh nghiệp và giấy phép trò chơi G1 (Nghị định 147/2024/NĐ-CP).

### 3.5. Rủi ro và cách giảm
| Rủi ro | Giảm thiểu |
|---|---|
| Thư viện AR ngừng bảo trì (MindAR không cập nhật từ 06/2024) | Spike so sánh với ArUco, vendor và khoá phiên bản, lớp tracking tách riêng để thay được |
| Quét QR bằng Zalo không bật được camera | Nhận diện trình duyệt trong ứng dụng, hướng dẫn mở Safari/Chrome; bản Web luôn chạy được |
| Vướng bản quyền (ảnh, ranh giới tỉnh, tên) | Hồ sơ `asset_licenses.json` + script kiểm tra chạy trong `npm test`; màn "Ghi công" |
| Sai nội dung lịch sử, bản đồ | Học sinh ghi nguồn từng câu, giáo viên Sử – Địa duyệt; kiểm tra tự động Hoàng Sa, Trường Sa |
| Hai chế độ lệch nhau theo thời gian | Một lõi, test parity bắt buộc |

---

## 4. Phân Công

- **Neon (Antigravity):** toàn bộ sửa code, dữ liệu, tài nguyên theo sổ cái; phiên tiếp theo dùng prompt ở mục 6.
- **Học sinh:** viết nội dung Sử – Địa 34 tỉnh và đối chiếu SGK; ghi nguồn ảnh Canva; viết thư xin phép dữ liệu ranh giới; thiết kế logo "Việt Nam Du Ký"; đo kiểm AR; khảo sát, kiểm tra trước/sau; mô hình kinh doanh; video.
- **Thầy:** duyệt kết quả spike AR, nội dung học tập, chọn máy chuẩn; điền thông tin cá nhân trong bản đăng ký (ngoài repo).
- **Claude:** review sau mỗi phiên của Neon, cập nhật sổ cái.

## 5. Việc Thầy Cần Làm Sớm
1. Tra trùng nhãn hiệu "Việt Nam Du Ký" trên cổng của Cục Sở hữu trí tuệ.
2. Quyết định repo GitHub công khai hay chuyển riêng tư (repo đang chứa ảnh Canva).
3. Chọn 2 máy chuẩn (1 iPhone, 1 Android tầm trung) để đo AR.
4. Gửi prompt mục 6 cho Neon.

## 6. Prompt Cho Neon Phiên Tiếp Theo
Nội dung đầy đủ trong [`PROMPT-NEON-phien-tiep-theo.md`](PROMPT-NEON-phien-tiep-theo.md) — Thầy sao chép nguyên khối và gửi cho Neon.
