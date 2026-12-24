"""Новые жилые дома 2010..2020-х: nov12, nov25, ugnov, shkola. Общие приёмы фасада сверху, дома ниже."""
from ckit import *
from ckit import _MAP

# ---------- фасад по клеткам: этаж на пролёт ----------
DARK = ("wtall", "wtallb", "wdark", "wtall", "wtall", "wtallb", "wdark", "wtall"); WHITE = ("w2a", "w2b", "w2c", "w2a", "wblind", "w2c", "w2lit")
def rnd(*a): return random.Random(sum((q + 3) * p for q, p in zip(a, (7919, 104729, 1299709, 15485863)))).random()
def pick(S, *a): return S[int(rnd(*a) * len(S))]

def rect(k, m, P, n, t=1., st=None, uv=None):
    """четырёхугольник вдоль осей: сразу режем там, где потом пройдёт граница кусков, так граней выходит заметно меньше"""
    P = [np.array(p, float) for p in P]; G = k.grid or 1e9; C = []
    for a in (P[1] - P[0], P[3] - P[0]):
        ax = int(np.abs(a).argmax()); L = a[ax]; o = P[0][ax]; c = [0.]
        if np.abs(a).sum() - abs(L) < 1e-6: lo, hi = sorted((o, o + L)); c += sorted((g - o) / L for g in range(int(G * math.ceil((lo + 1.2) / G)), int(math.ceil(hi - 1.2)), int(G)))
        C.append(c + [1.])
    f = lambda Q, a, b: tuple(np.array(Q[0], float) + (np.array(Q[1], float) - Q[0]) * a + (np.array(Q[3], float) - Q[0]) * b)
    for a, b in zip(C[0], C[0][1:]):
        for c, d in zip(C[1], C[1][1:]): q = ((a, c), (b, c), (b, d), (a, d)); k.face(m, [f(P, *e) for e in q], np.array(n, float), t, st=st and [f(st, *e) for e in q], uv=uv and [f(uv, *e) for e in q])
def rpic(k, name, P, n, t=1.):
    sh, x, y, w, h = PIC[name]; W, H = PSIZE[sh]; e = .06; u0, u1, v0, v1 = (x + e) / W, (x + w - e) / W, (y + e) / H, (y + h - e) / H; rect(k, sh, P, n, t, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
def fq(w, u0, u1, y0, y1, d, m, t=1., fh=FH, back=False):
    """грань стены, рисунок подогнан под этаж: швы панелей и камня ложатся на перекрытия"""
    if u1 - u0 < .05 or y1 - y0 < .05: return
    s = SKIN.get(m); v = STRIP[s][2] / fh if s else 1; h = v if s in ("clad", "stoneb", "facing") else 1
    P = [w.at(u0, y0, d), w.at(u1, y0, d), w.at(u1, y1, d), w.at(u0, y1, d)]; rect(w.k, m, P, -w.n if back else w.n, t, st=[(u * h, (w.oy - y) * v) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))])
def jamb(w, u, d0, d1, y0, y1, m, sg, t=.9):
    """грань поперёк стены; sg: 1 смотрит вправо, -1 влево (если глядеть снаружи)"""
    s = SKIN.get(m); v = STRIP[s][2] / FH if s else 1
    rect(w.k, m, [w.at(u, y0, d0), w.at(u, y0, d1), w.at(u, y1, d1), w.at(u, y1, d0)], w.u3 * sg, t, st=[(d, (w.oy - y) * v) for d, y in ((d0, y0), (d1, y0), (d1, y1), (d0, y1))])
def lid(w, u0, u1, d0, d1, y, m, sg, t=.9): w.k.face(m, [w.at(u0, y, d0), w.at(u1, y, d0), w.at(u1, y, d1), w.at(u0, y, d1)], np.array((0, sg, 0.)), t, st=[(u0, d0), (u1, d0), (u1, d1), (u0, d1)])
def inpic(w, a, b, c, d, p, th=2, t=.8): rpic(w.k, p, [w.at(b, c, -th - .07), w.at(a, c, -th - .07), w.at(a, d, -th - .07), w.at(b, d, -th - .07)], -w.n, t)

def hole(w, a, b, c, d, pic, deep=.8, rev="c_dark", sill=None, th=2, inn=True, t=1.):
    """окно в уже налитой стене: кубики, стекло, откосы. Поле вокруг рисует вызывающий"""
    w.fill(a, b, c, d, -th, 0, 0); w.fill(a, b, c, d, -th, 1 - th, 7); two = [(a, b)] if b - a < 8.5 else [(a, (a + b) / 2), ((a + b) / 2, b)]; [rpic(w.k, pic, [w.at(p, c, -deep), w.at(q, c, -deep), w.at(q, d, -deep), w.at(p, d, -deep)], w.n, t) for p, q in (two if pic[:4] != "shop" else [(a, b)])]; jamb(w, a, -deep, 0, c, d, rev, 1); jamb(w, b, -deep, 0, c, d, rev, -1); lid(w, a, b, -deep, 0, d, rev, -1, .8)
    if sill: bar(w, a - .2, b + .2, c - .3, c, -.6, .4, sill, "dlr")
    else: lid(w, a, b, -deep, 0, c, rev, 1)
    inn and inpic(w, a, b, c, d, pic, th)
def cell(w, u0, u1, y, win, pic, col, fh=FH, **q):
    """клетка фасада: окно win = (от, до, низ, верх) и поле вокруг. col: (материал, яркость) или словарь частей l r s t (лево, право, низ, верх)"""
    a, b, lo, hi = win; g = (lambda p: col[p]) if isinstance(col, dict) else (lambda p: col)
    fq(w, u0, a, y, y + fh, 0, *g("l"), fh); fq(w, b, u1, y, y + fh, 0, *g("r"), fh); fq(w, a, b, y, y + lo, 0, *g("s"), fh); fq(w, a, b, y + hi, y + fh, 0, *g("t"), fh); hole(w, a, b, y + lo, y + hi, pic, **q)

def pane(w, u0, u1, y0, n, d, m="gla", fh=FH, back=False, t=1., cw=4., seed=0):
    """стекло на n этажей: стойки рисунка подогнаны под ширину, на каждом этаже свой сдвиг, чтобы занавески не повторялись"""
    c = max(1, round((u1 - u0) / cw)) * cw; h = STRIP[m if m in STRIP else SKIN[m]][2]
    for j in range(n): o = cw * int(rnd(j, int(u0 * 3), seed, int(d)) * 8); y = y0 + j * fh; rect(w.k, m, [w.at(u0, y, d), w.at(u1, y, d), w.at(u1, y + fh, d), w.at(u0, y + fh, d)], -w.n if back else w.n, t, st=[(o, h), (o + c, h), (o + c, 0), (o, 0)])
CW = {"gla": 4., "gld": 4., "glg": 4., "glb": 32 / 12, "glc": 32 / 6}
def glog(w, u0, u1, y0, n, dep=3, m="gla", band="c_white", fh=FH, rail=None, side=None, top=True, bh=.35):
    """столб застеклённых лоджий: выступ на dep, перекрытия полосами. rail(j) -> (материал, яркость) глухой низ"""
    k = w.k; y1 = y0 + n * fh; w.fill(u0, u1, y0, y1, -2, 0, 0); w.fill(u0, u1, y0, y1, dep - 1, dep, 7); [w.fill(a, a + 1, y0, y1, 0, dep, 7) for a in (u0, u1 - 1)]
    pane(w, u0, u1, y0, n, dep, m, fh, cw=CW[m]); pane(w, u0, u1, y0, n, dep - 1, m, fh, True, .8, CW[m])
    for u, g in ((u0, -1), (u1, 1)): jamb(w, u, 0, dep, y0, y1, side or m, g); jamb(w, u - g * .4, -2, dep - 1, y0, y1, "c_beige", -g, .8)
    for j in range(n + (1 if top else 0)): y = y0 + j * fh; bar(w, u0 - .3, u1 + .3, y - .9, y + bh, 0, dep + .35, band); w.fill(u0, u1, y - 1, y, -2, dep, 3)
    for j in range(n if rail else 0): r = rail(j); r and bar(w, u0 - .1, u1 + .1, y0 + j * fh + bh, y0 + j * fh + 3.6, 0, dep + .12, r[0], "d", r[1])
def olog(w, u0, u1, y0, n, dep=2, rec=3, col=("alw", 1.), door=("wtall", "wdark", "wtallb"), rail="glass", rm="c_dark", fh=FH, slab="c_white", rf=None):
    """столб открытых лоджий: ниша глубиной rec и балкон на dep наружу. rail: glass или материал; rf(j) -> материал ограждения"""
    y1 = y0 + n * fh; w.fill(u0, u1, y0, y1, -rec, 0, 0); w.fill(u0, u1, y0, y1, -rec - 1, -rec, MAT[col[0]][2]); a = (u0 + u1) / 2; b, c = a - (u1 - u0) * .36, a + (u1 - u0) * .36
    for g, u in ((1, u0), (-1, u1)): jamb(w, u, -rec, 0, y0, y1, col[0], g, col[1]); fq(w, *((u0, b) if g > 0 else (c, u1)), y0, y1, -rec, *col, fh)
    fq(w, u0, u1, y0, y1, -rec - 1, "inw", .8, fh, back=True)
    bar(w, u0 - .2, u1 + .2, y1 - .9, y1, -rec, dep, slab, "b"); w.fill(u0, u1, y1 - 1, y1, -rec - 1, dep, 3)
    for j in range(n):
        y = y0 + j * fh; r = (rf(j) if rf else rail); p = pick(door, j, int(u0), n); [rpic(w.k, g, [w.at(e, y, -rec), w.at(f, y, -rec), w.at(f, y + fh - .9, -rec), w.at(e, y + fh - .9, -rec)], w.n) for e, f, g in ((b, a, p), (a, c, pick(door, j, int(u1), 5)))]; w.fill(b, c, y, y + 8, -rec - 1, -rec, 7)
        bar(w, u0 - .2, u1 + .2, y - .9, y + .1, 0, dep, slab); [lid(w, u0, u1, -2.1, 0, e, slab, g) for e, g in ((y + .06, 1), (y - .9, -1)) if j or g > 0]; w.fill(u0, u1, y - 1, y, -rec - 1, dep, 3); w.fill(u0, u1, y, y + 3, dep - 1, dep, 7 if r == "glass" else 8)
        w.box(u0, u1, y + .3, y + 3.5, dep - .3, dep - .1, r, vox=False, skip="lrd" if r != "glass" else "udlr", t=1)
        for u, g in ((u0, "l"), (u1 - .2, "r")): w.box(u, u + .2, y + .3, y + 3.5, 0, dep - .1, r, vox=False, skip="fbd" if r != "glass" else "udfb", t=1); w.fill(u if g == "l" else u - .8, u + (1 if g == "l" else .2), y, y + 3, 0, dep, 7 if r == "glass" else 8)
        bar(w, u0 - .1, u1 + .1, y + 3.5, y + 3.8, dep - .45, dep, rm, "lrd")
def basket(w, u, y, m="c_dark", p="vent", s=4., h=2.7): w.box(u - s / 2, u + s / 2, y, y + h, 0, 1.7, m, vox=False, skip="bf", t=1); w.pic(u - s / 2, u + s / 2, y, y + h, 1.7, p, .95)
def bar(w, u0, u1, y0, y1, d0, d1, m, skip="", t=1.):
    """полоса на стене без кубиков и без задней грани, порезана по кускам: на длинных полосах вдвое легче коробки"""
    fq(w, u0, u1, y0, y1, d1, m, t); q = lambda y, n: rect(w.k, m, [w.at(u0, y, d1), w.at(u1, y, d1), w.at(u1, y, d0), w.at(u0, y, d0)], (0, n, 0), t * (.95 if n > 0 else .8), st=[(u0, 0), (u1, 0), (u1, .5), (u0, .5)] if m in SKIN else None)
    "u" in skip or q(y1, 1); "d" in skip or q(y0, -1); "l" in skip or jamb(w, u0, d0, d1, y0, y1, m, -1, t); "r" in skip or jamb(w, u1, d0, d1, y0, y1, m, 1, t)
def frame(w, u0, u1, y0, y1, m, d=1.3, b=.9, t=1.):
    """объёмная рамка на фасаде"""
    bar(w, u0, u1, y0, y0 + b, 0, d, m, "", t); bar(w, u0, u1, y1 - b, y1, 0, d, m, "", t); bar(w, u0, u0 + b, y0 + b, y1 - b, 0, d, m, "ud", t); bar(w, u1 - b, u1, y0 + b, y1 - b, 0, d, m, "ud", t)
def belt(k, x0, x1, z0, z1, y0, y1, o, m, t=1., i=0.):
    """пояс вокруг дома, выступ o"""
    y, h = (y0 + y1) / 2, y1 - y0; i = i or .01
    for c, s, q in ((((x0 + x1) / 2, y, z1 + (o - i) / 2), (x1 - x0 + 2 * o, h, o + i), "b"), (((x0 + x1) / 2, y, z0 - (o - i) / 2), (x1 - x0 + 2 * o, h, o + i), "f"), ((x0 - (o - i) / 2, y, (z0 + z1) / 2), (o + i, h, z1 - z0), "rfb"), ((x1 + (o - i) / 2, y, (z0 + z1) / 2), (o + i, h, z1 - z0), "lfb")): k.box(c, s, m, vox=False, skip=q if i < .1 else "", t=t)

# ---------- первый этаж ----------
def leaf(w, u, y, L, kind="glass", sg=1, d=0., h=7.9):
    """распахнутая наружу створка, петли на u"""
    if kind == "glass":
        w.box(u - .07, u + .07, y + .2, y + h, d, d + L, "glass", vox=False, skip="udfb"); [w.box(u - .14, u + .14, a, b, d + e, d + f, "c_dark", vox=False) for a, b, e, f in ((y, y + .5, 0, L), (y + h - .3, y + h, 0, L), (y + .5, y + h - .3, L - .3, L))]; w.box(u - .3, u + .3, y + 3.2, y + 4.8, d + L - .75, d + L - .6, "c_chrome", vox=False)
    else:
        w.box(u - .12, u + .12, y, y + h, d, d + L, "c_dark", vox=False, skip="lrdb"); [w.k.pic(kind, [w.at(u + g * .14, y, a), w.at(u + g * .14, y, b), w.at(u + g * .14, y + h, b), w.at(u + g * .14, y + h, a)], w.u3 * g) for g, a, b in ((1, d, d + L), (-1, d + L, d))]
def door(w, a, b, y, top=8.2, th=2, rev="c_dark", inner="inw"):
    """открытый проём: кубики убраны, откосы на толщину стены"""
    w.fill(a, b, y, y + top, -th, 0, 0); jamb(w, a, -th, 0, y, y + top, rev, 1); jamb(w, b, -th, 0, y, y + top, rev, -1); lid(w, a, b, -th, 0, y + top, rev, -1, .7); lid(w, a, b, -th, 0, y + .02, "c_grey", 1)
SG = {"sg_food": (12, "c_red"), "sg_pharm": (10, "c_green"), "sg_cafe": (10, "c_brown"), "sg_book": (10, "c_blue"), "sg_bank": (8, "c_green"), "sg_cine": (8, "c_navy")}
def awning(w, u0, u1, y, m, d=3.2, h=1.7):
    """косой козырёк из ткани"""
    A, B, C, D = w.at(u0, y + h, 0), w.at(u1, y + h, 0), w.at(u1, y, d), w.at(u0, y, d); n = w.n * h + np.array((0, d, 0.)); n /= np.linalg.norm(n); w.k.face(m, [D, C, B, A], n, 1); w.k.face(m, [q - n * .12 for q in (D, C, B, A)], -n, .55); w.box(u0, u1, y - .6, y, d - .1, d, m, vox=False, skip="ud", t=.9)
    for u, g in ((u0, -1), (u1, 1)): w.k.face(m, [w.at(u, y + h, 0), w.at(u, y, 0), w.at(u, y, d)], w.u3 * g, .8)
def street(w, segs, H=13., m="grn", mt=1., plinth="grn", top="c_dark", G=10.4):
    """первый этаж вдоль стены w от земли до 1 + H. segs: (что, ширина, ...): p простенок [материал], s витрина картинка [вывеска [цвет [маркиза]]], d дверь магазина, e парадная [материал портала], g ворота, v окно с жалюзи; ширины подгоняются растяжкой простенков"""
    k = w.k; free = w.L - sum(q[1] for q in segs); np_ = sum(q[0] == "p" for q in segs); u = 0.; Y = 1 + H; w.oy = Y; w.fill(0, w.L, 0, Y, -2, 0, MAT[m][2])
    for q in segs:
        c, L = q[0], q[1] + (free / np_ if q[0] == "p" else 0); a, b = u, u + L; u = b; q = tuple(q[2:]) + (None,) * 4
        if c == "p":
            pm = q[0] or m; fq(w, a, b, 0, Y, 0, pm, mt, H); w.quad(a, b, 1, Y, -2, "c_beige", .9, back=True)
            if L < 6: w.box(a + .2, b - .2, 0, Y - 2.6, 0, .55, pm, vox=False, skip="b", t=mt * .96)
            continue
        fq(w, a, b, G, Y, 0, top if c in "sd" else m, 1 if c in "sd" else mt, H); w.quad(a, b, G, Y, -2, "c_beige", .9, back=True)
        if c == "s":
            hole(w, a, b, 1.4, G, q[0], deep=1.1, th=2); fq(w, a, b, 0, 1.4, 0, plinth, .9, H)
            if q[1]:
                sw, sc = SG[q[1]]; sc = q[2] or sc; e = (a + b) / 2; h = 2.7; g = min(sw * h / 3, L - 1) / 2; w.box(a + .15, b - .15, G + .1, Y - .1, 0, .7, sc, vox=False, skip="b", t=1); w.box(e - g, e + g, G + .05, G + .15 + h, .7, 1.1, sc, vox=False, skip="bf", t=1); w.pic(e - g, e + g, G + .05, G + .15 + h, 1.12, q[1], 1.15)
            q[3] and awning(w, a + .3, b - .3, 8.6, q[3])
        elif c == "d":
            e = (a + b) / 2; g = min(L / 2 - .4, 2.9); fq(w, a, e - g, 0, G, 0, "c_dark"); fq(w, e + g, b, 0, G, 0, "c_dark"); fq(w, e - g, e + g, 9.3, G, 0, "c_dark"); door(w, e - g, e + g, 1, 8.3); leaf(w, e - g + .1, 1, g * 1.0, "glass"); leaf(w, e + g - .1, 1, g * 1.0, "glass"); w.box(e - g - .6, e + g + .6, 0, .95, 0, 3.4, "slabs", skip="bd"); w.box(a, b, G - .2, G + .35, 0, 3.2, "c_dark", vox=False, skip="b"); w.box(e - 1.2, e + 1.2, G - .32, G - .2, 1.2, 1.8, "lampY", vox=False, skip="u")
            w.quad(a, e - g, 1, G, -2, "c_beige", .9, back=True); w.quad(e + g, b, 1, G, -2, "c_beige", .9, back=True); w.quad(e - g, e + g, 9.3, G, -2, "c_beige", .9, back=True)
        elif c == "e":
            pm = q[0] or "c_white"; e = a + L * .42; g = 2.8; r = "c_wood"; fq(w, a, e - g, 0, G, 0, r); fq(w, e - g, e + g, 9.2, G, 0, r); fq(w, e + g, b, 0, 1.6, 0, r); door(w, e - g, e + g, 1, 8.2, rev="c_silver"); leaf(w, e - g + .15, 1, 4.6, "door2"); x = min(b - 1.2, e + g + 4.6)
            hole(w, e + g + .5, x, 1.6, G - .6, "wdark"); fq(w, e + g, e + g + .5, 1.6, G, 0, r); fq(w, x, b, 1.6, G, 0, r); fq(w, e + g + .5, x, G - .6, G, 0, r); [w.quad(p, s, 1, G, -2, "c_beige", .9, back=True) for p, s in ((a, e - g), (e + g, b))]; w.quad(e - g, e + g, 9.2, G, -2, "c_beige", .9, back=True)
            for p in (a, b - .9): w.box(p, p + .9, 0, G + 1, 0, 4, pm, skip="b", vm=3, t=1)
            w.box(a - .4, b + .4, G + 1, G + 2, 0, 5, pm, skip="b", vm=3, t=1); w.box(a + .9, b - .9, 0, .95, 0, 5.4, "slabs", skip="bd"); w.box(a + 1.5, b - 1.5, G + .85, G + 1, 1.8, 2.3, "lampY", vox=False, skip="u"); w.pic(a + 1.1, a + 2.6, 4.4, 5.9, .12, "meter")
        elif c == "g":
            hole(w, a + .8, b - .8, 1, 9.6, "gate", deep=1., rev="c_grey", inn=False); fq(w, a, a + .8, 0, G, 0, m, mt, H); fq(w, b - .8, b, 0, G, 0, m, mt, H); fq(w, a + .8, b - .8, 9.6, G, 0, m, mt, H); fq(w, a + .8, b - .8, 0, 1, 0, plinth, .8, H); w.quad(a, b, 1, G, -2, "c_beige", .9, back=True)
        elif c == "v":
            e, f = (a + b) / 2 - 2.7, (a + b) / 2 + 2.7; hole(w, e, f, 4, 9.6, q[0] or "wdark", rev="c_dark"); fq(w, a, e, 0, G, 0, m, mt, H); fq(w, f, b, 0, G, 0, m, mt, H); fq(w, e, f, 0, 4, 0, m, mt, H); fq(w, e, f, 9.6, G, 0, m, mt, H); w.quad(a, b, 1, G, -2, "c_beige", .9, back=True)

# ---------- внутри и крыша ----------
def furn(k, x, z, y, s=0, m="c_wood"):
    """мебель у точки: 0 стеллаж, 1 стол со стульями, 2 диван, 3 прилавок, 4 кровать"""
    B = lambda dx, dy, dz, a, b, c, q=m, **o: k.box((x + dx, y + dy + b / 2, z + dz), (a, b, c), q, t=1, **o)
    if s == 0: B(0, 0, 0, 9, 6.5, .5, skip="d"); [B(0, 1.2 + 2 * j, 1, 9, .25, 1.6, vox=False, skip="lrb") for j in range(3)]; [B(-2.8 + 2.6 * j, 1.45 + 2 * (j % 3), 1, 2, 1.3, 1.1, ("c_red", "c_blue", "c_green")[j], vox=False, skip="bd") for j in range(3)]
    elif s == 1: B(0, 2.4, 0, 6, .35, 3.2, vox=False); B(0, 0, 0, 5, 2.4, .5, "c_dark", skip="ud"); [B(-g, 0, g * 3, 1.7, 1.7, 1.7, "c_grey", vox=False, skip="d") for g in (-1, 1)]
    elif s == 2: B(0, 0, 0, 7.5, 1.5, 3, "c_navy"); B(0, 1.5, -1.2, 7.5, 1.8, .7, "c_navy", vox=False); [B(g * 3.5, 1.5, .2, .7, .9, 2.6, "c_navy", vox=False) for g in (-1, 1)]
    elif s == 3: B(0, 0, 0, 9, 3.2, 2, "c_white"); B(0, 3.2, 0, 9.4, .25, 2.4, "c_dark", vox=False); B(2.6, 3.45, 0, 1.2, 1.1, .9, "c_black", vox=False)
    else: B(0, 0, 0, 6, 1.5, 7, "c_brown"); B(0, 1.5, .4, 5.6, .7, 6, "c_white", vox=False); B(0, 1.5, -3.3, 6, 2, .4, "c_brown", vox=False)
def deck(k, x0, x1, z0, z1, y, m="floor", under="inw", hole=None, vox=3):
    """перекрытие: один растянутый рисунок на всю плиту, граней мало"""
    H = STRIP[SKIN[m]][2] if m in SKIN else 1; q = [(x0, x1, z0, z1)] if not hole else [(x0, hole[0], z0, z1), (hole[1], x1, z0, z1), (hole[0], hole[1], z0, hole[2]), (hole[0], hole[1], hole[3], z1)]; o = z0; near = m in ("floor", "roof"); v = 1 if near else H / (z1 - z0)
    for a, b, c, d in q:
        if b - a < .05 or d - c < .05: continue
        k.fill(((a + b) / 2, y - .5, (c + d) / 2), np.array(((b - a) / 2, .5, (d - c) / 2)), np.eye(3), vox); rect(k, m, [(a, y, d), (b, y, d), (b, y, c), (a, y, c)], (0, 1, 0), 1., st=[(p, (r - o) * v) for p, r in ((a, d), (b, d), (b, c), (a, c))])
        under and rect(k, under, [(a, y - 1, c), (b, y - 1, c), (b, y - 1, d), (a, y - 1, d)], (0, -1, 0), .85)
def wal(k, a, b, y0, y1, m="c_beige", m2=None, door=None, sides="+-"):
    """перегородка толщиной 1 из точки a (x, z) в b вдоль оси, краска без рисунка. door: (от, до) проём высотой 8. sides: какие стороны рисовать"""
    ax = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1; lo, hi = sorted((a[ax], b[ax])); c = a[1 - ax]; pt = lambda u, y, d: (u, y, c + d) if ax == 0 else (c + d, y, u); n = np.array((0, 0, 1.)) if ax == 0 else np.array((1., 0, 0))
    for p, q, y in ([(lo, hi, y0)] if not door else [(lo, lo + door[0], y0), (lo + door[1], hi, y0), (lo + door[0], lo + door[1], y0 + 8)]):
        if q - p < .05 or y1 - y < .05: continue
        A, B = np.array(pt(p, y, -.5)), np.array(pt(q, y1, .5)); k.fill((A + B) / 2, np.abs(B - A) / 2, np.eye(3), 4); [rect(k, mm, [pt(p, y, g * .5), pt(q, y, g * .5), pt(q, y1, g * .5), pt(p, y1, g * .5)], n * g, .95) for mm, g, s in ((m, 1, "+"), (m2 or m, -1, "-")) if s in sides]
    if door:
        for u, g in ((lo + door[0], 1), (lo + door[1], -1)): k.face("c_wood", [pt(u, y0, -.55), pt(u, y0, .55), pt(u, y0 + 8, .55), pt(u, y0 + 8, -.55)], np.eye(3)[0 if ax == 0 else 2] * g, .9)
        k.face("c_wood", [pt(lo + door[0], y0 + 8, -.55), pt(lo + door[1], y0 + 8, -.55), pt(lo + door[1], y0 + 8, .55), pt(lo + door[0], y0 + 8, .55)], np.array((0, -1., 0)), .7)
def steps(k, x0, z0, ys, w=9, l=16, m="cnc", rail="c_dark", near=99):
    """как stairs из набора, но рисуются только видимые грани: вдвое легче"""
    hw = (w - 1) / 2; run = l - 8
    for lv, (a, b) in enumerate(zip(ys, ys[1:])):
        half = int(round((b - a) / 2)); rest = int(round(b - a - half))
        for sg, y, n, xa in ((1, a, half, x0), (-1, a + half, rest, x0 + w - hw)):
            xb = xa + hw; Z = lambda i: z0 + 4 + (i / n * run if sg > 0 else run - i / n * run); xi = xb if sg > 0 else xa; s = np.array((1. if sg > 0 else -1., 0, 0))
            for i in range(n):
                p, q = Z(i), Z(i + 1); lv < near and k.face("c_silver", [(xa, y + i + 1, p), (xb, y + i + 1, p), (xb, y + i + 1, q), (xa, y + i + 1, q)], np.array((0, 1., 0)), .95); lv < near and k.face("c_grey", [(xa, y + i, p), (xb, y + i, p), (xb, y + i + 1, p), (xa, y + i + 1, p)], np.array((0, 0, -1. * sg)), .95)
                k.fill(((xa + xb) / 2, y + i - .5, (p + q) / 2), np.array((hw / 2, .5, run / n / 2)), np.eye(3), 3); k.fill(((xa + xb) / 2, y + i + .5, (p + q) / 2), np.array((hw / 2, .5, run / n / 2)), np.eye(3), 3)
            k.face("c_silver", [(xi, y - 1, Z(0)), (xi, y + 1.1, Z(0)), (xi, y + n + .1, Z(n)), (xi, y + n - 1.4, Z(n))], s, .8); d = np.array((0, -run / n, -1. * sg)); k.face("c_silver", [(xa, y - 1.2, Z(0)), (xb, y - 1.2, Z(0)), (xb, y + n - 1.4, Z(n)), (xa, y + n - 1.4, Z(n))], d / np.linalg.norm(d), .75)
            if lv >= near: g = np.array((0, run / n, -1. * sg)); k.face("rbl", [(xa, y + .5, Z(0)), (xb, y + .5, Z(0)), (xb, y + n + .5, Z(n)), (xa, y + n + .5, Z(n))], g / np.linalg.norm(g), .95, st=[(0, 0), (0, 4), (n * .5, 4), (n * .5, 0)])
            k.beam((xi, y + 3.6, Z(0)), (xi, y + n + 3.6, Z(n)), .25, .3, rail, vox=False, skip="lrd")
        k.box((x0 + w / 2, a + half - .5, z0 + l - 2), (w, 1, 4), "c_silver", skip="lrf", vm=3, t=.95)
def shaft(k, x, z, ys, w=9, l=16, booth=9., bm="stg", m="c_beige", near=99):
    """лестница с площадкой у z и сплошными стенами вокруг, на последнем уровне будка с дверью в сторону -z. Проём для плит: hatch(x, z)"""
    steps(k, x, z, ys, w, l, near=near); a, b = ys[0], ys[-1] - 1
    for q in (x - .5, x + w + .5): wal(k, (q, z), (q, z + l), a, b, m)
    wal(k, (x - 1, z + l + .5), (x + w + 1, z + l + .5), a, b, m)
    if booth:
        y = ys[-1]; a, b, c, d = x - 1.2, x + w + 1.2, z - 1.2, z + l + 1.2; h = booth
        for s in "fblr":
            q = Side(k, s, a, b, c, d, oy=y); e = q.L / 2
            for p, r, i in ([(0, q.L, y)] if s != "b" else [(0, e - 2.6, y), (e + 2.6, q.L, y), (e - 2.6, e + 2.6, y + (min(8, h - .8) if h > 6 else h))]): q.fill(p, r, i, y + h, -1, 0, MAT[bm][2]); fq(q, p, r, i, y + h, 0, bm); fq(q, p, r, i, y + h, -1, "c_beige", .9, back=True)
            if s == "b": [jamb(q, e - g * 2.6, -1, 0, y, y + min(8, h), "c_dark", g) for g in (1, -1)]; leaf(q, e + 2.5, y, 4.4, "door2", h=min(7.9, h - .1 if h < 6 else h - .9))
        k.box(((a + b) / 2, y + h + .35, (c + d) / 2), (b - a + 1.4, .7, d - c + 1.4), "roof", t=1)
def hatch(x, z, w=9, l=16): return (x, x + w, z + 4, z + l)
def rooms(k, y, h, x0, x1, zc, z1, xs, sx, w=9, m="c_white", m2="c_beige", doors=9):
    """этаж: стена коридора вдоль x на глубине zc с дверью в каждую комнату и поперечные стены в точках xs до z1. sx: где лестница (там стены нет)"""
    X = [x0] + list(xs) + [x1]
    for a, b in zip(X, X[1:]):
        for c, d in ([(a, b)] if b <= sx or a >= sx + w else [(a, sx - 1), (sx + w + 1, b)]):
            if d - c > 9: e = (d - c) * .5; wal(k, (c, zc), (d, zc), y, y + h, m, m2, door=(e - 2.6, e + 2.6))
            elif d - c > 1: wal(k, (c, zc), (d, zc), y, y + h, m, m2)
    for a in xs: wal(k, (a, zc + .5), (a, z1), y, y + h, m, m2)
def roofkit(k, x0, x1, z0, z1, y, seed, n=7, avoid=(), hmax=9., ant=True):
    """мелочь на крыше: кондиционеры, грибки, короба, стояки, антенна не выше hmax. avoid: [(x0, x1, z0, z1)]"""
    r = random.Random(seed); done = list(avoid); i = 0
    for _ in range(80):
        if i >= n: break
        q = i % 5; a, b = r.uniform(x0 + 5, x1 - 5), r.uniform(z0 + 5, z1 - 5); s = (4, 1.6, 5.5, 2.5, 2)[q]
        if any(e - s < a < f + s and g - s < b < h + s for e, f, g, h in done): continue
        done.append((a - s, a + s, b - s, b + s)); i += 1
        if q == 0: k.box((a, y + 2, b), (6, 3.4, 4), "c_silver", t=1, skip="d"); [k.log((a + g, y + 3.7, b), (a + g, y + 4, b), 1.25, "c_dark", n=10, vox=False, ends="c_black") for g in (-1.5, 1.5)]; k.pic("vent", [(a - 2.8, y + .7, b + 2.12), (a + 2.8, y + .7, b + 2.12), (a + 2.8, y + 3.4, b + 2.12), (a - 2.8, y + 3.4, b + 2.12)], (0, 0, 1))
        elif q == 1: k.log((a, y, b), (a, y + 3, b), .8, "c_silver", n=8, ends=None); k.log((a, y + 3, b), (a, y + 3.8, b), 1.3, "c_silver", n=8, r2=.2, ends="c_dark")
        elif q == 2: k.box((a, y + 1.6, b), (10, 1.8, 2), "rbl", t=1); [k.box((a + g, y + .35, b), (.5, .7, 2.2), "c_dark", vox=False) for g in (-4, 0, 4)]; k.box((a + 4, y + 3, b), (2, 1.4, 2), "c_silver", vox=False, skip="d")
        elif q == 3: k.box((a, y + 1.6, b), (4, 3.2, 3), "stg", t=1, skip="d"); k.box((a, y + 3.4, b), (4.8, .4, 3.8), "c_steel", vox=False)
        elif ant: k.beam((a, y, b), (a, y + hmax, b), .3, .3, "c_steel", vox=False); [k.beam((a - 1.6 + j * .3, y + hmax * .6 + j * 1.3, b), (a + 1.6 - j * .3, y + hmax * .6 + j * 1.3, b), .15, .15, "c_steel", vox=False) for j in range(3)]
def rim(k, x0, x1, z0, z1, y, h=2.6, m="alw", cap="c_silver", t=1., sides="fblr"):
    """парапет стены: наружная грань в плоскости дома, внутренняя, отлив"""
    for s in sides: w = Side(k, s, x0, x1, z0, z1, oy=y); w.fill(0, w.L, y, y + h, -1, 0, MAT[m][2]); fq(w, 0, w.L, y, y + h, 0, m, t, h * 2 if SKIN.get(m) == "clad" else FH); w.quad(1, w.L - 1, y, y + h, -1, "stg", .9, back=True); e = 0 if s in "fb" else 1; w.box(e - (.3 if not e else 0), w.L - e + (.3 if not e else 0), y + h, y + h + .3, -1.2, .35, cap, vox=False, skip="" if not e else "lr", t=1)

# ---------- стена целиком ----------
def wallup(w, bays, y0, n, paint, m="alw", win=(6, 2., 9.2), pics=DARK, seed=0, col=None, ac=0., sill="c_silver", rev="c_dark", acp="vent", extra=None):
    """стена по пролётам [(вид, ширина)] на n этажей от y0. paint(пролёт, этаж) -> цвет клетки. Виды: w окно, W широкое окно, n узкое, s лестничное (сдвинуто на пол-этажа), x глухой, прочие буквы берутся из col: {буква: функция(w, от, до)}"""
    y1 = y0 + n * FH; w.oy = y0; w.fill(0, w.L, y0, y1, -2, 0, MAT[m][2]); g = w.L / sum(q[1] for q in bays); bays = [(c, L * g) for c, L in bays]; u = 0.; run = None; col = col or {}
    for i, (c, L) in enumerate(list(bays) + [("end", 0)]):
        a, b = u, u + L; u = b
        if c in col or c == "end":
            if run is not None: fq(w, run, a, y0, y1, -2, "c_beige", .9, back=True); run = None
            if c != "end": col[c](w, a, b)
            continue
        run = a if run is None else run
        if c == "x": fq(w, a, b, y0, y1, 0, *(lambda q: q["l"] if isinstance(q, dict) else q)(paint(i, 0))); continue
        g = {"w": win[0], "W": min(L - 1.6, win[0] * 1.8), "n": 3.4, "s": 4.5}[c] / 2; e = (a + b) / 2
        for j in range(n):
            lo, hi = (win[1], win[2]) if c != "s" else (4.5, 9.8)
            cell(w, a, b, y0 + j * FH, (e - g, e + g, lo, hi), "wdark" if c == "s" else pick(pics, i, j, seed), paint(i, j), sill=sill, rev=rev)
            if ac and j and c == "w" and rnd(i, j, seed, 9) < ac: basket(w, e + g - 2, y0 + j * FH - 1.1, p=acp)
def piers(P):
    """раскраска, где простенок общий у двух соседних окон, а перемычка общая у двух этажей: рисунок крупный. P(ряд, место, что) -> (материал, яркость)"""
    return lambda i, j: {"l": P(j, i, 0), "r": P(j, i + 1, 0), "s": P(j, i, 1), "t": P(j + 1, i, 1)}

# ---------- nov12 ----------
S12 = [[("p", 2), ("s", 16, "shop4", "sg_book"), ("d", 7), ("s", 15, "shop4"), ("p", 2), ("e", 15), ("p", 2), ("s", 15, "shop2", "sg_pharm"), ("d", 7), ("s", 15, "shop2", None), ("p", 2)],
       [("p", 2), ("s", 17, "shop1", "sg_food"), ("d", 7), ("s", 17, "shop1", None), ("p", 2), ("s", 14, "shop3", "sg_cafe", None, "c_orange"), ("d", 7), ("p", 2), ("e", 15), ("p", 2)],
       [("p", 2), ("e", 14), ("p", 2), ("s", 15, "shop3", "sg_cafe"), ("d", 7), ("s", 15, "shop3", None), ("p", 2), ("s", 15, "wdark", "sg_bank"), ("d", 7), ("s", 15, "wdark", None), ("p", 2)],
       [("p", 2), ("s", 15, "shop2", "sg_pharm"), ("d", 7), ("p", 2), ("e", 15), ("p", 2), ("s", 17, "shop1", "sg_food"), ("d", 7), ("s", 17, "shop1", None), ("p", 2)]]
PORT = ("c_white", "c_orange", "c_dark", "c_white")
@model(110, 146, 58, 4)
def nov12(k, i):
    x0, x1, z0, z1 = 6, 104, 9, 48; ys = [1] + [14 + FH * j for j in range(12)]; n = 11; T = ys[-1]; X = [(x0, x1, n)] if i != 3 else [(x0, 61, n), (61, x1, n - 2)]; rm = ("alb", "ald", "fbr", "alr")[i]
    PX = lambda *C: (lambda j, p, q: next((m, t) for lim, m, t in C if rnd(j, p, q, i) + (.5 - j / n) * .55 < lim))
    if i == 0: P = piers(PX((.52, "alw", 1.02), (.66, "als", 1.), (.86, "alb", 1.2), (1.02, "alb", .8), (9, "ald", 1.))); m = "alw"; pics = DARK
    elif i == 1: m = "lim"; pics = DARK; P = lambda b, j: {"l": ("lim", 1.05), "r": ("lim", 1.05), "s": ("ald", 1.1), "t": ("ald", 1.1)}
    elif i == 2: m = "fbr"; pics = WHITE; P = lambda b, j: ("fbr", 1.)
    else: m = "fbb"; pics = DARK; P = lambda b, j: {"l": ("fbb", 1.02), "r": ("fbb", 1.02), "s": ("rbd", 1.1), "t": ("rbd", 1.1)}
    P2 = piers(PX((.34, "alw", 1.), (.6, "alr", 1.24), (.9, "alr", 1.), (9, "alr", .72)))
    gl = lambda **q: (lambda w, a, b: glog(w, a, b, 14, q.pop("n", n) if 0 else q.get("n", n), **{e: f for e, f in q.items() if e != "n"}))
    ol = lambda **q: (lambda w, a, b: olog(w, a, b, 14, q.get("n", n), **{e: f for e, f in q.items() if e != "n"}))
    G = {0: {"g": gl(m="gla", band="c_white"), "o": ol(col=("alw", .95), dep=2)}, 1: {"g": gl(m="glb", band="c_silver"), "o": ol(col=("alr", 1.2), dep=3, rail="glass")}, 2: {"g": gl(m="gla", band="c_white", rail=lambda j: ("c_white", .95)), "o": ol(col=("sty", 1.), rail="c_white")}, 3: {"g": gl(m="gla", band="c_dark"), "o": ol(col=("ste", 1.), dep=2), "h": gl(m="gla", band="c_white", n=n - 2), "p": ol(col=("alw", 1.), dep=3, n=n - 2)}}[i]
    w9 = lambda s: [(c, {"w": 9, "g": 46 / 3, "o": 46 / 3, "W": 18}[c]) for c in s]; ac = (.3, .22, .12, .25)[i]
    if i != 3:
        F = w9(("wgWgWgw", "woWgWow", "wgWoWgw")[i]); B = [(c, {"w": 10, "g": 14, "o": 14, "s": 12, "W": 20}[c]) for c in ("wwgwswgww", "WgwswgW", "WgwswgW")[i]]; S = [("w", 40 / 3)] * 3 if i != 1 else [("w", 10), ("x", 4), ("W", 12), ("x", 4), ("w", 10)]
        for s, b in zip("fblr", (F, B, S, S[::-1])): w = Side(k, s, x0, x1, z0, z1); wallup(w, b, 14, n, P, m, pics=pics, seed=ord(s), col=G, ac=ac, sill="c_silver" if i != 2 else "c_white", rev="c_dark" if i != 2 else "c_white")
        if i == 2:  # белые рамки через два этажа
            for s, L in (("f", [(.0, .09), (.2433, .4233), (.5766, .7566), (.91, 1.)]), ("b", [(0, .2), (.8, 1.)]), ("l", [(0, .3333), (.6666, 1)]), ("r", [(0, .3333), (.6666, 1)])):
                w = Side(k, s, x0, x1, z0, z1); L = [(a * w.L, b * w.L) for a, b in L]
                for q, (a, b) in enumerate(L):
                    for j in range(q % 4, n - 1, 5): frame(w, a + .6, b - .6, 14 + j * FH + .9, 14 + (j + 2) * FH + .2, "c_white")
    else:
        for s, xa, xb, nn, b, p, mm in (("f", x0, 61, n, [("w", 9), ("g", 15), ("w", 9), ("w", 9), ("o", 12), ("x", 2)], P, m), ("b", x0, 61, n, [("w", 10), ("s", 12), ("w", 10), ("g", 14), ("w", 10)], P, m), ("l", x0, 61, n, [("w", 40 / 3)] * 3, P, m), ("f", 61, x1, n - 2, [("w", 9), ("p", 13), ("w", 9), ("h", 13)], P2, "alr"), ("b", 61, x1, n - 2, [("w", 11)] * 4, P2, "alr"), ("r", 61, x1, n - 2, [("w", 40 / 3)] * 3, P2, "alr")):
            w = Side(k, s, xa, xb, z0, z1); wallup(w, b, 14, nn, p, mm, pics=pics, seed=ord(s) + nn, col=G, ac=ac)
        w = Side(k, "r", x0, 61, z0, z1); y = 14 + (n - 2) * FH; wallup(w, [("w", 13), ("D", 13), ("w", 13)], y, 2, P, m, pics=pics, col={"D": lambda w, a, b: doorcol(w, a, b, y, 2, P, pics, "c_dark", "c_silver")})
    # первый этаж
    gm, gt = (("grn", 1.), ("trv", 1.), ("grn", 1.15), ("ald", 1.1))[i]
    street(Side(k, "f", x0, x1, z0, z1, 0), [q + (PORT[i],) if q[0] == "e" else q for q in S12[i]], m=gm, mt=gt)
    street(Side(k, "b", x0, x1, z0, z1, 0), [("p", 3), ("g", 11), ("p", 3), ("v", 9), ("v", 9), ("p", 2), ("e", 14, PORT[i]), ("p", 2), ("v", 9), ("v", 9), ("v", 9), ("p", 3)], m=gm, mt=gt)
    for s in "lr": street(Side(k, s, x0, x1, z0, z1, 0), [("p", 3), ("v", 9), ("p", 5), ("v", 9), ("p", 5), ("v", 9), ("p", 3)], m=gm, mt=gt)
    belt(k, x0, x1, z0, z1, 13.5, 14.3, .8, "c_silver" if i != 2 else "c_white")
    # внутри
    sx, sz = (50, 26) if i != 3 else (34, 26); hh = hatch(sx, sz); a, b, c, d = x0 + 2, x1 - 2, z0 + 2, z1 - 2
    for q, y in enumerate(ys):
        B = b if i != 3 or q <= n - 1 else 59; top = q == len(ys) - 1; deck(k, a - top, B + top, c - top, d + top, y, m="roof" if top else "floor" if q < 3 else "cnc", under=None if q == 0 else "c_white", hole=hh if q else None)
        if i == 3 and q == n - 1: deck(k, 61, b + 1, c - 1, d + 1, y + .1, m="roof", under=None)
        if not top and (q < 2 or q % 4 == 0): h = (ys[q + 1] - y) - 1; rooms(k, y, h, a, B, sz, d, [e for e in ((36, 74) if i != 3 else (52, 80)) if e < B - 9] , sx)
    shaft(k, sx, sz, ys, bm=("alw", "stg", "stw", "stg")[i])
    for x, z, s in ((16, 36, 3), (16, 44, 0), (68, 40, 1), (86, 44, 0), (86, 34, 3), (84, 14, 0)): furn(k, x, z, 1, s)
    for x, z, s in ((14, 43, 2), (26, 40, 1), (42, 42, 4), (66, 42, 4), (90, 14, 0)): furn(k, x, z, 14, s)
    # крыша
    pm, pt = (("alw", 1.05), ("alw", 1.), ("stw", 1.), ("fbb", 1.05))[i]
    if i != 3: rim(k, x0, x1, z0, z1, T, 2.6, pm, t=pt); roofkit(k, x0, x1, z0, z1, T, i + 3, 9, [(sx - 3, sx + 12, sz - 8, sz + 19)])
    else: rim(k, x0, 61, z0, z1, T, 2.6, pm, t=pt); y = ys[n - 1]; rim(k, 61, x1, z0, z1, y, 2.6, "alw", sides="fbr"); roofkit(k, x0, 61, z0, z1, T, 5, 5, [(sx - 3, sx + 12, sz - 8, sz + 19)]); roofkit(k, 62, x1, z0, z1, y, 8, 5)
    k.mass = [(x0, 0, z0, x1, T + 2.8, z1)] if i != 3 else [(x0, 0, z0, 61, T + 2.8, z1), (61.35, 0, z0, x1, ys[n - 1] + 2.8, z1)]; k.mass.append((sx - 1.2, T + 3.3, sz - 1.2, sx + 10.2, T + 9.7, sz + 17.2))  # будка начинается выше парапета, иначе вид издалека теряет крышу


# ---------- nov25 ----------
def ribbon(w, a, b, y0, n, sp, win=(2.2, 9.6), pics=DARK, deep=1.1, sd=.35, jm="c_dark", seed=0, near=3, gate=False):
    """вертикальная лента окон в уже налитой стене: стекло утоплено на deep, межэтажные вставки sp(j) -> (материал, яркость) на sd. Выше near этажей вставки заподлицо со стеклом: снизу не видно, а граней вдвое меньше"""
    k = w.k; y1 = y0 + n * FH; lo, hi = win; w.fill(a, b, y0, y1, -2, 0, 0); w.fill(a, b, y0, y1, -2, -1, 7); [jamb(w, u, -deep, 0, y0, y1, jm, g) for u, g in ((a, 1), (b, -1))]; X = lambda u, y, d: w.at(u, y, d)
    n > near and fq(w, a, b, y0 + near * FH, y1, -2.07, "c_glass", 1.2, back=True)
    for j in range(n + 1):
        y = y0 + j * FH; c, d = max(y0, y + hi - FH), min(y1, y + lo)
        if gate and j == 0: w.fill(a, b, y0, y0 + hi, -2, 0, 0); [jamb(w, u, -2.1, -deep, y0, y0 + hi, jm, g) for u, g in ((a, 1), (b, -1))]; lid(w, a, b, -2.1, 0, y0 + hi, jm, -1, .7); leaf(w, a + .2, y0, 5, "glass"); continue
        w.fill(a, b, c, d, -2, -1, 8); q = sd if j <= near else deep; fq(w, a, b, c, d, -q, *sp(j)); q < deep and (lid(w, a, b, -deep, -sd, d, "c_silver", 1), j and lid(w, a, b, -deep, -sd, c, jm, -1, .7))
        if j < n: p = pick(pics, j, int(a * 2), seed); rpic(k, p, [X(a, d, -deep), X(b, d, -deep), X(b, y + hi, -deep), X(a, y + hi, -deep)], w.n); j < near and inpic(w, a, b, d, y + hi, p)
def corner(k, X0, X1, Z0, Z1, sides, y0, n, o, m="gla", band="c_white", bh=.35, top=True, sm="c_silver"):
    """стеклянный угол: коробка X0..X1, Z0..Z1, наружу смотрят две стены sides, выступ над домом o"""
    y1 = y0 + n * FH
    for s in "fblr":
        w = Side(k, s, X0, X1, Z0, Z1, oy=y0)
        if s in sides:
            w.fill(0, w.L, y0, y1, -o - 2, 0, 0)
        else:
            a, b = (0, o) if _MAP[s]["l"] in sides else (w.L - o, w.L); fq(w, a, b, y0, y1 + bh, 0, sm, .95); w.fill(a, b, y0, y1, -1, 0, 8)
    for s in sides:
        w = Side(k, s, X0, X1, Z0, Z1, oy=y0); left = [g for g in sides if g != s][0] == _MAP[s]["l"]; w.fill(0, w.L, y0, y1, -1, 0, 7); pane(w, 0, w.L, y0, n, 0, m, cw=CW[m], seed=ord(s)); fq(w, 0, w.L, y0, y1, -1, "c_glass", 1.3, back=True)
        for j in range(n + (1 if top else 0)): y = y0 + j * FH; bar(w, -.3 if left else 0, w.L + (0 if left else .3), y - .9, y + bh, -o - 2.1, .3, band, "lr")
    for j in range(n + 1): y = y0 + j * FH; k.fill(((X0 + X1) / 2, y - .5, (Z0 + Z1) / 2), np.array(((X1 - X0) / 2, .5, (Z1 - Z0) / 2)), np.eye(3), 3)
def rib(w, u, y0, y1, d=1.4, b=1., m="c_white", t=1.): bar(w, u - b / 2, u + b / 2, y0, y1, 0, d, m, "d", t)
def tall(w, u0, u1, y0, n, N, ww, m, t, sp, seed=0, ribs=None, pics=DARK, win=(2.2, 9.6), jm="c_dark", gate=None):
    """стена башни от u0 до u1: N лент окон шириной ww, между ними простенки m, рёбра ribs = (вылет, ширина, материал, до какой высоты)"""
    y1 = y0 + n * FH; w.oy = y0; P = (u1 - u0) / N; w.fill(u0, u1, y0, y1, -2, 0, MAT[m][2] if m[:2] != "c_" else 3); z = u0 + P * (gate or 0) + P / 2; [fq(w, a, b, c, y1, -2, "c_beige", .9, back=True) for a, b, c in ([(u0, u1, y0)] if gate is None else [(u0, z - ww / 2, y0), (z + ww / 2, u1, y0), (z - ww / 2, z + ww / 2, y0 + win[1])])]; e = u0
    for i in range(N): a = u0 + P * (i + .5) - ww / 2; fq(w, e, a, y0, y1, 0, m, t); e = a + ww; ribbon(w, a, e, y0, n, (lambda j, i=i: sp(i, j)), win, pics, jm=jm, seed=seed, gate=i == gate)
    fq(w, e, u1, y0, y1, 0, m, t)
    for i in range(N + 1 if ribs else 0): rib(w, u0 + P * i, y0 - .5, ribs[3], ribs[0], ribs[1], ribs[2])
def pillar(k, x, z, y0, y1, r=1.6, m="c_white"): k.log((x, y0, z), (x, y1, z), r, m, n=12, ends=None, wob=0, t=1); [k.box((x, y, z), (r * 2.3, .8, r * 2.3), m, vox=False, skip=q, t=.95) for y, q in ((y0 + .4, "d"), (y1 - .4, "u"))]
def lift(k, x, z, w, l, y0, y1, ys): [wal(k, a, b, y0, y1, "c_grey") for a, b in (((x, z), (x + w, z)), ((x, z + l), (x + w, z + l)), ((x, z), (x, z + l)), ((x + w, z), (x + w, z + l)))]; [k.pic("door3", [(x + w / 2 + g, y + h, z - .56) for g, h in ((2.6, 0), (-2.6, 0), (-2.6, 7.6), (2.6, 7.6))], (0, 0, -1.)) for y in ys]
@model(80, 292, 80, 3)
def nov25(k, i):
    x0, x1, z0, z1 = 10, 70, 11, 71; ys = [1] + [15 + FH * j for j in range(25)]; n = 24; T = ys[-1]; C = 11; o = 2.; up = (n, 19, 20)[i]; U = up + 1  # до какого этажа идёт широкая часть
    m, t = (("c_white", .97), ("c_dark", .9), ("lim", 1.05))[i]; sp = (lambda a, j: ("als", .95) if (a + j // 2) % 3 else ("alb", 1.2), lambda a, j: ("trv", .8), lambda a, j: ("ald", 1.1))[i]
    rb = ((1.6, 1., "c_white"), (1.8, .9, "c_brown"), None)[i]; gl, bd = (("gla", "c_white"), ("glb", "c_dark"), ("gla", "c_silver"))[i]; y0 = 15
    CR = lambda a, b, c, d, y, nn, C=C: [corner(k, *((a - o, a + C) if q in "l" else (b - C, b + o)), *((c - o, c + C) if r == "b" else (d - C, d + o)), r + q, y, nn, o, gl, bd) for q in "lr" for r in "fb"]
    top = T + (8 if i == 0 else 3)
    if i < 2:
        yt = y0 + up * FH
        for s in "fblr": w = Side(k, s, x0, x1, z0, z1); tall(w, C, w.L - C, y0, up, 4, 6.4, m, t, sp, ord(s), rb + ((top if i == 0 else yt + 3),))
        CR(x0, x1, z0, z1, y0, up)
        if i == 1:
            X0, X1, Z0, Z1 = 17, 63, 18, 64
            for s in "fblr": w = Side(k, s, X0, X1, Z0, Z1); tall(w, 9, w.L - 9, yt, n - up, 3, 6.4, m, t, sp, ord(s) + 1, rb + (T + 5,), gate=1 if s in "fl" else None)
            CR(X0, X1, Z0, Z1, yt, n - up, 9)
    else:  # две пластины разной высоты
        X0, X1, Z0, Z1 = x0, 42, z0, z1; G = lambda w, a, b, nn, rail="glass": olog(w, a, b, y0, nn, 2, 3, ("c_wood", 1.1), rail=rail)
        for s, a, b, c, d, nn, q in (("f", 10, 42, 11, 71, n, "c11 w8 o10.5 p2.5"), ("b", 10, 42, 11, 71, n, "w10.5 w10.5 c11"), ("l", 10, 42, 11, 71, n, "c11 w12.67 w12.66 w12.67 c11"), ("f", 42, 70, 15, 67, up, "p2.5 o14.5 c11"), ("b", 42, 70, 15, 67, up, "c11 w8.5 w8.5"), ("r", 42, 70, 15, 67, up, "c11 w15 w15 c11")):
            w = Side(k, s, a, b, c, d, oy=y0); u = 0; m_, t_, sp_ = (m, t, sp) if a == 10 else ("c_white", .97, lambda a, j: ("c_silver", .95))
            for e in q.split():
                g = float(e[1:]); e = e[0]
                if e == "w": tall(w, u, u + g, y0, nn, 1, min(8.4, g - 3), m_, t_, sp_, ord(s) + int(u))
                elif e == "o": w.fill(u, u + g, y0, y0 + nn * FH, -2, 0, 3); G(w, u, u + g, nn)
                elif e == "p": w.fill(u, u + g, y0, y0 + nn * FH, -2, 0, 3); fq(w, u, u + g, y0, y0 + nn * FH, 0, m_, t_)
                u += g
        for a, b, c, d, y, nn, qs in ((10, 42, 11, 71, y0, n, "l"), (42, 70, 15, 67, y0, up, "r")):
            for q in qs:
                for r in "fb": corner(k, *((a - o, a + C) if q == "l" else (b - C, b + o)), *((c - o, c + C) if r == "b" else (d - C, d + o)), r + q, y, nn, o, gl, bd)
        yb = y0 + up * FH; w = Side(k, "r", 10, 42, 11, 71); tall(w, 0, w.L, yb, n - up, 5, 6.4, m, t, sp, 5, gate=2)
        for s, u in (("r", 0), ("r", 56)): w = Side(k, s, 10, 42, 11, 71, oy=y0); w.wall(u, u + 4, y0, yb, m, inner=None, t=t)
    # вестибюль: стена утоплена, перед ней колонны
    gm, gt = (("grn", 1.1), ("trv", 1.), ("grn", 1.15))[i]; zf = z1 - 6; pm = ("c_white", "trv", "c_dark")[i]; hs = dict(H=14., m=gm, mt=gt, G=11.6)
    street(Side(k, "f", x0, x1, z0, zf), [("p", 2), ("s", 11, "wdark"), ("p", 1.2), ("s", 8, "wdark"), ("d", 8), ("d", 8), ("s", 8, "wdark"), ("p", 1.2), ("s", 11, "wdark"), ("p", 2)], **hs)
    street(Side(k, "b", x0, x1, z0, zf), [("p", 3), ("g", 11), ("p", 4), ("v", 8), ("p", 3), ("e", 13, "c_silver"), ("p", 3), ("v", 8), ("p", 3)], **hs)
    for s, q in (("l", ("shop3", "sg_cafe")), ("r", ("shop4", "sg_book"))): street(Side(k, s, x0, x1, z0, zf), [("p", 3), ("s", 15) + q, ("d", 7), ("s", 15, q[0]), ("p", 3), ("v", 8), ("p", 3)], **hs)
    k.box((40, .5, z1 - .5), (x1 - x0 + 2, 1, 11), "plaza", skip="d", t=1); [pillar(k, x, z1 - 1.8, 1, 14.1, 1.7, pm) for x in (12.5, 21, 30.5, 49.5, 59, 67.5)]; k.box((40, 14.5, z1 + 1.5), (24, .9, 6), bd, vm=3, t=1); k.box((40, 13.95, z1 + 1), (18, .15, .6), "lampY", vox=False); [k.box((x, 13.95, z1 - 3.4), (1, .15, 1), "lampY", vox=False) for x in (16, 26, 54, 64)]
    belt(k, x0, x1, z0, z1, 14, 15.1, .4, bd)
    # внутри
    sx, sz = (34, 34, 21)[i], 33; hh = hatch(sx, sz); a, b, c, d = x0 + 2, x1 - 2, z0 + 2, z1 - 2
    for q, y in enumerate(ys):
        top_ = q == len(ys) - 1; B = (a, b, c, d) if q < U or i == 0 else (19, 61, 20, 62) if i == 1 else (a, 40, c, d); g = int(top_); f = "roof" if top_ else "floor" if q < 3 else "cnc"; u = "c_white" if q else None; h = hh if q else None
        if q == 0: deck(k, a, b, c, zf - 2, y, f, None)
        elif i == 2 and q <= U: deck(k, a, 42, c, d, y, f, u, h) if 0 else (deck(k, a, 43, c, d, y, f, u, h), deck(k, 43 - (q == U), b + (q == U), 17 - (q == U), 65 + (q == U), y, "roof" if q == U else f, u))
        elif i == 1 and q == U: deck(k, a - 1, b + 1, c - 1, d + 1, y, "roof", u, h)
        else: deck(k, B[0] - g, B[1] + g, B[2] - g, B[3] + g, y, f, u, h)
        if q == 1: rect(k, "c_white", [(x0, y - 1.05, z1), (x1, y - 1.05, z1), (x1, y - 1.05, zf), (x0, y - 1.05, zf)], (0, -1, 0), .9); k.fill((40, y - .5, z1 - 3), np.array((30, .5, 3)), np.eye(3), 3)
        if not top_ and (q < 2 or q % 4 == 0): hq = ys[q + 1] - y - 1; e, r = (B[0], B[1]); wal(k, (e, sz), (sx - 1, sz), y, y + hq, "c_white", door=(8, 13.2) if i != 2 else (1.4, 6.6)); wal(k, (sx + 10, sz), (r, sz), y, y + hq, "c_white", door=(10, 15.2)) if r > sx + 26 else None; q and i != 2 and wal(k, (sx - 6, sz + .5), (sx - 6, (zf - 2) if q == 0 else B[3]), y, y + hq, "c_white", "c_beige")
    shaft(k, sx, sz, ys, booth=8.6, near=5, bm=("alw", "ald", "stw")[i]); i != 2 and lift(k, 47, 33, 7, 8, 1, ys[U] - 1, ys[:3])
    for x, z, s in ((22, 56, 2), (58, 54, 1), (24 if i < 2 else 52, 40, 0), (58, 24, 0)): furn(k, x, z, 1, s)
    furn(k, 40, 59, 1, 3)
    for x, z, s in ((20, 58, 2), (58, 56, 4), (22 if i < 2 else 50, 44, 1), (56, 22, 0)): furn(k, x, z, 15, s)
    # верх
    AV = [(sx - 3, sx + 12, sz - 8, sz + 19)]; H = (8, 2.8, 2.8)[i]
    if i == 0: rim(k, x0, x1, z0, z1, T, H, "rbl"); roofkit(k, x0, x1, z0, z1, T, 4, 10, AV); belt(k, x0, x1, z0, z1, T + 6.4, T + 8.4, 1.7, "c_white", i=.6)
    elif i == 1:
        rim(k, 17, 63, 18, 64, T, H, "ald"); roofkit(k, 17, 63, 18, 64, T, 6, 6, AV); belt(k, 17, 63, 18, 64, T + 3.6, T + 5.2, 1.9, "c_brown", i=.6); y = ys[U]
        for s in "fblr": w = Side(k, s, x0, x1, z0, z1, oy=y); w.fill(0, w.L, y, y + 3, -1, 0, 7); w.box(1, w.L - 1, y, y + 3.3, -.7, -.5, "glass", vox=False, skip="udlr"); bar(w, 0, w.L, y + 3.3, y + 3.6, -.9, -.3, "c_brown", "lr"); fq(w, 0, w.L, y - .02, y + .5, .02, "c_dark")
        roofkit(k, x0, x1, z0, z1, y, 9, 4, [(15, 65, 16, 66)], ant=False)
    else:
        rim(k, 10, 42, 11, 71, T, H, "stw"); roofkit(k, 10, 42, 11, 71, T, 6, 3, AV); y = ys[U]; rim(k, 42, 70, 15, 67, y, H, "stw", sides="fbr"); roofkit(k, 43, 70, 15, 67, y, 9, 3)
    ax = {0: (x0, x1, z0, z1, 0, 0), 1: (17, 63, 18, 64, 0, 0), 2: (10, 42, 11, 71, 0, 0)}[i]; [k.box((x, T + H + .9, z), (.8, .9, .8), "lampR", vox=False) for x in (ax[0] + .8, ax[1] - .8) for z in (ax[2] + .8, ax[3] - .8)]
    yu = ys[U]; k.mass = [[(x0 - 1, 0, z0 - 1, x1 + 1, T + 6.6, z1 + 1)], [(x0 - 1, 0, z0 - 1, x1 + 1, yu + .5, z1 + 1), (16, yu + 1.1, 17, 64, T + H, 65)], [(10, 0, 11, 42, T + H, 71), (42.35, 0, 15, 70, yu + H, 67)]][i]; i and k.mass.append((sx - 1.2, T + H + .5, sz - 1.2, sx + 10.2, T + 9.3, sz + 17.2))


# ---------- ugnov ----------
class Obl(Side):
    """стена под любым углом: от точки p (x, z) до q, если смотреть снаружи слева направо"""
    def __init__(s, k, p, q, oy=0):
        p, q = np.array(p, float), np.array(q, float); s.L = float(np.linalg.norm(q - p)); U = (q - p) / s.L; s.k, s.face, s.oy, s.o, s.U, s.N = k, "f", oy, tuple(p), tuple(U), (-U[1], U[0]); s.n = np.array((s.N[0], 0, s.N[1])); s.u3 = np.array((U[0], 0, U[1])); s.M = np.stack([s.u3, np.array((0, 1., 0)), s.n], 1)
    def box(s, u0, u1, y0, y1, d0, d1, m, skip="", **q): s.k.box(s.at((u0 + u1) / 2, (y0 + y1) / 2, (d0 + d1) / 2), (u1 - u0, y1 - y0, d1 - d0), m, r=s.M, skip=skip, **q)
    def fill(s, u0, u1, y0, y1, d0, d1, vox):
        P = np.array([s.at(u, y, d) for u in (u0, u1) for y in (y0, y1) for d in (d0, d1)]); w = s.k._win(P.min(0), P.max(0))
        if not w: return
        c = s.k.c[w]; x, z = c[..., 0] - s.o[0], c[..., 2] - s.o[1]; u, d = x * s.U[0] + z * s.U[1], x * s.N[0] + z * s.N[1]; s.k.v[w][(u >= u0 - .01) & (u <= u1 + .01) & (d >= d0 - .01) & (d <= d1 + .01) & (c[..., 1] > y0) & (c[..., 1] < y1)] = vox
def half(F, a, g, sg):
    """часть выпуклого многоугольника по одну сторону от линии: ось a, место g"""
    o = []
    for p, q in zip(F, F[1:] + F[:1]):
        d, e = (p[a] - g) * sg, (q[a] - g) * sg
        if d >= 0: o.append(p)
        if d * e < 0: f = d / (d - e); o.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
    return o
def pdeck(k, P, y, m, under="c_white", vox=3):
    """перекрытие по выпуклому многоугольнику P [(x, z)]"""
    c = sum(np.array(p, float) for p in P) / len(P); lo, hi = np.min(P, 0), np.max(P, 0); w = k._win((lo[0], y - 1, lo[1]), (hi[0], y, hi[1])); X = k.c[w]; ok = np.ones(X.shape[:3], bool); H = STRIP[SKIN[m]][2] if m in SKIN else 1; f = H / (hi[1] - lo[1])
    for a, b in zip(P, P[1:] + P[:1]):
        g = lambda x, z: (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]); ok &= g(X[..., 0], X[..., 2]) * np.sign(g(*c)) >= -.3
    k.v[w][ok] = vox; L = [[(float(x), float(z)) for x, z in P]]; f = f if m not in ("floor", "roof") else 1
    for a in (0, 1):
        for g in range(k.grid, 200, k.grid): L = [q for F in L for q in ([F] if min(p[a] for p in F) > g - 1.2 or max(p[a] for p in F) < g + 1.2 else [half(F, a, g, 1), half(F, a, g, -1)])]
    for F in L: k.face(m, [(x, y, z) for x, z in F], np.array((0, 1., 0)), 1., st=[(x, (z - lo[1]) * f) for x, z in F]); under and k.face(under, [(x, y - 1, z) for x, z in F], np.array((0, -1., 0)), .85)
def edge(w, y, h, m, t=1., cap="c_silver", e0=0., e1=0.):
    """парапет вдоль одной стены; e0, e1: насколько продлить отлив за концы"""
    w.oy = y; w.fill(0, w.L, y, y + h, -1, 0, MAT[m][2]); fq(w, 0, w.L, y, y + h, 0, m, t); w.quad(0, w.L, y, y + h + .3, -1.2, "stg", .9, back=True); bar(w, -e0, w.L + e1, y + h, y + h + .3, -1.2, .4, cap, "lr")
def vault(k, xa, xb, z0, z1, y, rise, top, m, t, side="cnc"):
    """арка-проезд сквозь дом: стены, плавный свод от y до y + rise, над ним стена до top на обоих фасадах"""
    f, b = Side(k, "f", xa, xb, z0, z1, oy=top), Side(k, "b", xa, xb, z0, z1, oy=top); L = xb - xa; C = [(L * (1 - math.cos(math.pi * i / 8)) / 2, y + rise * math.sin(math.pi * i / 8)) for i in range(9)]
    for s, x in (("r", xa), ("l", xb)):
        w = Side(k, s, x if s == "l" else 0, x if s == "r" else 200, z0, z1, oy=top); w.fill(0, w.L, 0, top - 1, -2, 0, 3); fq(w, 0, w.L, 0, 3, 0, "grn"); fq(w, 0, w.L, 3, y, 0, side, 1.05); fq(w, 0, w.L, 1, top - 1, -2, "c_beige", .9, back=True); [w.box(u, u + .5, 12, 13.6, 0, .4, "lampY", vox=False, skip="b") for u in (7, w.L - 7.5)]; w.pic(13, 17, .3, 8.3, .12, "door2")
    for (u0, a), (u1, c) in zip(C, C[1:]):
        n = np.array((c - a, -(u1 - u0), 0)); n /= np.linalg.norm(n); k.face("c_silver", [(xa + u0, a, z0), (xa + u1, c, z0), (xa + u1, c, z1), (xa + u0, a, z1)], n, .85); k.fill((xa + (u0 + u1) / 2, (min(a, c) + top) / 2, (z0 + z1) / 2), np.array(((u1 - u0) / 2, (top - min(a, c)) / 2, (z1 - z0) / 2)), np.eye(3), 3) if 0 else f.fill(u0, u1, math.ceil((a + c) / 2), math.ceil((a + c) / 2) + 1, z0 - z1, 0, 3)
        for w, p, q, g, h in ((f, u0, u1, a, c), (b, L - u1, L - u0, c, a)): v = STRIP[SKIN[m]][2] / FH if m in SKIN else 1; k.face(m, [w.at(p, g), w.at(q, h), w.at(q, top), w.at(p, top)], w.n, t, st=[(u * v, (w.oy - e) * v) for u, e in ((p, g), (q, h), (q, top), (p, top))]); w.fill(p, q, math.ceil((a + c) / 2), top, -2, 0, 3)
    for w in (f, b):
        for u, e in ((-1.3, 0), (L, 1.3)): w.box(u, u + 1.3, 0, y, 0, .8, "c_white", vox=False, skip="bd", t=1)
        for (u0, a), (u1, c) in zip(C, C[1:]):
            u0, a, u1, c = [(q if j % 2 else L / 2 + (q - L / 2)) for j, q in enumerate((u0, a, u1, c))]; O = lambda u, e: (L / 2 + (u - L / 2) * 1.16, e + 1.3 * math.sin(math.pi * min(1, max(0, (math.acos(max(-1, min(1, 1 - 2 * u / L))) / math.pi)))))
            (g0, h0), (g1, h1) = O(u0, a), O(u1, c); k.face("c_white", [w.at(u0, a, .8), w.at(u1, c, .8), w.at(g1, h1, .8), w.at(g0, h0, .8)], w.n, 1.); n = w.u3 * -(h1 - h0) + np.array((0, g1 - g0, 0.)); k.face("c_white", [w.at(g0, h0, .8), w.at(g1, h1, .8), w.at(g1, h1, 0), w.at(g0, h0, 0)], n / np.linalg.norm(n), .95)
            n = w.u3 * (c - a) + np.array((0, -(u1 - u0), 0.)); k.face("c_white", [w.at(u0, a, .8), w.at(u1, c, .8), w.at(u1, c, 0), w.at(u0, a, 0)], n / np.linalg.norm(n), .8)

@model(120, 98, 120, 3)
def ugnov(k, i):
    A, B, I = 7, 113, 85; R = (18, 24, 16)[i]; E = B - R; ys = [1] + [13 + FH * j for j in range(8)]; n = 7; T = ys[-1]; y0 = 13
    m, t = (("lim", 1.05), ("stw", 1.02), ("fbd", 1.25))[i]; dk = (("ald", 1.1), ("std", 1.1), ("alw", 1.))[i]; pics = (DARK, DARK, WHITE)[i]; rev, sill = (("c_dark", "c_silver"), ("c_dark", "c_white"), ("c_white", "c_white"))[i]
    if i == 0: P = lambda a, j: dk if j == n - 1 else {"l": (m, t), "r": (m, t), "s": ("trv", .82), "t": ("trv", .82) if j < n - 2 else (m, t)}
    elif i == 1: P = lambda a, j: {"l": dk, "r": dk, "s": (m, t), "t": (m, t)}
    else: P = lambda a, j: dk if j >= n - 2 else (m, t)
    gl = lambda w, a, b: glog(w, a, b, w.y0, w.nf, 2.5, ("gla", "glb", "gla")[i], ("c_white", "c_white", "c_dark")[i]); ol = lambda w, a, b: olog(w, a, b, w.y0, w.nf, 2, 3, (("c_wood", 1.1), ("c_navy", 1.2), ("c_white", 1.))[i], rail=("glass", "c_white", "glass")[i])
    def wl(w, b, y=y0, nn=n, sd=0): w.y0, w.nf = y, nn; wallup(w, [(c, {"w": 9, "W": 15, "g": 13, "o": 13, "x": 3}[c]) for c in b], y, nn, (lambda a, j: P(a, j + (n - nn))), m, pics=pics, seed=sd + i, col={"g": gl, "o": ol}, ac=(.2, .15, .12)[i], sill=sill, rev=rev)
    S = lambda s, *q: Side(k, s, *q)
    wl(S("f", A, 20, I, B), "W", sd=1); wl(S("f", 20, 36, I, B), "W", 24, n - 1, 2); wl(S("f", 36, E, I, B), ("wgwwgw", "wowW", "wgWgw")[i], sd=3)
    wl(S("r", I, B, A, E), ("wgWgWgw", "WoWoW", "wgWgWgw")[i], sd=4); wl(S("b", I, B, A, B), ("WW", "WW", "www")[i], sd=5); wl(S("l", A, B, I, B), ("WW", "WW", "www")[i], sd=6)
    wl(S("b", 36, I, I, B), "Wgw", sd=7); wl(S("b", 20, 36, I, B), "W", 24, n - 1, 8); wl(S("b", A, 20, I, B), "W", sd=9); wl(S("l", I, B, A, I), "WgWgw", sd=10)
    # угол: срез или дуга
    q = 6 if i == 1 else 1; pt = [(E + R * math.sin(math.pi / 2 * j / q), E + R * math.cos(math.pi / 2 * j / q)) for j in range(q + 1)]; C = [Obl(k, a, b) for a, b in zip(pt, pt[1:])]
    for w in C:
        w.oy = y0; w.y0, w.nf = y0, n
        if i == 1:
            w.fill(0, w.L, y0, T, -2, 0, 7); pane(w, 0, w.L, y0, n, 0, "glb", cw=CW["glb"], seed=int(w.o[0])); fq(w, 0, w.L, y0, T, -2, "c_glass", 1.3, back=True); [(bar(w, -.15, w.L + .15, ys[1 + j] - .8, ys[1 + j] + .5, 0, 1.1, "c_white", "lr"), w.fill(0, w.L, ys[1 + j] - 1, ys[1 + j], -2, 0, 3)) for j in range(n + 1)]
        elif i == 0: w.fill(0, w.L, y0, T, -2, 0, MAT[m][2]); e = 1.6; fq(w, 0, e, y0, T, 0, m, t); fq(w, w.L - e, w.L, y0, T, 0, m, t); glog(w, e, w.L - e, y0, n, 2, "gla", "c_white")
        else: w.fill(0, w.L, y0, T, -2, 0, MAT[m][2]); e = 5.5; [cell(w, a, b, y0 + j * FH, (a + 1.2, b - .6, 2., 9.2), pick(pics, j, int(a), 77), P(0, j), sill=sill, rev=rev) for a, b in ((0, e), (w.L - e, w.L)) for j in range(n)]; olog(w, e, w.L - e, y0, n, 2.4, 3, ("c_white", 1.), rail="glass"); [fq(w, a, b, y0, T, -2, "c_beige", .9, back=True) for a, b in ((0, e), (w.L - e, w.L))]
    # первый этаж
    gm, gt = (("grn", 1.15), ("trv", 1.), ("grn", 1.))[i]; H = dict(H=12., m=gm, mt=gt, G=9.9); aw = (None, "c_navy", "c_red")[i]; tp = (("grn", 1.15), ("trv", 1.), ("fbd", 1.25))[i]
    street(S("f", A, 20, I, B), [("p", 2), ("s", 10, "shop2", None, None, None), ("p", 2)], **H); sg = (("shop1", "sg_food", "shop3", "sg_cafe"), ("wdark", "sg_bank", "shop2", "sg_pharm"), ("shop3", "sg_cafe", "shop4", "sg_book"))[i]
    street(S("f", 36, E, I, B), [("p", 2), ("s", 14, sg[0], sg[1], None, aw), ("d", 6.6), ("s", 14, sg[0], None, None, aw), ("p", 2), ("s", 12, "wdark"), ("p", 2)], **H)
    street(S("r", I, B, A, E), [("p", 2), ("s", 12, "wdark"), ("p", 2), ("s", 15, sg[2], sg[3], None, aw), ("d", 6.6), ("s", 15, sg[2], None, None, aw), ("p", 2), ("s", 12, "shop2"), ("d", 6.6), ("p", 2)], **H)
    street(S("b", I, B, A, B), [("p", 3), ("v", 8), ("p", 3), ("d", 7), ("p", 3)], **H); street(S("l", A, B, I, B), [("p", 3), ("v", 8), ("p", 3), ("v", 8), ("p", 3)], **H)
    street(S("b", 36, I, I, B), [("p", 3), ("v", 8), ("p", 3), ("e", 13, "c_white"), ("p", 3), ("v", 8), ("p", 3)], **H); street(S("b", A, 20, I, B), [("p", 2), ("d", 7), ("p", 2)], **H)
    street(S("l", I, B, A, I), [("p", 3), ("v", 8), ("p", 3), ("g", 11), ("p", 3), ("e", 13, "c_white"), ("p", 3), ("v", 8), ("p", 3), ("v", 8), ("p", 3)], **H)
    for j, w in enumerate(C):
        if i == 1: street(w, [("d", w.L)] if j == 2 else [("p", .5, "c_white"), ("s", w.L - 1, "wdark"), ("p", .5, "c_white")], **H)
        else: street(w, [("p", 1.5), ("s", (w.L - 11.6) / 2, "wdark"), ("d", 7.6), ("s", (w.L - 11.6) / 2, "wdark"), ("p", 1.5)], **H)
    vault(k, 20, 36, I, B, 18, 3, 24, *tp)
    # пояса, карниз, парапет
    out = [S("f", A, 20, I, B), S("f", 36, E, I, B)] + C + [S("r", I, B, A, E), S("b", I, B, A, B), S("l", I, B, A, I), S("b", 36, I, I, B), S("b", A, 20, I, B), S("l", A, B, I, B)]
    [bar(w, -.12, w.L + .12, 12.5, 13.3, 0, .9, "c_white" if i else "c_silver", "lr") for w in out]; top = [S("f", A, E, I, B)] + C + [S("r", I, B, A, E), S("b", I, B, A, B), S("l", I, B, A, I), S("b", A, I, I, B), S("l", A, B, I, B)]
    for w in top: w.oy = T; edge(w, T, 2.6 if i != 0 or w not in C else 6, dk[0] if i != 1 else m, dk[1] if i != 1 else t, "c_white", .4, .4); i != 1 and bar(w, 0, w.L, T - .9, T, 0, 1.1, "c_white", "lr")
    if i == 2: [bar(w, 0, w.L, ys[-3] - .5, ys[-3] + .4, 0, .8, "c_white", "lr") for w in top]
    # внутри: две лестницы, перекрытия
    s1, s2 = (50, 92), (98, 36); h1, h2 = hatch(*s1), hatch(*s2); a, b, c = A + 2, B - 2, I + 2; cp = lambda d: [(E, c), (b, c), (b + d, E)] + [(E + (R - 2 + d) * math.sin(math.pi / 2 * j / q), E + (R - 2 + d) * math.cos(math.pi / 2 * j / q)) for j in range(q - 1, 0, -1)] + [(E, b + d)]
    if i != 1: cp = lambda d: [(E, c), (b + d, c), (b + d, E - .8 + d * .4), (E - .8 + d * .4, b + d), (E - .8, c)]
    for q_, y in enumerate(ys):
        last = q_ == len(ys) - 1; f, u = "roof" if last else "floor" if q_ < 2 else "cnc", "c_white" if q_ else None; g = int(last); W = [(a - g, E if i == 1 else E - .8)] if q_ > 1 else [(a, 18), (38, E if i == 1 else E - .8)]
        for p, r in W: deck(k, p, r, c - g, b + g, y, f, u, h1 if q_ and p < 50 < r else None)
        deck(k, c - g, b + g, a - g, c, y, f, u, h2 if q_ else None) if not last else deck(k, c - g, b + g, a - g, c - g, y, f, u, h2); pdeck(k, cp(g), y, f, u)
        if last: continue
        h = ys[q_ + 1] - y - 1
        if q_ < 2: wal(k, (38 if q_ < 2 else a, 92), (49, 92), y, y + h, "c_white", door=(2, 7.2)); wal(k, (60, 92), (c + 4, 92), y, y + h, "c_white", door=(14, 19.2)); wal(k, (72, 92.5), (72, b), y, y + h, "c_white", "c_beige"); wal(k, (c, 36), (97, 36), y, y + h, "c_white", door=(3, 8.2)); wal(k, (c, 64), (b, 64), y, y + h, "c_white", door=(16, 21.2)); wal(k, (97, 53), (97, 64), y, y + h, "c_beige")
    for (x, z), bm in ((s1, "stg"), (s2, "stg")): shaft(k, x, z, ys, booth=7.3, bm=bm, near=4)
    for x, z, s in ((44, 106, 3), (66, 106, 0), (80, 104, 1), (104, 60, 3), (90, 24, 1)): furn(k, x, z, 1, s)
    for x, z, s in ((44, 100, 2), (90, 72, 4), (104, 20, 2)): furn(k, x, z, 13, s)
    roofkit(k, A, E, I, B, T, 3 + i, 4 - i % 2, [(s1[0] - 3, s1[0] + 12, 84, 112)], hmax=7); roofkit(k, I, B, A, E, T, 13 + i, 4 - i % 2, [(s2[0] - 3, s2[0] + 12, 27, 56)], hmax=7)
    M = T + 2.8; e = B - R * (.29 if i == 1 else .5); k.mass = [(A, 0, I, 20, M, B), (20.35, 20, I, 35.65, M, B), (36, 0, I, E, M, B), (I, 0, A, B, M, E)] + ([(E + .5, 0, E + .5, e, M + (3.4 if i == 0 else 0), e)] if i != 1 else [(E + .5, 0, E + .5, E + 12, M, E + 20.8), (E + 12.5, 0, E + .5, E + 20.8, M, E + 12)])


# ---------- shkola ----------
def doorcol(w, a, b, y0, n, P, pics, rev, sill, cap="c_dark", sb="c_silver"):
    """пролёт с дверью внизу (козырёк, створка, ступень) и лестничными окнами выше"""
    e = (a + b) / 2; g = 2.8; m, t = P(0, 0) if not isinstance(P(0, 0), dict) else P(0, 0)["l"]; fq(w, a, e - g, y0, y0 + FH, 0, m, t); fq(w, e + g, b, y0, y0 + FH, 0, m, t); fq(w, e - g, e + g, y0 + 8.3, y0 + FH, 0, m, t); door(w, e - g, e + g, y0, 8.3, rev="c_silver"); leaf(w, e - g + .15, y0, 5, "door2")
    w.box(e - g - 1.4, e + g + 1.4, y0 + 9, y0 + 9.6, 0, 4, cap, vm=3, skip="b", t=1); w.box(e - g - 1, e + g + 1, 0 if y0 < 3 else y0, y0 - .05 if y0 < 3 else y0 + .3, 0, 4.4, "slabs", skip="bd", vox=y0 < 3); w.box(e - .8, e + .8, y0 + 8.85, y0 + 9, 1.4, 2, "lampY", vox=False, skip="u"); w.pic(e + g + .7, e + g + 2.2, y0 + 4, y0 + 5.5, .12, "meter")
    for j in range(1, n): cell(w, a, b, y0 + j * FH, (e - 3, e + 3, 1.5, 9.5), "wstair", P(0, j), rev=rev, sill=sill)
    fq(w, a, e - g, y0, y0 + n * FH, -2, "c_beige", .9, back=True); fq(w, e + g, b, y0, y0 + n * FH, -2, "c_beige", .9, back=True); fq(w, e - g, e + g, y0 + 8.3, y0 + n * FH, -2, "c_beige", .9, back=True)
def big(w, a, b, y0, y1, n, m="glc", rev="c_dark", d=.9):
    """высокое окно из n рядов стекла в налитой стене"""
    w.fill(a, b, y0, y1, -2, 0, 0); w.fill(a, b, y0, y1, -2, -1, 7); pane(w, a, b, y0, n, -d, m, (y1 - y0) / n, cw=CW[m]); pane(w, a, b, y0, n, -2.06, m, (y1 - y0) / n, True, .8, CW[m]); jamb(w, a, -d, 0, y0, y1, rev, 1); jamb(w, b, -d, 0, y0, y1, rev, -1); lid(w, a, b, -d, 0, y1, rev, -1, .8); bar(w, a - .2, b + .2, y0 - .35, y0, -d, .5, "c_silver", "lr")
@model(176, 50, 66, 2)
def shkola(k, i):
    X = (5, 48)[i]; G0, G1 = ((128, 171), (5, 48))[i]; x1 = X + 123; c0, c1 = X + 45, X + 78; z0, z1, zc = 10, 51, 54.5; n = 4; ys = [1 + FH * j for j in range(5)]; T = 45; HG = 27; bc = _B(k)
    if i == 0:
        m, t, pics, rev, sill = "alw", 1.03, DARK, "c_dark", "c_silver"; acc = (("sty", 1.05), ("alb", 1.24), ("ste", 1.05), ("alw", 1.03), ("als", 1.), ("alw", 1.03))
        def P(a, j): q = lambda u, v: ("ald", 1.15) if j == 0 else acc[int(rnd(u, v, 5) * 6)]; return {"l": q(a, j), "r": q(a + 1, j), "s": ("ald", 1.15) if j == 0 else (m, t), "t": ("ald", 1.15) if j == 0 else (m, t)}
    else:
        m, t, pics, rev, sill = "fbr", 1.1, WHITE, "c_white", "c_white"
        P = lambda a, j: ("lim", 1.) if j == 0 else (m, t)
    S = lambda s, a=X, b=x1, c=z0, d=z1: Side(k, s, a, b, c, d); win = (5.2, 2.6, 9.6); D = lambda w, a, b: doorcol(w, a, b, 1, n, P, pics, rev, sill)
    def wl(w, b, sd): w.fill(0, w.L, 0, 1, -2, 0, 3); wallup(w, [(c, {"W": 11, "D": 11, "w": 8}[c]) for c in b], 1, n, P, m, win=win, pics=pics, seed=sd, col={"D": D}, sill=sill, rev=rev)
    FW = (S("f", X, c0), S("f", c1, x1)); [wl(w, "WWWW", 3 + j) for j, w in enumerate(FW)]; wl(S("b"), "WWDWWWWWDWW", 7); end = S("l" if i == 0 else "r"); wl(end, "WDW", 9)
    inn = S("r" if i == 0 else "l"); inn.oy = 1; a, b = ((z1 - 34, z1 - 27) if i == 0 else (27 - z0, 34 - z0)); inn.fill(0, inn.L, 0, T, -2, 0, MAT[m][2])  # стена к спортзалу, в ней проход
    for d_, mm, bk, lo in ((-2, "c_beige", True, 0), (0, "c_white", False, 0)): [fq(inn, p, q, e, f, d_, mm, .95, back=bk) for p, q, e, f in ((0, a, 1, HG), (b, inn.L, 1, HG), (a, b, 9.3, HG))]
    fq(inn, 0, inn.L, HG, T, -2, "c_beige", .9, back=True); door(inn, a, b, 1, 8.3)
    for u in range(3): cell(inn, inn.L * u / 3, inn.L * (u + 1) / 3, 34, (inn.L * u / 3 + 2.6, inn.L * (u + 1) / 3 - 2.6, 2.6, 9.6), pick(pics, u, 4), P(u, 3), rev=rev, sill=sill)
    fq(inn, 0, inn.L, HG, 34, 0, m, t)
    # середина: вестибюль выступает, над крыльцом остекление
    w = S("f", c0, c1, z0, zc); w.oy = 1; L = w.L; w.fill(0, L, 0, T, -2, 0, MAT[m][2])
    for q, (u, e) in zip("lr", ((0, -1), (L, 1))): jamb(w, u, z1 - zc, 0, 0, T, m, e, t); w.fill(*((0, 2) if q == "l" else (L - 2, L)), 0, T, z1 - zc - 2, 0, MAT[m][2]); jamb(w, u - e * 2, z1 - zc - 2, -2, 1, T, "c_beige", -e, .9)
    e = 3.2; mb, tb = ("ald", 1.15) if i == 0 else ("lim", 1.); fq(w, 0, e, 0, 12, 0, mb, tb); fq(w, L - e, L, 0, 12, 0, mb, tb); fq(w, 0, e, 12, T, 0, m, t); fq(w, L - e, L, 12, T, 0, m, t); [fq(w, a, b, 1, T, -2, "c_beige", .9, back=True) for a, b in ((0, e), (L - e, L))]; U = (L - 2 * e) / 5
    for j in range(5):
        a, b = e + U * j, e + U * (j + 1); r = .35
        if j in (1, 3): fq(w, a, b, 0, 1, 0, "grn", .9); door(w, a + .2, b - .2, 1, 8.3, rev="c_silver"); leaf(w, a + .3, 1, 2.4, "glass"); leaf(w, b - .3, 1, 2.4, "glass"); [fq(w, p, q, 1, 9.3, 0, "c_dark") for p, q in ((a, a + .2), (b - .2, b))]; fq(w, a, b, 9.3, 12, 0, "c_dark"); fq(w, a, b, 9.3, 12, -2, "c_beige", .9, back=True)
        else: fq(w, a, b, 0, 1.6, 0, "grn", .9); hole(w, a + r, b - r, 1.6, 9.3, "wdark", rev="c_dark"); [fq(w, p, q, 1.6, 9.3, 0, "c_dark") for p, q in ((a, a + r), (b - r, b))]; fq(w, a, b, 9.3, 12, 0, "c_dark"); fq(w, a, b, 1, 12, -2, "c_beige", .9, back=True); inpic(w, a + r, b - r, 1.6, 9.3, "wdark", 2.05)
    if i == 0: big(w, e, L - e, 13.5, 43, 3, "gla", d=.7); fq(w, e, L - e, 12, 13.5, 0, m, t); fq(w, e, L - e, 43, T, 0, m, t); [w.box(e + U * j - .35, e + U * j + .35, 13.5, 43, -.7, 1.2, ("c_yellow", "c_blue", "c_green", "c_orange")[j % 4], vox=False, skip="bud", t=1) for j in range(1, 5)]
    else:
        [big(w, e + U * j + .9, e + U * (j + 1) - .9, 14.5, 41, 3, "gla", rev="c_white") for j in range(5)]; [fq(w, e + U * j - (.9 if j else 0), e + U * j + (.9 if j < 5 else 0), 12, T, 0, "c_white", .97) for j in range(6)]
        for j in range(5): fq(w, e + U * j + .9, e + U * (j + 1) - .9, 12, 14.5, 0, "c_white", .97); fq(w, e + U * j + .9, e + U * (j + 1) - .9, 41, T, 0, "c_white", .97)
        [w.box(e + U * j - .8, e + U * j + .8, 12, 43.4, 0, .8, "c_white", vox=False, skip="bd", t=1) for j in range(6)]
    [fq(w, e, L - e, 1 + FH * j - 1, 1 + FH * j + .2, -1.9, "c_white") for j in (2, 3)]
    # крыльцо: площадка, колонны, козырёк, пандус, перила
    ax = (c0 + c1) / 2; k.box((ax, .5, zc + 4.3), (L + 2, 1, 8.6), "slabs", skip="d", t=1); k.box((ax, .25, zc + 9.2), (L + 4, .5, 2), "slabs", skip="d", vox=False, t=.95); cy = 12.6; pc = ("c_white", "lim")[i]
    [pillar(k, c0 + 2 + (L - 4) * j / 5, zc + 6.4, 1, cy, 1.15, "c_white") for j in range(6)]; k.box((ax, cy + .8, zc + 4.2), (L + 1.6, 1.6, 8.4), pc, vm=3, t=1); k.box((ax, cy + 1.75, zc + 4.2), (L + 2.2, .35, 9), "c_dark" if i == 0 else "c_white", vox=False, t=1); [k.box((ax + g, cy - .08, zc + 3.4), (3, .16, .7), "lampY", vox=False, skip="u") for g in (-9, 0, 9)]
    for g in (-1, 1):
        x = ax + g * (L / 2 + .6); [k.box((x, 2.6, zc + a), (.2, 3.2, .2), "c_steel", vox=False, skip="d") for a in (.6, 4.4, 8.2)]; [k.box((x, y, zc + 4.4), (.2, .2, 7.8), "c_steel", vox=False) for y in (4.2, 2.8)]
        x = ax + g * (L / 2 + 7); k.box((x, .9, z1 + 5), (8, 1.8, 3.4), "cnc", skip="d", t=1); k.box((x, 2.7, z1 + 5), (7.2, 1.8, 2.6), "lawn", vox=False, skip="d", t=.95)
    # спортзал: высокие окна, цветной верх
    gz = 57; gm, gt = (("ald", 1.15), ("lim", 1.))[i]; gt2 = (("alb", 1.2), (m, t))[i]; W3 = [Side(k, q, G0, G1, z0, gz, oy=1) for q in ("f", "b", "r" if i == 0 else "l")]
    for w in W3 + [Side(k, "l" if i == 0 else "r", G0, G1, z1, gz, oy=1)]:
        L_ = w.L; w.fill(0, L_, 0, HG, -2, 0, MAT[gt2[0]][2]); short = L_ < 10
        if short: fq(w, 0, L_, 0, 8, 0, gm, gt); fq(w, 0, L_, 8, HG, 0, *gt2); fq(w, 0, L_, 1, HG, -2, "c_beige", .9, back=True); continue
        N = 5; p = L_ / N; dr = 0 if w is W3[1] else None
        for j in range(N):
            a, b = p * j, p * (j + 1); a1, b1 = a + 1.3, b - 1.3
            if j == dr: g = (a + b) / 2; fq(w, a, g - 3, 0, 8, 0, gm, gt); fq(w, g + 3, b, 0, 8, 0, gm, gt); fq(w, a, b, 9.3, 10, 0, gm, gt); fq(w, a, g - 3, 8, 9.3, 0, gm, gt); fq(w, g + 3, b, 8, 9.3, 0, gm, gt); door(w, g - 3, g + 3, 1, 8.3); leaf(w, g - 2.9, 1, 5, "door2"); w.box(g - 4, g + 4, 0, .95, 0, 4, "slabs", skip="bd"); w.box(g - 4, g + 4, 9.8, 10.4, 0, 3.6, "c_dark", vm=3, skip="b"); [fq(w, u, v, 1, 9.3, -2, "c_wood", 1.1, back=True) for u, v in ((a, g - 3), (g + 3, b))]
            else: fq(w, a, b, 0, 10, 0, gm, gt); fq(w, a, b, 1, 10, -2, "c_wood", 1.1, back=True)
            big(w, a1, b1, 10, 22.6, 2, rev=rev); fq(w, a, a1, 10, HG, 0, *gt2); fq(w, b1, b, 10, HG, 0, *gt2); fq(w, a1, b1, 22.6, HG, 0, *gt2); [fq(w, u, v, 10, HG, -2, "c_beige", .9, back=True) for u, v in ((a, a1), (b1, b))]; fq(w, a1, b1, 22.6, HG, -2, "c_beige", .9, back=True)
        for j in range(N + 1): w.box(max(0, p * j - .5), min(L_, p * j + .5), 0, HG, 0, .9, "c_white" if i else "c_dark", vox=False, skip="bud", t=1)
    ga, gb = (G0, G1 - 2) if i == 0 else (G0 + 2, G1); deck(k, ga, gb, z0 + 2, gz - 2, 1, "sport", None); q0, q1 = G0 + (0 if i == 0 else 1), G1 - (1 if i == 0 else 0); deck(k, q0, q1, z0 + 1, gz - 1, HG, "roof", "c_white"); [k.box(((ga + gb) / 2, HG - 2, z), (gb - ga, 2, 1), "c_steel", skip="ulr", t=1) for z in (18, 26, 34, 42, 50)]
    gx = (G0 + G1) / 2; [(k.box((gx, 14, z), (6, 4, .3), "c_white", vox=False), k.box((gx, 12.3, z + g * 1.2), (2, .2, 2), "c_orange", vox=False), k.box((gx, 15, z - g * 1), (.5, .5, 2), "c_steel", vox=False)) for z, g in ((14, 1), (gz - 4, -1))]; [k.box((ga + 3 if i else gb - 3, 1.9, z), (1.6, .3, 9), "c_wood", vox=False) for z in (22, 34, 46)]; [ground(k, a, b, c, d, 1.04, "c_white") for a, b, c, d in ((ga + 5, gb - 5, 16, 16.3), (ga + 5, gb - 5, 50.7, 51), (ga + 5, ga + 5.3, 16, 51), (gb - 5.3, gb - 5, 16, 51), (ga + 5, gb - 5, 33.3, 33.6))]
    for w in W3 + [Side(k, "l" if i == 0 else "r", G0, G1, z1, gz, oy=1)]: edge(w, HG, 1.8, gt2[0], gt2[1], "c_white" if i else "c_silver", .4, .4)
    roofkit(k, G0, G1, z0, gz, HG, 5 + i, 4, ant=False)
    # пояса, карниз, парапет
    M = S("f", c0, c1, z0, zc); R_ = list(FW) + [S("b"), end, M, inn]
    for w in R_: w.oy = T; edge(w, T, 2.2 if w is not M else 3.2, m if i == 0 else "c_white", t if i == 0 else .97, "c_silver" if i == 0 else "c_white", .4, .4); w is not inn and bar(w, 0, w.L, 11.6, 12.4, 0, .7, "c_white" if i else "c_silver", "lr") if w is not M else None; i and bar(w, -.6, w.L + .6, 43.6, T + .1, 0, 1.2, "c_white")
    for q in "lr": u = Side(k, q, c0, c1, z1, zc, oy=T); edge(u, T, 3.2, m if i == 0 else "c_white", 1., "c_white")
    for w in (FW[0], FW[1], S("b"), end): w.oy = 1; bar(w, 0, w.L, 0, 1.9, 0, .45, "grn", "lrd")
    for w, U_ in ((FW[0], (.6, 44.4)), (FW[1], (.6, 44.4)), (S("b"), (.6, 33, 78, 122.4))): [(w.box(u - .3, u + .3, 1.5, T - .5, .1, .7, "c_white" if i else "c_silver", vox=False, skip="bud", t=1), w.box(u - .5, u + .5, T - 1.6, T - .4, .05, .9, "c_white" if i else "c_silver", vox=False, skip="b", t=1)) for u in U_]
    yc, zf = 45.6, zc + (1.4 if i else .6); k.log((ax, yc, zc), (ax, yc, zf - .1), 2.5, "c_dark", n=12, ends=None, wob=0, vox=False); k.log((ax, yc, zf - .12), (ax, yc, zf - .1), 2.5, "c_dark", n=12, ends="c_dark", wob=0, vox=False); k.log((ax, yc, zf - .1), (ax, yc, zf), 2.2, "c_white", n=12, ends="c_white", wob=0, vox=False); k.box((ax, yc + .7, zf + .05), (.22, 1.5, .08), "c_black", vox=False); k.box((ax + .5, yc, zf + .05), (1.2, .22, .08), "c_black", vox=False)
    # внутри
    S1, S2 = (X + 34, 33), (X + 93, 33); H1, H2 = hatch(*S1), hatch(*S2); a, b, c, d = X + 2, x1 - 2, z0 + 2, z1 - 2
    for q, y in enumerate(ys):
        top = q == 4; f, u, g = "roof" if top else "floor" if q < 1 else "cnc", "c_white" if q else None, int(top); mid = X + 70
        for p, r, h in ((a - g, mid, H1), (mid, b + g, H2)): deck(k, p, r, c - g, d + g, y, f, u, h if q else None)
        q != 1 and deck(k, c0 + 2 - g, c1 - 2 + g, d + g, zc - 2 + g, y, f, u)
        if top: continue
        for zz in (26, 33) if q < 2 else (33,):
            for p, r in (((a, X + 22), (X + 22, X + 33), (X + 44, X + 45 + 33), (X + 79, X + 92), (X + 103, b)) if zz == 33 else ((a, X + 30), (X + 30, X + 62), (X + 62, X + 92), (X + 92, b))):
                if zz == 33 and c0 - 1 <= p < c1 and q == 0: continue
                wal(k, (p, zz), (r, zz), y, y + 10, "c_beige", "c_white", door=((r - p) / 2 - 2.6, (r - p) / 2 + 2.6)) if r - p > 9 else wal(k, (p, zz), (r, zz), y, y + 10, "c_beige", "c_white")
        if q < 2: [wal(k, (x, c), (x, 25.5), y, y + 10, "c_white", "c_beige") for x in (X + 30, X + 62, X + 92)]; [wal(k, (x, 33.5), (x, d), y, y + 10, "c_white", "c_beige") for x in (X + 22, c0 + 1, c1 - 1)]
    [shaft(k, x, z, ys, booth=5.1, bm="stg") for x, z in (S1, S2)]
    for q, (x, z) in ((0, (X + 14, 18)),):  # классы: доска и парты
        y = ys[q]; bc(x - 11, y + 3, z, .3, 4.5, 9, "c_green"); [(bc(x - 4 + 5 * u, y, z + v, .4, 2.4, 2.6, "c_steel"), bc(x - 4 + 5 * u, y + 2.4, z + v, 2, .25, 4, "c_wood"), bc(x - 1.6 + 5 * u, y, z + v, 1.5, 1.5, 1.6, "c_blue")) for u in range(2) for v in (-3, 3)]
    furn(k, ax, zc - 9, 1, 3); [furn(k, ax + g * 11, zc - 14, 1, 2) for g in (-1, 1)]
    # крыша, флагшток
    roofkit(k, X, x1, z0, z1, T, 3 + i, 5 - i, [(S1[0] - 3, S1[0] + 12, 24, 52), (S2[0] - 3, S2[0] + 12, 24, 52)], hmax=5)
    fx = ax + (34 if i == 0 else -34); k.box((fx, .6, 62), (3.4, 1.2, 3.4), "grn", t=1, skip="d"); k.log((fx, 1.2, 62), (fx, 40, 62), .32, "c_white", n=8, r2=.2, wob=0, ends=None, t=1); k.blob((fx, 40.3, 62), (.9, .9, .9), "c_yellow", sub=1, rough=0, vox=False); k.box((fx + .45, 4.5, 62), (.3, .8, .3), "c_steel", vox=False)
    k.mass = [(X, 0, z0, c0, T + 2.4, z1), (c0, 0, z0, c1, T + 2.4, z1), (c1, 0, z0, x1, T + 2.4, z1), (c0, 0, z1 - 1, c1, T + 3.4, zc), (c0 - .8, cy, zc, c1 + .8, cy + 1.9, zc + 8.4), (G0 + (.35 if i == 0 else 0), 0, z0, G1 - (0 if i == 0 else .35), HG + 2, gz)]
def _B(k): return lambda x, y, z, a, b, c, m: k.box((x, y + b / 2, z), (a, b, c), m, vox=False, skip="d", t=1)
