"""Картинки комнаты: экраны дежурного и мониторы (front.png), карта и доска с листами (back.png). Слов нет, только рисунок и цифры.
python tools/hall/pics.py   ->  art/hall/pics/*.png. Кладутся на стены по координатам: см. WIN ниже, те же числа в hall.py."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HUD = R_ + "/art/icons/hud/"; OUT = R_ + "/art/hall/pics/"; os.makedirs(OUT, exist_ok=True); rnd = random.Random(7); rng = np.random.default_rng(7)
WIN = dict(front=(-12, 12, 3.6, 28.6, 100), back=(-24, 24, 7.6, 17.6, 80))      # x0, x1, y0, y1, точек на стад
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", s)
def noise(h, w, cells, oct=5):
    a = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(oct):
        n = cells * 2 ** o; g = rng.random((max(2, int(n * h / w)) + 2, n + 2)).astype(np.float32); a += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) * amp; amp *= .5
    return (a - a.min()) / (a.max() - a.min())
def topo(w, h, dark=False):
    """Карта местности: рельеф, лес, река, дороги, кварталы, сетка."""
    S = 2; W, H = w * S, h * S; z = noise(H, W, 5, 6); f = noise(H, W, 9, 4)
    if dark: pal = np.array([(16, 26, 22), (24, 38, 30), (34, 50, 36), (46, 62, 42)], np.float32)
    else: pal = np.array([(196, 204, 160), (216, 212, 172), (224, 208, 164), (212, 186, 140)], np.float32)
    t = np.clip(z * 3, 0, 2.999); i = t.astype(int); k = (t - i)[..., None]; a = pal[i] * (1 - k) + pal[i + 1] * k
    gy, gx = np.gradient(z); sh = np.clip(1 + (gx - gy) * W * .11, .72, 1.25)[..., None]; a = a * sh
    wood = np.clip((f - .56) * 9, 0, 1)[..., None] * (.8 if not dark else .7); a = a * (1 - wood) + np.array((148, 176, 118) if not dark else (20, 46, 28), np.float32) * wood
    l = np.abs((z * 16) % 1 - .5); g = np.hypot(gx, gy) * 16 + 1e-4; line = np.clip(1.3 - (.5 - l) / g / 1.0, 0, 1)[..., None] * .5; a = a * (1 - line) + np.array((150, 104, 62) if not dark else (70, 104, 74), np.float32) * line
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); X = lambda t: t * W; Y = lambda t: t * H
    riv = [(X(t), Y(.18 + .5 * t + .13 * math.sin(t * 7))) for t in np.linspace(-.02, 1.02, 90)]; d.line(riv, fill=(64, 112, 140) if not dark else (22, 62, 84), width=int(H * .05), joint="curve"); d.line(riv, fill=(104, 160, 188) if not dark else (34, 88, 112), width=int(H * .036), joint="curve")
    for pts in ([(-.02, .82), (.2, .7), (.42, .6), (.52, .52), (.7, .48), (1.02, .3)], [(.46, -.02), (.5, .3), (.52, .52), (.47, .8), (.5, 1.02)], [(.1, -.02), (.16, .3), (.2, .7), (.17, 1.02)], [(.84, 1.02), (.8, .7), (.7, .48), (.74, .2), (.7, -.02)]):
        q = [(X(u), Y(v)) for u, v in pts]; d.line(q, fill=(110, 60, 40) if not dark else (120, 104, 60), width=int(H * .016), joint="curve"); d.line(q, fill=(232, 178, 92) if not dark else (176, 150, 84), width=int(H * .009), joint="curve")
    for _ in range(170):
        u, v = rnd.gauss(.52, .085), rnd.gauss(.53, .12); s = rnd.uniform(.006, .017); d.rectangle((X(u), Y(v), X(u + s), Y(v + s * W / H * rnd.uniform(.6, 1.3))), fill=(92, 74, 66) if not dark else (150, 140, 110))
    for _ in range(40): u, v = rnd.choice(((.2, .7), (.72, .46), (.16, .3), (.8, .7))); u += rnd.gauss(0, .02); v += rnd.gauss(0, .04); d.rectangle((X(u), Y(v), X(u + .008), Y(v + .014)), fill=(92, 74, 66) if not dark else (150, 140, 110))
    n = 12; st = W / n
    for i in range(1, n): d.line((i * st, 0, i * st, H), fill=(120, 128, 120) if not dark else (44, 72, 60), width=S)
    for j in range(1, int(H / st) + 1): d.line((0, j * st, W, j * st), fill=(120, 128, 120) if not dark else (44, 72, 60), width=S)
    fo = F(int(st * .24))
    for i in range(n): d.text((i * st + st * .07, st * .05), "%02d" % (i + 31), font=fo, fill=(70, 66, 60) if not dark else (120, 168, 130))
    for j in range(1, int(H / st) + 1): d.text((st * .07, j * st + st * .05), "%02d" % (74 - j), font=fo, fill=(70, 66, 60) if not dark else (120, 168, 130))
    return im.resize((w, h), Image.LANCZOS)
def arrow(d, pts, c, w):
    """Стрелка удара, как карандашом на карте."""
    q = [((1 - t) ** 2 * pts[0][0] + 2 * t * (1 - t) * pts[1][0] + t * t * pts[2][0], (1 - t) ** 2 * pts[0][1] + 2 * t * (1 - t) * pts[1][1] + t * t * pts[2][1]) for t in np.linspace(0, 1, 30)]; d.line(q, fill=c, width=w, joint="curve")
    (x0, y0), (x1, y1) = q[-3], q[-1]; a = math.atan2(y1 - y0, x1 - x0); d.polygon([(x1 + math.cos(a) * w * 3, y1 + math.sin(a) * w * 3)] + [(x1 + math.cos(a + s * 2.3) * w * 2.6, y1 + math.sin(a + s * 2.3) * w * 2.6) for s in (1, -1)], fill=c)
def crt(im, k=.16):
    """Экран: мелкая строка, лёгкое свечение, темнее к краям."""
    a = np.asarray(im.convert("RGB")).astype(np.float32); a += np.asarray(im.convert("RGB").filter(ImageFilter.GaussianBlur(7))).astype(np.float32) * .3; a[::4] *= 1 - k; a[1::4] *= 1 - k * .5
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; v = 1 - .42 * (((x / w - .5) * 2) ** 2 + ((y / h - .5) * 2) ** 2) ** 1.2 / 2; return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))
def scope(w, h):
    im = Image.new("RGB", (w, h), (7, 18, 14)); d = ImageDraw.Draw(im); cx, cy, r = w * .5, h * .5, h * .44; a = np.asarray(im).astype(np.float32).copy(); y, x = np.mgrid[0:h, 0:w]; an = (np.degrees(np.arctan2(y - cy, x - cx)) - 40) % 360; ins = np.hypot(x - cx, y - cy) < r; g = np.where(ins, np.clip(1 - (360 - an) / 95, 0, 1), 0); a += g[..., None] * np.array((30, 120, 66)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); G = (60, 140, 92)
    for i in range(1, 5): d.ellipse((cx - r * i / 4, cy - r * i / 4, cx + r * i / 4, cy + r * i / 4), outline=G, width=2)
    for k in range(12): t = math.radians(k * 30); d.line((cx + math.cos(t) * r * .08, cy + math.sin(t) * r * .08, cx + math.cos(t) * r, cy + math.sin(t) * r), fill=(34, 84, 58), width=1)
    for u, v in ((.3, -.42), (-.5, .2), (.12, .56), (-.22, -.6)): d.ellipse((cx + r * u - 6, cy + r * v - 6, cx + r * u + 6, cy + r * v + 6), fill=(255, 92, 64)); d.line((cx + r * u, cy + r * v, cx + r * u + 26, cy + r * v - 14), fill=(255, 150, 110), width=2)
    fo = F(int(h * .055))
    for s in (0, 1):
        for i in range(7): d.text((w * .02 if s == 0 else w * .85, h * (.1 + i * .12)), "%04d" % rnd.randint(0, 9999), font=fo, fill=(92, 176, 116) if i % 3 else (220, 176, 84))
    return crt(im)
def cam(kind, w, h, tint=(1, 1, 1)):
    """Камера наблюдения: наша техника на стоянке."""
    im = Image.new("RGB", (w, h)); y = np.linspace(0, 1, h)[:, None, None]; sky = np.array((150, 160, 164)) * (1 - y) + np.array((206, 196, 176)) * y; gr = np.array((92, 88, 80)) * (1.2 - y * .5); a = np.where(y < .56, sky, gr) * np.ones((h, w, 1)); a += rng.normal(0, 7, (h, w, 1)); m = noise(h, w, 14, 5); a[int(h * .5):int(h * .56)] *= .62; a *= (.86 + m * .28)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    t = Image.open(HUD + kind + ".png").convert("RGBA"); t = t.crop(t.getbbox()); k = min(w * .8 / t.width, h * .56 / t.height); t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS); x, yy = (w - t.width) // 2, int(h * .86 - t.height); s = Image.new("L", im.size, 0); ImageDraw.Draw(s).ellipse((x - 10, yy + t.height * .8, x + t.width + 10, yy + t.height * 1.1), fill=170); im.paste((24, 24, 22), (0, 0), s.filter(ImageFilter.GaussianBlur(9))); im.paste(t, (x, yy), t)
    g = np.asarray(ImageOps.grayscale(im)).astype(np.float32)[..., None] * np.array(tint); im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); c = (236, 240, 228); L = int(h * .12)
    for sx in (0, 1):
        for sy in (0, 1): X, Y = w * (.05 + .9 * sx), h * (.07 + .86 * sy); d.line((X, Y, X + (L if sx == 0 else -L), Y), fill=c, width=3); d.line((X, Y, X, Y + (L if sy == 0 else -L)), fill=c, width=3)
    d.text((w * .08, h * .1), "%02d" % rnd.randint(1, 9), font=F(int(h * .1)), fill=c); d.ellipse((w * .87, h * .12, w * .87 + h * .06, h * .18), fill=(230, 50, 40)); d.text((w * .62, h * .8), "16:0%d:%02d" % (rnd.randint(1, 9), rnd.randint(10, 59)), font=F(int(h * .085)), fill=c); return crt(im, .2)
def wave(w, h):
    im = Image.new("RGB", (w, h), (10, 16, 20)); d = ImageDraw.Draw(im)
    for i in range(1, 12): d.line((w * i / 12, 0, w * i / 12, h), fill=(26, 40, 46))
    for i in range(1, 8): d.line((0, h * i / 8, w, h * i / 8), fill=(26, 40, 46))
    for c, y0, a in (((240, 176, 72), .26, .1), ((92, 200, 230), .52, .07), ((120, 220, 120), .76, .09)): n = noise(4, w, 26, 4)[1]; d.line([(x, h * (y0 + (n[x] - .5) * a * 4)) for x in range(w)], fill=c, width=3)
    return crt(im)
def front():
    x0, x1, y0, y1, k = WIN["front"]; im = Image.new("RGB", (int((x1 - x0) * k), int((y1 - y0) * k)), (8, 12, 12))
    def put(q, x, y, sx, sy): im.paste(q.resize((int(sx * k) + 2, int(sy * k) + 2), Image.LANCZOS), (int((x - sx / 2 - x0) * k), int((y1 - y - sy / 2) * k)))
    m = topo(1160, 720, True); d = ImageDraw.Draw(m)
    for c, l in (((255, 84, 62), ((.2, .3), (.24, .52), (.3, .66))), ((86, 168, 255), ((.78, .34), (.74, .56), (.68, .7)))):
        for u, v in l: x, y = u * 1160, v * 720; d.rectangle((x - 20, y - 13, x + 20, y + 13), outline=c, width=4); d.line((x - 20, y - 13, x + 20, y + 13), fill=c, width=3)
    arrow(d, ((330, 360), (440, 300), (540, 350)), (255, 84, 62), 8); arrow(d, ((840, 400), (740, 460), (650, 400)), (86, 168, 255), 8)
    put(crt(m), -7.6, 26, 5.8, 3.6); put(cam("v_su57", 1160, 720, (.92, 1, .94)), 0, 26, 5.8, 3.6); put(scope(1160, 720), 7.6, 26, 5.8, 3.6)
    for i, q in enumerate((cam("v_t90m", 780, 540, (.8, 1, .84)), crt(topo(780, 540, True)), wave(780, 540), cam("v_ah64", 780, 540, (1, .96, .84)))): put(q, -7.2 + i * 4.8, 5.2, 2.6, 1.9)
    im.save(OUT + "front.png")
def sheet(w, h, c=(236, 230, 212)):
    im = Image.new("RGB", (w, h), c); a = np.asarray(im).astype(np.float32) * (.93 + noise(h, w, 4, 4) * .1)[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def typed(im, x0, y0, x1, y1, n):
    d = ImageDraw.Draw(im)
    for i in range(n):
        y = y0 + (y1 - y0) * i / n; x = x0; e = x1 if i % 5 != 4 else x0 + (x1 - x0) * rnd.uniform(.3, .7)
        while x < e: l = rnd.uniform(6, 26); d.rectangle((x, y, min(x + l, e), y + 3), fill=(64, 60, 58)); x += l + 5
def photo(kind, w, h):
    im = sheet(w, h, (238, 236, 226)); q = cam(kind, w - 20, int(h * .82), (1, .95, .84)); im.paste(q, (10, 10)); return im
def back():
    x0, x1, y0, y1, k = WIN["back"]; im = Image.new("RGB", (int((x1 - x0) * k), int((y1 - y0) * k)), (98, 74, 46)); a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]; a *= (.78 + rng.random((H, W, 1)) * .34); a *= (.86 + noise(H, W, 20, 4) * .24)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))   # пробка
    # стена видна со стороны +z вглубь: лево на картинке это +x
    def put(q, x, y, rot=0, shadow=True):
        q = q.convert("RGBA").rotate(rot, Image.BICUBIC, expand=True); X, Y = int((x1 - x) * k - q.width / 2), int((y1 - y) * k - q.height / 2)
        if shadow: s = Image.new("L", im.size, 0); s.paste(q.getchannel("A").point(lambda v: v * .6), (X + 5, Y + 8)); im.paste((18, 12, 8), (0, 0), s.filter(ImageFilter.GaussianBlur(5)))
        im.paste(q, (X, Y), q)
    def pin(x, y, c): d = ImageDraw.Draw(im); X, Y = (x1 - x) * k, (y1 - y) * k; d.ellipse((X - 6, Y - 6, X + 6, Y + 6), fill=c); d.ellipse((X - 3, Y - 4, X, Y - 1), fill=(255, 235, 225))
    m = topo(1120, 640); d = ImageDraw.Draw(m)
    for pts, c in ((((130, 480), (260, 350), (430, 390)), (196, 36, 28)), (((150, 170), (300, 120), (450, 230)), (196, 36, 28)), (((1010, 430), (860, 510), (720, 400)), (30, 78, 176)), (((980, 150), (840, 120), (700, 250)), (30, 78, 176))): arrow(d, pts, c, 9)
    for x, y, c in ((110, 500, (196, 36, 28)), (130, 170, (196, 36, 28)), (1030, 420, (30, 78, 176)), (1000, 150, (30, 78, 176))): d.ellipse((x - 34, y - 26, x + 34, y + 26), outline=c, width=6)
    for t in (1, 2, 3): d.line((1120 * t / 4, 0, 1120 * t / 4, 640), fill=(176, 170, 140), width=2)
    d.line((0, 320, 1120, 320), fill=(176, 170, 140), width=2); put(m, -16.5, 12.6, 0, False)
    c = 16.5
    put(photo("v_mig29", 250, 190), c + 4.9, 14.7, 3); put(photo("v_btr82", 240, 184), c + 1.6, 14.8, -3); put(photo("v_mi24", 250, 190), c - 4.6, 14.5, 4)
    for x, y, r, kind in ((c + 5.2, 11.1, -2, "h_t90m"), (c - 1.6, 13.4, 2, "h_su34"), (c - 5, 10.9, -3, "h_leo2")):       # чертёж вида сверху на синьке
        q = sheet(200, 280, (52, 92, 136)); t = Image.open(HUD + kind + ".png").convert("RGBA"); t = t.crop(t.getbbox()); s = min(170 / t.width, 200 / t.height); t = t.resize((max(1, int(t.width * s)), max(1, int(t.height * s))), Image.LANCZOS); A = np.asarray(t).astype(np.float32); L = A[..., :3].mean(2); e = np.asarray(Image.fromarray(np.clip(L, 0, 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(np.float32); e[:2] = e[-2:] = 0; e[:, :2] = e[:, -2:] = 0; ln = Image.fromarray(np.clip(e * 3 + (A[..., 3] > 90) * 34, 0, 235).astype(np.uint8)); q.paste((226, 236, 246), ((200 - t.width) // 2, 24 + (200 - t.height) // 2), ln); d = ImageDraw.Draw(q); [d.line((0, i, 200, i), fill=(66, 106, 150)) for i in range(0, 280, 20)] if False else None; d.rectangle((8, 8, 192, 272), outline=(200, 216, 232), width=2); d.line((8, 236, 192, 236), fill=(200, 216, 232), width=2); d.text((18, 244), "%d.%02d" % (rnd.randint(3, 14), rnd.randint(10, 99)), font=F(20), fill=(226, 236, 246)); put(q, x, y, r)
    for x, y, r in ((c + 2.4, 11.3, 3), (c - .2, 10.7, -4), (c - 2.7, 10.4, 2)):
        q = sheet(176, 250); typed(q, 18, 46, 158, 226, 17); d = ImageDraw.Draw(q); d.rectangle((18, 18, 110, 26), fill=(58, 54, 52)); d.ellipse((112, 184, 160, 232), outline=(70, 84, 160), width=4); put(q, x, y, r)
    d = ImageDraw.Draw(im); P = [(c + 4.9, 15.7), (c + 1.6, 15.8), (c - 4.6, 15.6), (c + 5.2, 12.6), (c - 1.6, 15), (c - 5, 12.4), (c + 2.4, 12.7), (c - .2, 12.1), (c - 2.7, 11.8)]
    [d.line([((x1 - P[i][0]) * k, (y1 - P[i][1]) * k), ((x1 - P[j][0]) * k, (y1 - P[j][1]) * k)], fill=(172, 30, 26), width=3) for i, j in ((3, 6), (6, 1), (4, 2), (7, 4))]; [pin(x, y, rnd.choice(((206, 40, 32), (232, 176, 40), (50, 110, 190)))) for x, y in P]
    im.save(OUT + "back.png")
front(); back(); print("картинки", os.listdir(OUT))
