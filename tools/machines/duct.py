"""Краска канала воздухозаборника: стальные листы со швами и заклёпками, вглубь темнее. Общая на все самолёты.
python tools/machines/duct.py -> art/machines/up/jet_duct_{c,r,n}.png. По ширине повтор 1,6 м, верх картинки у входа."""
import numpy as np, os
from PIL import Image, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/art/machines/up/jet_duct_"; N = 1024; rng = np.random.default_rng(4)
def noise(s, k=1):                                                                    # гладкий шум, по ширине без шва
    a = rng.random((s, s * k)); a = np.concatenate([a, a[:, :1]], 1); im = Image.fromarray((a * 255).astype(np.uint8)).resize((N + N // s, N), Image.BICUBIC); return np.asarray(im, float)[:, :N] / 255
Y, X = np.mgrid[0:N, 0:N] / N; h = np.zeros((N, N)); col = np.ones((N, N, 3)) * np.array([148, 152, 152]) / 255; seam = np.zeros((N, N)); PX = 1 / N
rows = [0, .13, .29, .47, .66, .84]; tone = np.zeros((N, N))
for i, y0 in enumerate(rows):
    y1 = rows[i + 1] if i + 1 < len(rows) else 1.01; k = 2 if i % 2 else 3; off = .17 * i % 1; m = (Y >= y0) & (Y < y1); u = (X + off) * k % 1; tone += m * (np.floor((X + off) * k) % k * .035 + i % 3 * .02)
    seam = np.maximum(seam, m * (np.abs(u - .5) * 2 > 1 - 5 * PX * k)); seam = np.maximum(seam, np.abs(Y - y0) < 2.2 * PX)
    for dy in (.012, y1 - y0 - .012):                                                 # ряды заклёпок у швов
        v = Y - y0 - dy; q = ((X * 40) % 1 - .5) / 40; r = np.hypot(q, v); h += np.clip(1 - r / (3.4 * PX), 0, 1) ** .5 * m
    for sx in (-1, 1):
        q = (u - (0 if sx > 0 else 1)) / k - sx * .012; v = ((Y - y0) * 40 % 1 - .5) / 40; r = np.hypot(q, v); h += np.clip(1 - r / (3.4 * PX), 0, 1) ** .5 * m
for y0 in (.215, .56, .75): b = np.clip(1 - np.abs(Y - y0) / (9 * PX), 0, 1); h += b ** .5 * .8                                                   # рёбра жёсткости кольцом
h = np.clip(h, 0, 1) - seam * .9; n1, n2, n3 = noise(6), noise(24), noise(170)
col *= (1 + tone + (n1 - .5) * .16 + (n2 - .5) * .1 + (n3 - .5) * .07)[..., None]; streak = noise(90) * noise(5); streak = np.asarray(Image.fromarray((streak * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)).resize((N, 24)).resize((N, N), Image.BICUBIC), float) / 255
col *= (1 - .34 * np.clip(streak * 1.6 - .25, 0, 1))[..., None]; col = col * (1 - seam * .55)[..., None] + np.clip(h, 0, 1)[..., None] * .05
bl = np.asarray(Image.fromarray((np.clip(seam, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), float) / 255; col *= (1 - bl * .5)[..., None]
col *= (1.06 - .80 * np.clip(Y * 1.02, 0, 1) ** .85)[..., None]                       # вглубь темнее
Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(R + "c.png"); Image.fromarray((np.clip(.52 + (n2 - .5) * .3 + seam * .3, 0, 1) * 255).astype(np.uint8)).convert("RGB").resize((512, 512)).save(R + "r.png")
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.1, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.1; nn = np.dstack([-gx, gy, np.ones_like(h)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).save(R + "n.png")
