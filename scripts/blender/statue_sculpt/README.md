# Bộ tạc tượng (`scripts/blender/statue_sculpt/`)

**Hướng dẫn đầy đủ: [`docs/09-huong-dan-tac-tuong-3d-chi-tiet.md`](../../../docs/09-huong-dan-tac-tuong-3d-chi-tiet.md).** Tệp này chỉ là bảng tra nhanh.

Tạo 10 tượng trong `art/statues/*.glb`: `nghe_an_l2`, `phu_tho_l2`, `lai_chau_l3`, `hai_phong_l3`, `gia_lai_l2`, `quang_ngai_l3`, `dien_bien_l3`, `dong_nai_l2`, `tay_ninh_l3`, `lang_son_l2`.

```powershell
$env:STATUE_WORK = "D:\Dev_Cache\viet-nam-du-ky-ar\statue_work"   # ngoài OneDrive
$B = "D:\Blender Foundation\Blender 5.1\blender.exe"
& $B --python-exit-code 1 -b -P scripts/blender/statue_sculpt/run.py -- setup            # một lần
& $B --python-exit-code 1 -b -P scripts/blender/statue_sculpt/run.py -- statue <id>      # tạc, xem ảnh g_<id>.jpg
& $B --python-exit-code 1 -b -P scripts/blender/statue_sculpt/run.py -- pack <id> q=66   # chép vào art/statues
& $B --python-exit-code 1 -b -P scripts/blender/statue_sculpt/run.py -- scene <id>       # xuất public/models/landmarks
```

Chỉ sửa bệ hoặc cảnh thì sửa `build_statue_scenes.py` rồi chạy bước `scene`.

| Tệp | Việc |
|---|---|
| `run.py` | một cửa chạy mọi bước; có thêm `grid` (đo ảnh) và `view` (chụp so sánh) |
| `figs.py` | từng nhân vật: tư thế, quần áo, đồ cầm tay |
| `groups.py` | ghép cụm, khối đá Tô Thị, giảm lưới, nướng |
| `terrains.py` | địa hình cả vùng: núi, rừng, hang, ghềnh (9 khối núi đá), tượng Phật Fansipan |
| `vnhuman.py`, `vnkit.py` | cơ thể người, vải, gộp voxel, giảm lưới, nướng |
| `props.py`, `extract_props.py` | tượng Quang Trung, Phật Bà; rút lưới từ mẫu Sketchfab |
| `make_textures.py` | vân đá hộc, đá lát, cỏ dại, hoa văn, mái ngói, chữ trên chóp toạ độ |
| `heads.py`, `reenc.py`, `rview.py`, `paths.py` | vị trí đầu, nén ảnh, ảnh xem nhanh, đường dẫn |
| `mh_cc0.npz` | dữ liệu MakeHuman rút gọn (CC0); tạo lại bằng `pack_makehuman_cc0.py` |

Giới hạn mỗi khối: 12.000 tam giác, 450 KB. Sửa tượng Bác Hồ thì phải để Thầy Linh duyệt ảnh trước khi phát hành.
