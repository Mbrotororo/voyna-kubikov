"""Небоскрёбы делового центра: neba гранёная стеклянная игла уступами, nebb стопка повёрнутых объёмов, nebc две пластины со швом и садами, nebd каменные рёбра и шпиль, nebe стальная решётка и скруглённая с рёбрами"""
from ckit import *
from ckit import _clip
UP = np.array((0, 1., 0)); TAU = 2 * math.pi

# ---------- план: список точек (x, z), обход слева направо, если смотреть снаружи ----------
def cham(cx, cz, hx, hz, c):
    """прямоугольник со срезанными углами"""
    return [(cx + a, cz + b) for a, b in ((c - hx, hz), (hx - c, hz), (hx, hz - c), (hx, c - hz), (hx - c, -hz), (c - hx, -hz), (-hx, c - hz), (-hx, hz - c))]
def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
def turned(cx, cz, hx, hz, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [(cx + a * c - b * s, cz + a * s + b * c) for a, b in ((-hx, hz), (hx, hz), (hx, -hz), (-hx, -hz))]
def rounded(cx, cz, hx, hz, r, n=5):
    return [(cx + sx * (hx - r) + r * math.cos(q), cz + sz * (hz - r) + r * math.sin(q)) for sx, sz, q0 in ((1, 1, 1), (1, -1, 0), (-1, -1, -1), (-1, 1, -2)) for q in (math.pi / 2 * (q0 - i / n) for i in range(n + 1))]
def lerp(A, B, y0, y1):
    """план, который плавно меняется от A на высоте y0 до B на высоте y1"""
    return lambda y: [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in [min(1, max(0, (y - y0) / (y1 - y0)))] for a, b in zip(A, B)]
def grow(P, d):
    """сдвинуть стороны выпуклого плана наружу на d"""
    n = len(P); o = []
    for i in range(n):
        p, a, b = (np.array(P[j % n], float) for j in (i, i - 1, i + 1)); u, v = (p - a) / np.linalg.norm(p - a), (b - p) / np.linalg.norm(b - p); m = np.array((-u[1] - v[1], u[0] + v[0])); m /= np.linalg.norm(m); o.append(tuple(p + m * d / max(.3, m @ (-u[1], u[0]))))
    return o
def S_(A, B, f): return [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in zip(A, B)]
def inside(k, P):
    """какие клетки плана внутри многоугольника (можно невыпуклого)"""
    X, Z = np.arange(k.W) + .5, (np.arange(k.D) + .5)[:, None]; o = np.zeros((k.D, k.W), bool)
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        if abs(z1 - z0) > 1e-9: o ^= ((z0 > Z) != (z1 > Z)) & (X < (x1 - x0) * (Z - z0) / (z1 - z0) + x0)
    return o
def erode(m):
    q = np.pad(m, 1); o = m.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): o &= np.roll(q, (a, b), (0, 1))[1:-1, 1:-1]
    return o


class E(Side):
    """стена от точки a до точки b плана под любым углом: всё как у Side"""
    def __init__(s, k, a, b, oy=0):
        s.k, s.oy, s.o = k, oy, a; d = (b[0] - a[0], b[1] - a[1]); s.L = math.hypot(*d); s.U = (d[0] / s.L, d[1] / s.L); s.N = (-s.U[1], s.U[0]); s.u3 = np.array((s.U[0], 0, s.U[1]), float); s.n = np.array((s.N[0], 0, s.N[1]), float); s.M = np.stack([s.u3, UP, s.n], 1)
    def box(s, u0, u1, y0, y1, d0, d1, m, skip="", vox=False, **q): s.k.box(s.at((u0 + u1) / 2, (y0 + y1) / 2, (d0 + d1) / 2), (u1 - u0, y1 - y0, d1 - d0), m, s.M, skip=skip, vox=vox, **q)
    def fill(s, u0, u1, y0, y1, d0, d1, vox): s.k.fill(s.at((u0 + u1) / 2, (y0 + y1) / 2, (d0 + d1) / 2), np.array((u1 - u0, y1 - y0, d1 - d0)) / 2, s.M, vox)
def edges(k, P, oy=0): return [E(k, a, b, oy) for a, b in zip(P, P[1:] + P[:1])]


def tidy(k):
    """резать многоугольники по сетке кусков целиком, до разбивки на треугольники: у высоких рёбер и стен граней выходит вдвое меньше.
    Игра печёт модель мельче (cpack.py, куски по 16), поэтому многоугольники запоминаются и при другой сетке режутся заново"""
    put, face, bake, dim, raw = k.put, k.face, k.bake, (k.W, k.H, k.D), []
    def cut(P, N, S, g):
        L = [[(np.array(p, float), np.array(n, float), np.array(q, float)) for p, n, q in zip(P, N, S)]]
        for a in range(3):
            lo, hi = min(q[0][a] for q in L[0]) if len(L) == 1 else 0, max(q[0][a] for q in L[0]) if len(L) == 1 else dim[a]
            for lim in range(g, dim[a], g):
                if lim < lo or lim > hi: continue
                o = []
                for F in L:
                    d = [q[0][a] - lim for q in F]; o += [F] if min(d) > -1.2 or max(d) < 1.2 else [_clip(F, lambda q: q[0][a], lim, sg) for sg in (1, -1)]
                L = o
        return [[list(c) for c in zip(*F)] for F in L if len(F) > 2]
    def emit(m, P, N, t, S, g):
        for a, b, c in cut(P, N, S, g): put(m, a, b, t, c) if m in SKIN else face(m, a, b, t, uv=[tuple(q) for q in c])
    def put2(m, P, N, t, S): raw.append((m, P, N, t, S)); emit(m, P, N, t, S, k.grid); k.whole = len(k.tri)
    def face2(m, P, N, t, uv=None, st=None): face(m, P, N, t, uv, st) if m in SKIN else put2(m, P, N if isinstance(N, list) else [N] * len(P), t, uv or [(0., 0.)] * len(P))
    def bake2(c=None, ao=18):
        g = k.grid if c is None else c
        if g and g != k.grid and len(k.tri) == k.whole: k.tri = []; [emit(*q, g) for q in raw]
        return bake(c, ao)
    k.put, k.face, k.bake = put2, face2, bake2; return k


# ---------- тело ----------
def body(k, sect, y0, y1, v=7):
    """кубики наружной оболочки в один слой, план sect(y) может меняться с высотой"""
    old = None
    for y in range(int(y0), int(y1)):
        P = tuple(sect(y + .5))
        if old is None or P != old[0]: m = inside(k, list(P)); w = m & ~erode(m)
        if old is not None and P != old[0]: k.v[y - 1][old[1] & ~m] = v; w = w | m & ~old[1]
        k.v[y][w] = v; old = (P, m)
def skin(k, sect, ys, m, r=None, step=4, only=None, t=1., back=None, doors={}):
    """наружная оболочка: каждый промежуток ys это одна полоса рисунка (этаж). r: random, свой сдвиг рисунка на каждом этаже, кратный step. doors {сторона: (от, до, высота)}: проём от самого низа"""
    H = STRIP[SKIN[m]][2] if m in SKIN else 1; W = SHEET[STRIP[SKIN[m]][0]][1] if m in SKIN else 1
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        A, B = sect(a), sect(b); n = len(A); o = r.randrange(int(W / step)) * step if r else 0
        for i in range(n):
            if only is not None and i not in only: continue
            p, q, e, f = (np.array((c[0], y, c[1])) for c, y in ((A[i], a), (A[(i + 1) % n], a), (B[(i + 1) % n], b), (B[i], b))); u = q - p; u = u / np.linalg.norm(u); c = (p + q) / 2; N = np.cross(u, (f + e) / 2 - c); N = N / np.linalg.norm(N)
            Q = [p, q, e, f] if np.linalg.norm(e - f) > .05 else [p, q, e]; s_ = [(float((x - c) @ u) + o, -(j + (1 if x[1] > (a + b) / 2 else 0)) * H) for x in Q]
            if i in doors:
                u0, u1, top = doors[i]; top = min(b, ys[0] + top); w = np.linalg.norm(q - p); v = lambda y: -(j + (y - a) / (b - a)) * H
                for g0, g1, lo in ((0, u0, a), (u1, w, a), (u0, u1, top)):
                    if b - lo > .05: L = [(g0, max(lo, a)), (g1, max(lo, a)), (g1, b), (g0, b)]; k.face(m, [p + u * g + UP * (y - a) for g, y in L], N, t, st=[(g - w / 2 + o, v(y)) for g, y in L]); back and k.face(back, [p + u * g + UP * (y - a) - N * .4 for g, y in L[::-1]], -N, .85)
                continue
            k.face(m, Q, N, t, st=s_)
            if back: k.face(back, [x - N * .4 for x in Q[::-1]], -N, .85, st=s_[::-1])
def pane(k, a0, b0, a1, b1, ya, yb, floors, pitch=16, m="c_dark", rows=(2.8, 11), th=.5, door=None):
    """одна сторона фасада изнутри: точки a, b плана на высотах ya и yb (слева направо, если смотреть снаружи). Прозрачное стекло, стойки через pitch, ригель на rows над каждым полом"""
    L = math.dist(a0, b0); u = np.array((b0[0] - a0[0], 0, b0[1] - a0[1])) / L; N = np.array((u[2], 0, -u[0])); c = max(1, round(L / pitch))
    def q(f0, f1, y0, y1, mm, e=0.):
        def g(f, y): w = (y - ya) / (yb - ya); p = [(a0[i] + (a1[i] - a0[i]) * w) * (1 - f) + (b0[i] + (b1[i] - b0[i]) * w) * f for i in (0, 1)]; return np.array((p[0], y, p[1])) + N * e
        k.face(mm, [g(f1, y0), g(f0, y0), g(f0, y1), g(f1, y1)], N, .8)
    d0, d1, top = (door[0] / L, door[1] / L, ya + door[2]) if door else (0, 0, ya)
    [q(f0, f1, y0, yb, "glass") for f0, f1, y0 in (((0, d0, ya), (d1, 1, ya), (d0, d1, top)) if door else ((0, 1, ya),))]
    for h in range(1, c): f = h / c; d0 - .01 < f < d1 + .01 or q(f - th / 2 / L, f + th / 2 / L, ya, yb, m, .12)
    for y in floors:
        for h in rows:
            if ya < y + h < yb: [q(f0, f1, y + h - th / 2, y + h + th / 2, m, .1) for f0, f1 in (((0, d0), (d1, 1)) if door and y + h < top else ((0, 1),))]
def view(k, sect, ya, yb, floors, only=None, d=-.9, doors={}, **q):
    """фасад изнутри по всему плану: снаружи этого не видно, глухая оболочка ближе к зрителю"""
    A, B = grow(sect(ya), d), grow(sect(yb), d)
    for i in range(len(A)):
        if only is None or i in only: j = (i + 1) % len(A); pane(k, A[i], A[j], B[i], B[j], ya, yb, floors, door=(doors[i][0] + d, doors[i][1] + d, doors[i][2]) if i in doors else None, **q)
def roofdoor(k, x0, z0, y, w=22):
    """выход из ядра на крышу: стальная дверь нараспашку, над ней лампа"""
    e = E(k, (x0 + w, z0), (x0, z0)); way(e, w - 7, w - 2, y, m="c_steel", leaf="c_steel"); e.box(w - 5.2, w - 3.8, y + 8.7, y + 9, .1, .5, "lampY", skip="b")
def way(e, u0, u1, y, h=8, m="c_silver", sg=1, leaf="glass"):
    """выход на террасу: проём в кубиках, рама и распахнутая стеклянная створка. Оболочку режет skin(doors=...)"""
    e.fill(u0, u1, y, y + h, -1.7, 1.2, 0)
    for a, b, c, d, hide in ((u0 - .5, u0, y, y + h, "ldb"), (u1, u1 + .5, y, y + h, "rdb"), (u0 - .5, u1 + .5, y + h, y + h + .5, "lrub")): e.box(a, b, c, d, -1.1, .5, m, skip=hide)
    a = u0 + .1 if sg > 0 else u1 - .1; [e.k.face(leaf, [e.at(a + .06 * g, yy, d) for yy, d in ((y + .1, .5), (y + .1, 4.2), (y + h - .2, 4.2), (y + h - .2, .5))], e.u3 * g, 1.) for g in (-1, 1)]; e.box(a - .16, a + .16, y, y + h - .1, 4.2, 4.5, m, skip="ud"); e.box(a - .16, a + .16, y + 3.4, y + 3.9, .5, 4.2, m, skip="bfud")
def lights(k, cx, cz, rs, y, w=.7, m="lampY"):
    """светящиеся линии на потолке: квадраты вокруг ядра"""
    for r in rs:
        for a, b, c, d in ((-r, r, r - w, r), (-r, r, -r, w - r), (r - w, r, w - r, r - w), (-r, w - r, w - r, r - w)): k.face(m, [(cx + a, y, cz + c), (cx + b, y, cz + c), (cx + b, y, cz + d), (cx + a, y, cz + d)], -UP, 1.)
def steps(cx, cz, h, cuts, y0, y1):
    """вид издалека: квадрат со срезанными углами из коробок. cuts [(a, b)]: у каждого угла убрано a на b. Сетка нужна, чтобы каждая стенка была вся открыта или вся закрыта"""
    e = sorted({0., *(q for c in cuts for q in c)}); L = [-h + q for q in e] + [h - q for q in e[::-1]]; o = []
    for x0, x1 in zip(L, L[1:]):
        for z0, z1 in zip(L, L[1:]):
            a, b = (h - abs((p + q) / 2) for p, q in ((x0, x1), (z0, z1)))
            if not any(a < c and b < g or a < g and b < c for c, g in cuts): o.append((cx + x0, y0, cz + z0, cx + x1, y1, cz + z1))
    return o
def cube(cx, cz, h, y0, y1): return (cx - h, y0, cz - h, cx + h, y1, cz + h)
def slab(k, P, y, top="cnd", under="c_white", hole=None, th=1, v=3, t=1., vox=True):
    """перекрытие по выпуклому плану P (верх на y) с прямоугольной дырой hole (x0, x1, z0, z1)"""
    if vox:
        m = inside(k, P)
        if hole: m[int(hole[2]):int(hole[3]), int(hole[0]):int(hole[1])] = False
        k.v[int(y - th):int(y)][:, m] = v
    C = lambda Q, a, lim, sg: _clip(Q, lambda q: q[a], lim, sg) if len(Q) > 2 else Q; L = [P]
    if hole: x0, x1, z0, z1 = hole; mid = C(C(P, 0, x0, 1), 0, x1, -1); L = [C(P, 0, x0, -1), C(P, 0, x1, 1), C(mid, 1, z0, -1), C(mid, 1, z1, 1)]
    for Q in L:
        if len(Q) < 3: continue
        top and k.face(top, [(x, y, z) for x, z in Q], UP, t); under and k.face(under, [(x, y - th, z) for x, z in Q][::-1], -UP, .85)
def strip(k, a, b, U, N, w, d, m, d0=0., t=1., cap=False):
    """прямоугольное ребро из точки a в точку b: ширина w вдоль U, вылет от d0 до d по N; только видимые грани, рисунок вдоль ребра"""
    a, b, U, N = (np.array(q, float) for q in (a, b, U, N)); L = np.linalg.norm(b - a); q = lambda s, e, p: p + U * w / 2 * s + N * e; o = a[0] * 3.7 + a[2] * 1.3
    for (s0, e0), (s1, e1), n, c in (((-1, d), (1, d), N, w), ((1, d), (1, d0), U, d - d0), ((-1, d0), (-1, d), -U, d - d0)): k.face(m, [q(s0, e0, a), q(s1, e1, a), q(s1, e1, b), q(s0, e0, b)], n, t, st=[(o, 0), (o, c), (o + L, c), (o + L, 0)])
    if cap: k.face(m, [q(-1, d, b), q(1, d, b), q(1, d0, b), q(-1, d0, b)], UP, t, st=[(0, 0), (w, 0), (w, d - d0), (0, d - d0)])
def ridge(k, a, b, N, w, d, m, d0=-.1, t=1.):
    """острое ребро из двух граней (в полтора раза дешевле strip): рёбра фасада и углы кристалла"""
    a, b, N = (np.array(q, float) for q in (a, b, N)); N /= np.linalg.norm(N); u = np.cross(b - a, N); u *= w / 2 / np.linalg.norm(u)
    for g in (-1, 1): n = u * g / (w / 2) * d + N * w / 2; k.face(m, [a + u * g + N * d0, a + N * d, b + N * d, b + u * g + N * d0], n / np.linalg.norm(n), t)
def fins(k, sect, ya, yb, i, pitch, w, d, m, off=0., d0=0., edge=.6):
    """ряд рёбер на i-й стороне: идут от ya до yb и кончаются там, где сторона сузилась"""
    A, B = (np.array(sect(y), float) for y in (ya, yb)); j = (i + 1) % len(A); mA, mB = (A[i] + A[j]) / 2, (B[i] + B[j]) / 2; u = A[j] - A[i]; La, Lb = np.linalg.norm(u) / 2 - edge, np.linalg.norm(B[j] - B[i]) / 2 - edge; u /= np.linalg.norm(u); n = int(La / pitch) + 1
    for q in range(-n, n + 1):
        t = q * pitch + off
        if abs(t) > La: continue
        f = 1. if abs(t) <= Lb else (La - abs(t)) / (La - Lb)
        if f * (yb - ya) < 3: continue
        M = mA + (mB - mA) * f; a, b = mA + u * t, M + u * t; ridge(k, (a[0], ya, a[1]), (b[0], ya + (yb - ya) * f, b[1]), (-u[1], 0, u[0]), w, d, m, d0)
def band(k, P, y0, y1, d, m, d0=0., skip="b", only=None, t=1.):
    """пояс вокруг плана: стык на углах закрыт"""
    A, B = grow(P, d0) if d0 else P, grow(P, d)
    for i in range(len(P)):
        if only is not None and i not in only: continue
        j = (i + 1) % len(P); a, b, c, e = A[i], A[j], B[j], B[i]; n = np.array((-(c[1] - e[1]), 0, c[0] - e[0])); n /= np.linalg.norm(n); L = math.hypot(c[0] - e[0], c[1] - e[1]); h = [(0, -y0), (L, -y0), (L, -y1), (0, -y1)]
        k.face(m, [(e[0], y0, e[1]), (c[0], y0, c[1]), (c[0], y1, c[1]), (e[0], y1, e[1])], n, t, st=[(u, v + y1) for u, v in h])
        "u" in skip or k.face(m, [(e[0], y1, e[1]), (c[0], y1, c[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], UP, t); "d" in skip or k.face(m, [(a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y0, c[1]), (e[0], y0, e[1])], -UP, t)
        "b" in skip or k.face(m, [(b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1])], -n, t, st=[(u, v + y1) for u, v in h])
def rail(k, P, y, h=3.4, d=-.6, m="c_silver", only=None):
    """стеклянное ограждение террасы"""
    for i, e in enumerate(edges(k, grow(P, d))):
        if only is None or i in only: e.quad(0, e.L, y, y + h, 0, "glass"); e.quad(0, e.L, y, y + h, -.1, "glass", back=True); e.box(0, e.L, y + h, y + h + .25, -.2, .2, m, skip="lrdb")


# ---------- начинка ----------
def core(k, x0, z0, ys, w=22, d=22, top=None, m="cnc", lob="grn"):
    """железобетонное ядро: лестница на всю высоту и две шахты лифтов. ys уровни полов. Дыра для slab: (x0, x0 + w, z0, z0 + d). top: до какой высоты ядро"""
    x1, z1 = x0 + w, z0 + d; top = top or ys[-1] + 10; xs = x0 + 9; y0 = ys[0]; hole = (x0, x1, z0, z1); S = [Side(k, s, x0, x1, z0, z1) for s in "fblr"]
    for s in S:
        s.fill(0, s.L, y0, top, -1, 0, 3); e = 0
        # дверь на лестницу в задней стене, лифты в передней и правой
        D = {"b": [(s.L - 7, s.L - 2)], "r": [(4, 9), (13, 18)]}.get(s.face, []); ym = next((y for y in ys if y > 95), top); L = [(y0, ys[1], lob), (ys[1], ym, m), (ym, top, "c_silver")]
        for a, b in [*D, (s.L, s.L)]:
            for ya, yb, mm in L: s.quad(e, a, ya, yb, 0, mm, .95)
            if b > a:
                for p, q in zip(ys, [*ys[1:], top]): s.quad(a, b, p + 8, q, 0, next(q for a_, b_, q in L if p < b_), .95)
            e = b
        for a, b in D:
            for p in ys:
                if s.face == "b": s.fill(a, b, p, p + 8, -1, 0, 0)
                elif p < ys[-1]: s.quad(a - .4, b + .4, p, p + 8.4, .06, "c_dark"); s.quad(a, b, p, p + 8, .12, "c_chrome"); s.quad((a + b) / 2 - .1, (a + b) / 2 + .1, p, p + 8, .16, "c_black")
                else: s.pic(a + .5, b - .5, p + 3, p + 7, .06, "vent")
        s.quad(0, s.L, y0, top, -1, "c_grey", .8, back=True)
    k.box((xs + .5, (y0 + top) / 2, (z0 + z1) / 2), (.9, top - y0, d - 2), "c_grey", vox=False, skip="udbf", t=.85)
    a0, b0 = x0 + 1, z0 + 1; W, run = w - 14, d - 10; hw = (W - 1) / 2  # марши: 8 в ширину, площадки по 4
    lv = sorted({*ys, *((a + b) // 2 for a, b in zip(ys, ys[1:]) if b - a > 25)})  # этаж выше 25 идёт в четыре марша, иначе слишком круто
    for y in lv: k.box((a0 + W / 2, y - .5, b0 + 2), (W, 1, 4), "cnc", skip="lrb" if y in ys else "lr", t=.9)
    for a, b in zip(lv, lv[1:]):
        h = b - a; half = int(h // 2)
        for sg, y, n, xa in ((1, a, half, a0), (-1, a + half, int(h - half), a0 + W - hw)):
            st = 1 if a < 30 else 2; z = lambda q: b0 + 4 + (q if sg > 0 else run - q)
            for i in range(n): k.fill(np.array((xa + hw / 2, y + i - 1, z((i + .5) / n * run))), np.array((hw / 2, 1, max(.5, run / n / 2))), np.eye(3), 3)
            for i in range(0, n, st):
                g = min(n, i + st); p, q, yy = z(i / n * run), z(g / n * run), y + g; k.face("c_silver", [(xa, y + i, p), (xa + hw, y + i, p), (xa + hw, yy, p), (xa, yy, p)], np.array((0, 0, -1. * sg)), .8); k.face("c_silver", [(xa, yy, p), (xa + hw, yy, p), (xa + hw, yy, q), (xa, yy, q)], UP, .95)
            k.face("c_silver", [(xa, y - 1, z(0)), (xa + hw, y - 1, z(0)), (xa + hw, y + n - 1, z(run)), (xa, y + n - 1, z(run))], np.array((0, -1., .5 * sg)) / 1.118, .7)
            u = xa + (hw if sg > 0 else 0); k.beam((u, y + 3.4, z(0)), (u, y + n + 3.4, z(run)), .2, .3, "c_dark", vox=False, skip="lrd")
        k.box((a0 + W / 2, a + half - .5, z1 - 3), (W, 1, 4), "cnc", skip="lrf", t=.9)
    return hole
def posts(k, L, y0, y1, s=2, m="c_silver"):
    """колонны у края: L точки (x, z), угол колонны"""
    for x, z in ((round(a), round(b)) for a, b in L): k.box((x + s / 2, (y0 + y1) / 2, z + s / 2), (s, y1 - y0, s), m, skip="ud", vm=3, t=.95)
def tree(k, x, y, z, h=9, r=5, seed=0, pot=True):
    pot and k.box((x, y + .8, z), (3.4, 1.6, 3.4), "c_dark", vox=False, skip="d"); k.log((x, y + 1, z), (x, y + h * .6, z), .3, "c_brown", n=5, ends=None, vox=False); q = random.Random(seed * 7 + 3); a = q.random() * TAU
    for f, g, yy, w, hh in ((0, 0, .7, 1., .52), (a, .24, .6, .8, .42), (a + 2.4, .2, .84, .7, .36)): k.blob((x + math.cos(f) * r * g, y + h * yy, z + math.sin(f) * r * g), (r * w, h * hh, r * w), "c_leafy", seed=seed + yy * 9, sub=1, rough=.16, flat=False, vox=False, t=1 + .12 * math.sin(seed * 2.3 + f * 3))
def hedge(e, u0, u1, y, d0, d1, m="c_white", h=2.2): e.box(u0, u1, y, y + .9, d0, d1, m, skip="d"); e.box(u0 + .3, u1 - .3, y + .9, y + .9 + h, d0 + .3, d1 - .3, "lawn", skip="d")


def glaze(e, y0, y1, door=False, frame="c_dark", bay=8, rows=(11, 22), hd=9, wd=10, m="glass", sw=1):
    """стена вестибюля: прозрачное стекло в частой раме; door: посередине открытый проход wd на hd с распахнутыми створками (sw=-1 внутрь). Кубики стены уже должны стоять"""
    n = max(1, round(e.L / bay)); c = e.L / 2; P = [(0, e.L, y0)]
    if door: e.fill(c - wd / 2, c + wd / 2, y0, y0 + hd, -1.5, .5, 0); P = [(0, c - wd / 2, y0), (c + wd / 2, e.L, y0), (c - wd / 2, c + wd / 2, y0 + hd)]
    for a, b, y in P: e.quad(a, b, y, y1, 0, m); e.quad(a, b, y, y1, -.1, m, back=True)
    for j in range(n + 1): u = j * e.L / n; e.box(u - .25, u + .25, y0 + hd if door and abs(u - c) < wd / 2 - .1 else y0, y1, -.4, .8, frame, skip="ud")
    for q in rows:
        if y0 + q < y1 - 2: e.box(0, e.L, y0 + q - .25, y0 + q + .25, -.3, .5, frame, skip="lr")
    if door:
        D = (lambda a, b: (a, b)) if sw > 0 else (lambda a, b: (-b, -a))
        for a, b in ((c - wd / 2 - .8, c - wd / 2), (c + wd / 2, c + wd / 2 + .8)): e.box(a, b, y0, y0 + hd + .8, -1.2, 1.4, "c_silver", skip="d")
        e.box(c - wd / 2, c + wd / 2, y0 + hd, y0 + hd + .8, -1.2, 1.4, "c_silver", skip="lr")
        for a in (c - wd / 2 + .3, c + wd / 2 - .3): e.box(a - .12, a + .12, y0 + .1, y0 + hd - .3, *D(1.4, 5.8), "glass", skip="ud"); e.box(a - .2, a + .2, y0 + 3.6, y0 + 4.1, *D(1.4, 5.8), "c_silver", skip="bf"); e.box(a - .2, a + .2, y0, y0 + hd - .2, *D(5.6, 5.9), "c_silver", skip="d")
def lobby(k, P, y0, y1, doors, **q):
    body(k, lambda y: P, y0, y1); [glaze(e, y0, y1, i in doors, **q) for i, e in enumerate(edges(k, P))]
def canopy(e, u0, u1, y, d0, d1, m="c_dark", rods=True):
    """козырёк над входом со светильниками снизу и тягами"""
    e.box(u0, u1, y, y + 1, d0, d1, m, skip="b"); e.box(u0 + .4, u1 - .4, y + 1, y + 1.25, d0, d1 - .4, "c_silver", skip="bd"); e.fill(u0, u1, y, y + 1, d0 - 1.5, d1, 8); n = max(2, int((u1 - u0) / 7))
    for i in range(n): u = u0 + (i + .5) * (u1 - u0) / n; e.box(u - .3, u + .3, y - .1, y, d0 + 1.5, d1 - 1.5, "lampY", skip="u")
    if rods: [e.k.beam(e.at(u, y + 1, d1 - 1.5), e.at(u, y + 9, d0 + .2), .25, .25, "c_silver", vox=False, skip="lr") for u in (u0 + 1.5, u1 - 1.5)]
def divide(k, x, z0, z1, ys, door, m="c_white"):
    """стена поперёк x (клетка x..x+1) между уровнями ys с проёмом door (от, до) высотой 8"""
    for a, b in zip(ys, ys[1:]):
        k.v[a:b, z0:z1, x] = 4; k.v[a:a + 8, z0 + door[0]:z0 + door[1], x] = 0
        for p, q, y in ((z0, z0 + door[0], a), (z0 + door[1], z1, a), (z0 + door[0], z0 + door[1], a + 8)):
            for X, n in ((x, -1.), (x + 1, 1.)): k.face(m, [(X, y, p), (X, y, q), (X, b, q), (X, b, p)], np.array((n, 0, 0)), .95)
def hall(k, x0, z0, w, d, y, seed=0, wide=None):
    """мебель вестибюля вокруг ядра: стойка, турникеты, диваны, деревья в кадках"""
    x1, z1 = x0 + w, z0 + d; cx = x0 + w / 2; k.box((cx, y + 1.9, z1 + 7), (15, 3.8, 2), "grr", skip="d"); k.box((cx, y + 4, z1 + 7.2), (16, .4, 3), "c_white", vox=False); k.box((cx, y + 16, z1 + .3), (14, 8, .5), "c_wood", vox=False, skip="b"); k.box((cx, y + 20.4, z1 + .5), (14, .4, .6), "lampY", vox=False)
    for i in range(5): k.box((x1 + 4 + i * 3.4, y + 1.7, z0 + d / 2 + 2), (.8, 3.4, 4), "c_silver", skip="d")
    for sx, sz in ((-1, 1), (1, 1), (-1, -1)):
        a, b = cx + sx * (wide or w / 2 + 11), z0 + d / 2 + sz * (d / 2 + 6); k.box((a, y + .8, b), (8, 1.6, 3), "c_navy", skip="d"); k.box((a, y + 2.2, b - sz * 1.2), (8, 2, .8), "c_navy", vox=False, skip="d"); k.box((a, y + .7, b + sz * 4.4), (4, 1.4, 2.4), "c_wood", vox=False, skip="d"); wide or tree(k, a + sx * 7, y, b, 10, 5, seed + sx + 3 * sz)
def rooms(k, P, y, hole, w, m="inw", m2="iny"):
    """только перегородки с дверями на верхних этажах, w: какие из шести"""
    x0, x1, z0, z1 = hole; X0, X1, Z0, Z1 = (round(f(p[i] for p in P)) - g for f, i, g in ((min, 0, -2), (max, 0, 2), (min, 1, -2), (max, 1, 2)))
    L = (((x1, z1), (x1, Z1), (4, 9)), ((x0, z1), (x0, Z1), (6, 11)), ((X0, z0), (x0, z0), (5, 10)), ((x1, z0), (X1, z0), (5, 10)), ((x0 - 1, Z0), (x0 - 1, z0), (8, 13)), ((x1, z1 - 1), (X1, z1 - 1), (9, 14)))
    for i in w: a, b, d = L[i]; partition(k, a, b, y, y + 10, m, m2, door=d)
def office(k, P, y, hole, seed=0, n=14, m="inw"):
    """перегородки и столы на рабочем этаже"""
    r = random.Random(seed); x0, x1, z0, z1 = hole; X0, X1, Z0, Z1 = min(p[0] for p in P) + 3, max(p[0] for p in P) - 3, min(p[1] for p in P) + 3, max(p[1] for p in P) - 3; h = 10
    for a, b, dd in (((x1, z1), (x1, Z1), (4, 9)), ((x0, z1), (x0, Z1), (4, 9)), ((X0, z0), (x0, z0), (5, 10)), ((x1, z0), (X1, z0), (5, 10))): partition(k, (round(a[0]), round(a[1])), (round(b[0]), round(b[1])), y, y + h, m, "inb", door=dd)
    for _ in range(n):
        a, b = r.uniform(X0 + 5, X1 - 5), r.uniform(Z0 + 5, Z1 - 5)
        if x0 - 7 < a < x1 + 7 and z0 - 5 < b < z1 + 5 or abs(a - x0) < 5 or abs(a - x1) < 5 or abs(b - z0) < 4: continue
        k.box((a, y + 2.4, b), (6, .4, 3), "c_wood", vox=False); k.box((a, y + 1.1, b), (5.4, 2.2, .4), "c_grey", skip="ud"); k.box((a, y + 3.7, b - .6), (2.4, 1.6, .2), "c_black", vox=False)


# ---------- крыша ----------
def chiller(k, x, y, z, w=9, d=6, fans=2):
    k.box((x, y + .4, z), (w + .6, .8, d + .6), "c_dark", skip="d"); k.box((x, y + 2.6, z), (w, 3.8, d), "rbl", skip="d")
    for i in range(fans): u = x + (i + .5 - fans / 2) * w / fans; k.log((u, y + 4.5, z), (u, y + 5.3, z), min(d, w / fans) * .42, "c_dark", n=8, ends="c_black", vox=False)
def cradle(k, x, y, z, a=0, L=16):
    """кран для мойки окон: рельс, тележка, стрела"""
    c, s = math.cos(a), math.sin(a); k.box((x, y + 1.4, z), (5, 2.8, 5), "c_orange", skip="d"); k.beam((x, y + 2.8, z), (x, y + 7, z), 1.4, 1.4, "c_white"); k.beam((x - c * L * .3, y + 7, z - s * L * .3), (x + c * L * .7, y + 7.6, z + s * L * .7), 1.1, 1.2, "c_white"); k.box((x - c * L * .3, y + 6.6, z - s * L * .3), (2.4, 2.4, 2.4), "c_dark", vox=False); k.beam((x + c * L * .66, y + 7, z + s * L * .66), (x + c * L * .66, y + 4.4, z + s * L * .66), .5, .5, "c_dark", vox=False)
def beacon(k, x, y, z, h=3): k.beam((x, y, z), (x, y + h, z), .3, .3, "c_steel", vox=False, skip="lr"); k.box((x, y + h + .4, z), (.8, .8, .8), "lampR", vox=False)


@model(104, 420, 104, 1)
def neba(k, i):
    tidy(k); r = random.Random(5); C = 52.; Q = lambda h, c: cham(C, C, h, h, c); X0, Z0 = 41, 41
    T = [(34, 166, Q(40.5, 2), Q(37.5, 17)), (166, 276, Q(33, 10), Q(30.5, 19)), (276, 364, Q(26, 11), Q(24, 17)), (364, 397, Q(19.5, 9), Q(18.5, 11.5))]
    ys = [1, *range(34, 365, 22), 397]; hole = core(k, X0, Z0, ys, top=406)
    # вестибюль отступает под башню, башня стоит на столбах
    B = Q(36, 4); O = Q(44, 3); slab(k, O, 1, "plaza", None, hole); band(k, O, 0, 1, .5, "c_grey", skip="bd"); lobby(k, B, 1, 33, (0, 2, 4, 6)); hall(k, X0, Z0, 22, 22, 1); lights(k, C, C, (19, 29), 32.94)
    for a in (-1, 1):
        for b in (-38, -13, 13, 38):
            for x, z in ((C + b, C + a * 38), (C + a * 38, C + b))[: 1 if abs(b) > 30 else 2]: k.log((x, 1, z), (x, 32, z), 1.9, "c_silver", n=8, ends=None); k.log((x, 1, z), (x, 2.4, z), 2.4, "c_dark", n=8, ends="c_dark", vox=False)
    ed = edges(k, B); eo = edges(k, O)
    for q in (0, 4): canopy(ed[q], ed[q].L / 2 - 13, ed[q].L / 2 + 13, 11.5, .8, 14)
    for q in (2, 6): canopy(ed[q], ed[q].L / 2 - 8, ed[q].L / 2 + 8, 11.5, .8, 10, rods=False)
    for e in eo[::2]: hedge(e, 3, 24, 1, -3.4, -.4, m="grn"); hedge(e, e.L - 24, e.L - 3, 1, -3.4, -.4, m="grn")
    slab(k, Q(40.5, 2), 34, "c_grey", "c_white", hole); band(k, Q(40.5, 2), 32, 35, .7, "c_silver", d0=-5.5, skip="b"); band(k, Q(40.5, 2), 31.7, 32, .3, "lampB", d0=-.4, skip="bu")
    office(k, Q(38, 14), 34, hole, 1)
    for n, (a, b, A, D) in enumerate(T):
        g = a + (11 if n else 0); S = lerp(A, D, a, b); body(k, S, a, b); skin(k, S, range(g, b + 1, 11), "gla", r)
        if n:  # технический этаж утоплен, из него два выхода на террасу
            V = grow(A, -1); eV = edges(k, V); w = eV[0].L / 2; D_ = {q: (w - 2.5, w + 2.5, 8) for q in (0, 4)}; skin(k, lambda y: V, [a, a + 5.5, a + 11], "rbd", back="cnd", doors=D_); [way(eV[q], w - 2.5, w + 2.5, a) for q in D_]; band(k, S(g), g - .6, g + .4, .5, "c_silver", d0=-1, skip="b")
        view(k, S, g, b, [y for y in range(a, b, 22)], pitch=16)
        for q in (0, 2, 4, 6): fins(k, S, g + .5, b, q, 8, .7, 1.1, "c_silver")
        for y in range(a + 44, b - 10, 44): band(k, S(y), y - .5, y + .5, .6, "c_silver", d0=-.2, skip="b")
        for (x, z), (u, w) in zip(S(g), D):  # рёбра кристалла
            N = np.array((x + u - 2 * C, 0, z + w - 2 * C)); N /= np.linalg.norm(N); ridge(k, (x, g, z), (u, b, w), N, 1.5, .45, "c_silver", -.3)
            if n > 1: ridge(k, np.array((x, g, z)) + N * .35, np.array((u, b, w)) + N * .35, N, .5, .35, "lampB")
        for y in range(a, b, 22):
            if y > a: slab(k, S(y), y, "c_grey", "c_white", hole)
        posts(k, [(x - 1, z - 1) for x, z in grow(D, -3.5)][n % 2::2], a, b)
        slab(k, D, b, "plaza" if n < 3 else "roof", "c_white", hole); band(k, D, b - 1.6, b + .5, .8, "c_silver", d0=-.7, skip="b"); band(k, D, b - 1.9, b - 1.6, .5, "lampB", d0=-.2, skip="bu")  # терраса на уступе
        if n < 3:
            rail(k, D, b)
            for q, e in enumerate(edges(k, D)[::2]): [hedge(e, u0, u1, b, -2.7 if n == 0 else -3.4, -.9) for u0, u1 in (((2.5, e.L - 2.5),) if q % 2 else ((2, e.L / 2 - 3.5), (e.L / 2 + 3.5, e.L - 2)))]
            for e in edges(k, D)[1::2] if n < 2 else []: p = e.at(e.L / 2, b, -4); tree(k, p[0], b, p[2], 8, 5, int(p[0]) + n)
    # корона: четыре стеклянных паруса с косым верхом
    D = T[-1][3]; V = grow(D, -1); body(k, lambda y: D, 397, 401)
    for q in range(8):
        e, f = E(k, D[q], D[(q + 1) % 8]), E(k, V[q], V[(q + 1) % 8]); h0, h1 = ((404, 419.3) if q % 2 == 0 else (402, 402)); y = lambda u: h0 + (h1 - h0) * u / e.L; yy = lambda u: y(u) - 397
        for d, bk in ((0, False), (-.5, True)): P = [e.at(0, 397, d), e.at(e.L, 397, d), e.at(e.L, h1, d), e.at(0, h0, d)]; s_ = [(-e.L / 2, 0), (e.L / 2, 0), (e.L / 2, 397 - h1), (-e.L / 2, 397 - h0)]; k.face("gld" if bk else "gla", P[::-1] if bk else P, -e.n if bk else e.n, 1., st=s_[::-1] if bk else s_)
        k.beam(e.at(0, h0 + .1, -.25), e.at(e.L, h1 + .1, -.25), .5, .5, "lampB" if q % 2 == 0 else "c_silver", vox=False, skip="lr" if q % 2 else "")
        if q % 2 == 0:
            for t in np.arange(-math.floor(e.L / 8) * 4, e.L / 2, 4): u = e.L / 2 + t; ridge(k, e.at(u, 397.5), e.at(u, y(u)), e.n, .6, .8, "c_silver"); t % 8 or e.k.beam(e.at(u, 398, -5), e.at(u, y(u) - 1.5, -.7), .5, .5, "c_steel", vox=False, skip="lr")
            e.box(e.L - .5, e.L + .3, 397, 419.6, -.7, .4, "c_silver", skip="d")
    k.box((C, 406.4, C), (23, .8, 23), "roof"); roofdoor(k, X0, Z0, 397); chiller(k, C - 4, 406.8, C + 4); chiller(k, C - 4, 406.8, C - 5); k.log((C + 7, 406.8, C), (C + 7, 410, C), 2.6, "sheet", n=10, ends="c_steel"); beacon(k, C + 7, 410, C)
    k.mass = [cube(C, C, 37, 0, 35)]
    for n, (a, b, A, D) in enumerate(T):  # каждый ярус: утопленный этаж и две-три ступени сужения
        g = a + (11 if n else 0); m = 3 if n == 0 else 2 if n < 3 else 1; n and k.mass.append(cube(C, C, C - min(p[0] for p in A) - 1, a, g + 2))
        for j in range(m): f = (j + .5) / m; h = C - min(p[0] for p in S_(A, D, f)); c = h - max(p[0] for p in S_(A, D, f)[:2]) + C; k.mass += steps(C, C, h + .4, [(c * .6, c * .6)], g + (b - g) * j / m, g + (b - g) * (j + 1) / m)
    for u0, u1, y in ((-6, 0, 407), (0, 4, 412), (4, 7, 417)): k.mass += [(C + x0, 397, C + z0, C + x1, y, C + z1) for x0, z0, x1, z1 in ((u0, 17.3, u1, 18.5), (17.3, -u1, 18.5, -u0), (-u1, -18.5, -u0, -17.3), (-18.5, u0, -17.3, u1))]  # паруса
    k.mass.append(cube(C, C, 11.5, 397, 407))


@model(96, 350, 96, 1)
def nebb(k, i):
    tidy(k); r = random.Random(8); C = 48.; X0 = Z0 = 37; hole = (37, 59, 37, 59)
    B = [(0, 0, 0, 33), (12, 2, -2, 33), (-10, -3, 1, 32.5), (13, 2, 2, 32), (-11, -2, -1, 31), (8, 0, 0, 29)]; F = [33 + 55 * n for n in range(6)]
    ys = [1] + [y for f in F[:-1] for y in (f, f + 22, f + 44)] + [308, 341]; core(k, X0, Z0, ys, top=349.5)
    # вестибюль
    L = turned(C, C, 28, 28, 0); O = turned(C, C, 42, 42, 0); slab(k, O, 1, "plaza", None, hole); band(k, O, 0, 1, .5, "c_grey", skip="bd"); lobby(k, L, 1, 32, (0, 2), frame="c_white"); hall(k, X0, Z0, 22, 22, 1, 4); lights(k, C, C, (16, 24), 31.94); ed = edges(k, L); eo = edges(k, O)
    canopy(ed[0], 14, 42, 12, .8, 16, "c_white"); canopy(ed[2], 14, 42, 12, .8, 12, "c_white")
    for e in eo: hedge(e, 3, 22, 1, -3.4, -.4, "c_white"); hedge(e, e.L - 22, e.L - 3, 1, -3.4, -.4, "c_white"); p = e.at(26, 1, -5); tree(k, p[0], 1, p[2], 13, 8, int(p[0]))
    for a in (-1, 1):
        for b in (-31, -11, 11, 31):
            for x, z in ((C + b, C + a * 31), (C + a * 31, C + b))[: 1 if abs(b) > 30 else 2]: k.box((x, 16.5, z), (2, 31, 2), "c_white", skip="ud", vm=3)
    posts(k, [(C + a * 20 - 1, C + b * 20 - 1) for a in (-1, 1) for b in (-1, 1)], 33, 308)
    for n, ((g, dx, dz, h), y0) in enumerate(zip(B, F)):
        P = turned(C + dx, C + dz, h, h, g); H = 44 if n < 5 else 33; y1 = y0 + H; body(k, lambda y: P, y0, y1); skin(k, lambda y: P, range(y0, y1 + 1, 11), "glc", r, 16)
        slab(k, P, y0, "c_beige", "c_wood", hole)
        if n < 5: slab(k, P, y0 + 22, "c_beige", "c_white", hole)
        slab(k, P, y1, "plaza" if n < 5 else "roof", None, hole)
        view(k, lambda y: P, y0, y1, range(y0, y1, 22), pitch=21.3, rows=(2.8,))
        # белая рама объёма и сдвинутые рёбра
        band(k, P, y0 - 1.2, y0 + 1.8, 1.5, "c_white", d0=-.5, skip="b"); band(k, P, y1 - 2, y1 + 1, 1.5, "c_white", d0=-1, skip=""); band(k, P, y0 - 1.4, y0 - 1.2, .9, "lampY", d0=.5, skip="bu")
        E_ = edges(k, P)
        for e in E_:
            for u0, u1, u, sg in ((-1.5, 1.2, 1.2, 1), (e.L - 1.2, e.L + 1.5, e.L - 1.2, -1)): e.quad(u0, u1, y0 + 1.8, y1 - 2, 1.5, "c_white"); k.face("c_white", [e.at(u, y, d) for y, d in ((y0 + 1.8, 0), (y0 + 1.8, 1.5), (y1 - 2, 1.5), (y1 - 2, 0))], e.u3 * sg, 1.)  # угол рамы
            for q, (a, b) in enumerate(((y0 + 1.8, y0 + 22), (y0 + 22, y1 - 2))):
                e.box(1.2, e.L - 1.2, a - .5, a + .5, -.1, 1., "c_white", skip="blr") if q else None
                m = (5.333, 10.667)[(q + n) % 2]; N = int((e.L - 3) / m)
                for j in range(N + 1):
                    u = e.L / 2 + (j - N / 2) * m
                    if 2 < u < e.L - 2: ridge(k, e.at(u, a), e.at(u, b), e.n, 1., 1.3, "c_white")
        if n < 5:  # терраса на крыше объёма и утопленный этаж над ней
            Q = turned(C, C, 23, 23, 0); D_ = {q: (28, 33, 8) for q in (0, 2)}; body(k, lambda y: Q, y1, y1 + 11); skin(k, lambda y: Q, [y1, y1 + 11], "gla", r, doors=D_); view(k, lambda y: Q, y1, y1 + 11, (y1,), pitch=99, rows=(2.8,), doors=D_); [way(edges(k, Q)[q], 28, 33, y1) for q in D_]; rail(k, P, y1 + 1, 3, .3, "c_white")
            for q, e in enumerate(E_): hedge(e, 3, 20, y1, -4, -1.2); p = e.at(6, y1, -6.5); (q + n) % 5 < 3 and tree(k, p[0], y1, p[2], 9 + q % 2, 6.5, n * 4 + q)
    office(k, turned(C, C, 31, 31, 0), 33, hole, 2, 7)
    # крыша: белая пергола, холодильные машины, кран мойщиков окон
    P = turned(C, C, 26.5, 26.5, 8); k.box((C, 349.3, C), (23, .6, 23), "roof"); roofdoor(k, X0, Z0, 341)
    band(k, P, 347.5, 349, 0, "c_white", d0=-1.6, skip=""); band(k, P, 347.2, 347.5, -.4, "lampY", d0=-1.2, skip="b")
    for e in edges(k, P):
        for j in range(5): u = .8 + j * (e.L - 1.6) / 4; e.box(u - .7, u + .7, 341, 347.5, -1.5, -.1, "c_white", skip="ud", vox=True)
    chiller(k, C - 17, 341, C + 2, 6, 10, 1); chiller(k, C + 17, 341, C - 4, 6, 10, 1); cradle(k, C + 2, 341, C + 18, .3, 12)
    k.mass = [cube(C, C, 28.5, 0, 38)]
    for n, (g, dx, dz, h) in enumerate(B): k.mass.append(cube(C + dx, C + dz, h + 1.5, F[n] - 1, F[n] + (45 if n < 5 else 34))); n < 5 and k.mass.append(cube(C, C, 23, F[n] + 45, F[n] + 60))
    k.mass += [cube(C, C, 11.5, 341, 349.6), *[(C + a - 26, 347.3, C + b - 26, C + c + 26, 349, C + d + 26) for a, b, c, d in ((0, 0, 0, -50.5), (0, 50.5, 0, 0), (0, 0, -50.5, 0), (50.5, 0, 0, 0))]]


@model(112, 300, 88, 1)
def nebc(k, i):
    tidy(k); r = random.Random(12); A = rect(9, 47, 8, 80); B = rect(64, 102, 14, 74); X0, Z0 = 17, 33; hole = (X0, X0 + 22, Z0, Z0 + 22); T = 276; Tb = 232; S0, S1 = 26, 62
    ys = [1, *range(34, T + 1, 22)]; core(k, X0, Z0, ys, top=286); eA, eB = edges(k, A), edges(k, B)
    slab(k, rect(4, 108, 5, 83), 1, "plaza", None, hole); band(k, rect(4, 108, 5, 83), 0, 1, .5, "c_grey", skip="bd")
    # стеклянная пластина
    LA = rect(9, 47, 12, 76); body(k, lambda y: LA, 1, 33); [glaze(e, 1, 33, q != 3) for q, e in enumerate(edges(k, LA)) if q != 1]; slab(k, A, 34, "c_grey", "c_white", hole); body(k, lambda y: A, 33, T); skin(k, lambda y: A, range(34, T + 1, 11), "glg", r, 4, only=(0, 2, 3)); view(k, lambda y: A, 34, T, range(34, T, 22), only=(0, 2, 3), pitch=18, rows=(2.8,)); lights(k, X0 + 11, Z0 + 11, (17.5,), 32.94); band(k, A, 32, 35, .8, "c_silver", d0=-4.5, skip="b")
    for x, z in [(x, z) for x in (10, 18, 36, 44) for z in (77, 9)]: k.box((x + 1, 16.5, z + 1), (2, 31, 2), "c_silver", skip="ud", vm=3)
    for q in (0, 2, 3): fins(k, lambda y: A, 35, T, q, 8, .7, 1.3, "c_silver")
    for q in (0, 2, 3): [eA[q].box(0, eA[q].L, y - .6, y + .6, -.1, 1.5, "c_silver", skip="blr") for y in range(78, T, 44)]
    for x, z in ((9, 80), (47, 80), (47, 8), (9, 8)): N = np.array((x - 28, 0, (z - 44) * .55)); ridge(k, (x, 35, z), (x, 284 if z < 40 else 298, z), N, 2.4, 1, "c_silver", -.6)
    # каменная пластина: стекло в глубине каменной решётки, решётка идёт выше крыши и обнимает сад
    body(k, lambda y: B, 1, Tb); view(k, lambda y: B, 34, Tb, range(34, Tb, 22), only=(0, 1, 2), pitch=15.2, rows=(2.8,)); bank(k, 1); lights(k, 83, 44, (8, 15.5), 32.94)
    for q, e in enumerate(eB):
        if q != 3: glaze(e, 1, 33, q < 3, frame="c_dark", bay=e.L / round(e.L / 7.6)); skin(k, lambda y: B, range(34, Tb + 1, 11), "glc", r, 16, only=(q,))
        n = round(e.L / 7.6); p = e.L / n
        for j in range(n + 1):
            u = min(e.L - .2, max(.2, j * p)); 0 < j < n and q < 3 and j * 2 != n and e.fill(u - 1, u + 1, 1, Tb, -1, 0, 3)
            if q < 3 or j in (0, n): a = 1 if q == 3 or abs(u - e.L / 2) > 5 else 15; strip(k, e.at(u, a), e.at(u, 243.6), e.u3, e.n, 2.4 if 0 < j < n else 3, 2, "trv", d0=-.2 if 0 < j < n else -1.5); e.k.v[Tb:246][:, inside(k, [tuple(e.at(u + a_, 0, b_)[[0, 2]]) for a_, b_ in ((-1.2, .6), (1.2, .6), (1.2, -1.6), (-1.2, -1.6))])] = 3
        for y in (*range(33, Tb - 5, 22), Tb): q < 3 and e.box(0, e.L, y - 1.5, y + 1.5, -.1, 1.6, "trv", skip="blr", st="h")
        for y in range(45, Tb, 22): q < 3 and e.box(0, e.L, y - .5, y + .5, -.1, .4, "c_dark", skip="blru")
        w = 2.3 if q % 2 == 0 else -2; e.box(-w, e.L + w, 243.5, 246.5, -2, 2.3, "trv", skip="" if q % 2 == 0 else "lr", st="h", vox=True); q < 3 and e.box(0, e.L, 243.2, 243.5, -.8, -.3, "lampY", skip="u")
    def seam(k, q, back, z):
        """стекло шва по этажам: на этаже с висячим садом распахнутая дверь"""
        ln = [q.at(u, 0, -.9)[[0, 2]] for u in (0, q.L)]
        for y in range(34, Tb + 1, 11):
            n = (y - 56) // 22; dr = (y - 56) % 22 == 0 and n >= 0 and n % 2 == back; u0 = 10.8 if n % 4 < 2 else 1.6; L = ((0, u0, y), (u0 + 4.6, q.L, y), (u0, u0 + 4.6, y + 8)) if dr else ((0, q.L, y),)
            for a, b, lo in L: q.quad(a, b, lo, y + 11, 0, "gla", t=1.)
            if dr: [q.quad(a, b, lo, y + 11, -.9, "glass", back=True) for a, b, lo in L]; q.quad(0, q.L, y + 11, min(y + 44, Tb + 11), -.9, "glass", back=True)
            dr and way(q, u0, u0 + 4.6, y, sg=1 if u0 < 5 else -1)
    # шов: стекло в глубине, мостики между пластинами, висячие сады
    F, G = E(k, (47, S1), (64, S1)), E(k, (64, S0), (47, S0)); k.v[1:Tb + 11, S0:S1, 46] = 0; k.v[1:Tb, S0:S1, 64] = 0; e = eA[1]
    for x in (46, 64): divide(k, x, S0, S1, [1, 34], (6, 30), "trv"); divide(k, x, S0, S1, [*range(34, Tb + 1, 22), *([Tb + 11] if x < 50 else [])], (8, 20))  # стены к шву: проёмы на каждом этаже
    for z1, z0, a, b in ((26, 8, 34, T), (80, 62, 34, T), (62, 26, Tb + 11, T)): q = E(k, (47, z1), (47, z0), 34); q.quad(0, q.L, a, b, 0, "glg"); pane(k, *([(47 + g * .9, z) for z in (z1, z0)] * 2 for g in (-1,)).__next__(), a, b, [y for y in range(34, T, 22) if y > a - 22], pitch=18, rows=(2.8,)); [ridge(k, q.at(u, a), q.at(u, b), q.n, .7, 1.3, "c_silver") for u in range(2 if z0 != 26 else 4, int(q.L), 8)]
    for z1, z0 in ((26, 12), (76, 62)): q = E(k, (47, z1), (47, z0)); q.quad(0, q.L, 1, 34, 0, "trv"); q.quad(0, q.L, 1, 33, -1, "trv", back=True)
    for z0, z1 in ((14, S0), (S1, 74)): q = E(k, (64, z0), (64, z1)); q.quad(0, q.L, 1, Tb, 0, "trv"); q.quad(0, q.L, 1, Tb, -1, "c_beige", back=True)
    for q in (F, G): q.fill(0, q.L, 1, Tb + 11, -1, 0, 7); glaze(q, 1, 33, True, bay=q.L / 2, frame="c_silver"); [q.box(0, q.L, y - .3, y + .3, -.1, .6, "c_silver", skip="blr") for y in range(34, Tb + 1, 11)]; seam(k, q, q is G, S0 if q is G else S1); q.box(q.L / 2 - .3, q.L / 2 + .3, 34, Tb + 11, -.1, .9, "c_silver", skip="bud"); [q.box(u - .15, u + .15, 34, Tb + 11, .02, .5, "lampB", skip="bud") for u in (.5, q.L - .5)]
    F.quad(0, F.L, 34, 56, -.9, "glass", back=True); G.quad(0, G.L, 34, 78, -.9, "glass", back=True); J = rect(47, 64, S0, S1); [slab(k, J, y, "c_grey", "c_white") for y in range(34, Tb + 1, 22)]; slab(k, J, Tb + 11, "roof", "c_white")
    canopy(F, 1, 16, 12, .5, 18, "c_silver", rods=False); canopy(G, 1, 16, 12, .5, 12, "c_silver", rods=False)
    for n, y in enumerate(range(56, Tb + 1, 22)):
        q, d = (F, 12) if n % 2 == 0 else (G, 12); q.box(0, q.L, y - 1, y, 0, d, "c_white", skip="blr", vox=True); q.box(0, q.L, y, y + 2.2, d - 2.4, d, "c_white", skip="dlrf"); q.box(.1, q.L - .1, y + .4, y + 3.8, d - 2.2, d + .4, "lawn", skip="dlr"); q.box(0, q.L, y - 1.3, y - 1, d - 3, d - 2.7, "lampY", skip="lru"); u = .2
        while u < q.L - .6:  # свисающая зелень: полосы разной длины с острым концом
            w = min(r.uniform(.8, 1.9), q.L - .1 - u); h = r.uniform(1.5, 4) + 3 * abs(math.sin(u * .55 + n)); g = d + r.uniform(.42, .6); q.k.face("lawn", [q.at(u, y + 1.2, g), q.at(u, y + 1.2 - h * .7, g), q.at(u + w * r.uniform(.3, .7), y + 1.2 - h, g), q.at(u + w, y + 1.2 - h * .6, g), q.at(u + w, y + 1.2, g)], q.n, r.uniform(.72, 1.15)); u += w * .92
        c = q.at(4.6 if n % 4 < 2 else 12.6, y, 6.5); tree(k, c[0], y, c[2], 12, 8, n)
    for x, z in ((66, 17), (66, 70), (99, 17), (99, 70), (82, 17), (82, 70)): k.box((x + 1, Tb / 2, z + 1), (2, Tb - 2, 2), "c_silver", skip="ud", vm=3)
    for y in range(34, T + 1, 22): slab(k, A, y, "c_grey" if y < T else "roof", "c_white", hole) if y > 34 else None; y < Tb and slab(k, B, y, "c_grey", "c_white")
    hall(k, X0, Z0, 22, 22, 1, 2, wide=12); office(k, A, 34, hole, 3, 8); eB[0].box(eB[0].L / 2 - 5, eB[0].L / 2 + 5, 11.4, 15.2, .6, 1.6, "c_dark", skip="b"); eB[0].pic(eB[0].L / 2 - 4.8, eB[0].L / 2 + 4.8, 11.6, 15, 1.65, "sg_bank")
    # сад на крыше каменной пластины
    slab(k, B, Tb, "plaza", "c_white"); [k.box((x, Tb + .6, z), (w, 1.2, d), "lawn", skip="d", vox=False) for x, z, w, d in ((73, 26, 13, 18), (93, 26, 13, 18), (73, 60, 13, 22), (93, 60, 13, 22))]
    for n, (x, z) in enumerate(((72, 22), (94, 30), (73, 54), (92, 66), (75, 66), (94, 53))): tree(k, x, Tb + 1, z, 13 + n % 3, 9, n + 20, pot=False)
    for z in (39, 46): k.box((83, Tb + 1.4, z), (8, .5, 2.4), "c_wood", vox=False); k.box((83, Tb + .6, z), (7, 1.2, .5), "c_dark", vox=False, skip="ud")
    # косая корона стеклянной пластины
    H = lambda z: 284 + (z - 8) / 72 * 14.5; m = inside(k, A); m &= ~erode(m); Zc = (np.arange(k.D) + .5)[:, None]
    for y in range(T, 299): k.v[y][m & (H(Zc) > y)] = 7
    for q, e in enumerate(eA):
        h0, h1 = H(e.at(0, 0)[2]), H(e.at(e.L, 0)[2])
        for d, bk in ((0, False), (-.6, True)): P = [e.at(0, T, d), e.at(e.L, T, d), e.at(e.L, h1, d), e.at(0, h0, d)]; s_ = [(0, 0), (e.L, 0), (e.L, T - h1), (0, T - h0)]; k.face("ald" if bk else "glb", P[::-1] if bk else P, -e.n if bk else e.n, 1., st=s_[::-1] if bk else s_)
        k.beam(e.at(0, h0 + .3, -.3), e.at(e.L, h1 + .3, -.3), 1.2, .7, "c_silver", vox=False, skip="lr"); k.beam(e.at(0, h0 + .2, .5), e.at(e.L, h1 + .2, .5), .3, .3, "lampB", vox=False, skip="lr")
        if q % 2: [ridge(k, e.at(u, T), e.at(u, H(e.at(u, 0)[2])), e.n, .7, 1.3, "c_silver") for u in range(4, 72, 8)]
        else: fins(k, lambda y: A, T, h0, q, 8, .7, 1.3, "c_silver")
    k.box((28, 286.4, 44), (23, .8, 23), "roof"); roofdoor(k, X0, Z0, T); chiller(k, 20, T, 64); chiller(k, 32, T, 64); chiller(k, 20, T, 72); cradle(k, 38, T, 20, 1.2, 14); beacon(k, 28, 286.8, 44, 6)
    k.mass = [(9, 0, 8, 47, 284, 80), (64, 0, 12.4, 103.6, 246, 75.6), (47.35, 0, S0, 63.65, Tb + 11, S1)]; y = 284
    for z, z1 in ((8, 24), (24, 40), (40, 58), (58, 80)): h = H((z + z1) / 2); k.mass += [(9, y, z, 47, h, 80), *([(9, h - .2, z, 47, h + .05, z1)] if z1 < 80 else [])]; z > 8 or k.mass.append((9, 283.8, 8, 47, 284.05, 9)); y = h


def bank(k, y):
    """зал банка в каменной пластине: стойка с окошками, банкоматы, ограждение очереди, диваны"""
    k.box((82, y + 1.9, 30), (24, 3.8, 2.4), "grn", skip="d"); k.box((82, y + 4, 30.3), (24.8, .4, 3.4), "c_wood", vox=False); k.box((82, y + 9, 24.4), (26, 18, 1), "trv", skip="db"); k.box((82, y + 14.5, 25), (14, 5, .4), "c_dark", vox=False, skip="b"); k.box((82, y + 11.6, 25.1), (14, .4, .4), "lampY", vox=False)
    for i in range(4): x = 73 + i * 6; k.box((x, y + 5.7, 30.2), (4.6, 3, .2), "glass", vox=False, skip="lrud"); k.box((x - 2.6, y + 5.7, 30.2), (.3, 3, .5), "c_silver", vox=False, skip="ud"); k.box((x, y + 5, 28.4), (2.2, 1.5, .2), "c_black", vox=False)
    for z in (50, 55, 60): k.box((66.6, y + 3.4, z), (2.6, 6.8, 3.6), "c_navy", skip="dl"); k.box((67.95, y + 4.6, z), (.15, 1.8, 2.2), "lampB", vox=False, skip="l"); k.box((68.2, y + 3.2, z), (.8, .4, 2.6), "c_silver", vox=False, skip="l")
    for x in (74, 80, 86, 92): k.box((x, y + 1.6, 37), (.4, 3.2, .4), "c_chrome", vox=False, skip="d"); x < 92 and k.box((x + 3, y + 2.8, 37), (5.6, .5, .12), "c_red", vox=False, skip="lrud")
    for x, z in ((80, 52), (92, 56)): k.box((x, y + .8, z), (8, 1.6, 3), "c_navy", skip="d"); k.box((x, y + 2.2, z - 1.2), (8, 2, .8), "c_navy", vox=False, skip="d")
    tree(k, 86.5, y, 53, 10, 5, 77)
def notch(cx, cz, h, c):
    """квадрат с вырезанными углами: стороны 0, 3, 6, 9 главные"""
    return [(cx + a, cz + b) for a, b in ((c - h, h), (h - c, h), (h - c, h - c), (h, h - c), (h, c - h), (h - c, c - h), (h - c, -h), (c - h, -h), (c - h, c - h), (-h, c - h), (-h, h - c), (c - h, h - c))]
@model(90, 520, 90, 1)
def nebd(k, i):
    tidy(k); r = random.Random(21); C = 45.; X0 = Z0 = 34; hole = (34, 56, 34, 56)
    T = [(56, 210, 33, 6, 8), (210, 320, 28, 5, 7), (320, 408, 22, 4, 6), (408, 436, 16, 3, 5)]; ys = [1, 34, *range(56, 409, 22), 436]; core(k, X0, Z0, ys[:-1], top=436)
    def deck(h, c, y, top="c_grey", under="c_white", hole=hole):
        slab(k, notch(C, C, h, c), y, None, None, hole); a = h - c
        for n, q in enumerate((rect(C - a, C + a, C - h, C + h), rect(C - h, C - a, C - a, C + a), rect(C + a, C + h, C - a, C + a))): slab(k, q, y, top, under, None if n else hole, vox=False)
    # каменное основание: высокие порталы, вход со всех сторон
    P = rect(5, 85, 5, 85); body(k, lambda y: P, 1, 56); slab(k, rect(2, 88, 2, 88), 1, "plaza", None, hole); band(k, rect(2, 88, 2, 88), 0, 1, .5, "c_grey", skip="bd")
    for q, e in enumerate(edges(k, P)):
        glaze(e, 1, 33, True, frame="c_dark", bay=80, sw=-1); skin(k, lambda y: P, (34, 45, 56), "glc", only=(q,))
        for u in (1.6, 9.6, 17.6, 25.6, 33.2, 46.8, 54.4, 62.4, 70.4, 78.4):
            w = 3.2; strip(k, e.at(u, 1), e.at(u, 57), e.u3, e.n, w, 2, "lim", d0=-.2); strip(k, e.at(u, 1), e.at(u, 4), e.u3, e.n, w + .5, 2.4, "grn", cap=True); e.fill(u - 1.5, u + 1.5, 1, 56, -1, 1, 3)
        canopy(e, 28, 52, 13, 0, 3 if q % 2 else 4.8, "c_dark", rods=False); e.box(35.5, 44.5, 16, 28, .1, .7, "c_dark", skip="b"); [e.box(37 + j * 3 - .2, 37 + j * 3 + .2, 17, 27, .7, .9, "lampY", skip="b") for j in range(3)]
        for a, b in ((4, 26), (54, 76)): hedge(e, a, b, 56, -5, -1.6, "lim")
        p = e.at(5.5, 56, -5.5); tree(k, p[0], 56, p[2], 11, 7, q + 40)
    for y0, y1, d, d0 in ((31.5, 34.5, 1.4, 0), (53.2, 56, 2.6, 0), (56, 58.4, 2.2, -.6)): band(k, P, y0, y1, d, "lim", d0=d0, skip="b" if d0 == 0 else "")
    for y in (*range(56, 58),): m = inside(k, P); k.v[y][m & ~erode(m)] = 3
    view(k, lambda y: P, 34, 56, (34,), pitch=16); lights(k, C, C, (17, 30), 32.94)
    slab(k, P, 34, "c_grey", "c_white", hole); slab(k, P, 56, "plaza", "c_white", hole); hall(k, X0, Z0, 22, 22, 1, 5); office(k, rect(7, 83, 7, 83), 34, hole, 6, 11)
    # ярусы: каменные рёбра во всю высоту, тёмное стекло в глубине
    for n, (a, b, h, c, m) in enumerate(T):
        P = notch(C, C, h, c); body(k, lambda y: P, a, b); ed = edges(k, P); w = ed[0].L / m; D_ = {q: (w * (m // 2 - 1) + 1.1, w * (m // 2) - 1.1, 8) for q in (0, 6)} if n == 0 else {}; F_ = range(a, b - 5, 22); mn = (0, 3, 6, 9)
        skin(k, lambda y: P, [*range(a, b, 22), b], "glc", r, 16, doors=D_)  # полоса рисунка на два этажа: стекло между рёбрами вытянуто вверх
        if n < 3: view(k, lambda y: P, a, b, F_, only=mn, pitch=w * 3, rows=(2.8,), m="c_grey", doors=D_); view(k, lambda y: P, a, b, (), only=[q for q in range(12) if q % 3], pitch=99)
        [way(ed[q], D_[q][0], D_[q][1], a) for q in D_]
        for q, e in enumerate(ed):
            if q % 3 == 0:
                for j in range(m + 1):
                    ends = j in (0, m); u = j * e.L / m; u = min(e.L - 1.4, max(1.4, u)) if ends else u; w = 3 if ends else 2.2; mid = abs(j - m / 2) <= 1; top = b + (3 if ends else 9 if mid else 6) * (1 if n < 3 else .7); d = 2 if ends or mid else 1.5
                    e.fill(u - 1, u + 1, a, b, -1, 0, 3); strip(k, e.at(u, a), e.at(u, top), e.u3, e.n, w, d, "lim", d0=-1.4 if ends else -.2); g = [e.at(u - w / 2, top, d), e.at(u + w / 2, top, d), e.at(u + w / 2, top, -1), e.at(u - w / 2, top, -1)]; t = e.at(u, top + 3, d / 2 - .5)
                    for x, y in zip(g, g[1:] + g[:1]): N = np.cross(y - x, t - x); L_ = math.dist(x, y); k.face("lim", [x, y, t], N / np.linalg.norm(N), 1., st=[(0, 7), (L_, 7), (L_ / 2, 3.6)])
                    q_ = [e.at(u + w / 2, b, -1), e.at(u - w / 2, b, -1), e.at(u - w / 2, top, -1), e.at(u + w / 2, top, -1)]; k.face("lim", q_, -e.n, .9)
                e.box(0, e.L, b - 2.5, b + 3, -.8, .9, "lim", skip="dlr", st="h"); e.fill(0, e.L, b, b + 3, -1, 0, 3)
                for y in range(a + 44, b - 20, 44): e.box(0, e.L, y - 1.2, y + 1.2, -.1, .8, "lim", skip="blru", st="h")
                if n > 1: [e.box(e.L / m * j - .2, e.L / m * j + .2, a + 12, b - 4, .05, .4, "lampY", skip="bud") for j in ((m - 1) / 2, (m + 1) / 2)]
            else: e.box(0, e.L, b - 2.5, b + 3, -.8, .5, "lim", skip="dlr", st="h"); e.fill(0, e.L, b, b + 3, -1, 0, 3)
        for y in range(a + 22, b, 22): deck(h, c, y)
        deck(h, c, b, "c_grey", None if n < 3 else "c_white", hole if n < 3 else None)
    # корона и шпиль
    for n, (a, b, h) in enumerate(((436, 450, 10), (450, 462, 6))):
        P = cham(C, C, h, h, h * .35); body(k, lambda y: P, a, b, 8); skin(k, lambda y: P, (a, b), "glc", only=(0, 2, 4, 6)); slab(k, P, b, "c_steel", None); band(k, P, b - 1.6, b + .6, .6, "lim", d0=-.6, skip="")
        for q, e in enumerate(edges(k, P)): strip(k, e.at(0, a), e.at(0, b + 3), e.u3, e.n, 1.6, 1.2, "lim", d0=-1, cap=True); q % 2 or e.box(e.L / 2 - .25, e.L / 2 + .25, a + 1, b - 2, 0, .4, "lampY", skip="bud"); q % 2 and e.quad(0, e.L, a, b, 0, "lim")
    for y0, y1, r0, r1 in ((462, 478, 3.2, 2), (478, 498, 1.7, 1), (498, 517, .8, .25)): k.log((C, y0, C), (C, y1, C), r0, "c_steel", n=8, r2=r1, ends=None, wob=0); k.log((C, y0 - .4, C), (C, y0 + .8, C), r0 + .7, "c_silver", n=8, ends="c_silver", vox=False)
    k.fill((C, 490, C), np.array((1, 28, 1)), np.eye(3), 8); [k.beam((C + a * 5, 462, C + b * 5), (C + a * 1.2, 480, C + b * 1.2), .5, .5, "c_steel", vox=False, skip="lr") for a in (-1, 1) for b in (-1, 1)]
    for y, d in ((464, 5.2), (479, 2.6), (499, 1.6)): [k.box((C + a * d, y + .5, C + b * d), (.9, .9, .9), "lampR", vox=False) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    k.box((C, 517.8, C), (1, 1.6, 1), "lampR", vox=False)
    k.mass = [cube(C, C, 41.5, 0, 58), *[q for a, b, h, c, _ in T for q in steps(C, C, h + 1.4, [(c, c)], a, b + 5)], cube(C, C, 11, 436, 451.5), cube(C, C, 7, 451, 464), cube(C, C, 2.6, 463, 480), cube(C, C, 1.3, 479, 500), cube(C, C, .6, 499, 518.5)]


@model(100, 250, 100, 2)
def nebe(k, i):
    tidy(k); r = random.Random(31 + i); C = 50.; X0 = Z0 = 39; hole = (39, 61, 39, 61); T = 231; ys = [1, *range(33, T + 1, 22)]; core(k, X0, Z0, ys, top=241, lob="grn" if i == 0 else "lim")
    O = cham(C, C, 48, 48, 4) if i == 0 else rounded(C, C, 47, 47, 22, 4); slab(k, O, 1, "plaza", None, hole); band(k, O, 0, 1, .5, "c_grey", skip="bd"); hall(k, X0, Z0, 22, 22, 1, 7 + i); lights(k, C, C, (18, 27), 31.94)
    posts(k, [(C + a * 30 - 1, C + b * 30 - 1) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b], 1, T)
    if i == 0:
        H, c = 42, 5; P = cham(C, C, H, H, c); L = cham(C, C, 36, 36, 4); lobby(k, L, 1, 32, (0, 2, 4, 6)); [(body(k, lambda y: P, a, b), skin(k, lambda y: P, range(max(33, a), b + 1, 11), "gld", r)) for a, b in ((32, 121), (143, T))]
        # пояс с садом за решёткой: два этажа, стекло утоплено на 8
        V = cham(C, C, H - 8, H - 8, 4); D_ = {q: (34.5, 39.5, 8) for q in (0, 2, 4, 6)}; body(k, lambda y: V, 121, 142); skin(k, lambda y: V, (121, 132, 143), "gla", r, doors=D_); view(k, lambda y: V, 121, 143, (121,), doors=D_); [way(edges(k, V)[q], 34.5, 39.5, 121) for q in D_]; [view(k, lambda y: P, a, b, range(a, b, 22), pitch=14.8, rows=(2.8,)) for a, b in ((33, 121), (143, T))]; rail(k, P, 121, 3.4, -.5); band(k, V, 141, 142, 3, "lampY", d0=2.6, skip="u")
        for q, e in enumerate(edges(k, P)):
            if q % 2 == 0: hedge(e, 3, 26, 121, -4.2, -1.4); hedge(e, e.L - 23, e.L - 3, 121, -4.2, -1.4); [tree(k, *(lambda c: (c[0], 121, c[2]))(e.at(u, 0, -2.8)), 14, 7, int(u) + q, pot=False) for u in (9, 23, 65)]
        for q in (0, 2, 4, 6): e = edges(k, L)[q]; canopy(e, e.L / 2 - 10, e.L / 2 + 10, 12, .8, 11, "c_silver", rods=False)
        band(k, P, 31, 34, 1.4, "c_silver", d0=-1, skip=""); band(k, P, 30.7, 31, .6, "lampB", d0=.2, skip="bu"); Q = 4
        for q, e in enumerate(edges(k, P)):
            if q % 2: continue
            w = e.L / Q
            def leg(a, b, w_=1.9, d=1.7, vox=True):
                A, B = e.at(*a), e.at(*b); D = B - A; U = np.cross(e.n, D); U = U / np.linalg.norm(U); strip(k, A, B, U, e.n, w_, d, "c_silver")
                if vox: n = int(np.linalg.norm(D)); M = np.stack([D / np.linalg.norm(D), U, e.n], 1); k.fill((A + B) / 2 + e.n * .5, np.array((n / 2 + .5, .9, .5)), M, 8)
            for n, y in enumerate(range(33, T, 22)):
                for j in range(Q + 1):
                    if n % 2 == 0: [leg((j * w, y), ((j + g) * w, y + 22)) for g in (-.5, .5) if 0 <= j + g <= Q]
                    elif j < Q: [leg(((j + .5) * w, y), ((j + g) * w, y + 22)) for g in (0, 1)]
            for n, y in enumerate(range(33, T + 1, 22)):
                n % 2 or n and e.box(-.9, e.L + .9, y - .6, y + .6, .1, 1.3, "c_silver", skip="b")
                for j in range(Q + 1):
                    u = (j + n % 2 / 2) * w
                    if 1 < u < e.L - 1: k.face("c_silver", [e.at(u - 1.7, y, 1.85), e.at(u, y - 3, 1.85), e.at(u + 1.7, y, 1.85), e.at(u, y + 3, 1.85)], e.n, 1.1)
            for j in range(Q + 1):  # опоры-развилки у земли
                if j < Q:
                    for g in (0, 1): A, B = e.at((j + .5) * w, 1, -2), e.at((j + g) * w, 32, -.6); k.beam(A, B, 2, 2, "c_silver", skip="lr"); g or k.box(A + (0, 1.1, 0), (4.4, 2.2, 4.4), "c_dark", vox=False, skip="d")
        for (x, z) in P: N = np.array((x - C, 0, z - C)); ridge(k, (x, 33, z), (x, 247, z), N, 2, .8, "c_silver", -.4)
        # корона: решётка на пролёт выше крыши, вертолётная площадка
        for q, e in enumerate(edges(k, P)):
            e.box(0, e.L, 246, 248, -1, 1, "c_silver", skip="lr", vox=True); e.box(0, e.L, 248, 248.3, -.2, .2, "lampB", skip="dlr"); e.quad(0, e.L, T, T + 5, 0, "gld"); e.quad(0, e.L, T, T + 5, -.3, "ald", back=True)
            if q % 2 == 0:
                w = e.L / Q
                for j in range(Q):
                    for g in (0, 1): A, B = e.at((j + .5) * w, T, .2), e.at((j + g) * w, 246, .2); k.beam(A, B, 1.4, 1.4, "c_silver", skip="lr", vm=8)
        body(k, lambda y: P, T, T + 5)
    else:
        P = rounded(C, C, 43, 43, 22, 5); L = rounded(C, C, 36, 36, 17, 3); lobby(k, L, 1, 32, (3, 7, 11, 15), frame="c_white"); body(k, lambda y: P, 32, T); skin(k, lambda y: P, range(33, T + 1, 11), "glc", r, 16); el = edges(k, L)
        for q in (3, 7, 11, 15): canopy(el[q], el[q].L / 2 - 11, el[q].L / 2 + 11, 12, .8, 11, "c_white", rods=False)
        for j in range(16): q = TAU * (j + .5) / 16; R_ = 40 / max(abs(math.cos(q)), abs(math.sin(q))); R_ = min(R_, 45); k.log((C + R_ * math.cos(q), 1, C + R_ * math.sin(q)), (C + R_ * math.cos(q), 32, C + R_ * math.sin(q)), 1.3, "c_white", n=8, ends=None)
        # белые рёбра: вылет плавает волной по фасаду
        F = []
        for a, b in zip(P, P[1:] + P[:1]): n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 10.6)); F += [(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n) for j in range(n)]
        N = [np.array(q) - np.array(p) for p, q in zip(F, grow(F, 1))]; S = np.cumsum([0] + [math.dist(a, b) for a, b in zip(F, F[1:] + F[:1])]); S = S / S[-1] * TAU
        for n, y in enumerate([33, *range(44, T + 1, 11), 242, 246]):
            D = [1.3 + 1.5 * (1 + math.sin(3 * s_ + y * .045)) for s_ in S[:-1]] if n else [2.4] * len(F); A = [tuple(np.array(p) - v * .3) for p, v in zip(F, N)]; B = [tuple(np.array(p) + v * d) for p, v, d in zip(F, N, D)]; h = .55 if n else 1.5
            for j in range(len(F)):
                g = (j + 1) % len(F); NN = [np.array((v[0], 0, v[1])) / np.linalg.norm(v) for v in (N[j], N[g])]; k.face("c_white", [(B[j][0], y - h, B[j][1]), (B[g][0], y - h, B[g][1]), (B[g][0], y + h, B[g][1]), (B[j][0], y + h, B[j][1])], [NN[0], NN[1], NN[1], NN[0]], 1.05)
                k.face("c_white", [(A[j][0], y + h, A[j][1]), (B[j][0], y + h, B[j][1]), (B[g][0], y + h, B[g][1]), (A[g][0], y + h, A[g][1])], UP, 1.); k.face("c_white", [(A[g][0], y - h, A[g][1]), (B[g][0], y - h, B[g][1]), (B[j][0], y - h, B[j][1]), (A[j][0], y - h, A[j][1])], -UP, .9)
            if n % 6 == 0 or y == 246: band(k, B, y - h - .25, y - h, -.3, "lampY" if n < 18 else "lampB", d0=-.6, skip="bud")
        for y in (T, 242, 246): m = inside(k, grow(P, 1)); k.v[y][m & ~erode(m)] = 4
        body(k, lambda y: P, T, 242, 7); skin(k, lambda y: P, (T, T + 11), "glc", back="ald"); fl = [q for q in range(24) if q % 6 == 5]; view(k, lambda y: P, 33, T, range(33, T, 22), only=fl, pitch=20, rows=(2.8,)); view(k, lambda y: P, 33, T, (), only=[q for q in range(24) if q not in fl], pitch=99)
        for x, z in F[::3]: k.beam((x, 242, z), (x, 246, z), .8, .8, "c_white", skip="lr", vm=8)
    band(k, P, T - .9, T, .3, "c_dark", skip="bu"); office(k, rect(12, 88, 12, 88), 33, hole, 9 + i, 16 - i * 8)
    if i == 0: [rooms(k, P, y, hole, w) for y, w in ((55, (0, 3, 4)), (99, (1, 2, 5)), (143, (0, 2, 5)), (187, (1, 3, 4)))]
    for y in range(33, T + 1, 22): slab(k, P, y, "roof" if y == T else "plaza" if y == 121 and i == 0 else ("c_grey", "c_beige")[i], "c_white" if y != 33 and y != 143 or i else "c_wood", hole)
    k.box((C, 241.4, C), (23.4, .9, 23.4), "roof"); roofdoor(k, X0, Z0, T)
    if i == 0:
        q = [(C + 17 * math.cos(-TAU * j / 12), C + 17 * math.sin(-TAU * j / 12)) for j in range(12)]; slab(k, q, 244, "c_steel", "c_dark", th=1); band(k, q, 242.8, 244.1, .3, "c_yellow", skip="ub"); y = 244.08
        for x, z, a, b in ((-3.4, 0, 1.4, 11), (3.4, 0, 1.4, 11), (0, 0, 5.6, 1.4)): k.face("c_white", [(C + x - a / 2, y, C + z + b / 2), (C + x + a / 2, y, C + z + b / 2), (C + x + a / 2, y, C + z - b / 2), (C + x - a / 2, y, C + z - b / 2)], UP, 1.)
        for a, b in zip(q, q[1:] + q[:1]): f = lambda p, s_: (C + (p[0] - C) * s_, y, C + (p[1] - C) * s_); k.face("c_white", [f(a, .72), f(a, .78), f(b, .78), f(b, .72)], UP, 1.); k.box((a[0] * .97 + C * .03, 244.3, a[1] * .97 + C * .03), (.6, .5, .6), "lampY", vox=False, skip="d")
        k.box((C, 242.4, C), (18, 1.6, 18), "c_dark", skip="ud")
    if i == 0:
        for x, z in ((18, 30), (18, 62), (80, 34), (80, 66)): chiller(k, x, T, z, 6, 12, 1)
        for x in (30, 41): k.log((x, T, 80), (x, T + 7, 80), 4, "sheet", n=12, ends="c_steel")
        cradle(k, 66, T, 80, .4, 16); cradle(k, 34, T, 18, 3.4, 16)
    else:
        q = lambda P_, y, m, h, e_=None: (slab(k, P_, y + h, m, None, vox=False), band(k, P_, y, y + h, 0, e_ or m, skip="bdu"))
        q(rounded(50, 78, 30, 9, 8, 3), T, "c_wood", .5); q(rounded(50, 79, 20, 5.5, 5, 3), T + .5, "c_blue", .7, "c_white"); band(k, rounded(50, 79, 20, 5.5, 5, 3), T + .5, T + 1.5, .8, "c_white", skip="bd")
        for a, b, x, z in ((20, 50, 9, 14), (80, 50, 9, 14), (50, 22, 24, 9)): q(rounded(a, b, x, z, 7, 3), T, "lawn", 1.2, "c_white")
        for n, (x, z) in enumerate(((20, 42), (19, 58), (81, 55), (38, 21), (62, 23))): tree(k, x, T + 1, z, 10 + n % 3, 8, n + 60, pot=False)
        for n in range(4): k.box((38 + n * 8, T + 1.1, 71.6), (2.4, .5, 5), "c_white", vox=False); k.box((38 + n * 8, T + 2, 69.6), (2.4, 1.8, .4), "c_white", vox=False)
        chiller(k, 68, T, 62, 6, 8, 1); chiller(k, 32, T, 62, 6, 8, 1); cradle(k, 32, T, 33, 3.6, 12)
    if i:
        N_ = [(3, 10), (10, 3)]; k.mass = steps(C, C, 36.5, [(6, 6)], 0, 38) + steps(C, C, 44.6, N_, 31.5, 246.5)
    else:  # у нижнего зала и сада стекло в глубине, наверху решётка на просвет
        k.mass = [cube(C, C, 36.5, 0, 38), cube(C, C, 43, 31, 121.4), cube(C, C, 36.5, 121, 150), cube(C, C, 43, 143, 236), cube(C, C, 11.5, 231, 242), (C - 17, 242.8, C - 17, C + 17, 244.1, C + 17)]
        for g in (-1, 1): a, b = sorted((g * 43, g * 41)); k.mass += [(C - 43, 246, C + a, C + 43, 248.2, C + b), (C + a, 246, C - 41, C + b, 248.2, C + 41)]; k.mass += [q for w in (-43, -19, -.8, 17.4, 41) for q in ((C + w, 236, C + a, C + w + 1.8, 246, C + b), (C + a, 236, C + w, C + b, 246, C + w + 1.8))]
