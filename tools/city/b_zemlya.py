"""Земля города: улицы, перекрёстки, кварталы, река. Проезжая часть y = 1, тротуары и дворы G = 1,5.
Договорённости для расстановки: у каждой стороны квартала въезд посередине (184, ширина 14), там же на улице съезд с тротуара. Приствольные квадраты на улице: x = 23 + 46 * j, z = 9,4 и 70,6 (на проспекте 118,6)."""
from ckit import *
from ckit import _clip
UP = np.array((0, 1., 0)); G = 1.5; ISO = {"asph", "lawn", "dirt", "sandb", "sport", "sportg"}
def _u(v): return v / (np.linalg.norm(v) or 1)

def gf(k, m, P, N, t=1., st=None):
    """грань, заранее разрезанная по сетке кусков 64 целыми многоугольниками: так треугольников вдвое меньше"""
    F = [[tuple(float(v) for v in p) + (tuple(map(float, q)) if st else ()) for p, q in zip(P, st or P)]]
    if not isinstance(N, list):
        for a, n in ((0, k.W), (2, k.D)):
            for c in range(64, int(n), 64): F = [g for f in F for g in ([f] if min(p[a] for p in f) > c - 1.2 or max(p[a] for p in f) < c + 1.2 else [_clip(f, lambda p: p[a], c, sg) for sg in (1, -1)]) if len(g) > 2]
    if st and m in ISO:  # ровный рисунок: соседние полосы зеркалим и берём с отступом от края, тогда на листе нет ни швов, ни чужого цвета
        h = STRIP[SKIN[m]][2]; e = .35; o = []
        for f in F:
            lo, hi = min(p[4] for p in f), max(p[4] for p in f); a = math.floor(lo / h + 1e-4)
            for j in range(a, max(a + 1, math.ceil(hi / h - 1e-4))):
                g = f
                if lo < j * h - 1e-3: g = _clip(g, lambda p: p[4], j * h, 1)
                if hi > (j + 1) * h + 1e-3: g = _clip(g, lambda p: p[4], (j + 1) * h, -1)
                if len(g) > 2: o.append([(*p[:4], e + (h - 2 * e) * (lambda q: 1 - q if j % 2 else q)(min(1, max(0, p[4] / h - j)))) for p in g])
        F = o
    for f in F: k.face(m, [p[:3] for p in f], N, t, st=[p[3:] for p in f] if st else None)

# ---------- листы и линии на земле, точки (x, z) ----------
def pol(k, m, P, y, t=1., a=0., sc=1., o=(0., 0.), st=None):
    """выпуклый лист: a поворот рисунка, sc во сколько раз он крупнее, o сдвиг"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); gf(k, m, [(x, y, z) for x, z in P], UP, t, st=st or [((x * c + z * s) / sc + o[0], (z * c - x * s) / sc + o[1]) for x, z in P])
def box4(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def rc(k, m, x0, x1, z0, z1, y, t=1., **q): pol(k, m, box4(x0, x1, z0, z1), y, t, **q)
def arc(cx, cz, r, a0=0, a1=360, n=16, rz=None): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + (rz or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (abs(a1 - a0) < 360))]
def rrect(x0, x1, z0, z1, r, n=3): return arc(x1 - r, z1 - r, r, 0, 90, n) + arc(x0 + r, z1 - r, r, 90, 180, n) + arc(x0 + r, z0 + r, r, 180, 270, n) + arc(x1 - r, z0 + r, r, 270, 359.99, n)
def curve(P, n=5, closed=False):
    """плавная линия через точки"""
    P = [np.array(p, float) for p in P]; o = []; N = len(P); at = (lambda i: P[i % N]) if closed else (lambda i: P[max(0, min(N - 1, i))])
    for i in range(N if closed else N - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for j in range(n): t = j / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o if closed else o + [tuple(P[-1])]
def miter(P, closed):
    P = np.array(P, float); n = len(P); o = []
    for i in range(n):
        d = [_u(P[j] - P[i - 1 if q == 0 else i]) for q, j in ((0, i), (1, (i + 1) % n)) if closed or 0 < i + q < n]; N = [np.array((v[1], -v[0])) for v in d]; m = _u(sum(N)); o.append(m / max(.5, m @ N[0]))
    return P, np.array(o)
def quads(P, w, closed=False):
    """полоса шириной w вдоль линии: [(четырёхугольник, путь до него, длина)]"""
    P, M = miter(P, closed); A, B = P + M * w / 2, P - M * w / 2; u = 0; o = []
    for i in range(len(P) - (not closed)): j = (i + 1) % len(P); L = float(np.linalg.norm(P[j] - P[i])); o.append(([A[i], A[j], B[j], B[i]], u, L)); u += L
    return o
def band(k, m, P, w, y, t=1., closed=False, sc=1., v=None, u0=0.):
    """полоса вдоль линии, рисунок вдоль неё. m "W": белая разметка, стёртая. v: какая часть полосы текстуры ложится поперёк"""
    for q, u, L in quads(P, w, closed): pol(k, "zebra" if m == "W" else m, q, y, t, st=wst(u, L) if m == "W" else sst(u + u0, L, w, sc, v))
def sst(u, L, w, sc=1., v=None): a, b = v or (0, w / sc); return [(u / sc, a), ((u + L) / sc, a), ((u + L) / sc, b), (u / sc, b)]
def wst(u, L):
    s = 1. if L < 7.5 else 4. if L < 31 else 14.; h = 8 * s; a = u % h; a = max(0, h - L) / 2 if a + L > h and L < h else a; j = 3.2 * (int(u * 7) % 9 if s == 1 else (2, 7)[int(u * 7) % 2]); return [(.15 + j, a / s), (.15 + j, (a + L) / s), (1.45 + j, (a + L) / s), (1.45 + j, a / s)]
def ln(k, a, b, w, y, m="W", t=1.): band(k, m, [a, b], w, y, t)
def star(k, m, c, P, y, t=1., **q):
    """звёздчатая фигура вокруг середины c"""
    for a, b in zip(P, P[1:] + P[:1]): pol(k, m, [c, a, b], y, t, **q)
def lump(c, r, seed, n=6, e=1., a=0., j=.28, sm=2):
    """неровное пятно: точки, сглажены в sm раз"""
    q = random.Random(seed); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); o = []
    for i in range(n): f = 6.283 * (i + q.uniform(-.2, .2)) / n; d = r * q.uniform(1 - j, 1 + j * .6); x, z = math.cos(f) * d * e, math.sin(f) * d; o.append((c[0] + x * ca - z * sa, c[1] + x * sa + z * ca))
    return curve(o, sm, True) if sm > 1 else o
def hull(P):
    """выпуклая оболочка"""
    P = sorted(P); o = []
    for S in (P, P[::-1]):
        h = []
        for p in S:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 1e-6: h.pop()
            h.append(p)
        o += h[:-1]
    return o
def spot(k, m, c, r, y, seed, t=1., n=6, e=1., a=0., j=.24, rough=False, **q):
    """пятно; rough: рваный край и не ближе 9 к улице"""
    if rough:
        w = random.Random(seed + 7); n = max(n, 14); h = [w.uniform(.8, 1.12) for _ in range(n // 3 + 1)]; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); P = []
        for i in range(n): f = 6.2832 * (i + w.uniform(-.25, .25)) / n; g = i / 3; g0 = h[int(g) % len(h)]; d = r * (g0 + (h[(int(g) + 1) % len(h)] - g0) * (g % 1)) * w.uniform(.9, 1.08); x, z = math.cos(f) * d * e, math.sin(f) * d; P.append((min(359, max(9, c[0] + x * ca - z * sa)), min(359, max(9, c[1] + x * sa + z * ca))))
        star(k, m, c, P, y, t, **q)
    else: pol(k, m, hull(lump(c, r, seed, n, e, a, j)), y, t, **q)
def scatter(k, q, n, put, r, lo=30, hi=338, y=.03, step=.03, levels=2):
    """n пятен вразброс: put(номер, середина, радиус, вытянутость, высота). Пересекаются только пятна на разных уровнях, поэтому не мерцают"""
    D = []
    for j in range(n):
        for _ in range(40):
            c, e, R_ = (q.uniform(lo, hi), q.uniform(lo, hi)), q.uniform(1, 1.6), q.uniform(*r); busy = {l for x, z, d, l in D if math.hypot(c[0] - x, c[1] - z) < d + R_ * e * 1.15}
            if len(busy) < levels: l = min(set(range(levels)) - busy); D.append((*c, R_ * e * 1.15, l)); put(j, c, R_, e, G + y + step * l); break
def ring(k, m, cx, cz, r0, r1, y, n=24, t=1., t2=None, sc=1., m2=None, a0=0, a1=360):
    """кольцо; t2, m2: через один клин другим цветом"""
    A, B = arc(cx, cz, r0, a0, a1, n), arc(cx, cz, r1, a0, a1, n); full = len(A) == n; L = math.radians(a1 - a0) / n * r1
    for i in range(n): j = (i + 1) % n if full else i + 1; pol(k, m2 if m2 and i % 2 else m, [A[i], B[i], B[j], A[j]], y, t2 if t2 and i % 2 else t, st=[(i * L / sc, 0), (i * L / sc, (r1 - r0) / sc), ((i + 1) * L / sc, (r1 - r0) / sc), ((i + 1) * L / sc, 0)])

# ---------- мелочь ----------
def wall(k, m, a, b, y0, y1, n, t=1.): L = math.hypot(b[0] - a[0], b[1] - a[1]); gf(k, m, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], np.array((n[0], 0, n[1]), float), t, st=[(0, y1 - y0), (L, y1 - y0), (L, 0), (0, 0)])
def kerb1(k, a, b, na, nb, y, h, w, m="curb", t=1., both=True):
    """кусок бордюра от a до b; na, nb: вектор поперёк в концах (наружу)"""
    a, b, na, nb = (np.array(q, float) for q in (a, b, na, nb)); L = float(np.linalg.norm(b - a)); A, B, C, D = a + na * w / 2, b + nb * w / 2, b - nb * w / 2, a - na * w / 2; n = _u(na + nb); pol(k, m, [A, B, C, D], y + h, t, st=[(0, .2), (L, .2), (L, 1.2), (0, 1.2)]); wall(k, m, A, B, y - .1, y + h, n, t * .9)
    if both: wall(k, m, D, C, y - .1, y + h, -n, t * .9)
def kerb(k, P, y, h=.45, w=.7, closed=False, **q):
    P, M = miter(P, closed); [kerb1(k, P[i], P[(i + 1) % len(P)], M[i], M[(i + 1) % len(P)], y, h, w, **q) for i in range(len(P) - (not closed))]
def crack(k, x, z, a, L, y, seed, w=.2, m="asph", t=.42):
    q = random.Random(seed); P = [(x, z)]
    for _ in range(max(3, int(L / 4))): a += q.uniform(-38, 38); d = q.uniform(2.6, 5); P.append((P[-1][0] + d * math.cos(math.radians(a)), P[-1][1] + d * math.sin(math.radians(a)) * .8))
    band(k, m, P, w, y, t)
def patch(k, x0, x1, z0, z1, y, t=.8, o=(5, 3)): rc(k, "asph", x0 - .25, x1 + .25, z0 - .25, z1 + .25, y, .5); rc(k, "asph", x0, x1, z0, z1, y + .032, t, o=o)
def manhole(k, x, z, y): pol(k, "c_dark", arc(x, z, 1.7, n=10), y, .8); pol(k, "c_steel", arc(x, z, 1.35, n=10), y + .05, .72); [rc(k, "c_dark", x - .9, x + .9, z + d - .12, z + d + .12, y + .1, .8) for d in (-.6, 0, .6)]
def drain(k, x, z, y, ax=0):
    f = (lambda a, b, c, d: (x + a, x + b, z + c, z + d)) if ax == 0 else (lambda a, b, c, d: (x + c, x + d, z + a, z + b)); rc(k, "c_steel", *f(-2, 2, -.75, .75), y, .7); rc(k, "c_black", *f(-1.75, 1.75, -.52, .52), y + .05, .6); [rc(k, "c_steel", *f(-1.75 + j * .75, -1.4 + j * .75, -.52, .52), y + .1, .8) for j in range(5)]
def wet(k, c, r, y, seed, e=1., a=0., m="asph"): spot(k, m, c, r * 1.2, y, seed, .7, e=e, a=a, j=.12); spot(k, "glass", c, r, y + .04, seed, e=e, a=a, j=.12)
def scorch(k, c, r, y, seed):
    """след взрыва: копоть тремя слоями и вмятина"""
    for j, (f, t) in enumerate(((1, .86), (.8, .72), (.58, .56), (.36, .4))): spot(k, "asph", c, r * f, y + j * .032, seed + j, t, n=6, j=.2)
def bush(k, c, r, y, seed, h=.38, t=.68, n=6, m="lawn"):
    """низкий куст: пологий купол"""
    q = random.Random(seed); P = lump(c, r, seed, n, j=.18, sm=1); I = [(c[0] + (x - c[0]) * .6, c[1] + (z - c[1]) * .62) for x, z in P]; o = q.random() * 20; S = lambda p: (p[0] / 1.2 + o, p[1] / 1.2); N = lambda p, f: _u(np.array(((p[0] - c[0]) / r * f, 1, (p[1] - c[1]) / r * f)))
    for i in range(n):
        j = (i + 1) % n; gf(k, m, [(P[i][0], y, P[i][1]), (P[j][0], y, P[j][1]), (I[j][0], y + h, I[j][1]), (I[i][0], y + h, I[i][1])], [N(P[i], 1.3), N(P[j], 1.3), N(I[j], .5), N(I[i], .5)], t * q.uniform(.85, 1.1), st=[S(P[i]), S(P[j]), S(I[j]), S(I[i])])
    gf(k, m, [(x, y + h, z) for x, z in I], [N(p, .5) for p in I], t * 1.1, st=[S(p) for p in I])
def hedge(k, x0, x1, z0, z1, y, t=.6): k.box(((x0 + x1) / 2, y + .21, (z0 + z1) / 2), (x1 - x0, .42, z1 - z0), "lawn", vox=False, skip="d", t=t)
def bloom(k, m, x, z, r, y, n, q, h=.07):
    """кустик цветов: низкая горка в n граней, грани чуть разного тона"""
    a = q.uniform(0, 6.28); P = [(x + d * math.cos(f), z + d * math.sin(f)) for f, d in ((a - 6.2832 * i / n, r * q.uniform(.84, 1.12)) for i in range(n))]
    for a, b in zip(P, P[1:] + P[:1]): gf(k, m, [(x, y + h, z), (a[0], y, a[1]), (b[0], y, b[1])], UP, q.uniform(.8, 1.02))
def bed(k, x, z, r, y, seed=0, n=10, cols=("c_red", "c_yellow")):
    """круглая клумба: бордюр, стриженая зелень, кустики цветов по кругу и один другого цвета в середине"""
    q = random.Random(seed); kerb(k, arc(x, z, r, n=n)[::-1], y, .42, .8, closed=True, both=False); pol(k, "lawn", arc(x, z, r - .3, n=n), y + .27, .6, sc=.8, o=(seed * 3, 1))
    for i in range(7): f = 6.2832 * (i + q.uniform(-.12, .12)) / 7; bloom(k, cols[0], x + r * .56 * math.cos(f), z + r * .56 * math.sin(f), r * .25, y + .28 + i % 2 * .02, 4, q)
    bloom(k, cols[1], x, z, r * .27, y + .3, 6, q)
def arrow(k, x, z, dx, dz, y, kind="s"):
    """стрелка на полосе, движение в сторону (dx, dz); kind из s прямо, l налево, r направо"""
    F = lambda a, b: (x + dx * a - dz * b, z + dz * a + dx * b); ln(k, F(-6, 0), F(1.5 if kind != "s" else 2.5, 0), .55, y)
    for q in kind:
        if q == "s": pol(k, "zebra", [F(2.5, -1.2), F(7, 0), F(2.5, 1.2)], y, st=[(.2, 0), (.8, 4), (1.4, 0)])
        else: s = 1 if q == "r" else -1; e = -4 if "s" in kind else 0; band(k, "W", [F(e, 0), F(e + 1.6, .5 * s), F(e + 2.2, 2.4 * s)], .55, y + .03); pol(k, "zebra", [F(e + .8, 2.3 * s), F(e + 2.6, 5.4 * s), F(e + 3.6, 2.2 * s)], y, st=[(.2, 0), (.8, 4), (1.4, 0)])
def bays(k, x, z, n, y, ax=0, w=9., l=19., sg=1, end=True, m="W"):
    """парковка: n мест от точки (x, z) вдоль оси ax (0 вдоль x, 1 вдоль z), вглубь на l в сторону sg"""
    F = (lambda a, b: (x + a, z + b * sg)) if ax == 0 else (lambda a, b: (x + b * sg, z + a)); [ln(k, F(j * w, 0), F(j * w, l), .45, y, m) for j in range(n + 1)]; end and ln(k, F(0, l), F(n * w, l), .45, y, m)
def hump(k, x, z0, z1, y):
    """лежачий полицейский поперёк проезда вдоль x"""
    n = int((z1 - z0) / 3.5); w = (z1 - z0) / n
    for j in range(n):
        a, b = z0 + j * w, z0 + j * w + w; m = "c_yellow" if j % 2 else "c_rubber"
        for x0, x1, y0, y1, s in ((x - 1.7, x - .6, y, y + .38, -1), (x - .6, x + .6, y + .38, y + .38, 0), (x + .6, x + 1.7, y + .38, y, 1)): gf(k, m, [(x0, y0, b), (x1, y1, b), (x1, y1, a), (x0, y0, a)], _u(np.array((s * .35, 1, 0))), .85)
def track(k, P, y, gap=5.5, w=1.6, m="dirt", t=.66): [band(k, m, [tuple(q) for q in miter(P, False)[0] + miter(P, False)[1] * s * gap / 2], w, y, t, v=(0, min(w, 3))) for s in (-1, 1)]
def rnd(k): return random.Random(k.name + str(k.var))

# ---------- улицы ----------
M1 = 1.125  # разметка: выше заплат, ниже люков
SU = 368 / 352  # рисунок асфальта укладывается в плитку целое число раз
def lane4(k, m, x0, x1, z0, z1, y, u0=0., flip=False, t=1.):
    v = (.35, 11.65) if m == "lane" else (0, 12); v = v[::-1] if flip else v; a, b = x0 / SU + u0, x1 / SU + u0; gf(k, m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], UP, t, st=[(a, v[0]), (b, v[0]), (b, v[1]), (a, v[1])])
def dashes(k, z, y, x0=48, x1=320, L=7., step=16, w=.5): [ln(k, (4.5 + j * step, z), (4.5 + j * step + L, z), w, y) for j in range(23) if x0 - 1 < 4.5 + j * step < x1]
def walk(k, D, s, pockets=(), cut=(177, 191), apron="asph", pits=True):
    """тротуар с бордюром: s = 1 у z = 0, -1 у z = D. pockets: карманы для машин (x0, x1), cut: съезд посередине"""
    Z = (lambda z: z) if s > 0 else (lambda z: D - z)
    def R_(m, x0, x1, a, b, y, t=1., **q): z0, z1 = sorted((Z(a), Z(b))); rc(k, m, x0, x1, z0, z1, y, t, **q)
    e = [0] + sorted(q for p in [*pockets, cut] for q in p) + [368]
    for x0, x1 in zip(e[::2], e[1::2]):
        R_("plaza", x0, x1, 7.4, 11.4, G, 1.02, o=(0, -Z(7.4) if s > 0 else -Z(11.4))); kerb1(k, (x0, Z(11.7)), (x1, Z(11.7)), (0, s), (0, s), 1, .56, .6, both=False)
    R_("pave", 0, 368, 0, 3.6, G, .96); e2 = [0] + sorted(q for p in pockets for q in p) + [368]
    for x0, x1 in zip(e2[::2], e2[1::2]): R_("pave", x0, x1, 3.6, 7.4, G, .96)
    for x0, x1 in pockets:
        R_("asph", x0, x1, 4.2, 12, 1.0, .9); kerb(k, [(x0 - .3, Z(11.7)), (x0 - .3, Z(3.9)), (x1 + .3, Z(3.9)), (x1 + .3, Z(11.7))][::1 if s < 0 else -1], 1, .56, .6); n = round((x1 - x0) / 22); [ln(k, (x0 + (x1 - x0) * j / n, Z(4.4)), (x0 + (x1 - x0) * j / n, Z(12)), .45, M1) for j in range(n + 1)]; [ln(k, (x0 + (x1 - x0) * (j + .12) / n, Z(12.2)), (x0 + (x1 - x0) * (j + .88) / n, Z(12.2)), .4, M1) for j in range(n)]
    x0, x1 = cut; R_("pave" if apron == "pave" else "plaza", x0, x1, 7.4, 9, G, .96); P = [(x0, 1.05, Z(12)), (x1, 1.05, Z(12)), (x1, G, Z(9)), (x0, G, Z(9))]; gf(k, "curb", P, _u(np.array((0, 1, s * .15))), 1.02, st=[(0, 1.9), (14, 1.9), (14, .1), (0, .1)])
    for x, n in ((x0, 1), (x1, -1)): gf(k, "curb", [(x, 1.05, Z(12)), (x, 1.56, Z(12)), (x, 1.56, Z(9))], np.array((n, 0, 0.)), .8, st=[(0, 0), (.6, 0), (.6, 1.9)])
    if apron == "asph": R_("asph", x0 + 1, x1 - 1, 0, 9, G + .05, .92)
    else: R_("c_yellow", x0, x1, 7.2, 8.8, G + .06, .85)
    if pits:
        for j in range(8):
            x = 23 + 46 * j
            if not any(a - 4 < x < b + 4 for a, b in pockets): tz = Z(9.4); kerb(k, box4(x - 1.8, x + 1.8, tz - 1.6, tz + 1.6), G, .16, .4, closed=True); rc(k, "dirt", x - 1.7, x + 1.7, tz - 1.5, tz + 1.5, G + .07, .7)
def wear(k, z0, z1, seed, n=3, c=5, holes=3, gutter=(), no=()):
    """заплаты, трещины, люки, решётки"""
    q = random.Random(seed); s = [30 + 308 * (i + q.uniform(.1, .9)) / n for i in range(n)]
    for x in s: w, l = q.uniform(5, 11), q.uniform(8, 26); z = q.uniform(z0 + 2, z1 - 2 - w); any(x - l / 2 < b + 1 and x + l / 2 > a - 1 and z < d + 1 and z + w > c - 1 for a, b, c, d in no) or patch(k, x - l / 2, x + l / 2, z, z + w, 1.032, q.choice((.72, .8, 1.1)), (q.uniform(0, 30), 0))
    for i in range(c): crack(k, q.uniform(20, 330), q.uniform(z0 + 3, z1 - 5), q.choice((0, 20, 85, 180)), q.uniform(16, 36), 1.16, seed * 31 + i)
    for i in range(holes): manhole(k, 40 + 290 * (i + q.uniform(.2, .8)) / holes, z0 + 7 + 14 * q.randrange(max(1, int((z1 - z0) / 14))) + q.uniform(-1.5, 1.5), 1.19)
    [drain(k, x, z, 1.1) for x in (12, 100, 268, 356) for z in gutter]
def zebra(k, x0, x1, z0, z1, y=1.1): v = lambda x: (x - x0) / (x1 - x0) * 8; gf(k, "zebra", [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], UP, 1.05, st=[(0, 0), (0, 8), (z1 - z0, 8), (z1 - z0, 0)])

@tile(368, 80, 3)
def ulica(k, i):
    P = [(), ((36, 146), (222, 332)), ()][i]; ap = ("pave", "asph", "asph")[i]
    for a, b, m, f, u in ((12, 26, "laneb", True, 0), (26, 40, "lane", False, 11), (40, 54, "lane", True, 21), (54, 68, "laneb", False, 7)): lane4(k, m, 0, 368, a, b, 1, u, f, (1, 1, .94)[i])
    walk(k, 80, 1, P, apron=ap); walk(k, 80, -1, P if i == 1 else (), apron=ap)
    for z in (39.35, 40.65): ln(k, (0, z), (177 if i != 2 else 368, z), .5, M1); i != 2 and ln(k, (191, z), (368, z), .5, M1)
    for z in (26, 54): dashes(k, z, M1); [ln(k, (x, z), (x + 40, z), .5, M1) for x in (0, 328)]
    for x, d, zz in ((338, 1, (47, 61)), (30, -1, (33, 19))): [arrow(k, x, z, d, 0, M1, q) for z, q in zip(zz, ("sl", "sr"))]
    if i == 0:
        zebra(k, 179.5, 188.5, 12, 68); [hump(k, x, z0, z0 + 27, 1.02) for x, z0 in ((172, 40.8), (196, 12.2))]
        for z0, z1, s in ((12.6, 14, 1), (66, 67.4, -1)): band(k, "c_yellow", [(236 + 4 * j, z0 if j % 2 else z1) for j in range(13)], .4, M1, .85)
    wear(k, 14, 66, 11 + i, (3, 3, 7)[i], (5, 5, 12)[i], 3, (13.2, 66.8) if i != 1 else (), ((208, 212.5, 0, 80), (60, 168, 16, 20)) if i == 2 else ((172, 196, 0, 80),))
    if i == 2: patch(k, 208, 212.5, 12.6, 67.4, 1.032, .78); patch(k, 60, 168, 16.5, 20, 1.032, .74); track(k, curve([(96, 62), (130, 60), (158, 50), (176, 46)], 4), 1.19, 6.5, 1.1, "asph", .62); scorch(k, (300, 30), 8, 1.16, 5)

@tile(368, 128, 2)
def prosp(k, i):
    for a, m, f, u in ((12, "laneb", True, 0), (26, "lane", False, 11), (40, "lane", True, 21), (74, "lane", False, 5), (88, "lane", True, 16), (102, "laneb", False, 7)): lane4(k, m, 0, 368, a, a + 14, 1, u, f)
    lane4(k, "asph", 0, 368, 54, 74, 1, t=1.02); [walk(k, 128, s, apron=("pave", "asph")[i]) for s in (1, -1)]; gap = ((177, 191), (168, 200))[i]
    for z in (26, 40, 88, 102): dashes(k, z, M1); [ln(k, (x, z), (x + 40, z), .5, M1) for x in (0, 328)]
    for z in (53.4, 74.6): ln(k, (8, z), (gap[0], z), .5, M1); ln(k, (gap[1], z), (360, z), .5, M1)
    for z, q in ((19, "sr"), (33, "s"), (47, "l")): arrow(k, 34, z, -1, 0, M1, q); arrow(k, 334, 128 - z, 1, 0, M1, q)
    for x0, x1 in ((6, gap[0] - 1), (gap[1] + 1, 362)):  # разделительный газон
        P = rrect(x0, x1, 54.4, 73.6, 9.2, 4); pol(k, "lawn", P, 1.36, 1.03, sc=1.25, o=(x0, 3)); kerb(k, P, 1, .56, .7, closed=True); L = x1 - x0; n = 3
        for j in range(n):
            x = x0 + L * (j + .5) / n
            if i == 0: bed(k, x, 64, 5.4, 1.36, j, 10, (("c_red", "c_yellow"), ("c_yellow", "c_white"), ("c_orange", "c_red"))[j]); [hedge(k, x + a, x + b, 63, 65, 1.36) for a, b in ((-24, -8), (8, 24))]
            else: rc(k, "plaza", x - 20, x + 20, 60, 68, 1.42, .98, o=(j * 5, 4)); [bush(k, (x + a, 64 + b), 2.8, 1.36, j * 9 + e, t=.6) for e, (a, b) in enumerate(((-23.4, -3.4), (-24, 3.8), (23.4, 3.2), (24, -3.6)))]
    if i == 0:
        zebra(k, 179.5, 188.5, 12, 53); zebra(k, 179.5, 188.5, 75, 116); rc(k, "pave", 178, 190, 54, 74, 1.06); [rc(k, "c_yellow", 178, 190, a, a + 1.5, M1, .85) for a in (54.2, 72.3)]; [ln(k, (x, z), (x, z + 40.5), 1, M1) for x, z in ((174.5, 75.2), (193.5, 12.4))]
    else:
        for z0, z1 in ((12.9, 25.6), (102.4, 115.1)):  # полоса для автобусов
            for x0, x1 in ((44, 176), (192, 324)): rc(k, "sport", x0, x1, z0, z1, 1.03, .82, sc=3.2, o=(0, 0)); [ln(k, (x0 + d, (z0 + z1) / 2 - 2), (x0 + d, (z0 + z1) / 2 + 2), 1.2, M1) for d in (20, 110)]
        band(k, "W", arc(184, 64, 15, 180, 0, 8), .4, M1)
    [wear(k, a, b, c + i, d, 4, 2, (e,), ((172, 196, 0, 128),)) for a, b, c, d, e in ((14, 54, 41, 3, 13.2), (74, 114, 51, 2, 114.8))]

# ---------- перекрёстки ----------
def cross(k, W, D, A, B, i=0):
    """A: полосы дороги вдоль z (по x), B: дороги вдоль x (по z). Каждая дорога: (от, до, где середина разметки, разделитель)"""
    bx = {0: lambda x, z: (x, z), 1: lambda x, z: (W - x, z), 2: lambda x, z: (x, D - z), 3: lambda x, z: (W - x, D - z)}; r = 7.6; y = 1.
    rows(k, "asph", 0, W, 0, D, y, .99, 2, 0, i)
    for q, f in bx.items():  # углы тротуаров
        E = arc(12 - r, 12 - r, r, 0, 90, 5); pol(k, "pave", [f(x, z) for x, z in [(0, 0), (12, 0), *arc(12 - r, 12 - r, r - .6, 0, 90, 5), (0, 12)]], G, .97); C = [(11.7, 0), *arc(12 - r, 12 - r, r - .3, 0, 90, 5), (0, 11.7)]; kerb(k, [f(*p) for p in (C if q in (0, 3) else C[::-1])], y, .56, .6)
        rc(k, "plaza", *sorted((f(0, 0)[0], f(3.6, 0)[0])), *sorted((f(0, 0)[1], f(0, 3.6)[1])), G + .03, .96)
        for a in (0, 1):
            P = [(4.4, 8.9), (8.6, 8.9), (8.6, 7.6), (4.4, 7.6)]; pol(k, "c_yellow", [f(*(p if a == 0 else p[::-1])) for p in P], G + .06, .85)
        band(k, "asph", arc(*f(12 - r, 12 - r), 12.5, (0, 90, 270, 180)[q], (90, 180, 360, 270)[q], 6), 2.4, 1.04, .84, v=(1, 3.4)); drain(k, *f(13.4, 21), 1.13, 1); drain(k, *f(21, 13.4), 1.13, 0)
    for (a, b, mid, md), W_, F in ((B, W, lambda u, v: (u, v)), (A, D, lambda u, v: (v, u))):
        e = [(a, b)] if not md else [(a, mid - md / 2 - 1), (mid + md / 2 + 1, b)]
        for u0 in (3, W_ - 11):  # зебры
            for c, d in e:
                n = max(1, round((d - c - 1.6) / 3.2)); L = n * 3.2 + 1.6; s = L / (d - c); P = [F(u0, c), F(u0 + 8, c), F(u0 + 8, d), F(u0, d)]; pol(k, "zebra", P, 1.07, 1.05, st=[(0, 0), (0, 8), (L, 8), (L, 0)])
            if md: x = [F(u0 - .4, mid - md / 2 - 1), F(u0 + 8.4, mid - md / 2 - 1), F(u0 + 8.4, mid + md / 2 + 1), F(u0 - .4, mid + md / 2 + 1)]; pol(k, "pave", x, 1.07); [pol(k, "c_yellow", [F(u0, mid + s * 9.4), F(u0 + 8, mid + s * 9.4), F(u0 + 8, mid + s * 10.8), F(u0, mid + s * 10.8)], M1, .85) for s in (1, -1)]
        # стоп-линии: правостороннее движение
        xw = F(1, 0)[0] == 1; near, far = ((mid + md / 2 + .8, b - 1), (a + 1, mid - md / 2 - .8)); near, far = (near, far) if xw else (far, near)
        ln(k, F(1.1, near[0]), F(1.1, near[1]), 1, M1); ln(k, F(W_ - 1.1, far[0]), F(W_ - 1.1, far[1]), 1, M1)
        if not md: [ln(k, F(x, mid + s), F(x + 2.6, mid + s), .5, M1) for x in (0, W_ - 2.6) for s in (-.65, .65)]
    cx, cz = (A[0] + A[1]) / 2, (B[0] + B[1]) / 2; q = random.Random(W * 3 + D + i)
    return cx, cz, q
def guide(k, P, y=M1):
    """пунктир поворота"""
    [band(k, "W", P[j:j + 2], .4, y) for j in range(0, len(P) - 1, 2)]

@tile(80, 80, 2)
def perek(k, i):
    cx, cz, q = cross(k, 80, 80, (12, 68, 40, 0), (12, 68, 40, 0), i)
    if i == 0: [guide(k, arc(x, z, 21, a, a + 90, 9)) for x, z, a in ((12, 12, 0), (68, 68, 180))]; patch(k, 44, 58, 28, 36, 1.032, .78); manhole(k, 47, 47, 1.13); manhole(k, 24, 33, 1.13); [crack(k, x, z, a, 26, 1.1, x) for x, z, a in ((20, 52, 20), (52, 22, 70), (30, 20, 100))]
    else:  # вафельная разметка: на перекрёстке не стоять
        kv = 18.; P = [(40 - kv, 40 - kv), (40 + kv, 40 - kv), (40 + kv, 40 + kv), (40 - kv, 40 + kv)]; band(k, "c_yellow", P, .5, M1, .84, closed=True)
        for j in range(1, 6):
            d = 2 * kv * j / 6
            for s in (1, -1): X = lambda x: 40 + s * x; [ln(k, (X(a[0]), 40 + a[1]), (X(b[0]), 40 + b[1]), .35, 1.1, "c_yellow", .84) for a, b in (((-kv, -kv + d), (-kv + d, -kv)), ((kv, kv - d), (kv - d, kv)))[: 2 if j < 6 else 1]]
        manhole(k, 33, 45, 1.16); patch(k, 24, 30, 48, 62, 1.032, .8); [crack(k, x, z, a, 24, 1.15, x) for x, z, a in ((16, 30, 10), (50, 60, -30))]; track(k, arc(12, 68, 34, -80, -14, 9), 1.16, 6, 1.1, "asph", .66)

@tile(128, 80, 1)
def perekb(k, i):
    cross(k, 128, 80, (12, 116, 64, 20), (12, 68, 40, 0)); [guide(k, arc(x, z, r, a, a + 90, 13)) for x, z, r, a in ((12, 12, 33, 0), (116, 68, 33, 180))]
    patch(k, 84, 104, 30, 38, 1.032, .76); patch(k, 30, 36, 40, 60, 1.032, 1.1); [manhole(k, x, z, 1.16) for x, z in ((47, 33), (81, 47), (64, 24))]; [crack(k, x, z, a, 30, 1.15, x) for x, z, a in ((22, 24, 30), (70, 56, -20), (92, 20, 80), (50, 60, 200))]; track(k, curve([(28, 60), (30, 44), (44, 36), (70, 33)], 4), 1.16, 6, 1.1, "asph", .66)

@tile(128, 128, 1)
def perekbb(k, i):
    cross(k, 128, 128, (12, 116, 64, 20), (12, 116, 64, 20)); band(k, "W", arc(64, 64, 9, n=20), .5, M1, closed=True); [ring(k, "zebra", 64, 64, 5, 7.6, 1.09, 8)]
    [guide(k, arc(x, z, 38, a, a + 90, 15)) for x, z, a in ((12, 12, 0), (116, 116, 180), (116, 12, 90), (12, 116, 270))]; patch(k, 78, 104, 40, 50, 1.032, .78); patch(k, 24, 34, 80, 104, 1.032, 1.1); patch(k, 60, 64, 74, 112, 1.032, .74)
    [manhole(k, x, z, 1.16) for x, z in ((47, 81), (90, 33), (33, 47), (81, 92))]; [crack(k, x, z, a, 32, 1.15, x) for x, z, a in ((22, 34, 30), (74, 90, -20), (92, 60, 80), (40, 100, 200), (50, 22, 60))]; scorch(k, (92, 92), 7, 1.16, 9)

# ---------- дворы и парки: сеть дорожек с общим бордюром ----------
def ccw(P): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0
def seg_in(a, b, P, ex):
    """какая часть отрезка a..b (0..1) лежит в выпуклом P, раздутом на ex"""
    t0, t1, d = 0., 1., b - a
    for p, q in zip(P, np.roll(P, -1, 0)):
        n = _u(np.array((q[1] - p[1], p[0] - q[0]))); c = n @ (a - p) - ex; e = n @ d
        if abs(e) < 1e-9:
            if c > 0: return None
        elif e > 0: t1 = min(t1, -c / e)
        else: t0 = max(t0, -c / e)
        if t1 - t0 < 1e-4: return None
    return t0, t1
class Net:
    """выпуклые куски дорог и площадок; бордюр сам обходит их общую границу. g: 0 пешком, 1 проезд (его бордюр остаётся и вдоль тротуара)"""
    def __init__(s, k, a=8, b=360): s.k = k; s.S = []; s.box = np.array(box4(a, b, a, b), float)
    def add(s, P, m=None, y=.07, t=1., g=0, st=None, kerb=True, **q):
        P = [tuple(p) for p in P]
        if not ccw(P): P = P[::-1]; st = st and st[::-1]
        m and pol(s.k, m, P, G + y, t, st=st, **q); s.S.append((np.array(P, float), g, kerb, miter(P, True)[1]))
    def path(s, L, m="pave", w=6., y=.07, t=1., g=0, closed=False, sc=1., v=None, kerb=True): [s.add(q, m, y, t, g, st=sst(u, l, w, sc, v), kerb=kerb) for q, u, l in quads(L, w, closed)]
    def road(s, L, w=14., closed=False, t=1., y=.13, kerb=True): s.path(L, "lane", w, y, t, 1, closed, 1., (.35, 11.65), kerb)
    def gate(s, sides="fb", to=68, w=14, **q):
        """въезды посередине сторон: f у z = 368, b у z = 0, l, r"""
        for c in sides: s.road([{"f": (184, 368), "b": (184, 0), "l": (0, 184), "r": (368, 184)}[c], {"f": (184, 368 - to), "b": (184, to), "l": (to, 184), "r": (368 - to, 184)}[c]], w, **q)
    def kerbs(s, h=.4, w=.7, m="curb", t=1., flush=.16):
        B = [(P.min(0) - .3, P.max(0) + .3) for P, *_ in s.S]
        for i, (P, g, kb, M) in enumerate(s.S):
            for e in range(len(P)) if kb else ():
                a, b = P[e], P[(e + 1) % len(P)]; L = float(np.linalg.norm(b - a)); n = _u(np.array((b[1] - a[1], a[0] - b[0]))); lo, hi = np.minimum(a, b), np.maximum(a, b); q = seg_in(a, b, s.box, -.1); C = [(0, q[0]), (q[1], 1)] if q else [(0, 1)]
                for j, (Q, gj, _, _) in enumerate(s.S):
                    if j != i and gj >= g and (B[j][0] < hi).all() and (B[j][1] > lo).all(): q = seg_in(a + n * .08, b + n * .08, Q, .12 if j < i else 0.); q and C.append(q)
                C = sorted((0 if u * L < .4 else u, 1 if (1 - v) * L < .4 else v) for u, v in C if (v - u) * L > .3) + [(1, 1)]; at = 0
                for u, v in C:
                    if (u - at) * L > .5: kerb1(s.k, a + (b - a) * at, a + (b - a) * u, M[e] if at == 0 else n, M[(e + 1) % len(P)] if u == 1 else n, G, h, w, m, t) if g else pol(s.k, m, [a + (b - a) * at + (M[e] if at == 0 else n) * w * .45, a + (b - a) * u + (M[(e + 1) % len(P)] if u == 1 else n) * w * .45, a + (b - a) * u - (M[(e + 1) % len(P)] if u == 1 else n) * w * .45, a + (b - a) * at - (M[e] if at == 0 else n) * w * .45], G + flush, t, st=[(at * L, .2), (u * L, .2), (u * L, 1.2), (at * L, 1.2)])
                    at = max(at, v)
    def free(s, x, z, r): p = np.array((x, z)); return all(max(_u(np.array((b[1] - a[1], a[0] - b[0]))) @ (p - a) for a, b in zip(P, np.roll(P, -1, 0))) > r for P, *_ in s.S)
    def turf(s, seed, bushes=9, dirt=8, a=14, b=354, no=(), big=6):
        """кусты кучками и протоптанные места там, где нет дорожек"""
        q = random.Random(seed); k = s.k
        def place(r):
            for _ in range(60):
                x, z = q.uniform(a + r, b - r), q.uniform(a + r, b - r)
                if s.free(x, z, r) and not any(math.hypot(x - u, z - v) < r + d for u, v, d in no): return x, z
        scatter(k, q, big, lambda j, c, R_, e, y: spot(k, "lawn", c, R_, y, seed + 50 + j, (.95, 1.05)[j % 2], e=e, a=q.uniform(0, 180), sc=2), (18, 34), 50, 318, .02, .02)
        for j in range(dirt):
            r = q.uniform(4, 9); p = place(r + 1)
            if p: e, f = q.uniform(1, 1.6), q.uniform(0, 180); spot(k, "lawn", p, r / e * 1.25, G + .06, seed + j, .86, e=e, a=f, sc=1.4); spot(k, "dirt", p, r / e, G + .1, seed + j, q.uniform(.85, 1.05), e=e, a=f)
        for j in range(bushes):
            p = place(5.5)
            if p: [bush(k, (p[0] + dx, p[1] + dz), q.uniform(2.4, 4), G, seed * 7 + j * 3 + e, t=q.uniform(.62, .78)) for e, (dx, dz) in enumerate(((-3, -1.6), (2.6, -.9), (.2, 3.2))[:q.randint(1, 3)])]
def rows(k, m, x0, x1, z0, z1, y, t=1., sc=2., a=0, seed=0):
    """большой лист: ряды рисунка сдвинуты каждый на своё расстояние (плиты на целую плиту), повтор не бросается в глаза. a: 0 ряды вдоль x, 90 вдоль z"""
    q = random.Random(f"{k.name}{k.var}{m}{seed}"); h = STRIP[SKIN[m]][2] * sc; st = {"slabs": 8, "plaza": 4, "pave": 1}.get(m, 2.5); (u0, u1), (v0, v1) = ((x0, x1), (z0, z1)) if a == 0 else ((z0, z1), (x0, x1)); at = 0
    for j in range(math.floor(v0 / h), math.ceil(v1 / h)):
        c, d = max(v0, j * h), min(v1, j * h + h)
        if d - c < .01: continue
        n = round(32 / st); at = (at + q.randint(max(1, n // 4), n - max(1, n // 4))) % n; o = at * st; f = lambda u: u / sc + o; g = lambda v: (v - j * h) / sc
        pol(k, m, box4(u0, u1, c, d) if a == 0 else box4(c, d, u0, u1), y, t, st=[(f(u0), g(c)), (f(u1), g(c)), (f(u1), g(d)), (f(u0), g(d))] if a == 0 else [(f(u0), g(c)), (f(u0), g(d)), (f(u1), g(d)), (f(u1), g(c))])
def base(k, m="lawn", t=1., sc=2., a=0, rim="pave", w=8):
    """весь квартал одним листом и кайма вдоль улиц: она одинакова у всех кварталов"""
    rows(k, m, w, 368 - w, w, 368 - w, G, t, sc, a); [rc(k, rim, 0, 368, z, z + w, G, .97, o=(0, -z)) for z in (0, 368 - w)]; [pol(k, rim, box4(x, x + w, w, 368 - w), G, .97, st=[(w, 0), (w, w), (368 - w, w), (368 - w, 0)]) for x in (0, 368 - w)]
def frame(k, x0, x1, z0, z1, y, w=.5, m="W", t=1.): band(k, m, box4(x0, x1, z0, z1), w, y, t, closed=True)
def court(k, x0, x1, z0, z1, y, kind="b", m="sportg", m2="sport", t=1.):
    """площадка с резиновым покрытием. b баскетбол, v волейбол, f мини-футбол; длинная сторона вдоль x"""
    e = 5 if kind != "f" else 3; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; rc(k, m2, x0, x1, z0, z1, y, t, sc=4); rc(k, m, x0 + e, x1 - e, z0 + e, z1 - e, y + .04, t, sc=4); Y = y + .08; a, b, c, d = x0 + e, x1 - e, z0 + e, z1 - e; frame(k, a, b, c, d, Y); ln(k, (cx, c), (cx, d), .5, Y); H = d - c
    if kind == "v": [ln(k, (cx + s * H / 3, c), (cx + s * H / 3, d), .5, Y) for s in (1, -1)]; return
    band(k, "W", arc(cx, cz, H * .13, n=14), .5, Y, closed=True)
    for s, u in ((1, a), (-1, b)):
        if kind == "b": rc(k, m2, *sorted((u, u + s * H * .38)), cz - H * .16, cz + H * .16, Y - .02, t * 1.05, sc=4); band(k, "W", [(u, cz - H * .16), (u + s * H * .38, cz - H * .16), (u + s * H * .38, cz + H * .16), (u, cz + H * .16)], .5, Y); band(k, "W", [(u, cz - H * .43)] + [(u + s * (H * .07 + math.cos(f) * H * .4), cz + math.sin(f) * H * .43) for f in np.linspace(-1.57, 1.57, 9)] + [(u, cz + H * .43)], .5, Y)
        else: band(k, "W", [(u + s * math.cos(f) * H * .3, cz + math.sin(f) * H * .36) for f in np.linspace(-1.57, 1.57, 8)], .5, Y)
def rubber(k, D, y):
    """детская площадка: круги [(x, z, r, материал, яркость)] один поверх другого"""
    for j, (x, z, r, m, t) in enumerate(D): pol(k, m, arc(x, z, r, n=max(10, int(r * .7) + 6)), y + j * .032, t, **({"sc": 4} if m in SKIN else {}))
def sandbox(k, x0, x1, z0, z1, y=G):
    rc(k, "sandb", x0, x1, z0, z1, y + .2, 1.05); [k.box(((a + b) / 2, y + .28, (c + d) / 2), (b - a, .56, d - c), "c_wood", vox=False, skip="d", t=.9) for a, b, c, d in ((x0 - .5, x1 + .5, z0 - .5, z0 + .3), (x0 - .5, x1 + .5, z1 - .3, z1 + .5), (x0 - .5, x0 + .3, z0 + .3, z1 - .3), (x1 - .3, x1 + .5, z0 + .3, z1 - .3))]
def isle(k, P, y=G, m="lawn", h=.4, t=1.04, a=0., both=False):
    """островок с бордюром"""
    P = P if ccw(P) else P[::-1]; pol(k, m, P, y + .12, t, sc=2, a=a, o=(P[0][0], 2)); kerb(k, P, y, h, .7, closed=True, both=both)
def pond(k, P, y=G, seed=0, lily=7, m="slabs", h=.45):
    """пруд: тёмное дно, вода, каменный берег"""
    c = tuple(np.mean(P, 0)); f = (lambda *a: pol(k, a[0], P, *a[1:])) if len(hull(P)) == len(P) else (lambda *a: star(k, a[0], c, P, *a[1:])); f("c_navy", y + .05, .75); f("glass", y + .16); kerb(k, P if ccw(P) else P[::-1], y, h, 1.6, m=m, closed=True, t=.95); q = random.Random(seed)
    for j in range(lily):
        p = P[q.randrange(len(P))]; f = q.uniform(.55, .85); x, z = c[0] + (p[0] - c[0]) * f, c[1] + (p[1] - c[1]) * f; [pol(k, "c_leafy", arc(x + a, z + b, r, 40, 380, 6), y + .2, t) for a, b, r, t in ((0, 0, 1.3, 1.1), (2.2, .9, 1, .9), (.4, 2.3, .8, 1.2))]

@tile(368, 368, 4)
def dvor(k, i):
    n = Net(k); Y = G + .18
    if i == 0:  # советский двор: проезд кольцом, газоны, площадки
        base(k); n.path(rrect(63.5, 304.5, 63.5, 304.5, 25.5), "pave", 9, .07, closed=True); n.road(rrect(75, 293, 75, 293, 14), closed=True); n.gate("fb")
        for a in ((96, 168, 82, 101), (200, 272, 82, 101), (82, 101, 116, 188), (267, 286, 190, 262)): n.add(box4(*a), "asph", .1, .92, g=1)
        bays(k, 96, 82, 8, Y); bays(k, 200, 82, 8, Y); bays(k, 82, 116, 8, Y, 1); bays(k, 286, 190, 8, Y, 1, sg=-1)
        n.add(arc(184, 184, 19, n=18), "plaza", .1); [n.path(p, "pave", w) for p, w in (([(184, 101), (184, 170)], 7), ([(184, 198), (184, 286)], 7), ([(198, 184), (286, 184)], 6), ([(170, 184), (101, 184)], 6), ([(172, 172), (87, 87)], 5), ([(196, 196), (281, 281)], 5), ([(196, 172), (281, 87)], 5), ([(172, 196), (87, 281)], 5))]; [n.path([(x, 8), (x, 60)], "pave", 6) for x in (96, 140, 228, 272)]; [n.path([(x, 308), (x, 360)], "pave", 6) for x in (96, 140, 228, 272)]
        n.add(box4(106, 170, 216, 260), None); court(k, 106, 170, 216, 260, G + .1, "b"); n.add(arc(234, 146, 23, n=20), None); rubber(k, ((234, 146, 23, "sport", 1.), (226, 140, 9, "sportg", 1.25), (242, 154, 7, "c_yellow", .8), (244, 138, 5, "c_blue", 1.), (230, 158, 4, "c_orange", .9)), G + .1); n.add(rrect(216, 256, 216, 246, 5, 2), "pave", .1, .92)
        sandbox(k, 224, 238, 224, 238); bed(k, 184, 184, 8, G + .1, 3); n.kerbs(); n.turf(5, 8, 6, big=5); [manhole(k, x, z, G + .18) for x, z in ((184, 90), (75, 200), (293, 150))]; [crack(k, x, z, a, 24, G + .2, x) for x, z, a in ((90, 75, 10), (210, 290, -10), (292, 230, 80))]; hump(k, 130, 286.6, 299.4, G + .14)
    elif i == 1:  # новый двор без машин: плитка, плавные газоны, цветная резина
        base(k, "plaza", 1., 1.6); n.gate("f", 62); n.road([(62, 306), (306, 306)]); n.road([(69, 299), (69, 190)]); n.add(box4(82, 172, 280, 299), "asph", .1, .92, g=1); n.add(box4(196, 286, 280, 299), "asph", .1, .92, g=1); bays(k, 82, 299, 10, Y, sg=-1); bays(k, 196, 299, 10, Y, sg=-1); n.kerbs()
        for j, (c, r, e, a) in enumerate((((120, 116), 32, 1.5, 20), ((252, 104), 30, 1.5, -25), ((104, 216), 21, 1.25, 80), ((280, 196), 25, 1.35, 70), ((184, 60), 13, 2.6, 0))): P = curve([(c[0] + r * e * math.cos(f) * math.cos(math.radians(a)) - r * math.sin(f) * math.sin(math.radians(a)), c[1] + r * e * math.cos(f) * math.sin(math.radians(a)) + r * math.sin(f) * math.cos(math.radians(a))) for f in np.arange(6) * 1.0472], 3, True); isle(k, P, a=a); q = random.Random(j); [bush(k, (c[0] + q.uniform(-.7, .7) * r, c[1] + q.uniform(-.6, .6) * r), q.uniform(2.4, 4), G + .1, j * 9 + e_, t=q.uniform(.62, .78)) for e_ in range(4)]
        rubber(k, ((178, 176, 34, "sport", 1.), (158, 196, 22, "sportg", 1.15), (206, 166, 20, "sandb", .95), (186, 188, 11, "c_blue", .9), (164, 160, 9, "c_orange", .85), (206, 166, 8, "sportg", 1.3), (156, 200, 6, "c_yellow", .85)), G + .06); [band(k, "slabs", curve(P, 5), 5, G + .05, .7, v=(.3, 5.3)) for P in ([(66, 160), (110, 158), (146, 150), (190, 96), (190, 44)], [(300, 150), (250, 150), (214, 190), (214, 232), (184, 262), (184, 280)])]
        court(k, 214, 278, 238, 272, G + .1, "v"); [rc(k, "c_wood", 100, 160, z, z + 2.7, G + .1, .9 + .1 * (j % 3)) for j, z in enumerate(np.arange(246, 262, 3))]; [ln(k, (a, b), (c, d), 1.4, G + .05, "slabs", .55) for a, b, c, d in ((8, 40, 360, 40), (40, 8, 40, 360), (328, 8, 328, 360), (8, 330, 360, 330))]
        for x, z in ((96, 172), (120, 170), (144, 246 - 80), (232, 60), (256, 62), (110, 62), (136, 60), (250, 160), (300, 262), (300, 150)): pit(k, x, z)
    elif i == 2:  # двор с большой стоянкой
        base(k, "lawn", .97, a=90); n.add(box4(64, 304, 64, 190), "asph", .1, .95, 1, sc=2); n.gate("fblr", 64); n.road([(184, 304), (184, 190)]); n.path([(64, 308), (304, 308)], "pave", 9); [n.path([(x, 190), (x, 304)], "pave", 6) for x in (70, 298)]
        for z in (103, 151): [(bays(k, x0, z - 19, 10, Y, l=38, end=False), ln(k, (x0, z), (x0 + 90, z), .45, Y)) for x0 in (82, 196)]
        for x, w in ((76, 5), (184, 9), (292, 5)): [isle(k, rrect(x - w, x + w, z - 18, z + 18, 4, 2), G + .1) for z in (103, 151)]; [bush(k, (x + d / 6, z + d), 3, G + .22, x + d) for z in (103, 151) for d in ((-9, 8) if w > 5 else (0,))]
        for z, d in ((127, 1), (75, -1), (177, -1)): [arrow(k, x, z, d, 0, Y) for x in (110, 250)]
        n.add(box4(84, 164, 214, 262), None); court(k, 84, 164, 214, 262, G + .1, "f"); n.add(rrect(206, 286, 212, 268, 14), "sport", .1, 1., sc=4); rubber(k, ((224, 230, 10, "sportg", 1.2), (262, 250, 13, "sandb", .95), (246, 226, 6, "c_yellow", .8), (232, 254, 5, "c_blue", 1.)), G + .14); n.path([(191, 240), (206, 240)], "pave", 6); n.path([(177, 238), (164, 238)], "pave", 6); n.path([(120, 262), (120, 304)], "pave", 6); n.path([(246, 268), (246, 304)], "pave", 6)
        n.kerbs(); n.turf(9, 8, 6); patch(k, 100, 128, 121, 132, G + .11, .75); [manhole(k, x, z, G + .18) for x, z in ((160, 127), (230, 75))]; [wet(k, c, r, G + .13, r, 1.5) for c, r in (((214, 128), 5), ((96, 176), 4))]; [spot(k, "asph", (x, z), 2.2, G + .15, x, .5) for x, z in ((104, 93), (131, 112), (214, 92), (250, 160), (150, 142))]; [crack(k, x, z, a, 34, G + .2, x) for x, z, a in ((200, 122, 30), (90, 130, -20), (268, 176, 10))]
    else:  # старый двор: разбитый асфальт, тропинки, гаражи
        base(k, "lawn", .92); n.gate("fb", 184, 13, t=.93, y=.12); n.road([(64, 184), (178, 184)], 12, t=.9, y=.09); n.road([(190, 184), (304, 184)], 12, t=.9, y=.09); n.path(box4(62, 306, 62, 306), "asph", 7, t=.95, closed=True)
        n.add(box4(204, 292, 196, 262), "slabs", .07, .92, 1); n.add(box4(90, 164, 90, 150), "asph", .07, .86); n.add(box4(230, 286, 84, 136), "asph", .07, .92); court(k, 230, 286, 88, 132, G + .1, "v", "asph", "asph"); n.kerbs(.3, t=.9)
        for P in ([(66, 72), (110, 160), (120, 178)], [(177, 100), (200, 120), (232, 128), (300, 176)], [(70, 300), (120, 250), (176, 214)], [(192, 270), (240, 290), (300, 300)], [(120, 192), (126, 250), (150, 300)]): band(k, "dirt", curve(P, 4), 3.4, G + .035, .95, v=(1, 4.4))
        sandbox(k, 104, 120, 214, 230); rc(k, "dirt", 98, 128, 208, 238, G + .06, .95); n.S.append((np.array(box4(98, 128, 208, 238), float), 0, False, None)); [ln(k, (x, 199), (x, 260), .25, G + .11, "asph", .5) for x in range(215, 290, 11)]
        [patch(k, *a, G + .14, t) for a, t in (((178.5, 189, 40, 62), .72), ((179, 186, 226, 250), 1.12), ((110, 140, 179, 186), .74), ((236, 250, 181, 189), 1.1), ((104, 120, 100, 112), .7))]; [wet(k, c, r, G + .15, j, e, a) for j, (c, r, e, a) in enumerate((((183, 120), 5, 1.3, 80), ((186, 200), 6.5, 1.2, 20), ((140, 128), 7, 1.4, 10), ((262, 228), 5, 1.5, 0), ((183, 316), 4, 1.2, 90)))]
        [crack(k, x, z, a, 36, G + .2, x + z) for x, z, a in ((180, 80, 80), (186, 270, 85), (96, 140, -30), (150, 96, 120), (80, 184, 10), (220, 183, 0), (216, 210, 40), (280, 250, 200), (240, 100, 60))]; n.turf(13, 12, 16); [manhole(k, x, z, G + .2) for x, z in ((184, 150), (186, 296))]

def pit(k, x, z, r=2.2, y=G): rc(k, "curb", x - r - .5, x + r + .5, z - r - .5, z + r + .5, y + .1, .9); rc(k, "dirt", x - r, x + r, z - r, z + r, y + .14, .75)  # приствольный квадрат
def rays(k, m, cx, cz, r0, r1, y, n, w0, w1, t=1., a0=0.):
    """лучи от середины"""
    for j in range(n): f = a0 + 6.2832 * j / n; c, s = math.cos(f), math.sin(f); pol(k, m, [(cx + c * r0 - s * w0 / 2, cz + s * r0 + c * w0 / 2), (cx + c * r0 + s * w0 / 2, cz + s * r0 - c * w0 / 2), (cx + c * r1 + s * w1 / 2, cz + s * r1 - c * w1 / 2), (cx + c * r1 - s * w1 / 2, cz + s * r1 + c * w1 / 2)], y, t)

@tile(368, 368, 3)
def park(k, i):
    n = Net(k)
    if i == 0:  # парадный парк: лучи аллей от круглой площади
        base(k); n.add(arc(184, 184, 46, n=28), "plaza", .1); n.path(rrect(40, 328, 40, 328, 30, 4), "pave", 8, .07, closed=True)
        for f in range(4): c, s = round(math.cos(f * 1.5708)), round(math.sin(f * 1.5708)); n.path([(184 + c * 40, 184 + s * 40), (184 + c * 184, 184 + s * 184)], "plaza", 15, .08)
        for sx in (-1, 1):
            for sz in (-1, 1): n.path([(184 + sx * 30, 184 + sz * 30), (184 + sx * 134, 184 + sz * 134)], "pave", 8, .065); n.add(arc(184 + sx * 84, 184 + sz * 84, 17, n=12), "pave", .09, .93); bed(k, 184 + sx * 84, 184 + sz * 84, 7, G + .09, sx + sz, 10, (("c_red", "c_yellow"), ("c_white", "c_red"), ("c_orange", "c_yellow"))[(sx + sz) // 2 + 1])
        n.kerbs()
        for sx in (-1, 1):
            for sz in (-1, 1):
                for a, b in ((50, 84), (92, 128)): hedge(k, *sorted((184 + sx * a, 184 + sx * b)), *sorted((184 + sz * 10, 184 + sz * 12)), G); hedge(k, *sorted((184 + sx * 10, 184 + sx * 12)), *sorted((184 + sz * a, 184 + sz * b)), G)
        ring(k, "slabs", 184, 184, 38, 42, G + .14, 28, .62); ring(k, "pave", 184, 184, 20, 34, G + .14, 28, 1.02, .78); pol(k, "slabs", arc(184, 184, 16, n=20), G + .14, .7, sc=1.5); ring(k, "curb", 184, 184, 14.6, 16, G + .18, 20); n.turf(21, 9, 5)
    elif i == 1:  # пейзажный парк: извилистые дорожки и пруд
        base(k, t=.97, a=90); L = curve([(184, 320), (110, 312), (64, 250), (60, 160), (96, 84), (170, 58), (250, 60), (308, 110), (312, 200), (290, 290)], 4, True); n.path(L, "sandb", 8, .07, .92, closed=True, v=(.2, 3.8))
        for P, w in (([(184, 322), (170, 270), (118, 232), (100, 190), (62, 178)], 6), ([(118, 230), (150, 196), (150, 150), (120, 118), (98, 86)], 6), ([(168, 268), (240, 270), (290, 288)], 6)): n.path(curve(P, 4), "sandb", w, .065, .9, v=(.2, 3.8))
        for a, b in (((184, 368), (184, 318)), ((184, 0), (184, 58)), ((0, 184), (62, 184)), ((368, 184), (312, 184))): n.path([a, b], "pave", 12, .08)
        n.add(arc(118, 230, 17, n=16), "plaza", .1); bed(k, 118, 230, 7, G + .1, 2, 10); W = curve([(222, 104), (268, 112), (286, 158), (272, 210), (236, 232), (200, 214), (196, 176), (212, 146)], 3, True); n.S.append((np.array(hull(W)) if ccw(hull(W)) else np.array(hull(W))[::-1], 0, False, None)); n.kerbs(); pond(k, W, seed=4, lily=8)
        n.S.append((np.array(box4(176, 214, 180, 200), float), 0, False, None)); [rc(k, "c_wood", 178, 212, z, z + 2.7, G + .52, .84 + .08 * (j % 3)) for j, z in enumerate(np.arange(181, 196, 3))]; wall(k, "c_wood", (212, 181), (212, 195.7), G + .1, G + .52, (1, 0), .6); wall(k, "c_wood", (178, 195.7), (212, 195.7), G + .1, G + .52, (0, 1), .7); [n.path([(150, 190), (178, 190)], "sandb", 6, .06, .9, v=(.2, 3.8), kerb=False)]
        n.turf(23, 14, 6)
    else:  # регулярный сквер: партеры и длинный бассейн
        base(k, "pave", .95, 2)
        for x0, x1 in ((22, 92), (276, 346)):
            for z0, z1 in ((22, 112), (128, 176), (192, 240), (256, 346)):
                isle(k, rrect(x0, x1, z0, z1, 7, 1), t=.98 if (z0 + x0) % 4 else 1.05); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; e = 7
                if z1 - z0 > 60: kerb(k, box4(x0 + e, x1 - e, z0 + e, z1 - e), G + .12, .42, 2, m="lawn", t=.6, closed=True); bed(k, cx, cz, 9, G + .12, int(x0), 10, (("c_red", "c_white"), ("c_yellow", "c_red"))[x0 > 90])
                else: kerb(k, [(x0 + 14, cz), (x1 - 14, cz)], G + .12, .42, 2, m="lawn", t=.6)
        rc(k, "slabs", 108, 260, 92, 276, G + .05, .72, sc=1.5); rc(k, "plaza", 112, 256, 96, 272, G + .09); P = rrect(164, 204, 118, 250, 12, 2); pond(k, P, G + .1, 1, 0, "curb"); [pol(k, "c_silver", arc(184, z, 1.6, n=8), G + .3, .8) for z in (146, 184, 222)]
        for x in (134, 234):
            for z in (118, 250): pit(k, x, z, 2.4, G + .1)
        for z0, z1 in ((22, 80), (288, 346)): [(isle(k, rrect(a, a + 60, z0, z1, 7, 1)), kerb(k, arc(a + 30, (z0 + z1) / 2, 15, n=8), G + .12, .42, 2, m="lawn", t=.6, closed=True, both=False), bush(k, (a + 30, (z0 + z1) / 2), 4, G + .12, a)) for a in (112, 196)]
        [rc(k, "slabs", a, b, c, d, G + .05, .75, sc=1.5) for a, b, c, d in ((178, 190, 8, 92), (178, 190, 276, 360), (8, 108, 180, 188), (260, 360, 180, 188))]

@tile(368, 368, 2)
def plosh(k, i):
    if i == 0:  # круг в середине, гранитная решётка
        base(k, "plaza", 1., 2); g = [40, 88, 280, 328]
        for a in g: rc(k, "slabs", 8, 360, a - 1.6, a + 1.6, G + .035, .58); pol(k, "slabs", box4(a - 1.6, a + 1.6, 8, 360), G + .066, .58, st=[(8, 0), (8, 3.2), (360, 3.2), (360, 0)])
        for a in g:
            for b in g: rc(k, "slabs", a - 5, a + 5, b - 5, b + 5, G + .1, .5); pol(k, "plaza", [(a, b - 4.4), (a + 4.4, b), (a, b + 4.4), (a - 4.4, b)], G + .14, 1.12)
        for s, u in (((184, 8), (184, 96)), ((184, 272), (184, 360)), ((8, 184), (96, 184)), ((272, 184), (360, 184))): band(k, "pave", [s, u], 22, G + .1, .82); [band(k, "slabs", [(s[0] + a * (s[0] == 184), s[1] + a * (s[0] != 184)), (u[0] + a * (s[0] == 184), u[1] + a * (s[0] != 184))], 1.6, G + .14, .5) for a in (-10.2, 10.2)]
        N = 28; pol(k, "slabs", arc(184, 184, 90, n=N), G + .13, .55, sc=1.5); ring(k, "plaza", 184, 184, 70, 86, G + .17, N, 1.1, .88); ring(k, "pave", 184, 184, 46, 66, G + .17, N, .98, .74); ring(k, "plaza", 184, 184, 40, 43, G + .17, N, 1.15); pol(k, "pave", arc(184, 184, 38, n=N), G + .17, 1.05)
        for j in range(8):  # роза из восьми лучей
            f = j * .7854; R_ = 37 if j % 2 == 0 else 26; w = .3927; q = 10.5; T = (184 + R_ * math.cos(f), 184 + R_ * math.sin(f))
            for s, t in ((1, .5), (-1, 1.)): pol(k, "slabs" if s > 0 else "plaza", [(184, 184), (184 + q * math.cos(f + s * w), 184 + q * math.sin(f + s * w)), T], G + (.24 if j % 2 == 0 else .21), t)
        pol(k, "slabs", arc(184, 184, 5, n=14), G + .28, .6); ring(k, "c_steel", 184, 184, 4.4, 5.2, G + .32, 14)
        for x0, x1 in ((48, 80), (288, 320)):
            for z0, z1 in ((96, 164), (204, 272)): isle(k, rrect(x0, x1, z0, z1, 5, 2), G + .03); hedge(k, x0 + 6, x1 - 6, z0 + 5, z0 + 7, G + .15); hedge(k, x0 + 6, x1 - 6, z1 - 7, z1 - 5, G + .15); bed(k, (x0 + x1) / 2, (z0 + z1) / 2, 8, G + .15, x0, 10)
        [drain(k, x, z, G + .15) for x in (110, 258) for z in (64, 304)]
    else:  # плац: косая клетка и разметка для строя
        base(k, "slabs", 1.04, 2); c = 184; B = 24
        for a in range(-7, 8):
            for b in range(-7, 8):
                x, z = c + (a + b) * B / 2 * 1.4142, c + (a - b) * B / 2 * 1.4142; h = B * .7071
                if (a + b) % 2 == 0 and max(abs(x - c), abs(z - c)) < 118: pol(k, "plaza", [(x, z - h), (x + h, z), (x, z + h), (x - h, z)], G + .035, (1.02, .9)[abs(a) % 2], a=45, sc=1.5)
        for P, w, m, t in ((box4(48, 320, 48, 320), 5, "slabs", .5), (box4(54, 314, 54, 314), 1.2, "W", 1.), (box4(24, 344, 24, 344), 8, "pave", .72)): band(k, m, P, w, G + .1, t, closed=True)
        pol(k, "slabs", arc(c, c, 50, n=28), G + .13, .5, sc=1.5); ring(k, "plaza", c, c, 32, 46, G + .17, 28, 1.12, .9); ring(k, "slabs", c, c, 18, 29, G + .17, 28, 1.1, .82); pol(k, "plaza", arc(c, c, 15, n=20), G + .17, 1.1); rays(k, "slabs", c, c, 4, 15, G + .21, 8, 1, 3.4, .55)
        for z in (76, 96, 272, 292): [ln(k, (x, z), (x + 3.4, z), .9, G + .14) for x in range(72, 296, 12) if abs(x - 184) > 12]
        for s, u in (((184, 0), (184, 134)), ((184, 234), (184, 368))): band(k, "pave", [s, u], 20, G + .15, .84); [ln(k, (s[0] + a, max(8, s[1])), (u[0] + a, min(360, u[1])), .8, G + .19) for a in (-8.6, 8.6)]
        for x, z, a in ((60, 60, 0), (308, 60, 90), (308, 308, 180), (60, 308, 270)): s = (1 if x < c else -1, 1 if z < c else -1); P = [(x, z)] + arc(x, z, 40, a, a + 90, 7); isle(k, P, G + .05); bed(k, x + s[0] * 15, z + s[1] * 15, 7, G + .17, x, 10, ("c_red", "c_white")); [bush(k, (x + s[0] * p, z + s[1] * q), 2.8, G + .17, p) for p, q in ((29, 9), (9, 29))]
        [drain(k, x, 40, G + .1) for x in (110, 258)]; [drain(k, x, 328, G + .1) for x in (110, 258)]

@tile(368, 368, 1)
def stoyan(k, i):
    n = Net(k); Y = G + .15; base(k, "asph", 1., 2); q = random.Random(4); [n.add(box4(a, b, c, d), "lawn", .02, sc=1.5) for a, b, c, d in ((8, 176, 8, 20), (192, 360, 8, 20), (8, 176, 348, 360), (192, 360, 348, 360), (8, 20, 20, 176), (8, 20, 192, 348), (348, 360, 20, 176), (348, 360, 192, 348))]; [n.road([a, b], y=.05, kerb=False) for a, b in (((184, 0), (184, 24)), ((184, 344), (184, 368)), ((0, 184), (24, 184)), ((344, 184), (368, 184)))]
    for j, g in enumerate(n.S): s = g[2]; n.S[j] = (g[0], 1, s, g[3])
    n.kerbs(.44)
    for j, z in enumerate((68, 126, 242, 300)):  # двойные ряды, между ними проезды
        [(bays(k, x0, z - 19, 12, Y, l=38, end=False), ln(k, (x0, z), (x0 + 108, z), .45, Y)) for x0 in (48, 212)]
        isle(k, box4(36, 46, z - 19, z + 19), G); isle(k, box4(322, 332, z - 19, z + 19), G); isle(k, rrect(175, 193, z - 19, z + 19, 4, 1), G); [bush(k, (184 + e / 8, z + e), 3.4, G + .12, z + e) for e in (-10, 9)]
    for z, d in ((39, -1), (97, 1), (271, -1), (329, 1)): [arrow(k, x, z, d, 0, Y) for x in (90, 270)]
    for x in (32, 336): [arrow(k, x, z, 0, 1 if x < 99 else -1, Y) for z in (97, 271)]
    L = 10 * 3.2 + 1.6; [pol(k, "zebra", box4(x, x + 8, 155, 213), Y - .03, 1., st=[(0, 0), (0, 8), (57.6, 8), (57.6, 0)]) for x in (90, 270)]; frame(k, 126, 242, 160, 208, Y, .7, "c_yellow", .84); [ln(k, (x, 160.5), (x + 16, 207.5), .5, Y, "c_yellow", .84) for x in range(128, 226, 12) if not 160 < x < 196]; n2 = arc(184, 184, 17, n=14); isle(k, n2); bed(k, 184, 184, 8, G + .12, 1, 10)
    for x in (212, 221, 230, 239): rc(k, "c_blue", x + .6, x + 8.4, 223.4, 241, G + .08, .8); band(k, "W", arc(x + 4.5, 232, 2, n=10), .5, Y, closed=True); ln(k, (x + 4.5, 226), (x + 4.5, 230), .6, Y)
    for j in range(9): spot(k, "asph", (q.choice((52, 216)) + 9 * q.randrange(12) + q.uniform(-1, 1), q.choice((68, 126, 242, 300)) + q.choice((-1, 1)) * q.uniform(6, 14)), q.uniform(1.4, 2.6), G + .1, j, q.uniform(.5, .7))
    [patch(k, *a, G + .035, t) for a, t in (((60, 92, 92, 102), .76), ((230, 262, 34, 44), 1.12), ((120, 150, 266, 275), .8), ((290, 322, 196, 214), .74), ((40, 58, 196, 222), 1.1))]; [wet(k, c, r, G + .1, r, 1.5, 20) for c, r in (((300, 97), 6), ((70, 196), 7), ((150, 330), 5))]; [crack(k, q.uniform(40, 320), z, q.choice((0, 30, 170)), 28, G + .19, z) for z in (40, 98, 150, 218, 270, 328)]; [drain(k, x, z, G + .16) for x in (130, 240) for z in (97, 271)]; [track(k, arc(x, z, 33, a, a + 80, 8), G + .19, 6, 1, "asph", .66) for x, z, a in ((58, 127, 186), (312, 241, 4))]

def rail(k, P, y=G, bed_="slabs"):
    """рельсы вровень с землёй: плиты настила, жёлоб и головка рельса"""
    band(k, bed_, P, 13, y + .125, .8, sc=2.17); M = miter(P, False)
    for s in (-1, 1): Q = [tuple(q) for q in M[0] + M[1] * s * 2.75]; band(k, "c_black", Q, 1.3, y + .19, .75); band(k, "c_steel", Q, .5, y + .22, 1.05)
def oil(k, x, z, r, seed, y=G + .13): spot(k, "asph", (x, z), r, y, seed, .72); spot(k, "asph", (x + r * .1, z), r * .6, y + .04, seed + 1, .5)
def hazard(k, x0, x1, z0, z1, y, step=4):
    """жёлто-чёрная рамка опасного места"""
    for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / step / 2)); band(k, "c_dark", [a, b], 1.4, y, .8); d = ((b[0] - a[0]) / n, (b[1] - a[1]) / n); [ln(k, (a[0] + d[0] * j, a[1] + d[1] * j), (a[0] + d[0] * (j + .5), a[1] + d[1] * (j + .5)), 1.4, y + .04, "c_yellow", .84) for j in range(n)]

def soil(k, x0, x1, z0, z1, seed):
    """двор, где плиты сняты: грунт с рваным краем и крошкой вокруг"""
    q = random.Random(seed); P = []; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    for j in range(26): f = 6.2832 * (j + q.uniform(-.25, .25)) / 26; c, d = math.cos(f), math.sin(f); g = (abs(c) ** 5 + abs(d) ** 5) ** -.2 * q.uniform(.9, 1.02); P.append((cx + c * g * (x1 - x0) / 2, cz + d * g * (z1 - z0) / 2))
    star(k, "dirt", ((x0 + x1) / 2, (z0 + z1) / 2), P, G + .035, .95, sc=2)
    for j in range(7): x, z = q.choice(((q.uniform(x0 + 20, x1 - 20), q.choice((z0 - 3, z1 + 3))), (q.choice((x0 - 3, x1 + 3)), q.uniform(z0 + 20, z1 - 20)))); spot(k, "dirt", (x, z), q.uniform(2.5, 5), G + .038, j + seed, .88, n=9, j=.2)

@tile(368, 368, 3)
def prom(k, i):
    q = random.Random(70 + i); n = Net(k); Y = G + .2; g = "lr" if i == 1 else "fb"
    base(k, "slabs", (.98, .92, .95)[i], 2, 90 if i == 1 else 0); n.gate("fblr" if i == 2 else g, 184, 16, kerb=False, y=.05, t=.92)
    if i == 0:  # заводской двор с железной дорогой
        [rail(k, [(16, z), (352, z)]) for z in (96, 118)]; rail(k, curve([(118, 118), (160, 124), (204, 150), (240, 200), (248, 250), (248, 344)], 3)); [rc(k, "asph", 175, 193, z - 6.5, z + 6.5, G + .157, .95) for z in (96, 118)]
        for x, z, a in ((15, 96, 0), (353, 96, 0), (15, 118, 0), (353, 118, 0), (248, 345, 1)): k.box((x, G + .28, z), (1.6, .56, 9) if a == 0 else (9, .56, 1.6), "c_red", vox=False, skip="d", t=.9)
        for z in (87, 127): [ln(k, (a, z), (b, z), .6, Y) for a, b in ((16, 174), (194, 352))]
        for x, z in ((60, 200), (60, 260), (310, 200), (310, 270)): hazard(k, x - 26, x + 26, z - 18, z + 18, G + .1)
        [bays(k, a, 330, 9, Y, w=10, l=24, sg=-1) for a in (40,)]; [spot(k, "dirt", (x, z), r, G + .035, j, .9, e=2, n=16, rough=True) for j, (x, z, r) in enumerate(((40, 40, 12), (300, 60, 16), (330, 330, 14), (120, 150, 9), (270, 140, 8)))]
    elif i == 1:  # погрузочный двор: места под ворота, стрелки
        n2 = box4(60, 308, 84, 150), box4(60, 308, 218, 284); [pol(k, "asph", P, G + .035, .95, sc=2) for P in n2]
        for z, s in ((84, 1), (284, -1)):
            for j in range(11): x = 68 + 21 * j; [ln(k, (x + d, z), (x + d, z + s * 46), .6, Y, "c_yellow", .84) for d in (0, 13)]; j < 10 and ln(k, (x + 14, z + s * 3), (x + 20, z + s * 40), .4, Y, "c_yellow", .6); rc(k, "c_rubber", x + 2, x + 11, *sorted((z, z + s * 1.6)), G + .1)
        for z, d in ((184 - 28, 1), (184 + 28, -1)): [arrow(k, x, z, d, 0, Y) for x in (50, 130, 230, 318)]
        hazard(k, 150, 218, 20, 62, G + .1); hazard(k, 150, 218, 306, 348, G + .1); [spot(k, "dirt", (x, z), r, G + .035, j, .85, e=1.8, n=16, rough=True) for j, (x, z, r) in enumerate(((36, 40, 14), (330, 44, 15), (40, 330, 13), (326, 326, 16)))]
    else:  # склад под открытым небом: грунт, плиты, рельсы крана
        for a, b, c, d in ((20, 170, 24, 164), (198, 348, 204, 344)): soil(k, a, b, c, d, a)
        [rail(k, [(x, 206), (x, 350)], bed_="slabs") for x in (40, 150)]; hazard(k, 50, 140, 214, 344, G + .1, 6); [ln(k, (52, z), (138, z), .6, Y, "c_yellow", .84) for z in (246, 280, 312)]
        for x in (206, 254, 302): [rc(k, "asph", x, x + 42, z, z + 56, G + .06, .85, sc=1.6) for z in (28, 96)]; [frame(k, x + 1, x + 41, z + 1, z + 55, Y, .5) for z in (28, 96)]
        [track(k, curve(P, 4), G + .1, 6.5, 2, "dirt", .62) for P in ([(30, 160), (70, 120), (120, 110), (176, 60)], [(192, 300), (240, 280), (290, 250), (350, 250)], [(40, 30), (90, 70), (130, 150)])]
    keep = [[(0, 82, 368, 132), (150, 110, 262, 350), (30, 178, 90, 282), (280, 178, 340, 292)], [(0, 168, 368, 200), (146, 16, 222, 66), (146, 302, 222, 352)], [(26, 196, 54, 356), (136, 196, 164, 356), (0, 168, 368, 200), (14, 14, 176, 176), (192, 194, 358, 358)]][i]
    def free(x, z, r=8): return not any(a - r < x < c + r and b - r < z < d + r for a, b, c, d in keep)
    def pick(r=8, lo=24, hi=344): return next((x, z) for x, z in ((q.uniform(lo, hi), q.uniform(lo, hi)) for _ in range(9999)) if free(x, z, r))
    [oil(k, *pick(), q.uniform(2.5, 6), j * 3) for j in range(9)]
    for j, (x, z) in enumerate((((130, 176), (290, 160), (64, 294)), ((142, 184), (302, 169), (92, 309)), ((170, 190), (314, 178), (104, 318)))[i]): wet(k, (x, z), 6 + j, G + .18, j + i * 5, 1.5, 30 * j)
    no = [[(172, 0, 196, 368), (0, 84, 368, 130), (32, 180, 90, 280), (282, 180, 338, 290), (36, 300, 134, 336), (150, 110, 262, 350), (12, 24, 68, 56), (264, 40, 336, 80), (296, 312, 364, 348), (98, 138, 142, 162), (252, 130, 288, 150)], [(0, 172, 368, 196), (56, 80, 312, 154), (56, 214, 312, 288), (146, 16, 222, 66), (146, 302, 222, 352), (36, 150, 336, 162), (36, 206, 336, 218), (8, 20, 64, 58), (296, 22, 364, 66), (10, 310, 68, 350), (290, 304, 362, 348)], [(172, 0, 196, 368), (0, 172, 368, 196), (16, 16, 172, 172), (196, 200, 356, 356), (200, 22, 350, 158), (28, 200, 162, 356)]][i]; got = 0
    for _ in range(400):
        a, b, l, w = q.uniform(14, 330), q.uniform(14, 336), q.uniform(10, 24), q.uniform(8, 14)
        if got < 6 and a + l < 356 and b + w < 356 and not any(a < d + 2 and a + l > c - 2 and b < f + 2 and b + w > e - 2 for c, e, d, f in no): patch(k, a, a + l, b, b + w, G + .066, q.choice((.72, .85, 1.05))); no.append((a, b, a + l, b + w)); got += 1
    for j in range(8): crack(k, *pick(14, 30, 330), q.choice((0, 40, 90, 200)), q.uniform(18, 34), G + .2, j + i * 9)
    [manhole(k, x, z, G + .2) for x, z in (((184, 70), (184, 300)), ((190, 70), (176, 300)), ((184, 90), (184, 280)))[i]]; [drain(k, x, z, G + .2) for x in ((140, 226), (140, 226), (171, 197))[i] for z in ((74, 292), (74, 292), (60, 330))[i]]; [bush(k, (q.choice((14, 354)) + q.uniform(-2, 2), q.uniform(20, 348)), q.uniform(1.6, 2.6), G, j, .4, .8) for j in range(6)]

@tile(368, 368, 2)
def pust(k, i):
    q = random.Random(90 + i); base(k, "dirt", (.98, 1.04)[i], 2.4 if i == 0 else 2)
    if i == 0:  # пустырь: бурьян, тропы, лужи, старый фундамент
        scatter(k, q, 13, lambda j, c, R_, e, y: spot(k, "lawn", c, R_, y, j, q.uniform(.86, 1.), e=e, a=q.uniform(0, 180), rough=True, sc=2), (12, 38), y=.03, step=.032, levels=3)
        for P in ([(8, 184), (90, 170), (150, 200), (230, 180), (360, 184)], [(184, 8), (170, 90), (196, 170), (180, 260), (184, 360)]): P = curve(P, 5); band(k, "dirt", P, 13, G + .135, .88, sc=1.7); track(k, P, G + .17, 6.6, 2, "dirt", .62)
        [band(k, "dirt", curve(P, 5), 3, G + .135, 1.08, v=(1, 4)) for P in ([(8, 60), (80, 90), (140, 150), (176, 176)], [(200, 190), (260, 250), (330, 300), (360, 340)], [(210, 170), (280, 100), (350, 40)])]
        rc(k, "slabs", 226, 304, 214, 268, G + .2, .78, sc=1.6); kerb(k, box4(226, 304, 214, 268), G + .1, .4, 2, m="slabs", closed=True, t=.7); [ln(k, a, b, 2, G + .5, "slabs", .7) for a, b in (((252, 214), (252, 268)), ((252, 240), (304, 240)))]; spot(k, "lawn", (280, 228), 8, G + .24, 3, .8)
        for j, (x, z, r) in enumerate(((178, 100, 8), (120, 186, 9), (250, 182, 7), (184, 300, 10), (70, 268, 12))): wet(k, (x, z), r, G + .21, j, 1.5, j * 40, "dirt")
        for j in range(11): bush(k, (q.uniform(24, 344), q.uniform(24, 344)), q.uniform(2.4, 4.4), G + .06, j, .5, q.uniform(.6, .85))
        [k.blob((q.uniform(30, 338), G + .1, q.uniform(30, 338)), (q.uniform(1.5, 3), .9, q.uniform(1.5, 3)), "slabs", j, sub=1, vox=False, t=.8) for j in range(12)]; scorch(k, (110, 120), 11, G + .2, 2); scorch(k, (262, 90), 8, G + .2, 7)
    else:  # стройплощадка: дорога из плит, котлован под плиту, колеи
        [spot(k, m, c, R_, G + .035, j, rough=True, t=t, e=e, a=a, sc=2) for j, (m, c, R_, t, e, a) in enumerate((("sandb", (290, 282), 17, .82, 1.4, 130), ("sandb", (34, 246), 15, .8, 1.3, 80), ("dirt", (110, 34), 16, .8, 1.8, 0), ("dirt", (270, 336), 14, .78, 2., 10), ("sandb", (336, 118), 13, .84, 1.5, 90), ("dirt", (34, 330), 15, .8, 1.2, 40), ("sandb", (244, 30), 13, .8, 1.8, 170)))]
        L = [((184, 0), (184, 64)), ((184, 304), (184, 368)), ((60, 58), (308, 58)), ((60, 310), (308, 310)), ((58, 52), (58, 316)), ((310, 52), (310, 316))]; [band(k, "slabs", [a, b], 13, G + (.13 if a[0] != b[0] else .1), (.9, .98)[j % 2], sc=2.17) for j, (a, b) in enumerate(L)]
        rc(k, "dirt", 92, 276, 92, 276, G + .1, .72, sc=1.5); kerb(k, box4(92, 276, 92, 276), G, .5, 3, m="dirt", closed=True, t=.9); rc(k, "slabs", 104, 236, 108, 260, G + .14, 1.08, sc=2.667); kerb(k, box4(104, 236, 108, 260), G + .1, .4, 1.6, m="c_wood", closed=True, t=.9)
        [ln(k, (x, 184), (x, 258), .3, G + .24, "rust") for x in range(110, 170, 5)]; [ln(k, (106, z), (168, z), .3, G + .3, "rust") for z in range(188, 260, 6)]; [rc(k, "c_steel", x - 2, x + 2, z - 2, z + 2, G + .2, .6) for x in (120, 152, 184, 216) for z in (122, 150)]
        [track(k, curve(P, 4), G + .17, 6.6, 2.2, "dirt", .55) for P in ([(178, 70), (200, 84), (252, 86), (290, 130), (300, 200)], [(70, 300), (84, 240), (76, 160), (84, 84)], [(190, 300), (240, 288), (290, 250), (302, 220)], [(256, 110), (262, 180), (250, 262)])]
        for j, (x, z, r) in enumerate(((258, 150, 8), (84, 200, 6), (290, 290, 11), (30, 120, 9), (334, 60, 8), (220, 284, 5))): wet(k, (x, z), r, G + .2, j + 20, 1.6, j * 50, "dirt")
        rc(k, "slabs", 20, 48, 20, 48, G + .1, .8, sc=1.5); hazard(k, 318, 352, 160, 210, G + .1); [k.box((332, G + .28, z), (26, .45, 2), "c_wood", vox=False, skip="d", t=.8 + .05 * (z % 3)) for z in (172, 178, 185, 192, 198)]
        for j in range(8): bush(k, (q.choice((20, 346)) + q.uniform(-6, 6), q.uniform(20, 340)), q.uniform(2, 3.4), G + .05, j, .5, .8)
        [k.blob((q.uniform(70, 300), G + .1, q.choice((80, 288)) + q.uniform(-8, 8)), (q.uniform(1.5, 3), .9, q.uniform(1.5, 3)), "slabs", j, sub=1, vox=False, t=.8) for j in range(9)]

@tile(368, 368, 1)
def sport(k, i):
    base(k, "plaza", .98, 2); c = 184; n = 9; S = lambda r, m=n: arc(c + 90, c, r, -90, 90, m) + arc(c - 90, c, r, 90, 270, m)
    pol(k, "sport", S(85.5, 14), G + .05, 1.06, sc=5); kerb(k, S(85.8, 14), G, .3, .8, closed=True, both=False); pol(k, "lawn", S(61, 14), G + .1, 1.08, sc=2, o=(7.5, 0)); kerb(k, S(61.2, 14), G + .05, .28, .6, closed=True, m="c_white", both=False)
    for s in (1, -1): pol(k, "sport", arc(c + s * 96, c, 55, -90 if s > 0 else 90, 90 if s > 0 else 270, 12), G + .14, .82, sc=5)
    for j in range(6): rc(k, "lawn", 94 + 30 * j, 109 + 30 * j, 129, 239, G + .16, .86, sc=2, o=(-47 - 15 * j + (2, 13, 7, 3, 12, 6)[j], .5 * (j % 3) - 64.5))
    Y = G + .22; [band(k, "W", S(61.4 + 4 * j, 9), .42, G + .12, closed=True) for j in range(1, 6)]; frame(k, 94.4, 273.6, 129.4, 238.6, Y, .6); ln(k, (c, 129.4), (c, 238.6), .6, Y); band(k, "W", arc(c, c, 16, n=20), .6, Y, closed=True); pol(k, "zebra", arc(c, c, .9, n=6), Y, st=[(.8, 4)] * 6)
    for s in (1, -1):
        x = c - s * 89.6
        for d, w in ((28.5, 34), (9.5, 15.5)): band(k, "W", [(x, c - w), (x + s * d, c - w), (x + s * d, c + w), (x, c + w)], .6, Y)
        pol(k, "zebra", arc(x + s * 19, c, .8, n=6), Y, st=[(.8, 4)] * 6); a = math.degrees(math.acos(9.5 / 16)); band(k, "W", arc(x + s * 19, c, 16, -a if s > 0 else 180 - a, a if s > 0 else 180 + a, 6), .6, Y); [band(k, "W", arc(x, z, 3.6, *((0, 90) if s > 0 else (90, 180)) if z < c else ((270, 360) if s > 0 else (180, 270)), 3), .5, Y) for z in (129.4, 238.6)]
        rc(k, "sandb", *sorted((c - s * 118, c - s * 108)), 160, 192, G + .2, 1.02, sc=1.5) if s > 0 else [pol(k, "sportg", arc(c + 118, z, 9, n=12), G + .2, 1.2, sc=4) for z in (164, 206)]
    [ln(k, (x, c + 62), (x, c + 85.2), .6, G + .14) for x in (120, 250)]; [ln(k, (250, c + 63.4 + 4 * j), (252.5, c + 63.4 + 4 * j), .8, G + .16) for j in range(6)]
    for z in (30, 338): rc(k, "slabs", 40, 328, z - 14, z + 14, G + .05, .75, sc=2); [ln(k, (x, z - 14), (x, z + 14), 1, G + .1, "c_yellow", .84) for x in (40.5, 327.5)]
    for x0, x1, z0, z1 in ((16, 60, 16, 60), (308, 352, 16, 60), (16, 60, 308, 352), (308, 352, 308, 352)): isle(k, rrect(x0, x1, z0, z1, 10, 1)); bed(k, (x0 + x1) / 2, (z0 + z1) / 2, 8, G + .12, x0); bush(k, ((x0 + x1) / 2 + 13, (z0 + z1) / 2 - 12), 3.4, G + .12, x0)
    for a, b in (((184, 0), (184, 97)), ((184, 271), (184, 368))): band(k, "pave", [a, b], 14, G + .08, .8)
    for a, b in (((0, 184), (10, 184)), ((358, 184), (368, 184))): band(k, "pave", [a, b], 14, G + .08, .8)
    [drain(k, x, z, G + .1) for x in (110, 258) for z in (88, 280)]

@tile(368, 368, 3)
def delo(k, i):
    q = random.Random(120 + i); gr = dict(m="slabs", w=2.2, t=.56, closed=True)  # тёмная гранитная рамка
    if i == 0:  # решётка тёмных полос, газоны в рамках, длинное зеркало воды
        base(k, "slabs", 1.06, 8 / 3)
        for j, a in enumerate(range(32, 337, 38)): rc(k, "slabs", 12, 356, a - 1.2, a + 1.2, G + .035, .55); pol(k, "slabs", box4(a - 1.2, a + 1.2, 12, 356), G + .066, .55, st=[(12, 0), (12, 2.4), (356, 2.4), (356, 0)])
        for x0, x1, z0, z1 in ((72, 144, 72, 106), (224, 296, 72, 106), (72, 144, 262, 296), (224, 296, 262, 296), (72, 106, 148, 220), (262, 296, 148, 220)): P = box4(x0, x1, z0, z1); isle(k, P, G + .05); kerb(k, box4(x0 - 1.4, x1 + 1.4, z0 - 1.4, z1 + 1.4), G, .3, 2.2, m="slabs", t=.56, closed=True, both=False); w = x1 - x0 > z1 - z0; [hedge(k, *((x0 + 6, x1 - 6, z0 + f, z0 + f + 2.4) if w else (x0 + f, x0 + f + 2.4, z0 + 6, z1 - 6)), G + .17, t) for f, t in ((8, .62), (15.8, .78), (23.6, .62))]
        rc(k, "plaza", 120, 248, 120, 248, G + .1, 1.02); band(k, "slabs", box4(120, 248, 120, 248), 3, G + .14, .52, closed=True); pond(k, box4(166, 202, 134, 234), G + .1, 0, 0); [k.box((184, G + .36, z), (30, .4, 5), "slabs", vox=False, skip="d", t=1.1) for z in (150, 184, 218)]
        [pit(k, x, z, 2.4, G + .1) for x in (134, 150, 218, 234) for z in (134, 167, 201, 234)]; [ln(k, a, b, .5, G + .18, "c_silver", 1.1) for a, b in (((160, 124), (160, 244)), ((208, 124), (208, 244)))]
        for a, b in (((184, 8), (184, 120)), ((184, 248), (184, 360))): band(k, "plaza", [a, b], 16, G + .1, .92)
    elif i == 1:  # подъезд с кругом для высадки
        base(k, "pave", .84, 2); n = Net(k); n.road(arc(184, 236, 42, n=20), 15, closed=True); n.road([(184, 368), (184, 284)]); n.road([(0, 184), (60, 184), (104, 206), (148, 222)], 13); n.road([(368, 184), (308, 184), (264, 206), (220, 222)], 13); n.kerbs(.42)
        P = arc(184, 236, 33.4, n=20); isle(k, P, G); ring(k, "slabs", 184, 236, 25, 27, G + .16, 20, .55); bed(k, 184, 236, 11, G + .12, 1, 14, ("c_white", "c_red")); [bush(k, (184 + 20 * math.cos(f), 236 + 20 * math.sin(f)), 3, G + .12, f) for f in np.arange(4) * 1.571]
        for z0, z1 in ((24, 60), (76, 112)):
            for x0, x1 in ((40, 168), (200, 328)): P = [(x0 + 8, z0), (x1, z0), (x1, z1), (x0, z1)] if x0 < 99 else [(x0, z0), (x1 - 8, z0), (x1, z1), (x0, z1)]; isle(k, P, G); kerb(k, [(x0 + 20, (z0 + z1) / 2), (x1 - 20, (z0 + z1) / 2)], G + .12, .42, 3, m="lawn", t=.62); [bush(k, (x, z), 3, G + .12, x + z) for x, z in ((x0 + 34, z0 + 8), (x1 - 34, z1 - 8))]
        rc(k, "plaza", 170, 198, 8, 172, G + .05, 1.05); [rc(k, "slabs", 170, 198, z, z + 2, G + .1, .52) for z in range(20, 172, 19)]; [band(k, "plaza", arc(184, 236, rr, 200, 340, 12), 5, G + .06, t) for rr, t in ((58, 1.08), (66, .9), (74, 1.08))]
        for x0, x1 in ((24, 96), (272, 344)): isle(k, rrect(x0, x1, 236, 340, 14, 2)); isle(k, rrect(x0, x1, 128, 160, 8, 1)); pond(k, box4(x0 + 20, x1 - 20, 256, 320), G + .12, 0, 0); [bush(k, (x, z), 3.4, G + .12, x + z) for x, z in ((x0 + 10, 262), (x1 - 10, 306), (x0 + 11, 324))]
        [bays(k, a, 344, 5, G + .1, w=9, l=14, sg=-1) for a in (110, 213)]; [arrow(k, x, z, dx, dz, G + .18) for x, z, dx, dz in ((180.5, 318, 0, -1), (30, 184, 1, 0), (338, 184, 1, 0))]
    else:  # косые полосы и клинья газонов
        base(k, "plaza", .96, 2); D = lambda a, b: (184 + (a - b) * .7071, 184 + (a + b) * .7071)
        for j in range(-6, 7):
            b = j * 36; h = 236 - abs(b)
            if h > 40: P = [D(-h, b), D(h, b)]; P = [(min(356, max(12, x)), min(356, max(12, z))) for x, z in P]; band(k, "slabs", P, 4, G + .035, (.55, .74)[j % 2], sc=2)
        for a0, a1, b0, b1, d in ((-126, -30, -104, -76, 14), (26, 102, -104, -76, -14), (-190, -60, -32, -4, 14), (62, 184, -32, -4, -14), (-150, -34, 40, 68, 14), (24, 150, 40, 68, -14), (-96, 60, 112, 138, 10), (-52, 44, -176, -148, 10)):
            P = [D(a0, b0), D(a1, b0), D(a1 + d, b1), D(a0 + d, b1)]; isle(k, P, G + .05, a=45); m = (b0 + b1) / 2; kerb(k, [D(a0 + 22, m), D(a1 - 14, m)], G + .17, .42, 3, m="lawn", t=.62); [bush(k, D(a, m + e), 3, G + .17, a) for a, e in ((a0 + 34, 7), (a1 - 28, -7))]
        pol(k, "slabs", arc(184, 184, 34, n=24), G + .1, .52, sc=2); ring(k, "pave", 184, 184, 18, 31, G + .14, 24, 1.05, .82); pond(k, arc(184, 184, 14, n=16), G + .14, 0, 0); [band(k, "c_silver", [D(a, b), D(c_, b)], .5, G + .1, 1.1) for a, c_, b in ((-150, -40, -54), (40, 160, -54), (-150, -40, 22), (40, 160, 22))]
        for s in "fblr": a, b = {"f": ((184, 368), (184, 340)), "b": ((184, 0), (184, 28)), "l": ((0, 184), (28, 184)), "r": ((368, 184), (340, 184))}[s]; band(k, "asph", [a, b], 14, G + .1, .9, v=(.4, 7.6))
    for j in range(4): crack(k, q.uniform(30, 320), q.uniform(30, 320), q.choice((0, 90)), 20, G + .12, j, .14)

# ---------- река ----------
E = 21.5  # набережная
def bank(k, F, us, par=True, wide=1.):
    """берег: F(x, u) точка плана по расстоянию x от края плитки и длине u вдоль берега; us: где резать вдоль"""
    S = [(0, E, 4, E, "pave", .97, 1), (4, E, 5.6, E, "slabs", .62, 1), (5.6, E, 13.6, E, "plaza", 1., 1), (13.6, E, 15.2, E, "slabs", .62, 1), (15.2, E, 24 - 2.2 * par, E, "pave", .92, 1)]
    if par: S += ([(21.8, E, 21.8, E + 3, "lim", .95, 1)] if len(us) > 5 else [(21.8, E, 21.8, E + .7, "grn", 1.5, 1), (21.8, E + .7, 22.1, E + .7, "grn", 1.6, 1), (22.1, E + .7, 22.1, E + 3, "lim", .95, 1)]) + [(21.6, E + 3, 21.6, E + 3.5, "lim", 1.05, 1), (21.6, E + 3.5, 24.3, E + 3.5, "lim", 1.12, 1), (24.3, E + 3.5, 24.3, E + 3, "lim", 1., 1), (23.9, E + 3, 23.9, E, "lim", .9, 1)]
    y = lambda x: E * (52 - x) / 28
    S += [(23.9, E, 25.4, E, "grn", 1.7, 1), (25.4, E, 25.4, y(25.4) - .1, "grn", 1.4, 1)] + [(a, y(a), b, y(b), m, t, sc) for a, b, m, t, sc in ((25.2, 41.6, "lim", .84, 1.02), (41.6, 44.2, "lim", .56, 1.), (44.2, 46.4, "lawn", .5, 1.), (46.4, 52, "lim", .36, 1.))]
    for xa, ya, xb, yb, m, t, sc in S:
        d = math.hypot(xb - xa, yb - ya)
        for u, v in zip(us, us[1:]):
            (a, c), (b, e) = F(xa, u), F(xb, u); (a2, c2), (b2, e2) = F(xa, v), F(xb, v); mu = (np.array(F(xa + 1, (u + v) / 2)) - F(xa, (u + v) / 2)); n = _u(np.array((mu[0] * (ya - yb), xb - xa, mu[1] * (ya - yb)))); L0, L1 = u * wide / sc, v * wide / sc
            gf(k, m, [(a, ya, c), (b, yb, e), (b2, yb, e2), (a2, ya, c2)], n, t, st=[(L0, 0), (L0, d / sc), (L1, d / sc), (L1, 0)])
def post(k, x, z, y=E, w=2.8, h=4): k.box((x, y + h / 2, z), (w, h, w), "lim", vox=False, skip="du", t=1.02); k.box((x, y + h + .15, z), (w + .5, .35, w + .5), "grn", vox=False, skip="d", t=1.7)
def slope(k, F, u, x0=25, x1=52, w=1.8, h=.5, m="grn", t=1.5):
    """ребро на откосе поперёк берега"""
    y = lambda x: E * (52 - x) / 28; a, b = (np.array((*F(x, u),)) for x in (x0, x1)); k.beam((a[0], y(x0) + h / 2 - .2, a[1]), (b[0], y(x1) + h / 2 - .2, b[1]), w, h, m, vox=False, skip="d", t=t)
def outlet(k, F, u, x=39.5, r=1.9):
    """труба ливнёвки в откосе и потёк под ней"""
    y = lambda x: E * (52 - x) / 28; c = np.array((F(x, u)[0], y(x), F(x, u)[1])); d = np.array((*F(x + 1, u), y(x + 1))) - (*F(x, u), y(x)); d = _u(np.array((d[0], d[2], d[1]))); e = _u(np.cross(d, UP)); n = np.cross(e, d); n = n if n[1] > 0 else -n
    for rr, m, t, o in ((r + .7, "curb", .8, .12), (r, "c_black", .5, .2)): gf(k, m, [c + n * o + (d * math.cos(f) + e * math.sin(f)) * rr for f in np.arange(10) * .6283], n, t, st=[(rr * math.cos(f) + 5, .2 + .7 * (1 + math.sin(f)) / 2) for f in np.arange(10) * .6283])
    gf(k, "asph", [c + n * .08 + e * a + d * b for a, b in ((-1.1, 1.5), (1.1, 1.5), (1.9, 9), (-1.7, 9))], n, .5, st=[(0, 0), (2, 0), (3, 7), (0, 7)])
def silt(k, x0, x1, z0, z1):
    """серый ил: чистый угол листа асфальта, уложенный зеркально"""
    f = lambda v: abs((v / 64) % 2 - 1) * 8
    for a in range(int(x0 // 64), math.ceil(x1 / 64)):
        for b in range(int(z0 // 64), math.ceil(z1 / 64)): X, Z = (max(x0, a * 64), min(x1, a * 64 + 64)), (max(z0, b * 64), min(z1, b * 64 + 64)); gf(k, "asph", [(x, 0, z) for x, z in box4(*X, *Z)], UP, .82, st=[(f(x) + .3, .1 + f(z) * .97) for x, z in box4(*X, *Z)])
def mud(k, c, r, seed, a):
    """наносы на дне вдоль течения: край бледнее середины"""
    m, t = (("dirt", .58), ("sandb", .44), ("asph", .6))[seed % 3]; y = .04 + .07 * (seed % 3)
    for f, m_, t_, d in ((1.2, "asph", .72, 0), (.9, m, t, .035)): spot(k, m_, c, r * f, y + d, seed, t_, e=1.6, a=a, j=.2, sc=2)
def bottom(k, P, seed, n=8, box=None):
    """дно: серый ил, песчаные и тёмные пятна, камни"""
    for Q in P: silt(k, *Q)
    q = random.Random(seed); a, b, c, d = box
    for j in range(n): mud(k, (q.uniform(a, b), q.uniform(c, d)), min(b - a, max(60, d - c) * .7) * q.uniform(.1, .2), j, q.uniform(60, 120))
    [k.blob((q.uniform(a, b), .1, q.uniform(c, d)), (q.uniform(2, 5), q.uniform(1, 2.4), q.uniform(2, 5)), "slabs", j, sub=1, vox=False, t=.6) for j in range(n // 2)]
SIDES = (lambda x, u: (x, u), lambda x, u: (368 - x, u))

@tile(368, 368, 2, H=26, base=21)
def reka(k, i):
    for s, F in enumerate(SIDES):
        st = i == 1 and s == 0; bank(k, F, [0, 164, 204, 368] if st else [0, 368], par=not st)
        if st:  # спуск к воде: ступени и причал
            for a, b in ((0, 164), (204, 368)): k.box((F(23, 0)[0], E + 1.6, (a + b) / 2), (1.8, 3.2, b - a), "lim", vox=False, skip="d", t=.95); k.box((F(23, 0)[0], E + 3.4, (a + b) / 2), (2.6, .4, b - a), "lim", vox=False, skip="d", t=1.1)
            y = lambda x: E * (52 - x) / 28
            for j in range(14): k.box((F(25.6 + 1.3 * j, 0)[0], E - 1.1 * j - 1.1 + .0, 184), (1.32, 2.2, 36), "grn", vox=False, skip="dl", t=1.7 - .03 * j)
            k.box((49, 5.6, 184), (12, 1.2, 56), "lim", vox=False, skip="d", t=1.); k.box((55.1, 5.7, 184), (.5, 1.2, 56.2), "c_wood", vox=False, skip="d", t=.7); [post(k, 53.4, z, 6.2, 1.2, 1.6) for z in (160, 176, 192, 208)]; [k.prism([(z, E), (z + 1.6, E), (z + 1.6, E + .1), (z, E + .1)], 24, 25, "lim", vox=False) for z in (164.4,)]
            for z in (165, 203): k.beam((24.4, E + .9, z), (43.4, 7.1, z), 1.6, 1.8, "lim", vox=False, t=1.)
            [post(k, 23, z) for z in (165, 203)]
        for z in (1.6, 46, 92, 138, 230, 276, 322, 366.4) if i == 0 or not st else (1.6, 55, 110, 258, 312, 366.4): post(k, F(23, z)[0], z)
        [slope(k, F, z) for z in range(23, 368, 46) if not (st and 150 < z < 218)]; [outlet(k, F, z) for z in ((138, 322) if s else (46, 276))]
        for j in range(8):
            if not (st and j in (3, 4)): pit(k, F(9.6, 0)[0], 23 + 46 * j, 1.9, E)
    bottom(k, [(51.5, 316.5, 0, 368)], 7 + i, 5, (90, 278, 56, 312))

@tile(368, 368, 1, H=26, base=21)
def rekau(k, i):
    Fo = lambda x, u: (368 + (368 - x) * math.cos(u), 368 + (368 - x) * math.sin(u)); Fi = lambda x, u: (368 + x * math.cos(u), 368 + x * math.sin(u)); A = [math.pi * (1 + j / 30) for j in range(16)]; B = [math.pi * (1 + j / 10) for j in range(6)]
    bank(k, Fo, A, wide=345); bank(k, Fi, B, wide=24)
    [post(k, *Fo(23, math.pi + a)) for a in (.005, .2618, .5236, .7854, 1.0472, 1.309, 1.566)]; [post(k, *Fi(23, math.pi + a)) for a in (.07, .785, 1.5)]
    [slope(k, Fo, math.pi * (1 + (2 * j + 1) / 30)) for j in range(7)]; [slope(k, Fi, math.pi + a) for a in (.4, 1.17)]; [outlet(k, lambda x, u: Fo(x + .35, u), math.pi * (1 + a / 30)) for a in (4.5, 10.5)]
    silt(k, 52, 368, 52, 368)
    q = random.Random(5); [mud(k, Fi(R_, math.pi + f), d, j, a) for j, (R_, f, d, a) in enumerate(((150, .24, 15, 75), (250, .62, 20, 50), (170, 1.2, 16, 18)))]; [k.blob((*(lambda p: (p[0], .1, p[1]))(Fi(q.uniform(70, 300), math.pi + .1 + .18 * j)),), (4, 2, 4), "slabs", j, sub=1, vox=False, t=.6) for j in (2, 5)]
    # берег за дугой: сквер в углу
    P = [Fo(0, u) for u in A]; W = [(14, 14), (14, 210), *[(368 + 392 * math.cos(u), 368 + 392 * math.sin(u)) for u in A[5:11]], (210, 14)]; rc(k, "pave", 0, 14, 14, 210, E, .97); rc(k, "pave", 0, 210, 0, 14, E, .97); Q = W[2:-1]; [pol(k, "pave", [a, b, d, c], E, .97, sc=2) for a, b, c, d in zip(P[5:10], P[6:11], Q, Q[1:])]
    for f in (lambda p: p, lambda p: (p[1], p[0])): L = [(14, 210), Q[0], *P[5::-1]]; [pol(k, "pave", [f((0, 210)), f(a), f(b)], E, .97, sc=2) for a, b in zip(L, L[1:])]
    star(k, "lawn", (40, 40), W, E + .1, 1.02, sc=2); kerb(k, W[::-1] if not ccw(W) else W, E, .46, .7, closed=True)
    band(k, "plaza", [(3, 3), (92, 92)], 9, E + .16, 1.); pol(k, "plaza", arc(48, 48, 17, n=16), E + .2, 1.); bed(k, 48, 48, 8, E + .2, 2); [bush(k, p, 3.4, E + .1, p[0]) for p in ((28, 130), (130, 28), (60, 94), (96, 58))]; [spot(k, "dirt", p, 5, E + .14, p[0], .95) for p in ((22, 152), (146, 21))]

def under(k, D):
    """русло под мостом: без парапета, тёмные подпорные стенки"""
    for s, F in enumerate(SIDES): bank(k, F, [0, D], par=False); [slope(k, F, z) for z in (2, D / 2, D - 2)]; outlet(k, F, D * (.3 + .4 * s)); [ln(k, F(20 + 1.3 * j, 0), F(20 + 1.3 * j, D), .5, E + .06, "c_yellow", .8) for j in (0, 1)]; [crack(k, F(12, 0)[0], z, 70, 16, E + .06, z) for z in (8, D * .55)]
    bottom(k, [(51.5, 316.5, 0, D)], D, 6, (90, 278, D * .35, D * .65))
@tile(368, 80, 1, H=26, base=21)
def rekag(k, i): under(k, 80)
@tile(368, 128, 1, H=26, base=21)
def rekagb(k, i): under(k, 128)
