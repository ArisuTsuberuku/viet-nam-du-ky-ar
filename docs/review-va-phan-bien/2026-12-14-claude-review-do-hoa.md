# Review Đồ Hoạ, Animation & UI — Claude Code (2026-12-14)

> **Nguồn:** Claude Code — Reviewer (vai trò `DUNG-THU` + `HUONG-DAN` + `PHAN-BIEN`), ngày 2026-12-14 (giờ VN). Bản gốc có thể bình luận: https://claude.ai/artifact/K3rjwMGjuWR6vQdjTwhVub
> **Cách dùng cho Agent Neon:** Vòng 1 = `RV-001` → `RV-010`; Vòng 2 (bản Đợt 1) = `RV-011` → `RV-016`; Vòng 3 (ý Thầy Linh) = `RV-017` (ô địa danh tích luỹ, mẫu Lào Cai) và `RV-018` (bàn cờ chữ S chuẩn bản đồ) trong [`BAO-CAO-TONG-HOP-DE-NEON-SUA.md`](BAO-CAO-TONG-HOP-DE-NEON-SUA.md). File này là bản đầy đủ để đọc bối cảnh, kỹ thuật và preset.
> **Quy đổi mức ưu tiên:** "P0" trong báo cáo này = `P1-Quan-Trong` trong sổ cái; "P1" = `P2-Cai-Thien`; "P2/P3" = `P2-Cai-Thien`/`P3-Goi-Y`.
> **Lưu ý:** `RV-018` (bản đồ chữ S chuẩn) đổi toạ độ và đồ thị nên **chờ Thầy Linh quyết**; chỉ được làm bản nháp SVG 2D trước. `RV-017` (mẫu Lào Cai) làm được ngay vì dùng cho cả hai phương án.

Bản chơi thử hiện tại chạy ổn định (0 lỗi console, khung UI gọn), nhưng nhìn còn giống bản prototype kỹ thuật hơn là một board game cao cấp: bàn cờ phẳng, ô đất là những đĩa màu giống nhau, mây che mất ô, chữ không đọc được ở góc nhìn toàn cảnh, và quân cờ dịch chuyển một phát tới đích thay vì nhảy từng ô. Phần lớn điểm yếu sửa được bằng code trong 1 đến 2 tuần, trước khi cần làm thêm mô hình Blender.

## Phương án bàn cờ chữ S chuẩn bản đồ Việt Nam

Làm được và chơi tốt nếu chấp nhận **bản đồ đúng hình nhưng biến dạng có kiểm soát**, giống cách bản đồ tàu điện ngầm làm: giữ hình chữ S và ranh giới để ai cũng nhận ra, nhưng phóng to vùng hẹp và vùng nhiều tỉnh nhỏ để ô nào cũng đủ chỗ. Bản đồ đúng tỉ lệ tuyệt đối thì không chơi được.

### Vì sao bản đồ thật khó chơi

- **Dài và hẹp:** Việt Nam dài \~1.650 km Bắc–Nam nhưng chỗ hẹp nhất (Quảng Bình) chỉ \~50 km. Trên màn hình ngang, để cả nước vừa khung thì miền Trung chỉ còn vài pixel.
- **Tỉnh chênh nhau rất nhiều về diện tích:** sau sáp nhập, các tỉnh lớn (Lâm Đồng, Gia Lai, Nghệ An…) to gấp nhiều lần các tỉnh nhỏ vùng đồng bằng sông Hồng (Hưng Yên, Bắc Ninh, Hải Phòng). Ô nhỏ sẽ không đủ chỗ cho 3 cấp công trình và 4 quân cờ.
- **Đồ thị 54 node đã cân bằng** theo toạ độ cách điệu; đổi sang địa lý thật thì phải vẽ lại đường đi và chạy lại mô phỏng.

### Cách làm để vừa đúng hình vừa chơi tốt

1. **Biến dạng có kiểm soát (cartogram nhẹ).** Từ GeoJSON 34 tỉnh, chạy một bước giãn: vùng hẹp miền Trung nở ngang 2–3 lần, đồng bằng sông Hồng và Đông Nam Bộ phóng to kiểu kính lúp (fisheye), tỉnh lớn co lại. Mục tiêu: mọi tỉnh có diện tích trên bàn chênh nhau tối đa 2 lần, và vòng tròn Ø 3.0 lọt vừa trong mỗi tỉnh. Hình dạng tổng thể vẫn là chữ S, ranh giới vẫn nhận ra.
2. **Giữ hướng Bắc lên trên** để đúng bản đồ. Màn hình ngang thì không cố nhét cả nước vào một khung: camera **trượt dọc theo dải đất** theo quân đang đi (giống một chuyến đi Bắc–Nam), còn nút Toàn cảnh nghiêng camera nhìn cả nước từ trên cao. Máy tính bảng đứng lại rất hợp với bản đồ đứng.
3. **Đặt node tại "tâm rộng nhất" của tỉnh** (điểm xa ranh giới nhất, thuật toán polylabel), không dùng trọng tâm vì trọng tâm có thể rơi ra ngoài tỉnh hình cong.
4. **Đường đi theo tuyến đường thật, tự nhiên có ngã rẽ:** nhánh ven biển theo Quốc lộ 1A và nhánh núi theo đường Hồ Chí Minh / Trường Sơn. Đúng kiểu đa nhánh Pummel Party mà vẫn đúng địa lý: chọn biển hay chọn núi là một quyết định chiến thuật thật.
5. **Ô không phải tỉnh đặt đúng chỗ thật:** 4 Điểm Cực ở Lũng Cú, A Pa Chải, Mũi Đôi, Đất Mũi; 4 Sân bay ở Nội Bài, Đà Nẵng, Cam Ranh, Tân Sơn Nhất; Cơ Hội/Khí Vận/Trạm Dừng Chân là trạm trên đường giữa hai tỉnh hoặc cảng biển, đảo (Phú Quốc, Côn Đảo). Hoàng Sa, Trường Sa luôn hiện trên biển.
6. **Đọc rõ từng tỉnh theo mức zoom:** xa thì tỉnh là mảng màu phẳng theo chủ + tên to; gần thì hiện địa hình và công trình 3D. Di chuột/chạm vào tỉnh thì cả đường bao sáng lên. Ranh giới tỉnh là rãnh mảnh (như tranh ghép) nên các tỉnh nằm sát nhau vẫn tách bạch.
7. **Node riêng cho tỉnh to:** tỉnh dài hoặc rất lớn (ví dụ Nghệ An, Lâm Đồng) có thể có 1 node tỉnh + 1 trạm chức năng bên trong, giúp giữ số bước/vòng gần 27.5 như hiện tại.

### So sánh với phương án giữ bố cục hiện tại

| Tiêu chí | Giữ chữ S nằm ngang hiện tại + ô hình tỉnh | Bản đồ chữ S chuẩn (biến dạng có kiểm soát) |
| --- | --- | --- |
| Cảm giác "đi một vòng Việt Nam" | Vừa | Rất mạnh, giá trị giáo dục địa lý cao |
| Nhìn toàn cảnh trên màn ngang | Tốt | Cần camera trượt theo quân; toàn cảnh nghiêng |
| Độ rõ từng tỉnh | Ô tách rời, rõ | Tỉnh sát nhau, cần rãnh ranh giới và highlight |
| Đồ thị và cân bằng | Giữ nguyên | Vẽ lại đường đi, chạy lại mô phỏng 10.000 ván |
| Công sức | 2–3 buổi cho ô hình tỉnh | 1–2 tuần (biến dạng bản đồ, đồ thị mới, camera, mô phỏng) |

### Cách thử trước khi quyết

Làm một **bản nháp 2D bằng SVG** (1–2 buổi): bản đồ 34 tỉnh đã biến dạng, đường đi 2 nhánh, chấm node, xem trên màn laptop và máy tính bảng. Nếu đọc rõ và thầy thích, mới dựng 3D. Bản nháp này cũng dùng làm bản đồ mini trong UI sau này, nên không phí công.

**Đề xuất:** chọn bản đồ chữ S chuẩn nếu mục tiêu chính là trải nghiệm hành trình Việt Nam và dùng trong dạy học. Ô địa danh tích luỹ (mục dưới) dùng được cho cả hai phương án, nên có thể làm ô mẫu Lào Cai ngay trong lúc thử bản nháp SVG.

## Đặc tả ô địa danh tích luỹ (mẫu Lào Cai)

Thầy đã chốt hướng: mỗi ô tỉnh có đường bao thật của tỉnh và địa hình đặc trưng, ô to hơn, và **mỗi cấp xây thêm chứ không thay thế** cấp trước. Mỗi cấp mở bằng một hoạt cảnh chạy rõ ràng, cấp càng cao càng dài và đẹp; có thể bỏ qua nhưng chỉ sau một thời gian tối thiểu. Gameplay cảm giác như đi một vòng Việt Nam.

### Kích thước ô

- Hiện đế ô Ø 1.96, khoảng cách node gần nhất trung vị 2.67, nhỏ nhất 1.61 — không còn chỗ để ô to lên.
- Đề xuất: nhân toàn bộ toạ độ node và địa hình lên **1.4 lần** (bàn rộng từ \~49 lên \~69 đơn vị), ô tỉnh vừa trong khung khoảng **3.0 × 3.0**, ô chức năng giữ \~2.0. Chỉ đổi toạ độ, không đổi đồ thị, nên kết quả mô phỏng cân bằng 10.000 ván vẫn giữ nguyên. Camera Theo quân vẫn khung đủ 1 ô + 2 ô lân cận.
- Ràng buộc sau khi giãn: khoảng cách mép–mép hai ô bất kỳ ≥ 0.3; kiểm tra tự động trong `generate_board_graph.mjs`.

### Cấu trúc một ô tỉnh (cộng dồn)

| Lớp | Khi nào hiện | Nội dung | Vị trí trên ô |
| --- | --- | --- | --- |
| `STAGE_0` (nền) | Luôn có, phủ mờ khi chưa ai mua | Tấm hình đường bao tỉnh, địa hình thấp gợi ý (núi, ruộng, biển tuỳ tỉnh), viền màu cụm | Toàn ô |
| `STAGE_1` | Mua tỉnh | Địa hình đặc trưng dâng lên rõ nét + 1 điểm nhấn vùng miền | Giữa ô, chiếm \~60 % diện tích |
| `STAGE_2` | Nâng cấp 2 | Khu du lịch sống có chuyển động (cáp treo chạy, thuyền trôi, đèn lồng…) | Sườn/vùng trống quanh điểm nhấn, không đè lên cấp 1 |
| `STAGE_3` | Kỳ Quan | Công trình biểu tượng quốc gia ở điểm cao nhất + ánh sáng lễ hội | Đỉnh/tâm ô, cao nhất |
| `OWNER_BORDER` | Sau khi có chủ | Viền sáng màu chủ chạy dọc đường bao | Mép ô |
| `ANCHOR_TOKEN_0..3` | Luôn có | Chỗ đứng quân, luôn trên mặt phẳng trống | 4 góc thấp của ô |

Tất cả các cấp nằm trong một `.glb` mỗi tỉnh, bố trí từ đầu để không chồng nhau. Code hiện tại đã giữ cấp thấp khi lên cấp cao (`lv <= own.s` vẫn `visible`), chỉ cần mô hình được thiết kế cộng dồn.

### Kịch bản Lào Cai

| Cấp | Tên | Tối thiểu trước khi cho bỏ qua | Tổng thời lượng | Hoạt cảnh |
| --- | --- | --- | --- | --- |
| 1 | Sa Pa Mờ Sương | 2.5 s | 4 s | Camera sà vào ô. Viền sáng chạy một vòng quanh đường bao tỉnh (0–1 s). Lớp phủ mờ tan, đồi núi chập trùng dâng lên từng lớp từ thấp tới cao (1–2.5 s). Mây mù trôi quanh chân núi, tiếng gió và sáo H’Mông (2.5–4 s). Biển tên "Sa Pa Mờ Sương" hiện dưới dạng bưu thiếp. |
| 2 | Ruộng Bậc Thang & Cáp Treo | 4 s | 6–7 s | Camera lướt ngang sườn núi. Ruộng bậc thang lan dần từ chân lên sườn, từng bậc xanh lên (0–3 s), nước lấp lánh trong ruộng. Cột cáp treo mọc lên, dây cáp kéo từ chân lên đỉnh (3–5 s). Cabin đầu tiên chạy lên, từ đó cabin chạy mãi (5–7 s). Cấp 1 (núi, mây) vẫn giữ nguyên. |
| 3 | Đỉnh Thiêng Fansipan | 6 s | 9–12 s | Trời tối nhẹ về hoàng hôn. Camera bay theo dây cáp lên đỉnh (0–3 s). Mây tách ra, bậc đá rồi chóp đỉnh Fansipan hiện dần từ dưới lên bằng mặt cắt trượt (3–7 s). Cờ đỏ sao vàng tung bay, ánh nắng xuyên mây, chuông ngân, pháo hoa nhẹ (7–10 s). Camera lùi ra toàn cảnh ô với cả 3 cấp, dòng chữ "Kỳ Quan Quốc Gia · +1 Điểm Di Sản" (10–12 s). |

### Quy tắc thời lượng và bỏ qua

- **Thời gian tối thiểu theo cấp:** Cấp 1: 2.5 s · Cấp 2: 4 s · Cấp 3: 6 s. Nút "Bỏ qua ▶▶" chỉ hiện sau mốc này; bấm thì tua nhanh 0.4 s tới trạng thái cuối, không cắt cụt.
- **Lần đầu xem đầy đủ, lần sau rút gọn:** mỗi máy nhớ đã xem hoạt cảnh nào (`localStorage`). Gặp lại cùng tỉnh cùng cấp thì chạy bản 1.5 s.
- **Lượt của Bot và người khác:** chạy bản rút gọn trừ cấp 3 (Kỳ Quan luôn chiếu đầy đủ cho mọi người vì đây là khoảnh khắc chung).
- **Đồng bộ nhiều người:** server thêm trạng thái `CINEMATIC_HOLD { nodeId, stage, minMs, maxMs }`; lượt tiếp theo chỉ mở khi người đang đi bấm bỏ qua (sau `minMs`) hoặc hết `maxMs`. Không ai bị kẹt chờ quá 12 s.
- **Cài đặt:** thêm mục "Hoạt cảnh: Đầy đủ / Rút gọn" trong menu Đồ hoạ. Mức đồ hoạ Thấp mặc định Rút gọn.

### Kỹ thuật dựng hoạt cảnh

- **Timeline khai báo bằng dữ liệu:** mỗi tỉnh có `cinematics/lao_cai.json` liệt kê các bước `{ t, target, action, duration, ease }` (`reveal_border`, `rise`, `grow_clip`, `fade_fog`, `camera_to`, `play_sound`, `spawn_fx`). Một trình phát chung đọc file này, nên thêm tỉnh mới không phải viết code mới.
- **Hiện dần từ dưới lên:** `material.clippingPlanes` với mặt cắt trượt lên, hoặc thuộc tính `reveal` 0→1 trong shader (dissolve theo chiều cao + noise) để viền hiện có ánh sáng vàng.
- **Địa hình dâng:** núi là các lớp mesh riêng (`S1_RIDGE_01..05`), mỗi lớp scale.y 0→1 lệch pha 0.2 s.
- **Ruộng bậc thang:** sinh bằng script (các đường đồng mức trên heightmap của ô → dải bậc), bake sẵn; khi chạy chỉ bật lần lượt từng bậc.
- **Cáp treo:** đường cong `CatmullRomCurve3` giữa các cột; dây là tube mảnh vẽ dần theo `drawRange`; cabin chạy bằng `curve.getPointAt(t)`.
- **Mây mù:** 6–10 billboard mây mềm (texture đã bake) bay chậm quanh ô, tắt ở mức Thấp.
- **Camera:** điểm camera và đích nhìn khai báo trong timeline, nội suy `easeInOutCubic`; xong trả về góc cũ.
- **Ngân sách mỗi tỉnh:** tổng 3 cấp ≤ 3.500 tris (đúng quy chuẩn hiện tại); nếu cấp 3 cần nhiều hơn, dùng LOD: chi tiết cao chỉ hiện khi camera ở gần.

### Trải nghiệm "đi một vòng Việt Nam"

- **Hộ chiếu du lịch:** mỗi người chơi có cuốn hộ chiếu; dừng ở tỉnh nào đóng dấu tỉnh đó, sở hữu thì dấu có màu, lên Kỳ Quan thì dấu vàng. Cuối ván xem lại "hành trình" của mình.
- **Bưu thiếp khi dừng chân:** thẻ tỉnh hiện dạng bưu thiếp: ảnh danh thắng, 1 câu giới thiệu, đặc sản, giá 3 cấp; thay cho khối chữ ở panel phải.
- **Chào mừng vùng mới:** khi quân qua ranh giới vùng, hiện biển "Chào mừng đến Tây Bắc" 1 s, đổi nhạc nền theo vùng (sáo H’Mông, quan họ, ca Huế, cồng chiêng, đờn ca tài tử).
- **Vệt hành trình:** sau quân cờ để lại vệt chấm nhỏ màu người chơi trên đường đã đi trong vòng hiện tại.
- **Bản đồ mini:** góc trái dưới là bản đồ chữ S thu nhỏ, tô màu tỉnh theo chủ, chấm vị trí 4 quân.
- **Bộ sưu tập 34 danh thắng:** màn hình xem lại mọi hoạt cảnh đã mở, dùng làm tư liệu dạy địa lý/lịch sử.

### Thứ tự triển khai

1. Làm trọn Lào Cai làm ô mẫu vàng: đường bao, 3 cấp cộng dồn, timeline 3 hoạt cảnh, bỏ qua, `CINEMATIC_HOLD`. Thầy duyệt cảm giác trước.
2. Giãn bàn 1.4 lần + sửa cấn mép (`RV-011`) cùng lúc.
3. Nhân rộng theo lô vùng bằng kit + file timeline, mỗi lô 4–6 tỉnh.
4. UI hành trình (bưu thiếp, chào mừng vùng, hộ chiếu, bản đồ mini) song song với bước 3.

## Vòng 2: bản Đợt 1 (14/12)

Bản Đợt 1 đã sửa đúng 7/10 mục vòng 1: quân nhảy từng ô, có xúc xắc 3D, mây không còn che, nhãn đọc được, có env map + bloom, có juice và `art/preset.json`. Màu sáng ấm mới đẹp hơn hẳn. Việc còn lại lớn nhất là **bàn cờ chưa "ra chất Việt Nam"**: ô vẫn là đĩa tròn, địa hình chưa có núi sông, công trình Stage 1 chưa mang dấu vùng miền, và có nhiều lỗi cấn mép đo được.

### Lỗi cấn mép đo được

Tôi đối chiếu tọa độ 54 node trong `board_graph.json` với lưới địa hình `board_terrain_s.glb` (1.288 đỉnh) và chụp lại ở 1440×900.

| Lỗi | Bằng chứng | Cách sửa |
| --- | --- | --- |
| Ô chìm vào địa hình, chỉ lộ nửa đĩa | 10/54 node có mặt đất cao hơn mặt ô: Quảng Ninh (ô 0.25, đất 0.48), SB Cam Ranh (0.25 / 0.55), Bắc Ninh, Khởi Hành, Khánh Hòa, TP.HCM, Đồng Tháp, Trạm Tây Nguyên, Chợ Đặc Sản Nam, Thuế | Khi bake địa hình, "dập" một mặt bằng phẳng dưới mỗi ô (bán kính 1.1, vát mép 0.3); hoặc raycast xuống địa hình để đặt `y` ô = max độ cao + 0.02 |
| Ô chồng lên nhau | 3 cặp cách nhau < 1.96 (đường kính đế): Huế – Cơ Hội Trung 1.61, Cao Bằng – Khí Vận Bắc 1.79, Cơ Hội Trung – SB Đà Nẵng 1.79 | `generate_board_graph.mjs` thêm ràng buộc khoảng cách tối thiểu 2.2 và báo lỗi khi vi phạm |
| Bờ biển răng cưa | Mép đất là đa giác thô, lộ bậc thang khi zoom gần | Dùng đường bờ biển độ phân giải cao, làm mượt (Chaikin) rồi bake vào texture + mask, không dựa vào cạnh mesh |
| Khay xúc xắc đè lên ô | Khay Ø 3.8 đặt tại vị trí quân + 1.85 theo trục z (`animPresets.js` L239), che Trạm Tây Nguyên, Đắk Lắk | Đặt khay cố định ở góc khung gỗ, hoặc lăn xúc xắc trong lớp overlay riêng không nằm trên bàn |
| Nhãn bị cắt ở mép màn hình, bị bảng người chơi che | "Trạm Dừng Châ…" cụt bên phải, "Quảng Ninh" bị dock trái che | Kẹp nhãn trong vùng an toàn (trừ HUD), ẩn nhãn nằm dưới panel |
| Đêm: trời tối nhưng bàn vẫn sáng như ngày | Ảnh vòng 4: nền #182038, mặt bàn gần như không đổi | Giảm hemi + env sâu hơn ban đêm, bật đèn ấm ở công trình và đèn lồng dọc đường |

### Ô đất theo hình tỉnh thành

Nên làm, và làm được hoàn toàn bằng code rồi bake. Có hai mức:

1. **Ô hình tỉnh (đề xuất làm trước).** Mỗi ô tỉnh là một tấm gỗ cắt theo đường bao thật của tỉnh đó, thu nhỏ cho vừa khoảng 2.2 đơn vị, dày 0.18, bo mép, viền màu cụm. Ô chức năng giữ hình riêng (tròn có icon), Sân bay hình cánh máy bay, Điểm Cực là cột mốc. Bố cục chữ S của thầy giữ nguyên, chỉ thay hình ô. Người chơi nhìn ô là nhận ra tỉnh, giống trò xếp hình bản đồ.
2. **Bàn cờ là bản đồ thật uốn theo chữ S (nâng cao).** Lấy đường bao 34 tỉnh, "uốn" theo đường trục chữ S của sa bàn (biến đổi theo độ dài cung dọc trục Bắc → Nam), mỗi tỉnh thành một mảng đất nổi sát nhau, node đặt tại tâm tỉnh. Đẹp và đúng địa lý hơn nhưng phải dời lại tọa độ node, nên cần thầy quyết.

Cách làm (bake một lần, khi chơi chỉ load mesh):

1. Nguồn đường bao 34 tỉnh sau sáp nhập 2025: ví dụ [Free-GIS-Data](https://github.com/nguyenduy1133/Free-GIS-Data) hoặc [vietnamese-provinces-database](https://github.com/ThangLeQuoc/vietnamese-provinces-database/releases). Cần kiểm tra giấy phép và độ đúng ranh giới trước khi dùng; bản đồ chính thức tham chiếu ở [hatinh.gov.vn](https://hatinh.gov.vn/vi/bai-viet/ban-do-hanh-chinh-moi-nhat-ve-34-tinh-thanh-cua-viet-nam).
2. Script `tools/bake/province_tiles.mjs`: đọc GeoJSON → chiếu phẳng → đơn giản hoá Douglas–Peucker còn 40–80 điểm/tỉnh → chuẩn hoá kích thước → `THREE.ExtrudeGeometry` có bevel → xuất `province_tiles.glb` (34 mesh, đặt tên theo `id`).
3. Đồng thời xuất đường bao cả nước để làm mask bờ biển cho texture nền (sửa luôn lỗi răng cưa).
4. Ngân sách: khoảng 300–600 tris/ô, cả bộ < 25.000 tris, dùng chung 1 vật liệu gỗ + màu viền theo vertex color.

### Danh thắng đặc trưng vùng miền ngay từ Stage 1

Mỗi vùng có một "bộ kit" chi tiết dùng chung, Stage 1 đã mang dấu vùng, Stage 2–3 mới là danh thắng riêng của tỉnh.

| Vùng | Nền ô (Stage 0) | Stage 1 đặc trưng vùng | Chi tiết kit dùng chung |
| --- | --- | --- | --- |
| Tây Bắc | Ruộng bậc thang | Nhà sàn Thái + cối giã gạo | Ruộng bậc thang, hoa ban, ngựa |
| Đông Bắc | Núi đá vôi tai mèo | Chợ phiên + cột cờ | Núi đá, thác, ngô |
| ĐB sông Hồng | Ruộng lúa, ao | Đình làng mái cong | Cây đa, giếng, cổng làng tre |
| Bắc Trung Bộ | Đồi cát, biển | Nhà rường + giếng | Phi lao, thuyền nan |
| Trung Bộ (Huế, Đà Nẵng) | Sông, phố cổ | Cổng thành / nhà phố đèn lồng | Đèn lồng, sen, thuyền rồng |
| Tây Nguyên | Đất đỏ bazan, rừng | Nhà rông mái rìu | Cà phê, cồng chiêng, voi |
| Nam Trung Bộ | Cát trắng, biển xanh | Tháp Chăm gạch đỏ | Thúng chai, xương rồng, muối |
| Đông Nam Bộ | Cao su, đô thị | Nhà phố thuộc địa / chợ | Cây cao su, cầu |
| ĐBSCL | Kênh rạch, dừa | Nhà sàn ven sông + ghe | Chợ nổi, cầu khỉ, dừa, sen |

Làm kit bằng script Blender `bpy` (mái cong, cột, bậc thang đều là hàm tham số), mỗi chi tiết 50–300 tris, tái sử dụng bằng instancing. Như vậy 34 tỉnh chỉ cần khoảng 9 kit + 34 công trình điểm nhấn thay vì 34 mô hình làm từ đầu.

### Hoạt ảnh xây dựng và quây khu vực

Khi mua hoặc nâng cấp, chạy chuỗi 2–2.5 s (vẫn ngắn để không chậm nhịp ván):

1. **Quây khu (0–0.4 s):** hàng rào tre màu chủ sở hữu mọc quanh đường bao ô theo thứ tự từng cọc, bụi đất bay lên.
2. **Giàn giáo (0.4–0.9 s):** giàn giáo tre bật lên, cần cẩu gỗ nhỏ xoay vào.
3. **Xây (0.9–1.9 s):** công trình hiện dần từ móng lên bằng mặt cắt ngang trượt lên (`material.clippingPlanes`), hoặc từng khối trong `.glb` bật lên lần lượt theo thứ tự tên (`S1_01`, `S1_02`…), mỗi khối kèm tiếng gõ.
4. **Khánh thành (1.9–2.5 s):** giàn giáo và rào rơi xuống, cờ màu chủ cắm lên, pháo giấy, viền ô sáng màu chủ.

Sau đó ô đã có chủ giữ **viền lãnh thổ** màu chủ sở hữu (dải sáng chạy dọc đường bao tỉnh), đủ cụm thì viền cả cụm nối liền, nhìn từ xa thấy ngay ai đang chiếm vùng nào. Mua đứt: rào của chủ cũ đổ, rào chủ mới dựng lên.

### Đồi núi, sông suối, cảnh quan sống

- **Địa hình:** heightmap Việt Nam (núi Hoàng Liên Sơn, Trường Sơn, cao nguyên, đồng bằng) bake thành màu + bóng + AO; mesh địa hình 20–40k tris, chỉ mặt trên. Dưới mỗi ô là mặt bằng đã san phẳng.
- **Sông:** vẽ sông Hồng, sông Đà, sông Hương, Mê Kông bằng spline → mesh dải mỏng hơi lõm; nước chảy bằng texture normal trượt UV theo hướng dòng (flowmap), một shader nhỏ cho mọi sông.
- **Thác và biển:** thác Bản Giốc dạng mesh + UV trượt dọc; biển có gợn sóng và viền bọt quanh bờ (từ SDF đã bake); vài thuyền buồm chạy theo đường cong ngoài khơi.
- **Đảo:** thêm Hoàng Sa, Trường Sa, Phú Quốc, Côn Đảo làm cụm đảo trang trí trên biển.
- **Sinh động nhẹ:** cây instanced lắc nhẹ trong vertex shader, đàn chim bay vòng, khói bếp ở làng, đèn lồng ban đêm. Tất cả là instancing + shader rẻ, tắt ở mức đồ hoạ Thấp.
- **Quanh bàn:** khung gỗ chạm hoạ tiết trống đồng, góc bàn đặt khay xúc xắc, hộp tiền, chồng thẻ; nền ngoài bàn là mặt bàn gỗ mờ thay cho màu phẳng.

### Thứ tự đề xuất cho Đợt 2

1. Sửa cấn mép (san phẳng dưới ô, giãn ô, dời khay xúc xắc, kẹp nhãn): 1–2 buổi.
2. Bake địa hình + sông + bờ biển từ heightmap và đường bao thật: 3–5 buổi.
3. Ô hình tỉnh (mức 1): 2–3 buổi.
4. Hoạt ảnh xây dựng + viền lãnh thổ: 2–3 buổi.
5. Kit 9 vùng cho Stage 1, sau đó mới làm danh thắng Stage 2–3 từng tỉnh.

## Cảm nhận khi chơi thử

Tôi chạy server `start:v2` (cổng 3001), tạo phòng, thêm 2 Bot, chơi 3 vòng ở 1440×900 và chụp lại các trạng thái. Ấn tượng đầu tiên của người chơi: "bản đồ đẹp màu nhưng rối, không biết mình đang ở đâu". Cảm giác hồi hộp khi tung xúc xắc gần như không có, vì không thấy xúc xắc và quân cờ không chạy qua từng ô.

| Vấn đề | Người chơi thấy gì | Nguyên nhân trong code |
| --- | --- | --- |
| Quân cờ dịch chuyển một phát | Tung được 5, quân bay vòng cung một lần tới ô đích, không đếm được bước | `syncState` chỉ nhận `nodeId` cuối; patch không có đường đi; `tokenJumps` 1 cú nhảy 0.45 s |
| Không thấy xúc xắc | Kết quả chỉ hiện trong Nhật ký bằng chữ | `lastDice` có trong patch nhưng client không dùng |
| Mây che bàn cờ | Các khối xám hình bát giác nằm đè lên ô đất, che cả tên tỉnh | Mây `SphereGeometry(10,8)` xám đục 45 %, bay ở độ cao 5.5–8, đúng tầm nhìn camera |
| Chữ tên tỉnh không đọc được | Ở góc toàn cảnh nhãn chỉ còn vài pixel, nhiều nhãn chồng nhau | Sprite canvas 256×64 cố định kích thước thế giới 2.3×0.58, không đổi theo khoảng cách |
| Ô đất giống nhau như phỉnh poker | 54 đĩa tròn cùng cỡ, màu bão hoà mạnh, tỉnh và ô chức năng khó phân biệt | Fallback `CylinderGeometry` + màu cụm gốc; chỉ 5/54 node có `.glb` |
| Đường đi khó đọc | Đường 1 px mảnh, có đoạn cắt thẳng qua cả đất liền (Hà Nội → Đà Nẵng) | `LineBasicMaterial` (WebGL luôn vẽ 1 px), tuyến bay sân bay vẽ chung kiểu |
| Mua đất xong chỉ thấy cục trắng nhỏ | Stage 1 fallback là hộp 0.56 + mái chóp, nhìn như viên đường | Fallback hình học thô, không có vật liệu riêng |
| Kim loại đồng xỉn, đèn LED không sáng | Bánh răng đồng trông xám, viền LED không có quầng sáng | `metalness 0.8` nhưng không có environment map; không có Bloom |
| Bàn cờ là một khối phẳng | Nền đất xanh một màu, biển xanh phẳng, không có bờ biển, núi, sông | `board_terrain_s.glb` không có texture, chỉ 4 vật liệu màu trơn |
| Ngày/đêm, bão chỉ đổi màu nền | Không cảm nhận được thời tiết | `setWeatherAndRound` chỉ đổi màu nền và cường độ đèn |
| Panel phải che bàn cờ | Khu Nam Bộ bị Nhật ký diễn biến che | Panel cố định, không thu gọn |

Điểm tốt nên giữ: khung UI kính mờ thống nhất, sảnh chờ gọn, mũi tên chọn nhánh 3D nhấp nhô rõ, camera Theo quân mượt, khung gỗ viền bàn cờ có cảm giác board game thật, và pipeline `.glb` có cây node chuẩn (`STAGE_1..3`, `ANCHOR_TOKEN`) rất dễ mở rộng.

## Cải tiến theo ưu tiên

Làm theo thứ tự P0 → P3: nhóm P0 sửa cảm giác chơi và độ rõ ràng, tốn ít công nhưng thay đổi ấn tượng nhiều nhất. Công sức tính cho một người biết code, làm buổi tối.

| Ưu tiên | Hạng mục | Làm gì | Công sức |
| --- | --- | --- | --- |
| P0 | Quân cờ nhảy từng ô | Server gửi thêm `lastMove.path` (danh sách node đã đi qua); client nhảy lần lượt mỗi ô 0.22 s, mỗi lần đáp có squash-stretch, tiếng "tách" và bụi nhỏ; camera bám theo | 1–2 buổi |
| P0 | Xúc xắc 3D | Hai viên xúc xắc lăn trên khay góc bàn, kết quả do server quyết định, client chỉ phát animation dựng sẵn kết thúc đúng mặt (xem mục Bake) | 2 buổi |
| P0 | Sửa mây | Bỏ mây cầu xám; thay bằng mây billboard trắng mềm ở rìa khung hình, hoặc bóng mây trôi trên mặt đất (texture bóng chiếu) | 1 buổi |
| P0 | Nhãn tên đọc được | Nhãn HTML/CSS2D hoặc sprite có `sizeAttenuation: false`; chỉ hiện tên đầy đủ khi zoom gần, xa thì ẩn hoặc chỉ hiện nhãn ô đang được chọn và ô quanh quân cờ | 1 buổi |
| P0 | Environment map + Bloom | `RoomEnvironment` + `PMREMGenerator` cho kim loại có phản chiếu; `UnrealBloomPass` ngưỡng cao để LED, Kỳ Quan phát sáng | 1 buổi |
| P1 | Ô đất có hình khối riêng | Ô tỉnh: đế vuông bo góc có dải màu cụm + biểu tượng địa danh dập nổi; ô chức năng: hình dạng khác hẳn (tròn, lục giác) và icon to; Sân bay, Điểm Cực có cột cao | 3–4 buổi |
| P1 | Đường đi thành con đường | Thay `Line` bằng dải mesh (`TubeGeometry` dẹt hoặc ribbon) có viên đá lát, mũi tên chiều đi; tuyến bay vẽ nét đứt cong cao trên trời | 2 buổi |
| P1 | Bàn cờ có địa hình | Bake heightmap Việt Nam (núi Tây Bắc, Trường Sơn, đồng bằng) vào texture màu + normal; bờ biển có viền bọt sóng; nước có shader gợn nhẹ | 3–5 buổi |
| P1 | Juice khi mua, nâng cấp, trả tiền | Popup chữ số tiền bay lên, đồng xu bay từ người trả sang người nhận, rung camera nhẹ khi lên Kỳ Quan, pháo hoa hạt | 2–3 buổi |
| P2 | Ngày/đêm và thời tiết thật | Xoay mặt trời theo vòng, đêm bật đèn cửa sổ và đèn LED; mưa bằng hạt instanced + mặt đất ướt (giảm roughness) | 3 buổi |
| P2 | UI theo chủ đề Việt | Thay emoji bằng bộ icon thống nhất, khung panel có hoạ tiết (trống đồng, mây cuộn), panel phải thu gọn được, thẻ tỉnh kiểu lá bài | 3–4 buổi |
| P2 | Cinematic sự kiện | Camera lia vào công trình khi Pop-up Stage, màn "Vinh danh" có quân cờ thắng xoay trên bục | 2 buổi |
| P3 | 34 mô hình danh thắng | Làm theo lộ trình ở mục dưới sau khi đã chốt preset; dùng chung bộ vật liệu và khung đế | Nhiều tuần |

## Kỹ thuật để đẹp như game hiện đại

Game board hiện đại (Monopoly Plus, Pummel Party, các game diorama) đẹp nhờ 5 lớp chồng lên nhau: ánh sáng mềm có hướng, vật liệu nhất quán, hậu kỳ nhẹ, camera có ý đồ và chuyển động có đà. Dưới đây là cách làm từng lớp trong Three.js 0.187.

### Ánh sáng và bóng

- **Đèn chính ấm, đèn phụ lạnh:** mặt trời vàng cam (#FFE2B8) từ góc 35–45°, bầu trời xanh nhạt cho vùng tối. Tương phản nhiệt độ màu này là thứ làm cảnh "đắt tiền".
- **Environment map:** `scene.environment = pmrem.fromScene(new RoomEnvironment()).texture`. Không có nó, mọi vật liệu `metalness > 0` đều xỉn. Đây là dòng code đáng giá nhất.
- **Bóng:** bàn cờ tĩnh nên bake bóng của địa hình vào texture (lightmap/AO); chỉ để shadow map thật cho quân cờ và công trình pop-up. `shadow.mapSize` 2048 cho máy mạnh, bóng vừa khít bàn cờ (`camera.left/right` sát kích thước bàn) để nét hơn.
- **Bóng dán (blob shadow):** dưới mỗi quân cờ một mặt phẳng texture tròn mờ, co giãn theo độ cao khi nhảy. Rẻ và cho cảm giác chạm đất rất rõ, dùng cả ở mức đồ hoạ Thấp.

### Vật liệu

- **Một thư viện vật liệu chung** (gỗ, đồng, sơn mài, ngói đỏ, đá, nước, giấy) dùng cho mọi asset, không tạo vật liệu mới tùy hứng. Hiện mỗi `.glb` tự khai báo vật liệu nên màu sẽ dần lệch nhau.
- **Gradient thay texture:** phong cách stylized đẹp nhờ chuyển màu dọc theo chiều cao (chân đậm, đỉnh sáng). Làm bằng vertex color hoặc một texture dải màu (palette atlas 256×256), cả game chỉ cần 1 texture.
- **Viền sáng (rim/fresnel)** cho quân cờ và ô đang được chọn để nổi khỏi nền.
- **Màu cụm giảm bão hoà:** màu cụm chỉ nằm ở dải viền, còn thân ô dùng màu trung tính (gỗ, đá). Khi màu chỉ xuất hiện ít, nó trở thành thông tin thay vì nhiễu.

### Hậu kỳ (post-processing)

Dùng `EffectComposer` với chuỗi: `RenderPass` → `GTAOPass` (mức Cao) → `UnrealBloomPass` (ngưỡng 0.9, chỉ LED và Kỳ Quan sáng) → `OutputPass` (tone mapping AGX hoặc ACES) → vignette + chỉnh màu nhẹ. Mức Thấp tắt toàn bộ composer. Tilt-shift (mờ trên dưới) giúp bàn cờ trông như mô hình thu nhỏ, rất hợp phong cách diorama.

### Camera

- **Ba góc cố định** thay vì xoay tự do: Toàn cảnh (nghiêng 50°), Theo quân (nghiêng 40°, gần), Cận cảnh sự kiện. Chuyển giữa chúng bằng tween 0.6–0.8 s easing `easeInOutCubic`.
- **Lerp phụ thuộc thời gian:** thay `lerp(target, 0.06)` bằng `lerp(target, 1 - Math.exp(-k * dt))` để camera mượt như nhau ở 30 và 120 FPS.
- **FOV hẹp hơn (30–35°)** và đứng xa hơn cho cảm giác sa bàn thu nhỏ, ít méo.
- Giới hạn xoay ngang ±30° để hình chữ S luôn dễ đọc.

### Chuyển động có đà (game juice)

- Quân cờ: anticipation (nén xuống 0.08 s) → nhảy → squash khi chạm → bật lại. Mỗi bước một tiếng gõ cao dần.
- Ô đất: khi quân chạm, ô lún 0.05 đơn vị rồi bật lên, vòng sóng sáng lan ra.
- Pop-up công trình: bánh răng quay → công trình trồi lên `easeOutBack` (đã có) + scale 0.9→1.05→1 + bụi vàng + âm cơ khí. Stage 3 thêm pháo hoa và camera rung 0.15 s.
- Tiền: số "-580 đ" bay lên từ quân cờ, đồng xu bay theo đường cong sang người nhận, số tiền trên thẻ người chơi đếm lùi.
- Thư viện tween nhẹ: tự viết hàm tween nhỏ hoặc dùng GSAP (miễn phí từ 2025) cho cả 3D và UI.

### Hiệu ứng hạt

Một hệ hạt dùng `InstancedMesh` hoặc `Points` với sprite sheet bake sẵn (bụi, lấp lánh, đồng xu, cánh hoa sen, giọt mưa). Giới hạn 300 hạt cùng lúc, tái sử dụng bằng pool, không tạo object mới mỗi frame.

### UI

- Thay emoji bằng bộ icon SVG cùng nét (emoji hiển thị khác nhau trên Windows, iPad, Android).
- Một font tiêu đề có cá tính hỗ trợ tiếng Việt đầy đủ dấu (ví dụ Baloo 2, Lexend, Be Vietnam Pro) + một font thân dễ đọc; tự host trong `public/fonts`.
- Thông tin quan trọng hiện ngay trên bàn cờ (tiền trên đầu quân cờ, giá trên ô khi chạm), giảm đọc Nhật ký.
- Thẻ tỉnh dạng lá bài đứng (giống thẻ đất Monopoly) bật lên khi dừng ô, có ảnh minh hoạ danh thắng từ `public/textures`.

## Đồ hoạ sinh bằng code rồi bake thành asset

Cách làm phù hợp nhất cho dự án: dùng code để *tạo* hình (hàm toán, SDF, noise, shader, Geometry Nodes), chạy một lần trên máy thầy, rồi *lưu* kết quả thành PNG/KTX2/GLB. Khi chơi, game chỉ đọc ảnh và mesh tĩnh, GPU của máy tính bảng không phải tính lại gì. Ưu điểm thêm: đổi một tham số (màu cụm, độ bo góc) rồi chạy lại là có ngay cả bộ 34 tỉnh đồng bộ, đúng tinh thần "preset".

### Quy trình chung

1. Viết generator trong `tools/bake/` (Node.js + canvas, một trang HTML Three.js, hoặc script Blender `bpy`). Mọi tham số đọc từ `art/preset.json`.
2. Chạy `npm run bake` → Playwright mở trang generator ngầm, render vào `WebGLRenderTarget` hoặc canvas, `toDataURL()` rồi ghi file vào `public/baked/`.
3. Nén: PNG → KTX2 bằng `toktx`/`gltf-transform`, mesh bằng `gltfpack -cc` (đã có trong quy chuẩn).
4. Game chỉ load file trong `public/baked/`. Generator không bao giờ được import vào client.

### Ví dụ áp dụng

| Thành phần | Sinh bằng code gì | Bake ra file gì | Khi chơi tốn gì |
| --- | --- | --- | --- |
| Nền bàn cờ | Heightmap Việt Nam (từ DEM hoặc vẽ tay) + noise → tô màu theo độ cao (đồng bằng xanh lúa, núi xanh thẫm, đỉnh nâu), bóng đổ và AO tính bằng ray-march trên heightmap | `board_albedo_ao.ktx2` 2048² + `board_normal.ktx2` | 1 texture, 0 đèn thêm |
| Bờ biển | SDF khoảng cách tới bờ tính từ mask đất liền → vẽ 2–3 vệt bọt sóng, nước nông sáng dần | Ghép vào kênh màu biển; riêng SDF lưu 1 kênh để shader nước có thể làm sóng chạy rẻ | 1 texture |
| Đường đi | Spline qua tọa độ node trong `board_graph.json` → vẽ con đường lát đá vào chính texture nền | Vẽ thẳng vào `board_albedo` | 0 draw call |
| Ô đất | Hàm tạo đế bo góc (rounded box) theo loại ô, dập nổi icon từ SVG, dải màu cụm từ preset | `tile_province.glb`, `tile_chance.glb`… + atlas icon | Instancing: 54 ô ≈ 5 draw call |
| Quân cờ | Script Blender: profile curve → Screw (tiện tròn) cho nón lá, thuyền, trống đồng, hạc; bevel + weighted normal; bake AO | `tokens.glb` + ảnh chân dung icon 256² cho UI | Mesh tĩnh |
| Xúc xắc | Mesh bo góc + chấm lõm bằng boolean; mô phỏng vật lý lăn (cannon-es/Rapier) chạy offline 36 lần, mỗi lần ghi lại quỹ đạo và mặt ngửa | `dice.glb` + `dice_rolls.json` (36 animation tới mỗi cặp mặt) | Chỉ đọc keyframe, không cần engine vật lý khi chơi |
| Thẻ tỉnh, thẻ Cơ Hội | Canvas/SVG: khung viền hoạ tiết, dải màu cụm, ảnh danh thắng, bảng giá 3 Stage lấy từ `board_graph.json` | 54 PNG thẻ (hoặc 1 atlas) | 1 ảnh / thẻ |
| Icon UI | Bộ sinh SVG cùng nét (stroke 2 px, bo góc 2) cho xúc xắc, tiền, camera, đồ hoạ… | `icons.svg` sprite | Gần 0 |
| Hoạ tiết viền UI | Pattern toán học: vân trống đồng Đông Sơn (vòng đồng tâm + tia), mây cuộn, sóng nước | PNG 9-slice cho khung panel | Gần 0 |
| Hạt hiệu ứng | SDF hình sao, đồng xu, cánh sen, bụi mờ | 1 sprite sheet 1024² | 1 draw call |
| Bóng mây | Noise Perlin/Worley lặp liền (tileable) | `cloud_shadow.png` 512² | Trượt UV trên nền |
| Ảnh xem trước danh thắng | Render từng `.glb` tỉnh ở góc 3/4 với ánh sáng preset | `thumb_<id>.webp` | Dùng cho Inspector, không cần 3D |

### Khi nào vẫn chạy code lúc chơi

Chỉ giữ lại thứ rẻ và phải động: gợn nước (1 shader nhỏ đọc SDF đã bake), trượt bóng mây, nhấp nháy LED. Mọi thứ còn lại là asset tĩnh. Ở mức đồ hoạ Thấp, ngay cả 3 thứ này cũng thay bằng ảnh tĩnh.

### Công cụ gợi ý

- **Blender Geometry Nodes + `bpy`**: đã có pipeline headless, chỉ cần thêm node group cho đế ô, hàng rào, cây, ruộng bậc thang rồi *Apply* trước khi xuất.
- **Three.js + Playwright** (đã có trong dự án): render texture, thumbnail, thẻ bài bằng chính engine game nên ánh sáng khớp 100 %.
- **node-canvas hoặc SVG thuần**: thẻ bài, icon, hoạ tiết.
- **Material Maker** (miễn phí, node-based): tạo texture gỗ, đá, ngói bằng procedural rồi xuất PNG.

Cách này cũng là một đề tài STEM hay cho đội nghiên cứu: SDF, noise, ray-march bóng trên heightmap đều là toán và quang học phổ thông.

## Lộ trình làm đồ hoạ từ số 0

Nguyên tắc: chốt *phong cách* trước, dựng *một* ô mẫu hoàn chỉnh, rồi mới nhân bản. Dựng 34 tỉnh trước khi chốt preset là cách nhanh nhất để phải làm lại tất cả. Mỗi bước có một cổng kiểm tra trước khi sang bước sau.

1. **Moodboard (1–2 buổi).** Gom 20–30 ảnh tham chiếu vào một trang (PureRef hoặc Canva): Monopoly Plus, Pummel Party, ROKR, sa bàn triển lãm, tranh Đông Hồ, tem bưu chính Việt Nam. Ghi ra 3 tính từ cho phong cách, ví dụ "sa bàn gỗ thủ công · ấm · lễ hội".
   - Cổng: một câu mô tả phong cách mà ai đọc cũng hình dung giống nhau.
2. **Preset và Art Bible (2 buổi).** Viết `art/preset.json` + trang Art Bible (mục dưới): bảng màu, ánh sáng, vật liệu, font, tỉ lệ.
   - Cổng: mọi màu trong code đều đọc từ preset, không còn mã hex rời rạc trong `scene3d.js` và `style.css`.
3. **Cảnh lookdev (2 buổi).** Một trang `lookdev.html` chỉ có 1 mảnh bàn cờ, 3 ô (tỉnh, Cơ Hội, Sân bay), 1 quân cờ, 1 công trình Stage 3, có thanh trượt chỉnh đèn, bloom, exposure. Chỉnh đến khi ưng rồi ghi số vào preset.
   - Cổng: ảnh chụp lookdev đứng cạnh moodboard không bị lạc tông.
4. **Greybox bàn cờ (2–3 buổi).** Khối xám đúng tỉ lệ: vị trí 54 ô, đường đi, ngã rẽ, góc camera ba chế độ. Kiểm tra đọc được trên màn hình 10 inch.
   - Cổng: một người chưa chơi nhìn 5 giây vẫn chỉ được đường đi từ Khởi Hành.
5. **Ô mẫu vàng (3–4 buổi).** Làm hoàn chỉnh Hà Nội: đế, 3 Stage, LED, nhãn, thẻ tỉnh, âm thanh, animation pop-up. Đây là chuẩn mực cho 33 tỉnh còn lại.
   - Cổng: đạt ngân sách (≤ 3.500 tris, ≤ 250 KB) và thầy thấy "đúng cái mình muốn".
6. **Generator và bake (3–5 buổi).** Biến ô mẫu thành template: script sinh đế, thẻ, icon, thumbnail từ `board_graph.json` + preset; bake nền bàn cờ.
   - Cổng: `npm run bake` tạo lại toàn bộ asset chung trong một lệnh.
7. **Sản xuất danh thắng theo lô (nhiều tuần).** Mỗi lô 4–6 tỉnh cùng miền, dùng thư viện chi tiết chung (mái ngói, cột, cây, thuyền). Sau mỗi lô chạy `audit_glb.mjs` và đặt cạnh ô mẫu so sánh.
8. **Ánh sáng sự kiện và hiệu ứng (3 buổi).** Ngày/đêm, bão, hạt, juice, cinematic.
9. **Tối ưu và 4 mức đồ hoạ (2 buổi).** Đo trên máy tính bảng thật, tắt dần hiệu ứng theo mức; mục tiêu < 80 draw call, 60 FPS.

Bước 1–4 có thể chạy song song với nhóm P0 ở mục ưu tiên, vì P0 là animation và code, không phụ thuộc phong cách.

## Bộ preset thống nhất (Art Bible)

Preset là một file duy nhất `art/preset.json` mà cả game (Three.js), CSS, script bake và script Blender cùng đọc. Đổi một giá trị ở đây là mọi asset đổi theo. Đề xuất phong cách: **sa bàn gỗ thủ công, ánh nắng chiều, màu lễ hội Việt**. Các số dưới đây là điểm khởi đầu để chỉnh trong lookdev.

### Bảng màu theo vai trò

| Vai trò | Màu | Quy tắc dùng |
| --- | --- | --- |
| Nền trời / sương | #F3E6CF (ngày), #1B2340 (đêm) | Thay nền xanh than hiện tại; nền sáng ấm giúp bàn cờ nổi |
| Đất liền | #9CC77A → #5E8F4E (thấp → cao) | Gradient theo độ cao, không một màu phẳng |
| Biển | #5FB8C9 (nông) → #2E6E91 (sâu) | Bọt sóng #F5FBFF |
| Gỗ khung, đế ô | #8A5A34 / #C99A63 | Vật liệu trung tính cho mọi ô |
| Đồng, vàng | #D8A23A | Kim loại duy nhất, metalness 1, roughness 0.35 |
| 11 màu cụm | Giữ hue hiện có, giảm bão hoà 15–20 %, cùng độ sáng | Chỉ dùng cho dải viền ô và cờ chủ sở hữu |
| 4 màu người chơi | Vàng #F5B82E, Xanh ngọc #2BB3C0, Lục #3FAE6A, Đỏ son #E0533D | Không trùng màu cụm nào; dùng cho quân, LED, thẻ UI |
| Nhấn UI | Đỏ lễ hội #C8102E, vàng kim #F2C14E | Nút hành động chính, tiêu đề |

Quy tắc 60–30–10: 60 % diện tích là màu trung tính (đất, gỗ, biển), 30 % màu cụm, 10 % màu nhấn và ánh sáng phát ra.

### Ánh sáng, vật liệu, hậu kỳ

| Hạng mục | Giá trị khởi đầu |
| --- | --- |
| Mặt trời | Màu #FFE2B8, cường độ 2.2, góc cao 40°, phương vị 225° (tây nam) |
| Hemisphere | Trời #CFE6FF, đất #8A6E4B, cường độ 0.6 |
| Environment | `RoomEnvironment`, `environmentIntensity` 0.8 |
| Tone mapping | AGX hoặc ACES, exposure 1.0 |
| Bloom | Ngưỡng 0.9, strength 0.6, radius 0.4 |
| Roughness chuẩn | Gỗ 0.7 · sơn 0.45 · đồng 0.35 · ngói 0.8 · nước 0.1 |
| Emissive | LED 2.0 · cửa sổ đêm 1.5 · Kỳ Quan 3.0 (chỉ các giá trị này vượt ngưỡng bloom) |

### Tỉ lệ và hình khối

- 1 đơn vị = 1 ô. Đế ô 1.9 × 1.9, cao 0.18, bo góc 0.12.
- Công trình: Stage 1 cao 0.8–1.0, Stage 2 lan ra ≤ 1.6 ô, Stage 3 cao ≤ 1.6. Không công trình nào che quân cờ ở góc camera Theo quân.
- Quân cờ cao 0.7, luôn lớn hơn chi tiết trang trí xung quanh. Phóng đại 1.3 lần so với tỉ lệ thật là bình thường trong board game.
- Hình khối đọc được từ bóng đen (silhouette): mỗi danh thắng phải nhận ra khi tô đen toàn bộ.
- Bevel tối thiểu 0.02 cho mọi cạnh, không có cạnh sắc 90°.

### Chữ và UI

- Font tiêu đề: Baloo 2 (ExtraBold) hoặc Lexend; font thân: Be Vietnam Pro. Cả ba có đủ dấu tiếng Việt, giấy phép OFL.
- Cỡ chữ: 28 / 20 / 16 / 13 px; tối thiểu 13 px trên màn 10 inch.
- Bo góc 14 px cho panel, 999 px cho pill, nút chạm ≥ 48 px (đã có).
- Icon: nét 2 px, bo 2 px, lưới 24 px, một màu + màu nhấn.

### Quy chuẩn asset

- Tên file `snake_case` theo `id` trong `board_graph.json`; cây node chuẩn giữ như `docs/03` đã quy định.
- Vật liệu chỉ lấy từ thư viện chung `MAT_*` trong preset; `audit_glb.mjs` báo lỗi nếu gặp vật liệu lạ hoặc màu nằm ngoài bảng.
- Texture: KTX2, cạnh là lũy thừa 2, tối đa 2048 cho nền bàn, 512 cho asset lẻ.
- Mỗi asset mới phải chụp trong cảnh lookdev cạnh ô mẫu Hà Nội trước khi đưa vào game.

### Ví dụ `art/preset.json`

```json
{
  "palette": {
    "sky_day": "#F3E6CF", "land_low": "#9CC77A", "land_high": "#5E8F4E",
    "sea_shallow": "#5FB8C9", "sea_deep": "#2E6E91", "wood": "#8A5A34", "brass": "#D8A23A",
    "players": ["#F5B82E", "#2BB3C0", "#3FAE6A", "#E0533D"]
  },
  "light": { "sun": { "color": "#FFE2B8", "intensity": 2.2, "elevation": 40, "azimuth": 225 },
             "hemi": { "sky": "#CFE6FF", "ground": "#8A6E4B", "intensity": 0.6 } },
  "materials": { "MAT_WOOD": { "roughness": 0.7 }, "MAT_BRASS": { "metalness": 1, "roughness": 0.35 } },
  "post": { "toneMapping": "AgX", "bloom": { "threshold": 0.9, "strength": 0.6, "radius": 0.4 } },
  "scale": { "tile": 1.9, "tileBevel": 0.12, "tokenHeight": 0.7, "stageMaxHeight": 1.6 },
  "ui": { "fontTitle": "Baloo 2", "fontBody": "Be Vietnam Pro", "radius": 14 }
}
```

Bước tiếp theo tôi đề xuất: làm nhóm P0 (quân cờ nhảy từng ô, xúc xắc, sửa mây, nhãn, env map + bloom) cùng lúc với dựng `preset.json` và trang lookdev.
