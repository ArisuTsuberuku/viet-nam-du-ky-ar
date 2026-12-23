# 09. Hướng dẫn tạc tượng và khối đá 3D chi tiết (dành cho Antigravity)

**Dùng khi:** phải làm mới hoặc sửa một khối có hình người, tượng đài, tượng đá hay vách đá có vân.
**Không dùng khi:** công trình chỉ gồm khối phẳng (nhà, cầu, tháp). Các hàm trong `kitbash_vn_*.py` vẫn làm tốt loại đó.
**Bộ mã:** `scripts/blender/statue_sculpt/` (tạc tượng) và `scripts/blender/build_statue_scenes.py` (bệ, cảnh).
**Hai ví dụ xuyên suốt:** `lang_son_l2` (đá Tô Thị, khối đá) và `dien_bien_l3` (tượng nhiều người).

---

## 1. Vì sao cách cũ luôn xấu

Bản cũ ghép tượng từ ống, cầu, hộp rồi xuất thẳng ra `.glb`. Khi đó mọi chi tiết phải nằm trong 12.000 tam giác, nên áo không có nếp, mặt không có nét, đá trông như cục nhựa. Chỉnh tham số không cứu được.

Cách mới tách làm hai lưới:

1. **Lưới chi tiết**, 0,5 đến vài triệu tam giác, chỉ dùng trên máy để tạc.
2. **Lưới nhẹ**, 4.000 đến 9.000 tam giác, đưa vào game. Nếp áo, mạch đá, nét mặt được **nướng** (bake) từ lưới chi tiết sang ảnh normal map và ảnh màu 512–768 px.

Bốn quy tắc rút ra, quan trọng hơn mọi tham số:

- **Đo trên ảnh thật rồi mới dựng.** Không dựng theo trí nhớ hay theo tên địa danh.
- **Đúng đường viền trước, chi tiết sau.** Người chơi nhận ra tượng nhờ bóng dáng. Đường viền sai thì vân đẹp cũng vô ích.
- **Nhìn ít nhất 4 góc sau mỗi lần sửa.** Đẹp mặt trước mà hỏng mặt sau là chưa xong.
- **Mỗi vòng chỉ sửa 1 đến 3 điểm**, chụp lại, so với ảnh thật, rồi mới sửa tiếp.

## 2. Sơ đồ quy trình

```
ảnh thật nhiều góc ─► đo đường viền ─► khối thô ─► fuse (gộp voxel) ─► chạm chi tiết + tô màu theo đỉnh
                                                                              │
game ◄─ public/models/landmarks/<id>.glb ◄─ bệ + cảnh ◄─ art/statues/<id>.glb ◄─ nén ◄─ giảm lưới + nướng
```

| Giai đoạn | Tệp | Lệnh `run.py` |
|---|---|---|
| Nhân vật | `figs.py`, `vnhuman.py`, `vnkit.py` | `figure` |
| Ghép cụm, chạm đá, giảm lưới, nướng | `groups.py` | `statue` |
| Nén ảnh | `reenc.py` | `pack` |
| Bệ, địa hình, cây, công trình phụ | `build_statue_scenes.py` | `scene` |
| Đo ảnh, chụp so sánh | `run.py` | `grid`, `view` |

## 3. Chuẩn bị trên máy MSI (một lần)

Mở PowerShell tại thư mục dự án:

```powershell
$env:STATUE_WORK = "D:\Dev_Cache\viet-nam-du-ky-ar\statue_work"   # tệp trung gian, KHÔNG đặt trong OneDrive
$env:PYTHONIOENCODING = "utf-8"
$B = "D:\Blender Foundation\Blender 5.1\blender.exe"
$R = "scripts/blender/statue_sculpt/run.py"

& $B --python-exit-code 1 -b -P $R -- setup    # cài scipy + Pillow vào STATUE_WORK\pydeps, không đụng Blender
& $B --python-exit-code 1 -b -P $R -- check    # phải in "ĐỦ ĐIỀU KIỆN"
```

Trên `HOANGLINH-PC`, đổi `$B` thành `D:\Blender\blender.exe` (chưa thử trên máy này).

Hai dòng `$env:` phải đặt lại mỗi khi mở cửa sổ mới. PowerShell có thể in chữ đỏ `NativeCommandError` dù lệnh chạy đúng; hãy xem `$LASTEXITCODE` (0 là đạt).

**Tập dượt trước khi làm khối mới:** chạy lại khối đá Tô Thị và so với bản đang có.

```powershell
& $B --python-exit-code 1 -b -P $R -- statue lang_son_l2     # ra STATUE_WORK\g_lang_son_l2.jpg và statues\lang_son_l2.glb
```

**Đã chạy thử trên máy MSI ngày 22/12/2026** (bước `statue`, từ đầu, ảnh xem `RES=420`). Dùng bảng này để biết máy mình chạy đúng hay chưa:

| Khối | Số người | Thời gian | Tam giác lưới nhẹ |
|---|---|---|---|
| `lang_son_l2` | 0 (đá) | 42 giây | 4.500 |
| `phu_tho_l2` | 1 (và bệ đá, sóng nước) | khoảng 60 giây | 6.096 |
| `tay_ninh_l3` | 1 | 55 giây | 5.199 |
| `nghe_an_l2` | 1 | 66 giây | 4.600 |
| `gia_lai_l2` | 1 | 77 giây | 5.200 |
| `quang_ngai_l3` | 3 | 107 giây | 6.483 |
| `dong_nai_l2` | 3 | 146 giây | 6.918 |
| `hai_phong_l3` | 3 | 148 giây | 7.097 |
| `dien_bien_l3` | 4 | 155 giây | 7.367 |
| `lai_chau_l3` | 6 | 207 giây | 8.198 |

Số tam giác có thể lệch dưới 1% giữa hai máy. Thư mục `STATUE_WORK` sau khi chạy đủ 10 khối nặng khoảng 550 MB; xoá được, lần sau chạy lại sẽ tự tạo (phải `setup` lại). Khi đang chỉnh, đặt `$env:RES = "300"` để ảnh xem ra nhanh hơn.

## 4. Bước 1: tìm ảnh thật

Cần tối thiểu **5 ảnh** cho mỗi khối, lưu vào `art/references/landmarks/<id>/` và ghi `source.json`:

| Ảnh | Để làm gì |
|---|---|
| Chính diện, rõ toàn thân | đo đường viền trái, phải |
| Nghiêng 90° | đo bề dày. Thiếu ảnh này tượng sẽ dẹt hoặc phình |
| Sau lưng | tránh bịa mặt sau |
| Cận cảnh | nếp áo, vân đá, màu thật |
| Toàn cảnh | bệ, địa hình, vị trí các phần với nhau |

Tìm bằng nhiều cụm từ, cả tên tiếng Việt lẫn góc nhìn: "tượng … nhìn từ phía sau", "… flycam", "… cận cảnh". Xem từng ảnh trước khi dùng, vì trang tin hay chèn ảnh minh hoạ hoặc ảnh nơi khác. Ở khối Tô Thị, một trang có tranh vẽ minh hoạ lẫn trong ảnh chụp; phải loại.

Viết ra giấy **5 đến 8 đặc điểm nhận dạng** trước khi dựng. Ví dụ `lang_son_l2`:

1. Đầu là một khối đá rời, có chỏm sẫm, nối với thân bằng cổ hẹp.
2. Ngực là một phiến lớn, sáng, gần như nhẵn.
3. Con nhỏ ở bên phải ảnh, đỉnh đầu con ngang vai mẹ.
4. Từ eo xuống xoè về bên trái, ghép bằng nhiều phiến đá dài, mạch sâu màu nâu.
5. Cổng thành: vòm cung, ụ giữa cao hơn, mỗi ụ có một lỗ châu mai đứng.
6. Mặt trước là bậc thang có lan can; mặt sau là đường lát đá, có cây cau.
7. Tường hai bên leo dốc theo sườn núi.

Danh sách này cũng là bảng chấm điểm ở bước 6. Tư liệu chỉ để đối chiếu; ảnh chưa rõ giấy phép thì **không đưa lên repo công khai** và **không dán làm vân bề mặt**.

## 5. Bước 2: đo đường viền

```powershell
& $B -b -P $R -- grid "art\references\landmarks\<id>\ref_01.jpg" 50
```

Lệnh tạo `STATUE_WORK\grid_ref_01.png`: ảnh thật kẻ ô 50 điểm ảnh, số ghi là toạ độ trên ảnh gốc. Mở ảnh, cứ mỗi 20–40 điểm ảnh theo chiều dọc ghi một dòng `(y, x_trái, x_phải)` của khối.

Đổi sang đơn vị của tượng bằng ba công thức. Quy ước: chân ở `z = 0`, mặt quay về `-Y`, tượng đá cao khoảng 2 đơn vị, người cao khoảng 1,7.

```python
k = 2 / (y_chan - y_dinh)          # 2 đơn vị ứng với chiều cao tượng trên ảnh
X = lambda x: (x - x_giua) * k
Z = lambda y: (y_chan - y) * k
```

Trong `lang_son_l2()` là `k=2/517`, `x_giua=1200`, `y_chan=520`. Các số này đo trên một tấm ghép nên gốc toạ độ khác ảnh gốc; làm khối mới thì dùng thẳng số trên lưới.

## 6. Bước 3A: khối đá, vách đá (theo mẫu `lang_son_l2` trong `groups.py`)

### 6.1 Dựng khối thô bằng `loft`

```python
skirt = loft(S([(535,1050,1288), (450,1062,1291), (350,1085,1278), (250,1128,1297), (180,1186,1250)]),   # (y, x_trái, x_phải) đo trên ảnh
             [(-.06,.37), (.3,.33), (.7,.27), (1.15,.21), (1.32,.12)])                                    # (z, nửa bề dày) đo trên ảnh nghiêng
```

Tách khối theo cấu tạo thật: váy, ngực, con, đầu, đá gốc là các phần riêng, **chồng lên nhau 0,05–0,1** ở chỗ nối. Dùng `ellipsoid` cho khối tròn, `rockV` cho tảng đá góc cạnh. Chỗ hai phần đứng sát nhau (mẹ và con) phải có khối lấp phía trong, nếu không sẽ thủng lỗ.

### 6.2 Gộp bằng `fuse`

```python
V, T = fuse(P, vox=.0072, close=.010)
```

`vox` là cỡ hạt: nhỏ hơn thì nét hơn và tốn RAM hơn. Mục tiêu 400.000 đến 900.000 tam giác. Giảm `vox` một nửa thì số tam giác tăng khoảng 4 lần.

### 6.3 Ghép phiến đá bằng `stones`

`stones(V, T, sp, ck_, fl, r, nz, tilt, aniso)` chia mặt khối thành từng phiến gần phẳng, xoay lệch nhau, có mạch lõm. Ba mảng đầu nhận **giá trị riêng cho từng vùng**; đây là chỗ quyết định tượng giống thật hay giống tổ ong.

| Tham số | Nghĩa | Váy (nhiều phiến) | Ngực (phiến lớn) | Đầu | Đá gốc |
|---|---|---|---|---|---|
| `sp` | cỡ phiến | 0,066–0,23 thay đổi theo nhiễu | 0,44 | 0,13 | 0,24 |
| `ck_` | độ rõ của mạch | 0,3–1,0 theo nhiễu | 0,45 | 0,35 | 0,18 |
| `fl` | mức làm phẳng phiến | 0,95 | **0,12** | 0,30 | 0,55 |

- `tilt` 0,2–0,3: phiến nghiêng lệch nhau. Bằng 0 thì mặt đá phẳng lì.
- `aniso` 2–3: phiến dài. Bằng 1 thì phiến tròn, trông như củ khoai.
- `sp` phải biến thiên. Cỡ đều nhau là dấu hiệu đá giả rõ nhất.
- Vùng có `sp` lớn thì `fl` phải nhỏ, nếu không cả vùng bị ép thành một khối hộp vuông.

### 6.4 Chạm vân và tô màu

- `nz.fbm(..., ridge=True)`: gờ đá vôi. `fine`: độ nhám. `pit`: hốc thủng.
- Màu tính theo **đỉnh** của lưới chi tiết, thang tuyến tính: đá vôi sáng 0,17–0,44, mạch vữa nâu `(.075,.062,.046)`, vệt ố đen chảy dọc (`stain`), chỏm đầu sẫm (`cap`).
- Mỗi phiến có một độ sáng riêng (`tone[own]`). Thiếu bước này bề mặt đơn điệu dù khối đúng.

### 6.5 Giảm lưới và nướng

```python
g.add(V2, T, 4500)                                   # số tam giác lưới nhẹ
g.heads.append((A(X(1205),0,Z(60)), .24))            # tâm và bán kính vùng cần giữ nét
g.done('lang_son_l2', (1,1,1), 0, .92, C=màu, ao=.85, ext=.055, size=512)
```

- 4.000 tam giác làm vai và đầu con gãy góc; 4.500 là mức vừa cho khối này.
- `ext` là khoảng dò khi nướng. Bằng khoảng 1,5 lần độ lồi lõm lớn nhất. Nhỏ quá thì ảnh có mảng đen, lớn quá thì chi tiết của tay in lên thân.

## 7. Bước 3B: tượng người (theo mẫu trong `figs.py`)

### 7.1 Đặt tư thế

Mỗi nhân vật là một hàm trong `figs.py`. Trục toạ độ: `+X` là **bên trái của nhân vật**, `-Y` là phía trước, `+Z` là lên. Nhìn từ trước, tay trái nhân vật nằm bên **phải** ảnh; nhầm chỗ này là lỗi hay gặp nhất.

```python
def db_b():   # người giương cờ
    return soldier({'uarm.R':(-.18,-.80,-.55), 'larm.R':(.90,-.42,.10),        # hướng cánh tay trên, cẳng tay
                    'hand.R':((.8,-.5,.25),(.35,.2,-.9)), 'grip.R':.95,        # (hướng ngón, hướng lòng bàn tay), độ nắm 0–1
                    'uarm.L':(.62,-.42,.72), 'larm.L':(-.05,-.42,1), 'hand.L':((-.45,-.35,.85),(-.8,.3,-.35)), 'grip.L':.95,
                    'head':(-10,4,16), 'spine':(4,-10,-10),                    # độ: (cúi, nghiêng, xoay)
                    'uleg.R':(-.30,-.40,-1), 'lleg.R':(-.10,.14,-1), 'uleg.L':(.52,.14,-1), 'lleg.L':(.46,.20,-1),
                    'toe.R':-14, 'toe.L':28}, hat='pith', roll=-1)
```

Thứ tự chỉnh: chân và hông, thân, vai, tay, bàn tay, đầu. Vector là hướng, không cần đúng độ dài.

### 7.2 Quần áo

| Hàm | Dùng cho |
|---|---|
| `soldier(...)` | bộ đội: quần, áo, thắt lưng, túi đạn, mũ cối (`pith`), mũ tai bèo (`taibeo`) hoặc tóc búi (`bun`) |
| `general(...)` | tướng: giáp, áo choàng, kiếm |
| `person(..., garb=...)` | trang phục riêng: tự ghép `g_trousers`, `g_jacket`, `g_skirt`, `g_cape` |
| `uncle(...)` | Bác Hồ: áo đại cán hoặc áo khoác mở |

Vải được mô phỏng khi cơ thể chuyển từ tư thế gốc sang tư thế đích, nên nếp gấp xuất hiện đúng khuỷu tay và đầu gối. Đồ cầm tay đặt theo `grip_center(h,'.R')`, không gõ toạ độ bằng mắt.

### 7.3 Thêm nhân vật và khối mới

1. Viết hàm nhân vật trong `figs.py`, thêm tên vào `FIG` ở cuối tệp.
2. Chạy `figure <tên>`, mở `STATUE_WORK\f_<tên>.jpg` xem 4 góc. Sửa tới khi dáng khớp ảnh.
3. Viết hàm `<id>()` trong `groups.py`: `g.fig(tên, số_tam_giác, vị_trí, góc_xoay, tỉ_lệ)` cho từng người, rồi `g.done(...)`.
4. Thêm `<id>` vào `FIGURES` trong `run.py`.
5. Nếu vừa thêm nhân vật, xoá `STATUE_WORK\hi\heads.json` để tính lại vị trí đầu.
6. Chạy `statue <id>`.

Phân tam giác: tượng một người 4.600–5.200; cụm ba người 1.700–2.500 mỗi người; cụm sáu người 1.100–2.000. Khoảng 26% dành cho đầu, bộ mã tự chia. Cụm từ ba người dùng ảnh 768 px.

`figure` chỉ tạo lại nhân vật khi gọi đích danh. `statue` dùng lại `hi\<tên>.npz` đã có, nên **sửa `figs.py` xong phải chạy `figure <tên>` trước `statue <id>`**.

### 7.4 Chất liệu

| Chất liệu | Màu (tuyến tính) | metal | rough |
|---|---|---|---|
| Đồng | `(.40,.25,.11)` | 0,6 | 0,42 |
| Đá granite xám | `(.62,.60,.55)` | 0 | 0,82 |
| Đá nâu vàng | `(.50,.43,.33)` | 0 | 0,86 |

`tint=((r,g,b), mức)` làm hốc lõm ngả màu rêu hoặc gỉ. Không có bước này tượng trông như nhựa.

## 8. Bước 4: nén và dựng cảnh

```powershell
& $B --python-exit-code 1 -b -P $R -- pack  <id> q=66    # ghi đè art/statues/<id>.glb
& $B --python-exit-code 1 -b -P $R -- scene <id>         # ghi đè public/models/landmarks/<id>.glb
```

Cảnh nằm trong `build_<id>()` của `build_statue_scenes.py`. Khung chuẩn: `m, core, env = begin(id)`, dựng, `place_sculpted_statue(...)`, `return finish(id)`. Công trình chính vào `core`, cây và địa hình vào `env`. `finish` tự gộp lưới, thu nhỏ ảnh và in kết quả `OK` hoặc `CHECK`.

Các hàm mới, dùng lại được cho thành cổ và núi đá:

| Hàm | Dùng cho |
|---|---|
| `height_terrain(name, w, d, fn, mats, parent)` | địa hình theo hàm độ cao `fn(x, y)`; chỗ dốc tự gán đá |
| `rubble_block(name, outline, thick, mat, parent, ..., inner)` | tường đá hộc theo đường viền; `inner` là lỗ xuyên (lỗ châu mai) |
| `create_palm(...)`, `karst_spikes(...)` | cau vua, đá tai mèo |
| `quads(...)`, `bushy_tree(...)` | tấm phẳng có toạ độ ảnh riêng (mái đập, lan can); cây rừng tán liền khối khoảng 140 tam giác |
| `make_textures.py` | vân đá hộc, đá lát, cỏ dại, mái đập, bê tông, vách đá sinh bằng mã, không vướng bản quyền |

`height_terrain(..., tri_uv=True)` chiếu vân theo hướng mặt nên vách dốc không bị kéo sọc. `finish(id, keep={"tên ảnh": 768})` giữ nét cho ảnh có chữ; mặc định ảnh cảnh bị thu về 256 px.

**Kiến trúc nhiều chi tiết** (mẫu: `dong_thap_l1`, `ha_tinh_l3`):

| Hàm | Dùng cho |
|---|---|
| `curved_roof(name, eave, top, ...)` | mái ngói cong vểnh góc trên đa giác bất kỳ: 4 cạnh, 6 cạnh, 8 cạnh; tự có gờ trắng, gầm mái, đầu đao |
| `arcade(name, a, b, z0, zs, zt, openings, mats, parent)` | tường hiên nhiều vòm có cột; `ARCH_BIG` là vòm nhiều cánh, `ARCH_SMALL` là vòm tròn |
| `sweep(name, path, profile, mats, parent)` | phào chỉ, tường chắn mái chạy quanh nhà theo mặt cắt |
| `tex_wall(...)`, `plate(...)`, `urn(...)` | tường dán hoa văn, mảng đắp nổi, bình trên đầu trụ. Hoa văn lấy theo dải trong `tex_vt_trang_tri.png` (bảng `VT_ROW`) |
| `ring_wall(...)`, `ngon(...)` | tường cong, đa giác đều |
| `boat_hull(...)`, `junk_sail(...)`, `bamboo_raft(...)`, `bush(...)` | thuyền, cánh buồm nan, bè tre, bụi cây bám đá |

**Núi đá vôi, thác, rừng** nằm trong `groups.py`: `karst(...)` tạo vân phiến đứng và chỗ sẫm ở khe, `islet(...)` dựng một hòn đảo, `forest(...)` phủ tán cây lên sườn dốc, `polyd(...)` khắc khe nứt theo đường đo trên ảnh, `disc(...)` tạc cụm khói mây. Mẫu: `quang_ninh_l3`, `cao_bang_l2`, `ha_tinh_l3_doi`.

**Cả một vùng địa hình** (núi, rừng, hang, ghềnh) nằm trong `terrains.py`, mỗi khối một hàm. Trình tự giống nhau ở cả 9 khối (`ninh_binh_l3`, `thai_nguyen_l3`, `cao_bang_l3`, `lai_chau_l2`, `quang_ninh_l2`, `thanh_hoa_l1`, `quang_tri_l3`, `lao_cai_l3`, `cuc_dong`):

1. `grid(...)` tạo lưới, tính bản đồ độ cao `H` bằng `dome(...)` cho từng ngọn; `road(...)` san nền đường.
2. `slab(X, Y, H)` thành khối kín; thêm `boulder(...)` cho đá tảng; `carve(...)` khoét hang; `solid([...])` gộp tất cả.
3. `dress(...)` phủ rừng (`fo`), vân đá (`rk`) và màu tô đè (`paint`); `strata(...)` tô mặt cắt địa tầng ở mép đế.
4. `g.add(V, T, số_tam_giác)` rồi `g.done(...)`. Phần công trình đặt sau trong `build_<id>()`: `terrain(id, core)` thả địa hình vào cảnh.

Hàm phụ trong `build_statue_scenes.py` cho nhóm này: `bars` (giàn thép), `railing`, `person`, `temple_roof`, `letters`, `prism_stone` (chóp toạ độ), `sampan`, `cloud_sea` (biển mây).

Khối mới loại này phải thêm tên vào `TERRAINS` và mức nén vào `TUNE` của `run.py`.

Mức nén riêng của từng khối ghi trong bảng `TUNE` của `run.py`: `SZ` cỡ ảnh nướng, `Q` ảnh màu, `QN` normal map, `CPX`/`NPX` cỡ ảnh tối đa. Bỏ `q=` thì `pack` tự dùng bảng này.

Trong `groups.py` còn có `hair(...)` để chải tóc lên khối đầu trơn và `scroll(...)` để khắc rãnh xoắn lên khối mây, sóng. Mẫu dùng đủ các hàm này: `phu_tho_l2`.

Cách dựng cảnh ít sai nhất: viết `ground(x, y)` trước, sau đó đặt mọi thứ bằng `ground(x, y)` thay vì gõ độ cao tay. Cây và đá đặt tay hay lơ lửng hoặc chìm.

## 9. Bước 5: so với ảnh thật

```powershell
& $B -b -P $R -- view public\models\landmarks\lang_son_l2.glb "0,3,0.41,-0.15,0.66,0.9" "180,20,-0.3,0,0.35,0.9" "photo=art\references\landmarks\lang_son_l2\ref_01.jpg"
```

Mỗi nhóm số là `yaw,pitch,x,y,z,cỡ khung`: góc quay quanh khối, góc nhìn xuống, điểm ngắm, độ rộng khung. Toạ độ theo Blender (`z` là chiều cao). **Phải để mỗi nhóm số trong dấu ngoặc kép**, vì PowerShell coi dấu phẩy là danh sách và sẽ tách rời các số. Không ghi nhóm nào thì lệnh chụp 4 góc quanh khối. Ảnh ra `STATUE_WORK\view_<tên>.jpg`, có ảnh thật ở ô đầu.

Chọn yaw và pitch sao cho **trùng góc chụp của ảnh thật**, rồi chấm từng dòng:

- [ ] Che màu đi, chỉ nhìn bóng dáng, vẫn nhận ra là tượng nào.
- [ ] Đủ các đặc điểm nhận dạng đã liệt kê ở bước 1.
- [ ] Tỉ lệ đầu, thân, bệ lệch không quá 5% so với ảnh.
- [ ] Mặt sau và hai bên không thủng, không phẳng lì, không có mảng đen.
- [ ] Tay cầm trúng đồ vật; bàn chân chạm bệ.
- [ ] Không có gì lơ lửng hoặc xuyên qua nhau.
- [ ] Nhìn nhỏ như trong game (rộng khoảng 200 điểm ảnh) vẫn đọc được hình.
- [ ] Chữ trên bia, biển đúng với ảnh thật và đúng chính tả.

Thiếu một dòng thì quay lại bước 2 hoặc 3. Khối Tô Thị cần hơn mười vòng sửa mới đạt; làm một lần rồi báo xong là chưa đúng quy trình.

## 10. Lỗi đã gặp và cách sửa

| Dấu hiệu | Nguyên nhân | Cách sửa |
|---|---|---|
| Đá như xếp bánh, phiến tròn đều | `sp` không đổi, `aniso` thấp | cho `sp` biến thiên theo nhiễu, `aniso` 2,5–3 |
| Vân đá rằn ri như ngựa vằn | màu mạch quá tương phản hoặc `ck` quá cao | giảm `ck_`, cho mạch chỗ rõ chỗ mờ |
| Vai hoặc ngực thành hộp vuông | `sp` lớn đi với `fl` lớn | giảm `fl` vùng đó xuống khoảng 0,1 |
| Lỗ thủng giữa hai khối sát nhau | không có khối lấp phía trong | thêm `ellipsoid` nằm lọt giữa hai khối |
| Khối biến mất sau `fuse` lần hai | lần `fuse` đầu để lại lỗ hở nên khối không còn kín | bọc `capholes(*fuse(...))` trước khi gộp tiếp (mẫu: `dong_thap_l1`) |
| Đá vôi trông như kẹo dẻo | chỉ dùng nhiễu tròn | dùng `karst(...)`: phiến kéo dài theo chiều đứng, rãnh chữ V sắc |
| Nền hang, bãi cát bị đào mất, đồ vật đứng trên nước | `dress` chạm vân đá sâu cả chỗ nền phẳng | tách mặt nạ `sand`, bỏ vùng đó khỏi `rk` (mẫu: `quang_tri_l3`) |
| Lều, người lún hoặc lơ lửng trên địa hình | gõ độ cao tay trong khi lưới đã giảm tam giác | dò bằng `scene.ray_cast` sau khi thả địa hình (mẫu: `ground` trong `build_quang_tri_l3`) |
| Mây trông như cục đá, mép lốm đốm | nướng mây chung với núi | dựng mây thành lưới mượt riêng bằng `cloud_sea(...)`, không dán ảnh |
| Sọc đen trên mái, sàn | hai mặt trùng nhau | tách hai lớp cách nhau ít nhất 0,003 |
| Góc cạnh gãy ở đầu, bàn tay | ít tam giác hoặc thiếu `g.heads` | tăng số tam giác, thêm vùng ưu tiên |
| Mảng đen hoặc vệt lạ trên ảnh nướng | `ext` sai | thử lại với `ext` 0,03 đến 0,06 |
| Vòm cổng bị lấp kín | chia tam giác sai trên đa giác lõm | `f.normal_update()` rồi `triangulate(..., ngon_method="EAR_CLIP")` |
| Tượng tối đen trong game | `metal` cao mà cảnh không có ảnh phản chiếu | giữ `metal` tối đa khoảng 0,62 |
| Báo `vải nổ` | tư thế quá gắt hoặc vải xuyên thân | giảm góc tay chân, tăng `ease` của áo |
| `No module named 'scipy'` | chưa `setup` hoặc `STATUE_WORK` khác lúc cài | đặt lại `$env:STATUE_WORK`, chạy `setup` |
| Sửa `figs.py` mà tượng không đổi | `statue` dùng tệp nhân vật cũ | chạy `figure <tên>` trước |
| `CHECK`, tệp quá 445 KB | quá nhiều lưới cảnh hoặc ảnh nặng | xem mục 11 |

## 11. Ngân sách

Giới hạn cứng: **12.000 tam giác, 450 KB** mỗi khối. Cắt theo thứ tự này để ít hại hình nhất:

1. Bớt cây, đá phụ, ô lưới địa hình (`nx`, `ny`). Mỗi 600 tam giác cảnh khoảng 15–20 KB.
2. Giảm chất lượng ảnh `q`: 66, 58, 52. Dưới 50 bắt đầu thấy vỡ ảnh ở mặt người.
3. Giảm số tam giác của tượng, tối đa 10%.
4. Không giảm cỡ ảnh tượng xuống dưới 512 px.

`lang_son_l2` hiện có 8.698 tam giác, 438,1 KB: tượng 4.500 tam giác, `q=52`.

## 12. Hoàn tất

Chỉ báo xong khi đã làm đủ:

1. `node scripts/audit_glb.mjs`, `node scripts/audit_licenses.mjs --allow-pending`, `npm test` đều đạt.
2. Ảnh xem trước 4 góc: `render_landmark_preview.py`, lưu `art/previews/landmarks/<id>.png`, rồi **tự mở ảnh ra xem**.
3. Cập nhật `tris`, `sizeKB`, `version` trong `data/landmark_models_manifest.json` và `data/model_production_tracker.json`.
4. `reviewedAgainstPhoto` chỉ đặt `true` khi đã so với ảnh thật chụp đúng tượng đó.
5. Cập nhật `data/asset_licenses.json`; dùng mẫu của người khác thì thêm vào `THIRD_PARTY_LICENSES.md`. Chỉ nhận CC0, CC BY, CC BY-SA.
6. Giữ bản cũ trong `archive/<ngày>-<tên>/` trước khi ghi đè.
7. Ghi `TIEN_TRINH.md`, sổ RV, chạy `python tools/sync_vault.py`.
8. Gửi Thầy Linh ảnh thật đặt cạnh bản mới. **Tượng Bác Hồ và các danh nhân phải được Thầy duyệt trước khi build bản web.**

## 13. Prompt mẫu để giao việc

```
Đọc docs/09-huong-dan-tac-tuong-3d-chi-tiet.md từ đầu đến cuối rồi làm khối <id>.
1. Tìm ít nhất 5 ảnh thật đủ góc (trước, bên, sau, cận, toàn cảnh), liệt kê 5–8 đặc điểm nhận dạng.
2. Đo đường viền bằng lệnh grid, ghi các số đo vào chú thích của hàm.
3. Tạc theo mẫu lang_son_l2 (đá) hoặc figs.py (người). Không dùng create_sculpted_figure_group_hd.
4. Sau mỗi vòng, chạy view với photo=, mở ảnh, viết ra điểm nào còn khác ảnh thật rồi sửa tiếp.
   Dừng khi đạt đủ bảng kiểm ở mục 9.
5. Làm đủ mục 12. Gửi tôi ảnh so sánh, chưa build bản web.
```

## Bổ sung 23/12/2026

- `statue_sculpt/reuv.py`: giảm lưới tượng đã tạc và nướng lại vân, dùng khi ghép tượng vào khối của bộ `scripts/landmarks_v3/`. Bản tượng nhẹ nằm ở `art/statues/nhe/`.
- `statue_sculpt/co_gai.py`: ví dụ tạc một nhân vật mới (áo dài, nón lá, bó sen) từ cơ thể MakeHuman.
- `scripts/landmarks_v3/quan_co.py`: ví dụ vẽ mắt, mày, môi thành mảng phẳng áp lên mặt. Ở cỡ quân cờ, cách này rõ nét hơn nhiều so với tô màu đỉnh.
