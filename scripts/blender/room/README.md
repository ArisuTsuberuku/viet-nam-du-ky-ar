# Căn phòng Đông Dương và đồ bày trên bàn

Mọi thứ dựng bằng mã, chạy bằng Python có `bpy` 5.1 hoặc Blender 5.1. Thư mục làm việc đặt ở biến `ROOM_WORK` (mặc định `art/tmp_tex/room_work`).

## Căn phòng (`public/models/room_dong_duong.glb`)

1. `canh.py <ngoai|ho_guom|ha_long|hoi_an|hue> <số mẫu>`: kết xuất phong cảnh từ chính khối địa danh của trò chơi.
2. `tranh_ve.py`: biến phong cảnh thành tranh sơn dầu, vẽ bản đồ treo tường, `ghep` gộp thành `tranh.webp` và `ngoai.webp`.
3. `do_vat.py`: vẽ men gốm, gáy sách, hoa văn trống, mặt đồng hồ, nón lá thành `do_vat.webp`.
4. `build_room.py` (dùng `kit.py`): dựng phòng, lưu `room.blend`. `prev.py` xem nhanh từng góc.
5. `bake_dinh.py ngay|dem`: nướng ánh sáng theo đỉnh cho đồ vật nhỏ. `bake.py ngay|dem 2048 150`: nướng ánh sáng tường, sàn, đồ gỗ (khoảng 7 phút mỗi lần).
6. `lm.py ngay dem`: khử nhiễu, ghi `phong_lm_*.webp`. `xuat.py`: ghi tệp `.glb`.

Ảnh dán theo quy ước glTF (gốc trên trái), nên `stage3d.js` nạp với `flipY: false`. Đặt sai là tranh và bản đồ lộn ngược.

## Đồ bày trên bàn (`public/models/do_ban.glb`)

`do_ban_tex.py` vẽ ảnh, `do_ban.py` dựng khối, `xuat_do_ban.py 96` nướng bóng khe, bóng đổ theo hướng đèn chính `(-42, 48, -26)` rồi ghi tệp. Phần chuyển động ở `public/app/tableProps3d.js`.

La bàn và kính lúp phải đặt ngoài vùng Hoàng Sa, Trường Sa của tờ bản đồ, không che hai quần đảo.

## Màu đỉnh

`COLOR_0` lưu căn bậc hai của màu (8 bit). Kênh alpha giữ chất liệu: 0 đến 0,5 là kim loại (độ nhám bằng 2a), 0,5 đến 1 là men, gỗ, giấy (độ nhám bằng 2a − 1).
