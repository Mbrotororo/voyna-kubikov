"""Форсажное пламя: art/fx/plume.png (ядро с ромбами Маха), sheath.png (оболочка), burner.png (светящееся нутро сопла), haze.png. python tools/gen/flame.py"""
import os
import numpy as np
from PIL import Image, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/art/fx/"; rnd = np.random.default_rng(5)
W, H = 512, 128
u, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H * 2 - 1); a = np.abs(y)
def noise(w, h, sx, sy, seed):
    n = np.random.default_rng(seed).random((h, w)).astype(np.float32); im = Image.fromarray((n * 255).astype(np.uint8)); k = np.asarray(im.resize((max(w // sx, 2), max(h // sy, 2)), Image.BOX).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255; return (k - k.min()) / (k.max() - k.min())
st = .5 * noise(W, H, 64, 4, 1) + .3 * noise(W, H, 24, 3, 2) + .2 * noise(W, H, 90, 8, 3)
def ramp(t, stops):
    xs = [s[0] for s in stops]; return np.stack([np.interp(t, xs, [s[1][i] for s in stops]) for i in range(3)], -1)
def save(name, col, al): Image.fromarray((np.dstack([np.clip(col, 0, 255), np.clip(al, 0, 1) * 255])).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)).save(R + name + ".png")
# ядро: бело-жёлтое у сопла, дальше ромбы, каждый следующий бледнее и меньше
rad = .62 * (1 - u) ** .55 + .1; body = np.clip(1 - (a / rad) ** 2, 0, 1) ** 1.2 * np.exp(-u * 2.5) * (.62 + .5 * st)
dm = np.zeros_like(u)
for k in range(8):
    c = .055 + .098 * k * (1 - .012 * k); s = .046 * (1 - .035 * k); w_ = .5 * (1 - .085 * k); amp = 1.25 * .8 ** k
    f = np.clip((u - c) / s, -1, 1); edge = np.where(f < 0, 1 + f, (1 - f)) ; dm = np.maximum(dm, .85 * amp * np.clip((edge - a / w_) * 1.5, 0, 1) ** 1.6)
    dm = np.maximum(dm, .7 * amp * np.exp(-((u - c) / (s * .42)) ** 2) * np.exp(-(a / (w_ * .5)) ** 2))
al = np.clip(1.7 * body + dm * np.clip(1.15 - u, 0, 1), 0, 1); fade = np.clip((1 - a) / .12, 0, 1) * np.clip((1 - u) / .2, 0, 1); al *= fade
col = ramp(np.clip(al * .8 + (1 - u) * .25, 0, 1), [(0, (150, 92, 190)), (.16, (238, 96, 70)), (.36, (255, 112, 30)), (.6, (255, 158, 52)), (.82, (255, 212, 124)), (1, (255, 242, 204))]); save("plume", col, al)
# оболочка: рыжая у сопла, лиловая к хвосту, рваные струи
rad = .97 * (1 - u) ** .38 * (1 - .06 * st); sh = np.clip(1 - (a / np.maximum(rad, .02)) ** 2.4, 0, 1); rim = np.exp(-((a / np.maximum(rad, .02) - .78) / .2) ** 2)
al = 1.7 * sh * (.34 + .4 * rim) * np.exp(-u * 2.2) * (.35 + 1.0 * st) * np.clip((1 - u) / .3, 0, 1) * np.clip((1 - a) / .08, 0, 1)
col = ramp(u, [(0, (255, 122, 34)), (.25, (255, 92, 28)), (.5, (226, 84, 84)), (.78, (140, 96, 200)), (1, (110, 100, 220))]); save("sheath", col, al)
# нутро сопла: кольца стабилизаторов, лучи, белый жар в середине
N = 256; X, Y = np.meshgrid((np.arange(N) + .5) / N * 2 - 1, (np.arange(N) + .5) / N * 2 - 1); r = np.hypot(X, Y); t = np.arctan2(Y, X)
ray = .5 + .5 * np.cos(t * 24); ray2 = .5 + .5 * np.cos(t * 9 + 1.3); n = noise(N, N, 10, 10, 9)
v = np.exp(-(r / .36) ** 2) * .95 + .75 * np.exp(-((r - .5) / .07) ** 2) * (.7 + .3 * ray) + .6 * np.exp(-((r - .74) / .06) ** 2) * (.6 + .4 * ray2) + .32 * np.clip(1 - r, 0, 1) ** .4 * (.6 + .5 * n); v *= np.clip((.98 - r) / .1, 0, 1)
col = ramp(np.clip(v, 0, 1), [(0, (150, 34, 8)), (.3, (240, 92, 24)), (.55, (255, 160, 62)), (.8, (255, 220, 150)), (1, (255, 250, 232))]); save("burner", col, np.clip(v * 1.15, 0, 1))
# мягкий ромб-диск для вида сзади
v = np.exp(-(r / .34) ** 2) * .9 + .35 * np.exp(-((r - .55) / .16) ** 2); v *= np.clip((.96 - r) / .3, 0, 1); col = ramp(np.clip(v, 0, 1), [(0, (150, 70, 160)), (.3, (255, 112, 52)), (.65, (255, 190, 110)), (1, (255, 244, 214))]); save("shock", col, v)
bg = Image.new("RGB", (1100, 560), (92, 150, 196)); b = np.asarray(bg).astype(np.float32).copy()
def add(im, x, y_, w, h, k=1.0, e=.3): q = np.asarray(im.resize((w, h))).astype(np.float32); al = q[:, :, 3:] / 255 * k; o = b[y_:y_ + h, x:x + w]; b[y_:y_ + h, x:x + w] = np.minimum(o * (1 - al * (1 - e)) + q[:, :, :3] * al, 255)   # e: LightEmission
L = lambda n: Image.open(R + n + ".png")
add(L("sheath"), 40, 30, 700, 130); add(L("plume"), 40, 45, 640, 100); add(L("plume"), 40, 230, 640, 100); add(L("sheath"), 40, 370, 640, 130); add(L("burner"), 800, 30, 220, 220); add(L("shock"), 800, 290, 220, 220)
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(R + "../../shots/_flame.jpg", quality=92)

# номера картинок для игры: src/shared/AirArt.luau (после tools/gen/upload_images.py art/fx)
import json
ids = json.load(open(R + "ids.json")); names = ("plume", "sheath", "burner", "shock"); have = [n for n in names if n in ids]
if len(have) == len(names): open(R + "../../src/shared/AirArt.luau", "w", encoding="utf-8", newline="\n").write("-- Пишет tools/gen/flame.py: картинки форсажного пламени.\nreturn { " + ", ".join("%s = %s" % (n, ids[n].replace("rbxassetid://", "")) for n in have) + " }\n")
