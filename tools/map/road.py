"""Полотно дорог: road_forest.png (накатанная грунтовка с колеями), road_winter.png (снег, в колеях асфальт), road_desert.png (старый асфальт под песком).
512 на 512, поперёк вся ширина с рваной обочиной, вдоль 48 стадов без шва. Запуск: python road.py (около 3 с)"""
import numpy as np, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); S = 512; st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(g, nx, ny):
    """плавный шум, вдоль дороги (y) повторяется"""
    a = g.random((ny, nx + 1)); a = np.concatenate([a, a[:1]]); y, x = np.linspace(0, ny, S, endpoint=False), np.linspace(0, nx, S, endpoint=False); i, j = y.astype(int), x.astype(int); f, h = y - i, x - j; f, h = (f * f * (3 - 2 * f))[:, None], h * h * (3 - 2 * h)
    return (a[i][:, j] * (1 - h) + a[i][:, j + 1] * h) * (1 - f) + (a[i + 1][:, j] * (1 - h) + a[i + 1][:, j + 1] * h) * f
def fbm(g, n, k=5): return sum(noise(g, n * 2 ** q, n * 2 ** q) * .5 ** q for q in range(k)) / sum(.5 ** q for q in range(k))
def cracks(g, n):
    """трещины: границы ячеек вокруг случайных точек"""
    c = [(i + g.uniform(.1, .9), j + g.uniform(.1, .9)) for i in range(n) for j in range(n)]; y, x = np.meshgrid(np.arange(S) / S * n, np.arange(S) / S * n, indexing="ij"); w = (fbm(g, 6) - .5) * .9; y = y + w; x = x + w[::-1]; a = np.full((S, S), 9.); b = a.copy()
    for cy, cx in c:
        d = np.hypot((y - cy + n / 2) % n - n / 2, x - cx); b = np.where(d < a, a, np.minimum(b, d)); a = np.minimum(a, d)
    return b - a
def stones(g, n, r):
    """камешки: светлый верх, тёмный низ. Возвращает маску и свет"""
    m, l = np.zeros((S, S)), np.zeros((S, S)); Y, X = np.meshgrid(np.arange(-8, 9), np.arange(-8, 9), indexing="ij")
    for _ in range(n):
        cy, cx, q, e = g.integers(S), g.integers(9, S - 9), g.uniform(*r), g.uniform(.7, 1.3); d = np.hypot(Y * e, X / e) / q; on = d < 1; yy, xx = (cy + Y) % S, cx + X; m[yy[on], xx[on]] = 1; l[yy[on], xx[on]] = (-(Y + X) / q * .3)[on] + g.uniform(-.1, .15)
    return m, l
mix = lambda a, b, t: a * (1 - t[..., None]) + np.array(b, float) * t[..., None]
Y, X = np.meshgrid(np.arange(S) / S, np.linspace(-1, 1, S), indexing="ij")
def make(kind, seed):
    g = np.random.default_rng(seed); big, mid, fine = fbm(g, 3), fbm(g, 9), fbm(g, 40, 3); sway = (noise(g, 1, 3) - .5) * .09; x = X + sway; ax = np.abs(x)
    rut = np.exp(-((ax - .33) / .085) ** 2) * (.7 + .6 * mid); rut = np.clip(rut, 0, 1); lug = .5 + .5 * np.sin((Y * 64 + ax * 9) * 2 * np.pi); edge = ax + (big - .5) * .34 + (mid - .5) * .36 + (fine - .5) * .16; a = 1 - st(.80, .84, edge)
    grain = (fine - .5) * .5 + (g.random((S, S)) - .5) * .16
    if kind == "forest":
        c = mix(np.ones((S, S, 3)) * (118, 97, 70), (92, 74, 53), st(.35, .7, mid)); c = mix(c, (134, 116, 88), st(.55, .8, big) * .6); c = mix(c, (64, 50, 37), rut * .85); c = mix(c, (50, 40, 31), rut * st(.6, .9, lug) * .45)
        wet = rut * st(.55, .68, big); c = mix(c, (58, 60, 58), wet * .8)  # лужи в колеях
        gr = st(.5, .62, fine * .55 + mid * .45 + .1 * np.exp(-(x / .13) ** 2)) * np.exp(-(x / .17) ** 2) + st(.5, .6, fine) * st(.6, .8, ax) * .9; gr = np.clip(gr, 0, 1); c = mix(c, (92, 100, 50), gr * .9); c = c * (1 + grain * (.7 + gr * .7))[..., None]; m, l = stones(g, 420, (1.2, 3.4)); c = np.where(m[..., None] > 0, (np.array((132, 122, 106)) * (1 + l)[..., None]), c)
    elif kind == "winter":
        c = np.ones((S, S, 3)) * (228, 234, 242) * (1 + (mid - .5) * .16)[..., None]; bare = np.clip(rut * 1.25 + st(.56, .74, big) * .7 - st(.55, .75, ax) - (fine - .5) * 1.1, 0, 1); bare = st(.35, .62, bare); c = mix(c, (176, 186, 200), rut * .7); c = mix(c, (86, 90, 98), bare * .92); c = mix(c, (150, 160, 176), rut * st(.6, .9, lug) * (1 - bare) * .6); c = c * (1 + grain * .3)[..., None]
        m, l = stones(g, 160, (1.1, 2.4)); c = np.where(m[..., None] > 0, (np.array((120, 118, 118)) * (1 + l)[..., None]), c)
    else:
        c = np.ones((S, S, 3)) * (112, 103, 92) * (1 + (mid - .5) * .3)[..., None]; c = mix(c, (84, 77, 70), rut * .5); patch = (np.abs((Y - .3) % 1) < .16) & (np.abs(x + .3) < .2); c = np.where(patch[..., None], c * .72, c); k = cracks(g, 7); c = mix(c, (52, 45, 38), (1 - st(.012, .045, k)) * st(.35, .6, big + .1)); k = cracks(g, 20); c = mix(c, (62, 54, 46), (1 - st(.01, .06, k)) * st(.5, .62, mid) * .8)
        dash = (np.abs(x) < .022) & (Y % .5 < .3) & (fine > .43); c = np.where(dash[..., None], c * .35 + np.array((206, 176, 96)) * .6, c); sand = np.clip(st(.52, .72, big * .6 + mid * .4 + st(.45, .8, ax) * .34 - rut * .12) + st(.62, .78, edge), 0, 1); c = mix(c, (206, 170, 118), sand * .92); c = c * (1 + grain * .6)[..., None]; m, l = stones(g, 220, (1.1, 2.8)); c = np.where(m[..., None] > 0, (np.array((168, 138, 102)) * (1 + l)[..., None]), c)
    o = np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8); Image.fromarray(o, "RGBA").save(f"{HERE}/road_{kind}.png"); return o
if __name__ == "__main__":
    L = [make(k, i + 5) for i, k in enumerate(("forest", "winter", "desert"))]; bg = [(96, 108, 60), (230, 236, 244), (212, 180, 130)]
    sh = [Image.alpha_composite(Image.new("RGBA", (S, S), b + (255,)), Image.fromarray(o, "RGBA")) for o, b in zip(L, bg)]; w = Image.new("RGB", (S * 3 + 20, S)); [w.paste(q.convert("RGB"), (i * (S + 10), 0)) for i, q in enumerate(sh)]; w.save(HERE + "/../../shots/road.jpg", quality=90)
