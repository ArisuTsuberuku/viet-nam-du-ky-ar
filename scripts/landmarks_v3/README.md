# Bộ dựng khối địa danh v3

Dựng khối 3D địa danh bằng Python thuần (numpy, scipy, Pillow, bpy để tính bóng tiếp xúc), không cần mở Blender.

```
python scripts/landmarks_v3/textures.py                      # vẽ lại bộ vân dùng chung vào tex/
python scripts/landmarks_v3/run.py ha_noi_l1 hue_l3 --out out # dựng khối, không ghi tên = dựng hết
node scripts/audit_glb.mjs                                    # kiểm giới hạn sau khi chép vào public/models/landmarks/
```

- `kit.py`: lớp `S` gồm các phép dựng (tường có cửa thật, mái cong, lan can, bậc thang, cây, thuyền, địa hình…), nướng bóng tiếp xúc vào màu đỉnh và ghi GLB.
- `mau.py`: mẫu dùng chung (đền, tháp Chăm, chùa Khmer, mái hồi).
- `khoi_*.py`: mỗi hàm `<tinh>_l1..3` là một khối. Sửa số trong hàm rồi chạy lại `run.py`.
- `quan_co.py`: 4 quân cờ (`python scripts/landmarks_v3/quan_co.py public/models/tokens.glb`). Vật liệu `MAT_TOKEN_<i>_*` đổi theo màu người chơi. Người cô gái lấy từ `art/statues/co_gai_ao_dai.npz`, tạc bằng `scripts/blender/statue_sculpt/co_gai.py`.
- `o_chuc_nang.py`: 14 mẫu trên ô chức năng (`python scripts/landmarks_v3/o_chuc_nang.py khi_van_nam --out out`). Tên hàm là mã ô.
- `san_bay.py`, `diem_cuc.py`: 4 sân bay và 3 điểm cực Bắc, Tây, Nam (`python scripts/landmarks_v3/san_bay.py sb_da_nang --out out`), chép vào `public/models/specials/`.
- `khoi_17.py`: `lang_son_l2`, dùng tượng `art/statues/to_thi.glb`.
- `textures.py`, `noise.py`: vẽ vân gạch, ngói, gỗ, đá, vữa, tranh, lá. Tất cả sinh bằng mã, không dùng ảnh chụp.

Quy ước: 1 đơn vị = 1 cm trên khay 156 × 124; Y hướng lên; mặt tiền nhìn về +Z. Khối ra game tối đa 12.000 tam giác, 450 KB.
Phần công trình nằm ở nút `CORE_MAIN`, cây cối quanh nằm ở `ENV_SURROUND` (được lược khi thu nhỏ lên bản đồ).
Ô vẽ riêng (`s.cell`) phải khai trước lần dùng đầu tiên trong hàm.
