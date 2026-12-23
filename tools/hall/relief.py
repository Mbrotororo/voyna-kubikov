"""Макет местности на столе: высоты и вид сверху. python tools/hall/relief.py -> art/hall/pics/relief.png, relief.npy (их читает hall.py)."""
import os, sys, math
import numpy as np
try: from PIL import Image, ImageDraw, ImageFilter
except ImportError: pass          # в Blender нужны только числа и списки, рисует обычный python
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = R_ + "/art/hall/pics/"; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(3); W, H = 1984, 1152     # 12.4 на 7.2 стада, 160 точек на стад
river = lambda v: .5 + .055 * np.sin(v * 6.2 + .4) + .03 * np.sin(v * 13)
road = lambda u: .52 + .05 * np.sin(u * 6.6 + .8)
STREET = [("v", .37, .3, .74), ("v", .43, .26, .68), ("v", .59, .24, .78), ("v", .65, .3, .72), ("h", .35, .34, .69), ("h", .68, .34, .69)]   # вдоль чего, где, откуда, докуда
SIDE = [((.08, 0), (.14, .22), (.22, .54)), ((.86, 1), (.8, .8), (.78, .5)), ((.2, 1), (.24, .8), (.3, .55))]
def noise(h, w, cells, oct=5):
    a = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(oct): n = cells * 2 ** o; g = rng.random((max(2, int(n * h / w)) + 2, n + 2)).astype(np.float32); a += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) * amp; amp *= .5
    return (a - a.min()) / (a.max() - a.min())
def bez(p, n=40): t = np.linspace(0, 1, n)[:, None]; a, b, c = (np.array(q) for q in p); return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
def main():
    v, u = np.mgrid[0:H, 0:W].astype(np.float32); u /= W; v /= H; A = W / H
    dr = np.abs(u - river(v)) * A; dd = np.abs(v - road(u)); town = np.exp(-(((u - .51) / .17) ** 2 + ((v - .52) / .27) ** 2) ** 1.6)
    edge = np.clip(np.abs(u - .5) * 2 - .3, 0, 1) ** 1.1; n1 = noise(H, W, 5, 5); n2 = noise(H, W, 16, 5); z = .1 + edge * (n1 * 1.25 + .12) + n2 * .1; z = z * (1 - town * .9) + .13 * town
    z = z * (1 - .75 * np.exp(-(dd / .05) ** 2)) + .16 * .75 * np.exp(-(dd / .05) ** 2); k = np.clip(1.5 - dr / .055, 0, 1); z = z * (1 - k) - .0 * k + .02 * k
    b = np.minimum(np.minimum(u, 1 - u) * A, np.minimum(v, 1 - v)); z *= np.clip(b / .03, 0, 1); np.save(OUT + "relief.npy", np.asarray(Image.fromarray(z.astype(np.float32)).resize((249, 145), Image.BICUBIC)).astype(np.float32))
    # цвет: поля лоскутами, лес, берег, вода, камень на крутом
    f = Image.new("RGB", (W, H), (112, 124, 70)); d = ImageDraw.Draw(f); C = [(126, 134, 72), (148, 146, 82), (98, 116, 62), (172, 156, 98), (112, 132, 68), (138, 122, 78), (160, 164, 96)]
    for i in range(-2, 14):
        for j in range(-2, 9):
            cx, cy = i * W / 10 + (j % 2) * 60, j * H / 6; a = .28; s, t = W / 10.3, H / 6.3; q = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in ((0, 0), (s, 0), (s, t), (0, t))]; c = C[int(rng.integers(len(C)))]; d.polygon(q, fill=c)
            for m in range(1, 15): p, r = (q[0][0] + (q[1][0] - q[0][0]) * m / 15, q[0][1] + (q[1][1] - q[0][1]) * m / 15), (q[3][0] + (q[2][0] - q[3][0]) * m / 15, q[3][1] + (q[2][1] - q[3][1]) * m / 15); d.line((p, r), fill=tuple(int(x * .9) for x in c), width=3)
    a = np.asarray(f.filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32); g = lambda m, c: a * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
    wood = np.clip((noise(H, W, 7, 5) - .5 + edge * .22) * 9, 0, 1) * (1 - np.clip(town * 1.6, 0, 1)) * np.clip((dd - .035) * 60, 0, 1); a = g(wood * .92, (54, 74, 38)); fine = noise(H, W, 180, 2); a = a * (1 + (wood * (fine - .5) * 1.1))[..., None]
    a = g(np.clip(town * 1.7 - .35, 0, 1) * .9, (128, 122, 108)); gy, gx = np.gradient(z); st = np.hypot(gx, gy) * W; a = g(np.clip(st / 4.2 - .75, 0, .85), (122, 108, 88)); a *= np.clip(1 + (gx - gy) * W * .05, .72, 1.25)[..., None]
    a = g(np.clip((.062 - dr) * 60, 0, 1), (182, 164, 116)); a = g(np.clip((.047 - dr) * 90, 0, 1), (62, 104, 118)); a = g(np.clip((.034 - dr) * 40, 0, 1), (36, 78, 98)); a *= (.86 + noise(H, W, 60, 4) * .28)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); P = lambda p: [(x * W, y * H) for x, y in p]
    def way(p, w, c=(74, 72, 70), e=(168, 152, 112), dash=True):
        q = P(p); d.line(q, fill=e, width=w + 8, joint="curve"); d.line(q, fill=c, width=w, joint="curve")
        if dash: [d.line((q[i], q[i + 1]), fill=(222, 214, 186), width=2) for i in range(0, len(q) - 1, 2)]
    for s in SIDE: way(bez(s), 10, (150, 128, 90), (124, 110, 74), False)
    for k_, at, p, q in STREET: way([(at, t) if k_ == "v" else (t, at) for t in np.linspace(p, q, 26)], 12, (92, 90, 86), (150, 146, 134))
    way([(t, float(road(t))) for t in np.linspace(0, 1, 100)], 20); im.save(OUT + "relief.png"); print("макет", im.size, float(z.max()))
if __name__ == "__main__": main()
