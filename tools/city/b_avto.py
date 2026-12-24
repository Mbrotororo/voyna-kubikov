"""Машины и уличные постройки: avto, bus, gruz, kiosk, ostan, bill, metro, pgo, barik, ograda. Перед машин смотрит в -x.
Кузов: Body (нижняя часть по боковому контуру с арками, сверху кабина из ячеек стекло или металл), нормали сглаживает Sm."""
from ckit import *
V3 = lambda *a: np.array(a, float)
unit = lambda v: v / (np.linalg.norm(v) or 1)
def newell(P):
    n = np.zeros(3)
    for a, b in zip(P, P[1:] + P[:1]): n += np.cross(a, b)
    return n / 2


class Sm:
    """гладкая оболочка: грани копятся, нормали усредняются там, где излом меньше ang градусов"""
    def __init__(s, k, ang=40): s.k, s.c, s.F = k, math.cos(math.radians(ang)), []
    def add(s, m, P, ref=None, n=None, t=1.):
        """ref: точка внутри тела (грань смотрит от неё), n: примерное направление наружу"""
        P = [np.array(p, float) for p in P]; P = [p for i, p in enumerate(P) if np.linalg.norm(p - P[i - 1]) > 1e-3]
        if len(P) < 3: return
        N = newell(P); L = np.linalg.norm(N)
        if L < 1e-4: return
        if N @ (np.array(n, float) if n is not None else sum(P) / len(P) - ref) < 0: P = P[::-1]; N = -N
        s.F.append((m, P, N, t))
    def done(s):
        D = {}; key = lambda p: tuple(np.round(p * 50).astype(int))
        for _, P, N, _ in s.F:
            for p in P: D.setdefault(key(p), []).append(N)
        for m, P, N, t in s.F: u = unit(N); s.k.face(m, P, [unit(sum(q for q in D[key(p)] if unit(q) @ u > s.c)) for p in P], t)
        s.F = []


def bx(k, c, size, m, t=1., **q): k.box(c, size, m, t=t, vox=False, **q)
def bar(k, a, b, w, m, h=None, t=1., vox=False, **q): k.beam(a, b, w, h or w, m, t=t, vox=vox, **q)
def rod(k, a, b, r, m, n=6, t=1., vox=False, **q): k.log(a, b, r, m, n=n, t=t, vox=vox, wob=0, ends=q.pop("ends", None), **q)
def seat(k, x, y, z, w, h, m, heads=(0,), t=1.):
    """кресло лицом к -x: спинка с наклоном от (x, y) вверх на h, подушка впереди, подголовники"""
    M = rot(0, 0, -11); c = V3(x + .2 + h * .1, y + h / 2, z); k.box(c, (.42, h, w), m, M, vox=False, t=t, skip="d"); k.box((x - .75, y + h * .22, z), (1.7, h * .34, w), m, vox=False, t=t * 1.05, skip="dr"); [k.box(c + (h * .1 + .1, h / 2 + .22, o), (.3, .42, .75), m, M, vox=False, t=t, skip="d") for o in heads]
def fin(k, x, y, z, m="c_black", s=1.):
    """антенна-плавник на крыше"""
    P = [(x - .55 * s, y), (x + .3 * s, y), (x + .22 * s, y + .36 * s), (x + .02 * s, y + .38 * s)]; [quad(k, m, [(a, b, z + e * (.09 if b == y else .03)) for a, b in P], (0, 0, e)) for e in (1, -1)]; [quad(k, m, [(a, b, z + e * (.09 if b == y else .03)) for (a, b), e in ((P[i], 1), (P[i], -1), (P[j], -1), (P[j], 1))], n) for i, j, n in ((3, 0, (-1, 1, 0)), (1, 2, (1, 0, 0)))]
def cube(k, x0, x1, y0, y1, z0, z1, v):
    """только кубики"""
    w = k._win((x0, y0, z0), (x1, y1, z1))
    if w: k.v[w] = v
def quad(k, m, P, n, t=1.):
    """грань, которая смотрит в сторону n"""
    P = [np.array(p, float) for p in P]; N = unit(newell(P)); f = N @ np.array(n, float) < 0; k.face(m, P[::-1] if f else P, -N if f else N, t)


def uvc(name, px, py):
    """место на картинке car1..car4 (256 на 128 точек) в долях листа"""
    _, x, y, _, _ = PIC[name]; return ((x + px / 32) / 32, (y + py / 32) / 32)
# куски картинок: (ячейка, внутренний низ, внутренний верх, наружный низ, наружный верх)
HEAD = ("car1", (61, 55), (59, 27), (13.5, 52), (7, 30)); HEADR = ("car1", (57, 51), (57, 31), (14, 51), (11, 31)); FOG = ("car1", (58.5, 103), (53, 83.5), (21, 103), (15.5, 85)); GRIL = ("car1", (79.5, 60.5), (72, 28), (176.5, 60.5), (184, 28))
TAIL = ("car2", (53, 53), (67.5, 27), (8.5, 55.5), (5.5, 23)); TALL = ("car2", (10, 28), (64, 29), (12, 52), (55, 50)); PLN = ("car1", (90, 87), (90, 69), (166, 87), (166, 69)); PLT = ("car2", (166, 53), (166, 35), (90, 53), (90, 35))
def wheel(k, x, y, z, sd, r, w=.85, rim="c_silver", spokes=5, tyre=True, n=12, t=1., big=.68, hub=None, pic=False):
    """колесо: шина, утопленный диск, спицы. z наружный бок, sd куда смотрит (+1 или -1); pic: литой диск картинкой"""
    if pic or not spokes and tyre:
        n = 16 if pic else 14; g = Sm(k, 50); c = V3(x, y, z); A = [6.2832 * (i + .5) / n for i in range(n)]; O = lambda q, a, d: c + V3(math.cos(a) * q, math.sin(a) * q, -sd * d); D = lambda q, d, n=n, h=.5: [O(q, 6.2832 * (i + h) / n, d) for i in range(n)]
        for a, b in zip(A, A[1:] + A[:1]): g.add("c_rubber", [O(r, a, 0), O(r, b, 0), O(r, b, w), O(r, a, w)], ref=O(0, 0, .4), t=.95)
        g.add("c_black", [O(r, a, w) for a in A[::2]], n=(0, 0, -sd)); g.done(); P = D(r, 0)
        if pic: U = [uvc("car3", 64 + 59 * math.cos(a), 64 - 59 * math.sin(a)) for a in A]; k.face("cbill", P if sd > 0 else P[::-1], V3(0, 0, sd), t, uv=U if sd > 0 else U[::-1])
        else: [quad(k, m, D(r * q, -.03 * j, e), (0, 0, sd), v) for j, (m, q, e, v) in enumerate((("c_rubber", 1, n, 1.25), (rim, .66, 12, t), (hub or rim, .26, 6, t * .8)))]
        return
    g = Sm(k, 50); c = V3(x, y, z); O = lambda rr, d, i, n=n, a=0: c + V3(math.cos(6.2832 * i / n + a) * rr, math.sin(6.2832 * i / n + a) * rr, -sd * d); ri = r * big; out = V3(0, 0, sd)
    for i in range(n):
        if tyre: g.add("c_rubber", [O(r, .12, i), O(r, .12, i + 1), O(r, w, i + 1), O(r, w, i)], ref=O(0, .4, 0), t=.9); g.add("c_rubber", [O(r, .12, i), O(r, .12, i + 1), O(ri, 0, i + 1), O(ri, 0, i)], n=out, t=1.2)
        else: g.add(rim, [O(ri, 0, i), O(ri, 0, i + 1), O(ri, w, i + 1), O(ri, w, i)], ref=O(0, .4, 0), t=t * .8)
    g.add("c_black" if spokes else rim, [O(ri, .1 if spokes else .06, i) for i in range(n)], n=out, t=1 if spokes else t); g.add("c_black", [O(r if tyre else ri, w, i) for i in range(n)], n=-out); g.done()
    for i in range(spokes): a = 6.2832 * i / spokes + .3; b = 2.1 / spokes; quad(k, rim, [O(ri * .2, .03, 0, 1, a - .6), O(ri * .97, .03, 0, 1, a - b * .42), O(ri * .97, .03, 0, 1, a + b * .42), O(ri * .2, .03, 0, 1, a + .6)], out, t)
    quad(k, hub or rim, [O(ri * (.3 if spokes else .42), -.03, i, 6) for i in range(6)], out, t * .8)


class Body:
    """x0 нос, x1 корма, zc середина, hw половина ширины; top [(x, y)] верх нижней части (капот, подоконная линия, багажник); wheels [x], r колесо, ra арка;
    front, rear [(отступ от носа, доля ширины)] скругление углов сверху; lf, lr наклон носа и кормы на высотах порог, пояс, плечо, верх"""
    def __init__(s, k, x0, x1, hw, top, sill, wheels, r, ra, m, zc=4.5, front=((0, .74), (.3, .9), (.9, .97), (2.4, 1)), rear=((0, .8), (.25, .93), (.8, .98), (2.2, 1)), lf=(.25, 0, .15, .5), lr=(.3, 0, .1, .3),
                 waist=2.1, drop=.3, edge=.42, tuck=.28, crown=.16, nb=.25, tb=.12, sh=.06):
        s.k, s.x0, s.x1, s.hw, s.sill, s.wh, s.r, s.ra, s.m, s.zc = k, x0, x1, hw, sill, wheels, r, ra, m, zc; s.front, s.rear, s.lf, s.lr, s.waist, s.drop, s.edge, s.tuck, s.crown, s.nb, s.tb, s.sh = front, rear, lf, lr, waist, drop, edge, tuck, crown, nb, tb, sh
        s.tx, s.ty = [p[0] for p in top], [p[1] for p in top]; s.g = Sm(k); s.cab = None; s.ref = V3((x0 + x1) / 2, sill + 1, zc)
    def ytop(s, x): return float(np.interp(x, s.tx, s.ty))
    def plan(s, x): return float(min(np.interp(x - s.x0, *zip(*s.front)), np.interp(s.x1 - x, *zip(*s.rear))))
    def levels(s, x): t = s.ytop(x); return [s.sill, s.waist, t - s.drop, t]
    def half(s, x, y): return s.hw * s.plan(x) - float(np.interp(y, s.levels(x), (s.tuck, 0, s.sh, s.edge)))
    def lean(s, x, y, f=1.):
        a, b = max(0, 1 - (x - s.x0) / 2.4), max(0, 1 - (s.x1 - x) / 2.4); L = s.levels(x); return a * (np.interp(y, L, s.lf) - s.nb * (1 - f * f)) - b * (np.interp(y, L, s.lr) - s.tb * (1 - f * f))
    def P(s, x, y, sd): return V3(x + s.lean(x, y), y, s.zc + sd * s.half(x, y))
    def T(s, x, f, up=0): y = s.ytop(x); return V3(x + s.lean(x, y, f), y + s.crown * (1 - f * f) + up, s.zc + f * s.half(x, y))
    def end(s, x, y, f): return V3(x + s.lean(x, y, f), y, s.zc + f * s.half(x, y))
    def yb(s, x):
        for w in s.wh:
            if abs(x - w) < s.ra - 1e-6: return s.r + math.sqrt(s.ra ** 2 - (x - w) ** 2)
        return s.sill
    def lower(s, a=None, b=None, open_=None, nose=True, tail=True, seg=8):
        """нижняя часть; a..b место кабины (сверху дырка), open_ (от, до) кузов пикапа без крышки"""
        g, m = s.g, s.m; keys = sorted({round(q, 3) for q in [s.x0 + p[0] for p in s.front] + [s.x1 - p[0] for p in s.rear] + [q for q in s.tx if s.x0 <= q <= s.x1] + [q for q in (a, b, *(open_ or ())) if q is not None]}); keys = [q for i, q in enumerate(keys) if i == 0 or q - keys[i - 1] > .05 or q in (a, b)]; st = []
        arc = [e if i in (0, seg) else min(keys, key=lambda q: abs(q - e) if abs(q - e) < .12 else 9 + abs(q - e)) if min(abs(q - e) for q in keys) < .12 else e for w in s.wh for i in range(seg + 1) for e in [w - s.ra * math.cos(math.pi * i / seg)]]; ends = [w + d * s.ra for w in s.wh for d in (-1, 1)]
        for x in sorted(arc + [q for q in keys if q not in arc and min((abs(q - e) for e in ends), default=9) > .03]):
            e = [w for w in s.wh if abs(abs(x - w) - s.ra) < 1e-6]; st += [(x, s.sill), (x, s.r)][::1 if e and x < e[0] else -1] if e else [(x, s.yb(x))]
        for sd in (1, -1):
            n = V3(0, 0, sd)
            for (p, yp), (q, yq) in zip(st, st[1:]):
                if q - p < 1e-6: continue
                R = lambda x, y: (y, min(max(s.waist, y + .22), (y + s.ytop(x) - s.drop) / 2 if y + .3 > s.ytop(x) - s.drop else 99), s.ytop(x) - s.drop); A, B = R(p, yp), R(q, yq)
                for j in (0, 1): g.add(m, [s.P(p, A[j], sd), s.P(q, B[j], sd), s.P(q, B[j + 1], sd), s.P(p, A[j + 1], sd)], n=n)
            for p, q in zip(keys, keys[1:]): g.add(m, [s.P(p, s.ytop(p) - s.drop, sd), s.P(q, s.ytop(q) - s.drop, sd), s.P(q, s.ytop(q), sd), s.P(p, s.ytop(p), sd)], n=n + (0, .6, 0))
        fs = (-1, -.62, 0, .62, 1)
        for p, q in zip(keys, keys[1:]):
            if a is not None and p >= a - 1e-3 and q <= b + 1e-3 or open_ and p >= open_[0] - 1e-3 and q <= open_[1] + 1e-3: continue
            for e, f in zip(fs, fs[1:]): g.add(m, [s.T(p, e), s.T(q, e), s.T(q, f), s.T(p, f)], n=(0, 1, 0))
        for x, on, d in ((s.x0, nose, -1), (s.x1, tail, 1)):
            if not on: continue
            L = s.levels(x)
            for j in range(3):
                for e, f in zip(fs, fs[1:]): up = lambda f: s.T(x, f) if j == 2 else s.end(x, L[j + 1], f); g.add(m, [s.end(x, L[j], e), s.end(x, L[j], f), up(f), up(e)], n=(d, 0, 0))
        s.under()
    def under(s, dep=1.5):
        """ниши колёс и днище"""
        k = s.k; y = s.sill + .02; E = [s.x0] + [e for w in s.wh for e in (w - s.ra, w + s.ra)] + [s.x1]; C = sorted({s.x0 + p[0] for p in s.front} | {s.x1 - p[0] for p in s.rear})
        for i, (a, b) in enumerate(zip(E, E[1:])):
            X = [a] + [c for c in C if a + .1 < c < b - .1] + [b]; h = s.hw - dep; e = [s.P(x, s.sill, 1) + (0, .02, 0) if i % 2 == 0 else V3(x, y, s.zc + h) for x in X]; quad(k, "c_black", e + [V3(q[0], q[1], 2 * s.zc - q[2]) for q in e[::-1]], (0, -1, 0), .7)
        for w in s.wh:
            for sd in (1, -1):
                zi = s.zc + sd * (s.hw - dep); A = [(w - s.ra, s.sill)] + [(w - s.ra * math.cos(math.pi * i / 8), s.r + s.ra * math.sin(math.pi * i / 8)) for i in range(9)] + [(w + s.ra, s.sill)]
                for (x, y0), (x_, y1) in zip(A, A[1:]): quad(k, "c_black", [(x, y0, s.zc + sd * s.half(x, y0)), (x_, y1, s.zc + sd * s.half(x_, y1)), (x_, y1, zi), (x, y0, zi)], (w - (x + x_) / 2, s.r - (y0 + y1) / 2 - .01, 0), .55)
                quad(k, "c_black", [(x, y0, zi) for x, y0 in A], (0, 0, sd), .5)
    # ---- кабина ----
    def cabin(s, L, kinds, roof, zr, dr=.3, ws=(.09, .06, .05), rw=(.1, .1, .08), ba=.45, bb=.25, ra=.15, rb=.1, sm=(.1, .14), rear=True, wind=True, rm=None, lining=True, wk="c_black", gl="glass", inner="c_dark", bul=.1, fm=(.5,)):
        """L [(x внизу, x вверху)] линии стоек от лобового до заднего стекла, kinds между ними: b кузов, k чёрная стойка, g стекло, o пусто. roof [(x, y)] изломы крыши, ставить их на линии стоек; zr половина ширины крыши; ws, rw поля лобового и заднего стекла (бок, низ, верх)"""
        g, m, k, zc = s.g, s.m, s.k, s.zc; rm = rm or m; s.cab = (L, kinds, roof, zr, dr, wind, rear); YR = lambda x: float(np.interp(x, *zip(*roof))); M_ = {"b": m, "k": wk, "g": gl}; hb = lambda x: s.half(x, s.ytop(x))
        def S(i, q, sd): (a, b) = L[i]; y0, y1 = s.ytop(a), YR(b) - dr; return V3(a + (b - a) * q, y0 + (y1 - y0) * q, zc + sd * (hb(a) + (zr - hb(a)) * q + bul * math.sin(3.1416 * q) * (hb(a) - zr)))
        QS = [(0, sm[0] / H, 1 - sm[1] / H, 1) for a, b in L for H in [YR(b) - dr - s.ytop(a)]]; QS[0], QS[-1] = (0, ws[1], 1 - ws[2], 1), (0, rw[1], 1 - rw[2], 1)
        for sd in (1, -1):
            for i, c in enumerate(kinds):
                A, B = QS[i], QS[i + 1]; K_ = (wk, gl, wk) if c == "g" else (M_.get(c),) * 3
                if c != "g" and not bul: A, B, K_ = (0, 1), (0, 1), K_[:1]
                for j, mm in enumerate(K_): mm and g.add(mm, [S(i, A[j], sd), S(i + 1, B[j], sd), S(i + 1, B[j + 1], sd), S(i, A[j + 1], sd)], n=(0, .1, sd))
                if lining and c in "bk": quad(k, inner, [S(i, 0, sd) - (0, 0, sd * .12), S(i + 1, 0, sd) - (0, 0, sd * .12), S(i + 1, 1, sd) - (0, 0, sd * .12), S(i, 1, sd) - (0, 0, sd * .12)], (0, 0, -sd), .8)
        up = lambda f: dr * abs(f) ** 5
        def W(e, f, q):  # лобовое (e = 0) и заднее (e = -1) стекло
            (a, b) = L[e]; g_ = -1 if e == 0 else 1; u = 1 - f * f; B0, B1 = (ba, bb) if e == 0 else (ra, rb); y0, y1 = s.ytop(a) + s.crown * u, YR(b) - up(f); h0 = hb(a); return V3(a + (b - a) * q + g_ * u * (B0 * (1 - q) + B1 * q), y0 + (y1 - y0) * q, zc + f * (h0 + (zr - h0) * q + bul * math.sin(3.1416 * q) * (h0 - zr)))
        s.W = W
        FS = lambda mf: (-1, mf - 1, *(-q for q in fm), 0, *fm[::-1], 1 - mf, 1); FF, FR = FS(ws[0]), FS(rw[0]); nc = len(FF) - 1
        for e, on, (mf, q0, q1) in ((0, wind, ws), (-1, rear, rw)):
            fs = FS(mf); qs = (0, q0, 1 - q1, 1)
            for i in range(nc):
                for j in range(3): mm = (m if i in (0, nc - 1) else wk if j != 1 else gl) if on else m; mm and g.add(mm, [W(e, fs[i], qs[j]), W(e, fs[i + 1], qs[j]), W(e, fs[i + 1], qs[j + 1]), W(e, fs[i], qs[j + 1])], n=(-1 if e == 0 else 1, .5, 0))
        X = [L[0][1]] + [p[0] for p in roof if L[0][1] + .05 < p[0] < L[-1][1] - .05] + [L[-1][1]]; R_ = lambda x, f: W(0, f, 1) if x == X[0] else W(-1, f, 1) if x == X[-1] else V3(x, YR(x) - up(f), zc + f * zr)
        for p, q in zip(X, X[1:]):
            for i in range(nc): G_ = FR if q == X[-1] else FF; g.add(rm, [R_(p, FF[i]), R_(q, G_[i]), R_(q, G_[i + 1]), R_(p, FF[i + 1])], n=(0, 1, 0))
        s.R_, s.YR = R_, YR
        if lining: quad(k, inner, [(X[0], YR(X[0]) - dr - .1, zc - zr), (X[-1], YR(X[-1]) - dr - .1, zc - zr), (X[-1], YR(X[-1]) - dr - .1, zc + zr), (X[0], YR(X[0]) - dr - .1, zc + zr)], (0, -1, 0), .9)
    def saloon(s, a, b, rows, y=None, m="c_dark", wheel_=True):
        """внутри: пол, обшивка дверей, сиденья rows [x спинок], руль"""
        k, zc = s.k, s.zc; h = s.hw - .5; yb = min(s.ytop(a), s.ytop(b)); y = y or yb - 1.3; c = V3((a + b) / 2, yb, zc)
        quad(k, "c_black", [(a, y, zc - h), (b, y, zc - h), (b, y, zc + h), (a, y, zc + h)], (0, 1, 0)); [quad(k, "c_dark", [(a, y, zc + sd * h), (b, y, zc + sd * h), (b, s.ytop(b) + .02, zc + sd * h), (a, s.ytop(a) + .02, zc + sd * h)], (0, 0, -sd), .8) for sd in (1, -1)]
        [quad(k, "c_dark", [(x, y, zc - h), (x, y, zc + h), (x, s.ytop(x) + .05, zc + h), (x, s.ytop(x) + .05, zc - h)], (d, 0, 0), .8) for x, d in ((a, 1), (b, -1))]
        bx(k, (a + .75, yb - .1, zc), (1.3, .5, h * 1.9), "c_black", skip="dl")
        for i, x in enumerate(rows):
            for z, w in ((zc - h * .48, h * .75), (zc + h * .48, h * .75)) if i == 0 else ((zc, h * 1.75),): seat(k, x, y, z, w, yb + .8 - y, m, (0,) if i == 0 else (-h * .5, h * .5))
        if wheel_: quad(k, "c_black", [(a + 1.7 - .25 * math.sin(q), yb + .15 + .55 * math.sin(q), zc + h * .48 + .6 * math.cos(q)) for q in np.arange(8) * .7854], (1, .5, 0))
    # ---- накладки на кузов ----
    def line(s, kind, y):
        """контур в плане на высоте y: от середины носа (n) или кормы (t) к борту"""
        x = s.x0 if kind == "n" else s.x1; o = [s.end(x, y, f) for f in (0, .3, .62, 1)] + [s.P(x + (p[0] if kind == "n" else -p[0]), y, 1) for p in (s.front if kind == "n" else s.rear)[1:]]; o.append(o[-1] + (3 if kind == "n" else -3, 0, 0)); d = [0]
        for a, b in zip(o, o[1:]): d.append(d[-1] + math.hypot(b[0] - a[0], b[2] - a[2]))
        return o, d
    def on(s, kind, u, y, sd=1):
        """точка на кузове: f борт (u = x), n нос и t корма (u = путь от середины вдоль контура, минус в другую сторону)"""
        if kind == "f": return V3(u, y, s.zc + sd * s.half(u, y))
        o, d = s.line(kind, y); a = abs(u); q = V3(np.interp(a, d, [p[0] for p in o]), y, np.interp(a, d, [p[2] for p in o])); q[2] = s.zc + (q[2] - s.zc) * sd * (1 if u >= 0 else -1); return q
    def deco(s, kind, cols, m, off=.05, t=1., both=True, cut=True, sides=(1, -1), tex=None):
        """накладка: cols [(u, низ, верх)]; tex кусок картинки машины вместо краски"""
        if cut: cols = [(u, a, min(b, q) if q - .02 < b < q + .1 else b) for u, a, b in cols for q in [s.levels(s.on(kind, u, b)[0])[2]]]  # не залезать краем за излом плеча
        ua, ub = cols[0][0], cols[-1][0]
        if kind != "f" and cut:
            d = s.line(kind, (cols[0][1] + cols[0][2]) / 2)[1]; d = sorted({-q for q in d} | set(d)); C = []
            for a, b in zip(cols, cols[1:]): C.append(a); C += [(q, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f) for q in (d if a[0] < b[0] else d[::-1]) if min(a[0], b[0]) + .05 < q < max(a[0], b[0]) - .05 for f in [(q - a[0]) / (b[0] - a[0])]]
            cols = C + [cols[-1]]
        if kind == "f":
            C = []
            for a, b in zip(cols, cols[1:]): C.append(a); C += [(q, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f) for q in sorted([s.x0 + p[0] for p in s.front[1:]] + [s.x1 - p[0] for p in s.rear[1:]]) if a[0] + .1 < q < b[0] - .1 for f in [(q - a[0]) / (b[0] - a[0])]]
            cols = C + [cols[-1]]
        for sd in sides if both else (1,):
            def Q(u, y):
                e = .06; a = s.on(kind, u + e, y, sd) - s.on(kind, u - e, y, sd); b = s.on(kind, u, y + e, sd) - s.on(kind, u, y - e, sd); n = unit(np.cross(a, b)); p = s.on(kind, u, y, sd); out = V3(0, 0, sd) if kind == "f" else V3(-1 if kind == "n" else 1, 0, .3 * np.sign(p[2] - s.zc)); n = n if n @ out > 0 else -n; return p + n * off, n
            for a, b in zip(cols, cols[1:]):
                La, Lb = (s.levels(s.on(kind, q[0], (q[1] + q[2]) / 2)[0])[1:3] for q in (a, b)); J = [j for j in (0, 1) if cut and (a[1] + .06 < La[j] < a[2] - .06 or b[1] + .06 < Lb[j] < b[2] - .06)]; ya, yb = [a[1], *(min(max(La[j], a[1]), a[2]) for j in J), a[2]], [b[1], *(min(max(Lb[j], b[1]), b[2]) for j in J), b[2]]
                for j in range(len(ya) - 1):
                    q = [Q(a[0], ya[j]), Q(b[0], yb[j]), Q(b[0], yb[j + 1]), Q(a[0], ya[j + 1])]; p = [x[0] for x in q]; N = newell(p); uv = None
                    if np.linalg.norm(N) < 1e-5: continue
                    if tex:
                        c, A0, A1, B0, B1 = (tex[0],) + tuple(V3(*e) for e in tex[1:]); uv = []
                        for w_, y_ in ((a, ya[j]), (b, yb[j]), (b, yb[j + 1]), (a, ya[j + 1])): e = (w_[0] - ua) / (ub - ua); f = (y_ - w_[1]) / (w_[2] - w_[1]); uv.append(uvc(c, *((A0 * (1 - f) + A1 * f) * (1 - e) + (B0 * (1 - f) + B1 * f) * e)))
                    I = [i for i in range(4) if np.linalg.norm(p[i] - p[i - 1]) > 1e-4]; N_ = q[0][1] + q[2][1]; q = [q[i] for i in I]; uv = uv and [uv[i] for i in I]
                    if N @ N_ < 0: q = q[::-1]; uv = uv and uv[::-1]
                    s.k.face("cbill" if tex else m, [x[0] for x in q], [x[1] for x in q], t, uv=uv)
    def seam(s, x, y0, y1, m="c_black", w=.07): s.deco("f", [(x - w / 2, y0, y1), (x + w / 2, y0, y1)], m, .05, .8)
    def arches(s, m="c_black", w=.3, off=.07):
        """накладки на арки"""
        for x in s.wh:
            for sd in (1, -1):
                A = [(-math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)) for i in range(9)]; o = lambda a, r: V3(x + a[0] * r, s.r + a[1] * r, s.zc + sd * (s.half(x + a[0] * r, s.r + a[1] * r) + off))
                for a, b in zip(A, A[1:]): quad(s.k, m, [o(a, s.ra - .02), o(b, s.ra - .02), o(b, s.ra + w), o(a, s.ra + w)], (0, 0, sd))
    def wheels_(s, w=.85, inset=.2, **q):
        for x in s.wh:
            for sd in (1, -1): wheel(s.k, x, s.r, s.zc + sd * (s.hw - inset), sd, s.r, w, **q)
    def plate_(s, kind, y, w=1.75, h=.44): s.deco(kind, [(-w / 2, y, y + h), (w / 2, y, y + h)], "", .15, 1.05, both=False, cut=False, tex=PLN if kind == "n" else PLT)
    def ridge(s, xs, f, m="c_black", w=.07, t=.8, up=.05):
        """линия по капоту или багажнику: f доля ширины (0 середина, 1 край), с двух сторон"""
        for sd in ((1, -1) if f else (1,)):
            for a, b in zip(xs, xs[1:]): d = V3(0, up, w / 2); e = V3(0, up, -w / 2); p, q = s.T(a, sd * f), s.T(b, sd * f); quad(s.k, m, [p + d, q + d, q + e, p + e], (0, 1, 0), t)
    def cross(s, x, f, m="c_black", w=.08, up=.08):
        """линия поперёк капота"""
        fs = [q for q in (-1, -.62, 0, .62, 1) if abs(q) < f - .05]; fs = [-f] + fs + [f]
        for a, b in zip(fs, fs[1:]): u = V3(0, up, 0); quad(s.k, m, [s.T(x - w / 2, a) + u, s.T(x + w / 2, a) + u, s.T(x + w / 2, b) + u, s.T(x - w / 2, b) + u], (0, 1, 0), .8)
    def mirrors(s, x, y, m, dz=.25, size=(.35, .5, .6)):
        for sd in (1, -1):
            z = s.zc + sd * (s.half(x, s.ytop(x)) + dz + size[2] / 2); c = V3(x, y + .22, z); h = np.array(size) / 2; F, G = ([c + V3(d * h[0], u * h[1] * q, v * h[2] * q) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for d, q in ((-1, .72), (1, 1)))
            quad(s.k, m, F, (-1, 0, 0)); quad(s.k, "c_black", G, (1, 0, 0)); quad(s.k, "c_chrome", [c + (p - c) * (1, .8, .84) + (.06, 0, 0) for p in G], (1, 0, 0), .85); [quad(s.k, m, [F[i], F[(i + 1) % 4], G[(i + 1) % 4], G[i]], F[i] + F[(i + 1) % 4] - 2 * c + (1, 0, 0)) for i in range(4)]; bar(s.k, (x, y - .05, z - sd * (dz + size[2] / 2 + .1)), (x, y + .08, z), .14, "c_black", skip="lr")
    def handle(s, x, y, m="c_black", w=.6): s.deco("f", [(x, y, y + .14), (x + w, y, y + .14)], m, .1, cut=False)
    def hollow(s, wv=12, glass=7, skin=8):
        """кубики: пустая оболочка по тем же обводам"""
        k = s.k; C = k.c; X, Y, Z = C[..., 0], C[..., 1], np.abs(C[..., 2] - s.zc); xs = X[0, 0]; tp = np.array([s.ytop(x) for x in xs])[None, None]; hw = np.array([s.hw * s.plan(x) for x in xs])[None, None]; low = (X > s.x0 - .3) & (X < s.x1 + .3) & (Y > s.sill - .12) & (Y < tp + .3) & (Z < hw + .15); S = low; mat = np.full(S.shape, skin, np.uint8)
        if s.cab:
            L, kinds, roof, zr, dr, wind, rear = s.cab; f = lambda i: np.interp(Y, [s.ytop(L[i][0]), s.YR(L[i][1])], L[i]); y1 = np.array([s.YR(x) for x in xs])[None, None]; q = np.clip((Y - tp) / np.maximum(y1 - tp, .1), 0, 1); hz = hw - s.edge; up = (Y >= tp - .5) & (Y < y1 + .45) & (X > f(0) - .4) & (X < f(-1) + .4) & (Z < hz + (zr - hz) * q + .45); S = low | up; n = lambda a, d, ax: np.roll(S, d, ax)
            side = ~(np.roll(S, 1, 1) & np.roll(S, -1, 1)) & up & ~low; F = [f(i) for i in range(len(L))]
            for i, c in enumerate(kinds):
                if c in "go": mat[side & (X > F[i]) & (X < F[i + 1])] = glass
            fr = up & ~low & (Z < zr - .6); wind and mat.__setitem__(fr & ~np.roll(S, 1, 2), glass); rear and mat.__setitem__(fr & ~np.roll(S, -1, 2), glass); top = np.roll(S, -1, 0); top[-1] = False; low_ = max(p[1] for p in roof) - min(s.ty) < 2.5; mat[up & ~top & (Y > y1 - .6) & ~(side & low_ & (mat == glass))] = skin
        p = np.pad(S, 1); core = S.copy()
        for a in range(27): i, j, e = a // 9, a // 3 % 3, a % 3; core &= p[i:i + S.shape[0], j:j + S.shape[1], e:e + S.shape[2]]
        q = S & ~core; k.v[q] = mat[q]
        for x in s.wh:
            for sd in (1, -1): z = s.zc + sd * (s.hw - .6); r = max(1, round(s.r)); cube(k, round(x) - r, round(x) + r, 0, 2 * r, math.floor(z), math.floor(z) + 1, wv)
    def done(s): s.g.done()


def lamps(b, y0, y1, u0, u1, m="c_white", kind="n", slope=0., bez="c_black", t=1.2, pad=.08, both=True):
    """фара или фонарь: тёмная оправа и стекло, заворачивается за угол кузова"""
    b.deco(kind, [(u0 - pad, y0 - pad, y1 + pad), (u1 + pad, y0 + slope - pad, y1 + slope * .6 + pad)], bez, .045, both=both); b.deco(kind, [(u0, y0, y1), (u1, y0 + slope, y1 + slope * .6)], m, .13, t, both=both)
def lens(b, kind, u0, u1, a, c, tex=None, bez="c_black", t=1.1, pad=.07):
    """фара картинкой: a (низ, верх) у внутреннего края u0, c у наружного u1"""
    tex = tex or (HEAD if kind == "n" else TAIL); b.deco(kind, [(u0 - pad, a[0] - pad, a[1] + pad), (u1 + pad, c[0] - pad, c[1] + pad)], bez, .045); b.deco(kind, [(u0, *a), (u1, *c)], "", .12, t, tex=tex)
def disc(b, kind, u, y, r, m="c_white", bez="c_chrome", t=1.2, n=10):
    """круглая фара"""
    for sd in (1, -1):
        p = b.on(kind, u, y, sd); d = -1 if kind == "n" else 1; rod(b.k, p - (d * .25, 0, 0), p + (d * .02, 0, 0), r * 1.22, bez, n=n); C = [p + (d * .03, r * 1.2 * math.cos(6.2832 * i / n), r * 1.2 * math.sin(6.2832 * i / n)) for i in range(n)]; quad(b.k, bez, C, (d, 0, 0), .8); P = [p + (d * .08, r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n)) for i in range(n)]
        if m == "pic": U = [uvc("car1", 24 + 8 * math.sin(6.2832 * i / n), 41 - 8 * math.cos(6.2832 * i / n)) for i in range(n)]; f = newell(P)[0] * d < 0; b.k.face("cbill", P[::-1] if f else P, V3(d, 0, 0), t, uv=U[::-1] if f else U)
        else: quad(b.k, m, P, (d, 0, 0), t)
def patch(b, kind, y0, y1, u, m="c_black", off=.06, t=.9, u2=None):
    """тёмное место посередине носа или кормы: решётка, воздухозаборник; u2 ширина сверху (трапеция)"""
    if not u2 or abs(u - u2) < .05: b.deco(kind, [(-u, y0, y1), (u, y0, y1)], m, off, t, both=False)
    else: a, c = (u, u2) if u > u2 else (u2, u); lo = u > u2; b.deco(kind, [(-a, y0, y0 + .02) if lo else (-a, y1 - .02, y1), (-c, y0, y1), (c, y0, y1), (a, y0, y0 + .02) if lo else (a, y1 - .02, y1)], m, off, t, both=False)
def grille(b, y0, y1, u, m="c_black", bars=3, bm="c_chrome", kind="n", fr=None, u2=None):
    if fr: patch(b, kind, y0 - .09, y1 + .09, u + .09, fr, .05, 1, u2 and u2 + .09)
    patch(b, kind, y0, y1, u, m, .09, .8, u2)
    for i in range(bars): y = y0 + (y1 - y0) * (i + .5) / bars; w = u + ((u2 or u) - u) * (i + .5) / bars; b.deco(kind, [(-w * .96, y - .04, y + .04), (w * .96, y - .04, y + .04)], bm, .13, .9, both=False)
def wipers(b, off=.08):
    for f0, f1 in ((-.72, -.12), (.02, .62)): p, q = b.W(0, f0, .05), b.W(0, f1, .13); n = V3(-off, off, 0); bar(b.k, p + n, q + n, .08, "c_black")
def dress(b, doors=(), handles=(), hy=2.95, mir=None, mm=None, sill_=True, hood=.84, hl=None, hm="c_black", dy=None):
    """швы дверей и капота, ручки, зеркала, дворники, колёса, порог"""
    k = b.k; ar = lambda x: max([dy or b.sill + .25] + [b.r + math.sqrt((b.ra + .06) ** 2 - (x - w) ** 2) for w in b.wh if abs(x - w) < b.ra + .06]); cl = lambda x: min(x, b.wh[-1] - math.sqrt(max(0, (b.ra + .06) ** 2 - (b.r - b.sill - .25) ** 2))); [b.seam(x, ar(x), b.ytop(x)) for x in doors]; [b.handle(x, hy, hm) for x in handles]
    if sill_: a, c = b.wh[0] + b.ra + .05, b.wh[-1] - b.ra - .05; b.deco("f", [(a, b.sill, b.sill + .22), (c, b.sill, b.sill + .22)], "c_black", .06); [b.deco("f", [(x, b.sill + .23, b.sill + .29), (y, b.sill + .23, b.sill + .29)], "c_black", .05, .6) for x, y in ((doors[0], cl(doors[-1])),) if len(doors) > 1]
    if hood: xa = b.cab[0][0][0]; b.ridge([q for q in (b.x0 + 1.0, *[x for x in b.tx if b.x0 + 1.2 < x < xa - .2], xa)], hood); b.cross(b.x0 + 1.0, hood)
    if mir: b.mirrors(mir[0], mir[1], mm or b.m)
    b.cab and b.cab[5] and wipers(b)


CARS = []
def car(f): CARS.append(f); return f
SED = dict(top=[(.5, 2.95), (2.6, 3.32), (5.2, 3.5), (13.6, 3.72), (15.4, 3.72), (17.4, 3.55)], sill=.8, wheels=(3.7, 13.7), r=1.2, ra=1.42)
def sedan(k, m, **q):
    b = Body(k, .5, 17.4, 3.55, m=m, **SED); b.lower(5.2, 15.2)
    b.cabin([(5.2, 7.9), (5.75, 8.2), (9.45, 9.55), (9.85, 9.9), (12.85, 12.35), (13.15, 12.6), (14.2, 12.95), (15.2, 13.3)], "bgkgkgb", [(7.9, 5.32), (9.9, 5.5), (12.35, 5.42), (13.3, 5.2)], 2.55); b.saloon(5.6, 14, (8.9, 12.3)); return b
def radiator(b, y0, y1, u, fr="c_chrome", t=1.):
    """решётка картинкой в рамке"""
    b.deco("n", [(-u - .08, y0 - .08, y1 + .08), (u + .08, y0 - .08, y1 + .08)], fr, .06, .95, both=False); b.deco("n", [(-u, y0, y1), (u, y0, y1)], "", .12, t, both=False, tex=GRIL)
def sedan_face(b):
    lens(b, "n", 1.5, 3.7, (2.3, 2.78), (2.46, 2.92)); radiator(b, 2.0, 2.62, 1.3); patch(b, "n", 1.0, 1.42, 1.9, u2=1.5); lens(b, "n", 2.35, 3.15, (1.08, 1.5), (1.12, 1.42), FOG); b.plate_("n", 1.48)
    lens(b, "t", 1.65, 3.85, (2.66, 3.14), (2.6, 3.14)); b.deco("t", [(-1.5, 3.02, 3.1), (1.5, 3.02, 3.1)], "c_chrome", .06, both=False); b.plate_("t", 2.42); patch(b, "t", .85, 1.4, 2.6); b.deco("t", [(1.7, .95, 1.2), (2.3, .95, 1.2)], "c_chrome", .11); b.deco("t", [(-3.2, 2.02, 2.08), (3.2, 2.02, 2.08)], "c_black", .05, both=False)
    dress(b, (5.65, 9.7, 12.75), (8.7, 11.7), mir=(6.35, 3.6)); b.ridge([15.3, 17.0], .84); fin(b.k, 12.4, b.YR(12.4) - .04, 4.5)

@car
def c0(k): b = sedan(k, "c_blue"); sedan_face(b); b.wheels_(pic=True); return b
@car
def c1(k):
    """хэтчбек"""
    b = Body(k, 1.7, 16.2, 3.5, [(1.7, 2.9), (3.4, 3.3), (5.3, 3.6), (14, 3.9), (16.2, 3.9)], .8, (4.6, 13.4), 1.2, 1.42, "c_red", lr=(.35, 0, .05, .2), rear=((0, .84), (.3, .95), (1, .99), (2.2, 1)), crown=.2); b.lower(5.3, 15.9)
    b.cabin([(5.3, 7.9), (5.9, 8.25), (9.7, 9.8), (10.1, 10.15), (13.2, 12.9), (14.6, 13.6), (15.9, 14.9)], "bgkgbb", [(7.9, 5.5), (10.15, 5.72), (12.9, 5.62), (14.9, 5.35)], 2.6, rw=(.1, .12, .1)); b.saloon(5.7, 15, (9.2, 13)); bar(k, (15.0, 5.36, 2.2), (15.0, 5.36, 6.8), .7, "c_red", .14)
    lens(b, "n", 1.85, 3.75, (2.24, 2.82), (2.48, 2.98)); grille(b, 2.45, 2.7, 1.6, bars=1, bm="c_red"); patch(b, "n", 1.0, 1.75, 2.2, u2=1.7); grille(b, 1.1, 1.65, 1.6, bars=2, bm="c_dark"); lens(b, "n", 2.5, 3.2, (1.12, 1.6), (1.2, 1.52), FOG); b.plate_("n", 1.93)
    lens(b, "t", 2.35, 3.95, (2.9, 3.6), (2.85, 3.6)); b.plate_("t", 2.6); patch(b, "t", .85, 1.55, 2.7); b.deco("t", [(-3.1, 2.2, 2.26), (3.1, 2.2, 2.26)], "c_black", .05, both=False)
    dress(b, (5.8, 9.95, 13.0), (8.9, 12.0), 3.05, (6.6, 3.75), "c_black"); bar(k, (14.6, 5.5, 4.5), (15.3, 6.4, 4.5), .07, "c_black"); b.wheels_(pic=True, t=.86); return b
@car
def c2(k):
    """внедорожник"""
    b = Body(k, .8, 17.2, 3.75, [(.8, 3.75), (2.4, 4.05), (5.0, 4.2), (14, 4.35), (17.2, 4.35)], 1.2, (3.9, 13.9), 1.42, 1.66, "c_dark", lf=(.35, 0, .08, .35), lr=(.4, 0, .05, .15), waist=2.7, front=((0, .8), (.3, .93), (.9, .985), (2.2, 1)), rear=((0, .88), (.3, .97), (1, 1), (2, 1)), crown=.18, edge=.38); b.lower(5.0, 17)
    b.cabin([(5.0, 7.0), (5.6, 7.35), (9.3, 9.35), (9.7, 9.7), (13.1, 13), (13.5, 13.3), (16.3, 15.6), (17, 16.2)], "bgkgkgb", [(7, 6.5), (9.7, 6.68), (13, 6.65), (16.2, 6.45)], 2.95, dr=.25); b.saloon(5.4, 16.6, (9, 12.6)); b.arches()
    for sd in (1, -1): z = 4.5 + sd * 2.6; bar(k, (7.8, 6.72, z), (15.2, 6.72, z), .12, "c_chrome", skip="d"); [bx(k, (x, 6.6, z), (.3, .22, .12), "c_black", skip="ud") for x in (8, 15)]
    lens(b, "n", 1.75, 3.8, (2.88, 3.44), (2.94, 3.46), HEADR); grille(b, 2.45, 3.3, 1.35, bars=4, fr="c_chrome", u2=1.5); b.deco("n", [(-3.6, 1.2, 1.9), (3.6, 1.2, 1.9)], "c_black", .06, both=False); b.deco("n", [(-1.5, 1.25, 1.5), (1.5, 1.25, 1.5)], "c_silver", .12, both=False); lens(b, "n", 2.2, 3.0, (1.34, 1.8), (1.36, 1.8), FOG); b.plate_("n", 1.93)
    lens(b, "t", 2.85, 3.95, (2.95, 4.0), (2.95, 4.0), TALL); b.plate_("t", 3.0); b.deco("t", [(-3.6, 1.2, 1.95), (3.6, 1.2, 1.95)], "c_black", .06, both=False); b.deco("t", [(-1.4, 1.25, 1.5), (1.4, 1.25, 1.5)], "c_silver", .12, both=False); b.deco("t", [(-3.4, 2.4, 2.46), (3.4, 2.4, 2.46)], "c_black", .05, both=False)
    dress(b, (5.5, 9.5, 13.3), (8.5, 12.2), 3.5, (6.2, 4.35), "c_black"); b.deco("f", [(5.7, 1.2, 1.6), (12.1, 1.2, 1.6)], "c_black", .07); b.wheels_(.95, pic=True, t=.8); return b
@car
def c3(k):
    """универсал"""
    b = Body(k, .5, 17.5, 3.55, [(.5, 2.95), (2.6, 3.32), (5.2, 3.52), (14, 3.8), (17.5, 3.8)], .8, (3.7, 13.6), 1.2, 1.42, "c_silver", lr=(.35, 0, .05, .2), rear=((0, .84), (.3, .95), (1, .99), (2.2, 1))); b.lower(5.2, 17.2)
    b.cabin([(5.2, 7.9), (5.75, 8.2), (9.45, 9.55), (9.85, 9.9), (12.9, 12.8), (13.2, 13.1), (16.0, 14.9), (17.2, 15.9)], "bgkgkgb", [(7.9, 5.35), (9.9, 5.55), (12.8, 5.55), (15.9, 5.3)], 2.58); b.saloon(5.6, 16.6, (8.9, 12.4))
    for sd in (1, -1): z = 4.5 + sd * 2.3; bar(k, (8.6, 5.6, z), (14.8, 5.52, z), .12, "c_black", skip="d"); [bx(k, (x, 5.46, z), (.3, .2, .12), "c_black", skip="ud") for x in (8.8, 14.6)]
    lens(b, "n", 1.65, 3.65, (2.26, 2.76), (2.46, 2.92)); grille(b, 1.98, 2.58, 1.45, bars=0, fr="c_chrome", u2=1.2); [b.deco("n", [(u, 2.0, 2.56), (u + .06, 2.0, 2.56)], "c_silver", .13, both=False) for u in np.linspace(-1.1, 1.05, 7)]; patch(b, "n", .95, 1.36, 1.9); lens(b, "n", 2.2, 3.0, (.98, 1.4), (1.02, 1.36), FOG); b.plate_("n", 1.44)
    lens(b, "t", 2.4, 3.95, (2.78, 3.48), (2.74, 3.48)); b.plate_("t", 2.55); patch(b, "t", .85, 1.4, 2.7); b.deco("t", [(-3.2, 2.05, 2.11), (3.2, 2.05, 2.11)], "c_black", .05, both=False)
    dress(b, (5.65, 9.7, 13.0), (8.7, 11.9), 3.0, (6.35, 3.65)); b.deco("f", [(5.3, 1.75, 1.9), (12.1, 1.75, 1.9)], "c_black", .06); b.wheels_(pic=True); return b
@car
def c4(k):
    """такси"""
    b = sedan(k, "c_yellow"); sedan_face(b); b.wheels_(pic=True, t=.8)
    b.deco("f", [(5.75, 2.12, 2.72), (12.0, 2.12, 2.72)], "c_white", .06); [b.deco("f", [(x, 2.12 + j * .3, 2.42 + j * .3), (x + .447, 2.12 + j * .3, 2.42 + j * .3)], "c_black", .1, cut=False) for j in (0, 1) for x in np.arange(5.75 + j * .447, 11.6, .894)]; bx(k, (10.2, 5.62, 4.5), (.9, .16, 2.2), "c_black", skip="d"); bx(k, (10.2, 5.98, 4.5), (.7, .6, 2.0), "c_yellow", 1.2, skip="d"); [quad(k, "c_black", [(x, 5.72 + (q % 2) * .25, 3.55 + q * .24), (x, 5.97 + (q % 2) * .25, 3.55 + q * .24), (x, 5.97 + (q % 2) * .25, 3.79 + q * .24), (x, 5.72 + (q % 2) * .25, 3.79 + q * .24)], (d, 0, 0)) for x, d in ((9.79, -1), (10.61, 1)) for q in range(8)]; return b
@car
def c5(k):
    """пикап"""
    b = Body(k, .4, 17.6, 3.75, [(.4, 3.75), (2.2, 4.0), (4.9, 4.15), (17.6, 4.2)], 1.2, (3.7, 13.9), 1.42, 1.68, "c_green", lf=(.35, 0, .06, .3), lr=(.15, .05, 0, 0), waist=2.7, front=((0, .82), (.3, .94), (.9, .985), (2.2, 1)), rear=((0, .97), (.15, 1), (1, 1), (2, 1)), edge=.32, tb=0, nb=.2); b.lower(4.9, 11.6, open_=(11.6, 17.3)); b.arches()
    b.cabin([(4.9, 6.7), (5.45, 7.0), (8.3, 8.35), (8.65, 8.7), (11.0, 10.75), (11.6, 11.2)], "bgkgb", [(6.7, 6.45), (8.7, 6.6), (11.2, 6.5)], 2.95, dr=.25, rw=(.2, .16, .3)); b.saloon(5.3, 11.4, (8, 10.4))
    xa, xb, h, y = 11.62, 17.3, 3.1, 2.75; quad(k, "c_dark", [(xa, y, 4.5 - h), (xb, y, 4.5 - h), (xb, y, 4.5 + h), (xa, y, 4.5 + h)], (0, 1, 0)); [quad(k, "c_green", [(xa, y, 4.5 + s * h), (xb, y, 4.5 + s * h), (xb, 4.22, 4.5 + s * h), (xa, 4.22, 4.5 + s * h)], (0, 0, -s), .8) for s in (1, -1)]; [quad(k, "c_green", [(x, y, 4.5 - h), (x, y, 4.5 + h), (x, 4.22, 4.5 + h), (x, 4.22, 4.5 - h)], (d, 0, 0), .8) for x, d in ((xa, 1), (xb, -1))]
    [quad(k, "c_black", [(xa, 4.24, 4.5 + s * h), (17.35, 4.24, 4.5 + s * h), (17.35, 4.24, 4.5 + s * 3.42), (xa, 4.24, 4.5 + s * 3.42)], (0, 1, 0)) for s in (1, -1)]; quad(k, "c_green", [(xb, 4.23, 4.5 - h), (17.6, 4.23, 4.5 - h), (17.6, 4.23, 4.5 + h), (xb, 4.23, 4.5 + h)], (0, 1, 0)); [bx(k, (xa + .6 + i * 1.5, y + .05, 4.5), (.4, .1, h * 2), "c_black", skip="dbf") for i in range(4)]
    for s in (1, -1): rod(k, (12.0, 4.2, 4.5 + s * 3.0), (12.0, 6.2, 4.5 + s * 2.6), .13, "c_black"); rod(k, (12.0, 6.2, 4.5 + s * 2.6), (14.6, 4.2, 4.5 + s * 3.0), .13, "c_black")
    rod(k, (12.0, 6.2, 1.9), (12.0, 6.2, 7.1), .13, "c_black"); bx(k, (15.2, 3.35, 3.2), (1.8, 1.2, 1.6), "c_wood"); bx(k, (13.2, 3.2, 5.8), (1.2, .9, 1.6), "c_orange")
    lens(b, "n", 1.95, 3.75, (2.86, 3.4), (2.9, 3.42), HEADR); grille(b, 2.45, 3.32, 1.6, bars=2, bm="c_chrome", fr="c_chrome"); b.deco("n", [(-3.7, 1.3, 2.1), (3.7, 1.3, 2.1)], "c_chrome", .1, .85, both=False); patch(b, "n", 1.4, 1.75, 1.5, off=.16); [b.deco("n", [(2.15, 1.4, 1.95), (3.0, 1.42, 1.93)], "", .17, 1.1, tex=FOG)]; b.plate_("n", 1.95)
    lens(b, "t", 3.02, 3.8, (2.72, 3.86), (2.72, 3.86), TALL); b.deco("t", [(2.85, 2.3, 4.1), (2.92, 2.3, 4.1)], "c_black", .05); b.deco("t", [(-.5, 3.7, 3.9), (.5, 3.7, 3.9)], "c_black", .08, both=False); b.deco("t", [(-3.5, 1.35, 2.0), (3.5, 1.35, 2.0)], "c_chrome", .14, .85, both=False); b.plate_("t", 2.4)
    dress(b, (5.35, 8.5, 11.3), (7.6, 10.4), 3.4, (6.0, 4.3), "c_black"); b.seam(11.62, 1.45, 4.2, w=.12); b.wheels_(.95, pic=True, t=.62); return b
@car
def c6(k):
    """минивэн"""
    b = Body(k, .7, 17.3, 3.65, [(.7, 3.2), (2.0, 3.65), (3.7, 4.0), (17.3, 4.1)], .85, (3.6, 14), 1.25, 1.46, "c_white", waist=2.3, lf=(.25, 0, .3, .75), lr=(.35, 0, .05, .12), rear=((0, .9), (.25, .98), (1, 1), (2, 1)), crown=.22, nb=.35); b.lower(3.7, 17.1)
    b.cabin([(3.7, 6.7), (4.5, 7.1), (6.0, 7.4), (6.35, 7.6), (9.1, 9.2), (9.5, 9.55), (13.2, 13.2), (13.55, 13.5), (16.5, 16.1), (17.1, 16.6)], "bgkgkgkgb", [(6.7, 6.35), (9.55, 6.65), (13.2, 6.65), (16.6, 6.5)], 2.95, dr=.28, rw=(.1, .1, .2)); b.saloon(4.2, 16.8, (8.2, 11.4, 14.6))
    lens(b, "n", 1.6, 4.0, (2.48, 3.04), (2.86, 3.3)); grille(b, 2.55, 2.95, 1.35, bars=2, fr="c_chrome"); patch(b, "n", 1.0, 1.7, 2.3, u2=1.9); lens(b, "n", 2.5, 3.25, (1.1, 1.56), (1.16, 1.5), FOG); b.plate_("n", 1.87)
    lens(b, "t", 2.98, 3.85, (2.7, 3.78), (2.7, 3.78), TALL); b.plate_("t", 2.85); patch(b, "t", .9, 1.4, 2.9); b.deco("t", [(-3.4, 2.1, 2.16), (3.4, 2.1, 2.16)], "c_black", .05, both=False)
    dress(b, (6.1, 9.3, 13.4), (8.4, 9.7), 3.25, (5.4, 4.05)); b.deco("f", [(13.5, 3.35, 3.47), (16.8, 3.35, 3.47)], "c_black", .06); b.deco("f", [(5.2, 1.9, 2.05), (12.4, 1.9, 2.05)], "c_grey", .06); b.wheels_(pic=True, t=.95); return b
@car
def c7(k):
    """спортивная"""
    b = Body(k, .5, 17.3, 3.8, [(.5, 2.2), (2.2, 2.85), (4.2, 3.05), (6.4, 3.05), (11.5, 3.35), (13.4, 3.45), (15.6, 3.46), (17.3, 3.3)], .55, (3.6, 14.1), 1.25, 1.36, "c_orange", waist=1.7, lf=(.1, 0, .35, .8), lr=(.45, .05, 0, .15), front=((0, .7), (.45, .88), (1.2, .97), (2.6, 1)), rear=((0, .86), (.3, .95), (1.2, 1), (2, 1)), edge=.55, crown=.1, drop=.27, nb=.4, tb=.2); b.lower(6.4, 15.6)
    b.cabin([(6.4, 9.1), (7.0, 9.45), (11.2, 11.3), (11.5, 11.5), (13.4, 12.0), (15.6, 12.6)], "bgkgb", [(9.1, 4.62), (11.5, 4.72), (12.6, 4.62)], 2.4, rw=(.14, .08, .06)); b.saloon(6.9, 13, (10.4,), 1.5, "c_black")
    lens(b, "n", 1.85, 3.9, (1.86, 2.2), (2.2, 2.52)); patch(b, "n", .72, 1.12, 1.6, u2=2.0); b.deco("n", [(2.3, .8, 1.5), (3.3, .95, 1.4)], "c_black", .06); b.deco("n", [(-3.6, .55, .72), (3.6, .55, .72)], "c_black", .12, both=False); b.plate_("n", 1.2)
    b.deco("t", [(-3.5, 2.44, 2.92), (3.5, 2.44, 2.92)], "c_black", .05, both=False); lens(b, "t", 1.35, 3.75, (2.5, 2.88), (2.48, 2.88)); b.plate_("t", 1.85); patch(b, "t", .6, 1.35, 3.0); [rod(k, (17.0, 1.0, 4.5 + s * u), (17.55, 1.0, 4.5 + s * u), .24, "c_chrome", n=8, ends="c_black") for s in (1, -1) for u in (1.0, 1.6)]
    for s in (1, -1): bar(k, (16.3, 3.3, 4.5 + s * 2.4), (16.6, 4.1, 4.5 + s * 2.4), .14, "c_black", .5); b.deco("f", [(11.6, 1.55, 1.95), (12.55, .95, 2.5)], "c_dark", .05); b.deco("f", [(11.85, 1.55, 1.95), (12.48, 1.08, 2.38)], "c_black", .1, .6)
    g = Sm(k); W_ = [(15.9, 4.12), (16.6, 4.28), (17.4, 4.3), (17.4, 4.14), (16.6, 4.1)]; [g.add("c_orange", [(p[0], p[1], .95), (q[0], q[1], .95), (q[0], q[1], 8.05), (p[0], p[1], 8.05)], ref=V3(16.7, 4.19, 4.5)) for p, q in zip(W_, W_[1:] + W_[:1])]; g.done(); [quad(k, "c_black", [(p[0], p[1] + (.1 if p[1] > 4.2 else -.1), z) for p in W_], (0, 0, z - 4.5)) for z in (.95, 8.05)]
    dress(b, (6.9, 11.35), (10.5,), 2.65, (7.7, 3.2), "c_black", hood=.7); b.ridge([2.4, 4.2, 6.2], .35, "c_black", .1); b.wheels_(.95, .12, pic=True, t=.5); return b
@car
def c8(k):
    """старая угловатая"""
    b = Body(k, .9, 17.1, 3.35, [(.9, 3.25), (5.1, 3.4), (13.4, 3.5), (17.1, 3.4)], .85, (3.9, 13.5), 1.15, 1.35, "c_beige", waist=2.3, front=((0, .96), (.12, 1), (1, 1), (2, 1)), rear=((0, .96), (.12, 1), (1, 1), (2, 1)), lf=(.3, 0, -.05, .1), lr=(.3, 0, 0, .15), nb=0, tb=0, edge=.18, drop=.16, tuck=.2, crown=.08); b.g.c = math.cos(math.radians(20)); b.lower(5.1, 14.4)
    b.cabin([(5.1, 6.9), (5.45, 7.15), (6.5, 7.35), (6.65, 7.45), (9.1, 9.15), (9.45, 9.45), (12.2, 12.1), (12.4, 12.3), (13.2, 12.6), (14.4, 13.3)], "bgkgbgkgb", [(6.9, 5.3), (9.45, 5.4), (13.3, 5.28)], 2.65, dr=.16, ba=.15, bb=.05, ra=.05, rb=0, wk="c_chrome"); b.saloon(5.4, 13.8, (8.6, 11.8), m="c_brown")
    patch(b, "n", 2.35, 3.0, 3.05, off=.05); [b.deco("n", [(-1.75, 2.44 + j * .13, 2.5 + j * .13), (1.75, 2.44 + j * .13, 2.5 + j * .13)], "c_chrome", .1, .9, both=False) for j in range(4)]; disc(b, "n", 2.35, 2.68, .33, "pic", t=1.05); b.deco("n", [(2.9, 2.4, 2.95), (3.35, 2.4, 2.95)], "c_orange", .1)
    lamps(b, 2.4, 2.95, 1.9, 3.1, "c_red", "t", bez="c_chrome"); b.deco("t", [(2.0, 2.45, 2.65), (2.4, 2.45, 2.65)], "c_white", .19); b.deco("t", [(2.75, 2.4, 2.95), (3.1, 2.4, 2.95)], "c_orange", .19)
    for x, d in ((.72, -1), (17.28, 1)): bx(k, (x, 1.75, 4.5), (.3, .4, 6.9), "c_chrome"); [bx(k, (x + d * .16, 1.75, 4.5 + s * 1.9), (.12, .6, .3), "c_black") for s in (1, -1)]; [bx(k, (x - d * .9, 1.75, 4.5 + s * 3.4), (1.6, .36, .16), "c_chrome") for s in (1, -1)]
    b.plate_("n", 1.02); b.plate_("t", 2.45, 1.8); b.deco("f", [(5.0, 2.55, 2.63), (12.4, 2.55, 2.63)], "c_chrome", .06); rod(k, (16.6, .95, 2.6), (17.4, .9, 2.6), .14, "c_steel", ends="c_black")
    dress(b, (5.35, 9.3, 12.35), (8.3, 11.3), 3.0, (6.1, 3.45), "c_chrome", hm="c_chrome", hood=.93); b.ridge([1.1, 5.0], .3, "c_beige", .1, .9); b.wheels_(.75, rim="c_silver", spokes=0, hub="c_chrome", big=.62); return b
@car
def c9(k):
    """сгоревший остов: на дисках, без стёкол, капот задран, внутри пружины сидений"""
    b = Body(k, .6, 17.3, 3.5, SED["top"], .35, (3.7, 13.7), .82, 1.42, "rust", lf=(.4, .1, .15, .5), lr=(.2, .1, .1, .2), waist=1.7); b.ty = [y - .5 for y in b.ty]; b.lower(5.2, 15.2)
    b.cabin([(5.2, 7.9), (5.6, 8.15), (9.45, 9.55), (9.85, 9.9), (12.85, 12.35), (13.25, 12.7), (14.2, 12.95), (15.2, 13.3)], "bobobob", [(7.9, 4.75), (9.9, 4.85), (12.35, 4.8), (13.3, 4.6)], 2.5, wk="c_black", gl=None, inner="c_black", ws=(.14, .06, .1), rw=(.14, .1, .1)); b.saloon(5.6, 14, (), m="c_black")
    r = random.Random(5); soot = lambda c, n: 1 if n[1] > .6 else 0; F_ = []
    for m, P, N, t in b.g.F:
        c = sum(P) / len(P); n = unit(N); q = .3 + .05 * c[1] + r.uniform(0, .05)
        if m == "rust" and n[1] > .75: m, q = ("cnd", .62 + r.uniform(0, .1)) if c[0] < 5.3 or c[1] > 4 else ("rust", .55)  # сверху краска сгорела до серого металла
        F_.append((m, P, N, q))
    b.g.F = F_; patch(b, "n", 1.55, 2.2, 2.9); patch(b, "t", 1.8, 2.5, 3.0); patch(b, "n", .5, 1.0, 2.2); [b.seam(x, .6, b.ytop(x)) for x in (5.65, 9.7, 12.75)]; [disc(b, "n", 2.3, 1.9, .3, "c_black", "c_dark", .5)]
    # моторный отсек и задранный капот
    T = lambda x, f, u=.06: b.T(x, f) + (0, u, 0); [quad(k, "c_black", [T(x0, f0), T(x1, f0), T(x1, f1), T(x0, f1)], (0, 1, 0), .6) for x0, x1 in ((1.5, 2.6), (2.6, 5.0)) for f0, f1 in ((-.8, 0), (0, .8))]; bx(k, (3.4, 3.0, 4.4), (1.8, .5, 2.2), "c_dark", .7, skip="d"); bx(k, (3.3, 3.3, 4.2), (1.2, .22, 1.2), "rust", .5, skip="d"); bx(k, (4.4, 2.95, 6.3), (.7, .5, .9), "c_dark", .6, skip="d")
    H = [(5.0, 3.12, 2.75), (3.05, 5.35, 2.35), (2.55, 5.7, .9)]; h = Sm(k, 60)
    for (x0, y0, w0), (x1, y1, w1) in zip(H, H[1:]):
        for s in (1, -1): h.add("cnd", [(x0, y0, 4.5), (x1, y1, 4.5), (x1, y1 - .1, 4.5 + s * w1), (x0, y0 - .06, 4.5 + s * w0)], n=(.8, .6, 0), t=.6); h.add("rust", [(x0 - .08, y0 - .06, 4.5), (x1 - .08, y1 - .06, 4.5), (x1 - .08, y1 - .16, 4.5 + s * w1), (x0 - .08, y0 - .12, 4.5 + s * w0)], n=(-.8, -.6, 0), t=.42)
    h.done(); bar(k, (3.4, 2.8, 6.4), (3.5, 4.8, 6.4), .09, "c_dark")
    # остовы сидений с пружинами
    for x, z, w in ((8.9, 2.95, 1.9), (8.9, 6.05, 1.9), (12.2, 4.5, 4.6)):
        q = lambda f, y: V3(x + .2 * (y - 1.6), y, z + f * w / 2); [bar(k, q(f, 1.6), q(f, 4.0), .13, "rust", t=.5, skip="lr") for f in (-1, 1)]; bar(k, q(-1, 4.0), q(1, 4.0), .13, "rust", t=.5); [bar(k, q(-1, 2.0 + j * .5), q(1, 2.0 + j * .5), .07, "c_dark", t=.9, skip="lr") for j in range(3)]; bx(k, (x - .8, 1.75, z), (1.6, .35, w), "rust", .35, skip="d")
    b.wheels_(.7, tyre=False, rim="c_dark", spokes=5, big=1., t=.9, n=10); return b

@model(18, 7, 9, 10)
def avto(k, i):
    b = CARS[i](k); b.hollow(12 if i < 9 else 8, 7 if i < 9 else 0); b.done(); L = b.cab[0]; h = b.hw - .1; a, c = (L[0][0] + L[0][1]) / 2, (L[-1][0] + L[-1][1]) / 2; y = b.ytop(a) - .1; c = c if b.x1 - c > 1.6 else b.x1
    q = lambda u0, u1, y0, y1: (u0, y0, b.zc - h, u1, y1, b.zc + h); k.mass = [q(b.x0, a, 0, y), q(a, c, 0, y), q(a, c, y, b.YR((a + c) / 2) - .15)] + ([q(c, b.x1, 0, b.ytop(c))] if c < b.x1 else [])


# ---------- автобусы и грузовики ----------
SEG7 = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def digits(k, txt, o, U, h, n, m="c_orange", w=None):
    """цифры из полосок: o левый нижний угол, U вправо, n наружу"""
    w = w or h * .55; e = h * .14; o, U, Y = V3(*o), V3(*U), V3(0, 1, 0); B = {"a": (0, w, h - e, h), "d": (0, w, 0, e), "g": (0, w, h / 2 - e / 2, h / 2 + e / 2), "f": (0, e, h / 2, h), "e": (0, e, 0, h / 2), "b": (w - e, w, h / 2, h), "c": (w - e, w, 0, h / 2)}
    for i, c in enumerate(txt):
        for q in SEG7[c]: a, b, y0, y1 = B[q]; p = o + U * i * (w + e * 1.8); quad(k, m, [p + U * a + Y * y0, p + U * b + Y * y0, p + U * b + Y * y1, p + U * a + Y * y1], n, 1.2)
def stack(b, kind, u, y0, w, L):
    """столбик фонарей: L [(высота, цвет)] снизу вверх"""
    y = y0; H = sum(h for h, _ in L); b.deco(kind, [(u - .1, y0 - .1, y0 + H + .1), (u + w + .1, y0 - .1, y0 + H + .1)], "c_black", .05, cut=False)
    for h, m in L: b.deco(kind, [(u, y + .04, y + h - .04), (u + w, y + .04, y + h - .04)], m, .11, 1.15, cut=False); y += h
def ear(k, x, y, z, sd, m="c_black", h=1.5, w=.75, out=.6):
    """зеркало автобуса и грузовика на кронштейне"""
    bx(k, (x, y, z + sd * out), (.35, h, w), m); quad(k, "c_chrome", [(x + .22, y + a * h * .44, z + sd * out + c * w * .42) for a, c in ((-1, -1), (-1, 1), (1, 1), (1, -1))], (1, 0, 0), .8); [bar(k, (x + .1, y + q * h * .42, z - sd * .25), (x + .05, y + q * h * .42, z + sd * out), .12, "c_black", skip="lr") for q in (-1, 1)]
def bdoor(k, x0, x1, y0, y1, z=.92, leaves=2):
    """дверь автобуса на борту -z"""
    bx(k, ((x0 + x1) / 2, (y0 + y1) / 2, z + .2), (x1 - x0, y1 - y0, .4), "c_black", skip="f"); w = (x1 - x0 - .2) / leaves
    for i in range(leaves): a = x0 + .1 + i * w; quad(k, "c_glass", [(a + .16, y0 + .25, z - .06), (a + w - .16, y0 + .25, z - .06), (a + w - .16, y1 - .3, z - .06), (a + .16, y1 - .3, z - .06)], (0, 0, -1), 1.15); xx = a + (w - .3 if i == 0 else .3); bar(k, (xx, y0 + 2.4, z - .12), (xx, y0 + 5, z - .12), .1, "c_yellow", skip="f")

@model(44, 13, 11, 3)
def bus(k, i):
    lo, hi, acc = (("c_blue", "c_white", "c_white"), ("c_green", "c_beige", "c_beige"), ("c_silver", "c_silver", "c_navy"))[i]; tour = i == 2; blt, ry = (6.1, 12.3) if tour else (4.7, 10.9); wx = (9.6, 31.2) if not tour else (8.6, 31.5)
    b = Body(k, .75, 43.3, 4.5, [(.75, 3.3), (3.6, 3.3), (4.6, blt), (43.3, blt)], 1.05, wx, 1.75, 2.0, lo, zc=5.5, front=((0, .9), (.3, .965), (.9, 1), (2.4, 1)), rear=((0, .93), (.25, .98), (.7, 1), (2, 1)), lf=(.2, 0, .02, .05), lr=(.35, 0, 0, .02), waist=2.4, drop=.3, edge=0, tuck=.12, crown=.05, nb=.42, tb=.12, sh=0); b.lower(.8, 43.28)
    n = 6 if tour else 7; w = (42.2 - 4.9) / n; L = [(.8, 1.7 if tour else 1.25), (1.35, 2.2 if tour else 1.7), (4.5, 4.7)]; kd = "bg"
    for j in range(n): a = 4.9 + j * w; L += [(a, a + .1), (a + w - .4, a + w - .3)]; kd += "kg"
    L.append((43.28, 42.9)); kd += "b"; gl = "c_glass" if tour else "glass"
    b.cabin(L, kd, [(L[0][1], ry - .15), (4.7, ry), (40, ry), (42.9, ry - .1)], 4.3 if not tour else 4.2, dr=1.05, ws=(.05, .1, .28 if not tour else .12), rw=(.12, .3, .3), ba=.42, bb=.36, ra=.12, rb=.1, sm=(.2, .3), rm=hi, gl=gl, lining=not tour, bul=0, fm=(.8, .5))
    tour and [quad(k, "c_black", [(1.6, blt, 5.5 + sd * 4.1), (42.8, blt, 5.5 + sd * 4.1), (42.6, ry - 1, 5.5 + sd * 4.05), (2, ry - 1, 5.5 + sd * 4.05)], (0, 0, sd)) for sd in (1, -1)]; b.hollow(); b.wheels_(1.1, .15, rim="c_silver", spokes=0, hub="c_dark", big=.62, n=14); fz = b.W(0, 0, .8)
    # нос
    lamps(b, 1.75, 2.3, 2.5, 4.6, slope=.1); b.deco("n", [(-4.4, 1.38, 1.44), (4.4, 1.38, 1.44)], "c_black", .05, both=False); grille(b, 1.6, 2.1, 1.5, bars=2, bm="c_dark"); b.plate_("n", 1.1, 2.0); wipers(b, .1); [ear(k, 1.0, 8.2, 5.5 + sd * 4.2, sd, h=1.8) for sd in (1, -1)]
    # корма
    stack(b, "t", 3.3, 2.0, .75, [(.5, "c_white"), (.5, "c_orange"), (.8, "c_red"), (.8, "c_red")]); patch(b, "t", 1.7, 3.5, 2.6); [b.deco("t", [(-2.5, y, y + .07), (2.5, y, y + .07)], "c_grey", .11, both=False, cut=False) for y in (2.0, 2.5, 3.0)]; b.plate_("t", 1.15, 2.0); b.deco("t", [(-4.0, 1.5, 1.56), (4.0, 1.5, 1.56)], "c_black", .05, both=False)
    if not tour:
        b.deco("f", [(4.8, 3.95, 4.4), (42.9, 3.95, 4.4)], acc, .06); quad(k, "c_black", [b.W(0, f, q) + (-.06, 0, 0) for f, q in ((-.72, .77), (.72, .77), (.72, .97), (-.72, .97))], (-1, 0, 0)); digits(k, ("27", "64")[i], b.W(0, -.66, .79) + (-.2, .02, 0), (.12, 0, -1) * np.array((-1, 0, -1)), .95, (-1, .1, 0), "lampY"); [quad(k, "lampY", [b.W(0, f, q) + (-.12, 0, 0) for f, q in ((a, y), (a + w, y), (a + w, y + .045), (a, y + .045))], (-1, 0, 0)) for a, w, y in ((-.2, .3, .885), (.16, .36, .885), (-.2, .18, .81), (.03, .25, .81), (.33, .14, .81))]
        b.saloon(1.4, 43, (), 1.9, wheel_=False); bx(k, (2.0, 4.2, 5.5), (1.2, 1.6, 8), "c_black", skip="dl")
        for j in range(8):
            for z, wz in ((2.7, 3.2), (8.3, 3.2)):
                x = 6.5 + j * 4.4 + (z > 5) * .8
                if z < 5 and any(a - 1.5 < x < c + .6 for a, c in ((2.4, 6.4), (17.2, 23.2), (36.2, 40.2))): continue
                bar(k, (x, 2.4, z), (x + .5, 6.4, z), wz, ("c_blue", "c_brown")[i], .35, skip="ld")
        [bdoor(k, a, c, 1.35, 9.75) for a, c in ((2.5, 6.3), (17.4, 23.0), (36.4, 40.2))]; [rod(k, (x, 2, 5.5 + q), (x, 10, 5.5 + q), .1, "c_yellow", n=4) for x, q in ((7.5, -1.2), (16.8, 1), (23.6, 1), (35.8, -1))]
        if i == 0: g = Sm(k, 30); T_ = [(26.4, 10.65, 2.9), (27.4, 12.2, 2.5), (36.2, 12.2, 2.5), (37.2, 10.65, 2.9)]; [g.add("c_white", [(a[0], a[1], 5.5 - a[2]), (c[0], c[1], 5.5 - c[2]), (c[0], c[1], 5.5 + c[2]), (a[0], a[1], 5.5 + a[2])], ref=V3(32, 10, 5.5)) for a, c in zip(T_, T_[1:])]; [g.add("c_white", [(a[0], a[1], 5.5 + sd * a[2]) for a in T_], n=(0, .2, sd), t=.9) for sd in (1, -1)]; g.done(); [rod(k, (x, 12.2, 5.5), (x, 12.32, 5.5), 1.1, "c_dark", n=10, ends="c_black") for x in (29.6, 33.6)]; cube(k, 27, 37, 11, 12, 3, 8, 8); [bx(k, (x, 11.0, 5.5), (2.2, .4, 2.4), "c_grey", skip="d") for x in (12, 20)]
        else: [bx(k, (x, 11.05, 5.5), (2.4, .4, 2.6), "c_white", .9, skip="d") for x in (9, 18, 27, 36)]; bx(k, (40.6, 11.1, 5.5), (2.6, .8, 5), "c_grey", skip="d")
    else:
        g = V3; [b.deco("f", [(x, 1.5, 4.6), (x + .07, 1.5, 4.6)], "c_black", .05, .7) for x in (12.2, 16.4, 20.6, 24.8, 28.6, 34.4, 38.4)]; [b.deco("f", [(a, y, y + .07), (c, y, y + .07)], "c_black", .05, .7) for y in (1.5, 4.55) for a, c in ((12.2, 28.6), (34.4, 38.4))]; [b.deco("f", [(x, 2.0, 2.15), (x + .8, 2.0, 2.15)], "c_black", .1) for x in (13.9, 18.1, 22.3, 26.3, 36)]
        b.deco("f", [(6.0, 4.9, 5.0), (18, 4.85, 5.9), (34, 4.85, 5.95), (43, 4.85, 5.95)], "c_navy", .06); b.deco("f", [(27, 4.7, 4.72), (34, 3.4, 4.72), (43, 1.8, 4.72)], "c_navy", .06); b.deco("f", [(24.4, 4.7, 4.72), (26.4, 4.7, 4.72), (33.2, 3.2, 3.5), (33.6, 2.9, 3.3)], "c_orange", .1, cut=False)
        [bdoor(k, a, c, 1.35, 10.4, leaves=1) for a, c in ((2.4, 5.2), (21.4, 24.0))]; g = Sm(k, 30); T_ = [(18, 12.0, 2.9), (19, 12.95, 2.4), (30, 12.95, 2.4), (31.4, 12.0, 2.9)]; [g.add("c_silver", [(a[0], a[1], 5.5 - a[2]), (c[0], c[1], 5.5 - c[2]), (c[0], c[1], 5.5 + c[2]), (a[0], a[1], 5.5 + a[2])], ref=V3(25, 10, 5.5)) for a, c in zip(T_, T_[1:])]; [g.add("c_silver", [(a[0], a[1], 5.5 + sd * a[2]) for a in T_], n=(0, .2, sd), t=.9) for sd in (1, -1)]; g.done()
    b.done(); k.mass = [(.7, 0, 1, 43.3, ry - .3, 10)]

def truck(k, m, xb=8.6, wh=(4.6,), crew=False, rm=None, sill=1.5):
    """кабина грузовика над мотором, рама, задние колёса. xb: зад кабины"""
    b = Body(k, .9, xb, 4.35, [(.9, 5.6), (xb, 5.6)], sill, (4.6,), 1.85, 2.15, m, zc=5.5, front=((0, .88), (.3, .96), (.9, 1), (2.4, 1)), rear=((0, 1), (.1, 1), (1, 1), (2, 1)), lf=(.1, 0, .02, .05), lr=(0, 0, 0, 0), waist=2.6, drop=.3, edge=0, tuck=.1, crown=.02, nb=.3, tb=0, sh=0); b.lower(.95, xb - .02)
    L = [(.95, 1.6), (1.5, 2.1), (4.9, 4.9), (5.3, 5.3)] + ([(5.7, 5.7), (9.6, 9.6)] if crew else []) + [(xb - .02, xb - .1)]; b.cabin(L, "bgkbgb" if crew else "bgkb", [(1.6, 10.2), (5.3, 10.4), (xb - .1, 10.4)], 4.15, dr=.7, ws=(.06, .06, .12), ba=.3, bb=.25, ra=0, rb=0, sm=(.15, .3), rm=rm, rear=False, bul=0, wk="c_black")
    b.saloon(1.5, xb - .1, (5.6,), 3.4); quad(k, "c_dark", [(xb - .25, 5.5, 1.4), (xb - .25, 5.5, 9.6), (xb - .25, 9.9, 9.5), (xb - .25, 9.9, 1.5)], (-1, 0, 0), .8); b.hollow()
    lamps(b, 2.35, 2.95, 2.6, 4.35); grille(b, 3.1, 4.9, 2.9, bars=4, bm="c_dark", fr="c_chrome"); b.deco("n", [(-4.3, 1.5, 2.15), (4.3, 1.5, 2.15)], "c_dark", .08, both=False); b.plate_("n", 1.62, 2.0); b.seam(5.1, 2.6, 5.6); b.seam(1.75, 3.6, 5.6); b.handle(4.2, 4.7, w=.65); wipers(b, .1); [ear(k, 1.45, 8.0, 5.5 + sd * 4.35, sd, h=2.0, w=.8) for sd in (1, -1)]
    for sd in (1, -1): [bx(k, (6.9 if not crew else 7.6, y, 5.5 + sd * 4.2), (.9, .12, .5), "c_dark", skip="d") for y in (1.75, 2.55)]; bx(k, (1.75, 10.15, 5.5 + sd * 2.8), (.45, .3, .5), "c_orange", 1.15, skip="dr")
    b.wheels_(1.1, .15, rim="c_silver", spokes=0, hub="c_dark", big=.6, n=12)
    for x in wh:
        for sd in (1, -1): wheel(k, x, 1.85, 5.5 + sd * 4.2, sd, 1.85, 2.0, rim="c_silver", spokes=0, hub="c_black", big=.6, n=12); z = 5.5 + sd * 3.6; cube(k, round(x) - 2, round(x) + 2, 0, 4, math.floor(z), math.floor(z) + 1, 12)
    b.done(); return b
def frame(k, x0, x1, wh, y=2.9, guard=True, tank=True, tail=True):
    """рама, бак, брызговики, защита сбоку, задний брус с фонарями"""
    [bx(k, ((x0 + x1) / 2, y, 5.5 + s * 1.5), (x1 - x0, .8, .4), "c_dark", skip="lru") for s in (1, -1)]; cube(k, math.floor(x0), math.ceil(x1), 2, 3, 4, 7, 8); bx(k, ((x0 + x1) / 2, y - .2, 5.5), (x1 - x0, .3, 3), "c_black", skip="ulrbf")
    [rod(k, (x, 1.85, 2.8), (x, 1.85, 8.2), .3, "c_dark", n=6) for x in wh]
    for s in (1, -1):
        z = 5.5 + s * 3.9; a = wh[0] - 2.4
        if tank and s > 0: rod(k, (10.2, 2.35, z - .7), (13.4, 2.35, z - .7), .95, "c_silver", n=12, ends="c_silver"); [bx(k, (x, 2.4, z - .7), (.2, 2.0, 2.0), "c_dark", skip="lrb") for x in (10.9, 12.7)]
        elif tank: bx(k, (11.8, 2.4, z + .6), (2.8, 1.6, 1.5), "c_black")
        if guard: g0 = 14.2 if tank else 9.6; [bx(k, ((g0 + a) / 2, h, z), (a - g0, .35, .15), "c_silver", skip="lrd") for h in (1.7, 2.5)]; [bx(k, (x, 2.4, z - s * .15), (.2, 1.6, .15), "c_dark", skip="udlr") for x in (g0 + .5, a - .5)]
        bx(k, (wh[-1] + 2.25, 1.5, 5.5 + s * 3.3), (.1, 1.7, 1.9), "c_black", skip="udbf")
        if tail: bx(k, (x1 + .05, 2.5, 5.5 + s * 3.3), (.3, .75, 2.0), "c_dark"); [quad(k, m, [(x1 + .24, 2.22, 5.5 + s * (2.45 + j * .6)), (x1 + .24, 2.22, 5.5 + s * (2.95 + j * .6)), (x1 + .24, 2.78, 5.5 + s * (2.95 + j * .6)), (x1 + .24, 2.78, 5.5 + s * (2.45 + j * .6))], (1, 0, 0), 1.15) for j, m in enumerate(("c_white", "c_red", "c_orange"))]
    if tail: bx(k, (x1 - .1, 1.75, 5.5), (.35, .45, 8.4), "c_dark"); quad(k, "c_white", [(x1 + .12, 2.2, 4.6), (x1 + .12, 2.2, 6.4), (x1 + .12, 2.65, 6.4), (x1 + .12, 2.65, 4.6)], (1, 0, 0), 1.1)
def shell(k, x0, x1, y0, y1, z0, z1, v=8, open_=False):
    cube(k, x0, x1, y0, y1, z0, z1, v); cube(k, x0 + 1, x1 - 1, y0 + 1, y1 if open_ else y1 - 1, z0 + 1, z1 - 1, 0)
def tape(k, x0, x1, y, z, sd, h=.3, n=8):
    """красно-белая светоотражающая полоса"""
    for i in range(n): a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; quad(k, ("c_red", "c_white")[i % 2], [(a, y, z), (c, y, z), (c, y + h, z), (a, y + h, z)], (0, 0, sd), 1.1)

def g_van(k):
    b = truck(k, "c_white", wh=(27.5,)); frame(k, 8.4, 32.6, (27.5,)); x0, x1, y0, y1, z0, z1 = 9.5, 33, 3.5, 13.3, .9, 10.1; c = V3((x0 + x1) / 2, (y0 + y1) / 2, 5.5); bx(k, c, (x1 - x0, y1 - y0, z1 - z0), "rbl", skip="ud"); bx(k, (c[0], y1 + .05, 5.5), (x1 - x0 - .2, .1, z1 - z0 - .2), "c_white", .95, skip="d"); bx(k, (c[0], y0 + .05, 5.5), (x1 - x0, .1, z1 - z0), "c_dark", skip="u")
    for z in (z0, z1): bx(k, (c[0], y0 + .2, z), (x1 - x0 + .1, .5, .22), "c_silver", skip="lr" + "bf"[z < 5]); bx(k, (c[0], y1 - .1, z), (x1 - x0 + .1, .4, .22), "c_silver", skip="lr" + "bf"[z < 5]); [bx(k, (x, c[1], z), (.35, y1 - y0, .22), "c_silver", skip="ud") for x in (x0 + .1, x1 - .1)]; tape(k, x0 + .4, x1 - .4, y0 + .62, z + (.08 if z > 5 else -.08), 1 if z > 5 else -1)
    for x, d in ((x0, -1), (x1, 1)): [bx(k, (x, y, 5.5), (.22, .4, z1 - z0), "c_silver", skip="bf") for y in (y0 + .2, y1 - .1)]
    bx(k, (x1 + .06, c[1], 5.5), (.1, 9, .12), "c_dark"); [rod(k, (x1 + .15, 4, 5.5 + q), (x1 + .15, 13, 5.5 + q), .09, "c_chrome", n=4) for q in (-3, -1.2, 1.2, 3)]; [bx(k, (x1 + .2, 6.2, 5.5 + q), (.1, .2, 1.0), "c_dark") for q in (-2.6, 1.6)]
    bx(k, (8.9, 11.7, 5.5), (1.3, 2.4, 6), "c_white", skip="r"); [quad(k, "c_dark", [(8.22, 10.8, 5.5 + q), (8.22, 12.6, 5.5 + q), (8.22, 12.6, 7.9 + q), (8.22, 10.8, 7.9 + q)], (-1, 0, 0)) for q in (-2.7, .3)]
    shell(k, 10, 33, 3, 13, 1, 10); k.mass = [(.9, 0, 1.1, 8.6, 10.3, 9.9), (9.5, 0, .9, 33, 13.3, 10.1)]
def g_dump(k):
    b = truck(k, "c_orange", wh=(23.2, 27.2)); frame(k, 8.4, 30.5, (23.2, 27.2), guard=False); g = Sm(k, 20); m = "c_orange"; zc = 5.5
    P0 = [(10.2, 9.6), (9.6, 4.2), (31.0, 4.2), (32.6, 8.6), (31.8, 8.8), (12, 9.6)]; hw = lambda y: 3.7 + (y - 4.2) * .16; O = lambda p, sd, d=0: V3(p[0], p[1], zc + sd * (hw(p[1]) - d))
    for sd in (1, -1):
        g.add(m, [O(p, sd) for p in P0], n=(0, 0, sd)); g.add("c_dark", [O(p, sd, .4) for p in ((10.2, 9.55), (10.0, 4.7), (30.8, 4.7), (31.8, 8.75), (12, 9.55))], n=(0, 0, -sd), t=.9)
        [g.add(m, [O(p, sd), O(q, sd), O(q, sd, .45), O(p, sd, .45)], n=(0, 1, 0), t=1.05) for p, q in (((9.9, 9.6), (12, 9.6)), ((12, 9.6), (32.4, 8.8)))]; [bar(k, O((x, 4.3), sd) + (0, 0, sd * .1), O((x, 9.6 - max(0, x - 12) * .04 - .25), sd) + (0, 0, sd * .1), .45, m, .3, t=.9, skip="lr" + "bf"[sd > 0]) for x in (12.2, 15.4, 18.6, 21.8, 25, 28.2)]; bar(k, O((11, 9.3), sd) + (0, 0, sd * .12), O((32, 8.45), sd) + (0, 0, sd * .12), .3, m, .5, t=.95)
    for (p, q), n in (((P0[0], P0[1]), (-1, 0, 0)), ((P0[1], P0[2]), (0, -1, 0)), ((P0[2], P0[3]), (1, 0, 0)), (((10.5, 9.6), (10.3, 4.7)), (1, 0, 0)), (((30.7, 4.7), (31.9, 8.6)), (-1, 0, 0))): g.add(m, [O(p, 1), O(q, 1), O(q, -1), O(p, -1)], n=n, t=.92)
    [quad(k, m, [(a + .06, 5.0 + 0, zc - w), (a + .06, 5.0, zc + w), (c + .06, 8.0, zc + w), (c + .06, 8.0, zc - w)], (1, -.3, 0), .7) for a, c, w in ((31.35, 32.4, 3.1),)]; [bx(k, (32.2, 8.5, zc + q), (.6, .5, .4), "c_dark") for q in (-3.6, 3.6)]
    g.done(); bx(k, (8.0, 10.95, zc), (5.2, .22, 8.8), m); [bar(k, (5.6 + j * 1.6, 11.15, zc - 4.2), (5.6 + j * 1.6, 11.15, zc + 4.2), .3, m, .25, t=.9) for j in range(3)]; bar(k, (10.3, 9.3, zc), (10.3, 11, zc), 8.6, m, .3)
    # песок горкой
    r = random.Random(4); X, Z = np.linspace(10.5, 31.4, 8), np.linspace(-4.1, 4.1, 6); H = [[8.2 + (0 if i in (0, 7) or j in (0, 5) else 1.5 * math.sin(3.14 * i / 7) * math.sin(3.14 * j / 5) + r.uniform(-.2, .5)) for j in range(6)] for i in range(8)]; q = Sm(k, 60); [q.add("sandb", [(X[a], H[a][c], zc + Z[c]) for a, c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], n=(0, 1, 0), t=.8) for i in range(7) for j in range(5)]; q.done()
    [rod(k, (11.3, 3.2, zc + s), (11.6, 4.6, zc + s), .3, "c_chrome", n=8) for s in (-1, 1)]; shell(k, 10, 31, 4, 9, 1, 10, open_=True); cube(k, 11, 30, 5, 8, 2, 9, 20); cube(k, 6, 11, 10, 11, 2, 9, 8); cube(k, 10, 11, 8, 11, 2, 9, 8); k.mass = [(.9, 0, 1.1, 8.6, 10.6, 9.9), (9.6, 0, 1.2, 32.4, 9.4, 9.8)]
def g_tent(k):
    b = truck(k, "c_blue", wh=(26.5,)); frame(k, 8.4, 32.4, (26.5,)); x0, x1, zc = 9.4, 32.8, 5.5; bx(k, ((x0 + x1) / 2, 3.55, zc), (x1 - x0, .4, 9.2), "c_wood"); hw = 4.55
    for sd in (1, -1):
        z = zc + sd * hw
        for j in range(4): a = x0 + j * (x1 - x0) / 4; bx(k, (a + 2.92, 4.75, z), (5.6, 1.9, .2), "c_blue", .95, skip="lrd"); [bx(k, (a + 2.92, y, z + sd * .14), (5.4, .16, .12), "c_blue", 1.2, skip="lr" + "bf"[sd < 0]) for y in (4.25, 4.75, 5.25)]; bx(k, (a + .06, 4.7, z), (.2, 2.2, .3), "c_dark", skip="ud")
    [bx(k, (x, 4.75, zc), (.2, 1.9, 9.2), "c_blue", .95) for x in (x0, x1)]; bx(k, (x1 + .12, 4.0, zc), (.06, .3, 9), "c_white", 1.1)
    N = 11; X = np.linspace(x0 + .1, x1 - .1, N); prof = [(4.5, 5.6), (4.45, 8.4), (4.35, 11), (3.6, 12.4), (0, 13.1)]; prof = prof + [(-a, y) for a, y in prof[-2::-1]]; g = Sm(k, 45); r = random.Random(2)
    def Q(i, j): a, y = prof[j]; d = (.0 if i % 2 == 0 else .3); e = r_[i][j]; return V3(X[i], y - (d * .8 if y > 11 else 0) - (0 if j not in (0, len(prof) - 1) else e), zc + a * (1 - (d * .16 if .1 < abs(a) else 0) * (1 if 5.7 < y else .3)))
    r_ = [[r.uniform(0, .25) for _ in prof] for _ in X]
    for i in range(N - 1): [g.add("c_beige", [Q(i, j), Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1)], ref=V3(X[i], 8.5, zc), t=1) for j in range(len(prof) - 1)]
    g.done(); [quad(k, "c_beige", [Q(i, j) for j in range(len(prof))], (d, 0, 0), .95) for i, d in ((0, -1), (N - 1, 1))]; [bx(k, (x1 + .02, 8.2, zc + q), (.08, 5.4, .1), "c_dark", skip="l") for q in (-3.2, 3.2)]; [bar(k, (X[i], 5.7, zc + sd * 4.62), (X[i], 5.1, zc + sd * 4.7), .1, "c_dark", skip="lrud") for i in range(0, N, 2) for sd in (1, -1)]
    cube(k, 10, 33, 3, 4, 1, 10, 5); shell(k, 10, 33, 3, 13, 1, 10, 21); cube(k, 10, 33, 3, 4, 1, 10, 5); cube(k, 10, 33, 12, 13, 1, 2, 0); cube(k, 10, 33, 12, 13, 9, 10, 0); k.mass = [(.9, 0, 1.1, 8.6, 10.3, 9.9), (9.4, 0, 1, 32.8, 12.6, 10)]
def g_tank(k):
    b = truck(k, "c_green", wh=(23.6, 27.6)); frame(k, 8.4, 32, (23.6, 27.6)); zc = 5.5; yc, ry, rz, x0, x1, n = 7.7, 3.6, 4.35, 9.8, 32.4, 16; g = Sm(k, 45); O = lambda x, i, q=1: V3(x, yc + math.sin(6.2832 * i / n) * ry * q, zc + math.cos(6.2832 * i / n) * rz * q); m = "c_silver"
    for i in range(n):
        s_ = i % n in (0, n - 1, n // 2, n // 2 - 1) ; g.add("c_orange" if s_ else m, [O(x0, i), O(x1, i), O(x1, i + 1), O(x0, i + 1)], ref=V3(20, yc, zc), t=1.1)
        for x, d in ((x0, -1), (x1, 1)): g.add(m, [O(x, i), O(x, i + 1), O(x + d * .4, i + 1, .8), O(x + d * .4, i, .8)], n=(d, 0, 0)); g.add(m, [O(x + d * .4, i, .8), O(x + d * .4, i + 1, .8), (x + d * .55, yc, zc)], n=(d, 0, 0))
    g.done(); [quad(k, "c_dark", [O(x - .15, i, 1.015), O(x + .15, i, 1.015), O(x + .15, i + 1, 1.015), O(x - .15, i + 1, 1.015)], O(x, i + .5) - (x, yc, zc), .9) for x in (13.4, 21.1, 28.8) for i in range(n)]
    bx(k, (21, 11.35, zc), (17, .14, 1.7), "c_dark"); [rod(k, (x, 11.3, zc), (x, 11.95, zc), .75, m, n=8, ends="c_dark") for x in (15.5, 21, 26.5)]; [(bar(k, (12.5, 12.6, zc + s * .95), (29.5, 12.6, zc + s * .95), .12, "c_dark"), [bar(k, (x, 11.3, zc + s * .95), (x, 12.6, zc + s * .95), .14, "c_dark", skip="lrud") for x in (12.6, 18.2, 23.8, 29.4)]) for s in (1, -1)]
    [bar(k, (33.05, 3.2, zc + 2.2 + q), (33.05, 11.4, zc + 1.0 + q), .14, "c_dark") for q in (0, 1.2)]; [bar(k, (33.05, 3.8 + j * 1.1, zc + 2.1 - j * .16), (33.05, 3.8 + j * 1.1, zc + 3.3 - j * .16), .12, "c_dark", skip="lrd") for j in range(7)]
    [bx(k, (x, 3.75, zc), (1.0, 1.2, 6.6), "c_dark", skip="ud") for x in (12, 21, 29.5)]; bx(k, (18, 3.0, zc + 3.6), (4, 1.4, 1.6), "c_silver"); [bx(k, (16.8 + j * 1.2, 3.0, zc + 4.45), (.7, .7, .2), "c_red", skip="b") for j in range(3)]
    for x, d in ((33.0, 1),): quad(k, "c_orange", [(x + .02, 5.2, zc - 2.6), (x + .02, 5.2, zc - .8), (x + .02, 6.6, zc - .8), (x + .02, 6.6, zc - 2.6)], (d, 0, 0), 1.1)
    w = k.c; q = ((w[..., 1] - yc) / 3.8) ** 2 + ((w[..., 2] - zc) / 4.5) ** 2; I = (w[..., 0] > 10) & (w[..., 0] < 33); k.v[I & (q < 1)] = 8; k.v[I & (q < .42) & (w[..., 0] > 11) & (w[..., 0] < 32)] = 0; cube(k, 11, 13, 3, 5, 3, 8, 8); cube(k, 28, 30, 3, 5, 3, 8, 8); k.mass = [(.9, 0, 1.1, 8.6, 10.3, 9.9), (9.7, 0, 1.3, 32.6, 11.2, 9.7)]
def g_fire(k):
    b = truck(k, "c_red", 13.4, wh=(27,), crew=True); frame(k, 13, 32.6, (27,), guard=False, tank=False); zc, x0, x1 = 5.5, 13.8, 33; g = "c_red"
    b.deco("f", [(1.6, 5.1, 5.45), (13.3, 5.1, 5.45)], "c_white", .06)
    bx(k, ((x0 + x1) / 2, 7.25, zc), (x1 - x0, 7.2, 8.0), g, skip="d"); bx(k, ((x0 + x1) / 2, 10.95, zc), (x1 - x0 + .1, .5, 8.8), "c_silver", .95)
    for sd in (1, -1):
        z = zc + sd * 4.05
        for a, c, y0 in ((14.2, 18.6, 2.6), (18.9, 23.3, 2.6), (29.7, 32.7, 3.7)): bx(k, ((a + c) / 2, (y0 + 10.4) / 2, z), (c - a, 10.4 - y0, .7), "c_silver", skip="b" if sd > 0 else "f"); [quad(k, "c_dark", [(a + .15, y, z + sd * .41), (c - .15, y, z + sd * .41), (c - .15, y + .08, z + sd * .41), (a + .15, y + .08, z + sd * .41)], (0, 0, sd)) for y in np.arange(y0 + .7, 10.2, .85)]; bx(k, ((a + c) / 2, y0 + .3, z + sd * .4), (1.4, .18, .16), "c_black", skip="lrd")
        bx(k, (26.5, 7.5, z), (6.0, 5.8, .7), g); tape(k, 23.7, 29.4, 4.9, z + sd * .4, sd, .35, 6); bx(k, (26.5, 6.4, z + sd * .38), (5.9, .5, .06), "c_white", 1.1); [quad(k, g, [(23.4, 4.6, z + sd * .33), (24.6, 4.6, z + sd * .33), (24.6, 2.9, z + sd * .33), (23.4, 2.4, z + sd * .33)], (0, 0, sd)), quad(k, g, [(29.6, 4.6, z + sd * .33), (29.6, 3.4, z + sd * .33), (29.2, 3.4, z + sd * .33), (28.9, 4.6, z + sd * .33)], (0, 0, sd))]
        A = [(27 - 2.4 * math.cos(math.pi * i / 6), 1.85 + 2.4 * math.sin(math.pi * i / 6)) for i in range(7)]; [quad(k, "c_dark", [(p[0], p[1], z + sd * .3), (q[0], q[1], z + sd * .3), (q[0], q[1], z - sd * 1.2), (p[0], p[1], z - sd * 1.2)], (0, 1, 0)) for p, q in zip(A, A[1:])]
    # лестница на крыше
    for s in (-1.5, 1.5): bar(k, (11, 12.1, zc + s), (32.8, 12.1, zc + s), .3, "c_silver", .55); bar(k, (13, 12.75, zc + s * .8), (31.5, 12.75, zc + s * .8), .22, "c_silver", .4)
    [bar(k, (x, 12.1, zc - 1.5), (x, 12.1, zc + 1.5), .2, "c_silver", skip="lr") for x in np.arange(12, 32.8, 2.2)]; [bx(k, (x, 11.5, zc), (.5, .9, 3.6), "c_dark") for x in (15.5, 30.5)]
    bx(k, (3.2, 10.55, zc), (1.4, .3, 7), "c_dark"); [bx(k, (3.2, 10.95, zc + q), (1.1, .6, 1.8), "lampB") for q in (-2.4, 2.4)]; bx(k, (3.2, 10.95, zc), (1.1, .6, 2.4), "c_white"); bx(k, (.45, 1.75, zc), (.5, .75, 8.5), "c_chrome", .95, skip="r"); quad(k, "c_white", [(.17, 1.55, 4.5), (.17, 1.55, 6.5), (.17, 1.98, 6.5), (.17, 1.98, 4.5)], (-1, 0, 0), 1.2)
    pic = [(33.06, 4, 3.2), (33.06, 4, 7.8), (33.06, 10.2, 7.8), (33.06, 10.2, 3.2)]; quad(k, "c_silver", pic, (1, 0, 0), .95); [quad(k, "c_dark", [(33.12, y, 3.4), (33.12, y, 7.6), (33.12, y + .08, 7.6), (33.12, y + .08, 3.4)], (1, 0, 0)) for y in np.arange(4.9, 10, .85)]; rod(k, (15.5, 11.4, zc - 3.2), (15.5, 11.9, zc - 3.2), .5, "c_dark", ends="c_dark"); rod(k, (15.5, 12.0, zc - 3.2), (13.6, 12.5, zc - 3.2), .3, "c_red", r2=.2, ends="c_black")
    for j in range(5): bar(k, (14.3 + j * 3.6, 11.4, zc + 3.2), (16.6 + j * 3.6, 11.4, zc + 3.2), .5, ("c_dark", "c_red")[j % 2], .4)
    shell(k, 14, 33, 3, 11, 1, 10); k.mass = [(.9, 0, 1.1, 33, 10.8, 9.9)]

@model(34, 14, 11, 5)
def gruz(k, i): (g_van, g_dump, g_tent, g_tank, g_fire)[i](k)


# ---------- уличные постройки ----------
def lathe(k, c, prof, m, n=12, t=1., ang=40, axis=None):
    """тело вращения: prof [(радиус, высота)] снизу вверх, m материал или список по отрезкам; axis: куда смотрит верх (по умолчанию вверх)"""
    g = Sm(k, ang); c = V3(*c); Y = unit(V3(*axis)) if axis is not None else V3(0, 1, 0); X = unit(np.cross(Y, (0, 0, 1) if abs(Y[2]) < .9 else (1, 0, 0))); Z = np.cross(X, Y); O = lambda r, y, i: c + Y * y + X * (r * math.cos(6.2832 * i / n)) + Z * (r * math.sin(6.2832 * i / n))
    for j, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        mm = m if isinstance(m, str) else m[j]; e = V3(y1 - y0, -(r1 - r0), 0); e = unit(e)
        for i in range(n): a = 6.2832 * (i + .5) / n; g.add(mm, [O(r0, y0, i), O(r0, y0, i + 1), O(r1, y1, i + 1), O(r1, y1, i)], n=(X * math.cos(a) + Z * math.sin(a)) * e[0] + Y * e[1], t=t)
    g.done()
def hwall(w, u0, u1, y0, y1, m, holes=(), th=1, inner="c_beige", frame_="c_dark", gl="glass", t=1.):
    """стена с проёмами до самого верха отрезка: holes [(от, до, низ, верх, что)], что: g стекло, o открытый проём; сетка снаружи и внутри, кубики толщиной th"""
    k = w.k; w.fill(u0, u1, y0, y1, -th, 0, MAT[m][2]); e = u0
    def both(a, b, c, d): w.quad(a, b, c, d, 0, m, t); inner and w.quad(a, b, c, d, -th, inner, .85, back=True)
    for a, b, c, d, q in sorted(holes):
        both(e, a, y0, y1); both(a, b, y0, c); both(a, b, d, y1); e = b; w.fill(a, b, c, d, -th, 0, 0 if q == "o" else 7)
        for j, (P, n) in enumerate((([w.at(a, c, 0), w.at(a, c, -th), w.at(a, d, -th), w.at(a, d, 0)], w.u3), ([w.at(b, c, 0), w.at(b, c, -th), w.at(b, d, -th), w.at(b, d, 0)], -w.u3), ([w.at(a, c, 0), w.at(b, c, 0), w.at(b, c, -th), w.at(a, c, -th)], (0, 1, 0)), ([w.at(a, d, 0), w.at(b, d, 0), w.at(b, d, -th), w.at(a, d, -th)], (0, -1, 0)))): (j == 2 and c <= y0) or quad(k, frame_, P, n, .9)
        if q == "g": w.box(a, b, c, d, -.45, -.35, gl, skip="lrud", vox=False, t=1.)
    both(e, u1, y0, y1)
def fr(w, a, b, c, d, e=.25, m="c_dark", z=.12, mid=(), t=1.):
    """рамка вокруг проёма снаружи, mid стойки"""
    for u0, u1, y0, y1 in ((a - e, b + e, d, d + e), (a - e, b + e, c - e, c), (a - e, a, c, d), (b, b + e, c, d)) + tuple((u - .08, u + .08, c, d) for u in mid): w.box(u0, u1, y0, y1, 0, z, m, vox=False, t=t, skip="b")
def awning(k, x0, x1, y1, z0, y0, z1, ms, n=8, val=.8, th=.12):
    """полосатый навес: от стены (y1, z0) вниз к краю (y0, z1) с фестонами"""
    w = (x1 - x0) / n
    for i in range(n):
        a, b, m = x0 + i * w, x0 + (i + 1) * w, ms[i % 2]; P = [(a, y1, z0), (b, y1, z0), (b, y0, z1), (a, y0, z1)]; quad(k, m, P, (0, 1, 0)); quad(k, m, [V3(*p) - (0, th, 0) for p in P], (0, -1, 0), .7); c = (a + b) / 2; V_ = [(a, y0, z1), (b, y0, z1), (b, y0 - val * .7, z1), (c, y0 - val, z1), (a, y0 - val * .7, z1)]; quad(k, m, V_, (0, 0, 1)); quad(k, m, [V3(*p) - (0, 0, .06) for p in V_], (0, 0, -1), .7)
    [quad(k, ms[0], [(x, y1, z0), (x, y0, z1), (x, y0 - val * .7, z1), (x, y1 - .3, z0)], (d, 0, 0), .85) for x, d in ((x0, -1), (x1, 1))]
def flat(k, x0, x1, y, z0, z1, m, t=1., up=True): quad(k, m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, 1 if up else -1, 0), t)
def slabk(k, x0, x1, y0, y1, z0, z1, m, skip="", t=1., vox=True, vm=None): k.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, skip=skip, t=t, vox=vox, vm=vm)
def pw(w, name, a, b, c, d, e=.05, t=1.): w.pic(a, b, c, d, e, name, t)
def cup(k, x, y, z, s=1.):
    lathe(k, (x, y, z), [(.75 * s, 0), (.95 * s, 1.0 * s), (1.0 * s, 1.0 * s), (1.12 * s, 2.0 * s), (1.2 * s, 2.0 * s), (1.2 * s, 2.25 * s), (1.0 * s, 2.45 * s), (0.01, 2.45 * s)], ("c_beige", "c_brown", "c_brown", "c_white", "c_white", "c_white", "c_white"), 12)

def booth(k, m, x0, x1, z0, z1, top, front, left, right, base="c_dark", inner="c_beige", door=(1.2, 6.2), gl="glass", trim="c_dark"):
    """будка: пол, четыре стены с проёмами, дверь сзади распахнута, прилавок и полки внутри"""
    W_ = {q: Side(k, q, x0, x1, z0, z1, oy=1) for q in "fblr"}; slabk(k, x0 - .3, x1 + .3, 0, 1, z0 - .3, z1 + .3, "cnc", skip="d"); flat(k, x0 + 1, x1 - 1, 1.08, z0 + 1, z1 - 1, "c_steel", .8)
    for q, h in (("f", front), ("l", left), ("r", right), ("b", [(door[0], door[1], 1, 9, "o")])): a = 1 if q in "lr" else 0; w = W_[q]; hwall(w, a, w.L - a, 1, top, m, h, inner=inner, gl=gl, frame_=trim)
    for q in "lr": w = W_[q]; w.quad(0, 1, 1, top, 0, m); w.quad(w.L - 1, w.L, 1, top, 0, m)
    flat(k, x0, x1, top - .02, z0, z1, inner, .9, up=False); b = W_["b"]; p, n = b.at(door[1] + .1, 1, .12), b.at(door[1] + 4.7, 1, 1.2)
    for d in (.09, -.09): e = V3(0, 0, -d); A = [n + e, p + e, p + e + (0, 8, 0), n + e + (0, 8, 0)]; k.pic("door2", A if d < 0 else [A[1], A[0], A[3], A[2]], (0, 0, -d))
    quad(k, "c_dark", [n - (0, 0, .09), n + (0, 0, .09), n + (0, 8, .09), n + (0, 8, -.09)], (-1, 0, 0)); a = b.L - 1.4; b.box(a - 2.2, a, 6.6, 8.6, 0, .9, "c_white", vox=False, t=.95, skip="b"); b.pic(a - 2.1, a - .1, 6.7, 8.5, .95, "ac"); b.pic(a - 1.7, a - .1, 2.6, 4.2, .08, "meter"); b.box(a + .3, a + .5, 1, top, 0, .2, "c_steel", vox=False, skip="bud", t=1.)
    return W_

@model(16, 14, 12, 4)
def kiosk(k, i):
    r = random.Random(i + 3); COL = ("c_red", "c_blue", "c_yellow", "c_white", "c_green", "c_orange", "c_navy", "c_beige")
    def press(w, a, b, c, d, e, cw=.9, ch=1.2):
        """обложки журналов рядами за стеклом"""
        nx, ny = int((b - a) / (cw + .12)), int((d - c) / (ch + .14)); gx, gy = (b - a) / nx, (d - c) / ny
        for p in range(nx):
            for q in range(ny): u, y = a + gx * (p + .5), c + gy * (q + .5); m = r.choice(COL); w.quad(u - cw / 2, u + cw / 2, y - ch / 2, y + ch / 2, e, m, r.uniform(.8, 1.15)); w.quad(u - cw / 2 + .08, u + cw / 2 - .08, y + ch * .22, y + ch * .4, e + .05, "c_white" if m != "c_white" else "c_red"); 
    if i == 0:  # печать
        W_ = booth(k, "c_green", 1.4, 14.6, 1.6, 9.6, 10, [(.7, 4.6, 3.2, 8.8, "g"), (5.2, 8, 4.4, 8.8, "o"), (8.6, 12.5, 3.2, 8.8, "g")], [(1.3, 6.7, 3.2, 8.8, "g")], [(1.3, 6.7, 3.2, 8.8, "g")]); f = W_["f"]
        [fr(f, *q) for q in ((.7, 4.6, 3.2, 8.8), (5.2, 8, 4.4, 8.8), (8.6, 12.5, 3.2, 8.8))]; press(f, .8, 4.5, 3.3, 8.7, -.75); press(f, 8.7, 12.4, 3.3, 8.7, -.75); [(fr(W_[q], 1.3, 6.7, 3.2, 8.8, mid=(4,)), press(W_[q], 1.4, 6.6, 3.3, 8.7, -.75)) for q in "lr"]; [W_[q].quad(a, b, 3.2, 8.8, -.8, "c_dark") for q, a, b in (("f", .7, 4.6), ("f", 8.6, 12.5), ("l", 1.3, 6.7), ("r", 1.3, 6.7))]
        f.box(4.9, 8.3, 4.1, 4.4, 0, 1.0, "c_silver", vox=False); [bx(k, (6.6 + j * .75, 4.55, 10.1), (.65, .25 + .12 * (j % 2), .8), COL[j], skip="d") for j in range(4)]
        slabk(k, .6, 15.4, 10, 10.5, .8, 11.2, "c_dark"); slabk(k, 1.4, 14.6, 10.5, 12.3, 1.6, 10.2, "c_green", skip="d"); slabk(k, 1.1, 14.9, 12.3, 12.55, 1.3, 10.5, "c_dark", vox=False); k.pic("sg_book", [(4.7, 10.55, 10.26), (11.3, 10.55, 10.26), (11.3, 12.25, 10.26), (4.7, 12.25, 10.26)], (0, 0, 1)); [k.pic("sg_book", [(x, 10.55, 5.9 - s * 3.2), (x, 10.55, 5.9 + s * 3.2), (x, 12.25, 5.9 + s * 3.2), (x, 12.25, 5.9 - s * 3.2)], (s2, 0, 0)) for x, s, s2 in ((14.67, -1, 1), (1.33, 1, -1))]
        [bx(k, (x, 5.5, 9.72), (.3, 9, .3), "c_dark", skip="ud") for x in (1.6, 14.4)]; quad(k, "c_white", [(12.9, 1.2, 11.4), (14.7, 1.2, 11.4), (14.7, 4.4, 10.7), (12.9, 4.4, 10.7)], (0, 0, 1)); quad(k, "c_dark", [(12.9, 1.2, 10.1), (14.7, 1.2, 10.1), (14.7, 4.4, 10.65), (12.9, 4.4, 10.65)], (0, 0, -1)); [quad(k, m, [(13.1, y, 11.45 - (y - 1.2) * .219), (14.5, y, 11.45 - (y - 1.2) * .219), (14.5, y + h, 11.45 - (y + h - 1.2) * .219), (13.1, y + h, 11.45 - (y + h - 1.2) * .219)], (0, .2, 1)) for y, h, m in ((3.6, .5, "c_red"), (3.1, .15, "c_dark"), (2.75, .15, "c_dark"), (1.6, .9, "c_blue"))]
    elif i == 1:  # цветы
        W_ = booth(k, "c_white", 1.4, 14.6, 1.6, 8.4, 9.6, [(.7, 7.4, 3.6, 8.6, "g"), (8.2, 12.5, 1, 8.8, "o")], [(1.2, 5.6, 3, 8.6, "g")], [(1.2, 5.6, 3, 8.6, "g")], trim="c_green"); f = W_["f"]; fr(f, .7, 7.4, 3.6, 8.6, m="c_green", mid=(4.05,)); fr(f, 8.2, 12.5, 1.3, 8.8, m="c_green"); [fr(W_[q], 1.2, 5.6, 3, 8.6, m="c_green", mid=(3.4,)) for q in "lr"]
        slabk(k, 1.0, 15.0, 9.6, 10.1, 1.2, 8.8, "c_green"); awning(k, 1.0, 15.0, 10, 8.5, 8.6, 11.6, ("c_green", "c_white"), 10); slabk(k, 1.4, 14.6, 10.1, 11.7, 8.0, 8.5, "c_green", skip="d"); slabk(k, 1.4, 14.6, 10.1, 11.7, 1.6, 2.1, "c_green", skip="d"); [slabk(k, a, a + .5, 10.1, 11.7, 2.1, 8, "c_green", skip="dbf") for a in (1.4, 14.1)]; flat(k, 1.9, 14.1, 10.15, 2.1, 8, "c_grey")
        for x, m in ((4.2, "c_red"), (8, "c_orange"), (11.8, "c_red")):  # большие цветы на вывеске
            for j in range(6): a = j * 1.0472; quad(k, m, [(x, 10.9, 8.62), (x + .75 * math.cos(a - .42), 10.9 + .75 * math.sin(a - .42), 8.62), (x + 1.05 * math.cos(a), 10.9 + 1.05 * math.sin(a), 8.62), (x + .75 * math.cos(a + .42), 10.9 + .75 * math.sin(a + .42), 8.62)], (0, 0, 1), 1.1)
            rod(k, (x, 10.9, 8.55), (x, 10.9, 8.75), .32, "c_yellow", 8, ends="c_yellow")
        def pot(x, y, z, m, s=1.):
            lathe(k, (x, y, z), [(.45 * s, 0), (.62 * s, 1.1 * s)], "c_steel", 8, .9); k.blob((x, y + 1.35 * s, z), (1.4 * s, .9 * s, 1.4 * s), "c_leafy", r.randrange(9), sub=1, vox=False, t=1.)
            for j in range(6): a = j * 1.05 + r.uniform(-.3, .3); q = .42 * s if j else 0; c = V3(x + q * math.cos(a), y + (1.6 + r.uniform(0, .22)) * s, z + q * math.sin(a)); e = .23 * s; [quad(k, m, [c + (0, .02, 0), c + (e * math.cos(h * 1.2566), .1 * s, e * math.sin(h * 1.2566)), c + (e * math.cos(h * 1.2566 + 1.2566), .1 * s, e * math.sin(h * 1.2566 + 1.2566))], (0, 1, 0), 1.1 + .1 * (h % 2)) for h in range(5)]
        slabk(k, 1.8, 8.4, 0, 1, 8.7, 11.2, "c_wood", t=.9); slabk(k, 1.8, 8.4, 1, 2.2, 8.7, 9.9, "c_wood", t=1.05, skip="d"); [pot(2.5 + j * 1.3, 1, 10.6, ("c_red", "c_yellow", "c_white", "c_orange", "c_red")[j], .95) for j in range(5)]; [pot(2.9 + j * 1.6, 2.2, 9.3, ("c_white", "c_red", "c_orange", "c_yellow")[j], .95) for j in range(4)]; pot(14.0, 0, 9.8, "c_yellow", 1.3)
        slabk(k, 3, 8, 1, 4, 3.2, 4.4, "c_wood", vox=False)
    elif i == 2:  # мороженое
        W_ = booth(k, "c_white", 1.6, 14.4, 1.6, 8.6, 9.4, [(1.2, 11.6, 4.4, 8.4, "o")], [(1.4, 5.6, 4.4, 8.4, "g")], [(1.4, 5.6, 4.4, 8.4, "g")], trim="c_blue"); f = W_["f"]; fr(f, 1.2, 11.6, 4.4, 8.4, m="c_blue", mid=(8.4,)); [fr(W_[q], 1.4, 5.6, 4.4, 8.4, m="c_blue") for q in "lr"]
        for q in "flr": w = W_[q]; w.box(0, w.L, 1, 1.5, 0, .1, "c_blue", vox=False, t=.9); [w.box(a, a + .5, 1.5, 3.9, 0, .06, "c_orange" if q == "f" else "c_blue", vox=False, t=1.15, skip="b") for a in np.arange(.5, w.L - .4, 1.4)]
        f.box(.6, 12.2, 4.05, 4.48, 0, 1.3, "c_silver", vox=False); awning(k, 1.2, 14.8, 9.6, 8.7, 8.5, 11.4, ("c_blue", "c_white"), 10); slabk(k, 1.1, 14.9, 9.4, 10, 1.1, 9.1, "c_white"); slabk(k, 1.0, 15.0, 9.6, 9.9, 1.0, 9.2, "c_blue", vox=False, skip="ud")
        lathe(k, (8, 9.95, 5.2), [(1.0, 0), (1.0, .25), (.35, .3)], "c_silver", 12)
        c = V3(8, 10.1, 5.2); lathe(k, c, [(.12, 0), (.95, 2.1), (1.02, 2.1), (1.02, 2.35), (.85, 2.35)], ("c_wood", "c_beige", "c_beige", "c_beige"), 12, 1.15); S = lambda q, y, R_, m: lathe(k, q + (0, y, 0), [(R_ * math.cos(a), R_ * math.sin(a)) for a in (-.5, 0, .5, 1.0, 1.5)], m, 12); S(c, 2.55, .95, "c_white"); S(c, 3.35, .55, "c_red"); cube(k, 7, 9, 10, 13, 4, 6, 4)
        slabk(k, 10.8, 14.6, 0, 3.2, 9.4, 11.6, "c_white"); slabk(k, 10.7, 14.7, 3.2, 3.45, 9.3, 11.7, "c_blue", vox=False); [flat(k, a, a + 1.5, 3.5, 9.7, 11.3, "c_glass", 1.4) for a in (11.1, 12.9)]; [quad(k, m, [(x, 1.0, 11.66), (x + .8, 1.0, 11.66), (x + .8, 2.4, 11.66), (x, 2.4, 11.66)], (0, 0, 1), 1.1) for x, m in ((11.2, "c_red"), (12.3, "c_yellow"), (13.4, "c_orange"))]
        [(bx(k, (3.2 + j * 1.1, 2.1 + 3.9, 7.2), (.8, .6, .5), COL[j], skip="d")) for j in range(5)]; slabk(k, 3, 10, 1, 3.6, 3, 4.4, "c_silver", vox=False)
    else:  # кофе
        W_ = booth(k, "c_wood", 1.4, 14.6, 1.6, 8.6, 10.2, [(1.4, 8.2, 4.6, 8.8, "o"), (9.4, 12.2, 2, 8.8, "g")], [(1.2, 5.8, 3, 8.8, "g")], [], inner="c_dark", trim="c_black"); f = W_["f"]
        for q in "flr":
            w = W_[q]; H = {"f": [(1.4, 8.2, 4.6, 8.8), (9.4, 12.2, 2, 8.8)], "l": [(1.2, 5.8, 3, 8.8)], "r": []}[q]
            for y in np.arange(1.2, 10, 1.1): cuts = sorted((a, b) for a, b, c, d in H if c - .5 < y < d + .3); e = 0.; [w.quad(a, b, y, y + .12, .05, "c_black", .8) for a, b in [(e_, c_) for e_, c_ in zip([0.] + [b for a, b in cuts], [a for a, b in cuts] + [w.L])]]
            [fr(w, *q_, m="c_black") for q_ in H]
        f.box(1.0, 8.6, 4.2, 4.68, 0, 1.6, "c_black", vox=False); [bar(k, (x, 3.1, 8.6), (x, 4.2, 10), .15, "c_black") for x in (2.8, 9.4)]; quad(k, "c_wood", [(2.8, 8.9, 8.7), (9.6, 8.9, 8.7), (9.6, 10.4, 11.4), (2.8, 10.4, 11.4)], (0, -1, .5), .7); quad(k, "c_black", [(2.8, 9.05, 8.65), (9.6, 9.05, 8.65), (9.6, 10.55, 11.4), (2.8, 10.55, 11.4)], (0, 1, -.5)); [bar(k, (x, 6.6, 8.6), (x, 9.9, 10.7), .1, "c_silver") for x in (3.0, 9.4)]
        slabk(k, .9, 15.1, 10.2, 10.6, 1.1, 9.4, "c_black"); slabk(k, 1.4, 14.6, 10.6, 12.2, 1.6, 8.4, "c_dark", skip="d"); k.pic("sg_cafe", [(6.4, 10.65, 8.46), (11.4, 10.65, 8.46), (11.4, 12.15, 8.46), (6.4, 12.15, 8.46)], (0, 0, 1)); cup(k, 3.6, 10.6, 7.4 - 1, 1.38); cube(k, 3, 5, 10, 13, 5, 7, 4)
        slabk(k, 2.4, 9.4, 1, 4.2, 6.0, 7.2, "c_wood", vox=False, t=.8); bx(k, (4.2, 5.2, 6.6), (2.0, 2.0, 1.3), "c_silver"); bx(k, (4.2, 5.5, 7.28), (1.4, .5, .1), "c_black"); [cup(k, 6.3 + j * .8, 4.7, 9.6, .3) for j in range(3)]; bx(k, (8, 6.8, 2.9), (9, .2, .7), "c_black"); [bx(k, (4.4 + j * .9, 7.3, 2.9), (.5, .8, .5), COL[j % 8], skip="d") for j in range(8)]
        A = [(12.0, 0, 11.6), (14.2, 0, 11.6), (14.2, 3.8, 10.8), (12.0, 3.8, 10.8)]; quad(k, "c_black", A, (0, 0, 1)); B = [(12.0, 0, 10.0), (14.2, 0, 10.0), (14.2, 3.8, 10.75), (12.0, 3.8, 10.75)]; quad(k, "c_black", B, (0, 0, -1)); [quad(k, "c_white", [(12.3, y, 11.65 - y * .21), (12.3 + w, y, 11.65 - y * .21), (12.3 + w, y + .16, 11.62 - y * .21), (12.3, y + .16, 11.62 - y * .21)], (0, .2, 1)) for y, w in ((3.1, 1.5), (2.6, 1.0), (2.15, 1.4), (1.7, .8), (1.25, 1.2))]; [(rod(k, (x, 0, 10.8), (x, 2.4, 10.8), .1, "c_black", 5), rod(k, (x, 2.4, 10.8), (x, 2.65, 10.8), .6, "c_wood", 10, ends="c_wood"), rod(k, (x, 0, 10.8), (x, .1, 10.8), .5, "c_black", 8, ends="c_black")) for x in (3.4, 5.8, 8.2)]
    k.mass = [(1.2, 0, 1.5, 14.8, (12.4, 11.6, 9.9, 12.1)[i], (9.8, 8.5, 8.7, 8.7)[i])] + ([(7.1, 10.25, 4.3, 8.9, 13.8, 6.1)] if i == 2 else [])

@model(30, 13, 10, 2)
def ostan(k, i):
    old = i == 1; m, rm, sm = ("c_dark", "c_dark", "c_wood") if not old else ("c_white", "c_blue", "c_orange"); x0, x1, z0, z1 = 3.5, 26.5, 1.6, 7.4; slabk(k, 2.2, 27.8, 0, .4, .9, 8.4, "slabs", skip="d", vox=False); yr = 10.6
    X = [x0, 9.25, 15, 20.75, x1]
    YA = lambda z: yr - .05 if not old else yr - .15 + 1.5 * math.sin(3.1416 * ((z - .6) / 8.6 * .78 + .2))
    for x in X: k.box((x, YA(z0) / 2, z0), (.4, YA(z0), .4), m, skip="ud", t=1, vox=False); cube(k, round(x) - 1, round(x) + 1, 0, 11, 1, 2, 8)
    for x in (x0, x1): k.box((x, YA(z1) / 2, z1), (.4, YA(z1), .4), m, skip="ud", t=1, vox=False); cube(k, round(x) - 1, round(x) + 1, 0, 11, 7, 8, 8)
    for a, b in zip(X, X[1:]):  # заднее стекло
        k.box(((a + b) / 2, 5.4, z0), (b - a - .5, 8.6, .12), "glass", vox=False, t=1); cube(k, a, b, 1, 10, 1, 2, 7); [bx(k, ((a + b) / 2, y, z0), (b - a - .4, .22, .26), m, skip="lr") for y in (.95, 9.8)]
        if old: bx(k, ((a + b) / 2, 5.2, z0 + .1), (b - a - .5, .9, .06), "c_blue", 1.1, skip="lr"); bx(k, ((a + b) / 2, 5.2, z0 - .1), (b - a - .5, .9, .06), "c_blue", 1.1, skip="lr")
        else: [bx(k, ((a + b) / 2, 5.6 + q * .4, z0 + .09), (b - a - .5, .16, .05), "c_white", skip="lrud") for q in (0, 1)]
    cube(k, 3, 27, 0, 1, 1, 2, 8); cube(k, 3, 27, 9, 10, 1, 2, 8)
    # левый бок стекло, правый короб с афишей
    k.box((x0, 5.4, 4.5), (.12, 8.6, 5.2), "glass", vox=False, t=1); cube(k, 3, 4, 1, 10, 2, 7, 7); [bx(k, (x0, y, 4.5), (.26, .22, 5.4), m, skip="bf") for y in (.95, 9.8)]
    if not old:
        slabk(k, x1 - .5, x1 + .5, .6, 9.9, z0 + .3, z1 + .2, "c_dark", t=1); [k.pic(q, P, (d, 0, 0)) for q, d, P in (("misc4", 1, [(x1 + .56, 1.8, 7.0), (x1 + .56, 1.8, 2.3), (x1 + .56, 9.2, 2.3), (x1 + .56, 9.2, 7.0)]), ("misc3", -1, [(x1 - .56, 2.6, 2.3), (x1 - .56, 2.6, 7.0), (x1 - .56, 8.6, 7.0), (x1 - .56, 8.6, 2.3)]))]
    else: k.box((x1, 5.4, 4.5), (.12, 8.6, 5.2), "glass", vox=False, t=1); cube(k, 26, 27, 1, 10, 2, 7, 7); [bx(k, (x1, y, 4.5), (.26, .22, 5.4), m, skip="bf") for y in (.95, 9.8)]
    # крыша
    if not old:
        slabk(k, 1.8, 28.2, yr, yr + .75, .7, 9.3, rm, t=1); bx(k, (15, yr + .38, 9.33), (26.4, .3, .08), "c_yellow", 1.05, skip="lrb"); flat(k, 2.4, 27.6, yr + .8, 1.3, 8.7, "roof"); [bx(k, (x, yr - .06, 5), (3.4, .12, .4), "lampY", skip="u") for x in (9, 21)]; [bar(k, (x, yr - .25, z0), (x, yr - .25, 8.8), .3, m, .5, skip="u") for x in X]
    else:
        g = Sm(k, 60); N = 8; Q = [(.6 + 8.6 * j / N, yr + .15 + 1.5 * math.sin(3.1416 * (j / N * .78 + .2))) for j in range(N + 1)]
        for (a, b), (c, d) in zip(Q, Q[1:]): g.add("c_blue", [(1.8, b, a), (28.2, b, a), (28.2, d, c), (1.8, d, c)], n=(0, 1, 0), t=1.1); g.add("c_blue", [(1.8, b - .2, a), (28.2, b - .2, a), (28.2, d - .2, c), (1.8, d - .2, c)], n=(0, -1, 0), t=.8); [k.fill(V3(15, (b + d) / 2 - .4, (a + c) / 2), V3(13, .5, .55), np.eye(3), 8)]
        g.done(); [quad(k, "c_white", [(x, b, a), (x, d, c), (x, d - .2, c), (x, b - .2, a)], (e, 0, 0)) for x, e in ((1.8, -1), (28.2, 1)) for (a, b), (c, d) in zip(Q, Q[1:])]
        for a, y, e in ((Q[0][0], Q[0][1], -1), (Q[-1][0], Q[-1][1], 1)): quad(k, "c_white", [(1.8, y, a), (28.2, y, a), (28.2, y - .2, a), (1.8, y - .2, a)], (0, 0, e))
        for x in X[::2]: [bar(k, (x, b - .32, a), (x, d - .32, c), .2, m, .25, skip="lr") for (a, b), (c, d) in zip(Q, Q[1:])]
        cube(k, 3, 27, 10, 11, 1, 2, 8); [cube(k, x, x + 1, 10, 12, 7, 8, 8) for x in (3, 26)]
    # скамейка, урна, расписание
    a, b = (6.2, 18.2); [bx(k, ((a + b) / 2, 2.25, 2.9 + q * .62), (b - a, .22, .5), sm, .92 + .08 * q) for q in range(4)]; [bx(k, ((a + b) / 2, 3.4 + q * .7, 2.35 - q * .06), (b - a, .5, .2), sm, .95) for q in range(2)]; cube(k, a, b, 2, 3, 2, 5, 5)
    for x in (7.2, 12.2, 17.2): bar(k, (x, .4, 3.8), (x, 2.15, 3.8), .3, m, .9, skip="ud"); bar(k, (x, 2.1, 2.5), (x, 4.4, 2.2), .25, m, .2); cube(k, x, x + 1, 0, 2, 3, 4, 8)
    for q, (u, v, y0, y1) in (("misc2", (19.4, 21.9, 4.2, 7.4)), ("misc3", (22.3, 25.5, 4.2, 7.4))) if old else (("misc2", (21.5, 25.0, 3.6, 7.6)),): bx(k, ((u + v) / 2, (y0 + y1) / 2, z0 + .3), (v - u + .3, y1 - y0 + .3, .2), m); k.pic(q, [(u, y0, z0 + .46), (v, y0, z0 + .46), (v, y1, z0 + .46), (u, y1, z0 + .46)], (0, 0, 1))
    lathe(k, (22.4, .4, 3.2), [(.6, 0), (.7, 1.9), (.78, 1.9), (.78, 2.1), (.6, 2.1), (.55, 1.4), (.01, 1.4)], ("c_steel",) * 4 + ("c_black",) * 2, 10); cube(k, 22, 23, 0, 2, 3, 4, 8)
    # знак остановки
    rod(k, (28.6, 0, 8.6), (28.6, 12.6, 8.6), .16, "c_silver", 8); cube(k, 28, 29, 0, 12, 8, 9, 8); bx(k, (28.6, 11.2, 8.6), (.14, 2.6, 2.2), "c_blue", 1.1)
    for d in (1, -1):
        F = lambda z, y: (28.6 + d * .1, y, 8.6 + z); quad(k, "c_white", [F(-.8, 10.5), F(.8, 10.5), F(.8, 12.1), F(-.8, 12.1)], (d, 0, 0), 1.1); H = lambda z, y: (28.6 + d * .15, y, 8.6 + z); quad(k, "c_dark", [H(-.62, 10.85), H(.62, 10.85), H(.62, 11.9), H(-.62, 11.9)], (d, 0, 0)); G = lambda z, y: (28.6 + d * .2, y, 8.6 + z); quad(k, "c_white", [G(-.5, 11.3), G(.5, 11.3), G(.5, 11.75), G(-.5, 11.75)], (d, 0, 0)); [quad(k, "c_dark", [H(z - .16, 10.6), H(z + .16, 10.6), H(z + .16, 10.85), H(z - .16, 10.85)], (d, 0, 0)) for z in (-.38, .38)]
    k.mass = [(1.8, 10.4, .8, 28.2, 11.6, 9.2), (3.3, 0, 1.2, 26.8, 10.4, 7.4)]

@model(44, 38, 8, 4)
def bill(k, i):
    x0, x1, y0, y1, zc, t = 2.5, 41.5, 16, 35.5, 4, 1.1; cx = (22, 22, 13, 22)[i]; fm = ("c_dark", "c_white", "c_steel", "c_black")[i]; old = i == 2
    slabk(k, cx - 3.4, cx + 3.4, 0, 1.2, .8, 7.2, "cnc", skip="d"); slabk(k, cx - 2.6, cx + 2.6, 1.2, 1.7, 1.6, 6.4, "cnc", skip="d", vox=False)
    if i != 3: rod(k, (cx, 1.5, zc), (cx, y0 + .1, zc), 1.5, "sheet" if not old else "rust", 14, .9); rod(k, (cx, 1.7, zc), (cx, 2.1, zc), 2.1, fm, 14, ends=fm); [bx(k, (cx + 1.8 * math.cos(a), 2.25, zc + 1.8 * math.sin(a)), (.3, .35, .3), "c_steel", skip="d") for a in np.arange(8) * .7854]
    else: [k.box((cx + q, (y0 + 1) / 2, zc), (1.4, y0 - 1, 2.6), "c_dark", skip="ud", t=1, vox=False) for q in (-1.7, 1.7)]; [bx(k, (cx, y, zc), (2, .5, 1.4), "c_steel") for y in np.arange(3.5, 15, 2.9)]
    cube(k, cx - 2, cx + 2, 0, y1 - 1, 2, 6, 8); cube(k, x0, x1, y0, y1, 3, 5, 8); cube(k, x0, x1, y0, y0 + 1, 2, 6, 8)
    for sd in (1, -1):
        z = zc + sd * t; w = Side(k, "f" if sd > 0 else "b", x0, x1, zc - t, zc + t); n = (i if sd > 0 else i + 1) % 4 + 1; L = w.L; e = .5; w.quad(0, L, y0, y1, 0, "c_silver", .9); w.pic(e, L - e, y0 + e, y1 - e, .06, f"bill{n}")
        for a, b, c, d in ((0, L, y0, y0 + e), (0, L, y1 - e, y1), (0, e, y0 + e, y1 - e), (L - e, L, y0 + e, y1 - e)): w.box(a, b, c, d, 0, .35, fm, vox=False, t=1., skip="b")
        if i == 1: [w.quad(a, a + .1, y0 + e, y1 - e, .12, "c_dark", .9) for a in np.arange(e + 1.58, L - 1, 1.58)]  # щит из поворотных полос
        if old:  # отклеился угол
            P = [w.at(L - 9, y1 - e, .12), w.at(L - e, y1 - e, .12), w.at(L - e, y1 - 8, .12), w.at(L - 3.4, y1 - 6.4, .12), w.at(L - 5.2, y1 - 3.4, .12)]; quad(k, "c_silver", P, w.n, .85); [quad(k, "c_grey", [w.at(L - e, y1 - h, .16), w.at(L - e, y1 - h - .1, .16), w.at(L - 6.4 + h * .45, y1 - h - .1, .16), w.at(L - 6.4 + h * .45, y1 - h, .16)], w.n) for h in (1.6, 3, 4.4)]; q = [w.at(L - 9, y1 - e - .1, .2), w.at(L - 5.2, y1 - 3.4, .2), w.at(L - 3.4, y1 - 6.4, .25), w.at(L - 6.6, y1 - 6.8, 1.6), w.at(L - 9, y1 - 4.6, 1.3)]; quad(k, "c_white", q, w.n, .9); quad(k, "c_white", q, -w.n, .7)
        # мостик для расклейщика и лампы
        w.box(.4, L - .4, y0 - 1.3, y0 - 1.1, .3, 2.6, "c_steel", vox=False, t=.9); [bar(k, w.at(a, y0 - 1.2, 0), w.at(a, y0 - 1.2, 2.6), .2, fm, .35, skip="l") for a in np.arange(1.5, L, 5.85)]; [bar(k, w.at(.4, y0 - 1.1 + h, 2.5), w.at(L - .4, y0 - 1.1 + h, 2.5), .12, fm, skip="lr") for h in (1.2, 2.2)] if i != 3 else None; [bar(k, w.at(a, y0 - 1.1, 2.5), w.at(a, y0 + 1.1, 2.5), .12, fm, skip="lrud") for a in np.linspace(.5, L - .5, 7)] if i != 3 else None
        for a in np.linspace(5, L - 5, 4):
            top = i in (0, 3); y = y1 + .5 if top else y0 - 1; bar(k, w.at(a, y1 if top else y0 - 1.1, 0), w.at(a, y1 + 1.2 if top else y0 - .8, 2.3), .14, fm, skip="lr"); p = w.at(a, y1 + 1.15 if top else y0 - .6, 2.4); bx(k, p, (1.5, .35, .8), "c_dark"); quad(k, "lampY", [p + (-.6, -.2 if top else .2, -.3), p + (.6, -.2 if top else .2, -.3), p + (.6, -.2 if top else .2, .3), p + (-.6, -.2 if top else .2, .3)], (0, -1 if top else 1, 0))
    for x, d in ((x0, -1), (x1, 1)): quad(k, fm, [(x, y0, zc - t - .3), (x, y0, zc + t + .3), (x, y1, zc + t + .3), (x, y1, zc - t - .3)], (d, 0, 0))
    flat(k, x0, x1, y1 + .02, zc - t - .3, zc + t + .3, fm); flat(k, x0, x1, y0 - .02, zc - t - .3, zc + t + .3, fm, .8, up=False)
    lx = cx + (1.75 if i != 3 else 0); lz = zc + (0 if i != 3 else 1.7)  # лестница по столбу
    if i != 3: [bar(k, (lx + .5, 5.5, lz + q), (lx + .5, y0 - 1.2, lz + q), .12, "c_steel", skip="lr") for q in (-.6, .6)]; [bar(k, (lx + .5, y, lz - .6), (lx + .5, y, lz + .6), .1, "c_steel", skip="lr") for y in np.arange(6, y0 - 1.3, 1.1)]; k.pic("misc1", [(cx - .9, 3, zc + 1.62), (cx + .9, 3, zc + 1.62), (cx + .9, 5.4, zc + 1.62), (cx - .9, 5.4, zc + 1.62)], (0, 0, 1)); bx(k, (cx, 4.2, zc + 1.3), (1.9, 2.5, .6), "c_grey", skip="bf")
    k.mass = [(x0, y0 - .5, zc - t - .3, x1, y1, zc + t + .3), (cx - 1.5, 0, zc - 1.5, cx + 1.5, y0 - .5, zc + 1.5)]

def steps(k, x0, x1, z0, z1, y0, n, h, m, ax, sg):
    """ступени: n штук высотой h от y0 вверх; ax вдоль чего подъём, sg в какую сторону он идёт"""
    for i in range(n):
        a, b = (x0, x1) if ax == "x" else (z0, z1); L = (b - a) / n; p, q = (a + i * L, a + (i + 1) * L) if sg > 0 else (b - (i + 1) * L, b - i * L); y = y0 + (i + 1) * h; X = (p, q, z0, z1) if ax == "x" else (x0, x1, p, q); flat(k, X[0], X[1], y, X[2], X[3], m); e = p if sg > 0 else q
        quad(k, m, [(e, y - h, z0), (e, y - h, z1), (e, y, z1), (e, y, z0)] if ax == "x" else [(x0, y - h, e), (x1, y - h, e), (x1, y, e), (x0, y, e)], (-sg, 0, 0) if ax == "x" else (0, 0, -sg), .8); flat(k, *( (X[0], X[1], y + .06, e + (0 if sg > 0 else -.18), e + (.18 if sg > 0 else 0)) if ax == "z" else (e + (0 if sg > 0 else -.18), e + (.18 if sg > 0 else 0), y + .06, X[2], X[3])), "c_yellow", .9) if i in (0, n - 1) else None
        cube(k, X[0], X[1], 0, max(1, round(y)), X[2], X[3], 3)
def pylon(k, x, z, h, m="c_dark"):
    """столб с вывеской метро"""
    k.box((x, h / 2, z), (.7, h, .7), m, skip="d", t=1, vox=False); cube(k, round(x) - 1, round(x) + 1, 0, h, round(z) - 1, round(z) + 1, 8); slabk(k, x - 1.2, x + 1.2, 0, .8, z - 1.2, z + 1.2, "cnc", skip="d", vox=False); bx(k, (x, h - 2, z), (4.4, 3.2, .9), "c_red"); [k.pic("sg_metro", [(x - 2 * d, h - 3, z + d * .52), (x + 2 * d, h - 3, z + d * .52), (x + 2 * d, h - 1, z + d * .52), (x - 2 * d, h - 1, z + d * .52)], (0, 0, d)) for d in (1, -1)]

@model(44, 24, 28, 2)
def metro(k, i):
    x0, x1, z0, z1, F = 3, 38, 4, 20, 4; T = 17; mw, inn = (("c_steel", "alw") if i == 0 else ("sty", "trv")); xs, xe = 17, 32  # лестница вниз от xs до xe
    # цоколь: площадка на высоте F, широкие ступени спереди, спуск внутри до земли
    cube(k, x0, xs, 0, F, z0, z1, 3); cube(k, xe, x1, 0, F, z0, z1, 3); st = "grn" if i == 0 else "grr"
    for a, b, c, d, n in ((x0, z1, x1, z1, (0, 0, 1)), (x0, z0, x1, z0, (0, 0, -1)), (x0, z0, x0, z1, (-1, 0, 0)), (x1, z0, x1, z1, (1, 0, 0))): quad(k, st, [(a, 0, b), (c, 0, d), (c, F, d), (a, F, b)], n)
    flat(k, x0, xs, F, z0, z1, "slabs"); flat(k, xe + 1, x1, F, z0, z1, "slabs"); steps(k, 4, 16, z1, 26.4, 0, 4, 1, "slabs", "z", -1)
    for x in (3.4, 16.6): slabk(k, x - .6, x + .6, 0, 2.6, z1, 26.6, st, skip="db"); slabk(k, x - .6, x + .6, 2.6, 4.4, z1, 23.2, st, skip="db"); [rod(k, (x, y0, z), (x, y1, z), .12, "c_chrome", 6) for z, y0, y1 in ((26, 2.6, 5.2), (23.4, 2.6, 6.2), (20.6, 4.4, 7.6))]; bar(k, (x, 5.2, 26.2), (x, 7.6, 20.4), .22, "c_chrome")
    rod(k, (10, 0, 26.2), (10, 3, 26.2), .12, "c_chrome", 6); rod(k, (10, 4, 20.6), (10, 7, 20.6), .12, "c_chrome", 6); bar(k, (10, 3, 26.4), (10, 7, 20.4), .2, "c_chrome")
    steps(k, .2, 3, 8, 16, 0, 4, 1, "slabs", "x", 1); [slabk(k, .2, 3, 0, 4.2, z - .4, z + .4, st, skip="d", vox=False) for z in (7.6, 16.4)]  # боковой вход
    n = 8; w0, w1 = z0 + 2, z1 - 2; cube(k, xs, xe, 0, F, z0, z1, 0)
    for a, b in ((z0, w0), (w1, z1)): cube(k, xs, xe, 0, F, a, b, 3); flat(k, xs, xe, F, a, b, "slabs")
    for j in range(n):
        p, q = xs + j * 1.5, xs + (j + 1) * 1.5; y = F - (j + 1) * .5; flat(k, p, q, y + .02, w0, w1, "slabs", .9); quad(k, "cnc", [(p, y, w0), (p, y, w1), (p, y + .5, w1), (p, y + .5, w0)], (1, 0, 0), .75); cube(k, p, q, 0, max(0, round(y)), w0, w1, 3)
    flat(k, xs + n * 1.5, xe, .06, w0, w1, "slabs", .6); [quad(k, "trv" if i else "alw", [(xs, 0, z), (xe, 0, z), (xe, F, z), (xs, F, z)], (0, 0, d), .8) for z, d in ((w0, 1), (w1, -1))]; [bar(k, (xs + .3, F + 3, z), (xs + 12, 3.2, z), .2, "c_chrome") for z in (w0 + .3, 12, w1 - .3)]; [rod(k, (xs + a, F - a / 3 + (0 if z != 12 else 0), z), (xs + a, F + 3 - a / 3, z), .1, "c_chrome", 5) for a in (.6, 6, 11.4) for z in (w0 + .3, 12, w1 - .3)]
    # тёмный портал: чёрная стена, рама, лампы, указатель
    cube(k, xe, xe + 1, 0, T - 3, z0 + 1, z1 - 1, 3); quad(k, "c_black", [(xe - .02, 0, w0), (xe - .02, 0, w1), (xe - .02, 8.4, w1), (xe - .02, 8.4, w0)], (-1, 0, 0), .5); quad(k, inn, [(xe - .02, 8.4, z0 + 1), (xe - .02, 8.4, z1 - 1), (xe - .02, T - 3, z1 - 1), (xe - .02, T - 3, z0 + 1)], (-1, 0, 0), .85); quad(k, inn, [(xe + 1, F, z0 + 1), (xe + 1, F, z1 - 1), (xe + 1, T - 3, z1 - 1), (xe + 1, T - 3, z0 + 1)], (1, 0, 0), .8)
    for z in (w0, w1): bx(k, (xe - .3, 4.2, z), (.7, 8.4, .5), "c_steel"); 
    bx(k, (xe - .3, 8.5, 12), (.8, .5, w1 - w0 + .5), "c_steel"); [quad(k, "c_dark", [(xe - .06, 0, z), (xe - .06, 0, z + .14), (xe - .06, 8.2, z + .14), (xe - .06, 8.2, z)], (-1, 0, 0)) for z in np.linspace(w0 + 1.6, w1 - 1.7, 6)]
    k.pic("sg_metro", [(xe - .1, 9.4, 9), (xe - .1, 9.4, 15), (xe - .1, 12.4, 15), (xe - .1, 12.4, 9)], (-1, 0, 0)); [bx(k, (x, T - 3.2, z), (4, .2, .6), "lampY", skip="u") for x in (10, 20, 28) for z in (8.5, 15.5)]
    k.pic("misc3", [(x0 + 1.1, F + 2.4, 15), (x0 + 1.1, F + 2.4, 9.6), (x0 + 1.1, F + 7.8, 9.6), (x0 + 1.1, F + 7.8, 15)], (1, 0, 0)); [(k.box((14.6, F + 1.6, z), (3, 3.2, 1), "c_silver", skip="d", t=.95), bx(k, (14.6, F + 3.3, z), (3.1, .2, 1.1), "c_dark", skip="d"), bx(k, (13.2, F + 3.45, z), (.5, .12, .5), "lampB", skip="d")) for z in (6.7, 12, 17.3)]
    W_ = {q: Side(k, q, x0, x1, z0, z1, oy=F) for q in "fblr"}; top = T - 3
    if i == 0:  # стеклянный павильон
        for q in "fblr":
            w = W_[q]; op = {"f": (1.4, 12.8), "l": (4, 12), "b": None, "r": None}[q]; C = [a for a in (np.linspace(0, w.L, 8) if q in "fb" else np.linspace(0, w.L, 5))]; C = [c for c in C if not (op and op[0] + .1 < c < op[1] - .1)] + (list(op) if op else []); C = sorted(C); w.fill(0, w.L, F, top, -1, 0, 7); w.fill(0, w.L, top - 1, top, -1, 0, 8)
            for a, b in zip(C, C[1:]):
                if op and a >= op[0] - .1 and b <= op[1] + .1: w.fill(a, b, F, top - 1, -1, 0, 0); w.box(a, b, top - 2.2, top, -.4, 0, "c_dark", vox=False, t=1.); continue
                w.box(a + .2, b - .2, F + .5, top - .2, -.36, -.24, "glass", vox=False, skip="lrud", t=1.); w.box(a, b, F, F + .5, -.5, 0, "c_dark", vox=False, t=1., skip="lrd"); w.box(a, b, F + 6.1, F + 6.3, -.45, -.1, "c_dark", vox=False, t=1., skip="lr"); [w.quad(a + .4, b - .4, F + 3.4 + e, F + 3.55 + e, -.2, "c_white") for e in (0, .35)]
            for c in C[:-1] if q != "b" else C[:-1]: w.box(c - .22, c + .22, F, top, -.6, .05, "c_dark", vox=False, t=1., skip="ud"); w.fill(max(0, c - .5), min(w.L, c + .5), F, top, -1, 0, 8)
        slabk(k, 1, 42.4, top, top + 1.2, 1.4, 24.6, "c_silver", t=1.05); slabk(k, .8, 42.6, top + 1.2, top + 1.5, 1.2, 24.8, "c_dark", vox=False); flat(k, 1.6, 41.8, top + 1.56, 2, 24, "rofl"); bx(k, (21.7, top + .55, 24.64), (41.4, .5, .1), "c_red", 1.1, skip="b"); [bar(k, (x, F, 23.4), (x, top, 22.4), .5, "c_dark") for x in (20, 38)]; [cube(k, x, x + 1, 0, top, 22, 24, 8) for x in (20, 37)]; [slabk(k, x - 1, x + 1, 0, F, 22.4, 24.4, st, skip="d", vox=False) for x in (20, 38)]; cube(k, 40, 41, 0, top, 12, 14, 8); k.box((40.4, top / 2, 13), (.6, top, .6), "c_dark", vox=False, skip="ud", t=1)
        k.pic("sg_metro", [(7, top + 1.7, 24.4), (13, top + 1.7, 24.4), (13, top + 4.7, 24.4), (7, top + 4.7, 24.4)], (0, 0, 1)); slabk(k, 6.8, 13.2, top + 1.5, top + 4.9, 23.6, 24.35, "c_dark", vm=8); [k.box((x, top + 2.4, 9), (3, 1.8, 3), "c_silver", skip="d", t=.95) for x in (26, 32)]; [rod(k, (x, top + 3.3, 9), (x, top + 3.45, 9), 1, "c_dark", 10, ends="c_black") for x in (26, 32)]; ytop = top + 1.5
    else:  # каменный павильон с колоннами
        for q in "fblr":
            w = W_[q]; hs = {"f": [(1.6, 12.4, F, F + 8.4, "o"), (16, 21, F + 2, F + 8.4, "g"), (22.5, 27.5, F + 2, F + 8.4, "g"), (29, 33.4, F + 2, F + 8.4, "g")], "b": [(2, 7, F + 2, F + 8.4, "g"), (15, 20, F + 2, F + 8.4, "g"), (28, 33, F + 2, F + 8.4, "g")], "l": [(4.5, 11.5, F, F + 8.4, "o")], "r": [(2.5, 7, F + 2, F + 8.4, "g"), (9, 13.5, F + 2, F + 8.4, "g")]}[q]; hwall(w, 0 if q in "fb" else 1, w.L - (0 if q in "fb" else 1), F, top, mw, hs, inner=inn, frame_="lim"); [w.quad(a, b, F, top, 0, mw) for a, b in ((0, 1), (w.L - 1, w.L)) if q in "lr"]
            for a, b, c, d, e in hs: fr(w, a, b, c if e == "g" else c + .5, d, .4, "c_frame", .3, mid=((a + b) / 2,) if e == "g" else (), t=.82); e == "g" and (w.box(a, b, (c + d) / 2 + 1, (c + d) / 2 + 1.2, -.3, .1, "c_brown", vox=False, t=1.), w.box((a + b) / 2 - .5, (a + b) / 2 + .5, d, d + .9, .3, .55, "c_frame", vox=False, t=.85))
            w.box(-.3, w.L + .3, F, F + 1.1, 0, .35, st, vox=False, t=1., skip="bd") if q in "br" else None; w.box(-.3, w.L + .3, top - 1.2, top - .8, 0, .4, "lim", vox=False, t=1.02, skip="b")
        slabk(k, x0 - .9, x1 + .9, top, top + .9, z0 - .9, z1 + .9, "lim"); slabk(k, x0 - .4, x1 + .4, top + .9, top + 1.4, z0 - .4, z1 + .4, "lim", vox=False); parapet(k, x0, x1, z0, z1, top + 1, h=2, m=mw, cap="lim", th=1); flat(k, x0 + 1, x1 - 1, top + 1.45, z0 + 1, z1 - 1, "roof")
        f = W_["f"]  # портик: четыре колонны и фронтон над входом
        for u in (.7, 13.3): p = f.at(u, F, 1.2); slabk(k, p[0] - .9, p[0] + .9, F, F + .7, p[2] - .9, p[2] + .9, "lim", vox=False); lathe(k, (p[0], F + .7, p[2]), [(.95, 0), (.95, .3), (.7, .5), (.6, 7.2), (.65, 7.5), (.95, 8.1)], "c_frame", 14, .84); slabk(k, p[0] - 1, p[0] + 1, F + 8.8, F + 9.3, p[2] - 1, p[2] + 1, "lim", vox=False); cube(k, p[0] - 1, p[0] + 1, 0, top, 20, 22, 3)
        slabk(k, 2.4, 17.6, F + 9.3, top + .9, z1, z1 + 2.6, "lim"); xc = 10; g = [(2, top + .9), (18, top + .9), (xc, top + 4.6)]
        for a, m_ in ((z1 + 2.8, "lim"),): quad(k, m_, [(x, y, a) for x, y in g], (0, 0, 1)); quad(k, mw, [(x, y, z1 - .5) for x, y in g], (0, 0, -1)); [quad(k, "roof", [(p[0], p[1] + .05, a), (q[0], q[1] + .05, a), (q[0], q[1] + .05, z1 - .5), (p[0], p[1] + .05, z1 - .5)], (d, 1, 0)) for p, q, d in ((g[0], g[2], -1), (g[1], g[2], 1))]; [bar(k, (p[0], p[1] + .1, a), (q[0], q[1] + .1, a), .5, "lim", .4) for p, q in ((g[0], g[2]), (g[1], g[2]))]
        [cube(k, xc - 8 + j * 2, xc + 8 - j * 2, 15 + j, 16 + j, z1, z1 + 2, 3) for j in range(4)]; k.pic("sg_metro", [(7.4, F + 9.5, z1 + 2.95), (12.6, F + 9.5, z1 + 2.95), (12.6, F + 12.0, z1 + 2.95), (7.4, F + 12.0, z1 + 2.95)], (0, 0, 1)); [lathe(k, (x, F + 7, z1 + .8), [(.1, 0), (.35, .3), (.35, 1.1), (.05, 1.3)], ("c_dark", "lampY", "c_dark"), 8) for x in (2.2, 17.8)]; ytop = top + 1.4
    pylon(k, 41, 25.4, 23)
    k.mass = [(x0, 0, z0, x1, ytop, z1), (4, 0, z1, 16, 3, 25)] if i else [(1, top, 1.4, 42.4, ytop, 24.6), (x0, 0, z0, x1, top, z1), (4, 0, z1, 16, 3, 25)]


@model(40, 18, 30, 2)
def pgo(k, i):
    A, B, C_, D = (("c_red", "c_yellow", "c_blue", "c_green"), ("c_orange", "c_green", "c_yellow", "c_blue"))[i]; flat(k, .6, 39.4, .22, .6, 29.4, ("sport", "sportg")[i], 1); [slabk(k, a, b, 0, .4, c, d, "curb", skip="d", vox=False) for a, b, c, d in ((0, 40, 0, .6), (0, 40, 29.4, 30), (0, .6, .6, 29.4), (39.4, 40, .6, 29.4))]; cube(k, 0, 40, 0, 1, 0, 30, 3)
    [quad(k, m, [(x + r * math.cos(a), .27, z + r * math.sin(a)) for a in np.arange(12) * .5236], (0, 1, 0)) for x, z, r, m in ((20, 14, 2.6, "sportg" if i == 0 else "sport"), (27.5, 21, 1.8, "sportg" if i == 0 else "sport"))]
    post = lambda x, z, h, m="c_wood", w=.55: (k.box((x, h / 2, z), (w, h, w), m, skip="d", t=1, vox=False), cube(k, round(x - .5), round(x - .5) + 1, 0, h, round(z - .5), round(z - .5) + 1, 5))
    def tower(x, z, y, w, roof, m, sides):
        """башенка: столбы, настил, бортики, крыша; sides: где нет бортика"""
        a, b, c, d = x, x + w, z, z + w; [post(p, q, y + (5.6 if roof else 3)) for p in (a, b) for q in (c, d)]; slabk(k, a, b, y - .3, y, c, d, "c_wood", t=1, vox=False); cube(k, a, b, y - 1, y, c, d, 5)
        for q, P in {"l": ((a, c), (a, d)), "r": ((b, c), (b, d)), "b": ((a, c), (b, c)), "f": ((a, d), (b, d))}.items():
            if q in sides: continue
            (p0, q0), (p1, q1) = P; mx, mz = (p0 + p1) / 2, (q0 + q1) / 2; L = w - .5; k.box((mx, y + 1.5, mz), (.18 if p0 == p1 else L, 2.4, .18 if q0 == q1 else L), m, t=1, vox=False); cube(k, min(p0, p1) - (.5 if p0 == p1 else 0), max(p0, p1) + (.5 if p0 == p1 else 0), y, y + 2, min(q0, q1) - (.5 if q0 == q1 else 0), max(q0, q1) + (.5 if q0 == q1 else 0), 5)
            for e in (-1, 1): n = (e, 0, 0) if p0 == p1 else (0, 0, e); O = lambda a_: V3(mx + n[0] * .12 + (0 if p0 == p1 else .7 * math.cos(a_)), y + 1.6 + .7 * math.sin(a_), mz + n[2] * .12 + (.7 * math.cos(a_) if p0 == p1 else 0)); quad(k, C_ if m != C_ else B, [O(h * .7854) for h in range(8)], n, 1.1)
        if roof:
            t = y + 5.4; e = .7; xc, zc = (a + b) / 2, (c + d) / 2; R_ = [(a - e, c - e), (b + e, c - e), (b + e, d + e), (a - e, d + e)]
            for (p0, q0), (p1, q1) in zip(R_, R_[1:] + R_[:1]): quad(k, roof, [(p0, t, q0), (p1, t, q1), (xc, t + 2.9, zc)], ((p0 + p1) / 2 - xc, 2, (q0 + q1) / 2 - zc)); quad(k, roof, [(p0, t, q0), (p1, t, q1), (xc, t + 2.6, zc)], (xc - (p0 + p1) / 2, -2, zc - (q0 + q1) / 2), .6)
            [cube(k, a + j, b - j, t + j, t + 1 + j, c + j, d - j, 5) for j in range(3)]
    def slide(x, z, y, L, m, sd=1):
        """горка-жёлоб вдоль x"""
        P = [(0, y), (1.0, y - .15), (L * .45, y * .52), (L * .78, y * .17), (L - 1.2, 1.0), (L, .95)]; g = Sm(k, 60); w = 1.5
        for (a, ya), (b, yb) in zip(P, P[1:]):
            X = lambda q: x + sd * q
            for z0_, z1_, u0, u1, n in ((-w, w, 0, 0, (0, 1, 0)), (-w, -w, 0, .9, (0, 0, 1)), (w, w, 0, .9, (0, 0, -1)), (-w - .18, -w - .18, -.2, .9, (0, 0, -1)), (w + .18, w + .18, -.2, .9, (0, 0, 1)), (-w - .18, w + .18, -.2, -.2, (0, -1, 0)), (-w - .18, -w, .9, .9, (0, 1, 0)), (w, w + .18, .9, .9, (0, 1, 0))): g.add(m, [(X(a), ya + u0, z + z0_), (X(b), yb + u0, z + z0_), (X(b), yb + u1, z + z1_), (X(a), ya + u1, z + z1_)], n=n, t=1.1 if n[1] else 1)
            for s_ in np.linspace(a, b, max(2, int((b - a) * 2))): cube(k, math.floor(X(s_)), math.floor(X(s_)) + 1, max(0, math.floor(np.interp(s_, (a, b), (ya, yb)) - 2)), max(1, math.floor(np.interp(s_, (a, b), (ya, yb)))), z - 1.5, z + 1.5, 8)
        g.done(); [bar(k, (x + sd * q, 0, z + e), (x + sd * q, float(np.interp(q, *zip(*P))) - .1, z + e), .22, "c_steel", skip="lr") for q in (L * .6, L - 1) for e in (-1, 1)]; cube(k, math.floor(x + sd * L * .6), math.floor(x + sd * L * .6) + 1, 0, 3, z - 1, z + 1, 8)
    def ladder_(x, z, y, w, sd, m):
        """лесенка к настилу"""
        [bar(k, (x + sd * 2.6, .2, z + e), (x, y + (2.6), z + e), .25, m, .3) for e in (-w / 2, w / 2)]; n = 5; [slabk(k, *sorted((x + sd * 2.2 * (1 - (j + 1) / n) - .1, x + sd * 2.2 * (1 - (j + 1) / n) + .7)), (j + 1) * y / n - .25, (j + 1) * y / n - .05, z - w / 2, z + w / 2, "c_wood", vox=False) for j in range(n)]; [cube(k, *sorted((round(x + sd * j), round(x + sd * (j + 1)))), 0, max(1, y - 1 - j * 2), z - w / 2, z + w / 2, 5) for j in range(3)]
    def swing(x0, x1, z, h, m, seats):
        for x in (x0, x1): [rod(k, (x, .1, z + s * 2.6), (x, h, z), .22, m, 7) for s in (1, -1)]; bar(k, (x, h * .42, z - 1.5), (x, h * .42, z + 1.5), .2, m, skip="lr"); [cube(k, round(x) - 1, round(x), y, y + 1, z + s * (2.6 - 2.6 * y / h) - 1, z + s * (2.6 - 2.6 * y / h) + 1, 8) for y in range(int(h)) for s in (1, -1)]
        rod(k, (x0 - .4, h, z), (x1 + .4, h, z), .26, "c_steel", 8, ends="c_steel"); cube(k, x0 - 1, x1 + 1, h - 1, h, z - 1, z + 1, 8)
        for c, sw in seats:
            y, dz = 1.9, sw
            for e in (-.8, .8): bar(k, (c + e, h, z), (c + e, y, z + dz), .08, "c_chrome", skip="lr")
            k.box((c, y, z + dz), (2.1, .25, .9), "c_black", t=1.3, vox=False); cube(k, c - 1, c + 1, 2, int(h) - 1, z - .5, z + .5, 0)
    def sandbox(x0, x1, z0, z1):
        flat(k, x0 + .4, x1 - .4, .62, z0 + .4, z1 - .4, "sandb"); [slabk(k, a, b, 0, 1.2, c, d, m, skip="d", t=1, vox=False) for (a, b, c, d), m in zip(((x0, x1, z0, z0 + .5), (x0, x1, z1 - .5, z1), (x0, x0 + .5, z0 + .5, z1 - .5), (x1 - .5, x1, z0 + .5, z1 - .5)), (A, A, B, B))]; [slabk(k, a, b, 1.2, 1.45, c, d, "c_wood", vox=False) for a, b, c, d in ((x0 - .3, x1 + .3, z0 - .3, z0 + 1), (x0 - .3, x1 + .3, z1 - 1, z1 + .3))]; cube(k, x0, x1, 0, 1, z0, z1, 20); [cube(k, a, b, 0, 2, c, d, 5) for a, b, c, d in ((x0, x1, z0, z0 + 1), (x0, x1, z1 - 1, z1), (x0, x0 + 1, z0, z1), (x1 - 1, x1, z0, z1))]
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; lathe(k, (cx - 1.4, .6, cz + .8), [(1.6, 0), (.9, .5), (.02, .95)], "sandb", 9); lathe(k, (cx + 1.6, .62, cz - .9), [(.42, 0), (.55, .9), (.6, .9), (.5, .85), (.4, .1)], C_, 9); lathe(k, (cx + 2.4, .62, cz + 1.0), [(.55, 0), (.4, .6), (.02, .62)], "sandb", 8, .9)
    def spring(x, z, m):
        """качалка на пружине"""
        P = [(x + .42 * math.cos(q * 1.571), .3 + q * .11, z + .42 * math.sin(q * 1.571)) for q in range(13)]; [bar(k, a, b, .13, "c_black", skip="lr") for a, b in zip(P, P[1:])]; body = [(-1.5, 2.6), (-1.1, 1.8), (.9, 1.7), (1.6, 2.5), (1.3, 2.7), (.7, 2.3), (-.5, 2.3), (-.9, 3.5), (-1.6, 3.6), (-1.9, 3.1)]
        for e in (-.4, .4): [quad(k, m, [(x + p[0], p[1], z + e) for p in q], (0, 0, e)) for q in ((body[0], body[1], body[2], body[5], body[6]), (body[2], body[3], body[4], body[5]), (body[0], body[6], body[7], body[8], body[9]))]
        for p, q in zip(body, body[1:] + body[:1]): d = (q[1] - p[1], -(q[0] - p[0]), 0); quad(k, m, [(x + p[0], p[1], z - .4), (x + q[0], q[1], z - .4), (x + q[0], q[1], z + .4), (x + p[0], p[1], z + .4)], d, .9)
        bar(k, (x - .75, 3.2, z - .9), (x - .75, 3.2, z + .9), .14, "c_black"); bx(k, (x + .1, 2.4, z), (1.1, .2, 1.1), "c_black", 1.4); [quad(k, "c_black", [(x - 1.4 + .13 * math.cos(h * 1.05), 3.25 + .13 * math.sin(h * 1.05), z + e) for h in range(6)], (0, 0, e)) for e in (-.45, .45)]; cube(k, x - 1, x + 1, 0, 3, z - .5, z + .5, 5)
    if i == 0:
        tower(12, 4, 5, 5, A, B, "lr"); slide(17, 6.5, 5, 10.5, C_); ladder_(12, 6.5, 5, 2.6, -1, B); swing(3.5, 17.5, 21, 9.6, C_, ((7.4, 1.2), (13.2, -.9))); sandbox(26, 37, 15, 25.5); spring(31.5, 6, D); spring(35.8, 10, A)
        rod(k, (22, .2, 12.8), (22, 1.3, 12.8), .3, "c_steel", 8)
        for q in range(12): a = q * .5236; b = a + .5236; quad(k, (A, B)[q % 2], [(22, 1.0, 12.8), (22 + 2.6 * math.cos(a), 1.0, 12.8 + 2.6 * math.sin(a)), (22 + 2.6 * math.cos(b), 1.0, 12.8 + 2.6 * math.sin(b))], (0, 1, 0)); quad(k, "c_steel", [(22 + 2.6 * math.cos(a), .75, 12.8 + 2.6 * math.sin(a)), (22 + 2.6 * math.cos(b), .75, 12.8 + 2.6 * math.sin(b)), (22 + 2.6 * math.cos(b), 1, 12.8 + 2.6 * math.sin(b)), (22 + 2.6 * math.cos(a), 1, 12.8 + 2.6 * math.sin(a))], (math.cos(a), 0, math.sin(a)))
        for q in range(4): a = q * 1.571 + .4; p = V3(22 + 2.2 * math.cos(a), 1, 12.8 + 2.2 * math.sin(a)); c = V3(22, 1, 12.8); rod(k, p, p + (0, 2.2, 0), .11, "c_chrome", 5); bar(k, p + (0, 2.15, 0), c + (0, 2.15, 0), .18, "c_chrome", skip="lr")
        rod(k, (22, 1, 12.8), (22, 3.2, 12.8), .22, C_, 8, ends=C_); cube(k, 20, 24, 0, 1, 11, 15, 8); cube(k, 21, 23, 1, 3, 12, 14, 8)
    else:
        tower(5, 4, 6, 5, A, B, "lr"); tower(17, 4, 4, 4.6, None, C_, "lr"); slide(21.6, 6.3, 4, 8.5, A); ladder_(5, 6.5, 6, 2.6, -1, D); N = 8  # подвесной мостик между башнями
        Y = lambda q: 6 - 2 * q - 1.0 * math.sin(3.1416 * q); [slabk(k, 10.2 + j * .85, 10.9 + j * .85, Y((j + .5) / N) - .2, Y((j + .5) / N), 5, 8, "c_wood", vox=False) for j in range(N)]; [bar(k, (10 + 7 * a / 4, Y(a / 4) + 2.6 - .4, z), (10 + 7 * (a + 1) / 4, Y((a + 1) / 4) + 2.2, z), .16, D, skip="lr") for a in range(4) for z in (5, 8)]; [bar(k, (10 + 7 * a / 4, Y(a / 4), z), (10 + 7 * a / 4, Y(a / 4) + 2.2, z), .1, D, skip="lr") for a in (1, 2, 3) for z in (5, 8)]; [cube(k, 10 + j, 11 + j, Y(j / 7) - 1, Y(j / 7), 5, 8, 5) for j in range(7)]
        c = V3(31, 0, 20.5); rod(k, c, c + (0, 13, 0), .3, "c_steel", 8, ends="c_steel"); cube(k, 30, 32, 0, 13, 20, 21, 8); K_ = [c + (6.4 * math.cos(a), .3, 6.4 * math.sin(a)) for a in np.arange(6) * 1.0472 + .5]; T_ = c + (0, 12.6, 0)  # пирамида из канатов
        for a, b in zip(K_, K_[1:] + K_[:1]):
            bar(k, a, T_, .14, A, skip="lrd"); [bar(k, a + (T_ - a) * f, b + (T_ - b) * f, .11, A, skip="lrd") for f in (.12, .27, .42, .57, .72)]; m_ = (a + b) / 2; bar(k, m_, T_ + (m_ - T_) * .3, .11, A, skip="lrd"); slabk(k, a[0] - .4, a[0] + .4, 0, .5, a[2] - .4, a[2] + .4, "cnc", skip="d", vox=False)
        for a in K_: [cube(k, *(e for p in (a + (T_ - a) * f,) for e in (math.floor(p[0]), math.floor(p[0]) + 2, max(0, math.floor(p[1]) - 1), math.floor(p[1]) + 1, math.floor(p[2]), math.floor(p[2]) + 2)), 8) for f in np.linspace(0, .97, 24)]
        swing(3.5, 11.5, 21, 9.6, B, ((7.5, 1.0),)); sandbox(14, 23, 17, 26); spring(35, 8, D); slabk(k, 26, 34, 0, 1, 2.4, 3.2, "c_wood", skip="d")
    k.mass = [(0, 0, 0, 40, .5, 30)] + ([(11.5, 0, 3.5, 17.5, 11, 9.5), (17.5, 0, 5, 26, 3, 8), (26, 0, 15, 37, 1.4, 25.5)] if i == 0 else [(4.5, 0, 3.5, 10.5, 12, 9.5), (17, 0, 4, 21.6, 7, 8.6), (29, 0, 18.5, 33, 8, 22.5), (14, 0, 17, 23, 1.4, 26)])

def jersey(k, x, z, L, r=0, h=5.2, stripe=False):
    """бетонный блок-отбойник вдоль x, r поворот в градусах"""
    M = rot(0, r, 0); P = [(-1.6, 0), (-1.6, .5), (-.75, 2.0), (-.5, h), (.5, h), (.75, 2.0), (1.6, .5), (1.6, 0)]; c = V3(x, 0, z); O = lambda u, p: c + M @ V3(u, p[1], p[0]); g = Sm(k, 20); t = 1 + jit(.08)
    for p, q in zip(P, P[1:]): g.add("concrete", [O(-L / 2, p), O(L / 2, p), O(L / 2, q), O(-L / 2, q)], ref=c + (0, h * .35, 0), t=t)
    for u in (-L / 2, L / 2): g.add("concrete", [O(u, p) for p in P], n=M @ V3(u, 0, 0), t=t * .95)
    f = M @ V3(0, 0, 1); g.done(); [k.fill(c + V3(0, y + .5, 0), V3(L / 2, .5, w), M, 3) for y, w in ((0, 1.5), (1, 1.2), (2, .8), (3, .7), (4, .7))]
    for u in (-L * .3, L * .3): p = c + M @ V3(u, h, 0); bar(k, p + (-.35, 0, 0), p + (-.35, .4, 0), .1, "rust", skip="lr"); bar(k, p + (.35, 0, 0), p + (.35, .4, 0), .1, "rust", skip="lr"); bar(k, p + (-.4, .4, 0), p + (.4, .4, 0), .1, "rust")
    if stripe:
        for sd in (1, -1):
            G = lambda u, y: c + M @ V3(u, y, sd * (.75 - (y - 2) * .25 / (h - 2) + .06)); n = int(L / 1.1)
            for j in range(n): u = -L / 2 + j * L / n; w = L / n; quad(k, ("c_red", "c_white")[j % 2], [G(u, 3.7), G(u + w, 3.7), G(min(L / 2, u + w + .5), 4.7), G(min(L / 2, u + .5), 4.7)], f * sd, .95)

def sack(k, c, L, H, W, a=0., caps=(1, 1), n=6):
    """мешок с песком вдоль x (a поворот в градусах), концы caps зашиты наглухо"""
    M = rot(0, a, 0); c = V3(*c); g = Sm(k, 75); g0 = jit(.12); t = 1 + jit(.1); G = [[c + M @ V3(f * L / 2, math.sin(q) * H / 2 * w * 1.15, math.cos(q) * W / 2 * w + g0 * f) for q in np.arange(n) * 2 * math.pi / n] for f, w in ((-1, .5), (-.5, 1.02), (.5, 1.02), (1, .5))]
    for A, B in zip(G, G[1:]): [g.add("sand", [A[j], B[j], B[(j + 1) % n], A[(j + 1) % n]], ref=c, t=t) for j in range(n) if j != 4]
    g.done(); [quad(k, "sand", G[e], M @ V3(d, 0, 0), t * .85) for e, d, q in ((0, -1, caps[0]), (3, 1, caps[1])) if q]; k.fill(c, V3(L / 2, H * .45, W / 2), M, 20)

@model(24, 8, 8, 3)
def barik(k, i):
    if i == 0:  # бетонные блоки
        jersey(k, 4.6, 4.3, 8.4, 4); jersey(k, 13.2, 3.6, 8.2, -5, stripe=True); jersey(k, 20.4, 4.4, 6.4, 14); [k.box(c, s_, "concrete", rot(*r), t=.9) for c, s_, r in (((8.8, .75, 6.7), (2.6, 1.4, 1.8), (0, 25, 0)), ((16.9, .55, 6.4), (1.6, 1.1, 1.3), (0, -30, 8)), ((11.2, .4, 1.1), (1.5, .8, 1.2), (0, 40, 0)))]; r = random.Random(3); [k.box((r.uniform(1.5, 22), .22, r.choice((r.uniform(.8, 1.8), r.uniform(6.3, 7.4)))), (r.uniform(.4, .9), .45, r.uniform(.4, .8)), "concrete", rot(0, r.uniform(0, 90), 0), vox=False, skip="d", t=.85) for _ in range(10)]
        [bar(k, (8.2 + q * .5, 1.3, 6.4), (7.6 + q * .7, 2.4 + q * .3, 6.8), .1, "rust", skip="lr") for q in range(3)]; lathe(k, (2.2, 0, 7.0), [(.85, 0), (.85, .15), (.55, .15), (.42, .75), (.32, 1.25), (.2, 1.9), (.01, 1.95)], ("c_orange", "c_orange", "c_orange", "c_white", "c_orange", "c_orange"), 10); k.mass = [(.4, 0, 2.6, 23.6, 5, 5.6)]
    elif i == 1:  # мешки с песком
        r = random.Random(6); L = [(1.9, 5.6, 1), (3.1, 3.5, 0), (6.2, 3.1, 0), (9.3, 3.0, 0), (12.4, 3.0, 0), (15.5, 3.1, 0), (18.6, 3.5, 0), (21.6, 4.0, 0), (22.2, 6.2, 1)]
        for row in range(5):
            y = .55 + row * 1.0
            for j, (x, z, ax) in enumerate(L):
                if row == 4 and j not in (2, 3, 5, 6) or row == 3 and j in (4, 8): continue
                q = 1.5 * (row % 2); xx, zz = (x + q, z) if not ax else (x, z + q * .3); J = [e for e in range(1, 8) if not (row == 4 and e not in (2, 3, 5, 6) or row == 3 and e == 4)]; sack(k, (min(xx, 22.3) + r.uniform(-.12, .12), y, zz + r.uniform(-.12, .12)), 3.2 if ax else 3.42, 1.25, 2.0, 90 if ax else r.uniform(-4, 4), (1, 1) if ax else (j - 1 not in J, j + 1 not in J))
        cube(k, 1, 23, 0, 3, 2, 5, 20); slabk(k, 9.6, 16.4, 4.05, 4.35, 2.2, 4.0, "board"); k.box((6.4, .85, 6.2), (2.8, 1.7, 1.7), "c_leafy", rot(0, 8, 0), t=.9); bx(k, (6.4, 1.75, 6.2), (2.9, .16, 1.8), "c_leafy", .75, r=rot(0, 8, 0)); [k.box((x, y, 6.0), (2.4, .5, 1.4), "c_wood", rot(0, a, 0), t=.9, vm=5) for x, y, a in ((12, .25, 0), (12.2, .75, 7))]; k.mass = [(1, 0, 1.8, 23.2, 4.5, 5)]
    else:  # перевёрнутая решётка, ежи, покрышки
        M = rot(-52, 3, 0); c = V3(11.6, 3.0, 3.6); X, Y, Z = M[:, 0], M[:, 1], M[:, 2]; W, H = 8.6, 3.6; Pt = lambda u, v, d=0: c + X * u + Y * v + Z * d
        for v in (-H, H): bar(k, Pt(-W, v), Pt(W, v), .5, "c_steel", .5)
        for u in (-W, 0, W): bar(k, Pt(u, -H), Pt(u, H), .5, "c_steel", .5, skip="lr")
        [bar(k, Pt(u, -H), Pt(u, H), .22, "c_steel" if j % 5 else "rust", t=.9, skip="lr") for j, u in enumerate(np.linspace(-W + .9, W - .9, 17))]; [bar(k, Pt(-W, v, .15), Pt(W, v, .15), .3, "c_steel", .18, skip="lr", t=.85) for v in (-1.3, 1.3)]; k.fill(c, V3(W, H, .7), M, 8)
        for x, z, a in ((2.9, 4.4, 20), (20.9, 4.2, -25)):  # противотанковые ежи
            Q = rot(0, a, 0)
            for d in (V3(1, 1.05, .55), V3(-1, 1.05, .55), V3(0, .95, -1.15)):
                d = Q @ (d / np.linalg.norm(d)); o = V3(x, 2.35, z); p, q = o - d * 3.1, o + d * 3.1; p[1] = max(p[1], .15); u = unit(np.cross(d, (0, 1, 0))); [bar(k, p + u * e, q + u * e, .16, "rust", .85, t=.8) for e in (-.4, .4)]; bar(k, p, q, .7, "rust", .16, t=.7); k.fill(o, V3(3, .7, .7), np.stack([d, np.cross(u, d), u], 1), 8)
            cube(k, x - 1, x + 1, 0, 3, z - 1, z + 1, 8)
        for x, y, z in ((7.2, 0, 6.4), (7.35, .8, 6.3), (15.6, 0, 6.3), (17.0, 0, 1.6)):
            lathe(k, (x, y, z), [(.7, .12), (1.15, 0), (1.4, .2), (1.4, .62), (1.15, .82), (.7, .7), (.7, .12)], "c_rubber", 12, 1.15); k.fill(V3(x, y + .5, z), V3(1, .5, 1), np.eye(3), 12)
        k.box((11.4, .35, 6.7), (5.4, .5, 1.2), "old", rot(0, 6, 0)); k.box((12.2, .3, .9), (4.6, .4, 1.1), "old", rot(0, -9, 0)); k.mass = [(3, 0, 2, 20.5, 5, 5.4)]

@model(40, 10, 2, 3)
def ograda(k, i):
    if i == 0:  # кованая
        for x in (1.1, 21): slabk(k, x - 1, x + 1, 0, 8.4, .1, 1.9, "fbr", skip="d"); slabk(k, x - 1.1, x + 1.1, 8.4, 8.9, 0, 2, "cnc", vox=False); lathe(k, (x, 8.9, 1), [(.75, 0), (.6, .25), (.3, .4), (.42, .75), (.3, 1.05), (.02, 1.1)], "cnc", 8)
        for a, b in ((2.1, 20), (22, 40)):
            slabk(k, a, b, 0, 1.6, .35, 1.65, "fbr", skip="dlr"); slabk(k, a, b, 1.6, 1.9, .2, 1.8, "cnc", skip="lr", vox=False); [bar(k, (a, y, 1), (b, y, 1), .28, "c_black", .22, skip="lr") for y in (2.5, 6.6, 7.6)]; cube(k, a, b, 2, 3, 1, 2, 8); cube(k, a, b, 6, 7, 1, 2, 8); n = int((b - a) / 1.12)
            for j in range(n):
                x = a + (j + .5) * (b - a) / n; h = 8.4 if j % 2 else 8.0; bar(k, (x, 1.9, 1), (x, h, 1), .16, "c_black", skip="lr"); [quad(k, "c_dark", [(x - .2, h, 1), (x, h + .75, 1), (x + .2, h, 1), (x, h - .2, 1 + e * .15)], (0, 0, e)) for e in (1, -1)]; j % 2 and cube(k, math.floor(x), math.floor(x) + 1, 2, 8, 1, 2, 8)
                if j % 2: P = [(x + .56 * math.cos(q * .7854), 7.1 + .42 * math.sin(q * .7854), 1) for q in range(8)]; [bar(k, p, q, .1, "c_black", skip="lrdu") for p, q in zip(P, P[1:] + P[:1])]
        k.mass = [(0, 0, .25, 40, 1.9, 1.75), (.1, 1.9, 0, 2.1, 8.9, 2), (20, 1.9, 0, 22, 8.9, 2), (2.1, 7.4, .85, 20, 7.8, 1.15), (22, 7.4, .85, 40, 7.8, 1.15)]
    elif i == 1:  # сетка
        X = [.4, 10.2, 20, 29.8, 39.6]
        for x in X: rod(k, (x, 0, 1), (x, 8.6, 1), .22, "c_steel", 7); bar(k, (x, 8.5, 1), (x, 9.6, .25), .2, "c_steel", skip="l"); slabk(k, x - .45, x + .45, 0, .35, .55, 1.45, "cnc", skip="d", vox=False); cube(k, min(39, math.floor(x)), min(39, math.floor(x)) + 1, 0, 9, 0, 1, 8)
        for y in (.7, 8.3): rod(k, (.4, y, 1), (39.6, y, 1), .12, "c_steel", 5)
        for y in (0, 4, 8): cube(k, 0, 40, y, y + 1, 0, 1, 8)
        for a, b in zip(X, X[1:]):  # ромбы сетки
            y0, y1 = .7, 8.3; W, H, s_ = b - a, y1 - y0, 1.27
            for sg in (1, -1):
                for j in range(int((W + H) / s_) + 1):
                    c = j * s_ + .3; u0, u1 = max(0, c - H), min(W, c)
                    if u1 - u0 < .1: continue
                    p, q = [(a + (u if sg > 0 else W - u), y0 + (c - u), 1 + sg * .03) for u in (u0, u1)]; d = V3(.045, .045 * sg, 0); [quad(k, "c_steel", [V3(*p) - d, V3(*q) - d, V3(*q) + d, V3(*p) + d], (0, 0, e), .85) for e in (1, -1)]
        for h, z in ((8.8, .8), (9.15, .55), (9.5, .3)):
            for a, b in zip(X, X[1:]): m_ = (a + b) / 2; bar(k, (a, h, z), (m_, h - .12, z), .06, "c_dark", skip="lrd"); bar(k, (m_, h - .12, z), (b, h, z), .06, "c_dark", skip="lrd"); [quad(k, "c_dark", [(x - .16, h - .2, z), (x + .16, h + .1, z), (x + .12, h + .16, z), (x - .2, h - .14, z)], (0, 0, e)) for x in np.linspace(a + 1.2, b - 1.2, 6) for e in (1, -1)]
        k.mass = [(max(0, x - .3), 0, .7, min(40, x + .3), 8.6, 1.3) for x in X] + [(0, 8.1, .85, 40, 8.5, 1.15)]
    else:  # бетонная с ромбами
        for j in range(4):
            a, b = j * 10 + .05, (j + 1) * 10 - .05; t = (1, .9, 1.04, .94)[j]; slabk(k, a, b, .3, 9.2, .62, 1.38, "concrete", t=t, vox=False); [slabk(k, a, b, y, y + .7, .4, 1.6, "concrete", t=t, vox=False) for y in (.3, 8.5)]; [slabk(k, x, x + .6, 1, 8.5, .4, 1.6, "concrete", t=t, vox=False, skip="ud") for x in (a, b - .6)]; g = Sm(k, 10); x0, x1, y0, y1 = a + .6, b - .6, 1.0, 8.5; nx, ny = 4, 3; w, h = (x1 - x0) / nx, (y1 - y0) / ny
            for sd in (1, -1):
                z = 1 + sd * .39
                for u in range(nx):
                    for v in range(ny): cx, cy = x0 + (u + .5) * w, y0 + (v + .5) * h; P = [(cx - w * .5, cy, z), (cx, cy - h * .5, z), (cx + w * .5, cy, z), (cx, cy + h * .5, z)]; [g.add("concrete", [p, q, (cx, cy, z + sd * .52)], n=((p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy, sd * 3), t=t * (1.06 if (p[1] + q[1]) / 2 > cy else .92)) for p, q in zip(P, P[1:] + P[:1])]
            g.done(); [slabk(k, x - 1.1, x + 1.1, 0, 1.2, .1, 1.9, "concrete", t=.85, skip="d", vox=False) for x in ((a + .9,) if j else (1.35,))]
        cube(k, 0, 40, 0, 9, 0, 2, 3); k.mass = [(0, 0, .3, 40, 9.2, 1.7)]
