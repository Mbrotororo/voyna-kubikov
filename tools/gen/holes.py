"""Пробоины на технике: чёрная дыра, внутри видны кубики, вокруг содранная до металла краска, царапины и копоть.
python -I tools/gen/holes.py [просмотр.jpg] -> art/fx/h_*.png. Потом: upload_many.py art/fx, tools/guns/data.py"""
import math, os, sys
import numpy as np
from PIL import Image, ImageFilter
O = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "fx"); N = 640
yy, xx = np.mgrid[0:N, 0:N]; X, Y = (xx + .5 - N / 2) / (N / 2), (yy + .5 - N / 2) / (N / 2); R, A = np.hypot(X, Y), np.arctan2(Y, X)
def noise(seed, k, oct=5):
    r = np.random.default_rng(seed); s = np.zeros((N, N)); w = 1; t = 0
    for o in range(oct):
        g = r.random((k * 2 ** o + 1,) * 2) * 255; s += np.asarray(Image.fromarray(g.astype(np.uint8)).resize((N, N), Image.BICUBIC), float) / 255 * w; t += w; w *= .55
    return s / t
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float) / 255
def rays(seed, k, sharp): # лучи от центра: 0..1 по углу
    r = np.random.default_rng(seed); s = sum(m * np.cos(n * A + p) for n, p, m in zip(r.integers(3, k, 9), r.random(9) * 6.28, r.uniform(.3, 1, 9)))
    s = (s - s.min()) / (s.max() - s.min()); return s ** sharp
def ang(seed, n, amp): # рваный край: радиус в зависимости от угла, ступеньками
    r = np.random.default_rng(seed); v = 1 + (r.random(n) - .5) * 2 * amp; t = (A / (2 * math.pi) % 1) * n; i = t.astype(int) % n; f = t - np.floor(t); f = f * f * (3 - 2 * f)
    return v[i] * (1 - f) + v[(i + 1) % n] * f
def cavity(seed, rad, cell, deep): # яма из кубиков, взгляд чуть с перспективой: видно стенки. Отдаёт яркость и маску дыры
    r = np.random.default_rng(seed); M = 41; h = r.random((M, M)); g = (np.arange(M) - M // 2) * cell; gx, gy = np.meshgrid(g, g); d = np.hypot(gx, gy) / rad
    dep = np.where(d < .82 + .34 * h, np.maximum(1, np.round((deep * (1 - d ** 2.2 * .8) + h * 2.2))), 0) # глубина ямы в кубиках
    P = lambda a: np.clip(np.floor(a / cell + .5).astype(int) + M // 2, 0, M - 1)
    lum = np.zeros((N, N)); done = np.zeros((N, N), bool); inside = dep[P(Y), P(X)] > 0; done |= ~inside; st = .12; px, py = X.copy(), Y.copy()
    for k in range(int(deep * 1.5 / st) + 20):
        z = k * st; q = .042 * z * cell / .07; nx, ny = X * (1 - q), Y * (1 - q); ix, iy = P(nx), P(ny); dd = dep[iy, ix]
        hit = ~done & (dd < z)
        if hit.any():
            floor = dd > z - st * 1.6; wall = np.where(np.abs(nx - px) * 0 + (P(ny) != P(py)), np.where(Y > 0, 1.25, .42), .75)
            s = np.where(floor, .8, wall) * np.exp(-z * .20) * (.75 + .5 * h[iy, ix])
            fx, fy = np.abs(nx / cell + .5 - np.floor(nx / cell + .5) - .5), np.abs(ny / cell + .5 - np.floor(ny / cell + .5) - .5)
            s = np.where(floor & (np.maximum(fx, fy) > .44), s * .55, s); lum[hit] = s[hit]; done |= hit
        px, py = nx, ny
        if done.all(): break
    return lum, inside
def out(name, rgb, a, S):
    im = np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8); im = Image.fromarray(im, "RGBA").resize((S, S), Image.LANCZOS); im.save(os.path.join(O, name + ".png")); return im
def hole(name, seed, rad, cell, deep, lip, soot, scratch, S=256):
    lum, ins = cavity(seed, rad, cell, deep); lum = lum * np.clip(1.15 - deep * .055, .6, 1); n1, n2 = noise(seed + 1, 7), noise(seed + 2, 24, 4); ed = ang(seed + 3, 17, .22)
    bare = np.clip((rad * (1.05 + lip * ed * (.55 + n1)) - R) * 26, 0, 1) # голый металл вокруг дыры
    flake = np.clip((n2 - .60) * 9, 0, 1) * np.clip(1 - (R - rad) / (rad * 2.1), 0, 1) # отлетевшая краска
    line = rays(seed + 4, 31, 5) * np.clip(1 - (R - rad) / (rad * 2.6), 0, 1) * np.clip((n2 - .32) * 3, 0, 1) * scratch
    black = np.clip(soot * np.clip(1 - (R - rad * .8) / (1 - rad * .8), 0, 1) ** 1.35 * (.35 + .95 * n1) * (.65 + .6 * rays(seed + 5, 19, 1.3)), 0, .93) * np.clip((1 - R) * 7, 0, 1)
    metal = np.maximum(np.maximum(bare, flake * .8), line * .9); steel = 104 + 96 * (n2 - .3) + 62 * (rays(seed + 7, 60, 1) - .4) + 34 * np.clip(-(X + Y * 1.4) / np.maximum(R, .05) * .5, -1, 1) # свет сверху слева
    steel *= np.clip((R - rad * .86) / (rad * .34), .25, 1) # у самого края обгорел
    a = 1 - (1 - metal) * (1 - black); c = np.dstack([steel * k for k in (1.0, .975, .93)]) * metal[..., None] * (1 - .55 * black[..., None]) / np.maximum(a, .01)[..., None] + np.array([15, 13, 12]) * (1 - metal[..., None])
    m = blur(ins.astype(float), .9)[..., None]; pit = np.dstack([lum * k for k in (118, 104, 92)]) + np.array([7, 6, 6]); c = c * (1 - m) + pit * m; a = np.maximum(a, m[..., 0])
    return out(name, c, a, S)
L = [hole("h_gun1", 3, .19, .075, 3, .8, .30, .9, 128), hole("h_gun2", 8, .17, .07, 3, 1.0, .25, 1.0, 128), hole("h_auto1", 14, .27, .078, 5, .75, .70, .9), hole("h_auto2", 27, .25, .072, 5, .9, .75, .8), hole("h_ap1", 31, .30, .062, 8, .55, .95, .85, 512), hole("h_ap2", 46, .28, .06, 8, .7, .95, 1.0, 512)]
# не пробил: выбоина, краска содрана до металла
def scar(name, seed):
    n1, n2 = noise(seed, 8), noise(seed + 1, 26, 4); ed = ang(seed + 2, 15, .3); r = R / ed; pit = np.clip((.22 - r) * 9, 0, 1); bare = np.clip((.36 + .16 * n1 - r) * 16, 0, 1); line = rays(seed + 3, 27, 6) * np.clip(1 - R / .8, 0, 1); fl = np.clip((n2 - .6) * 9, 0, 1) * np.clip(1 - R / .7, 0, 1)
    m = np.maximum(np.maximum(bare, line * .8), fl * .8); so = np.clip(.55 * np.clip(1 - R, 0, 1) ** 1.2 * (.4 + n1), 0, .8); st = (126 + 90 * (n2 - .3)) * (1 - .62 * pit * (.85 - .5 * np.clip(Y / .2, -.7, 1))); a = 1 - (1 - m) * (1 - so)
    return out(name, np.dstack([st * k for k in (1, .98, .94)]) * m[..., None] + np.array([16, 14, 13]) * (1 - m[..., None]), a, 256)
L.append(scar("h_no", 61))
# раскалённый край: остывает за несколько секунд
g = np.exp(-((R - .30 * ang(34, 17, .12)) / .055) ** 2) * (.6 + .6 * noise(70, 12)); g2 = np.exp(-((R - .3) / .16) ** 2) * .35
L.append(out("h_hot", np.dstack([np.full_like(R, 255), 120 + 110 * g, 30 + 90 * g ** 2]), np.clip(g + g2, 0, 1) * np.clip((1 - R) * 5, 0, 1), 256))
if len(sys.argv) > 1:
    v = Image.new("RGB", (1640, 840), (96, 108, 78)); v.paste((186, 160, 116), (820, 0, 1640, 840))
    for i, im in enumerate(L): im = im.resize((400, 400), Image.LANCZOS); v.paste(im, (i % 4 * 410 + 5, i // 4 * 415 + 5), im)
    v.save(sys.argv[1], quality=92)
