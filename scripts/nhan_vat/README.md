# Bộ nhân vật có khớp và xe cộ

Dựng bằng hàm khoảng cách (SDF) trong Python, không cần Blender. Cần `numpy scipy scikit-image pyfqmr pillow`.

```bash
python3 scripts/nhan_vat/nhan_vat.py                 # 4 nhân vật -> public/models/nhan_vat/<id>.glb
python3 scripts/nhan_vat/nhan_vat.py /tmp co_gai     # chỉ một người, ra thư mục khác
python3 scripts/nhan_vat/lich_su.py                 # 8 nhân vật lịch sử
node scripts/nhan_vat/chan_dung.mjs                  # chân dung cho bảng chọn -> public/assets/nhan_vat/
python3 scripts/nhan_vat/xe_co.py public/models/xe_co.glb
```

| Tệp | Nội dung |
|---|---|
| `sdf.py` | khối cơ bản (`ell cone box revolve torus tube slab`), ghép mềm `union(k=)`, khoét `cut`, tấm vải `Part.vai(fn)`, lưới có UV `Part.raw`, nướng bóng, ghi `.glb` |
| `nhan_vat.py` | `head() hand() foot() sen()`, 4 nhân vật, `xuat()` ghi tệp |
| `lich_su.py` | 8 nhân vật lịch sử; `tien()` khối tiện tròn, `than_giap()`, `ao_choang()`, `kiem()`, `rau()`... |
| `xe_co.py` | đầu máy, toa hở, xe mui trần, thuyền buồm |

## Quy ước chung cho mọi nhân vật (12 người dùng chung một bộ chuyển động)

- **Đơn vị trong mã:** 100 = 1 đơn vị glTF. Đỉnh đầu (chưa tính mũ) ở khoảng y = 92, gốc toạ độ giữa hai bàn chân, chân chạm y = 0.
  Trong game quân cờ phóng 1,25 lần. Người nào cũng cao như nhau; dáng khác nhau nhờ trang phục, đầu, đạo cụ.
- **Hướng:** mặt nhìn về **+z**, y lên. Tay **trái** của nhân vật ở **+x**.
- **Khối gắn cứng từng khúc, không skin.** Mỗi khúc là một nút, tâm xoay (`pivot`) đặt đúng khớp:

| Nút | Pivot (đơn vị mã) | Ghi chú |
|---|---|---|
| `BODY` | (0, 36, 0) | thân, thắt lưng, cổ áo |
| `HEAD` | (0, 62,5, 0) | đầu, tóc, mũ |
| `ARM_L`, `ARM_R` | (±9, 57, 0) | cả cánh tay lẫn bàn tay, tư thế nghỉ đã gập sẵn nếu đang cầm đồ |
| `LEG_L`, `LEG_R` | (±4,5, 35, 0) | chân, giày |
| `SKIRT_F`, `SKIRT_B` | (0, 36–42, ±5) | tuỳ chọn: tà áo, vạt giáp, vạt khố trước và sau |
| `PROP` | tay cầm | tuỳ chọn, là con của tay (`R.kids.append(P)`) hoặc của gốc nếu đeo trước người |
| `CAPE` | (0, 58, -6) | tuỳ chọn: áo choàng, bay ra sau khi đi |

  Tên nút trong tệp có tiền tố `NV_`, ví dụ `NV_ARM_L`. Nút gốc là `NV`, `extras.tay = [trái, phải]` là mức vung tay khi đi (1 vung hết, 0 giữ nguyên vì đang cầm đồ).
- **Áo rộng che chân** thì để hở gấu ít nhất 5 đơn vị để thấy bước chân, và chia vạt trước, vạt sau thành `SKIRT_*`.
- **Màu người chơi:** vật liệu tên `MAT_CHU_*` được nhân với màu người chơi, nên tô trắng hoặc xám nhạt. `MAT_FIX_*` giữ nguyên màu.
  Mỗi người cần một mảng `MAT_CHU_*` thấy rõ từ trên cao (áo, khăn, áo choàng, lông mũ). Ngoài ra dưới chân luôn có vòng màu người chơi do game vẽ.
- **Ảnh hoa văn** nhúng webp, lặp được, cạnh 256–512; xem `anh()`. Màu còn lại nằm ở đỉnh (`COLOR_0`).
- **Giới hạn:** ≤ 18.000 tam giác, ≤ 360 KB mỗi người (`scripts/audit_glb.mjs` kiểm).

## Động tác (`public/app/characters3d.js`, dùng chung)

`idle` thở và ngó quanh · `walk` bước chân, vung tay, tà áo đưa theo · `sit` ngồi xe, ngồi tàu · `row` ngồi thuyền chèo · `cheer` mừng · `sad` buồn · `air` bị hất lên khi nhảy xa.

Tư thế ngồi: hai chân gập ra trước quanh hông, `SKIRT_F` gập theo, `SKIRT_B` ép vào ghế, gốc nhân vật hạ xuống để hông chạm mặt ghế.
Vì vậy phần thân dưới hông (y < 33) không được dính vào `BODY`, trừ gấu áo ngắn.
