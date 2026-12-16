# Review: cách quan sát bản đồ chữ S khi chơi (RV-019)

- **Ngày:** 2026-12-14 · **Người viết:** Claude Code (Reviewer) · **Theo yêu cầu:** Thầy Linh ("kiểu map thế này thì khá là khó chơi")
- **Đối tượng:** bản nháp `public/proto/s-map.html` + `public/proto/s_map_data.json` (RV-018), và camera sắp làm cho bản 3D
- **Mockup:** `public/proto/mockup-quan-sat.html?m=overview` và `?m=follow` (cùng dữ liệu `s_map_data.json`, không sửa dữ liệu gốc). Ảnh: `docs/review-va-phan-bien/img/rv019-*.png`

## 1. Vì sao bản hiện tại khó chơi (đo trên 1366×768, "Vừa khung")

| # | Vấn đề | Bằng chứng đo được |
|---|---|---|
| 1 | Chữ quá nhỏ | Nhãn node `font-size=1.05` đơn vị ≈ **7 px** trên màn (khung SVG 1340×672, viewBox 118.8×103.6 → ~6.5 px/đv). Ngưỡng đọc được thoải mái cho game là ≥ 12 px. |
| 2 | Ô quá nhỏ để chạm | Ô tỉnh `r=1.5` → đường kính **≈ 20 px**; ô chức năng `r=1.0` → 13 px. Ngưỡng chạm trên tablet là 44 px. |
| 3 | Mật độ lệch | **23/54 ô** (43%) nằm trong vùng Bắc Bộ 39×27 đv, chỉ ~25% khung bao đất liền; Nam Bộ thêm 16 ô trong 16×21 đv. Miền Trung thì thưa. |
| 4 | Lãng phí khung | ViewBox rộng 118.8 đv vì phải chứa Hoàng Sa/Trường Sa ở đúng toạ độ (x tới 81.8) → đất liền (rộng 45.5 đv) chỉ chiếm **~19%** chiều ngang màn hình; 80% còn lại là biển. |
| 5 | Đường đi rối | 2 cạnh khép vòng `sb_tan_son_nhat → go_khoi_hanh` và `khi_van_nam → go_khoi_hanh` vẽ thành 2 đường thẳng dài ~70 đv chạy dọc cả nước, cắt qua miền Trung. Mũi tên + 2 màu đường + nét chấm nối nhãn làm Bắc Bộ thêm nhiễu. |
| 6 | Không có "tôi đang ở đâu" | Chỉ có pan/zoom tay + nút Vừa khung. Không camera theo quân, không chỉ ra các ô sẽ tới sau khi gieo. Người chơi phải tự zoom mỗi lượt. |

Kết luận: không có mức zoom duy nhất nào vừa thấy cả nước vừa đọc được tên tỉnh. Đây là giới hạn của hình chữ S (dài 1.650 km, hẹp 50 km) trên màn ngang 16:9, không phải lỗi vẽ. Vì vậy cách sửa là **chia vai trò cho các góc nhìn**, không cố nhồi một góc nhìn.

## 2. Các game tham khảo làm thế nào

- **Mario Party / Pummel Party / Monopoly Plus:** mặc định camera **bám theo quân đang đi**, chỉ thấy một đoạn bàn cờ đủ gần để đọc; có nút riêng để xem toàn bàn (Mario Party: nút "Map"; Monopoly Plus: lia camera qua bàn rồi quay về quân). Toàn cảnh là để **lên chiến thuật**, không phải để chơi từng bước.
- **Bản đồ điện tử (Mapbox, Apple Maps):** nhãn theo **mức zoom (LOD)**, có độ ưu tiên và tránh va chạm; nhãn nào không đủ chỗ thì ẩn chứ không thu nhỏ.
- **Bản đồ hành chính Việt Nam in giấy:** thông lệ đặt Hoàng Sa, Trường Sa trong **ô khung riêng** cạnh bờ biển, ghi rõ trực thuộc. Luôn hiện diện mà không kéo giãn khung bản đồ.
- **Board Game Arena:** các báo lỗi phổ biến nhất ở game bản đồ là "phải zoom mới chơi được", "zoom không đủ" (ví dụ bug #51929, #34461, #22210) → nên giải quyết bằng camera tự động.

## 3. Các phương án

### PA-A: Toàn cảnh tái bố cục (kính lúp + ô đảo + nhãn theo zoom)
Ảnh: `rv019-PA-A-toan-canh-kinh-lup.png`
- Bản đồ cao hết màn (~7.7 px/đv); phần biển trống bên phải dùng cho **2 kính lúp** (Bắc Bộ ×1.5, Nam Bộ ×1.68) có nhãn đầy đủ và **2 ô khung Hoàng Sa (TP Đà Nẵng), Trường Sa (tỉnh Khánh Hoà)** nối nét đứt về bờ.
- Ở bản đồ chính: chỉ hiện tên tỉnh miền Trung (vùng thưa) cỡ 1.55 đv ≈ 12 px; vùng dày chỉ có chấm + icon loại ô (★ ? ♦ ✈ ⚑ 🛒 P $), tên nằm trong kính lúp.
- Tỉnh đã mua tô màu người chơi + vòng màu quanh ô → nhìn ra "ai giữ vùng nào" ngay.
- 2 cạnh khép vòng thay bằng huy hiệu **"↻ Khởi Hành"** cạnh ô cuối (như cổng dịch chuyển), bỏ 2 đường dài.
- Ưu: thấy cả nước + đọc được, giữ nguyên bố cục Thầy vẽ. Nhược: vẫn dày ở Nam Bộ (kính lúp ×1.68 còn sát nhãn); không hợp để chơi từng bước.

### PA-B: Camera theo quân + bản đồ nhỏ (khuyến nghị làm góc nhìn chơi chính)
Ảnh: `rv019-PA-B-camera-theo-quan.png`
- Mỗi lượt camera tự **ôm khung**: quân đang đi + mọi ô đích có thể tới với số đã gieo (ở ví dụ: Lạng Sơn gieo 6 → Nghệ An hoặc Quảng Trị). Ở 16 px/đv: nhãn ≈ 15 px, ô tỉnh ≈ 48 px (đạt ngưỡng chạm 44 px).
- Đánh số bước 1…6 trên đường đi, đích viền đỏ nét đứt; tới ngã rẽ (Ninh Bình) hiện thẻ chọn nhánh, và 2 nút lớn trong thanh dưới.
- **Bản đồ nhỏ (minimap)** góc phải: cả chữ S + Hoàng Sa + Trường Sa + chấm 4 quân + khung đỏ là vùng camera. Chạm để nhảy; giữ Tab / chụm 2 ngón = chuyển sang Toàn cảnh PA-A.
- Ưu: chơi không cần zoom tay; luôn biết mình ở đâu; đảo luôn hiện. Nhược: cần code camera (lerp khung, giới hạn zoom), phải làm cả 2 góc nhìn.

### PA-C: Sơ đồ tuyến kiểu bản đồ metro (không khuyến nghị)
Duỗi đường đi thành các đoạn thẳng 0°/45°/90°, ô cách đều, bản đồ thật chỉ làm nền mờ (như bàn Mario Party hay sơ đồ tàu điện). Dễ đọc nhất, nhưng **mất hình chữ S và bố cục Thầy đã vẽ**, đi ngược quyết định RV-018. Chỉ nên giữ làm phương án dự phòng nếu PA-A + PA-B vẫn chưa đủ.

### PA-D: Màn dọc (ghi chú)
Chữ S cao hơn rộng, nên trên **iPad dọc 768×1024** toàn cảnh tự nhiên to hơn ~1.35 lần so với laptop ngang. Nên hỗ trợ xoay dọc cho tablet; không thay được PA-B nhưng làm Toàn cảnh dễ chịu hơn.

## 4. So sánh

| Tiêu chí | Hiện trạng | PA-A | PA-B | PA-C |
|---|---|---|---|---|
| Cỡ nhãn ở góc nhìn chơi | ~7 px | 12–14 px | ~15 px | ~16 px |
| Ô đủ to để chạm (≥44 px) | Không | Không (trong kính lúp gần đạt) | Có | Có |
| Thấy cả nước một lúc | Có | Có | Qua minimap | Có |
| Hoàng Sa, Trường Sa luôn hiện | Có (tốn 80% khung) | Có (ô khung) | Có (minimap) | Có (ô khung) |
| Giữ bố cục chữ S của Thầy | Có | Có | Có | Không |
| Công sức | — | Thấp–vừa | Vừa | Cao (làm lại toạ độ) |

## 5. Khuyến nghị

**Làm PA-B làm góc nhìn chơi mặc định, PA-A làm Toàn cảnh** (giữ Tab/nút "Toàn cảnh"). Hai góc nhìn dùng chung dữ liệu và chung bộ quy tắc trong `art/preset.json`, mục mới `camera`:

```json
"camera": {
  "followPxPerUnit": 16,
  "overviewFit": "height",
  "framePadding": 3,
  "minLabelPx": 12,
  "minTapPx": 44,
  "lensScale": { "bac_bo": 1.5, "nam_bo": 1.7 },
  "panMs": 650,
  "holdOnDestMs": 400
}
```

Việc cụ thể cho Neon (theo thứ tự):
1. Bỏ vẽ 2 cạnh khép vòng dài, thay huy hiệu "↻ Khởi Hành" (cả SVG và 3D).
2. Camera theo quân: mỗi lượt tính khung bao (quân + mọi đích của số gieo) + `framePadding`, chọn zoom sao cho ô ≥ `minTapPx`; nếu khung quá rộng thì ưu tiên giữ quân và đích gần nhất, phần còn lại chỉ ra bằng mũi tên ở mép màn.
3. Minimap cố định góc phải trên (≈230×200 px), có Hoàng Sa, Trường Sa, chấm quân, khung camera; chạm để nhảy.
4. Toàn cảnh PA-A: kính lúp Bắc Bộ/Nam Bộ, ô khung 2 quần đảo, nhãn theo LOD (ẩn nhãn nào < `minLabelPx`).
5. Bake: viền tỉnh + nền biển của minimap và ô khung đảo nên xuất thành ảnh tĩnh (PNG/SVG) một lần, không vẽ lại mỗi khung hình.

## 6. Tiêu chí đạt
- Ở 1366×768 và 1024×768: góc nhìn chơi có mọi nhãn ≥ 12 px, mọi ô ≥ 44 px, không cần zoom tay trong cả ván thử 20 lượt.
- Sau mỗi lần gieo, quân và mọi đích hợp lệ nằm trong khung (không bị HUD che) trong ≤ 0.8 s.
- Hoàng Sa và Trường Sa hiện ở cả 2 góc nhìn, ghi rõ trực thuộc.
- Không còn đường nào dài hơn 20 đv cắt ngang đất liền.
- Thầy Linh chơi thử và xác nhận "không còn khó nhìn".

## Nguồn tham khảo
- Mapbox — Optimize map label placement: https://docs.mapbox.com/help/dive-deeper/optimize-map-label-placement/
- Apple HIG — Maps: https://developer.apple.com/design/human-interface-guidelines/maps
- Game Developer — Where should we place the mini map: https://www.gamedeveloper.com/disciplines/-where-should-we-place-the-mini-map-
- Board Game Arena bug #51929 "Much more zoom is needed to make the game playable": https://fa.boardgamearena.com/bug?id=51929

## 7. Bổ sung: bỏ chữ S, chuyển sang bàn vuông truyền thống? (PA-E)

Thầy hỏi thêm: nếu không làm chữ S nữa mà xếp theo kiểu bàn vuông truyền thống 40 ô thì sao. Mockup: `public/proto/mockup-ban-vuong.html`, ảnh `rv019-PA-E-ban-vuong-48-o.png`.

**Đếm ô.** Bàn 40 ô (11×11) = 4 góc + 36 ô cạnh. Nếu giữ 4 sân bay + 3 ô Cơ hội/Khí vận thì chỉ còn 29 chỗ, không đủ cho 34 tỉnh: phải bỏ hoặc gộp 5–6 tỉnh, mất ý nghĩa "đi khắp 34 tỉnh". Em đề xuất **48 ô (13×13)**: 4 góc (Khởi Hành, Cực Bắc Lũng Cú, 2 trạm dừng chân) + 34 tỉnh + 4 sân bay + 3 điểm cực còn lại + 3 Cơ hội/Khí vận. Thứ tự đi theo kim đồng hồ, vẫn theo địa lý: Bắc Bộ → Tây Bắc → Bắc Trung Bộ → Trung Bộ, Tây Nguyên → Nam Bộ → về Khởi Hành.

**Được gì**
- Ở 1366×768 cả bàn đọc được cùng lúc: ô cạnh 50 px, chữ 11.5 px, góc 98 px. Không cần camera, không cần kính lúp.
- Người chơi Monopoly quen ngay: một vòng, mua theo dải màu cụm, thu lương ở Khởi Hành.
- Ô giữa bàn (~550 px) dành cho bản đồ chữ S chiến thuật: tô màu người sở hữu, chấm vị trí quân, Hoàng Sa, Trường Sa luôn hiện. Hình chữ S vẫn còn, chỉ không phải là đường đi.
- Code 3D đơn giản hơn nhiều: bàn phẳng, camera cố định nghiêng, không cần cartogram hay polylabel.

**Mất gì**
- 3 ngã rẽ (Khởi Hành, Ninh Bình, TP.HCM) và 2 nhánh song song QL1A / Trường Sơn: đây là nét riêng của bản Thầy thiết kế, khác hẳn Monopoly thường. Bàn vuông chỉ còn một vòng tròn.
- Không còn "đi dọc chữ S" thật; ô cạnh nhau trên bàn không nhất thiết cạnh nhau ngoài thực địa (ví dụ góc Cực Bắc nằm giữa Tuyên Quang và Lào Cai thì đúng, nhưng Trạm Đèo Ngang làm góc chỉ là ước lệ).
- Ô tỉnh không còn đường bao tỉnh và địa hình đặc trưng (RV-013, RV-016, RV-017) — phải chuyển thành tranh minh hoạ trên ô.
- Kinh tế phải cân lại: 48 ô ÷ 7 bước/lượt ≈ 6,9 lượt mỗi vòng, so với ~27,5 bước/vòng (~3,9 lượt) hiện nay → lương Khởi Hành về chậm gần gấp đôi; chạy lại mô phỏng 10.000 ván.

**Công sức.** `GraphGameEngine.mjs` chạy trên đồ thị nên vòng 48 ô chỉ là đồ thị mới (`nextNodes` thành 1 vòng); phải sinh lại `board_graph.json`, `scene3d.js` đặt ô theo lưới thay vì toạ độ bản đồ, bỏ `board_terrain_s.glb`. Khoảng 1–2 buổi cho Neon, ít hơn làm PA-A + PA-B.

**Phương án lai nếu muốn giữ ngã rẽ.** Bàn vuông 48 ô + 1–2 "đường tắt" cắt qua giữa bàn (ví dụ từ Ninh Bình rẽ vào đường Trường Sơn, ra lại ở Đắk Lắk), vẽ đè lên bản đồ chữ S ở giữa. Giữ được một lựa chọn chiến thuật mà vẫn đọc được cả bàn.

**Nhận định của em.** Nếu ưu tiên số 1 là dễ nhìn và dễ chơi cho học sinh/người mới: chọn bàn vuông 48 ô (có thể thêm 1 đường tắt). Nếu ưu tiên bản sắc "đi dọc chữ S" và các ngã rẽ: giữ chữ S + PA-B/PA-A. Đây là lựa chọn về định hướng game, Thầy quyết.

## 8. Ý Thầy: bàn 48 ô, giữa bàn có trống đồng may mắn + ghép mảnh tỉnh (PA-F)

Thầy chọn bàn vuông 48 ô và đề xuất phần giữa bàn như sau. Ở giữa là vòng xoay may mắn phong cách trống đồng. Mỗi tỉnh khi mở sẽ tạo một mảnh đất, ghép dần vào vùng trống quanh vòng xoay. Có 2 ô đặt chồng thẻ Khí vận và Cơ hội. Mockup: `public/proto/mockup-ban-vuong-trong-dong.html`, ảnh `rv019-PA-F-ban-48-o-trong-dong.png`.

**Bố cục trong mockup.** Bản đồ chữ S nằm bên trái phần giữa bàn (~5,25 px/đv). Trống đồng (Ø ~225 px) đặt đúng vị trí Biển Đông nên chữ S "ôm" quanh trống. Chồng thẻ Cơ hội ở trên, Khí vận ở dưới. Hai ô khung Hoàng Sa (TP Đà Nẵng) và Trường Sa (Khánh Hoà) ở mép phải. Góc dưới trái có bộ đếm "Đã ghép x/34".

**Cảm giác chơi (đánh giá của em)**
- Rất đáng làm. Bản đồ "lộ dần" là một thanh tiến trình chung cả bàn nhìn thấy: mỗi lần mua tỉnh có một khoảnh khắc thoả mãn (mảnh bay từ ô vòng ngoài vào đúng chỗ rồi nổi lên). Cuối ván, cả nước được tô kín màu là một hình ảnh kết thúc đẹp.
- Giá trị giáo dục tự nhiên: học sinh thấy ngay tỉnh mình vừa mua nằm ở đâu, giáp tỉnh nào, mà không cần đọc chữ trên bản đồ (tên đã có ở vòng ngoài).
- Giữa bàn trở thành bảng tình thế: nhìn màu là biết ai đang giữ vùng nào, số ★ trên mảnh là cấp xây. Không cần camera hay kính lúp.
- Trống đồng làm điểm nhấn văn hoá rõ ràng, khác hẳn các bàn cờ kiểu phương Tây.

**Những điểm em đề nghị chốt thêm**
1. **Không để bản đồ có chỗ trống thật.** Tỉnh chưa mở vẫn hiện viền mờ (như mockup), bản đồ luôn đủ 34 tỉnh. "Mở" chỉ là tô màu và nổi mảnh lên. Hoàng Sa, Trường Sa luôn hiện, không mua bán, không đổi màu theo người chơi.
2. **Mảnh ghép đúng vị trí địa lý, tự động.** Không để người chơi tự đặt, để vừa dạy địa lý vừa giữ bản đồ chuẩn.
3. **Mảnh không bao giờ biến mất.** Đổi chủ thì đổi màu; cầm cố thì mảnh hạ xuống, phủ xám; phá sản thì trả về viền mờ.
4. **Trống đồng = cách gieo số bước, thay xúc xắc** (Thầy làm rõ: kiểu vòng quay di chuyển). Một vòng quay chia đều thì mọi số ra như nhau, khác 2 xúc xắc (dồn về 7). Em chia 14 ô theo 14 cánh mặt trời: 13 ô số {3,4,5,6,6,7,7,7,8,8,9,10,11}, trung bình đúng 7 nên số lượt mỗi vòng giữ ~6,9; ít ra số rất nhỏ/rất lớn như xúc xắc thật. Ô thứ 14 là 🥁 **Trống vang**: quay lại để đi, xong được thêm 1 lượt (thay luật gieo đôi; 3 lần liên tiếp thì dừng). Quay khoảng 2 s có tiếng trống, bỏ qua sau ≥ 1 s. Kết quả do server quyết, trống chỉ diễn hoạt cho khớp, để chơi mạng không lệch. Thẻ Cơ hội/Khí vận vẫn là sự kiện khi dừng ô.
5. **Không ghi tên trên bản đồ giữa.** Ở cỡ này Bắc Bộ vẫn nhỏ; chỉ dùng màu + ★, tên đã có trên ô vòng ngoài. Khi trỏ/chạm vào ô vòng ngoài thì mảnh tương ứng sáng lên (và ngược lại).
6. **Hoa văn trống đồng.** Mockup dùng hình chim và mặt trời 14 cánh tự vẽ tạm. Khi làm thật nên tham khảo tư liệu trống Ngọc Lũ / Hoàng Hạ của bảo tàng để vẽ lại bằng code cho đúng tinh thần, rồi bake thành texture tĩnh theo `art/preset.json`.

**Làm 3D.** Mảnh tỉnh = đùn (extrude) đa giác `cartoPolys` có sẵn trong `s_map_data.json`, bake 34 mesh nhỏ một lần. Hoạt cảnh mảnh bay từ ô vào chỗ khoảng 1,2 s (gắn với RV-009/RV-015). Trống đồng = 1 đĩa có texture bake + kim chỉ, quay bằng tween giảm tốc. 2 chồng thẻ là hộp đơn giản. Công sức thêm so với bàn vuông trơn (PA-E): trung bình, khoảng 1–2 buổi.

**Kết luận.** Em khuyến nghị chốt PA-F làm hướng bàn cờ, kèm 6 điểm trên (chờ Thầy xác nhận). Sau đó Neon sinh lại đồ thị vòng 48 ô, chạy mô phỏng 10.000 ván để cân lại lương Khởi Hành (một vòng giờ mất khoảng 6,9 lượt).

## 9. Bản mẫu 3D phong cách (ảnh tĩnh)

Theo yêu cầu của Thầy, em dựng thử cảnh 3D bằng Three.js để hình dung bản cuối. Bản này chỉ để render ảnh, không chơi được. Nó dùng `art/preset.json` (bảng màu, ánh sáng ban ngày, FOV) và dữ liệu `s_map_data.json`. Code: `public/proto3d/index.html` (`?v=overview|drum|tile|map`), ảnh: `docs/review-va-phan-bien/img/rv019-3d-*.png`.

- **Bàn:** khung gỗ trên mặt bàn gỗ, viền đồng. Lòng bàn là biển có hoa văn sóng mờ. 48 ô nổi nhẹ, dải màu cụm quay vào trong. Tên ô đều quay về phía người chơi, chứ không xoay theo 4 cạnh như bàn giấy, vì màn hình chỉ nhìn từ một phía.
- **Bản đồ ghép mảnh:** tỉnh chưa mở là tấm mỏng màu kem, có viền. Tỉnh đã mua được đùn cao 0,42, mang màu người chơi và có nhà mái đỏ theo cấp. Mảnh vừa mua (Lạng Sơn) lơ lửng trong cột sáng trước khi hạ xuống.
- **Trống đồng gieo số:** đĩa đồng có 14 ô số, mặt trời 14 cánh, vành chim bay cách điệu, đế viền đồng, kim chỉ đỏ ở phía Bắc.
- **2 chồng thẻ, 2 ô khung Hoàng Sa / Trường Sa, quân đội nón lá** (4 màu người chơi theo preset).

Nhận xét để làm tiếp: hoa văn trống và đảo đang vẽ tạm; ô tỉnh còn trơn (sau này thêm tranh nhỏ đặc trưng tỉnh); nên thêm bóng đổ mềm, tăng độ đậm màu mảnh tỉnh, và bake mặt trống thành texture có normal map để ra chất đồng chạm nổi.

## 10. Bản 3D v2: phong cách gỗ cắt laser nhiều lớp + trống đồng dạng bàn quay bi

Thầy gửi ảnh tham khảo một bàn cờ gỗ cắt laser có bàn quay bi ở giữa, và muốn trống đồng theo kiểu đó; các ô cũng đang đơn điệu. Em chỉ lấy **tinh thần phong cách** (gỗ nhiều lớp, khe/khay, chi tiết đồng, bàn quay có bi), không chép bố cục hay hình vẽ của sản phẩm đó. Ảnh: `docs/review-va-phan-bien/img/rv019-3d-v2-*.png`.

- **Trống đồng = bàn quay bi:** lòng chảo đồng có mép cao, mặt vành khắc răng cưa và vòng chim bay. Rãnh bi dốc xuống 14 hốc số có vách ngăn; số 6 và 9 có gạch chân để khỏi nhầm khi xoay. Trụ giữa là một trống đồng thu nhỏ (thân thắt eo, mặt trời 14 cánh) với **4 tượng cóc trên mép trống**, đúng chi tiết trống Đông Sơn muộn. Có núm quay ở tâm, bi thép và vạch chỉ hốc thắng phía Bắc.
- **Ô nhiều lớp:** đế gỗ tối → khung màu cụm → nhãn kem bo góc (tên, giá trong nhãn màu) ở nửa ngoài → **khe xây nhà** lõm, viền đồng ở nửa trong, nhà mọc trong khe theo cấp. Ô chức năng có núm đồng tròn thay khe. Chủ sở hữu có viền màu người chơi phát sáng nhẹ ở chân ô.
- **Góc:** khay bát giác hai lớp, đáy khắc biểu tượng và vành đồng.
- **Chồng thẻ, ô khung đảo:** đặt trong khay gỗ có trụ đồng ở 4 góc.

Còn thô, để làm tiếp: tượng cóc và chim mới là hình khối đơn giản (khi làm thật nên dựng lại theo tư liệu trống Ngọc Lũ); thêm tranh nhỏ đặc trưng từng tỉnh lên nhãn; thêm đèn LED hắt nhẹ dưới khe như bản tham khảo (preset đã có `MAT_LED_WARM`); hiệu ứng bi lăn quanh rãnh khi quay (~2 s).

## 11. Bản 3D v3: bàn cao, lòng chảo lăn bi, trống đồng làm núm xoay

Theo góp ý của Thầy: không nghiêng bàn quay như mẫu tham khảo, mà làm **lòng chảo dốc** để sau này bi lăn được; trống đồng thu lại thành **núm xoay ở chính giữa**; vòng ô xung quanh dựng **khung cao** kiểu hộp gỗ nhiều tầng; phần giữa bàn (bản đồ ghép mảnh, chồng thẻ, khay Hoàng Sa/Trường Sa) giữ nguyên.

- **Khung bàn:** đế cao 2.4, vành ô nâng thêm 1.5 so với lòng bàn; mặt hông khắc vòm cửa + cột + chỉ đồng (texture sinh bằng code). Lòng giữa thành một "sân" thấp hơn, nhìn rõ bản đồ.
- **Bàn quay:** lòng chảo gỗ tiện, vành dốc vào trong, đường rãnh đồng cho bi chạy; vòng 14 ô số nghiêng hình nón (bi dừng ở ô nào thì đi bấy nhiêu bước), vách ngăn đồng; nón đồng giữa có 4 tay gạt; viên bi thép minh hoạ.
- **Núm trống đồng:** mặt trời 12 tia + 4 tượng cóc thu nhỏ, tay cầm chữ thập đầu bi đỏ: người chơi vặn núm để quay.
- **Ảnh:** `img/rv019-3d-v3-toan-canh.png`, `rv019-3d-v3-nhin-tu-tren.png`, `rv019-3d-v3-ban-quay-bi.png`, `rv019-3d-v3-can-o-tinh.png`, `rv019-3d-v3-tong-hop.png`. Mã: `public/proto3d/index.html?v=hero|overview|drum|tile|map`.
- **Ghi chú cho bản chơi thật:** lòng chảo dốc ~25° ở vòng ô số, đủ để mô phỏng bi lăn bằng vật lí đơn giản (bi trên mặt nón + ma sát), nhưng **kết quả vẫn do server quyết định**, bi chỉ là hoạt cảnh dẫn tới ô đã chọn.
