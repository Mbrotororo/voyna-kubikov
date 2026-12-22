"""Полотнища сторон: art/base/flag_r.png, flag_b.png. Ткань, прошитый край, люверсы, кайма, герб: кубик в венке над шевронами. Букв и звёзд нет."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W, H, S = 1536, 896, 2; w, h = W * S, H * S; rs = np.random.RandomState(5)
GOLD, GOLD2, GOLD3 = (226, 178, 84), (164, 112, 38), (250, 220, 146)
def make(name, base, dark):
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im); X = lambda v: v * S
    d.rectangle((0, h * .5, w, h), fill=tuple(int(a * .94) for a in base))
    # углы темнее, двойная золотая кайма
    for k, c, t in ((58, GOLD2, 16), (62, GOLD, 9), (88, GOLD, 4)): d.rounded_rectangle((X(k + 60), X(k), w - X(k), h - X(k)), X(26), outline=c, width=X(t))
    for cx, cy, sx, sy in ((158, 98, 1, 1), (W - 98, 98, -1, 1), (158, H - 98, 1, -1), (W - 98, H - 98, -1, -1)):
        for q in range(3): r = 74 - q * 22; d.polygon([(X(cx), X(cy)), (X(cx + sx * r), X(cy)), (X(cx), X(cy + sy * r))], fill=(GOLD2, dark, GOLD)[q])
    cx, cy = X(W / 2 + 30), X(H / 2 - 36)
    # щит под гербом
    def shield(s, c): d.polygon([(cx + X(x * s), cy + X(y * s)) for x, y in ((-190, -210), (0, -248), (190, -210), (196, 40), (150, 150), (0, 262), (-150, 150), (-196, 40))], fill=c)
    shield(1.09, GOLD2); shield(1.06, GOLD); shield(1.0, dark); shield(.95, tuple(int(a * .8 + b * .2) for a, b in zip(dark, base)))
    # куб четыре на четыре с выбитым углом: мир игры ломается по кубикам
    u = X(33); n = 4; ex, ey = (math.cos(math.radians(30)) * u, math.sin(math.radians(30)) * u), (-math.cos(math.radians(30)) * u, math.sin(math.radians(30)) * u); oy = cy - X(42) - u * n
    P = lambda a, b, c: (cx + a * ex[0] + b * ey[0], oy + a * ex[1] + b * ey[1] + c * u); g = .06
    top = lambda a, b, c, q: d.polygon([P(a + g, b + g, c), P(a + 1 - g, b + g, c), P(a + 1 - g, b + 1 - g, c), P(a + g, b + 1 - g, c)], fill=q); left = lambda a, b, c, q: d.polygon([P(a + g, b, c + g), P(a + 1 - g, b, c + g), P(a + 1 - g, b, c + 1 - g), P(a + g, b, c + 1 - g)], fill=q); right = lambda a, b, c, q: d.polygon([P(a, b + g, c + g), P(a, b + 1 - g, c + g), P(a, b + 1 - g, c + 1 - g), P(a, b + g, c + 1 - g)], fill=q)
    j = lambda c, k: tuple(min(255, int(v * (.94 + k % 5 * .03))) for v in c); out = {(3, 3), (3, 2), (2, 3)}
    for a in range(n):
        for b in range(n):
            if (a, b) not in out: top(a, b, 0, j(GOLD3, a * 7 + b * 13))
            if not (b == 0 and a >= 2): left(a, n, b, j(GOLD, a * 5 + b * 11))
            if not (b == 0 and a >= 2): right(n, a, b, j(GOLD2, a * 3 + b * 7))
    for a, b in out: top(a, b, 1, j(GOLD3, a + b))
    left(3, 2, 0, GOLD); left(2, 3, 0, GOLD); right(3, 2, 0, GOLD2); right(2, 3, 0, GOLD2)
    for q in range(2): y = cy + X(150 + q * 34); d.line([(cx - X(74 - q * 16), y - X(26)), (cx, y + X(10)), (cx + X(74 - q * 16), y - X(26))], fill=GOLD, width=X(15), joint="curve")
    # венок: листья попарно вдоль дуги
    for s in (-1, 1):
        pts = [(cx + s * X(300) * math.sin(math.radians(a)), cy + X(20) + X(286) * math.cos(math.radians(a))) for a in range(8, 142, 2)]; d.line(pts, fill=GOLD2, width=X(9), joint="curve")
        for i in range(2, len(pts) - 1, 5):
            (x, y), (x2, y2) = pts[i], pts[i + 1]; an = math.atan2(y2 - y, x2 - x)
            for side in (-1, 1):
                b = an + side * .62; L_, T = X(62 - i * .25), X(15); q = [(x + math.cos(b) * L_ * t - math.sin(b) * T * v, y + math.sin(b) * L_ * t + math.cos(b) * T * v) for t, v in ((0, 0), (.3, .9), (.62, .85), (1, 0), (.62, -.85), (.3, -.9))]; d.polygon(q, fill=GOLD if side > 0 else GOLD3); d.line([q[0], q[3]], fill=GOLD2, width=X(3))
    [d.polygon([(cx + s * X(12), cy + X(300)), (cx + s * X(92), cy + X(338)), (cx + s * X(78), cy + X(366)), (cx + s * X(4), cy + X(322))], fill=GOLD3) for s in (-1, 1)]
    # вышивка: ниточный рельеф на гербе
    a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; ref = np.array(base) / 255; dist = np.abs(a - ref).sum(2); emb = np.clip((dist - .25) * 4, 0, 1); yy, xx = np.mgrid[0:H, 0:W]; a *= (1 + emb * .12 * np.sin((xx * .8 + yy) * 1.25))[..., None]
    e = np.asarray(Image.fromarray((emb * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255; a *= (1 + (e - np.roll(np.roll(e, 3, 0), 3, 1)) * .55)[..., None]                     # свет сверху слева на вышивке
    a *= (1 + .05 * np.sin(xx * math.pi * .5) * np.sin(yy * math.pi * .5) + .035 * np.sin(yy * 1.57) + rs.normal(0, .018, (H, W)))[..., None]     # плетение
    big = np.asarray(Image.fromarray((rs.rand(9, 15) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255; a *= (.9 + .2 * big)[..., None]
    # край у древка: белая тесьма с люверсами; прошивка по кругу; потёртый дальний край
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 58, H), fill=(214, 206, 188)); d.line((58, 0, 58, H), fill=(140, 130, 112), width=3)
    for x in (10, 48): [d.line((x, y, x, y + 9), fill=(150, 140, 120), width=2) for y in range(4, H, 16)]
    for y in (46, H // 3, H * 2 // 3, H - 46): d.ellipse((13, y - 17, 47, y + 17), fill=(120, 84, 34)); d.ellipse((15, y - 16, 44, y + 13), fill=(222, 180, 96)); d.ellipse((22, y - 8, 38, y + 8), fill=(24, 20, 18))
    st = tuple(min(255, int(c * 1.35 + 18)) for c in base)
    for q in (14, 24): [d.line((x, q, x + 10, q), fill=st, width=2) for x in range(64, W, 17)]; [d.line((x, H - q, x + 10, H - q), fill=st, width=2) for x in range(64, W, 17)]; [d.line((W - q, y, W - q, y + 10), fill=st, width=2) for y in range(0, H, 17)]
    al = np.full((H, W), 255, np.uint8); n = 0
    for y in range(H): n = max(0, min(9, n + rs.randint(-2, 3))); al[y, W - n:] = 0
    im = im.convert("RGBA"); im.putalpha(Image.fromarray(al)); im.save(R + "/art/base/%s.png" % name)
make("flag_r", (150, 22, 20), (92, 10, 12)); make("flag_b", (26, 62, 142), (12, 28, 78))
