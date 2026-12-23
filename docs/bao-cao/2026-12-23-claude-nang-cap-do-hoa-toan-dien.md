# Báo cáo 23/12/2026: nâng cấp đồ hoạ toàn diện (Claude)

> Theo yêu cầu của Thầy Vũ Hoàng Linh sáng 23/12: sửa toàn bộ mô hình còn xấu, ánh sáng, phòng chơi, hoạt ảnh, vòng quay bi, xu, thời tiết, vật liệu gỗ và giao diện trên nhiều thiết bị. **Không sửa luật chơi, máy chủ hay đồ thị bàn cờ** (`src/`, `data/board_graph.json`). Chưa build `dist-pages`, chưa đưa lên web, chờ Thầy duyệt.

## 1. Đã thay

| Phần | Nội dung | Tệp chính |
|---|---|---|
| Khối địa danh | Dựng lại 68 khối từ số 0 theo ảnh thật: mái ngói từng hàng, cửa bức bàn, hoa văn, cây cối riêng từng vùng. Mỗi khối tối đa 12.000 tam giác và 450 KB. | `scripts/landmarks_v3/`, `public/models/landmarks/` |
| Phòng chơi | Phòng kiểu Đông Dương: gạch bông, cửa chớp, tủ sách, tranh, đèn. Ánh sáng nướng sẵn hai bản ngày và đêm. | `scripts/blender/room/`, `public/models/room_dong_duong.glb`, `public/app/stage3d.js` |
| Vật liệu | Vân gỗ, đồng, nỉ, gạch, vữa sinh bằng mã, có đủ lớp màu, độ gồ và độ nhám. | `scripts/textures/`, `public/assets/materials/` |
| Vòng quay | Bàn quay lõm thật; bi lăn quanh vành, mất năng lượng, rơi xuống ô rồi nảy vào hốc. Kết quả vẫn do máy chủ quyết định. | `public/app/wheelSim.js`, `wheelRig3d.js`, `scripts/wheel/` |
| Xu | Mỗi người chơi có chồng xu trên thảm của mình, số xu khớp số tiền. Khi trả tiền, xu bay từ thảm người trả sang ô đất rồi sang thảm người nhận, có nảy và lắc. | `public/app/coins3d.js` |
| Thời tiết | Lịch thời tiết 34 tỉnh theo tháng: mưa phùn, nồm, bão, nắng gắt, gió Lào, sương, tuyết rất nhẹ ở vùng núi cao, lễ hội. | `public/app/weather3d.js`, `public/assets/weather_calendar.json` |
| Chuyển động | Quân đi có nhún và bụi, xây nhà mọc dần, chuyển cảnh máy quay mềm, thẻ bài lật. | `public/app/motion3d.js`, `fx3d.js`, `deckCard.js` |
| Giao diện | Bố cục riêng cho máy tính, điện thoại dọc, điện thoại ngang và máy tính bảng. | `public/app/ui.css`, `public/index.html` |

## 2. Kiểm tra đã sửa kèm theo

- `scripts/audit_glb.mjs`: đọc đúng hộp bao của mô hình nén số nguyên (`KHR_mesh_quantization`), thêm phòng chơi vào danh sách, và báo lỗi khi có pháp tuyến dài 0. Pháp tuyến 0 từng làm đen cả khung hình ở `cao_bang_l1`.
- `tests/kn_ar_gates.test.mjs`, mục 6: phần xu bay chuyển từ `CoinTransferRig3D` sang `CoinTable3D`. Điều kiện "xu bay chậm rõ, ít nhất 1,1 giây" vẫn giữ, tính trên hai chặng bay.
- `tests/wheelSim.test.mjs`: kiểm tra bi luôn dừng đúng ô máy chủ đã chọn.
- `data/asset_licenses.json`: thêm hồ sơ cho 33 tệp mới; 68 khối ghi lại nguồn là tự vẽ bằng mã, không dùng ảnh chụp.

## 3. Quay lại bản cũ

Mọi tệp bị thay nằm trong `archive/2026-12-23-nang-cap-do-hoa-cu/`, giữ nguyên cây thư mục. Chép đè ngược lại là về bản trước.

## 4. Chạy lại bộ dựng khối

`scripts/landmarks_v3/README.md` ghi cách dựng một khối và cách thêm khối mới. Muốn sửa khối nào thì sửa hàm cùng tên trong `khoi_*.py`, không sửa GLB bằng tay.

## 5. Đợt hai (chiều 23/12)

| Phần | Nội dung | Tệp chính |
|---|---|---|
| Khối địa danh | Dựng nốt 11 khối còn lại và 9 cảnh có tượng (giữ tượng đã tạc, làm lại sân, bậc, cây, bia). Sửa lỗi màu bóng ở các mặt bị lật rồi dựng lại cả 88 khối của bộ v3. | `scripts/landmarks_v3/khoi_*.py` |
| Quân cờ | Bốn quân tạc lại: cô gái áo dài ôm sen, thuyền buồm Hạ Long, trống đồng, đèn lồng. Áo, buồm, thân trống, lồng đèn đổi theo màu người chơi. | `scripts/landmarks_v3/quan_co.py`, `public/models/tokens.glb` |
| Ô chức năng | 14 mẫu: 4 rương lễ hội khảm xà cừ, 4 trạm hành trình có bản đồ đủ Hoàng Sa và Trường Sa (Việt Nam), 2 ô thuế, 4 góc bàn. | `scripts/landmarks_v3/o_chuc_nang.py`, `public/models/specials/` |
| Hình thẻ chơi | 56 thẻ vẽ lại theo một khuôn bưu thiếp. Hình chụp từ khối 3D của dự án, tên và số tiền đọc thẳng từ `data/board_graph.json`. Không còn dùng ảnh nền chưa rõ giấy phép. | `scripts/cards/`, `public/assets/cards/` |
| Tab Học | Mỗi tỉnh hiện đủ 3 địa danh kèm hình khối, lời giới thiệu, dữ kiện (`RV-049`). | `public/app/main.js`, `public/assets/landmark_thumbs/` |
| Tốc độ | Lượt vẽ mỗi khung hình giảm từ khoảng 1.630 xuống 770–960 nhờ gộp vật liệu, dùng bản bóng gộp và chỉ vẽ lại bóng khi có chuyển động. | `public/app/scene3d.js`, `stage3d.js` |

`tokens.glb` nặng hơn mức cũ (khoảng 28.000 tam giác, 592 KB), nên `scripts/audit_glb.mjs` nâng mức riêng cho tệp này lên 30.000 tam giác và 650 KB. Mỗi ván chỉ có tối đa 4 quân trên bàn.

Đổi số tiền hay tên công trình trong `data/board_graph.json` thì chạy lại `scripts/cards/ghep_the.py` để thẻ khớp số mới. Cách chạy ở `scripts/cards/README.md`.

## 6. Còn chờ Thầy

- 16:32 ngày 23/12 Thầy bảo đưa lên Vercel luôn, nên bản này đã phát hành (mục 7). Các khối có tượng Bác Hồ, 10 cô gái Đồng Lộc và tượng tôn giáo vẫn nên được Thầy xem kĩ; khối nào chưa ưng thì lấy lại tệp cũ trong `archive/`.
- Ảnh cửa hang Pác Bó nhìn từ ngoài và bàn đá; cách xếp 10 ngôi mộ ở Đồng Lộc.
- Bia ở khối Hải đội Hoàng Sa: đang giữ chữ Hán khắc trên bia thật và thêm tên tiếng Việt ở bệ.

## 7. Đưa lên web (chiều tối 23/12)

- `tools/build_gh_pages.mjs` từng bỏ sót `room_dong_duong.glb` vì danh sách tệp ghi tay, nên bản web sẽ không có phòng chơi. Đã thêm tệp, và công cụ nay tự báo lỗi khi mã giao diện gọi một tệp không có trong gói.
- Thẻ rút có mặt lưng vẽ cùng mẫu với xấp bài trên bàn. Hộp thẻ Lễ Hội và Hành Trình có tranh riêng cho từng miền thay biểu tượng emoji.
- `public/assets/tiles/` và 3 tệp thẻ tên cũ cũng vẽ lại từ khối của dự án. `audit_licenses` đạt 397/397, không còn tài sản chờ xác minh (`RV-023`).
- Kiểm tra: `npm test` 104/104, `audit_glb` đạt hết, gói web 435 tệp, 54,89 MB. Chơi thử gói web trên cỡ máy tính và điện thoại không có lỗi mã.
