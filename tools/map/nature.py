"""Деревья, камни и мелкая зелень. Корень в середине коробки."""
from houses import *
NAT = {}


def plant(H, S, n, r, h, hp, mat="wood"):
    """H высота, S ширина коробки, n вариантов; r, h ствол для пуль, hp прочность"""
    def deco(f):
        model(S, H, S, n, 0)(f); NAT[f.__name__] = dict(r=r, h=h, hp=hp, mat=mat, n=n, c=S / 2); return f
    return deco


def trunk(k, c, H, r, m, lean=0., seg=5, top=.12, n=9, roots=True):
    P = [np.array((c + lean * (q / seg) ** 2 * H + (jit(.25) if q else 0), H * q / seg - (1 if q == 0 else 0), c + (jit(.25) if q else 0))) for q in range(seg + 1)]
    for q in range(seg):
        a, b = 1 - (1 - top) * q / seg, 1 - (1 - top) * (q + 1) / seg; k.log(P[q], P[q + 1], r * a * (1.35 if q == 0 and roots else 1), m, r2=r * b, n=n if q < 3 else 6, ends=None, wob=.09 if q else .16, t=R.uniform(.9, 1.05))
    if roots and not k.low:
        for q in range(4): a = q * 1.57 + jit(.5); k.log((c + math.cos(a) * r * .7, r * 1.1, c + math.sin(a) * r * .7), (c + math.cos(a) * r * 2.5, -.5, c + math.sin(a) * r * 2.5), r * .42, m, r2=r * .2, n=5, ends=None)
    return lambda y: P[min(seg - 1, int(max(0, y) / H * seg))] + (P[min(seg, int(max(0, y) / H * seg) + 1)] - P[min(seg - 1, int(max(0, y) / H * seg))]) * ((max(0, y) / H * seg) % 1 if y < H else 1)


def conifer(k, H, r0, cell, tiers, per, m="bark", y0=.1, droop=.25, tr=1.5, lean=0., wide=.95, cell2=None):
    """ель: лапы ярусами, под каждой ещё одна темнее и короче, внутри у ствола густая тень. Низ и бока неровные"""
    c = k.W / 2; at = trunk(k, c, H * .97, tr, m, lean, top=.08); low = k.low; cell2 = cell2 or cell; side = R.uniform(0, 6.28); off = R.uniform(.06, .16)
    if low: tiers = int(tiers * .62); per = int(per * .8)
    for q in range(tiers):
        f = (q / tiers) ** .94; y = H * (y0 + (1 - y0) * f * .97); L0 = r0 * (1 - f) ** .8 + 1.7; n = max(4, int(per * (1 - f * .45))); a0 = q * 2.4 + jit(.3)
        for j in range(n):
            a = a0 + 6.283 * j / n + jit(.2); l = L0 * R.uniform(.72, 1.18) * (1 + off * math.cos(a - side)); e = .36 - droop * 1.7 * (1 - f) + jit(.1); d = np.array((math.cos(a), e, math.sin(a))); p = at(y) + (0, jit(H * .012), 0)
            nn = np.array((math.cos(a) * .8, .7, math.sin(a) * .8)); t = (.66 + .46 * f) * R.uniform(.84, 1.14); up = np.array((-math.sin(a) * jit(.9), 1, math.cos(a) * jit(.9))); card(k, p + d * .2, d, up, l * wide, l, cell if R.random() < .6 else cell2, bend=l * droop, n=nn, t=t, seg=1 if low else 2)
            if not low: card(k, p + d * l * .1 - (0, l * .1, 0), d + (0, .1, 0), (-math.sin(a) + jit(.5), jit(.5), math.cos(a) + jit(.5)), l * .62, l * R.uniform(.8, .95), cell2, bend=l * droop * .8, n=nn, t=t * .8, seg=1)  # иголки свисают под лапой
    for a in (0, 1.05, 2.1): card(k, at(H * .82), (math.cos(a) * .05, 1, math.sin(a) * .05), (math.cos(a), 0, math.sin(a)), H * .1, H * .19, cell, n=(math.cos(a) * .4, .8, math.sin(a) * .4), t=1.08, seg=1)
    if not low:
        for q in range(6): a = q * 2.4; y = H * y0 * R.uniform(.35, .95); k.log(at(y), at(y) + (math.cos(a) * R.uniform(2, 4.5), R.uniform(-.8, .3), math.sin(a) * R.uniform(2, 4.5)), .16, m, r2=.05, n=4, ends=None)  # сухие сучки внизу


@plant(72, 40, 3, 1.4, 60, 9)
def fir(k, i): conifer(k, (62, 70, 48)[i], (14, 16, 13)[i], "fir", (21, 23, 17)[i], 8, tr=(1.5, 1.8, 1.3)[i], y0=(.08, .13, .04)[i], cell2="fir2")


@plant(72, 40, 3, 1.4, 60, 9)
def snowfir(k, i): conifer(k, (62, 70, 50)[i], (15, 17, 13)[i], "firs", (20, 22, 16)[i], 8, tr=(1.5, 1.8, 1.3)[i], y0=(.08, .12, .05)[i], droop=.34)


@plant(84, 40, 3, 1.7, 74, 12)
def pine(k, i):
    """сосна: рыжий ствол, наверху густая шапка из лап, ниже сухие сучья"""
    H = (78, 68, 58)[i]; c = 20; at = trunk(k, c, H, (1.9, 1.7, 1.5)[i], "pine", (.05, -.07, .03)[i], top=.25)
    mid = at(H * .74)  # свет по шару вокруг середины кроны: снизу лапы тёмные, без белых бликов против солнца
    for q in range(34):
        f = q / 34; y = H * (.46 + .56 * f); a = q * 2.4 + jit(.3); L = (13.5 * math.sin(math.pi * (.24 + .7 * f)) + 2.5) * R.uniform(.75, 1.12); p = at(y); d = np.array((math.cos(a), .3, math.sin(a))); e = p + d * L
        if not k.low and q % 2 == 0: k.log(p, e, .4, "pine", r2=.12, n=4, ends=None)
        for s in range(4): o = e + np.array((jit(3.6), jit(1.6), jit(3.6))) - d * s * 2.7; w = R.uniform(8.5, 11.5); card(k, o, (math.cos(a + s * 1.4), .12 + jit(.35), math.sin(a + s * 1.4)), (jit(.5), 1, jit(.5)), w, w, "tuft", n=o - mid, t=(.72 + .5 * f) * (1 - .1 * s) + jit(.06), seg=1, mid=True)
    for q in range(7): a = q * 1.3; card(k, at(H) + (jit(2.4), 1 + jit(1.4), jit(2.4)), (math.cos(a), .25, math.sin(a)), (jit(.4), 1, jit(.4)), 9, 9, "tuft", n=(0, 1, 0), t=1.12, seg=1, mid=True)
    for q in range(5): a = q * 2.4; y = H * (.2 + .05 * q); k.log(at(y), at(y) + (math.cos(a) * R.uniform(2, 5), jit(.8), math.sin(a) * R.uniform(2, 5)), .22, "bark", r2=.06, n=4, ends=None)


def broad(k, H, r0, cell, m, tr, y0, cards, size, lean=0., dark=.62, lobes=11, tall=1.):
    """лиственное: сучья расходятся, на конце каждого своя шапка листвы, между шапками видно небо и ветки"""
    c = k.W / 2; at = trunk(k, c, H * .9, tr, m, lean, top=.14); C = []; mid = np.array((at(H * .6)[0], H * (y0 + 1) / 2, c))
    for q in range(lobes):
        f = q / (lobes - 1); y = H * (y0 + (.62 - y0) * f ** .9); a = q * 2.4 + jit(.35); out = r0 * (.72 * math.cos(1.35 * f ** 1.5) + .04) * R.uniform(.85, 1.12); top = H * (y0 + .1 + (.8 - y0) * f) + jit(H * .025)
        e = np.array((mid[0] + math.cos(a) * out, top, c + math.sin(a) * out)); p = at(y); w = (p + e) / 2 + np.array((math.cos(a) * out * .12, -H * .03, math.sin(a) * out * .12)); r = r0 * R.uniform(.36, .5) * (1.1 - .25 * f)
        if not k.low: k.log(p, w, tr * .42 * (1 - .4 * f), m, r2=tr * .26, n=6, ends=None); k.log(w, e, tr * .26, m, r2=tr * .07, n=5, ends=None)
        C.append((e, r))
    C.append((np.array((mid[0], H * (y0 + (1 - y0) * .55), c)), r0 * .62)); lobes += 1; per = cards // lobes  # тень внутри кроны
    for q, (e, r) in enumerate(C):
        for j in range(per):
            z = 1 - 1.75 * (j + .5) / per; a = j * 2.39996 + q; s_ = math.sqrt(max(0, 1 - z * z)); u = np.array((math.cos(a) * s_, z, math.sin(a) * s_)); g = R.uniform(.5, 1.05); p = e + u * np.array((r, r * .78 * tall, r)) * g
            n = u + np.array((jit(.9), jit(.9), jit(.9))); t = np.cross(n, (jit(1), jit(1), jit(1))); t /= np.linalg.norm(t); w = size * R.uniform(.75, 1.2)
            o = (p - mid) / np.array((r0, H * (1 - y0) / 2, r0)); depth = min(1, np.linalg.norm(o)); light = .3 * (z + .7) / 1.7 + .36 * depth + .34 * min(1, max(0, (p[1] / H - y0) / (1 - y0)))
            card(k, p, t, n, w, w, cell, n=u * .7 + o * .6 + (0, .4, 0), t=(dark + (1.16 - dark) * light) * R.uniform(.9, 1.08) * (.72 if q == lobes - 1 else 1), seg=1, mid=True)
    if not k.low:  # поросль у корней
        for q in range(4): a = q * 1.6 + jit(.5); w = R.uniform(3, 5); card(k, (c + math.cos(a) * tr * 2, -.3, c + math.sin(a) * tr * 2), (math.cos(a) * .3, 1, math.sin(a) * .3), (math.cos(a), 0, math.sin(a)), w * 1.2, w, "weeds" if q % 2 else "grass", n=(0, 1, 0), t=R.uniform(.6, .85), seg=1)


@plant(60, 36, 3, 1.0, 48, 6)
def birch(k, i): broad(k, (56, 48, 40)[i], (10.5, 9.5, 8)[i], "birch", "birch", (1.05, .95, .8)[i], .26, (210, 186, 150)[i], 7.4, (.03, -.06, .05)[i], .44, 12, 1.5)


@plant(56, 52, 3, 2.1, 40, 14)
def oak(k, i): broad(k, (50, 44, 36)[i], (20, 17, 14)[i], "oak", "bark", (2.3, 2., 1.6)[i], .24, (260, 220, 176)[i], 11., (0, .06, -.04)[i], .36, 13)


@plant(48, 40, 2, 1.0, 40, 6)
def palm(k, i):
    H = (40, 31)[i]; at = trunk(k, 20, H, 1.05, "palmw", (.16, -.12)[i], seg=9, top=.7, n=9)
    for q in range(16): a = q * 2.4; e = (.75, .4, .1, -.15)[q % 4]; card(k, at(H), (math.cos(a), e, math.sin(a)), (0, 1, 0), 6.2, R.uniform(14, 17), "palm", bend=9 - e * 4, n=(math.cos(a) * .4, 1, math.sin(a) * .4), t=R.uniform(.85, 1.12), seg=4)
    for q in range(5): a = q * 1.26; k.blob(at(H) + (math.cos(a) * 1.1, -1.1, math.sin(a) * 1.1), (1.3, 1.5, 1.3), "clay2", sub=1, rough=.05, flat=False)


@plant(26, 20, 3, 1.5, 20, 3)
def cactus(k, i):
    """сагуаро: гранёный ствол с рёбрами, ветки сначала вбок, потом вверх"""
    H = (21, 16, 9)[i]; c = 10; Y = np.array((0, 1., 0))
    def stem(P, r):  # P точки оси, r толщина у каждой; на рёбрах радиус больше, в ложбинах меньше
        P = [np.array(p, float) for p in P]; n = 12; G = []; o = RU.random() * 30
        for q, p in enumerate(P):
            d = P[min(q + 1, len(P) - 1)] - P[max(q - 1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1.)); u /= np.linalg.norm(u); w = np.cross(d, u)
            G.append([(p + (u * math.cos(a) + w * math.sin(a)) * r[q] * (1 if e % 2 else .8), u * math.cos(a) + w * math.sin(a)) for e in range(n) for a in [6.283 * e / n]])
        for q in range(len(P) - 1):
            k.fill((P[q] + P[q + 1]) / 2, np.abs(P[q + 1] - P[q]) / 2 + max(.7, r[q] * .8), np.eye(3), MAT["cactus"][2], r[q])
            for e in range(n): f = (e + 1) % n; a, b, g, h = G[q][e], G[q + 1][e], G[q + 1][f], G[q][f]; m = a[1] + h[1]; k.face("cactus", [a[0], b[0], g[0], h[0]], m / np.linalg.norm(m), (1.12 if e % 2 else .9) * (1 + .1 * q / len(P)), st=[(o + P[q][1], e * .3), (o + P[q + 1][1] + .01, e * .3), (o + P[q + 1][1] + .01, e * .3 + .3), (o + P[q][1], e * .3 + .3)])
        for e in range(n): f = (e + 1) % n; k.face("cactus", [G[-1][e][0], P[-1] + Y * r[-1] * .5, G[-1][f][0]], Y, 1.1)
    lean = (.6, -.5, .2)[i]; stem([(c, -.6, c), (c, H * .3, c), (c + lean * .6, H * .7, c), (c + lean, H * .95, c), (c + lean, H, c)], (1.35, 1.6, 1.5, 1.15, .6))
    for s, y, u in ((1, .36, .42), (-1, .5, .3), (1, .64, .2))[:(3, 2, 0)[i]]:
        x = c + s * 3.9; b = H * y; t = b + H * u; z = c + jit(1.2); stem([(c + s, b, c), (c + s * 2.7, b + .3, (c + z) / 2), (x, b + 1.7, z), (x + s * .2, (b + t) / 2 + 1, z), (x + s * .1, t - .5, z), (x + s * .1, t + .2, z)], (.8, .95, 1.05, 1.1, .9, .5))


@plant(20, 30, 4, 4.6, 9, 60, "concrete")
def rock(k, i):
    c = 15; s = (1, .75, 1.15, .6)[i]; k.blob((c, 2.6 * s, c), (13 * s, 11 * s, 10 * s), "rocks", seed=i * 7 + 1, sub=3 if i != 3 else 2, rough=.34, flat=False); k.blob((c + 5 * s, 1.6 * s, c + 3 * s), (8 * s, 6 * s, 7 * s), "rocks", seed=i * 7 + 2, sub=2, rough=.32, flat=False)
    if i != 3: k.blob((c - 5.4 * s, 1 * s, c + 3.4 * s), (5 * s, 4.4 * s, 5 * s), "rocks", seed=i * 7 + 3, sub=2, rough=.3, flat=False)
    if i % 2 == 0: k.blob((c - .4, 6.6 * s, c), (9 * s, 3.2 * s, 7 * s), "snow" if k.snow else "moss", seed=i + 40, sub=2, rough=.3, flat=False)


@plant(26, 36, 4, 5.4, 15, 80, "concrete")
def redrock(k, i):
    """песчаник: глыбы из слоёв, полосы разного цвета, выступы и ложбины по слоям"""
    c = 18; n0 = len(k.tri)
    L = (((0, 3.6, 0), (17, 12, 13), 3), ((7, 1.6, 4), (10, 8, 9), 2), ((-7, 1, 3), (7, 5, 7), 2)), (((0, 7, 0), (12, 21, 11), 3), ((3, 1.4, 2), (18, 8, 15), 2), ((-8, .8, -3), (6, 4.6, 6), 2)), (((0, 1.4, 0), (17, 7, 12), 3), ((8, .8, 5), (7, 4, 6), 2)), (((-3, 9, 0), (12, 27, 11), 3), ((6, 4.6, 2), (11, 16, 10), 2), ((1, 1.2, 0), (24, 8, 18), 2))
    for q, (p, z, sub) in enumerate(L[i]): k.blob((c + p[0], p[1], c + p[2]), z, "redrock", seed=q * 5 + i * 11 + 3, sub=sub, rough=.36, t=1, flat=sub == 2)
    for q in range(n0, len(k.tri)):
        w = k.tri[q]; y = sum(p[1] for p in w[1]) / 3; P = []
        for p in w[1]: g = 1 + .07 * math.sin(p[1] * 1.9 + i) + .035 * math.sin(p[1] * 4.3); P.append(np.array((c + (p[0] - c) * g, p[1], c + (p[2] - c) * g)))
        k.tri[q] = (w[0], P, w[2], w[3] * (1 + .13 * math.sin(y * 1.9 + i + 1) + .07 * math.sin(y * 5.1)), w[4])


@plant(44, 40, 2, 1.2, 34, 5)
def dead(k, i):
    H = (38, 28)[i]; at = trunk(k, 20, H, 1.4, "old" if i else "bark", (.08, -.1)[i], top=.12)
    def br(p, a, L, r, d):
        e = p + np.array((math.cos(a) * L, L * R.uniform(.3, .9), math.sin(a) * L)); k.log(p, e, r, "bark", r2=r * .35, n=5, ends=None)
        if d and not k.low: [br(p + (e - p) * f, a + s * R.uniform(.5, 1), L * .55, r * .45, d - 1) for f, s in ((.5, 1), (.75, -1))]
    for q in range(7): br(at(H * (.35 + .09 * q)), q * 2.4, 11 * (1 - q * .1), .5, 1)


@plant(14, 22, 3, 0, 0, 1)
def bush(k, i):
    c = 11; n = (44, 34, 24)[i]; rr = (7.2, 6, 5)[i]; hh = (7.5, 6, 4.6)[i]
    for q in range(n): a = q * 2.4; r = rr * math.sqrt((q + .5) / n); y = hh * (1 - (r / rr / 1.08) ** 2) * R.uniform(.55, 1) + .9; w = R.uniform(5, 7.4); n_ = np.array((math.cos(a) * r / rr + jit(.5), .8 + jit(.4), math.sin(a) * r / rr + jit(.5))); card(k, (c + math.cos(a) * r, y, c + math.sin(a) * r), (math.cos(a + 1.3), jit(.7), math.sin(a + 1.3)), n_, w, w, "bush" if i != 1 else "oak", n=(math.cos(a) * r / rr, .9, math.sin(a) * r / rr), t=.5 + .6 * y / hh, seg=1, mid=True)


@plant(10, 24, 3, 0, 0, 1)
def fern(k, i):
    """куртина папоротника"""
    for q in range((9, 7, 11)[i]): a = q * 2.4; r = 1.25 * math.sqrt(q) * 2; b = a + jit(.6); w = R.uniform(6, 9); card(k, (12 + math.cos(a) * r, -.4, 12 + math.sin(a) * r), (math.cos(b) * .35, 1, math.sin(b) * .35), (math.cos(b), 0, math.sin(b)), w * 1.25, w * .7, "fern", n=(0, 1, 0), t=R.uniform(.7, 1.08), seg=1)


@plant(10, 24, 6, 0, 0, 1)
def grass(k, i):
    """кусок густой травы 14 на 14: лужайка, высокая, бурьян, сухая, осока, опавший лист"""
    cell = (("lawn", "grass"), ("grass", "lawn", "grass", "weeds"), ("weeds", "grass", "weeds"), ("dry", "dry", "weeds"), ("reed", "grass"), ("litter",))[i]; n = (22, 24, 22, 20, 18, 3)[i]; h0 = (2.2, 3.1, 3.6, 2.7, 4.2, 0)[i]
    for q in range(n):
        if i == 5: a = q * 2.1; card(k, (12 + math.cos(a) * 3.4, .5 + q * .06, 12 + math.sin(a) * 3.4), (math.cos(a * 3), 0, math.sin(a * 3)), (0, 1, 0), 9, 9, "litter", n=(0, 1, 0), t=R.uniform(.8, 1), seg=1, mid=True); continue
        a = q * 2.39996; r = 7.4 * math.sqrt((q + .5) / n); b = a * 1.7 + jit(.8); h = h0 * R.uniform(.7, 1.3); card(k, (12 + math.cos(a) * r, -.35, 12 + math.sin(a) * r), (jit(.24), 1, jit(.24)), (math.cos(b), 0, math.sin(b)), h * R.uniform(1.5, 1.9), h, cell[q % len(cell)], n=(0, 1, 0), t=R.uniform(.7, 1.1), seg=1)


@plant(8, 14, 3, 1.4, 3, 6)
def stump(k, i):
    c = 7; r = (1.7, 1.3, 2.1)[i]; k.log((c, -.6, c), (c, (2.4, 1.6, 3)[i], c), r * 1.2, "bark", r2=r, n=10, wob=.1)
    for q in range(5): a = q * 1.26; k.log((c + math.cos(a) * r * .7, 1, c + math.sin(a) * r * .7), (c + math.cos(a) * r * 2.3, -.4, c + math.sin(a) * r * 2.3), r * .4, "bark", r2=.2, n=5, ends=None)
    if i == 0: k.beam((c + .4, 2.3, c), (c + 3.6, 5.2, c + .4), .28, .4, "end"); k.box((c + .3, 2.5, c), (1.7, 1.5, .3), "metal", rot(rz=42))
    k.blob((c - .5, (2.4, 1.6, 3)[i], c), (r * 1.4, .7, r * 1.2), "snow" if k.snow else "moss", seed=i, sub=2, rough=.2, flat=False)


@plant(10, 40, 2, 0, 3, 8)
def fallen(k, i):
    """упавший ствол: укрытие лёжа"""
    a, b = np.array((4, 1.2, 18.)), np.array((36, 2.2, 22.)); k.log(a, b, 1.9, "bark", r2=1.3, n=9, wob=.08)
    for q in range(5): p = a + (b - a) * (.35 + q * .14); e = p + np.array((jit(2), 4 + jit(1.5), (-1) ** q * 3.)); k.log(p, e, .4, "bark", r2=.16, n=5, ends=None)
    for q in range(6): x = q * 1.05; k.log(a, a + (-2.4 + jit(.6), math.cos(x) * 3.4, math.sin(x) * 3.4), .55, "bark", r2=.15, n=5, ends=None)
    for q in range(3): k.blob(a + (b - a) * (.2 + q * .28) + (0, 1.4, 0), (6, 1.2, 2.6), "snow" if k.snow else "moss", seed=q, sub=2, rough=.25, flat=False)
