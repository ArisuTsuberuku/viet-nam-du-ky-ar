# Báo cáo 24/12/2026 — Soi 140 khối 3D, dựng lại sân bay và điểm cực

Theo yêu cầu của Thầy Linh: có trang test hiện đủ mô hình, vì một số khối bị lỗi (Thầy gửi ảnh sân bay Đà Nẵng máy bay rách). Không đổi luật chơi, máy chủ, đồ thị bàn cờ.

## Trang soi khối

`/kiem-tra/` bày đủ 140 khối đang dùng trong game: xoay, phóng to, xem khung lưới, xem ban đêm, xem bản nhẹ. Bấm "Lỗi" để đánh dấu, "Chép danh sách lỗi" để gửi lại. Nhận xét soi sẵn đặt ở `public/kiem-tra/nhan-xet.json` (hiện trống vì đã sửa hết).

## Khối đã sửa

| Khối | Lỗi | Cách sửa |
|---|---|---|
| 4 sân bay (`sb_*`) | Máy bay rách, thiếu cánh, cột chữ X lạ | Dựng lại từ đầu bằng `scripts/landmarks_v3/san_bay.py`: mỗi nơi một kiểu mái nhà ga, tên trên mái, tháp không lưu, ống lồng |
| `cuc_bac`, `cuc_tay`, `cuc_nam` | Khối thô, chi tiết hở | Dựng lại bằng `scripts/landmarks_v3/diem_cuc.py` |
| `lang_son_l2` | Khối đá và tượng rời, thô | Dựng lại bằng `khoi_17.py`, giữ tượng Nàng Tô Thị cũ (`art/statues/to_thi.glb`) |
| `ha_noi_l3` | Cầu Thê Húc không chạm bờ | Nối bờ, thêm Tháp Bút |
| `dong_thap_l2` | Mái sau bị thủng | Đảo lại chiều mặt mái |
| `son_la_l3` | Mặt nước đè lên đất | Mặt nước bám địa hình |
| `ninh_binh_l1` | Lối đi phía sau lệch | Sửa lối đi |
| `an_giang_l3`, `dong_nai_l3` | Mặt trùng nhau, nhấp nháy | Tách mặt |
| `lai_chau_l2` | Chân chống lơ lửng | Thêm mố neo bê tông |

Chụp lại 9 hình thẻ (4 sân bay, 3 điểm cực, Hà Nội, Lạng Sơn), 6 ảnh nhỏ ở bảng công trình và ảnh `tiles/` tương ứng.

## Kiểm tra

- `npm test`: 158/158. `node scripts/audit_glb.mjs`: mọi mục đạt (tối đa 12.000 tam giác, 450 KB mỗi khối).
- Đóng gói web: khoảng 51 MB, dưới hạn 55 MB.
- Mở bàn chơi thật trong trình duyệt: 4 sân bay, 3 điểm cực và Lạng Sơn nằm gọn trong tủ kính.

## Chưa kiểm

- Chưa xem trên điện thoại, máy tính bảng thật.
- Hình dáng nhà ga là cách điệu, chưa đối chiếu từng chi tiết với bản vẽ hay ảnh chụp.

## Lùi bản

Khối cũ có trong lịch sử git trước bản này: `git checkout c4a26e9 -- public/models public/assets data/landmark_models_manifest.json`.
