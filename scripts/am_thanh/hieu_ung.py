"""hieu_ung.py — tiếng động trong ván chơi, xếp nối tiếp trong một tệp public/assets/audio/hieu_ung.mp3.
am_thanh.json ghi vị trí từng tiếng. Đầu tệp có một xung mốc để trình duyệt tự dò độ trễ của bộ giải mã mp3."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nhac_cu import *
RA = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/assets/audio')); os.makedirs(RA, exist_ok=True)
r = np.random.default_rng(3); IR = vang(.9)[0]
P = [55, 57, 60, 62, 64]; nc = lambda i: P[i % 5] + 12 * (i // 5)
def tron(dai, L, gui=.16):
    n = int(dai * SR); y = np.zeros(n)
    for t, x, g in L:
        i = int(t * SR); x = x[:max(0, n - i)]; y[i:i + len(x)] += x * g
    y = y + gui * fftconvolve(y, IR)[:n]; k = min(n, int(.12 * SR)); y[-k:] *= np.linspace(1, 0, k) ** 1.5; return y
S = {}
for i in range(7): S[f'buoc{i}'] = (tron(.75, [(0, go(620 + 25 * i, .14, .8, .016), .55), (.004, dan_tranh(nc(8 + i), .7, .8), .42)]), .5)
S['cham'] = (tron(.22, [(0, go(480, .2, .9, .02, .5), 1), (.003, go(900, .1, .5, .01), .3)], .1), .5)
S['bua'] = (tron(.8, [(0, go(330, .3, 1, .03, .8), 1), (.17, go(300, .4, 1, .038, .9), 1.15), (.17, trong(120, .4, .6, .1), .5)]), .8)
for i, f in enumerate((3150, 3480, 2870)): S[f'xu{i}'] = (tron(.42, [(0, xu(f, .8, .07), 1)], .1), .34)
S['xu_vao'] = (tron(1.0, [(d, xu(f, .8, a), g) for d, f, a, g in ((0, 2900, .06, .8), (.055, 3300, .07, .9), (.10, 3050, .06, .7), (.17, 3650, .09, 1), (.25, 3420, .16, .8))], .14), .5)
S['xu_ra'] = (tron(.8, [(0, xu(3100, .8, .06), .9), (.09, xu(2700, .8, .07), .8), (.2, xu(2350, .8, .1), .7), (.2, go(300, .2, .5, .02, .6), .4)], .12), .42)
S['tien'] = (tron(1.5, [(.035 * i + r.uniform(0, .015), xu(r.uniform(2500, 3900), .8, r.uniform(.04, .08)), r.uniform(.4, .9)) for i in range(13)] + [(.50, kim(2093, tat=.42, dai=1), .6), (.505, kim(3136, tat=.3, dai=.9), .35)], .14), .5)
S['quay'] = (tron(3.0, [(0, trong_dong(150, 3.0), 1), (0, trong(72, 1.2, .9, .3), .8), (.10, on(1.6, 500, 3200, .25, .5), .10)]), .75)
S['dup'] = (tron(2.6, [(0, trong_dong(196, 2.6), .7), (.02, trong(90, .9), .6)] + [(.08 + .075 * i, dan_tranh(nc(8 + j), 1.8, .8), .5) for i, j in enumerate((0, 2, 4, 5, 7, 9))] + [(.5, kim(1568, tat=.6, dai=1.6), .22)]), .75)
S['nho_dat'] = (tron(2.4, [(0, on(.9, 180, 1300, .2, .3), .30), (0, trong(64, 1.1, .8, .32), .55)] + [(.05 + .052 * i, dan_tranh(nc(5 + i), 1.8, .8), .24 + .016 * i) for i in range(11)]), .7)
S['xay'] = (tron(1.9, [(0, on(.5, 250, 2200, .05, .14), .35), (0, go(420, .2, .9, .02, .5), .6), (.13, go(520, .2, .9, .02, .5), .55), (.26, go(620, .2, .9, .02, .5), .6), (.40, trong(84, 1.2, 1, .3), .9), (.40, dan_tranh(nc(5), 1.4), .4), (.44, dan_tranh(nc(8), 1.4), .4), (.48, dan_tranh(nc(10), 1.4), .45)]), .75)
S['xay3'] = (tron(3.4, [(0, trong(76, 1.2), .7), (.16, trong(76, 1.2), .6), (.32, trong(76, 1.2), .8), (.48, trong_dong(174, 2.8), .75), (.48, trong(66, 1.4), .8)] + [(.5 + .07 * i, dan_tranh(nc(j), 2, .9), .42) for i, j in enumerate((5, 7, 8, 10, 12, 13, 15))] + [(1.0, sao(nc(15), 1.5, .8, tu=nc(13)), .28)]), .85)
S['thud'] = (tron(.7, [(0, trong(70, .7, 1, .16, .5), 1), (0, on(.35, 200, 1600, .004, .07), .4)]), .6)
S['bi_roi'] = (tron(1.0, [(0, kim(1480, tat=.28, dai=.9), .9), (.085, kim(1510, tat=.2, dai=.7), .45), (.15, kim(1500, tat=.15, dai=.5), .25)]), .5)
S['vach'] = (tron(.12, [(0, kim(2600, tat=.018, dai=.1, cham=.9), 1), (0, go(1500, .08, .6, .008), .6)], .06), .28)
S['chot'] = (tron(.3, [(0, kim(1950, tat=.05, dai=.25, cham=.9), 1), (0, go(1150, .1, .7, .01), .6)], .1), .45)
S['nay'] = (tron(.3, [(0, go(840, .2, .9, .02, .4), 1), (0, kim(2300, tat=.03, dai=.2), .4)], .1), .4)
S['lat_the'] = (tron(.8, [(0, on(.22, 1400, 9000, .05, .05), .7), (.13, on(.08, 1800, 12000, .002, .014), 1), (.16, dan_tranh(nc(12), .6), .4), (.21, dan_tranh(nc(14), .6), .42)]), .45)
S['tron_the'] = (tron(.75, [(.018 * i + (0 if i < 17 else .1), on(.03, 1700, 11000, .001, .007), .5 + .5 * np.sin(i / 17 * np.pi)) for i in range(30)] + [(.62, on(.07, 900, 7000, .002, .015), 1)], .08), .42)
S['qua_khoi_hanh'] = (tron(2.6, [(0, trong(82, 1), .8), (.18, trong(118, .8, .8, .2), .5), (.27, trong(118, .8, .8, .2), .5), (.36, trong(82, 1.1), .8)] + [(.36 + .06 * i, dan_tranh(nc(j), 1.8, .9), .42) for i, j in enumerate((5, 7, 8, 10, 12))] + [(.36, sao(nc(12), .28, .8), .26), (.64, sao(nc(13), .2, .8), .26), (.84, sao(nc(15), 1.0, .8, tu=nc(14)), .30)]), .75)
S['mua_dut'] = (tron(3.0, [(0, trong(66, 1.4), 1), (.22, trong(66, 1.4), .8), (.36, trong(66, 1.4), .8), (.5, trong_dong(130, 2.5), .9), (.5, dan_nguyet(43, 2), .6), (.56, dan_nguyet(50, 2), .5)]), .85)
S['bao'] = (tron(1.5, [(0, dan_nguyet(51, 1.3), .8), (.2, dan_nguyet(46, 1.3), .9), (.2, trong(70, .8, .8, .2), .5)]), .6)
S['den_luot'] = (tron(1.5, [(0, kim(1046.5, tat=.5, dai=1.2, cham=.1), .5), (.12, kim(1568, tat=.6, dai=1.3, cham=.1), .5)]), .35)
S['thang'] = (tron(6.4, [(t, trong(f, 1.2, 1, .3), g) for t, f, g in ((0, 74, 1), (.3, 110, .6), (.45, 110, .6), (.6, 74, 1), (.9, 110, .6), (1.05, 110, .6), (1.2, 74, 1), (2.4, 74, 1), (2.55, 74, .7), (2.7, 74, .8), (2.85, 74, .9), (3.0, 64, 1))] + [(1.2, trong_dong(174, 3.6), .5), (3.0, trong_dong(130, 3.4), .8)] + [(t, sao(nc(j), d, .9, tu=nc(j - 1) if i % 2 == 0 else None), .36) for i, (t, j, d) in enumerate(((.0, 10, .28), (.3, 12, .28), (.6, 13, .55), (1.2, 12, .28), (1.5, 13, .28), (1.8, 15, .55), (2.4, 14, .28), (2.7, 13, .28), (3.0, 15, 2.2)))] + [(3.0 + .055 * i, dan_tranh(nc(5 + i), 2.6), .34) for i in range(13)] + [(.6 * i, dan_tranh(nc(j), 2), .4) for i, j in enumerate((5, 8, 7, 10, 9))]), .9)
S['may_bay'] = (tron(2.6, [(0, (lambda t: loc(rng.normal(0, 1, len(t)), 90, 700) * np.sin(np.pi * t / 2.5) ** 1.4 * (1 + .35 * np.sin(2 * np.pi * (52 + 9 * np.sin(np.pi * t / 2.5)) * t)))(np.arange(int(2.5 * SR)) / SR), 1.4), (.2, on(2.1, 900, 5200, 1.0, .5), .25)], .1), .5)
S['tau_coi'] = (tron(1.6, [(d, sum(np.sin(2 * np.pi * f * np.arange(int(l * SR)) / SR + .15 * np.sin(2 * np.pi * 5 * np.arange(int(l * SR)) / SR)) for f in (311, 370, 466, 622)) * np.clip(np.arange(int(l * SR)) / SR / .04, 0, 1) * np.clip((l - np.arange(int(l * SR)) / SR) / .09, 0, 1) / 4, .8) for d, l in ((0, .32), (.42, .85))] + [(0, on(1.3, 1800, 8000, .1, .5), .14)], .25), .42)
S['nuoc'] = (tron(1.0, [(0, on(.9, 250, 1500, .16, .22), .9), (.12, on(.6, 900, 4200, .1, .16), .35)] + [(t, (lambda n: np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.arange(n) / n)) / SR) * np.exp(-np.arange(n) / SR / .03))(int(.12 * SR)), .22) for t, f in ((.2, 520), (.33, 700), (.47, 610))], .12), .45)
S['mo_man'] = (tron(6.0, [(0, trong_dong(130, 5.5), 1), (0, trong(62, 1.6), .8), (1.5, trong(74, 1.2), .35), (1.8, trong(74, 1.2), .4), (2.05, trong(74, 1.2), .45), (2.25, trong(74, 1.2), .5), (2.4, trong(74, 1.2), .6), (2.55, trong(62, 1.6), .9), (2.55, trong_dong(174, 3.4), .5)] + [(.9 + .07 * i, dan_tranh(nc(2 + i), 2.4), .16 + .012 * i) for i in range(15)] + [(2.55 + .3 * i, dan_tranh(nc(j), 2.6, .9, rung=.25), .42) for i, j in enumerate((10, 12, 13))] + [(2.6, sao(nc(10), .55, .8, tu=nc(8)), .30), (3.2, sao(nc(12), .55, .8), .30), (3.8, sao(nc(13), 1.7, .8, tu=nc(12)), .34)], .3), .9)
T = .5; L = []; J = {}; y0 = np.zeros(int(T * SR)); y0[int(.1 * SR):int(.1 * SR) + 24] = .95; L.append(y0)
for k, (y, muc) in S.items():
    y = nen(y / np.abs(y).max(), .6, 2.2); y = y / np.abs(y).max() * muc; J[k] = [round(T, 4), round(len(y) / SR, 4)]; L.append(y); L.append(np.zeros(int(.09 * SR))); T += len(y) / SR + int(.09 * SR) / SR
y = np.concatenate(L); ghi(RA + '/hieu_ung.mp3', y, 80); p = RA + '/am_thanh.json'; o = json.load(open(p)) if os.path.exists(p) else {}; o['mark'] = .1; o['sfx'] = J; json.dump(o, open(p, 'w'), separators=(',', ':')); print(round(len(y) / SR, 1), 's', os.path.getsize(RA + '/hieu_ung.mp3') // 1024, 'KB', len(J), 'tiếng')
