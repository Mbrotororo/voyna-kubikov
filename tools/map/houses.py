"""Дома. Каждая функция получает номер варианта и признак low (вид издалека) и отдаёт K."""
from kit import *

BLD = {}
def model(W, H, D, n=1, grid=16):
    def deco(f):
        def g(i, low=False): k = K(W, H, D, seed=hash_(f.__name__) + i * 77, low=low); k.name = f.__name__; k.grid = 0 if low else grid; f(k, i); return k
        g.size = (W, H, D); g.n = n; BLD[f.__name__] = g; return g
    return deco
def hash_(s): return sum((i + 1) * ord(c) for i, c in enumerate(s))


def furniture(k, x0, x1, z0, z1, y, kind=0):
    if k.low: return
    # стол и лавки
    cx, cz = x0 + 6, z0 + 6
    if kind != 2:
        for o in (-.95, 0, .95): k.box((cx, y + 3, cz + o * 1.3), (7, .35, 1.15), "plank", vox=o == 0)
        for sx in (-2.6, 2.6):
            for sz in (-1.3, 1.3): k.box((cx + sx, y + 1.45, cz + sz), (.45, 2.9, .45), "board", vox=False)
        k.box((cx, y + 1.7, cz + 3.6), (7, .3, 1.4), "plank", b=.06); [k.box((cx + sx, y + .8, cz + 3.6), (.4, 1.6, 1.2), "board", vox=False) for sx in (-2.6, 2.6)]
        k.log((cx + 1.6, y + 3.2, cz), (cx + 1.6, y + 4.3, cz), .35, "dark", ends="lampY", vox=False); k.log((cx - 1, y + 3.2, cz + .4), (cx - 1, y + 3.8, cz + .4), .3, "metal", ends="dark", vox=False)
    # кровать
    bx, bz = x1 - 3, z0 + 5
    k.box((bx, y + 1.3, bz), (4.6, .5, 8.6), "board"); k.box((bx, y + 1.95, bz), (4.2, .9, 8.2), "canvas", b=.3, vox=False); k.box((bx, y + 2.6, bz - 3), (3.4, .7, 1.7), "white", b=.3, vox=False)
    k.box((bx, y + 2.45, bz + 1.4), (4.5, .35, 5), "cloth", b=.12, vox=False)
    for sx in (-2.1, 2.1):
        for sz in (-4.1, 4.1): k.box((bx + sx, y + 1.4, bz + sz), (.5, 2.8, .5), "board", vox=False)


def door(k, x, y, z, w=4.6, h=8.4, ax="x", m="board", side=1, open_=70):
    """проём с косяком, дверь распахнута внутрь"""
    U = (1, 0) if ax == "x" else (0, 1); S = lambda a, b, c: (a, b, c) if ax == "x" else (c, b, a)
    P = lambda a, yy, n: (x + a, yy, z + n) if ax == "x" else (x + n, yy, z + a)
    if k.low: k.box(P(0, y + h / 2, .3 * side), S(w, h, .6), "dark", t=.35); return
    for sg in (-1, 1): k.box(P(sg * (w / 2 + .3), y + h / 2, 0), S(.8, h + .8, 2.8), m, b=.1)
    k.box(P(0, y + h + .3, 0), S(w + 2, .9, 2.9), m, b=.1)
    a = math.radians(open_); dx, dn = math.cos(a), -math.sin(a) * side; c = P(-w / 2 + dx * w / 2, y + h / 2, dn * w / 2 - side * .8)
    M = rot(ry=math.degrees(math.atan2(-dn, dx))) if ax == "x" else rot(ry=math.degrees(math.atan2(-dx, dn)))
    for i in range(4): k.box(np.array(c) + M @ np.array(((i - 1.5) * w / 4.2, 0, 0)), (w / 4.2 - .06, h - .3, .32), m, M, vox=False, t=R.uniform(.85, 1.1))
    for q in (-.3, .3): k.box(np.array(c) + M @ np.array((0, h * q, .25)), (w - .6, .5, .2), "dark", M, vox=False)


@model(48, 40, 44, 4)
def cabin(k, i):
    """охотничья хижина: сруб, крыльцо, каменная труба. Вариант 3: с погребом (дыра в полу под туннель)"""
    x0, x1, z0, z1 = 8., 40., 7., 31.; fy = 2.0; top = 14.5; snow = k.snow if hasattr(k, "snow") else False
    stones(k, x0 - .8, x1 + .8, z0 - .8, z1 + .8, 1.7)
    hole = (24., 38., z0 + 1.5, z0 + 9.5) if i == 3 else None
    if hole: k.air(hole[0], 0, hole[2], hole[1], 3, hole[3])
    planks(k, x0 + .6, x1 - .6, z0 + .6, z1 - .6, fy - .2, hole=hole)
    dx = 13.5 if i % 2 == 0 else 24.; wx = 30. if i % 2 == 0 else 13.
    d = (dx - x0 - 2.6, dx - x0 + 2.6, fy - 1, fy + 8.6)
    win = lambda c, w=5.: (c - w / 2 - .4, c + w / 2 + .4, 6.2, 11.4)
    log_wall(k, (x0, z1), (x1, z1), 1.6, top, holes=(d, win(wx - x0))); log_wall(k, (x0, z0), (x1, z0), 1.6, top, holes=(win(16.),))
    log_wall(k, (x0, z0), (x0, z1), 1.6, top, odd=1, holes=(win(12.),)); log_wall(k, (x1, z0), (x1, z1), 1.6, top, odd=1, holes=(win(17., 4.),))
    k.air(x0 + 1.1, 2.4, z0 + 1.1, x1 - 1.1, top, z1 - 1.1)
    door(k, dx, fy, z1, side=1)
    sh = ("green" if i % 2 else "blue", 1)
    window(k, (wx, 8.8, z1), 5, 4.6, "x", shut=sh); window(k, (x0 + 16, 8.8, z0), 5, 4.6, "x", shut=(sh[0], -1)); window(k, (x0, 8.8, z0 + 12), 5, 4.6, "z", shut=(sh[0], -1)); window(k, (x1, 8.8, z0 + 17), 4, 4.6, "z")
    for x in (x0 + 8, x0 + 16, x0 + 24): k.log((x, top - .6, z0 + .5), (x, top - .6, z1 - .5), .7, "log", n=7)
    gable_roof(k, x0, x1, z0, z1, top + .5, 36 + i, over=2.8, m=("shingle", "shingle", "sheet", "shingle")[i], snow=k.snow, wall="old" if i % 2 else "plank")
    # крыльцо
    px0, px1 = dx - 5.5, dx + 5.5; pz = z1 + 7
    planks(k, px0, px1, z1 + 1, pz, fy - .2, m="old", ax="z")
    k.box((dx, .7, z1 + 4), (10.4, 1.3, 5.6), "board", t=.5)
    for j in range(2): k.box((dx, .35 + j * .7 - .1, pz + 1.7 - j * 1.1), (5.5, .5, 1.4), "old", b=.08)
    for sx in (px0 + .4, px1 - .4):
        k.log((sx, fy, pz - .5), (sx, 10.6, pz - .5), .5, "log", n=7)
        k.beam((sx, 5, z1 + 1), (sx, 5, pz - .5), .4, .5, "board")
        if not k.low:
            for q in range(4): k.box((sx, 3.5, z1 + 2 + q * 1.4), (.3, 3, .35), "board", vox=False)
    k.beam((px0 - .6, 10.8, pz - .5), (px1 + .6, 10.8, pz - .5), .8, .8, "board")
    shingles(k, px0 - 1.4, px1 + 1.4, 10.6, pz + 1.2, -20, 8.6)
    if k.snow: blanket(k, np.array((px0 - 1.5, 11.2, pz + 1.3)), np.array((px1 - px0 + 3, 0, 0.)), np.array((0, math.sin(.35), -math.cos(.35))) * 8.6, np.array((0, math.cos(.35), math.sin(.35))), 1.2, open_=True)
    chimney(k, x1 - 6, z0 + 8 if i != 3 else z1 - 6, 2, 34, 4.4, snow=k.snow)
    if i != 3: furniture(k, x0 + 1.5, x1 - 1.5, z0 + 1.5, z1 - 1.5, fy, i % 3)
    else:
        if not k.low:  # люк: рама, откинутая крышка, ступени вниз
            a, b, c, e = hole
            for q in ((a - .3, c, e), (b + .3, c, e)): k.box((q[0], fy + .15, (c + e) / 2), (.7, .5, e - c + 1.2), "board", b=.08, vox=False)
            for zz in (c - .3, e + .3): k.box(((a + b) / 2, fy + .15, zz), (b - a + 1.2, .5, .7), "board", b=.08, vox=False)
            for j in range(5): k.box(((a + b) / 2 + (j - 2) * 2.7, fy + 4.2, c - .2), (2.6, 7.6, .4), "old", rot(rx=-8), vox=False)
    weeds(k, x0, x1, z0, z1, 14); i % 2 and ivy(k, (x0, z0), (x1, z0), 2, 14, 4, 1.35)
    # мелочи: поленница, бочка, колода с топором, фонарь
    if not k.low:
        for r_ in range(5):
            for q in range(7 - r_ % 2):
                k.log((x1 + 1.7, .7 + r_ * 1.05, z0 + 13 + q * 1.15 + (r_ % 2) * .55), (x1 + 4.6 + jit(.2), .7 + r_ * 1.05, z0 + 13 + q * 1.15 + (r_ % 2) * .55), .56, "log", n=5, vox=r_ % 2 == 0)
        bx = x0 - 3.; k.log((bx, 0, z1 - 4), (bx, 2, z1 - 4), 1.25, "board", r2=1.5, n=9, ends=None); k.log((bx, 2, z1 - 4), (bx, 4, z1 - 4), 1.5, "board", r2=1.25, n=9)
        for y in (.7, 2, 3.3): k.log((bx, y - .12, z1 - 4), (bx, y + .12, z1 - 4), 1.45 if y != 2 else 1.6, "dark", n=9, vox=False, ends=None)
        k.box((px0 + .4, 8.6, pz - .5), (.9, 1.3, .9), "lampY", b=.1); k.box((px0 + .4, 9.4, pz - .5), (1.2, .3, 1.2), "dark", vox=False)


@model(48, 42, 48, 3)
def izba(k, i):
    """деревенский дом: обшит крашеной доской, резные наличники, мансарда"""
    k.glazed = True
    x0, x1, z0, z1 = 6., 42., 8., 34.; fy = 2.6; top = 15.5; c = ("blue", "green", "plank")[i]
    stones(k, x0 - .6, x1 + .6, z0 - .6, z1 + .6, 2.2, "brick" if i == 1 else "stone") if i != 1 else k.box(((x0 + x1) / 2, 1.1, (z0 + z1) / 2), (x1 - x0 + 1, 2.2, z1 - z0 + 1), "brick")
    planks(k, x0 + .8, x1 - .8, z0 + .8, z1 - .8, fy - .2)
    dx = 12.; W_ = lambda c, w=4.6: (c - w / 2 - .3, c + w / 2 + .3, 6.8, 12.4)
    f = [(dx - x0 - 2.6, dx - x0 + 2.6, fy, fy + 8.6), W_(14.5), W_(22), W_(30)]
    siding(k, (x0, z1), (x1, z1), fy - .5, top, 1.8, c, f); siding(k, (x0, z0), (x1, z0), fy - .5, top, 1.8, c, [W_(9), W_(26)])
    siding(k, (x0, z0), (x0, z1), fy - .5, top, 1.8, c, [W_(8), W_(18)]); siding(k, (x1, z0), (x1, z1), fy - .5, top, 1.8, c, [W_(8), W_(18)])
    for x in (x0, x1):
        for z in (z0, z1): k.box((x, (fy + top) / 2, z), (2.3, top - fy + 1, 2.3), "white", b=.1)
    k.air(x0 + 1, fy + .3, z0 + 1, x1 - 1, top, z1 - 1); door(k, dx, fy, z1, m="board")
    for q in (14.5, 22, 30): window(k, (x0 + q, 9.6, z1), 4.6, 5.2, "x", shut=("white", 1) if q != 14.5 and i != 1 else None)
    for q in (9, 26): window(k, (x0 + q, 9.6, z0), 4.6, 5.2, "x")
    for x in (x0, x1):
        for q in (8, 18): window(k, (x, 9.6, z0 + q), 4.6, 5.2, "z")
    k.box(((x0 + x1) / 2, top + .2, (z0 + z1) / 2), (x1 - x0 + .6, .7, z1 - z0 + .6), "plank", t=.7)
    rd = gable_roof(k, x0, x1, z0, z1, top + .5, 41, over=2.6, m=("sheet", "tile", "shingle")[i], snow=k.snow, wall=c)
    for x, g in ((x0 + .1, -1), (x1 - .1, 1)): window(k, (x, top + 5.4, (z0 + z1) / 2), 3.4, 4.2, "z")
    # крыльцо на столбиках
    pz = z1 + 7; planks(k, dx - 4.6, dx + 4.6, z1 + .8, pz, fy - .2, m="old", ax="z"); k.box((dx, 1.1, z1 + 3.8), (8.8, 2, 5.6), "board", t=.55)
    for j in range(3): k.box((dx, .4 + j * .75, pz + 2.5 - j * 1.05), (5.4, .5, 1.5), "old", b=.08)
    for sx in (-4.2, 4.2):
        k.box((dx + sx, 7, pz - .6), (.9, 9, .9), "white", b=.15)
        k.beam((dx + sx, 5.8, z1 + 1), (dx + sx, 5.8, pz - .6), .5, .5, "white")
        if not k.low: [k.box((dx + sx, 4.2, z1 + 1.8 + q * 1.05), (.3, 3, .3), "white", vox=False) for q in range(5)]
    for sg in (1, -1):
        k.box((dx + sg * 2.8, 13.3, z1 + 3.6), (6.6, .5, 9), "board" if not k.low else "shingle", rot(rz=-28 * sg), vm=6, t=.8)
        if k.snow: k.box((dx + sg * 2.8, 14.2, z1 + 3.6), (6.6, 1.1, 9), "snow", rot(rz=-28 * sg), b=.4, t=1.05)
    k.prism([(z1 + 7.6, 12), (z1 + 7.9, 12), (z1 + 7.9, 12.4), (z1 + 7.6, 12.4)], dx - 5, dx + 5, "white"); chimney(k, x0 + 11, z0 + 9, 2, 36, 4, "brick", snow=k.snow)
    furniture(k, x0 + 14, x1 - 1.5, z0 + 1.5, z1 - 1.5, fy, i % 2); weeds(k, x0, x1, z0, z1, 14)
    if not k.low:
        k.box((x0 + 11, fy + 3.2, z0 + 9), (7, 6.4, 6), "plaster", b=.2, vox=False); k.box((x0 + 11, fy + 2.6, z0 + 12.1), (2.6, 2.4, .2), "dark", t=.35, vox=False)
        barrel(k, x1 + 2, 0, z1 - 3, "board"); k.box((x1 + 2.4, 1.7, z0 + 8), (2, .4, 7), "plank", b=.08); [k.box((x1 + 2.4, .8, z0 + 8 + q), (1.6, 1.6, .4), "board", vox=False) for q in (-2.8, 2.8)]


@model(56, 67, 56, 3)
def house(k, i):
    """каменный дом в два этажа с балконом"""
    k.glazed = True
    x0, x1, z0, z1 = 7., 49., 9., 43.; m = ("plaster", "brick", "plaster")[i]; t = (1, 1, .86)[i]; fy = 2.4; fl = 13.6; top = fy + fl * 2
    stones(k, x0 - .7, x1 + .7, z0 - .7, z1 + .7, 2.2)
    dx = 28.; W_ = lambda c, y, w=5.: (c - w / 2, c + w / 2, y, y + 6.4)
    for f in range(2):
        y = fy + f * fl; planks(k, x0 + 1, x1 - 1, z0 + 1, z1 - 1, y - .2, hole=(x1 - 15, x1 - 3, z0 + 2, z0 + 8) if f else None)
        mid = (dx - x0 - 2.7, dx - x0 + 2.7, y, y + 8.8) if f == 0 else (dx - x0 - 2.4, dx - x0 + 2.4, y, y + 8.6)
        cs = (7, 34.8); wall(k, (x0, z1), (x1, z1), y - .4, y + fl, 2, m, [mid] + [W_(c, y + 3.6) for c in cs], t=t); wall(k, (x0, z0), (x1, z0), y - .4, y + fl, 2, m, [W_(c, y + 3.6) for c in (7, 21, 34.8)], t=t)
        wall(k, (x0, z0), (x0, z1), y - .4, y + fl, 2, m, [W_(c, y + 3.6) for c in (9, 24.5)], t=t); wall(k, (x1, z0), (x1, z1), y - .4, y + fl, 2, m, [W_(c, y + 3.6) for c in (9, 24.5)], t=t)
        for c in cs: window(k, (x0 + c, y + 6.8, z1), 4.6, 6, "x", shut=(("green", "white", "blue")[i], 1))
        for c in (7, 21, 34.8): window(k, (x0 + c, y + 6.8, z0), 4.6, 6, "x")
        for x in (x0, x1):
            for c in (9, 24.5): window(k, (x, y + 6.8, z0 + c), 4.6, 6, "z")
        wall(k, (x0 + 1, 26), (x1 - 1, 26), y, y + fl - .5, 1, "plaster", [(18, 23, y, y + 8.6)])
    if i == 2 and not k.low:  # фахверк
        for z, g in ((z1 + 1.05, 1), (z0 - 1.05, -1)):
            for x in range(6): k.box((x0 + x * 8.4, fy + fl * 1.5, z), (.8, fl, .4), "board", vox=False)
            for y in (fy + fl, top - .5): k.box(((x0 + x1) / 2, y, z), (x1 - x0, .9, .45), "board", vox=False)
    k.box(((x0 + x1) / 2, fy + fl - .2, (z0 + z1) / 2), (x1 - x0 + 2.8, .8, z1 - z0 + 2.8), "white", vox=False) if i != 2 else None
    for x in (x0, x1):
        for z in (z0, z1):
            if not k.low: k.box((x, (fy + top) / 2, z), (3., top - fy, 3.), "stone", vox=False, skip="ud")
    door(k, dx, fy, z1); k.box((dx, 1, z1 + 2.4), (7, 1.9, 3.4), "stone", b=.12); k.box((dx, .5, z1 + 4.8), (7, .9, 1.6), "stone", b=.12)
    y = fy + fl; k.box((dx, y - .3, z1 + 3.4), (15, .9, 5.4), "concrete", b=.12)  # балкон
    for x in [dx - 7.2 + j * 1.44 for j in range(11)]: k.box((x, y + 2, z1 + 5.8), (.22, 3.8, .22), "dark", vox=False)
    for x in (dx - 7.3, dx + 7.3): k.box((x, y + 2, z1 + 3.4), (.4, 4, 5), "dark", vox=False) if k.low else [k.box((x, y + 2, z1 + 1.4 + q * 1.4), (.22, 3.8, .22), "dark", vox=False) for q in range(4)]; k.box((x, y + 4, z1 + 3.4), (.4, .35, 5), "dark")
    k.box((dx, y + 4, z1 + 5.8), (15, .35, .4), "dark")
    for j in range(9): k.box((x1 - 14.4 + j * 1.35, fy + (j + 1) * 1.5 - .3, z0 + 5), (1.5, .5, 5), "board"); k.box((x1 - 14.4 + j * 1.35, fy + (j + 1) * 1.5 - 1, z0 + 5), (.3, 1.4, 5), "board", vox=False)
    k.box(((x0 + x1) / 2, top, (z0 + z1) / 2), (x1 - x0, .8, z1 - z0), "plank", t=.7)
    for z, g in ((z0, -1), (z1, 1)): k.box(((x0 + x1) / 2, top + .3, z + g * 1.6), (x1 - x0 + 4, 1.1, 2.4), "white", b=.2)
    gable_roof(k, x0, x1, z0, z1, top + .8, 38, over=2.6, m="tile" if i != 1 else "sheet", snow=k.snow, wall="plank")
    for x in (x0 + 9, x1 - 9): chimney(k, x, z0 + 9, top + 4, 59, 4.6, "brick", snow=k.snow)
    weeds(k, x0, x1, z0, z1, 14); k.snow or ivy(k, (x0, z0), (x1, z0), 2, 27, 5, 1.2)
    furniture(k, x0 + 2, x1 - 2, 27.5, z1 - 2, fy, 0); furniture(k, x0 + 2, x1 - 2, 27.5, z1 - 2, fy + fl, 1)


@model(56, 46, 56, 2)
def barn(k, i):
    """сарай: старая вертикальная доска, ворота, сено"""
    x0, x1, z0, z1 = 5., 51., 9., 47.; top = 17.
    stones(k, x0, x1, z0, z1, 1.4); planks(k, x0 + .8, x1 - .8, z0 + .8, z1 - .8, 1.25, "old"); weeds(k, x0, x1, z0, z1, 16)
    f = [(16., 30., 1.2, 14.6)]; W_ = lambda c: (c - 2, c + 2, 8, 12)
    siding(k, (x0, z1), (x1, z1), 1, top, 1.5, "old", f, vert=True); siding(k, (x0, z0), (x1, z0), 1, top, 1.5, "old", [(16., 30., 1.2, 14.6)] if i else [W_(12), W_(34)], vert=True)
    siding(k, (x0, z0), (x0, z1), 1, top, 1.5, "old", [W_(19)], vert=True); siding(k, (x1, z0), (x1, z1), 1, top, 1.5, "old", [W_(19)], vert=True)
    for x in (x0 + 1.2, 20.5, 35.5, x1 - 1.2):
        for z in (z0 + 1.2, z1 - 1.2): k.box((x, 9.5, z), (1.2, 17, 1.2), "board")
        k.beam((x, top - .5, z0), (x, top - .5, z1), 1.1, 1.3, "board"); k.beam((x, top, 28), (x, top + 16, 28), 1, 1, "board")
    for sg, zz in ((1, z1 + 1.),) + (((-1, z0 - 1.),) if i else ()):  # створки ворот распахнуты
        for sx in (-1, 1):
            c = np.array((28 + sx * -5 + (x0 - 5) * 0 + (-5 if sx < 0 else -5), 8, zz + sg * 3.2)); c[0] = 28 + sx * 7.4 - 0
            k.box(c, (.5, 13, 6.8), "old", rot(ry=sx * 14 * sg), t=.95)
            if not k.low: k.box(c + (sx * .4, 5, 0), (.4, .8, 6.6), "board", rot(ry=sx * 14 * sg), vox=False); k.box(c + (sx * .4, -5, 0), (.4, .8, 6.6), "board", rot(ry=sx * 14 * sg), vox=False); k.box(c + (sx * .4, 0, 0), (.4, .8, 11), "board", rot(rx=52, ry=sx * 14 * sg), vox=False)
    gable_roof(k, x0, x1, z0, z1, top + .3, 40, over=2.4, m=("sheet", "shingle")[i], snow=k.snow, wall="old")
    for q in range(3):  # сено
        k.blob((10.5 + q * 5, 3.6 + (q % 2), 15 + q), (10, 7.5, 9), "hay", seed=q + i * 5, sub=2, rough=.12, flat=False)
    if not k.low:
        for q in range(4): k.log((44, 2.7 + (q // 3) * 3.6, 14 + (q % 3) * 4 + (q // 3) * 2), (48.6, 2.7 + (q // 3) * 3.6, 14 + (q % 3) * 4 + (q // 3) * 2), 1.9, "hay", n=9, wob=.02, ends="hay")
        ladder(k, (38, 1.3, 40), (41, 17, 40)); crate(k, (46, 3, 40), 3.4); crate(k, (46.4, 5.9, 40.4), 2.4, r=20); crate(k, (42, 2.6, 42), 2.6, r=12)


@model(46, 36, 46, 5)
def clay(k, i):
    """пустынный дом из глины: плоская крыша с бортиком, балки, навес, лестница наверх. Вариант 4: с погребом"""
    m = ("clay", "clay2", "plaster", "clay", "clay2")[i]; x0, x1, z0, z1 = 5., 35., 6., 34.; two = i in (1, 2); h = 13.5; fy = 1.
    k.box(((x0 + x1) / 2, .5, (z0 + z1) / 2), (x1 - x0 + 1.6, 1, z1 - z0 + 1.6), m, b=.3, t=.85)
    hole = (13., 27., z0 + 2, z0 + 10) if i == 4 else None
    if hole:
        k.air(hole[0], 0, hole[2], hole[1], 1.2, hole[3]); k.tri = [q for q in k.tri]
        k.tri.clear(); k.v[:] = 0
        for a, b, c, d in ((x0, x1, hole[3], z1), (x0, x1, z0, hole[2]), (x0, hole[0], hole[2], hole[3]), (hole[1], x1, hole[2], hole[3])): k.box(((a + b) / 2, .5, (c + d) / 2), (b - a, 1, d - c), m, t=.85)
    dx = 13. if i % 2 else 25.; W_ = lambda c, w=3.: (c - w / 2, c + w / 2, 6.4, 10.4)
    def floor(y, a0, a1, b0, b1, hh, D):
        wall(k, (a0, b1), (a1, b1), y, y + hh, 2.2, m, [(D - a0 - 2.4, D - a0 + 2.4, y, y + 8.2), (lambda q: (q[0], q[1], y + 5.4, y + 9.4))(W_((22 if D < (a0 + a1) / 2 else 7) if a1 - a0 > 24 else a1 - a0 - 4.2))], b_=0)
        wall(k, (a0, b0), (a1, b0), y, y + hh, 2.2, m, [(lambda q: (q[0], q[1], y + 5.4, y + 9.4))(W_((a1 - a0) / 2))], b_=0)
        for x in (a0, a1): wall(k, (x, b0), (x, b1), y, y + hh, 2.2, m, [(lambda q: (q[0], q[1], y + 5.4, y + 9.4))(W_((b1 - b0) * .6))], b_=0)
        k.box(((a0 + a1) / 2, y + hh - 2.6, (b0 + b1) / 2), (a1 - a0 - 1.6, 1.1, b1 - b0 - 1.6), m, t=.9)
        if not k.low:
            q = a0 + 3
            while q < a1 - 2: k.log((q, y + hh - 3.8, b0 - 2.1 - jit(.4)), (q, y + hh - 3.8, b1 + 2.1 + jit(.4)), .5, "log", n=7, vox=False); q += 4.2
        for (a, b, w, d) in (((a0 + a1) / 2, b0, a1 - a0 + 2.6, 2.6), ((a0 + a1) / 2, b1, a1 - a0 + 2.6, 2.6), (a0, (b0 + b1) / 2, 2.6, b1 - b0), (a1, (b0 + b1) / 2, 2.6, b1 - b0)): k.box((a, y + hh + .1, b), (w, .9, d), m, b=.35, t=1.08)
        k.box((D, y + 8.7, b1), (6.2, .9, 2.6), "board", b=.1)
        if not k.low:
            for j in range(4): k.box((D - 3.4, y + 4.1, b1 + 1.6 + j * 1.1), (.3, 8, 1.05), "old" if i != 2 else "blue", vox=False, t=R.uniform(.85, 1.1))
    floor(fy, x0, x1, z0, z1, h, dx)
    if two:
        a0, a1, b0, b1 = (x0, x0 + 17, z0, z1 - 6) if i == 1 else (x1 - 18, x1, z0, z1 - 4)
        k.air(a0 + 1, fy + h, b0 + 1, a1 - 1, fy + h + 12, b1 - 1); floor(fy + h - 2, a0, a1, b0, b1, 14, (a0 + a1) / 2)
    for j in range(9): k.box((x1 + 3, .75 + j * .72, z1 - 1 - j * 2.55), (4, 1.5 + j * 1.44, 2.6), m, t=.95, b=.12)  # лестница на крышу
    if i != 1:  # навес из ткани
        wx = dx; cl = ("cloth", "canvas", "cloth", "canvas", "cloth")[i]
        for s in (-5.5, 5.5): k.log((wx + s, 0, z1 + 8), (wx + s, 9.4, z1 + 8), .35, "log", n=6)
        n = 1 if k.low else 6
        for j in range(n): w = 12.4 / n; k.box((wx - 6.2 + (j + .5) * w, 10.4 - (0 if k.low else .35 * math.sin((j + .5) / n * math.pi)), z1 + 4.8), (w + .05, .22, 8.2), cl, rot(rx=15), vox=j % 2 == 0 or k.low, t=1.1 if j % 2 else .85)
    if not k.low:
        for j, (x, z, s) in enumerate(((x0 - 2, z1 + 2, 1.), (x0 - 2.4, z1 - 1.4, .8), (x0 - .6, z1 + 4.4, .7))):  # кувшины
            k.log((x, 0, z), (x, 1.6 * s, z), .8 * s, "clay2", r2=1.5 * s, n=12, wob=0); k.log((x, 1.6 * s, z), (x, 3.2 * s, z), 1.5 * s, "clay2", r2=.7 * s, n=12, wob=0); k.log((x, 3.2 * s, z), (x, 3.7 * s, z), .7 * s, "clay2", r2=.9 * s, n=12, ends="dark", wob=0)
        if i != 4: furniture(k, x0 + 2, x1 - 2, z0 + 2, z1 - 2, fy, i % 3)
        crate(k, (x1 - 6, fy + h - .5, z0 + 5) if not two else (x0 + 22, fy + h - .5, z1 - 4), 2.8, r=15)
    if hole and not k.low:
        for zz in (hole[2] - .2, hole[3] + .2): k.box(((hole[0] + hole[1]) / 2, 1.1, zz), (14.8, .5, .6), "board", vox=False)
        for xx in (hole[0] - .2, hole[1] + .2): k.box((xx, 1.1, (hole[2] + hole[3]) / 2), (.6, .5, 8.8), "board", vox=False)
