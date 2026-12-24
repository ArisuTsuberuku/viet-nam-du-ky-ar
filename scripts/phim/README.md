# Quay phim giới thiệu từ trò chơi

Quay chính trò chơi đang chạy, từng khung một, bằng đồng hồ ảo. Máy chậm vẫn ra phim 30 khung mỗi giây, mượt và đúng nhịp tiếng. Khung hình và phim không đưa vào repo.

## Chuẩn bị

- Playwright, `ffmpeg`, Python có Pillow và numpy.
- Phông: tải gói npm `@fontsource/be-vietnam-pro` về `$PHIM_DIR/font/package`, đổi ba cỡ 500, 700, 800 sang TTF ở `$PHIM_DIR/font/ttf/bvp-500.ttf`...
- `PHIM_DIR` là nơi để khung hình (mặc định thư mục `phim` trong thư mục tạm), `PHIM_URL` là địa chỉ trò chơi (mặc định `http://localhost:3001`).

## Các bước

```
npm start
node scripts/phim/khung.js scripts/phim/canh.js mua $PHIM_DIR/f/mua            # một cảnh, mỗi khung một tệp JPG
SND=1 node scripts/phim/khung.js scripts/phim/canh.js mua $PHIM_DIR/snd_mua    # ghi thời điểm phát từng tiếng
node scripts/phim/giao_dien.js $PHIM_DIR/gd 1280 900 2 xoay                    # thẻ tỉnh xoay khối 3D
node scripts/phim/giao_dien.js $PHIM_DIR/gd2 1280 900 2 hoi                    # màn hình câu hỏi
python3 scripts/phim/dung.py --khung thu 3.5 12 40                             # xem thử vài thời điểm
python3 scripts/phim/dung.py --tieng $PHIM_DIR/tieng.wav
python3 scripts/phim/dung.py $PHIM_DIR/hinh.mp4
python3 scripts/phim/dung.py --phim $PHIM_DIR/hinh.mp4 $PHIM_DIR/tieng.wav $PHIM_DIR/phim.mp4
```

## Sửa phim

- `canh.js`: danh sách cảnh. Mỗi cảnh có số giây, bước chuẩn bị (ai có tỉnh nào, thời tiết, nhân vật) và đường đi của máy quay.
- `khung.js`: `W`, `HH` là cỡ hình; `ONLY=10,60` chỉ chụp vài khung để thử góc máy.
- `dung.py`: thứ tự cảnh ở `PHIM`, phụ đề ở `PD`, tên danh thắng ở `DANH`. Sửa chữ thì chỉ dựng lại, không phải quay lại.
- `giao_dien.js <ra> <rộng> <cao> <DPR> ui`: chụp sảnh, bàn chơi, thẻ tỉnh, phần Học ở một cỡ màn hình.
- Hai ảnh cần tự đặt vào `$PHIM_DIR/gd`: `ban_in.png` (bàn cờ in) và `ar.png` (trang quét AR).

Hình quay phải đúng với bản đang chạy trên web. Đổi luật hiển thị (ví dụ sân bay chỉ hiện khối khi đã mua) thì quay lại cảnh có ô đó. Giữ nhãn Hoàng Sa, Trường Sa (Việt Nam) khi máy quay thấy hai quần đảo.
