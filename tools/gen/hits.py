"""Картинки попаданий пуль: выброс земли, облако пыли, след на земле, искра. python -I tools/gen/hits.py [просмотр.png] -> art/fx/*.png
Почти белые: цвет земли, стены или дерева даёт игра."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
O = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "fx"); N = 768
yy, xx = np.mgrid[0:N, 0:N]; X, Y = (xx + .5 - N / 2) / (N / 2), (yy + .5 - N / 2) / (N / 2); R, A = np.hypot(X, Y), np.arctan2(Y, X)
def save(n, a, l, S=256): l = np.clip(l, 0, 1) * 255; im = np.dstack([l, l, l, np.clip(a, 0, 1) * 255]).astype(np.uint8); im = Image.fromarray(im, "RGBA").resize((S, S), Image.LANCZOS); im.save("%s/%s.png" % (O, n)); return im
def noise(seed, k, oct=5):
    r = np.random.default_rng(seed); s = np.zeros((N, N)); w = 1; t = 0
    for o in range(oct): g = r.random((k * 2 ** o + 1,) * 2) * 255; s += np.asarray(Image.fromarray(g.astype(np.uint8)).resize((N, N), Image.BICUBIC), float) / 255 * w; t += w; w *= .55
    return s / t
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), float) / 255
def dirt(seed): # выброс: веер струй снизу вверх, из них сыплются комья, у основания плотно
    q = random.Random(seed); im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); fine = Image.new("L", (N, N)); e = ImageDraw.Draw(fine); c = N / 2; b = N * .97
    for i in range(52):
        th = math.radians(max(-52, min(52, q.gauss(0, 17)))); L = N * .93 * q.uniform(.35, 1) * (1 - abs(th) / 1.5) ; bend = q.uniform(-.12, .12) + th * .25; w = q.uniform(9, 22)
        for t in range(70):
            u = t / 69; r = L * u; x = c + math.sin(th + bend * u * u) * r; y = b - math.cos(th + bend * u * u) * r; s = w * (1 - u) ** .7 * (.55 + .5 * math.sin(u * 3.1)) + 1.2
            if q.random() < 1 - u * .55: d.ellipse((x - s, y - s * 1.6, x + s, y + s * 1.6), fill=255)
        for _ in range(9):
            u = q.uniform(.45, 1.06); r = L * u; a = th + bend * u * u + q.gauss(0, .05); x = c + math.sin(a) * r; y = b - math.cos(a) * r; s = q.uniform(1.6, 6.5); k = [(x + s * q.uniform(.6, 1.3) * math.cos(j * 1.05), y + s * q.uniform(.6, 1.3) * math.sin(j * 1.05)) for j in range(6)]; e.polygon(k, fill=255)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), float) / 255; f = np.asarray(fine.filter(ImageFilter.GaussianBlur(.8)), float) / 255; n = noise(seed, 9); up = (Y + 1) / 2
    m *= np.clip((n - .30 + up * .35) * 3.2, 0, 1); haze = blur(m, 20) * .55 * np.clip((noise(seed + 3, 6) - .25) * 2, 0, 1); a = np.maximum(np.maximum(m * (.35 + .65 * up), f), haze) * np.clip((1 - np.abs(X)) * 9, 0, 1) * np.clip((1 - Y) * 14, 0, 1)
    return a, .50 + .55 * n + .16 * (1 - up) - .18 * f
def puff(seed): # клуб пыли: рваный край, свет сверху
    n = noise(seed, 4, 6); w = noise(seed + 9, 3); r = R * (.86 + .5 * (w - .5)); a = np.clip((.80 - r) * 2.1 + (n - .5) * 1.7, 0, 1) * np.clip((1 - R) * 5, 0, 1); a = a ** 1.25; gy = np.gradient(blur(noise(seed, 4, 3), 26), axis=0) * 70; return blur(a, 3) * .95, .84 - .12 * Y + np.clip(gy, -.25, .25) * .55 + .10 * (n - .5)
S1, S2, P1, P2 = save("dirt1", *dirt(4)), save("dirt2", *dirt(17)), save("puff1", *puff(5)), save("puff2", *puff(21))
n1, n2 = noise(12, 6), noise(40, 22); ph = [(q.uniform(0, 6.28), k, q.uniform(.05, .2)) for k in (5, 7, 11, 13, 17, 23)]; ray = sum(m * np.sin(k * A + p) for p, k, m in ph); core = np.clip((.27 + .12 * (n1 - .5) + .05 * ray - R) * 9, 0, 1); lip = np.exp(-((R - .33 - .06 * ray) / .085) ** 2); far = np.clip((.62 + .42 * ray + .5 * (n1 - .5) - R) * 2.4, 0, 1) * np.clip((n2 - .32) * 3.4, 0, 1)
G = save("scar", np.maximum(np.maximum(core * .96, lip * .85), far * .62) * np.clip((1 - R) * 8, 0, 1), .16 + .72 * lip * (1 - core) + .42 * far * (1 - core) * (1 - lip) + .1 * n2 * core)
K = save("streak", np.exp(-(X / (.10 * np.clip(1 - np.abs(Y) ** 2.2, .02, 1))) ** 2) * np.clip((1 - np.abs(Y)) * 2.2, 0, 1), np.ones_like(X), 128)
if len(sys.argv) > 1:
    v = Image.new("RGB", (1500, 560), (214, 188, 138)); 
    def t(im, c, z): im = im.resize((z, z), Image.LANCZOS); return Image.merge("RGBA", [im.getchannel(i).point(lambda p, m=c[i]: p * m // 255) for i in range(3)] + [im.getchannel("A")])
    x = 0
    for im, c in ((S1, (150, 116, 74)), (S2, (150, 116, 74)), (P1, (222, 196, 150)), (P2, (222, 196, 150)), (G, (170, 138, 92)), (K, (255, 230, 170))): z = t(im, c, 210); v.paste(z, (x, 0), z); x += 213
    for x, k in ((120, 1), (520, 1.5), (960, 1.9)): # как сложится в игре
        for im, c, z, dx, dy in ((G, (170, 138, 92), 130, 0, 45), (P1, (224, 200, 156), 170, -30, -10), (P2, (224, 200, 156), 150, 40, 0), (S1, (140, 106, 66), 170, 0, -60), (S2, (166, 130, 84), 130, 12, -40)): z = round(z * k); w = t(im, c, z); v.paste(w, (round(x + 100 + dx * k - z / 2), round(440 + dy * k - z / 2)), w)
    v.save(sys.argv[1])
