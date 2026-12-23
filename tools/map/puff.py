"""Картинки для взрывов: puff.png 1024 на 512, клетки 256 на 256 (4 в ряд).
0..3 клубы дыма (серые, цвет даёт игра), 4..5 огонь, 6 выброс земли, 7 клочья тумана. Всё посчитано здесь: облако из шума, свет сверху слева.
Запуск: python puff.py (около 20 с)"""
import numpy as np, os, sys
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); S = 256; Z = 128
def noise(g, shape, n):
    """плавный шум: случайная решётка n узлов, растянутая до shape"""
    a = g.random((n + 1,) * len(shape), dtype=np.float32)
    for ax, s in enumerate(shape):
        t = np.linspace(0, n, s, endpoint=False, dtype=np.float32); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); sh = [1] * len(shape); sh[ax] = s; f = f.reshape(sh)
        a = np.take(a, i, ax) * (1 - f) + np.take(a, i + 1, ax) * f
    return a
def billow(g, shape, n, k):
    o = 0; w = 1; t = 0
    for q in range(k): o = o + w * (1 - np.abs(noise(g, shape, n * 2 ** q) * 2 - 1) * 1.6); t += w; w *= .52
    return o / t
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def cloud(i):
    g = np.random.default_rng(40 + i); sh = (S, S, Z)
    y, x, z = np.meshgrid(np.linspace(1, -1, S, dtype=np.float32), np.linspace(-1, 1, S, dtype=np.float32), np.linspace(-1, 1, Z, dtype=np.float32), indexing="ij")
    # несколько шаров, слипшихся в клуб
    d = np.full(sh, -9, np.float32)
    for q in range(9): a = g.uniform(0, 6.28); r = g.uniform(.12, .4); c = (np.cos(a) * r, np.sin(a) * r, g.uniform(-.3, .3)); d = np.maximum(d, g.uniform(.3, .48) - np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2))
    b = billow(g, sh, 5, 4); dens = st(-.02, .16, d + (b - .42) * .42) * (1 - st(.8, .97, np.sqrt(x * x + y * y + z * z)))
    L = np.cumsum(dens, 0) / S * 2  # тень от света сверху
    side = np.cumsum(dens, 1) / S * 2; light = np.exp(-3.4 * (L * .75 + side * .4)); light = .16 + .84 * light + .1 * (b - .5)
    a = 1 - np.exp(-dens * (18 if i < 4 else 15) * 2 / Z); T = np.cumprod(1 - a, 2); T = np.concatenate([np.ones((S, S, 1), np.float32), T[..., :-1]], 2); w = a * T; al = w.sum(2)
    if i < 4: c = (w * light).sum(2) / (al + 1e-4); c = np.clip(c * 1.12, .05, 1); rgb = np.stack([c, c * .985, c * .97], -1)
    else:  # жар внутри, копоть снаружи
        n2 = noise(g, sh, 7); heat = np.clip(d * 2.3 + (n2 - .5) * 1.5 + .52, 0, 1.25); h = (w * heat).sum(2) / (al + 1e-4); sm = (w * light).sum(2) / (al + 1e-4) * .3
        K = [0, .22, .42, .62, .85, 1.25]; rgb = np.stack([np.interp(h, K, q) for q in ([.1, .3, .86, 1, 1, 1], [.08, .1, .3, .58, .84, .97], [.07, .05, .06, .14, .42, .8])], -1) * np.clip(.75 + sm[..., None] * 1.2, 0, 1.2)
    return i, np.concatenate([np.clip(rgb, 0, 1), np.clip(al, 0, 1)[..., None]], -1)
def dirt(i):
    """земля летит веером вверх из нижней середины: струи пыли и комья"""
    g = np.random.default_rng(9); y, x = np.meshgrid(np.linspace(1, 0, S), np.linspace(-1, 1, S), indexing="ij"); r = np.hypot(x, y) + 1e-4; an = np.arctan2(x, y)
    ray = noise(g, (S * 2,), 40)[np.clip(((an / 1.6 + 1) / 2 * (S * 2 - 1)), 0, S * 2 - 1).astype(int)] * .6 + noise(g, (S * 2,), 13)[np.clip(((an / 1.6 + 1) / 2 * (S * 2 - 1)), 0, S * 2 - 1).astype(int)] * .6
    f = noise(g, (S, S), 18) * .5 + noise(g, (S, S), 46) * .5; reach = .36 + .62 * ray * np.exp(-(an / .95) ** 2)
    al = st(.0, .34, (reach - r) / reach + (f - .5) * .8) * (1 - st(.85, .98, r)); c = .26 + .5 * f * (1 - .4 * r); rgb = np.stack([c, c * .86, c * .7], -1)
    for _ in range(420):  # комья
        a = g.normal(0, .5); q = g.uniform(.25, 1) * np.exp(-(a / .95) ** 2) * .96; cx, cy = np.sin(a) * q, np.cos(a) * q; s = g.uniform(.004, .02) * (1.2 - q * .6)
        px, py = int((cx + 1) / 2 * S), int((1 - cy) * S); m = max(1, int(s * S)); 
        if m < py < S - m and m < px < S - m: v = g.uniform(.1, .42); al[py - m // 2:py + m // 2 + 1, px - m // 2:px + m // 2 + 1] = 1; rgb[py - m // 2:py + m // 2 + 1, px - m // 2:px + m // 2 + 1] = (v, v * .84, v * .66)
    return i, np.concatenate([rgb, al[..., None]], -1)
def mist(i):
    g = np.random.default_rng(77); y, x = np.meshgrid(np.linspace(-1, 1, S), np.linspace(-1, 1, S), indexing="ij"); n = sum(noise(g, (S, S), 3 * 2 ** q) * .5 ** q for q in range(5)) / 1.94
    al = st(.2, .75, n * 1.35 * (1 - st(.25, .98, np.hypot(x * .98, y * 1.25)))) * .8; c = .84 + .16 * n; return i, np.stack([c, c, c, al], -1)
def one(i): return cloud(i) if i < 6 else dirt(i) if i == 6 else mist(i)
if __name__ == "__main__":
    out = np.zeros((512, 1024, 4))
    with Pool(4) as p:
        for i, c in p.imap_unordered(one, range(8)): out[i // 4 * S:(i // 4 + 1) * S, i % 4 * S:(i % 4 + 1) * S] = c
    im = Image.fromarray((out * 255).round().astype(np.uint8), "RGBA"); im.save(HERE + "/puff.png")
    bg = Image.new("RGB", im.size, (128, 150, 176)); bg.paste(im, (0, 0), im); bg.save(HERE + "/../../shots/puff.jpg", quality=90)
