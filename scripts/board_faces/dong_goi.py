"""Thêm vân giấy, nới mép từng ô rồi nén các tờ PNG của ve_mat_o.mjs thành WebP trong public/assets/board/,
đồng thời ghi bố cục ra public/app/boardFacesLayout.js.
python scripts/board_faces/dong_goi.py --anh <thư mục PNG>"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
SRC = sys.argv[sys.argv.index('--anh') + 1]; ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'public', 'assets', 'board'); os.makedirs(OUT, exist_ok=True)
L = json.load(open(f'{SRC}/bo_cuc.json', encoding='utf-8')); rng = np.random.default_rng(34)

def fibre(n):
    a = gaussian_filter(rng.standard_normal((n, n)), .7); a /= a.std()
    b = gaussian_filter(rng.standard_normal((n, n)), (.8, 7)) + gaussian_filter(rng.standard_normal((n, n)), (7, .8)); b /= b.std()
    c = gaussian_filter(rng.standard_normal((n, n)), 60); c /= c.std()
    return 1 + .007 * a + .008 * b + .013 * c

def bleed(a, rects, k=14):
    """Kéo dài điểm ảnh mép ô ra ngoài để ảnh thu nhỏ không lẫn màu ô bên cạnh."""
    for x, y, w, h in rects:
        x0, y0, x1, y1 = x + 1, y + 1, x + w - 1, y + h - 1; X0, Y0, X1, Y1 = max(0, x - k), max(0, y - k), min(a.shape[1], x + w + k), min(a.shape[0], y + h + k)
        a[y0:y1, X0:x0] = a[y0:y1, x0:x0 + 1]; a[y0:y1, x1:X1] = a[y0:y1, x1 - 1:x1]; a[Y0:y0, X0:X1] = a[y0:y0 + 1, X0:X1]; a[y1:Y1, X0:X1] = a[y1 - 1:y1, X0:X1]
    return a

for kind, name, small in (('edge', 'mat_o_canh', 2048), ('corner', 'mat_o_goc', 1024)):
    m = L[kind]; w, h = (m['w'], m['h']) if kind == 'edge' else (m['size'], m['size']); R = [(x, y, w, h) for x, y in m['tiles'].values()]
    im = np.asarray(Image.open(f'{SRC}/{kind}.png').convert('RGB')).astype(np.float32); g = np.asarray(Image.open(f'{SRC}/{kind}_vang.png').convert('L')).astype(np.float32)
    x = (im / 255) ** (1.3 if kind == 'edge' else 1.12); g0 = (x * [.3, .59, .11]).sum(2, keepdims=True)      # bù phần nắng phòng làm nhạt màu
    im = np.clip(g0 + (x - g0) * 1.16, 0, 1) * 255
    im = im * (fibre(im.shape[0]) ** (1.6 if kind == 'corner' else 1))[..., None]
    im = Image.fromarray(np.clip(bleed(im, R), 0, 255).astype('uint8')); g = Image.fromarray(bleed(g, R, 8).astype('uint8'))
    im.save(f'{OUT}/{name}.webp', quality=86, method=6); im.resize((small, small), Image.LANCZOS).save(f'{OUT}/{name}_nhe.webp', quality=82, method=6)
    g.resize((small, small), Image.LANCZOS).save(f'{OUT}/{name}_vang.webp', quality=78, method=6)
with open(f'{ROOT}/public/app/boardFacesLayout.js', 'w', encoding='utf-8') as f:
    f.write('/** Bố cục hai tờ ảnh mặt ô (public/assets/board). Sinh bởi scripts/board_faces/dong_goi.py, không sửa tay. */\nexport const FACE_LAYOUT = ' + json.dumps({'edge': L['edge'], 'corner': L['corner'], 'text': L['text']}, ensure_ascii=False, separators=(',', ':')) + ';\n')
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(f'{OUT}/{f}') // 1024, 'KB')
