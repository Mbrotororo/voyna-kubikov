"""Белый след ракеты: лента дыма, без шва вдоль. У Trail длина ленты идёт по высоте картинки. python tools/gen/trail.py -> art/fx/trail.png"""
import numpy as np, os
from PIL import Image
W, H = 1024, 256; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/fx")
def fbm(seed, sx, sy, b=2.6):
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(H)[:, None] * sy; fx = np.fft.rfftfreq(W)[None] * sx
    a = np.fft.irfft2(np.fft.rfft2(r.standard_normal((H, W))) * (1 + fx ** 2 + fy ** 2) ** (-b / 2), s=(H, W)); a -= a.mean(); return a / a.std()
st = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
y = np.linspace(-1, 1, H)[:, None]; big, mid, fine = fbm(1, 210, 120), fbm(2, 74, 60), fbm(3, 26, 24)
edge = .66 + big * .1 + mid * .075 + fine * .03  # рваный клубящийся край
a = st(edge - np.abs(y), -.05, .42) * np.clip(.9 + mid * .07 + fine * .03, 0, 1); a *= st(1 - np.abs(y), .0, .12)
h = fbm(4, 120, 90, 3.6) * .8 + fbm(5, 56, 48, 3.4) * .45; lit = np.gradient(h, axis=0) * -15 + h * .2 - y * .3  # свет сверху, снизу чуть голубее
c = np.clip(.95 + lit * .06, .78, 1); rgb = np.stack([c * 252, c * 253 + 1, np.clip(c * 250 + 6, 0, 255)], -1)
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA").resize((512, 128), Image.LANCZOS).transpose(Image.Transpose.ROTATE_90).save(O + "/trail.png")
