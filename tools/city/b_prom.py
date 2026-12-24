"""Промзона: цех, склад, труба, градирня, контейнеры. Общие приёмы сверху, модели ниже"""
import ckit
from ckit import *
V = lambda *a: np.array(a, float)


# ---------- общие приёмы ----------
def prom(W, H, D, n=1):
    """как @model, но многоугольники режутся по кускам целиком, до деления на треугольники (граней на треть меньше), а грани внутри глухих коробок и стен выбрасываются.
    Для игры cpack.py просит куски по 16: тогда всё режется заново из тех же многоугольников"""
    def deco(f):
        def g(k, i):
            put, face, box, bake = k.put, k.face, k.box, k.bake; e = 1.2; G = [k.grid, 0]; calls = []; k.solid = []
            def cut(P, N, S):
                o = [[tuple(np.array(q, float) for q in v) for v in zip(P, N, S)]]
                for a in range(3):
                    for c in range(G[0], (k.W, k.H, k.D)[a], G[0]):
                        r = []
                        for F in o: d = [v[0][a] - c for v in F]; r += [F] if min(d) > -e or max(d) < e else [q for q in (ckit._clip(F, lambda v: v[0][a], c, s) for s in (1, -1)) if len(q) > 2]
                        o = r
                return [[list(q) for q in zip(*F)] for F in o]
            def pt(m, P, N, t, ST): [put(m, p, n_, t, [tuple(q) for q in s]) for p, n_, s in cut(P, N, ST)]
            def pc(m, P, N, t, uv): [face(m, p, n_, t, uv=[tuple(q) for q in s]) for p, n_, s in cut(P, N, uv)]
            def rec(fn, *a): calls.append((fn, a)); fn(*a)
            def fc(m, P, N, t, uv=None, st=None): face(m, P, N, t, uv, st) if m in SKIN else rec(pc, m, P, N if isinstance(N, list) else [N] * len(P), t, uv or [(0., 0.)] * len(P))
            def bx(c, size, m, r=None, *a, **q):
                if m != "glass" and min(size) > .3: k.solid.append((np.array(c, float), r, np.array(size, float) / 2))
                return box(c, size, m, r, *a, **q)
            def bk(cut=None, ao=18):
                c = k.grid if cut is None else cut
                if c and c != G[0] and len(k.tri) == G[1]:
                    G[0] = c; k.tri = []
                    for fn, a in calls: fn(*a)
                    hide(k); G[1] = len(k.tri)
                return bake(cut, ao)
            k.put, k.face, k.box, k.bake = lambda *a: rec(pt, *a), fc, bx, bk; f(k, i); hide(k); G[1] = len(k.tri)
        g.__name__ = f.__name__; return model(W, H, D, n)(g)
    return deco


def solid(k, a, b): a, b = np.minimum(a, b), np.maximum(a, b); k.solid.append(((a + b) / 2, None, (b - a) / 2))
def hide(k):
    """убрать грани, которые целиком прижаты к глухой коробке или стене либо лежат в ней, и низ у самой земли: их никто не увидит"""
    P = np.array([q[1] for q in k.tri], float); N = np.array([np.sum(q[2], 0) for q in k.tri], float); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n[(n * N).sum(1) < 0] *= -1
    Q = P + n[:, None] * .05; lo, hi = Q.min(1), Q.max(1); off = (n[:, 1] < -.9) & (P[..., 1].max(1) < .06)
    for c, M, h in k.solid:
        e = h if M is None else np.abs(M) @ h; j = np.flatnonzero((lo >= c - e - .002).all(1) & (hi <= c + e + .002).all(1))
        if len(j): off[j] |= True if M is None else (np.abs((Q[j] - c) @ M) <= h + .002).all((1, 2))
    k.tri = [q for q, o in zip(k.tri, off) if not o]


def lat(w, a, b, c, d, deep, fr="c_dark", s=2.2, seed=0, back=None, edge=True):
    """заводское окно: стекло, частый переплёт, несколько чужих и выбитых стёкол. back: глубина внутренней стороны"""
    r = random.Random(seed); n, q = max(1, round((b - a) / s)), max(1, round((d - c) / s)); X = [a + (b - a) * i / n for i in range(n + 1)]; Y = [c + (d - c) * i / q for i in range(q + 1)]
    w.pic(a, b, c, d, -deep, "wdark")
    for _ in range(int(n * q * (.11 if s < 4 else .06))): i, j = r.randrange(n), r.randrange(q); w.quad(X[i], X[i + 1], Y[j], Y[j + 1], -deep + .05, *r.choice((("c_glass", 1.9), ("c_steel", .8), ("c_steel", 1.1), ("c_black", 1.), ("c_glass", 1.4))))
    H = lambda f, y, h, d_: w.quad(a, b, y - h, y + h, d_, f); G = lambda f, x, h, d_: w.quad(x - h, x + h, c, d, d_, f)
    for i in range(1, n): G(fr, X[i], .1 if i % 2 else .2, -deep + .12)
    for j in range(1, q): H(fr, Y[j], .1 if j % 3 else .24, -deep + .14)
    for u0, u1, y0, y1 in () if not edge else ((a, a + .35, c, d), (b - .35, b, c, d), (a, b, c, c + .35), (a, b, d - .35, d)): w.quad(u0, u1, y0, y1, -deep + .16, fr)
    if back:
        w.quad(a, b, c, d, -back, "c_silver", 1.1, back=True)
        for x in X[2:-1:3]: w.quad(x - .16, x + .16, c, d, -back - .06, fr, back=True)
        for y in Y[2:-1:3]: w.quad(a, b, y - .16, y + .16, -back - .07, fr, back=True)


def wall(w, u0, u1, y0, y1, m, holes=(), inner="inw", th=2, rev=None, t=1., deep=1., fr="c_dark", s=2.2, vm=None, low=0, edge=True):
    """стена с проёмами с обеих сторон. holes: (u от, до, y от, до, чем занят): None насквозь, "lat" заводское окно, иначе имя ячейки PIC. low: ниже этой высоты снаружи закрыто цоколем"""
    w.fill(u0, u1, y0, y1, -th, 0, vm or MAT[m][2]); U = sorted({u0, u1, *(q for h in holes for q in h[:2])}); rev = rev or m
    for a, b in zip(U, U[1:]):
        e = y0
        for c, d in sorted((h[2], h[3]) for h in holes if h[0] < b - .01 and h[1] > a + .01) + [(y1, y1)]:
            w.quad(a, b, max(e, low), c, 0, m, t); inner and c - e > .05 and solid(w.k, w.at(a, e, -th), w.at(b, c, 0))
            if isinstance(inner, tuple): [w.quad(a, b, p, q, -th, mm, .95, back=True) for p, q, mm in ((e, min(c, inner[2]), inner[0]), (max(e, inner[2]), c, inner[1]))]
            elif inner and c - e > .05: w.k.face(inner, [w.at(b, e, -th), w.at(a, e, -th), w.at(a, c, -th), w.at(b, c, -th)], -w.n, .9, st=[(b, -e), (a, -e), (a, -c), (b, -c)] if b - a > c - e else [(e, b), (e, a), (c, a), (c, b)])
            e = d
    for i, (a, b, c, d, p) in enumerate(holes):
        w.fill(a, b, c, d, -th, 0, 0); dd = deep if p else th; p and w.fill(a, b, c, d, -th, 1 - th, 7); up = V(0, 1, 0)
        for e, f in ((0, -dd),):
            for P, n in (([(a, c), (a, d)], w.u3), ([(b, c), (b, d)], -w.u3), ([(a, c), (b, c)], up), ([(a, d), (b, d)], -up)): (g, h), (j, l) = P; q = math.dist(*P); w.k.face("cnd" if n is up and not p else rev, [w.at(g, h, e), w.at(j, l, e), w.at(j, l, f), w.at(g, h, f)], n, .88, st=[(0, 0), (q, 0), (q, dd), (0, dd)])
        if p == "lat": lat(w, a, b, c, d, deep, fr, s, seed=int(a * 7 + c * 3 + w.L + ord(w.face)), back=th if inner else None, edge=edge)
        elif p: w.pic(a, b, c, d, -deep, p); inner and w.quad(a, b, c, d, -th, "c_silver", 1., back=True)


GL = {"0": "LRtb", "1": "R/", "2": ("t", "ru", "m", "ll", "b"), "3": "Rtmb", "4": ("lu", "m", "R"), "5": ("t", "lu", "m", "rl", "b"), "6": ("L", "t", "m", "b", "rl"), "7": "Rt", "8": "LRtmb", "9": ("t", "lu", "m", "R", "b"), "А": "LRtm", "В": "LRtmb", "Д": "Д", "Е": "Ltmb", "З": "Rtmb", "К": "LK", "Л": "RЛ", "Н": "LRm", "О": "LRtb", "П": "LRt", "Р": ("L", "t", "m", "ru"), "С": "Ltb", "Х": "X", "Ц": "LRbц", "Я": ("R", "t", "m", "lu", "я"), " ": ""}
def txt(w, s, u, y, h, d, m="c_white", th=None, wd=.62, gap=.26, t=1., back=False):
    """надпись из полос краски: середина u, низ y, высота букв h, d от стены"""
    f = th or h * .17; W_ = h * wd; x = u - (len(s) * W_ + (len(s) - 1) * h * gap) / 2
    for c in s:
        g = GL[c]; Q = lambda a, b, p, q: w.quad(x + a, x + b, y + p, y + q, d, m, t, back=back); l, r = (any(j in g for j in q) for q in (("L", "lu"), ("R", "ru")))
        def D(a, p, b, q): P = [w.at(x + e_, y + o, d) for e_, o in ((a - f * .6, p), (a + f * .6, p), (b + f * .6, q), (b - f * .6, q))]; w.k.face(m, P[::-1] if back else P, -w.n if back else w.n, t)
        for j in g:
            if j in "LR" and len(j) == 1: Q(*((0, f) if j == "L" else (W_ - f, W_)), 0, h)
            elif j in ("lu", "ru"): Q(*((0, f) if j == "lu" else (W_ - f, W_)), h / 2, h)
            elif j in ("ll", "rl"): Q(*((0, f) if j == "ll" else (W_ - f, W_)), 0, h / 2)
            elif j == "t": Q(f * l, W_ - f * r, h - f, h)
            elif j == "m": Q(f if "L" in g or "lu" in g else 0, W_ - f if "R" in g or "ru" in g and "rl" in g else W_, h / 2 - f / 2, h / 2 + f / 2)
            elif j == "b": Q(f if "L" in g else 0, W_ - f if "R" in g else W_, 0, f)
            elif j == "/": D(W_ * .3, h * .7, W_ - f * .5, h - f * .4)
            elif j == "K": D(f * 1.4, h * .47, W_ - f * .6, h); D(f * 1.4, h * .53, W_ - f * .6, 0)
            elif j == "X": D(f * .6, 0, W_ - f * .6, h); D(f * .6, h, W_ - f * .6, 0)
            elif j == "Л": D(f * .6, 0, W_ * .34, h); Q(W_ * .34, W_ - f, h - f, h)
            elif j == "ц": Q(W_ - f * .4, W_ + f * .6, -f * 1.1, f)
            elif j == "я": D(W_ * .55, h * .5, f * .6, 0)
            elif j == "Д": Q(W_ - f * 1.5, W_ - f * .5, f, h); Q(W_ * .36, W_ - f * 1.5, h - f, h); D(f * 1.1, f, W_ * .36, h); Q(-f * .2, W_ + f * .2, 0, f); [Q(a, a + f * .9, -f * .9, 0) for a in (-f * .2, W_ - f * .7)]
        x += W_ + h * gap
def board(w, u, y, W, H, s, h, bg="c_navy", fg="c_white", d=.6, fr="c_steel"):
    """щит с надписью"""
    w.box(u - W / 2, u + W / 2, y, y + H, 0, d, bg, vox=False, skip="b", t=1.); [w.box(*q, 0, d + .15, fr, vox=False, skip="b", t=1.) for q in ((u - W / 2 - .3, u + W / 2 + .3, y - .3, y), (u - W / 2 - .3, u + W / 2 + .3, y + H, y + H + .3))]; txt(w, s, u, y + (H - h) / 2, h, d + .1, fg)
def lamp(k, x, y, z, ax=0, L=6, up=2.):
    """подвесной светильник: лоток, светящийся низ, два троса"""
    s = lambda a, b, h: (a, h, b) if ax == 0 else (b, h, a); k.box((x, y, z), s(L, 1.3, .5), "c_dark", vox=False, skip="d"); k.box((x, y - .32, z), s(L - .3, .9, .2), "lampY", vox=False, skip="u")
    p = V(x, y + .2, z); k.beam(p, p + V(0, up, 0), .16, .16, "c_dark", vox=False, skip="lr")


def bands(w, u0, u1, y0, y1, d0, d1, m, gaps=(), **q):
    """пояс вдоль стены с разрывами под двери и ворота"""
    e = u0
    for a, b in sorted(gaps) + [(u1, u1)]:
        if a - e > .1: w.box(e, a, y0, y1, d0, d1, m, vox=False, skip="bd", **q)
        e = max(e, b)


def turn(k, cx, cz, prof, m, n=16, th=2, inner="cnd", vm=None, ph=0., t=1., rep=8, gap=(), off=13.7):
    """тело вращения с пустой серединой: prof [(y, радиус, материал выше этой точки или None)]. gap: какие грани (отрезок, сектор) не рисовать"""
    Y = [p[0] for p in prof]; Rr = [p[1] for p in prof]; d = np.hypot(k.c[0, :, :, 0] - cx, k.c[0, :, :, 2] - cz); C = [(math.cos(ph + 6.28319 * i / n), math.sin(ph + 6.28319 * i / n)) for i in range(n + 1)]; w = max(1, round(6.283 * max(Rr) / rep)) * rep / n
    for y in range(int(round(Y[0])), int(round(Y[-1]))): r = np.interp(y + .5, Y, Rr); k.v[y][(d <= r) & (d > r - th)] = vm or MAT[m][2]
    for e_, (p, q) in enumerate(zip(prof, prof[1:])):
        mm = (p[2] if len(p) > 2 else None) or m; h = STRIP[SKIN[mm]][2] if mm in SKIN else 1e9; ys = [p[0]] + [h * j for j in range(int(p[0] // h) + 1, int(q[0] // h) + 1) if p[0] + .3 < h * j < q[0] - .3] + [q[0]]; sl = (p[1] - q[1]) / max(.01, q[0] - p[0])
        for y0, y1 in zip(ys, ys[1:]):  # каждый ряд рисунка сдвинут по кругу, чтобы пятна не вставали столбом
            r0, r1 = (np.interp(y, (p[0], q[0]), (p[1], q[1])) for y in (y0, y1)); o = (y0 // h * off) % 32 if h < 99 else 0
            for i in range(n):
                if (e_, i) in gap: continue
                a, b = C[i], C[i + 1]; g = lambda e: [V(cx + a[0] * (r0 - e), y0, cz + a[1] * (r0 - e)), V(cx + b[0] * (r0 - e), y0, cz + b[1] * (r0 - e)), V(cx + b[0] * (r1 - e), y1, cz + b[1] * (r1 - e)), V(cx + a[0] * (r1 - e), y1, cz + a[1] * (r1 - e))]; N = [V(c[0], sl, c[1]) for c in (a, b, b, a)]; S = lambda f: [(o - i * w, f(y0)), (o - i * w - w, f(y0)), (o - i * w - w, f(y1)), (o - i * w, f(y1))]
                k.face(mm, g(0), N, t, st=S(lambda y: -y)); inner and q[0] - p[0] > .1 and k.face(inner, g(th), [-q_ for q_ in N], t * .8, st=S(lambda y: y1 - y))
    y, r = prof[-1][:2]
    if inner: [k.face(m, [V(cx + a[0] * r, y, cz + a[1] * r), V(cx + b[0] * r, y, cz + b[1] * r), V(cx + b[0] * (r - th), y, cz + b[1] * (r - th)), V(cx + a[0] * (r - th), y, cz + a[1] * (r - th))], V(0, 1, 0), t) for a, b in zip(C, C[1:])]


def pipe(k, P, r, m="c_silver", n=8, fl="c_dark", ring=True):
    """труба по точкам с фланцами у колен"""
    P = [V(*p) for p in P]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        x = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a); k.log(a - x * r * .8 * (i > 0), b + x * r * .8 * (i < len(P) - 2), r, m, n=n, ends=m, vox=False, wob=0)
        if ring: [k.log(a + x * q, a + x * (q + .5), r * 1.17, fl, n=n, ends=None, vox=False, wob=0) for q in ([r * 1.6] if L < 7 else [r * 1.6, L - r * 1.6 - .35]) + [L * j / (L // 32 + 1) for j in range(1, int(L // 32) + 1)]]


def rail(k, P, y, h=3.6, m="c_yellow"):
    """ограждение по точкам (x, z)"""
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); n = max(1, round(L / 5))
        for q in (h, h * .52): k.beam((a[0], y + q, a[1]), (b[0], y + q, b[1]), .2, .2, m, vox=False)
        for i in range(n + 1): f = i / n; k.box((a[0] + (b[0] - a[0]) * f, y + h / 2, a[1] + (b[1] - a[1]) * f), (.22, h, .22), m, vox=False, skip="ud")


class Lean:
    """круглая стена с переменным радиусом rf(y): те же at, u3, n, что у Side, только плоскость касается круга под углом ang (градусы, 90 смотрит на нас)"""
    def __init__(s, k, cx, cz, ang, rf): a = math.radians(ang); s.k, s.rf, s.c = k, rf, (cx, cz); s.n = V(math.cos(a), 0, math.sin(a)); s.u3 = V(s.n[2], 0, -s.n[0])
    def at(s, u, y, d=0.): return V(s.c[0], y, s.c[1]) + s.n * (s.rf(y) + d) + s.u3 * u
def bar(w, u0, u1, y0, y1, d0, d1, m, f="flr"):
    """брусок по стене из нужных граней: f наружу, l r бока, u верх, d низ, b к стене"""
    A = lambda u, y, d: w.at(u, y, d)
    for c in f: P, n = dict(f=([(u0, y0, d1), (u1, y0, d1), (u1, y1, d1), (u0, y1, d1)], w.n), b=([(u0, y0, d0), (u1, y0, d0), (u1, y1, d0), (u0, y1, d0)], -w.n), l=([(u0, y0, d0), (u0, y0, d1), (u0, y1, d1), (u0, y1, d0)], -w.u3), r=([(u1, y0, d0), (u1, y0, d1), (u1, y1, d1), (u1, y1, d0)], w.u3), u=([(u0, y1, d0), (u1, y1, d0), (u1, y1, d1), (u0, y1, d1)], V(0, 1, 0)), d=([(u0, y0, d0), (u1, y0, d0), (u1, y0, d1), (u0, y0, d1)], V(0, -1, 0)))[c]; w.k.face(m, [A(*p) for p in P], n, 1.)
def ladder(w, u, y0, y1, d=1.2, m="c_steel", cage=True, step=2.2, hoop=8):
    """пожарная лестница на стене, с кольцами"""
    for q in (-1, 1): bar(w, u + q - .13, u + q + .13, y0, y1, d - .15, d + .15, m)
    for i in range(int((y1 - y0) / step)): y = y0 + .8 + i * step; bar(w, u - 1, u + 1, y, y + .25, d - .1, d + .1, m, "fu")
    for i in range(int((y1 - y0) / 11) + 1): y = y0 + 1 + i * 11; [bar(w, u + q - .1, u + q + .1, y, y + .25, -.3, d, m, "lru") for q in (-1, 1)]
    if cage:
        A = [(-1, 0), (-1.5, 1.4), (-.7, 2.7), (.7, 2.7), (1.5, 1.4), (1, 0)]; lo = min(y0 + 9, y1) if cage is True else y0 + cage
        for y in np.arange(lo, y1 + .1, hoop):
            for (a, b), (c, e) in zip(A, A[1:]): n = w.u3 * (e - b) - w.n * (c - a); P = [w.at(u + a, y, d + b), w.at(u + c, y, d + e), w.at(u + c, y + .4, d + e), w.at(u + a, y + .4, d + b)]; [w.k.face(m, P, n * q, 1.) for q in (1, -1)]
        for a, b in A[1:-1]: bar(w, u + a - .1, u + a + .1, lo, y1, d + b - .1, d + b + .1, m, "flr")


def stripes(w, u0, u1, y0, y1, d, n=None):
    """жёлто-чёрная полоса по стене"""
    L = max(u1 - u0, y1 - y0); n = n or max(2, int(L / 1.4)); h = u1 - u0 > y1 - y0
    for i in range(n): a, b = i / n, (i + 1) / n; w.quad(*((u0 + (u1 - u0) * a, u0 + (u1 - u0) * b, y0, y1) if h else (u0, u1, y0 + (y1 - y0) * a, y0 + (y1 - y0) * b)), d, "c_black" if i % 2 else "c_yellow")


def gate(w, a, b, y0, h, col="c_steel", fr="c_dark", slide=(1, 1), top=None):
    """рама распахнутых ворот, откатные створки по бокам, фонарь, козырёк"""
    H = y0 + h; W = b - a
    for u0, u1, c, d in ((a - .8, a + .12, y0, H + .8), (b - .12, b + .8, y0, H + .8), (a + .12, b - .12, H - .12, H + .8)): w.box(u0, u1, c, d, -.2, .7, fr, vox=False, skip="b")
    [stripes(w, u, u + .7, y0, y0 + 7, .75, 5) for u in (a - .75, b + .05)]
    w.box(a - W / 2 * slide[0] - 1, b + W / 2 * slide[1] + 1, H + 1, H + 1.7, 0, 2.6, fr, vox=False, skip="b")
    for sg, on in ((-1, slide[0]), (1, slide[1])):
        if not on: continue
        u0 = a - W / 2 - .6 if sg < 0 else b + .6; u1 = u0 + W / 2; w.box(u0, u1, y0 + .3, H + .8, 1.8, 2.2, col, vox=False, skip="bu")
        for c, d, e, f, sk in ((u0, u1, y0 + .3, y0 + 1.3, "blrd"), (u0, u1, H - .2, H + .8, "blru"), (u0, u1, y0 + h / 2, y0 + h / 2 + .8, "blr"), (u0, u0 + .8, y0 + .3, H + .8, "bud"), (u1 - .8, u1, y0 + .3, H + .8, "bud")): w.box(c, d, e, f, 2.2, 2.5, col, vox=False, skip=sk, t=.8)
        for e, f in ((y0 + 1.3, y0 + h / 2), (y0 + h / 2 + .8, H - .2)): w.k.face(col, [w.at(u0 + .8, e, 2.26), w.at(u0 + 1.7, e, 2.26), w.at(u1 - .8, f, 2.26), w.at(u1 - 1.7, f, 2.26)], w.n, .8)
    if top: w.box(a - 1.5, b + 1.5, H + 3, H + 3.5, 0, top, fr, vox=False); [w.k.beam(w.at(u, H + 6.5, .1), w.at(u, H + 3.4, top - .5), .2, .2, fr, vox=False) for u in (a - 1, b + 1)]
    m = (a + b) / 2; w.box(m - .9, m + .9, H + 2, H + 2.6, 0, 1.6, "c_dark", vox=False, skip="bd"); w.box(m - .7, m + .7, H + 1.85, H + 2, .3, 1.5, "lampY", vox=False, skip="u")


def door(w, a, y0, col="c_steel", wd=5, h=8, sg=-1, roof=True):
    """распахнутая дверь у проёма: рама, створка наружу, козырёк, лампа"""
    b, H = a + wd, y0 + h
    for u0, u1, c, d in ((a - .4, a + .12, y0, H + .4), (b - .12, b + .4, y0, H + .4), (a + .12, b - .12, H - .12, H + .4)): w.box(u0, u1, c, d, -.3, .35, "c_dark", vox=False, skip="b")
    u = a - .2 if sg < 0 else b + .2; w.k.beam(w.at(u, y0 + h / 2, .3), w.at(u + sg * 1.6, y0 + h / 2, wd * .72), .3, h - .3, col, vox=False)
    if roof: w.box(a - 1.2, b + 1.2, H + 1.4, H + 1.8, 0, 4, "c_dark", vox=False, skip="b"); w.box(a + wd / 2 - .6, a + wd / 2 + .6, H + 1.15, H + 1.4, .6, 1.4, "lampY", vox=False, skip="u")


def saw(k, ax, a0, a1, b0, b1, y, h, n, m, gm, sg=1, fr="c_dark", under="cnc", oy=1):
    """пила: n зубьев вдоль оси ax (0 это x, 2 это z) на отрезке a0..a1, поперёк b0..b1, от высоты y вверх на h. sg: куда смотрит стекло"""
    W = (a1 - a0) / n; p = (lambda a, q, b: V(a, q, b)) if ax == 0 else (lambda a, q, b: V(b, q, a)); L = math.hypot(W, h); e = .7; X = lambda s, c: (slice(int(s[0]), int(s[1])), slice(int(b0), int(b1)), c) if ax == 0 else (slice(int(s[0]), int(s[1])), c, slice(int(b0), int(b1)))
    N = p(-h * sg, W, 0) / L; O = []
    for i in range(n):
        l, g = (a0 + i * W, a0 + i * W + W)[::sg]; f = lambda a: y + .5 + h * (a - l) / (g - l); A, B = l, g + sg * e; s = [0, math.hypot(B - A, f(B) - f(A))]
        for q, nn, mm, t in ((0, N, m, 1.), (-.8, -N, under, .85)): k.face(mm, [p(A, f(A) + q, b0 - e), p(A, f(A) + q, b1 + e), p(B, f(B) + q, b1 + e), p(B, f(B) + q, b0 - e)], nn, t, st=[(b0, s[1]), (b1, s[1]), (b1, 0), (b0, 0)])
        for b, d in ((b0 - e, -1), (b1 + e, 1)): k.face(fr, [p(A, f(A) - 1.1, b), p(A, f(A) + .15, b), p(B, f(B) + .15, b), p(B, f(B) - 1.1, b)], p(0, 0, d), 1.)
        k.face(fr, [p(B, f(B) - 1.1, b0 - e), p(B, f(B) - 1.1, b1 + e), p(B, f(B) + .15, b1 + e), p(B, f(B) + .15, b0 - e)], p(sg, 0, 0), 1.)
        for b, d in ((b0, -1), (b1, 1)):  # треугольники торцов
            for q, dd, mm in ((b, d, gm), (b - 2 * d, -d, "inw")): k.face(mm, [p(l, y, q), p(g, y, q), p(g, y + h, q)], p(0, 0, dd), 1., st=[(l, oy - y), (g, oy - y), (g, oy - y - h)])
        lo, hi = int(round(min(l, g))), int(round(max(l, g)))
        for c in range(lo, hi):
            j = max(y + 1, int(f(c + .5) + .3)); k.v[X((j - 2, j), c)] = MAT[m][2]
            for b in (int(b0), int(b1) - 2): k.v[(slice(int(y), j - 1), slice(b, b + 2), c) if ax == 0 else (slice(int(y), j - 1), c, slice(b, b + 2))] = MAT[gm][2]
        F = {(0, 1): "r", (0, -1): "l", (2, 1): "f", (2, -1): "b"}[ax, sg]; w = Side(k, F, *((g, g, b0, b1) if ax == 0 else (b0, b1, g, g)), oy); M = round(w.L / 14); H = [(2 + (w.L - 4) * q / M + .5, 2 + (w.L - 4) * (q + 1) / M - .5, y + 2, y + h - 1, "lat") for q in range(M)]
        wall(w, 0, w.L, y, y + h, fr, H, inner=None, th=1, deep=.4, fr="c_silver", s=3.8, vm=8, edge=False); O.append((w, g))
        for a, b, mm, t in ((y - .3, y + 1.6, fr, 1.2), (y + 1.6, y + h + .6, "c_silver", 1.15)): w.quad(0, w.L, a, b, -1, mm, t, back=True)
        s_ = 1 if g > l else -1; F_ = lambda a, b, c, q, mm, t: k.face(mm, [p(a, f(a) + q, c), p(a, f(a) + q, c + b[1]), p(b[0], f(b[0]) + q, c + b[1]), p(b[0], f(b[0]) + q, c)], N, t); F_(l, (l + s_ * 1.8, b1 - b0 + .6), b0 - .3, .1, "c_steel", .8); r = random.Random(i * 7 + n); c = b0 + (b1 - b0) * r.uniform(.12, .3); a = l + s_ * W * r.uniform(.3, .5); F_(a, (a + s_ * W * .32, r.uniform(9, 15)), c, .08, {"rofl": "roof", "roof": "rofl", "sheet": "rbl"}[m], .9)
        a = l + (g - l) * (.42 if i % 2 else .62); q = p(a, f(a), b0 + (b1 - b0) * (.36, .74, .55)[i % 3]); k.log(q, q + V(0, 3, 0), 1.1, "c_silver", n=8, ends=None, vox=False, wob=0); k.log(q + V(0, 3, 0), q + V(0, 4.2, 0), 1.9, "c_steel", n=8, r2=.3, ends=None, vox=False, wob=0)
    return O


# ---------- станки, баки, кран ----------
def B(k, x, y, z, w, h, d, m, **q): k.box((x, y + h / 2, z), (w, h, d), m, skip=q.pop("skip", "blrud" if d < .25 else "d"), **q)
def slab(k, x0, x1, z0, z1, y, m="floor", under="inw", hole=None):
    """перекрытие как plate, но рисунок идёт вдоль z: у длинных узких корпусов меньше разрезов"""
    for a, b, c, d in [(x0, x1, z0, z1)] if not hole else ((x0, hole[0], z0, z1), (hole[1], x1, z0, z1), (hole[0], hole[1], z0, hole[2]), (hole[0], hole[1], hole[3], z1)):
        k.fill(V((a + b) / 2, y - .5, (c + d) / 2), V((b - a) / 2, .5, (d - c) / 2), np.eye(3), 3)
        solid(k, V(a, y - 1, c), V(b, y, d))
        for mm, yy, n, t in ((m, y, 1, 1.), (under, y - 1, -1, .85)): mm and k.face(mm, [(a, yy, d), (b, yy, d), (b, yy, c), (a, yy, c)], V(0, n, 0), t, st=[(d, a), (d, b), (c, b), (c, a)])
def lathe(k, x, z, m="c_green", y=1):
    """токарный станок вдоль x"""
    B(k, x - 3.5, y, z, 3, 2.4, 3, m); B(k, x + 3.5, y, z, 3, 2.4, 3, m); B(k, x, y + 2.2, z, 11, 1, 3.2, m); B(k, x - 3.8, y + 3.2, z, 3.4, 2.8, 3.2, m); B(k, x + 4.4, y + 3.2, z, 1.8, 1.8, 2, m, vox=False)
    k.log((x - 2.1, y + 4.6, z), (x - 1.2, y + 4.6, z), 1, "c_silver", ends="c_silver", vox=False, wob=0); k.log((x - 1.2, y + 4.6, z), (x + 3.5, y + 4.6, z), .35, "c_chrome", n=6, ends=None, vox=False); B(k, x + .8, y + 3.2, z + .5, 1.6, 1, 3, "c_dark", vox=False); B(k, x - 3.8, y + 4.4, z + 1.65, 1.6, 1, .1, "c_black", vox=False)
def press(k, x, z, m="c_blue", y=1, h=13):
    """пресс: станина, ползун, стол"""
    B(k, x, y, z, 8, 2.6, 6, m); [B(k, x + q * 3.2, y + 2.6, z, 1.6, h - 5.6, 4.4, m) for q in (-1, 1)]; B(k, x, y + h - 3, z, 8.6, 3.4, 5.2, m); B(k, x, y + h - 6.4, z, 4.4, 3.4, 3.6, "c_steel", vox=False); B(k, x, y + 2.6, z, 4.6, .8, 4.6, "c_silver", vox=False)
    k.log((x, y + h + .4, z), (x, y + h + 2, z), 1.5, "c_dark", n=8, ends="c_dark", vox=False, wob=0); B(k, x + 5.4, y, z + 2, 1, 4.6, 1.4, "c_beige", vox=False); [B(k, x + q * 3.2, y + 2.7, z + 2.25, 1.5, .5, .1, "c_yellow", vox=False) for q in (-1, 1)]
def cnc(k, x, z, m="c_white", y=1):
    """обрабатывающий центр"""
    B(k, x, y, z, 10, 8, 6, m); B(k, x - 1, y + 2.6, z + 3, 5.4, 4, .2, "c_glass", vox=False); B(k, x + 3.6, y + 3, z + 3.3, 1.6, 2.4, .7, "c_dark", vox=False); B(k, x, y, z + 3, 10, 1.2, .2, "c_steel", vox=False); B(k, x + 3.6, y + 4, z + 3.7, 1.2, 1, .1, "lampB", vox=False); B(k, x - 3, y + 8, z, 1, 1, 1, "lampY", vox=False)
def tank(k, x, z, r=4, h=15, m="c_silver", y=1, lid="c_steel"):
    """вертикальный бак с конусом"""
    [B(k, x + a * r * .62, y, z + b * r * .62, 1, 2, 1, "c_dark", skip="ud") for a in (-1, 1) for b in (-1, 1)]; k.log((x, y + 2, z), (x, y + h, z), r, m, n=11, ends=None, wob=0); k.log((x, y + h, z), (x, y + h + 1.8, z), r * 1.02, lid, n=11, r2=r * .2, ends=None, vox=False, wob=0)
    [k.log((x, y + 2 + (h - 2) * q, z), (x, y + 2.4 + (h - 2) * q, z), r * 1.03, lid, n=11, ends=None, vox=False, wob=0) for q in (.6,)]; k.beam((x + r * 1.02, y + h * .7, z), (x + r * 1.02 + .01, y, z), .5, .5, lid, vox=False, skip="lr"); k.box((x, y + h * .42, z + r * .98), (1.6, 1.6, .3), "c_dark", vox=False, skip="b")
def shelf(k, x, z, L, n=3, m="c_orange", y=1, dep=4, step=4.2, seed=0, ax=0, fill=.8):
    """стеллаж длиной L вдоль x (ax=0) или z (ax=2), n полок с коробками"""
    r = random.Random(seed); s = (lambda a, b: (a, b)) if ax == 0 else (lambda a, b: (b, a)); nb = max(1, round(L / 9)); W = L / nb; b_ = lambda a, yy, c, w, h, d, mm, **q: B(k, x + s(a, c)[0], yy, z + s(a, c)[1], s(w, d)[0], h, s(w, d)[1], mm, **q)
    for i in range(nb + 1):
        for c in (-1, 1): b_(-L / 2 + i * W, y, c * (dep / 2 - .2), .4, n * step + 1, .4, m, vox=False)
        k.fill(V(x + s(-L / 2 + i * W, 0)[0], y + n * step / 2, z + s(-L / 2 + i * W, 0)[1]), V(*(q / 2 for q in (s(1, dep)[0], n * step, s(1, dep)[1]))), np.eye(3), 8)
    for j in range(n):
        yy = y + j * step + (.3 if j == 0 else 0); j and b_(0, yy - .5, 0, L, .5, dep, m, skip="", vm=8)
        for i in range(nb):
            u = -L / 2 + i * W + W / 2
            for q in (-1, 1):
                if r.random() < fill: h = r.uniform(1.8, 3.2); b_(u + q * W * .23, yy, 0, W * .4, h, dep * .86, r.choice(("c_beige", "c_beige", "c_wood", "c_white", "c_beige", "c_blue")), vm=5)
def crane(k, x, za, zb, xa, xb, y, m="c_yellow", hook=9):
    """мостовой кран: пути вдоль x на высоте y у za и zb, мост, тележка, крюк"""
    for z in (za, zb): B(k, (xa + xb) / 2, y - 2, z, xb - xa, 2, 1.4, "c_steel", skip="", vm=8); B(k, (xa + xb) / 2, y, z, xb - xa, .3, .5, "c_dark", vox=False)
    for q in (-2, 2): B(k, x + q, y + .4, (za + zb) / 2, 1.2, 2.2, zb - za, m, skip="", vm=8)
    for z in (za, zb): B(k, x, y + .3, z, 8, 1.6, 1.6, m, skip="")
    zc = za + (zb - za) * .6; B(k, x, y + 2.6, zc, 6, 1.8, 5, "c_dark", skip=""); k.log((x - 2, y + 4.8, zc), (x + 2, y + 4.8, zc), .9, "c_silver", ends="c_silver", vox=False, wob=0)
    for q in (-.5, .5): B(k, x + q, y + .4 - hook, zc, .14, hook + 2, .14, "c_black", vox=False)
    B(k, x, y - hook - 1, zc, 1.8, 1.8, 1, m, skip="", vox=False); k.beam((x, y - hook - 1, zc), (x, y - hook - 2.2, zc), .3, .3, "c_dark", vox=False); k.beam((x - .1, y - hook - 2.3, zc), (x + .9, y - hook - 1.9, zc), .3, .3, "c_dark", vox=False); B(k, x - 2.6, y - 4.6, zb - 5, 3.4, 4.4, 4, m, skip="", vox=False); k.box((x - 2.6, y - 2, zb - 7.05), (2.8, 1.8, .1), "c_glass", vox=False)


# ---------- цех ----------
def inside(k, x0, x1, z0, z1, xs, zc, ev, seed, along, lanes=(), col="c_steel", cr="c_yellow"):
    """начинка цеха: колонны, фермы, кран, станки, баки, разметка, антресоль с кабинетом мастера. xs: где стоят колонны, zc: их ряд"""
    r = random.Random(seed); F = lambda a, b, c, d, m="c_yellow", y=1.06: k.face(m, [(a, y, d), (b, y, d), (b, y, c), (a, y, c)], V(0, 1, 0), .9)
    for x in xs:
        k.box((x, (ev - 1) / 2, zc), (2, ev - 2, 2), col, skip="ud"); k.box((x, 1.4, zc), (3.4, .8, 3.4), "cnd", vox=False, skip="d")
        k.box((x, 23.2, zc - 1.6), (1.6, 1.6, 2), col, vox=False); k.box((x, 23.5, z0 + 1.2), (2, 3, 2.6), col, skip="b")
        k.box((x, 3.4, zc), (2.16, 3, 2.16), "c_black", vox=False, skip="ud"); [k.box((x, 2.9 + q, zc), (2.3, .7, 2.3), "c_yellow", vox=False, skip="ud") for q in (0, 1.4)]
    A = [(x, None) for x in xs] if along == 0 else [(None, zc), (None, zc - (z1 - z0) / 3)]
    for x, z in A:  # фермы под ендовами
        a, b = ((x, z0 + 1.6), (x, z1 - 1.6)) if z is None else ((x0 + 1.6, z), (x1 - 1.6, z)); k.box(((a[0] + b[0]) / 2, ev - 1, (a[1] + b[1]) / 2), (2, 2, b[1] - a[1]) if z is None else (b[0] - a[0], 2, 2), col, skip="")
        yl = ev - 5; k.beam((a[0], yl, a[1]), (b[0], yl, b[1]), .7, .7, col, vox=False); n = 2 * max(2, round(math.dist(a, b) / 24)); g = lambda q: (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        for j in range(n): p, q = g(j / n), g((j + 1) / n); u, v = ((yl, ev - 2), (ev - 2, yl))[j % 2]; k.beam((p[0], u, p[1]), (q[0], v, q[1]), .5, .5, col, vox=False, skip="lru", t=.9)
    crane(k, x0 + (x1 - x0) * .36, z0 + 3, zc - 2, x0, x1, 27, cr); k.box((x0 + 12, y0 := 21.6, c0 := zc + 13), (6, .3, .9), "lampY", vox=False, skip="u")
    for j, x in enumerate(np.linspace(x0 + 14, x1 - 14, 5)): [lamp(k, x, 33.4, z, 0, 7, 2.4) for z in ((z0 + 17, z0 + 36) if j % 2 else (z0 + 26,))]
    for a, b in ((zc - 5, zc - 4.6), (z0 + 24, z0 + 24.4)): F(x0 + 6, x1 - 6, a, b)
    # антресоль: кабинет мастера с окнами, лестница
    a, b, c, d, y = x0 + 2, x0 + 32, zc + 4, z1 - 2, 13; plate(k, a, b, c, d, y, under="cnc"); plate(k, b, b + 10, c, c + 4, y, under="cnc"); stairs(k, b + 1, c, [1, y])
    [k.box((x, 6.5, c + 1), (2, 11, 2), col, skip="ud") for x in (b - 1, x0 + 14)]; rail(k, [(b + 5.2, c + .3), (x0 + 22, c + .3)], y); rail(k, [(b - .2, c + 4), (b - .2, d)], y)
    for p, q, dr in (((a, c + .5), (x0 + 21, c + .5), (13, 18)), ((x0 + 21.5, c), (x0 + 21.5, d), (4, 9))): partition(k, p, q, y, y + 10, "alw", "inw", door=dr)
    k.box((x0 + 12, y + 10.3, (c + d) / 2), (21, .6, d - c), "c_grey", vm=8, skip=""); w = Side(k, "b", a, x0 + 22, c, d); w.pic(8.5, 18.5, y + 3, y + 8, .1, "w3a"); B(k, x0 + 7, y, d - 4, 8, 2.8, 3.4, "c_wood"); B(k, x0 + 7, y + 2.8, d - 4.4, 2.6, 1.8, .4, "c_black", vox=False)
    # станки, баки, стеллажи: ряд за рядом, проезды свободны
    T = [press, lathe, tank, cnc, lathe, tank, press, cnc]; r.shuffle(T); n = 0; C = ("c_green", "c_blue", "c_orange", "c_steel", "c_white"); lanes = list(lanes) + [(a, b + 11, zc - 1, d)]
    for x, f in ((x0 + (x1 - x0) * .36, "груз"), (x0 + (x1 - x0) * .62, "лист"), (x0 + (x1 - x0) * .84, "трубы")):  # под краном: ящик на крюке, пачка листа, связка труб
        z = z0 + 3 + (zc - 5 - z0) * .6 if f == "груз" else z0 + 31
        if any(p - 6 < x < q + 6 and e - 3 < z < f_ + 3 for p, q, e, f_ in lanes): continue
        if f == "груз": B(k, x, 1, z, 6, .5, 6, "plank"); k.box((x, 3.6, z), (5, 4.2, 5), "board", vm=5); [k.box((x, h, z), (5.2, .5, 5.2), "c_dark", vox=False) for h in (2.2, 5)]
        elif f == "лист": [B(k, x + q, 1, z, .8, .7, 6, "board", vox=False) for q in (-4, 4)]; k.box((x, 2.6, z), (12, 1.8, 6), "metal", vm=8); k.box((x + .3, 3.8, z - .2), (11.6, .7, 5.6), "rust", vm=8)
        else: [k.log((x - 7, h, z + q), (x + 7, h, z + q), 1.05, m, n=8, ends="c_black", wob=0) for q, h, m in ((-2.2, 2.05, "c_steel"), (0, 2.05, "rust"), (2.2, 2.05, "c_steel"), (-1.1, 3.9, "c_steel"), (1.1, 3.9, "c_steel"))]; [k.box((x + q, 1.6, z + s * 3.6), (.6, 3.4, .5), "c_yellow", vox=False) for q in (-5, 5) for s in (-1, 1)]
    for z, st in ((z0 + 9, 20), (zc + 14, 20)):
        for x in np.arange(x0 + 12, x1 - 8, st):
            if any(p - 6 < x < q + 6 and e - 4 < z < f + 4 for p, q, e, f in lanes): continue
            if any(abs(x - q) < 7 and abs(z - zc) < 6 for q in xs): continue
            f = T[n % 8]; f(k, x, z, m=C[(n * 3 + seed) % 5]) if f != tank else tank(k, x, z, 4, r.choice((12, 16, 19)), r.choice(("c_silver", "c_beige", "c_grey"))); F(x - 7, x + 7, z + 5.2, z + 5.5); n += 1


# m стена, p пилястры, base цоколь, band пояса, roof кровля, ax и n: пила, sg куда стекло; P ворота и двери: стена -> (пролётов, ворота, двери); win: big высокие окна, two пара в пролёте, rib ленты
FAB = [dict(m="brick", p="fbd", base="cnd", band="cnc", roof="rofl", ax=0, n=5, sg=1, h=14, x1=154, fr="c_dark", g=("c_steel", "c_green"), win="two", pipe="c_silver", oil="c_green", P=dict(f=(5, (2,), (0,)), b=(5, (3,), (1,)), l=(3, (), (1,)), r=(3, (1,), ()))),
       dict(m="rbl", p="c_steel", base="cnc", band="c_navy", roof="sheet", ax=0, n=4, sg=-1, h=13, x1=118, fr="c_steel", g=("c_blue", "c_blue"), win="rib", pipe="c_green", oil="c_steel", P=dict(f=(4, (1,), (3,)), b=(4, (1,), (3,)), l=(3, (1,), ()), r=(3, (), ()))),
       dict(m="fbb", p="fbr", base="cnd", band="cnc", roof="roof", ax=2, n=3, sg=1, h=14, x1=134, fr="c_white", g=("c_green", "c_green"), win="big", pipe="c_steel", oil="c_blue", P=dict(f=(4, (1,), (3,)), b=(4, (2,), (0,)), l=(3, (), (1,)), r=(3, (), ())))]
def bays(w, nb, gates, doors, win):
    """проёмы стены цеха по пролётам"""
    q = w.L / nb; o = []
    for j in range(nb):
        a, m = q * j, q * (j + .5); c = {"two": [(a + 2.9, m - 1.3), (m + 1.3, a + q - 2.9)] if q > 27 else [(a + 3.4, a + q - 3.4)], "big": [(a + 5, a + q - 5)], "rib": [(a + .8, a + q - .8)]}[win]
        if j in gates: o += [(m - 8, m + 8, 1, 17, None)] + ([(m - 8, m + 8, 22, 32, "lat")] if win != "rib" else [(a + .8, a + q - .8, 25, 33, "lat")]); continue
        if win == "rib": o.append((a + .8, a + q - .8, 25, 33, "lat")); o += [(a + 2, a + 7, 1, 9, None), (a + 9, a + q - .8, 9, 17, "lat")] if j in doors else [(a + .8, a + q - .8, 9, 17, "lat")]; continue
        for e, (u, v) in enumerate(c): o += [((u + v) / 2 - 2.5, (u + v) / 2 + 2.5, 1, 9, None), (u, v, 14, 32, "lat")] if j in doors and e == 0 else [(u, v, 8, 32, "lat")]
    return o


@prom(160, 64, 90, 3)
def fab(k, i):
    C = FAB[i]; X0, X1, Z0, Z1 = 6, C["x1"], 7, 81; EV = 37; m, base, band, fr, win = (C[q] for q in ("m", "base", "band", "fr", "win")); S = {s: Side(k, s, X0, X1, Z0, Z1, 5) for s in "fblr"}; lanes = []
    for s, w in S.items():
        nb, G, Dr = C["P"][s]; q = w.L / nb; H = bays(w, nb, G, Dr, win) if not (s == "r" and i == 1) else []; wall(w, 0, w.L, 0, EV, m, H, fr=fr, low=5, edge=s == "f", s=(2.9 if s == "f" else 4.2) + .5 * (i == 1), deep=.6 if win == "rib" else 1., inner=(C["oil"], "c_frame", 8 if win != "rib" else 9))
        gap = [h[:2] for h in H if h[4] is None]; e = 1 if s in "fb" else 0; bands(w, -.5 * e, w.L + .5 * e, 0, 5, 0, .5, base, gap); bands(w, -.8 * e, w.L + .8 * e, 5, 5.5, 0, .8, band, gap)
        if win == "rib": bands(w, -.5 * e, w.L + .5 * e, EV - 2, EV + .4, 0, .5, band); bands(w, -.25 * e, w.L + .25 * e, 20, 22, 0, .25, "rbb")
        for h in H:
            if h[4]:
                w.box(h[0] - .5, h[1] + .5, h[2] - .6, h[2] + .1, -1, .7, band, vox=False, skip="bdlr")
                if win != "rib": w.box(h[0] - .8, h[1] + .8, h[3], h[3] + 1.4, 0, .45, band, vox=False, skip="bulr")
                continue
            big = h[1] - h[0] > 10; A, Z = w.at(h[0], 0, 0), w.at(h[1], 0, -24 if big else -8); lanes.append((min(A[0], Z[0]), max(A[0], Z[0]), min(A[2], Z[2]), max(A[2], Z[2])))
            gate(w, h[0], h[1], 1, 16, C["g"][s != "f"], top=5 if win == "rib" and s == "f" else None) if big else door(w, h[0], 1, C["g"][0], sg=1 if win == "rib" else -1); w.box(h[0] - 1 + big, h[1] + 1 - big, 0, .95, 0, 3.4, "cnd" if big else "cnc", skip="bd")
        for j in range(nb + 1):
            u = min(max(q * j, 1.2), w.L - 1.2)
            if win == "rib": w.box(u - .7, u + .7, 5, EV - 2, 0, .8, C["p"], vox=False, skip="bdu"); continue
            w.fill(u - 1.5, u + 1.5, 0, EV, 0, 1, MAT[C["p"]][2]); w.quad(u - 1.5, u + 1.5, 5, EV, 1.2, C["p"], ou=j * 5.); solid(k, w.at(u - 1.5, 5, 0), w.at(u + 1.5, EV, 1.2)); [w.k.face(C["p"], [w.at(a, 5, 0), w.at(a, 5, 1.2), w.at(a, EV, 1.2), w.at(a, EV, 0)][::n], w.u3 * n, .95) for a, n in ((u - 1.5, -1), (u + 1.5, 1))]; s == "f" and w.box(u - 1.7, u + 1.7, 0, 5.3, 0, 1.5, base, vox=False, skip="bdu"); w.box(u - 1.8, u + 1.8, EV - 1.2, EV + .6, 0, 1.6, band, vox=False, skip="b")
    slab(k, X0 + 2, X1 - 2, Z0 + 2, Z1 - 2, 1, m="cnd", under=None); saw(k, C["ax"], *((X0, X1, Z0, Z1) if C["ax"] == 0 else (Z0, Z1, X0, X1)), EV, C["h"], C["n"], C["roof"], m, sg=C["sg"], oy=5)
    f, b, nb = S["f"], S["b"], C["P"]["f"][0]; W = (X1 - X0) / nb; zc = 56
    # трубы по фасаду: теплотрасса и газ, спуски у пилястр
    y = 35 if win != "rib" else 23.4; Q = lambda w, u, y, d: w.at(u, y, d); pipe(k, [Q(f, 2, 0, 3), Q(f, 2, y, 3), Q(f, f.L - 3, y, 3), Q(f, f.L - 3, 0, 3)], 1.05, C["pipe"]); pipe(k, [Q(f, 4.4, 0, 2.2), Q(f, 4.4, y - 2, 2.2), Q(f, W * (nb - 1), y - 2, 2.2), Q(f, W * (nb - 1), 0, 2.2)], .45, "c_yellow", n=6, ring=False)
    for j in range(1, nb): k.beam(Q(f, W * j, y - 1.3, .6), Q(f, W * j, y - 1.3, 4.3), .4, .5, "c_dark", vox=False)
    for u in (2, f.L - 3): f.box(u - 1.5, u + 1.5, 5.2, 6.8, 1.6, 4.4, "c_dark", vox=False); k.log(Q(f, u, 6, 4.4), Q(f, u, 6, 5), .25, "c_dark", n=6, ends=None, vox=False); k.log(Q(f, u, 6, 5), Q(f, u, 6, 5.25), 1.1, "c_red", ends="c_red", vox=False, wob=0)
    # вытяжка сзади: вентиляторы на земле и стояки выше крыши
    for j, u in enumerate((W * 2 - 2.2, W * 2 + 2.2, W * (nb - 1) + 4.6) if i != 2 else (W * 1 - 2.2, W * 1 + 2.2, W * 3 + 5)): b.box(u - 1.9, u + 1.9, 0, 4, 1.4, 5.4, "c_steel", skip="d"); pipe(k, [Q(b, u, 4, 3.4), Q(b, u, 56 + j * 2.4, 3.4)], 1.5, "metal" if j < 2 else "c_silver", n=8); k.log(Q(b, u, 57.4 + j * 2.4, 3.4), Q(b, u, 58.6 + j * 2.4, 3.4), 2.3, "c_dark", n=8, r2=.3, ends="c_dark", vox=False, wob=0)
    ladder(S["l"], S["l"].L - 4.6, 1, EV + 3); f.pic(W * .5 - 1.1, W * .5 + 1.1, 2.6, 4.8, .56, "misc1")
    inside(k, X0, X1, Z0, Z1, [X0 + W * j for j in range(1, nb)], zc, EV, i, C["ax"], lanes)
    T = (X1 - X0) / C["n"]; TZ = (Z1 - Z0) / C["n"]; h = EV + C["h"] - 3
    k.mass = [(X0, 0, Z0, X1, EV, Z1)] + [((X0 + T * (j + .52), EV, Z0, X0 + T * (j + 1), h, Z1) if C["sg"] > 0 else (X0 + T * j, EV, Z0, X0 + T * (j + .55), h, Z1)) if C["ax"] == 0 else (X0, EV, Z0 + TZ * (j + .52), X1, h, Z0 + TZ * (j + 1)) for j in range(C["n"])]
    if i == 1: office(k, X1, 154, Z0, Z1, 4); k.mass.append((X1, 0, Z0, 154, 48, Z1))
    if i == 2: silos(k, 145, (27, 61), 8, X1); k.mass += [(138, 0, z - 7, 152, 56, z + 7) for z in (27, 61)]


def office(k, x0, x1, z0, z1, n, m="stw", c2="c_navy", low=37, glass=None, pics=("w2a", "w2b", "wblind", "w2c", "w2lit"), into=None, base="cnd", ext=0):
    """контора в торце: n этажей, крыша, два входа, лестница, кабинеты. low: до какой высоты левая стена закрыта цехом; glass: навесное стекло выше первого этажа; into: (z от, до, пол) проход в цех; ext: на сколько контора выступает вперёд цеха"""
    F = [1 + FH * j for j in range(n + 1)]; T = F[-1]; hole = (x1 - 16, x1 - 7, z1 - 30, z1 - 14); w = Side(k, "l", x0, x1, z0, z1, 1); wall(w, 0, z1 - z0, 0, T, m, [(into[0] - z0, into[1] - z0, into[2], into[2] + 8, None)] if into else [], low=min(low, T))
    if ext: w.quad(z1 - z0 - ext, z1 - z0, 0, min(low, T), 0, m); w.box(z1 - z0 - ext, z1 - z0 + .3, 0, 3, 0, .5, base, vox=False, skip="bd")
    if into: [k.box((x0 + 2.5 + q, (into[2] - q) / 2 + .5, (into[0] + into[1]) / 2), (1, into[2] - q - 1, into[1] - into[0]), "cnc", skip="d") for q in range(int(into[2]) - 1)]
    for s in "fbr":
        w = Side(k, s, x0, x1, z0, z1, 1); L = w.L; g = {"f": [(L - 12, L - 6, 1, 9, None)], "r": [(L * .7, L * .7 + 5, 1, 9, None)], "b": []}[s]; top = 12 if glass and s != "b" else T
        cs = cells(0, L, 5.4, 2.8 if L < 45 else 4.6); H = [(a, b, c, d, pics[(e * 7 + j * 3 + ord(s) + e * j) % len(pics)]) for e, (a, b) in enumerate(cs) for j, (c, d) in enumerate(levels(1, n)) if d < top and not (j == 0 and any(a < q[1] + 2 and b > q[0] - 2 for q in g))]
        wall(w, 0, L, 0, top, m, H + g, deep=.7); [w.box(a - .3, b + .3, c - .3, c, -.2, .5, "c_silver", vox=False, skip="bdlr") for a, b, c, d, p in H]
        if top < T: w.curtain(0, L, top, T, glass, inner="c_glass"); [w.box(u - .15, u + .15, top, T, 0, .5, "c_silver", vox=False, skip="bud") for u in np.linspace(.15, L - .15, max(2, round(L / 8)) + 1)]
        for j in range(1, n): w.box(-.2, L + .2, F[j] - .6, F[j], 0, .55, c2, vox=False, skip="b")
        bands(w, -.3, L + .3, 0, 3, 0, .5, base, [(q[0] - 2, q[1] + 2) for q in g])
        for a, b, c, d, _ in g:
            for u0, u1, y0, y1 in ((a - 2, a, 0, d + 2), (b, b + 2, 0, d + 2), (a, b, d, d + 2)): w.box(u0, u1, y0, y1, -.1, .9, "grn", skip="d", vox=False)
            w.box(a - 3, b + 3, d + 2, d + 2.6, -.1, 5 if s == "f" else 4, c2, vox=False); w.box(a - 2, b + 2, 0, .96, 0, 4, "cnc", skip="bd"); k.beam(w.at(a - .1, 5, .8), w.at(a - 2.2, 5, 3.6), .3, 7.8, "c_silver", vox=False); w.box((a + b) / 2 - 1.4, (a + b) / 2 + 1.4, d + 1.7, d + 2, 1.6, 2.6, "lampY", vox=False)
    for j, y in enumerate(F): slab(k, x0, x1 - 2, z0 + 2, z1 - 2, y, m="roof" if j == n else "floor", hole=hole if j else None)
    stairs(k, hole[0], hole[2], F)
    for j, y in enumerate(F[:-1]):
        partition(k, (hole[0] - 1, z0 + 2), (hole[0] - 1, z1 - 2), y, y + FH - 1, "inw", "inb", door=(z1 - z0 - 32, z1 - z0 - 26))
        for z in (z0 + 20, z0 + 38, z1 - 13) if j < 2 else (): partition(k, (x0, z), (hole[0] - 1, z), y, y + FH - 1, "iny", "inw", door=(4, 9))
        if j < 2:
            for z in (z0 + 8, z0 + 27): B(k, x0 + 5.8, y, z, 6, 2.8, 3.4, "c_wood"); B(k, x0 + 5.8, y + 2.8, z + .6, 2.4, 1.8, .4, "c_black", vox=False); B(k, x0 + 5.8, y, z + 4, 2, 2, 2, "c_dark")
    parapet(k, x0, x1, z0, z1, T, h=2.4, m=m, cap="c_silver")
    B(k, hole[0] + 4.5, T, hole[2] + 8, 11, 9, 18, m, skip="d", vox=False); [k.fill(V(hole[0] + 4.5 + a, T + 4.5, hole[2] + 8 + c), V(b / 2, 4.5, d / 2), np.eye(3), 4) for a, c, b, d in ((-5, 0, 1, 18), (5, 0, 1, 18), (0, -8.5, 11, 1), (0, 8.5, 11, 1))]; B(k, hole[0] + 4.5, T + 9, hole[2] + 8, 12, .8, 19, "roof", skip="")
    Side(k, "l", hole[0] - 1, x1, hole[2] - 1, hole[2] + 17).pic(3, 7, T, T + 8, .05, "door2")
    for z in (z0 + 8, z0 + 17): B(k, x0 + 9, T, z, 6, 3.6, 4.6, "c_silver"); k.log((x0 + 9, T + 3.6, z), (x0 + 9, T + 4, z), 1.7, "c_dark", n=10, ends="c_dark", vox=False, wob=0)
    k.beam((x0 + 5, T, z1 - 8), (x0 + 5, T + 9.5, z1 - 8), .4, .4, "c_steel"); [k.beam((x0 + 3 + q * .3, T + 5 + q * 1.6, z1 - 8), (x0 + 7 - q * .3, T + 5 + q * 1.6, z1 - 8), .16, .16, "c_steel", vox=False) for q in range(3)]


def silos(k, x, zs, r, xw):
    """силосы у торца цеха: конусы, пояса, мостик поверху, лестница, шнек в цех"""
    for z in zs:
        turn(k, x, z, [(0, r + .2, "cnd"), (4, r + .2), (4, r), (52, r)], "als", n=16, th=2, inner=None, vm=8, rep=8); k.log((x, 52, z), (x, 57, z), r + .4, "c_silver", n=16, r2=1.4, ends="c_steel", wob=0, vox=False); [k.v.__setitem__((slice(52 + j, 53 + j),) + np.nonzero(np.hypot(k.c[0, :, :, 0] - x, k.c[0, :, :, 2] - z) <= r - 1.3 * j), 8) for j in range(5)]
        [k.log((x, y, z), (x, y + .6, z), r * 1.03, "c_steel", n=16, ends=None, vox=False, wob=0) for y in (28, 51.5)]; k.log((x, 57, z), (x, 59.4, z), 1.3, "c_dark", n=8, ends="c_dark", vox=False, wob=0)
    a, b = zs; w = Side(k, "r", x + r - 1, x + r, a, b); k.box((x, 58, (a + b) / 2), (3.4, .4, b - a - 3), "c_steel", vox=False, skip=""); [rail(k, [(x + q, a + 1.5), (x + q, b - 1.5)], 58.2, h=3.2) for q in (-1.7, 1.7)]
    f = Side(k, "f", x - r, x + r, b - 1, b + r); ladder(f, r, 1, 57, d=.8); pipe(k, [(x, 59, (a + b) / 2), (xw - 8, 45, (a + b) / 2)], .9, "c_steel", ring=False)
    for z in zs: B(k, x - r - .4, 0, z, 3, 5, 5, "c_steel"); pipe(k, [(x - r + .4, 7, z), (xw - 1, 12, z)], .8, "c_yellow", ring=False)


# ---------- склад ----------
def vault(k, ax, b0, b1, y, prof, m, gm, fr="c_dark", under="c_silver", e=.8, oy=0, side=None):
    """крыша по ломаной prof [(место вдоль оси ax, высота)], вытянутая поперёк от b0 до b1, с торцами до высоты y"""
    p = (lambda a, q, b: V(a, q, b)) if ax == 0 else (lambda a, q, b: V(b, q, a)); X = [q[0] for q in prof]; Yy = [q[1] for q in prof]
    for i, ((a, c), (b, d)) in enumerate(zip(prof, prof[1:])):
        L = math.hypot(b - a, d - c); N = p(c - d, b - a, 0) / L; s0 = i * 2.7; u, v = ((e if side is None else side) * q for q in (i == 0, i == len(prof) - 2)); f = lambda t: c + (d - c) * (t - a) / (b - a); A, B_ = a - u, b + v
        for q, nn, mm, t in ((.5, N, m, 1.), (-.3, -N, under, .8)): k.face(mm, [p(A, f(A) + q, b0 - e), p(A, f(A) + q, b1 + e), p(B_, f(B_) + q, b1 + e), p(B_, f(B_) + q, b0 - e)], nn, t, st=[(b0, 0), (b1, 0), (b1, L), (b0, L)])
        for z, g in ((b0 - e, -1), (b1 + e, 1)): k.face(fr, [p(A, f(A) - .8, z), p(A, f(A) + .55, z), p(B_, f(B_) + .55, z), p(B_, f(B_) - .8, z)], p(0, 0, g), 1.)
        for on, z, g in ((u, A, -1), (v, B_, 1)): on and k.face(fr, [p(z, f(z) - .8, b0 - e), p(z, f(z) - .8, b1 + e), p(z, f(z) + .55, b1 + e), p(z, f(z) + .55, b0 - e)], p(g, 0, 0), 1.)
    for z, g in ((b0, -1), (b1, 1)):
        for zz, gg, mm in ((z, g, gm), (z - 2 * g, -g, "c_silver")): P = [(X[0], y)] + [q for q in prof if q[1] > y + .01] + [(X[-1], y)]; k.face(mm, [p(a, q, zz) for a, q in P], p(0, 0, gg), 1., st=[(a, oy - q) for a, q in P])
    for c in range(int(round(X[0])), int(round(X[-1]))):
        t = max(y + 1, int(np.interp(c + .5, X, Yy) + .5)); S = lambda q0, q1, z0, z1: (slice(int(q0), int(q1)), slice(int(z0), int(z1)), c) if ax == 0 else (slice(int(q0), int(q1)), c, slice(int(z0), int(z1)))
        k.v[S(t - 2, t, b0, b1)] = MAT[m][2]; k.v[S(y, t - 1, b0, b0 + 2)] = MAT[gm][2]; k.v[S(y, t - 1, b1 - 2, b1)] = MAT[gm][2]
def dock(w, u, y, st, col, no):
    """докшелтер: подушки, отбойники, рампа, ворота (st: 0 закрыты, 1 открыты, 2 подняты наполовину)"""
    for a, b in ((u - 6.2, u - 4.5), (u + 4.5, u + 6.2)): w.box(a, b, y - .4, y + 11.4, 0, 1.9, "c_rubber", vox=False, skip="b"); bar(w, (a + b) / 2 - .2, (a + b) / 2 + .2, y, y + 9, 1.9, 1.94, "c_yellow", "f")
    w.box(u - 6.2, u + 6.2, y + 9.7, y + 11.5, 0, 2.1, "c_rubber", vox=False, skip="b"); [w.box(q - .7, q + .7, y - 2, y - .2, .3, 1.3, "c_black", vox=False, skip="bd") for q in (u - 3.4, u + 3.4)]
    w.box(u - 3.8, u + 3.8, y - .3, y + .12, -5, .9, "c_steel", vox=False, skip="d"); w.box(u - 1.2, u + 1.2, y + 12, y + 13.6, 0, .3, col, vox=False, skip="b"); [bar(w, u - .8 + q * .6, u - .5 + q * .6, y + 12.3, y + 13.3, .3, .34, "c_white", "f") for q in range(no)]
    if st: w.k.log(w.at(u - 4.6, y + 10.8, -3), w.at(u + 4.6, y + 10.8, -3), .8, "c_steel", ends="c_steel", vox=False, wob=0)
    if st == 2: w.box(u - 4.5, u + 4.5, y + 5.5, y + 10, -1.3, -.9, "c_silver", vm=8, skip=""); [bar(w, u - 4.5, u + 4.5, y + 5.5 + q, y + 5.65 + q, -.9, -.86, "c_dark", "f") for q in (0, 1.5, 3)]
def loader(k, x, z, y=0, m="c_orange", sg=1):
    """вилочный погрузчик вдоль z, вилы в сторону sg"""
    B(k, x, y + .8, z, 3.4, 2, 5, m, skip=""); B(k, x, y + 2.8, z - sg * 1.6, 3.2, 1.2, 1.8, "c_dark", skip=""); [k.log((x + q * 1.5, y + .9, z + p), (x + q * 1.9, y + .9, z + p), .9, "c_rubber", n=10, ends="c_rubber", wob=0) for q in (-1, 1) for p in (-1.7, 1.7)]
    for q in (-1, 1): k.beam((x + q * 1.4, y + 2.8, z + 1.8), (x + q * 1.4, y + 6.6, z + 1.2), .25, .25, "c_dark", vox=False); k.beam((x + q * 1.4, y + 2.8, z - 1.9), (x + q * 1.4, y + 6.6, z - 1.2), .25, .25, "c_dark", vox=False); B(k, x + q * .9, y + .3, z + sg * 3, .4, 7.6, .5, "c_steel", vox=False, skip=""); B(k, x + q * .8, y + .3, z + sg * 4.8, .5, .2, 3.4, "c_steel", vox=False, skip="")
    B(k, x, y + 6.5, z, 3.2, .3, 3, "c_dark", vox=False, skip=""); B(k, x, y + 2.8, z - sg * .3, 1.8, .8, 1.6, "c_black", vox=False)
def steps(w, u, y, dr=1, wd=4.5):
    """площадка у двери на высоте y и сход вдоль стены в сторону dr"""
    w.box(u - wd / 2, u + wd / 2, 0, y - .02, 0, 4, "cnd", skip="bd"); e = u + dr * wd / 2; n = int(y)
    for i in range(n): a, b = sorted((e + dr * i * 1.3, e + dr * (i + 1) * 1.3)); w.box(a, b, 0, y - 1 - i + (.02 if i == n - 1 else 0), 0, 4, "cnd", skip="bd") if y - 1 - i > .3 else None
    rail(w.k, [tuple(w.at(q, 0, 3.8)[[0, 2]]) for q in (u - wd / 2, u + wd / 2)], y); a, b = w.at(e, y + 3.6, 3.8), w.at(e + dr * n * 1.3, 3.6, 3.8); w.k.beam(a, b, .2, .2, "c_yellow", vox=False); w.k.beam(b - V(0, 3.6, 0), b, .2, .2, "c_yellow", vox=False)


SKL = [dict(m="als", c="c_blue", top=30, roof="flat", of=2, om="ald", glass="glb", hi=None, docks=(1, 0, 2, 0, 1), rack="c_orange", x1=106),
       dict(m="rbd", c="c_orange", top=26, roof="gable", of=3, om="stg", glass=None, hi=(20, 24), docks=(0, 1, 1, 0, 2), rack="c_blue", x1=106),
       dict(m="rbl", c="c_green", top=26, roof="arch", of=2, om="fbr", glass=None, hi=(19, 23), docks=(0, 2, 0, 1, 1), rack="c_red", x1=106)]
@prom(140, 44, 80, 3)
def sklad(k, i):
    C = SKL[i]; X0, X1, Z0, Z1 = 5, C["x1"], 5, 63; EV, m, col = C["top"], C["m"], C["c"]; fl = 4; S = {s: Side(k, s, X0, X1, Z0, Z1, fl) for s in "fblr"}; Dk = [24 + 14.5 * j for j in range(5)]
    H = dict(f=[(2, 14, fl, 18, None)] + [(u - 4.5, u + 4.5, fl, fl + 10, None if q else "gate") for u, q in zip(Dk, C["docks"])] + [(93.5, 98.5, fl, 12, None)], b=[(20, 25, fl, 12, None), (62, 74, fl, 16, "gate")], l=[(40, 45, fl, 12, None)], r=[(11, 16, fl, 12, None)])
    if C["hi"]: H["b"] += [(4 + q * 19.4, 20 + q * 19.4, *C["hi"], "lat") for q in range(5)]; H["l"] += [(4 + q * 18, 18 + q * 18, *C["hi"], "lat") for q in range(3)]
    for s, w in S.items():
        wall(w, 0, w.L, 0, EV, m, H[s], inner="alw", low=fl, deep=.8, s=3.4, edge=False)
        if s == "r": continue
        bands(w, -.4, w.L + .4, 0, fl - .02, 0, .4, "cnd"); bands(w, -.3, w.L + .3, EV - 3, EV, 0, .35, col); bands(w, -.2, w.L + .2, fl + 14.6, fl + 15.4, 0, .25, col) if s != "f" else None
        for u in np.linspace(.5, w.L - .5, round(w.L / 25) + 1): w.box(u - .5, u + .5, fl, EV, 0, .45, col if i else "c_silver", vox=False, skip="bud") if all(not (h[0] - 1.2 < u < h[1] + 1.2) for h in H[s]) and not (s == "f" and 1 < u < w.L - 1) else None
        for u in (w.L * .26, w.L * .76) if s == "b" else (): k.log(w.at(u, .4, .9), w.at(u, EV, .9), .45, "c_silver", n=6, ends=None, vox=False, wob=0); w.box(u - 1, u + 1, EV - 1.4, EV + .4, .3, 1.8, "c_silver", vox=False, skip="b")
    f, b, l = S["f"], S["b"], S["l"]
    # пол на подсыпке, пандус, доки, навес
    slab(k, X0 + 2, X1 - 2, Z0 + 2, Z1 - 2, fl, m="cnd", under=None); [k.fill(V(x, 1.5, (Z0 + Z1) / 2), V(1, 1.5, 27), np.eye(3), 3) for x in range(X0 + 10, X1 - 4, 14)]
    k.prism([(Z1, 0), (Z1 + 15, 0), (Z1 + 1.5, fl), (Z1, fl)], X0 + 1.4, X0 + 14.6, "cnd"); [k.prism([(Z1 + .1, 0), (Z1 + 15.4, 0), (Z1 + 15.4, 1), (Z1 + 1.6, fl + 1), (Z1 + .1, fl + 1)], X0 + q, X0 + q + .9, "cnc") for q in (.5, 14.6)]
    [stripes(f, u, u + .7, fl, fl + 7, .75, 5) for u in (1.2, 14.1)]; bar(f, .9, 15.1, 18, 19, 0, .7, "c_dark", "flrud"); [bar(f, u, u + 1.1, fl, 18, 0, .7, "c_dark", "flr") for u in (.9, 14)]; k.log(f.at(1.8, 19.4, -3), f.at(14.2, 19.4, -3), 1, "c_steel", ends="c_steel", vox=False, wob=0)
    ground(k, X0 + 16, X1, Z1 + .4, 79.5, .16, "cnd")
    for j, (u, q) in enumerate(zip(Dk, C["docks"])): dock(f, u, fl, q, col, j + 1)
    for u in [Dk[0] - 7.25] + [q + 7.25 for q in Dk]: k.face("c_yellow", [f.at(u - .25, .24, 1), f.at(u + .25, .24, 1), f.at(u + .25, .24, 16), f.at(u - .25, .24, 16)], V(0, 1, 0), .95)
    u0, u1 = 16.4, 91.5; yc = fl + 15; f.box(u0, u1, yc, yc + .8, 0, 9, "c_silver" if i != 1 else "c_dark", skip="b", vm=8); f.box(u0 - .1, u1 + .1, yc - .5, yc + 1.1, 8.9, 9.3, col, vox=False)
    for u in [Dk[0] - 7.25] + [q + 7.25 for q in Dk]: q = min(max(u, u0 + .5), u1 - .5); k.beam(f.at(q, yc + 5.4 if EV > 26 else yc + 4.6, .1), f.at(q, yc + .8, 8), .3, .3, "c_dark", vox=False); f.box(q - .2, q + .2, yc - .7, yc, 0, 8.6, "c_dark", vox=False, skip="bu")
    [f.box(u - 1.6, u + 1.6, yc - .3, yc - .05, 4, 5, "lampY", vox=False, skip="u") for u in Dk[::2]]
    for w, u, dr, cc in ((f, 96, -1, col), (b, 22.5, 1, col), (l, 42.5, -1, col)): door(w, u - 2.5, fl, cc, sg=-dr); steps(w, u, fl, dr)
    gt = b; bar(gt, 61.4, 74.6, 16, 16.8, 0, .6, "c_dark", "flrud"); bar(gt, 61.4, 62, fl, 16, 0, .6, "c_dark", "flr"); bar(gt, 74, 74.6, fl, 16, 0, .6, "c_dark", "flr")
    ladder(l, 6, 1, EV + 3); l.pic(20, 24, 7, 11, .06, "vent"); l.pic(27, 29.4, 6, 8.4, .06, "misc1"); b.pic(84, 88, 7, 11, .06, "vent"); b.pic(40, 44, 7, 11, .06, "meter")
    # колонны, балки, крыша
    for x in np.linspace(X0 + 1, X1 - 1, 5)[1:-1]:
        for z in (Z0 + 20, Z0 + 40): k.box((x, (fl + EV) / 2, z), (2, EV - fl, 2), "c_steel", skip="ud"); k.box((x, fl + 1.6, z), (2.3, 3.2, 2.3), "c_yellow", vox=False, skip="d")
        k.box((x, EV - 1, (Z0 + Z1) / 2), (1.6, 2, Z1 - Z0 - 4), "c_steel", skip="bf")
    if C["roof"] == "flat":
        slab(k, X0 + 1, X1 - 1, Z0 + 1, Z1 - 1, EV, m="rofl", under="c_silver"); parapet(k, X0, X1, Z0, Z1, EV, h=3, m=m, cap="c_silver")
        for x in np.linspace(X0 + 14, X1 - 14, 5):
            for z in (Z0 + 15, Z0 + 43): k.box((x, EV + .7, z), (8, 1.4, 5), "c_white", skip="d", vox=False); k.log((x - 3.8, EV + 1.2, z), (x + 3.8, EV + 1.2, z), 2.2, "glass", n=8, ends="glass", vox=False, wob=0)
        for x, z in ((26, 34), (62, 32), (92, 34)): B(k, x, EV, z, 9, 4.4, 6, "c_silver"); [k.log((x + q, EV + 4.4, z), (x + q, EV + 5, z), 1.7, "c_dark", n=10, ends="c_black", vox=False, wob=0) for q in (-2.3, 2.3)]; B(k, x + 7, EV, z, 5, 2, 2.4, "c_steel")
        hi = EV + 3
    elif C["roof"] == "gable":
        zc = (Z0 + Z1) / 2; hi = EV + 9; vault(k, 2, X0, X1, EV, [(Z0, EV), (zc, hi), (Z1, EV)], "rbd", m, oy=fl); B(k, (X0 + X1) / 2, hi - .2, zc, X1 - X0 - 12, 2.2, 3.4, "c_dark", vox=False); B(k, (X0 + X1) / 2, hi + 2, zc, X1 - X0 - 11, .4, 5, col, vox=False, skip="")
        for x in np.linspace(X0 + 13, X1 - 13, 5):
            for sg in (-1, 1): g = lambda d: EV + 9 * (1 - d / 29) + .62; k.pic("wstair", [(x - 4 * sg, g(24), zc + sg * 24), (x + 4 * sg, g(24), zc + sg * 24), (x + 4 * sg, g(6), zc + sg * 6), (x - 4 * sg, g(6), zc + sg * 6)], (0, 29, 9 * sg))
    else:
        hi = EV + 7; W = (X1 - X0) / 3; n = 8
        for j in range(3):
            a = X0 + W * j; vault(k, 0, Z0, Z1, EV, [(a + W * (1 - math.cos(math.pi * q / n)) / 2, EV + 7.5 * math.sin(math.pi * q / n)) for q in range(n + 1)], "sheet" if j == 1 else "rbl", m, oy=fl, e=.6, side=.01); j and B(k, a, EV - .2, (Z0 + Z1) / 2, 1.6, 1, Z1 - Z0 + 1.4, "c_dark", vox=False, skip="")
            for z in (Z0 + 18, Z0 + 40): k.log((a + W / 2, EV + 6, z), (a + W / 2, EV + 9.4, z), 1.5, "c_silver", n=9, ends=None, vox=False, wob=0); k.log((a + W / 2, EV + 9.4, z), (a + W / 2, EV + 10.4, z), 2.1, "c_silver", n=9, r2=.4, ends="c_dark", vox=False, wob=0)
            Side(k, "f", a, a + W, Z0, Z1).pic(W / 2 - 4, W / 2 + 4, EV + .8, EV + 4.6, .08, "wstair")
    # стеллажи, погрузчики, поддоны
    for j, (z, x, L) in enumerate(((Z0 + 6, 56, 62), (Z0 + 17, 52, 72), (Z0 + 28, 52, 72))): shelf(k, x, z, L, n=4, m=C["rack"], y=fl, dep=4, step=4.6, seed=i * 9 + j, fill=.66)
    loader(k, X0 + 30, Z0 + 41, fl, col); loader(k, X0 + 64, 73, .2, "c_yellow", -1); r = random.Random(i + 5)
    for x, z, y in ((40, 73, .2), (43, 58, fl), (72, 58, fl), (86, 47, fl), (83, 74, .2)):
        B(k, x, y, z, 5, .6, 5, "plank"); h = r.choice((2.6, 3.4)); [B(k, x + a, y + .6 + c, z + b_, 2.2, h, 2.2, r.choice(("c_beige", "c_beige", "c_wood", "c_white")), vm=5) for a in (-1.15, 1.15) for b_ in (-1.15, 1.15) for c in ((0, h) if r.random() < .4 else (0,))]
    office(k, X1, 135, Z0, 67, C["of"], C["om"], col, low=EV + (3 if i == 0 else 0), glass=C["glass"], pics=("w2b", "wblind", "wtallb", "wtallb", "w2a") if i else ("wtallb",), into=(Z1 - 16, Z1 - 11, fl), base="grn", ext=67 - Z1)
    ho = 1 + FH * C["of"] + 2.6; k.mass = [(X0, 0, Z0, X1, EV + (3 if i == 0 else 0), Z1), (X1, 0, Z0, 135, ho, 67), (X0 + u0, yc - .5, Z1, X0 + u1, yc + 1.1, Z1 + 9.2)] + ([(X0, EV + .35, Z0 + 14.6, X1, EV + 6.5, Z1 - 14.4)] if i == 1 else [(X0 + W * j + 4, EV + .35, Z0, X0 + W * (j + 1) - 4, EV + 6.5, Z1) for j in range(3)] if i == 2 else [])


# ---------- труба ----------
def deck(k, cx, cz, r, y, dep=3, n=16, m="c_steel", rm="c_yellow", h=3.6, lamps=4):
    """круговая площадка с перилами и огнями"""
    C = [V(math.cos(6.28319 * i / n), 0, math.sin(6.28319 * i / n)) for i in range(n + 1)]; O = V(cx, y, cz); R_ = r + dep; up = V(0, 1, 0); d = np.hypot(k.c[0, :, :, 0] - cx, k.c[0, :, :, 2] - cz); k.v[int(y) - 1][(d <= R_) & (d > r - 1)] = 8
    for i, (a, b) in enumerate(zip(C, C[1:])):
        N = (a + b) / 2; Q = lambda p, q, yy: [O + a * p + up * yy, O + b * p + up * yy, O + b * q + up * yy, O + a * q + up * yy]; E = lambda p, y0, y1: [O + a * p + up * y0, O + b * p + up * y0, O + b * p + up * y1, O + a * p + up * y1]
        k.face(m, Q(r - .5, R_, 0), up, 1.); k.face("c_dark", Q(r - .5, R_, -.5), -up, .9); k.face(rm, E(R_, -.5, .5), N, 1.); k.face(rm, E(R_ - .05, 0, .5), -N, .9)
        for q in (h, h * .55): k.face(rm, E(R_, q - .22, q), N, 1.); k.face(rm, E(R_ - .12, q - .22, q), -N, 1.)
        if i % 2 == 0: k.beam(O + a * (R_ - .08), O + a * (R_ - .08) + up * h, .2, .2, rm, vox=False, skip="lr"); k.beam(O + a * (R_ - .5) - up * .5, O + a * (r - .2) - up * 3.4, .3, .4, "c_dark", vox=False, skip="lr")
        if lamps and i % (n // lamps) == 1: p = O + a * (R_ + .1); k.box(p + up * (h + .9), (.9, 1., .9), "lampR", vox=False); k.box(p + up * (h + .2), (1.1, .5, 1.1), "c_dark", vox=False)


@prom(24, 210, 24, 2)
def truba(k, i):
    c = 12; top = 203
    if i == 0:
        PR = [(14.6, 8.5), (24, 8.2), (60, 7.3), (100, 6.4), (150, 5.5, "fbd"), (152, 5.6, "fbd"), (160, 5.4), (184, 5.1, "fbd"), (192, 5., "cnc"), (193, 5.5, "fbd"), (196, 5.9, "cnc"), (197, 6.3, "fbd"), (top - 1, 6.3, "cnd"), (top, 6.3)]; turn(k, c, c, PR, "brick", n=16, inner="cnd", rep=8)
        for s in "fblr":  # кирпичное основание с проёмом и карнизом
            w = Side(k, s, 2.5, 21.5, 2.5, 21.5, 5); L = w.L; H = [(L / 2 - 2.5, L / 2 + 2.5, 1, 9, None)] if s in "fb" else [(L / 2 - 2.5, L / 2 + 2.5, 7, 11, "vent")]; wall(w, 0, L, 0, 14, "brick", H, inner="cnd", low=3, deep=.5); g = [h[:2] for h in H if not h[4]]; bands(w, -.4, L + .4, 0, 3, 0, .4, "cnd", g)
            for u in (1.4, L - 1.4): w.box(u - 1.4, u + 1.4, 3, 13, 0, .7, "fbd", vox=False, skip="bdu")
            for q in range(3): w.box(-.4 - q * .4, L + .4 + q * .4, 12.6 + q * .7, 13.3 + q * .7, 0, .4 + q * .4, ("fbd", "brick", "cnc")[q], vox=False, skip="b")
            if g: door(w, *g[0][:1], 1, "c_steel", roof=False); w.box(L / 2 - 3.2, L / 2 + 3.2, 9.4, 10.4, 0, .5, "cnc", vox=False, skip="b"); w.box(L / 2 - 3, L / 2 + 3, 0, .95, 0, 2, "cnd", skip="bd")
        slab(k, 4, 20, 4, 20, 15, m="cnd", under="cnd", hole=(7, 17, 7, 17)); k.v[13:17][:, (Dd := np.hypot(k.c[0, :, :, 0] - c, k.c[0, :, :, 2] - c), (Dd < 9) & (Dd > 6))[1]] = 1; slab(k, 4, 20, 4, 20, 1, m="cnd", under=None)
        D = (70, 132, 180); bandsY = [y for y in range(27, 182, 13) if min(abs(y - d) for d in D) > 5]
    else:
        PR = [(0, 10), (8, 9.8), (10, 9.75), (24, 9.4), (56, 8.6), (96, 7.6), (120, 7.05, "c_red"), (132, 6.8, "stw"), (144, 6.55, "c_red"), (156, 6.3, "stw"), (168, 6.1, "c_red"), (180, 5.9, "stw"), (192, 5.75, "c_red"), (top - 3, 5.7, "cnc"), (top - 2.9, 6.3, "cnc"), (top, 6.3)]
        turn(k, c, c, PR, "concrete", n=16, inner="cnd", gap=[(e, q) for e in (0, 1) for q in (3, 4, 11, 12)])
        for z, sg in ((c + 8.9, 1), (c - 8.9, -1)): k.air(c - 3, 1, min(z - 3, z + 3), c + 3, 10, max(z - 3, z + 3)); [k.box((c + q * 3.6, 5, z), (1.2, 10, 3.4), "cnd", vox=False, skip="d") for q in (-1, 1)]; k.box((c, 10.2, z), (8.4, 1.4, 3.6), "cnd", vox=False); k.box((c, .5, z + sg * .6), (6, .9, 4.6), "cnd", skip="d")
        k.beam((c - 3.2, 5, c + 10.6), (c - 5.6, 5, c + 11.6), .3, 7.6, "c_green", vox=False); q = np.hypot(k.c[0, :, :, 0] - c, k.c[0, :, :, 2] - c) < 9; k.v[0][q] = 3; ground(k, 5, 19, 5, 19, 1.02, "cnd"); turn(k, c, c, [(0, 11), (1.5, 10.6), (1.51, 9.6)], "cnd", n=16, inner=None, gap=[(e, q) for e in (0, 1) for q in (3, 4, 11, 12)], vm=3)
        for y in (30, 34): k.box((c - 9.4, y, c), (.5, 2.6, 2.6), "c_dark", vox=False)
        D = (62, 118, 178); bandsY = [44, 80, 100]
    Y, Rr = [p[0] for p in PR], [p[1] for p in PR]; rf = lambda y: np.interp(y, Y, Rr)
    for y in bandsY: k.log((c, y, c), (c, y + .7, c), rf(y) + .18, "c_dark", n=16, ends=None, vox=False, wob=0)  # стяжные обручи
    for d in D: deck(k, c, c, rf(d), d, 3 if d < 100 else 3.4)
    w = Lean(k, c, c, 45, rf); y = 17.5 if i == 0 else 9
    for a, b in zip((y,) + D, D + (top + 1,)): ladder(w, 0, a + (.2 if a in D else 0), b + (3 if b in D else 0), d=1., cage=5, step=2.2, hoop=9)
    for a in range(4): p = V(c + 6.1 * math.cos(a * 1.5708 + .4), 0, c + 6.1 * math.sin(a * 1.5708 + .4)); k.beam(p + V(0, top - 4, 0), p + V(0, top + 5.5, 0), .18, .18, "c_steel", vox=False, skip="r")
    k.smoke = (c, top + 2, c); k.mass = [(c - rf(q) * .93, a, c - rf(q) * .93, c + rf(q) * .93, b, c + rf(q) * .93) for a, b, q in (((0, 15, 0), (15, 62, 40), (62, 110, 84), (110, 160, 130), (160, top, 175)) if i else ((15, 62, 36), (62, 110, 84), (110, 160, 130), (160, top, 190)))] + ([(2.5, 0, 2.5, 21.5, 15, 21.5)] if i == 0 else [])


# ---------- градирня ----------
def flat(k, cx, cz, r0, r1, y, m, n=32, up=1, t=1.):
    """плоское кольцо без кубиков"""
    C = [(math.cos(6.28319 * i / n), math.sin(6.28319 * i / n)) for i in range(n + 1)]; [k.face(m, [V(cx + p[0] * r, y, cz + p[1] * r) for p, r in ((a, r0), (a, r1), (b, r1), (b, r0))][:None if r0 > .1 else 3], V(0, up, 0), t) for a, b in zip(C, C[1:])]


@prom(96, 130, 96, 1)
def gradi(k, i):
    c = 48; Y0, top = 14, 126; rf = lambda y: 25 * math.sqrt(1 + ((y - 98) / 58) ** 2); A = lambda a, r, y: V(c + r * math.cos(a), y, c + r * math.sin(a)); r0 = rf(Y0); T = 2 * math.pi; D = np.hypot(k.c[0, :, :, 0] - c, k.c[0, :, :, 2] - c)
    Y = [Y0] + list(range(22, 122, 11)) + [top]; turn(k, c, c, [(y, rf(y)) for y in Y], "pan", n=32, inner="cnd", off=16)
    for j in range(32):  # рёбра опалубки прикрывают грани
        for y0, y1 in zip(Y, Y[1:]): a = T * j / 32; u = V(-math.sin(a), 0, math.cos(a)) * .28; p, q = A(a, rf(y0) + .16, y0), A(a, rf(y1) + .16, y1); k.face("cnc", [p - u, p + u, q + u, q - u], V(math.cos(a), 0, math.sin(a)), .82, st=[(y0, j % 9), (y0, j % 9 + .5), (y1, j % 9 + .5), (y1, j % 9)])
    # нижнее кольцо, венец с перилами и огнями
    turn(k, c, c, [(Y0 - 2, r0 + .9), (Y0 + 2, r0 + .8), (Y0 + 2.01, r0 - .2)], "cnc", n=32, th=3, inner="cnd", vm=3); flat(k, c, c, r0 - 2.1, r0 + .9, Y0 - 2, "cnd", up=-1); k.v[Y0 - 2:Y0][:, np.abs(D - r0 + 1) <= 2] = 3
    turn(k, c, c, [(top - 4, rf(top - 4) + .1), (top - 3, rf(top) + 1), (top, rf(top) + 1)], "cnc", n=32, th=3, inner="cnd", vm=3)
    r = rf(top) + .8; [k.beam(A(T * j / 32, r, top + h), A(T * (j + 1) / 32, r, top + h), .2, .2, "c_yellow", vox=False, skip="lr") for j in range(32) for h in (1.6, 3.2)]; [k.beam(A(T * j / 16, r, top), A(T * j / 16, r, top + 3.2), .2, .2, "c_yellow", vox=False, skip="lr") for j in range(16)]
    for y, n, e in ((top + 1, 8, 1.4), (70, 8, .8)):
        for j in range(n): a = T * (j + .25) / n; k.box(A(a, rf(min(y, top)) + e, y), (1.1, 1.3, 1.1), "lampR", vox=False); k.box(A(a, rf(min(y, top)) + e - .3, y - .9), (1.6, .5, 1.6), "c_dark", vox=False)
    # наклонные опоры парами, башмаки, чаша с водой, мостик
    n = 20
    for j in range(n):
        a = T * j / n; [k.beam(A(a, 45.2, .6), A(a + q * math.pi / n * .92, r0 - .6, Y0 - 1.6), 1.8, 1.8, "cnc", skip="lr", t=1.) for q in (-1, 1)]; k.box(A(a, 45.1, 1.2), (3.6, 1.8, 3.6), "cnd", r=rot(ry=-math.degrees(a)), skip="d")
    turn(k, c, c, [(0, 47.4), (1, 47.2)], "cnd", n=32, th=5, inner="cnd", vm=3); flat(k, c, c, 0, 42.3, .35, "c_glass", t=1.25)
    k.box((c, 1.5, c), (6, 1, 86), "c_steel", skip="", vm=8); [rail(k, [(c + q * 2.9, 6), (c + q * 2.9, 90)], 2, h=3.4) for q in (-1, 1)]; [k.box((c, .5, z), (6, 1, 2), "cnd", skip="d") for z in range(12, 90, 12)]
    # лестница по оболочке с площадками
    w = Lean(k, c, c, 62, rf); q = [Y0 + 2] + Y[2:-1:2] + [top + 3]
    for a, b in zip(q, q[1:]):
        ladder(w, 0, a, b, d=1.4, cage=4, step=2.2, hoop=9)
        if a > Y0 + 2: bar(w, 1.6, 5, a - .3, a, 0, 3.4, "c_steel", "flrud"); [bar(w, *e, a + h - .2, a + h, *d, "c_yellow", "flrb") for h in (1.8, 3.4) for e, d in (((1.6, 5), (3.2, 3.4)), ((4.8, 5), (0, 3.4)))]
    w = Lean(k, c, c, 62, lambda y: r0 + .9 + (Y0 + 2 - y) * .12); ladder(w, 0, 1, Y0 + 5, d=.9, cage=False)
    k.smoke = (c, top + 2, c); k.mass = [(c - q, a, c - q, c + q, b, c + q) for a, b, q in ((0, 16, 39.5), (16.35, 32, 36), (32.35, 50, 32), (50.35, 72, 26.5), (72.35, 104, 22.6), (104, top, 23.6))]


# ---------- контейнеры ----------
def cont(k, x, y, z, L, ax, col, sides, op=(), seed=0, t=1., hid=()):
    """морской контейнер 9 на 9, длиной L вдоль x (ax=0) или z (ax=2), угол x, y, z. sides: какие стенки видны: 0 и 1 бока, u верх, d низ; op: торцы (0 начало, 1 конец) с распахнутыми дверями; hid: торцы вплотную к соседу"""
    r = random.Random(seed); skin = col in SKIN; W, e = 8.8, .1; P = lambda a, h, b: V(x + a, y + h, z + e + b) if ax == 0 else V(x + e + b, y + h, z + a); D = lambda a, h, b: V(a, h, b) if ax == 0 else V(b, h, a); n1 = D(0, 0, 1); up = V(0, 1, 0); o = r.uniform(0, 30)
    def q(pts, n, m=col, tt=1.): k.face(m, [P(*p) for p in pts], n, t * tt, st=[(p[1] + o, p[0] + p[2]) if n[1] == 0 else (p[0] + o, p[2]) for p in pts] if m in SKIN else None)
    def bx(a0, a1, h0, h1, b0, b1, m=col, skip="", tt=.92): c = (P(a0, h0, b0) + P(a1, h1, b1)) / 2; k.box(c, np.abs(P(a1, h1, b1) - P(a0, h0, b0)), m, vox=False, skip="".join({"a": "lb", "A": "rf", "b": "bl", "B": "fr", "u": "uu", "d": "dd"}[s][ax // 2] for s in skip), t=t * tt, st="v" if m in SKIN else None)
    lo, hi = P(0, 0, -e), P(L, 9, 9 - e); w = k._win(lo + 1e-6, hi - 1e-6); k.v[w] = 8; I = D(1, 1, 1); a, b = lo + I, hi - I
    for s in op: (a if s == 0 else b).__iadd__(D(-1 if s == 0 else 1, 0, 0))
    k.v[k._win(a + 1e-6, b - 1e-6)] = 0
    # гофра боков и крыши
    for s in (0, 1):
        if s not in sides: continue
        n = round((L - 1.2) / 1.9); g = (L - 1.2) / n; f = lambda d: d if s == 0 else W - d
        for i in range(n):
            a = .6 + i * g; X = [a, a + g * .36, a + g * .5, a + g * .86, a + g]; Dp = [.08, .08, .42, .42, .08]
            for j in range(4): m = V(0, 0, 0) + n1 * (1 if s else -1) * (X[j + 1] - X[j]) + D(1, 0, 0) * (Dp[j + 1] - Dp[j]) * 1.; q([(X[j], .5, f(Dp[j])), (X[j + 1], .5, f(Dp[j + 1])), (X[j + 1], 8.5, f(Dp[j + 1])), (X[j], 8.5, f(Dp[j]))], m / np.linalg.norm(m), tt=(1., .9, .94, .9)[j])
            if r.random() < .12: h = r.uniform(1, 4); u = r.random() < .5; q([(X[0], 8.5 - h if u else .5, f(.03)), (X[1], 8.5 - h if u else .5, f(.03)), (X[1], 8.5 if u else .5 + h * .5, f(.03)), (X[0], 8.5 if u else .5 + h * .5, f(.03))], n1 * (1 if s else -1), "rust", .9)
        for h0, h1 in ((0, .5), (8.5, 9)): bx(.6, L - .6, h0, h1, *((0, .5) if s == 0 else (W - .5, W)), skip="aAd" + ("B" if s == 0 else "b"))
        q([(2.2, 6.6, f(.02)), (5.4, 6.6, f(.02)), (5.4, 7.5, f(.02)), (2.2, 7.5, f(.02))], n1 * (1 if s else -1), "c_white", .9); q([(2.2, 5.8, f(.02)), (4.4, 5.8, f(.02)), (4.4, 6.2, f(.02)), (2.2, 6.2, f(.02))], n1 * (1 if s else -1), "c_white", .9)
    if "u" in sides:
        n = round(L / 4.4); g = (L - .8) / n
        for i in range(n):
            a = .4 + i * g
            for a0, a1, h0, h1 in ((a, a + g * .5, 8.92, 8.92), (a + g * .5, a + g * .56, 8.92, 8.68), (a + g * .56, a + g * .94, 8.68, 8.68), (a + g * .94, a + g, 8.68, 8.92)): q([(a0, h0, .3), (a1, h1, .3), (a1, h1, W - .3), (a0, h0, W - .3)], up * 1. - D(1, 0, 0) * (h1 - h0) / (a1 - a0), tt=.95)
        if r.random() < .8: a = r.uniform(3, L - 8); q([(a, 8.95, 2), (a + 3.4, 8.95, 2.6), (a + 4, 8.95, 5), (a + .6, 8.95, 5.6)], up, "rust", .9)
    "d" in sides and q([(0, 0, 0), (L, 0, 0), (L, 0, W), (0, 0, W)], -up, "c_dark", .9)
    # стойки, углы, торцы
    for s in (0, 1):
        A = lambda d: d if s == 0 else L - d; N = D(-1 if s == 0 else 1, 0, 0); h_ = "A" if s == 0 else "a"
        for b0, b1, k_ in ((0, .6, "B"), (W - .6, W, "b")):
            bx(*sorted((A(0), A(.6))), .7, 8.3, b0, b1, skip="ud" + h_ + k_); [bx(*sorted((A(-.05), A(.75))), h0, h0 + .7, *((b0 - .05, b1 + .15) if b0 == 0 else (b0 - .15, b1 + .05)), "c_dark", skip=h_ + k_ + "d", tt=1.) for h0 in (0, 8.3)]
        for h0, h1 in ((0, .6), (8.4, 9)): bx(*sorted((A(.05), A(.6))), h0, h1, .6, W - .6, skip="bB" + ("d" if h0 == 0 or s not in op else "") + ("" if s in op else h_))
        if s in hid: q([(A(.2), .6, .6), (A(.2), .6, W - .6), (A(.2), 8.4, W - .6), (A(.2), 8.4, .6)], N, tt=.6); continue
        if s not in op:
            if s == 1 or r.random() < .4:  # створки: полотна, штанги, ручки
                q([(A(.2), .6, .6), (A(.2), .6, W - .6), (A(.2), 8.4, W - .6), (A(.2), 8.4, .6)], N); bx(*sorted((A(.16), A(.3))), .6, 8.4, W / 2 - .1, W / 2 + .1, "c_rubber", skip=h_ + "ud")
                for b0 in (1.7, 3.5, 5.3, 7.1): bx(*sorted((A(-.02), A(.14))), .4, 8.6, b0 - .1, b0 + .1, "c_silver", skip=h_ + "ud"); q([(A(-.06), 3.6 + b0 % 1, b0 - .2), (A(-.06), 3.6 + b0 % 1, b0 + .9), (A(-.06), 3.85 + b0 % 1, b0 + .9), (A(-.06), 3.85 + b0 % 1, b0 - .2)], N, "c_chrome")
                for h0 in (2.6, 5.4): q([(A(.12), h0, .7), (A(.12), h0, W / 2 - .3), (A(.12), h0 + .5, W / 2 - .3), (A(.12), h0 + .5, .7)], N, tt=.8); q([(A(.12), h0, W / 2 + .3), (A(.12), h0, W - .7), (A(.12), h0 + .5, W - .7), (A(.12), h0 + .5, W / 2 + .3)], N, tt=.8)
                q([(A(.1), 6.7, W / 2 + .5), (A(.1), 6.7, W - 2.2), (A(.1), 7.8, W - 2.2), (A(.1), 7.8, W / 2 + .5)], N, "c_white", .9)
            else:
                g = (W - 1.2) / 4
                for i in range(4): b0 = .6 + i * g; q([(A(.1), .6, b0), (A(.1), .6, b0 + g * .5), (A(.1), 8.4, b0 + g * .5), (A(.1), 8.4, b0)], N); q([(A(.4), .6, b0 + g * .5), (A(.4), .6, b0 + g), (A(.4), 8.4, b0 + g), (A(.4), 8.4, b0 + g * .5)], N, tt=.86)
        else:  # распахнуто
            for b0, sg in ((.1, -1), (W - .1, 1)):
                b1 = b0 + sg * -.0; p0, p1 = P(A(0), 4.5, b0), P(A(-3.7), 4.5, b0 + sg * (1.1 if op == (0, 1) else .3)); k.beam(p0, p1, .3, 7.7, col, vox=False, t=t); d = (p1 - p0) / np.linalg.norm(p1 - p0); [k.log(p0 + d * f + V(0, -3.9, 0) + n1 * -sg * .25, p0 + d * f + V(0, 3.9, 0) + n1 * -sg * .25, .12, "c_silver", n=5, ends=None, vox=False, wob=0) for f in (1.2, 2.8)]
    if op:  # внутри
        for f, n in ((.5, n1), (W - .5, -n1)): q([(.3, .4, f), (L - .3, .4, f), (L - .3, 8.6, f), (.3, 8.6, f)], n, tt=.62)
        q([(.3, 8.6, .4), (L - .3, 8.6, .4), (L - .3, 8.6, W - .4), (.3, 8.6, W - .4)], -up, tt=.6); k.face("floor", [P(*p) for p in ((.1, .62, .4), (L - .1, .62, .4), (L - .1, .62, W - .4), (.1, .62, W - .4))], up, .8)
        for s in (0, 1):
            if s not in op: a = .5 if s == 0 else L - .5; q([(a, .4, .4), (a, .4, W - .4), (a, 8.6, W - .4), (a, 8.6, .4)], D(1 if s == 0 else -1, 0, 0), tt=.55)


def cist(k, x, z, L, m="c_silver", f="c_steel"):
    """контейнер-цистерна вдоль z: рама и бак"""
    c = x + 4.5; R_ = 3.7; k.log((c, 4.7, z + 1.4), (c, 4.7, z + L - 1.4), R_, m, n=16, ends=None, wob=0)
    for a, b in ((z + 1.4, z + .5), (z + L - 1.4, z + L - .5)): k.log((c, 4.7, a), (c, 4.7, b), R_, m, n=16, r2=R_ * .6, ends=m, wob=0, vox=False)
    for q in (.3, .7): a = z + L * q; k.log((c, 4.7, a - .3), (c, 4.7, a + .3), R_ * 1.03, "c_dark", n=16, ends=None, vox=False, wob=0); k.box((c, 1, a), (8, 2, 2), f, skip="d")
    for a in (z + .3, z + L - .3):
        for b in (x + .4, x + 8.6): k.box((b, 4.5, a), (.8, 9, .8), f, skip="d"); k.beam((b, .8, a), (c, 4.7, a), .3, .5, f, vox=False)
        for h in (.4, 8.6): k.box((c, h, a), (7.6, .6, .6), f, vox=False)
    for b in (x + .4, x + 8.6): k.box((b, .4, z + L / 2), (.6, .8, L - 1), f, skip="d"); k.box((b, 8.7, z + L / 2), (.4, .5, L - 1), f, vox=False, skip="")
    k.log((c, 8.3, z + L / 2), (c, 9.1, z + L / 2), 1, "c_dark", n=10, ends="c_dark", vox=False, wob=0); k.box((c + 2.2, 8.5, z + L / 2), (1.6, .2, L - 2), f, vox=False); k.box((x + .75, 5, z + L * .5), (.1, 2.2, 2.2), "c_orange", vox=False, r=rot(rx=45))


CC = ("c_red", "c_blue", "stt", "metal", "c_green", "c_orange", "ste", "red", "c_navy", "c_beige", "dark")
@prom(46, 30, 44, 4)
def kont(k, i):
    r = random.Random(40 + i); Q = []; pal = list(CC); r.shuffle(pal)
    def st(x, z, L, ax, n, op=None, y0=0): [Q.append((x, 9 * (y0 + j), z, L, ax, pal[len(Q) % len(pal)], op.get(j, ()) if op else ())) for j in range(n)]
    if i == 0: st(2, 2, 39, 2, 3); st(11, 1, 39, 2, 2); st(26, 3, 36, 2, 1, {0: (0, 1)}); st(35, 2, 39, 2, 3)
    if i == 1: st(4, 1, 39, 0, 3); st(3, 10, 39, 0, 1); st(5, 25, 36, 0, 2, {0: (0, 1)}); st(3, 34, 39, 0, 1)
    if i == 2: st(1, 1, 20, 2, 2); st(1, 22, 20, 2, 2); st(10, 2, 20, 2, 2); st(10, 22, 17, 2, 2, {0: (1,)}); st(25, 1, 20, 2, 2); st(25, 22, 17, 2, 1, {0: (1,)}); st(34, 1, 20, 2, 3); st(34, 22, 20, 2, 2); st(3, 26, 40, 0, 1, y0=2)
    if i == 3:
        st(1, 1, 39, 0, 2); st(35, 12, 20, 2, 2); st(21, 34, 20, 0, 1, {0: (0,)}); cist(k, 1, 22, 20)
        for a, b in ((14, 14), (22, 14), (28, 20)): k.box((a, .5, b), (6, .8, 5), "plank"); [k.log((a + p, 1, b + q), (a + p, 4.4, b + q), 1.15, r.choice(("c_blue", "c_steel", "rust", "c_green")), n=9, ends="c_dark", wob=0) for p in (-1.5, 1.5) for q in (-1.2, 1.2) if r.random() < .8]
        for a, b, y in ((28, 28, 0), (32, 28, 0), (28.4, 27.6, 4)): k.box((a, y + 2, b), (4, 4, 4), "board", skip="d"); [k.box((a, y + h, b), (4.2, .5, 4.2), "plank", vox=False, skip="") for h in (.4, 3.7)]
    for j, (x, y, z, L, ax, col, op) in enumerate(Q):
        B_ = lambda q: (q[0], q[1], q[2], q[0] + (q[3] if q[4] == 0 else 9), q[1] + 9, q[2] + (9 if q[4] == 0 else q[3])); a = B_((x, y, z, L, ax)); vis = []
        for s, d in ((0, (0, 0, -9) if ax == 0 else (-9, 0, 0)), (1, (0, 0, 9) if ax == 0 else (9, 0, 0)), ("u", (0, 9, 0)), ("d", (0, -9, 0))):
            c = [a[q] + d[q % 3] for q in range(6)]; hid = any(all(b[q] <= c[q] + 1.6 and b[q + 3] >= c[q + 3] - 1.6 for q in range(3)) for b in map(B_, Q)); (hid or s == "d" and y == 0) or vis.append(s)
        g = 0 if ax == 0 else 2; o = 2 - g; ends = [s for s in (0, 1) if s not in op and any(b[o] <= a[o] and b[o + 3] >= a[o + 3] and b[1] == a[1] and 0 <= (a[g] - b[g + 3] if s == 0 else b[g] - a[g + 3]) < 2.5 for b in map(B_, Q))]
        cont(k, x, y, z, L, ax, col, vis, op, seed=i * 31 + j, t=r.uniform(.88, 1.06), hid=ends)
    M = {}
    for q in Q: a = (q[0], q[2], q[0] + (q[3] if q[4] == 0 else 9), q[2] + (9 if q[4] == 0 else q[3])); M.setdefault(a, [99, 0]); M[a][0] = min(M[a][0], q[1]); M[a][1] = max(M[a][1], q[1] + 9)
    k.mass = [(a[0], h[0], a[1], a[2], h[1], a[3]) for a, h in M.items()] + ([(1, 0, 22, 10, 9, 42)] if i == 3 else [])
    if i == 2: k.mass = [(1, 0, 1, 19, 18, 42), (25, 0, 1, 43, 18, 21), (34, 18, 1, 43, 27, 21), (34, 0, 22, 43, 18, 42), (25, 0, 22, 34, 9, 39), (3, 18.4, 26, 43, 27, 35)]
