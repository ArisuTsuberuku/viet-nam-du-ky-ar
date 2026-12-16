# Báo Cáo GĐ-1: Thiết Kế Đồ Thị 48 Node & Cân Bằng Kinh Tế 10.000 Ván (14/12/2026)

> **Người thực hiện:** Antigravity Orchestrator (Gemini 4 Neon High)
> **Trạng thái GĐ-1:** 🟢 **Hoàn tất kỹ thuật — Đạt 4/4 chỉ tiêu Gate-1 (Mời Agent Reviewer/Phản biện kiểm tra chéo & Chờ thầy duyệt mở GĐ-2)**
> **Lệnh tái lập toàn bộ kết quả:**
> ```powershell
> node scripts/generate_board_graph.mjs; node scripts/simulate_economy.mjs
> ```

---

## 1. Cấu Trúc Đồ Thị Sa Bàn Đa Nhánh Chữ S (`data/board_graph.json`)

Bàn cờ được chuyển từ mảng tuyến tính 56 ô sang **Đồ thị Có hướng Đa nhánh 48 Node**, chia theo **3 Ngã rẽ chính (`go_khoi_hanh`, `ninh_binh`, `tp_hcm`)** và **6 nhánh địa hình 3D**, phủ trọn **34 tỉnh thành mới**:

| Thành phần Node | Số lượng | Chi tiết thiết kế |
|---|---|---|
| **Tỉnh/Thành phố (`province`)** | **34** | 15 tỉnh Bắc Bộ + 11 tỉnh Trung Bộ & Tây Nguyên + 8 tỉnh Nam Bộ, gom thành **11 cụm màu (2–4 tỉnh/cụm)**. Mỗi tỉnh có **3 cấp Pop-up** (`Stage 1..3`). |
| **Điểm Cực Tổ Quốc (`extreme_point`)** | **4** | **Tách riêng 4 ô độc lập**: `cuc_tay` (A Pa Chải), `cuc_bac` (Lũng Cú), `cuc_dong` (Mũi Đôi), `cuc_nam` (Đất Mũi). |
| **Sân Bay Quốc Tế (`airport`)** | **4** | Nội Bài (`sb_noi_bai`), Đà Nẵng (`sb_da_nang`), Cam Ranh (`sb_cam_ranh`), Tân Sơn Nhất (`sb_tan_son_nhat`) — hỗ trợ tuyến bay tắt xuôi chiều. |
| **Ô Chức năng & Lễ hội** | **6** | `go_khoi_hanh` (`go`), 3 ô Sự kiện Lễ hội Bắc/Trung/Nam (`event`), `tram_dung_chan` (`parking`), `thue_tai_san` (`tax`). |
| **Tổng cộng** | **48** | Đạt `100%` liên thông mạnh: từ Khởi Hành đi tới đủ `48/48` node và mọi node đều quay về Khởi Hành không ngõ cụt. |

---

## 2. Kết Quả Kiểm Định Đồ Thị & Mô Phỏng Monte Carlo 10.000 Ván

> Tham số: `seed = 20261214`, `10.000` ván đấu 4 Bot mang ma trận chọn nhánh đối xứng `2×2×2` (xoay vòng người đi trước qua từng ván để khử thiên vị lượt đầu).

### 2.1. Bảng Đối Chiếu 4 Chỉ Tiêu Gate-1

| Chỉ tiêu Gate-1 | Ngưỡng yêu cầu | Kết quả đo thực tế | Đánh giá |
|---|---|---|---|
| **1. Chu kỳ hoàn thành 1 vòng** | `22.0 – 26.5` bước | **`24.85` bước** *(giảm 2,25× so với 56 ô cũ)* | ✅ **PASS** |
| **2. Thời lượng trung bình 1 ván** | `13.5 – 20.5` vòng | **`18.27` vòng/ván** *(~15–22 phút)* | ✅ **PASS** |
| **3. Mật độ mô hình 3D bật cuối ván** | `>= 12.0` tỉnh `Stage 1+` & `>= 80%` ván đạt `>= 5` Kỳ Quan `Stage 3` | **`26.40` tỉnh `Stage 1+`** · TB **`13.35`** Kỳ Quan · **`99.43%`** ván có `>= 5` Kỳ Quan S3 | ✅ **PASS** |
| **4. Cân bằng chiến thuật nhánh** | Max win `<= 55%` & chênh lệch max–min `<= 12%` | Max **`29.45%`**, Min **`19.12%`**, lệch **`10.33%`** | ✅ **PASS** |

### 2.2. Chi Tiết Tỉ Lệ Thắng & Điều Kiện Kết Thúc Ván
- **Tỉ lệ thắng theo 4 hồ sơ Bot chọn nhánh:**
  - `Bot-0` (*Tây Bắc + Trường Sơn + Công Nghiệp*, `1A-2B-3A`): **`19.12%`**
  - `Bot-1` (*Đông Bắc + Duyên Hải + Cửu Long*, `1B-2A-3B`): **`29.32%`**
  - `Bot-2` (*Tây Bắc + Duyên Hải + Công Nghiệp*, `1A-2A-3A`): **`22.11%`**
  - `Bot-3` (*Đông Bắc + Trường Sơn + Cửu Long*, `1B-2B-3B`): **`29.45%`**
- **Phân bố điều kiện thắng (trên 10.000 ván):**
  - *Đại Sứ Kỳ Quan* (`>= 5` Stage 3 đủ 3 miền): **`5.632`** ván (`56.32%`)
  - *Tổng Kết Điểm Mùa Lễ Hội* (Hết 20 vòng): **`3.714`** ván (`37.14%`)
  - *Độc Quyền >= 2 Cụm Màu*: **`623`** ván (`6.23%`)
  - *Chinh Phục 4 Điểm Cực*: **`31`** ván (`0.31%`)

### 2.3. Quá Trình Tinh Chỉnh Số Liệu (3 Lần Chạy)
1. **Lần chạy 1 (`99.35%` Kỳ Quan, nhưng FAIL chu kỳ `29.09` bước & lệch nhánh `13.94%`):** Phát hiện Sân bay cho phép bay ngược chiều làm kéo dài vòng đi, đồng thời 2 Bot vô tình cạnh tranh chung nhánh `1A` trong khi Bot-3 có thuật toán nhìn trước cao hơn.
2. **Lần chạy 2 (`27.50` bước — FAIL chu kỳ):** Khóa Sân bay bay xuôi chiều vòng cờ và chuẩn hóa thí nghiệm đối xứng `2×2×2`, tỉ lệ cân bằng đã đạt (`11.20%`) nhưng công thức cũ lấy `stepsMoved / laps` bị cộng dồn số bước dư của vòng cuối chưa hoàn thành.
3. **Lần chạy 3 (PASS 4/4 Gate-1):** Sửa phép đo chu kỳ chuẩn theo `completedLapStepsSum / laps` (`24.85` bước), cân chỉnh `hubTransitFee = 60`, `industrialExportBonusPerProvince = 130`, `taxRatePercent = 0.05 (cap 350)`, và thêm `extremePointPassGoBonus = 180` + `highlandOverflowBonus = 200` khi đầy tay thẻ.

---

## 3. Đề Xuất Thay Đổi So Với Bản Gốc (`data/board.json` & `data/cards.json`) — Trình Thầy Duyệt

Toàn bộ dữ liệu gốc được đối chiếu chặt chẽ để không mất bản sắc văn hóa, đồng thời đề xuất **5 điều chỉnh cốt lõi** giúp gameplay 48 Node cân bằng và hấp dẫn:

1. **Tái cấu trúc Bố cục 56 Ô Vuông → Sa bàn 48 Node Đa Nhánh:**
   - Gộp 8 ô Cơ hội/Khí vận, 2 ô Thuế và 2 ô Tù thành 3 ô Lễ Hội 3 miền, 1 Trạm Dừng Chân & Thăm Nuôi, 1 ô Thuế Tài Sản và 1 Hub Khởi Hành. Giữ nguyên **34 tỉnh**, **4 Điểm Cực tách riêng**, và **4 Sân bay**.
2. **Tái cân bằng Mặt Bằng Giá 34 Tỉnh (`360 – 720 VNĐ`) & Kinh tế Vòng cờ:**
   - Bản gốc `board.json` có độ chênh giá bất hợp lý giữa các tỉnh (ví dụ **Hà Nội** chỉ `170`, **TP.HCM** `340`, **Hưng Yên** `130`, trong khi **Lâm Đồng** `1.210`, **Gia Lai** `1.080`).
   - Đề xuất đưa toàn bộ 34 tỉnh về dải giá chiến thuật **`360 – 720 VNĐ`** đúng tầm vóc (Hà Nội `680`, TP.HCM `720`, Đà Nẵng `640`, Quảng Ninh & Lâm Đồng `620`, v.v.) kết hợp vốn ban đầu `4.200 VNĐ` và lương qua Khởi Hành `1.100 VNĐ`. Trường `legacyPrice` vẫn được lưu song song trong `data/board_graph.json` để thầy đối chiếu trực tiếp.
3. **Tinh chỉnh 3 Điểm Dữ liệu Địa danh Bị Trùng / Nhầm lẫn từ Bản Gốc:**
   - **Gia Lai:** Bản gốc có địa danh `"Thôn Vĩ Dạ"` (vốn ở Huế) → Đề xuất sửa thành **`Biển Hồ T’Nưng`**.
   - **Quảng Ninh:** Bản gốc có `"Bảo tàng Văn hóa các Dân tộc Việt Nam"` (trùng với Thái Nguyên) → Đề xuất sửa thành **`Bảo tàng Quảng Ninh & Tuần Châu`**.
   - **4 Tỉnh có Điểm Cực (`Tuyên Quang`, `Điện Biên`, `Khánh Hòa`, `Cà Mau`):** Vì 4 Điểm Cực đã tách thành 4 ô riêng (`cuc_bac`, `cuc_tay`, `cuc_dong`, `cuc_nam`), các cấp Pop-up của 4 tỉnh này được gán cho biểu tượng khác của tỉnh (ví dụ `Cao nguyên đá Đồng Văn`, `Chiến trường Điện Biên Phủ`, `Vịnh Biển Nha Trang`, `Vườn Quốc Gia U Minh Hạ`) để không bị trùng mô hình 3D trên bàn cờ.
4. **Nâng cấp Bộ Thẻ `cards.json` (144 lá) → `data/journey_cards.json`:**
   - Tách thành **6 Thẻ Hành Trình chủ động** dùng trước khi tung xúc xắc (`Vé Xe Limousine 1–3 bước`, `Tàu Thống Nhất +4`, `Đặc Sản Quà Biếu -50% phí`, `Vé Bay Miễn Phí`, `Khai Trương Lễ Hội`, `Kích Cầu Du Lịch -30%`) và **18 Thẻ Sự Kiện Lễ Hội** tinh lọc từ các tích Việt Nam hay nhất trong bản gốc, có thêm hiệu ứng tương tác đồ thị và thời tiết.
5. **Điểm Theo Dõi Để Tối Ưu Tiếp (Mời Reviewer & Phản Biện Kiểm Tra):**
   - Trong thí nghiệm cân bằng, nhánh `1B + 3B` (`~29.4%`) đang nhỉnh hơn nhánh `1A + 3A` (`~20.6%`) khoảng `~9%` (dù vẫn đạt chuẩn Gate `< 12%`) do nhánh Cửu Long (`3B`) có 5 tỉnh dễ gom cụm `phu_quoc_dat_mui` 2 tỉnh, còn nhánh Công nghiệp (`3A`) chỉ có 2 tỉnh và ô Thuế. Nếu thầy hoặc Agent Phản biện muốn kéo lệch xuống `< 5%`, có thể cân nhắc tăng nhẹ thưởng đi qua Hub/Khởi Hành hoặc cho `dong_nai + tay_ninh` thành cụm 2 tỉnh ở GĐ-2.

---

## 4. Lời Mời Kiểm Định Độc Lập (Cho Agent Reviewer / Tester / Phản Biện)
Các Agent kiểm định vui lòng chạy lại `node scripts/simulate_economy.mjs`, kiểm tra chi tiết `data/board_graph.json` và `data/journey_cards.json`, rồi ghi nhận xét/lỗi phát hiện (nếu có) theo cú pháp mẫu tại `docs/review-va-phan-bien/00-HUONG-DAN-VA-CU-PHAP-MAU.md` vào sổ cái [`docs/review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md`](../review-va-phan-bien/BAO-CAO-TONG-HOP-DE-NEON-SUA.md) để **Antigravity Orchestrator (Gemini 4 Neon High)** xử lý trước khi mở GĐ-2.
