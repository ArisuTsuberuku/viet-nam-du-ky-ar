# Hình thẻ chơi

56 thẻ 960 × 540 trong `public/assets/cards/` và 102 hình nhỏ trong `public/assets/landmark_thumbs/` sinh hoàn toàn từ khối 3D của dự án và số liệu trong `data/board_graph.json`.

```
python scripts/cards/chup_khoi.py --tat-ca --out art/tmp_tex/the   # chụp khối bằng Cycles, khoảng 30 phút trên máy 4 nhân
python scripts/cards/ghep_the.py --anh art/tmp_tex/the              # ghép chữ, số tiền, tranh
python scripts/cards/ghep_the.py --anh art/tmp_tex/the --chi ha_noi,hue
```

- Cần `bpy` (Blender 5.1) để chụp; bước ghép chỉ cần `Pillow`, `numpy`.
- Chỉ đổi số tiền hoặc tên thì chạy lại bước ghép. Đổi khối thì chụp lại khối đó.
- Đổi luật thu tiền trong `src/engine/` thì sửa câu chữ tương ứng trong `ghep_the.py` (hàm `tinh`, bảng `ND`, `KH`).
- Sau khi đổi ảnh, tăng số `?v=` ở chỗ nạp `card_manifest.json` trong `public/app/scene3d.js`.
