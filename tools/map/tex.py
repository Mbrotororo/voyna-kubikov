"""Текстуры построек: доски, кирпич, бетон, гофра, камень, кора. Всё считается по карте высот, чужих картинок нет. python tex.py -> tex0..3.png
Полоса тянется на всю ширину листа (32 стада) и повторяется без шва, по высоте тоже. 32 точки на стад. Какая где лежит: kit.TEX."""
import numpy as np, sys, os
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); S = 2; PX = 32 * S; W = 32 * PX  # считаем вдвое крупнее


def fbm(h, seed, sx, sy, b=1.9, w=W):
    """шум без швов: sx, sy размер пятна в точках; b насколько он мягкий. Среднее 0, разброс 1"""
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(h)[:, None] * sy; fx = np.fft.rfftfreq(w)[None] * sx; k = (1 + (fx ** 2 + fy ** 2)) ** (-b / 1.0 / 2 * 1.5)
    a = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * k, s=(h, w)); a -= a.mean(); return a / a.std()
def blur(a, s):
    h, w = a.shape; fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None]; return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2)), s=(h, w))
def st(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def C(*c): return np.array(c, np.float64) / 255
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
def grid(h): return np.mgrid[0:h, 0:W].astype(np.float64)
def per(d, p): return (d + p / 2) % p - p / 2


def light(col, H, k=1., ao=1.):
    """тени в щелях и лёгкий свет сверху: H высота в точках"""
    gy = np.roll(H, -1, 0) - np.roll(H, 1, 0); gx = np.roll(H, -1, 1) - np.roll(H, 1, 1); d = np.clip((gy * .5 + gx * .22) * .32 * k, -.5, .42)
    cav = sum(np.clip(blur(H, s) - H, 0, None) / s for s in (3, 7, 16)); return np.clip(col * (1 + d)[..., None] * (1 - np.clip(cav * .55 * ao, 0, .75))[..., None], 0, 1)


def boards(h, n, seed, gap=2.2, joints=(9, 17)):
    """доски вдоль x: номер доски, высота, волокно, расстояние до края"""
    r = np.random.default_rng(seed); y, x = grid(h); bh = h / n; row = (y // bh).astype(int); v = y - row * bh; idx = np.zeros((h, W), int); ends = np.full((h, W), 1e3); cnt = 0
    for q in range(n):
        c = [r.uniform(0, 8) * PX]
        while c[-1] - c[0] < W - joints[0] * PX: c.append(c[-1] + r.uniform(*joints) * PX)
        if W - (c[-1] - c[0]) < 4 * PX: c.pop()
        m = row == q; xx = x[m]; d = np.stack([(xx - a) % W for a in c]); idx[m] = cnt + d.argmin(0); ends[m] = np.minimum(d.min(0), np.stack([(a - xx) % W for a in c]).min(0)); cnt += len(c)
    tone = r.uniform(-1, 1, cnt)[idx]; wob = fbm(h, seed + 1, 260, 40) * 1.6; e = np.minimum(np.minimum(v, bh - v) + wob * .5, ends); shift = r.uniform(0, h, cnt)[idx]
    warp = fbm(h, seed + 2, 420, 60, 2.4); g = np.sin((v * .16 + shift + warp * 2.6 + fbm(h, seed + 3, 900, 14, 1.7) * 1.7) * 1.35) * .5 + fbm(h, seed + 4, 700, 3.2, 1.5) * .55  # годовые слои и волокна
    H = -np.clip(1 - e / gap, 0, 1) ** .7 * 13 - np.clip(1 - e / 9, 0, 1) ** 2 * 2.2 + g * .75 + r.uniform(-1.6, 1.6, cnt)[idx]
    kn = np.zeros((h, W))  # сучки
    for _ in range(int(h * W / 52000)):
        cx, cy = r.uniform(0, W), (r.integers(n) + r.uniform(.3, .7)) * bh; a = r.uniform(4, 8); d = np.hypot(per(x - cx, W) / 1.7, per(y - cy, h)) / a; kn = np.maximum(kn, np.exp(-d ** 2 * 1.4)); H += np.sin(d * 7) * np.exp(-d ** 1.2) * 1.2
    crack = np.clip(1 - np.abs(fbm(h, seed + 5, 520, 5, 1.9)) * 16, 0, 1) * st(fbm(h, seed + 6, 240, 30), .5, 1.2); H -= crack * 6
    nail = np.zeros((h, W))
    for q in range(n):
        for c0 in np.unique(np.round(x[0][(ends[int((q + .5) * bh)] < .6)])):
            for sx in (-7, 7):
                for sy in (.25, .75): d = np.hypot(per(x - c0 - sx, W), y - (q + sy) * bh); nail = np.maximum(nail, st(-d, -3.4, -2.2))
    return dict(tone=tone, e=e, g=g, H=H, kn=kn, crack=crack, nail=nail, ends=ends, v=v, bh=bh, y=y, x=x)


def wood(B, seed, dry=.5):
    h = B["H"].shape[0]; big = fbm(h, seed + 20, 420, 150, 2.4); g = B["g"]; col = mix(C(150, 120, 88), C(206, 178, 140), st(g + B["tone"] * .9, -1.6, 1.8)); grey = mix(C(126, 120, 112), C(186, 180, 170), st(g, -1.4, 1.6)); col = mix(col, grey, st(big + B["tone"] * .7, -.9 + dry * -1.2, 1.2) * .85)
    col = mix(col, C(74, 52, 36), B["kn"] * .8); col = mix(col, C(44, 34, 28), B["crack"] * .8); col = col * (1 + B["tone"] * .13)[..., None]
    streak = st(fbm(h, seed + 21, 26, 210, 2.) * .7 + big * .6, .6, 2.); col = mix(col, C(62, 52, 44), streak * .5)  # потёки
    rust = blur(B["nail"], 5) * 6 + blur(np.maximum.reduce([np.roll(B["nail"], q, 0) for q in range(0, 26, 3)]), 3) * .8; col = mix(col, C(104, 62, 38), np.clip(rust, 0, .55)); return mix(col, C(70, 66, 64), B["nail"] * .9)


def dirt(col, h, seed, c=(70, 60, 48), k=.4, lo=.4, size=300):
    a = fbm(h, seed, size, size * .6, 2.1); b = fbm(h, seed + 1, 26, 26, 1.8); return mix(col, C(*c), st(a * .8 + b * .45, lo, lo + 1.9) * k)


def planks(h):
    B = boards(h, 5, 3); col = wood(B, 3); moss = st(fbm(h, 41, 150, 90, 2.) + np.clip(1 - B["e"] / 10, 0, 1) * 1.1, 1.5, 2.4); col = mix(col, mix(C(74, 82, 46), C(118, 122, 70), st(fbm(h, 42, 9, 9), -1, 1)), moss * .65); return light(dirt(col, h, 43), B["H"] + moss * 1.6)
def painted(h):
    B = boards(h, 5, 8, joints=(12, 20)); w = wood(B, 8, 1.); w = w * .8; a = fbm(h, 81, 130, 34, 1.7); f = fbm(h, 82, 14, 7, 1.6); peel = st(a * .85 + f * .5 + np.clip(1 - B["e"] / 9, 0, 1) * 1.1 + np.clip(1 - B["ends"] / 40, 0, 1) * .8 + B["crack"], 1.25, 1.42)
    p = mix(C(226, 222, 212), C(244, 242, 236), st(fbm(h, 83, 200, 60), -1, 1)); p = p * (1 + B["g"] * .025 + B["tone"] * .035)[..., None]; p = dirt(p, h, 84, (128, 116, 98), .55, .3); drip = st(fbm(h, 85, 16, 260, 2.), .7, 2.); p = mix(p, C(134, 118, 96), drip * .45)
    flake = np.clip(blur(peel, 2.2) - peel, 0, 1); H = B["H"] * .8 + (1 - peel) * 2.4; return light(mix(mix(p, w, peel), C(96, 84, 70), flake * .55), H)
def shingle(h):
    r = np.random.default_rng(5); y, x = grid(h); n = 6; rh = h / n; row = (y // rh).astype(int); v = (y - row * rh) / rh; idx = np.zeros((h, W), int); ex = np.zeros((h, W)); cnt = 0
    for q in range(n):
        ws = r.uniform(.55, 1.35, 60); ws = ws[:int(np.searchsorted(np.cumsum(ws), 32))]; ws *= 32 / ws.sum(); c = np.concatenate([[0], np.cumsum(ws)]) * PX; off = r.uniform(0, W); m = row == q; xx = (x[m] + off) % W; i = np.clip(np.searchsorted(c, xx, "right") - 1, 0, len(ws) - 1); idx[m] = cnt + i; ex[m] = np.minimum(xx - c[i], c[i + 1] - xx); cnt += len(ws)
    tone = r.uniform(-1, 1, cnt)[idx]; drop = r.uniform(-.1, .07, cnt)[idx]; lift = r.uniform(0, 1, cnt)[idx]; g = fbm(h, 51, 4, 300, 1.5); low = 1 + drop - v  # от нижнего края дранки
    H = v * 15 + lift * 3 - np.clip(1 - ex / 2.6, 0, 1) * 9 + g * .9; edge = low < .05; H = np.where(edge, 0, H); col = mix(C(120, 104, 90), C(196, 176, 152), st(g * .6 + tone * 1.1, -1.6, 1.7)); col = mix(col, C(150, 146, 140), st(tone * .8 + fbm(h, 52, 300, 200), -.2, 1.6) * .8)
    col = col * (.72 + .34 * st(v, 0, .5))[..., None]; col = mix(col, C(48, 40, 34), np.clip(1 - np.abs(low - .05) / .05, 0, 1) * .75); col = mix(col, C(46, 38, 34), edge * .8)
    moss = st(fbm(h, 53, 190, 130, 2.) + (1 - v) * .8 + fbm(h, 54, 10, 10) * .3, 1.15, 1.9); col = mix(col, mix(C(68, 78, 42), C(122, 128, 68), st(fbm(h, 55, 7, 7), -1, 1)), moss * .8); return light(col, H + moss * 3, .8)
def brick(h):
    r = np.random.default_rng(6); y, x = grid(h); nr = 18; rh = h / nr; nb = 24; bw = W / nb; warp = fbm(h, 61, 60, 60) * 1.1; yy = y + warp; row = np.floor(yy / rh).astype(int) % nr; v = yy % rh; xx = (x + (row % 2) * bw / 2 + fbm(h, 62, 60, 60) * 1.1) % W; i = (xx // bw).astype(int) % nb; u = xx % bw; e = np.minimum(np.minimum(u, bw - u), np.minimum(v, rh - v)); id_ = row * nb + i
    tone = r.uniform(-1, 1, nr * nb)[id_]; kind = r.random(nr * nb)[id_]; f = fbm(h, 63, 12, 12, 1.6); chip = st(f + r.uniform(-1, 1, nr * nb)[id_] * .5, 1.2, 2.); face = st(e + f * .7, 2.4, 4.6) * (1 - chip * .6)
    c = mix(C(158, 90, 68), C(204, 132, 100), st(tone + f * .4, -1.4, 1.4)); c = mix(c, C(112, 70, 60), (kind < .13) * .75); c = mix(c, C(222, 186, 152), (kind > .93) * .5); mort = mix(C(176, 166, 150), C(134, 126, 114), st(fbm(h, 64, 40, 40), -1, 1)); col = mix(mort, c, face)
    old = st(fbm(h, 65, 260, 170, 2.2) + f * .25, 1.02, 1.16); lay = mix(C(214, 204, 186), C(186, 174, 154), st(fbm(h, 66, 80, 80), -1, 1)); H = face * 5 + f * .8 + old * 8; col = mix(col, lay, old * .92)  # остатки штукатурки
    soot = st(fbm(h, 67, 40, 330, 2.2), .3, 2.); col = mix(col, C(64, 54, 48), soot * .42); return light(dirt(col, h, 68, (92, 82, 70), .4), H)
def plaster(h):
    f = fbm(h, 71, 10, 10, 1.5); big = fbm(h, 72, 300, 200, 2.3); col = mix(C(222, 216, 204), C(248, 244, 236), st(big + f * .25, -1.4, 1.4)); trow = fbm(h, 73, 130, 34, 1.9)
    cr = np.abs(fbm(h, 74, 210, 210, 2.6)); net = np.clip(1 - cr * 46, 0, 1) * st(fbm(h, 75, 220, 220), -.2, .9); chip = st(fbm(h, 76, 170, 120, 1.9) + f * .16, 1.62, 1.7); under = mix(C(150, 104, 80), C(176, 128, 100), st(f, -1, 1)); y, x = grid(h); rows = (np.minimum((y / 14.2) % 1, 1 - (y / 14.2) % 1) < .13) | ((np.minimum(((x + (y // 14.2 % 2) * 40) / 80) % 1, 1 - ((x + (y // 14.2 % 2) * 40) / 80) % 1)) < .035); under = mix(under, C(172, 162, 146), rows * .8)
    H = trow * .7 + f * .35 - net * 5 - chip * 9 - rows * chip * 3; col = mix(col, under, chip); col = mix(col, C(110, 98, 84), net * .7); wet = st(fbm(h, 77, 30, 330, 2.1) * .8 + big * .5, .5, 2.); col = mix(col, C(142, 128, 106), wet * .5)
    pit = st(-np.abs(fbm(h, 78, 20, 20, 2.)), -.012, 0) * 0; return light(dirt(col, h, 79, (134, 118, 96), .5, .5), H + pit)
def concrete(h):
    r = np.random.default_rng(9); y, x = grid(h); f = fbm(h, 91, 6, 6, 1.4); big = fbm(h, 92, 260, 190, 2.2); col = mix(C(176, 172, 162), C(222, 218, 208), st(big * .8 + f * .3, -1.5, 1.5)); bh = h / 4; v = y % bh; form = np.clip(1 - np.minimum(v, bh - v) / 1.6, 0, 1); tone = r.uniform(-1, 1, 16)[((y // bh) * 4 + (x + (y // bh % 2) * 4 * PX) % W // (8 * PX)).astype(int) % 16]; seam = np.clip(1 - np.abs(per(x + (y // bh % 2) * 4 * PX, 8 * PX)) / 1.8, 0, 1)
    H = f * .55 + fbm(h, 93, 90, 12) * .4 - form * 4 - seam * 5; hole = np.zeros((h, W))
    for i in range(8):
        for j in range(4): d = np.hypot(per(x - (i * 4 + 2) * PX, W), y - (j + .5) * bh); hole = np.maximum(hole, st(-d, -6, -4))
    pits = st(fbm(h, 94, 7, 7, 2.2), 2.1, 2.6); H -= hole * 9 + pits * 3; cr = np.clip(1 - np.abs(fbm(h, 95, 330, 330, 2.7)) * 60, 0, 1) * st(fbm(h, 96, 260, 260), .1, 1.); H -= cr * 6
    spall = st(fbm(h, 97, 120, 80, 1.8) + form * .3, 2.05, 2.16); H -= spall * 6; col = col * (1 + tone * .055)[..., None]; col = mix(col, mix(C(140, 130, 116), C(178, 166, 148), st(f, -1, 1)), spall * .8); col = mix(col, C(80, 74, 68), np.maximum(cr * .7, hole * .7))
    s1 = st(fbm(h, 98, 18, 420, 2.1), .35, 2.); s2 = st(fbm(h, 99, 90, 420, 2.2), .2, 1.8); col = mix(col, C(92, 86, 76), np.clip(s1 * .45 + s2 * .35, 0, .7)); ru = np.maximum.reduce([np.roll(hole, q, 0) * (1 - q / 70) for q in range(0, 66, 4)]) * st(fbm(h, 100, 200, 200), .2, .8); col = mix(col, C(140, 84, 50), blur(ru, 2.4) * .6)
    moss = st(fbm(h, 101, 140, 200, 2.) + form * .5, 1.5, 2.3); col = mix(col, C(104, 108, 74), moss * .5); return light(col, H)
def masonry(h):
    r = np.random.default_rng(10); y, x = grid(h); nr = 6; rh = h / nr; P = []
    for q in range(nr):
        c = r.uniform(0, 1) * PX; a = c
        while c - a < W - .6 * PX: w = r.uniform(1., 2.3) * PX; P.append((c + w / 2, (q + .5 + r.uniform(-.14, .14)) * rh, w)); c += w
    P = np.array(P); d1 = np.full((h, W), 1e9); d2 = d1.copy(); idx = np.zeros((h, W), int); wx, wy = fbm(h, 111, 50, 50) * 5, fbm(h, 112, 50, 50) * 5
    for i, (cx, cy, w) in enumerate(P): d = (np.abs(per(x + wx - cx, W)) / (w * .5)) ** 3 + (np.abs(per(y + wy - cy, h)) / (rh * .54)) ** 3; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx = np.where(m, i, idx); d1 = np.where(m, d, d1)
    e = np.clip(d2 ** (1 / 3) - d1 ** (1 / 3), 0, 1); f = fbm(h, 113, 14, 14, 1.6); tone = r.uniform(-1, 1, len(P))[idx]; hue = r.random(len(P))[idx]; face = st(e + f * .03, .05, .17); H = face * 9 + np.sqrt(np.clip(e, 0, .8)) * 9 + f * 1.3 + fbm(h, 114, 44, 44) * 1.6
    c = mix(C(136, 132, 124), C(198, 192, 180), st(tone + f * .5, -1.6, 1.6)); c = mix(c, C(166, 144, 118), (hue < .28) * .5); c = mix(c, C(120, 126, 132), (hue > .8) * .5); col = mix(C(104, 98, 88), c, face); moss = st(fbm(h, 115, 120, 90, 2.) + (1 - face) * .7, 1.1, 2.); col = mix(col, mix(C(74, 82, 44), C(116, 120, 66), st(f, -1, 1)), moss * .7); return light(dirt(col, h, 116, k=.35), H)
def sheet(h):
    r = np.random.default_rng(12); y, x = grid(h); p = PX * .5; H = np.cos(x / p * 2 * np.pi) * 5.5; panel = (x // (4 * PX)).astype(int); tone = r.uniform(-1, 1, 8)[panel % 8]; lap = np.clip(1 - np.abs(per(x, 4 * PX)) / 2, 0, 1); hl = np.clip(1 - np.abs(per(y - 6, h)) / 2.2, 0, 1); H -= (lap + hl) * 4
    f = fbm(h, 121, 9, 14, 1.6); a = fbm(h, 122, 190, 260, 2.); rust = st(a * .9 + f * .35 + tone * .35 + hl * .8 + lap * .4, .35, 1.25); run = st(fbm(h, 123, 11, 420, 2.) + a * .4, .8, 2.); col = mix(C(170, 174, 174), C(214, 216, 214), st(fbm(h, 124, 70, 160) + tone, -1.6, 1.6)); rc = mix(C(112, 62, 40), C(182, 108, 62), st(f + fbm(h, 125, 40, 40) * .5, -1.4, 1.4))
    col = mix(col, C(140, 96, 70), run * .5); col = mix(col, rc, rust * .92); bolt = np.zeros((h, W))
    for i in range(32):
        d = np.hypot(per(x - (i + .5) * PX, W), per(y - 16, h)); bolt = np.maximum(bolt, st(-d, -3.6, -2.4))
    col = mix(col, C(84, 76, 70), bolt * .8); return light(dirt(col, h, 126, k=.35), H + bolt * 4 + rust * f * .8, .8, .7)
def tile(h):
    r = np.random.default_rng(13); y, x = grid(h); n = 6; rh = h / n; row = (y // rh).astype(int); v = (y - row * rh) / rh; nb = 24; bw = W / nb; xx = (x + (row % 2) * bw / 2) % W; i = (xx // bw).astype(int); u = (xx % bw) / bw; id_ = row * nb + i; tone = r.uniform(-1, 1, n * nb)[id_]; k = r.random(n * nb)[id_]; f = fbm(h, 131, 8, 8, 1.5); H = np.sin(u * np.pi) ** .6 * 9 + v * 12 + f * .5; lowe = 1 - v; cut = st(lowe - .05 * np.cos(u * 2 * np.pi), .0, .05); H *= .3 + .7 * cut
    col = mix(C(176, 98, 70), C(222, 148, 110), st(tone + f * .3, -1.4, 1.4)); col = mix(col, C(126, 74, 60), (k < .16) * .6); col = col * (.7 + .36 * st(v, 0, .45))[..., None]; col = mix(col, C(60, 40, 34), (1 - cut) * .7 + np.clip(1 - np.minimum(u, 1 - u) / .05, 0, 1) * .45); moss = st(fbm(h, 132, 160, 110, 2.) + (1 - v) * .6 + f * .2, 1.4, 2.2); col = mix(col, C(96, 98, 58), moss * .75); return light(dirt(col, h, 133, (70, 54, 46), .5), H, .7)
def rock(h):
    a = fbm(h, 141, 300, 200, 2.9); b = fbm(h, 142, 90, 50, 2.7); f = fbm(h, 143, 9, 9, 1.5); H = a * 11 + b * 5 + f * .9 - np.clip(1 - np.abs(fbm(h, 144, 230, 110, 2.6)) * 22, 0, 1) * 9 - np.clip(1 - np.abs(fbm(h, 145, 90, 60, 2.4)) * 18, 0, 1) * 4; col = mix(C(150, 146, 138), C(222, 216, 204), st(b * .6 + f * .5 + a * .4, -1.8, 1.8)); lich = st(fbm(h, 146, 34, 34, 1.8) + a * .3, 1.4, 1.9); col = mix(col, C(178, 178, 140), lich * .5); return light(dirt(col, h, 147, (92, 86, 74), .5, .2), H, 1.1)
def log(h):
    B = boards(h, 1, 15, gap=.01, joints=(33, 34)); y = B["y"]; g = fbm(h, 151, 800, 4, 1.5) * .6 + fbm(h, 152, 500, 26, 2.) * .7; cr = np.clip(1 - np.abs(fbm(h, 153, 640, 11, 2.1)) * 13, 0, 1) * st(fbm(h, 154, 420, 40), 0, 1.); H = g * 1.4 - cr * 8 + B["kn"] * 3; col = mix(C(140, 104, 72), C(208, 170, 126), st(g + fbm(h, 155, 300, 60) * .6, -1.7, 1.7)); col = mix(col, C(158, 146, 130), st(fbm(h, 156, 420, 70, 2.), -.1, 1.7) * .75); col = mix(col, C(66, 46, 34), np.maximum(cr * .85, B["kn"] * .7)); bark = st(fbm(h, 157, 130, 28, 1.9), 1.45, 1.7); col = mix(col, C(92, 72, 56), bark * .8); return light(dirt(col, h, 158, (74, 62, 48), .5), H + bark * 4)
def beam(h):
    g = fbm(h, 161, 760, 4, 1.5) * .6 + np.sin(fbm(h, 162, 640, 30, 2.4) * 7) * .5; cr = np.clip(1 - np.abs(fbm(h, 163, 560, 9, 2.1)) * 14, 0, 1) * st(fbm(h, 164, 300, 30), .5, 1.2); col = mix(C(158, 128, 96), C(212, 184, 146), st(g, -1.5, 1.5)); col = mix(col, C(168, 162, 152), st(fbm(h, 165, 460, 90), -.4, 1.6) * .7); col = mix(col, C(66, 50, 38), cr * .8); return light(dirt(col, h, 166, (78, 66, 52), .5), g * 1.1 - cr * 6)
def bark(h):
    a = np.abs(fbm(h, 171, 210, 17, 2.)); b = np.abs(fbm(h, 172, 90, 13, 1.9)); H = np.clip(np.minimum(a, b * 1.3), 0, .8) * 17 + fbm(h, 173, 16, 6, 1.5) * .9; k = st(H, 0, 9); col = mix(C(70, 58, 50), C(196, 180, 162), k); moss = st(fbm(h, 174, 260, 60, 2.), .9, 1.8); col = mix(col, C(112, 118, 74), moss * .5 * k); return light(col, H, 1.1)
def fabric(h):
    y, x = grid(h); w = np.sin(x * np.pi / 3) * np.sin(y * np.pi / 3); fold = fbm(h, 181, 230, 46, 2.4); H = w * .9 + fold * 3.4; col = mix(C(196, 188, 172), C(240, 234, 222), st(fold * .7 + w * .5 + fbm(h, 182, 60, 60) * .5, -1.8, 1.8)); return light(dirt(col, h, 183, (120, 104, 82), .6, .1, 170), H, .9)
def birch(h):
    r = np.random.default_rng(19); y, x = grid(h); col = mix(C(212, 206, 196), C(248, 246, 240), st(fbm(h, 191, 60, 10), -1.4, 1.4)); m = st(fbm(h, 192, 7, 46, 1.8), 1.25, 1.6); big = st(fbm(h, 193, 40, 60, 2.), 1.7, 2.1); col = mix(col, C(52, 46, 42), np.maximum(m * .85, big * .9)); return light(mix(col, C(176, 150, 120), st(fbm(h, 194, 120, 60), .8, 2) * .4), fbm(h, 195, 30, 8) * .6 - m * 2)
def metal(h):
    f = fbm(h, 201, 8, 8, 1.5); a = fbm(h, 202, 160, 60, 2.); s = np.clip(1 - np.abs(fbm(h, 203, 300, 5, 2.)) * 22, 0, 1) * st(fbm(h, 204, 90, 20), .5, 1.4); chip = st(a + f * .4, 1.35, 1.6); col = mix(C(206, 204, 200), C(238, 236, 232), st(a * .7 + f * .3, -1.5, 1.5)); col = mix(col, C(250, 248, 244), s * .5); col = mix(col, mix(C(112, 68, 46), C(160, 98, 62), st(f, -1, 1)), chip * .85); return light(dirt(col, h, 205, (110, 100, 90), .45), f * .3 - chip * 1.6)
def rust(h):
    f = fbm(h, 211, 9, 9, 1.5); a = fbm(h, 212, 90, 60, 2.); col = mix(C(140, 78, 48), C(222, 142, 88), st(f * .7 + a * .7, -1.8, 1.8)); col = mix(col, C(120, 104, 96), st(fbm(h, 213, 60, 40), .9, 1.8) * .7); return light(col, f * .9 + a * 1.2)
def snow(h): a = fbm(h, 221, 190, 90, 2.5); f = fbm(h, 222, 7, 7, 1.4); return light(mix(C(222, 230, 242), C(252, 253, 255), st(a * .7 + f * .35, -1.7, 1.5)), a * 3.4 + f * .35, .6, .5)
def ends(h):
    """торцы брёвен: круги 4 на 4 стада, 8 подряд"""
    y, x = grid(h); p = h; i = (x // p).astype(int); r = np.random.default_rng(23); w = fbm(h, 231, 60, 60) * 3; d = np.hypot(x % p - p / 2 + r.uniform(-9, 9, 8)[i % 8], y - h / 2 + r.uniform(-9, 9, 8)[i % 8]) + w; a = np.arctan2(y - h / 2, x % p - p / 2); R0 = np.hypot(x % p - p / 2, y - h / 2); ring = np.sin(d * .62) * .5 + np.sin(d * .23 + 1) * .3; cr = sum(np.clip(1 - np.abs(np.sin((a - r.uniform(0, 6.28, 8)[i % 8]) / 2)) * R0 / 2.2, 0, 1) * (R0 < p * r.uniform(.2, .5, 8)[i % 8]) for _ in range(3)); col = mix(C(176, 138, 98), C(226, 194, 150), st(ring + fbm(h, 232, 20, 20) * .3, -1, 1)); col = mix(col, C(150, 138, 122), st(fbm(h, 233, 120, 60), -.2, 1.6) * .6); col = mix(col, C(60, 44, 34), np.clip(cr, 0, 1) * .8); return light(mix(col, C(84, 66, 50), st(R0, p * .43, p * .47)), ring * .8 - np.clip(cr, 0, 1) * 5)


# лист: [(имя, высота полосы в стадах)]
SHEETS = [[(planks, 8), (painted, 8), (shingle, 8), (brick, 8)], [(plaster, 8), (concrete, 8), (masonry, 8), (sheet, 8)], [(tile, 8), (rock, 8), (log, 4), (beam, 4), (bark, 4), (fabric, 4)], [(ends, 4), (birch, 4), (metal, 2), (rust, 2), (snow, 4)]]
SAT = dict(tile=.62, rust=.6, sheet=.62, brick=.66, rock=.8, log=.8, planks=.78, shingle=.75, plaster=.75, masonry=.7)  # краски пыльные, не конфетные
def one(a):
    f, h = globals()[a[0]], a[1] * PX; c = f(h); g = (c @ np.array([.3, .59, .11]))[..., None]; c = g + (c - g) * SAT.get(a[0], .85); c = c.reshape(h // S, S, W // S, S, 3).mean((1, 3)); return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__":
    only = sys.argv[1:]; J = [(f.__name__, h) for q in SHEETS for f, h in q]
    with ProcessPoolExecutor(8) as ex: R = dict(zip([j[0] for j in J], ex.map(one, J)))
    for i, q in enumerate(SHEETS): Image.fromarray(np.concatenate([R[f.__name__] for f, _ in q])).save(f"{HERE}/tex{i}.png")
    print("текстуры", {n: [int(v) for v in R[n].mean((0, 1))] for n in R})
