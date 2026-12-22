"""Картинки эффектов: вспышка выстрела, кровь, след пули, копоть. python -I tools/gen/fx.py -> art/fx/*.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
O = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "fx"); N = 512
yy, xx = np.mgrid[0:N, 0:N]; X, Y = (xx - N / 2) / (N / 2), (yy - N / 2) / (N / 2); R, A = np.hypot(X, Y), np.arctan2(Y, X)
def save(n, a, rgb): im = np.dstack([np.clip(c, 0, 255) for c in rgb] + [np.clip(a, 0, 1) * 255]).astype(np.uint8); Image.fromarray(im, "RGBA").resize((256, 256), Image.LANCZOS).save("%s/%s.png" % (O, n))
def noise(seed, k):
    r = np.random.default_rng(seed); s = np.zeros((N, N)); w = 1
    for o in range(4): g = r.random((k * 2 ** o + 1,) * 2) * 255; s += np.asarray(Image.fromarray(g.astype(np.uint8)).resize((N, N), Image.BICUBIC), float) / 255 * w; w *= .5
    return s / 1.875
# вспышка: рваная звезда из языков пламени
for n, seed, k in (("flash1", 3, 5), ("flash2", 9, 6)):
    q = random.Random(seed); L = np.zeros((N, N))
    for i in range(k * 2):
        a = 2 * math.pi * i / (k * 2) + q.uniform(-.2, .2); l = q.uniform(.75, .98) if i % 2 == 0 else q.uniform(.4, .62); d = np.abs((A - a + math.pi) % (2 * math.pi) - math.pi); L = np.maximum(L, np.clip(1 - R / l, 0, 1) ** .7 * np.exp(-(d / (.2 if i % 2 == 0 else .3)) ** 2 * (1 + R * 3)))
    L = np.clip(L * (.65 + .7 * noise(seed, 9)) + np.exp(-(R / .2) ** 2) * 1.2, 0, 1.3); save(n, L ** 1.1, (255 * np.ones_like(L), 150 + 110 * L, 40 + 200 * L ** 2.2))
# кровь: капля и кляксы
def splat(seed, n, big):
    q = random.Random(seed); im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); c = N / 2; k = 40; P = []
    ph = [(q.uniform(0, 6.28), q.randint(2, 9), q.uniform(.02, .09)) for _ in range(7)]
    for i in range(180): a = 2 * math.pi * i / 180; r = big * (1 + sum(m * math.sin(f * a + p) for p, f, m in ph)); P.append((c + r * math.cos(a) * N / 2, c + r * math.sin(a) * N / 2))
    d.polygon(P, fill=255)
    for _ in range(n):
        a = q.uniform(0, 6.28); r = big * q.uniform(1.0, 2.0) ** 1.1; s = q.uniform(4, 20) * (1.4 - r * .8); x, y = c + r * math.cos(a) * N / 2, c + r * math.sin(a) * N / 2
        for t in range(9): u = t / 8; w = s * (1 - u * .75); xx_, yy_ = x - math.cos(a) * u * s * 3.2, y - math.sin(a) * u * s * 3.2; d.ellipse((xx_ - w, yy_ - w, xx_ + w, yy_ + w), fill=255)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)), float) / 255; e = np.asarray(im.filter(ImageFilter.GaussianBlur(15)), float) / 255; h = noise(seed, 7); dark = .62 + .5 * h - .3 * np.clip(e - .6, 0, 1)
    return m, (128 * dark + 10, 10 * dark, 9 * dark)
for i, (sd, n, b) in enumerate(((5, 22, .34), (11, 34, .27), (23, 16, .42))): save("blood%d" % (i + 1), *splat(sd, n, b))
a = np.clip((.62 - np.hypot(X * 1.5, Y * .9 + .25 * X ** 2)) * 6, 0, 1); save("drop", a, (150 - 60 * R, 12 * np.ones_like(R), 10 * np.ones_like(R)))
# след пули: выбитый квадратный кубик со сколами, вокруг светлая крошка
sq = np.maximum(np.abs(X), np.abs(Y)); h = noise(31, 12); core = np.clip((.3 + .1 * (h - .5) - sq) * 26, 0, 1); rim = np.clip((.52 + .5 * (h - .5) - sq) * 7, 0, 1); lit = np.clip((X + Y) * 2.4, -1, 1) * np.clip(1 - np.abs(sq - .3) * 12, 0, 1); save("hole", np.maximum(core, rim * .55), tuple((200 * (1 - core) + 34 * core) * (.8 + .4 * h) + 60 * lit for _ in range(3)))
h = noise(8, 6); save("soot", np.clip((1 - R) * 1.6, 0, 1) ** 1.4 * (.35 + .9 * h) * .85, tuple(np.full_like(R, 22) for _ in range(3)))
g = np.clip(1 - R, 0, 1) ** 2; save("glow", g, tuple(np.full_like(R, 255) for _ in range(3)))
print(sorted(os.listdir(O)))
