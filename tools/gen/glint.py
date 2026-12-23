"""Блик прицела снайпера: ядро, шесть тонких лучей, длинная полоса и слабое кольцо. python -I tools/gen/glint.py -> art/fx/glint.png"""
import os
import numpy as np
from PIL import Image
O = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "fx"); N = 1024
yy, xx = np.mgrid[0:N, 0:N]; X, Y = (xx + .5 - N / 2) / (N / 2), (yy + .5 - N / 2) / (N / 2); R = np.hypot(X, Y)
def ray(deg, long, thick): # луч сквозь середину: тонкий и сходит на нет
    a = np.radians(deg); u, v = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a); f = np.clip(1 - np.abs(u) / long, 0, 1)
    return np.exp(-(v / (thick * (.25 + .75 * f))) ** 2) * f ** 1.7
core = np.exp(-(R / .062) ** 2) * 1.4 + np.exp(-(R / .16) ** 1.5) * .55; halo = np.exp(-R / .22) * .22
rays = ray(0, .98, .010) + .8 * ray(90, .62, .009) + .5 * ray(32, .46, .007) + .5 * ray(-32, .46, .007) + .3 * ray(62, .34, .006) + .3 * ray(-62, .34, .006)
ring = np.exp(-((R - .40) / .018) ** 2) * .07; a = np.clip((core + rays + halo + ring) * np.clip((1 - R) * 9, 0, 1), 0, 1); w = np.clip(core * 1.2 + rays * .9, 0, 1)
im = np.dstack([np.full_like(a, 255), 236 + 19 * w, 190 + 65 * w, a * 255]).astype(np.uint8); Image.fromarray(im, "RGBA").resize((512, 512), Image.LANCZOS).save(O + "/glint.png")
