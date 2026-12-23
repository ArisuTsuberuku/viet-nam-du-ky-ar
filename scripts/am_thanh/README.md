# Âm thanh của trò chơi

Nhạc nền và tiếng động dựng hoàn toàn bằng mã, không dùng bản thu của ai. Cần Python có `numpy`, `scipy` và `ffmpeg`.

```
python scripts/am_thanh/nhac_nen.py    # nhac_ngay.mp3, nhac_dem.mp3 (mỗi bản 60 giây, lặp không hở)
python scripts/am_thanh/hieu_ung.py    # hieu_ung.mp3 (36 tiếng nối tiếp) và am_thanh.json (vị trí từng tiếng)
```

- `nhac_cu.py`: đàn tranh, đàn nguyệt (dây gảy), sáo trúc, trống, trống đồng, phách, chuông, đồng xu, tiếng gỗ.
- Phát trong trò chơi: `public/app/audioBank.js`. Bảng `SAMPLE_MAP` nối tên hàm của `SoundFX` với tên tiếng. Chưa tải xong thì dùng tiếng bíp cũ.
- Làm lại tệp mp3 thì nâng `VER` trong `audioBank.js`, vì trình duyệt giữ bản cũ một ngày.
- Đầu `hieu_ung.mp3` có một xung mốc ở 0,1 giây để bù độ trễ của bộ giải mã. Không cắt bỏ.
