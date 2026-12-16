# Đặc Tả Tái Thiết Kế Toàn Diện `v4.0` — Monopoly Việt 3D (Bàn Cờ 56 Ô, Sa Bàn 102 Địa Danh Thật & Chuẩn Monopoly 2024)

> **Ngày ban hành:** 15/12/2026  
> **Chủ sở hữu & Người duyệt:** Thầy Vũ Hoàng Linh  
> **Tác giả tổng hợp:** Antigravity Orchestrator (Gemini 4 Neon High)  
> **Vai trò tài liệu:** Bản thiết kế gốc cho **6 Chặng `M1 → M6`**. Mọi Agent (**Neon**, **Claude Code**, **Reviewer**, **Tester**) phải đọc tài liệu này trước khi sửa code, dựng Blender hoặc nghiệm thu từng chặng.

---

## 1. Các Quyết Định Thiết Kế Đã Chốt Với Thầy (A1–A6)

| Hạng mục | Quyết định chính thức (`v4.0`) |
|---|---|
| **A1 — Bố cục Bàn Cờ** | **56 Ô (`15×15`, 13 ô/cạnh)**: **4 Góc chuẩn Monopoly** (`0`: Xuất Phát, `14`: Nhà Tù Côn Đảo, `28`: Trạm Dừng Nghỉ Cao Tốc, `42`: Vào Tù) · **4 Điểm Cực đặt đúng ô chính giữa 4 cạnh** (`7`: Cực Nam, `21`: Cực Tây, `35`: Cực Bắc, `49`: Cực Đông) · **34 tỉnh thành** · **4 Sân bay** · **10 ô chức năng** (`4 Cơ Hội`, `4 Khí Vận`, `2 Thuế`). |
| **A2 — Trống Đồng 14 Ô & Luật Đôi** | Giữ bàn xoay **Trống Đồng 14 ô** quy đổi từ 2d6: `[12⭐, 5, 9, 6⭐, 11, 7, 4, 8, 6, 10, 7, 8, 5, 3]`. Có **2 ô Đôi `⭐`** (`slot 0 = 12⭐`, `slot 3 = 6⭐`, tỷ lệ Đôi `2/14 ≈ 14,3%`). Quay trúng Đôi được thêm 1 lượt; **3 lần Đôi liên tiếp → Vào Tù Côn Đảo**. Đang ở tù quay trúng đúng **`12⭐`** → **Ra Tù miễn phí & đi 12 bước**. |
| **A3 — Góc 2 & Góc 3** | Góc 2 (`14`): **Nhà Tù Côn Đảo** (chia 2 vùng: ô vuông song sắt *Trong Tù* + viền chữ L *Thăm Di Tích*). Góc 3 (`28`): **Trạm Dừng Nghỉ Cao Tốc** (đáp vào nhận toàn bộ Quỹ Thuế & Tiền Phạt tích lũy). |
| **A4 — Thang Tiền Tệ Gọn & Công Bằng Đi Sau (`v4.1.1`)** | Quy đổi `1 điểm = 1k VNĐ` (bỏ hệ số `×10`): **tất cả 4 người chơi đều khởi điểm đúng `1.500k`** và **`0` thẻ ưu tiên** chuẩn Monopoly gốc, qua Khởi Hành `+200k`, giá đất `60k – 400k`, bảo lãnh tù `50k`, 5 mệnh giá `10k · 20k · 50k · 100k · 500k`. Chống lợi thế đi đầu bằng: **mỗi người chơi quay Trống Đồng chọn thứ tự đi đầu (`openingOrderRoll`)** khi `startGame` (ai điểm cao đi trước, hòa quay lại) + **Đấu Giá bắt buộc** khi từ chối mua đất. *(Đã bỏ `seatOrderCards` theo chốt của Thầy).* |
| **A5 — Cơ chế Monopoly Chuẩn + Việt Nam** | Đầy đủ: **Nhà Tù Côn Đảo** (`3` lượt / bảo lãnh `50k` / thẻ Ra Tù Miễn Phí / quay `12⭐`), **Đấu Giá (`AUCTION`)**, **Giao Dịch (`TRADE`)**, **Thế Chấp (`MORTGAGE`)** `50%` & chuộc `+10%`, bán Địa danh `50%`, **4 bậc tỉnh (`0 → 1 → 2 → 3`)** với **quyền nâng từ xa khi qua Khởi Hành (`Stage 0 → 1` trả tiền hoặc Skip)** và **thẻ Cơ Hội nâng từ xa `Stage 1 → 2`**, **7 Thẻ Đặc Biệt giữ tay**, **40 thẻ Cơ Hội/Khí Vận câu chuyện Việt Nam** (bội `10k`), và **Lịch 12 Tháng / 4 Mùa**. |
| **A6 — Chất Lượng 3D & Blender MCP** | Dùng **Blender + MCP (`ahujasid/blender-mcp`) + ảnh địa danh thật** để dựng mô hình chi tiết từng đợt (mục tiêu poly cao chân thực: `8.000–25.000 tris/địa danh`, `6.000–15.000 tris/nhân vật & xe`), tải động theo cụm/giai đoạn để giữ tốc độ trình duyệt mượt mà. |

---

## 2. Bản Đồ Bố Trí Đủ 56 Ô Bàn Cờ (`data/board_graph.json v4.0.0`)

| Cạnh / Góc | Thứ tự (`0 → 55`) | Ô Đất / Chức Năng (Kèm Cụm & Giá) |
|---|---|---|
| **Góc 0 (SE)** | `0` | ★ **Khởi Hành — Hello Việt Nam** (Qua/Dừng nhận `+200k` + thưởng Cực/Xuất khẩu) |
| **Cạnh Nam (`1..13`, đi sang Tây)** | `1..6` | `1` Cà Mau (`60k`) · `2` ♦ Khí Vận Nam · `3` An Giang (`70k`) · `4` 💰 Thuế Thu Nhập (`100k`) · `5` ✈ SB Tân Sơn Nhất (`200k`) · `6` TP. Cần Thơ (`100k`) |
| **Giữa Cạnh Nam** | **`7`** | ⚑ **Điểm Cực Nam — Đất Mũi** (`150k` — Lồng kính ngay khi mua) |
| **Cạnh Nam (tiếp)** | `8..13` | `8` Vĩnh Long (`110k`) · `9` ? Cơ Hội Nam · `10` Đồng Tháp (`120k`) · `11` Tây Ninh (`140k`) · `12` Đồng Nai (`150k`) · `13` TP. Hồ Chí Minh (`180k`) |
| **Góc 1 (SW)** | `14` | ⛓️ **Nhà Tù Côn Đảo** (Ô vuông song sắt *Trong Tù* / Viền chữ L *Thăm Di Tích*) |
| **Cạnh Tây (`15..27`, lên Bắc)** | `15..20` | `15` Lâm Đồng (`180k`) · `16` Đắk Lắk (`160k`) · `17` ♦ Khí Vận Tây · `18` Gia Lai (`160k`) · `19` ✈ SB Cam Ranh (`200k`) · `20` Phú Thọ (`130k`) |
| **Giữa Cạnh Tây** | **`21`** | ⚑ **Điểm Cực Tây — A Pa Chải** (`150k` — Lồng kính ngay khi mua) |
| **Cạnh Tây (tiếp)** | `22..27` | `22` Sơn La (`150k`) · `23` ? Cơ Hội Tây · `24` Điện Biên (`170k`) · `25` Lai Châu (`170k`) · `26` Lào Cai (`220k`) · `27` Tuyên Quang (`210k`) |
| **Góc 2 (NW)** | `28` | 🛣️ **Trạm Dừng Nghỉ Cao Tốc** (Nghỉ an toàn & nhận 100% Quỹ Thuế + Tiền Phạt) |
| **Cạnh Bắc (`29..41`, sang Đông)** | `29..34` | `29` Cao Bằng (`190k`) · `30` Thái Nguyên (`200k`) · `31` ? Cơ Hội Bắc · `32` Lạng Sơn (`220k`) · `33` ✈ SB Nội Bài (`200k`) · `34` Bắc Ninh (`240k`) |
| **Giữa Cạnh Bắc** | **`35`** | ⚑ **Điểm Cực Bắc — Lũng Cú** (`150k` — Lồng kính ngay khi mua) |
| **Cạnh Bắc (tiếp)** | `36..41` | `36` Hà Nội (`350k`) · `37` ♦ Khí Vận Bắc · `38` Hưng Yên (`230k`) · `39` Hải Phòng (`280k`) · `40` Quảng Ninh (`320k`) · `41` Ninh Bình (`270k`) |
| **Góc 3 (NE)** | `42` | 🚔 **Vào Tù** (Chuyển thẳng tới ô `14` Nhà Tù Côn Đảo & mất lượt) |
| **Cạnh Đông (`43..55`, xuống Nam)** | `43..48` | `43` Thanh Hóa (`250k`) · `44` Nghệ An (`270k`) · `45` ♦ Khí Vận Đông · `46` Hà Tĩnh (`240k`) · `47` Quảng Trị (`290k`) · `48` ✈ SB Đà Nẵng (`200k`) |
| **Giữa Cạnh Đông** | **`49`** | ⚑ **Điểm Cực Đông — Mũi Đôi** (`150k` — Lồng kính ngay khi mua) |
| **Cạnh Đông (tiếp)** | `50..55` | `50` Huế (`320k`) · `51` ? Cơ Hội Đông · `52` Đà Nẵng (`380k`) · `53` 💎 Thuế Di Sản (`75k`) · `54` Quảng Ngãi (`340k`) · `55` Khánh Hòa (`400k`) |

---

## 3. Cơ Chế Sở Hữu 4 Bậc & 3 Dải Ô Không Che Chữ

### 3.1. Bốn Bậc Tỉnh (`Stage 0 → 1 → 2 → 3`) & Ô Đặc Biệt
1. **Stage `0` (Mua Đất):** Trả `price` → Mảnh tỉnh trên sa bàn Việt Nam sáng lên theo màu người chơi (chỉ có nền đất tỉnh, thu `baseToll`). Có thể dùng để thế chấp (`50% price`).
2. **Stage `1` (Địa danh Cấp 1):** Quay lại tỉnh mình sở hữu **hoặc sử dụng 1 quyền Đầu tư từ xa khi đi qua/dừng Khởi Hành** (trả `upgradeCost[1]` để nâng **duy nhất từ `Stage 0 → 1`**, hoặc bấm **Skip/Bỏ qua**) → Mọc mô hình 3D **Địa danh 1** trên đúng vị trí sa bàn + hiển thị mô hình bậc 1 tại ô cạnh vuông. *(Ví dụ Quảng Trị: Thành cổ Quảng Trị; Đà Nẵng: Cù Lao Chàm).*
3. **Stage `2` (Địa danh Cấp 2):** Quay lại ô tỉnh của mình **hoặc dùng thẻ Cơ Hội *"Giấy Phép Kiến Thiết Bậc 2"* (`remote_upgrade_stage2`)** để trả `upgradeCost[2]` nâng từ xa **`Stage 1 → 2`** → Mọc thêm **Địa danh 2** tại vị trí riêng trên sa bàn + nâng cấp mô hình tại ô cạnh vuông. *(Ví dụ Quảng Trị: Nghĩa trang Liệt sĩ Trường Sơn; Đà Nẵng: Bán đảo Sơn Trà).*
4. **Stage `3` (Kỳ Quan Lồng Kính):** Trả `upgradeCost[3]` → Mọc **Địa danh 3** trên sa bàn và **lồng kính trưng bày kiểu ROKR Fortune Quest bật sáng** ngay trên ô đất cạnh vuông, khóa độc quyền (`isLockedWonder: true`). *(Ví dụ Quảng Trị: Hang Sơn Đoòng; Đà Nẵng: Phố cổ Hội An).*
5. **Điểm Cực (`extreme_point`) & Sân Bay (`airport`):** Mua 1 lần lên ngay **Stage 1** — hiển thị ngay Cột Cờ / Cột Mốc Tổ Quốc (trên cả sa bàn & lồng kính ô đất) hoặc Nhà ga Sân bay trong Lồng kính.

### 3.2. Phân Tách 3 Dải Ô Chuẩn (Chống Che Chữ)
- **Dải trong (`28%`, sát sa bàn):** Thanh màu cụm + Hốc Lồng Kính ROKR (chứa mô hình cấp `1..3` hoặc Cột cờ Cực / Sân bay).
- **Dải giữa (`38%`):** Làn đường di chuyển (`trackPos`) — Nhân vật / Xe máy / Ô tô chỉ chạy dọc làn giữa này.
- **Dải ngoài (`34%`, xoay đều hướng ra ngoài 4 cạnh):** Tên tỉnh + Giá tiền cố định một góc chuẩn → **0% bị nhân vật che chữ**; ngoài cùng mép ô gắn Chip Avatar chủ sở hữu.

### 3.3. Danh Mục 102 Địa Danh 3D Chuẩn Cho 34 Tỉnh (Dễ Dựng Mô Hình & Tăng Dần Nổi Tiếng / Lịch Sử)

| # | Mã tỉnh | Tỉnh / Thành | Level 1 (Khởi đầu kiến trúc) | Level 2 (Biểu tượng mở rộng) | Level 3 (Kỳ quan Lồng Kính) |
|---:|---|---|---|---|---|
| 1 | `ca_mau` | Cà Mau | Nhà Công tử Bạc Liêu | Cánh đồng Điện gió Bạc Liêu | Chùa Xiêm Cán |
| 2 | `an_giang` | An Giang | Cổng Tam Quan Rạch Giá | Miếu Bà Chúa Xứ Núi Sam | Cầu Hôn & Tháp Đồng Hồ Phú Quốc |
| 3 | `can_tho` | TP. Cần Thơ | Nhà cổ Bình Thủy | Chùa Dơi (Chùa Mã Tộc) | Chợ Nổi Cái Răng & Cầu Đi Bộ Ninh Kiều |
| 4 | `vinh_long` | Vĩnh Long | Lò Gạch Cổ Mang Thít | Chùa Âng (Trà Vinh) | Cầu Mỹ Thuận |
| 5 | `dong_thap` | Đồng Tháp | Chùa Vĩnh Tràng | Nhà cổ Huỳnh Thủy Lê | Lăng Cụ Phó bảng Nguyễn Sinh Sắc |
| 6 | `tay_ninh` | Tây Ninh | Tháp cổ Bình Thạnh | Tòa Thánh Tây Ninh | Tượng Phật Bà Tây Bổ Đà Sơn (Núi Bà Đen) |
| 7 | `dong_nai` | Đồng Nai | Văn Miếu Trấn Biên | Tượng đài Chiến thắng Đồng Xoài | Nhà Máy Thủy Điện Trị An |
| 8 | `tp_hcm` | TP. Hồ Chí Minh | Chợ Bến Thành | Dinh Độc Lập | Tòa Tháp Landmark 81 |
| 9 | `lam_dong` | Lâm Đồng | Tháp Chăm Pô Sah Inư | Ga Đà Lạt (Ga Xe Lửa Cổ) | Quảng Trường Lâm Viên (Nụ Hoa Atisô) |
| 10 | `dak_lak` | Đắk Lắk | Tháp Nhạn (Tuy Hòa) | Tháp Nghinh Phong | Bảo Tàng Thế Giới Cà Phê |
| 11 | `gia_lai` | Gia Lai | Tháp Đôi Quy Nhơn | Bảo Tàng & Tượng Đài Hoàng Đế Quang Trung | Nhà Rông Tây Nguyên & Quảng Trường Đại Đoàn Kết |
| 12 | `phu_tho` | Phú Thọ | Tháp Bình Sơn | Đập Thủy Điện Hòa Bình & Tượng Đài Bác Hồ | Đền Hùng (Cổng Đền & Đền Thượng) |
| 13 | `son_la` | Sơn La | Cầu Pá Uôn | Nhà Tù Sơn La & Cây Đào Tô Hiệu | Nhà Máy Thủy Điện Sơn La |
| 14 | `dien_bien` | Điện Biên | Cầu Mường Thanh | Hầm Chỉ Huy Đờ Cát | Tượng Đài Chiến Thắng Điện Biên Phủ (Đồi D1) |
| 15 | `lai_chau` | Lai Châu | Đền Vua Lê Thái Tổ (Nậm Nhùn) | Cầu Kính Rồng Mây (Đèo Ô Quy Hồ) | Tượng Đài Bác Hồ Với Đồng Bào Lai Châu |
| 16 | `lao_cai` | Lào Cai | Nhà Thờ Đá Sa Pa | Ga Cáp Treo Fansipan | Chóp Đỉnh Fansipan 3.143m & Đại Tượng Phật |
| 17 | `tuyen_quang` | Tuyên Quang | Thành Nhà Mạc Tuyên Quang | Dinh Thự Vua Mèo (Họ Vương) | Đình Tân Trào & Lán Nà Nưa |
| 18 | `cao_bang` | Cao Bằng | Chùa Phật Tích Trúc Lâm Bản Giốc | Thác Bản Giốc 3 Tầng | Khu Di Tích Pác Bó (Hang Cốc Bó) |
| 19 | `thai_nguyen` | Thái Nguyên | Bảo Tàng Văn Hóa Các Dân Tộc Việt Nam | Khu Di Tích ATK Định Hóa | Đảo Bà Góa & Hồ Ba Bể |
| 20 | `lang_son` | Lạng Sơn | Đền & Cầu Kỳ Cùng | Thành Nhà Mạc & Nàng Tô Thị | Cửa Khẩu Quốc Tế Hữu Nghị (Cổng Quốc Môn) |
| 21 | `bac_ninh` | Bắc Ninh | Chùa Vĩnh Nghiêm | Tháp Hòa Phong (Chùa Dâu) | Đền Đô & Thủy Đình Quan Họ |
| 22 | `ha_noi` | Hà Nội | Chùa Một Cột | Khuê Văn Các (Văn Miếu – Quốc Tử Giám) | Tháp Rùa & Cầu Thê Húc (Hồ Hoàn Kiếm) |
| 23 | `hung_yen` | Hưng Yên | Văn Miếu Xích Đằng | Đền Đa Hòa (Chử Đồng Tử) | Gác Chuông Chùa Keo |
| 24 | `hai_phong` | Hải Phòng | Nhà Hát Lớn Hải Phòng | Đền Kiếp Bạc | Bãi Cọc & Tượng Đài Bạch Đằng Giang |
| 25 | `quang_ninh` | Quảng Ninh | Bảo Tàng Quảng Ninh (Khối Than Đá) | Chùa Đồng Yên Tử | Hòn Trống Mái & Du Thuyền Vịnh Hạ Long |
| 26 | `ninh_binh` | Ninh Bình | Tháp Phổ Minh | Bảo Tháp 13 Tầng Chùa Bái Đính | Hành Cung Vũ Lâm & Núi Đá Tràng An |
| 27 | `thanh_hoa` | Thanh Hóa | Cầu Hàm Rồng | Chính Điện Cố Đô Lam Kinh | Cổng Nam Thành Nhà Hồ |
| 28 | `nghe_an` | Nghệ An | Cổng Tiền Môn Thành Cổ Vinh | Tượng Đài Bác Hồ (Quảng Trường Vinh) | Nhà Tranh Làng Sen (Khu Di Tích Kim Liên) |
| 29 | `ha_tinh` | Hà Tĩnh | Khu Lưu Niệm Đại Thi Hào Nguyễn Du | Cổng Vòm Chùa Hương Tích | Tháp Chuông & Đài Tưởng Niệm Ngã Ba Đồng Lộc |
| 30 | `quang_tri` | Quảng Trị | Thành cổ Quảng Trị | Nghĩa trang Liệt sĩ Trường Sơn | Hang Sơn Đoòng |
| 31 | `hue` | Huế | Cầu Trường Tiền | Tháp Phước Duyên (Chùa Thiên Mụ) | Ngọ Môn & Lầu Ngũ Phụng (Đại Nội Huế) |
| 32 | `da_nang` | Đà Nẵng | Cù Lao Chàm (Chùa Hải Tạng & Cầu Tàu) | Bán đảo Sơn Trà (Chùa Linh Ứng & Tượng Phật Bà) | Phố cổ Hội An (Chùa Cầu) |
| 33 | `quang_ngai` | Quảng Ngãi | Nhà Thờ Gỗ Kon Tum | Cổng Tò Vò & Hải Đăng Đảo Lý Sơn | Tượng Đài Hải Đội Hoàng Sa Kiêm Quản Bắc Hải |
| 34 | `khanh_hoa` | Khánh Hòa | Tháp Chăm Po Klong Garai | Tháp Trầm Hương (Nha Trang) | Quần Thể Tháp Bà Ponagar |

---

## 4. Kế Hoạch Triển Khai 6 Chặng (`M1 → M6`) Cho Agent & Reviewer

| Chặng | Mục tiêu cốt lõi | Phương án kỹ thuật chính | Tiêu chí nghiệm thu (`PASS/FAIL` cho Reviewer/Tester) |
|---|---|---|---|
| **M1** *(Hoàn tất `v4.1.1`)* | Chốt Spec `v4.1.1`, kho `102` địa danh lịch sử, đồ thị `56` ô, Trống Đồng có Đôi, quay chọn lượt đầu công bằng (`openingOrderRoll`), luật Monopoly chuẩn & thang `1.500k` | `docs/05-ke-hoach-tai-thiet-ke-v4.md` · `data/landmarks_lore.json` · `scripts/generate_board_graph.mjs` · `data/journey_cards.json` · `GraphGameEngine.mjs` · `SocketServer.mjs` · `simulate_economy.mjs` · `tests/*.mjs` | ① `node --test`: **79/79 PASS** (`state_patch` max `3.467 B`, `0,0155 ms/op`); ② `simulate_economy.mjs` (10.000 ván): **4/4 Gate-1 PASS**, lệch 4 người chơi **`1,24%`** (`<= 6.0%`); ③ `sync_vault.py --check` exit `0`. |
| **M2** *(Hoàn tất — Chờ duyệt)* | Bàn gỗ `56` ô chuẩn trên mặt bàn sáng (`Playmat` tiền/thẻ 4 phía), chia 3 dải không che chữ, text 4 cạnh hướng ra ngoài, Nhà Tù 2 khu & Lồng Kính ROKR | Script Blender `build_tabletop_board_56.py` + chỉnh `scene3d.js` dùng `trackPos`, `textPos`, `chipPos`, Lồng Kính & 4 góc vuông/Nhà Tù Côn Đảo 3D | Chụp **6 góc** (`Top-Down`, 4 cạnh & cận cảnh Nhà Tù Côn Đảo qua `?qa=1`): `0%` text bị quân che; `100%` chữ 4 cạnh quay ra ngoài; `12/12` GLB PASS (`16.816 tris / 634.3 KB`); `0` lỗi Console/HTTP >= 400. |
| **M3** | **Đợt Mẫu Vàng 3D theo ẢNH THẬT** qua Blender MCP (`ahujasid/blender-mcp`): 4 Góc thật, 4 Nhân vật VN + 4 Phương tiện, 4 Điểm Cực, 4 Sân bay & 3 Tỉnh mẫu (*Quảng Trị, Đà Nẵng, Hà Nội*) | Lưu 2–3 ảnh thật vào `art/references/<id>/` → Dựng Blender chi tiết (`8k–25k tris/địa danh`, PBR/Bake) → Render 4 góc `art/previews/<id>.png` | `100%` mẫu có ảnh tham chiếu thật + ảnh render 4 góc đạt độ nhận diện thật trước mắt Thầy; kiểm định poly/size không crash WebGL. |
| **M4** | Di chuyển đa phương tiện (`Xe máy 1–3 ô`, `Ô tô 4+ ô`, `Thuyền vùng biển`, `Máy bay`), 5 góc Camera Monopoly 2024 & Chế độ **Ngắm Địa Danh 360° + Lịch sử** | `VehicleMovementRig` trong `animPresets.js` + `CameraDirector` 5 chế độ + raycast công trình trên sa bàn mở popup xoay 360° & thông tin `landmarks_lore.json` | Playtest quay đủ 4 phương tiện chạy đúng làn `trackPos`; click *Thành cổ Quảng Trị* xoay mượt 360° kèm bài lịch sử; giữ `>= 55 FPS` ở mức Vừa. |
| **M5** | Đại tu UI/UX Monopoly 2024: Hiệu ứng **Quạt Tiền Bay (`Pay`: Người trả `-X` → Tiền giấy VN → Người nhận `+X`)**, Playmat tiền & thẻ, Popup Đấu Giá / Giao Dịch / Thế Chấp / Vào Tù song sắt | `PresentationDirector` + modal Đấu Giá / Giao Dịch / Quản lý Tài sản (Thế chấp, Chuộc, Bán địa danh) + overlay giao dịch tiền theo mẫu Ubisoft Ảnh 3 | Chụp thực tế màn hình trả tiền, đấu giá, giao dịch, vào tù; test trên `1366×768` & Tablet `1024×768`; `.hud-top` 1 hàng; `0` Console/HTTP error. |
| **M6** | Sản xuất nốt 31 tỉnh (`93` địa danh thật chia 6 đợt theo vùng miền) + Tải động `.glb` (*lazy-load*) + Đóng gói PWA | Thực thi lần lượt từng miền theo quy chuẩn Ảnh Thật + Visual QA; `AssetStreamingManager` tải model theo cấp tỉnh được nâng cấp; cập nhật `sw.js` | Đủ `34/34` tỉnh (`102` địa danh thật) chạy mượt `< 3s` tải trang đầu, `>= 55 FPS` trên Desktop/Tablet, hoàn tất đồng bộ Obsidian. |

---

## 5. Kiểm Tra & Hướng Dẫn Kích Hoạt Blender MCP Để Chuẩn Bị Chặng M2–M3

Trên máy **`HOANGLINH-PC`** (`D:\Blender\blender.exe`):
- **Trạng thái kiểm tra thực tế (15/12/2026 — cập nhật sau cài Blender `5.1.2`):**
  - **`D:\Blender\blender.exe` (`5.1.2`):** Đã cài đặt đầy đủ, xuất `board_tabletop_56.glb` (`16.816 tris`, `634.3 KB`) mượt.
  - MCP nội bộ **`cad_cad / blender_studio_render`**: **ĐÃ KẾT NỐI** (render kiểm tra Cycles trực tiếp `art/previews/board_tabletop_56_preview_*.png`).
  - **`uvx` & `ahujasid/blender-mcp`** (cổng TCP `127.0.0.1:9876`): File `C:\Users\ADMIN\.local\bin\uvx.exe` **đã tồn tại** nhưng **chưa thêm vào `PATH`** (`uvx_on_path: false`), và cổng `127.0.0.1:9876` vẫn trả **`ECONNREFUSED`** (chưa bật add-on `Connect to MCP server` trong Blender GUI).
- **3 bước bật `ahujasid/blender-mcp` khi muốn điều khiển Blender Viewport trực tiếp:**
  1. Tải file **`addon.py`** từ repo `https://github.com/ahujasid/blender-mcp` và cài `uv` (`powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`) để có `uvx`.
  2. Mở **Blender** → `Edit` → `Preferences` → `Add-ons` → `Install from Disk...` → chọn `addon.py` → tích bật **Interface: Blender MCP** → nhấn **Connect to MCP server** ở thanh bên `N` trong 3D Viewport (mở cổng `9876`).
  3. Trong Antigravity MCP config (`C:\Users\ADMIN\.gemini\config\mcp_config.json`), thêm server `"blender": { "command": "uvx", "args": ["blender-mcp"] }`. Ngoài ra với các công trình hữu cơ/phức tạp (Hang Sơn Đoòng, Tượng đài, Tán cây, Tàu cá, Nhân vật), có thể kết hợp **Image-to-3D (Tripo 3D / Meshy)** rồi đưa về Blender tối ưu retopology & bake vật liệu.

---

## 6. Kết Quả Kiểm Định Cập Nhật `v4.1.1` & Chặng M2

### 6.1. Kiểm thử Tự động (`node --test`) & GLB Audit
- Lệnh chạy: `node --test tests\gd2_graph_engine.test.mjs tests\gd2_room_socket.test.mjs tests\gd4_ws_multiplayer.test.mjs`
- Kết quả: **79 / 79 PASS** (`3` suites · `0` fail · `0` skipped · `375,79 ms`):
  - `gd2_graph_engine.test.mjs` (`50/50`): Toàn vẹn `56` ô, `102` địa danh trong `landmarks_lore.json`, vốn `1.500k` đều 4 ghế + **`openingOrderRoll`** quay Trống Đồng chọn thứ tự đầu ván (không `seatOrderCards`), quyền qua Khởi Hành nâng `Stage 0 → 1` (hoặc Skip), thẻ Cơ Hội `remote_upgrade_stage2` nâng `Stage 1 → 2`, đủ **7 thẻ đặc biệt**, Trống Đồng 14 ô + luật Đôi (`12⭐` / `6⭐` + 3 Đôi vào Tù), Nhà Tù Côn Đảo, Đấu Giá (`AUCTION`), Giao dịch P2P (`TRADE`), Thế chấp `50%` & chuộc `55%`, Lịch 12 Tháng / 4 Mùa & 4 điều kiện thắng.
  - `gd2_room_socket.test.mjs` (`20/20`) & `gd4_ws_multiplayer.test.mjs` (`9/9`): Tải `state_patch` tối đa **`3.467 bytes`** (`< 4.096 B`), tốc độ **`0,0155 ms/hành động`**, test an toàn `40/40` thẻ Cơ Hội/Khí Vận, WS multiplayer + Bot AI + Reconnect ổn định.
- Kiểm toán tài nguyên 3D (`node scripts/audit_glb.mjs`): **`12 / 12 PASS`** — `board_tabletop_56.glb` đạt **`16.816 / 36.000 tris`**, **`634.3 / 1.800 KB`**, đủ `15 MAT_*` và node cấu trúc.

### 6.2. Mô phỏng Kinh tế 10.000 Ván (`node scripts/simulate_economy.mjs` — `v4.1.1`)
- Kiểm định toàn vẹn đồ thị & bộ thẻ: **PASS** (`56 Nodes · 34 Tỉnh · 4 Điểm Cực · 4 Sân bay · 14 Ô góc & chức năng · 11 Cụm màu · 7 thẻ đặc biệt + 40 Cơ Hội/Khí Vận`).
- Kết quả 10.000 ván Monte Carlo (**vốn `1.500k` đều · không thẻ bù · quay số chọn người đi đầu**):
  - Chu kỳ trung bình 1 vòng: **`55,04 bước`** (Ngưỡng `44,0 – 58,0` → **PASS**)
  - Thời lượng trung bình 1 ván: **`23,86 vòng/ván`** (Ngưỡng `12,0 – 24,5` → **PASS**)
  - Mật độ tỉnh mở trên sa bàn (`S0+`): **`29,96 / 34 tỉnh`** (Ngưỡng `>= 22,0` → **PASS**)
  - Trung bình địa danh đã xây (`S1+`): **`11,03 tỉnh`** · Trung bình Kỳ quan (`Stage 3`): **`0,07 kỳ quan`**
  - Cân bằng 4 người chơi (khi quay lượt đầu): chênh lệch **`1,24%`** (Ngưỡng `<= 6,0%` → **PASS**)
    - Người chơi `#1`: **`24,99%`** · `#2`: **`25,56%`** · `#3`: **`24,32%`** · `#4`: **`25,13%`**
    - *(Tham chiếu theo thứ tự ghế sau khi quay số `#1 → #4`: `29,75% / 25,24% / 24,23% / 20,78%`)*
  - Phân bố điều kiện thắng: `max_rounds_score: 9752`, `2_full_clusters: 130`, `4_extreme_points: 118`.

### 6.3. Tổng Kết Tinh Chỉnh `v4.1.1` & Chặng M2
1. **Công bằng lượt đầu chuẩn Monopoly thực tế (`v4.1.1`):** Mọi người chơi khởi điểm **`1.500k`** và **`0` thẻ**; khi `startGame()`, mỗi người quay Trống Đồng (`openingRolls`) để định thứ tự đi đầu giúp chênh lệch thực nghiệm chỉ còn **`1,24%`**.
2. **Bàn cờ Tabletop 56 ô (`Chặng M2`):** Hoàn thiện `board_tabletop_56.glb` với mặt bàn gỗ sồi `128×128`, 4 Playmat trải UV, 4 góc vuông + Nhà Tù Côn Đảo song sắt 3D, 52 ô 3 dải (`28%` hốc lồng kính · `38%` làn đi · `34%` nhãn xoay ra ngoài theo `textRotY`), Chip Chủ Sở Hữu ngoài mép và đã kiểm chứng qua 6 góc camera trên trình duyệt. Báo cáo chi tiết: [`docs/bao-cao/2026-12-15-chang-m2-ban-co-56-o-tabletop-3-dai-va-nha-tu-con-dao.md`](bao-cao/2026-12-15-chang-m2-ban-co-56-o-tabletop-3-dai-va-nha-tu-con-dao.md).
