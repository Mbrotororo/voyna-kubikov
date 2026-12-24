"""Круглый радар справа вверху -> art/icons/hud/d_*.png и src/shared/HudMarks.luau: python tools/icons/radar.py [просмотр.png]
d_face: тёмный экран с кольцами дальности, d_view: куда смотрит игрок, d_rose: шкала сторон света (крутится), d_beam: бегущий луч со следом,
d_case: металлический корпус и стекло (сверху), d_marks: лист силуэтов техники сверху, белый, цвет даёт игра."""
import glob, json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = R + "/art/icons/hud/"
UW, UH, C = 200, 200, 100           # размер в единицах экрана, середина круга
OUT, K = 512, 512 / 200 * 3         # точек в готовой картинке по ширине; точек на единицу при рисовании
W, H = round(UW * K), round(UH * K)
FONT = "C:/Windows/Fonts/bahnschrift.ttf"
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:H, 0:W]; X = (X + .5) / K - C; Y = (Y + .5) / K - C; RR = np.hypot(X, Y); AN = np.degrees(np.arctan2(X, -Y)) % 360 # 0 вверх, по часовой
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r * K))).astype(float) / 255
def noise(r): n = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r * K))).astype(float); return (n - n.mean()) / (n.std() + 1e-6)
def out(name, rgb, a, w=W, h=H, crop=None):
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype("uint8"), "RGBA")
    if crop: im = im.crop(crop)
    p = np.asarray(im).astype(float); p[..., :3] *= p[..., 3:] / 255 # уменьшаем с учётом прозрачности, иначе края темнеют
    im = Image.merge("RGBA", [Image.fromarray(p[..., i].astype("uint8")).resize((OUT, round(OUT * im.height / im.width)), Image.LANCZOS) for i in range(4)])
    q = np.asarray(im).astype(float); q[..., :3] = np.where(q[..., 3:] > 0, q[..., :3] * 255 / np.maximum(q[..., 3:], 1), q[..., :3]); im = Image.fromarray(np.clip(q, 0, 255).astype("uint8"), "RGBA")
    im.save(D + name + ".png"); return im
def flat(c): return np.ones((H, W, 3)) * np.array(c, float)
SQ = (0, 0, W, W)
def line(r, w): return np.clip(1 - np.abs(RR - r) / (w / 2) + .5, 0, 1)
def tick(a, r0, r1, w): # риска под углом a
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a)); u, v = X * s + Y * c, X * c - Y * s
    return np.clip((w / 2 - np.abs(v)) * K, 0, 1) * np.clip((u - r0) * K, 0, 1) * np.clip((r1 - u) * K, 0, 1)
# ---------- экран ----------
g = np.exp(-(RR / 52) ** 2); rgb = np.dstack([9 + 13 * g, 17 + 27 * g, 15 + 20 * g]); scan = (np.sin(Y * 2 * math.pi / 1.6) * .5 + .5) * 2.2; rgb += scan[..., None]
lit = np.zeros((H, W))
for r, v in ((36, .30), (46, .36), (61, .75)): lit = np.maximum(lit, line(r, .75) * v)
for a in range(0, 360, 90): lit = np.maximum(lit, tick(a, 9, 61, .6) * .26)
for a in range(0, 360, 30): lit = np.maximum(lit, tick(a, 34.5, 37.5, .7) * .5); lit = np.maximum(lit, tick(a, 44.5, 47.5, .7) * .5)
lit = np.maximum(lit, blur(lit, .8) * .9); rgb = rgb * (1 - lit[..., None]) + np.array([126, 196, 128]) * lit[..., None]
band = sm(61.4, 62.4, RR); rgb = rgb * (1 - band[..., None]) + np.array([21, 26, 24]) * band[..., None]
face = out("d_face", rgb, np.clip((84 - RR) * K, 0, 1) * (.86 + .08 * band), crop=SQ)
# ---------- сектор обзора: полный круг, угол вырезает игра ----------
view = out("d_view", flat((196, 232, 190)), np.clip((60.5 - RR) * K, 0, 1) * (.34 * (1 - RR / 78)), crop=SQ)
# ---------- луч ----------
back = (-AN) % 360; a = np.clip(1 - back / 105, 0, 1) ** 1.9 * .62; lead = np.clip(1.1 - np.abs(X) * 1.0, 0, 1) * (Y < 0); a = np.maximum(a, lead * .95) * np.clip((60.5 - RR) * K, 0, 1) * sm(1, 9, RR)
beam = out("d_beam", flat((132, 240, 140)) * (1 - lead[..., None] * .0), a, crop=SQ)
# ---------- шкала ----------
t = np.zeros((H, W)); am = np.zeros((H, W))
for a in range(0, 360, 5): t = np.maximum(t, tick(a, 80 - (9.5 if a % 30 == 0 else 6 if a % 10 == 0 else 3.6), 81, 1.5 if a % 30 == 0 else .8) * (1 if a % 10 == 0 else .7))
def word(s, a, r, size, wid):
    f = ImageFont.truetype(FONT, round(size * K)); f.set_variation_by_axes([700, wid]); z = round(size * K * 2.2); m = Image.new("L", (z, z), 0); ImageDraw.Draw(m).text((z / 2, z / 2), s, font=f, fill=255, anchor="mm"); m = m.rotate(-a, Image.BICUBIC)
    full = Image.new("L", (W, H), 0); full.paste(m, (round((C + math.sin(math.radians(a)) * r) * K - z / 2), round((C - math.cos(math.radians(a)) * r) * K - z / 2))); return np.asarray(full).astype(float) / 255
for a, s in ((0, "С"), (90, "В"), (180, "Ю"), (270, "З")):
    t *= 1 - np.clip((13 - np.hypot(X - math.sin(math.radians(a)) * 70, Y + math.cos(math.radians(a)) * 70)) * 9, 0, 1) * (RR < 77.5)
    w = word(s, a, 70, 15.5, 88); t = np.maximum(t, w); am = np.maximum(am, w if a == 0 else 0)
for a in range(30, 360, 30):
    if a % 90: t = np.maximum(t, word(str(a), a, 66.8, 7.4, 84) * .82)
rgb = flat((232, 236, 222)) * (1 - am[..., None]) + np.array([255, 184, 74]) * am[..., None]
dark = blur(np.clip(t * 1.4, 0, 1), .7) * .8; al = t + dark * (1 - t); rose = out("d_rose", rgb * (t / np.maximum(al, 1e-3))[..., None], al, crop=SQ)
# ---------- корпус ----------
fine, rough, big = noise(.12), noise(.9), noise(4)
ring = np.minimum(97.5 - RR, RR - 81)
hring = np.minimum(np.clip(97.5 - RR, 0, 3.2), np.clip((RR - 81) * .8, 0, 3.6))
ht = hring
grv = line(89.2, .7) * .5; ht = ht - grv; ht = ht + rough * .035 + fine * .02
bolts = [(math.sin(math.radians(a)) * 89.2, -math.cos(math.radians(a)) * 89.2, a) for a in (45, 135, 225, 315)]; steel = np.zeros((H, W)); slot = np.zeros((H, W)); hole = np.zeros((H, W))
for x, y, a in bolts:
    d = np.hypot(X - x, Y - y); hole = np.maximum(hole, np.clip((5 - d) * 4, 0, 1)); steel = np.maximum(steel, np.clip((4.1 - d) * K, 0, 1)); ht = np.where(d < 5, 1.6 + np.sqrt(np.clip(1 - (d / 4.4) ** 2, 0, 1)) * 1.9, ht)
    q = math.radians(a * 1.7 + 20); v = np.abs((X - x) * math.cos(q) + (Y - y) * math.sin(q)); slot = np.maximum(slot, np.clip((.62 - v) * K, 0, 1) * (d < 3.6))
gy, gx = np.gradient(ht, 1 / K); n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); L = np.array([-.46, -.62, .635]); dif = np.clip(n @ L, 0, 1); hv = np.array([-.24, -.33, .91]); spec = np.clip(n @ hv, 0, 1) ** 26
paint = np.dstack([108 + big * 3 + rough * 2, 116 + big * 3 + rough * 2, 94 + big * 2.4 + rough * 2]); edge = np.clip(np.hypot(gx, gy) * .55, 0, 1); wear = np.clip((edge * 1.1 + big * .22 + rough * .3 - .95) * 3, 0, 1); scr = np.zeros((H, W))
im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im)
for _ in range(46):
    a, r, l = rng.random() * 360, 83 + rng.random() * 13, 2 + rng.random() * 7; q = rng.random() * 6.28; x, y = (C + math.sin(a) * r) * K, (C - math.cos(a) * r) * K; dr.line([x, y, x + math.cos(q) * l * K, y + math.sin(q) * l * K], fill=int(60 + rng.random() * 110), width=1 + int(rng.random() * 2))
wear = np.maximum(wear, np.asarray(im) / 255 * .7); base = paint * (1 - wear[..., None]) + np.array([168, 170, 160]) * wear[..., None]
base = base * (1 - hole[..., None] * .55) * (1 - steel[..., None]) + np.array([150, 153, 152]) * steel[..., None]; base *= (1 - slot * .8)[..., None]
col = base * (.34 + .98 * dif)[..., None] + (70 * spec * (1 + steel * 1.6))[..., None]
ink = np.clip((1.1 - np.minimum(np.abs(97.5 - RR), np.abs(RR - 81))) * 1.4, 0, 1) * (ring > 0); col *= (1 - ink * .45)[..., None]
# указатель курса сверху: оранжевый клин
tri = np.clip(np.minimum(np.minimum(-74.5 - Y, Y + 91.5), (-74.5 - Y) * .50 - np.abs(X)) * K, 0, 1); trd = blur(tri, .9)
col = col * (1 - trd[..., None] * .7); col = col * (1 - tri[..., None]) + np.array([255, 158, 44]) * tri[..., None] * (.82 + .2 * sm(-92, -76, Y))[..., None]
al = np.maximum(np.clip(ring * K, 0, 1), tri)
# тень корпуса на стекле, блик
gl = np.clip((81 - RR) * K, 0, 1); sh = np.clip(sm(66, 81, np.hypot(X + 3.0, Y + 4.4)) * .62, 0, 1) * gl
hi = sm(38, 78, RR) * sm(0, 1, np.clip((np.cos(np.radians(AN - 322)) - .55) / .45, 0, 1)) * .17 * gl * np.clip((79 - RR), 0, 1); hi2 = np.clip(1 - np.abs(RR - 77) / 1.0, 0, 1) * np.clip((np.cos(np.radians(AN - 318)) - .8) / .2, 0, 1) * .42 * gl
hl = np.clip(hi + hi2, 0, 1); ga = sh + hl * (1 - sh); gc = flat((236, 244, 240)) * (hl / np.maximum(ga, 1e-3))[..., None]
def over(c1, a1, c0, a0): a = a1 + a0 * (1 - a1); return (c1 * a1[..., None] + c0 * (a0 * (1 - a1))[..., None]) / np.maximum(a, 1e-4)[..., None], a
c0, a0 = over(col, al, gc, ga)
drop = blur(al, 1.4) * .5; c0, a0 = over(c0, a0, flat((0, 0, 0)), np.where(RR < 97, 0, drop)); case = out("d_case", c0, a0)
# ---------- силуэты ----------
CELL, COLS = 96, 8; names = sorted(os.path.basename(p)[2:-4] for p in glob.glob(D + "h_*.png")); mods = json.load(open(R + "/tools/icons/mods.json")); TZ = {k: v["tz"] for k, v in mods.items()} # где башня вдоль корпуса, стады
WIDE = {a: float(b) for a, b in re.findall(r"(\w+) = ([\d.]+)", re.search(r"local WIDE = \{(.*?)\}", open(R + "/src/client/Controllers/MachineHud.luau", encoding="utf-8").read()).group(1))}  # длинные машины сняты мельче
def sil(n):
    h = Image.open(D + "h_%s.png" % n).convert("RGBA"); S = 900; cv = Image.new("RGBA", (S, S), (0, 0, 0, 0)); cv.alpha_composite(h, ((S - h.width) // 2, (S - h.height) // 2)); real = 512
    if os.path.exists(D + "t_%s.png" % n):
        t = Image.open(D + "t_%s.png" % n).convert("RGBA"); k = 42 / 34; t = t.resize((round(t.width * k), round(t.height * k)), Image.LANCZOS); fat = Image.new("RGBA", t.size, (150, 152, 156, 255)); fat.putalpha(t.getchannel("A").filter(ImageFilter.MaxFilter(19))); fat.alpha_composite(t); t = fat; dk = Image.new("RGBA", cv.size, (0, 0, 0, 0)); p = ((S - t.width) // 2, (S - t.height) // 2 + round(TZ.get(n, 0) * 512 / 34 / WIDE.get(n, 1))); dk.paste((0, 0, 0, 150), p, t.getchannel("A").filter(ImageFilter.MaxFilter(17))); dk.putalpha(Image.fromarray(np.minimum(np.asarray(dk.getchannel("A")), np.asarray(cv.getchannel("A"))))); cv.alpha_composite(dk); cv.alpha_composite(t, p)
    b = cv.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox(); cv = cv.crop(b); air = not os.path.exists(D + "t_%s.png" % n); z = 78 if air else 74; s = z / max(cv.size)
    a = cv.getchannel("A").filter(ImageFilter.MaxFilter(9 if air else 5)); q = np.asarray(cv).astype(float); g = q[..., :3].mean(2); m = np.asarray(a) > 60; lum = np.clip(.88 + (g - np.median(g[m])) / 255 * 1.1, .55, 1) if not air else np.clip(.95 + (g - np.median(g[m])) / 255 * .5, .7, 1)
    size = (max(1, round(cv.width * s)), max(1, round(cv.height * s))); return Image.fromarray((lum * 255).astype("uint8")).resize(size, Image.LANCZOS), a.resize(size, Image.LANCZOS)
rows = -(-(len(names) + 2) // COLS); sheet = np.zeros((rows * CELL, COLS * CELL, 4))
def put(i, lum, a):
    A = Image.new("L", (CELL, CELL), 0); A.paste(a, ((CELL - a.width) // 2, (CELL - a.height) // 2)); G = Image.new("L", (CELL, CELL), 255); G.paste(lum, ((CELL - a.width) // 2, (CELL - a.height) // 2)); o = A.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.6))
    f, k = np.asarray(A) / 255., np.asarray(o) / 255. * .92; al = f + k * (1 - f); y, x = i // COLS * CELL, i % COLS * CELL; sheet[y:y + CELL, x:x + CELL, :3] = (np.asarray(G) * f / np.maximum(al, 1e-3))[..., None]; sheet[y:y + CELL, x:x + CELL, 3] = al * 255
for i, n in enumerate(names): put(i, *sil(n))
def own(f, i): m = Image.new("L", (CELL * 4, CELL * 4), 0); f(ImageDraw.Draw(m), CELL * 2); put(i, Image.new("L", (CELL, CELL), 255), m.resize((CELL, CELL), Image.LANCZOS))
own(lambda d, c: d.ellipse([c - 92, c - 92, c + 92, c + 92], fill=255), len(names)) # чужой пехотинец
own(lambda d, c: d.polygon([(c, c - 140), (c + 104, c + 118), (c, c + 62), (c - 104, c + 118)], fill=255), len(names) + 1) # сам игрок пешком
marks = Image.fromarray(np.clip(sheet, 0, 255).astype("uint8"), "RGBA"); marks.save(D + "d_marks.png")
open(R + "/src/shared/HudMarks.luau", "w", encoding="utf-8", newline="\n").write("-- Пишет tools/icons/radar.py, руками не править. Место силуэта в листе d_marks: клетка по счёту с нуля\nreturn { cell = %d, cols = %d, at = { %s } }\n" % (CELL, COLS, ", ".join("%s = %d" % (n, i) for i, n in enumerate(names + ["man", "me"]))))
print("силуэтов", len(names) + 2, "лист", marks.size)
if len(sys.argv) > 1:
    V = Image.new("RGBA", (1500, 620), (206, 180, 128, 255)); ImageDraw.Draw(V).rectangle([500, 0, 1000, 620], fill=(150, 178, 196, 255)); ImageDraw.Draw(V).rectangle([1000, 0, 1500, 620], fill=(8, 10, 10, 255))
    def tint(im, c): return Image.merge("RGBA", [im.getchannel(i).point(lambda v, m=c[i]: v * m // 255) for i in range(3)] + [im.getchannel("A")])
    def mk(n, z, ang, c): i = (names + ["man"]).index(n); q = marks.crop((i % COLS * CELL, i // COLS * CELL, i % COLS * CELL + CELL, i // COLS * CELL + CELL)); return tint(q.rotate(-ang, Image.BICUBIC).resize((z, z), Image.LANCZOS), c)
    def dial(z): # z: точек на единицу
        s = round(200 * z); v = Image.new("RGBA", (s, s), (0, 0, 0, 0)); P = lambda im, a=0: v.alpha_composite(im.rotate(-a, Image.BICUBIC).resize((s, round(s * im.height / im.width)), Image.LANCZOS)); P(face); w = view.copy(); mm = Image.new("L", w.size, 0); ImageDraw.Draw(mm).pieslice([-200, -200, 712, 712], -132, -48, fill=255); w.putalpha(Image.fromarray(np.minimum(np.asarray(mm), np.asarray(w.getchannel("A"))))); P(w); P(rose, -47); P(beam, 200)
        for n, a, r, h, c, k in (("t90m", 20, 44, 200, (255, 66, 52), 24), ("su27", 300, 38, 130, (255, 66, 52), 28), ("mi24", 100, 50, 250, (255, 66, 52), 28), ("btr80", 170, 30, 10, (110, 168, 255), 22), ("man", 60, 28, 200, (255, 66, 52), 14), ("m1a2", 0, 0, 12, (240, 246, 240), 25)):
            q = mk(n, round(k * z), h, c); v.alpha_composite(q, (round((100 + math.sin(math.radians(a)) * r) * z - q.width / 2), round((100 - math.cos(math.radians(a)) * r) * z - q.height / 2)))
        P(case); return v
    for x in (0, 500, 1000): V.alpha_composite(dial(1.7), (x + 10, 30)); V.alpha_composite(dial(.75), (x + 345, 60))
    V.alpha_composite(tint(marks, (255, 90, 70)).resize((marks.width // 2, marks.height // 2)), (20, 430)); V.convert("RGB").save(sys.argv[1])
