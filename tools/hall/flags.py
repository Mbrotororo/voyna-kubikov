"""Флаги стран, чья техника есть в игре (решение 1DEX1 от 23.12.2026: висят в начальной комнате). Рисуются по официальным пропорциям и цветам, все современные.
python tools/hall/flags.py -> art/hall/pics/flags.png: столбик клеток 720x480 в порядке LIST."""
import os, math
try: from PIL import Image, ImageDraw
except ImportError: pass          # в Blender нужны только числа и списки, рисует обычный python
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = R_ + "/art/hall/pics/"; os.makedirs(OUT, exist_ok=True)
LIST = ["ru", "us", "de", "fr", "gb", "cn", "jp", "se", "ua", "pl", "it", "il", "tr"]; W, H, S = 720, 480, 3
def star(d, cx, cy, r, c, rot=0.0, n=5, k=.381966):
    d.polygon([(cx + math.sin(rot + math.pi * i / n) * (r if i % 2 == 0 else r * k), cy - math.cos(rot + math.pi * i / n) * (r if i % 2 == 0 else r * k)) for i in range(2 * n)], fill=c)
def bars(cs, vert=False, ks=None):
    def f(d, w, h):
        ks_ = ks or [1] * len(cs); t = 0; s = sum(ks_)
        for c, k in zip(cs, ks_): a, b = t / s, (t + k) / s; d.rectangle((w * a, 0, w * b, h) if vert else (0, h * a, w, h * b), fill=c); t += k
    return f
def us(d, w, h):
    for i in range(13): d.rectangle((0, h * i / 13, w, h * (i + 1) / 13), fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    cw, ch = w * .4, h * 7 / 13; d.rectangle((0, 0, cw, ch), fill=(60, 59, 110))
    for r in range(9):
        for c in range(6 if r % 2 == 0 else 5): star(d, cw * ((c * 2 + 1) if r % 2 == 0 else (c * 2 + 2)) / 12, ch * (r + 1) / 10, h * .0308, (255, 255, 255))
def gb(d, w, h):
    B, Wt, Rd = (1, 33, 105), (255, 255, 255), (200, 16, 46); d.rectangle((0, 0, w, h), fill=B); L = math.hypot(w, h); u = h / 30
    def diag(p, q, t, c, off=0):
        dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; d.polygon([(p[0] + nx * (off + t / 2), p[1] + ny * (off + t / 2)), (q[0] + nx * (off + t / 2), q[1] + ny * (off + t / 2)), (q[0] + nx * (off - t / 2), q[1] + ny * (off - t / 2)), (p[0] + nx * (off - t / 2), p[1] + ny * (off - t / 2))], fill=c)
    C = (w / 2, h / 2)
    for p, q in (((0, 0), (w, h)), ((w, 0), (0, h))): diag(p, q, 6 * u, Wt)
    for p in ((0, 0), (w, 0), (w, h), (0, h)): diag(p, C, 2 * u, Rd, -1 * u)                    # красные лучи сдвинуты, как на настоящем
    d.rectangle((w / 2 - 5 * u, 0, w / 2 + 5 * u, h), fill=Wt); d.rectangle((0, h / 2 - 5 * u, w, h / 2 + 5 * u), fill=Wt); d.rectangle((w / 2 - 3 * u, 0, w / 2 + 3 * u, h), fill=Rd); d.rectangle((0, h / 2 - 3 * u, w, h / 2 + 3 * u), fill=Rd)
def cn(d, w, h):
    Y = (255, 222, 0); d.rectangle((0, 0, w, h), fill=(222, 41, 16)); u = h / 20; star(d, 5 * u, 5 * u, 3 * u, Y)
    for x, y in ((10, 2), (12, 4), (12, 7), (10, 9)): star(d, x * u, y * u, u, Y, math.atan2(5 - x, -(5 - y)))
def jp(d, w, h): d.rectangle((0, 0, w, h), fill=(255, 255, 255)); r = h * .3; d.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), fill=(188, 0, 45))
def se(d, w, h): Y = (254, 204, 2); d.rectangle((0, 0, w, h), fill=(0, 106, 167)); d.rectangle((w * 5 / 16, 0, w * 7 / 16, h), fill=Y); d.rectangle((0, h * .4, w, h * .6), fill=Y)
def il(d, w, h):
    B = (0, 56, 184); d.rectangle((0, 0, w, h), fill=(255, 255, 255)); [d.rectangle((0, h * a, w, h * (a + .156)), fill=B) for a in (.094, .75)]; r, t = h * .19, int(h * .034)
    for s in (0, math.pi): q = [(w / 2 + math.sin(s + math.pi * 2 / 3 * i) * r, h / 2 - math.cos(s + math.pi * 2 / 3 * i) * r) for i in range(4)]; d.line(q + [q[1]], fill=B, width=t, joint="curve")
def tr(d, w, h):
    Rd, Wt = (227, 10, 23), (255, 255, 255); d.rectangle((0, 0, w, h), fill=Rd); x, y, r = h * .5, h * .5, h * .25; d.ellipse((x - r, y - r, x + r, y + r), fill=Wt); x2, r2 = h * .5625, h * .2; d.ellipse((x2 - r2, y - r2, x2 + r2, y + r2), fill=Rd); star(d, h * .8208, y, h * .125, Wt, -math.pi / 2)
D_ = dict(ru=bars([(255, 255, 255), (0, 57, 166), (213, 43, 30)]), us=us, de=bars([(0, 0, 0), (221, 0, 0), (255, 206, 0)]), fr=bars([(0, 38, 84), (255, 255, 255), (206, 17, 38)], True), gb=gb, cn=cn, jp=jp, se=se, ua=bars([(0, 87, 183), (255, 215, 0)]), pl=bars([(255, 255, 255), (220, 20, 60)]), it=bars([(0, 140, 69), (244, 249, 255), (205, 33, 42)], True), il=il, tr=tr)
if __name__ == "__main__":
    o = Image.new("RGB", (W, H * len(LIST)))
    for i, k in enumerate(LIST): im = Image.new("RGB", (W * S, H * S)); D_[k](ImageDraw.Draw(im), W * S, H * S); o.paste(im.resize((W, H), Image.LANCZOS), (0, H * i))
    o.save(OUT + "flags.png"); print("флагов", len(LIST))
