"""Кольцо перезарядки и метка пушки у прицела техники -> art/icons/hud/r_*.png: python tools/icons/reload.py [просмотр.png]
Всё белое, цвет задаёт игра. r_base: тёмная подложка и погасшие риски, r_fill: горящие, r_head: бегущая метка (стоит сверху), r_gun: куда смотрит ствол."""
import math, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = R + "/art/icons/hud/"
S, K = 256, 4; W = S * K; c = W / 2
def mask(): m = Image.new("L", (W, W), 0); return m, ImageDraw.Draw(m)
def pt(a, r): a = math.radians(a - 90); return c + math.cos(a) * r * K, c + math.sin(a) * r * K
def tick(d, a, r0, r1, w, v=255): # риска: трапеция, чуть шире снаружи
    h = lambda r: math.degrees(w / 2 / 104) * 1
    d.polygon([pt(a - h(r0), r0), pt(a + h(r0), r0), pt(a + h(r1), r1), pt(a - h(r1), r1)], fill=v)
def ring(d, r, w, v=255): d.ellipse([c - (r + w / 2) * K, c - (r + w / 2) * K, c + (r + w / 2) * K, c + (r + w / 2) * K], outline=v, width=round(w * K))
def blur(m, r): return m.filter(ImageFilter.GaussianBlur(r * K))
def small(m): return m.resize((S, S), Image.LANCZOS)
def out(name, white, dark=None): # белое поверх тёмного
    w = small(white); k = small(dark) if dark else Image.new("L", (S, S), 0)
    a = ImageChops.lighter(w, ImageChops.subtract(ImageChops.add(w, k), ImageChops.multiply(w, k))); L = Image.new("L", (S, S), 0)
    pw, pa, pl = w.load(), a.load(), L.load()
    for y in range(S):
        for x in range(S): pl[x, y] = min(255, round(255 * pw[x, y] / pa[x, y])) if pa[x, y] else 255
    im = Image.merge("RGBA", (L, L, L, a)); im.save(D + name + ".png"); return im
N = 36
def ticks(d, w, r0, r1, v=255):
    for i in range(N): tick(d, i * 360 / N + 180 / N, r0, r1, w, v)
b, d = mask(); ticks(d, 9.5, 91, 104, 105)
k, e = mask(); ticks(e, 13.5, 88, 107, 235); base = out("r_base", b, ImageChops.lighter(blur(k, 1.2), blur(k, 6).point(lambda v: v // 2)))
f, d = mask(); ticks(d, 10.5, 90, 106)
g = blur(f, 5).point(lambda v: min(255, int(v * 0.8))); fill = out("r_fill", ImageChops.lighter(f, g))
h, d = mask(); d.polygon([pt(-1.5, 84), pt(-2, 114), pt(2, 114), pt(1.5, 84)], fill=255); g = blur(h, 5).point(lambda v: min(255, int(v * 1.1))); head = out("r_head", ImageChops.lighter(h, g))
q, d = mask()
for i in range(4): a = i * 90 - 90; d.arc([c - 82 * K, c - 82 * K, c + 82 * K, c + 82 * K], a + 12, a + 78, fill=255, width=9 * K); tick(d, i * 90, 74, 112, 8)
k = blur(q, 3.5).point(lambda v: min(255, int(v * 1.5))); gun = out("r_gun", q, k)
if len(sys.argv) > 1: # как это будет на земле и на небе
    v = Image.new("RGB", (900, 300), (150, 176, 190)); ImageDraw.Draw(v).rectangle([450, 0, 900, 300], fill=(92, 84, 62))
    for x, p in ((20, 0.3), (320, 0.72), (620, 1.0)):
        t = lambda im, col: Image.merge("RGBA", tuple(im.getchannel(i).point(lambda z, m=col[i]: z * m // 255) for i in range(3)) + (im.getchannel("A"),))
        v.paste(base, (x, 22), base); m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).pieslice([-60, -60, S + 60, S + 60], -90, -90 + 360 * p, fill=255); fl = fill.copy(); fl.putalpha(ImageChops.multiply(fill.getchannel("A"), m)); col = (150, 220, 110) if p == 1 else (255, 176, 58)
        z = t(fl, col); v.paste(z, (x, 22), z)
        if p < 1: z = t(head, (255, 226, 170)).rotate(-360 * p, Image.BICUBIC); v.paste(z, (x, 22), z)
        z = gun.resize((100, 100), Image.LANCZOS); v.paste(z, (x + 78, 100), z)
    z = v.resize((v.width // 3, v.height // 3), Image.LANCZOS); v.paste(z.resize((v.width // 3, v.height // 3)), (560, 200)); v.save(sys.argv[1])
