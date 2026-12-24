"""Деловая застройка: ofis (4 вида), bc (3 вида), otel (2 вида)"""
import ckit
from ckit import *
UP = np.array((0, 1., 0)); DN = -UP


# ---------- общие приёмы ----------
def lean(k):
    """режет многоугольники по сетке кусков до деления на треугольники: граней выходит почти вдвое меньше"""
    put, face, g = k.put, k.face, k.grid
    def cut(Q):
        L = [Q]
        for a in range(3):
            for c in range(g, (k.W, k.H, k.D)[a], g):
                M = []
                for F in L:
                    d = [q[0][a] - c for q in F]
                    if min(d) > -1.2 or max(d) < 1.2: M.append(F)
                    else: M += [ckit._clip(F, lambda q: q[0][a], c, e) for e in (-1, 1)]
                L = M
        return L
    def put_(m, P, N, t, ST):
        h = STRIP[SKIN[m]][2]; lo = min(q[1] for q in ST); hi = max(q[1] for q in ST)
        if hi - lo <= (h if SKIN[m] == "stucco" else 2.6) and math.floor(lo / h + 1e-4) != math.ceil(hi / h - 1e-4) - 1: e = min(.4, (h - hi + lo) / 2); ST = [(q[0], q[1] - lo + e) for q in ST]  # узкую полоску не рвём на стыке рисунка
        for F in cut([(np.array(p, float), np.array(n, float), float(a), float(b)) for p, n, (a, b) in zip(P, N, ST)]): put(m, [q[0] for q in F], [q[1] for q in F], t, [(q[2], q[3]) for q in F])
    def face_(m, P, N, t, uv=None, st=None):
        if m in SKIN: return face(m, P, N, t, uv, st)
        for F in cut([(np.array(p, float), np.array(n, float), float(a), float(b)) for p, n, (a, b) in zip(P, N if isinstance(N, list) else [N] * len(P), uv or [(0., 0.)] * len(P))]): face(m, [q[0] for q in F], [q[1] for q in F], t, uv=[(q[2], q[3]) for q in F])
    log = k.log; k.put, k.face, k.log = put_, face_, lambda a, b, r, m="c_steel", **q: log(a, b, r, m, **{"ends": m, "wob": 0, **q})
class Seg(Side):
    """Стена под любым углом: от точки a (x, z) до точки b, если смотреть снаружи слева направо. Всё остальное как у Side"""
    def __init__(s, k, a, b, oy=1):
        d = np.array(b, float) - np.array(a, float); s.L = float(np.hypot(*d)); d = d / s.L; s.k, s.oy, s.o, s.U, s.N = k, oy, a, (d[0], d[1]), (-d[1], d[0]); s.straight = min(abs(d)) < 1e-6
        s.n = np.array((s.N[0], 0, s.N[1]), float); s.u3 = np.array((s.U[0], 0, s.U[1]), float); s.M = np.stack([s.u3, UP, s.n], 1)
    def _c(s, u0, u1, y0, y1, d0, d1): return s.at((u0 + u1) / 2, (y0 + y1) / 2, (d0 + d1) / 2), np.array((abs(u1 - u0), abs(y1 - y0), abs(d1 - d0)))
    def box(s, u0, u1, y0, y1, d0, d1, m, skip="", vox=True, **q):
        c, z = s._c(u0, u1, y0, y1, d0, d1); vox and s.fill(u0, u1, y0, y1, d0, d1, MAT[m][2]); s.k.box(c, z, m, r=s.M, skip=skip, vox=False, **q)
    def fill(s, u0, u1, y0, y1, d0, d1, vox):
        if s.straight: return Side.fill(s, u0, u1, y0, y1, d0, d1, vox)
        c, z = s._c(u0, u1, y0, y1, d0, d1); s.k.fill(c, z / 2 + (.3, 0, 0), s.M, vox)
def path(k, P, oy=1): return [Seg(k, a, b, oy) for a, b in zip(P, P[1:])]
def arc(cx, cz, r, a0, a1, n): return [(cx + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]  # угол 0 смотрит на улицу, 90 вправо
def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0), (x0, z1)]

def flat(k, m, a, b, c, d, y, up=1, t=1.):
    if b - a > .02 and d - c > .02: k.face(m, [(a, y, d), (b, y, d), (b, y, c), (a, y, c)], UP * up, t)
def slab(k, x0, x1, z0, z1, y, m="floor", under="c_white", holes=(), th=1, vox=3):
    """перекрытие с любым числом проёмов (x0, x1, z0, z1)"""
    H = [(max(a, x0), min(b, x1), max(c, z0), min(d, z1)) for a, b, c, d in holes]; H = [h for h in H if h[1] > h[0] and h[3] > h[2]]; Z = sorted({z0, z1, *[q for h in H for q in h[2:]]})
    for c, d in zip(Z, Z[1:]):
        e = x0
        for a, b in sorted((h[0], h[1]) for h in H if h[2] < d - .01 and h[3] > c + .01) + [(x1, x1)]:
            if a - e > .05: plate(k, e, a, c, d, y, m, under, th, vox=vox)
            e = max(e, b)
def pie(k, cx, cz, r, P, y, m="floor", under="c_white", th=1):
    """четверть круглого перекрытия: точки дуги P вокруг угла (cx, cz)"""
    Q = [(cx, y, cz)] + [(x, y, z) for x, z in P]; k.face(m, Q, UP, 1.); under and k.face(under, [(x, y - th, z) for x, _, z in Q], DN, .85); w = k._win((min(q[0] for q in Q), y - th, min(q[2] for q in Q)), (max(q[0] for q in Q), y, max(q[2] for q in Q)))
    c = k.c[w]; k.v[w][(c[..., 0] - cx) ** 2 + (c[..., 2] - cz) ** 2 <= r * r] = 3

def band(s, u0, u1, y0, y1, d0, d1, m, ends="", t=1., top=True, bot=True, vox=True, ou=0.):
    """выступающий пояс: рисунок начинается от его верха, поэтому швы плит всегда на месте"""
    oy, s.oy = s.oy, y1; s.quad(u0, u1, y0, y1, d1, m, t, ou=ou); s.oy = oy
    for y, n, on in ((y1, UP, top), (y0, DN, bot)): on and s.k.face(m, [s.at(u0, y, d1), s.at(u1, y, d1), s.at(u1, y, d0), s.at(u0, y, d0)], n, t)
    for u, n, q in ((u0, -s.u3, "l"), (u1, s.u3, "r")):
        if q in ends: s.k.face(m, [s.at(u, y0, d0), s.at(u, y0, d1), s.at(u, y1, d1), s.at(u, y1, d0)], n, t)
    if vox: s.fill(u0, u1, y0, y1, min(d0, d1 - 1), d1, MAT[m][2])
def glz(s, u0, u1, y0, y1, d, m, ou=0., v=(-2, -1), t=1.):
    """стекло на весь этаж: полоса любой высоты растянута ровно на этаж. v: слой кубиков"""
    q = STRIP[SKIN[m]][2] / FH; s.fill(u0, u1, y0, y1, *v, 7); s.k.face(m, [s.at(u0, y0, d), s.at(u1, y0, d), s.at(u1, y1, d), s.at(u0, y1, d)], s.n, t, st=[(u - ou, (s.oy - y) * q) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))])
def fins(s, us, y0, y1, d0, d1, w, m, skip="bd", vox=False):
    for u in us: s.box(u - w / 2, u + w / 2, y0, y1, d0, d1, m, vox=vox, skip=skip)
def caps(s, u0, u1, ys, d0, d1, h, m, skip="b", vox=False):
    for y in ys: s.box(u0, u1, y, y + h, d0, d1, m, vox=vox, skip=skip)
def wallh(s, u0, u1, y0, y1, m, D=(), th=2, inner="inw", t=1.):
    """стена с проёмами насквозь: D [(u от, до, [(y от, до), ...])]"""
    e = u0
    for a, b, Y in sorted(D):
        s.wall(e, a, y0, y1, m, th, inner, t); e = b; g = y0
        for c, d in Y:
            if c - g > .05: s.wall(a, b, g, c, m, th, inner, t)
            g = d; s.box(a - .3, b + .3, d - .3, d + .2, -th - .1, .12, "c_dark", vox=False, skip="lru"); [s.box(u - .3, u + .02, c, d - .3, -th - .1, .12, "c_dark", vox=False, skip="ud" + e_) for u, e_ in ((a, "l"), (b + .28, "r"))]
        if y1 - g > .05: s.wall(a, b, g, y1, m, th, inner, t)
    s.wall(e, u1, y0, y1, m, th, inner, t)
def back(s, a, b, y1, m, y=1, awn="c_dark", sg=1):
    """служебный вход: кусок стены a..b от земли до y1 с открытым проёмом 5 на 8, створка, козырёк, лампа, ступенька"""
    c = (a + b) / 2 - sg * 1.2; wallh(s, a, b, 0, y1, m, [(c - 2.5, c + 2.5, [(y, y + 8)])]); s.fill(c - 2.5, c + 2.5, 0, y, -2, 0, 3); s.k.face("slabs", [s.at(c - 2.5, y, 0), s.at(c + 2.5, y, 0), s.at(c + 2.5, y, -2), s.at(c - 2.5, y, -2)], UP, 1.)
    e = c + sg * 2.6; s.box(e - .12, e + .12, y + .1, y + 7.9, .1, 4.8, "c_steel", vox=False); s.quad(e - .5, e + .5, y + 3.6, y + 4, 4.9, "c_chrome")
    s.box(c - 4, c + 4, y + 8.6, y + 9, 0, 3, awn, vox=False, skip="b"); s.box(c - .7, c + .7, y + 8.45, y + 8.6, .5, 1.2, "lampY", vox=False, skip="u"); s.box(c - 4, c + 4, 0, y - .5, 0, 3, "cnd", skip="b"); s.pic(c - sg * 4.6 - .9, c - sg * 4.6 + .9, y + 3.4, y + 5.2, .05, "meter")
def floors_(y0, y1): return [1 + FH * j for j in range(18) if y0 - .1 <= 1 + FH * j < y1 - 4]
def skin(s, u0, u1, y0, y1, st, m, m2="alw", ou=None, step=4, fin=.9, fm="c_silver", cap=.35, inner=True, fv=(-1, 0), every=1, w=.22, rib=2.2):
    """обшивка куска стены. st: glass стекло в плоскости с рёбрами; ribbon ленты панелей m2 и утопленное стекло; ribs каменные столбы m2 и стекло между ними"""
    F_ = floors_(y0, y1); ou = u0 if ou is None else ou; L = u1 - u0; big = L > 10
    if st == "glass":
        glz(s, u0, u1, y0, y1, 0, m, ou=ou, v=fv); inner and [s.quad(u0, u1, y, y + 2.6, fv[0], "inw", .85, back=True) for y in F_]
        if cap: caps(s, u0, u1, [y - .25 for y in F_ if y > y0 + 1][::every], 0, cap, .5, fm, skip="b" if big else "blr")
        if fin: fins(s, steps_(u0, u1, step)[1:-1], y0, y1, 0, fin, w, fm)
    elif st == "ribbon":
        for y in F_:
            band(s, u0, u1, y - .6, y + 3.6, -2, 0, m2, ou=ou); glz(s, u0, u1, y + 3.6, y + 10.4, -.9, m, ou=ou); big and inner and s.quad(u0, u1, y, y + 3.6, -2, "inw", .9, back=True)
            if fin and y > y0 + 1: s.box(u0, u1, y - 1.5, y - 1.2, -.9, fin - .2, "c_silver", vox=False, skip="lrb" if big else "lrbd")  # солнцезащитная полка
        for u in steps_(u0, u1, step)[1:-1] if big else [u0]: s.quad(u - .13, u + .13, F_[0] + 3, y1, -.7, "c_dark")
    elif st == "ribs":
        glz(s, u0, u1, y0, y1, -1.7, m, ou=ou); inner and [s.quad(u0, u1, y, y + 2.6, -2, "inw", .85, back=True) for y in F_]
        for y in F_: s.box(u0, u1, y - .3, y + 2.95, -1.7, -1.2, fm, vox=False, skip="blr", t=1.); s.fill(u0, u1, y, y + 2, -2, -1, 8)
        U = steps_(u0 + rib / 2, u1 - rib / 2, step); [s.box(max(u0, u - w / 2), min(u1, u + w / 2), y0, y1, -2, 0, m2, skip="bdu", t=1., uv0=(u * 3.7, w / 2), st="v") for u in U for w in ((4.4 if u in (U[0], U[-1]) else rib),)]
def steps_(a, b, w): n = max(1, round((b - a) / w)); return [a + (b - a) * i / n for i in range(n + 1)]

def vitr(s, u0, u1, y0, y1, d=0., door=None, w=4., rows=(), m="c_dark", v=(-1, 0), dh=9., leaf=True):
    """прозрачный витраж в тонких рамах. door (от, до): настоящий открытый проём высотой dh, рядом распахнутая створка"""
    s.fill(u0, u1, y0, y1, *v, 7)
    for a, b, c in ([(u0, u1, y0)] if not door else [(u0, door[0], y0), (door[1], u1, y0), (door[0], door[1], y0 + dh)]):
        if b - a > .1: s.quad(a, b, c, y1, d, "glass"); s.quad(a, b, c, y1, d - .12, "glass", back=True)
    for u in steps_(u0, u1, w):
        if door and door[0] + .1 < u < door[1] - .1: s.box(u - .15, u + .15, y0 + dh, y1, d - .3, d + .25, m, vox=False, skip="ud")
        else: s.box(u - .15, u + .15, y0, y1, d - .3, d + .25, m, vox=False, skip="udb")
    for y in (y0 + .2, *rows, y1 - .2):
        for a, b in ([(u0, u1)] if not door or y > y0 + 1 else [(u0, door[0]), (door[1], u1)]): s.box(a, b, y - .2, y + .2, d - .3, d + .3, m, vox=False, skip="lrb")
    if door:
        a, b = door; s.fill(a, b, y0, y0 + dh, *v, 0); s.box(a - .3, b + .3, y0 + dh, y0 + dh + .5, d - .5, d + .5, m, vox=False)
        for u in (a, b): s.box(u - .25, u + .25, y0, y0 + dh, d - .5, d + .5, m, vox=False, skip="ud")
        for u, sg in ((a, -1), (b, 1)) if leaf else ():  # створки распахнуты наружу
            for p, q in ((0, .3), (2.2, 2.5)): s.box(u + sg * .35 - .1, u + sg * .35 + .1, y0 + .1, y0 + dh - .2, d + .4 + p, d + .4 + q, m, vox=False, skip="ud")
            for p, q in ((.1, .8), (dh - .6, dh - .2)): s.box(u + sg * .35 - .1, u + sg * .35 + .1, y0 + p, y0 + q, d + .7, d + 2.6, m, vox=False)
            s.box(u + sg * .35 - .04, u + sg * .35 + .04, y0 + .8, y0 + dh - .6, d + .7, d + 2.6, "glass", vox=False, skip="udbf"); s.box(u + sg * .35 - .25, u + sg * .35 + .25, y0 + 3, y0 + 5.4, d + 2.3, d + 2.45, "c_chrome", vox=False)
def canopy(s, u0, u1, y, dep, m="alw", d0=0., h=1.2, rods=0, lamps=4, edge="c_dark", glass=False):
    """козырёк: плита с кромкой, огоньки снизу, тяги к стене"""
    s.box(u0, u1, y, y + h, d0, dep, m, skip="b", t=1.); s.box(u0 - .15, u1 + .15, y + h * .3, y + h * .62, d0, dep + .15, edge, vox=False, skip="b")
    for i in range(lamps): u = u0 + (u1 - u0) * (i + .5) / lamps; s.box(u - .6, u + .6, y - .08, y, d0 + (dep - d0) * .55, d0 + (dep - d0) * .55 + .5, "lampY", vox=False, skip="u")
    for i in range(rods): u = u0 + (u1 - u0) * (i + .5) / rods; s.k.beam(s.at(u, y + h, dep - .8), s.at(u, y + h + 5.5, d0), .22, .22, "c_steel", vox=False); s.box(u - .5, u + .5, y + h + 5, y + h + 6, d0, d0 + .2, "c_steel", vox=False, skip="b")
def spin(k, x, z, y, r=4.2, h=9.):
    """вращающаяся дверь: барабан, четыре крыла, крышка"""
    k.log((x, y + h, z), (x, y + h + 1.2, z), r + .2, "c_dark", n=14, vox=False); k.face("c_steel", [(q[0], y + .1, q[1]) for q in arc(x, z, r, 0, 360, 12)[:-1]], UP, 1.)
    for sg in (0, 180):
        P = arc(x, z, r, 50 + sg, 130 + sg, 4)
        for a, b in zip(P, P[1:]): q = Seg(k, a, b); q.quad(0, q.L, y, y + h, 0, "glass"); q.quad(0, q.L, y, y + h, -.1, "glass", back=True)
        for a in (P[0], P[-1]): k.box((a[0], y + h / 2, a[1]), (.35, h, .35), "c_dark", vox=False, skip="ud")
    for a in (25, 115): k.box((x, y + h / 2, z), (r * 1.9, h, .12), "glass", r=rot(ry=a), vox=False, skip="lrud")
    k.box((x, y + h / 2, z), (.3, h, .3), "c_chrome", vox=False, skip="ud"); k.fill(np.array((x, y + h, z)), np.array((r, .6, r)), np.eye(3), 8)

# ---------- внутри ----------
def partition(k, a, b, y0, y1, m="inw", m2=None, door=None, th=1):
    """перегородка как в наборе, но без скрытых граней: две стороны и откосы двери"""
    a, b = (np.array(q, float) for q in (min(a, b), max(a, b))); ax = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1; L = b[ax] - a[ax]; e = np.eye(2)[ax]; n = np.eye(2)[1 - ax] * th / 2; P = lambda u, y, sg: (a[0] + e[0] * u + n[0] * sg, y, a[1] + e[1] * u + n[1] * sg)
    for p, q, lo in ([(0, L, y0)] if not door else [(0, door[0], y0), (door[1], L, y0), (door[0], door[1], y0 + 8)]):
        if q - p < .05 or y1 - lo < .05: continue
        A, B = np.array(P(p, lo, -1)), np.array(P(q, y1, 1)); k.fill((A + B) / 2, np.abs(B - A) / 2, np.eye(3), 4)
        for sg, mm in ((1, m), (-1, m if m2 is None else m2)): mm and k.face(mm, [P(p, lo, sg), P(q, lo, sg), P(q, y1, sg), P(p, y1, sg)], np.array((n[0], 0, n[1])) * sg * 2 / th, .95)
    if door: c, d = door; y = y0 + 8; [k.face("c_white", [P(u, y0, -1), P(u, y0, 1), P(u, y, 1), P(u, y, -1)], np.array((e[0], 0, e[1])) * sg, 1.) for u, sg in ((c, 1), (d, -1))]; k.face("c_white", [P(c, y, -1), P(c, y, 1), P(d, y, 1), P(d, y, -1)], DN, 1.)
def stairs(k, x0, z0, ys, w=9, l=16, m="cnc", rail="c_dark", flip=False):
    """лестница как в наборе: ступени без скрытых граней, снизу ровный марш. flip: этажная площадка со стороны улицы (z0 + l)"""
    Z = (lambda q: z0 + l - q) if flip else (lambda q: z0 + q); f = -1 if flip else 1
    for a, b in zip(ys, ys[1:]):
        h = b - a; half = int(round(h / 2)); hw = (w - 1) / 2; run = l - 8
        for sg, y, n, xa in ((1, a, half, x0), (-1, a + half, int(round(h - half)), x0 + w - hw)):
            for i in range(n):
                q = (i + .5) / n * run; z = Z(4 + (q if sg > 0 else run - q)); k.box((xa + hw / 2, y + i + .5, z), (hw, 1, run / n + .02), m, skip="dlr" + ("f" if sg * f > 0 else "b"), t=.95, vox=False); k.fill(np.array((xa + hw / 2, y + i, z)), np.array((hw / 2, 1, run / n / 2)), np.eye(3), 3)
            za, zb = (Z(4), Z(4 + run))[::sg]; xi = xa + hw * (sg > 0); k.face(m, [(xa, y, za), (xa + hw, y, za), (xa + hw, y + n, zb), (xa, y + n, zb)], np.array((0, -run, n * sg * f)) / math.hypot(run, n), .8, st=[(0, 0), (hw, 0), (hw, 9), (0, 9)])
            k.face(m, [(xi, y - .4, za), (xi, y + 1.1, za), (xi, y + n + 1.1, zb), (xi, y + n - .4, zb)], np.array((sg, 0, 0.)), .85, st=[(0, 0), (0, 1.5), (9, 1.5), (9, 0)]); k.beam((xi, y + 3.4, za), (xi, y + n + 3.4, zb), .2, .3, rail, vox=False, skip="lrd")
        k.box((x0 + w / 2, a + half - .5, Z(l - 2)), (w, 1, 4), m, skip="lr" + ("b" if flip else "f"))
def well(k, x, z, F, wall="inw", top="stg", flip=False):
    """лестничная клетка x..x + 9, z..z + 16: дверь сзади (flip: спереди). top: чем отделать выход на крышу, None если его нет. Вернёт проём для перекрытий"""
    stairs(k, x, z, F, flip=flip); q0, q1 = (z + 16.5, z - .5) if flip else (z - .5, z + 16.5)
    for a, b in zip(F, F[1:]): partition(k, (x - 1, q0), (x + 10, q0), a, b - 1, wall, door=(3, 8)); partition(k, (x - 1, q1), (x + 10, q1), a, b - 1, wall); [partition(k, (q, z), (q, z + 16), a, b - 1, wall) for q in (x - .5, x + 9.5)]
    if top: budka(k, x - 1, x + 10, z - 1, z + 17, F[-1], top, side="f" if flip else "b")
    return (x, x + 9, z, z + 12) if flip else (x, x + 9, z + 4, z + 16)
def lifts(k, x, z, n, F, wall="inw", rich=2, m="lim"):
    """лифты: n шахт по 7 вдоль x, глубина 8, двери на улицу (z + 8)"""
    for j, (a, b) in enumerate(zip(F, F[1:])):
        c = b - 1; q = z + 8; partition(k, (x, z + 7.5), (x + n * 7, z + 7.5), a, c, m if j < rich else wall, m2=""); partition(k, (x, z + .5), (x + n * 7, z + .5), a, c, "", m2=wall); partition(k, (x + .5, z + 1), (x + .5, z + 7), a, c, "", m2=wall); partition(k, (x + n * 7 - .5, z + 1), (x + n * 7 - .5, z + 7), a, c, wall, m2="")
        for i in range(n):
            e = x + 3.5 + i * 7
            if j < rich: k.box((e, a + 4.4, q + .06), (5.2, 8.8, .12), "c_chrome", vox=False, skip="bd"); k.box((e, a + 4, q + .16), (4, 8, .1), "c_steel", vox=False, skip="bd"); k.box((e, a + 4, q + .23), (.1, 8, .04), "c_black", vox=False, skip="bdu"); k.box((e + 3.1, a + 4, q + .1), (.5, .9, .2), "c_dark", vox=False, skip="b"); k.box((e, a + 9.2, q + .1), (1.6, .5, .2), "lampY", vox=False, skip="b")
            else: k.face("c_steel", [(e - 2, a, q + .03), (e + 2, a, q + .03), (e + 2, a + 8, q + .03), (e - 2, a + 8, q + .03)], np.array((0, 0, 1.)), 1.)
def budka(k, x0, x1, z0, z1, y, m="stg", h=9, side="b"):
    """выход на крышу: стены в кубик, настоящий проём, крышка с навесом"""
    for f in "fblr":
        s = Side(k, f, x0, x1, z0, z1, oy=y + h); u = s.L / 2
        if f != side: s.wall(0, s.L, y, y + h, m, th=1); continue
        for a, b, c in ((0, u - 2.6, y), (u + 2.6, s.L, y), (u - 2.6, u + 2.6, y + 8)): s.wall(a, b, c, y + h, m, th=1)
        s.box(u + 2.4, u + 2.6, y + .1, y + 8, .1, 4.6, "c_steel", vox=False); s.box(u - 3.4, u + 3.4, y + 8.1, y + 8.5, 0, 2.6, "c_dark", vox=False)
    k.box(((x0 + x1) / 2, y + h + .4, (z0 + z1) / 2), (x1 - x0 + 1, .8, z1 - z0 + 1), "roof", t=1.); k.box((x0 + 2.5, y + h + 1.3, z0 + 4), (3, 1, 3), "c_silver", vox=False, skip="d")
def desk(k, x, z, y, ry=0):
    """рабочее место: стол, экран, кресло"""
    M = rot(ry=ry); g = lambda q, z_, m, **o: k.box(np.array((x, y, z)) + M @ np.array(q, float), z_, m, r=M, vox=False, **o)
    g((0, 2.55, 0), (6, .25, 3), "c_beige"); [g((e, 1.2, 0), (.25, 2.4, 2.6), "c_grey", skip="udbf") for e in (-2.7, 2.7)]; g((0, 3.6, -.7), (2.6, 1.8, .15), "c_black", skip="dlr"); g((.3, 1.1, 2.6), (1.7, 1.2, 1.7), "c_dark", skip="d"); g((.3, 2.9, 3.5), (1.8, 2.4, .3), "c_dark", skip="d"); k.fill(np.array((x, y + 1.3, z)), np.array((1.3, 1.3, 1.3)), np.eye(3), 5)
def sofa(k, x, z, y, ry=0, m="c_navy", w=7):
    M = rot(ry=ry)
    for q, z_ in (((0, .9, 0), (w, 1.2, 3)), ((0, 2, -1.2), (w, 1.8, .7)), ((-w / 2 + .3, 1.6, .1), (.6, 1.3, 2.8)), ((w / 2 - .3, 1.6, .1), (.6, 1.3, 2.8))): k.box(np.array((x, y, z)) + M @ np.array(q, float), z_, m, r=M, vox=False, skip="d")
def desk_big(k, x, z, y, w=16, m="grn", top="c_wood"):
    """стойка: тумба, полка, огонёк под полкой, два экрана"""
    k.box((x, y + 1.9, z), (w, 3.8, 2.4), m, skip="d", t=1.); k.box((x, y + 4, z + .2), (w + .8, .4, 3.2), top, vox=False); k.box((x, y + .25, z + 1.25), (w - 1, .3, .12), "lampY", vox=False, skip="b")
    for i in (-1, 1): k.box((x + i * w * .25, y + 4.9, z - .6), (2.4, 1.5, .15), "c_black", vox=False, skip="d"); k.box((x + i * w * .25, y + 1.6, z - 4), (1.8, 3.2, 1.8), "c_dark", vox=False, skip="d")
def leaf(k, p, d, g, w, n, t, cell="bush"):
    """карточка листвы, согнутая по диагонали: p середина, d вверх по картинке, g куда смотрит"""
    u = lambda v: v / (np.linalg.norm(v) or 1); d = u(np.array(d, float)); q = u(np.cross(d, g)); g = np.cross(q, d); cu, cv = ckit.kit.CELLS[cell]; e = .004; P = [np.array(p, float) + q * a * w / 2 + d * b * w / 2 + g * (.07 if a * b < 0 else -.07) * w for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lo, hi = np.min(P, 0), np.max(P, 0); o = np.maximum(0, .05 - lo) * (1, 0, 1) - np.maximum(0, hi - np.array((k.W, k.H, k.D)) + .05); k.face("foil", [v + o for v in P], u(np.array(n, float)), t, uv=[(cu + e, cv + .25 - e), (cu + .25 - e, cv + .25 - e), (cu + .25 - e, cv + e), (cu + e, cv + e)])
def hedge(k, x0, x1, z0, z1, y, h, seed=0, step=2.3, back=True):
    """стриженая изгородь: нутро в мелкой листве, крупные листья по верху и бокам. back: листья и на дальней стороне"""
    r = random.Random(seed); a = x1 - x0 > z1 - z0; L, S = (x1 - x0, z1 - z0) if a else (z1 - z0, x1 - x0); g = lambda q, e, v=0.: np.array((x0 + q, v, z0 + e) if a else (x0 + e, v, z0 + q)); D = lambda q, e, v=0.: np.array((q, v, e) if a else (e, v, q)); j = lambda v: r.uniform(-v, v)
    k.box(((x0 + x1) / 2, y + h * .43, (z0 + z1) / 2), (x1 - x0 - .8, h * .86, z1 - z0 - .8), "lawn", vox=False, skip="d", t=.8); n = max(2, round(L / step)); w = L / n * 1.35
    for i in range(n):
        q = (i + .5) / n * L; leaf(k, g(q + j(.2), S / 2 + j(.15), y + h * .92 + j(.1)), D(j(1), 1), D(j(.2), j(.2), 1), max(w, S * 1.1) * r.uniform(.95, 1.1), D(j(.3), j(.3), 1), r.uniform(.95, 1.2))
        for e, sg in ((S - .1, 1), (.1, -1)):
            if sg > 0 or back and i % 2: leaf(k, g(q + j(.3), e, y + h * .46 + j(.1)), D(j(.4), 0, 1), D(j(.15), sg, .1), max(w, h) * r.uniform(1, 1.12), D(0, sg, .5), r.uniform(.75, 1.05))
def krona(k, c, size, seed=0, n=16, w=None):
    """круглая крона: тёмный ком и листья по поверхности"""
    r = random.Random(seed); c, h = np.array(c, float), np.array(size, float) / 2; k.blob(c, h * 1.5, "lawn", seed=seed, sub=1, vox=False, t=.75, rough=.1); w = w or min(size) * .52; j = lambda: r.uniform(-1, 1)
    for i in range(n): v = 1 - 1.8 * (i + .5) / n; a = i * 2.39996 + seed; q = math.sqrt(1 - v * v); u = np.array((math.cos(a) * q, v, math.sin(a) * q)); leaf(k, c + u * h * .82, np.cross(u, (j(), j(), j() + .1)), u + (j() * .3, j() * .3, j() * .3), w * r.uniform(.9, 1.2), u + (0, .4, 0), (.78 + .3 * (v + 1) / 2) * r.uniform(.9, 1.1))
def tub(k, x0, x1, z0, z1, y, h=1.8, m="cnd", seed=0, tall=2.1, step=2.3, back=True):
    """кадка с живой изгородью"""
    k.box(((x0 + x1) / 2, y + h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0), m, skip="d", t=1.); flat(k, "dirt", x0 + .3, x1 - .3, z0 + .3, z1 - .3, y + h + .03); hedge(k, x0 + .35, x1 - .35, z0 + .3, z1 - .3, y + h, tall, seed + int(x0 * 7 + z0), step, back)
def tree(k, x, z, y, h=9, seed=0):
    """деревце в кадке"""
    k.box((x, y + 1, z), (3.6, 2, 3.6), "cnd", skip="d", t=1.); k.log((x, y + 2, z), (x + .3, y + h * .6, z), .25, "c_brown", n=5, vox=False, ends=None); krona(k, (x + .2, y + h * .74, z), (5, h * .52, 5), seed, 18)
def barrier(k, P, y, h=3.4):
    """стеклянное ограждение проёма по точкам (x, z)"""
    for a, b in zip(P, P[1:]):
        s = Seg(k, a, b); s.quad(0, s.L, y + .15, y + h, 0, "glass"); s.quad(0, s.L, y + .15, y + h, -.1, "glass", back=True); s.box(-.1, s.L + .1, y + h, y + h + .25, -.2, .1, "c_silver", vox=False, skip="lr"); s.fill(0, s.L, y, y + 3, -1, 0, 7)

# ---------- крыша ----------
def chill(k, x, z, y, w=12, d=6, h=5, n=3, m="c_silver"):
    """холодильная машина: короб на раме, решётки по бокам, вентиляторы сверху"""
    k.box((x, y + .5, z), (w - 1, 1, d - 1), "c_dark", skip="ud"); k.box((x, y + 1 + h / 2, z), (w, h, d), m, skip="d", t=1.); k.air(x - w / 2 + 1.5, y + 2, z - d / 2 + 1.5, x + w / 2 - 1.5, y + h, z + d / 2 - 1.5)
    for f in "fb": s = Side(k, f, x - w / 2, x + w / 2, z - d / 2, z + d / 2); [s.pic(w * i / n + .5, w * (i + 1) / n - .5, y + 1.6, y + h + .4, .04, "vent") for i in range(n)]
    for i in range(n):
        c = x - w / 2 + w * (i + .5) / n; r = min(w / n, d) * .4; O = [(math.cos(a), -math.sin(a)) for a in np.arange(0, 6.2, .7854)]; k.log((c, y + h + 1, z), (c, y + h + 1.7, z), r, "c_dark", n=8, vox=False, ends=None); k.face("c_black", [(c + r * a, y + h + 1.45, z + r * b) for a, b in O], UP, 1.)
        for a in (.5 + i, 2.07 + i): p, q = np.array((math.cos(a), 0, math.sin(a))) * r * .95, np.array((-math.sin(a), 0, math.cos(a))) * .2; o = np.array((c, y + h + 1.6, z)); k.face("c_steel", [o + p + q, o + p - q, o - p - q, o - p + q], UP, 1.)
def duct(k, P, y, s=2.2, m="c_silver"):
    """воздуховод по точкам (x, z) на стойках"""
    for (a, b), (c, d) in zip(P, P[1:]): h = s / 2 * .99; k.box(((a + c) / 2, y + 1 + s / 2, (b + d) / 2), (abs(a - c) + s if a != c else s, s, abs(b - d) + s if b != d else s), m, t=1.); k.box((a, y + .5, b), (.6, 1, s), "c_dark", skip="ud")
def mast(k, x, z, y, h):
    k.log((x, y, z), (x, y + h, z), .28, "c_steel", n=6); k.box((x, y + h + .3, z), (.7, .6, .7), "lampR", vox=False)
    for i in range(3): k.box((x, y + h * (.55 + .14 * i), z), (3.2 - i * .7, .16, .16), "c_steel", vox=False, r=rot(ry=i * 50))
def dish(k, x, z, y, r=2, a=30):
    M = rot(ry=a) @ rot(rx=-35); k.log((x, y, z), (x, y + 2.4, z), .25, "c_steel", n=6); c = np.array((x, y + 3, z)); n = M @ np.array((0, 0, 1.)); k.log(c, c + n * .6, r * .35, "c_white", n=12, r2=r, vox=False, ends="c_white"); k.beam(c + n * .6, c + n * 2, .12, .12, "c_dark", vox=False)
def louvre(k, x0, x1, z0, z1, y, h, m="c_silver", n=5, step=8, ins=None):
    """решётка вокруг оборудования: стойки и ламели, сквозь щели видно, что за ней"""
    for f in "fblr":
        s = Side(k, f, x0, x1, z0, z1); s.fill(0, s.L, y, y + h, -1, 0, 8); [s.box(0, s.L, y + .7 + (h - .9) * i / n, y + .7 + (h - .9) * i / n + (h - .9) / n * .56, -.35, 0, m, vox=False, skip="dlr", t=1.) for i in range(n)]
        for u in steps_(.3, s.L - .3, step): s.box(u - .2, u + .2, y, y + h, -.7, -.35, "c_dark", vox=False, skip="dfu")
def edge(k, x0, x1, z0, z1, y, h, m, cap="c_silver", th=1.4): parapet(k, x0, x1, z0, z1, y, h, m, cap, th)


# ---------- офисы ----------
FO = [1 + FH * j for j in range(10)]
def crowd(k, x0, x1, z0, z1, y, seed=0, n=8, skip=()):
    """ряды рабочих мест, обходят прямоугольники skip"""
    r = random.Random(seed); c = 0
    for z in np.arange(z0 + 5, z1 - 5, 9):
        for x in np.arange(x0 + 5, x1 - 4, 9):
            if c >= n or r.random() < .25 or any(a - 4 < x < b + 4 and e - 5 < z < f + 4 for a, b, e, f in skip): continue
            desk(k, x, z, y, r.choice((0, 180))); c += 1
def lights(k, X, Z, y, w=5):
    """полосы света под потолком"""
    for x in X:
        for z in Z: flat(k, "lampY", x - w / 2, x + w / 2, z - .25, z + .25, y - .06, -1)
def rooms(k, x0, x1, z, F, seed=0, n=3, z1=None):
    """перегородка вдоль этажа с дверью и поперечные стенки, на каждом этаже по-своему; каждый четвёртый этаж открытый зал с колоннами"""
    r = random.Random(seed)
    for j, (a, b) in enumerate(zip(F, F[1:])):
        d = r.uniform(4, x1 - x0 - 10)
        if j % 4 == 3: [k.box((x, (a + b - 1) / 2, z), (2, b - 1 - a, 2), "c_white", skip="ud", t=1.) for x in steps_(x0, x1, 22)[1:-1] or [(x0 + x1) / 2]]; continue
        partition(k, (x0, z), (x1, z), a, b - 1, ("inw", "inb", "iny")[j % 4], door=(d, d + 5))
        for i in range(n if z1 is not None and j % 2 == 0 else 0):
            x = x0 + (x1 - x0) * (i + r.uniform(.3, .8)) / n
            if abs(x - x0 - d - 2.5) > 4: partition(k, (x, min(z, z1) + .5), (x, max(z, z1) - .5), a, b - 1, "inw")

def roofplay(k, x0, x1, z0, z1, y, h=7.6, seed=0, scr="c_silver"):
    """площадка оборудования за решёткой: две холодильные машины, установка вентиляции, короб"""
    louvre(k, x0, x1, z0, z1, y, h, scr); w = min(16, (x1 - x0) / 2 - 3); c = (x0 + x1) / 2; chill(k, c - w * .62, z0 + 6, y, w); chill(k, c + w * .62, z0 + 6, y, w)
    if z1 - z0 > 18: k.box((c - w * .5, y + 2.6, z1 - 5), (12, 5.2, 5.6), "c_steel", skip="d", t=1.); s = Side(k, "f", c - w * .5 - 6, c - w * .5 + 6, z1 - 8, z1 - 2.2); [s.pic(e, e + 3, y + 1, y + 4, .04, "vent") for e in (1, 4.5, 8)]; duct(k, [(c - w * .5 + 6, z1 - 5), (c + w * .7, z1 - 5), (c + w * .7, z0 + 9)], y)
def of_lenta(k):
    """белые ленты и скруглённый угол, тёмная лестничная башня"""
    x0, x1, z0, z1, r, F = 4, 116, 4, 54, 18, FO; T = F[-1]; cx, cz = x1 - r, z1 - r; A = arc(cx, cz, r, 0, 90, 6); tx = 22; e1 = 50; zi = z1 - 7
    W = path(k, [(tx, z1)] + A + [(x1, z0), (x0, z0), (x0, z1 - 24)]); ou = 0.
    for i, s in enumerate(W):
        big = s.L > 10; q0 = e1 - tx if i == 0 else 0
        for a, b, c, d in ((0, s.L, F[2], T), (q0, s.L, F[1], F[2])): skin(s, a, b, c, d, "ribbon", "glb", ou=-ou, step=5.333)
        band(s, 0, s.L, T - .6, T + 3, -1.6, 0, "alw", ou=-ou); s.quad(0, s.L, T, T + 3, -1.6, "cnd", 1, back=True); s.box(-.1, s.L + .1, T + 3, T + 3.3, -1.8, .3, "c_silver", vox=False, skip="lr" if big else "lrdf")
        bk = (60, 72) if i == len(W) - 2 else None  # первый этаж: стекло в глубине, гранитный цоколь, столбы
        for a, b in ((q0, bk[0]), (bk[1], s.L)) if bk else ((q0, s.L),): band(s, a, b, 0, 2.2, -2, -.6, "grn"); glz(s, a, b, 2.2, 11.4, -1.4, "gld", ou=-ou); big and s.quad(a, b, 1, 11, -2, "inw", .8, back=True)
        if bk: back(s, *bk, 11.4, "grn")
        for u in ([q for q in steps_(q0 + 1.1, s.L, 14) if not (bk and bk[0] + 1 < q < bk[1] - 1)] if big else [0]): s.box(u - 1, u + 1, 0, 11.4, -2, -.1, "grn", skip="bdu", t=1.)
        ou += s.L
    f = W[0]; band(f, 0, e1 - tx, 21, F[2] - .6, -2, -.1, "alw", top=False); f.box(e1 - tx, e1 - tx + .5, F[1] + 3, F[2], -1.5, -.2, "alw", vox=False, skip="br")
    # перекрытия, лестница в башне, лифты
    hole = (8, 17, 38, 50); stairs(k, 8, 34, F); lifts(k, 28, 12, 2, F)
    for j, y in enumerate(F):
        m = "roof" if y == T else "slabs" if j == 0 else "floor"; H = [hole] * (j > 0) + [(tx, e1 + .2, 26, z1)] * (j == 1); slab(k, x0 + 1, cx, z0 + 1, z1 - 1, y, m, "c_white", H); slab(k, cx, x1 - 1, z0 + 1, cz, y, m); pie(k, cx, cz, r - 1, arc(cx, cz, r - 1, 0, 90, 6), y, m)
    rooms(k, e1 + 1, 114, 24, F, 3, 1, 5); crowd(k, e1 + 2, 112, 27, 50, F[1], 1, 6); crowd(k, e1 + 2, 112, 27, 50, 1, 2, 5)
    # башня
    ty = 110; tz = 30; D = [(17.5, 22.5, [(y, y + 8) for y in F])]
    for g in "fblr":
        s = Side(k, g, x0, tx, tz, z1 + 2, oy=ty)
        if g == "f":
            wallh(s, 0, s.L, 0, ty, "ald", [(6, 12, [(4, ty - 5)])]); s.oy = 1; glz(s, 6, 12, 4, ty - 5, -1.5, "gla", ou=.1); fins(s, [8, 10], 4, ty - 5, -1.5, -.6, .3, "c_silver"); caps(s, 6, 12, [y - .5 for y in F[1:]], -1.5, -.5, .6, "c_silver", skip="blr")
        elif g == "r": wallh(s, 0, s.L, 0, ty, "ald", D, th=1)
        elif g == "b": s.wall(0, s.L, T, ty, "ald")
        else: s.wall(0, s.L, 0, ty, "ald")
        s.box(-.2, s.L + .2, ty, ty + .4, -2, .3, "c_silver", vox=False)
    slab(k, x0 + 2, tx - 1, tz + 2, z1, ty - 2, "roof")
    # вход
    s = Seg(k, (e1, zi), (e1, z1)); s.wall(0, s.L, 0, 22, "alw", 1, None); s = Seg(k, (tx, zi), (e1, zi)); vitr(s, 0, s.L, 1, 22, 0, door=(10.5, 16.5), w=3.5, rows=(10.3, 12)); s.fill(0, s.L, 0, 1, -1, 7, 3)
    flat(k, "plaza", tx, e1, zi, z1 + 2, 1.02); k.box(((tx + e1) / 2, .25, z1 + 4.5), (e1 - tx, .5, 5), "slabs", skip="d", t=1.); k.box(((tx + e1) / 2, .5, z1 + 1), (e1 - tx, 1, 2), "slabs", skip="du", t=1.); flat(k, "alw", tx, e1, zi, z1 - 2, 21.9, -1)
    canopy(f, 0, e1 - tx, 11.6, 8, "alw", d0=-7, h=1.1, rods=3, lamps=4); k.log((47, 0, 58), (47, 11.6, 58), 1.05, "c_silver", n=12)
    lights(k, (60, 76, 92, 106), (14, 32, 44), 11); lights(k, (60, 76, 92, 106), (32, 44), 22); lights(k, (30, 40), (34, 42), 22); barrier(k, [(tx, 26), (e1 + .2, 26), (e1 + .2, zi)], F[1]); desk_big(k, 38, 33, 1, 13); sofa(k, 28, 40, 1, 90); tub(k, 45, 48.5, 36, 45, 1, 1.6, "c_white"); tub(k, 52, 96, z1 + .6, z1 + 3.4, 0, 1.7, "cnd")
    # крыша
    roofplay(k, 46, 92, 10, 34, T); mast(k, 30, 12, T, 10); dish(k, 104, 30, T); dish(k, 98, 40, T, 1.6, 60); [k.box((q, T + .8, 44), (3.4, 1.6, 3.4), "c_silver", skip="d") for q in (34, 60, 78)]
    k.mass = [(x0, 0, z0, cx, T + 3, z1), (cx + .5, 0, z0, x1, T + 3, cz), (cx + .5, 0, cz + .5, cx + 13, T + 3, cz + 13), (x0, 0, z1 + .5, tx, T + 3, z1 + 2), (x0, T + 3.5, tz, tx, ty, z1 + 2), (46, T + 3.5, 10, 92, T + 7.6, 34)]

def of_steklo(k):
    """два стеклянных объёма на колоннах, между ними тёмная щель, вынесенный синий короб"""
    F = FO; T = F[-1]; T2 = 111; x0, x1, z0, z1, xa, xb = 4, 116, 4, 56, 40, 44; zb = 47; y0 = 23
    # левый объём выше на этаж, правый с рёбрами
    for g, a, b in (("f", 0, xa - x0), ("b", x1 - xa, x1 - x0), ("l", 0, z1 - z0)): skin(Side(k, g, x0, x1, z0, z1, 1), a, b, y0, T2, "glass", "gld", ou=a + 4, fin=0, cap=.8, fm="c_dark")
    Side(k, "r", x0, xa, z0, z1, T2).wall(0, z1 - z0, T, T2, "ald", 1)
    for g, a, b in (("f", xb - x0, x1 - x0), ("b", 0, x1 - xb), ("r", 0, z1 - z0)): skin(Side(k, g, x0, x1, z0, z1, 1), a, b, y0, T + 4, "glass", "gla", ou=a + 4, fin=1.1)
    for g, a, b in (("f", xa - x0, xb - x0), ("b", x1 - xb, x1 - xa)):  # щель
        s = Side(k, g, x0, x1, z0 + 3, z1 - 3, T); s.wall(a, b, y0, T + 3, "ald", 1); s.box((a + b) / 2 - .2, (a + b) / 2 + .2, y0 + 1, T + 1, 0, .25, "lampY" if g == "f" else "c_silver", vox=False, skip="bdu")
        for u, sg in ((a, 1), (b, -1)): q = s.at(u, 0, 0); r = s.at(u, 0, 3); v = Seg(k, r[[0, 2]], q[[0, 2]]) if (sg > 0) else Seg(k, q[[0, 2]], r[[0, 2]]); v.wall(0, v.L, y0, T + 3, "ald", 1, None)
    # вынесенный короб на 5..8 этажах
    a, b, c, d = 62, 106, F[4], F[8]; s = Side(k, "f", a, b, z0, z1 + 3, c); skin(s, 0, s.L, c, d, "glass", "glc", fin=0, cap=0, inner=False)
    for u0, u1, v0, v1 in ((-1, s.L + 1, c - 1, c), (-1, s.L + 1, d, d + 1), (-1, 0, c, d), (s.L, s.L + 1, c, d)): s.box(u0, u1, v0, v1, -3, .6, "alw", skip="b", t=1.)
    # низ: стекло в глубине, круглые колонны, гранит по бокам
    f = Side(k, "f", x0, x1, z0, zb, 1); vitr(f, 34, 78, 1, 22, 0, door=(62, 68), w=4, rows=(10.4, 12)); f.fill(34, 78, 0, 1, -2, 0, 3)
    for a, b in ((0, 34), (78, 112)): band(f, a, b, 0, 2, -2, .2, "grn"); glz(f, a, b, 2, 22, -.6, "gla", ou=a); [f.box(u - 1, u + 1, 0, 22, -2, .4, "grn", skip="bdu", t=1.) for u in steps_(a + 1, b - 1, 11)]
    for g in "lrb":
        s = Side(k, g, x0, x1, z0, zb if g != "b" else z1, 1); bk = (20, 32) if g == "b" else (14, 26) if g == "r" else None
        for a, b in ((0, bk[0]), (bk[1], s.L)) if bk else ((0, s.L),): band(s, a, b, 0, 2, -2, 0, "grn"); glz(s, a, b, 2, 22, -1.2, "gld", ou=a); [s.box(u - 1, u + 1, 0, 22, -2, 0, "grn", skip="bdu", t=1.) for u in steps_(a + 1, b - 1, 13)]
        if bk: back(s, *bk, 11, "grn", sg=-1); glz(s, *bk, 11, 22, -1.2, "gld")
    for u in range(12, 116, 16): k.log((u, 0, 53), (u, 22, 53), 1.4, "c_white", n=14, ends=None); k.log((u, 0, 53), (u, 1.4, 53), 1.65, "grn", n=14, vox=False)
    k.box((60, 22.3, z1 - .3), (113, 1.4, .8), "alw", vox=False, t=1.); flat(k, "alw", x0, x1, zb, z1, 21.9, -1); [k.box((u, 21.85, 50), (1.6, .1, .5), "lampY", vox=False, skip="u") for u in range(20, 116, 16)]
    k.box((60, .5, 51.6), (112, 1, 9.2), "plaza", skip="d", t=1.); k.box((60, .25, 57.4), (112, .5, 2.4), "slabs", skip="d", t=1.)
    s = Side(k, "f", 48, 76, z0, zb, 1); canopy(s, 0, 28, 10.4, 7, "glass", h=.3, lamps=0, edge="c_dark"); [s.box(u - .2, u + .2, 9.9, 10.4, 0, 7, "c_dark", vox=False) for u in (.3, 9.3, 18.7, 27.7)]; spin(k, 55, zb + .4, 1)
    # внутри
    hole = well(k, 48, 12, F); lifts(k, 62, 14, 3, F)
    for j, y in enumerate(F + [T2]):
        m = "roof" if y >= T else "plaza" if j == 0 else "floor"; zq = z1 - 1 if j > 1 else zb - 1; e = xa + 1 if y == T2 else x1 - 1
        slab(k, x0 + 1, e, z0 + 1, zq, y, m if not (y == T) else "roof", "c_white", ([hole] if j else []) + ([(40, 80, 32, zb)] if j == 1 else []) + ([(xa, xb, z0, z0 + 3), (xa, xb, z1 - 3, z1)] if j > 1 else []))
    rooms(k, 6, 47, 30, F, 5, 1, 5); rooms(k, 84, 114, 28, F, 6); crowd(k, 6, 38, 31, 46, 1, 4, 4); crowd(k, 84, 114, 29, 46, 1, 3, 4); crowd(k, 6, 40, 31, 46, F[1], 6, 4); lights(k, (14, 28, 92, 106), (24, 38), 11); lights(k, (14, 28, 92, 106), (24, 38), 22); lights(k, (52, 64, 76), (38, 44), 22); barrier(k, [(80, zb - 1), (80, 32), (40, 32), (40, zb - 1)][::-1], F[1]); desk_big(k, 64, 32, 1, 16, "c_white"); sofa(k, 46, 34, 1, 90, "c_red"); sofa(k, 80, 34, 1, -90, "c_red"); tree(k, 48, 43, 1, 10, 3); tree(k, 78, 43, 1, 10, 5)
    # крыша
    [Side(k, g, xb, x1, z0, z1, T + 4).quad(0, (z1 - z0) if g == "r" else x1 - xb, T, T + 4, -.9, "cnd", back=True) for g in "fbr"]; edge(k, x0, xa, z0, z1, T2, .8, "c_dark", "c_silver"); roofplay(k, 74, 110, 10, 36, T); mast(k, 12, 12, T2, 1.8); sunpan(k, 8, 36, 20, 52, T2); k.box((26, T2 + .9, 12), (4, 1.8, 4), "c_silver", skip="d"); dish(k, 60, 44, T, 2); duct(k, [(52, 48), (52, 36), (72, 36)], T); s = Side(k, "r", x0, xa, z0, z1); ladder_(k, s, 40, T, T2 + 1)
    k.mass = [(x0, 0, z0, x1, 22, zb), (x0, 22, z0, x1, T + 4, z1), (x0, T + 4.5, z0, xa, T2, z1), (74, T + 4.5, 10, 110, T + 7.6, 36)]
def sunpan(k, x0, x1, z0, z1, y):
    """ряды солнечных панелей"""
    for z in np.arange(z0 + 2, z1 - 2, 6):
        k.box(((x0 + x1) / 2, y + 1.3, z), (x1 - x0, .15, 4), "c_navy", r=rot(rx=22), vox=False); [k.box((x, y + 1.35, z), (.12, .2, 4), "c_silver", r=rot(rx=22), vox=False, skip="dbf") for x in steps_(x0, x1, 4)]; k.fill(np.array(((x0 + x1) / 2, y + .5, z)), np.array(((x1 - x0) / 2, .5, 1.)), np.eye(3), 8)
        for x in (x0 + 2, x1 - 2): k.box((x, y + .9, z - 1.2), (.25, 1.8, .25), "c_steel", vox=False, skip="ud")
def ladder_(k, s, u, y0, y1, m="c_steel"):
    """пожарная лесенка на стене"""
    for e in (u - .9, u + .9): s.box(e - .12, e + .12, y0, y1, .5, .75, m, vox=False, skip="d")
    for i in range(int((y1 - y0) / 1.3)): s.box(u - .9, u + .9, y0 + .8 + i * 1.3, y0 + .95 + i * 1.3, .55, .7, m, vox=False, skip="lr")

def of_kamen(k):
    """травертиновые рёбра, гранитный низ, портал с колоннами, тяжёлый карниз"""
    F = FO; T = F[-1]; x0, x1, z0, z1 = 4, 116, 6, 54; a, b = 38, 74  # ризалит
    P = [("f", 0, a, 0), ("f", a, b, 2), ("f", b, 112, 0), ("r", 0, 48, 0), ("b", 0, 112, 0), ("l", 0, 48, 0)]
    for g, u0, u1, d in P:
        s = Side(k, g, x0, x1, z0, z1 + d, 1); mid = d > 0; top = T + (5 if mid else 0)
        skin(s, u0, u1, 24, F[8], "ribs", "gld", "trv", step=7.3, fm="ald", rib=2.4); skin(s, u0, u1, F[8] + 1, T - 1, "ribs", "gld", "trv", step=3.65, fm="ald", rib=1.4)
        e0, e1 = (u0 - (.5 if mid else 0), u1 + (.5 if mid else 0))
        band(s, e0, e1, 21.6, 24, -2, .7, "lim", ends="lr"); band(s, e0, e1, F[8] - 1, F[8] + 1, -2, .5, "lim", ends="lr"); y = top - 1
        if mid: band(s, u0, u1, T - 1, y, -2, 0, "trv", ends="lr"); [s.box(u - 2, u + 2, T + .4, y - .8, 0, .15, "grn", vox=False, skip="b") for u in steps_(u0 + 4, u1 - 4, 7)]
        for h, q, w in ((0, 1.2, .8), (1.2, 1.4, 1.7), (2.6, .7, 2.5)): s.box(u0 - w, u1 + w, y + h, y + h + q, -1.6, w, "lim", skip="d" if h == 0 else "", t=1., vox=h == 1.2)
        s.fill(u0, u1, T - 1, top + 2, -2, 0, 3); s.quad(u0, u1, T, top + 2.2, -1.7, "cnd", back=True)
        if g != "f": [s.box(u - .35, u + .35, 24, T - 1, .02, .7, "c_dark", vox=False, skip="bdu") for u in (1.2, s.L - 1.2)]  # водостоки
        # гранитный низ
        if mid: continue
        bk = (54, 66) if g == "b" else (18, 30) if g == "r" else None
        for c, d_ in ((u0, bk[0]), (bk[1], u1)) if bk else ((u0, u1),):
            n = max(1, round((d_ - c) / 9.5)); w = (d_ - c) / n; C = [(c + w * i + 1.7, c + w * (i + 1) - 1.7) for i in range(n)]
            s.windows(c, d_, 0, 21.6, "grr", C, [(3, 10), (13, 20)], lambda i, j: ("wdark", "wtallb", "wblind", "wdark", "w2lit")[(i * 3 + j * 2) % 5], deep=1.3, sill="lim"); s.box(c, d_, 0, 1.6, -.5, .5, "grn", skip="b", t=1.); s.box(c, d_, 11.2, 11.8, 0, .25, "lim", vox=False, skip="b", t=1.)
        if bk: back(s, *bk, 21.6, "grr")
    # углы между ризалитом и стеной
    for g, z in (("l", a), ("r", b)): s = Side(k, g, x0 + a, x0 + b, z1, z1 + 2, T); s.wall(0, 2, 24, T, "trv", 1, None); s.wall(0, 2, T, T + 5, "trv", 1, None)
    # портал
    X0, X1 = x0 + a, x0 + b; s = Side(k, "f", X0, X1, z0, z1 - 2, 1); vitr(s, 6, 30, 1, 21.6, 0, door=(15, 21), w=4, rows=(10.4, 13), m="c_brown"); [s.wall(p, q, 0, 21.6, "grr") for p, q in ((0, 6), (30, 36))]; s.fill(6, 30, 0, 1, -2, 0, 3)
    for x in (X0 + 3, X0 + 12, X1 - 12, X1 - 3): k.box((x, 10.8, 59.4), (2.6, 19.6, 2.6), "trv", skip="ud", t=1., vox=False); k.fill(np.array((round(x), 11, 59)), np.array((1, 11, 1.)), np.eye(3), 3); k.box((x, 1.9, 59.4), (3.3, 1.8, 3.3), "grn", vox=False, t=1.); k.box((x, 20.4, 59.4), (3.4, 1.2, 3.4), "lim", vox=False, t=1.)
    s = Side(k, "f", X0, X1, z0, z1, 24); s.box(0, s.L, 21, 24, 0, 7, "trv", skip="b", t=1., vox=False); s.fill(0, s.L, 22, 24, 0, 7, 3); s.box(-.5, s.L + .5, 24, 25, 0, 7.6, "lim", skip="b", t=1.); [s.box(u - .6, u + .6, 20.9, 21, 2, 2.6, "lampY", vox=False, skip="u") for u in (8, 18, 28)]
    k.box((X0 + 18, .5, 57), (38, 1, 8), "grn", skip="d", t=1.); k.box((X0 + 18, .25, 61.9), (38, .5, 1.8), "grn", skip="d", t=1.)
    for x in (X0 + 6.5, X1 - 6.5): k.log((x, 1, 56), (x, 4, 56), 1.3, "cnd", n=10, r2=1.7, vox=False, ends="dirt"); krona(k, (x, 5.3, 56), (3.6, 3.6, 3.6), int(x), 16)
    # внутри
    hole = well(k, 30, 12, F, top="stg"); lifts(k, 48, 16, 3, F, m="trv")
    for j, y in enumerate(F): e = 1 if y in (1, T) else 2; slab(k, x0 + e, x1 - e, z0 + e, z1 - e, y, "roof" if y == T else "plaza" if j == 0 else "floor", "c_white", ([hole] if j else []) + ([(X0 + 6, X1 - 6, 30, z1)] if j == 1 else [])); y > 20 and slab(k, X0 + 1, X1 - 1, z1 - e, z1 + 2 - e, y, "roof" if y == T else "floor")
    rooms(k, 6, 29, 28, F, 7); rooms(k, 78, 114, 28, F, 8, 1, 52); crowd(k, 6, 40, 30, 50, 1, 4, 4); crowd(k, 80, 114, 30, 50, 1, 3, 4); crowd(k, 6, 38, 30, 50, F[1], 6, 4); lights(k, (14, 28, 92, 106), (22, 40), 11); lights(k, (14, 28, 92, 106), (22, 40), 22); lights(k, (50, 60, 70), (36, 46), 22); barrier(k, [(X0 + 6, z1 - 2), (X0 + 6, 30), (X1 - 6, 30), (X1 - 6, z1 - 2)], F[1]); desk_big(k, 60, 34, 1, 14, "grr"); sofa(k, 46, 44, 1, 90, "c_brown"); sofa(k, 74, 44, 1, -90, "c_brown")
    roofplay(k, 66, 110, 11, 36, T, 7, scr="c_beige"); mast(k, 14, 14, T, 10); dish(k, 24, 40, T, 2); [k.box((q, T + 1.2, 44), (3, 2.4, 3), "stg", skip="d") for q in (14, 100)]
    k.mass = [(x0, 0, z0, x1, T + 2.5, z1), (X0, 0, z1 + .5, X1, T + 7.5, z1 + 2), (X0, 19, z1 + 2.5, X1, 25, z1 + 7), (66, T + 3, 11, 110, T + 7, 36)]

def of_panel(k):
    """серый корпус с окнами вразбежку, тёмный корпус ниже с террасой, стеклянный стык"""
    F = FO; T = F[-1]; TB = F[7]; x0, xa, xb, x1, z0, z1 = 4, 66, 78, 116, 4, 54; r = random.Random(5); W5 = ("wdark", "wtallb", "wdark", "wblind", "wdark", "wbalcb")
    def wins(s, u0, u1, ys, m, acc, per=10.2, w=(4.4, 7), h=7.2):
        n = int((u1 - u0 - 2) // per); e = (u1 - u0 - n * per) / 2
        for j, y in enumerate(ys):
            sh = (j * 3 % 4) * .6; s.oy = y + FH; C = [(u0 + e + i * per + sh + .3, u0 + e + i * per + sh + .3 + w[(i + j) % 2]) for i in range(n)]
            s.windows(u0, u1, y - (0 if j else 0), y + FH, m, C, [(y + 2.4, y + 2.4 + h)], lambda i, _: W5[(i * 5 + j * 3) % 6], deep=1.1)
            for i, (a, b) in enumerate(C):
                if (i * 7 + j * 5) % 4 == 0: s.box(b + .02, b + 1.6, y + 2.4, y + 2.4 + h, -.3, .12, acc, vox=False, skip="b", t=1.)
                elif (i * 2 + j) % 5 == 0: [s.box(p, q, y + 2.15, y + 2.4 + h, -.2, .8, "c_white", vox=False, skip="bu") for p, q in ((a - .25, a), (b, b + .25))]; [s.box(a - .25, b + .25, q, q + .25, -.2, .8, "c_white", vox=False, skip="blr") for q in (y + 2.15, y + 2.4 + h)]
    # серый корпус
    for g in "fbl": s = Side(k, g, x0, xa, z0, z1, T + 3); wins(s, 0, s.L, F[1:-1], "als", "alr"); band(s, 0, s.L, T, T + 3, -1.6, 0, "als"); s.quad(0, s.L, T, T + 3, -1.6, "cnd", back=True); s.box(0, s.L, T + 3, T + 3.4, -1.8, .3, "c_dark", vox=False)
    # тёмный корпус отступает
    zc = 48; zd = 8
    for g in "fbr": s = Side(k, g, xb, x1, zd, zc, TB + 3); wins(s, 0, s.L, F[1:7], "ald", "alw", 9.6, (6.4, 4.4)); band(s, 0, s.L, TB, TB + 1.2, -1.6, 0, "ald"); s.box(0, s.L, TB + 1.2, TB + 1.5, -1.7, .2, "c_silver", vox=False); s.box(0, s.L, TB + 1.5, TB + 4.2, -.6, -.4, "glass", vox=False); s.box(0, s.L, TB + 4.2, TB + 4.45, -.7, -.3, "c_silver", vox=False)
    # стеклянный стык
    for g, zz in (("f", z1 - 5), ("b", z0 + 6)): s = Side(k, g, xa, xb, z0 + 6, z1 - 5, 1); skin(s, 0, s.L, 12, T + 1, "glass", "gla", fin=.6, cap=.6, fm="c_dark"); s.box(0, s.L, T + 1, T + 1.5, -1, .8, "c_dark", vox=False)
    Side(k, "r", x0, xb, z0 + 6, z1 - 5, T).wall(0, z1 - z0 - 11, TB, T + 1, "ald", 1); s = Side(k, "r", x0, xa, z0, z1, T + 3); s.wall(0, 5, 11, T + 3, "als"); s.wall(s.L - 6, s.L, 0, T + 3, "als"); s.wall(5, s.L - 6, T, T + 3, "als")
    s = Side(k, "l", xb, x1, zd, zc, TB)
    # первый этаж: витрины и вход под стыком
    f = Side(k, "f", x0, xa, z0, z1 - 3, 1); f.fill(0, 62, 0, 1, -2, 3, 3)
    for i in range(3): a = 1 + i * 20.4; f.pic(a + 1, a + 19, 1.6, 10.6, -.9, ("shop3", "shop2", "shop4")[i]); f.quad(a, a + 20, 1, 11, -1, "c_dark")
    f.fill(0, 62, 1, 11, -2, -1, 7); f.box(0, 62, 0, 1.6, -1, .1, "grn", vox=False, skip="b", t=1.); f.quad(0, 62, 1, 11, -2, "inw", back=True); [f.box(u - 1, u + 1, 0, 11, -2, 2.9, "grn", skip="bdu", t=1.) for u in (1.1, 21, 41, 60.9)]; flat(k, "alw", x0, xa, z1 - 3, z1, 11.4, -1)
    f = Side(k, "f", x0, xa, z0, z1, 12); band(f, 0, 62, 10.8, 12, -2, 0, "ald", ends="lr"); f.pic(26, 36, 11.95, 14.95, .5, "sg_cafe"); f.box(25.8, 36.2, 11.8, 15.1, 0, .45, "c_dark", vox=False, skip="b")
    for i in (0, 2): k.prism([(z1, 10.4), (z1 + 3.4, 8.6), (z1 + 3.4, 8.3), (z1, 10)], x0 + 2.6 + i * 20, x0 + 19.6 + i * 20, "c_red" if i == 0 else "c_navy", vox=False)
    for g in "lb": s = Side(k, g, x0, xa, z0, z1, 12); bk = (24, 36) if g == "b" else None; [(s.windows(a, b, 0, 12, "grn", cells(a, b, 6, 5), [(3, 9)], lambda i, j: W5[i % 6], deep=1)) for a, b in (((0, 24), (36, 62)) if bk else ((0, 50),))]; bk and back(s, *bk, 12, "grn")
    for g in "frb": s = Side(k, g, xb, x1, zd, zc, 12); s.windows(0, s.L, 0, 12, "grn", cells(0, s.L, 7, 3), [(1.6, 10)], lambda i, j: ("wdark", "wtallb")[i % 2], deep=1)
    s = Side(k, "f", xa, xb, z0, z1 - 9, 1); vitr(s, 0, 12, 1, 12, 0, door=(3, 9), w=3, rows=(10.3,)); s.fill(0, 12, 0, 1, -2, 9, 3); flat(k, "plaza", xa, xb, z1 - 9, z1, 1.02); flat(k, "alw", xa, xb, z1 - 9, z1 - 5, 11.9, -1)
    s = Side(k, "f", xa, xb, z0, z1 - 5, 1); s.box(0, 12, 11.6, 12.6, -4, 11, "alr", t=1.); [s.box(u - .5, u + .5, 11.5, 11.6, 4, 4.6, "lampY", vox=False, skip="u") for u in (3, 9)]; [k.box((x, 5.8, 57.6), (2, 11.6, 2), "c_dark", skip="ud") for x in (xa + 1.2, xb - 1.2)]; k.box((72, .5, 56), (14, 1, 5), "slabs", skip="d", t=1.); k.box((72, .25, 59.8), (14, .5, 2.6), "slabs", skip="d", t=1.)
    s = Side(k, "b", xa, xb, z0 + 6, z1, 1); back(s, 0, 12, 12, "grn")
    # внутри
    hole = well(k, 44, 14, F, top="als"); lifts(k, 26, 16, 2, F)
    for j, y in enumerate(F):
        m = "roof" if y == T else "slabs" if j == 0 else "floor"; h = [hole] if j else []; slab(k, x0 + 1, xa, z0 + 1, z1 - 1 - 3 * (j == 0), y, m, "c_white", h); slab(k, xa, xb, z0 + 7, z1 - 6, y, m)
        if y <= TB: slab(k, xb, x1 - 1, zd + 1, zc - 1, y, "floor" if y == TB else m)
    rooms(k, 6, xa - 1, 34, F, 9, 1, 52); rooms(k, xb + 1, x1 - 2, 28, F[:8], 4, 1, 46); crowd(k, 80, 114, 29, 47, 1, 3, 4); crowd(k, 6, 60, 35, 52, F[1], 6, 6); lights(k, (14, 28, 54), (26, 42), 11); lights(k, (14, 28, 54), (26, 42), 22); lights(k, (90, 104), (20, 38), 11); lights(k, (90, 104), (20, 38), 22); lights(k, (72,), (24, 36), 11); desk_big(k, 72, 26, 1, 9, "alr", "c_white"); sofa(k, 84, 40, 1, 180, "c_orange")
    # терраса и крыша
    [tub(k, a, b, zc - 5, zc - 2.4, TB, 1.4, "c_white") for a, b in ((82, 94), (100, 112))]; tub(k, 111, 113.6, 14, 36, TB, 1.4, "c_white")
    for x, z in ((88, 34), (100, 30)): k.log((x, TB, z), (x, TB + 7, z), .15, "c_steel", n=5, vox=False); k.log((x, TB + 5.6, z), (x, TB + 7.4, z), 4, "c_beige", n=8, r2=.2, vox=False, ends=None); k.box((x, TB + 2.4, z), (3.4, .2, 3.4), "c_wood", vox=False); [k.box((x + a, TB + 1.4, z), (1.6, .3, 1.8), "c_dark", vox=False) for a in (-3, 3)]
    k.box((92, TB + 4.5, 14), (20, 9, 10), "ald", skip="d", t=1.); chill(k, 92, 14, TB + 9, 16, 6, 4)
    roofplay(k, 8, 42, 8, 30, T, 7); mast(k, 60, 10, T, 10); dish(k, 52, 44, T, 2); [k.box((q, T + .8, 42), (3.4, 1.6, 3.4), "c_silver", skip="d") for q in (14, 30)]
    k.mass = [(x0, 0, z0, xa, T + 3, z1), (xa + .5, 0, z0 + 6, xb - .5, T + 1, z1 - 5), (xb, 0, zd, x1, TB + 1, zc), (8, T + 3.5, 8, 42, T + 7, 30), (82, TB + 1.5, 9, 102, TB + 14, 19)]

@model(120, 112, 64, 4)
def ofis(k, i): lean(k); (of_lenta, of_steklo, of_kamen, of_panel)[i](k)


# ---------- бизнес-центры ----------
FB = [1 + FH * j for j in range(17)]  # 16 этажей, крыша на 177
def rail(k, x0, x1, z0, z1, y, faces="fblr", h=3.4, d=-.6):
    """стеклянное ограждение террасы"""
    for g in faces: s = Side(k, g, x0, x1, z0, z1); s.box(0, s.L, y, y + h, d, d + .15, "glass", vox=False, skip="lrd"); s.box(0, s.L, y + h, y + h + .25, d - .1, d + .25, "c_silver", vox=False, skip="lr"); s.fill(0, s.L, y, y + h, -1, 0, 7); [s.box(u - .12, u + .12, y, y + h, d - .15, d, "c_silver", vox=False, skip="udf") for u in steps_(.2, s.L - .2, 8)]
def garden(k, x0, x1, z0, z1, y, seed=0, trees=3):
    """зелёная терраса: газон в низких бортах, дорожка из настила, деревца, скамьи"""
    r = random.Random(seed); a = x1 - x0 > z1 - z0; k.box(((x0 + x1) / 2, y + .5, (z0 + z1) / 2), (x1 - x0, 1, z1 - z0), "cnd", skip="du", t=1.); flat(k, "lawn", x0 + .4, x1 - .4, z0 + .4, z1 - .4, y + .9); [k.box(((p + q) / 2, y + .95, (c + d) / 2), (q - p, .14, d - c), "cnd", vox=False, skip="d", t=1.) for p, q, c, d in ((x0, x1, z0, z0 + .4), (x0, x1, z1 - .4, z1), (x0, x0 + .4, z0, z1), (x1 - .4, x1, z0, z1))]
    L = (x1 - x0) if a else (z1 - z0); w = (z1 - z0) if a else (x1 - x0)
    for i in range(trees):
        q = (i + r.uniform(.3, .7)) / trees * L; e = w * r.uniform(.35, .65); x, z = (x0 + q, z0 + e) if a else (x0 + e, z0 + q); h = r.uniform(7, 10); k.log((x, y + .9, z), (x, y + h * .6, z), .3, "c_brown", n=5, r2=.2, ends=None)
        krona(k, (x, y + h * .72, z), (5.8, h * .58, 5.8), i + seed, 18)
    for i in range(max(2, int(L / 9))): q = r.uniform(1.6, L - 1.6); e = r.choice((1.7, w - 1.7)); x, z = (x0 + q, z0 + e) if a else (x0 + e, z0 + q); krona(k, (x, y + 1.7, z), (3.4, 2.4, 3.2), i * 3 + seed, 7, 2.2)
def bench(k, x, z, y, ry=0, w=7): M = rot(ry=ry); k.box((x, y + 1.4, z), (w, .35, 1.8), "c_wood", r=M, vox=False); [k.box(np.array((x, y + .6, z)) + M @ np.array((e, 0, 0.)), (.5, 1.2, 1.6), "c_dark", r=M, vox=False, skip="ud") for e in (-w * .35, w * .35)]
def bmu(k, x, z, y, a=0, l=11, h=5):
    """кран для мойки окон: тележка на рельсах, стрела, люлька"""
    M = rot(ry=a); g = lambda q: np.array((x, y, z)) + M @ np.array(q, float); k.box(g((0, 1.4, 0)), (5, 2.4, 3.4), "c_yellow", r=M); k.box(g((0, h / 2 + 1, 0)), (1.6, h, 1.6), "c_steel", r=M); k.beam(g((-3, h + 1, 0)), g((l, h + 1.6, 0)), .8, .9, "c_yellow", vox=False); k.box(g((-3.4, h + .8, 0)), (2, 1.6, 1.8), "c_dark", r=M, vox=False)
def grid_(k, x0, x1, z0, z1, y0, y1, st, m, m2="alw", sides="fblr", cut={}, **o):
    """обшить коробку: sides какие стены, cut {стена: [(от, до), ...]} если стена не вся"""
    for g in sides:
        s = Side(k, g, x0, x1, z0, z1, 1)
        for a, b in cut.get(g, [(0, s.L)]): skin(s, a, b, y0, y1, st, m, m2, ou=a + 4 if m in ("gla", "gld", "glg") else a, **o)
def crown(k, x0, x1, z0, z1, y, h, m, inner="cnd", cap="c_silver", sides="fblr"):
    """верх стены выше крыши: изнанка и отлив"""
    for g in sides: s = Side(k, g, x0, x1, z0, z1, y + h); s.quad(0, s.L, y, y + h, -1, inner, back=True); s.box(-.1, s.L + .1, y + h, y + h + .35, -1.2, .3, cap, vox=False)
def panes(s, u0, u1, y0, y1, n, seed=0, w=5.333, d=.03):
    """редкие стёкла со шторами и светом, чтобы глухая стеклянная стена ожила"""
    r = random.Random(seed); C = [(u0 + i * w, 1 + j * FH + q) for i in range(int((u1 - u0) / w + .01)) for j in range(18) for q in (0, 5.5) if y0 <= 1 + j * FH + q < y1 - 5]
    for u, y in r.sample(C, min(n, len(C))): a = r.choice((0, 1, 1, 2, 3, 3, 3, 2)) * 4; s.k.face("gla", [s.at(u + .1, y + .1, d), s.at(u + w - .1, y + .1, d), s.at(u + w - .1, y + 5.4, d), s.at(u + .1, y + 5.4, d)], s.n, r.uniform(.7, .95), st=[(a + .2, 7.6), (a + 3.8, 7.6), (a + 3.8, .3), (a + .2, .3)])
def lobby(k, x0, x1, z, y0, y1, door, wd=4., rows=(10.4, 12), spinx=None, m="c_dark"):
    s = Side(k, "f", x0, x1, 0, z, 1); vitr(s, 0, s.L, y0, y1, 0, door=(door - x0 - 3, door - x0 + 3), w=wd, rows=rows, m=m); s.fill(0, s.L, 0, 1, -1, 1, 3); spinx and spin(k, spinx, z + .5, y0); return s

def bc_bashnya(k):
    """синяя стеклянная башня, белый ребристый корпус пониже, стилобат с садом"""
    F = FB; T = F[16]; TB = F[11]; TP = F[3]; A = (8, 58, 8, 66); B = (52, 98, 14, 60); P = (4, 100, 5, 74)
    # башня: тёмное стекло без рам и вертикальный светлый шов
    grid_(k, *A, TP, T + 2, "glass", "glc", fin=0, cap=0, cut={"r": [(0, 6), (52, 58)], "f": [(0, 18), (22, 50)]}); s = Side(k, "f", *A, 1); s.wall(18, 22, TP, T + 2, "alw", 1, None); [s.wall(p, q, TP, T + 2, "alw", 1, None) for p, q in ()]
    grid_(k, *A, TB, T + 2, "glass", "glc", sides="r", fin=0, cap=0, cut={"r": [(6, 52)]}); crown(k, *A, T, 2, "glc")
    for g in "fblr": s = Side(k, g, *A, 1); caps(s, 0, s.L, [y - .3 for y in F[5::3]], -.05, .7, .7, "c_silver", skip="b"); fins(s, [0, s.L], TP, T + 2, -.2, .35, .7, "c_silver")
    s = Side(k, "f", *A, 1); fins(s, [18, 22], TP, T + 2, 0, 1.6, .5, "c_silver"); [s.box(19.6, 20.4, y + 1, y + 10, 0, .25, "lampY", vox=False, skip="b") for y in F[4:16:2]]
    panes(Side(k, "f", *A, 1), 22, 50, TP, T, 22, 3); panes(Side(k, "l", *A, 1), 0, 58, TP, T, 36, 4); panes(Side(k, "b", *A, 1), 0, 50, TP, T, 30, 5)
    # белый корпус: рёбра
    grid_(k, *B, TP, TB, "ribs", "gld", "alw", sides="fbr", step=5.1, rib=1.6, fm="ald", cut={"f": [(6, 46)], "b": [(0, 40)]})
    for g, a, b in (("f", 6, 46), ("r", 0, 46), ("b", 0, 40)): s = Side(k, g, *B, 1); band(s, a, b, TB - 1, TB + 1.4, -2, .3, "alw", ends="lr"); [band(s, a, b, y - .6, y + .8, -2, .15, "alw") for y in F[6:11:3]]; s.quad(a, b, TB, TB + 1.4, -1.7, "cnd", back=True)
    rail(k, *B, TB + 1.4, "fbr", 2.6, -.9); garden(k, 62, 95, 46, 57, TB, 3, 3); garden(k, 88, 95, 20, 42, TB, 5, 2); bench(k, 72, 42, TB); bench(k, 84, 34, TB, 90); [k.box((x, TB + 4.6, 36), (.6, 9.2, .6), "c_dark", vox=False, skip="ud") for x in (62, 72, 82)]; [k.box((72, TB + 9.2, z), (22, .4, .5), "c_wood", vox=False) for z in np.arange(26, 38, 1.6)]; [k.box((x, TB + 4.6, 26), (.6, 9.2, .6), "c_dark", vox=False, skip="ud") for x in (62, 72, 82)]
    # стилобат
    f = Side(k, "f", *P, 1); d0, d1 = 30, 74
    for a, b in ((0, d0), (d1, 96)): skin(f, a, b, 12, TP, "ribs", "gla", "trv", step=6, rib=1.2, fm="ald"); f.windows(a, b, 0, 12, "trv", cells(a, b, 6, 2.6), [(1.8, 10.2)], lambda i, j: ("wdark", "wtallb", "wdark")[i % 3], deep=1.2)
    for g, bk in (("r", (24, 36)), ("b", (40, 52)), ("l", None)):
        s = Side(k, g, *P, 1); skin(s, 0, s.L, 12, TP, "ribs", "gla", "trv", step=6, rib=1.2, fm="ald")
        for a, b in ((0, bk[0]), (bk[1], s.L)) if bk else ((0, s.L),): s.windows(a, b, 0, 12, "trv", cells(a, b, 6, 3), [(1.8, 10.2)], lambda i, j: ("wdark", "wtallb", "wblind")[i % 3], deep=1.2)
        bk and back(s, *bk, 12, "trv")
    for g in "fblr": s = Side(k, g, *P, 1); band(s, 0, s.L, TP - 1, TP + 1.6, -1.7, .4, "trv"); s.quad(0, s.L, TP, TP + 1.6, -1.7, "cnd", back=True); [s.box(a, b, 11.4, 12.4, -.1, .35, "trv", vox=False, skip="b", t=1.) for a, b in (((0, d0), (d1, 96)) if g == "f" else ((0, s.L),))]
    rail(k, *P, TP + 1.6, "flr", 2.4, -.9); garden(k, 62, 92, 64, 71, TP, 8, 3); garden(k, 10, 44, 68, 71.6, TP, 9, 0); bench(k, 52, 69, TP)
    # вестибюль в три этажа с белыми колоннами
    zi = 67.4; lobby(k, 4 + d0, 4 + d1, zi, 1, TP - 1, 60, rows=(10.4, 12, 23), spinx=48); [Seg(k, a, b).wall(0, 6.6, 0, TP - 1, "trv", 1, None) for a, b in (((34.02, 74), (34.02, zi)), ((77.98, zi), (77.98, 74)))]
    flat(k, "alw", 34, 78, zi, 74, TP - 1.1, -1); k.fill(np.array((56, TP - .5, 68)), np.array((22, .5, 6)), np.eye(3), 3); band(f, d0, d1, TP - 2.4, TP - 1, -1.7, .4, "trv", top=False)
    for x in (39, 50.3, 61.7, 73): k.log((x, 0, 71.5), (x, TP - 1, 71.5), 1.4, "c_white", n=14, ends=None); k.log((x, 1, 54), (x, TP - 1, 54), 1.2, "c_white", n=12, ends=None); k.log((x, 1, 71.5), (x, 2.4, 71.5), 1.6, "grn", n=14, vox=False)
    k.box((56, .5, 71.7), (44, 1, 8.6), "plaza", skip="d", t=1.); k.box((56, .25, 78.5), (50, .5, 5), "slabs", skip="d", t=1.); s = Side(k, "f", 40, 72, 0, zi + .4, 1); canopy(s, 0, 32, 12.4, 13, "alw", h=1, lamps=5); [tub(k, a, b, 77, 80, 0, 1.8, "c_white") for a, b in ((8, 28), (82, 98))]; [k.log((x, 0, 82), (x, 2.6, 82), .35, "c_silver", n=8, vox=False) for x in range(34, 80, 6)]
    # внутри
    hole = well(k, 22, 16, F, top="ald"); lifts(k, 34, 18, 2, F, rich=3)
    for j, y in enumerate(F):
        m = "roof" if y >= T else "plaza" if j == 0 else "floor" if j < 3 else "c_grey"; h = [hole] if j else []
        if j <= 3: slab(k, 6, 98, 7, 72, y, "roof" if j == 3 else m, "inw", h + ([(34, 78, 36, 74)] if 0 < j < 3 else []))
        else: slab(k, 9, 57, 9, 65, y, m, "c_white", h)
        if 3 < j <= 11: slab(k, 57, 96, 16, 58, y, "roof" if j == 11 else m)
    rooms(k, 10, 56, 40, F[3:], 9); rooms(k, 59, 96, 36, F[3:12], 2); [barrier(k, [(34, zi - 1), (34, 36), (78, 36), (78, zi - 1)], y) for y in F[1:3]]; desk_big(k, 46, 34, 1, 14, "c_white"); sofa(k, 66, 46, 1, 180, "c_navy", 8); sofa(k, 66, 40, 1, 0, "c_navy", 8); k.box((66, 1.8, 43), (4, .3, 2), "c_dark", vox=False); [k.box((x, 2.8, 41), (.6, 3.6, 4), "c_silver", vox=False, skip="d") for x in (56, 58.6, 61.2)] and None; lights(k, (54, 64, 74), (24, 33), 11); lights(k, (54, 64, 74), (24, 33), 22); lights(k, (44, 56, 68), (56,), TP - 1, 6); crowd(k, 80, 98, 10, 60, 1, 4, 3); crowd(k, 6, 32, 40, 60, 1, 3, 4); crowd(k, 80, 98, 10, 60, F[1], 5, 4); tree(k, 76, 58, 1, 12, 2); tree(k, 36.5, 58, 1, 12, 4)
    # крыша башни
    louvre(k, 38, 55, 11, 42, T, 8); chill(k, 46.5, 17, T, 14); chill(k, 46.5, 28, T, 14); duct(k, [(46.5, 31), (46.5, 38)], T); bmu(k, 20, 52, T, 40, 10, 4); mast(k, 13, 13, T, 14); dish(k, 14, 36, T, 2)
    k.mass = [(P[0], 0, P[2], P[1], TP + 1.6, P[3]), (A[0], TP + 2.1, A[2], A[1], T + 2, A[3]), (A[1] + .5, TP + 2.1, B[2], B[1], TB + 1.4, B[3]), (38, T + 2.5, 11, 55, T + 8, 42), (21, T + 2.5, 15, 32, T + 9.8, 33)]

def bc_korobki(k):
    """три сдвинутых короба друг на друге: тёмные ленты, стекло с рёбрами, бронзовые рёбра; сады на уступах"""
    F = FB; T = F[16]; A = (8, 90, 12, 74); B = (16, 100, 6, 64); C = (6, 80, 12, 70); ya, yb, yc = F[2], F[6], F[11]; G = (18, 82, 18, 60)
    def frame(b, y0, y1, m, h=1.6, d=.9):  # белая кромка короба сверху и снизу
        for g in "fblr": s = Side(k, g, *b, 1); [band(s, -d, s.L + d, y, y + e, -1, d, m) for y, e in ((y0 - .8, h), (y1 - .2, h + (y1 < T) * 0))]
    grid_(k, *A, ya, yb, "ribbon", "glb", "ald", step=5.333, fin=0); frame(A, ya, yb, "alw")
    grid_(k, *B, yb, yc, "glass", "gla", sides="fr", fin=1.2, step=4); grid_(k, *B, yb, yc, "glass", "gla", sides="bl", fin=1.2, step=8, cap=0); frame(B, yb, yc, "alw")
    grid_(k, *C, yc, T, "glass", "gld", fin=1.6, step=5.333, fm="c_brown", w=.5, cap=.5); frame(C, yc, T, "alw", 2.6); crown(k, *C, T, 2.4, "cnd")
    for y, a, b in ((ya, A, G), (yb, B, A), (yc, C, B)):  # низ нависающих частей
        for x0, x1, z0, z1 in ((a[0], a[1], a[2], b[2]), (a[0], a[1], b[3], a[3]), (a[0], b[0], max(a[2], b[2]), min(a[3], b[3])), (b[1], a[1], max(a[2], b[2]), min(a[3], b[3]))): flat(k, "alw", x0, x1, z0, z1, y - 1.05, -1)
    # низ: прозрачный зал в два этажа, круглые колонны по краю
    f = Side(k, "f", *G, 1); vitr(f, 0, 64, 1, ya - 1, 0, door=(35, 41), w=4, rows=(10.4, 12)); f.fill(0, 64, 0, 1, -1, 1, 3); spin(k, 45, 60.4, 1); s = Side(k, "f", 40, 64, 18, 61, 1); canopy(s, 0, 24, 10.6, 15, "alw", h=1, lamps=4)
    for g in "lrb":
        s = Side(k, g, *G, 1); bk = {"b": (40, 52), "r": (16, 28)}.get(g)
        for a, b in ((0, bk[0]), (bk[1], s.L)) if bk else ((0, s.L),): band(s, a, b, 0, 2, -2, 0, "grn"); glz(s, a, b, 2, ya - 1, -.8, "gla", ou=a + 4); [s.box(u - .8, u + .8, 0, ya - 1, -2, .1, "grn", skip="bdu", t=1.) for u in steps_(a + .9, b - .9, 11)]
        if bk: back(s, *bk, 11, "grn"); glz(s, *bk, 11, ya - 1, -.8, "gla")
    for x, z in [(x, 71) for x in (11, 30, 68, 87)] + [(x, 15) for x in (11, 36, 62, 87)] + [(11, 43), (87, 43)]: k.log((x, 0, z), (x, ya - 1, z), 1.5, "c_white", n=14, ends=None); k.log((x, .5, z), (x, 1.9, z), 1.8, "grn", n=14, vox=False)
    k.box((50, .5, 66), (84, 1, 14), "plaza", skip="d", t=1.); k.box((50, .25, 74.4), (84, .5, 3.4), "slabs", skip="d", t=1.); [k.box((x, .5, 38), (12, 1, 48), "slabs", skip="d", t=1.) for x in (12, 86)]; [tub(k, a, b, 77, 80, 0, 1.8, "cnd") for a, b in ((12, 34), (66, 88))]; bench(k, 22, 74, 0); bench(k, 78, 74, 0)
    # внутри
    hole = well(k, 33, 26, F, top="ald"); lifts(k, 45, 26, 3, F)
    for j, y in enumerate(F):
        b = G if j < 2 else A if j < 6 else B if j < 11 else C; h = [hole] if j else []; slab(k, b[0] + 1, b[1] - 1, b[2] + 1, b[3] - 1, y, "roof" if j == 16 else "plaza" if j == 0 else "floor" if j < 4 else "c_grey", "c_white", h + ([(43, 81, 38, 60)] if j == 1 else []))
        if j in (6, 11): b2 = A if j == 6 else B; o = B if j == 6 else C; [slab(k, *q, y, "roof") for q in ((b2[0] + 1, b2[1] - 1, o[3] - 1, b2[3] - 1) if j == 6 else (o[1] - 1, b2[1] - 1, b2[2] + 1, b2[3] - 1), (b2[0] + 1, o[0] + 1, b2[2] + 1, o[3] - 1) if j == 6 else (o[0] + 9, o[1] - 1, b2[2] + 1, o[2] + 1))]
    rooms(k, 20, 78, 46, F[2:], 4); [partition(k, (68, 24), (68, 45), y, y + 10, "inb", door=(6, 11)) for y in F[2:16]]; lights(k, (25,), (26, 40, 54), 11, 7); lights(k, (74,), (24, 34), 11); lights(k, (48, 60, 72), (44, 53), 22, 6); barrier(k, [(43, 58), (43, 38), (81, 38)], F[1]); desk_big(k, 60, 43, 1, 16, "alr", "c_white"); sofa(k, 26, 48, 1, 90, "c_dark", 8); sofa(k, 34, 48, 1, -90, "c_dark", 8); crowd(k, 40, 88, 46, 72, F[2], 5, 5); tree(k, 22, 57, 1, 13, 1); tree(k, 78, 57, 1, 13, 6); [k.box((x, 2.8, 46), (.6, 3.6, 4), "c_silver", vox=False, skip="d") for x in (47, 49.6, 52.2)]
    # сады
    rail(k, *A, yb + 1.4, "fl", 2.6, -.4); garden(k, 12, 86, 66.6, 72, yb, 4, 4); rail(k, *B, yc + 1.4, "frb", 2.6, -.4); garden(k, 84, 97, 12, 40, yc, 6, 3); garden(k, 86, 97, 46, 60, yc, 7, 1); bench(k, 91, 43, yc)
    # крыша
    roofplay(k, 40, 76, 16, 44, T, 8); bmu(k, 18, 58, T, 30, 11, 5); mast(k, 12, 18, T, 14); dish(k, 66, 58, T, 2.4); sunpan(k, 30, 58, 50, 64, T)
    k.mass = [(G[0], 0, G[2], G[1], ya - .8, G[3]), (A[0], ya - .8, A[2], A[1], yb + 1, A[3]), (B[0], yb + 1.5, B[2], B[1], yc + 1, B[3]), (C[0], yc + 1.5, C[2], C[1], T + 2.4, C[3]), (40, T + 2.9, 16, 76, T + 8, 44)]

def bc_plastiny(k):
    """две пластины и стеклянный зал между ними: белые ленты со скошенным верхом и зелёное стекло с полками"""
    F = FB; T = F[16]; TB = F[13]; TC = F[14]; A = (5, 47, 8, 72); B = (57, 100, 14, 76); C = (47, 57, 16, 64)
    # белая пластина
    for g in "fbl": s = Side(k, g, *A, 1); skin(s, 0, s.L, F[2], T, "ribbon", "glb", "alw", step=5.333, fin=0 if g == "l" else .9)
    s = Side(k, "r", *A, 1); skin(s, 0, 8, F[2], T, "ribbon", "glb", "alw", step=5.333); s.wall(8, 64, TC, T, "alw"); s.wall(56, 64, F[2], TC, "alw")
    f = Side(k, "f", *A, 1); glz(f, 0, 42, T + 3.5, 188, -.9, "gla", ou=1); band(f, 0, 42, T - .6, T + 3.5, -2, 0, "alw"); s = Side(k, "b", *A, T + 3); s.wall(0, 42, T, T + 3, "alw", 2, "cnd"); s.box(0, 42, T + 3, T + 3.4, -2.2, .3, "c_silver", vox=False)
    for x in (A[0], A[1] - 1.4): k.prism([(A[2], T), (A[3], T), (A[3], 189), (A[3] - 8, 189), (A[2], T + 3.4)], x, x + 1.4, "alw", t=1.); k.beam((x + .7, T + 3.6, A[2]), (x + .7, 189.2, A[3] - 8), 1.8, .4, "c_silver", vox=False)
    k.box((26, 189, 71), (42.4, .6, 2.6), "c_silver", vox=False); [k.beam((x, T, 58), (x, 187, 70.6), .5, .5, "c_steel", vox=False) for x in (12, 20, 28, 36)]; Side(k, "f", A[0], A[1], A[2], A[3] - 1.2).quad(1, 41, T, 188, 0, "c_steel", back=True); [f.box(0, 42, y, y + .35, -.9, -.3, "c_silver", vox=False, skip="blr") for y in (T + 6, 187.6)]
    # зелёная пластина
    grid_(k, *B, F[2], TB + 1.6, "glass", "glg", sides="fbr", fin=0, cap=1.3, fm="c_white"); s = Side(k, "l", *B, 1); skin(s, 0, 2, F[2], TB + 1.6, "glass", "glg", fin=0, cap=0); skin(s, 50, 62, F[2], TB + 1.6, "glass", "glg", fin=0, cap=1.3, fm="c_white"); crown(k, *B, TB, 1.6, "glg", sides="fbr")
    for g in "fbr": s = Side(k, g, *B, 1); fins(s, [.2, s.L - .2], F[2], TB + 1.6, -.2, 1.5, .5, "c_white"); fins(s, steps_(0, s.L, 16)[1:-1], F[2], TB + 1.6, 0, .5, .3, "c_silver")
    # стеклянный зал
    for g in "fb": s = Side(k, g, *C, 1); skin(s, 0, 10, F[2] if g == "f" else 12, TC, "glass", "glc", fin=0, cap=0); fins(s, [0.2, 3.4, 6.7, 9.8], F[2] if g == "f" else 12, TC, 0, .8, .3, "c_dark"); caps(s, 0, 10, F[4:14:2], 0, 1, .5, "c_silver", skip="blr"); s.box(0, 10, TC, TC + 1.4, -1, 1, "c_dark")
    s = Side(k, "r", *C, TC); s.wall(0, s.L, TB, TC + 1.4, "ald", 1)
    # низ: белая пластина на граните, вестибюль под залом и зелёной пластиной
    for g in "fbl":
        s = Side(k, g, *A, 1); bk = (10, 22) if g == "b" else None
        for a, b in ((0, bk[0]), (bk[1], s.L)) if bk else ((0, s.L),): s.windows(a, b, 0, F[2] - .6, "grn", cells(a, b, 7, 3), [(2, 10), (13, 20.4)], lambda i, j: ("wdark", "wtallb", "wdark", "wblind")[(i + j * 2) % 4], deep=1.3)
        s.box(0, s.L, 10.9, 11.6, 0, .4, "c_silver", vox=False, skip="b"); bk and back(s, *bk, F[2] - .6, "grn")
    f = Side(k, "f", *A, 1); f.pic(16.5, 25.5, 10.3, 13.7, .55, "sg_bank"); f.box(16.2, 25.8, 10.1, 13.9, .1, .5, "c_dark", vox=False)
    lobby(k, 47, 100, 69.4, 1, F[2] - 1, 58, spinx=69); Seg(k, (47.02, 72), (47.02, 69.4)).wall(0, 2.6, 0, F[2], "grn", 1, None)
    for g, bk in (("r", (20, 32)), ("b", (28, 40))):
        s = Side(k, g, *B, 1); u0 = 6.6 if g == "r" else 0
        for a, b in ((u0, bk[0]), (bk[1], s.L)): band(s, a, b, 0, 2, -2, 0, "grn"); glz(s, a, b, 2, F[2] - 1, -.8, "gld", ou=a); [s.box(u - .8, u + .8, 0, F[2] - 1, -2, .1, "grn", skip="bdu", t=1.) for u in steps_(a + .9, b - .9, 10)]
        back(s, *bk, 11, "grn"); glz(s, *bk, 11, F[2] - 1, -.8, "gld")
    s = Side(k, "b", *C, 1); vitr(s, 0, 10, 1, 12, 0, w=3.3); s.fill(0, 10, 0, 1, -1, 0, 3); flat(k, "alw", 57, 100, 69.4, 76, F[2] - 1.05, -1); flat(k, "alw", 47, 57, 64, 69.4, F[2] - 1.05); slab(k, 47, 57, 63, 69, F[2] - .2, "roof", "c_white"); b_ = Side(k, "f", *B, 1); band(b_, 0, 43, F[2] - 1.4, F[2] + .3, -1, .5, "alw", ends="lr")
    for x in (60, 72.3, 84.6, 97): k.log((x, 0, 74.4), (x, F[2] - 1, 74.4), 1.4, "c_white", n=14, ends=None); k.log((x, .9, 74.4), (x, 2.2, 74.4), 1.65, "grn", n=14, vox=False); k.log((x, 1, 48), (x, F[2] - 1, 48), 1.2, "c_white", n=12, ends=None)
    k.box((73.5, .5, 73.1), (53, 1, 7.6), "plaza", skip="d", t=1.); k.box((73.5, .25, 78.4), (53, .5, 3), "slabs", skip="d", t=1.); s = Side(k, "f", 50, 78, 0, 69.8, 1); canopy(s, 0, 28, 10.8, 12, "alw", h=1, lamps=5); tub(k, 8, 44, 74, 77, 0, 1.8, "c_white"); tub(k, 86, 98, 80.4, 83, 0, 1.6, "c_white")
    # внутри
    hole = well(k, 18, 24, F, top="alw"); lifts(k, 30, 26, 2, F)
    for j, y in enumerate(F):
        m = "roof" if j == 16 else "plaza" if j == 0 else "floor" if j < 3 else "c_grey"; slab(k, 7, 46, 10, 70, y, m, "c_white", [hole] if j else [])
        if j <= 13: slab(k, 57, 99, 15, 69 if j < 2 else 75, y, "roof" if j == 13 else m, "c_white", [(57, 99, 36, 69)] if j == 1 else [])
        if j < 14: slab(k, 46, 57, 17, 40 if j else 69, y, m)
    slab(k, 46, 57, 17, 63, TC + 1, "roof"); [k.box((52, y + 3.4, 40), (10, .3, .3), "c_silver", vox=False) for y in F[2:14:2]]
    rooms(k, 7, 45, 46, F, 3); rooms(k, 59, 99, 44, F[2:14], 6); lights(k, (64, 78, 92), (22, 32), 11); lights(k, (64, 78, 92), (45, 58), 22, 6); lights(k, (14, 26, 38), (52, 62), 11); barrier(k, [(58, 36), (98, 36)], F[1]); desk_big(k, 74, 40, 1, 18, "c_white"); sofa(k, 92, 54, 1, -90, "c_green", 8); sofa(k, 85, 54, 1, 90, "c_green", 8); crowd(k, 7, 45, 48, 70, 1, 3, 4); crowd(k, 60, 98, 46, 74, F[2], 4, 4); tree(k, 96, 44, 1, 13, 3); tree(k, 52, 30, 1, 13, 8); [k.box((x, 2.8, 47), (.6, 3.6, 4), "c_silver", vox=False, skip="d") for x in (62, 64.6, 67.2)]
    # крыши
    rail(k, *B, TB + 1.6, "fbr", 2.4, -.4); garden(k, 60, 97, 66, 74, TB, 5, 3); garden(k, 90, 97, 20, 60, TB, 8, 3); bench(k, 70, 62, TB); bench(k, 84, 40, TB, 90); k.box((68, TB + 4, 26), (18, 8, 14), "ald", skip="d", t=1.); chill(k, 68, 26, TB + 8, 14, 6, 4)
    louvre(k, 28, 45, 12, 44, T, 7); chill(k, 36.5, 18, T, 14); chill(k, 36.5, 28, T, 14); mast(k, 10, 14, T, 14); dish(k, 12, 50, T, 2)
    k.mass = [(A[0], 0, A[2], A[1], T + 3, A[3]), (A[0], T + 3.5, 40, A[1], T + 7.5, A[3]), (A[0], T + 8, 62, A[1], 189, A[3]), (B[0], 0, B[2], B[1], TB + 1.6, B[3]), (C[0] + .5, 0, C[2], C[1] - .5, TC + 1.4, C[3])]

@model(104, 192, 84, 3)
def bc(k, i): lean(k); (bc_bashnya, bc_korobki, bc_plastiny)[i](k)


# ---------- гостиница ----------
FH_ = [1 + FH * j for j in range(15)]  # 14 этажей, крыша на 155
def balk(s, a, b, y, dep=3.6, m="c_white", rm="glass", cap="c_silver", h=3.4, mid=True):
    """балкончик в несколько граней: плита, экран, поручень; mid: перегородка посередине, когда он на два номера"""
    s.box(a, b, y - .8, y, 0, dep, m, skip="blr"); s.fill(a, b, y - 1, y, 0, dep, 3); d = dep - .2; e = .15; s.quad(a + e, b - e, y, y + h, d, rm); s.quad(a + e, b - e, y, y + h, d - .1, rm, back=True); s.box(a + .05, b - .05, y + h, y + h + .25, d - .2, d + .1, cap, vox=False, skip="blrd")
    for u, n in ((a + e, -s.u3), (b - e, s.u3)): s.k.face(rm, [s.at(u, y - .8, 0), s.at(u, y - .8, d), s.at(u, y + h, d), s.at(u, y + h, 0)], n, 1.); s.fill(u - .4, u + .4, y, y + 3, 0, dep, 7)
    s.fill(a, b, y, y + 3, dep - 1, dep, 7); u = (a + b) / 2; [s.k.face("c_silver", [s.at(u, y, 0), s.at(u, y, dep - .5), s.at(u, y + 6.6, dep - .5), s.at(u, y + 6.6, 0)], s.u3 * q, 1.) for q in ((1, -1) if mid else ())]
def bays(s, u0, u1, C, Fs, m, pic, m2=None, deep=1.4, top=8.6, lint="c_dark", lo=.1):
    """ровная сетка окон во всю высоту стены: сплошные простенки, перемычки чуть глубже, стекло утоплено. C столбцы, Fs полы этажей (последний верх)"""
    y0, y1 = Fs[0], Fs[-1]; s.fill(u0, u1, y0, y1, -2, 0, MAT[m][2]); E = [u0] + [q for c in C for q in c] + [u1]
    for a, b in zip(E[::2], E[1::2]):
        if SKIN.get(m) == "stucco": s.k.face(m, [s.at(a, y0, 0), s.at(b, y0, 0), s.at(b, y1, 0), s.at(a, y1, 0)], s.n, 1., st=[(y, (u - a) * min(1, 9.6 / (b - a)) + .2) for u, y in ((a, y0), (b, y0), (b, y1), (a, y1))])  # гладкая штукатурка: одна полоса на весь простенок
        else: s.quad(a, b, y0, y1, 0, m)
        [s.k.face(m2 or m, [s.at(u, y0, 0), s.at(u, y0, -deep), s.at(u, y1, -deep), s.at(u, y1, 0)], n, .9, st=[(0, 0), (deep, 0), (deep, 9), (0, 9)]) for u, n in ((a, -s.u3), (b, s.u3)) if u0 + .1 < u < u1 - .1]
    for i, (a, b) in enumerate(C):
        for j, (f, g) in enumerate(zip(Fs, Fs[1:])): s.pic(a, b, f + lo, f + top, -deep, pic(i, j)); s.fill(a, b, f + max(lo, 0), f + top, -2, 0, 0); s.fill(a, b, f + max(lo, 0), f + top, -2, -1, 7)
    for f in Fs[:-1]: s.box(C[0][0], C[-1][1], f + top, f + FH + min(0, lo), -deep, -.3, lint, vox=False, skip="blru" if lo < .5 else "blr", t=1.)
    s.quad(u0 + 2.1, u1 - 2.1, y0, y1, -2, "c_beige", .85, back=True)
    if lo > .5: [s.box(C[0][0], C[-1][1], f, f + lo, -deep, -.3, lint, vox=False, skip="blrd", t=1.) for f in Fs[:-1]]
def table(k, x, z, y, m="c_white"):
    k.log((x, y + 2.5, z), (x, y + 2.75, z), 1.7, m, n=8, vox=False, ends=None); k.face(m, [(x + 1.7 * math.cos(e * .785), y + 2.7, z - 1.7 * math.sin(e * .785)) for e in range(8)], UP, 1.1); k.box((x, y + 1.25, z), (.35, 2.5, .35), "c_dark", vox=False, skip="udb"); [k.box((x + e, y + 1.3, z), (1.5, 2.6, 1.6), "c_brown", vox=False, skip="d") for e in (-2.9, 2.9)]
def umbrella(k, x, z, y, m="c_red", r=3.6): k.log((x, y, z), (x, y + 7, z), .14, "c_steel", n=4, vox=False, ends=None); k.log((x, y + 5.7, z), (x, y + 7.4, z), r, m, n=8, r2=.15, vox=False)
def sign(k, x0, x1, z0, z1, y0, y1, lamp="lampY", step=11, frame="c_dark", sides="flr"):
    """светящийся короб без надписи: тёмная рама, светлые поля, поделённые перемычками"""
    k.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), frame, t=1.); n = round((y1 - y0) / step)
    for g in sides:
        s = Side(k, g, x0, x1, z0, z1); e = .35
        for i in range(n): a = y0 + (y1 - y0) * i / n + .5; s.quad(e, s.L - e, a, y0 + (y1 - y0) * (i + 1) / n - .5, .05, lamp)
def awning(k, x0, x1, z, y, m="c_red", dep=4): k.prism([(z, y), (z + dep, y - 1.8), (z + dep, y - 2.8), (z + dep - .1, y - 2.8), (z, y - .4)], x0, x1, m, vox=False, t=1.)
def porch(k, x0, x1, z0, z1, y, X, m="alw", soffit="c_wood", h=2.2, cz=1.6, col="trv"):
    """навес для машин: толстая плита на колоннах, деревянный низ с огнями, светлая кромка"""
    k.box(((x0 + x1) / 2, y + h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0), m, skip="d", t=1., uv0=(0, y + h)); flat(k, soffit, x0, x1, z0, z1, y - .02, -1)
    for g in "flr": s = Side(k, g, x0, x1, z0, z1); s.quad(0, s.L, y + .25, y + .6, .06, "lampY")
    for z in (z0 + 3, (z0 + z1) / 2, z1 - 4): [flat(k, "lampY", a - .8, a + .8, z - .25, z + .25, y - .08, -1) for a in np.arange(x0 + 5, x1 - 2, 9)]
    for i in range(1, 6): q = x0 + (x1 - x0) * i / 6; flat(k, "c_brown", q - .12, q + .12, z0, z1, y - .05, -1)
    for x in X: k.box((x, y / 2, z1 - cz), (2, y, 2), col, skip="ud", t=1.); k.box((x, .8, z1 - cz), (2.5, 1.6, 2.5), "grn", vox=False, skip="d", t=1.)
def tables(k, x0, x1, z0, z1, y, seed=0, n=6, m="c_white"):
    r = random.Random(seed); P = [(x, z) for x in np.arange(x0 + 4, x1 - 3, 8) for z in np.arange(z0 + 4, z1 - 3, 8)]; [table(k, x, z, y, m) for x, z in r.sample(P, min(n, len(P)))]
def bed(k, x, z, y): k.box((x, y + .9, z), (5, 1.4, 6.4), "c_beige", vox=False, skip="d"); k.box((x, y + 1.7, z + .8), (5.1, .3, 4.6), "c_red", vox=False, skip="db"); k.box((x, y + 1.8, z - 2.4), (4, .5, 1.4), "c_white", vox=False, skip="db"); k.fill(np.array((x, y + 1, z)), np.array((2.4, .9, 3)), np.eye(3), 5)
def nomera(k, x0, x1, z, F, n, seed=0, far=6, beds=1, walls=1):
    """коридор вдоль номеров и перегородки между ними, на нижнем жилом этаже кровати"""
    w = (x1 - x0) / n; r = random.Random(seed)
    for j, (a, b) in enumerate(zip(F, F[1:])):
        c = w * r.randrange(1, n - 1) + 1.5; partition(k, (x0, z), (x1, z), a, b - 1, "iny", door=(c, c + 5), m2="inw"); [partition(k, (x0 + w * i, z + .5), (x0 + w * i, z + far), a, b - 1, "inw") for i in r.sample(range(1, n), walls)]
        if j < beds: [bed(k, x0 + w * i + w / 2, z + 5, a) for i in range(j, n, 3)]
def cornice(k, X, y, h, d, m, inner="cnd"):
    """широкая плита по верху стены"""
    for g in "fblr": s = Side(k, g, *X, 1); band(s, -d, s.L + d, y - .4, y + h, -2, d, m); s.quad(0, s.L, y, y + h, -2, inner, back=True); s.box(-d, s.L + d, y + h, y + h + .3, -2.1, d + .2, "c_silver", vox=False, skip="d")
def low_sides(k, P, y1, m, doors, W=("wdark", "wtallb", "wdark"), plinth="grn"):
    """боковые и задняя стены стилобата с окнами и служебными входами. doors {стена: (от, до)}"""
    for g, bk in doors.items():
        s = Side(k, g, *P, 1)
        for a, c in ((0, bk[0]), (bk[1], s.L)) if bk else ((0, s.L),): s.windows(a, c, 0, y1, m, cells(a, c, 8, 9), [(2.6, 9.6), (13.6, 21)], lambda i, j: W[(i + j) % 3], deep=1.2); s.box(a, c, 0, 1.6, -.5, .35, plinth, vox=False, skip="b", t=1.)
        bk and back(s, *bk, y1, m)

def zal(k, x0, x1, z0, z1, y, rows=4, sg=1, m="c_blue"):
    """зал собраний: сцена с экраном у стены и ряды кресел. sg 1: сцена слева, -1: справа"""
    X = lambda a, b: ((x0 + (a + b) / 2) if sg > 0 else (x1 - (a + b) / 2)); c = (z0 + z1) / 2; w = z1 - z0; k.box((X(0, 5), y + .5, c), (5, 1, w * .8), "c_wood", skip="d", t=1.); k.box((X(.3, .6), y + 5.6, c), (.3, 5.4, w * .56), "c_white", vox=False, skip="d", t=1.15); k.box((X(3, 4.4), y + 2.6, c + w * .3), (1.4, 3.2, 2), "c_brown", vox=False, skip="d")
    for i in range(rows):
        q = 10 + i * 5; b0, b1 = X(q, q), X(q + 2.2, q + 2.2); n = np.array((sg, 0, 0.))
        for a, b in ((z0 + .8, c - 1.6), (c + 1.6, z1 - .8)):
            u = (b - a) / 4; k.fill(np.array(((b0 + b1) / 2, y + 1, (a + b) / 2)), np.array((1, 1, (b - a) / 2)), np.eye(3), 5); k.box(((b0 + b1) / 2, y + .8, (a + b) / 2), (.3, 1.6, b - a - 1), "c_dark", vox=False, skip="udbf")
            for e in range(4):
                p, v = a + u * e + .3, a + u * (e + 1) - .3; k.face(m, [(b0, y + 1.7, p), (b1, y + 1.5, p), (b1, y + 1.5, v), (b0, y + 1.7, v)], UP, 1.1)
                for d_, t in ((0, 1.1), (.3, .8)): k.face(m, [(b1 + sg * d_, y + 1.4, p), (b1 + sg * (d_ + .5), y + 4.4, p + .2), (b1 + sg * (d_ + .5), y + 4.4, v - .2), (b1 + sg * d_, y + 1.4, v)], n * (1 if d_ else -1), t)
def pereg(k, x, z, y, L=12):
    """стол переговоров: длинная крышка, опора, лавки кресел с двух сторон"""
    k.box((x, y + 2.6, z), (L, .3, 4), "c_wood", vox=False, t=1.); k.box((x, y + 1.2, z), (L * .6, 2.4, 1.2), "c_dark", vox=False, skip="ud"); [k.box((x + L * e, y + 1.6, z + sg * 3.4), (2, 3.2, 1.8), "c_dark", vox=False, skip="d") for e in (-.25, .25) for sg in (-1, 1)]; k.fill(np.array((x, y + 1, z)), np.array((L / 2, 1, 1.6)), np.eye(3), 5)

def ot_belaya(k):
    """белая пластина с ровной сеткой номеров, стеклянные балкончики, травертиновый стилобат"""
    F = FH_; T = F[14]; F2 = F[2]; X = (14, 126, 9, 37); P = (4, 136, 5, 41); n = 12; w = 112 / n; r = random.Random(3); W = ("wtall", "wtallb", "wtall", "w2c", "wdark", "wtall", "w2lit"); TT = F[13]; pc = lambda i, j: W[r.randrange(7)]
    C = [(w * i + (1.5 if i % 2 else 2), w * i + w - (2 if i % 2 else 1.5)) for i in range(n)]; f = Side(k, "f", *X, 1); b = Side(k, "b", *X, 1)
    bays(f, 0, 112, C, F[2:14], "stw", pc, "c_brown", lint="stw"); [balk(f, C[i][0] - .6, C[i + 1][1] + .6, y) for y in F[2:13] for i in range(0, n, 2)]
    for u0, u1, c in ((0, 42, C[:4]), (70, 112, C[8:])): bays(b, u0, u1, [(p + (1 if i == 0 else 0), q) for i, (p, q) in enumerate(c)], F[2:14], "stw", pc, lint="stt", lo=2.6)
    b.windows(42, 70, F2, TT, "stt", [(53, 59)], [(y + 3, y + 9) for y in F[2:13]], "wstair", deep=1); fins(b, [42, 70], F2, TT, 0, .8, .8, "c_silver")
    for g in "lr":
        s = Side(k, g, *X, 1); bays(s, 0, 28, [(11.5, 16.5)], F[2:14], "stw", lambda i, j: ("wdark", "w2c")[j % 2], "c_dark", lint="stt", lo=2); fins(s, [9.5, 18.5], F2, TT, 0, .9, .8, "c_dark")
    # верхний этаж: стеклянный ресторан под широким карнизом
    for g in "fblr": s = Side(k, g, *X, 1); skin(s, 0, s.L, TT, T, "glass", "gla", fin=.5, step=8, cap=0); s.box(-1.6, s.L + 1.6, TT - .5, TT + .6, -.2, 1.6, "alw", skip="b", t=1.)
    cornice(k, X, T, 2.4, 2.4, "alw"); sign(k, 14, 17, 37, 41.6, 78, 150)
    # стилобат
    p = Side(k, "f", *P, 1); d0, d1 = 40, 92
    for a, c in ((0, d0), (d1, 132)): vitr(p, a, c, 1.6, 11.4, -1, w=6.5, rows=(8.6,), v=(-2, -1), m="c_brown"); p.box(a, c, 0, 1.6, -2, 0, "grn", skip="b", t=1.); skin(p, a, c, 12, F2, "ribs", "gla", "trv", step=8, rib=1.6, fm="ald"); p.box(a, c, 11.2, 12.4, -2, .4, "trv", skip="b", t=1.); [p.box(u - 1, u + 1, 0, 12, -2, -.05, "trv", skip="bdu", t=1.) for u in steps_(a + 1, c - 1, 10)]
    low_sides(k, P, F2, "trv", {"l": None, "r": (8, 20), "b": (16, 28)})
    for g in "fblr": s = Side(k, g, *P, 1); band(s, 0, s.L, F2 - .8, F2 + 2, -1.6, .5, "trv"); s.quad(0, s.L, F2, F2 + 2, -1.7, "cnd", back=True)
    entry(k, 44, 96, 36, 41, F2, "trv", 62, 75); porch(k, 38, 102, 41, 59.6, 13, (41, 60, 80, 99), cz=1.3); [tub(k, a, c, 57.3, 59.5, 0, 1.6, "cnd", tall=1.8) for a, c in ((44, 57), (83, 96))]; [k.log((x, 1, 40.2), (x, 3.4, 40.2), .3, "c_silver", n=6, vox=False) for x in (47, 53, 87, 94)]
    # веранда ресторана
    k.box((20, .25, 47), (32, .5, 11), "slabs", skip="d", t=1.); [awning(k, a, a + 9, 41, 11.4, "c_red") for a in (5.5, 15.5, 25.5)]; [table(k, x, z, .5) for x, z in ((9, 48), (18, 49), (27, 47.5))]; umbrella(k, 9, 48, .5, "c_beige"); umbrella(k, 27, 47.5, .5, "c_beige"); tub(k, 5, 34, 53, 55, 0, 1.6, "c_white", back=False); tub(k, 106, 134, 42.6, 45.4, 0, 1.7, "cnd", back=False)
    # внутри
    hole = well(k, 50, 11, F, top="stw", flip=True); lifts(k, 66, 19, 2, F, m="trv")
    for j, y in enumerate(F):
        if j < 3: slab(k, 6, 134, 7, 39 if j else 35, y, "roof" if j == 2 else "plaza" if j == 0 else "floor", "c_white", ([hole] if j else []) + ([(44, 96, 29, 41)] if j == 1 else []))
        else: slab(k, 16, 124, 11, 35, y, "roof" if j == 14 else "c_brown", "c_white", [hole])
    flat(k, "floor", 16, 124, 28, 35, F2 + .05); nomera(k, 16, 47, 28.5, F[2:14], 3, 2); nomera(k, 84, 124, 28.5, F[2:14], 4, 3); desk_big(k, 88, 25, 1, 12, "trv", "c_wood"); sofa(k, 50, 32, 1, 90, "c_brown", 7); sofa(k, 57, 32, 1, -90, "c_brown", 7); tree(k, 92, 33, 1, 12, 2)
    [partition(k, (q, 7), (q, 39), 1, 11, "iny", door=(12, 17)) for q in (43, 97)]; tables(k, 7, 42, 8, 39, 1, 3, 4); k.box((14, 2.2, 10), (14, 4, 2.4), "c_wood", skip="d"); lights(k, (12, 24, 36), (16, 30), 11); lights(k, (52, 64, 76, 88), (31,), F2 - 1, 6); lights(k, (18, 32, 108, 122), (16, 30), F2 - 1); crowd(k, 98, 132, 10, 38, 1, 2, 2); barrier(k, [(44, 39), (44, 29), (96, 29), (96, 39)], F[1]); [partition(k, (q, 7), (q, 39), 12, 22, "inb", door=(d, d + 5)) for q, d in ((42, 14), (98, 14))]; zal(k, 6, 41, 9, 37, 12); [pereg(k, 117, z, 12, 16) for z in (15, 30)]
    # крыши
    [tub(k, a, c, 38.2, 40.2, F2, 1, "cnd", step=3) for a, c in ((18, 42), (100, 122))]; roofplay(k, 84, 120, 13, 34, T, 7.4); mast(k, 20, 14, T, 10); [k.box((q, T + .9, 28), (3.4, 1.8, 3.4), "c_silver", skip="d") for q in (24, 72)]
    k.mass = [(P[0], 0, P[2], P[1], F2 + 2, P[3]), (X[0], F2 + 2.5, X[2], X[1], T + 2.4, X[3]), (38, 13, 41.5, 102, 15.2, 59.4), (14, 78, 37.5, 17, 150, 41.6), (84, T + 2.9, 13, 120, T + 7.4, 34)]
def entry(k, x0, x1, zi, z1, top, m, xs, xd):
    """вход в гостиницу: стекло в два этажа в глубине ниши, вращающаяся дверь xs и открытый проём xd"""
    s = Side(k, "f", x0, x1, 0, zi, 1); d = z1 - zi; vitr(s, 0, x1 - x0, 1, top - 1, 0, door=(xd - x0, xd - x0 + 6), w=4, rows=(10.4, 12.2), m="c_brown"); s.fill(0, x1 - x0, 0, 1, -1, d, 3); spin(k, xs, zi + .4, 1); c = (x0 + x1) / 2; k.box((c, .5, zi + d / 2 + .1), (x1 - x0, 1, d), "plaza", skip="d", t=1.); flat(k, "alw", x0, x1, zi, z1, top - 1.05, -1); k.fill(np.array((c, top - .5, zi + d / 2)), np.array(((x1 - x0) / 2, .5, d / 2)), np.eye(3), 3)
    for a, b in (((x0 + .02, z1), (x0 + .02, zi)), ((x1 - .02, zi), (x1 - .02, z1))): Seg(k, a, b).wall(0, d, 0, top, m, 1, None)

def ot_soty(k):
    """белые соты лоджий, тёмный корпус пониже с террасой, между ними светящаяся вертикаль, стилобат из тёмного металла"""
    F = FH_; T = F[14]; TB = F[11]; F2 = F[2]; A = (8, 76, 8, 34); B = (82, 132, 11, 37); P = (4, 136, 5, 41); r = random.Random(8); W = ("wtall", "wtallb", "wtall", "w2c", "wdark", "wtall", "w2lit"); pc = lambda i, j: W[r.randrange(7)]
    # соты: стена номеров в глубине, полы и простенки выступают
    f = Side(k, "f", *A, 1); n = 7; w = 68 / n; C = [(w * i + 1.6, w * i + 7.4) for i in range(n)]; f.fill(0, 68, F2, T, -2, 0, 4)
    for y in F[2:14]:
        f.quad(0, 68, y, y + 10.2, 0, "stt" if (y // 11) % 3 else "sty"); f.quad(0, 68, y, y + 10, -2, "inw", .85, back=True)
        for i, (a, c) in enumerate(C): f.pic(a, c, y + .1, y + 8.4, .05, pc(i, 0)); f.fill(a, c, y, y + 8, -2, 0, 0); f.fill(a, c, y, y + 8, -2, -1, 7)
        f.box(-.6, 68.6, y - .8, y + .3, 0, 5, "c_white", vox=False, skip="b", t=1.); f.fill(0, 68, y - 1, y, 0, 5, 3); f.quad(0, 68, y + .3, y + 3.5, 4.6, "glass"); f.quad(0, 68, y + .3, y + 3.5, 4.5, "glass", back=True); f.box(0, 68, y + 3.5, y + 3.75, 4.4, 4.75, "c_silver", vox=False, skip="blrd"); f.fill(0, 68, y, y + 3, 4, 5, 7)
    for i in range(n + 1): u = w * i; f.box(u - .45, u + .45, F2, T, 0, 5.2, "c_white", vox=False, skip="bdu", t=1.); f.fill(max(0, u - .5), max(0, u - .5) + 1, F2, T, 0, 5, 3)
    b = Side(k, "b", *A, 1); bays(b, 0, 68, [(w * i + 2, w * i + 7.6) for i in range(n)], F[2:15], "stw", pc, lint="stt", lo=2.6)
    s = Side(k, "l", *A, 1); bays(s, 0, 26, [(10, 16)], F[2:15], "stw", lambda i, j: ("wdark", "w2c")[j % 2], lint="stt", lo=2); [s.box(0, 26, y - .5, y + .1, 0, .5, "c_white", vox=False, skip="b") for y in F[3:14]]
    s = Side(k, "r", *A, 1); s.wall(0, 26, TB, T, "stw"); s.wall(0, 4, F2, TB, "stw", 2)
    cornice(k, (A[0], A[1], A[2], A[3] + 4), T, 2, 1.4, "alw"); slab(k, A[0] + 1, A[1] - 1, A[3] - 2, A[3] + 4, T, "roof", "c_white")
    # тёмный корпус: ровные окна с французскими балкончиками
    f = Side(k, "f", *B, 1); C = [(10 * i + 2, 10 * i + 8) for i in range(5)]; bays(f, 0, 50, C, F[2:12], "fbd", pc, "c_dark", lint="ald")
    for j, y in enumerate(F[2:11]):
        for a, c in C[j % 2::2]: f.box(a - .4, c + .4, y - .5, y, 0, 1.5, "c_dark", vox=False, skip="blr"); f.box(a - .3, c + .3, y + 3.05, y + 3.35, 1.1, 1.4, "c_silver", vox=False, skip="lrdb"); [f.quad(a - .2, c + .2, y + e, y + e + .2, 1.3, "c_silver") for e in (1, 2)]; [f.quad(u - .1, u + .1, y, y + 3.1, 1.32, "c_silver") for u in (a - .1, c + .1)]
    b = Side(k, "b", *B, 1); bays(b, 0, 50, [(10 * i + 2.4, 10 * i + 7.6) for i in range(5)], F[2:12], "std", pc, "c_dark", lint="ald", lo=2.6)
    s = Side(k, "r", *B, 1); bays(s, 0, 26, [(10, 16)], F[2:12], "fbd", pc, lint="ald", lo=2); fins(s, [8.8, 17.2], F2, TB, 0, .8, .6, "c_silver")
    s = Side(k, "l", *B, 1); s.wall(23, 26, F2, TB, "fbd", 2, None); s.wall(0, 1, F2, TB, "fbd", 2, None)
    for g in "fbr": s = Side(k, g, *B, 1); band(s, 0, s.L, TB - 1, TB + 1.4, -1.6, .5, "ald", ends="lr"); s.quad(0, s.L, TB, TB + 1.4, -1.7, "cnd", back=True)
    rail(k, *B, TB + 1.4, "fbr", 2.6, -.6)
    # связка корпусов и светящаяся вертикаль
    for g, z in (("f", 32), ("b", 13)): s = Side(k, g, 76, 82, 13, 32, 1); skin(s, 0, 6, F2, TB + 1, "glass", "gld", fin=0, cap=0)
    k.box((79, TB + 1.4, 22.5), (6, .8, 19), "ald", t=1.); k.box((79, 92, 35), (3.6, 140, 6), "ald", skip="d", t=1.); s = Side(k, "f", 77.2, 80.8, 32, 38); [s.quad(.7, 2.9, y + .4, y + 10.6, .06, "lampY") for y in F[2:14]]; s = Side(k, "l", 77.2, 80.8, 32, 38); [s.quad(.8, 5.2, y + .4, y + 10.6, .06, "lampY") for y in (T - 5, )]; k.box((79, 162.3, 35), (4.2, .6, 6.6), "c_silver", vox=False)
    # стилобат: стекло внизу, тёмный гофрированный верх
    p = Side(k, "f", *P, 1); d0, d1 = 54, 100
    for a, c in ((0, d0), (d1, 132)):
        vitr(p, a, c, 1.4, 11.4, -1, w=6.5, rows=(8.8,), v=(-2, -1)); p.box(a, c, 0, 1.4, -2, 0, "grn", skip="b", t=1.); [p.box(u - .8, u + .8, 0, 12, -2, -.1, "ald", skip="bdu", t=1.) for u in steps_(a + .8, c - .8, 13)]
        p.windows(a, c, 12, F2, "rbd", cells(a, c, 9, 4), [(14, 20.4)], lambda i, j: ("wdark", "wtallb")[i % 2], deep=1.3); p.box(a, c, 11.2, 12.2, -2, .5, "c_silver", skip="b", t=1.); [p.box(q - .3, e + .3, y, y + .35, 0, .7, "alr", vox=False, skip="b") for q, e in cells(a, c, 9, 4) for y in (13.7, 20.4)]
    low_sides(k, P, F2, "ald", {"l": None, "r": (8, 20), "b": (30, 42)})
    for g in "fblr": s = Side(k, g, *P, 1); band(s, 0, s.L, F2 - .8, F2 + 1.8, -1.6, .6, "alw"); s.quad(0, s.L, F2, F2 + 1.8, -1.7, "cnd", back=True)
    entry(k, 58, 104, 36, 41, F2, "alr", 72, 84)
    porch(k, 50, 112, 41, 59.7, 13, (), "ald", "c_wood", 1.8)
    for x in (55, 72, 90, 107):  # колонны раскосом
        k.box((x, 1, 58.3), (2.6, 2, 2.2), "grn", skip="d", t=1.); [k.beam((x, 2, 58.3), (x + e, 13, 58.3), 1.1, 1.1, "c_white") for e in (-3.4, 3.4)]; k.fill(np.array((x, 7, 58.3)), np.array((1, 6, 1.)), np.eye(3), 3)
    [k.log((x, 1, 40.2), (x, 3.4, 40.2), .3, "c_silver", n=6, vox=False) for x in (62, 101)]; tub(k, 6, 46, 43, 46, 0, 1.8, "c_white", back=False); k.box((125, .25, 47), (20, .5, 11), "slabs", skip="d", t=1.); [awning(k, a, a + 10, 41, 11.2, "c_orange") for a in (110, 122.5)]; [table(k, x, z, .5) for x, z in ((119, 48), (130, 49))]; umbrella(k, 119, 48, .5, "c_orange"); umbrella(k, 130, 49, .5, "c_orange"); tub(k, 116, 135, 53, 55, 0, 1.6, "c_white", back=False)
    # внутри
    hole = well(k, 52, 10, F, top="stw", flip=True); lifts(k, 86, 18, 2, F[:12], m="trv")
    for j, y in enumerate(F):
        if j < 3: slab(k, 6, 134, 7, 39 if j else 35, y, "roof" if j == 2 else "plaza" if j == 0 else "floor", "c_white", ([hole] if j else []) + ([(58, 104, 28, 41)] if j == 1 else [])); continue
        slab(k, 10, 74, 10, 32, y, "roof" if j == 14 else "c_brown", "c_white", [hole])
        if j <= 11: slab(k, 74, 84, 14, 31, y, "c_brown", "c_white"); slab(k, 84, 130, 13, 35, y, "floor" if j == 11 else "c_brown", "c_white")
    nomera(k, 10, 48, 27.5, F[2:14], 4, 2, 4); [partition(k, (84, 28.5), (120, 28.5), y, y + 10, "iny", m2="inw") for y in F[2:11]]; desk_big(k, 78, 24, 1, 10, "alr", "c_white"); sofa(k, 66, 32, 1, 180, "c_orange", 9); tree(k, 100, 33, 1, 12, 4); [partition(k, (q, 7), (q, 39), 1, 11, "iny", door=(24, 29)) for q in (49, 107)]
    tables(k, 108, 134, 8, 39, 1, 3, 2); k.box((124, 2.2, 10), (14, 4, 2.4), "c_wood", skip="d"); lights(k, (114, 126), (16, 30), 11); lights(k, (66, 80, 94), (31,), F2 - 1, 6); lights(k, (16, 34, 114, 126), (16, 30), F2 - 1); crowd(k, 7, 48, 10, 38, 1, 2, 2); barrier(k, [(58, 39), (58, 28), (104, 28), (104, 39)], F[1]); [partition(k, (q, 7), (q, 39), 12, 22, "ing", door=(d, d + 5)) for q, d in ((48, 14), (106, 14))]; zal(k, 107, 134, 9, 37, 12, 3, -1, "c_red"); [pereg(k, 26, z, 12, 18) for z in (15, 30)]
    # терраса бара и крыши
    k.box((95, TB + 4.4, 18), (22, 8.8, 11), "fbd", skip="d", t=1.); s = Side(k, "f", 84, 106, 12, 23.5); s.pic(8, 14, TB + .1, TB + 8, .06, "door3"); k.box((95, TB + 9.1, 19), (24, .7, 14), "alw", t=1.); [table(k, x, z, TB) for x, z in ((90, 30), (113, 28))]; umbrella(k, 113, 28, TB, "c_orange"); umbrella(k, 90, 30, TB, "c_orange"); tub(k, 119, 128, 13, 15.6, TB, 1.4, "c_white", step=3); tub(k, 126.4, 129, 18, 34, TB, 1.4, "c_white", step=3)
    roofplay(k, 12, 46, 11, 32, T, 7.4); mast(k, 70, 12, T, 9)
    [tub(k, a, c, 38.3, 40.2, F2, 1, "cnd", step=3) for a, c in ((86, 104), (112, 130))]
    k.mass = [(P[0], 0, P[2], P[1], F2 + 1.8, P[3]), (A[0], F2 + 2.3, A[2], A[1], T + 2, A[3] + 5), (B[0], F2 + 2.3, B[2], B[1], TB + 1.4, B[3]), (A[1] + .5, F2 + 2.3, 13, B[0] - .5, 162, 38), (50, 13, 41.5, 112, 14.8, 59.4), (12, T + 2.5, 11, 46, T + 7.4, 32)]

@model(140, 166, 60, 2)
def otel(k, i): lean(k); (ot_belaya, ot_soty)[i](k)
