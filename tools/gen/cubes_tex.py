"""Текстура «собрано из кубиков»: 8 на 8 граней со скосом и чуть разным тоном. Цвет даёт сама деталь.
python -I tools/gen/cubes_tex.py -> art/tex/cube_color.png, cube_normal.png, cube_rough.png"""
import numpy as np
from PIL import Image
N, P = 8, 64; S = N * P
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:S, 0:S]
fx, fy = (xx % P + 0.5) / P, (yy % P + 0.5) / P
d = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))          # до края грани
tone = rng.uniform(0.90, 1.0, (N, N))[yy // P, xx // P]
gap = np.clip((d - 0.012) / 0.03, 0, 1)
bev = np.clip(d / 0.10, 0, 1)
light = np.where((fy < 0.10) & (fy <= np.minimum(fx, 1 - fx)), 0.05, 0) - np.where((1 - fy < 0.10) & (1 - fy <= np.minimum(fx, 1 - fx)), 0.07, 0)
grain = rng.normal(0, 0.010, (S, S))
c = np.clip((tone + light * (1 - bev) + grain) * (0.62 + 0.38 * gap), 0, 1)
Image.fromarray((np.dstack([c] * 3) * 255).astype(np.uint8)).save("art/tex/cube_color.png")
# скос граней в карту нормалей
w = 0.10
nx = np.where((fx < w) & (fx <= np.minimum(fy, 1 - fy)), -1.0, 0) + np.where((1 - fx < w) & (1 - fx <= np.minimum(fy, 1 - fy)), 1.0, 0)
ny = np.where((fy < w) & (fy <= np.minimum(fx, 1 - fx)), 1.0, 0) + np.where((1 - fy < w) & (1 - fy <= np.minimum(fx, 1 - fx)), -1.0, 0)
k = 0.55 * (1 - bev)
n = np.dstack([nx * k, ny * k, np.ones_like(k)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save("art/tex/cube_normal.png")
r = np.clip(0.62 + rng.uniform(-0.08, 0.08, (N, N))[yy // P, xx // P] + 0.2 * (1 - gap), 0, 1)
Image.fromarray((r * 255).astype(np.uint8)).save("art/tex/cube_rough.png")
print("ok")
