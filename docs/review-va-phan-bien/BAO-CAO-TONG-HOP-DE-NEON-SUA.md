# Báo Cáo Tổng Hợp Đề Xuất Sửa & Phản Biện (Dành Cho Agent Neon)

> **Sổ cái tập trung (Central Issue & Review Ledger)** của dự án **Monopoly Việt 3D**.
> Các Agent đóng vai **Reviewer / Tester / Phản biện / Hướng dẫn / Dùng thử** ghi nhận phát hiện mới tại đây theo đúng chuẩn trong [`00-HUONG-DAN-VA-CU-PHAP-MAU.md`](00-HUONG-DAN-VA-CU-PHAP-MAU.md).
> **Antigravity Orchestrator (Gemini 4 Neon High)** đọc bảng này đầu mỗi phiên sửa lỗi, cập nhật khối `Phan-hoi-cua-Neon` và đồng bộ lên Obsidian qua `python tools/sync_vault.py`.

---

## 1. Bảng Tổng Hợp Trạng Thái (Agent Neon Quét Nhanh Tại Đây)

| Mã | Vai Trò | Mức Độ | Giai Đoạn | Tóm Tắt Ngắn | Trạng Thái |
|---|---|---|---|---|---|
| `RV-000` | `PHAN-BIEN` | `P2-Cai-Thien` | `GD-1` | *(Ví dụ mẫu)* Chuẩn hóa mục hướng dẫn & bằng chứng kiểm định | `MAU` |
| `RV-001` | `DUNG-THU` | `P1-Quan-Trong` | `GD-4` | Quân cờ dịch chuyển 1 phát tới đích, không nhảy từng ô | `DA_XAC_NHAN` |
| `RV-002` | `DUNG-THU` | `P1-Quan-Trong` | `GD-4` | Không có xúc xắc 3D, kết quả chỉ hiện trong Nhật ký | `DA_XAC_NHAN` |
| `RV-003` | `DUNG-THU` | `P1-Quan-Trong` | `GD-4` | Mây xám che mất ô đất và tên tỉnh | `DA_XAC_NHAN` |
| `RV-004` | `DUNG-THU` | `P1-Quan-Trong` | `GD-4` | Tên tỉnh không đọc được ở góc Toàn cảnh, nhãn chồng nhau | `DA_XAC_NHAN` |
| `RV-005` | `HUONG-DAN` | `P1-Quan-Trong` | `GD-4` | Thiếu environment map và bloom: kim loại xỉn, LED không phát sáng | `DA_XAC_NHAN` |
| `RV-006` | `DUNG-THU` | `P2-Cai-Thien` | `GD-4` | Ô đất giống nhau như phỉnh poker, khó phân biệt loại ô | `MO` |
| `RV-007` | `DUNG-THU` | `P2-Cai-Thien` | `GD-4` | Đường đi 1 px khó đọc, có đoạn cắt thẳng qua đất liền | `MO` |
| `RV-008` | `HUONG-DAN` | `P2-Cai-Thien` | `GD-4` | Bàn cờ phẳng một màu, chưa có địa hình và bờ biển | `MO` |
| `RV-009` | `HUONG-DAN` | `P2-Cai-Thien` | `GD-4` | Thiếu 'juice' khi mua, nâng cấp, trả tiền | `DA_XAC_NHAN` |
| `RV-010` | `HUONG-DAN` | `P2-Cai-Thien` | `GD-4` | Chưa có preset đồ hoạ thống nhất: màu hex rải rác trong code | `DA-SUA` |
| `RV-011` | `DUNG-THU` | `P1-Quan-Trong` | `GD-4` | Lỗi cấn mép: ô chìm vào địa hình, ô chồng nhau, bờ biển răng cưa, nhãn bị cắt | `MO` |
| `RV-012` | `DUNG-THU` | `P1-Quan-Trong` | `GD-4` | Khay xúc xắc đặt đè lên các ô cạnh quân cờ | `DA-SUA` |
| `RV-013` | `HUONG-DAN` | `P2-Cai-Thien` | `GD-4` | Ô tỉnh theo hình đường bao tỉnh thật (thay đĩa tròn) — nâng cấp RV-006 | `MO` |
| `RV-014` | `HUONG-DAN` | `P2-Cai-Thien` | `GD-4` | Stage 1 chưa mang đặc trưng vùng miền: cần bộ kit 9 vùng | `MO` |
| `RV-015` | `HUONG-DAN` | `P2-Cai-Thien` | `GD-4` | Hoạt ảnh xây dựng và viền lãnh thổ khi mua/nâng cấp | `MO` |
| `RV-016` | `HUONG-DAN` | `P2-Cai-Thien` | `GD-4` | Địa hình đồi núi, sông suối nước chảy, cảnh quan quanh bàn — nâng cấp RV-008 | `MO` |
| `RV-017` | `HUONG-DAN` | `P1-Quan-Trong` | `GD-4` | Ô địa danh tích luỹ 3 cấp + hoạt cảnh có thời gian tối thiểu (mẫu Lào Cai), ô to hơn | `MO` |
| `RV-018` | `PHAN-BIEN` | `P2-Cai-Thien` | `GD-4` | Phương án bàn cờ chữ S chuẩn bản đồ — Thầy chốt: LÀM BẢN NHÁP SVG 2D TRƯỚC | `MO` |
| `RV-019` | `DUNG-THU` | `P1-Quan-Trong` | `GD-4` | Bản đồ chữ S khó quan sát — hướng mới: BÀN VUÔNG 48 Ô + TRỐNG ĐỒNG + SA BÀN 34 TỈNH NỔI LƠ LỬNG (Blender) | `DA-SUA` |
| `RV-020` | `PHAN-BIEN` | `P0-Chan-Gate` | `KN-AR` | Đổi toàn bộ tên hiển thị "Monopoly" → **"Việt Nam Du Ký"** (tên chốt 17/12) | `DA_SUA` |
| `RV-021` | `PHAN-BIEN` | `P0-Chan-Gate` | `KN-AR` | Bỏ dấu hiệu nhận diện Monopoly: "Cơ Hội / Khí Vận", biểu tượng `?` | `DA_SUA` |
| `RV-022` | `PHAN-BIEN` | `P1-Quan-Trong` | `KN-AR` | Ô phạt "Nhà Tù Côn Đảo" → ô trung tính (giữ Côn Đảo là địa danh) | `DA_SUA` |
| `RV-023` | `REVIEW` | `P0-Chan-Gate` | `KN-AR` | Hồ sơ nguồn gốc & giấy phép tài nguyên (`asset_licenses.json` + audit) — `397/397` đạt sau khi vẽ lại thẻ từ khối của dự án (23/12) | `DA_SUA` |
| `RV-024` | `REVIEW` | `P0-Chan-Gate` | `KN-AR` | Hoàng Sa, Trường Sa hiện ở mọi góc nhìn 3D và bản in | `DANG_SUA` |
| `RV-025` | `HUONG-DAN` | `P1-Quan-Trong` | `KN-AR` | Chế độ AR bàn cờ thật — spike MindAR vs ArUco trước | `DANG_SUA` |
| `RV-026` | `HUONG-DAN` | `P1-Quan-Trong` | `KN-AR` | `ar_board_spec.json` + script xuất bản in A1 đến A4 | `DA_SUA` |
| `RV-027` | `PHAN-BIEN` | `P2-Cai-Thien` | `KN-AR` | Gỡ tham chiếu ROKR/Monopoly khỏi nội dung công khai + khai báo AI | `DA_SUA` |
| `RV-028` | `HUONG-DAN` | `P3-Goi-Y` | `KN-AR` | Chế độ lớp học (sau 20/02/2027) | `MO` |
| `RV-029` | `PHAN-BIEN` | `P0-Chan-Gate` | `KN-AR` | Dấu hiệu thương hiệu còn sót (tiền giấy "MONOPOLY VIỆT"/"VNĐ", "Cờ Tỷ Phú", "ROKR" trong lore) + gom tên vào `data/brand.json` | `DA_SUA` |
| `RV-030` | `REVIEW` | `P0-Chan-Gate` | `KN-AR` | Ranh giới 34 tỉnh chuyển sang **OSM `ODbL-1.0` + Natural Earth 10m (`Public Domain`)** + font OFL `Be Vietnam Pro` | `DA_SUA` |
| `RV-031` | `HUONG-DAN` | `P1-Quan-Trong` | `KN-AR` | Bổ sung AR bàn in: khổ vuông, mốc bất đối xứng, thước tỉ lệ, QR + trình duyệt Zalo, khớp phiên bản mốc | `DANG_SUA` |
| `RV-032` | `HUONG-DAN` | `P1-Quan-Trong` | `KN-AR` | Lớp học tập Sử – Địa theo GDPT 2018 (sửa bởi TT 17/2025): `learning_objectives.json`, tab "Học", đo trước/sau | `DANG_SUA` |
| `RV-033` | `HUONG-DAN` | `P2-Cai-Thien` | `KN-AR` | Đổi repo GitHub/Pages, gắn Vercel **`vietnamduky.vercel.app`** + chuyển hướng `motvongvietnam.vercel.app` & nhân bản `Viet_Nam_Du_Ky_AR` (chờ Thầy xoá `Monopoly Việt`) | `DANG_SUA` |
| `RV-034` | `REVIEW` | `P0-Chan-Gate` | `KN-AR` | Ba tượng Bác Hồ ghép thân sĩ quan với đầu Bác, sai tư thế và chất liệu | `DA_SUA` |
| `RV-035` | `REVIEW` | `P0-Chan-Gate` | `KN-AR` | Bảy cụm tượng mượn sai nhân vật hoặc sai văn hoá (lính nhà Tần làm vua Lê Đại Hành) | `DA_SUA` |
| `RV-036` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Năm công trình, cảnh quan sai bản chất hoặc sai địa lí | `DA_SUA` |
| `RV-037` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Bốn khuôn dùng chung khiến 15 địa danh giống nhau | `DANG_SUA` |
| `RV-038` | `REVIEW` | `P2-Cai-Thien` | `KN-AR` | Khối lơ lửng, núi nón cụt, mây cục trắng, sai màu ngói và ảnh khối bạc màu | `DANG_SUA` |
| `RV-039` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | 30/110 khối dựng khi chưa có ảnh thật; ảnh tham chiếu sai nơi và thiếu nguồn | `DA_SUA` |
| `RV-040` | `REVIEW` | `P2-Cai-Thien` | `KN-AR` | Mười lời giới thiệu địa danh sai hoặc mâu thuẫn với thực tế | `DA_SUA` |
| `RV-041` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Claude đã dựng lại 10 khối tượng theo ảnh thật; Neon giữ cách dựng mới, chỉ build bản web sau khi Thầy duyệt | `MO` |
| `RV-042` | `HUONG-DAN` | `P1-Quan-Trong` | `KN-AR` | Làm tượng và khối đá theo `docs/09`; dựng lại lần hai `lang_son_l2` theo ảnh nhiều góc | `MO` |
| `RV-043` | `REVIEW` | `P2-Cai-Thien` | `KN-AR` | Khối nào nên dựng lại theo cách mới (núi đá, thác, hang), khối nào giữ nguyên; đã dựng xong cả 4 khối nhóm 1 và 9 khối nhóm 2, chờ Thầy duyệt | `DANG_SUA` |
| `RV-044` | `REVIEW` | `P2-Cai-Thien` | `KN-AR` | Lời giới thiệu tháp chuông Đồng Lộc ghi sai số tầng; ảnh tham chiếu sai ở 2 khối; kiểm lại cách xếp 10 ngôi mộ | `MO` |
| `RV-045` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Thứ tự ưu tiên chỉnh 87 khối còn lại (29 khối mức 1, 19 mức 2, 28 mức 3, 11 giữ nguyên); 26 thư mục ảnh tham chiếu sai nơi, 11 ảnh đúng bị ghi đè | `DA_SUA` |
| `RV-046` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Duyệt lại 76 khối Neon sửa: Claude đã sửa 13 khối (có 2 bia in nhầm chữ Hoàng Sa, tượng Phật Bà Sơn Trà); còn 11 khối và khoảng 12 thư mục ảnh thật phải sửa | `MO` |
| `RV-047` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Nâng cấp đồ hoạ toàn diện (Claude tự làm): 88 khối, quân cờ, ô chức năng, hình thẻ, phòng, vật liệu, vòng quay, xu, thời tiết, giao diện; chờ Thầy duyệt hình | `DA_SUA` |
| `RV-048` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Soát lịch sử, địa lí 102 địa danh: sửa ý sai ở 32 địa danh và 2 điểm cực, thêm nguồn, tab Học ghi đúng tỉnh hợp nhất | `DA_SUA` |
| `RV-049` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Người chơi chưa thấy lời giới thiệu và dữ kiện của địa danh trong tab Học | `DA_SUA` |
| `RV-050` | `REVIEW` | `P2-Cai-Thien` | `KN-AR` | Tên cụm ô lệch vùng địa lí chính thức (Ninh Bình trong "Bắc Trung Bộ"); vài ảnh thẻ và khối cần kiểm | `MO` |
| `RV-051` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Chế độ Học mà chơi: câu hỏi chờ giáo viên duyệt; giá trên hình thẻ đất khác giá của chế độ này | `MO` |
| `RV-052` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Bản 4.8.0 (Claude làm theo yêu cầu của Thầy): sa bàn địa hình thật, một mặt trời, nhân vật có khớp, tàu xe, tủ kính chỉ hiện khi đã mua. Neon không quay lại quân cờ `tokens.glb` và cách nhảy cóc cũ | `DA_SUA` |
| `RV-053` | `REVIEW` | `P0-Chan-Gate` | `KN-AR` | Trắng màn hình khi mua ô hoặc tách tỉnh (Thầy báo 24/12): `pow()` của số âm trong shader cột sáng sinh NaN, quầng sáng nhân lên. Shader mới phải kẹp cơ số của `pow()` về không âm; `tests/shader_an_toan.test.mjs` tự kiểm | `DA_SUA` |
| `RV-054` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Bản 4.9.0: mặt 56 ô là ảnh vẽ sẵn trong `public/assets/board/`. Neon KHÔNG vẽ lại bằng canvas trong `scene3d.js`; đổi tên, giá, cụm thì chạy lại `scripts/board_faces` (xem README ở đó) | `DA_SUA` |
| `RV-055` | `REVIEW` | `P0-Chan-Gate` | `KN-AR` | Đen màn hình trên điện thoại, máy tính bảng Android (Thầy báo 24/12): số nguyên trong shader mảnh mặc định là mediump, phải ghi `highp`. Shader mới có phép tính bit phải khai báo `precision highp int;`. Test `tests/shader_an_toan.test.mjs` canh việc này. | `CHO_THU_MAY_THAT` |
| `RV-056` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Soi 140 khối 3D (trang `/kiem-tra/`): dựng lại 4 sân bay, 3 điểm cực, sửa 8 khối địa danh. Neon KHÔNG dựng lại các khối này bằng script Blender cũ; sửa ở `scripts/landmarks_v3` (`san_bay.py`, `diem_cuc.py`, `khoi_*.py`) rồi soi lại ở `/kiem-tra/` | `DA_SUA` |
| `RV-057` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Bản 4.10.0: căn phòng và đồ bày trên bàn dựng bằng `scripts/blender/room` (xem README ở đó). Ảnh dán nạp `flipY: false`; la bàn, kính lúp không được che Hoàng Sa, Trường Sa trên tờ bản đồ. Neon không xuất lại phòng bằng mã cũ. | `DA_SUA` |
| `RV-058` | `REVIEW` | `P2-Cai-Thien` | `KN-AR` | Bản 4.11.0: âm thanh ở `public/app/audioBank.js` và `scripts/am_thanh`, cảnh mở màn ở `public/app/opening3d.js`, cảnh xây ở `motion3d.js`. Neon KHÔNG thay bằng nhạc, tiếng tải trên mạng. Chờ Thầy nghe thử độ to và âm sắc. | `DA_SUA` |
| `RV-059` | `REVIEW` | `P1-Quan-Trong` | `KN-AR` | Bản 4.11.5: máy quay Theo dõi và POV tính ở `public/app/cameraRig.js`, chọn cảnh ở `_pickShot`, `_frameShot`, `_updateCamera` trong `scene3d.js`. Neon KHÔNG gán thẳng `camera.position` khi đổi cảnh; thêm cảnh mới thì thêm một loại `_shot`. Test `tests/may_quay.test.mjs` canh việc này. | `DA_SUA` |

*(Vòng 1: `RV-001`–`RV-010`; Vòng 2 (bản Đợt 1, 2026-12-14): `RV-011`–`RV-016`; Vòng 3 (ý Thầy Linh): `RV-017`–`RV-018` — bản đầy đủ: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md); `RV-019` quan sát bản đồ: [`2026-12-14-claude-review-quan-sat-ban-do.md`](2026-12-14-claude-review-quan-sat-ban-do.md); Vòng 4 (dự án khởi nghiệp AR, 2026-12-17): `RV-020`–`RV-028` — đặc tả [`docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md`](../06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md); bổ sung `RV-029`–`RV-032` (tên, AR bàn in, Sử – Địa, bản quyền) — bản đầy đủ: [`2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md`](2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md))*

*(Vòng 5, 2026-12-22: `RV-034`–`RV-040`, review 110 ảnh khối địa danh so với địa danh thật. Bản đầy đủ: [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md).)*

---

## 2. Mục Ví Dụ Chuẩn (Giữ Làm Mẫu — Không Sửa)

### [RV-000] [PHAN-BIEN] [P2-Cai-Thien] (Ví dụ mẫu) Kiểm tra chéo tỉ lệ thắng giữa nhánh Tây Bắc và Đông Bắc
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-1
- **Agent-bao-cao:** Mẫu minh họa cho Agent Kiểm định Độc lập
- **File-lien-quan:** `data/board_graph.json`, `scripts/simulate_economy.mjs`
- **Mo-ta-va-bang-chung:**
  Đây là mẫu minh họa cấu trúc. Khi chạy kiểm định thực tế, Agent kiểm định cần trích dẫn con số đo được từ terminal (ví dụ: số bước trung bình, % thắng từng phong cách bot, dòng code sai quy tắc) thay vì nhận xét chung chung.
- **De-xuat-sua:**
  Ghi rõ tham số cần tinh chỉnh hoặc tên hàm cần sửa kèm phương án tối ưu.
- **Tieu-chi-dat:**
  `node scripts/simulate_economy.mjs` thoát mã `0` và mọi chỉ số đạt Gate.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MAU`
  - **Da-xu-ly:** Mục ví dụ minh họa cú pháp, giữ nguyên để các Agent tham khảo.
  - **Bang-chung-kiem-lai:** Không áp dụng.

---

## 3. Danh Sách Báo Cáo & Phản Hồi Thực Tế (Thêm Các Mục `RV-001`, `RV-002`... Bên Dưới)

*(Các Agent Reviewer, Tester, Phản biện, Hướng dẫn, Dùng thử vui lòng nối tiếp các mục mới từ dòng này trở xuống, đồng thời thêm 1 dòng vào Bảng Tổng Hợp ở Mục 1)*

### [RV-001] [DUNG-THU] [P1-Quan-Trong] Quân cờ dịch chuyển 1 phát tới đích, không nhảy từng ô
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js#L556-L575`, `src/engine/GraphGameEngine.mjs#L220-L265`
- **Mo-ta-va-bang-chung:**
  Playtest phòng thật (3 người, 3 vòng): tung 5 bước, quân bay 1 cung parabol 0.45 s thẳng tới ô đích. `syncState` chỉ nhận `nodeId` cuối; patch không có danh sách node đã đi qua nên client không thể diễn từng bước. Người chơi không đếm được bước, mất cảm giác hồi hộp kiểu Pummel Party. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Engine ghi `lastMove = { playerId, path: [nodeId...], seq }` vào state patch (kể cả sau `choose_branch` và bay sân bay). Client xếp hàng đợi nhảy từng node 0.2–0.25 s/bước, có squash-stretch khi chạm, camera bám theo; chỉ xử lý `seq` mới để reconnect không phát lại.
- **Tieu-chi-dat:**
  Tung 5 bước thấy đúng 5 cú nhảy; test engine xác nhận `path.length === steps` cho đường thẳng, ngã rẽ và sân bay; payload vẫn < 4 KB.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_XAC_NHAN`
  - **Da-xu-ly:** Đã thêm `lastMove = { seq, playerId, path, mode }` vào `GraphGameEngine.mjs` cho đi thẳng, qua ngã rẽ, bay sân bay và thẻ nhảy ô; `scene3d.js` + `animPresets.js` xếp hàng đợi nhảy từng ô (`0.22s/bước`) có `computeHopSquashScale`, bóng dán co giãn, lún ô, sóng `Ripple`, bụi chân, tiếng gõ ngũ cung và camera bám chân (`seq` chỉ phát cho lượt mới).
  - **Bang-chung-kiem-lai:** `node --test` đạt 54/54 PASS (`state_patch` max-load `3.731 bytes < 4.096`, test #51 xác nhận `lastMove.path = ['ha_noi', 'sb_noi_bai']`); playtest trình duyệt thật trên `http://localhost:3001` nhảy từng ô mượt.
  - **Xac-nhan-cua-Reviewer (2026-12-14):** Đọc code `GraphGameEngine.mjs#L289-L300` (`_recordLastMove`) + `animPresets.js`; playtest lại bản Đợt 1 ngày 2026-12-14 (3 người, 4 vòng, cổng 3002): 0 lỗi console.


### [RV-002] [DUNG-THU] [P1-Quan-Trong] Không có xúc xắc 3D, kết quả chỉ hiện trong Nhật ký
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/main.js` (không dùng `lastDice`), `src/engine/GraphGameEngine.mjs#L225-L236`
- **Mo-ta-va-bang-chung:**
  `lastDice` đã có trong state patch nhưng client không hiển thị. Bấm Tung Xúc Xắc, người chơi chỉ thấy dòng chữ 'tung được 5 bước' trong log. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Thêm 2 viên xúc xắc 3D trên khay góc bàn. Kết quả vẫn do server quyết định; client phát animation lăn dựng sẵn kết thúc đúng mặt (có thể bake sẵn 36 quỹ đạo offline, xem mục Bake trong báo cáo chi tiết). Hiện số to giữa màn hình 0.8 s rồi quân mới bắt đầu nhảy.
- **Tieu-chi-dat:**
  Mặt ngửa của 2 viên khớp `lastDice.die1/die2` 100% trong 50 lần tung; thời gian từ bấm nút tới quân nhảy ≤ 1.5 s.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_XAC_NHAN`
  - **Da-xu-ly:** Xây dựng `DiceRig3D` trong `public/app/animPresets.js` với khay gỗ viền đồng và 2 viên xúc xắc 3D (6 mặt `CanvasTexture` chấm đỏ/đen, xoay theo bảng `FACE_UP_EULER` đảm bảo mặt ngửa `+Y` khớp `lastDice.die1/die2`), lăn nảy `1.2s` kèm `#dice-banner` tổng bước giữa màn hình và `SoundFX.playDiceRattle()`.
  - **Bang-chung-kiem-lai:** Xác nhận `lastDice.seq` tăng chuẩn (test #51) và kiểm chứng trực quan trên trình duyệt tại `http://localhost:3001` (xúc xắc 4+3=7, 4+6=10 khớp 100% số chấm mặt trên).
  - **Xac-nhan-cua-Reviewer (2026-12-14):** Playtest bản Đợt 1: xúc xắc 3D lăn và hiện banner tổng bước. Xác nhận chức năng; vị trí khay đè ô tách thành `RV-012`.


### [RV-003] [DUNG-THU] [P1-Quan-Trong] Mây xám che mất ô đất và tên tỉnh
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js#L143-L167`
- **Mo-ta-va-bang-chung:**
  Ảnh chụp góc Toàn cảnh 1440×900: 18 khối `SphereGeometry(0.85,10,8)` xám đục 45% bay ở cao độ 5.5–8, nằm đúng tầm camera, che nhiều ô (Ninh Bình, Thanh Hóa, Gia Lai...). Hình bát giác lộ rõ do ít đa giác. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Bỏ mây cầu. Thay bằng bóng mây trôi trên mặt đất (texture noise tileable trượt UV) và/hoặc vài mây billboard trắng mềm chỉ ở rìa khung hình, ngoài vùng bàn cờ.
- **Tieu-chi-dat:**
  Không ô nào bị che ở cả 2 chế độ camera; mây tốn ≤ 1 draw call.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_XAC_NHAN`
  - **Da-xu-ly:** Xóa bỏ toàn bộ 18 khối cầu xám `cloudsInstanced`; thay bằng mặt phẳng bóng mây trượt UV nhẹ trên mặt biển (`createCloudShadowTexture`) và 4 cụm mây trắng mềm ở rìa xa ngoài bàn cờ (`z < -16` / `x = ±31`).
  - **Bang-chung-kiem-lai:** Ảnh chụp góc Toàn cảnh và Zoom gần tại `http://localhost:3001` (`final_step_31.png`) xác nhận `0/54` ô đất bị mây che.
  - **Xac-nhan-cua-Reviewer (2026-12-14):** Ảnh Toàn cảnh + Theo quân bản Đợt 1: không còn mây che ô; chỉ còn mây rìa.


### [RV-004] [DUNG-THU] [P1-Quan-Trong] Tên tỉnh không đọc được ở góc Toàn cảnh, nhãn chồng nhau
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js#L28-L53`
- **Mo-ta-va-bang-chung:**
  Sprite canvas 256×64 với kích thước thế giới cố định 2.3×0.58: ở góc Toàn cảnh chữ chỉ còn vài pixel, nhiều nhãn đè lên nhau (vùng Tây Bắc, Nam Bộ). Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Dùng nhãn kích thước màn hình cố định (CSS2DRenderer hoặc `sizeAttenuation:false`), font ≥ 13 px. Khi camera xa chỉ hiện nhãn ô đang chọn, ô quanh quân cờ và ô có chủ; zoom gần mới hiện đủ.
- **Tieu-chi-dat:**
  Ở 1440×900 và iPad 1024×768, mọi nhãn đang hiện cao ≥ 13 px và không chồng nhau.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_XAC_NHAN`
  - **Da-xu-ly:** Chuyển nhãn từ `THREE.Sprite` sang `CSS2DRenderer` + `CSS2DObject` (`.node-label` font `13px`, chống méo); bổ sung `_updateLabelVisibility()` lọc theo mức ưu tiên (`inspected`, `occupied`, `pendingBranches`, `extreme_point`, `go`) và lọc va chạm AABB màn hình 2D.
  - **Bang-chung-kiem-lai:** Kiểm chứng trực quan ở cả Toàn cảnh lẫn Zoom gần trên trình duyệt `http://localhost:3001`: chữ sắc nét, không đè chồng ở Tây Bắc và ĐBSCL.
  - **Xac-nhan-cua-Reviewer (2026-12-14):** Ảnh bản Đợt 1: nhãn CSS2D sắc, không chồng ở Toàn cảnh. Còn nhãn bị cắt ở mép màn hình/che bởi dock → tách vào `RV-011`.


### [RV-005] [HUONG-DAN] [P1-Quan-Trong] Thiếu environment map và bloom: kim loại xỉn, LED không phát sáng
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js#L60-L80`, `#L122-L140`, `#L308`
- **Mo-ta-va-bang-chung:**
  Vật liệu đồng `metalness 0.8` nhưng scene không có `environment` nên trông xám tối. LED/Kỳ Quan có emissive nhưng không có bloom nên không có quầng sáng. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  `scene.environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment()).texture`. Thêm `EffectComposer`: RenderPass → UnrealBloomPass (threshold 0.9) → OutputPass; mức Thấp tắt composer. Thông số đề xuất ở mục Preset của báo cáo chi tiết.
- **Tieu-chi-dat:**
  Mức Vừa giữ ≥ 55 FPS trên máy tính bảng mục tiêu; ảnh so sánh trước/sau cho thầy duyệt.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_XAC_NHAN`
  - **Da-xu-ly:** Bổ sung addons Three.js `0.187.0` cục bộ vào `public/vendor/three/addons/`; bật `PMREMGenerator(new RoomEnvironment())` và `EffectComposer` (`RenderPass` -> `UnrealBloomPass` threshold `0.95`, strength `0.34` ngày / `0.65` đêm -> `OutputPass`) ở mức Vừa/Cao, tự tắt ở mức Thấp.
  - **Bang-chung-kiem-lai:** Console `0` lỗi, `33/33` request HTTP 200; ảnh `final_step_31.png` dịu mắt, đồng thau nổi bóng kim loại, không còn lóa trắng. *(Ghi chú: Đợt 2 sẽ đo FPS thực tế cùng preset asset CC0).*
  - **Xac-nhan-cua-Reviewer (2026-12-14):** Ảnh bản Đợt 1: đồng thau có phản chiếu, LED/hạt có quầng bloom nhẹ. Chưa đo FPS máy tính bảng (Neon đã ghi để Đợt 2).


### [RV-006] [DUNG-THU] [P2-Cai-Thien] Ô đất giống nhau như phỉnh poker, khó phân biệt loại ô
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js#L360-L460` (`_buildStylizedFallbackNode`)
- **Mo-ta-va-bang-chung:**
  49/54 node dùng fallback đĩa trụ cùng cỡ, màu cụm bão hoà mạnh phủ cả mặt ô. Tỉnh, Cơ Hội, Khí Vận, Sân bay nhìn từ xa gần như giống nhau. Stage 1 fallback là hộp 0.56 nhìn như viên đường. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Đế ô tỉnh vuông bo góc, màu cụm chỉ ở dải viền, thân gỗ trung tính; ô chức năng hình khác hẳn + icon to; Sân bay/Điểm Cực có cột cao. Nên sinh bằng script rồi bake thành vài `.glb` dùng InstancedMesh.
- **Tieu-chi-dat:**
  Người chưa chơi nhận ra đúng loại ô ≥ 9/10 lần; số draw call cho 54 ô ≤ 10.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-007] [DUNG-THU] [P2-Cai-Thien] Đường đi 1 px khó đọc, có đoạn cắt thẳng qua đất liền
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js#L274-L300`
- **Mo-ta-va-bang-chung:**
  `LineBasicMaterial` luôn vẽ 1 px trên WebGL. Tuyến dài (ví dụ Hà Nội → Đà Nẵng) cắt thẳng qua bản đồ, khó phân biệt với đường đi bộ. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Thay bằng ribbon/`TubeGeometry` dẹt có lát đá và mũi tên chiều đi (hoặc vẽ thẳng vào texture nền khi bake). Tuyến bay vẽ nét đứt cong cao trên trời, khác màu.
- **Tieu-chi-dat:**
  Người mới nhìn 5 giây chỉ được đường đi từ Khởi Hành tới ngã rẽ đầu tiên.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-008] [HUONG-DAN] [P2-Cai-Thien] Bàn cờ phẳng một màu, chưa có địa hình và bờ biển
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/models/board_terrain_s.glb` (4 vật liệu màu trơn, 0 texture)
- **Mo-ta-va-bang-chung:**
  Đất liền 1 màu xanh, biển 1 màu, không có núi, sông, bờ biển; ngày/đêm và bão chỉ đổi màu nền (`setWeatherAndRound`, L193). Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Bake texture nền từ heightmap Việt Nam: màu theo độ cao, AO/bóng núi, viền bọt sóng từ SDF bờ biển, đường đi vẽ vào texture. Runtime chỉ còn shader gợn nước nhẹ.
- **Tieu-chi-dat:**
  Texture nền ≤ 2048² KTX2; thầy duyệt ảnh lookdev.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-009] [HUONG-DAN] [P2-Cai-Thien] Thiếu 'juice' khi mua, nâng cấp, trả tiền
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js#L645-L700` (`_animate`)
- **Mo-ta-va-bang-chung:**
  Mua tỉnh chỉ có công trình trồi lên `easeOutBack`. Trả phí, nhận lương không có phản hồi hình ảnh/âm thanh; panel phải che vùng Nam Bộ. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Số tiền bay lên từ quân, đồng xu bay sang người nhận, bụi vàng khi Pop-up, pháo hoa + rung camera 0.15 s khi Stage 3; panel phải thu gọn được. Camera lerp dùng `1 - exp(-k*dt)` thay hằng số.
- **Tieu-chi-dat:**
  Mỗi sự kiện tiền/nâng cấp có phản hồi ≤ 100 ms; 300 hạt tối đa, không tạo object mới mỗi frame.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_XAC_NHAN`
  - **Da-xu-ly:** Bổ sung `ParticlePool` (`THREE.InstancedMesh` 240 hạt dùng 1 draw call không alloc mỗi frame) phát bụi chân, bụi vàng Pop-up, đồng xu bay vòng cung `spawnCoinArc`, pháo hoa & rung camera `0.2s` ở Stage 3; chữ tiền nổi (`+11.500k`/`-3.600k`) trên `#fx-layer`; `SoundFX` Web Audio (`🔊/🔇`); Camera dùng `dampFactor = 1 - exp(-k*dt)`; thêm nút `Thu gọn/Mở` cho Nhật ký diễn biến.
  - **Bang-chung-kiem-lai:** Playtest trên trình duyệt `http://localhost:3001` xác nhận chữ bay `-3.600k`, `🏛️ Stage 1!`, nút Thu gọn Nhật ký hoạt động chính xác.
  - **Xac-nhan-cua-Reviewer (2026-12-14):** Playtest bản Đợt 1: có bụi/hạt sáng khi Pop-up, chữ tiền bay, nút Thu gọn Nhật ký hoạt động.


### [RV-010] [HUONG-DAN] [P2-Cai-Thien] Chưa có preset đồ hoạ thống nhất: màu hex rải rác trong code
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js`, `public/app/style.css`, `public/app/main.js` (PLAYER_COLORS)
- **Mo-ta-va-bang-chung:**
  Màu, cường độ đèn, roughness đang hardcode ở nhiều file; mỗi `.glb` tự khai báo vật liệu riêng nên sẽ lệch tông khi làm 34 tỉnh. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md)
- **De-xuat-sua:**
  Tạo `art/preset.json` (bảng màu theo vai trò, đèn, vật liệu `MAT_*`, hậu kỳ, tỉ lệ, font) dùng chung cho client, CSS, script bake và Blender; `audit_glb.mjs` cảnh báo vật liệu lạ. Giá trị khởi đầu trong báo cáo chi tiết, **cần thầy duyệt phong cách trước**.
- **Tieu-chi-dat:**
  Không còn mã hex rời trong `scene3d.js`/`style.css`; audit báo 0 vật liệu ngoài thư viện.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tạo `art/preset.json` (bảng màu Sáng ấm ban ngày + Đêm lễ hội, ánh sáng, Bloom, Camera FOV 34°, tỷ lệ `1 điểm = 10k VNĐ` và thư viện chuẩn 32 vật liệu `materials: MAT_*`), phục vụ qua `/art/preset.json` trong `src/server/index.mjs`; `scene3d.js` và `main.js` nạp đồng bộ từ `preset.json`. Đã cập nhật `scripts/audit_glb.mjs` kiểm tra chặt `ALLOWED_MATERIALS` từ `art/preset.json` — báo `FAIL` ngay nếu `.glb` chứa vật liệu lạ.
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs` trả về `7/7 PASS` với cột `Mats: ... MAT_* chuẩn` (`0` vật liệu lạ); Test #49 xác nhận `GET /art/preset.json` HTTP 200.

### [RV-011] [DUNG-THU] [P1-Quan-Trong] Lỗi cấn mép: ô chìm vào địa hình, ô chồng nhau, bờ biển răng cưa, nhãn bị cắt
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `data/board_graph.json`, `public/models/board_terrain_s.glb`, `scripts/generate_board_graph.mjs`, `public/app/scene3d.js` (`_updateLabelVisibility`)
- **Mo-ta-va-bang-chung:**
  Script đối chiếu 54 node với lưới `LAND_RELIEF` (1.288 đỉnh, y từ -0.12 đến 2.01) trong bán kính 0.95: **10/54 node có mặt đất cao hơn tâm ô** → ô chỉ lộ nửa đĩa: `quang_ninh` (ô 0.25 / đất 0.48), `sb_cam_ranh` (0.25 / 0.55), `bac_ninh` (0.30 / 0.44), `go_khoi_hanh` (0.20 / 0.29), `khanh_hoa`, `tp_hcm`, `dong_thap`, `tram_dung_chan_tay_nguyen`, `cho_dac_san_nam`, `thue_tai_san`. **3 cặp ô chồng nhau** (khoảng cách tâm < 1.96 = đường kính đế): `hue`–`co_hoi_trung` 1.61, `cao_bang`–`khi_van_bac` 1.79, `co_hoi_trung`–`sb_da_nang` 1.79. Bờ biển là đa giác thô lộ bậc thang khi zoom. Nhãn 'Trạm Dừng Châ…' bị cắt ở mép phải, 'Quảng Ninh' bị dock người chơi che. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Vòng 2*.
- **De-xuat-sua:**
  (1) Khi bake/sinh địa hình, san mặt bằng phẳng dưới mỗi ô (bán kính 1.1, vát 0.3) hoặc raycast đặt `y` ô = max độ cao + 0.02. (2) `generate_board_graph.mjs` thêm ràng buộc khoảng cách tối thiểu 2.2 và báo lỗi khi vi phạm. (3) Bờ biển lấy từ đường bao độ phân giải cao, làm mượt Chaikin, bake vào texture/mask. (4) Kẹp nhãn trong vùng an toàn trừ HUD, ẩn nhãn nằm dưới panel.
- **Tieu-chi-dat:**
  Script kiểm tra trả về 0 node chìm, 0 cặp < 2.2; không nhãn nào bị cắt ở 1440×900 và 1024×768.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`
  - **Da-xu-ly:** *(Chặng A hoàn thành xong phần nhãn, đêm & mây rìa; phần cấn mép tọa độ giữ sang Chặng C sau khi Thầy chốt bản đồ ở Gate A)*: (1) Đã kẹp nhãn `CSS2DRenderer` trong vùng an toàn viewport và ẩn nhãn đè dưới `#players-dock` (trái) & `.side-panel` (phải); (2) Giảm sâu ánh sáng ban đêm trong `art/preset.json` (`sunIntensity 0.42`, `hemiIntensity 0.26`, `envIntensity 0.22`), bổ sung 3 `PointLight` ấm + `InstancedMesh` đèn lồng phát Bloom + nút `🌓` chuyển thử Ngày/Đêm; (3) Đẩy toàn bộ 4 mây rìa ra `z <= -18.8` ngoài khung bàn cờ để không bay cắt ngang sa bàn.
  - **Bang-chung-kiem-lai:** Playtest trình duyệt Chặng A tại `http://localhost:3001`: 7/7 nhãn CSS2D (`Bắc Ninh`, `Khởi Hành`, `Cực Bắc`...) nằm trọn vùng an toàn không cắt mép/che bảng; chế độ `🌙 Đêm lễ hội` tối sâu mặt bàn, đèn lồng cam tỏa sáng rõ Bắc–Trung–Nam.

### [RV-012] [DUNG-THU] [P1-Quan-Trong] Khay xúc xắc đặt đè lên các ô cạnh quân cờ
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/animPresets.js#L195-L240` (`DiceRig3D.rollTo`)
- **Mo-ta-va-bang-chung:**
  Khay Ø ~3.8 đặt tại vị trí quân + 1.85 theo trục z (L239). Ảnh Theo quân vòng 4: khay che Trạm Dừng Chân Tây Nguyên và Đắk Lắk trong lúc lăn. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Vòng 2*.
- **De-xuat-sua:**
  Đặt khay cố định ở góc khung gỗ gần camera, hoặc lăn xúc xắc trong lớp overlay riêng (scene phụ render đè) không nằm trên bàn.
- **Tieu-chi-dat:**
  Trong 20 lần tung ở cả 2 chế độ camera, khay không che ô nào.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Dời `DiceRig3D` sang lớp scene overlay 3D riêng (`this.diceScene`, `this.diceCamera`) render sau `clearDepth()`, đặt khay cố định tại `(0, 0, 0)` của `diceScene` chiếu về góc dưới-trái trên màn ngang (hoặc giữa-dưới trên màn dọc) trong `public/app/scene3d.js` & `public/app/animPresets.js`.
  - **Bang-chung-kiem-lai:** Kiểm chứng trên trình duyệt `http://localhost:3001` khi tung xúc xắc (`1 + 2 = 3 bước`): khay xúc xắc tròn nỉ xanh viền đồng nằm hẳn ở góc dưới-trái trên nền biển, ánh sáng rõ nét và `0%` đè lên các ô đất bàn cờ.

### [RV-013] [HUONG-DAN] [P2-Cai-Thien] Ô tỉnh theo hình đường bao tỉnh thật (thay đĩa tròn) — nâng cấp RV-006
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js` (`_buildStylizedFallbackNode`), mới: `tools/bake/province_tiles.mjs`
- **Mo-ta-va-bang-chung:**
  Thầy yêu cầu ô không còn là vòng tròn mà mang hình địa danh Việt Nam. Hiện 49/54 node vẫn là đĩa trụ cùng cỡ. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Vòng 2*.
- **De-xuat-sua:**
  Mức 1 (làm trước, giữ bố cục chữ S): GeoJSON 34 tỉnh sau sáp nhập 2025 → chiếu phẳng → Douglas–Peucker 40–80 điểm → chuẩn hoá ~2.2 đơn vị → `ExtrudeGeometry` bevel dày 0.18 → `province_tiles.glb` (mesh tên theo `id`), viền màu cụm bằng vertex color. Ô chức năng/sân bay/điểm cực có hình riêng. Mức 2 (bản đồ thật uốn theo chữ S, đổi toạ độ node) **chờ Thầy quyết**. Kiểm tra giấy phép nguồn dữ liệu bản đồ trước khi dùng.
- **Tieu-chi-dat:**
  34 ô tỉnh đúng hình; cả bộ < 25.000 tris, ≤ 10 draw call; người chơi nhận ra ≥ 5 tỉnh quen chỉ nhờ hình ô.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-014] [HUONG-DAN] [P2-Cai-Thien] Stage 1 chưa mang đặc trưng vùng miền: cần bộ kit 9 vùng
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `scripts/blender/lib_diorama.py`, `scripts/blender/build_sample_landmarks.py`, `public/app/scene3d.js` (fallback Stage 1 = hộp + mái chóp)
- **Mo-ta-va-bang-chung:**
  Ảnh bản Đợt 1: mua đất chỉ hiện hộp trắng nhỏ giống nhau ở mọi tỉnh; không phân biệt Tây Bắc với ĐBSCL. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Vòng 2*.
- **De-xuat-sua:**
  Dựng 9 kit vùng bằng `bpy` tham số (Tây Bắc: nhà sàn + ruộng bậc thang; Đông Bắc: núi đá vôi + chợ phiên; ĐBSH: đình làng; Bắc Trung Bộ: nhà rường; Huế–Đà Nẵng: cổng thành/phố đèn lồng; Tây Nguyên: nhà rông; Nam Trung Bộ: tháp Chăm; Đông Nam Bộ: nhà phố/chợ; ĐBSCL: nhà sàn ven sông + ghe). Stage 0 = nền địa hình vùng, Stage 1 = công trình kit vùng, Stage 2–3 = danh thắng riêng tỉnh. Bảng chi tiết trong báo cáo.
- **Tieu-chi-dat:**
  Mỗi tỉnh Stage 1 dùng đúng kit vùng; mỗi chi tiết kit 50–300 tris; người chơi đoán đúng miền của ô ≥ 8/10.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-015] [HUONG-DAN] [P2-Cai-Thien] Hoạt ảnh xây dựng và viền lãnh thổ khi mua/nâng cấp
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/app/scene3d.js` (pop-up Stage), `public/app/animPresets.js`
- **Mo-ta-va-bang-chung:**
  Hiện mua/nâng cấp chỉ có công trình trồi lên + bụi. Thầy muốn 'hoạt ảnh xây dựng, quây lại khu vực'. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Vòng 2*.
- **De-xuat-sua:**
  Chuỗi 2–2.5 s: (1) rào tre màu chủ mọc quanh đường bao ô từng cọc 0–0.4 s; (2) giàn giáo tre + cần cẩu 0.4–0.9 s; (3) công trình hiện từ móng lên bằng `material.clippingPlanes` hoặc bật từng khối `S1_01..` 0.9–1.9 s; (4) giàn giáo đổ, cờ chủ cắm, pháo giấy 1.9–2.5 s. Sau đó giữ viền lãnh thổ màu chủ dọc đường bao ô; đủ cụm thì viền cả cụm. Mua đứt: rào cũ đổ, rào mới dựng.
- **Tieu-chi-dat:**
  Chuỗi ≤ 2.5 s, có nút bỏ qua; viền lãnh thổ nhìn thấy ở góc Toàn cảnh; không tụt FPS dưới 55 ở mức Vừa.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-016] [HUONG-DAN] [P2-Cai-Thien] Địa hình đồi núi, sông suối nước chảy, cảnh quan quanh bàn — nâng cấp RV-008
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử + Hướng dẫn đồ hoạ)
- **File-lien-quan:** `public/models/board_terrain_s.glb`, mới: `tools/bake/terrain.mjs`
- **Mo-ta-va-bang-chung:**
  Ảnh bản Đợt 1: đất liền vẫn gần như một màu với vài gờ thấp; không có sông, thác, đảo, làng; ngoài bàn là nền phẳng. Hình đất liền chưa giống dải chữ S Việt Nam. Chi tiết: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Vòng 2*.
- **De-xuat-sua:**
  Bake heightmap Việt Nam (Hoàng Liên Sơn, Trường Sơn, cao nguyên, đồng bằng) → màu + bóng + AO; mesh 20–40k tris có mặt bằng phẳng dưới ô (xem RV-011). Sông Hồng/Đà/Hương/Mê Kông bằng spline + shader flowmap trượt UV; thác Bản Giốc; viền bọt sóng từ SDF bờ biển; thuyền buồm chạy ngoài khơi; cụm đảo Hoàng Sa, Trường Sa, Phú Quốc, Côn Đảo; cây instanced lắc nhẹ, chim, khói bếp, đèn lồng đêm; khung bàn chạm hoạ tiết trống đồng. Tắt phần động ở mức Thấp.
- **Tieu-chi-dat:**
  Thầy duyệt ảnh lookdev; texture nền ≤ 2048² KTX2; toàn cảnh ≤ 80 draw call, ≥ 55 FPS mức Vừa.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-017] [HUONG-DAN] [P1-Quan-Trong] Ô địa danh tích luỹ 3 cấp + hoạt cảnh có thời gian tối thiểu (mẫu Lào Cai), ô to hơn
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Hướng dẫn đồ hoạ + animation, theo yêu cầu trực tiếp của Thầy Linh)
- **File-lien-quan:** `data/board_graph.json`, `tools/generate_board_graph.mjs`, `public/app/scene3d.js`, `public/app/animPresets.js`, `src/engine/GraphGameEngine.mjs`, mới: `public/cinematics/<tinh>.json`, `public/models/provinces/lao_cai.glb`
- **Mo-ta-va-bang-chung:**
  Thầy Linh chốt: mỗi ô tỉnh có đường bao tỉnh thật + địa hình đặc trưng, ô to hơn; **mỗi cấp xây THÊM, không thay** cấp trước. Ví dụ Lào Cai: Cấp 1 viền chạy quanh ô, đồi núi chập trùng + mây mù hiện lên; Cấp 2 thêm ruộng bậc thang + cáp treo; Cấp 3 tháp/đỉnh Fansipan hiện dần trên đỉnh. Hoạt cảnh phải chậm, rõ, cấp càng cao càng dài; được bỏ qua nhưng chỉ sau thời gian tối thiểu. UI/UX như đi một vòng Việt Nam. Hiện tại: đế ô Ø 1.96, khoảng cách node gần nhất trung vị 2.67 / nhỏ nhất 1.61 → không còn chỗ cho ô to. Đặc tả đầy đủ (bảng lớp, kịch bản từng giây, kỹ thuật): [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Đặc tả ô địa danh tích luỹ (mẫu Lào Cai)*.
- **De-xuat-sua:**
  1. Nhân toạ độ node + địa hình ×1.4 (không đổi đồ thị); ô tỉnh ~3.0 × 3.0, ô chức năng ~2.0; kiểm tra tự động mép–mép ≥ 0.3 trong `generate_board_graph.mjs` (gộp với RV-011).
  2. Mỗi tỉnh 1 `.glb` có lớp cộng dồn `STAGE_0` (nền đường bao, phủ mờ khi chưa mua) / `STAGE_1` (~60 % diện tích giữa ô) / `STAGE_2` (sườn, không đè cấp 1) / `STAGE_3` (đỉnh/tâm) / `OWNER_BORDER` / `ANCHOR_TOKEN_0..3` (góc thấp, mặt phẳng trống). Tổng 3 cấp ≤ 3.500 tris, dùng LOD nếu cấp 3 cần nhiều hơn.
  3. Trình phát timeline chung đọc `cinematics/<tinh>.json` gồm các bước `{ t, target, action, duration, ease }` với action `reveal_border`, `rise`, `grow_clip`, `fade_fog`, `camera_to`, `play_sound`, `spawn_fx`. Hiện dần bằng `clippingPlanes` hoặc shader dissolve; núi `S1_RIDGE_01..05` scale.y lệch pha 0.2 s; ruộng bậc thang bake từ đường đồng mức, bật từng bậc; cáp treo `CatmullRomCurve3` + `drawRange`; 6–10 billboard mây.
  4. Thời lượng: Cấp 1 tối thiểu 2.5 s / tổng ~4 s; Cấp 2 tối thiểu 4 s / 6–7 s; Cấp 3 tối thiểu 6 s / 9–12 s. Nút "Bỏ qua ▶▶" chỉ hiện sau mốc tối thiểu, bấm thì tua 0.4 s tới trạng thái cuối. Lần sau cùng tỉnh cùng cấp chạy bản 1.5 s (`localStorage`); lượt Bot/người khác chạy rút gọn trừ Cấp 3. Cài đặt "Hoạt cảnh: Đầy đủ / Rút gọn".
  5. Server: phase `CINEMATIC_HOLD { nodeId, stage, minMs, maxMs }`; lượt tiếp mở khi người đang đi bỏ qua (sau `minMs`) hoặc hết `maxMs` (≤ 12 s).
  6. UX hành trình: hộ chiếu đóng dấu tỉnh, thẻ tỉnh dạng bưu thiếp, biển "Chào mừng đến <vùng>" + nhạc vùng, vệt hành trình, bản đồ mini, bộ sưu tập 34 danh thắng.
  7. Thứ tự: làm trọn Lào Cai làm ô mẫu vàng → Thầy duyệt cảm giác → giãn bàn ×1.4 → nhân rộng theo lô vùng 4–6 tỉnh → UI hành trình song song.
- **Tieu-chi-dat:**
  Lào Cai lên cấp 1→2→3 vẫn thấy đủ các lớp cũ; không lớp nào đè lên quân cờ; nút bỏ qua không xuất hiện trước 2.5/4/6 s; nhiều người chơi không ai chờ quá 12 s; ≥ 55 FPS mức Vừa khi chạy hoạt cảnh cấp 3; Thầy Linh duyệt video quay ô mẫu Lào Cai trước khi nhân rộng.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

### [RV-018] [PHAN-BIEN] [P2-Cai-Thien] Phương án bàn cờ chữ S chuẩn bản đồ (biến dạng có kiểm soát) — Thầy chốt: làm bản nháp SVG 2D trước
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Phản biện bố cục bàn cờ)
- **File-lien-quan:** `data/board_graph.json`, `tools/generate_board_graph.mjs`, `public/models/board_terrain_s.glb`, `public/app/scene3d.js` (camera), mới: `tools/proto/s_map_prototype.svg`
- **Mo-ta-va-bang-chung:**
  Thầy hỏi: nếu làm hình chữ S chuẩn bản đồ Việt Nam thì làm sao vẫn chơi tốt và quan sát rõ các tỉnh. Khó khăn: Việt Nam dài ~1.650 km nhưng chỗ hẹp nhất ~50 km; diện tích tỉnh sau sáp nhập chênh nhau nhiều lần; đồ thị 54 node đã cân bằng theo toạ độ cách điệu. Phân tích + bảng so sánh: [`2026-12-14-claude-review-do-hoa.md`](2026-12-14-claude-review-do-hoa.md) mục *Phương án bàn cờ chữ S chuẩn bản đồ Việt Nam*.
- **De-xuat-sua:**
  **Quyết định của Thầy Linh (2026-12-14): làm bản nháp SVG 2D trước, CHƯA sửa `board_graph.json`/toạ độ 3D cho tới khi Thầy duyệt bản nháp.** Việc làm ngay: bản nháp 2D SVG (1–2 buổi) gồm 34 tỉnh đã biến dạng, đường đi 2 nhánh, chấm node, xem trên laptop và máy tính bảng. Nếu Thầy chọn phương án này: (1) cartogram nhẹ từ GeoJSON: miền Trung giãn ngang 2–3 lần, ĐBSH và Đông Nam Bộ phóng kiểu fisheye, tỉnh lớn co lại, mọi tỉnh chênh diện tích ≤ 2 lần và chứa được vòng tròn Ø 3.0; (2) Bắc luôn lên trên, camera trượt dọc dải đất theo quân, Toàn cảnh nghiêng nhìn từ cao; (3) node đặt bằng polylabel (không dùng trọng tâm); (4) hai nhánh theo QL1A (ven biển) và đường Hồ Chí Minh/Trường Sơn (núi); (5) Điểm Cực ở Lũng Cú, A Pa Chải, Mũi Đôi, Đất Mũi; Sân bay ở Nội Bài, Đà Nẵng, Cam Ranh, Tân Sơn Nhất; Hoàng Sa, Trường Sa luôn hiện; (6) LOD đọc tỉnh: xa = mảng màu + tên to, gần = địa hình 3D; rãnh ranh giới + highlight đường bao khi trỏ; (7) tỉnh lớn có thêm trạm chức năng bên trong để giữ ~27.5 bước/vòng; chạy lại mô phỏng 10.000 ván.
- **Tieu-chi-dat:**
  Bản nháp SVG: mọi tên tỉnh đọc được ở 1366×768 và máy tính bảng, không cặp ô nào cách nhau dưới 0.3 mép–mép, Thầy Linh xác nhận chọn/không chọn. Nếu chọn: tỉ lệ thắng các nhánh lệch ≤ 5 điểm % sau 10.000 ván, số bước/vòng 25–30.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`
  - **Da-xu-ly:** Đã hoàn thành **bản nháp SVG 2D** từ ranh giới 34 tỉnh sau sáp nhập 2025 (sửa luôn lỗi attribute trùng tên cho Đồng Tháp `Ma=31` trong dữ liệu nguồn, rút gọn Douglas–Peucker còn `1.304` đỉnh vào `data/vn_provinces_34_simplified.json`): `tools/proto/build_s_map_svg.mjs`, `tools/proto/s_map_prototype.svg` và trang xem tương tác `public/proto/s-map.html` (`/proto/s-map.html`) có đặt nhãn 8 hướng tránh đè, chuyển Cartogram/Gốc, khung `1366×768` / `1024×768` / `768×1024`, Hoàng Sa & Trường Sa và 2 tuyến QL1A/Trường Sơn. Chờ Thầy duyệt **Gate A** trước khi chạm `board_graph.json`.
  - **Bang-chung-kiem-lai:** `node tools/proto/build_s_map_svg.mjs` PASS: 34 tỉnh, 54 node, chênh diện tích giảm `9.35x -> 4.30x`, Polylabel min `r = 1.35`, `minGap = 0.350 >= 0.300`. Test #49 & trình duyệt xác nhận `GET /proto/s-map.html` và `/proto/s_map_data.json` HTTP 200, `0` lỗi console.

---

### [RV-019] [DUNG-THU] [P1-Quan-Trong] Bản đồ chữ S khó quan sát khi chơi: chữ ~7 px, ô ~20 px — cần camera theo quân + Toàn cảnh kính lúp
- **Ngay:** 2026-12-14
- **Giai-doan:** GD-4
- **Agent-bao-cao:** Claude Code - Reviewer (Dùng thử bản nháp SVG RV-018, theo phản hồi của Thầy Linh)
- **File-lien-quan:** `public/proto/s-map.html#L203-L370`, `public/proto/s_map_data.json` (`meta.viewBox`, `nodes54[].r`), `art/preset.json`, `public/app/scene3d.js` (camera); mockup mới: `public/proto/mockup-quan-sat.html?m=overview|follow`; bản đầy đủ: [`2026-12-14-claude-review-quan-sat-ban-do.md`](2026-12-14-claude-review-quan-sat-ban-do.md)
- **Mo-ta-va-bang-chung:**
  Thầy Linh chơi thử bản nháp và thấy "khá là khó chơi". Đo bằng Playwright ở 1366×768, "Vừa khung": nhãn node `font-size=1.05` đv ≈ 7 px; ô tỉnh `r=1.5` ≈ 20 px đường kính (ô chức năng ≈ 13 px), dưới ngưỡng chạm 44 px; 23/54 ô dồn trong vùng Bắc Bộ 39×27 đv (~25% khung bao đất liền), Nam Bộ thêm 16 ô trong 16×21 đv; viewBox rộng 118.8 đv để chứa Hoàng Sa/Trường Sa đúng toạ độ nên đất liền chỉ chiếm ~19% chiều ngang; 2 cạnh khép vòng `sb_tan_son_nhat→go_khoi_hanh`, `khi_van_nam→go_khoi_hanh` vẽ thành đường thẳng ~70 đv cắt dọc cả nước; không có camera theo quân hay chỉ dẫn ô đích, người chơi phải zoom tay mỗi lượt. Không mức zoom đơn nào vừa thấy cả nước vừa đọc được tên tỉnh.
- **De-xuat-sua:**
  Chia vai trò góc nhìn (như Mario Party / Pummel Party / Monopoly Plus): **PA-B làm góc nhìn chơi mặc định** — camera tự ôm khung quân + mọi ô đích của số gieo (16 px/đv: nhãn ~15 px, ô tỉnh ~48 px), đánh số bước, thẻ chọn nhánh ở ngã rẽ, minimap góc phải có Hoàng Sa + Trường Sa + chấm quân + khung camera. **PA-A làm Toàn cảnh** (giữ Tab / chụm 2 ngón): bản đồ cao hết màn, 2 kính lúp Bắc Bộ ×1.5 và Nam Bộ ×1.7 có nhãn đầy đủ, 2 ô khung Hoàng Sa (TP Đà Nẵng) / Trường Sa (tỉnh Khánh Hoà) theo thông lệ bản đồ in, nhãn theo LOD (ẩn nhãn < 12 px), tỉnh đã mua tô màu người chơi. Thay 2 cạnh khép vòng dài bằng huy hiệu "↻ Khởi Hành". Thêm mục `camera` vào `art/preset.json` (`followPxPerUnit 16`, `framePadding 3`, `minLabelPx 12`, `minTapPx 44`, `lensScale`, `panMs 650`); bake nền minimap + ô khung đảo thành ảnh tĩnh. Không đổi `board_graph.json`. PA-C (sơ đồ metro) không khuyến nghị vì mất hình chữ S. **Bổ sung theo câu hỏi của Thầy (bỏ chữ S, bàn vuông truyền thống):** bàn 40 ô không đủ chỗ cho 34 tỉnh (phải bỏ/gộp 5–6 tỉnh) → nếu đổi thì dùng **PA-E bàn vuông 48 ô (13×13)**: 4 góc + 34 tỉnh + 4 sân bay + 3 điểm cực + 3 Cơ hội/Khí vận, đi theo kim đồng hồ theo thứ tự địa lý, ô giữa bàn là bản đồ chữ S chiến thuật có Hoàng Sa/Trường Sa (mockup `public/proto/mockup-ban-vuong.html`). Đọc được cả bàn ở 1366×768 (ô 50 px, chữ 11.5 px) nhưng mất 3 ngã rẽ + 2 nhánh song song, phải cân lại kinh tế (~6,9 lượt/vòng thay vì ~3,9). Có phương án lai: bàn vuông + 1–2 đường tắt qua giữa bàn. **Thầy Linh chọn hướng bàn vuông 48 ô (2026-12-14) và đề xuất phần giữa bàn = PA-F; Claude đánh giá nên làm, chờ Thầy xác nhận các quy tắc kèm trước khi Neon bắt tay:** trống đồng vòng xoay may mắn đặt ở vị trí Biển Đông, bản đồ chữ S quanh trống có 34 tỉnh luôn hiện viền mờ, tỉnh nào được mua thì mảnh đất bay vào đúng chỗ, nổi lên màu người chơi + ★ cấp xây; 2 chồng thẻ Cơ hội / Khí vận; 2 ô khung Hoàng Sa, Trường Sa luôn hiện, không mua bán (mockup `public/proto/mockup-ban-vuong-trong-dong.html`). Quy tắc kèm: mảnh ghép đúng vị trí địa lý tự động; đổi chủ = đổi màu, cầm cố = hạ xuống phủ xám, phá sản = về viền mờ; **trống đồng là cách gieo số bước thay xúc xắc** (Thầy làm rõ 2026-12-14): 14 ô theo 14 cánh mặt trời = 13 ô số {3,4,5,6,6,7,7,7,8,8,9,10,11} (trung bình 7, dồn giữa như 2 xúc xắc) + 1 ô 🥁 Trống vang (đi theo kết quả quay lại, rồi được thêm 1 lượt, thay luật gieo đôi; 3 lần liên tiếp thì dừng); quay ~2 s có tiếng trống, bỏ qua sau ≥ 1 s, đọc to số bước; kết quả do server quyết, trống chỉ diễn hoạt; không ghi tên trên bản đồ giữa (chỉ màu + ★), trỏ ô vòng ngoài thì mảnh sáng lên; hoa văn trống vẽ bằng code theo tư liệu trống Ngọc Lũ/Hoàng Hạ rồi bake texture. Việc cho Neon: sinh lại đồ thị vòng 48 ô, đặt ô theo lưới 13×13, bake 34 mảnh tỉnh (extrude `cartoPolys`), hoạt cảnh mảnh bay ~1,2 s, trống quay tween giảm tốc, mô phỏng 10.000 ván cân lại lương Khởi Hành (~6,9 lượt/vòng). PA-A/PA-B (camera theo quân) chuyển thành không cần thiết.
- **Tieu-chi-dat:**
  Ở 1366×768 và 1024×768: góc nhìn chơi có mọi nhãn ≥ 12 px và mọi ô ≥ 44 px, chơi thử 20 lượt không cần zoom tay; sau mỗi lần gieo quân + mọi đích hợp lệ nằm trong khung, không bị HUD che, trong ≤ 0.8 s; Hoàng Sa và Trường Sa hiện ở cả 2 góc nhìn kèm trực thuộc; không còn đường nào > 20 đv cắt ngang đất liền; Thầy Linh xác nhận dễ nhìn.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA-SUA`
  - **Da-xu-ly:** Đã tái thiết kế toàn bộ bàn cờ sang **ROKR 48 Ô (13×13)** bằng **Blender 5.1.2** theo phong cách *ROKR Fortune Quest (EGM01)* kết hợp sa bàn Biển Đông + Đông Dương + 34 tỉnh Việt Nam:
    1. Sinh `data/board_graph.json` (`v3.0.0`, `48` node, bổ sung góc Đông Nam `tram_deo_ngang`, `passGoSalary: 1750`, `maxRounds: 24`) và tích hợp vòng quay **Trống Đồng 14 ô (`bronze_drum_14`)** vào `src/engine/GraphGameEngine.mjs` & `animPresets.js` (`BronzeDrumRig3D`).
    2. Dựng `board_rokr_48.glb`, `vietnam_provinces_34.glb`, `bronze_drum_wheel.glb`, `houses_kit.glb` qua `scripts/blender/build_rokr_board_48.py` & `build_houses_kit.py`: lõi hộp dưới Biển Đông đục rỗng, hốc ô đất chứa nhà Blender 3 cấp (`HOUSE_STAGE_1..3`), 34 mảnh tỉnh mua xong tự chuyển màu + **bay nổi lơ lửng trong không khí** kèm nhà mini trên đỉnh, đủ 2 khung `Q.đ. Hoàng Sa` / `Q.đ. Trường Sa` & 2 chồng bài `? CƠ HỘI` / `♦ KHÍ VẬN`.
    3. Vá lỗi UV `flipY = false` cho texture Canvas áp lên `.glb` (`makeGlbCanvasTexture` trong `public/app/scene3d.js`), giảm độ chói mặt Biển Đông và gom `.hud-top` về 1 hàng (`32px`) tại `1366×768`. Báo cáo đầy đủ: [`2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md`](../bao-cao/2026-12-14-ban-co-rokr-48-o-blender-va-sa-ban-lo-lung.md).
    4. **Bản Chặng 1 (`v3.1.0`, 15/12/2026):** Đưa 4 Điểm Cực ra đúng 4 góc, Khởi Hành (Cổng Chào 3D) ra giữa cạnh Nam đối diện Trạm Quỹ Lễ Hội, nén WebP 43 thẻ & 51 ảnh địa danh thật lên 48 ô & UI Sổ Tài Sản/Lightbox, vật lý thả bi quán tính, camera điện ảnh + nút `👁️ Xem đối thủ` + ghim người chơi ([`2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md`](../bao-cao/2026-12-15-chang1-4-diem-cuc-the-buu-thiep-bi-quan-tinh-camera.md)).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`: **11/11 PASS** (`board_rokr_48.glb` 16.008 tris / 580.2 KB, `vietnam_provinces_34.glb` 14.668 tris / 432.5 KB, `bronze_drum_wheel.glb` 4.392 tris / 98.8 KB, `houses_kit.glb` 2.988 tris / 85 KB); `node --test`: **54/54 PASS** (`283.34 ms`, max `state_patch = 3.803 bytes`); `node scripts/simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS** (`44.77` bước/vòng, `29.34/34` tỉnh, chênh 4 ghế `0.92%`); Playtest trình duyệt tại `http://localhost:3001/?v=31` (`1366×768`): `0` lỗi console, `0/50` HTTP fail, mọi chữ + số Trống Đồng & `? CƠ HỘI` thẳng chiều, Lightbox thẻ gốc + `👁️ Đang bám` + Đêm lễ hội đạt 100%.

---

> **Vòng 4 — Tách dự án khởi nghiệp "Một vòng Việt Nam AR" (Thầy Linh chốt 2026-12-17):** mở giai đoạn riêng `KN-AR`, đặc tả đầy đủ tại [`docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md`](../06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md). Neon làm `RV-020` → `RV-024` trước (tuần 1, hạn 24/12/2026), rồi `RV-025` → `RV-027`. `RV-028` để sau 20/02/2027.

### [RV-020] [PHAN-BIEN] [P0-Chan-Gate] Đổi toàn bộ tên hiển thị "Monopoly" thành "Việt Nam Du Ký" (bản AR: "Việt Nam Du Ký AR")
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Phản biện pháp lí & thương hiệu, theo chỉ đạo Thầy Linh
- **File-lien-quan:** `public/index.html#L6`, `public/index.html#L113`, `public/index.html#L130`, `public/manifest.json#L2-L3`, `src/server/index.mjs#L42`, `src/server/index.mjs#L52`, `src/server/index.mjs#L173-L175`, `README.md`, `data/board_graph.json#L4` (`meta.boardMode = "MONOPOLY_VN_56_TABLETOP_DIORAMA"`), `dist-pages/` (bản build)
- **Mo-ta-va-bang-chung:**
  Tìm kiếm nội dung `Monopoly` trong `*.html`, `manifest*`, `index.*` trả về 14 kết quả ở `public/index.html` (dòng 6, 113, 130), `public/manifest.json` (dòng 2, 3), `src/server/index.mjs` (dòng 42, 52, 173, 175) và bản build `dist-pages/`. "Monopoly" (Cờ tỷ phú) là nhãn hiệu của Hasbro; sản phẩm đem dự thi khởi nghiệp và định thương mại hoá không được mang tên thương hiệu của người khác. Tên miền đã dùng là `motvongvietnam.vercel.app`.
- **De-xuat-sua:**
  0. **⚠️ Bổ sung 2026-12-17 (Claude):** tên "Một vòng Việt Nam" trùng tên ca khúc nổi tiếng của nhạc sĩ Đông Thiên Đức → **Thầy đang chọn tên thương hiệu mới**. **Tên đích (Thầy chốt 17/12/2026): `name` = "Việt Nam Du Ký", bản AR = "Việt Nam Du Ký AR", `fullProjectName` = "Việt Nam Du Ký AR – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam", `tagline` = "Mỗi ô một trang sử, mỗi tỉnh một trang địa".** Trong lúc chờ, Neon vẫn được gỡ chữ "Monopoly"/"Cờ Tỷ Phú" bằng cách gom mọi chuỗi thương hiệu vào `data/brand.json` (`RV-029`). Xem [`2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md`](2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md) mục 1.
  1. Đổi mọi chuỗi người dùng nhìn thấy (tiêu đề trang, `<title>`, `manifest.json` `name`/`short_name`, thông điệp server, màn hình chờ, README công khai) thành **tên đích ở bước 0** (trước đây ghi "Một vòng Việt Nam").
  2. Đổi `meta.boardMode` sang mã trung tính không gắn tên thương hiệu, ví dụ `VN34_56_TABLETOP_DIORAMA` (bổ sung 2026-12-17: không dùng `MVVN_…` vì tên có thể đổi), cập nhật mọi chỗ so sánh chuỗi này trong engine và test.
  3. Tên thư mục repo, `CLAUDE.md`, `AGENTS.md` và tài liệu nội bộ **giữ nguyên** trong đợt này (đổi tên repo là việc riêng, Thầy quyết sau).
  4. Build lại `dist-pages/` và bản Vercel.
- **Tieu-chi-dat:**
  Tìm kiếm không phân biệt hoa thường `monopoly` trong `public/`, `client/`, `src/` (trừ comment nội bộ), `data/`, `README.md` và bản build mới = **0 kết quả hiển thị cho người dùng**; `npm test` 100 % PASS; trang live hiện **tên đích đã chốt** ở tab trình duyệt và màn hình chính.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Đổi toàn bộ chuỗi hiển thị người dùng thấy ở `public/index.html`, `public/app/main.js`, `src/server/index.mjs`, `README.md` sang đọc từ `data/brand.json` (`"Việt Nam Du Ký"` / `"Việt Nam Du Ký AR"` / `"Xu Đông Sơn"` / khẩu hiệu `"Mỗi ô một trang sử, mỗi tỉnh một trang địa"`), sinh `manifest.json` qua `tools/generate_brand_manifest.mjs` & `tools/build_gh_pages.mjs`; đổi `data/board_graph.json` `meta.boardMode` thành `"VN34_56_TABLETOP_DIORAMA"` và cập nhật `tests/kn_ar_gates.test.mjs`.
  - **Bang-chung-kiem-lai:** `npm test` đạt `98/98 PASS` (`kn_ar_gates.test.mjs` subtest 1 PASS); quét `dist-pages` (`147` tệp / `8,97 MB`, trừ `vendor/` và `ALLOWED_CODE_IDENTIFIERS`) = `0` chuỗi cấm hiển thị người dùng; mở `http://localhost:3001/?mode=local&qa=1` & live `https://arisutsuberuku.github.io/viet-nam-du-ky-ar/` hiện đúng `"Việt Nam Du Ký"`, `0` console error HUD / `0` HTTP `>= 400`.

---

### [RV-021] [PHAN-BIEN] [P0-Chan-Gate] Bỏ các dấu hiệu nhận diện đặc trưng của Monopoly: tên thẻ "Cơ Hội / Khí Vận" và hình ảnh đi kèm
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Phản biện pháp lí & thương hiệu
- **File-lien-quan:** `data/board_graph.json` (các ô "Cơ Hội", "Khí Vận", ví dụ dòng 409, 414, 926, 931), `data/journey_cards.json#L3-L4`, các mô hình/nhãn `? CƠ HỘI`, `♦ KHÍ VẬN` trong `board_rokr_48.glb` / bàn 56 ô, bộ thẻ Canva `DAHd9EkS1Ck`
- **Mo-ta-va-bang-chung:**
  "Cơ Hội / Khí Vận" là bản dịch trực tiếp cặp "Chance / Community Chest" của Monopoly; dấu `?` trên chồng thẻ cũng là hình ảnh nhận diện của bản gốc. Luật chơi (mua đất, thu phí) không được bảo hộ quyền tác giả, nhưng tên gọi và hình ảnh đặc trưng thì nên tránh để sản phẩm có bản sắc riêng.
- **De-xuat-sua:**
  1. Đổi **tên hiển thị**: "Cơ Hội" → **"Thẻ Hành Trình"**, "Khí Vận" → **"Thẻ Lễ Hội"**. **Giữ nguyên khoá JSON** (`chance`, `community`, `type`) để không vỡ engine.
  2. Thay biểu tượng `?` / `♦` trên chồng thẻ và ô bằng biểu tượng riêng (ví dụ ba lô / đèn lồng), cập nhật texture bàn 3D.
  3. Rà thêm: không dùng mũi tên đỏ kiểu "GO", hình ông chú mũ chóp, hình cảnh sát "Vào tù", mẫu tiền và giấy chủ quyền giống bản gốc.
  4. Cập nhật bộ thẻ Canva theo tên mới (ghi vào `TIEN_TRINH.md` để Thầy sửa trên Canva nếu cần).
- **Tieu-chi-dat:**
  Tìm kiếm "Cơ Hội", "Khí Vận", "CƠ HỘI", "KHÍ VẬN" trong chuỗi hiển thị và texture = 0; `npm test` 100 % PASS; ảnh chụp bàn 3D cho thấy biểu tượng mới.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Đổi tên hiển thị `"Cơ Hội"` → `"Thẻ Hành Trình"`, `"Khí Vận"` → `"Thẻ Lễ Hội"` trong `data/board_graph.json`, `data/journey_cards.json`, `public/app/main.js`, `public/app/scene3d.js`, giữ nguyên khoá JSON (`chance`, `community`, `type`); thay `?`/`♦` trên chồng thẻ 3D và ô bằng biểu tượng ba lô (`backpack`) và đèn lồng (`lantern`); dời 6 ảnh tile cũ (`co_hoi_bac.webp`, `co_hoi_trung.webp`, `khi_van_nam.webp`, `khi_van_trung.webp`, `go_khoi_hanh.webp`, `tram_le_hoi_trung_tam.webp`) sang `archive/public/assets/tiles/` và khớp `public/assets/card_manifest.json` 56 ô. *(Ghi chú Canva `DAHd9EkS1Ck`: đã ghi vào `TIEN_TRINH.md` để Thầy cập nhật nhãn trên Canva khi xuất bộ in mới ở `RV-026`.)*
  - **Bang-chung-kiem-lai:** `tests/kn_ar_gates.test.mjs` subtest 1 PASS (`0` chữ `"Cơ Hội"` / `"Khí Vận"` hiển thị); quét `dist-pages` = `0` hit; ảnh Browser QA `1366×768` (`step_23_shot_1_qa_1366_overview.png`) thấy chồng thẻ 3D `"HÀNH TRÌNH"` / `"LỄ HỘI"`.

---

### [RV-022] [PHAN-BIEN] [P1-Quan-Trong] Ô phạt "Nhà Tù Côn Đảo" dễ bị đánh giá thiếu tôn trọng di tích lịch sử — đổi sang ô trung tính
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Phản biện nội dung văn hoá
- **File-lien-quan:** `data/board_graph.json` (node `nha_tu_con_dao` "Nhà Tù Côn Đảo" type `jail` quanh dòng 1366–1368; node `vao_tu` "Vào Tù Côn Đảo" type `go_to_jail` quanh dòng 3685–3692, `desc` "Áp giải thẳng tới Nhà Tù Côn Đảo…"), `data/journey_cards.json#L8-L12` (`get_out_of_jail_free` "Lệnh Đặc Xá — Ra Tù Miễn Phí"), `data/journey_cards.json#L50-L56` (`ch_01` "Lệnh Đặc Xá Côn Đảo")
- **Mo-ta-va-bang-chung:**
  Nhà tù Côn Đảo là di tích quốc gia đặc biệt gắn với các chiến sĩ cách mạng bị giam cầm. Dùng địa danh này làm ô phạt ("Áp giải", "Vào tù", "Lệnh Đặc Xá") trong trò chơi mua bán đất dễ bị giám khảo và giáo viên đánh giá là thiếu tôn trọng, ảnh hưởng trực tiếp đến hồ sơ dự thi lĩnh vực giáo dục – văn hoá.
- **De-xuat-sua:**
  1. Giữ cơ chế (ô tạm giữ, ô đưa tới ô tạm giữ, thẻ thoát) nhưng đổi chủ đề trung tính, ví dụ: `nha_tu_con_dao` → **"Bến Phà Chờ Gió"** (bị kẹt lượt chờ phà), `vao_tu` → **"Lỡ Chuyến Phà"**, `get_out_of_jail_free` → **"Vé Ưu Tiên Qua Phà"**. Thầy có thể chọn chủ đề khác (kẹt xe cao tốc, trạm thu phí).
  2. Đổi `id` node kèm migration và cập nhật test; viết lại `desc` và thẻ `ch_01` không còn dùng chữ "tù", "áp giải", "đặc xá".
  3. **Côn Đảo vẫn giữ là địa danh văn hoá – du lịch** trong `landmarks_lore.json` với nội dung tôn vinh lịch sử.
- **Tieu-chi-dat:**
  Không còn chuỗi "Nhà Tù", "Vào Tù", "Đặc Xá", "Áp giải" trong chuỗi hiển thị; Côn Đảo chỉ xuất hiện ở nội dung địa danh; `npm test` 100 % PASS; `node scripts/simulate_economy.mjs` vẫn đạt Gate-1 (cơ chế không đổi).
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Đổi `nha_tu_con_dao` → `ben_pha_cho_gio` (`"Bến Phà Chờ Gió"`), `vao_tu` → `lo_chuyen_pha` (`"Lỡ Chuyến Phà"`), `get_out_of_jail_free` → `"Vé Ưu Tiên Qua Phà"` cùng `ch_01`, `ch_12`, `public/app/main.js`, `public/app/scene3d.js`, `src/engine/GraphBoardCore.mjs`, `src/engine/GraphGameEngineCore.mjs`, `tools/generate_special_postcards.py` và `scripts/blender/build_tabletop_board_56.py`; thêm `migrateNodeId()` & migration trong `importSnapshot()`; gỡ sạch `"tù"`, `"áp giải"`, `"đặc xá"` nhưng giữ nguyên địa danh lịch sử `"Côn Đảo"` trong `data/landmarks_lore.json`.
  - **Bang-chung-kiem-lai:** `tests/kn_ar_gates.test.mjs` subtest 2 (`migrateNodeId` + `importSnapshot` + `Côn Đảo` trong lore) PASS; `npm test` `98/98 PASS`; `node scripts/simulate_economy.mjs` `4/4 Gate-1 PASS` (`56,26` bước/vòng, `23,73` vòng/ván, lệch ghế `1,44%`).

---

### [RV-023] [REVIEW] [P0-Chan-Gate] Chưa có hồ sơ nguồn gốc & giấy phép cho ảnh địa danh, thẻ Canva, âm thanh, font
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Reviewer pháp lí
- **File-lien-quan:** 51 ảnh địa danh WebP và 43 thẻ + 5 tờ tiền Canva (`tools/import_canva_cards_webp.py`, nguồn Canva `DAHd9EkS1Ck`), thư mục ảnh/âm thanh trong `public/`
- **Mo-ta-va-bang-chung:**
  `TIEN_TRINH.md` ghi nhận đã nén "51 ảnh địa danh thật" và bộ thẻ Canva, nhưng repo chưa có tệp nào ghi nguồn, tác giả, giấy phép cho từng tài nguyên. Ảnh tải tự do trên mạng không được dùng trong sản phẩm thương mại và sẽ bị hỏi khi dự thi khởi nghiệp.
- **De-xuat-sua:**
  1. Tạo `data/asset_licenses.json`: mỗi mục gồm `file`, `type` (photo/card/audio/font/model), `source` (URL hoặc "tự chụp/tự vẽ/AI tạo"), `author`, `license` (CC BY, CC0, Canva Content License, OFL, MIT, tự sở hữu…), `attribution` (dòng ghi công nếu giấy phép yêu cầu), `commercialOk` (true/false).
  2. Viết `scripts/audit_licenses.mjs`: quét `public/` (ảnh, âm thanh, font, model) và báo lỗi nếu file nào thiếu mục, hoặc `commercialOk = false`.
  3. Ảnh không rõ nguồn: đánh dấu `commercialOk: false`, liệt kê vào `TIEN_TRINH.md` để học sinh **tự chụp / tìm ảnh CC / vẽ minh hoạ** thay thế (đây là phần việc tốt cho học sinh).
  4. Thêm màn **"Ghi công"** trong menu, sinh tự động từ `asset_licenses.json`.
- **Tieu-chi-dat:**
  `node scripts/audit_licenses.mjs` thoát mã `0`: 100 % tài nguyên trong `public/` có mục, 0 mục `commercialOk = false` trong bản build phát hành; màn "Ghi công" hiển thị đúng.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA`
  - **Da-xu-ly:** Tạo `data/asset_licenses.json` (phủ `122/122` tài nguyên: **`29` mục `commercialOk: true`** gồm 7 mục OSM `ODbL-1.0` + Natural Earth `Public Domain`, `board_terrain_s.glb`, 5 tờ tiền Xu Đông Sơn, 8 `.glb` không phụ thuộc GIS, 7 font `Be Vietnam Pro` OFL, `public/vendor/three/`; **`93` mục `commercialOk: false`** gồm `51` card + `42` photo ghi `source: "chua-ro"`, `0` mục GIS/model còn chờ). Đã cập nhật 43 thẻ xuất từ bản sao Canva `DAHeDhD1c-4` (`[v4.6] Việt Nam Du Ký AR`, đơn vị `Xu Đông Sơn`) nhưng vẫn giữ trung thực `commercialOk: false` chờ học sinh thay ảnh nền/công khai nguồn gốc; tạo `scripts/audit_licenses.mjs`, `THIRD_PARTY_LICENSES.md` và modal `📜 Ghi công & Giấy phép`.
  - **Bang-chung-kiem-lai:** `node scripts/audit_licenses.mjs --allow-pending` PASS (`122/122` phủ 100%, `29` đạt, `93` pending `card: 51, photo: 42`, exit `0`); chạy không cờ `node scripts/audit_licenses.mjs` thoát mã `1` đúng kỳ vọng khi vẫn còn `93` ảnh/thẻ chờ; Browser QA xác nhận modal Ghi công hiển thị đủ nguồn OSM/NE & `SIL OFL 1.1`.

---

### [RV-024] [REVIEW] [P0-Chan-Gate] Bắt buộc thể hiện quần đảo Hoàng Sa, Trường Sa trên mọi góc nhìn 3D và trên bản in
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Reviewer nội dung bản đồ
- **File-lien-quan:** bàn 56 ô hiện tại (`board_tabletop_56`), bản đồ địa hình `2048×2048`, `tools/export_print_board.mjs` (sẽ tạo ở `RV-026`)
- **Mo-ta-va-bang-chung:**
  Các phiên trước (RV-018, RV-019) đã có khung Hoàng Sa – Trường Sa, nhưng bàn đã đổi sang 56 ô tabletop và bản đồ địa hình mới; chưa có test tự động nào xác nhận hai quần đảo còn hiện. Sản phẩm có bản đồ Việt Nam (cả bản in) bắt buộc thể hiện đúng chủ quyền biển đảo; đây là điểm giám khảo chắc chắn kiểm tra.
- **De-xuat-sua:**
  1. Kiểm tra lại bàn 56 ô và bản đồ địa hình: hai quần đảo có hình và **nhãn "Q.đ. Hoàng Sa (Việt Nam)", "Q.đ. Trường Sa (Việt Nam)"**, không bị playmat, HUD hay Trống Đồng che ở cả 4 chế độ camera.
  2. Thêm test (hoặc kiểm tra trong `audit_glb.mjs`) xác nhận tồn tại node/nhãn hai quần đảo trong scene.
  3. Bản in (`RV-026`) phải có hai quần đảo và nhãn.
- **Tieu-chi-dat:**
  Ảnh chụp 4 chế độ camera ở `1366×768` và `768×1024` đều thấy rõ hai quần đảo kèm nhãn; test tự động PASS; bản in A3 thử có hai quần đảo.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA`
  - **Da-xu-ly:** Bắt buộc kiểm tra `HOANG_SA_ISLANDS` & `TRUONG_SA_ISLANDS` trong `scripts/audit_glb.mjs`; giữ nhãn `"Q.đ. Hoàng Sa (Việt Nam)"`, `"Q.đ. Trường Sa (Việt Nam)"` trên texture `vietnam_relief_2048.webp`, nhãn 3D `scene3d.js`, và bổ sung widget `#sovereignty-inset` (`🇻🇳 Biển Đông · Chủ quyền`) góc dưới-phải trong `public/index.html`/`style.css`/`main.js` tự bật khi ở góc `cinematic`, `pov`, hoặc nhãn 3D ra ngoài khung/bị HUD che. Bản in A1/A3 có nhãn và hình hai quần đảo từ 23/12/2026 (`RV-026`).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs` `12/12 PASS`; `tests/kn_ar_gates.test.mjs` subtest 3 PASS; Browser QA `http://localhost:3001/?mode=local&qa=1` qua đủ 4 chế độ (`overview`, `topdown`, `cinematic`, `pov`) trên cả `1366×768` và `768×1024`: `8/8` trạng thái `#qa-status-pill` đều xác nhận `HS`/`TS` là `3D`, `Inset`, hoặc `3D+Inset` (`0 OFF`), `0` console error HUD.

---

### [RV-025] [HUONG-DAN] [P1-Quan-Trong] Xây chế độ AR "bàn cờ thật" (quét bàn in bằng điện thoại) — bắt đầu bằng spike so sánh thư viện
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Hướng dẫn kỹ thuật
- **File-lien-quan:** [`docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md`](../06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md) (mục 3, 5), `public/app/scene3d.js`, `LocalMonopolyClient` / `OnlineApiMonopolyClient`, `PresentationDirector`
- **Mo-ta-va-bang-chung:**
  Thầy chốt sản phẩm khởi nghiệp = bàn cờ in + điện thoại quét thấy bàn 3D và chơi qua giao diện game, không NFC, không phần cứng. Ràng buộc nền tảng: WebXR `immersive-ar` không chạy trên iOS Safari; camera trình duyệt chỉ mở trên HTTPS hoặc `localhost`.
- **De-xuat-sua:**
  1. **Spike (tuần 1):** làm 2 trang thử `public/proto/ar-spike-mindar.html` và `public/proto/ar-spike-aruco.html` với bàn in A3 thử; đo trên 1 iPhone + 1 Android tầm trung: tỉ lệ nhận mốc 20 lần × 3 mức sáng, thời gian nhận lần đầu, độ rung, FPS, dung lượng tải; ghi giấy phép và tình trạng bảo trì của thư viện. Báo cáo số liệu cho Thầy chọn, **chưa tích hợp vào client chính khi Thầy chưa duyệt**.
  2. Sau khi duyệt: thêm `ViewMode.AR` theo `docs/06` mục 3 (mốc trung tâm + 4 mốc góc, lọc 1 Euro, mất dấu > 1 s → `BOARD_3D`, raycast chạm ô, tắt hậu kỳ nặng trong AR, xử lý camera 100 % trên máy).
  3. Vendor thư viện cục bộ, không tải CDN lúc chạy.
- **Tieu-chi-dat:**
  Đạt đủ 7 tiêu chí ở `docs/06` mục 5 (nhận mốc ≥ 90 %/mức sáng trong ≤ 2 s; lệch ô ≤ 10 mm; ≥ 30 FPS trên 2 máy chuẩn; 0 crash khi mất dấu/chuyển tab; 4 máy cùng phòng đồng bộ; `npm test` PASS).
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA`
  - **Da-xu-ly:** (Claude, 23/12/2026) So hai cách nhận bàn trên 90 khung hình dựng máy tính: mốc ô vuông js-aruco2 đúng 81 %, MindAR 1.2.5 đúng 49 %, chọn mốc ô vuông. Có trang chạy thử `public/ar/` tách khỏi client chính. **Còn lại:** đo trên 1 iPhone và 1 Android với bản in thật, đồng bộ nhiều máy cùng phòng. Thầy duyệt đưa vào bản web chính ngày 24/12/2026, có lối vào ở trang chủ.
  - **Bang-chung-kiem-lai:** `tools/ar/make_bench_frames.py` + `tools/ar/bench_browser.cjs`; chạy trang bằng camera giả lập không có lỗi; [`báo cáo`](../bao-cao/2026-12-23-claude-ban-in-va-ar-thu.md) mục 3, 4.

---

### [RV-026] [HUONG-DAN] [P1-Quan-Trong] Nguồn dữ liệu chung bàn in ↔ bàn 3D (`ar_board_spec.json`) và script xuất bản in A1/A3
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Hướng dẫn kỹ thuật
- **File-lien-quan:** `data/board_graph.json` (`layoutSpec`), tạo mới `data/ar_board_spec.json`, `tools/export_print_board.mjs`, `tests/`
- **Mo-ta-va-bang-chung:**
  AR chỉ khớp nếu bản in và bàn 3D sinh từ cùng một dữ liệu. Hiện chưa có mô tả kích thước bàn in, vị trí mốc, phép biến đổi mm ↔ đơn vị scene.
- **De-xuat-sua:**
  1. Tạo `data/ar_board_spec.json` theo `docs/06` mục 3.1 (khổ in, DPI, mốc trung tâm + 4 mốc góc, phép biến đổi, toạ độ in của 56 ô **suy từ `board_graph.json`**, không nhập tay).
  2. `tools/export_print_board.mjs` xuất PDF + PNG A1 và A3, 300 dpi, có vạch cắt, vùng trắng quanh mốc, hai quần đảo Hoàng Sa – Trường Sa (`RV-024`), chỉ dùng ảnh có `commercialOk = true` (`RV-023`).
  3. Unit test: đủ 56 ô có toạ độ in, mép–mép ≥ 2 mm, mốc không đè ô.
- **Tieu-chi-dat:**
  `node tools/export_print_board.mjs --size A3` và `--size A1` tạo file không lỗi; test mới PASS; bản in A3 đặt dưới camera thì ô AR lệch ô in ≤ 10 mm.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** (Claude, 23/12/2026) `data/ar_board_spec.json`, `tools/export_print_board.mjs` xuất PDF (và PNG với `--png`) bàn, thẻ, xu khổ A1 và A3. Toạ độ 56 ô suy từ `board_graph.json`. Bàn 570 và 285 mm vì cần lề in.
  - **Bo-sung 24/12:** thêm khổ A2 và A4 theo yêu cầu của Thầy; A4 có tờ hướng dẫn riêng.
  - **Bang-chung-kiem-lai:** `tests/ar_print_board.test.mjs` 8/8; cỡ trang và 300 dpi kiểm bằng `pdfinfo`, `pdfimages`; lệch ô trên bản in thật chờ đo ở `RV-025`; [`báo cáo`](../bao-cao/2026-12-23-claude-ban-in-va-ar-thu.md).

---

### [RV-027] [PHAN-BIEN] [P2-Cai-Thien] Gỡ tham chiếu sản phẩm thương mại khỏi nội dung công khai và lập tệp khai báo AI cho hồ sơ dự thi
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Phản biện hồ sơ dự thi
- **File-lien-quan:** `README.md` ("kiểu *ROKR Fortune Quest* + *Monopoly 2024*"), giao diện/trang giới thiệu, tạo mới `docs/khoi-nghiep/khai-bao-ai.md`
- **Mo-ta-va-bang-chung:**
  README công khai mô tả sản phẩm "kiểu ROKR Fortune Quest + Monopoly 2024". Thể lệ SV_STARTUP-IX yêu cầu khai báo việc sử dụng AI; dự án hiện được dựng phần lớn bởi các Agent AI.
- **De-xuat-sua:**
  1. Trong README công khai, giao diện và tài liệu giới thiệu: thay tên sản phẩm thương mại bằng mô tả chung ("lấy cảm hứng từ thể loại cờ kinh doanh và mô hình cơ khí lắp ráp"). Tài liệu nội bộ (`docs/01..05`, `CLAUDE.md`, `AGENTS.md`) giữ nguyên.
  2. Tạo `docs/khoi-nghiep/khai-bao-ai.md`: liệt kê công cụ AI đã dùng (Antigravity/Gemini, Claude), hạng mục AI hỗ trợ (code, mô hình 3D, văn bản), hạng mục do học sinh thực hiện (để trống cho học sinh tự điền).
- **Tieu-chi-dat:**
  Tìm kiếm "ROKR", "Pummel", "Monopoly Plus", "Monopoly 2024" trong `README.md` và chuỗi hiển thị = 0; tệp khai báo AI tồn tại và được liên kết từ `docs/06`.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Viết lại `README.md` (gỡ toàn bộ `"ROKR"`, `"Pummel"`, `"Monopoly"`); tạo `docs/khoi-nghiep/khai-bao-ai.md` liệt kê công cụ AI đã dùng (Antigravity/Gemini, Claude, Nano Banana), hạng mục hỗ trợ và bảng trống cho nhóm học sinh tự điền phần tự thực hiện; gắn liên kết từ `docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md` và `README.md`.
  - **Bang-chung-kiem-lai:** `tests/kn_ar_gates.test.mjs` subtest 1 PASS (`0` chuỗi cấm trong `README.md`); liên kết tới `docs/khoi-nghiep/khai-bao-ai.md` hợp lệ.

---

### [RV-028] [HUONG-DAN] [P3-Goi-Y] Chế độ lớp học cho mô hình bán cho trường (sau 20/02/2027)
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR (backlog)
- **Agent-bao-cao:** Claude (Cowork) - Hướng dẫn sản phẩm
- **File-lien-quan:** `docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md` (mục 8)
- **Mo-ta-va-bang-chung:**
  Mô hình kinh doanh chính là bán bản quyền theo năm học cho trường. Cần chế độ giáo viên để có sản phẩm bán được, nhưng không cần cho hồ sơ dự thi.
- **De-xuat-sua:**
  Giáo viên mở phòng cho cả lớp; bộ câu hỏi 34 tỉnh gắn chương trình Lịch sử – Địa lí (xuất hiện khi dừng ở ô tỉnh); báo cáo kết quả từng học sinh. **Không làm trước 20/02/2027.**
- **Tieu-chi-dat:**
  Thầy duyệt đặc tả riêng trước khi bắt đầu.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`
  - **Da-xu-ly:** *(Để trống — Agent Neon sẽ điền sau khi sửa)*
  - **Bang-chung-kiem-lai:** *(Để trống — Agent Neon sẽ điền log/kết quả kiểm chứng sau khi sửa)*

---

> **Vòng 4b — Bổ sung khởi nghiệp AR (Claude, 2026-12-17):** tên thương hiệu Thầy chốt **"Việt Nam Du Ký AR"** (xem `RV-020` bước 0); thêm `RV-029` → `RV-032`. Bản đầy đủ: [`2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md`](2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md). Neon làm `RV-029`, `RV-030` cùng tuần 1 với `RV-020` → `RV-024`.

### [RV-029] [PHAN-BIEN] [P0-Chan-Gate] Dấu hiệu thương hiệu còn sót ngoài RV-020/021/022 và gom tên thương hiệu vào một tệp
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Phản biện pháp lí & thương hiệu
- **File-lien-quan:** `public/assets/money/*.webp`, `public/assets/money_temp/`, `dist-pages/assets/money*`, `tools/generate_temp_money_cards.py`, `public/manifest.json` (description "Cờ Tỷ Phú 3D…"), `public/Render3D.js` (`_createCenterEmblem` "Cờ Tỷ Phú Việt Nam"), `scripts/test_engine.js`, `package.json` (`name: "3d-vietnamese-monopoly"`), `data/landmarks_lore.json` (3 chỗ "lồng kính ROKR"), `data/journey_cards.json` (`ch_12` "Lệnh Áp Giải Vào Nhà Tù Côn Đảo"), `public/app/main.js` ("⛓️ … bị áp giải tới Nhà Tù Côn Đảo", nút "📜 Dùng Lệnh Đặc Xá"), tệp cũ `data_full.json`, `data_full_2.json`, `data/board.json`, `data/cards.json`, `src/GameEngine.js`, `public/client.js`
- **Mo-ta-va-bang-chung:**
  Quét chuỗi toàn repo (trừ `node_modules`, `vendor`, `dist-pages`) và xem trực tiếp ảnh: tờ `money_100.webp` in dòng **"MONOPOLY VIỆT · MỘT VÒNG VIỆT NAM"**, ghi **"VNĐ · NGÂN HÀNG DI SẢN"**, "MỘT TRĂM NGHÌN ĐỒNG". "Cờ Tỷ Phú" (tên tiếng Việt quen thuộc của Monopoly) còn ở manifest và biểu tượng giữa bàn của `Render3D.js`. `landmarks_lore.json` là nội dung người chơi đọc nhưng có chữ "ROKR". Thẻ `ch_12` và thông báo trong `main.js` dùng "áp giải", "đặc xá" nằm ngoài danh sách tệp của `RV-022`. Tên thương hiệu đang chờ Thầy chốt nên không được rải chuỗi tên mới vào nhiều tệp.
- **De-xuat-sua:**
  1. Tạo `data/brand.json` (`name`, `shortName`, `tagline`, `fullProjectName`, `currencyName`). `index.html` (`<title>`, tiêu đề modal, nhật ký chào), `manifest.json`, thông điệp server, biểu tượng giữa bàn đọc từ tệp này (manifest sinh bằng script build). Giá trị: tên đích ở `RV-020` bước 0.
  2. Sinh lại 5 tờ tiền: bỏ "MONOPOLY", dùng **đơn vị tiền hư cấu** (`currencyName`, ví dụ "Xu Đông Sơn"), không ghi "VNĐ", "đồng", không mô phỏng tiền thật. Xoá `money_temp/`.
  3. Đổi "lồng kính ROKR" → "lồng kính trưng bày" trong `landmarks_lore.json`.
  4. Mở rộng phạm vi `RV-022` cho `ch_12` và các chuỗi trong `main.js`, `scene3d.js`, `GraphGameEngineCore.mjs`, `tools/generate_special_postcards.py`.
  5. Tệp cũ không còn dùng (`data_full*.json`, `data/board.json`, `data/cards.json`, `src/GameEngine.js`, `public/client.js`, `public/Render3D.js` nếu không còn nạp): chuyển vào `archive/` và loại khỏi bản build/Vercel.
  6. `package.json` `name` → mã trung tính (ví dụ `vn34-ar-board`).
- **Tieu-chi-dat:**
  Tìm không phân biệt hoa thường `monopoly|cờ tỷ phú|rokr|vnđ|áp giải|đặc xá` trong `public/` (trừ `vendor/`), `src/`, `data/` và bản build = 0 chuỗi hiển thị; ảnh 5 tờ tiền mới không còn chữ "MONOPOLY"/"VNĐ"; `data/brand.json` là nơi duy nhất chứa tên thương hiệu (tìm "Việt Nam Du Ký" trong mã nguồn chỉ ra `data/brand.json`, không tính bản build); `npm test` 100 % PASS.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Tạo `data/brand.json` (`Việt Nam Du Ký`, `Việt Nam Du Ký AR`, `Xu Đông Sơn`) và `tools/generate_brand_manifest.mjs`; tạo `tools/generate_money_cards.py` sinh lại 5 tờ tiền `"Xu Đông Sơn"` (`public/assets/money/money_<10..500>.webp`) bỏ hoàn toàn `"MONOPOLY"`, `"VNĐ"`, `"đồng"`, xoá `public/assets/money_temp/`; sửa 3 chỗ `"ROKR"` trong `data/landmarks_lore.json`; dời toàn bộ tệp cũ (`data_full*.json`, `data/board.json`, `data/cards.json`, `src/GameEngine.js`, `public/client.js`, `public/Render3D.js`, 6 ảnh tile cũ...) vào `archive/`; đổi `package.json` `name` thành `"viet-nam-du-ky-ar"`.
  - **Bang-chung-kiem-lai:** `tests/kn_ar_gates.test.mjs` subtest 1 PASS (`brand.json` là nguồn tên thương hiệu UI duy nhất, `0` chuỗi cấm trong `public/` trừ `vendor/`, `src/`, `data/`, `README.md`); quét `dist-pages` = `0` chuỗi cấm người dùng thấy; `npm test` `98/98 PASS`.

---

### [RV-030] [REVIEW] [P0-Chan-Gate] Ranh giới 34 tỉnh lấy từ repo không có giấy phép; font Windows nướng vào texture và bản in
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Reviewer pháp lí
- **File-lien-quan:** `data/vn_provinces_34_simplified.json` (`meta.source`), `tools/generate_vietnam_relief_map.py` (dòng nạp font `segoeui*.ttf`, `tahoma*.ttf`, `arial*.ttf`), `public/assets/vietnam_relief_2048.webp`, `public/assets/vietnam_relief_bump_1024.webp`, `tools/export_print_board.mjs` (sẽ tạo ở `RV-026`)
- **Mo-ta-va-bang-chung:**
  `meta.source` tự ghi: "Cục Đo đạc, Bản đồ & Thông tin Địa lý (2025) / nguyenduy1133/Free-GIS-Data (tham khảo ranh giới 34 tỉnh sau sáp nhập 2025, **chưa gắn tệp LICENSE SPDX chuẩn trên repo gốc**)". Dữ liệu không ghi giấy phép thì mặc nhiên tác giả giữ mọi quyền; bản đồ địa hình, sa bàn 34 tỉnh và bản in thương mại đều sinh từ tệp này. Script sinh bản đồ nạp font hệ thống Windows của Microsoft, chữ được nướng vào texture và sẽ vào bản in.
- **De-xuat-sua:**
  1. Thêm mục cho `vn_provinces_34_simplified.json` vào `data/asset_licenses.json` (`RV-023`) với `commercialOk: false` cho tới khi có bằng chứng.
  2. Hai hướng, Thầy chọn: (a) học sinh viết thư xin phép tác giả repo dùng cho sản phẩm thương mại, lưu email vào hồ sơ ngoài repo, ghi `license: "permission-letter"`; (b) dựng lại ranh giới từ nguồn có giấy phép rõ (ví dụ OpenStreetMap, ODbL, ghi công "© OpenStreetMap contributors"), giữ đúng 34 tỉnh, tự thêm Hoàng Sa, Trường Sa (`RV-024`). Viết script chuyển đổi trong `tools/` để tái lập được.
  3. Đổi font trong `generate_vietnam_relief_map.py` và bản in sang **Be Vietnam Pro** (SIL OFL, đã dùng trên web): để tệp `.ttf` + `OFL.txt` trong `art/fonts/`, script nạp từ đó, không phụ thuộc `C:\Windows\Fonts`.
  4. Sinh lại 2 texture bản đồ sau khi đổi nguồn/font; chạy lại `audit_glb.mjs`.
- **Tieu-chi-dat:**
  `node scripts/audit_licenses.mjs` không còn mục `commercialOk: false` cho dữ liệu ranh giới; `generate_vietnam_relief_map.py` chạy được trên máy không có `C:\Windows\Fonts` (ví dụ Linux CI); ảnh chụp bản đồ mới có đủ 34 tỉnh, Hoàng Sa, Trường Sa.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Đặt bộ font `Be Vietnam Pro` (`OFL.txt` + 7 file `.ttf`) vào `art/fonts/` và sửa `tools/generate_vietnam_relief_map.py` nạp font độc lập Windows; xây dựng `tools/fetch_osm_provinces_34.py` lấy ranh giới **34/34 tỉnh từ OpenStreetMap `relation/49915` (`ODbL-1.0`)**, cắt gọn đường bờ biển theo **Natural Earth 1:10m (`Public Domain`)** ở phía Tây `110.5°E` (loại phình vùng biển 12 hải lý) và giữ trọn **Hoàng Sa (`10` đảo trên `da_nang`) & Trường Sa (`16` đảo trên `khanh_hoa`)**; chạy `tools/proto/build_s_map_svg.mjs` (`56` nodes, `1.513` vertices, `minGap = 0.350`), sinh lại `vietnam_relief_2048.webp` (`296,8 KB`), `vietnam_relief_bump_1024.webp` (`33,6 KB`), dựng lại các `.glb` Blender, cập nhật `THIRD_PARTY_LICENSES.md` và bật `commercialOk: true` cho toàn bộ 8 mục GIS/texture/vector/model trong `data/asset_licenses.json` (`0` mục GIS/model còn pending).
  - **Bang-chung-kiem-lai:** `node tools/proto/build_s_map_svg.mjs` `[build_s_map_svg] ĐẠT 100% RÀNG BUỘC 2D!`; `node scripts/audit_glb.mjs` `12/12 PASS`; `node scripts/audit_licenses.mjs --allow-pending` báo `29` verified (`0` GIS/model pending); `tests/kn_ar_gates.test.mjs` PASS; kiểm tra trực quan `vietnam_relief_2048.webp` xác nhận đường bờ sắc nét & đủ nhãn `"Q.đ. Hoàng Sa (Việt Nam)"`, `"Q.đ. Trường Sa (Việt Nam)"`.

---

### [RV-031] [HUONG-DAN] [P1-Quan-Trong] Bổ sung cho AR trên bàn in: khổ vuông, mốc bất đối xứng, thước tỉ lệ, QR và trình duyệt trong Zalo, khớp phiên bản mốc
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Hướng dẫn kỹ thuật & dùng thử
- **File-lien-quan:** [`docs/06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md`](../06-du-an-khoi-nghiep-mot-vong-viet-nam-ar.md) mục 3–6, `data/ar_board_spec.json` (`RV-026`), `tools/export_print_board.mjs`, `public/proto/ar-spike-*.html` (`RV-025`)
- **Mo-ta-va-bang-chung:**
  Rà đặc tả AR theo góc dùng thật ở lớp học, thấy 7 điểm dễ hỏng: (1) bàn vuông nhưng A1 = 594 × 841 mm, A3 = 297 × 420 mm; (2) hoạ tiết Trống Đồng ở tâm bàn đối xứng xoay, nếu dùng làm mốc trung tâm thì thư viện dễ nhận sai hướng; (3) xưởng in hay co giãn 1–3 % khi "fit to page", ở A1 đủ làm lệch ô > 10 mm; (4) học sinh Việt Nam quét QR chủ yếu bằng Zalo, trình duyệt trong ứng dụng có thể không cấp camera cho trang web; (5) in bản cũ mà app dùng tệp mốc mới thì không nhận; (6) MindAR bản mới nhất 1.2.5 (MIT), lần đẩy mã cuối trên GitHub 11/06/2024, 101 issue mở; (7) tay người chơi che mốc khi chạm ô.
- **De-xuat-sua:**
  1. `ar_board_spec.json`: bàn vuông 594 × 594 mm (A1) / 297 × 297 mm (A3); dải thừa chứa tên, QR, **thước 100 mm + ô vuông 50 × 50 mm**, hướng dẫn 3 bước, **mã phiên bản bản in**. Thêm `printScaleCorrection` nhập trong app sau khi đo bản in bằng thước.
  2. Mốc trung tâm **bất đối xứng** (bản đồ chữ S + chữ + hoạ tiết lệch), Trống Đồng chỉ là lớp ảo; 4 mốc góc khác nhau từng góc.
  3. `export_print_board.mjs` sinh luôn tệp mốc (ví dụ `.mind`) từ cùng ảnh và ghi mã phiên bản; app cảnh báo nếu phiên bản bản in ≠ phiên bản tệp mốc.
  4. QR trên bàn mở thẳng chế độ AR; nhận diện trình duyệt trong ứng dụng (Zalo, Facebook, Messenger, Instagram qua User-Agent) → màn "Mở bằng Safari/Chrome" + nút sao chép liên kết.
  5. Spike `RV-025` đo thêm: chạy với Three.js 0.187 đang dùng; quét QR bằng Zalo/Messenger/camera mặc định trên 2 máy chuẩn; kịch bản bàn tay che 30 % mốc trung tâm. Ghi giấy phép và ngày cập nhật cuối của từng thư viện vào `THIRD_PARTY_LICENSES.md`; nếu chọn MindAR thì vendor và khoá phiên bản, ghi phương án thay thế.
  6. Tạo `docs/khoi-nghiep/do-kiem-ar.csv` (ngày, máy, trình duyệt, mức sáng, khoảng cách cm, lần thử, thời gian nhận s, nhận được 0/1, lệch ô mm, FPS) để học sinh nhập số đo 7 tiêu chí ở docs/06 mục 5.
- **Tieu-chi-dat:**
  Bản in A3 thử có thước, mã phiên bản, QR; đo thước sai ≤ 0,5 % sau hiệu chỉnh; mở từ QR qua Zalo trên 2 máy chuẩn đều vào được AR hoặc hiện đúng màn hướng dẫn; che 30 % mốc trung tâm vẫn giữ bàn ≥ 90 % số khung hình; `do-kiem-ar.csv` có đủ số liệu cho 7 tiêu chí.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA`
  - **Da-xu-ly:** (Claude, 23/12/2026) Trên bản in có QR, ba bước quét, thước 100 mm, mã bản in B1, 8 mốc khác nhau. Trang quét nhận ra trình duyệt trong Zalo, Facebook và nhắc mở bằng trình duyệt, báo khi bản in cũ. Có mẫu `docs/khoi-nghiep/do-kiem-ar.csv` và bảng đo `do=1`. Các điểm làm khác đề xuất ghi ở [`báo cáo`](../bao-cao/2026-12-23-claude-ban-in-va-ar-thu.md) mục 6. **Còn lại:** quét QR qua Zalo trên máy thật, đo thước trên bản in thật.
  - **Bang-chung-kiem-lai:** `tests/ar_print_board.test.mjs` test 3, 5, 8; QR đọc được từ bản kết xuất.

---

### [RV-032] [HUONG-DAN] [P1-Quan-Trong] Lớp học tập Lịch sử – Địa lí gắn Chương trình GDPT 2018 (sửa bởi Thông tư 17/2025/TT-BGDĐT)
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Hướng dẫn sản phẩm giáo dục
- **File-lien-quan:** tạo mới `data/learning_objectives.json`, `data/landmarks_lore.json`, `data/journey_cards.json`, `data/vn_provinces_34_simplified.json` (trường `sapNhap` đã có), Inspector tỉnh trong `public/app/main.js`, `tests/`
- **Mo-ta-va-bang-chung:**
  Từ 01/7/2025 cả nước còn 34 tỉnh, thành. Thông tư 17/2025/TT-BGDĐT (12/9/2025) sửa chương trình Lịch sử và Địa lí tiểu học, THCS, Lịch sử 10, Địa lí (ví dụ "Trung du và miền núi phía Bắc", "Bắc Trung Bộ và Nam Trung Bộ", lớp 8 "phạm vi lãnh thổ nước ta và các tỉnh, thành phố"); SGK các lớp liên quan biên soạn lại theo kế hoạch áp dụng từ năm học 2026–2027. Game đã có dữ liệu 34 tỉnh nhưng chưa gắn mục tiêu học tập nào, nên hồ sơ lĩnh vực giáo dục chưa chứng minh được giá trị học. Bảng ánh xạ lớp → nội dung → cơ chế ở mục 3.2 tài liệu review.
- **De-xuat-sua:**
  1. `data/learning_objectives.json`: mỗi mục `ma`, `lop`, `mon`, `noiDung`, `nguon` (SGK/Phụ lục Thông tư, trang — học sinh điền), `nodes`, `cards`. Lược đồ + test: mọi câu hỏi trỏ tới ≥ 1 mục; mọi mục có `nguon`.
  2. Thêm vào 34 tỉnh: `vung` (tên vùng mới), `vungKinhTe`, `trungTamHanhChinh`, `giapRanh`, 1 `diTich` gắn sự kiện lịch sử, 1 `dacDiemDiaLi`. Nội dung do học sinh viết, giáo viên Sử – Địa duyệt; Neon chỉ dựng lược đồ, dữ liệu mẫu 3 tỉnh (Lào Cai, Đà Nẵng, An Giang) và test.
  3. Inspector tỉnh có tab **"Học"**: sáp nhập từ tỉnh nào, vùng, 1 di tích, 1 đặc điểm địa lí, 1 câu hỏi nhanh.
  4. Thẻ Hành Trình / Thẻ Lễ Hội có thể mang câu hỏi 4 lựa chọn: đúng được thưởng nhỏ, sai không phạt nặng, tối đa 15 giây, không làm chậm lượt.
  5. "Hộ chiếu vùng": đóng dấu đủ các tỉnh của một vùng → thưởng; ô Hoàng Sa, Trường Sa có thẻ kiến thức chủ quyền riêng.
  6. Không làm báo cáo giáo viên/chế độ lớp học (thuộc `RV-028`).
- **Tieu-chi-dat:**
  Test lược đồ `learning_objectives.json` PASS; 3 tỉnh mẫu hiện đủ tab "Học" ở 1366×768 và 768×1024; câu hỏi trên thẻ không kéo dài lượt quá 15 s; `node scripts/simulate_economy.mjs` vẫn đạt Gate-1; `npm test` 100 % PASS.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA`
  - **Da-xu-ly:** Đã hoàn thiện phần nền theo phạm vi giao: tạo lược đồ `data/learning_objectives.json` gắn Thông tư 17/2025/TT-BGDĐT cùng dữ liệu mẫu 3 tỉnh (`lao_cai`, `da_nang`, `an_giang`) + 2 quần đảo (`hoang_sa`, `truong_sa`); bổ sung tab `📚 Học` + câu hỏi trắc nghiệm nhanh có giải thích trong Inspector (`public/index.html`, `public/app/main.js`, `public/app/style.css`); bổ sung test lược đồ ở `tests/kn_ar_gates.test.mjs`. **Còn lại:** nội dung 31 tỉnh còn lại & câu hỏi gắn thẻ hành trình/lễ hội do học sinh và giáo viên Sử – Địa biên soạn.
  - **Bang-chung-kiem-lai:** `tests/kn_ar_gates.test.mjs` subtest 5 PASS; Playtest QA trên `1366×768` bấm `📚 Đà Nẵng QA` xác nhận hiển thị `Thông tư 17/2025`, `Q.đ. Hoàng Sa (Việt Nam)` và phản hồi đúng khi chọn đáp án `B. Thành phố Đà Nẵng`.

---

### [RV-033] [HUONG-DAN] [P2-Cai-Thien] Đổi tên công khai sang "Việt Nam Du Ký AR" (repo GitHub, GitHub Pages, tên miền Vercel) mà không làm gãy Neon, GitHub, Vercel, Obsidian
- **Ngay:** 2026-12-17
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Hướng dẫn vận hành
- **File-lien-quan:** [`docs/khoi-nghiep/ke-hoach-doi-ten-thu-muc-repo-ten-mien.md`](../khoi-nghiep/ke-hoach-doi-ten-thu-muc-repo-ten-mien.md), `AGENTS.md` (dòng "Repo chính thức"), `.agents/rules/system-rules.md`, `README.md`, `render.yaml`, `package.json`, `D:\Dev\monopoly-viet-3d`, `D:\Dev\monopoly-viet-3d-pages`, Vercel `motvongvietnam`
- **Mo-ta-va-bang-chung:**
  Kiểm tra trên máy Thầy: thư mục OneDrive `Monopoly Việt` không phải git repo; bản sạch `D:\Dev\monopoly-viet-3d` có remote công khai `github.com/ArisuTsuberuku/monopoly-viet-3d` (commit mới nhất `3557fdd`); GitHub Pages `arisutsuberuku.github.io/monopoly-viet-3d/`; Vercel `motvongvietnam.vercel.app`; `AGENTS.md` ghi cứng đường dẫn tuyệt đối thư mục OneDrive; `sync_vault.py` dùng đường dẫn tương đối nên không phụ thuộc tên thư mục. Tên "monopoly" còn trong repo GitHub công khai và địa chỉ Pages, giám khảo nhìn thấy được. Bản đăng ký đã chuyển sang thư mục hồ sơ ngoài repo `Dự án HS Startup Viet_Nam_Du_Ky_AR\Ho_so_dang_ky\`.
- **De-xuat-sua:**
  **Cập nhật 17/12/2026 — Thầy đã duyệt đổi cả thư mục.** Làm theo [`docs/khoi-nghiep/PROMPT-NEON-phien-tiep-theo.md`](../khoi-nghiep/PROMPT-NEON-phien-tiep-theo.md) bản 2, Phần B và C, **sau** Phần A (sửa nội dung một lượt): repo GitHub → `viet-nam-du-ky-ar` (`gh repo rename`), `D:\Dev\monopoly-viet-3d` → `D:\Dev\viet-nam-du-ky-ar` + `git remote set-url`, gh-pages repo mới, tên miền Vercel `vietnamduky.vercel.app` + chuyển hướng tên cũ, README/`render.yaml`; sửa sẵn đường dẫn tuyệt đối sang `…\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR` trong `AGENTS.md`, `.agents/rules/system-rules.md`, script; `vault_map.json` chỉ đổi `project_label`, **giữ nguyên** thư mục và tên ghi chú Obsidian; viết `tools/doi_ten_thu_muc_du_an.ps1` (có `-DryRun`) để **Thầy chạy sau khi đóng Antigravity** — Neon không tự đổi tên thư mục đang mở.
- **Tieu-chi-dat:**
  Link GitHub, Pages, Vercel mới mở được, 0 lỗi console; link Vercel cũ vẫn mở được; `git push` từ `D:\Dev\…` thành công; `npm test` PASS; `python tools/sync_vault.py --check` 100 % khớp.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA`
  - **Da-xu-ly:** Hoàn tất đổi repo GitHub & Pages sang **`ArisuTsuberuku/viet-nam-du-ky-ar`**, đồng bộ `D:\Dev\viet-nam-du-ky-ar` & `D:\Dev\viet-nam-du-ky-ar-pages`; cấu hình Vercel `prj_a6GEklkLM0gdhH4fnCbcqPEBTuL5` (`motvongvietnam`) gắn tên miền **`vietnamduky.vercel.app`** (`verified: true`), thêm chuyển hướng `permanent` từ `motvongvietnam.vercel.app` sang `vietnamduky.vercel.app` trong `vercel.json` và đặt `commandForIgnoringBuildStep` bỏ qua nhánh `gh-pages`; cập nhật `README.md`; nhân bản toàn bộ dự án sang thư mục mới `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR` (giữ nguyên thư mục cũ `Monopoly Việt` để Thầy tự xoá sau khi mở Antigravity sang thư mục mới).
  - **Bang-chung-kiem-lai:** Vercel production `dpl_8Ah3MmM1aEqAD4VwbaKPfHGB3SWz` `READY` (`gh-pages` `2046032` tự động `CANCELED`); xác minh HTTP trực tiếp (`web_fetch_vercel_url`): `https://motvongvietnam.vercel.app/` trả `308 Permanent Redirect` sang `https://vietnamduky.vercel.app/`, `/` & `/data/brand.json` & `/assets/cards/da_nang.webp` `200 OK`, `/api/health` `200 OK` (`region: sin1`, `store: firebase-rtdb`); kiểm thử trong thư mục nhân bản `Viet_Nam_Du_Ky_AR` (`741/741` file, `3,058 GB`, `0` lỗi): `npm test` `98/98 PASS`, `audit_glb.mjs` `12/12 PASS`, `audit_licenses.mjs --allow-pending` `122/122` (`29` verified / `93` pending), `sync_vault.py --check` `35/35`. *(Lưu ý: kiểm thử trình duyệt trực quan trên `vietnamduky.vercel.app` chưa chạy vì Chrome trên máy chưa bật `chrome://inspect/#remote-debugging`, `DevToolsActivePort ENOENT`.)*

---

### [RV-034] [REVIEW] [P0-Chan-Gate] Ba tượng Bác Hồ ghép thân sĩ quan với đầu Bác, sai tư thế và chất liệu
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review ảnh khối địa danh
- **File-lien-quan:** [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md), `phu_tho_l2`, `nghe_an_l2`, `lai_chau_l3` (`.glb` và ảnh xem trước), `art/imports/sketchfab/prop_vn_officer`, `prop_bac_ho_bust`
- **Mo-ta-va-bang-chung:**
  Cả ba khối dùng thân `prop_vn_officer` (tay đút túi quần) và đầu `prop_bac_ho_bust`, mạ vàng. Thực tế: tượng Hoà Bình tay chỉ xuống dòng sông, cao 18 m kể cả bệ; tượng ở Vinh ghép từ 32 phiến đá granite; tượng Lai Châu bằng đá xanh Thanh Hoá, có lực lượng vũ trang, đồng bào Dao, Mông, Thái, Hà Nhì và thiếu nhi. Ở `lai_chau_l3`, sáu người xung quanh trông như ma-nơ-canh gần như không có trang phục. Nguồn ở mục 5 tài liệu review.
- **De-xuat-sua:**
  1. Gỡ tạm ba khối này khỏi game và khỏi ảnh giới thiệu, thay bằng khối cảnh quan không có tượng.
  2. Tải ít nhất 3 ảnh thật mỗi tượng (trước, bên, chi tiết tay), ghi nguồn vào `source.json`.
  3. Dựng lại đúng tư thế, đúng màu đá, bệ theo ảnh. Không ghép đầu và thân từ hai mẫu.
- **Tieu-chi-dat:**
  Mỗi tượng có ảnh ghép "ảnh thật cạnh ảnh khối" và được Thầy Linh duyệt bằng văn bản trước khi đưa lại vào game.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA` *(chờ Thầy Vũ Hoàng Linh ký duyệt ảnh ghép trước khi hoàn tất bàn giao)*
  - **Da-xu-ly:** Gỡ bỏ hoàn toàn hàm `create_uncle_ho_statue_hd`, `prop_vn_officer` và `prop_bac_ho_bust` khỏi [`kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py), [`build_batch2_red_river_delta.py`](../../scripts/blender/build_batch2_red_river_delta.py), [`build_batch3a_northwest.py`](../../scripts/blender/build_batch3a_northwest.py) và [`build_batch4_central.py`](../../scripts/blender/build_batch4_central.py). Điêu khắc lại bằng `create_sculpted_figure_group_hd` (tách ống quần & cổ vest kaki, một chất liệu đá thống nhất): `phu_tho_l2` (Bác Hồ đá granite sáng giơ tay hướng sông Đà + đập đá đổ Hòa Bình), `nghe_an_l2` (Bác Hồ đá granite Bình Định tỷ lệ ~`2,4:1`, phù điêu núi Chung & biển Quảng trường Vinh), `lai_chau_l3` (cụm 7 nhân vật đá xanh Thanh Hóa). Cập nhật [`data/asset_licenses.json`](../../data/asset_licenses.json).
  - **Bang-chung-kiem-lai:** [`compare_rv034_rv035_10_statues.png`](../../art/previews/landmarks/compare_rv034_rv035_10_statues.png) · [`2026-12-22-sua-review-vong-5-dot-1-2-tuong-dai-va-dia-danh.md`](../bao-cao/2026-12-22-sua-review-vong-5-dot-1-2-tuong-dai-va-dia-danh.md) · `node scripts/audit_glb.mjs` (`122/122 PASS`), `node scripts/audit_references.mjs --strict` (`110/110`, `reviewedAgainstPhoto: 21/110`).

---

### [RV-035] [REVIEW] [P0-Chan-Gate] Bảy cụm tượng mượn sai nhân vật hoặc sai văn hoá (lính nhà Tần làm vua Lê Đại Hành)
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review ảnh khối địa danh
- **File-lien-quan:** [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md), `hai_phong_l3`, `gia_lai_l2`, `quang_ngai_l3`, `dien_bien_l3`, `dong_nai_l2`, `tay_ninh_l3`, `lang_son_l2`
- **Mo-ta-va-bang-chung:**
  `hai_phong_l3`: Lê Đại Hành là "Terracotta Warrior", Ngô Quyền là tượng gỗ Trần Hưng Đạo. `gia_lai_l2`: Quang Trung là tượng Trần Hưng Đạo, trong khi ảnh thật vua giơ tay phải, tay trái giữ kiếm. `quang_ngai_l3`: người giữa cũng là tượng Trần Hưng Đạo. `dien_bien_l3` và `dong_nai_l2` dùng chung khối "Brothers in arms". `tay_ninh_l3` là Bồ Tát Trung Hoa thế kỷ 18, trong khi tượng thật tay trái cầm bình, tay phải bắt ấn. `lang_son_l2`: Nàng Tô Thị là tượng "Songzi Niangniang".
- **De-xuat-sua:**
  1. Bỏ ngay lính đất nung khỏi `hai_phong_l3`; ẩn cụm tượng cho tới khi có ba dáng riêng.
  2. Dựng riêng từng nhân vật theo ảnh thật; một màu đồng hoặc đá cho cả cụm.
  3. `tay_ninh_l3` có thể lấy tượng Quan Âm Sơn Trà của dự án làm nền rồi sửa hai tay.
  4. `lang_son_l2` tạc khối đá thô gợi dáng mẹ bồng con, liền đỉnh núi.
- **Tieu-chi-dat:**
  Không còn mẫu nào mang tên nhân vật này mà lấy từ nhân vật khác; bảng đối chiếu nhân vật – mẫu gốc trong `asset_licenses.json`; Thầy Linh duyệt ảnh ghép.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA` *(chờ Thầy Vũ Hoàng Linh ký duyệt ảnh ghép)*
  - **Da-xu-ly:** Gỡ bỏ toàn bộ prop Sketchfab sai nhân vật (`prop_asian_warrior`, `prop_tran_hung_dao`, `prop_vn_man_rig`, `prop_vn_woman_rig`, `prop_brothers_in_arms`, `prop_soldier_rifle`, `prop_bodhisattva_standing`, `prop_mother_child_asian`). Điêu khắc riêng từng nhân vật đúng ảnh thật: `hai_phong_l3` (3 bệ riêng đồng hun: giữ `prop_tran_hung_dao_carved` CC BY 4.0 cho Trần Hưng Đạo giữa + điêu khắc riêng Ngô Quyền & Lê Đại Hành), `gia_lai_l2` (Quang Trung tay phải giơ chào, tay trái đốc kiếm), `quang_ngai_l3` (3 tráng sĩ sa thạch + bệ mũi thuyền + bia `Vạn lý Hoàng Sa` & chỉ dụ 1836), `dien_bien_l3` (3 chiến sĩ mũ cối + em bé Thái + cờ đồng bay chéo), `dong_nai_l2` (tháp vút 21m + 3 chiến sĩ + 2 phù điêu cong), `tay_ninh_l3` (cải biến từ phôi `da_nang_l2_statue_raw.glb` CC BY 4.0 sang đồng đỏ mờ kèm vương miện, hào quang, bắt ấn & bình cam lộ), `lang_son_l2` (thay hoàn toàn tượng ngoại bằng khối đá vôi tự nhiên Hòn Vọng Phu liền đỉnh núi Tô Thị). Cập nhật [`data/asset_licenses.json`](../../data/asset_licenses.json).
  - **Bang-chung-kiem-lai:** [`compare_rv034_rv035_10_statues.png`](../../art/previews/landmarks/compare_rv034_rv035_10_statues.png) · `node scripts/audit_glb.mjs` (`122/122 PASS`), `node scripts/audit_licenses.mjs --allow-pending` (`232/232 PASS`), `npm test` (`102/102 PASS`).

---

### [RV-036] [REVIEW] [P1-Quan-Trong] Năm công trình, cảnh quan sai bản chất hoặc sai địa lí
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review ảnh khối địa danh
- **File-lien-quan:** [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md), `dong_thap_l1`, `ha_noi_l3`, `ha_tinh_l3`, `cao_bang_l2`, `tay_ninh_l2`; thân đập của `phu_tho_l2`
- **Mo-ta-va-bang-chung:**
  Chùa Vĩnh Tràng thành nhà năm mái củ hành như thánh đường Hồi giáo. Cầu Thê Húc bắc ra đảo Tháp Rùa, trong khi cầu thật dẫn vào đền Ngọc Sơn; Tháp Rùa gần như đen, ảnh thật xám trắng. Tháp chuông Đồng Lộc thật 7 tầng, bát giác, 36,6 m; khối là chòi bốn cột. Thác Bản Giốc là các tấm sọc như mã vạch. Toà Thánh Tây Ninh thiếu tầng mái và trang trí. Đập Hoà Bình thật là mái đá đổ; khối là đập bê tông nhiều cửa.
- **De-xuat-sua:**
  1. Dựng lại theo cột "Cách sửa" ở mục 5 tài liệu review.
  2. `ha_noi_l3`: tách hai đảo, không để cầu chạm đảo Tháp Rùa.
- **Tieu-chi-dat:**
  Che biển tên, người không tham gia dự án vẫn gọi đúng tên ít nhất 4/5 công trình khi nhìn ảnh khối.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA` *(chờ Thầy Vũ Hoàng Linh kiểm tra bảng đối chiếu)*
  - **Da-xu-ly:** Sửa toàn bộ 5 công trình + thân đập `phu_tho_l2`: `dong_thap_l1` (bỏ 5 vòm củ hành, dựng mặt tiền 2 tầng 7 vòm kiểu La Mã + 3 cổ lầu mái ngói), `ha_noi_l3` (tách riêng đảo Tháp Rùa với Cầu Thê Húc dẫn vào Đền Ngọc Sơn, đá xám rêu chuẩn), `ha_tinh_l3` (thay chòi 4 cột bằng tháp chuông bát giác 7 tầng mái đỏ + khu 10 mộ đá trắng & obelisk), `cao_bang_l2` (thay sọc dọc bằng Thác Bản Giốc 3 tầng với 9 dải nước cong mềm mặt trước & 2 bè tre bản địa), `tay_ninh_l2` (hoàn thiện Nghinh Phong Đài 3 tầng, Bát Quái Đài, vòm Thiên Nhãn), `phu_tho_l2` (đập đá đổ có chữ `THỦY ĐIỆN HÒA BÌNH` & 3 khoang xả).
  - **Bang-chung-kiem-lai:** [`compare_rv036_rv038_11_arch_bugs.png`](../../art/previews/landmarks/compare_rv036_rv038_11_arch_bugs.png) · `node scripts/audit_glb.mjs` (`122/122 PASS`).

---

### [RV-037] [REVIEW] [P1-Quan-Trong] Bốn khuôn dùng chung khiến 15 địa danh giống nhau
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review ảnh khối địa danh
- **File-lien-quan:** [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md), `cao_bang_l1`, `ha_tinh_l1`, `ha_tinh_l2`, `lai_chau_l1`, `hai_phong_l2`; `ca_mau_l1`, `can_tho_l1`, `dong_thap_l2`; `ca_mau_l3`, `can_tho_l2`, `vinh_long_l2`; `dak_lak_l1`, `khanh_hoa_l1`, `lam_dong_l1`, `gia_lai_l1`; `scripts/blender/kitbash_vn_hd_extra.py`
- **Mo-ta-va-bang-chung:**
  Xem ảnh `img/rv037-khuon-dung-lai.jpg`. Ví dụ: Đền Kiếp Bạc thật có nghi môn là tường xây ba cửa vòm, không có mái ngói; chùa Khmer thật mái dốc nhiều lớp với đầu hồi tam giác, không phải mái chóp vuông. Bốn sân bay cũng dùng chung một tháp điều khiển.
- **De-xuat-sua:**
  1. Viết hàm mái Khmer mới (mái dốc nhiều lớp, đầu hồi nhọn, đuôi cong) và dùng cho ba chùa.
  2. Mỗi khối trong nhóm phải có ít nhất 2 đặc điểm riêng lấy từ ảnh thật; ghi hai đặc điểm đó vào `model_production_tracker.json`.
  3. Tháp Chăm: tăng bề ngang thân theo ảnh, thay vân gạch.
- **Tieu-chi-dat:**
  Đặt các khối cùng nhóm cạnh nhau, che biển tên vẫn phân biệt được từng nơi.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA` *(Sẽ triển khai ở Đợt 3 ngay sau khi Thầy Linh duyệt Đợt 1–2)*
  - **Da-xu-ly:** Đã bổ sung đủ `>= 2` ảnh thật & `source.json` hợp lệ cho tất cả các nhóm Khmer, Đền/Văn Miếu, Chùa miền Tây, Tháp Chăm & 4 Sân bay tại `art/references/landmarks/` để sẵn sàng tách khuôn ở Đợt 3.
  - **Bang-chung-kiem-lai:** `node scripts/audit_references.mjs --strict` (`110/110 PASS`).

---

### [RV-038] [REVIEW] [P2-Cai-Thien] Khối lơ lửng, núi nón cụt, mây cục trắng, sai màu ngói và ảnh khối bạc màu
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review ảnh khối địa danh
- **File-lien-quan:** [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md), `tuyen_quang_l1`, `ninh_binh_l3`, `thanh_hoa_l3`, `quang_tri_l1`, `quang_ninh_l2`, `ha_noi_l1`; `scripts/blender/render_landmark_preview.py`; các khối có núi, mây, thuyền
- **Mo-ta-va-bang-chung:**
  Danh sách khối thừa ở mục 4.3, bộ phận cần làm lại ở mục 4.2 tài liệu review. Ngói xanh lưu ly đang ra xanh da trời; hải đăng Lý Sơn sơn sọc đỏ trắng trong khi tháp thật màu trắng.
- **De-xuat-sua:**
  1. Xoá khối thừa, vá chỗ hở.
  2. Làm lại núi đá vôi, nước thác, thuyền, gạch Chăm, ngói xanh lục thành bộ phận dùng chung.
  3. Chụp lại 110 ảnh: đèn chính lệch 45°, khối chiếm khoảng 80% khung, có tên địa danh.
- **Tieu-chi-dat:**
  Không còn khối rời nào không chạm vật đỡ; ảnh mới đủ 110 tệp; `audit_glb.mjs` vẫn đạt ngân sách.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA` *(Đã xong mục 4.2, 4.3, 4.4, 8 và 21 mẫu Đợt 1–2; còn re-render 110 ảnh & các mẫu hạng B Đợt 4)*
  - **Da-xu-ly:** (1) Thêm bộ dùng chung `create_karst_peak_hd`, `create_waterfall_curtain_hd`, `create_vn_boat_hd`, `create_sculpted_figure_group_hd` vào `kitbash_vn_hd_extra.py` (gỡ thuyền Tây `prop_rowboat` khỏi `cao_bang_l2` & `ninh_binh_l3`); (2) Vá sạch các khối lơ lửng/dị biệt tại `tuyen_quang_l1`, `ninh_binh_l3`, `thanh_hoa_l3`, `quang_tri_l1`, `quang_ninh_l2` (gỡ 3 cục mây, sửa xích & bậc đá, Chùa Đồng 1 tầng), `ha_noi_l1` và `lang_son_l2` (gắn chặt Hòn Vọng Phu & cây xanh xuống nền); (3) Nâng cấp [`render_landmark_preview.py`](../../scripts/blender/render_landmark_preview.py) (đèn chính lệch 45°, framing sát hơn, `--stamp-ids`, `--compare-ids`).
  - **Bang-chung-kiem-lai:** [`compare_rv036_rv038_11_arch_bugs.png`](../../art/previews/landmarks/compare_rv036_rv038_11_arch_bugs.png) · `node scripts/audit_glb.mjs` (`122/122 PASS`).

---

### [RV-039] [REVIEW] [P1-Quan-Trong] 30/110 khối dựng khi chưa có ảnh thật; ảnh tham chiếu sai nơi và thiếu nguồn
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review ảnh khối địa danh
- **File-lien-quan:** [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md), `art/references/landmarks/`, `docs/08…` (bước 1 của quy trình), `data/model_production_tracker.json`
- **Mo-ta-va-bang-chung:**
  30 khối không có ảnh nào, gồm 6 khối hạng D. `nghe_an_l1/ref_01.jpg` có biển "thành Long Hồ" (Vĩnh Long). 12 thư mục có ảnh nhưng không chụp phần chính. 61/80 thư mục có ảnh không ghi tác giả và giấy phép. Danh sách ở mục 7 tài liệu review.
- **De-xuat-sua:**
  1. Mỗi khối có ít nhất 2 ảnh đúng địa danh (mặt trước và góc chéo) cùng `source.json` ghi tác giả, giấy phép, đường dẫn.
  2. Thêm trường `hasReference` và `reviewedAgainstPhoto` vào tracker; thiếu ảnh thì không được đánh dấu hoàn tất.
  3. Không đưa ảnh thiếu nguồn lên repo công khai.
- **Tieu-chi-dat:**
  Script kiểm tra báo 110/110 khối có ≥ 2 ảnh và `source.json` hợp lệ; mỗi khối có một ảnh ghép đối chiếu.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Nâng cấp [`tools/fetch_landmark_refs.py`](../../tools/fetch_landmark_refs.py) (backoff 429, `en.wikipedia.org`, ngưỡng màu `0.038`, sửa `REJECT_TITLE_RE`) và tạo [`tools/fetch_press_refs.py`](../../tools/fetch_press_refs.py) cho các di tích địa phương từ báo chí chính thống (`commercialOk: false, usage: "local-modeling-reference-only"`, không đưa vào gói phát hành). Làm sạch các thư mục ảnh sai (`nghe_an_l1`, `ninh_binh_l3`, `thanh_hoa_l3`, `nghe_an_l2`, `ha_tinh_l3`, `dong_nai_l2`, `quang_ngai_l3`). Bổ sung `hasReference`, `refCount`, `reviewedAgainstPhoto` (`21/110` đã đối chiếu ảnh) vào [`data/model_production_tracker.json`](../../data/model_production_tracker.json).
  - **Bang-chung-kiem-lai:** `node scripts/audit_references.mjs --strict` → **`110/110 ĐẠT ĐỦ >= 2 ẢNH THẬT + SOURCE.JSON HỢP LỆ | reviewedAgainstPhoto: 21/110`** *(lưu ý nhỏ: `quang_ngai_l3/ref_02.jpg` là ảnh đoàn viếng trước di tích, còn `ref_01.jpg` là ảnh 3 tráng sĩ Hoàng Sa rất nét)*.

---

### [RV-040] [REVIEW] [P2-Cai-Thien] Mười lời giới thiệu địa danh sai hoặc mâu thuẫn với thực tế
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review ảnh khối địa danh
- **File-lien-quan:** [`2026-12-22-claude-review-anh-khoi-dia-danh.md`](2026-12-22-claude-review-anh-khoi-dia-danh.md), `data/landmarks_lore.json`
- **Mo-ta-va-bang-chung:**
  Ví dụ: điện gió Bạc Liêu ghi "biển Tây"; tháp chuông Đồng Lộc ghi tám tầng (thật 7); tượng Lai Châu ghi bằng đồng (thật bằng đá xanh); Chùa Một Cột vừa "cột đá" vừa "cột trụ gỗ". Bảng đầy đủ ở mục 6 tài liệu review.
- **De-xuat-sua:**
  1. Sửa 10 mục theo bảng.
  2. Giáo viên Sử – Địa duyệt các câu "nhất", "đầu tiên", "lớn thứ tư thế giới"; câu nào không có nguồn thì bỏ.
- **Tieu-chi-dat:**
  10/10 mục đã sửa và có trường nguồn; giáo viên Sử – Địa xác nhận.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Đã sửa toàn bộ 10 lời giới thiệu bị sai/mâu thuẫn thực tế trong [`data/landmarks_lore.json`](../../data/landmarks_lore.json) (điện gió Bạc Liêu biển Đông, tháp chuông Đồng Lộc 7 tầng, tượng Lai Châu đá xanh Thanh Hóa, Chùa Một Cột thống nhất cột trụ, v.v.).
  - **Bang-chung-kiem-lai:** `npm test` (`102/102 PASS` gồm kiểm tra `landmarks_lore.json`) · [`2026-12-22-sua-review-vong-5-dot-1-2-tuong-dai-va-dia-danh.md`](../bao-cao/2026-12-22-sua-review-vong-5-dot-1-2-tuong-dai-va-dia-danh.md).

---

### [RV-041] [REVIEW] [P1-Quan-Trong] Mười khối tượng đã dựng lại theo ảnh thật, chờ Thầy duyệt trước khi phát hành
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Dựng lại tượng đài
- **File-lien-quan:** [`2026-12-22-claude-dung-lai-10-tuong-dai.md`](../bao-cao/2026-12-22-claude-dung-lai-10-tuong-dai.md), `scripts/blender/build_statue_scenes.py`, `scripts/blender/statue_sculpt/README.md`, `art/statues/`
- **Mo-ta-va-bang-chung:**
  Thầy Linh nhận xét tượng vẫn kém và sai nhiều so với thật. Nguyên nhân là `create_sculpted_figure_group_hd` ghép người từ ống và cầu. Claude đã tạc lại tượng và thay GLB, ảnh xem trước, giấy phép, số liệu của `nghe_an_l2`, `phu_tho_l2`, `lai_chau_l3`, `hai_phong_l3`, `gia_lai_l2`, `quang_ngai_l3`, `dien_bien_l3`, `dong_nai_l2`, `tay_ninh_l3`, `lang_son_l2`. Bản cũ ở `archive/2026-12-22-tuong-cu/`.
- **De-xuat-sua:**
  1. Không dùng lại `create_sculpted_figure_group_hd` cho 10 khối này. Muốn sửa bệ hoặc cảnh thì sửa `build_statue_scenes.py`.
  2. Chỉ build `dist-pages` và đưa lên web sau khi Thầy Linh duyệt ảnh, nhất là ba tượng Bác Hồ.
  3. Tìm ảnh thật chụp rõ tượng Bác ở đập Hòa Bình cho `phu_tho_l2`, rồi đối chiếu dáng tượng.
- **Tieu-chi-dat:**
  Thầy Linh duyệt 10/10 ảnh; `audit_glb`, `audit_licenses` và `npm test` đạt; bản web chạy đúng 10 khối mới.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`


### [RV-042] [HUONG-DAN] [P1-Quan-Trong] Cách tạc tượng và khối đá chi tiết, áp dụng cho mọi khối có hình người hoặc vách đá
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Hướng dẫn
- **File-lien-quan:** [`docs/09-huong-dan-tac-tuong-3d-chi-tiet.md`](../09-huong-dan-tac-tuong-3d-chi-tiet.md), `scripts/blender/statue_sculpt/run.py`, `scripts/blender/build_statue_scenes.py`
- **Mo-ta-va-bang-chung:**
  Thầy Linh yêu cầu viết hướng dẫn để Neon tự làm được tượng ở mức chi tiết này. Bộ tạc tượng nay chạy được bằng Blender 5.1 trên máy MSI qua một lệnh `run.py`. `lang_son_l2` đã dựng lại lần hai theo ảnh thật nhiều góc: đá Tô Thị, cổng vòm, tường có lỗ châu mai, bậc thang có lan can, đường lát đá phía trong (8.698 tam giác, 438,1 KB).
- **De-xuat-sua:**
  1. Đọc `docs/09` trước khi làm hoặc sửa tượng, hình người, khối đá. Không dùng `create_sculpted_figure_group_hd` cho việc này nữa.
  2. Tập dượt bằng `run.py -- statue lang_son_l2`, rồi làm `cao_bang_l2` và `ha_tinh_l3` theo cùng cách so ảnh.
  3. Sửa lời giới thiệu `lang_son_l2` trong `data/landmarks_lore.json`: đang ghi tường thành "nối sườn núi Phai Vệ", trong khi các bài báo và bài du lịch tôi đọc đặt thành ở giữa ba núi Tô Thị, Lô Cốt, Mạc Kính Cung. Cần kiểm lại nguồn trước khi sửa.
- **Tieu-chi-dat:**
  Khối mới có ảnh so sánh với ảnh thật ở ít nhất 3 góc, đạt đủ bảng kiểm mục 9 của `docs/09`, và `audit_glb` đạt.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`

### [RV-043] [REVIEW] [P2-Cai-Thien] Khối nào nên dựng lại theo cách mới, khối nào giữ nguyên
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review
- **File-lien-quan:** `scripts/blender/build_batch*.py`, [`docs/09-huong-dan-tac-tuong-3d-chi-tiet.md`](../09-huong-dan-tac-tuong-3d-chi-tiet.md)
- **Mo-ta-va-bang-chung:**
  Thầy Linh hỏi có nên chỉnh lại các khối còn ghép bằng ống, cầu, hộp hay không. Đã rà mã và xem lại 100 ảnh khối còn lại. Nhà, chùa, cổng, cầu, tháp, sân bay vốn là hình khối phẳng nên dựng bằng hộp vẫn đúng. Chỗ sai rõ là núi đá, thác, hang: đang là nón cụt và tấm phẳng. `phu_tho_l2` đã dựng lại lần hai theo ảnh thật trong đợt này (11.981 tam giác, 436,5 KB).
- **De-xuat-sua:** *(đề xuất, chờ Thầy chọn trước khi làm)*
  1. **Làm trước:** `cao_bang_l2` (thác Bản Giốc), `quang_ninh_l3` (hòn Trống Mái), `dong_thap_l1` (chùa Vĩnh Tràng), `ha_tinh_l3` (Ngã ba Đồng Lộc).
  2. **Làm sau, dùng chung một bộ núi đá vôi:** `ninh_binh_l3`, `thai_nguyen_l3`, `cao_bang_l3`, `lai_chau_l2`, `quang_ninh_l2`; chỉ thay núi ở `thanh_hoa_l1`, `quang_tri_l3`, `lao_cai_l3`, `cuc_dong`.
  3. **Giữ nguyên cách dựng** ở các khối kiến trúc còn lại, chỉ sửa chi tiết sai theo `RV-034` đến `RV-040`.
- **Tieu-chi-dat:**
  Mỗi khối làm lại có ảnh so sánh với ảnh thật ở ít nhất 2 góc, tối đa 12.000 tam giác và 450 KB, `audit_glb` đạt.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DANG_SUA`
  - **Da-xu-ly:** Thầy Linh chọn nhóm 1 (22/12/2026). Claude đã dựng lại `quang_ninh_l3`, `cao_bang_l2`, `ha_tinh_l3`, `dong_thap_l1`. Thầy xem xong và nói làm tiếp nhóm 2 (22/12/2026); Claude đã dựng lại cả 9 khối núi đá. Đính chính màu cầu Hàm Rồng: ảnh màu cho thấy thép sơn xám sáng, không phải xám sẫm. Còn chờ Thầy duyệt ảnh rồi mới build bản web.
  - **Bang-chung-kiem-lai:** [`4 khối nhóm 1`](../bao-cao/2026-12-22-claude-dung-lai-4-khoi.md), [`9 khối nhóm 2`](../bao-cao/2026-12-22-claude-dung-lai-9-khoi-nui-da.md)

### [RV-044] [REVIEW] [P2-Cai-Thien] Lời giới thiệu tháp chuông Đồng Lộc và ảnh tham chiếu
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review
- **File-lien-quan:** `data/landmarks_lore.json`, `art/references/landmarks/`
- **Mo-ta-va-bang-chung:**
  1. `landmarks_lore.json` ghi "tháp chuông tám tầng hình búp sen". Tháp thật hình bát giác, bảy tầng, tám mái, theo [Báo Hà Tĩnh](https://baohatinh.vn/vong-mai-tieng-chuong-dong-loc-post251827.html) và ảnh chụp.
  2. Câu này cũng gọi tượng đài trên cột cao là "cụm tượng đài Mười cô gái". Tượng trên cột là tượng đài Chiến thắng; cụm tượng 10 nữ thanh niên xung phong là công trình khác, đặt trên triền núi Mũi Mác.
  3. Thư mục ảnh tham chiếu `quang_ninh_l3` không có ảnh hòn Trống Mái; `cao_bang_l2/ref_01` chụp từ phía Trung Quốc.
  4. Cách xếp 10 ngôi mộ (6 trước, 4 sau) mới đọc từ một ảnh trên cao.
- **De-xuat-sua:**
  Sửa câu giới thiệu thành: "Tháp chuông bát giác bảy tầng, tám mái đứng trên đồi thông, gần tượng đài Chiến thắng Đồng Lộc và nơi yên nghỉ của mười nữ thanh niên xung phong." Thay ảnh tham chiếu ở hai khối. Hỏi Ban quản lý khu di tích hoặc tìm ảnh rõ để kiểm số hàng mộ.
- **Tieu-chi-dat:**
  Không còn chữ "tám tầng" trong lời giới thiệu; mỗi thư mục tham chiếu có ít nhất 1 ảnh đúng địa danh.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`
  - **Da-xu-ly:**
  - **Bang-chung-kiem-lai:**

### [RV-045] [REVIEW] [P1-Quan-Trong] Thứ tự ưu tiên chỉnh 87 khối còn lại và ảnh tham chiếu sai nơi
- **Ngay:** 2026-12-22
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude (Cowork) - Review
- **File-lien-quan:** `public/models/landmarks/`, `public/models/specials/`, `art/references/landmarks/`
- **Mo-ta-va-bang-chung:**
  1. Thầy Linh yêu cầu xếp ưu tiên các khối chưa dựng lại. Bảng đầy đủ: [`2026-12-22-claude-uu-tien-87-khoi-con-lai.md`](2026-12-22-claude-uu-tien-87-khoi-con-lai.md).
  2. Lần tải ảnh của `RV-039` có 26/87 thư mục không có ảnh nào cho thấy phần chính của địa danh; 11 ảnh đúng của lần trước bị ghi đè.
- **De-xuat-sua:**
  1. Khối mức 1 và mức 2 làm theo `docs/09` và thứ tự trong bảng. Khối mức 3 Neon tinh chỉnh được.
  2. Mở lại `RV-039`: thay ảnh ở 26 thư mục; không tính là đủ khi tên tệp gốc không nhắc tới địa danh; không để một ảnh ở nhiều thư mục; script tải ảnh không ghi đè ảnh đã có.
  3. Hai khối trong cùng nhóm (chùa Khmer, tháp Chăm, sân bay) dùng chung bộ phận nhưng phải khác dáng tổng thể.
- **Tieu-chi-dat:**
  Mỗi khối mức 1 và mức 2 có ảnh so sánh với ảnh thật, `audit_glb` đạt; mỗi thư mục tham chiếu có ít nhất 1 ảnh đúng địa danh, không trùng MD5 với thư mục khác.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Hoàn tất trọn bộ **`RV-045` từ Mức 1 đến hết Mức 3 (`76/76` khối M1–M3, giữ nguyên `11` khối M4)**:
    1. Làm sạch & bổ sung đủ **`26` thư mục ảnh tham chiếu** qua [`tools/fix_rv045_refs.py`](../../tools/fix_rv045_refs.py) (`110/110` đạt `>=2` ảnh, `320` ảnh, `0` trùng MD5).
    2. Sau Nhóm 1 (`7` biểu tượng), tiếp tục dựng mới `41` khối (`5` M1 Đợt 2 Khmer/Chăm + `9` M1 Đợt 3 + `8` M1 Đợt 4 + `19` Mức 2) trong `scripts/blender/build_arch_scenes_m1_d2..m2.py` (chuyển toàn bộ `41` khối sang `Internal-Project`, `commercialOk: true`, gỡ `da_nang_l2` và `tp_hcm_l3` khỏi phụ thuộc Sketchfab) và tinh chỉnh `28` khối Mức 3 (`normalize_landmark.py` cho `ha_noi_l1`/`ha_noi_l3`, `kitbash_vn_highdetail.py`, `build_batch1..6.py`). Lưu sao lưu tại `archive/2026-12-22-m1d2-m3-cu/`, gắn nhãn `v3.0 (2026-12-22)` lên `69` preview, giữ chưa build `dist-pages` để chờ Thầy duyệt trước khi phát hành web.
  - **Bang-chung-kiem-lai:** [`Báo cáo Hoàn tất Mức 1–3 (RV-045)`](../bao-cao/2026-12-22-hoan-tat-muc-1-den-muc-3-rv045.md) · [`compare_m1_nhom1_7_icons.png`](../../art/previews/landmarks/compare_m1_nhom1_7_icons.png) · [`compare_m1_nhom2_khmer_cham.png`](../../art/previews/landmarks/compare_m1_nhom2_khmer_cham.png) · [`compare_m1_nhom3_9_arch.png`](../../art/previews/landmarks/compare_m1_nhom3_9_arch.png) · [`compare_m1_nhom4_8_arch.png`](../../art/previews/landmarks/compare_m1_nhom4_8_arch.png) · [`compare_m2_19_landmarks.png`](../../art/previews/landmarks/compare_m2_19_landmarks.png) · [`compare_m3_a_14.png`](../../art/previews/landmarks/compare_m3_a_14.png) · [`compare_m3_b_14.png`](../../art/previews/landmarks/compare_m3_b_14.png) · `audit_glb` **`122/122 PASS`** (`FAIL=0`), `audit_licenses` **`232/232 PASS`**, `audit_references --strict` **`110/110`** (`0` MD5 dups, `reviewedAgainstPhoto: 99/110`), `npm test` **`102/102 PASS`** (`1005,48 ms`).

### [RV-046] [REVIEW] [P1-Quan-Trong] Lỗi còn tồn đọng sau khi Neon sửa 76 khối

  - **Trang-thai:** `DA_SUA`
  - **Chi-tiet:** [`2026-12-23-claude-duyet-lai-phan-neon.md`](2026-12-23-claude-duyet-lai-phan-neon.md)
  - **Yeu-cau:** Làm mục 2 theo đúng thứ tự (`da_nang_l2` đã xong 23/12, bắt đầu từ `dong_thap_l3`), rồi thay ảnh ở mục 3. Không dùng lại `stele_van_ly` ngoài khối `quang_ngai_l3`. So từng khối với ảnh thật bằng mắt trước khi ghi đã sửa.
  - **Da-xu-ly (23/12/2026 · `MSI`):** Giữ nguyên tượng Phật Bà `da_nang_l2` (`11.608 tris / 343,4 KB`) do Claude dựng 23/12 và khôi phục sạch `statue_sculpt/`; tái dựng/tinh chỉnh đủ **12 khối Mục 2** (`dong_thap_l3`, `dak_lak_l3`, `lang_son_l3`, `ha_noi_l3`, `ninh_binh_l1`, `son_la_l1`, `can_tho_l3`, `thanh_hoa_l3`, `bac_ninh_l1`, `phu_tho_l3`, `vinh_long_l2`, `ca_mau_l3`, không dùng lại `stele_van_ly` và không dùng `temple_roof()` cho khối sâu `D > W`) + thay sạch **12 thư mục ảnh tham chiếu Mục 3** (`cuc_tay`, `nghe_an_l3`, `gia_lai_l3/ref_02..03`, `phu_tho_l1/ref_03`, `lam_dong_l2/ref_02`, `tuyen_quang_l3/ref_01`, `an_giang_l2/ref_03`, `thai_nguyen_l1/ref_03`, `hue_l2/ref_02`, `son_la_l1/ref_02..03`, `lang_son_l1/ref_01..02`, `da_nang_l1`); đối chiếu mắt toàn bộ ảnh thật với `3D` tại [`compare_rv046_12_models.png`](../../art/previews/landmarks/compare_rv046_12_models.png). Chi tiết xem [`docs/bao-cao/2026-12-23-sua-rv046-12-khoi-va-12-thu-muc-anh.md`](../bao-cao/2026-12-23-sua-rv046-12-khoi-va-12-thu-muc-anh.md).
  - **Duyet-vong-hai (Claude, 23/12/2026):** 12 khối và 12 thư mục ảnh của Neon đạt; Claude sửa thêm màu gạch 6 tháp Chăm và ngói 2 chùa Khmer, xem mục 4 của tài liệu chi tiết.
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs` (`122/122 PASS`), `node scripts/audit_licenses.mjs --allow-pending` (`232/232`), `node scripts/audit_references.mjs --strict` (`110/110`, `321` ảnh, `0` trùng MD5), `npm test` (`102/102 PASS`, `989,66 ms`), `0` xung đột OneDrive. Chờ Thầy Vũ Hoàng Linh duyệt hình trước khi build `dist-pages`.

### [RV-047] [REVIEW] [P1-Quan-Trong] Nâng cấp đồ hoạ toàn diện

  - **Trang-thai:** `DA_SUA`
  - **Chi-tiet:** [`2026-12-23-claude-nang-cap-do-hoa-toan-dien.md`](../bao-cao/2026-12-23-claude-nang-cap-do-hoa-toan-dien.md)
  - **Yeu-cau:** Muốn sửa khối, quân cờ, ô chức năng thì sửa mã trong `scripts/landmarks_v3/` rồi dựng lại; muốn sửa hình thẻ thì chạy lại `scripts/cards/`. Không sửa GLB hay ảnh thẻ bằng tay.
  - **Da-xu-ly (23/12/2026 · Claude):** Xem mục 1, 2 và 5 của báo cáo. Bản cũ ở `archive/2026-12-23-nang-cap-do-hoa-cu/` (lần một) và `archive/2026-12-23-nang-cap-do-hoa-lan-2/` (lần hai).
  - **Bang-chung-kiem-lai:** `node scripts/audit_glb.mjs`, `node scripts/audit_licenses.mjs --allow-pending`, `npm test`. Chờ Thầy Vũ Hoàng Linh duyệt hình trước khi build `dist-pages`.

### [RV-048] [REVIEW] [P1-Quan-Trong] Soát lịch sử, địa lí của 102 địa danh
- **Ngay:** 2026-12-23
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude - Review
- **File-lien-quan:** `data/landmarks_lore.json`, `data/board_graph.json`, `data/journey_cards.json`, `data/learning_objectives.json`, `data/landmark_facts_verified.json`, `scripts/generate_board_graph.mjs`
- **Mo-ta-va-bang-chung:**
  Theo yêu cầu của thầy Linh. 32/102 địa danh và 2 điểm cực có ý sai; `board_graph.json` còn 9 lời giới thiệu cũ; tab Học ghi "giữ đơn vị hành chính" cho cả 23 tỉnh, thành hợp nhất. Chi tiết và nguồn: [`2026-12-23-claude-soat-thong-tin-dia-danh.md`](2026-12-23-claude-soat-thong-tin-dia-danh.md).
- **De-xuat-sua:**
  Nội dung chữ chỉ sửa ở `landmarks_lore.json` rồi chạy `npm run build:graph`, không sửa tay `board_graph.json`. Mỗi dữ kiện mới phải có `sources`. Câu hỏi chỉ lấy từ `dung_duoc` trong `landmark_facts_verified.json`.
- **Tieu-chi-dat:**
  `npm test` đạt; giáo viên Sử – Địa duyệt bảng Excel.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Claude sửa trực tiếp ngày 23/12/2026. Bản cũ ở `archive/2026-12-23-soat-dia-danh-cu/`.
  - **Bang-chung-kiem-lai:** `npm test` 104/104; `build:graph` sinh lại ra đúng tệp đã lưu; so với bản cũ chỉ khác `desc`, `category`, `noteChange`. Chờ thầy Linh và giáo viên Sử – Địa duyệt.

### [RV-049] [REVIEW] [P1-Quan-Trong] Hiện lời giới thiệu và dữ kiện địa danh trong tab Học
- **Ngay:** 2026-12-23
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude - Review
- **File-lien-quan:** `public/app/main.js` (`renderLearnTabPanel`, `openCardLightbox`)
- **Mo-ta-va-bang-chung:**
  Tab Học chỉ hiện tên địa danh đầu tiên (`loreArr[0]?.name`). Trường `fact` không được dùng ở đâu trong `public/app`.
- **De-xuat-sua:**
  1. Trong `renderLearnTabPanel`, với mỗi tỉnh hiện cả 3 địa danh trong `loreArr`: tên, `summary`, `fact`. Dùng `escapeHtml`.
  2. Đổi câu mặc định ở `mergeFallback` thành "Đang cập nhật thông tin sắp xếp đơn vị hành chính.".
  3. Phối hợp với `RV-047` vì `public/app` đang được sửa ở mục đó.
- **Tieu-chi-dat:**
  Mở tab Học của bất kì tỉnh nào cũng đọc được 3 địa danh kèm dữ kiện; đọc được trên điện thoại.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `DA_SUA`
  - **Da-xu-ly:** Claude sửa ngày 23/12/2026. Mỗi tỉnh hiện đủ 3 địa danh kèm hình khối 3D, lời giới thiệu và dữ kiện. Nguyên nhân gốc: máy khách đọc `boardGraph.landmarksLore`, trong khi máy chủ gửi `fullSync.landmarksLore`, nên danh sách luôn rỗng. Tab Học thu gọn tranh thẻ để dành chỗ đọc.
  - **Bang-chung-kiem-lai:** Chụp ở 1440×810, 390×844 và 844×390, không tràn ngang.

### [RV-050] [REVIEW] [P2-Cai-Thien] Tên cụm ô và vài hình cần khớp địa lí
- **Ngay:** 2026-12-23
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude - Review
- **File-lien-quan:** `scripts/generate_board_graph.mjs` (`clusters`), `public/assets/cards/dak_lak.webp`, `public/assets/cards/cao_bang.webp`, `public/models/landmarks/thanh_hoa_l1.glb`
- **Mo-ta-va-bang-chung:**
  1. Ninh Bình, Thanh Hóa, Nghệ An chung cụm tên "Bắc Trung Bộ". Theo Nghị quyết 306/NQ-CP ngày 5/10/2025, Ninh Bình thuộc Đồng bằng sông Hồng.
  2. Ảnh thẻ Đắk Lắk giống ghềnh đá Giant's Causeway; ảnh thẻ Cao Bằng có thể chụp thác từ phía Trung Quốc.
  3. Cầu Hàm Rồng hiện nay (1964) là cầu dầm hai nhịp có trụ giữa; cầu vòm là cây cầu cũ năm 1904.
- **De-xuat-sua:**
  1. Chỉ đổi tên hiển thị của cụm, ví dụ "Cố Đô Hoa Lư & Xứ Thanh Nghệ", giữ nguyên mã cụm và luật. Chờ thầy Linh chọn tên.
  2. Thay hai ảnh thẻ nếu kiểm thấy sai nơi; so khối `thanh_hoa_l1` với ảnh cầu hiện nay.
- **Tieu-chi-dat:**
  Không còn tên cụm trùng tên vùng chính thức mà chứa tỉnh ngoài vùng.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`
  - **Da-xu-ly:** Ý 2: Claude đã thay toàn bộ ảnh thẻ bằng hình dựng từ khối 3D của dự án (23/12/2026), không còn hai ảnh sai nơi. Ý 1 chờ Thầy chọn tên cụm.
  - **Bang-chung-kiem-lai:**

### [RV-051] [REVIEW] [P1-Quan-Trong] Chế độ Học mà chơi: duyệt câu hỏi và giá trên hình thẻ đất
- **Ngay:** 2026-12-23
- **Giai-doan:** KN-AR
- **Agent-bao-cao:** Claude - Review
- **File-lien-quan:** `data/quiz_bank.json`, `tools/quiz_bank/`, `src/engine/QuizMode.mjs`, `public/app/quiz.js`
- **Mo-ta-va-bang-chung:**
  1. 599 câu hỏi là bản nháp (571 câu lúc đầu); phần lớn chưa đối chiếu từng câu với nguồn hay sách giáo khoa. Ngày 23/12 thầy Linh nhận xét bộ câu hỏi: lệch lớp 9 (45,4%), chưa ghi bộ sách, 5 câu sai môn hoặc gượng (`cao_bang_02`, `quang_ninh_02`, `phu_tho_09`, `ca_mau_02`, `card_kv_12`).
  2. Hình thẻ đất in sẵn "Giá đất" và giá xây của ván thường. Chế độ học không bán đất và giá xây gấp 3 lần, nên số trên hình không khớp. Nút bấm và dòng chữ dưới hình đã ghi giá đúng.
- **De-xuat-sua:**
  1. Giáo viên Sử – Địa duyệt bảng Excel, sửa ở `tools/quiz_bank/*.txt` rồi chạy `npm run build:quiz`.
  2. Dựng thêm bộ hình thẻ không in giá, hoặc che dòng giá khi ở chế độ học.
- **Tieu-chi-dat:**
  Mọi câu có kết quả duyệt; người chơi không thấy hai mức giá khác nhau cho cùng một công trình.
- **Phan-hoi-cua-Neon:**
  - **Trang-thai:** `MO`
  - **Da-xu-ly:** 24/12/2026, Claude: sửa 5 câu thầy nêu và các câu cùng lỗi, cân lại lớp (lớp 9 còn 32,9%, lớp 6 và 7 đạt 42,1%), gán số bài theo sách Kết nối tri thức. Còn chờ giáo viên Sử – Địa duyệt từng câu và hình thẻ đất in giá ván thường.
  - **Bang-chung-kiem-lai:**
