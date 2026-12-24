"""Рисунок кубиков для обломков и пробоин: та же текстура стены, что на целой модели, поверх неё швы кубиков 1 на 1 стад.
python tools/map/cubes.py -> art/cubes/*.png, потом python -I tools/gen/upload_images.py art/cubes и PYTHONUTF8=1 python tools/map/cubes.py ids -> tools/studio/cubes_ids.luau (его читает materials.luau)"""
import json, os, sys, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", ".."); O = os.path.join(R, "art", "cubes"); os.makedirs(O, exist_ok=True)
# имя: лист, верх и высота полосы в стадах, средний цвет (как kit.STRIP)
S = {"planks": (0, 0, 8, (143, 128, 111)), "painted": (0, 8, 8, (192, 188, 180)), "shingle": (0, 16, 8, (120, 111, 98)), "brick": (0, 24, 8, (126, 102, 91)), "plaster": (1, 0, 8, (208, 203, 195)), "concrete": (1, 8, 8, (170, 166, 158)),
     "masonry": (1, 16, 8, (131, 127, 119)), "sheet": (1, 24, 8, (150, 144, 139)), "tile": (2, 0, 8, (143, 107, 91)), "log": (2, 16, 4, (143, 119, 96)), "fabric": (2, 28, 4, (189, 183, 172)), "metal": (3, 8, 2, (203, 197, 193))}
if sys.argv[1:] == ["ids"]:
    d = json.load(open(O + "/ids.json")); p = R + "/tools/studio/materials.luau"; s = open(p, encoding="utf-8").read(); a = s.index("-- [номера"); b = s.index("-- конец номеров]")
    s = s[:a] + "-- [номера картинок, собрано tools/map/cubes.py ids\nlocal SKIN = {\n" + "".join(f'\t{n} = "{d[n]}",\n' for n in S) + "}\n" + f'local SEAM, DULL = "{d["seam"]}", "{d["dull"]}"\n' + s[b:]; open(p, "w", encoding="utf-8", newline="\n").write(s); print(len(d)); sys.exit()
N = 1024; P = 32; y, x = np.mgrid[0:N, 0:N]; g = np.random.default_rng(5)
fx, fy = np.minimum(x % P, P - 1 - x % P), np.minimum(y % P, P - 1 - y % P); e = np.minimum(fx, fy)  # до края кубика
seam = np.where(e < 1, .62, np.where(e < 2, .84, np.where(e < 3, .95, 1)))
lit = np.where((y % P < 4) & (e >= 1), 1.05, 1) * np.where((P - 1 - y % P < 4) & (e >= 1), .94, 1)
tone = np.repeat(np.repeat(1 + g.normal(0, .045, (32, 32)).clip(-.1, .1), P, 0), P, 1)  # соседние кубики чуть разные
for n, (sh, top, h, mean) in S.items():
    a = np.asarray(Image.open(f"{H}/tex{sh}.png").convert("RGB"), float)[top * P:(top + h) * P]
    im = np.concatenate([np.roll(a, k * 311, 1) for k in range(32 // h)], 0)
    q = im / np.array(mean); q = 1 + (q - 1) * .9; q = q * (seam * lit * tone)[..., None] * .85 * 255
    Image.fromarray(q.clip(0, 255).astype(np.uint8)).save(f"{O}/{n}.png")
k = 3.  # выпуклость: у края наклон наружу
nx = np.where(x % P < k, -(1 - x % P / k), np.where(P - 1 - x % P < k, 1 - (P - 1 - x % P) / k, 0)); ny = np.where(y % P < k, 1 - y % P / k, np.where(P - 1 - y % P < k, -(1 - (P - 1 - y % P) / k), 0))
v = np.dstack([nx * .8, ny * .8, np.ones_like(nx)]); v /= np.linalg.norm(v, axis=2, keepdims=True); Image.fromarray(((v + 1) * 127.5).astype(np.uint8)).save(O + "/seam.png")
Image.new("L", (64, 64), 225).convert("RGB").save(O + "/dull.png"); print("готово")
