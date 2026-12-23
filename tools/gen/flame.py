"""Форсажное пламя: art/fx/halo.png (кольца и клубы струи), nozzle.png (светящееся нутро сопла), с буквой b: синие. python tools/gen/flame.py"""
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
# кольцо поперёк струи: белое, цвет даёт игра. Мягкая середина, светлый ободок
N = 256; X, Y = np.meshgrid((np.arange(N) + .5) / N * 2 - 1, (np.arange(N) + .5) / N * 2 - 1); r = np.hypot(X, Y)
save("halo", np.full((N, N, 3), 255.), (.5 * np.clip((.95 - r) / .4, 0, 1) ** .8 + .3 * np.exp(-((r - .6) / .17) ** 2)) * np.clip((.98 - r) / .22, 0, 1))
# нутро сопла: рыжие стенки, светлое кольцо стабилизатора с рисками, золотая решётка внутри
N = 256; X, Y = np.meshgrid((np.arange(N) + .5) / N * 2 - 1, (np.arange(N) + .5) / N * 2 - 1); r = np.hypot(X, Y); t = np.arctan2(Y, X); n = noise(N, N, 9, 9, 9)
def inside(name, wall, gold, white, edge):
    wall, gold, white, edge = (np.array(q, np.float32) for q in (wall, gold, white, edge))
    c = wall + (edge - wall) * np.clip((r - .62) / .3, 0, 1)[..., None]                                       # стенка темнеет к краю
    tick = .5 + .5 * np.sign(np.cos(t * 36)); g = np.clip(1 - np.abs(r - .57) / .06, 0, 1) ** .6
    c += (white - c) * (g * (.72 + .28 * tick))[..., None]                                                    # кольцо с рисками
    inn = np.clip((.52 - r) / .03, 0, 1); lines = .5 + .5 * np.cos(r * 2 * np.pi / .13); rays = .5 + .5 * np.cos(t * 12)
    d = gold * (.80 + .2 * lines + .1 * rays * (r > .16) + .16 * (n - .5))[..., None]; d += (white - d) * (np.exp(-(r / .2) ** 2) * .5)[..., None]
    c += (d - c) * inn[..., None]; save(name, c, np.clip((.97 - r) / .16, 0, 1) ** .8 * np.where(r < .62, .96, .9))
inside("nozzle", (232, 118, 54), (250, 186, 92), (255, 240, 204), (120, 42, 22)); inside("nozzleb", (54, 92, 240), (96, 146, 255), (226, 240, 255), (18, 28, 110))
bg = Image.new("RGB", (1100, 560), (92, 150, 196)); b = np.asarray(bg).astype(np.float32).copy()
def add(im, x, y_, w, h, k=1.0, e=.15): q = np.asarray(im.resize((w, h))).astype(np.float32); al = q[:, :, 3:] / 255 * k; o = b[y_:y_ + h, x:x + w]; b[y_:y_ + h, x:x + w] = np.minimum(o * (1 - al * (1 - e)) + q[:, :, :3] * al, 255)   # e: LightEmission
L = lambda n: Image.open(R + n + ".png")
b[280:] = (96, 104, 92); add(L("halo"), 200, 160, 220, 220); [add(L(q), 800, y_, 220, 220) for q, y_ in (("nozzle", 30), ("nozzleb", 300))]
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(R + "../../shots/_flame.jpg", quality=92)

# номера картинок для игры: src/shared/AirArt.luau (после tools/gen/upload_images.py art/fx)
import json
ids = json.load(open(R + "ids.json")); names = ("halo", "nozzle", "nozzleb"); have = [n for n in names if n in ids]
if len(have) == len(names): open(R + "../../src/shared/AirArt.luau", "w", encoding="utf-8", newline="\n").write("-- Пишет tools/gen/flame.py: картинки форсажного пламени.\nreturn { " + ", ".join("%s = %s" % (n, ids[n].replace("rbxassetid://", "")) for n in have) + " }\n")
