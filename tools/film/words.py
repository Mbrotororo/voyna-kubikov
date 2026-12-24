"""Надписи поверх ролика: полупрозрачный белый текст без плашки, буквы появляются по одной, в конце тает.
TEXTS в плане: dict(s, t0, t1, y=.66, size=170, a=.62, step=.045, x=.5, left=False, fade=.3). x, y в долях кадра."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = "C:/Windows/Fonts/bahnschrift.ttf"

def font(size, name=b"Bold Condensed"):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f

class Word:
    """Готовит буквы один раз, потом только складывает нужные: быстро."""
    def __init__(s, W, H, d):
        s.d = d; f = font(int(d.get("size", 170) * H / 1080)); tr = int(d.get("size", 170) * H / 1080 * d.get("track", .035)); t = d["s"]
        w = [f.getlength(c) + tr for c in t]; asc, desc = f.getmetrics(); total = sum(w) - tr; pad = int(28 * H / 1080)
        x0 = int(W * d.get("x", .5) - (0 if d.get("left") else total / 2)); y0 = int(H * d.get("y", .66) - (asc + desc) / 2)
        s.x, s.y = max(0, x0 - pad), max(0, y0 - pad); s.w, s.h = min(W - s.x, int(total) + 2 * pad), min(H - s.y, asc + desc + 2 * pad); s.L = []; x = x0 - s.x
        for c, k in zip(t, w):
            m = Image.new("L", (s.w, s.h), 0); ImageDraw.Draw(m).text((x, y0 - s.y), c, 255, font=f)
            e = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3.2 * H / 1080)); s.L.append((np.asarray(m, np.float32) / 255, np.asarray(e, np.float32) / 255)); x += k
    def draw(s, fr, t):
        d = s.d; t0, t1 = d["t0"], d["t1"]
        if t < t0 or t >= t1: return
        step, grow = d.get("step", .045), .12; out = min(1, (t1 - t) / d.get("fade", .3)) if d.get("fade", .3) else 1; m = np.zeros((s.h, s.w), np.float32); e = m.copy()
        for i, (a, b) in enumerate(s.L):
            k = min(1, (t - t0 - i * step) / grow)
            if k <= 0: break
            m = np.maximum(m, a * k); e = np.maximum(e, b * k)
        a = d.get("a", .62) * out; q = fr[s.y:s.y + s.h, s.x:s.x + s.w].astype(np.float32); q *= (1 - e * d.get("edge", .34) * out)[..., None]; c = np.array(d.get("color", (255, 255, 255))[::-1], np.float32)
        ma = (m * a)[..., None]; fr[s.y:s.y + s.h, s.x:s.x + s.w] = np.clip(q * (1 - ma) + c * ma, 0, 255).astype(np.uint8)

class Lines:
    """Чертёж из картинки: белые линии рисуются слева направо. CARD: dict(img, t0, t1, box=(x, y, w))"""
    def __init__(s, W, H, d):
        s.d = d; i = Image.open(d["img"]).convert("RGBA"); i = i.crop(i.getbbox()); w = int(d["box"][2] * W); i = i.resize((w, int(i.height * w / i.width)), 3); a = np.asarray(i); g = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY); g = np.where(a[..., 3] > 90, g, 0).astype(np.uint8)
        e = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.1), 26, 70); s.m = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)).astype(np.float32) / 255, (0, 0), .8); s.m = np.clip(s.m * 1.5, 0, 1); s.x, s.y = int(d["box"][0] * W), int(d["box"][1] * H - i.height / 2); s.xx = np.arange(w)[None, :] / w; s.pic = a[..., :3][..., ::-1].astype(np.float32); s.pa = a[..., 3].astype(np.float32) / 255
    def draw(s, fr, t):
        d = s.d
        if t < d["t0"] or t >= d["t1"]: return
        k = (t - d["t0"]) / d.get("grow", 3.4); f = np.clip((k * 1.08 - s.xx) * 12, 0, 1) * min(1, (d["t1"] - t) / .35) * d.get("a", .85); h, w = s.m.shape
        q = fr[s.y:s.y + h, s.x:s.x + w].astype(np.float32); m = (s.m * f)[..., None]; fr[s.y:s.y + h, s.x:s.x + w] = np.clip(q + (255 - q) * m, 0, 255).astype(np.uint8)
        if d.get("fill") is not None and t - d["t0"] > d["fill"]:  # чертёж превращается в настоящий самолёт
            u = min(1, (t - d["t0"] - d["fill"]) / .6) * min(1, (d["t1"] - t) / .35); q = fr[s.y:s.y + h, s.x:s.x + w].astype(np.float32); m = (s.pa * u)[..., None]; fr[s.y:s.y + h, s.x:s.x + w] = np.clip(q * (1 - m) + s.pic * m, 0, 255).astype(np.uint8)

def make(W, H, P): return [Word(W, H, d) for d in P.get("TEXTS", [])] + [Lines(W, H, d) for d in P.get("CARD", [])]
