"""nhac_cu.py — mô phỏng nhạc cụ bằng toán (không dùng mẫu thu âm của ai): đàn tranh, đàn nguyệt, sáo trúc, trống, trống đồng,
phách, chuông, tiếng gỗ, tiếng đồng xu. Mỗi hàm trả về mảng float64 một kênh ở 44,1 kHz."""
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR = 44100
rng = np.random.default_rng(24122026)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def loc(x, lo=None, hi=None, bac=2):
    if lo and hi: s = butter(bac, [lo, hi], 'band', fs=SR, output='sos')
    elif lo: s = butter(bac, lo, 'high', fs=SR, output='sos')
    else: s = butter(bac, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)


def cong_huong(x, ds):
    """Thân đàn: cộng thêm vài vùng cộng hưởng (tần số, độ rộng, độ mạnh)."""
    y = x.copy()
    for f, bw, g in ds:
        r = np.exp(-np.pi * bw / SR); a = [1, -2 * r * np.cos(2 * np.pi * f / SR), r * r]
        y += g * lfilter([1 - r], a, x)
    return y


def day(f, dai, sang=0.5, tat=3.0, cho_gay=0.13, meo=None):
    """Dây gảy Karplus–Strong mở rộng. sang: độ sáng 0..1; tat: giây để giảm 60 dB; meo(t): độ nhấn rung theo nửa cung."""
    n = int(dai * SR); T = SR / f; b = 0.5 * (1 - sang) * 0.5
    N = int(T - b - 1); fr = T - b - N          # b: trễ của bộ lọc hai nhịp
    # trễ lẻ bằng nội suy Lagrange bậc 3
    d = fr + 0.0; h = np.ones(4)
    D = d
    for k in range(4):
        for m in range(4):
            if m != k: h[k] *= (D - m) / (k - m)
    g = 10 ** (-3 * T / SR / tat)
    vong = np.convolve(h, [1 - b, b]) * g
    a = np.zeros(N + len(vong)); a[0] = 1; a[N:N + len(vong)] -= vong
    L = int(T) + 1; ex = rng.uniform(-1, 1, L); ex -= ex.mean(); ex = lfilter([1 - 0.55 * (1 - sang)], [1, -0.55 * (1 - sang)], ex)
    x = np.zeros(n + SR // 10); x[:L] = ex; p = max(1, int(cho_gay * T)); x[p:p + L] -= 0.9 * ex   # chỗ gảy khử bớt hoạ âm
    y = lfilter([1], a, x)
    if meo is not None:
        t = np.arange(len(y)) / SR; w = np.cumsum(2 ** (meo(t) / 12)); w -= w[0]; y = np.interp(w, np.arange(len(y)), y, right=0)
    y = y[:n]; y[-min(n, 900):] *= np.linspace(1, 0, min(n, 900)); return y / (np.abs(y).max() + 1e-9)


def dan_tranh(m, dai=2.6, luc=0.8, nhan=0.0, rung=0.0, vuot=0.0):
    """nhan: nhấn dây lên bấy nhiêu nửa cung sau khi gảy; rung: biên độ rung; vuot: trượt từ nốt lệch vào."""
    f = hz(m)
    def meo(t): return vuot * np.exp(-t * 16) + nhan * np.clip((t - .16) / .13, 0, 1) + rung * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .22) / .3, 0, 1) * np.exp(-t * .9)
    y = day(f, dai, .62 + .3 * luc, min(4.2, 2.6 * (440 / f) ** .35), .09, meo if (nhan or rung or vuot) else None)
    y += .35 * day(f * 1.0016, dai, .8, 1.6, .07, meo if (nhan or rung or vuot) else None)
    gay = loc(rng.normal(0, 1, 900) * np.exp(-np.arange(900) / 90), 1800); y[:900] += .12 * luc * gay
    y = cong_huong(y, [(235, 60, 3.0), (430, 90, 2.0), (980, 160, 1.2), (2300, 400, .9)]); y = loc(y, 90)
    return luc * y / np.abs(y).max()


def dan_nguyet(m, dai=2.2, luc=0.7):
    y = day(hz(m), dai, .38, 2.4, .2); y = cong_huong(y, [(170, 60, 4), (330, 90, 2)]); return luc * y / np.abs(y).max()


def sao(m, dai, luc=0.5, tu=None, rung=.22, luyen=None):
    """Sáo trúc: hoạ âm + hơi thở. tu: nốt lướt vào; luyen: nốt lướt ra cuối câu."""
    n = int((dai + .12) * SR); t = np.arange(n) / SR; p = np.full(n, float(m))
    if tu is not None: p += (tu - m) * np.exp(-(t / .055) ** 1.6)
    if luyen is not None: p += (luyen - m) * np.clip((t - dai + .16) / .12, 0, 1)
    p += rung * np.sin(2 * np.pi * (5.1 + .3 * np.sin(t * 2)) * t) * np.clip((t - .28) / .35, 0, 1) + .03 * np.sin(2 * np.pi * 1.3 * t)
    ph = 2 * np.pi * np.cumsum(hz(p)) / SR; e = np.clip(t / .06, 0, 1) ** .8 * np.clip((dai + .1 - t) / .11, 0, 1); e *= .86 + .14 * np.sin(np.pi * np.clip(t / dai, 0, 1)) + .07 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .3) / .3, 0, 1)
    y = sum(a * np.sin(k * ph + .3 * k) * e ** (1 + .35 * k) for k, a in ((1, 1), (2, .34), (3, .20), (4, .07), (5, .05), (6, .02)))
    f = hz(m); hoi = loc(rng.normal(0, 1, n), f * .85, min(f * 2.6, 9000)) * .06 + loc(rng.normal(0, 1, n), 3200, 8000) * .018
    phu = loc(rng.normal(0, 1, n), f * 1.2, min(9000, f * 4)) * np.exp(-t / .028) * .35
    y = y * .8 + (hoi * e + phu); return luc * y / np.abs(y).max()


def trong(f0=78, dai=1.6, luc=.9, tat=.42, dui=.35):
    """Trống da: các kiểu dao động của mặt tròn, cao độ tụt nhẹ sau cú gõ."""
    n = int(dai * SR); t = np.arange(n) / SR; g = 1 + .32 * np.exp(-t / .028); y = 0
    for r, a, d in ((1, 1, 1), (1.593, .5, .55), (2.136, .3, .42), (2.296, .22, .4), (2.653, .16, .3), (2.918, .12, .28), (3.6, .07, .2)): y = y + a * np.sin(2 * np.pi * f0 * r * np.cumsum(g) / SR + r) * np.exp(-t / (tat * d))
    y += dui * loc(rng.normal(0, 1, n) * np.exp(-t / .009), 350, 3800) * 2.2; y *= np.clip(t / .0012, 0, 1); return luc * y / np.abs(y).max()


def trong_dong(f0=168, dai=4.5, luc=.8):
    """Trống đồng, cồng: phần âm lệch hoạ âm, từng cặp gần nhau tạo tiếng ngân dập dìu."""
    n = int(dai * SR); t = np.arange(n) / SR; y = 0
    for r, a, d in ((1, 1, 1.5), (1.005, .7, 1.4), (1.51, .55, 1.1), (1.98, .6, .95), (1.993, .4, .9), (2.44, .34, .7), (2.97, .3, .55), (3.62, .2, .4), (4.7, .14, .28), (6.1, .1, .16)): y = y + a * np.sin(2 * np.pi * f0 * r * t + 7 * r) * np.exp(-t / d) * np.clip(t / (.002 + .012 / r), 0, 1)
    y += .5 * loc(rng.normal(0, 1, n) * np.exp(-t / .006), 500, 5200); return luc * y / np.abs(y).max()


def go(f=1050, dai=.22, luc=.7, tat=.03, am=0.0):
    """Phách, mõ, gõ gỗ."""
    n = int(dai * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (tat * d)) for r, a, d in ((1, 1, 1), (2.41, .5, .5), (3.9, .22, .3))) + am * np.sin(2 * np.pi * f * .27 * t) * np.exp(-t / (tat * 2.2))
    y += .5 * loc(rng.normal(0, 1, n) * np.exp(-t / .0025), 900, 9000); y *= np.clip(t / .0006, 0, 1); return luc * y / np.abs(y).max()


def kim(f, ti=((1, 1, 1), (2.756, .6, .6), (5.404, .35, .35), (8.93, .16, .2)), tat=.5, dai=1.2, luc=.6, cham=.4):
    """Chuông nhỏ, đồng xu, bi thép: thanh, đĩa kim loại."""
    n = int(dai * SR); t = np.arange(n) / SR; y = 0
    for r, a, d in ti:
        if f * r < 19000: y = y + a * (np.sin(2 * np.pi * f * r * t) + .6 * np.sin(2 * np.pi * f * r * 1.0027 * t + 1)) * np.exp(-t / (tat * d))
    y += cham * loc(rng.normal(0, 1, n) * np.exp(-t / .0018), 2500, 15000); y *= np.clip(t / .0005, 0, 1); return luc * y / np.abs(y).max()


XU = ((1, 1, 1), (1.62, .8, .8), (2.31, .7, .6), (3.27, .5, .45), (4.4, .35, .3))
xu = lambda f=3150, luc=.6, tat=.085, dai=.45: kim(f, XU, tat, dai, luc, .5)


def on(dai, lo, hi, vao=.01, ra=None, luc=.5):
    """Nhiễu lọc dải: giấy, gió, vải, bụi."""
    n = int(dai * SR); t = np.arange(n) / SR; y = loc(rng.normal(0, 1, n), lo, hi) * np.clip(t / vao, 0, 1) * np.exp(-np.maximum(0, t - vao) / (ra or dai / 4)); return luc * y / np.abs(y).max()


def vang(giay=1.6, sang=5200, truoc=.012, hat=11):
    """Đáp ứng vang của căn phòng gỗ, hai kênh."""
    r = np.random.default_rng(hat); n = int(giay * SR); t = np.arange(n) / SR; o = []
    for _ in range(2):
        x = r.normal(0, 1, n) * np.exp(-t * 6.9 / giay); lo_ = loc(x, 180, sang); hi_ = loc(x * np.exp(-t * 5), 2500, 9000) * .4; y = lo_ + hi_
        for k in range(7): y[int(r.uniform(.006, .05) * SR)] += r.choice([-1, 1]) * .9 * (1 - k * .1) * 6
        o.append(np.concatenate([np.zeros(int(truoc * SR)), y]))
    o = np.array(o); return o / np.sqrt((o ** 2).sum(1, keepdims=True))


class Ban:
    """Bàn trộn hai kênh có đường gửi vang."""
    def __init__(s, dai): s.n = int(dai * SR); s.k = np.zeros((2, s.n)); s.g = np.zeros((2, s.n))
    def dat(s, t, y, luc=1., pan=0., gui=.25):
        i = max(0, int(t * SR))
        if i >= s.n: return
        y = y[:s.n - i] * luc; a = (pan + 1) * np.pi / 4; L = np.array([np.cos(a), np.sin(a)])[:, None] * y * 1.2
        s.k[:, i:i + len(y)] += L; s.g[:, i:i + len(y)] += L * gui
    def ra(s, ir): return s.k + np.array([fftconvolve(s.g[c], ir[c])[:s.n] for c in (0, 1)]) * 1.0


def nen(x, nguong=.5, ti=3.0):
    """Nén nhẹ để tiếng nhỏ vẫn nghe được trên loa điện thoại."""
    e = np.abs(x).max(0) if x.ndim > 1 else np.abs(x); e = lfilter([.0015], [1, -.9985], e) * 1.6 + 1e-6; g = np.where(e > nguong, (e / nguong) ** (1 / ti - 1), 1); return x * g


def ghi(p, x, kbps=96, ar=44100):
    """Ghi mp3 qua ffmpeg."""
    import subprocess
    x = np.atleast_2d(x); d = (np.clip(x.T, -1, 1) * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', str(x.shape[0]), '-i', '-', '-ar', str(ar), '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-map_metadata', '-1', '-fflags', '+bitexact', p], input=d, check=True)
