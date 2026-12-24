# Báo cáo 24/12/2026 — Bản 4.13.0: tiền thay đổi theo lễ hội và thời tiết từng vùng

**Người làm:** Claude · **Yêu cầu của Thầy (16:12 ngày 24/12):** thay đổi tiền, tiền thưởng cho phù hợp với lễ hội trong năm và thời tiết của khu vực; tự nghiên cứu và làm.

## Đề xuất thay đổi so với bản gốc (Claude chọn con số, chờ Thầy xác nhận)

Tính theo tháng của ván chơi (mỗi vòng là một tháng), không lấy thời tiết thật từ mạng. Thay cho luật bốn mùa cũ (biển +30% / −25%, cao nguyên +20–25%).

| Khi nào | Tiền tham quan của tỉnh |
|---|---|
| Tỉnh đang mở hội | +50%, ai dừng chân được tặng 30 Xu |
| Nắng đẹp | +10% |
| Nắng gắt | −10%, riêng tỉnh Biển & Di sản +30% |
| Sương mù, săn mây | +25% với tỉnh Cao nguyên & Đỉnh đèo |
| Rét, mưa rào, mưa dông | −10% |
| Mưa lớn | −20% |
| Vùng có bão đổ bộ | −40% |

- Miệt vườn không giảm vì mưa, dông, bão.
- Qua Khởi Hành: tháng 1 và 2 thêm 50 Xu mừng Tết, tháng 9 thêm 30 Xu Trung thu.
- Bốn thẻ rút đúng mùa được thêm tiền: vải nhãn (tháng 6–8) 50, pháo hoa Đà Nẵng (tháng 6–7) 50, cà phê (tháng 11–1) 40, mừng tuổi (tháng 1–2) 20 mỗi người.
- Hai thẻ thời tiết nay có tác dụng thật: thẻ nắng làm tan bão, thẻ áp thấp đưa bão vào đất liền trong tháng đó.
- Học mà chơi dùng quà nhỏ hơn: dừng nơi mở hội 10, Tết 15, Trung thu 10.
- Điểm Cực và sân bay không đổi.

## Lễ hội, khí hậu

- Đủ 34 tỉnh, mỗi tỉnh ít nhất một lễ hội; thêm 12 lễ hội có nguồn. Nguồn từng mục nằm trong `scripts/weather/build_weather_calendar.py`.
- Sửa hai lễ hội ghi sai tháng ở lịch cũ: Chử Đồng Tử (10 đến 12 tháng 2 âm lịch) và Nghinh Ông Sông Đốc (14 đến 16 tháng 2 âm lịch).
- Tháng dương của lễ hội âm lịch là gần đúng. Cần giáo viên Sử – Địa xem lại.

## Người chơi thấy gì

- Bảng lịch: mức cộng trừ của từng vùng, luật của nơi mở hội.
- Thẻ đất: dòng "Tháng 2: tiền tham quan +50%" kèm lí do. Phiếu trả tiền ghi từng phần tăng giảm.
- Đầu mỗi tháng có một tin báo.

## Kiểm tra

- Máy tự chơi, luật cũ so với luật mới: ván thường 1.500 ván mỗi bên, tổng tiền tham quan một ván 1.575 so với 1.568 Xu; Học mà chơi 600 ván mỗi bên, 996 so với 957 Xu.
- Trình duyệt giả lập, đồng hồ chạy nhanh: ván thường tới vòng 11 (có rút thẻ), Học mà chơi trên khung điện thoại 390x844 tới vòng 7, không lỗi. Lần thử đầu đứng ở vòng 1 là do máy thử vẽ 3D quá chậm, không phải lỗi trò chơi.
- Dịch vụ phòng online, hai người chơi qua API: 5 ván, mỗi ván 14 vòng, tiền hai bên luôn khớp.
- Chưa thử điện thoại thật và chưa thử AR với luật mới.
- Thẻ giấy đã in trước bản này không có dòng "đúng mùa".

Sửa con số: `CALENDAR_RULES` trong `scripts/build_year_calendar.mjs`, rồi `npm run build:calendar`.
