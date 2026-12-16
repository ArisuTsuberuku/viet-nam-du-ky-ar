# Đặc Tả Gameplay — Sa Bàn Đa Nhánh Chữ S (Phương Án 1)

> **Tài liệu nguồn sự thật (Single Source of Truth) về Luật chơi & Cấu trúc dữ liệu.**
> Mọi Agent lập trình `GameEngine`, `SocketServer` và `Client 3D` bắt buộc bám sát đặc tả này. Không tự ý thêm luật ngầm ngoài tài liệu; nếu phát hiện điểm cần điều chỉnh khi mô phỏng cân bằng, ghi vào mục đề xuất trong báo cáo giai đoạn để thầy duyệt.

---

## 1. Cấu trúc Đồ thị Sa Bàn Đa Nhánh (`data/board_graph.json`)

Thay cho mảng tuyến tính 56 ô (`position = (pos + dice) % 56`), bàn cờ là một **Đồ thị Có hướng Không có ngõ cụt (Directed Cyclic Multi-Branch Graph)** gồm chính xác **54 Node**:
- **34 Ô Tỉnh/Thành phố mới (`province`)** (chia thành **11 cụm màu**, mỗi cụm 2–4 tỉnh).
- **4 Ô Điểm Cực Tổ Quốc tách riêng (`extreme_point`)**: `cuc_bac` (Lũng Cú), `cuc_tay` (A Pa Chải), `cuc_dong` (Mũi Đôi), `cuc_nam` (Đất Mũi).
- **4 Ô Sân bay (`airport`)**: Nội Bài, Đà Nẵng, Cam Ranh, Tân Sơn Nhất (cho phép kích hoạt tuyến bay tắt xuôi chiều liên miền).
- **12 Ô Chức năng & Điểm dừng An toàn (22.2% sa bàn — đóng vai trò "điểm thở" khi nhiều ô đã bị mua):**
  - `go_khoi_hanh` (`go` × 1): Khởi Hành — Hello Việt Nam & Ngã rẽ #1.
  - **3 Ô Cơ Hội (`chance`)**: `co_hoi_bac` (1A), `co_hoi_trung` (2A), `co_hoi_nam` (3B) — 0 phí, rút bộ thẻ `chance`.
  - **3 Ô Khí Vận (`chest`)**: `khi_van_bac` (1B), `khi_van_trung` (2B), `khi_van_nam` (3B) — 0 phí, rút bộ thẻ `chest`.
  - **2 Ô Chợ Đặc Sản (`item_shop`)**: `cho_dac_san_bac` (1A), `cho_dac_san_nam` (3A) — 0 phí, tặng 1 Thẻ Hành Trình `PRE_ROLL` (hoặc `+200 VNĐ` nếu đầy tay 3 thẻ).
  - **2 Ô Trạm Dừng Chân & Quỹ Lễ Hội (`parking`)**: `tram_dung_chan_tay_nguyen` (2B), `tram_dung_chan_cuu_long` (3B) — 0 phí, nhận tiếp tế `+200 VNĐ` + hưởng **`50%` Quỹ Lễ Hội Trung Tâm (`festivalPot`)**.
  - **1 Ô Thuế Hạ Tầng (`tax`)**: `thue_tai_san` (3A) — đóng `5%` tiền mặt (tối đa `350 VNĐ`) chảy thẳng vào Quỹ Lễ Hội Trung Tâm.

> **Lưu ý về bản gốc (`data/board.json` & `data/cards.json`):** Thiết kế, giá tiền và thẻ bài trong bản 56 ô cũ là tài liệu gốc tham chiếu. Mọi điều chỉnh giá tiền, bộ thẻ và phân cụm màu cho phù hợp Sa bàn 54 Node đều được ghi rõ ở mục *Đề xuất thay đổi* trong báo cáo gửi thầy duyệt.

### 1.1. Sơ đồ Luồng Di chuyển Vĩ mô (3 Ngã Rẽ Chính — 6 Nhánh, tối đa 3–4 ô thu tiền liên tiếp)
1. **Ngã rẽ #1 (`go_khoi_hanh` — Khởi Hành / Hello Việt Nam)** tách thành 2 nhánh Bắc Bộ hội tụ tại `ninh_binh`:
   - **Nhánh 1A — Tây Bắc & Việt Bắc (10 node trung gian = 11 bước, `Y = +0.9m → +2.6m`):** `go_khoi_hanh` → `phu_tho` → `son_la` → `cho_dac_san_bac` *(an toàn)* → `dien_bien` → `cuc_tay` → `lai_chau` → `co_hoi_bac` *(an toàn)* → `lao_cai` → `tuyen_quang` → `cuc_bac` → `ninh_binh`.
   - **Nhánh 1B — Đông Bắc & Đồng Bằng Sông Hồng (10 node trung gian = 11 bước, `Y = +0.15m → +1.8m`):** `go_khoi_hanh` → `ha_noi` → `sb_noi_bai` → `bac_ninh` → `thai_nguyen` → `cao_bang` → `khi_van_bac` *(an toàn)* → `lang_son` → `quang_ninh` → `hai_phong` → `hung_yen` → `ninh_binh`.
2. **Ngã rẽ #2 (`ninh_binh` — Cửa ngõ Bắc Trung Bộ)** tách thành 2 tuyến dọc song song hội tụ tại `tp_hcm`:
   - **Nhánh 2A — Tuyến Duyên Hải Biển Đảo (10 node trung gian = 11 bước, `Y = +0.25m → +0.35m`):** `ninh_binh` → `thanh_hoa` → `nghe_an` → `hue` → `co_hoi_trung` *(an toàn)* → `sb_da_nang` → `da_nang` → `quang_ngai` → `khanh_hoa` → `cuc_dong` → `sb_cam_ranh` → `tp_hcm`.
   - **Nhánh 2B — Tuyến Trường Sơn & Tây Nguyên (7 node trung gian = 8 bước, `Y = +0.7m → +2.0m`):** `ninh_binh` → `ha_tinh` → `quang_tri` → `khi_van_trung` *(an toàn)* → `gia_lai` → `dak_lak` → `lam_dong` → `tram_dung_chan_tay_nguyen` *(an toàn)* → `tp_hcm`.
3. **Ngã rẽ #3 (`tp_hcm` — Hub Nam Bộ)** tách thành 2 nhánh khép vòng về `go_khoi_hanh`:
   - **Nhánh 3A — Vành đai Công nghiệp & Bay Nhanh (5 node trung gian = 6 bước):** `tp_hcm` → `dong_nai` → `tay_ninh` → `cho_dac_san_nam` *(an toàn)* → `thue_tai_san` → `sb_tan_son_nhat` → `go_khoi_hanh`.
   - **Nhánh 3B — Châu Thổ Cửu Long & Đất Mũi (9 node trung gian = 10 bước, `Y = +0.1m → +0.25m`):** `tp_hcm` → `dong_thap` → `vinh_long` → `co_hoi_nam` *(an toàn)* → `can_tho` → `an_giang` → `tram_dung_chan_cuu_long` *(an toàn)* → `ca_mau` → `cuc_nam` → `khi_van_nam` *(an toàn)* → `go_khoi_hanh`.
4. **Liên Kết Nhanh & Chu Kỳ Vòng:**
   - Khi đi qua hoặc dừng tại `go_khoi_hanh`, nhận lương vòng cờ `+1.150 VNĐ` và mở quyền **Đầu tư từ xa**.
   - Các Sân bay (`sb_noi_bai`, `sb_da_nang`, `sb_cam_ranh`, `sb_tan_son_nhat`) cho phép mua vé bay xuôi chiều liên miền (`220 VNĐ`, hoặc miễn phí bằng thẻ). Chu kỳ trung bình thực tế đạt **`~27.5` bước/vòng** (`19.08` vòng/ván).

### 1.2. Chuẩn Schema JSON của một Node (`BoardNode`)
Không hardcode bất kỳ thông tin nào vào code JS/TS; toàn bộ parse từ `data/board_graph.json`:

```json
{
  "id": "lao_cai",
  "name": "Lào Cai",
  "type": "province",
  "cluster": "tay_bac",
  "clusterName": "Vòng Cung Tây Bắc",
  "region": "bac",
  "trait": "highland_pass",
  "coords": { "x": -12.0, "y": 2.4, "z": -12.2, "rotationY": 0.4 },
  "nextNodes": ["tuyen_quang"],
  "price": 500,
  "legacyPrice": 660,
  "baseToll": 110,
  "stages": [
    {
      "stage": 1,
      "title": "Sa Pa Mờ Sương",
      "upgradeCost": 0,
      "toll": 180,
      "modelKey": "lao_cai_s1"
    },
    {
      "stage": 2,
      "title": "Ruộng Bậc Thang Mù Cang Chải & Cáp Treo",
      "upgradeCost": 320,
      "toll": 460,
      "modelKey": "lao_cai_s2"
    },
    {
      "stage": 3,
      "title": "Đỉnh Thiêng Fansipan",
      "upgradeCost": 460,
      "toll": 1020,
      "modelKey": "lao_cai_s3",
      "isLockedWonder": true,
      "heritagePoints": 1
    }
  ]
}
```

---

## 2. Cơ chế "Pop-up Cơ Khí 3 Cấp" (Giải quyết triệt để lỗi chôn mô hình 3D)

| Cấp độ | Tên gọi | Khi nào kích hoạt? | Biểu diễn 3D trên bàn cờ | Quyền lợi Gameplay |
|---|---|---|---|---|
| **Stage 0** | Địa hình Nguyên sơ | Mặc định đầu ván | Đế gỗ/đá chạm khắc + địa hình nền mini (ruộng bậc thang, vịnh nước, đầm sen) | Đang chờ khai phá |
| **Stage 1** | **Mở Khoá Danh Thắng** | **Ngay khoảnh khắc người chơi Mua tỉnh** (không tốn thêm phí nâng cấp!) | Bánh răng dưới đế xoay, đẩy mô hình 3D Danh thắng chính trồi lên + vòng LED sáng màu chủ đất | Thu phí tham quan Cấp 1 (`stages[0].toll`) |
| **Stage 2** | **Khu Du Lịch Sống** | Dẫm lại ô đất, HOẶC đầu tư từ xa khi đi qua Hub / gom đủ 2 tỉnh cùng nhóm | Mở rộng mô hình phụ + hoạt ảnh sống động (thuyền, cáp treo, tàu lửa, đèn phố) | Thu phí Cấp 2 + Mở khóa hiệu ứng cộng hưởng vùng |
| **Stage 3** | **Kỳ Quan Quốc Gia** | Nâng cấp từ Stage 2 | Toàn bộ danh thắng phát sáng hào quang lễ hội / LED ban đêm + Cờ biểu tượng | **Khoá Độc Quyền** (miễn nhiễm mua đứt/thâu tóm) + **+1 Điểm Di Sản** |

> **Luật Mua Đứt Chiến Thuật (Hostile Takeover):** Ở Stage 1 và Stage 2, đối thủ dẫm vào tỉnh của bạn (sau khi trả đủ phí tham quan) có thể bỏ ra **`1.8 × Tổng vốn đã đầu tư`** để mua lại quyền khai thác tỉnh đó và đẩy nhanh nhịp tranh chấp. Riêng khi đã lên **Stage 3 (Kỳ Quan Quốc Gia)**, tỉnh đó bất khả xâm phạm! Điều này tạo động lực cực lớn để người chơi đua nhau đẩy mô hình lên Stage 3 sớm nhất có thể.

---

## 3. Sáu Hệ Nội Tại Vùng Miền (Regional Traits)

1. **`coastal_heritage` (Biển & Di sản — Quảng Ninh, Đà Nẵng, Khánh Hòa, Phú Quốc...)**:
   - Chịu tác động trực tiếp của **Thời tiết Bàn cờ sống**: *Nắng Đẹp* $\rightarrow$ phí tham quan $\times 1.4$; *Mưa Bão* $\rightarrow$ phí tham quan $\times 0.7$ trong 1 vòng.
2. **`highland_pass` (Cao nguyên & Đỉnh đèo — Tuyên Quang, Lào Cai, Cao Bằng, Lâm Đồng, Đắk Lắk...)**:
   - Ngay khi mua hoặc mỗi lần nâng cấp thành công, chủ sở hữu rút miễn phí **1 Thẻ Đặc Sản / Hành Trình** vào tay (tối đa giữ 3 thẻ).
3. **`metro_hub` (Đô thị Đầu tàu — Hà Nội, TP.HCM, Hải Phòng, Cần Thơ)**:
   - Nằm ở giao lộ chính: bất kỳ đối thủ nào **đi ngang qua** (không cần dừng lại) đều nộp **100 VNĐ Phí Giao Thương** cho chủ sở hữu (hoặc cho Quỹ Lễ Hội nếu Hub là ô công cộng; cấu hình bật/tắt trong `board_graph.json`). Khi chủ sở hữu đi qua Hub, được quyền **Nâng cấp từ xa 1 tỉnh bất kỳ**.
4. **`industrial_border` (Công nghiệp & Cửa khẩu — Bắc Ninh, Lạng Sơn, Đồng Nai, Bình Dương...)**:
   - Sinh **Lợi tức Xuất khẩu thụ động (+180 đến +300 VNĐ/tỉnh)** cộng thẳng vào tài khoản mỗi khi chủ đất hoàn thành 1 vòng cờ qua Khởi hành.
5. **`mekong_orchard` (Miệt vườn Sông nước — Đồng Tháp, Bến Tre, An Giang, Cà Mau...)**:
   - Chi phí nâng cấp lên Stage 2–3 rẻ hơn `20%`, và mỗi tỉnh cùng hệ đang sở hữu cộng thêm `+25%` phí tham quan cho toàn chuỗi Miệt vườn; miễn nhiễm hiệu ứng bất lợi thời tiết.
6. **`extreme_point` (4 Điểm Cực Tổ Quốc — Lũng Cú, A Pa Chải, Mũi Đôi, Đất Mũi)**:
   - Tương ứng 1, 2, 3, 4 Điểm Cực sở hữu: thu phí cố định tăng bậc thang (**250 / 600 / 1.200 VNĐ**), và nếu cắm cờ đủ **4 Điểm Cực** $\rightarrow$ **Thắng Tuyệt Đối "Chinh Phục Chữ S"** ngay lập tức!

---

## 4. Máy Trạng Thái Lượt Chơi (Deterministic Turn State Machine)

Mọi giao tiếp Client ↔ Server tuân theo máy trạng thái hữu hạn 6 pha:

```mermaid
stateDiagram-v2
    [*] --> PRE_ROLL: Bắt đầu lượt (Kểm tra Thời tiết / Hiệu ứng đầu lượt)
    PRE_ROLL --> ROLLING: Dùng 0 hoặc 1 Thẻ Hành Trình -> Bấm Quay Vòng Bi / Xúc Xắc
    ROLLING --> STEPPING: Server trả kết quả bước đi
    STEPPING --> JUNCTION_CHOICE: Gặp Ngã rẽ (còn bước dư > 0)
    JUNCTION_CHOICE --> STEPPING: Người chơi chạm chọn nhánh (Timeout 12s tự chọn nhánh an toàn)
    STEPPING --> LAND_RESOLVE: Hết bước đi
    LAND_RESOLVE --> REMOTE_UPGRADE: Xử lý Mua / Thu phí / Mua đứt / Rút thẻ xong (Nếu vừa qua Hub hoặc đủ bộ vùng)
    LAND_RESOLVE --> TURN_END: Không có quyền nâng cấp thêm
    REMOTE_UPGRADE --> TURN_END: Chọn nâng cấp 1 tỉnh hoặc Bỏ qua
    TURN_END --> [*]: Kiểm tra 3 Điều kiện Thắng -> Chuyển lượt
```

### Bộ Thẻ Hành Trình Dùng Trước Khi Quay (`PRE_ROLL`, giữ tối đa 3 thẻ)
- **Vé Xe Limousine**: Chủ động chọn số bước đi chính xác từ `1`, `2` hoặc `3` (săn đúng ô đất hiểm).
- **Tàu Cao Tốc Bắc – Nam**: Cộng thêm `+4` bước vào kết quả vòng quay lượt này.
- **Đặc Sản Quà Biếu**: Giảm `50%` phí tham quan phải trả nếu lượt này dẫm vào đất đối thủ.
- **Biển Chỉ Đường Mới**: Cho phép đi ngược sang nhánh bên kia hoặc bay thẳng tới Sân bay gần nhất.
- **Khai Trương Lễ Hội**: Tăng gấp đôi (`x2`) phí tham quan của 1 tỉnh bạn đang sở hữu trong suốt 1 vòng tới.

---

## 5. Ba Điều Kiện Chiến Thắng Nhanh (Nhịp độ 15–25 Phút)

Ván đấu kết thúc ngay khi một người chơi chạm 1 trong 4 ngưỡng sau:
1. **Đại Sứ Kỳ Quan Việt Nam**: Sở hữu **5 Kỳ Quan Quốc Gia (Stage 3)**, trong đó có ít nhất **1 Kỳ Quan ở mỗi miền Bắc – Trung – Nam**.
2. **Chinh Phục Chữ S**: Sở hữu trọn vẹn **4 Điểm Cực Tổ Quốc** HOẶC độc quyền hoàn toàn **2 Nhóm Vùng Miền** (tất cả các tỉnh trong 2 nhóm đều từ Stage 1 trở lên).
3. **Tổng Kết Mùa Lễ Hội (Giới hạn 20 Vòng chuẩn Pummel Party)**: Hết vòng 20 (hoặc 15 ở chế độ Ván Nhanh Mobile), xếp hạng theo công thức:
   $$\text{Điểm Chung Cuộc} = \text{Tiền mặt} + \text{Giá trị Bất động sản} + (\text{Số Điểm Di Sản} \times 1500)$$
4. **Đối thủ Phá sản**: Chỉ còn 1 người chơi duy nhất trụ lại trên bàn cờ.
