"""Один большой кадр со всей работой: python tools/icons/poster.py -> shots/voyna_kubikov_vsya_rabota.jpg"""
import os, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); W, G = 3840, 14; rows = []; HUD = "art/icons/hud/"
def fit(f, w, h, ay=.5, box=None):
    a = (Image.open(f) if isinstance(f, str) else f).convert("RGB"); a = a.crop(box) if box else a; k = max(w / a.width, h / a.height); a = a.resize((round(a.width * k) + 1, round(a.height * k) + 1), Image.LANCZOS); x, y = (a.width - w) // 2, round((a.height - h) * ay); return a.crop((x, y, x + w, y + h))
def metal(w, h, c, seed):      # крашеная сталь: зерно, потёртости, заклёпки
    r = np.random.default_rng(seed); n = Image.fromarray((r.random((h // 40 + 2, w // 40 + 2)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC); a = np.array(c, float) + (np.asarray(n, float)[..., None] - 128) * .07 + r.normal(0, 2.2, (h, w, 1)); im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    for x in range(26, w, 184):
        for y in (22, h - 22): d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=tuple(int(v * .62) for v in c)); d.ellipse((x - 7, y - 8, x + 6, y + 5), fill=tuple(int(v * 1.16) for v in c))
    return im
def put(p, a, cx, by, w=None, h=None, sh=True):
    a = Image.open(a).convert("RGBA") if isinstance(a, str) else a; a = a.crop(a.getbbox()); k = min((w or 1e9) / a.width, (h or 1e9) / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); x, y = round(cx - a.width / 2), round(by - a.height)
    if sh: s = Image.new("RGBA", (a.width + 80, a.height + 80)); s.paste((0, 0, 0, 120), (40, 40), a.getchannel("A")); s = s.filter(ImageFilter.GaussianBlur(13)); p.paste(s, (x - 28, y - 22), s)
    p.paste(a, (x, y), a)
def row(h, *P): im = Image.new("RGB", (W, h), (28, 30, 28)); x = 0; [im.paste(a, (sum(b.width + G for b in P[:i]), 0)) for i, a in enumerate(P)]; rows.append(im)
half = (W - G) // 2; H = round(half * 9 / 16); row(H, fit("art/icons/load.png", half, H), fit("art/hangar/fin_a.jpg", half, H))
X = lambda i, n: 40 + (W - 80) * (i + .5) / n
# техника
im = metal(W, 500, (126, 134, 112), 1); V_ = ["m1a2", "t90m", "leo2", "btr82", "btr80", "m1151t", "m1151"]; [put(im, HUD + "v_%s.png" % v, X(i, 7), 440, W / 7 - 50, 390) for i, v in enumerate(V_)]; rows.append(im)
# форма и броня
im = metal(W, 560, (104, 116, 122), 2); U = ["army_les", "army_sneg", "marine_more", "sniper_trava", "sniper_sneg", "jugg_olive", "power_stal", "power_les", "titan_noch", "titan_belyi", "ohota_bronza", "ohota_stal"]; [put(im, HUD + "u_%s.png" % u, X(i, 12), 508, W / 12 - 22, 460) for i, u in enumerate(U)]; rows.append(im)
# оружие
im = metal(W, 860, (150, 152, 142), 3); K = [["ak74m", "ak12", "m4", "m249", "pkm", "svd", "m82"], ["pp19", "shotgun", "rpg7", "igla", "stinger", "javelin", "saw"], ["pm", "m9", "rgd5", "m18", "molotov", "tm62", "hammer", "wrench", "medkit", "bandage"]]
for j, L in enumerate(K): [put(im, HUD + "g_%s.png" % g, X(i, len(L)), (290, 550, 800)[j], W / len(L) - 50, (220, 220, 200)[j]) for i, g in enumerate(L)]
rows.append(im)
# игра: экраны
P4 = Image.open("shots/prof4.jpg").convert("RGB"); d = ImageDraw.Draw(P4); d.rectangle((348, 153, 476, 179), fill=P4.getpixel((440, 262)))   # ник в общий кадр не кладём
q = (W - 2 * G) // 3; h3 = round(q * 634 / 1429); row(h3, fit("shots/l4.jpg", q, h3), fit(P4, q, h3), fit("shots/m4.jpg", q, h3)); row(720, fit("shots/house.jpg", q, 720), fit("shots/h0.jpg", q, 720), fit("shots/t0.jpg", q, 720))
# постройки базы
im = metal(W, 620, (134, 128, 110), 4); C = ["shelter", "tower", "truck", "gate", "hut", "watch", "tanks"]; [put(im, "art/base/cut_%s.png" % c, X(i, 7), 560, W / 7 - 40, 500) for i, c in enumerate(C)]; rows.append(im)
o = Image.new("RGB", (W + 2 * G, sum(r.height + G for r in rows) + G), (28, 30, 28)); y = G
for r in rows: o.paste(r, (G, y)); y += r.height + G
o.save("shots/voyna_kubikov_vsya_rabota.jpg", quality=92); print(o.size, os.path.getsize("shots/voyna_kubikov_vsya_rabota.jpg") // 1024, "КБ")
