# Mặt 56 ô của bàn chơi

Hai tờ ảnh trong `public/assets/board/` thay cho cách vẽ từng ô bằng canvas lúc mở game. Ảnh minh hoạ của 34 ô tỉnh là nét khắc dựng từ chính khối 3D của dự án, không dùng ảnh ngoài.

Đổi tên tỉnh, giá đất hoặc màu cụm trong `data/board_graph.json` thì phải chạy lại (test `mat_o.test.mjs` sẽ báo):

```
python scripts/board_faces/chup_net.py --out <tam>/chup          # Blender/bpy, chỉ cần khi đổi khối hoặc góc chụp trong tranh.json
python scripts/board_faces/khac_net.py --anh <tam>/chup --out <tam>/net
node   scripts/board_faces/ve_mat_o.mjs --net <tam>/net --out <tam>/mat
python scripts/board_faces/dong_goi.py --anh <tam>/mat
```

- `tranh.json`: mỗi tỉnh dùng khối nào, góc nhìn nào. Không chọn tượng Bác, tượng Phật, tượng đài hay quốc kì vì quân cờ sẽ đứng lên hình.
- `hoa_van.mjs`: hoạ tiết của 11 cụm và các ô chức năng.
- `dong_goi.py` ghi cả `public/app/boardFacesLayout.js`; không sửa tay tệp đó.
- Bản `_nhe` dành cho điện thoại, bản `_vang` là mặt nạ chỗ thếp vàng.
