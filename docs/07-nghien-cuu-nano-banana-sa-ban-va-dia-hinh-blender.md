# 07 — Nghiên Cứu Pipeline Nano Banana → Texture & Địa Hình Riêng Từng Tỉnh Cho Blender (Có Sân Đế Chừa Quang Cảnh & Landmark)

> **Ngày lập:** 18/12/2026 · **Phiên bản:** Nghiên cứu tiền M3 (chuẩn hóa mô hình sa bàn 3D nâng cấp)
> **Ảnh mẫu tham chiếu đã tạo (`art/references/nano_banana_diorama/`):**
> - [`01_diorama_concept_vietnam_s.jpg`](../art/references/nano_banana_diorama/01_diorama_concept_vietnam_s.jpg) — Mẫu tổng thể sa bàn gỗ Smooth Stylized Diorama tách khe tỉnh & sân đế chờ landmark
> - [`02_tex_lao_cai_mountain_pad.jpg`](../art/references/nano_banana_diorama/02_tex_lao_cai_mountain_pad.jpg) — Mẫu texture top-down tỉnh miền núi **Lào Cai**
> - [`03_tex_da_nang_coastal_pad.jpg`](../art/references/nano_banana_diorama/03_tex_da_nang_coastal_pad.jpg) — Mẫu texture top-down tỉnh duyên hải **Đà Nẵng**
> - [`04_tex_an_giang_delta_pad.jpg`](../art/references/nano_banana_diorama/04_tex_an_giang_delta_pad.jpg) — Mẫu texture top-down tỉnh đồng bằng **An Giang**

---

## 1. Vì Sao Cần Nâng Cấp Mô Hình Tỉnh Hiện Tại

Hiện tại, sa bàn 34 tỉnh (`public/models/vietnam_provinces_34.glb`) đang ép phẳng bề mặt trên `vietnam_relief_2048.webp`, chưa có địa hình nổi riêng biệt theo đặc trưng từng tỉnh (núi đá, ruộng bậc thang, vịnh biển, đồng bằng kênh rạch) và chưa có bố cục sân phẳng định sẵn để cắm cảnh quan phụ hay mô hình 3D Stage 1–3 không bị xuyên cắt qua núi/sông.

Kết hợp giữa **Nano Banana (AI tạo ảnh ý tưởng & texture PBR top-down)** + **xử lý Python (`LANDMARK_PAD` Reserve Mask)** + **Blender 5.1.2 (`Displace` + `Bevel` + `Weighted Normals`)** giải quyết đồng thời 4 bài toán:
1. **Giữ đúng 100% biên giới GIS và chủ quyền biển đảo:** Đường bao tỉnh và 2 quần đảo **Hoàng Sa – Trường Sa** vẫn cắt từ dữ liệu GIS chuẩn (sau khi hoàn tất xin phép / thay nguồn `RV-030`), tuyệt đối không dùng hình dạng đất nước do AI tự vẽ làm lưới cắt 3D. *(Lưu ý: ảnh ý tưởng `01_diorama_concept_vietnam_s.jpg` không thể hiện đủ Hoàng Sa/Trường Sa; trong Blender và bản đồ in bắt buộc gắn node `HOANG_SA_ISLANDS`, `TRUONG_SA_ISLANDS` và nhãn chuẩn theo `RV-024`.)*
2. **Chất liệu riêng giàu chi tiết cho từng tỉnh** (núi Hoàng Liên Sơn – ruộng bậc thang ở Lào Cai; vịnh biển – cửa sông Hàn ở Đà Nẵng; kênh rạch sông Hậu – núi Thất Sơn ở An Giang) nhưng vẫn đồng bộ phong cách *Smooth Stylized Diorama*.
3. **Luôn chừa đủ chỗ cắm quang cảnh đặc biệt & Landmark 3D (`Stage 1–3`)** nhờ vùng sân phẳng chuẩn hóa ngay trên texture & heightmap.
4. **Đạt ngân sách WebGL 60 FPS** theo [`docs/03-quy-chuan-3d-blender-webgl.md`](03-quy-chuan-3d-blender-webgl.md) (`LOD0 <= 3.500 tris`, `<= 250 KB/tỉnh`).

---

## 2. Phân Tích 4 Ảnh Mẫu Đã Sinh Bằng Nano Banana

| Tệp mẫu | Nội dung kiểm chứng | Điểm đạt cho Blender | Điểm cần xử lý thêm bằng Python/Blender |
|---|---|---|---|
| `01_diorama_concept_vietnam_s.jpg` | Tổng thể sa bàn chữ S tách mảnh đặt trong khung gỗ, có sân tròn màu đá sáng trên từng tỉnh | Cho thấy rõ hiệu ứng tách khe giữa các mảnh tỉnh giúp dễ quan sát từng địa phương và giữ khối sân tròn làm điểm tựa thị giác cho landmark | AI vẽ minh họa mang tính ý tưởng (chưa đúng 34 tỉnh mới, thiếu Hoàng Sa/Trường Sa) → chỉ dùng làm **style guide**, không lấy làm lưới địa lý |
| `02_tex_lao_cai_mountain_pad.jpg` | Texture top-down vuông 1:1 cho **Lào Cai**: ruộng bậc thang xanh–vàng, sống núi thông, sông Hồng màu xám xanh ở 2/3 trên-trái, **sân đá tròn phẳng** ở 1/3 dưới-phải | Chiếu thẳng 90° chuẩn UV, không méo phối cảnh, không chữ; sân trống sạch hoàn toàn để đặt cột mốc/nhà sàn/Fansipan | Làm phẳng bóng râm nhẹ trên ruộng bậc thang (`high-pass leveling`), trích `heightmap` để núi cao ở vùng tối/rừng và giữ `height = 0` tại sân tròn |
| `03_tex_da_nang_coastal_pad.jpg` | Texture top-down vuông 1:1 cho **Đà Nẵng**: dải biển ngọc–cát vàng bên phải, cửa sông Hàn uốn giữa, sườn núi xanh phía trên, **sân đá vôi tròn phẳng** ở trung-tâm trái | Phân lớp rất rõ: Nước biển (thấp nhất, bóng nhẹ `roughness ~0.22`) · Bãi cát & Sân đế (phẳng `height = 0`) · Đồi núi Sơn Trà/Hải Vân (nhô cao) | Cần mở rộng nhẹ biên ngoài khi UV-map lên đa giác tỉnh Đà Nẵng thực tế để không lộ viền cắt cứng ở mép |
| `04_tex_an_giang_delta_pad.jpg` | Texture top-down vuông 1:1 cho **An Giang**: ô ruộng đồng bằng xanh mướt, nhánh sông Hậu, hàng dừa, cụm **Thất Sơn** phía tây và **sân cát kết tròn phẳng** phía đông | Cân đối rất tốt giữa địa hình đặc trưng vùng sông nước và khoảng đất trống rộng cho di tích Óc Eo / Miếu Bà | Dùng mặt nạ phân tách màu nước/đất/núi để `roughnessMap` tự động phản chiếu nhẹ trên nhánh sông Hậu và lì mịn trên ruộng lúa |

---

## 3. Phân Loại 6 Nhóm Địa Hình (Biomes) Cho 34 Tỉnh Thành Mới

Thay vì vẽ tay 34 bộ shader khác nhau, quy trình nhóm 34 tỉnh thành sau sắp xếp 2025 theo **6 Nhóm Địa Hình (Biome Presets)** khớp với bản đồ học thuật Địa lí – Lịch sử (`data/learning_objectives.json`):

| Mã Biome | Tên nhóm địa hình | Đặc trưng hình khối & dòng chảy | Ví dụ tỉnh áp dụng | Bảng thông số Blender gợi ý |
|---|---|---|---|---|
| `BIO_ALPINE` | **Núi cao & Ruộng bậc thang** | Sống núi nhọn vát mềm, khe suối hẹp cắt sâu, vân ruộng bậc thang đồng mức | **Lào Cai**, Lai Châu, Điện Biên, Tuyên Quang, Sơn La, Cao Bằng | `dispStrength: 0.42`, mặt nước `roughness: 0.25`, đất núi `roughness: 0.88` |
| `BIO_KARST` | **Trung du & Karst Đá Vôi** | Đỉnh đá vôi nhấp nhô tách khối, vịnh đảo nhỏ ven bờ hoặc thung lũng xen đồi | Lạng Sơn, Thái Nguyên, Phú Thọ, Quảng Ninh, Ninh Bình | `dispStrength: 0.34`, vách đá góc dốc `Bevel 0.015`, thung lũng phẳng đặt cây/đình |
| `BIO_RED_DELTA` | **Châu thổ Sông Hồng & Đô thị** | Địa hình thấp phẳng, hệ thống sông nhánh uốn rộng, ô ruộng – cụm đô thị cổ xen kẽ | Hà Nội, Hải Phòng, Bắc Ninh, Hưng Yên | `dispStrength: 0.14`, mở rộng tỷ lệ sân đế (`>= 35%`) để đặt nhiều kiến trúc di sản |
| `BIO_COASTAL` | **Duyên hải Vịnh Biển & Đèo Dốc** | Một bên dãy Trường Sơn/sườn đèo đổ xuống, giữa là đầm phá/cửa sông, mép còn lại là bãi cát & biển nông | **Đà Nẵng**, Thanh Hóa, Nghệ An, Hà Tĩnh, Quảng Trị, Huế, Quảng Ngãi, Khánh Hòa | `dispStrength: 0.30`, dải nước biển hạ bậc `-0.08`, bãi cát phẳng tiếp giáp sân đế |
| `BIO_HIGHLAND` | **Cao nguyên Bazan Tây Nguyên** | Khối đất đỏ cao nguyên bằng đỉnh dạng bậc thang (*tableland*), hồ thủy điện/thác nước | Gia Lai, Đắk Lắk, Lâm Đồng | `dispStrength: 0.28`, nền cao đồng đều `+0.18` so với mực chuẩn, vát bậc `2` tầng |
| `BIO_MEKONG` | **Châu thổ Sông Cửu Long & Biển Đảo** | Đồng bằng chia ô ruộng xanh, kênh rạch chằng chịt, vài cụm núi sót thấp (Thất Sơn) hoặc đảo | **An Giang**, TP. Hồ Chí Minh, Đồng Nai, Tây Ninh, Đồng Tháp, Vĩnh Long, Cần Thơ, Cà Mau | `dispStrength: 0.16`, mặt kênh rạch hạ `-0.05` phản quang nhẹ, giữ đảo phụ tách rời rõ |

---

## 4. Quy Chuẩn Vùng Chừa Quang Cảnh & Landmark (`LANDMARK_PAD` Reserve Mask)

Đây là quy tắc bắt buộc để khi phát triển tiếp **Chặng M3** (chèn 102 công trình Stage 1–3 + tiểu cảnh địa phương), **không mô hình nào bị xuyên thủng núi hoặc lơ lửng trên sông**:

1. **Vị trí & kích thước vùng sân (`LANDMARK_PAD`):**
   - Với **34 mảnh tỉnh trên sa bàn trung tâm** (`vietnam_provinces_34_v2.glb`): tính **tâm cực (Pole of Inaccessibility / Visual Center)** nằm trọn bên trong đa giác tỉnh, chọn bán kính sân phẳng `R_pad >= 0.28 * R_inscribed` (tối thiểu `0.38` đơn vị trên mảnh tỉnh nhỏ như Hưng Yên/Bắc Ninh).
   - Với **ô bàn cờ 3D vòng ngoài (`<province_id>.glb`, đế `2.2m × 2.2m`)**: giữ vùng trung tâm `1.15m × 1.15m` làm sân `LANDMARK_PAD` phẳng (`height = 0.0`), còn **45%–55% diện tích xung quanh** (rìa sau và hai góc bên) dựng địa hình sông/núi/biển bao bọc lấy sân đế, cộng thêm `ANCHOR_TOKEN_0..3` và **2 điểm neo quang cảnh phụ (`ANCHOR_SCENERY_1..2`)**.
2. **Mặt nạ san phẳng (`Pad Flatten Mask`):**
   - Dùng một kênh ảnh xám `pad_mask.png` (`0` = giữ nguyên địa hình, `1` = vùng sân đế, chuyển tiếp mượt Gaussian bán kính `12–18 px` ở mép sân):
     $$H_{\text{final}}(u, v) = H_{\text{raw}}(u, v) \cdot \bigl(1 - M_{\text{pad}}(u, v)\bigr)$$
   - Nhờ công thức này, dù Nano Banana vẽ vỉa đá hay viền sân hơi lệch cao độ, lưới 3D thực tế trong Blender tại vùng `LANDMARK_PAD` luôn phẳng tuyệt đối (`z = const`), bảo đảm đế `STAGE_1`, `STAGE_2`, `STAGE_3` đặt khít `0.00 m` không hở chân, không lún núi.
3. **Phân tách khoảng cách tỉnh nổi (`scene3d.js`):**
   - Đã triển khai cơ chế tách giãn vị trí nổi theo bán kính bao từng tỉnh (`_computeLiftedProvinceLayout` trong `public/app/scene3d.js`): khi tỉnh được sở hữu và nhô lên trên mặt biển, khoảng cách tâm tối thiểu giữa các tỉnh lân cận (như cụm Hà Nội – Hưng Yên – Hải Phòng – Ninh Bình hay cụm Cần Thơ – An Giang – Vĩnh Long) được nới giãn tự động từ **`1.02` → `2.05` đơn vị** kèm trụ sáng nghiêng nối về đúng vị trí địa lý trên bản đồ nền, tránh tình trạng các mảnh địa hình/landmark che lấp nhau khi xoay góc nhìn.

---

## 5. Quy Trình Sản Xuất Từ Nano Banana Đến `.glb` Trong Blender 5.1.2

```text
[1. Prompt chuẩn Top-Down 1:1 trên Nano Banana]
   (1 Biome Prompt + Pad trống góc quy định, không text, flat diffuse)
          │
          ▼
[2. Hậu xử lý Python (Pillow / NumPy)]
   ├─ Khử bóng đổ cục bộ → Albedo chuẩn (512×512 hoặc Atlas 2048×2048)
   ├─ Sinh Heightmap + nhân Pad Flatten Mask (H_pad = 0)
   └─ Tính Sobel → Normal Map & Water/Stone Mask → Roughness Map
          │
          ▼
[3. Blender 5.1.2 (`bpy` headless)]
   ├─ Cắt đa giác biên giới GIS tỉnh + Extrude thành bệ gỗ/đá vát mép (`Bevel 2 seg`)
   ├─ Chia lưới mặt trên (`Remesh / Subdivide` kiểm soát vùng núi & sân)
   ├─ Áp Modifier `DISPLACE` bằng Heightmap (UV phẳng khớp đúng đa giác tỉnh)
   ├─ Tạo Empty: `ANCHOR_LANDMARK`, `ANCHOR_SCENERY_1`, `ANCHOR_SCENERY_2`
   ├─ Áp `shade_smooth()` + `WEIGHTED_NORMAL` + `DECIMATE` giữ <= 3.500 tris/tỉnh
   └─ Bake hoặc đóng gói Texture WebP/KTX2 + nén gltfpack (`<= 250 KB/file`)
          │
          ▼
[4. Kiểm toán bắt buộc]
   └─ `node scripts/audit_glb.mjs` (tris, KB, node tree, MAT_*) + playtest 60 FPS
```

---

## 6. Lưu Ý Pháp Lý & Khai Báo AI Trước Khi Thương Mại Hóa

- Theo quy định minh bạch dự thi (`RV-023`, `RV-027`) và phản biện bản quyền tại [`2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md`](review-va-phan-bien/2026-12-17-claude-review-khoi-nghiep-ar-su-dia-ban-quyen.md):
  1. Các ảnh sinh từ Nano Banana trong `art/references/nano_banana_diorama/` hiện chỉ lưu ở thư mục tham chiếu nội bộ (**không** đóng gói vào `public/` hay `dist-pages/`) và được ghi rõ trong [`docs/khoi-nghiep/khai-bao-ai.md`](khoi-nghiep/khai-bao-ai.md).
  2. Khi chuyển sang dựng bản thương mại cho 34 tỉnh, nhóm dự án có hai lựa chọn sạch 100% bản quyền:
     - **(Khuyến nghị)** Dùng **Blender Procedural Shader + Geometry Nodes / Heightmap toán học từ dữ liệu độ cao mở (SRTM / DEM)** theo đúng bảng thông số 6 Biome & bảng màu lấy cảm hứng từ 4 ảnh mẫu này → 100% tự sở hữu (`tu-ve`), không phụ thuộc điều khoản ảnh AI.
     - Hoặc nếu dùng texture vẽ lại dựa trên mẫu tham chiếu, phải tô vẽ lại qua tay họa sĩ/học sinh hoặc kiểm tra điều khoản thương mại của trình tạo ảnh trước khi ghi `commercialOk: true` vào `data/asset_licenses.json`.
