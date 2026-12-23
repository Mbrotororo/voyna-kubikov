"""Постройки, которые не дома: вышки, ангары, мост, рынок, праздник, нефть, базы и мелочи."""
from houses import *


@model(22, 62, 22, 1)
def tower(k, i):
    """дозорная и охотничья вышка"""
    for x, z in ((3.5, 3.5), (18.5, 3.5), (3.5, 18.5), (18.5, 18.5)): k.box((x, .8, z), (3, 1.6, 3), "concrete", b=.2); k.log((x, 1, z), (x + (11 - x) * .12, 43, z + (11 - z) * .12), .85, "log", r2=.7, n=8)
    for f in range(3):
        y0, y1 = 3 + f * 13, 14 + f * 13; g = lambda y: 7.5 * (1 - .12 * y / 42)
        for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            P = lambda c, y: (11 + c[0] * g(y), y, 11 + c[1] * g(y))
            k.beam(P(a, y0), P(b, y1), .5, .7, "board"); k.beam(P(b, y0), P(a, y1), .5, .7, "board", vox=False); k.beam(P(a, y1 + .8), P(b, y1 + .8), .6, .9, "board")
    planks(k, .6, 21.4, .6, 21.4, 43.2, "plank", th=.9, hole=(9, 13, .6, 5))
    for z in (3, 11, 19): k.beam((.6, 42.3, z), (21.4, 42.3, z), .8, .9, "board")
    for a, b in (((1, 1), (8.6, 1)), ((13.4, 1), (21, 1)), ((21, 1), (21, 21)), ((21, 21), (1, 21)), ((1, 21), (1, 1))): siding(k, a, b, 43.6, 47.6, .9, "plank", w=1.3)
    for x, z in ((1.2, 1.2), (20.8, 1.2), (1.2, 20.8), (20.8, 20.8)): k.box((x, 49.5, z), (1, 12, 1), "board")
    for sg in (1, -1): shingles(k, .2, 21.8, 54.2, 11 - sg * 11, 28 * sg, 12.6, "shingle" if not k.snow else "sheet")
    if k.snow:
        for sg in (1, -1): a = math.radians(28); blanket(k, np.array((0., 54.8, 11 - sg * 11)), np.array((22, 0, 0.)), np.array((0, math.sin(a), math.cos(a) * sg)) * 12.5, np.array((0, math.cos(a), -math.sin(a) * sg)), 1.2, open_=True)
    ladder(k, (11, 0, 1.4), (11, 45, 2.4), 2.4); k.box((11, 53.8, 11), (.9, 1.2, .9), "lampY")
    if not k.low: crate(k, (17.4, 45.2, 17.4), 2.8); k.box((5, 44.6, 17.5), (4, 1.6, 2), "green", b=.1)


@model(244, 36, 44, 1)
def bridge(k, i):
    for x in (0, 244): k.box((3 if x == 0 else 241, 12, 22), (6, 24, 44), "concrete", b=.3)
    for x in range(45, 204, 39):
        for z in (8, 36): k.log((x, -.5, z), (x, 21, z), 3, "concrete", r2=2.5, n=10, wob=0); k.box((x, 1.4, z), (8.5, 3, 8.5), "stone", b=.5)
        k.box((x, 21.5, 22), (8, 3, 42), "concrete", b=.4)
    n = 1 if k.low else 6
    for j in range(n): w = 244 / n; k.box((w * (j + .5), 25.2, 22), (w - .15, 3.6, 43.6), "concrete", b=.15, t=R.uniform(.92, 1.04))
    for z in (3, 11, 33, 41): k.box((122, 23, z), (244, 1.6, 1), "rust")
    k.box((122, 27.4, 22), (244, .8, 36), "road", vm=12, t=.95)
    for z in (1.6, 42.4):
        k.box((122, 28, z), (244, 1.8, 2.4), "concrete", b=.15); k.box((122, 33.6, z), (244, .6, .7), "metal"); k.box((122, 31.2, z), (244, .4, .5), "metal", vox=False)
        for x in range(1, 244, 9): k.box((x, 31, z), (.6, 5.4, .8), "metal", vox=x % 2 == 0, skip="ud")


def arc(k, W, D, h, z0, z1, m, n=16, th=.7, x0=0., base=0.):
    """свод из гофра"""
    r = W / 2; P = [(x0 + r - math.cos(math.pi * q / n) * r, base + math.sin(math.pi * q / n) * h) for q in range(n + 1)]
    for (a, b), (c, d) in zip(P, P[1:]):
        L = math.hypot(c - a, d - b) + .1; M = rot(rz=math.degrees(math.atan2(d - b, c - a))); q = z0; j = 0
        k.box(((a + c) / 2, (b + d) / 2, (z0 + z1) / 2), (L, th, z1 - z0), m, M, t=1, skip="lr" if z1 - z0 > 3 else "lrd", st="h" if m == "metal" else None, uv0=(0, 0) if m != "metal" else None)


@model(84, 46, 78, 2)
def hangar(k, i):
    """ангар под самолёт: гофрированный свод, рёбра, раздвижные ворота, задняя стена, свет"""
    m = ("sheet", "sand")[i] if i == 0 else "rust"; k.box((42, .5, 39), (84, 1, 78), "concrete", t=.9); arc(k, 83, 78, 40, .5, 77, m, 10 if k.low else 16, base=2.)
    for x in (.8, 83.2): k.box((x, 1.6, 39), (1.6, 3.2, 77), "concrete", b=.15)
    if not k.low:
        for z in (1.2, 15, 29, 43, 57, 71): arc(k, 81, 78, 38.8, z, z + .9, "metal", 10, .9, 1., 2.)
        for q in range(-3, 4): x = 42 + q * 11.5; y = 2 + 40 * math.sqrt(max(0, 1 - ((x - 42) / 41.5) ** 2)) - 1.2; k.box((x, y, 38), (.5, .7, 76), "metal", vox=False)
    n = 8 if k.low else 20
    for q in range(n):  # задняя стена
        a, b = q / n * 83 + .5, (q + 1) / n * 83 + .5; f = lambda x: 2 + 40 * math.sqrt(max(0, 1 - ((x - 42) / 41.5) ** 2)); y = min(f(a), f(b)) if q not in (0, n - 1) else max(f(a), f(b)) * .6
        k.box(((a + b) / 2, y / 2 + .5, 76.4), (b - a - .06, y, .9), m, t=R.uniform(.85, 1.05))
    for sx in (-1, 1):  # створки ворот отодвинуты
        k.box((42 + sx * 34, 11, -.0 + 1.2), (12, 21, .8), "green" if i == 0 else "old", b=.1)
        if not k.low: [k.box((42 + sx * 34 + q * 4, 11, .6), (.5, 21, .5), "dark", vox=False) for q in (-1, 0, 1)]
    if not k.low:
        for z in (16, 38, 60): k.box((42, 39.4, z), (6, .5, 1.6), "paint", vox=False); k.box((42, 39.1, z), (5.4, .3, 1.1), "lampY", vox=False)
        k.box((42, 1.05, 34), (.8, .12, 60), "lampY", vox=False, t=.6)
        for q in range(4): barrel(k, 8 + (q % 2) * 3.2, 1, 66 + q // 2 * 3.2, "rust" if q % 3 else "red")
        crate(k, (72, 3.6, 68), 5); crate(k, (77, 3, 63), 4, r=12); crate(k, (72.6, 7.8, 68), 3.4, r=25); k.box((70, 3.2, 52), (9, .5, 4), "metal"); [k.box((70 + a, 2, 52 + b), (.4, 2.4, .4), "metal") for a in (-4, 4) for b in (-1.6, 1.6)]; k.box((70, 4.2, 52), (3, 1.4, 2), "red", b=.15); ladder(k, (14, 1, 74), (14, 20, 75.4))


@model(62, 62, 44, 4)
def hq(k, i):
    """штаб: бетон, бронированные ставни, мешки на крыше, антенна"""
    k.glazed = True; side = "lampR" if i % 2 == 0 else "lampB"; pt = "red" if i % 2 == 0 else "blue"; x0, x1, z0, z1 = 3., 59., 4., 40.; k.box((31, .8, 22), (60, 1.6, 40), "concrete", b=.2, t=.85)
    for f in range(2):
        y = 1.6 + f * 14; W_ = lambda c: (c - 2.6, c + 2.6, y + 5.6, y + 8.4); cs = [6, 16, 40, 50]
        wall(k, (x0, z0), (x1, z0), y, y + 14, 2.2, "concrete", ([(23.6, 32.4, y, y + 10)] if f == 0 else [W_(28)]) + [W_(c) for c in cs]); wall(k, (x0, z1), (x1, z1), y, y + 14, 2.2, "concrete", [W_(c) for c in (8, 28, 48)])
        for x in (x0, x1): wall(k, (x, z0), (x, z1), y, y + 14, 2.2, "concrete", [W_(c) for c in (10, 26)])
        if k.low == "low":  # издалека бойницы: тёмные полосы на стене
            for c in cs + [28] * f: k.box((x0 + c, y + 7, z0 - 1.2), (5.2, 2.8, .15), "dark", skip="f")
            for c in (8, 28, 48): k.box((x0 + c, y + 7, z1 + 1.2), (5.2, 2.8, .15), "dark", skip="b")
            for c in (10, 26): k.box((x0 - 1.2, y + 7, z0 + c), (.15, 2.8, 5.2), "dark", skip="r"); k.box((x1 + 1.2, y + 7, z0 + c), (.15, 2.8, 5.2), "dark", skip="l")
        k.box((31, y + 13.6, 22), (55, .8, 35), "concrete") if f else (k.box((21.5, y + 13.6, 22), (36, .8, 35), "concrete"), k.box((49, y + 13.6, 15), (19, .8, 21), "concrete"))
        wall(k, (30, z0 + 1), (30, z1 - 1), y, y + 13.4, 1, "plaster", [(12, 18, y, y + 9)])
        for c in cs + ([28] if f else []):
            if not k.low: k.box((x0 + c, y + 9.4, z0 - 1.9), (6, .35, 2), "metal", rot(rx=-24), vox=False); [k.box((x0 + c, y + 5.4 + q * 3.2, z0 - 1.15), (6, .5, .5), "dark", vox=False) for q in (0, 1)]
    for q in range(12): k.box((40.6 + q * 1.4, 1.6 + (q + 1) * .58, 35), (1.5, (q + 1) * 1.16, 7), "concrete", t=.9)
    for z in (z0 - 1.2, z1 + 1.2): k.box((31, 15.6, z), (58.6, 1.4, .3), pt, vox=False)
    if not k.low:
        for r_ in range(2):
            for z in (z0, z1):
                q = x0 + (r_ % 2) * 1.4
                while q < x1 - 2: k.bag((q + 1.6, 30.7 + r_ * 1.4, z), (3.5, 1.7, 2.5)); q += 3.2
            for x in (x0, x1):
                q = z0 + 2 + (r_ % 2) * 1.4
                while q < z1 - 3: k.bag((x, 30.7 + r_ * 1.4, q + 1.6), (2.5, 1.7, 3.5), ax=2); q += 3.2
    else: [k.box((31, 31, z), (56, 3, 2), "sand") for z in (z0, z1)]; [k.box((x, 31, 22), (2, 3, 36), "sand") for x in (x0, x1)]
    ax, az = 51, 12; k.log((ax, 29, az), (ax, 58, az), .5, "metal", r2=.25, n=6); k.box((ax, 59, az), (1.3, 1.3, 1.3), side)
    for q in (38, 46, 53): k.box((ax, q, az), (6 - (q - 38) * .25, .25, .25), "metal", vox=False); k.box((ax, q + 1, az), (.25, .25, 5 - (q - 38) * .2), "metal", vox=False)
    k.log((14, 31, 14), (14, 34, 14), .5, "metal"); k.log((14, 34.5, 14), (15.2, 36.2, 14), 1, "paint", r2=3.6, n=16, wob=0); k.box((26, 31.6, 30), (7, 4, 5), "sheet", b=.2); k.box((31, 13, z0 - 1.6), (11, .8, 3.6), "metal")


@model(34, 24, 34, 3)
def tank(k, i):
    m = ("paint", "rust", "sheet")[i]; k.log((17, 0, 17), (17, 1, 17), 16, "concrete", n=24, wob=0); 
    for y in range(3): k.log((17, 1 + y * 6, 17), (17, 7 + y * 6, 17), 14.4, m, n=10 if k.low else 24, wob=0, ends=m, t=(1, .93, 1.03)[y]); k.log((17, 6.8 + y * 6, 17), (17, 7.2 + y * 6, 17), 14.7, m, n=10 if k.low else 24, wob=0, t=.7, vox=False)
    k.log((17, 19, 17), (17, 21.4, 17), 14.4, m, r2=3, n=10 if k.low else 24, wob=0, ends=m)
    y0 = k.v.copy(); c = np.sqrt((k.c[..., 0] - 17) ** 2 + (k.c[..., 2] - 17) ** 2); k.v[(c < 12.6) & (k.c[..., 1] > 1.5) & (k.c[..., 1] < 18)] = 0
    ladder(k, (17, 1, 31.9), (17, 20, 31.9)); k.log((30, 2.5, 17), (33.6, 2.5, 17), .8, "red", n=8)
    if not k.low:
        for q in range(16): a = q / 16 * 6.283; k.box((17 + math.cos(a) * 14, 20.6, 17 + math.sin(a) * 14), (.25, 3, .25), "metal", vox=False); b = a + 6.283 / 16; k.beam((17 + math.cos(a) * 14, 22, 17 + math.sin(a) * 14), (17 + math.cos(b) * 14, 22, 17 + math.sin(b) * 14), .22, .22, "metal", vox=False)


@model(40, 14, 3, 2)
def wall_(k, i):
    k.box((20, .8, 1.5), (40, 1.6, 3), "concrete", b=.2, t=.85)
    for q in range(4): k.box((5 + q * 10, 7, 1.5), (9.4, 11.6, 1), "concrete", b=.18, t=R.uniform(.88, 1.05)); k.box((5 + q * 10, 7, 1.5), (7.6, 9.4, 1.4), "concrete", b=.3, vox=False, t=R.uniform(.9, 1.05))
    for q in range(5): k.box((min(39.2, max(.8, q * 10)), 7, 1.5), (1.4, 13, 2.2), "concrete", b=.15, t=.9)
    if not k.low and i == 0: [k.log((0, 13 + q * .45, 1.5), (40, 13 + q * .45, 1.5), .07, "dark", n=4, vox=False) for q in range(2)]


@model(40, 9, 3, 3)
def fence(k, i):
    if i == 2:  # жерди
        for q in range(5): k.log((.7 + q * 9.6, 0, 1.5), (.7 + q * 9.6, 5.8 + jit(.4), 1.5), .42, "log", n=7)
        for y in (2, 3.6, 5): k.log((0, y + jit(.2), 1.5), (40, y + jit(.2), 1.5), .28, "log", n=6)
        return
    for y in (2, 5.4): k.box((20, y, 1.2), (40, .5, .4), "board")
    if k.low: k.box((20, 3.8, 1.7), (40, 7, .4), "old"); return
    x = .1
    while x < 39.6:
        w = R.uniform(1., 1.35)
        if R.random() > .06: h = 7 + jit(.5); k.box((x + w / 2, h / 2 + .2, 1.7), (w - .1, h, .28), "old" if i == 0 else "white", rot(rz=jit(1.6)), t=R.uniform(.8, 1.12))
        x += w + .35
    for q in range(5): k.box((.6 + q * 9.7, 3.9, .8), (.7, 7.8, .7), "board")


@model(24, 7, 14, 2)
def bags(k, i):
    def row(a, b, n, h):
        for y in range(h):
            for j in range(n - (y % 2)):
                q = (j + .5 + (y % 2) * .5) / n; k.bag((a[0] + (b[0] - a[0]) * q, .75 + y * 1.25, a[1] + (b[1] - a[1]) * q + jit(.15)), (3.7, 1.65, 2.6) if abs(a[1] - b[1]) < 3 else (2.6, 1.65, 3.7), ax=0 if abs(a[1] - b[1]) < 3 else 2)
    row((1, 2), (23, 2), 7, 4); row((2, 3), (2, 13), 3, 3); row((22, 3), (22, 13), 3, 3)


@model(30, 14, 17, 2)
def logs(k, i):
    for x in (6, 24): [k.box((x, 5, z), (.8, 10, .8), "board") for z in (.8, 16.2)]
    n = 6
    for y in range(5 if i == 0 else 3):
        for j in range(n - y):
            r = 1.32; k.log((R.uniform(.2, 1.2), 1.4 + y * 2.3, 2 + y * 1.3 + j * 2.55), (R.uniform(28.6, 29.8), 1.4 + y * 2.3, 2 + y * 1.3 + j * 2.55), r * R.uniform(.9, 1), "log", n=9, r2=r * R.uniform(.8, .95))


@model(66, 34, 66, 2)
def saw(k, i):
    """лесопилка: навес на столбах, пила, рельсы, доски"""
    k.box((33, .5, 33), (62, 1, 40), "old", t=.7)
    for x in (4, 18.5, 33, 47.5, 62):
        for z in (15, 51): k.log((x, 0, z), (x, 17, z), .9, "log", n=8)
        k.beam((x, 17, 14), (x, 17, 52), 1, 1.2, "board"); k.beam((x, 17, 33), (x, 29, 33), .9, .9, "board"); k.beam((x, 17.5, 16), (x, 28, 33), .7, .9, "board", vox=False); k.beam((x, 17.5, 50), (x, 28, 33), .7, .9, "board", vox=False)
    gable_roof(k, 4, 62, 15, 51, 17.6, 33, over=2.6, side=1.8, m="sheet" if i == 0 else "shingle", snow=k.snow, wall="old")
    siding(k, (4, 15), (62, 15), 1, 12, 1, "old", vert=True)
    for z in (30, 36): k.box((33, 1.9, z), (50, .5, .5), "rust")
    k.box((33, 3, 33), (9, 3.6, 8), "green", b=.2); k.log((33, 6, 32.6), (33, 6, 33.4), 3.6, "metal", n=22, wob=0); k.log((12, 4.4, 33), (27, 4.4, 33), 1.5, "log", n=10)
    if not k.low:
        for a in range(4):
            for y in range(6): k.box((54 + jit(.2), 1.4 + y * .75, 21 + a * 2.6), (12, .6, 2.3), "plank", t=R.uniform(.85, 1.15))
        k.blob((33, 1.4, 42), (12, 4.5, 8), "hay", seed=3, rough=.1); crate(k, (9, 2.8, 20), 3.4); barrel(k, 14, 1, 20)


@model(20, 17, 16, 6)
def stall(k, i):
    c = ("cloth", "blue", "canvas", "green", "red", "canvas")[i]
    for x in (1.4, 18.6):
        for z, h in ((1.4, 13.6), (14.6, 10.6)): k.box((x, h / 2, z), (.7, h, .7), "board")
    k.box((10, 3.9, 13), (18, .5, 4), "plank", b=.08); siding(k, (1.4, 14.6), (18.6, 14.6), .2, 3.7, .7, "old" if i % 2 else "plank", w=1.1); k.box((10, 6, 1.6), (17, .4, 2.6), "plank"); k.box((10, 9.4, 1.6), (17, .4, 2.6), "plank")
    n = 2 if k.low else 9
    for j in range(n):
        w = 19.6 / n; mm = c if j % 2 == 0 else "white"; x = .2 + (j + .5) * w; k.beam((x, 14.2, .4), (x, 11.2, 15.6), w + .02, .22, mm, vm=21); k.box((x, 10.6, 15.6), (w - .04, 1.4, .2), mm, vm=21, vox=False)
    if k.snow: blanket(k, np.array((.1, 11.4, 15.7)), np.array((19.8, 0, 0)), np.array((0, 3, -15.2)), np.array((0, .98, .2)), .9)
    if not k.low:
        for j in range(5): x = 3 + j * 3.5; k.box((x, 4.7, 13), (2.8, 1.1, 2.8), "board", vox=j % 2 == 0); [k.blob((x + jit(.8), 5.4, 13 + jit(.8)), (.95, .95, .95), ("red", "green", "lampY", "cloth", "hay")[(j + i) % 5] if (j + i) % 5 != 2 else "hay", seed=q, sub=1, rough=.03, flat=False, vox=False) for q in range(5)]
        for j in range(6): k.log((3 + j * 2.8, 6.2, 1.6), (3 + j * 2.8, 7.9, 1.6), .55, ("clay2", "green", "white")[j % 3], r2=.4, n=8, vox=False, ends="dark")
        crate(k, (3, 1.5, 9), 2.6); k.box((10, 10.4, 14.6), (.8, 1.1, .8), "lampY")


@model(26, 64, 26, 2)
def watertower(k, i):
    for x, z in ((5, 5), (21, 5), (5, 21), (21, 21)): k.box((x, .7, z), (3.4, 1.4, 3.4), "concrete", b=.2); k.beam((x, 1, z), (13 + (x - 13) * .75, 40, 13 + (z - 13) * .75), 1, 1, "rust" if i else "metal")
    for y0, y1 in ((3, 20), (20, 38)):
        g = lambda y: 8 * (1 - .25 * y / 40)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): P = lambda c, y: (13 + c[0] * g(y), y, 13 + c[1] * g(y)); k.beam(P(a, y0), P(b, y1), .35, .35, "metal"); k.beam(P(b, y0), P(a, y1), .35, .35, "metal", vox=False); k.beam(P(a, y1), P(b, y1), .5, .7, "metal")
    k.box((13, 40.4, 13), (19, 1, 19), "old", b=.1); n = 10 if k.low else 22
    if i == 0:
        for q in range(n): a = q / n * 6.283; k.box((13 + math.cos(a) * 9, 48.5, 13 + math.sin(a) * 9), (.7, 15, 2 * math.pi * 9 / n - .05), "old", rot(ry=-math.degrees(a)), t=R.uniform(.82, 1.1))
        for y in (43, 48.5, 54): k.log((13, y - .2, 13), (13, y + .2, 13), 9.5, "rust", n=22, wob=0, vox=False)
    else: k.log((13, 41, 13), (13, 56, 13), 9.4, "rust", n=n, wob=.0)
    k.log((13, 56, 13), (13, 62, 13), 10.2, "sheet", r2=.6, n=n, wob=0); k.log((13, 1, 13), (13, 41, 13), .8, "rust", n=8); ladder(k, (13, 0, 4), (13, 41, 6.4), 1.8, "metal")


@model(30, 84, 30, 2)
def derrick(k, i):
    k.box((15, .8, 15), (29, 1.6, 29), "concrete", b=.2, t=.9); g = lambda y: 12.5 * (1 - .74 * (y - 1.6) / 76); C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); P = lambda c, y: (15 + c[0] * g(y), y, 15 + c[1] * g(y))
    for c in C: k.beam(P(c, 1.6), P(c, 77.6), .9, .9, "metal" if i == 0 else "rust")
    y = 1.6; h = 11.
    while y < 76:
        e = min(77.6, y + h)
        for a, b in zip(C, C[1:] + C[:1]): k.beam(P(a, e), P(b, e), .5, .6, "metal"); k.beam(P(a, y), P(b, e), .32, .32, "metal"); k.beam(P(b, y), P(a, e), .32, .32, "metal", vox=False)
        y = e; h *= .93
    k.box((15, 78.4, 15), (8, 1.2, 8), "rust", b=.1); k.box((15, 81, 15), (2, 3, 2), "lampR", b=.2); k.log((15, 1.6, 15), (15, 74, 15), .45, "dark", n=7); k.log((15, 40, 15), (15, 46, 15), 1.4, "red", n=10)
    k.box((9, 4.6, 15), (6, 5.6, 8), "green" if i else "red", b=.3); planks(k, 5, 25, 5, 25, 12, "sheet", hole=(12, 18, 12, 18)); ladder(k, (15, 1.6, 27.4), (15, 76, 18.2), 1.6, "metal")
    if not k.low: [barrel(k, 24, 1.6, 20 + q * 3) for q in range(2)]; k.log((18, 2.6, 15), (30, 2.6, 15), .7, "rust", n=8); k.log((25, 2.6, 13.4), (25, 2.6, 16.6), 1.3, "red", n=12)


@model(100, 40, 60, 2)
def hall(k, i):
    """заводской цех: кирпич, большие окна, зубчатая крыша"""
    k.glazed = True
    x0, x1, z0, z1 = 3., 97., 4., 56.; top = 26; k.box((50, .6, 30), (98, 1.2, 56), "concrete", t=.85)
    W_ = lambda c: (c - 4.5, c + 4.5, 7, 20); cs = [9, 23, 71, 85]
    wall(k, (x0, z1), (x1, z1), 1, top, 2, "brick", [(38, 56, 1, 18)] + [W_(c) for c in cs]); wall(k, (x0, z0), (x1, z0), 1, top, 2, "brick", [W_(c) for c in (9, 28, 47, 66, 85)])
    for x in (x0, x1): wall(k, (x, z0), (x, z1), 1, top, 2, "brick", [W_(14), W_(38)])
    G = lambda c, ax: window(k, c, 9, 13, ax, m="metal")
    for c in cs: G((x0 + c, 13.5, z1), "x")
    for c in (9, 28, 47, 66, 85): G((x0 + c, 13.5, z0), "x")
    for x in (x0, x1): [G((x, 13.5, z0 + c), "z") for c in (14, 38)]
    if not k.low:
        for q in range(8): [k.box((x0 + q * 13.4, 13.5, z), (2.2, 25, 1.2), "brick", vox=False, t=.9) for z in (z0 - 1.4, z1 + 1.4)]
    k.box((50, top + .3, z0), (97, 1.4, 3.4), "concrete", b=.2); k.box((50, top + .3, z1), (97, 1.4, 3.4), "concrete", b=.2)
    for q in range(4):  # шеды
        a = x0 + q * 23.5; k.prism([(z0, top), (z1, top), (z1, top + .8), (z0, top + .8)], a, a + 23.5, "concrete"); k.beam((a + .4, top + 1, 30), (a + 22.6, top + 11, 30), 53, .7, "sheet" if not k.snow else "snow"); k.box((a + 22.9, top + 5.6, 30), (.5, 10, 52), "glass")
        for z in (z0 + .5, z1 - .5): b = [(a, top + .5), (a + 23, top + .5), (a + 23, top + 10.8)]; k.face("brick", [(x, y, z + (.5 if z > 30 else -.5)) for x, y in b], np.array((0, 0, 1. if z > 30 else -1.)), .95)
        for z in (z0 + .5, z1 - .5): [k.fill(np.array((a + s + .5, top + s * .22 + .5, z)), np.array((.5, s * .22 + .5, .5)), np.eye(3), 1) for s in range(23)]
    for x in (26, 50, 74): [k.box((x, 13, z), (1.2, 26, 1.2), "rust") for z in (18, 42)]
    if not k.low:
        k.box((20, 4, 20), (14, 6, 9), "green", b=.4); k.log((20, 8, 20), (32, 8, 20), 1.6, "metal", n=12); k.box((78, 3.4, 40), (16, 1, 6), "metal"); [crate(k, (76 + q * 5, 3.2, 14), 4, r=q * 9) for q in range(3)]; k.log((4, 23, 12), (96, 23, 12), .9, "rust", n=9)


@model(19, 132, 19, 1)
def stack(k, i):
    n = 10 if k.low else 20; k.box((9.5, 3, 9.5), (18.6, 6, 18.6), "concrete", b=.4)
    for q in range(9): y = 6 + q * 14; r = 8.4 - q * .42; k.log((9.5, y, 9.5), (9.5, y + 14, 9.5), r, "brick" if q < 6 else ("red" if q % 2 == 0 else "paint"), r2=r - .42, n=n, wob=0, vm=1) if False else k.log((9.5, y, 9.5), (9.5, y + 14, 9.5), r, "brick" if q < 6 else ("red" if q % 2 == 0 else "paint"), r2=r - .42, n=n, wob=0); k.log((9.5, y + 13.4, 9.5), (9.5, y + 14, 9.5), r - .1, "metal", n=n, wob=0, vox=False)
    c = np.sqrt((k.c[..., 0] - 9.5) ** 2 + (k.c[..., 2] - 9.5) ** 2); k.v[(c < 2.8) & (k.c[..., 1] > 7)] = 0; k.log((9.5, 131.4, 9.5), (9.5, 131.8, 9.5), 3.8, "dark", n=n, wob=0, vox=False); ladder(k, (9.5, 6, 18), (9.5, 130, 14.2), 1.8, "metal")


@model(57, 96, 57, 1)
def nytree(k, i):
    """главная ёлка: ярусы лап, снег, шары, гирлянда по спирали, звезда"""
    c = 28.5; k.box((c, 1.4, c), (18, 2.8, 18), "plank", b=.3); k.box((c, 3, c), (19, .7, 19), "snow", b=.3); k.log((c, 0, c), (c, 80, c), 2.4, "log", r2=.5, n=10)
    for q in range(12):  # кубики: ярусы конусом
        f = q / 12; y0 = 9 + 78 * f ** 1.02; rr = 25 * (1 - f) ** 1.08 + 1.1; h = 11.4
        for yy in range(int(y0), int(y0 + h) + 1): f2 = (yy - y0) / h; k.fill(np.array((c, yy + .5, c)), np.array((.5, rr * (1 - f2 * .9), rr * (1 - f2 * .9))), np.array(((0, 1, 0), (1, 0, 0), (0, 0, 1.))).T, MAT["leaf"][2], rr * (1 - f2 * .9))
    T_ = 17 if k.low else 25
    for q in range(T_):  # еловые лапы
        f = (q / T_) ** .95; y = 9 + 77 * f; L0 = 25 * (1 - f) ** .86 + 2; n = max(5, int((11 if k.low else 15) * (1 - f * .6)))
        for j in range(n):
            a = q * 2.4 + 6.283 * j / n + jit(.12); l = L0 * R.uniform(.88, 1.1); d = np.array((math.cos(a), .12 - .3 * (1 - f) + jit(.08), math.sin(a))); nn = np.array((math.cos(a) * .8, .7, math.sin(a) * .8)); p = np.array((c, y, c)); w = max(5, l * .74); t = (.8 + .3 * f) * R.uniform(.86, 1.12)
            card(k, p + d * l * .12, d, (-math.sin(a) * jit(.7), 1, math.cos(a) * jit(.7)), w, l * .95, "firs", bend=l * .14, n=nn, t=t, seg=1 if k.low or q > 11 else 2)
            if not k.low: card(k, p + d * l * .3, d, (-math.sin(a), jit(.4), math.cos(a)), w * .7, l * .72, "fir2", bend=l * .16, n=nn, t=t * .75, seg=1)
    cc = np.sqrt((k.c[..., 0] - c) ** 2 + (k.c[..., 2] - c) ** 2); y = k.c[..., 1]; rr = 25 * (1 - (y - 9) / 80); k.v[(cc > 3) & (cc < rr - 3.6) & (y > 9) & (y < 76)] = 0
    if k.low:
        for q in range(70): f = q / 70; a = f * 6.283 * 7.3; y = 10 + 74 * f; r = 25.8 * (1 - f) ** 1.05 + 1.8; o = np.array((c + math.cos(a) * r, y, c + math.sin(a) * r)); u = np.array((-math.sin(a), 0, math.cos(a))) * .9; v = np.array((0, .9, 0)); k.face(("lampY", "lampR", "lampB")[q % 3], [o - u, o - v, o + u, o + v], np.array((math.cos(a), .2, math.sin(a))), 1)
    if not k.low:
        for q in range(120):
            f = q / 120; a = f * 6.283 * 7; yy = 10 + 74 * f; r = 25.4 * (1 - f) ** 1.05 + 1.6; k.blob((c + math.cos(a) * r, yy, c + math.sin(a) * r), (1.3, 1.3, 1.3), ("lampY", "lampR", "lampB")[q % 3], sub=1, rough=0, flat=False)
        for q in range(38):
            f = R.random() ** 1.3 * .85; a = R.random() * 6.283; r = 25.6 * (1 - f) ** 1.05 + .8; k.blob((c + math.cos(a) * r, 9 + 76 * f, c + math.sin(a) * r), (2.4, 2.4, 2.4), ("red", "blue", "lampY", "paint")[q % 4] if q % 4 != 2 else "hay", sub=2, rough=0, flat=False)
    for q in range(5):
        a = math.pi / 2 + q * 2 * math.pi / 5; tip = np.array((c + math.cos(a) * 5, 90 + math.sin(a) * 5, c))
        for sg in (-1, 1):
            b = a + sg * math.pi / 5; w = np.array((c + math.cos(b) * 2.1, 90 + math.sin(b) * 2.1, c))
            for z in (-1.4, 1.4): N = np.array((math.cos(a + sg * .4) * .4, math.sin(a + sg * .4) * .4, z)); k.face("lampY", [tip, w, np.array((c, 90, c + z))], N / np.linalg.norm(N), 1.1)
    k.fill(np.array((c, 90, c)), np.array((3, 3, 1)), np.eye(3), 18)


@model(19, 32, 19, 3)
def snowman(k, i):
    c = 9.5; k.blob((c, 6.4, c), (16, 14, 16), "snow", seed=i, sub=3, rough=.03, flat=False, t=1.05); k.blob((c, 16.6, c), (11.6, 10.4, 11.6), "snow", seed=i + 4, sub=3, rough=.03, flat=False, t=1.05); k.blob((c, 24, c), (8, 7.4, 8), "snow", seed=i + 9, sub=3, rough=.02, flat=False, t=1.05)
    k.log((c, 24, c + 3.6), (c, 23.6, c + 8), .75, "tile", r2=.08, n=8)
    for x in (-1.5, 1.5): k.blob((c + x, 25.4, c + 3.5), (.9, .9, .7), "dark", sub=1, rough=0, vox=False)
    for y in (14.4, 17, 19.4): k.blob((c, y, c + 5.7 - abs(y - 16.6) * .12), (1, 1, .8), "dark", sub=1, rough=0, vox=False)
    if i < 2: k.log((c, 27, c), (c, 27.6, c), 4.6, ("dark", "red")[i], n=18, wob=0); k.log((c, 27.4, c), (c, 31.6, c), 3, ("dark", "red")[i], r2=3.2, n=18, wob=0); k.log((c, 27.7, c), (c, 28.6, c), 3.2, ("red", "paint")[i], n=18, wob=0, vox=False)
    else: k.log((c, 26.8, c), (c, 31.8, c), 3.4, "rust", r2=2.6, n=14, wob=0)
    k.log((c, 20.4, c), (c, 21.8, c), 4.3, ("cloth", "blue", "green")[i], n=16, wob=.03, r2=4); k.box((c + 2.6, 18, c + 4.6), (1.9, 5, .5), ("cloth", "blue", "green")[i], rot(rx=-12, rz=6))
    for s in (-1, 1): k.log((c + s * 5, 17.6, c), (c + s * 9.2, 21.6, c + 1), .32, "log", r2=.18, n=5)


@model(11, 12, 11, 4)
def gift(k, i):
    a, b = (("cloth", "hay"), ("blue", "paint"), ("green", "cloth"), ("white", "red"))[i]; k.box((5.5, 4, 5.5), (9.4, 8, 9.4), a, b=.12); k.box((5.5, 8.2, 5.5), (10.4, 1.5, 10.4), a, b=.12, t=1.12); k.box((5.5, 4.5, 5.5), (2, 9.2, 10.6), b, vox=False); k.box((5.5, 4.5, 5.5), (10.6, 9.2, 2), b, vox=False)
    for s in (-1, 1): k.blob((5.5 + s * 2, 10.2, 5.5), (3.8, 2.4, 1.9), b, sub=2, rough=.04, flat=False)


@model(60, 26, 3, 3)
def garland(k, i):
    for x in (1.5, 58.5): k.log((x, 0, 1.5), (x, 24.6, 1.5), .8, "log", n=8, r2=.65); k.blob((x, 25, 1.5), (2.4, 1.6, 2.4), "snow", sub=2, rough=.05, flat=False)
    p = None
    for q in range(29):
        x = 1.5 + q * 57 / 28; y = 15 + 7.6 * ((x - 30) / 28.5) ** 2; c = np.array((x, y, 1.5))
        if p is not None: k.log(p, c, .12, "dark", n=4, vox=True)
        if 0 < q < 28 and (not k.low or q % 2): k.box(c - (0, .5, 0), (.35, .5, .35), "dark", vox=False); k.blob(c - (0, 1.2, 0), (.95, 1.3, .95), ("lampR", "lampY", "lampB")[(q + i) % 3], sub=1, rough=0, flat=False)
        p = c


@model(18, 18, 18, 1)
def well(k, i):
    for y in range(4):
        for q in range(12): a = (q + y % 2 * .5) / 12 * 6.283; k.box((9 + math.cos(a) * 4.4, .7 + y * 1.25, 9 + math.sin(a) * 4.4), (1.5, 1.2, 2.3), "stone", rot(ry=-math.degrees(a)), b=.18, t=R.uniform(.8, 1.12))
    k.log((9, 2, 9), (9, 2.6, 9), 3.8, "glass", n=14, wob=0, vox=False)
    for x in (3.6, 14.4): k.box((x, 6.6, 9), (.8, 13.2, .8), "board")
    k.log((3, 9.4, 9), (15.6, 9.4, 9), .55, "log", n=8); k.log((9, 6.2, 9), (9, 9.4, 9), .1, "dark", n=4, vox=False); k.log((9, 4.6, 9), (9, 6.4, 9), .75, "board", r2=.95, n=10, ends="dark")
    for sg in (1, -1): shingles(k, 2.4, 15.6, 12, 9 - sg * 5.6, 38 * sg, 7.2)


@model(44, 14, 40, 3)
def camp(k, i):
    """привал: палатка, костёр, брёвна, ящики"""
    c = ("canvas", "sand", "green")[i] if i < 2 else "canvas"
    for sg in (1, -1): k.beam((6, .2, 20 - sg * 7), (6, 10, 20), .1, .1, "board", vox=False); k.box((13, 5.3, 20 - sg * 3.7), (15, .25, 12.6), c, rot(rx=-54 * sg), vm=21)
    for x in (6, 20): k.log((x, 0, 20), (x, 10.8, 20), .3, "log", n=6)
    k.face(c, [(5.6, 0, 13), (5.6, 0, 27), (5.6, 10.2, 20)], np.array((-1., 0, 0)), .9)
    k.box((12, .4, 17.6), (9, .6, 3), "cloth", b=.2, vox=False); k.box((12, .4, 22.6), (9, .6, 3), "blue", b=.2, vox=False)
    fx, fz = 32, 20
    for q in range(9): a = q / 9 * 6.283; k.blob((fx + math.cos(a) * 2.8, .5, fz + math.sin(a) * 2.8), (1.7, 1.3, 1.5), "stone", seed=q, sub=1)
    for q in range(5): a = q / 5 * 6.283; k.log((fx + math.cos(a) * 2, .3, fz + math.sin(a) * 2), (fx, 2.4, fz), .32, "log", n=6, vox=q % 2 == 0)
    k.blob((fx, 1.2, fz), (1.8, 2.4, 1.8), "lampY", seed=3, sub=1, rough=.4); k.blob((fx + .5, .8, fz + .3), (1.6, 1.8, 1.6), "lampR", seed=5, sub=1, rough=.4)
    k.log((28, .9, 9), (38, .9, 9.6), 1, "log"); k.log((28, .9, 31), (37, .9, 30), 1, "log"); crate(k, (23, 1.6, 10), 3); crate(k, (24, 1.3, 31), 2.6, r=20); k.log((40, .2, 20), (40, 1.8, 20), 1.2, "log", n=10)


@model(40, 30, 40, 4)
def ruin(k, i):
    """развалины: обломанные стены и колонны, хорошее укрытие"""
    m = ("clay2", "stone", "clay", "stone")[i]; Q = random.Random(70 + i); J = lambda v: Q.uniform(-v, v)  # свой счёт: издалека те же стены
    for a, b in (((3, 4), (37, 4)), ((3, 4), (3, 36)), ((37, 14), (37, 36)), ((3, 36), (20, 36))):
        d = np.array(b, float) - a; L = np.linalg.norm(d); d /= L; s = 0; h = Q.uniform(4, 16)
        while s < L - .1:
            w = Q.uniform(2.4, 4); e = min(L, s + w); h = max(2.4, min(19, h + J(5))); y = 0; c = np.array(a) + d * (s + e) / 2
            k.box((c[0], h / 2, c[1]), (abs(d[0]) * (e - s) + abs(d[1]) * 2.4, h, abs(d[1]) * (e - s) + abs(d[0]) * 2.4), m, rot(ry=jit(.8)), t=R.uniform(.9, 1.05), uv0=(0, 0), skip="d"); k.low == "low" or k.blob((c[0], h, c[1]), (abs(d[0]) * (e - s) + abs(d[1]) * 2.6, 1.8, abs(d[1]) * (e - s) + abs(d[0]) * 2.6), m, seed=s, sub=1, rough=.3, vox=False)
            s = e
    for x, z in ((13, 14), (27, 14), (13, 27), (27, 27)):
        h = Q.uniform(6, 26); k.box((x, .8, z), (5, 1.6, 5), m, b=.25); y = 1.6
        if k.low == "low": y = 1.6 + 3.7 * math.ceil((h - 1.6) / 3.7); k.log((x, 1.6, z), (x, y, z), 1.75, m, n=9, wob=0, ends=m)
        while y < h: k.log((x + jit(.15), y, z + jit(.15)), (x, y + 3.6, z), 1.75, m, n=9, wob=.02, ends=m if y + 3.7 >= h else None); y += 3.7
        if h > 21: k.box((x, y + .7, z), (4.8, 1.5, 4.8), m, b=.25)
    if i % 2: weeds(k, 4, 36, 5, 35, 14); ivy(k, (3, 4), (37, 4), 1, 13, 4, -1.4)
    for j in range(12): k.blob((Q.uniform(5, 35), .8, Q.uniform(6, 34)), (Q.uniform(1.6, 4), Q.uniform(1.4, 3), Q.uniform(1.6, 4)), m, seed=j, sub=1)


# ---------- под землёй: не ломается, кубиков нет ----------
@model(16, 16, 4, 2)
def frame(k, i):
    """крепь туннеля"""
    for s in (-1, 1): k.log((8 + s * 6.4, -.6, 2), (8 + s * 5.4, 9.8, 2), .75, "log", n=7)
    k.log((.6, 10.4, 2), (15.4, 10.4, 2), .85, "log", n=8)
    if not k.low:
        for s in (-1, 1): k.beam((8 + s * 5.6, 8.4, 2), (8 + s * 2.6, 9.8, 2), .5, .6, "board")
        if i: k.box((8, 8.9, 2), (.9, 1.4, .9), "lampY", b=.1); k.box((8, 9.8, 2), (1.3, .35, 1.3), "dark")


@model(22, 22, 14, 2)
def portal(k, i):
    """вход в пещеру: крепь и камни вокруг, i = 1 каменная арка"""
    if i == 0:
        for z in (3, 9): [k.log((11 + s * 7, -1, z), (11 + s * 6, 13, z), 1, "log", n=8) for s in (-1, 1)]; k.log((2, 13.8, z), (20, 13.8, z), 1.1, "log", n=8)
        for q in range(9): k.log((3 + q * 2, 15.2, .6), (3 + q * 2 + jit(.3), 15.2, 11.4), .85, "log", n=7)
        k.box((4.4, 9.4, 1.6), (1, 1.5, 1), "lampY", b=.1); k.box((11, 16.8, 1), (8, 2.4, .5), "old", rot(rz=-2))
    else:
        for q in range(11): a = math.pi * q / 10; k.box((11 + math.cos(a) * 7.6, 6 + math.sin(a) * 7.4, 5), (3, 2.7, 7), "stone", rot(rz=math.degrees(a)), b=.3, t=R.uniform(.8, 1.1))
        for s in (-1, 1): [k.box((11 + s * 7.6, 1 + y * 2.4, 5), (3, 2.3, 7), "stone", b=.3, t=R.uniform(.8, 1.1)) for y in range(3)]
    for q in range(12):
        s = -1 if q % 2 else 1; k.blob((11 + s * R.uniform(8.6, 10), R.uniform(0, 9), R.uniform(2, 12)), (R.uniform(3, 6), R.uniform(3, 6), R.uniform(3, 6)), "stone", seed=q + i * 20, sub=2)


@model(30, 16, 24, 3)
def cellar(k, i):
    """что лежит в пещерных залах: ящики, бочки, стол, нары"""
    crate(k, (4, 2, 4), 4); crate(k, (8.6, 1.7, 3.6), 3.4, r=12); crate(k, (4.6, 5.5, 4.2), 3, r=24); [barrel(k, 26 - q * 3.1, 0, 3.4, "board" if q % 2 else "rust") for q in range(3)]
    k.box((15, 3.2, 14), (8, .4, 4), "plank", b=.08); [k.box((15 + a, 1.6, 14 + b), (.5, 3.2, .5), "board") for a in (-3.4, 3.4) for b in (-1.5, 1.5)]; k.log((16, 3.4, 14), (16, 4.6, 14), .35, "dark", ends="lampY"); k.box((13.4, 3.5, 13.8), (3, .1, 2.2), "white", rot(ry=14), vox=False)
    for y in (1.2, 5.6): k.box((27, y, 16), (4.4, .4, 9), "plank"); k.box((27, y + .6, 16), (4, .8, 8.6), "canvas", b=.25)
    for a in (-2.1, 2.1): [k.box((27 + a, 3.6, 16 + b), (.4, 7.2, .4), "board") for b in (-4.4, 4.4)]


@model(26, 24, 10, 1)
def stairs(k, i):
    """спуск из погреба: сверху x = 0, внизу x = 26"""
    f = lambda x: 21.4 - x * 19 / 26
    for z in (1.2, 8.8): k.beam((0, f(0) - .7, z), (26, f(26) - .7, z), .5, 1.3, "board")
    for q in range(19): x = (q + .5) * 26 / 19; k.box((x, f(x) + .1, 5), (1.5, .3, 7.6), "plank", b=.05, t=R.uniform(.85, 1.1))
    if k.low: return
    for q in range(6): x = 3 + q * 4.4; [k.box((x, f(x) + 1.6, z), (.4, 4, .4), "board") for z in (.8, 9.2)]
    for z in (.8, 9.2): k.beam((3, f(3) + 3.5, z), (25, f(25) + 3.5, z), .4, .5, "board")


@model(42, 22, 36, 2)
def bunker(k, i):
    """дот: толстый бетон, амбразуры на три стороны, вход сзади, мешки и земля на крыше"""
    x0, x1, z0, z1 = 5., 37., 5., 29.; top = 13.; k.box((21, .6, 17), (36, 1.2, 28), "concrete", b=.2, t=.8)
    slit = lambda c, w: (c - w / 2, c + w / 2, 7.2, 9.6)
    wall(k, (x0, z0), (x1, z0), 1.2, top, 3, "concrete", [slit(9, 10), slit(23, 10)]); wall(k, (x0, z1), (x1, z1), 1.2, top, 3, "concrete", [(12.6, 19.4, 1.2, 10.6)])
    for x in (x0, x1): wall(k, (x, z0), (x, z1), 1.2, top, 3, "concrete", [slit(12, 9)])
    k.box((21, top + 1.2, 17), (38, 2.4, 30), "concrete", b=.5, t=.95); k.box((21, top + 3, 17), (30, 1.4, 22), "concrete", b=.4, t=.88)
    if k.snow: k.box((21, top + 4.1, 17), (30.6, .9, 22.6), "snow", b=.4, t=1.05); [k.box((21, top + 2.7, z), (38.4, .7, 4), "snow", b=.3, t=1.05) for z in (4, 30)]
    if k.low: return
    for c in (14, 28): k.box((c, 10.3, z0 - 2.4), (11.6, .7, 2.6), "concrete", rot(rx=-12), vox=False, t=.85); [k.box((c, 6.9 + q * 3, z0 - 1.6), (10.4, .4, .5), "rust", vox=False) for q in (0,)]
    for q in range(9): k.box((x0 + 2 + q * 3.6 + jit(.6), top - .2 - R.uniform(0, 1.5), z0 - 1.56), (R.uniform(.3, .8), R.uniform(2, 5), .06), "rust", vox=False, t=.6)  # потёки
    if i == 1:  # угол отбит, торчит арматура
        k.air(29, 8, 0, 42, 22, 9)
        for q in range(7): a = R.uniform(0, 1.5); p = np.array((30 + q * 1.2, 9 + jit(2.4), 6.6 + jit(1.6))); k.log(p, p + np.array((math.cos(a) * 3.4, R.uniform(.5, 3), -math.sin(a) * 3)), .12, "rust", n=4, vox=False)
    for s, n in ((-1, 5), (1, 5)):  # мешки у входа
        for y in range(3 + (s > 0)):
            for q in range(n - y % 2): k.bag((21 + s * 6.2 + jit(.1), .75 + y * 1.25, 31.4 + q * 1.0 + (y % 2) * .5), (2.7, 1.65, 3.2), ax=2)
    for q in range(13): k.bag((6.6 + q * 2.4, top + 3.2, 3.6 + jit(.3)), (3.2, 1.6, 2.4))
    for q in range(6): k.blob((R.uniform(3, 39), .2, R.choice((2.2, 32.6)) + jit(.8)), (R.uniform(2, 5), R.uniform(1.4, 3), R.uniform(2, 3)), "rocks", seed=q + i * 9, sub=1, vox=False)
    crate(k, (9.6, 2.9, 24.6), 3.4, r=8); crate(k, (33, 2.7, 24.4), 3, r=-14); k.box((21, 4.4, 9.4), (26, .5, 3), "plank"); [k.box((x, 2.8, 9.4), (.6, 3.2, .6), "board") for x in (9, 21, 33)]; k.box((21, 11.8, 17), (1.2, .7, 1.2), "lampY", vox=False)
    weeds(k, 2, 40, .6, 2.4, 7); weeds(k, 2, 14, 31.6, 34, 4)


@model(34, 11, 14, 2)
def hedge(k, i):
    """противотанковые ежи"""
    for q, (x, z) in enumerate(((6.5, 6.4), (17, 7.6), (27.5, 6.2))):
        c = np.array((x, 4.1, z)); a = R.uniform(0, 2)
        for j in range(3):
            b = a + j * 2.094; d = np.array((math.cos(b) * .8, .6, math.sin(b) * .8)); m = "rust" if (q + i) % 2 else "metal"
            k.beam(c - d * 6.2, c + d * 6.2, 1.15, .32, m); k.beam(c - d * 6.2, c + d * 6.2, .32, 1.15, m, vox=False)
        k.box(c, (2, 2, 2), "metal", rot(ry=math.degrees(a)), t=.8)
        if not k.low: k.blob((x + jit(3), .1, z + jit(3)), (3, 1.2, 3), "rocks", seed=q, sub=1, vox=False)


@model(26, 13, 20, 3)
def supply(k, i):
    """снабжение: ящики штабелем, бочки, брезент"""
    k.box((13, .35, 10), (24, .7, 17), "old")
    if i == 0:
        for y in range(3):
            for q in range(4 - y): k.box((4.4 + q * 5.1 + y * 2.4, 2.2 + y * 3, 6), (4.7, 2.96, 7.4), "paint" if (q + y) % 3 else "plank", rot(ry=jit(3)), b=.12, t=R.uniform(.82, 1.08)); k.low or [k.box((4.4 + q * 5.1 + y * 2.4 + s * 1.5, 2.2 + y * 3, 6), (.4, 3.02, 7.6), "metal", vox=False, t=.6) for s in (-1, 1)]
        [barrel(k, 5 + q * 3.2, .7, 14.6 + jit(.3), "rust" if q % 2 else "paint") for q in range(5)]
    elif i == 1:
        k.prism([(1.5, .7), (18.5, .7), (17, 6.4), (12, 8.6), (6, 8.4), (2.6, 6)], 2, 17, "canvas"); [k.log((q, .7, .9), (q, 8.3, 7), .12, "dark", n=4, vox=False) for q in (4, 9.5, 15)]; crate(k, (21.4, 2.6, 5), 3.8, r=9); crate(k, (21.8, 2.4, 11), 3.4, r=-7); crate(k, (21.5, 6, 5.4), 3, r=22)
    else:
        for q in range(9): barrel(k, 4.6 + q % 3 * 3.1, .7 + (4.2 if q > 6 else 0), 4.6 + (q // 3 if q < 7 else q - 7) * 3.1, ("rust", "paint", "rust", "sheet")[q % 4])
        [crate(k, (16.4 + q % 2 * 4.8, 2.7 + q // 4 * 4, 5 + q % 4 // 2 * 5.2), 3.9, r=jit(9)) for q in range(6)]
    if not k.low: weeds(k, 1, 25, .8, 2.4, 5); weeds(k, 1, 25, 18, 19.4, 5)


@model(16, 38, 6, 2)
def pole(k, i):
    """телеграфный столб, i = 1 покосился и без провода"""
    o = 0 if i == 0 else 1.5; k.log((8, -1, 3), (8 + o, 36, 3), .62, "log", n=7, r2=.46, vox=False); at = lambda y: 8 + o * (y + 1) / 37
    k.fill(np.array((8 + o / 2, 17.5, 3.)), np.array((.86, 18.6, .86)), np.eye(3), MAT["log"][2])  # кубиками столб прямой, иначе он не стоит
    if i: k.fill(np.array((9., .9, 3.)), np.array((4.4, .9, 2.4)), np.eye(3), MAT["rocks"][2]); k.low or [k.blob((8 + q * 1.7, .3, 3 + jit(.8)), (2.6, 1.8, 2.6), "rocks", seed=q, sub=1, vox=False) for q in (-1, 1, 2)]
    for y in (34, 31.4): k.box((at(y), y, 3), (10 if y > 33 else 7, .55, .5), "old", rot(rz=-5 if i else 0)); k.low or [k.box((at(y) + x, y + .8, 3), (.42, .9, .42), "white", vox=False) for x in ((-4.4, -2.4, 2.4, 4.4) if y > 33 else (-3, 3))]
    if not k.low: k.beam((at(31), 31, 3.4), (at(34) - 3.4, 34, 3.4), .25, .25, "metal", vox=False); weeds(k, 5, 11, 1, 5, 3)
