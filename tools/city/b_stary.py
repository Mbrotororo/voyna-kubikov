"""Исторический центр: stal (дом 7 этажей), ugst (угловой дом с башней), osob (особняк).
Дом задаётся контуром из точек (x, z): идём так, чтобы улица была снаружи, а внутренность дома позади. Wal стена между двумя точками под любым углом, mold тяга или карниз по контуру, loft скат между двумя контурами, lathe точёная деталь."""
from ckit import *


# ================= общие приёмы =================
class Wal(Side):
    """стена от точки a до точки b (x, z) под любым углом, a слева, если смотреть снаружи. Свои координаты как у Side: u вдоль, y вверх, d наружу"""
    def __init__(s, k, a, b, oy=32):
        a, b = np.array(a, float), np.array(b, float); s.k, s.oy, s.o = k, oy, a; s.L = float(np.linalg.norm(b - a)); s.U = np.round((b - a) / s.L, 9); s.N = np.array((-s.U[1], s.U[0])); s.a, s.b = a, b
        s.n = np.array((s.N[0], 0, s.N[1]), float); s.u3 = np.array((s.U[0], 0, s.U[1]), float); s.M = np.stack([s.u3, (0, 1., 0), s.n], 1); s.ax = np.abs(s.U).min() < 1e-6
    def box(s, u0, u1, y0, y1, d0, d1, m, skip="", t=1., **q): s.k.box(s.at((u0 + u1) / 2, (y0 + y1) / 2, (d0 + d1) / 2), (u1 - u0, y1 - y0, d1 - d0), m, r=s.M, skip=skip, t=t, **q)
    def dec(s, u0, u1, *a, skip="b", **q):
        """украшение без кубиков, длинное сразу режется по кускам модели"""
        if u1 - u0 > 9 and s.ax:
            i = 0 if abs(s.U[0]) > .5 else 2; e = [u0] + sorted(c for c in ((g - s.o[i // 2]) * s.U[i // 2] for g in range(32, 130, 32)) if u0 + 1.2 < c < u1 - 1.2) + [u1]
            for j, (a0, a1) in enumerate(zip(e, e[1:])): s.box(a0, a1, *a, skip=skip + "l" * (j > 0) + "r" * (j < len(e) - 2), vox=False, **q)
        else: s.box(u0, u1, *a, skip=skip, vox=False, **q)
    def fill(s, u0, u1, y0, y1, d0, d1, vox):
        if s.ax: return super().fill(u0, u1, y0, y1, d0, d1, vox)
        h = np.array((u1 - u0, y1 - y0, max(d1 - d0, 1.5 if vox == 7 else 0))) / 2; s.k.fill(s.at((u0 + u1) / 2, (y0 + y1) / 2, d0 + h[2]), h, s.M, vox)
    def quad(s, u0, u1, y0, y1, d, m, t=1., ou=0., back=False):
        c = {"stucco": 1.1, "facing": 1.375}.get(SKIN.get(m))
        if u1 - u0 < .02 or y1 - y0 < .02: return
        if not c: R_ = [(u0, y0), (u1, y0), (u1, y1), (u0, y1)][::-1 if back else 1]; return gf(s.k, m, [s.at(u, y, d) for u, y in R_], -s.n if back else s.n, t, [(u - ou, s.oy - y) for u, y in R_])
        if back: R_ = [(u0, y0), (u0, y1), (u1, y1), (u1, y0)]; return gf(s.k, m, [s.at(u, y, d) for u, y in R_], -s.n, t, [(u / 2, 9.8 * (y1 - y) / (y1 - y0)) for u, y in R_])  # внутри хватает одной растянутой полосы
        for f in range(math.floor((y0 - s.oy) / 11 + 1e-4), math.ceil((y1 - s.oy) / 11 - 1e-4)):  # рисунок штукатурки и кирпича ровно на этаж (граней меньше) и на каждом этаже сдвинут: пятна не встают столбиком
            g = s.oy + f * 11; a, b = max(y0, g), min(y1, g + 11); o = f * 11.3 + s.o[0] * .7 + s.o[1] * .3; R_ = [(u0, a), (u1, a), (u1, b), (u0, b)][::-1 if back else 1]
            gf(s.k, m, [s.at(u, y, d) for u, y in R_], -s.n if back else s.n, t, st=[((u + o) / c, (g + 11 - y) / c) for u, y in R_])
    def fc(s, P, n, m, t=1.): s.k.face(m, [s.at(*p) for p in P], s.M @ nrm(np.array(n, float)), t)
    def poly(s, Q, d0, d1, m, t=1., skip=()):
        """выпуклый многоугольник [(u, y)] против часовой, толщиной d0..d1: лицо и рёбра (skip номера рёбер без граней)"""
        s.fc([(u, y, d1) for u, y in Q], (0, 0, 1), m, t)
        for i, ((a, b), (c, d)) in enumerate(zip(Q, Q[1:] + Q[:1])):
            if i not in skip: s.fc([(a, b, d0), (c, d, d0), (c, d, d1), (a, b, d1)], (d - b, a - c, 0), m, t)
    def p2(s, u, d=0.): q = s.at(u, 0, d); return (q[0], q[2])


def gf(k, m, P, n, t, st=None):
    """большая грань, заранее разрезанная по кускам модели: иначе каждый треугольник режется отдельно и граней выходит вдвое больше"""
    F = [[(np.array(p, float), np.array(q, float)) for p, q in zip(P, st or [(0, 0)] * len(P))]]
    for a in range(3):
        for c in range(k.grid, (k.W, k.H, k.D)[a], k.grid):
            o = []
            for f in F:
                d = [p[a] - c for p, _ in f]
                if min(d) > -1.2 or max(d) < 1.2: o.append(f)
                else: o += [_clip(f, lambda q: q[0][a], c, g) for g in (1, -1)]
            F = o
    for f in F: len(f) > 2 and k.face(m, [p for p, _ in f], n, t, st=[tuple(q) for _, q in f] if st else None)
from ckit import _clip
def nrm(v): return v / (np.linalg.norm(v) or 1)
def sides(k, pts, oy=32): return [Wal(k, a, b, oy) for a, b in zip(pts, pts[1:] + pts[:1])]
def cs(u0, u1, n, w): p = (u1 - u0) / n; return [(u0 + (i + .5) * p - w / 2, u0 + (i + .5) * p + w / 2) for i in range(n)]


def inside(poly, X, Z):
    o = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
        if abs(d - b) > 1e-9: o ^= ((b > Z) != (d > Z)) & (X < (c - a) * (Z - b) / (d - b) + a)
    return o
def layer(k, poly, y0, y1, vox, shell=None):
    """кубики: слой в форме многоугольника [(x, z)], сплошной или кольцом шириной shell"""
    z, x = np.mgrid[0:k.D, 0:k.W] + .5; x = x + .0013; z = z + .0017; on = inside(poly, x, z)
    if shell:
        e = np.full(x.shape, 1e9)
        for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]): l = (c - a) ** 2 + (d - b) ** 2; q = np.clip(((x - a) * (c - a) + (z - b) * (d - b)) / l, 0, 1) if l > 1e-9 else 0; e = np.minimum(e, np.hypot(x - a - q * (c - a), z - b - q * (d - b)))
        on &= e < shell
    a, b = max(0, int(math.floor(y0 + .001))), min(k.H, int(math.ceil(y1 - .001))); k.v[a:b][:, on] = vox
def slab(k, poly, y, m="floor", under="c_white", sc=2., vox=True):
    """перекрытие в форме выпуклого многоугольника"""
    vox and layer(k, poly, y - 1, y, 3); gf(k, m, [(x, y, z) for x, z in poly], np.array((0, 1., 0)), 1., [(x / sc, z / sc) for x, z in poly]); under and gf(k, under, [(x, y - 1, z) for x, z in poly[::-1]], np.array((0, -1., 0)), .8)
def ngon(cx, cz, r, n, ph=0.): return [(cx + r * math.sin(6.28319 * (i + ph) / n), cz + r * math.cos(6.28319 * (i + ph) / n)) for i in range(n)]


def mold(k, path, prof, m, closed=True, vox=False, t=1., cap=False):
    """тяга: профиль [(наружу, y)] снизу вверх, протянутый по контуру с чистыми углами"""
    P = [np.array(p, float) for p in path]; n = len(P); g = n if closed else n - 1; D = [P[(i + 1) % n] - P[i] for i in range(g)]; L = [np.linalg.norm(d) for d in D]; N = [np.array((-d[1], d[0])) / l for d, l in zip(D, L)]; s0 = 0.
    E = [(lambda a, b: (a + b) / (1 + a @ b))(N[i - 1] if closed or i else N[0], N[i % g] if closed or i < g else N[-1]) for i in range(n)]
    for i in range(g):
        j = (i + 1) % n; v = 0.
        for (d0, y0), (d1, y1) in zip(prof, prof[1:]):
            l = math.hypot(d1 - d0, y1 - y0); q = [(P[i] + E[i] * d0, y0), (P[j] + E[j] * d0, y0), (P[j] + E[j] * d1, y1), (P[i] + E[i] * d1, y1)]; h = (y1 - y0) / l
            gf(k, m, [(p[0], y, p[1]) for p, y in q], np.array((N[i][0] * h, -(d1 - d0) / l, N[i][1] * h)), t, st=[(s0, -v), (s0 + L[i], -v), (s0 + L[i], -v - l), (s0, -v - l)]); v += l
        for c, e, g in ((0, 0, -1), (g - 1, n - 1, 1)) if cap and i == 0 else (): u = D[c] / L[c] * g; k.face(m, [(P[e][0] + E[e][0] * d, y, P[e][1] + E[e][1] * d) for d, y in prof], np.array((u[0], 0, u[1])), t)
        big = [y for d, y in prof if d >= .9]
        if vox and big: w = Wal(k, P[i], P[j]); e = round(max(d for d, _ in prof)); w.fill(-e if closed else 0, L[i] + (e if closed else 0), math.floor(min(big)), math.ceil(max(big) - .3), 0, e, MAT[m][2])
        s0 += L[i]


def loft(k, A, B, ya, yb, m, sc=1., t=1., vox=True, closed=True, faces=None):
    """скаты от контура A на высоте ya до контура B на высоте yb (точек поровну). sc: во сколько раз крупнее рисунок. faces: только эти стороны"""
    n = len(A); s0 = 0.
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; q = [np.array((A[i][0], ya, A[i][1])), np.array((A[j][0], ya, A[j][1])), np.array((B[j][0], yb, B[j][1])), np.array((B[i][0], yb, B[i][1]))]; e = q[1] - q[0]; L = np.linalg.norm(e); e = e / L if L > 1e-6 else nrm(q[2] - q[3]); N = nrm(np.cross(q[1] - q[0], q[3] - q[0]) + np.cross(q[2] - q[1], q[3] - q[1])); f = np.cross(N, e)
        if faces is None or i in faces: k.face(m, q, N, t, st=[((p - q[0]) @ e / sc + s0, -((p - q[0]) @ f) / sc) for p in q])
        s0 += L / sc
    if vox and closed:
        H = max(1, int(round(yb - ya)))
        go = max(abs((B[i][0] - A[i][0]) * u[0] + (B[i][1] - A[i][1]) * u[1]) for i in range(n) for u in ((1, 0), (0, 1))) / H
        for h in range(H): f = (h + .5) / H; layer(k, [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in zip(A, B)], ya + h, ya + h + 1, MAT[m][2], max(1.6, go + 1.2))
def inset(pts, d):
    """контур, сдвинутый внутрь на d"""
    P = [np.array(p, float) for p in pts]; n = len(P); N = [(lambda q: np.array((-q[1], q[0])) / np.linalg.norm(q))(P[(i + 1) % n] - P[i]) for i in range(n)]; return [tuple(P[i] - (N[i - 1] + N[i]) / (1 + N[i - 1] @ N[i]) * d) for i in range(n)]


def lathe(k, cx, cz, prof, n, m, vox=True, t=1., soft=False, ph=.5, sc=1., m2=None):
    """точёная деталь: профиль [(радиус, y)] снизу вверх, n граней. soft: гладко и по высоте (купол). m2: второй материал через грань"""
    G = []
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]): l = math.hypot(r1 - r0, y1 - y0) or 1; G.append(((y1 - y0) / l, -(r1 - r0) / l, l))
    ring = [(math.cos(6.28319 * (i + ph) / n), math.sin(6.28319 * (i + ph) / n)) for i in range(n + 1)]; R_ = max(r for r, _ in prof); v = 0.
    for j, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        a, b, l = G[j]; e0 = nrm(np.array(G[j][:2]) + (G[j - 1][:2] if j else G[j][:2])) if soft else (a, b); e1 = nrm(np.array(G[j][:2]) + (G[j + 1][:2] if j < len(G) - 1 else G[j][:2])) if soft else (a, b)
        for i in range(n):
            (c0, s0), (c1, s1) = ring[i], ring[i + 1]; w = 6.283 * R_ / n
            k.face(m2 if m2 and i % 2 else m, [(cx + c0 * r0, y0, cz + s0 * r0), (cx + c0 * r1, y1, cz + s0 * r1), (cx + c1 * r1, y1, cz + s1 * r1), (cx + c1 * r0, y0, cz + s1 * r0)], [np.array((c * e[0], e[1], s * e[0])) for c, s, e in ((c0, s0, e0), (c0, s0, e1), (c1, s1, e1), (c1, s1, e0))], t, st=[(i * w / sc, -v / sc), (i * w / sc, -(v + l) / sc), ((i + 1) * w / sc, -(v + l) / sc), ((i + 1) * w / sc, -v / sc)])
        v += l
    if vox:
        z, x = np.mgrid[0:k.D, 0:k.W] + .5; q = np.hypot(x - cx, z - cz)
        for y in range(max(0, math.floor(prof[0][1])), min(k.H, math.ceil(prof[-1][1]))): r = np.interp(y + .5, [p[1] for p in prof], [p[0] for p in prof]); k.v[y][q <= max(r, .75)] = MAT[m][2]


# ---- стены, окна, детали ----
def wall(w, u0, u1, y0, y1, m, ops=(), th=2, inner="inw", deep=.8, rev=None, t=1., ext=0., bot=False):
    """стена с любыми проёмами [(u от, до, y от, до, картинка)]; картинка None: сквозной проём, "a|b": несколько картинок рядом. ext: насколько откос выступает наружу (до лица наличника или руста), bot: рисовать ли нижний откос (обычно его закрывает подоконный камень)"""
    k = w.k; w.fill(u0, u1, y0, y1, -th, 0, MAT[m][2]); ops = [o for o in ops if o[0] >= u0 - .01 and o[1] <= u1 + .01 and o[2] >= y0 - .01 and o[3] <= y1 + .01]; X = sorted({round(q, 3) for q in [u0, u1] + [e for o in ops for e in o[:2]]}); rev = rev or m
    for back in (False, True)[:2 if inner else 1]:
        S = []
        for p, q in zip(X, X[1:]):
            L = sorted((o[2], o[3]) for o in ops if o[0] <= p + .01 and o[1] >= q - .01 and (not back or o[4] is None))
            if S and S[-1][2] == L: S[-1][1] = q
            else: S.append([p, q, L])
        for p, q, L in S:
            g = y0
            for c, d in L + [(y1, y1)]: w.quad(p, q, g, c, -th if back else 0, inner if back else m, .9 if back else t, back=back); g = d
    for a, b, c, d, p in ops:
        w.fill(a, b, c, d, -th, 0, 0); e = -deep if p else -th; x = ext if p else 0
        if p: w.fill(a, b, c, d, -th, 1 - th, 7); N = p.split("|"); [w.pic(a + (b - a) * n / len(N), a + (b - a) * (n + 1) / len(N), c, d, e, g) for n, g in enumerate(N)]
        for P, n in (([(a, c, x), (a, c, e), (a, d, e), (a, d, x)], (1, 0, 0)), ([(b, c, e), (b, c, x), (b, d, x), (b, d, e)], (-1, 0, 0)), ([(a, d, e), (b, d, e), (b, d, x), (a, d, x)], (0, -1, 0)), ([(a, c, x), (b, c, x), (b, c, e), (a, c, e)], (0, 1, 0)))[:4 if bot or p is None and c > y0 + .1 else 3]: w.fc(P, n, rev, .92)


def course(w, u0, u1, y0, y1, d, m, ops=(), skip="bdlr", t=1.):
    """полоса камня, прерванная проёмами"""
    e = u0
    for a, b in sorted((o[0], o[1]) for o in ops if o[2] < y1 - .05 and o[3] > y0 + .05) + [(u1, u1)]:
        if a - e > .1: w.dec(e, a, y0, y1, 0, d, m, skip=skip, t=t)
        e = max(e, b)
def rust(w, u0, u1, y0, y1, m, ops=(), n=5, gap=.35, d=.45, t=1.):
    """руст: n рядов камня с глубокими швами"""
    h = (y1 - y0) / n; [course(w, u0, u1, y0 + j * h + gap / 2, y0 + (j + 1) * h - gap / 2, d, m, ops, t=t * (1.03 if j % 2 else .98)) for j in range(n)]
def quoin(w, u, y0, y1, m, s=1, d=.4, h=2.9, a=3.4, b=2.2, t=1.):
    """угловые камни: s = 1 у левого края стены, -1 у правого"""
    n = int((y1 - y0) / (h + .3)); h = (y1 - y0) / n - .3
    for j in range(n): e = a if j % 2 else b; q = sorted((u - s * d, u + s * e)); w.dec(*q, y0 + j * (h + .3) + .15, y0 + j * (h + .3) + .15 + h, 0, d, m, skip="bdu" + ("l" if s > 0 else "r"), t=t)
CORN = lambda y: [(0, y - 2.8), (.9, y - 1.9), (.9, y - .8), (2.6, y - .4), (2.6, y + .5), (3.1, y + 1.2), (0, y + 1.5)]  # венчающий карниз
def dent(w, u0, u1, y0, y1, d0, d1, m, step=1.8, wd=.9, t=1.):
    """сухарики"""
    n = max(1, int(round((u1 - u0) / step))); p = (u1 - u0) / n
    for j in range(n): c = u0 + (j + .5) * p; w.dec(c - wd / 2, c + wd / 2, y0, y1, d0, d1, m, skip="bu", t=t)
def key(w, u, y0, y1, m, d=.7, w0=.5, w1=.85): w.poly([(u - w0, y0), (u + w0, y0), (u + w1, y1), (u - w1, y1)], 0, d, m, skip=(2,))
def case(w, a, b, c, d, m, st="case", wd=.7, th=.4, rich=False, deep=.8):
    """отделка окна: sill подоконный камень, case наличник, sand прямой сандрик, tri треугольный, key замковый камень, ear с ушами. rich: с торцами, для нижних этажей. Откос стены должен выступать на th (ext)"""
    sk = "b" if rich else "blr"; w.dec(a - .3 - wd, b + .3 + wd, c - .5, c, -deep, .85, m, skip=sk) if rich else w.dec(a - .3 - wd, b + .3 + wd, c - .5, c, 0, .8, m, skip="blr")
    if st == "sill": return
    if st == "key": key(w, (a + b) / 2, d - .1, d + 1.7, m); return
    e = .35 if st == "ear" else 0; w.quad(a - wd, a, c, d, th, m); w.quad(b, b + wd, c, d, th, m); w.quad(a - wd - e, b + wd + e, d, d + wd, th + e * .3, m); y = d + wd; p, q = a - wd - .5, b + wd + .5
    if rich: w.fc([(a - wd, c, 0), (a - wd, c, th), (a - wd, y, th), (a - wd, y, 0)], (-1, 0, 0), m); w.fc([(b + wd, c, th), (b + wd, c, 0), (b + wd, y, 0), (b + wd, y, th)], (1, 0, 0), m)
    if st in ("sand", "tri"): w.dec(p, q, y + .3, y + .8, 0, 1.15, m, skip=sk)
    if st == "tri": w.poly([(p, y + .8), (q, y + .8), ((p + q) / 2, y + 2.5)], 0, .95, m, skip=(0,))
def arch(w, a, b, y, top, m, deep=.8, n=8, ring=None, th=.4, wd=.8):
    """полукруглый верх прямоугольного проёма a..b: углы над дугой, свод, снаружи кольцо ring. y пята дуги, top верх проёма"""
    c, r, h = (a + b) / 2, (b - a) / 2, top - y; P = [(c - math.cos(math.pi * i / n) * r, y + math.sin(math.pi * i / n) * h) for i in range(n + 1)]; o = lambda i, e: (c - math.cos(math.pi * i / n) * (r + e), y + math.sin(math.pi * i / n) * (h + e))
    for i in range(n):
        (p, q), (e, f) = P[i], P[i + 1]; g = (a, top) if i < n / 2 else (b, top); w.fc([(p, q, 0), (e, f, 0), (*g, 0)], (0, 0, 1), m); w.fc([(p, q, 0), (p, q, -deep), (e, f, -deep), (e, f, 0)], (c - (p + e) / 2, y - (q + f) / 2, 0), m, .9)
        if ring: s, t = o(i, wd), o(i + 1, wd); w.fc([(p, q, th), (e, f, th), (*t, th), (*s, th)], (0, 0, 1), ring); w.fc([(*s, 0), (*t, 0), (*t, th), (*s, th)], (s[0] + t[0] - 2 * c, s[1] + t[1] - 2 * y, 0), ring); w.fc([(p, q, 0), (e, f, 0), (e, f, th), (p, q, th)], (c - (p + e) / 2, y - (q + f) / 2, 0), ring)


def pil(w, u, y0, y1, m, wd=2.2, d=.8, cap=1.6, base=1.):
    """пилястра с базой и капителью"""
    w.dec(u - wd / 2, u + wd / 2, y0 + base, y1 - cap, 0, d, m, skip="bud"); w.dec(u - wd / 2 - .35, u + wd / 2 + .35, y0, y0 + base, 0, d + .35, m, skip="bd")
    w.dec(u - wd / 2 - .2, u + wd / 2 + .2, y1 - cap, y1 - cap + .35, 0, d + .2, m); w.dec(u - wd / 2 - .1, u + wd / 2 + .1, y1 - cap + .35, y1 - .5, 0, d + .1, m, skip="bud"); w.dec(u - wd / 2 - .5, u + wd / 2 + .5, y1 - .5, y1, 0, d + .5, m, skip="bu")
def col(k, x, z, y0, y1, m, r=1.3, n=10, t=1.):
    """колонна: плинт, база, ствол с утонением, капитель"""
    k.box((x, y0 + .4, z), (r * 2.9, .8, r * 2.9), m, t=t, skip="d"); lathe(k, x, z, [(r * 1.3, y0 + .8), (r * 1.3, y0 + 1.2), (r * 1.02, y0 + 1.6), (r, y0 + (y1 - y0) * .35), (r * .86, y1 - 1.9), (r * 1.25, y1 - 1.1)], n, m, t=t); k.box((x, y1 - .8, z), (r * 2.7, .6, r * 2.7), m, t=t, vox=False); k.box((x, y1 - .25, z), (r * 3.1, .5, r * 3.1), m, t=t, skip="u")


def rail(k, path, y, h, kind, m, step=1.25, closed=False, post=0, vox=True, fine=True):
    """ограждение по ломаной: bal балясины, iron ковка, wall глухое. post: ширина тумб в вершинах"""
    n = len(path)
    for i in range(n if closed else n - 1):
        w = Wal(k, path[i], path[(i + 1) % n]); L = w.L; e = post / 2
        if vox: w.fill(0, L, math.floor(y), math.floor(y + h), -1, 0, MAT[m][2])
        if kind == "iron":
            w.dec(0, L, y + h - .24, y + h, -.14, .1, m, skip="lrd"); [w.quad(0, L, a, a + .13, g, m, back=g < 0) for a in (y + h * .74, y + .25) for g in (.03, -.09)]
            q = max(1, int(L / step))
            for j in range(q + 1): u = min(max(L * j / q, .06), L - .06); [w.quad(u - .07, u + .07, y, y + h - .2, g, m, back=g < 0) for g in (.02, -.08)]
            for j in range(0, q, 2): u = L * (j + .5) / q; a, b, c = y + h * .74, y + .4, L / q * .42; [w.fc([(u - c, (a + b) / 2, g), (u, b + .1, g), (u + c, (a + b) / 2, g), (u, a - .1, g)], (0, 0, 1 if g > 0 else -1), m) for g in (.03, -.09)]
            continue
        if kind == "wall": w.dec(0, L, y, y + h - .35, -.7, 0, m, skip="ud"); w.dec(-.1, L + .1, y + h - .35, y + h, -.9, .2, m, skip=""); continue
        w.dec(0, L, y + h - .5, y + h, -.75, .15, m, skip="lr"); w.dec(0, L, y, y + .4, -.65, .05, m, skip="lrd"); q = max(1, int((L - post) / step))
        for j in range(q):
            x, z = w.p2(e + (L - post) * (j + .5) / q, -.3)
            lathe(k, x, z, [(.2, y + .4), (.4, y + .4 + (h - .9) * .35), (.17, y + h - .5)] if fine else [(.36, y + .4), (.22, y + h - .5)], 4, m, vox=False, ph=.5 if w.ax else 0)
    if post: [k.box((x, y + h / 2 + .15, z), (post, h + .3, post), m, skip="d", t=1., vox=False) for x, z in path]


def balk(w, uc, wd, y, dep, kind, m, rm, h=3.4, step=0, fine=True):
    """балкон: плита с профилем, два кронштейна, ограждение"""
    a, b = uc - wd / 2, uc + wd / 2; w.fill(a, b, y - 1, y, 0, dep, MAT[m][2]); P = [w.p2(a), w.p2(a, dep), w.p2(b, dep), w.p2(b)]; w.k.face(m, [(x, y, z) for x, z in P[::1]], np.array((0, 1., 0)), 1.); w.k.face(m, [(x, y - 1.1, z) for x, z in P], np.array((0, -1., 0)), .85)
    mold(w.k, P, [(0, y - 1.1), (.05, y - .4), (.3, y - .4), (.3, y)], m, closed=False)
    for u in (a + 1.1, b - 1.1) + ((uc,) if wd > 14 else ()): w.poly2(u, .8, [(0, y - 4), (.8, y - 3.6), (dep * .8, y - 1.5), (dep * .8, y - 1.1)], m)
    rail(w.k, [w.p2(a + .2), w.p2(a + .2, dep - .1), w.p2(b - .2, dep - .1), w.p2(b - .2)], y, h, kind, rm, step=step or (2.1 if kind == "iron" and not fine else 1.8 if kind == "iron" else 1.6 if not fine else 1.3), fine=fine)
def _poly2(s, u, wd, Q, m, t=1.):
    """кронштейн: профиль [(наружу, y)] снизу вверх, ширина wd вдоль стены"""
    for g in (-1, 1): s.fc([(u + g * wd / 2, y, d) for d, y in Q], (g, 0, 0), m, t)
    for (d0, y0), (d1, y1) in zip(Q, Q[1:]):
        if abs(y1 - y0) + abs(d1 - d0) > .05 and not (d1 < d0 and y1 == y0): s.fc([(u - wd / 2, y0, d0), (u + wd / 2, y0, d0), (u + wd / 2, y1, d1), (u - wd / 2, y1, d1)], (0, d0 - d1, y1 - y0), m, t)
Wal.poly2 = _poly2


def erker(k, w, uc, wd, dep, fl, m, tr, pics, cap="slope", cut=.85, roof="rbd", ww=5.4, base=None):
    """эркер: гранёный выступ по этажам fl (уровни полов и верх). cap: slope скат, bal или iron балкон наверху. base: материал цоколя, если эркер стоит на земле"""
    e = lambda d, s=0.: [w.p2(uc - wd / 2 + s), w.p2(uc - wd / 2 + s + d * cut, d), w.p2(uc + wd / 2 - s - d * cut, d), w.p2(uc + wd / 2 - s)]; P = e(dep); y0, y1 = fl[0], fl[-1]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        q = Wal(k, a, b, w.oy); o = []
        for j, y in enumerate(fl[:-1]): c = min(ww if i == 1 else 2.6, q.L - 1.4); o.append((q.L / 2 - c / 2, q.L / 2 + c / 2, y + 2.4, y + min(9.3, fl[j + 1] - y - 1.1), pics(i + 3, j)))
        wall(q, 0, q.L, y0 - 1, y1, m, o, rev=tr, ext=.3 if i == 1 else 0, bot=i != 1)
        for z in o: i == 1 and (case(q, *z[:4], tr, "case", wd=.5, th=.3), q.quad(z[0] - .2, z[1] + .2, z[2] - 2.1, z[2] - .8, .15, tr))
    for y in fl: w.fill(uc - wd / 2 + 1.5, uc + wd / 2 - 1.5, y - 1, y, -2, dep - 1, 3)
    for y in fl[:-1]: k.face("c_wood", [(x, y, z) for x, z in P], np.array((0, 1., 0)), .8)
    for y in fl[1:-1]: mold(k, P, [(0, y - .7), (.35, y - .5), (.35, y), (0, y + .1)], tr, closed=False)
    if base: mold(k, P, [(.6, 0), (.6, y0 - .5), (.95, y0 - .5), (.95, y0 + .1), (0, y0 + .3)], base, closed=False); layer(k, P, 0, y0, MAT[base][2])
    else:
        S = [(.3, 1.6, y0 - 3), (dep * .55, .9, y0 - 2.3), (dep + .3, -.2, y0 - 1.5), (dep + .3, -.2, y0 - .9)]
        for (d0, s0, a), (d1, s1, b) in zip(S, S[1:]): loft(k, e(d0, s0), e(d1, s1), a, b, tr, vox=False, closed=False)
        w.fill(uc - wd / 2 + 2, uc + wd / 2 - 2, y0 - 3, y0 - 1, 0, dep - 1, MAT[tr][2]); k.face(tr, [(x, y0 - .9, z) for x, z in e(dep + .3, -.2)], np.array((0, 1., 0)), 1.)
        [w.poly2(uc + g * 4.7, 1.1, [(0, y0 - 5.4), (.9, y0 - 5), (1.5, y0 - 3.6), (dep * .75, y0 - 2.2), (dep * .75, y0 - 1.6)], tr) for g in (-1, 1)]
    if cap == "slope": mold(k, P, [(0, y1), (.8, y1 + .3), (.8, y1 + .9), (0, y1 + 1)], tr, closed=False); loft(k, e(dep + .5, -.3), e(.1, 1.5), y1 + .9, y1 + 5.2, roof, sc=3, vox=False, closed=False)
    else: mold(k, P, [(0, y1 - .9), (.6, y1 - .5), (.6, y1), (0, y1)], tr, closed=False); k.face("slabs", [(x, y1 + .02, z) for x, z in P], np.array((0, 1., 0)), 1.); rail(k, P, y1, 3.3, cap, tr if cap != "iron" else "c_dark", step=1.6, fine=False)


# ---- первый этаж ----
# вырезы из листа витрин: товар под стать вывеске, без нарисованных маркиз (маркизы у нас объёмные)
PIC.update({"shop_food": ("csign", 0, 1.8, 16, 7.2), "shop_food2": ("csign", 0, 1.8, 10.6, 7.2), "shop_food1": ("csign", 10.7, 1.8, 5.3, 7.2), "shop_cafe": ("csign", 0, 10.8, 16, 7.2), "shop_cafe2": ("csign", 5.35, 10.8, 10.6, 7.2), "shop_cafe1": ("csign", 0, 10.8, 5.3, 7.2), "shop_med": ("csign", 21.35, 0, 5.3, 9), "shop_lib": ("csign", 21.4, 9, 5.2, 9)})
def shp(sg, b):
    """витрина шириной b под вывеску sg"""
    n = 1 if b < 6.5 else 2 if b < 10 else 3
    return {"sg_food": ("shop_food1", "shop_food2", "shop_food"), "sg_cafe": ("shop_cafe1", "shop_cafe2", "shop_cafe"), "sg_bank": ("wtallb", "wdark", "wdark|wdark")}[sg][n - 1] if sg in ("sg_food", "sg_cafe", "sg_bank") else "|".join(["shop_med" if sg == "sg_pharm" else "shop_lib"] * n)
def sign(w, u, y, name, wd, lamps=True, m="c_dark"):
    h = {"sg_food": .25, "sg_metro": .5, "sg_cine": .375, "sg_bank": .375}.get(name, .3) * wd; w.dec(u - wd / 2 - .15, u + wd / 2 + .15, y - .15, y + h + .15, .3, 1.15, m, skip=""); w.pic(u - wd / 2, u + wd / 2, y, y + h, 1.2, name)
    if lamps:
        for q in (0,): v = u + q * wd; w.dec(v - .1, v + .1, y + h + .45, y + h + .6, .4, 2.1, m, skip="bfd"); w.dec(v - .45, v + .45, y + h + .3, y + h + .6, 1.9, 2.6, m, skip="d"); w.fc([(v - .4, y + h + .29, 1.95), (v + .4, y + h + .29, 1.95), (v + .4, y + h + .29, 2.55), (v - .4, y + h + .29, 2.55)], (0, -1, 0), "lampY")
def awn(w, a, b, y, dep, drop, c1, c2="c_white", n=None):
    """полосатая маркиза"""
    n = n or max(3, int((b - a) / 1.9)); p = (b - a) / n; N = nrm(np.array((0, dep, drop)))
    for i in range(n): u, m = a + i * p, c2 if i % 2 else c1; w.fc([(u, y - drop, dep), (u + p, y - drop, dep), (u + p, y, .5), (u, y, .5)], N, m); w.fc([(u, y - drop - .9, dep), (u + p, y - drop - .9, dep), (u + p, y - drop, dep), (u, y - drop, dep)], (0, 0, 1), m)
    w.fc([(a, y - drop - .1, dep - .1), (b, y - drop - .1, dep - .1), (b, y - .1, .5), (a, y - .1, .5)], -N, c2, .7); w.fc([(a, y - drop - .9, dep - .06), (b, y - drop - .9, dep - .06), (b, y - drop, dep - .06), (a, y - drop, dep - .06)], (0, 0, -1), c2, .7)
    for u, g in ((a, -1), (b, 1)): w.fc([(u, y - drop, dep), (u, y - drop, .5), (u, y, .5)], (g, 0, 0), c1)
def leaf(k, p, q, y0, y1, pic):
    """распахнутая створка от петли p до края q (x, z)"""
    w = Wal(k, p, q); w.pic(0, w.L, y0, y1, .12, pic); w.box(0, w.L, y0, y1, -.12, .11, "c_dark", skip="fbd", vox=False); v = Wal(k, q, p); v.pic(0, v.L, y0, y1, .12, pic)
def dver(w, a, b, y, h, m, pic="door1", two=True, por="flat", lamp=True, step=1.2, wd=1.1, can="c_dark"):
    """парадный вход в проёме a..b: портал, распахнутые створки, ступени, фонари. por: flat карниз, glass стеклянный козырёк, iron кованый, tri фронтон, none"""
    k = w.k; r = (b - a) / 2 if two else b - a
    for u, g in (((a, -1), (b, 1)) if two else ((a, -1),)): p, q = w.p2(u, .1), w.p2(u + g * r * .5, r * .85); leaf(k, *((p, q) if g < 0 else (q, p)), y, y + h - .1, pic)
    for p, q in ((a - wd, a), (b, b + wd)): w.dec(p, q, 0, y + h + wd, 0, .8, m, skip="bd")
    w.dec(a, b, y + h, y + h + wd, 0, .8, m, skip="blr")
    n = max(1, int(round(y / .5)))
    for j in range(n): w.box(a - wd - .6, b + wd + .6, j * y / n, (j + 1) * y / n - (.02 if j == n - 1 else 0), 0, 1.6 + (n - 1 - j) * step, "grn", skip="bd", vox=y >= 2)
    t = y + h + wd
    if por == "flat": w.dec(a - wd - .6, b + wd + .6, t, t + .6, 0, 2.2, m); [w.poly2(u, .7, [(0, t - 2.2), (.9, t - 1.9), (1.8, t - .4), (1.8, t), (0, t)], m) for u in (a - wd / 2, b + wd / 2)]
    elif por == "tri": w.dec(a - wd - .7, b + wd + .7, t, t + .6, 0, 1.8, m); w.poly([(a - wd - .7, t + .6), (b + wd + .7, t + .6), ((a + b) / 2, t + 2.8)], 0, 1.5, m, skip=(0,))
    elif por in ("glass", "iron"):
        w.dec(a - wd - .8, b + wd + .8, t + .1, t + .4, 0, 4.4, "glass" if por == "glass" else can, skip=""); w.dec(a - wd - .9, b + wd + .9, t, t + .5, 4.3, 4.6, "c_dark", skip="")
        for u in (a - wd - .5, b + wd + .5): k.beam(w.at(u, t + 3.4, .1), w.at(u, t + .5, 4.2), .2, .2, "c_dark", vox=False); w.dec(u - .12, u + .12, t, t + .3, 0, 4.4, "c_dark", skip="bf")
    if lamp:
        for u in (a - wd - 1.2, b + wd + 1.2): w.dec(u - .3, u + .3, y + h - 1.4, y + h - .5, .6, 1.2, "lampY", skip="ud"); w.dec(u - .42, u + .42, y + h - .5, y + h - .2, 0, 1.35, "c_dark")


# ---- внутри и на крыше ----
def per(k, a, b, y0, y1, m="inw", m2=None, doors=()):
    """перегородка от точки a до точки b (x, z), doors: [(от, до)] вдоль неё"""
    w = Wal(k, a, b, y0); wall(w, 0, w.L, y0, y1, m, [(p, q, y0, y0 + 8, None) for p, q in doors], th=1, inner=m2 or m, t=.95)
def pl(k, x0, x1, z0, z1, y, m="floor", under="c_white", hole=None, sc=2.):
    """перекрытие, как plate, но рисунок крупнее в sc раз: граней в разы меньше"""
    k.fill(np.array(((x0 + x1) / 2, y - .5, (z0 + z1) / 2)), np.array(((x1 - x0) / 2, .5, (z1 - z0) / 2)), np.eye(3), 3)
    if hole: k.air(hole[0], y - 1, hole[2], hole[1], y, hole[3])
    for a, b, c, d in [(x0, x1, z0, z1)] if not hole else [q for q in ((x0, hole[0], z0, z1), (hole[1], x1, z0, z1), (hole[0], hole[1], z0, hole[2]), (hole[0], hole[1], hole[3], z1)) if q[1] - q[0] > .05 and q[3] - q[2] > .05]:
        P = [(a, y, d), (b, y, d), (b, y, c), (a, y, c)]; gf(k, m, P, np.array((0, 1., 0)), 1., st=[(p[0] / sc, p[2] / sc) for p in P]); under and gf(k, under, [(a, y - 1, c), (b, y - 1, c), (b, y - 1, d), (a, y - 1, d)], np.array((0, -1., 0)), .8)
def lest(k, x0, z0, ys, w=9, run=8, m="cnc"):
    """лестница: старт у z0 + 4, площадка между этажами у дальнего края. Проём в перекрытии (x0, x0 + w, z0 + 4, z0 + 16)"""
    hw = (w - 1) / 2; e = np.eye(3)
    for a, b in zip(ys, ys[1:]):
        h = b - a; hf = int(round(h / 2))
        for sg, y, n, xa in ((1, a, hf, x0), (-1, a + hf, int(round(h - hf)), x0 + w - hw)):
            z = lambda q: z0 + 4 + (q * run if sg > 0 else run - q * run); xi = xa + hw if sg > 0 else xa; nx = np.array((1. if sg > 0 else -1., 0, 0))
            for i in range(n):
                p, q = z(i / n), z((i + 1) / n); k.face(m, [(xa, y + i + 1, p), (xa + hw, y + i + 1, p), (xa + hw, y + i + 1, q), (xa, y + i + 1, q)], np.array((0, 1., 0)), .98); k.face(m, [(xa, y + i, p), (xa + hw, y + i, p), (xa + hw, y + i + 1, p), (xa, y + i + 1, p)], np.array((0, 0, -1. * sg)), .8)
                k.face(m, [(xi, y + i, p), (xi, y + i + 1, p), (xi, y + i + 1, q)], nx, .85); k.fill(np.array((xa + hw / 2, y + i, (p + q) / 2)), np.array((hw / 2, 1, run / n / 2)), e, 3)
            p, q = z(0), z(1); k.face(m, [(xi, y - 1., p), (xi, y, p), (xi, y + n, q), (xi, y + n - 1., q)], nx, .85); k.face(m, [(xa, y - 1., p), (xa + hw, y - 1., p), (xa + hw, y + n - 1., q), (xa, y + n - 1., q)], np.array((0, -.75, .66 * sg)), .8)
            k.beam((xi, y + 3.4, p), (xi, y + n + 3.4, q), .2, .3, "c_wood", vox=False, skip="lr")
        k.box((x0 + w / 2, a + hf - .5, z0 + 14), (w, 1, 4), m, t=.98, skip="lrf")
def budka(k, x0, x1, z0, z1, y, h, m="stg", door="r", u=1.):
    """выход лестницы на крышу: будка с настоящим проёмом"""
    for f, w in zip("frbl", sides(k, [(x0, z1), (x1, z1), (x1, z0), (x0, z0)], y)):
        o = [(w.L - u - 5, w.L - u, y, y + 7.6, None)] if f == door else []; wall(w, 0, w.L, y, y + h, m, o, th=1, inner="cnc")
        if o: leaf(k, w.p2(o[0][0] - 3.4, 3.6), w.p2(o[0][0], .1), y, y + 7.5, "door2")
    k.box(((x0 + x1) / 2, y + h + .3, (z0 + z1) / 2), (x1 - x0 + 1.4, .6, z1 - z0 + 1.4), "roof", t=1.1); layer(k, [(x0, z1), (x1, z1), (x1, z0), (x0, z0)], y + h - 1, y + h, 3)
def dorm(k, w, uc, y, wd, h, pic, m, tr, roof, top="tri", back=6, d=-.5):
    """мансардное окно: будка на скате; w стена под скатом, y низ окна"""
    v = Wal(k, w.p2(0, d), w.p2(w.L, d)); a, b, y1 = uc - wd / 2 - .7, uc + wd / 2 + .7, y + h + .5; v.fill(a, b, y - 1, y1, -back, 0, 4); v.fill(a + 1, b - 1, y, y1 - 1, -back - 2, 0, 0); v.fill(a + 1, b - 1, y, y1 - 1, -1, 0, 7)
    v.dec(a, b, y - .8, y1, -back, 0, m, skip="bd"); v.pic(uc - wd / 2, uc + wd / 2, y, y + h, .04, pic); case(v, uc - wd / 2, uc + wd / 2, y, y + h, tr, "case", wd=.5, th=.3)
    if top == "tri": c = uc; q = [(a - .6, y1), (b + .6, y1), (c, y1 + (b - a) * .32)]; v.poly(q, -back - 1.5, .5, roof, skip=(0,)); v.fc([(a, y1 + .05, .55), (b, y1 + .05, .55), (c, y1 + (b - a) * .26, .55)], (0, 0, 1), tr); v.dec(a - .6, b + .6, y1 - .35, y1, -back, .6, tr)
    else: n = 5; r = (b - a) / 2 + .5; P = [(uc + r * math.cos(math.pi * j / n), y1 - .2 + r * .62 * math.sin(math.pi * j / n)) for j in range(n + 1)]; v.poly(P, -back - 1.5, .5, roof, skip=(n,)); v.fc([(uc + (p - uc) * .82, y1 + (q - y1) * .8, .56) for p, q in P], (0, 0, 1), tr); v.dec(a - .6, b + .6, y1 - .5, y1 - .1, -back, .7, tr)
def clock(w, u, y, r, d, tr="c_white"):
    """часы: круг, метки, стрелки"""
    c = [(u + math.cos(6.283 * j / 12) * r, y + math.sin(6.283 * j / 12) * r) for j in range(12)]; w.poly([(u + (p - u) * 1.15, y + (q - y) * 1.15) for p, q in c], 0, d, "c_dark"); w.fc([(p, q, d + .05) for p, q in c], (0, 0, 1), tr, 1.1)
    for j in range(12): a = 6.283 * j / 12; e, f = math.cos(a), math.sin(a); g = .16; w.fc([(u + e * r * .78 - f * g, y + f * r * .78 + e * g, d + .1), (u + e * r * .93 - f * g, y + f * r * .93 + e * g, d + .1), (u + e * r * .93 + f * g, y + f * r * .93 - e * g, d + .1), (u + e * r * .78 + f * g, y + f * r * .78 - e * g, d + .1)], (0, 0, 1), "c_dark")
    for a, l, g in ((2.2, .5, .2), (.5, .72, .14)): e, f = math.cos(a), math.sin(a); w.fc([(u - f * g, y + e * g, d + .14), (u + e * r * l, y + f * r * l, d + .14), (u + f * g, y - e * g, d + .14)], (0, 0, 1), "c_black")
def gable(k, w, a, b, y, h, back, m, tr, roof, d=0., eye=True):
    """фронтон на стене w от a до b: поле, наклонные карнизы, круглое окно, двускатная крыша вглубь на back"""
    c = (a + b) / 2; w.fc([(a, y, d + .1), (b, y, d + .1), (c, y + h, d + .1)], (0, 0, 1), m)
    for g in (-1, 1):
        e = a if g < 0 else b; Q = [(e + g * 2, y), (e - g * 2, y), (c, y + h - 1.3), (c, y + h + 1.2)]; w.poly(Q if g < 0 else Q[::-1], d, d + 2.2, tr, skip=(0, 3) if g > 0 else (0, 2))
        q = [(e + g * 2.4, y, d + 2.6), (c, y + h + 1.4, d + 2.6), (c, y + h + 1.4, -back), (e + g * 2.4, y, -back)]; n = (g * (h + 1.4), (b - a) / 2 + 2.4, 0); P = [w.at(*z) for z in q]; L = math.hypot((b - a) / 2 + 2.4, h + 1.4); f = back + d + 2.6; k.face(roof, P, w.M @ nrm(np.array(n)), 1., st=[(0, L / 3), (0, 0), (f / 3, 0), (f / 3, L / 3)]); k.face(tr, [w.at(z[0], z[1] - .15, z[2]) for z in q], -(w.M @ nrm(np.array(n))), .85)
    for j in range(int(h)): z = (b - a) / 2 * (1 - (j + .5) / h) + 1.6; w.fill(c - z, c + z, y + j, y + j + 1, d - 2, d + 1, 4); [w.fill(*sorted((c + g * z, c + g * max(0, z - max(2.2, (b - a) / 2 / h + 1.5)))), y + j, y + j + 1, -back, d, 8) for g in (-1, 1)]
    if eye: O = lambda r: [(c + math.cos(6.283 * j / 12) * r, y + h * .36 + math.sin(6.283 * j / 12) * r) for j in range(12)]; r = h * .22; w.poly(O(r + .5), d, d + .45, tr); w.fc([(p, q, d + .5) for p, q in O(r)], (0, 0, 1), "c_glass"); w.dec(c - .1, c + .1, y + h * .36 - r, y + h * .36 + r, d, d + .6, tr, skip="bud"); w.dec(c - r, c + r, y + h * .36 - .1, y + h * .36 + .1, d, d + .6, tr, skip="blr")
def vent(k, x, z, y, kind, m="fbr"):
    if kind == 0: k.box((x, y + 2.6, z), (5, 5.2, 3), m, skip="d", t=1.); k.box((x, y + 5.4, z), (5.8, .5, 3.8), "cnc", t=1., skip="d"); k.box((x, y + 6.1, z), (3.4, .9, 1.6), "c_dark", vox=False, skip="d")
    elif kind == 1: k.box((x, y + 1.7, z), (5, 3.4, 3.6), "c_silver", skip="d"); k.pic("ac", [(x - 2.4, y + .2, z + 1.85), (x + 2.4, y + .2, z + 1.85), (x + 2.4, y + 3.2, z + 1.85), (x - 2.4, y + 3.2, z + 1.85)], (0, 0, 1))
    elif kind == 2: k.log((x, y, z), (x, y + 2.8, z), .7, "sheet", n=8); k.log((x, y + 2.8, z), (x, y + 3.6, z), 1.2, "sheet", n=8, r2=.2, vox=False)
    else: k.box((x, y + 1, z), (4, 2, 4), "cnc", skip="d", t=1.); k.box((x, y + 2.2, z), (3.6, .4, 3.6), "c_glass", vox=False)
def ant(k, x, z, y, h=7):
    k.beam((x, y, z), (x, y + h, z), .3, .3, "c_steel", vox=False, skip="lr"); [k.beam((x - 1.5 + j * .3, y + h * .6 + j * 1.2, z), (x + 1.5 - j * .3, y + h * .6 + j * 1.2, z), .14, .14, "c_steel", vox=False, skip="lr") for j in range(3)]
def pipe(k, w, u, y0, y1, m="c_grey"):
    """водосточная труба с воронкой и коленом внизу"""
    e = [y0 + 1] + [c for c in range(32, k.H, 32) if c < y1 - 3] + [y1 - 1.4]; [k.log(w.at(u, a, .9), w.at(u, b, .9), .42, m, n=4, vox=False, ends=None, t=1., wob=0) for a, b in zip(e, e[1:])]; k.log(w.at(u, y1 - 1.4, .9), w.at(u, y1, .9), .42, m, n=5, r2=.95, vox=False, ends=None, t=1.); k.log(w.at(u, y0 + 1.1, .9), w.at(u, y0 + .4, 1.9), .42, m, n=5, vox=False, ends=None, t=1.)
def urn(k, x, z, y, m, s=1.): lathe(k, x, z, [(.75 * s, y), (.4 * s, y + .6 * s), (1.1 * s, y + 1.8 * s), (.8 * s, y + 2.5 * s), (0, y + 3.2 * s)], 6, m, vox=False)
def obel(k, x, z, y, m, h=5.): lathe(k, x, z, [(1.1, y), (1.1, y + 1), (.75, y + 1.2), (.35, y + h - .7), (0, y + h)], 4, m, vox=False)

# мебель: простые коробки
def furn(k, what, x, z, y, r=0):
    """стол, прилавок, стеллаж, диван, кровать, шкаф; r = 1 повернуть вдоль z"""
    def b(dx, dy, dz, w, h, d, m, **q): dx, dz, w, d = (dz, dx, d, w) if r else (dx, dz, w, d); k.box((x + dx, y + dy + h / 2, z + dz), (w, h, d), m, skip="d", t=1., **q)
    if what == "table": b(0, 2.4, 0, 4, .3, 2.6, "c_wood"); b(0, 0, 0, .6, 2.4, .6, "c_dark"); [b(q, 0, 0, 1.3, 1.6, 1.3, "c_brown") for q in (-3, 3)]
    elif what == "bar": b(0, 0, 0, 10, 3.4, 2, "c_brown"); b(0, 3.4, 0, 10.6, .3, 2.6, "c_wood", vox=False); b(-3, 3.7, 0, 1.4, 1.2, 1, "c_silver", vox=False)
    elif what == "shelf": b(0, 0, 0, 8, 7, .3, "c_wood"); [b(0, 1 + q * 2, .8, 8, .25, 1.6, "c_wood", vox=False) for q in range(3)]; [b(-2.6 + q * 2.6, 1.25 + (q % 3) * 2, .8, 2, 1.2, 1, ("c_red", "c_yellow", "c_blue")[q % 3], vox=False) for q in range(3)]
    elif what == "sofa": b(0, 0, 0, 6.5, 1.5, 2.8, "c_navy"); b(0, 1.5, -1.1, 6.5, 1.7, .7, "c_navy", vox=False)
    elif what == "bed": b(0, 0, 0, 5, 1.6, 7, "c_beige"); b(0, 1.6, -2.6, 4, .5, 1.5, "c_white", vox=False); b(0, 0, -3.6, 5.2, 3, .4, "c_wood", vox=False)
    elif what == "wardrobe": b(0, 0, 0, 5, 7.5, 2, "c_wood")


# ================= stal =================
WIN = ("w2a", "w2c", "w2b", "w2a", "w2lit", "wblind", "w2c", "w2a", "w2b", "w2c", "wtall")
WI3 = ("w3a", "w3b", "w3a", "w3a", "w3b")
def pk(seed): return lambda i, j, w=5.: random.Random(seed * 997 + i * 61 + j * 7).choice(WI3 if w > 5.9 else WIN)
def wy(ys, j, door=False): return ys[j] + (.3 if door else 2.4), ys[j] + min(9.3, ys[j + 1] - ys[j] - 1.2)

STAL = (dict(lo="trv", up="sty", tr="c_white", st="lim", pic="door1", front=[(42, 0, "E"), (36, 2, "P"), (42, 0, "E")], rail="bal", shops=("sg_food", "sg_pharm"), aw="c_green", attic="tri", vent="fbb"),
        dict(lo="lim", up="fbb", tr="stw", st="lim", pic="door1", front=[(26, 2, "T"), (24, 0, "D"), (20, 2, "A"), (24, 0, "D"), (26, 2, "T")], rail="iron", shops=("sg_book", "sg_cafe"), aw="c_navy", attic="step", vent="fbb"),
        dict(lo="grr", up="stw", tr="c_white", st="trv", pic="door2", front=[(30, 0, "B"), (60, 2, "C"), (30, 0, "B")], rail="bal", shops=("sg_bank", "sg_book"), aw=None, attic="long", vent="fbg"),
        dict(lo="grn", up="stt", tr="c_white", st="lim", pic="door1", front=[(24, 2, "S"), (24, 0, "B"), (24, 2, "M"), (24, 0, "B"), (24, 2, "S")], rail="iron", shops=("sg_cafe", "sg_pharm"), aw="c_red", attic="three", vent="fbr"))
YS = [1, 13, 23, 33, 43, 54, 65, 76]  # уровни полов: швы кусков (32, 64) попадают между окнами


@model(130, 88, 58, 4)
def stal(k, i):
    C = STAL[i]; x0, x1, z0, z1 = 5, 125, 5, 50; ys = YS; Y = ys[-1]; lo, up, tr, st = C["lo"], C["up"], C["tr"], C["st"]; pics = pk(i * 3); R_ = C["rail"]; rm = "c_dark" if R_ == "iron" else tr; arc = i == 1; sx = 28 if arc else 40
    pts, x, seg = [], x0, []
    for L, p, kd in C["front"]: pts += [(x, z1 + p), (x + L, z1 + p)]; seg.append(kd); x += L
    pts = [p for a, p in enumerate(pts) if a == 0 or p != pts[a - 1]] + [(x1, z0), (x0, z0)]; W = sides(k, pts); seg = iter(seg); ns = nd = 0
    for q, w in enumerate(W):
        L = w.L; front = w.N[1] > .5; back = w.N[1] < -.5; kd = next(seg) if front else ""
        if L < 4: wall(w, 0, L, 0, ys[2], lo); wall(w, 0, L, ys[2], Y, up); continue
        o0, o1, o2 = [], [], []; us = x1 - sx - 4.5  # середина лестницы на задней стене
        if front:  # первый этаж: витрины и входы
            sh = {"E": [(8, 12), (L - 8, 12)], "P": [(7.5, 9.5), (L - 7.5, 9.5)], "B": [(L / 2, L * .7)], "D": [(L / 2, L * .7)], "M": [(4.8, 5.4), (L - 4.8, 5.4)], "S": [(4.4, 5), (L - 4.4, 5)], "T": [(4.8, 5.4), (L - 4.8, 5.4)], "C": [(8.6, 12), (21, 7), (39, 7), (51.4, 12)], "A": []}[kd]
            for a, b in sh: ns += 1; o0.append((a - b / 2, a + b / 2, 2.4, 10, shp(C["shops"][nd % 2], b) if kd in "ESTM" else shp("sg_bank" if a < 20 else "sg_book", b) if kd == "C" and b > 9 else ("shop2", "shop4")[ns % 2] if b > 9 else "wtall"))
            if kd not in "BDA": o0.append((L / 2 - 3, L / 2 + 3, 1, 9.4, None))
            if kd == "A": o0.append((L / 2 - 6, L / 2 + 6, 0, 11.8, None))
            cols = {"E": [(8, 6.6), (L - 8, 6.6)], "P": [(a * 9 + 4.5, 4.9) for a in range(4)], "B": [((a + .5) * L / 3, 4.6) for a in range(3)], "S": [(3, 3.2), (L - 3, 3.2)], "T": [(5, 4.4), (L / 2, 4.6), (L - 5, 4.4)], "A": [(5.6, 6.2), (L - 5.6, 6.2)], "D": [(6.4, 6.6), (L - 6.4, 6.6)], "M": [(6.4, 6.6), (L - 6.4, 6.6)], "C": [((a + .5) * L / 6, 5.4) for a in range(6)]}[kd]
        elif back:
            u2 = 113.3 if arc else 100.5; dd = [(us - 2.5, us + 2.5, 1, 9, None), (8, 18, 1, 9, "gate"), (u2 - 2.5, u2 + 2.5, 1, 9, None)] + ([(54, 66, 0, 11.8, None)] if arc else [])
            cols = [((a + .5) * 40 / 3, 6.4 if a % 3 == 1 else 5) for a in range(9)]; cols = [c for c in cols if abs(c[0] - us) > 7]
            o0 = [o for o in [(c - 2.4, c + 2.4, 3.4, 9.4, pics(j, 0)) for j, (c, _) in enumerate(cols)] if not any(o[0] < d[1] + 1.2 and o[1] > d[0] - 1.2 for d in dd)] + dd
        else: cols = [(L * .25, 6.4), (L * .75, 6.4)] if i % 2 else [((a + .5) * L / 3, 6.4 if a == 1 else 5) for a in range(3)]; o0 = [(c - 2.4, c + 2.4, 3.4, 9.6, pics(j, 2)) for j, (c, _) in enumerate(cols)]
        dr = lambda j, a: front and ((kd == "P" and j in (2, 4) and a in (1, 2)) or (kd == "B" and a == 1 and j in ((2, 3, 4) if R_ == "iron" else (2, 4))) or (kd == "T" and a == 1 and j == 2) or (kd == "C" and j == 2 and a in (1, 4)) or (kd == "A" and j == 2) or (kd in ("D", "M") and j in (2, 4)))
        for j in range(1, 7):
            o = [(c - b / 2, c + b / 2, *wy(ys, j, dr(j, a)), pics(a + q * 3, j, b)) for a, (c, b) in enumerate(cols)]
            if kd in ("E", "S"): o.append((L / 2 - 5, L / 2 + 5, ys[j], ys[j] + 8.6, None) if 2 <= j <= 5 else (L / 2 - 3.3, L / 2 + 3.3, *(wy(ys, 6, True) if j == 6 else (ys[1] + 2, ys[1] + 6.6)), "w3a"))
            if back and j > 1: o += [(us - 2.4, us + 2.4, ys[j] - 3.6, ys[j] + 3, "wstair")] if j < 6 else [(us - 2.4, us + 2.4, ys[6] - 6.6, ys[6] - 2.2, "wstair"), (us - 2.4, us + 2.4, ys[6] + 2.4, ys[6] + 8.4, "wstair")]
            (o1 if j == 1 else o2).extend(o)
        (wall(w, 0, L, 0, ys[1], up, o0, rev="c_white"), wall(w, 0, L, ys[1], Y, up, o1 + o2, rev="c_white")) if back else (wall(w, 0, L, 0, ys[1], lo, o0, rev=st, ext=.45 if front else 0), wall(w, 0, L, ys[1], ys[2], lo, o1, rev=st), wall(w, 0, L, ys[2], Y, up, o2, rev=tr, ext=.4))
        course(w, 0, L, 0, 2.1, .7 if not back else .4, "grn" if lo != "grn" else "grr", o0, skip="bd" if front else "bdlr")
        if back:
            for o in o0 + o1 + o2:
                if o[4] and o[4] != "gate": w.dec(o[0] - .3, o[1] + .3, o[2] - .4, o[2], -.8, .6, "c_white", skip="bdlr")
            for u in (us, u2): dver(w, u - 2.5, u + 2.5, 1, 8, "cnc", "door2", two=False, por="iron", wd=.5)
            for u in (1.2, 53.4 if not arc else 40, L - 1.2): pipe(k, w, u, 0, ys[7] - 2)
            for u, y in ((13.3, 26), (26.6, 46), (66.7, 37), (106.7, 57)): w.dec(u - 1.6, u + 1.6, y - 3.2, y - .8, .2, 1.3, "c_white", skip="bd"); w.pic(u - 1.5, u + 1.5, y - 3.1, y - .9, 1.32, "ac")
            if arc: arch(w, 54, 66, 6, 11.8, up, deep=2, n=10, ring=st)
            continue
        if front: rust(w, 0, L, 2.2, 11.9, lo, o0, 4)
        for o in o1: case(w, *o[:4], st, "key" if front and o[3] > ys[1] + 7 else "sill", rich=front)
        if front:
            for o in o0:
                a, b = o[:2]
                if o[4]: w.dec(a - .3, b + .3, 1.9, 2.4, -.8, .9, st)
                if o[4] and o[4][:4] == "shop" or kd in "BD":
                    if C["aw"]: awn(w, a - .2, b + .2, 10.2, 3.4, 1.9, C["aw"])
                    else: w.dec(a - .4, b + .4, 10, 10.7, 0, 1., "c_dark")
            if kd in "ESTM": dver(w, L / 2 - 3, L / 2 + 3, 1, 8.4, st, "door3" if q % 4 else C["pic"], por="none", lamp=False); sign(w, L / 2, 10.6, C["shops"][nd % 2], 8); nd += 1
            if kd in "PC": dver(w, L / 2 - 3, L / 2 + 3, 1, 8.4, st, C["pic"], por="tri" if i == 2 else "flat", wd=1.4)
            if kd == "C": sign(w, 8.6, 10.8, "sg_bank", 7); sign(w, 51.4, 10.8, "sg_book", 8.2)
            if kd == "A": arch(w, L / 2 - 6, L / 2 + 6, 6, 11.8, lo, deep=2, n=12, ring=st, th=.9, wd=1.2); key(w, L / 2, 11.6, 14.4, tr, 1.4, .8, 1.3)
        for a, o in enumerate(o2):  # окна верхних этажей
            if o[4] is None: continue
            j = max(j for j in range(7) if ys[j] <= o[2]); case(w, *o[:4], tr, ({2: "sand", 3: "tri" if a % 2 else "ear", 4: "sand", 5: "case" if len(o2) < 16 else "sill", 6: "sill"} if front else {3: "ear", 6: "sill"}).get(j, "case"), rich=front and j == 2)
        e0, e1 = q == 0 or not front, w.b[0] == x1 or not front
        for u, s_, on in ((0, 1, e0), (L, -1, e1)): on and quoin(w, u, ys[2] + 1.2, ys[6] - 1.4, tr, s_)
        if kd == "P": [pil(w, min(max(a * 9, 1.3), L - 1.3), ys[3] + .5, ys[6] - 1.4, tr, 2.) for a in range(5)]
        if kd == "C":
            for a in range(7): u = min(max(a * L / 6, 1.7), L - 1.7); x, z = w.p2(u, .7); lathe(k, x, z, [(1.7, ys[3] + 1), (1.7, ys[3] + 1.8), (1.35, ys[3] + 2.2), (1.1, ys[6] - 3.4), (1.5, ys[6] - 2.4)], 10, tr, vox=False); w.dec(u - 1.8, u + 1.8, ys[6] - 2.4, ys[6] - 1.5, 0, 2.5, tr); w.dec(u - 1.9, u + 1.9, ys[3], ys[3] + 1, 0, 2.6, tr)
        if kd in ("E", "S"): erker(k, w, L / 2, 14 if kd == "E" else 13, 4, ys[2:7], up, tr, pics, cap=R_, roof="rbd")
        B = {"P": [(L / 2, 15, 2, 4.6), (L / 2 - 4.5, 6.4, 4, 3.6), (L / 2 + 4.5, 6.4, 4, 3.6)], "B": [(L / 2, 8, j, 3.8) for j in ((2, 3, 4) if R_ == "iron" else (2, 4))], "T": [(L / 2, 8, 2, 4)], "A": [(L / 2, 17, 2, 4.4)], "D": [(L / 2, 20, 2, 3.8), (L / 2, 20, 4, 3.8)], "M": [(L / 2, 20, 2, 4), (L / 2, 20, 4, 4)], "C": [(15, 8.4, 2, 4.4), (45, 8.4, 2, 4.4)]}.get(kd, [])
        for u, b, j, d in B: balk(w, u, b, ys[j], d, R_, tr, rm, fine=j == 2)
    # тяги и карнизы по всему контуру
    op = [(x0, z0)] + pts[:-1]  # нижние тяги только на улицу и торцы
    y = ys[1]; mold(k, op, [(0, y - 1), (.5, y - .9), (1.1, y), (1.1, y + .6), (0, y + 1)], st, closed=False, vox=True, cap=True); y = ys[2]; mold(k, op, [(0, y - .8), (.9, y - .3), (.9, y + .3), (0, y + .7)], st, closed=False, cap=True)
    y = ys[6]; mold(k, pts, [(0, y - 1.6), (.5, y - 1.6), (.5, y - .8), (1.5, y - .2), (1.5, y + .3), (0, y + .8)], tr, vox=True); y = Y; mold(k, pts, CORN(y), tr, vox=True)
    F = [w for w in W if w.N[1] > .5]
    for w in W:
        if w.L > 4 and w.N[1] > -.5: dent(w, .2, w.L - .2, Y - 1.55, Y - .7, .9, 2., tr, step=3.2 if w.N[1] > .5 else 4.4, wd=1.2)
    # перекрытия, лестница, комнаты
    zi, ze = z0 + 2, z1 - 2; sz = zi + 1.5; h = (sx, sx + 9, sz + 4, sz + 16)
    for j, y in enumerate(ys):
        m, u, sc = ("roof", "c_white", 2.) if y == Y else (("slabs", None, 1.5) if j == 0 else ("floor" if j < 3 else "c_wood", "c_white", 2.8))
        if arc and j == 0: pl(k, x0 + 2, 57, zi, ze, y, m, u, sc=sc); pl(k, 73, x1 - 2, zi, ze, y, m, u, sc=sc)
        else: pl(k, x0 + 2, x1 - 2, zi, ze, y, m, u, h if j else None, sc)
        [pl(k, w.a[0] + 2, w.b[0] - 2, ze, w.a[1] - 2, y, m, u, sc=sc) for w in F if w.a[1] > z1 and not (arc and j == 0)]
    lest(k, sx, sz, ys); wc = ("inw", "iny", "inb", "ing", "inp"); zm = sz + 17
    for j, y in enumerate(ys[:-1]):
        t = ys[j + 1] - 1; m = wc[(i + j) % 5]; g = wc[(i + j + 2) % 5]
        per(k, (sx - 1, zm), (sx - 1, zi), y, t, g, "inw", [(11.6, 16.6)]); per(k, (sx + 10, zi), (sx + 10, zm), y, t, m, "inw", [(.8, 5.8)]); per(k, (sx - 1, zm), (sx + 10, zm), y, t, m, "inw")
        if arc and j == 0: per(k, (57, zi), (57, ze), y, t, "inw", "inw"); per(k, (73, ze), (73, zi), y, t, "inw", "inw")
        elif j < 3: per(k, (72, zi), (72, ze), y, t, m, g, [(20, 25)])
        if j < 2: per(k, (x0 + 2, zm), (sx - 1, zm), y, t, m, g, [(8, 13)]); per(k, (98, zi), (98, ze), y, t, g, m, [(26, 31)])
    for a, b, c, r in (("bar", 20, 34, 0), ("shelf", 86, 12, 0), ("bar", 86, 36, 0), ("table", 108, 38, 0)): furn(k, a, b, c, 1, r)
    for a, b, c, r in (("bed", 12, 14, 0), ("sofa", 18, 40, 0), ("table", 84, 30, 0)): furn(k, a, b, c, ys[1], r)
    # крыша
    for w in W:
        if w.L < 4: continue
        e = w.N[1] > .5; w.fill(0, w.L, Y, Y + 3, -1, 0, MAT[up][2])
        if e and R_ == "bal" and w.L > 40: rail(k, [w.p2(0, -.2), w.p2(w.L, -.2)], Y + 1.3, 2.7, "bal", tr, step=2.2, vox=False, post=2, fine=False)
        else: h = 3. if e else 2.4; w.dec(0, w.L, Y, Y + h, -1.2, 0, up, skip="dlr"); w.dec(-.1, w.L + .1, Y + h, Y + h + .4, -1.4, .3, tr, skip="")
    A = []
    def attic(w, a, b, h, kind=""):
        A.append((w.a[0] + a, Y, w.a[1] - 2.6, w.a[0] + b, Y + h + .5, w.a[1] + .2)); w.box(a, b, Y, Y + h, -2.4, .2, up, skip="d"); w.dec(a - .4, b + .4, Y + h, Y + h + .6, -2.8, .8, tr, skip=""); n = max(2, int((b - a) / 7)); p = (b - a) / n; [w.dec(a + q * p + 1.4, a + (q + 1) * p - 1.4, Y + 2.4, Y + h - .8, .2, .45, tr) for q in range(n)]; [w.dec(a + q * p - .7, a + q * p + .7, Y + 1.2, Y + h, .2, .7, tr, skip="bud") for q in range(n + 1)]
        if kind == "tri": w.poly([(a - .2, Y + h + .6), (b + .2, Y + h + .6), ((a + b) / 2, Y + h + 3.6)], -2, .5, tr, skip=(0,)); w.fc([(b + .2, Y + h + .6, -2), (a - .2, Y + h + .6, -2), ((a + b) / 2, Y + h + 3.6, -2)], (0, 0, -1), tr)
        if kind == "urn": [urn(k, *w.p2(u, -1), Y + h + .6, tr, 1.1) for u in (a + .8, b - .8)]
        if kind == "obel": [obel(k, *w.p2(u, -1), Y + h + .6, tr, 5) for u in (a + 1, b - 1)]
    at = C["attic"]
    if at == "tri": attic(F[1], 3, F[1].L - 3, 5.4, "tri"); [urn(k, *w.p2(u, -.9), Y + 4.2, tr, 1.1) for w in (F[0], F[2]) for u in (1, w.L - 1)]
    if at == "step": [attic(w, 2, w.L - 2, 4.6, "obel") for w in (F[0], F[4])]; attic(F[2], 1, F[2].L - 1, 6, "urn")
    if at == "long": attic(F[1], 6, F[1].L - 6, 4.6, "urn"); attic(F[1], 20, F[1].L - 20, 7.4, "obel")
    if at == "three": [attic(w, 1.5, w.L - 1.5, 5.4, "obel" if w is not F[2] else "") for w in (F[0], F[2], F[4])]
    budka(k, sx - 1, sx + 10, zi + .5, zm, Y, 8.2, C["vent"], "r"); v = C["vent"]
    for a, c, q in ((15, 13, 0), (20, 36, 0), (62, 30, 0), (76, 14, 1), (84, 14, 1), (92, 34, 0), (112, 16, 0), (106, 36, 3)): vent(k, a, c, Y, q, v)
    ant(k, 58, 14, Y); ant(k, 101, 22, Y)
    k.mass = [(x0, 0, z0, x1, Y + 3, z1 + 2)] + [(sx - 1, Y, zi, sx + 10, Y + 8.5, zm)] + A


# ================= ugst =================
UGST = (dict(lo="lim", up="stp", tr="c_white", st="lim", corner="cut", c=18, tower="dome", roof="ste", rail="bal", mid="erker", sg=("sg_cafe", "sg_book", "sg_pharm"), aw="c_green", vent="fbb"),
        dict(lo="trv", up="fbr", tr="stw", st="trv", corner="round", c=20, tower="rotonda", roof="rbd", rail="iron", mid="balk", sg=("sg_bank", "sg_cafe", "sg_book"), aw="c_navy", vent="fbr"),
        dict(lo="grn", up="sty", tr="c_white", st="lim", corner="cut", c=18, tower="clock", roof="c_dark", rail="bal", mid="pil", sg=("sg_pharm", "sg_bank", "sg_cafe"), aw=None, vent="fbb"),
        dict(lo="lim", up="stb", tr="c_white", st="lim", corner="round", c=20, tower="bell", roof="rbb", rail="iron", mid="erker", sg=("sg_book", "sg_pharm", "sg_cafe"), aw="c_red", vent="fbg"))


@model(112, 96, 112, 4)
def ugst(k, i):
    C = UGST[i]; a0, a1, dp, c = 6, 106, 36, C["c"]; ai = a1 - dp; ys = [1, 13, 23, 33, 43, 54, 65]; lo, up, tr, st = C["lo"], C["up"], C["tr"], C["st"]; R_ = C["rail"]; rm = "c_dark" if R_ == "iron" else tr; pics = pk(i * 5 + 20); mans = C["tower"] == "bell"; Y = ys[-1]; yt = ys[5] if mans else Y
    arc = [(a1 - c + c * math.sin(math.radians(90 / 5 * j)), a1 - c + c * math.cos(math.radians(90 / 5 * j))) for j in range(6)] if C["corner"] == "round" else [(a1 - c, a1), (a1, a1 - c)]; nc = len(arc) - 1
    pts = [(a0, a1)] + arc + [(a1, a0), (ai, a0), (ai, ai), (a0, ai)]; W = sides(k, pts); kinds = ["s"] + ["c"] * nc + ["s", "e", "y", "y", "e"]; sx = 46; us = ai - sx - 4.5; ci = 0
    for q, (w, kd) in enumerate(zip(W, kinds)):
        L = w.L; o0, o1, o2 = [], [], []; one = kd == "c" and nc > 1; mid = one and ci == 2; ci += kd == "c"; er = C["mid"] == "erker"; second = kd == "s" and q > 0; uc = 42 if not second else a1 - c - 48  # середина фасада на 48: швы кусков 32 и 64 проходят между окнами
        shops = {"s": [(uc - 31.8, 11), (uc + 31.8, 11), (uc - 19.5, 8), (uc + 19.5, 8), (uc - 9.6, 4.4), (uc + 9.6, 4.4)], "c": [(5, 6.2), (L - 5, 6.2)] if not one else ([] if mid else [(L / 2, 4.8)])}.get(kd, [])
        for j, (a, b) in enumerate(shops): o0.append((a - b / 2, a + b / 2, 2.4, 10, "wtall" if b < 4.5 else shp(C["sg"][0 if kd == "c" else 1 + second if a < uc else 2 - second], b)))
        door = uc if kd == "s" else L / 2 if mid or (kd == "c" and not one) else None; dw = 2.5 if mid else 3
        if door: o0.append((door - dw, door + dw, 1, 9.4, None))
        cols = {"s": [(uc + (a - 3) * 11, 5.2) for a in range(7)] if not er else [(uc + a, 6.4) for a in (-32.2, -19.1, 19.1, 32.2)], "c": [(5, 4.6), (L / 2, 6.6), (L - 5, 4.6)] if not one else [(L / 2, 4.2)], "y": [((6 + 15 * a) if q == len(W) - 3 else 58 - 15 * a, 6.4 if a % 3 else 5) for a in range(4)], "e": [(9 if q > nc + 2 else 27, 6)]}[kd]; st_ = kd == "y" and q == len(W) - 2
        if st_: cols = [z for z in cols if abs(z[0] - us) > 6.4]
        if kd in "ey": o0 = [(a - b / 2, a + b / 2, 3.4, 9.6, pics(j, 9)) for j, (a, b) in enumerate(cols) if not (kd == "y" and not st_ and 24 < a + 3.4 and a - 3.4 < 33)]
        if st_: o0.append((us - 2.5, us + 2.5, 1, 9, None))
        if kd == "y" and not st_: o0.append((26, 31, 1, 9, None))
        dr = lambda j, a: (kd == "s" and C["mid"] != "erker" and a == 3 and j in (2, 4)) or (kd == "c" and j in (2, 3) and (a == 1 or mid)) or (kd == "s" and er and a in (1, 2) and j == 3)
        for j in range(1, 5 if mans and kd != "c" else 5 if mans else 6):
            o = [(a - b / 2, a + b / 2, *wy(ys, j, dr(j, e)), pics(e + q * 3, j, b)) for e, (a, b) in enumerate(cols)]
            if kd == "s" and er: o.append((uc - 5, uc + 5, ys[j], ys[j] + 8.6, None) if 2 <= j <= 4 else (uc - 3.3, uc + 3.3, *(wy(ys, 5, True) if j == 5 else (ys[1] + 2, ys[1] + 6.6)), "w3a"))
            if st_ and j > 1: o.append((us - 2.4, us + 2.4, ys[j] - 3.6, ys[j] + 3, "wstair"))
            (o1 if j == 1 else o2).extend(o)
        str_ = kd in "sc"; (wall(w, 0, L, 0, ys[1], up, o0, rev="c_white"), wall(w, 0, L, ys[1], yt, up, o1 + o2, rev="c_white")) if not str_ else (wall(w, 0, L, 0, ys[1], lo, o0, rev=st, ext=.45), wall(w, 0, L, ys[1], ys[2], lo, o1, rev=st), wall(w, 0, L, ys[2], yt, up, o2, rev=tr, ext=.4))
        course(w, 0, L, 0, 2.1, .7 if str_ else .4, "grn" if lo != "grn" else "grr", o0, skip="bd" if str_ else "bdlr")
        if not str_:
            for o in o0 + o1 + o2: o[4] and w.dec(o[0] - .3, o[1] + .3, o[2] - .4, o[2], -.8, .6, "c_white", skip="bdlr")
            if kd == "e":  # брандмауэр: щит или фальшивые окна
                u = 24 if q > nc + 2 else 12
                if i % 2: w.box(u - 10, u + 10, 33, 43.6, .2, .9, "c_dark", vox=False, skip="b"); w.pic(u - 9.7, u + 9.7, 33.3, 43.3, .95, ("bill1", "bill2", "bill4")[(i + q) % 3])
                else: [(w.quad(u - 3.2, u + 3.2, ys[j] + 2.2, ys[j] + 9, .12, tr), w.quad(u - 2.5, u + 2.5, ys[j] + 2.9, ys[j] + 8.3, .16, up, .9)) for j in range(1, 6)]
            if kd == "y":
                u = us if st_ else 28.5; dver(w, u - 2.5, u + 2.5, 1, 8, "cnc", "door2", two=False, por="iron", wd=.5, lamp=False); pipe(k, w, L - 1.2 if st_ else 1.2, 0, yt - 1); u = 35.5 if st_ else 43.5; balk(w, 43 if st_ else 21, 8, ys[3], 3.6, "iron", "cnc", "c_dark", fine=False)
                w.dec(u - 1.6, u + 1.6, 25.8, 28.2, .2, 1.3, "c_white", skip="bd"); w.pic(u - 1.5, u + 1.5, 25.9, 28.1, 1.32, "ac")
            continue
        rust(w, 0, L, 2.2, 11.9, lo, o0, 4)
        for o in o1: case(w, *o[:4], st, "key" if o[3] > ys[1] + 7 else "sill", rich=not one and i != 1)
        for a, b, e, f, g in o0:
            if g: w.dec(a - .3, b + .3, 1.9, 2.4, -.8, .9, st)
            if g and g[:4] == "shop": awn(w, a - .2, b + .2, 10.2, 3.4, 1.9, C["aw"]) if C["aw"] else w.dec(a - .4, b + .4, 10, 10.7, 0, 1., "c_dark")
        if door:
            big = kd == "c"; dver(w, door - dw, door + dw, 1, 8.4, st, "door3" if big else "door1", por="none" if big else "flat", wd=.55 if mid else 1.2, lamp=not mid)
            if big: sign(w, door, 10.7, C["sg"][0], 6.4 if mid else 9)
        if kd == "s": sign(w, uc - 19.5, 10.7, C["sg"][1 + second], 7.5); sign(w, uc + 19.5, 10.7, C["sg"][2 - second], 7.5)
        for o in o2:
            if o[4] is None: continue
            j = max(j for j in range(6) if ys[j] <= o[2]); case(w, *o[:4], tr, {2: "sand", 3: ("tri", "ear", "tri", "sand")[i], 4: "case", 5: "sill"}.get(j) if not one or i != 1 else "key" if j < 4 else "sill", rich=j == 2 and not one and i != 1)
        if not one: [quoin(w, u, ys[2] + 1.2, yt - 4, tr, s_) for u, s_ in ((0, 1), (L, -1)) if nc == 1 and kd == "c" or u == (L if second else 0) and kd == "s"]
        elif C["tower"] == "rotonda": pil(w, L if ci < 5 else L - .9, ys[2] + 1, yt - 3.1, tr, 1.8, .7)
        if kd == "s":
            if er: erker(k, w, uc, 14, 4, ys[2:6], up, tr, pics, cap="slope" if mans else R_, roof=C["roof"]); [balk(w, u, 8, ys[3], 3.8, R_, tr, rm, fine=False) for u in (uc - 19.1, uc + 19.1)]
            else: [balk(w, uc, 10.4, ys[j], 4.2, R_, tr, rm, fine=False) for j in (2, 4)]
            if C["mid"] == "pil": [pil(w, uc + e, ys[2] + 1, ys[5] - 1.5, tr, 1.9) for e in (-27.5, -16.5, 16.5, 27.5)]
            if C["mid"] == "balk": [w.dec(uc + e - 1.3, uc + e + 1.3, ys[2] + 1, ys[5] - 1, 0, .6, up, skip="bud") for e in (-27.5, -16.5, 16.5, 27.5)]
        if kd == "c" and not one: balk(w, L / 2, 12, ys[2], 4.4, R_, tr, rm); balk(w, L / 2, 8.4, ys[3], 3.8, R_, tr, rm, fine=False); C["mid"] == "pil" or [pil(w, u, ys[2] + 1, ys[5] - 1.5, tr, 1.9) for u in (9.4, L - 9.4)]
        if mid: balk(w, L / 2, 7.4, ys[2], 4, R_, tr, rm); balk(w, L / 2, 7.4, ys[3], 3.6, R_, tr, rm)
    # тяги и карнизы
    op = [(a0, ai)] + pts[:-3]; y = ys[1]; mold(k, op, [(0, y - 1), (.5, y - .9), (1.1, y), (1.1, y + .6), (0, y + 1)], st, closed=False, vox=True, cap=True); y = ys[2]; mold(k, op, [(0, y - .8), (.9, y - .3), (.9, y + .3), (0, y + .7)], st, closed=False, cap=True); y = ys[5]
    if not mans: mold(k, op, [(0, y - 1.3), (.5, y - 1.3), (1.4, y - .4), (1.4, y + .3), (0, y + .8)], tr, closed=False, vox=True, cap=True)
    y = yt; mold(k, pts, CORN(y), tr, vox=True); S = [w for w, kd in zip(W, kinds) if kd in "sc"]
    for w in S: dent(w, .3, w.L - .3, yt - 1.55, yt - .7, .9, 2., tr, step=4.6, wd=1.6)
    # перекрытия: два крыла и угол
    I = inset(pts, 2); m0, m1 = a0 + 2, ai + 2; mx = a1 - 2; cor = [(m1, m1), (m1, mx)] + I[1:2 + nc] + [(mx, m1)]; sz = m1 + 1.5; zm = sz + 17
    for j, y in enumerate(ys):
        m, u, sc = ("roof", "c_white", 2.) if y == Y else (("slabs", None, 1.5) if j == 0 else ("floor" if j < 3 else "c_wood", "c_white", 2.8)); ins = 0 if not (mans and y == Y) else 4
        pl(k, m0 + ins, m1, m1 + ins * 1., mx - ins, y, m, u, (sx, sx + 9, sz + 4, sz + 16) if j else None, sc); pl(k, m1 + ins, mx - ins, m0 + ins, m1, y, m, u, sc=sc); slab(k, cor if not ins else [(m1, m1), (m1, mx - ins)] + inset(pts, 6)[1:2 + nc] + [(mx - ins, m1)], y, m, u, sc)
    lest(k, sx, sz, ys); wc = ("iny", "inw", "inb", "inp", "ing")
    for j, y in enumerate(ys[:-1]):
        t = ys[j + 1] - 1; m = wc[(i + j) % 5]; g = wc[(i + j + 2) % 5]; e = 4 if mans and j == 5 else 0
        per(k, (sx - 1, zm), (sx - 1, m1 + e), y, t, g, "inw", [(11.6, 16.6)] if not e else []); per(k, (sx + 10, m1 + e), (sx + 10, zm), y, t, m, "inw", [(.8 + e, 5.8 + e)] if not e else [(1, 6)]); per(k, (sx - 1, zm), (sx + 10, zm), y, t, m, "inw")
        j < 4 and per(k, (m1, m1), (m1, mx - e), y, t, m, g, [(18, 23)]); j < 3 and per(k, (m1, m1), (mx - e, m1), y, t, g, m, [(10, 15)])
        if j < 2: per(k, (24, m1), (24, mx), y, t, m, g, [(20, 25)]); per(k, (m1, 38), (mx, 38), y, t, g, m, [(8, 13)])
    for a, b, d, r in (("bar", 80, 78, 0), ("table", 84, 92, 0), ("shelf", 12, 74, 0), ("bar", 14, 88, 0)): furn(k, a, b, d, 1, r)
    for a, b, d, r in (("bed", 12, 80, 0), ("sofa", 32, 98, 0), ("table", 86, 86, 0)): furn(k, a, b, d, ys[1], r)
    # крыша
    cx = {"dome": 88.5, "clock": 88.5, "rotonda": 88, "bell": 91}[C["tower"]]; B = []
    if mans:
        J = inset(pts, 4); loft(k, pts, J, yt + 1.2, Y, C["roof"], sc=3); mold(k, J, [(.5, Y - .3), (.5, Y + .5), (-.6, Y + .5)], "c_dark")
        for w, kd in zip(W, kinds):
            if kd == "s": [dorm(k, w, u, yt + 3, 4.4, 5.4, pics(e, 7), up, tr, C["roof"], "arc" if e % 2 else "tri") for e, u in enumerate((42 if w is W[0] else a1 - c - 48) + z for z in (-33, -22.5, -12, 12, 22.5, 33))]
            if kd == "y": [dorm(k, w, e * w.L, yt + 3, 4.4, 5.4, pics(int(e * 9), 8), up, tr, C["roof"], "tri") for e in (.18, .7)]
    else:
        for w, kd in zip(W, kinds):
            w.fill(0, w.L, Y, Y + 3, -1, 0, MAT[up][2])
            if kd == "s" and R_ == "bal": rail(k, [w.p2(0, -.2), w.p2(w.L, -.2)], Y + 1.3, 2.7, "bal", tr, step=3.5, vox=False, post=2, fine=False)
            else: h = 3. if kd in "sc" else 2.4; w.dec(0, w.L, Y, Y + h, -1.2, 0, up, skip="dlr"); w.dec(-.1, w.L + .1, Y + h, Y + h + .4, -1.4, .3, tr, skip="")
            if kd == "s": [obel(k, *w.p2(u, -.9), Y + (4.2 if R_ == "bal" else 3.2), tr, 5) if i else urn(k, *w.p2(u, -.9), Y + 4.2, tr, 1.1) for u in ((1, w.L - 1) if i == 2 else (1,) if w is W[0] else (w.L - 1,))]
    if C["tower"] == "dome":  # барабан с арками и купол
        P = ngon(cx, cx, 10.5, 8, .5); T = sides(k, P[::-1] if False else P)
        for e, w in enumerate(T):
            dr_ = e == 4; o = [(w.L / 2 - (2.5 if dr_ else 1.9), w.L / 2 + (2.5 if dr_ else 1.9), Y if dr_ else Y + 3, Y + (8 if dr_ else 11.4), None if dr_ else "wtall")]; wall(w, 0, w.L, Y, Y + 14, up, o, rev=tr); e in (3, 4, 5) or arch(w, *o[0][:2], Y + 9.5, Y + 11.4, up, ring=tr, n=6, th=.4, wd=.6); dr_ or w.dec(1.6, w.L - 1.6, Y + 2.4, Y + 3, -.8, .7, tr, skip="blr"); w.dec(-.4, 1, Y + .2, Y + 12.8, 0, .5, tr, skip="bud"); w.dec(w.L - 1, w.L + .4, Y + .2, Y + 12.8, 0, .5, tr, skip="bud")
        mold(k, P, [(0, Y + 12.6), (.5, Y + 12.8), (.5, Y + 13.4), (2, Y + 14), (2, Y + 14.8), (-1, Y + 15.4)], tr, vox=True); slab(k, P, Y + 14, "c_wood", "c_white"); layer(k, P, Y + 14, Y + 15, 3); z = Y + 15
        lathe(k, cx, cx, [(10.4, z), (10.2, z + 2.5), (8.8, z + 6), (6.2, z + 8.8), (3.2, z + 10.4), (1.7, z + 10.9)], 16, C["roof"], soft=True, t=.95, sc=2.); [k.beam((cx + math.cos(a) * r0, z + h0, cx + math.sin(a) * r0), (cx + math.cos(a) * r1, z + h1, cx + math.sin(a) * r1), .5, .4, tr, vox=False, skip="lr") for a in [6.283 * (e + .5) / 8 for e in range(8)] for r0, h0, r1, h1 in ((10.5, 0, 8.9, 6), (8.9, 6, 3.2, 10.5))]
        lathe(k, cx, cx, [(1.8, z + 10.6), (1.6, z + 13), (2.1, z + 13.2), (0, z + 15.4)], 8, tr); B = [(cx - 9.5, Y, cx - 9.5, cx + 9.5, Y + 15, cx + 9.5), (cx - 7.5, Y + 15, cx - 7.5, cx + 7.5, Y + 22, cx + 7.5), (cx - 3, Y + 22, cx - 3, cx + 3, Y + 27, cx + 3)]
    if C["tower"] == "rotonda":  # открытая ротонда на колоннах
        lathe(k, cx, cx, [(12, Y), (12, Y + 2.4), (0, Y + 2.4)], 16, st, vox=False); layer(k, ngon(cx, cx, 11.6, 16), Y, Y + 2, 3); z = Y + 2.4
        for e in range(8): a = 6.283 * (e + .5) / 8; x, v = cx + math.sin(a) * 9.6, cx + math.cos(a) * 9.6; lathe(k, x, v, [(1.4, z), (1.05, z + .9), (.9, z + 9.5), (1.4, z + 10.4)], 7, tr); k.v[int(z):int(z + 11), int(v) - 1:int(v) + 1, int(x) - 1:int(x) + 1] = 4
        P = ngon(cx, cx, 11, 16); mold(k, P, [(-2.4, z + 10.4), (0, z + 10.4), (0, z + 12), (1.4, z + 12.8), (1.4, z + 13.3), (-1, z + 13.8)], tr); mold(k, P[::-1], [(2.4, z + 10.4), (2.4, z + 13)], tr); slab(k, P, z + 13, "c_white", "c_white"); layer(k, P, z + 10, z + 13, 4, 2.5); z += 13.3
        lathe(k, cx, cx, [(10.4, z), (10, z + 1.6), (8.4, z + 5.2), (5.6, z + 7.8), (2.6, z + 9.2), (1.2, z + 9.5)], 16, C["roof"], soft=True, sc=2.5); lathe(k, cx, cx, [(1.3, z + 9.3), (1.1, z + 11), (1.5, z + 11.2), (0, z + 14.4)], 8, tr); B = [(cx - 9.6, Y, cx - 9.6, cx + 9.6, z, cx + 9.6), (cx - 7.6, z, cx - 7.6, cx + 7.6, z + 5.5, cx + 7.6), (cx - 3, z + 5.5, cx - 3, cx + 3, z + 10, cx + 3)]
    if C["tower"] == "clock":  # башня с часами и шпилем, лицом на перекрёсток
        P = ngon(cx, cx, 12.2, 4, 0); T = sides(k, P); h = 15
        for e, w in enumerate(T):
            f = w.n[0] + w.n[2]; o = [(w.L / 2 - 2.5, w.L / 2 + 2.5, Y, Y + 8, None)] if f < -1 else [(w.L / 2 - 2, w.L / 2 + 2, Y + 2.6, Y + 7, "wtall")] if f > 1 else []; wall(w, 0, w.L, Y, Y + h, up, o, rev=tr); [case(w, *q_[:4], tr, "case") for q_ in o if q_[4]]; [w.dec(u, u + 2.2, Y + .2, Y + h - 1.4, 0, .6, tr, skip="bud") for u in (0, w.L - 2.2)]
            if f > -1: clock(w, w.L / 2, Y + 10.6, 3, .5)
            w.poly([(w.L / 2 - 5, Y + h + 1.4), (w.L / 2 + 5, Y + h + 1.4), (w.L / 2, Y + h + 4.4)], -3.5, .6, tr, skip=(0,))
        mold(k, P, [(0, Y + h - 1.6), (.8, Y + h - 1), (.8, Y + h - .5), (2, Y + h), (2, Y + h + .8), (-1, Y + h + 1.5)], tr, vox=True); slab(k, P, Y + h, "c_white", "c_white"); z = Y + h + .8; [urn(k, *(cx + (q_ - cx) * .9 for q_ in p_), z, tr, 1.1) for p_ in P]; Q = ngon(cx, cx, 6.6, 8, .5); D_ = sides(k, Q)
        for w in D_: wall(w, 0, w.L, z - 1, z + 6, up, [(w.L / 2 - 1.2, w.L / 2 + 1.2, z + 1.6, z + 5.2, "wtall")], rev=tr, inner=None)
        mold(k, Q, [(0, z + 5.4), (1.1, z + 6), (1.1, z + 6.6), (0, z + 7)], tr); lathe(k, cx, cx, [(6.6, z + 6), (4.4, z + 7.6), (2.6, z + 8.4), (1.5, z + 9.6), (.35, z + 13.4), (0, z + 14.4)], 8, "c_green", ph=0); B = [(cx - 8, Y, cx - 8, cx + 8, z, cx + 8), (cx - 5, z, cx - 5, cx + 5, z + 7, cx + 5), (cx - 2, z + 7, cx - 2, cx + 2, z + 12, cx + 2)]
    if C["tower"] == "bell":  # круглая башенка с колоколом-крышей
        P = ngon(cx, cx, 12.2, 12, .5); T = sides(k, P); h = Y + 5
        for e, w in enumerate(T): f = w.n[0] + w.n[2]; wall(w, 0, w.L, yt, h, up, [(w.L / 2 - 2.1, w.L / 2 + 2.1, yt + 3, yt + 11.4, "wtall")] if f > .2 else [], rev=tr); f > .2 and (arch(w, w.L / 2 - 2.1, w.L / 2 + 2.1, yt + 9.4, yt + 11.4, up, ring=tr, n=6, wd=.6), w.dec(.6, w.L - .6, yt + 2.4, yt + 3, -.8, .7, tr))
        mold(k, P, [(0, h - 2), (.5, h - 1.8), (.5, h - 1), (1.8, h - .4), (1.8, h + .4), (0, h + .8)], tr, vox=True); slab(k, P, h, "c_white", "c_white")
        lathe(k, cx, cx, [(13.2, h + .5), (12, h + 2), (11.4, h + 5), (9.6, h + 8.6), (6.4, h + 11), (3.2, h + 12.6), (2, h + 15)], 24, C["roof"], soft=True, sc=2.5); lathe(k, cx, cx, [(2.4, h + 15), (1.6, h + 15.8), (1.4, h + 18), (0, h + 24.5)], 8, "c_dark"); B = [(cx - 10.8, Y - 2, cx - 10.8, cx + 10.8, h + 2, cx + 10.8), (cx - 9, h + 2, cx - 9, cx + 9, h + 9, cx + 9), (cx - 3, h + 9, cx - 3, cx + 3, h + 18, cx + 3)]
    e = 5 if mans else .5; budka(k, sx - 1, sx + 10, m1 + e, zm, Y, 8.2, C["vent"], "r"); v = C["vent"]
    for a, b, q in ((16, 84, 0), (64, 92, 0), (90, 20, 0), (94, 56, 1), (30, 78, 1)): vent(k, a, b, Y, q, v)
    ant(k, 22, 78, Y); ant(k, 90, 34, Y); y = Y + (0 if mans else 3); q = a1 - c
    e, g, h = q - 2, q + (9.5 if i % 2 else 3.5), q + (16.5 if i % 2 else 9.5); k.mass = [(a0, 0, ai, e, y, a1), (ai, 0, a0, a1, y - .1, e), (e, 0, h, g, y, a1), (h, 0, e, a1, y - .1, g), (g, 0, g, h, y - .2, h), (e, 0, e, g, y - .3, h), (g, 0, e, h, y - .35, g), (sx - 1, y + .5, m1, sx + 10, Y + 8.5, zm)] + B[:2]  # угол двумя ступеньками. Коробки встык и без щелей, но середина каждой видимой стены не лежит внутри соседней коробки (иначе far выбросит всю стену)


# ================= osob =================
OSOB = (dict(up="sty", lo="lim", roof="rbd", ys=[3, 14, 25], z=(4, 36), pts=[(5, 0), (23, 0), (23, 2), (47, 2), (47, 0), (65, 0)], kind="portik"),
        dict(up="stb", lo="lim", roof="alr", ys=[2, 13, 23, 33], z=(6, 42), pts=[(5, 0), (65, 0)], kind="markiza"),
        dict(up="stp", lo="grr", roof="rbb", ys=[3, 14, 25], z=(5, 39), pts=[(6, 0), (64, 0)], kind="bashnya"),
        dict(up="ste", lo="trv", roof="rbl", ys=[3, 15, 27], z=(4, 36), pts=[(5, 0), (65, 0)], kind="kolonny"))


@model(70, 48, 50, 4)
def osob(k, i):
    C = OSOB[i]; up, lo, roof, ys, kd = C["up"], C["lo"], C["roof"], C["ys"], C["kind"]; z0, z1 = C["z"]; tr = "c_white"; pics = pk(i * 7 + 50); Y = ys[-1]; g0 = ys[0]; nf = len(ys) - 1; pts = [(x, z1 + d) for x, d in C["pts"]]; x0, x1 = pts[0][0], pts[-1][0]; pts += [(x1, z0), (x0, z0)]; W = sides(k, pts); F = [w for w in W if w.N[1] > .5]; cx = 35.; sx = 31; us = x1 - sx - 4.5; top = {"portik": Y + 10, "bashnya": Y + 10}.get(kd); Y1 = Y + 1
    for q, w in enumerate(W):
        L = w.L; front, back = w.N[1] > .5, w.N[1] < -.5; ox = w.a[0]; o0, o1 = [], []
        if L < 4: wall(w, 0, L, 0, g0, lo); wall(w, 0, L, g0, Y1, up); continue
        if front: X = {"portik": (11.2, 18.6, 27.6, 35, 42.4, 51.4, 58.8), "markiza": (11.3, 19, 27, 35, 43, 51, 58.7), "bashnya": (26.8, 35, 45), "kolonny": (9.6, 17.4, 26.6, 35, 43.4, 52.6, 60.4)}[kd]; cols = [(x - ox, 4.4 if kd != "bashnya" else (3, 5, 5.4)[e]) for e, x in enumerate(X) if ox < x < w.b[0]]
        elif back: cols = [(x1 - x, 4.6) for x in (11, 20, 48, 58.5)]
        else: cols = [(L / 2 + e * (L / 2 - 8), 4.6) for e in (-1, 0, 1)]
        cd = lambda j, e, c: front and abs(c + ox - cx) < 1
        for j in range(nf):
            for e, (c, b) in enumerate(cols):
                if cd(j, e, c) and j == 0: o1.append((c - 3, c + 3, g0, g0 + 8.6, None)); continue
                if kd == "bashnya" and (w.n[0] > .5 and c < 12): continue
                bal = front and j == 1 and (abs(c + ox - cx) < 1 and kd != "markiza" or kd == "portik" and abs(c + ox - cx) < 9) or front and kd == "markiza" and j == 2 and abs(c + ox - cx) < 9; a, d = wy(ys + [Y + 11], j, bal); o1.append((c - b / 2, c + b / 2, a, d, pics(e + q * 5, j, b) if not (kd == "kolonny" and j == 1) else "wtall"))
            if back: o1.append((us - 2.5, us + 2.5, g0, g0 + 8, None) if j == 0 else (us - 2.5, us + 2.5, ys[j] - (1 if j == 1 else 3.4), ys[j] + (5 if j == 1 else 4), "wstair"))
        if kd == "bashnya" and front: o1 += [(a, a + 5.2, ys[j], ys[j] + 8, None) for j in range(nf) for a in (w.L - 9, 9)]  # ходы в башенку и эркер
        d0 = [(a, b, 0, g0, None) for a, b, y, _, p in o1 if p is None and y == g0 and 0]; wall(w, 0, L, 0, g0, lo, d0); wall(w, 0, L, g0, Y1, up, o1, rev=tr, ext=.4 if not back else 0)
        steps = [(a - 1.4, b + 1.4, 0, g0, None) for a, b, y, _, p in o1 if p is None and y == g0]; course(w, 0, L, 0, g0 - .5, .6, lo, steps, skip="bd"); course(w, 0, L, g0 - .5, g0 + .1, .95, "stw", steps, skip="b")
        if not back: [w.quad(c - 1.5, c + 1.5, .7, g0 - .9, .64, "c_dark") for c, _ in cols if g0 > 2 and not (front and abs(c + ox - cx) < (4 if kd == "bashnya" else 17)) and not (kd == "bashnya" and w.n[0] > .5 and c < 12)]  # окошки подвала
        if kd in ("markiza", "kolonny") and not back: rust(w, 0, L, g0 + .3, ys[1] - 1, up, o1, 6, gap=.3, d=.4, t=1.02)
        for e, (a, b, c, d, p) in enumerate(o1):
            if p is None: continue
            j = max(j for j in range(nf) if ys[j] <= c + 3.5)
            if back: w.dec(a - .3, b + .3, c - .4, c, -.8, .6, tr, skip="bdlr"); continue
            S = {"portik": ("ear", "tri" if front and 23 < a + ox < 47 else "sand"), "markiza": ("key", "tri" if front else "sand", "ear"), "bashnya": ("sand", "ear"), "kolonny": ("key", "ear")}[kd][j]; case(w, a, b, c, d, tr, S, rich=front)
            if front and j == 1 and c > ys[1] + 1 and kd != "markiza": w.dec(a, b, c - 2, c - .8, 0, .25, tr)  # панель под окном
            if kd == "kolonny" and j == 1: arch(w, a, b, d - 1.7, d, up, n=6)
        if back: dver(w, us - 2.5, us + 2.5, g0, 8, "cnc", "door2", two=False, por="iron", wd=.5, step=.4, lamp=False); [pipe(k, w, u, 0, Y - 1) for u in (1.2, L - 1.2)]; [w.dec(u - 5, u + 5, 0, g0 + .2, .1, .8, "stw") for u in ()]; w.dec(41.4, 44.6, ys[1] + 1, ys[1] + 3.4, .2, 1.3, tr, skip="bd"); w.pic(41.5, 44.5, ys[1] + 1.1, ys[1] + 3.3, 1.32, "ac")
        else:
            for u, s_ in ((0, 1), (L, -1)):
                if kd != "bashnya" and not (kd == "portik" and front and 0 < abs(ox + u - cx) < 13) and not (kd == "kolonny"): quoin(w, u, ys[1] + 1.2 if kd == "markiza" else g0 + .4, Y - 2.4, tr, s_, h=2)
                if kd == "kolonny": pil(w, min(max(u, 1.2), L - 1.2), ys[1] + .8, Y - 2, tr, 1.9)
    # карниз, пояс
    op = [(x0, z0)] + pts[:-1]; y = ys[1]; mold(k, op, [(0, y - .9), (.5, y - .8), (1, y - .1), (1, y + .5), (0, y + .8)], tr, closed=False, cap=True); mold(k, pts, CORN(Y), tr, vox=True)
    if nf == 3: y = ys[2]; mold(k, op, [(0, y - .4), (.6, y), (.6, y + .4), (0, y + .6)], tr, closed=False, cap=True)
    for w in W: w.L > 4 and w.N[1] > -.5 and dent(w, .3, w.L - .3, Y - 1.55, Y - .7, .9, 2., tr, step=2.2, wd=1.)
    # внутри
    zi, ze = z0 + 2, z1 - 2; sz = zi + 1.5; zm = sz + 17; hl = (sx, sx + 9, sz + 4, sz + 16); wc = ("iny", "ing", "inp", "inb", "inw")
    for j, y in enumerate(ys):
        last = j == nf; roofed = kd in ("portik", "bashnya"); pl(k, x0 + 2, x1 - 2, zi, ze, y, "slabs" if j == 0 else "floor", "c_white" if j else None, hl if j and (roofed or not last) else None, 2. if j else 1.5)
        if kd == "portik": pl(k, 25, 45, ze, z1, y, "slabs" if j == 0 else "floor", "c_white" if j else None, sc=2.)
    k.fill(np.array((35, g0 / 2, (z0 + z1) / 2)), np.array(((x1 - x0) / 2 - 2, g0 / 2, (z1 - z0) / 2 - 2)), np.eye(3), 3)
    lest(k, sx, sz, ys if top else ys[:-1])
    for j, y in enumerate(ys if top else ys[:-1]):
        t = ys[j + 1] - 1 if j < nf else top - 1; m, g = wc[(i + j) % 5], wc[(i + j + 2) % 5]; e = 4 if j == nf else 0
        per(k, (sx - 1, zm), (sx - 1, zi + e), y, t, g, "inw", [(11.6, 16.6)] if not e else [(1, 6)]); per(k, (sx + 10, zi + e), (sx + 10, zm), y, t, m, "inw", [(.8, 5.8)] if not e else [(7, 12)])
        if j < nf: per(k, (x0 + 2, zm), (sx - 1, zm), y, t, m, g, [(14, 19)]); per(k, (sx + 10, zm), (x1 - 2, zm), y, t, g, m, [(4, 9)])
    y = g0; furn(k, "sofa", 14, 30, y); furn(k, "table", 20, 14, y); furn(k, "bar", 52, 30, y); furn(k, "shelf", 52, z0 + 4, y); y = ys[1]; furn(k, "bed", 12, 12, y); furn(k, "table", 52, 12, y); furn(k, "sofa", 50, 30, y); furn(k, "wardrobe", 22, z0 + 4, y)
    # крыша
    f = F[len(F) // 2]; uc = cx - f.a[0]; chim = lambda x, z, y0, y1: (k.box((x, (y0 + y1) / 2, z), (4.4, y1 - y0, 3), "fbr", skip="d", t=1.), k.box((x, y1 - .2, z), (5.2, .8, 3.8), "stw", t=1., vox=False), k.box((x, y1 + .5, z), (3, 1, 1.6), "c_dark", skip="d", vox=False))
    R0 = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]; SW = sides(k, R0)
    if top:  # мансарда с окнами
        J = inset(R0, 5); loft(k, R0, J, Y + 1.2, top, roof, sc=3); mold(k, J, [(.6, top - .4), (.6, top + .4), (-.6, top + .4)], "c_dark"); pl(k, J[0][0], J[1][0], J[2][1], J[0][1], top, "roof", "c_white", sc=2.5); rail(k, J, top + .3, 2.6, "iron", "c_dark", step=2.4, closed=True, vox=False)
        fr = {"portik": (14.6, 55.4), "bashnya": (17.5, 29.5, 42)}[kd]; [dorm(k, SW[0], x - x0, Y + 3, 4, 5, pics(e, 5), up, tr, roof, "arc" if kd == "portik" else "tri") for e, x in enumerate(fr)]
        for w in (SW[1], SW[3]): [dorm(k, w, w.L * u, Y + 3, 4, 5, pics(int(u * 9), 6), up, tr, roof, "arc" if kd == "portik" else "tri") for u in ((.3, .7) if kd == "portik" else (.27, .66) if w is SW[3] else (.65,))]
        [dorm(k, SW[2], x1 - x, Y + 3, 4, 5, pics(x, 7), up, tr, roof, "tri") for x in (15, 55)]; chim(18, z0 + 7, top - 6, top + 5); chim(53, z0 + 8, top - 6, top + 5); k.box((44, top + .8, z0 + 14), (6, 1.4, 5), "c_glass", t=1.3)
    else:  # вальмовая крыша из листового металла
        E = [(a + (x - 35) * 0 + (1.6 if a > 35 else -1.6), b + (1.6 if b > 20 else -1.6)) for a, b in R0 for x in (35,)]; h = 10 if kd == "markiza" else 9; zm_ = (z0 + z1) / 2; in_ = 19; RG = [(x0 + in_, zm_), (x1 - in_, zm_), (x1 - in_, zm_), (x0 + in_, zm_)]
        loft(k, E, RG, Y + 1, Y + 1 + h, roof, sc=1.2 if roof == "alr" else 3); k.box((35, Y + 1.2 + h, zm_), (x1 - x0 - 2 * in_ + 1, .5, .8), "c_dark", vox=False); chim(20, zm_ - 6, Y + 3, Y + 12.6 if kd == "markiza" else Y + 12); chim(50, zm_ - 6, Y + 3, Y + 12.6 if kd == "markiza" else Y + 12)
        for g in (-1, 1): k.beam((35 + g * (30 + 1.6), Y + 1.1, z1 + 1.6), (35 + g * 11, Y + 1.1 + h, zm_), .5, .4, "c_dark", vox=False); k.beam((35 + g * (30 + 1.6), Y + 1.1, z0 - 1.6), (35 + g * 11, Y + 1.1 + h, zm_), .5, .4, "c_dark", vox=False)
        s_ = SW[0]; b_ = Wal(k, s_.p2(0, 1.2), s_.p2(s_.L, 1.2)); [rail(k, [w.p2(.5, .8), w.p2(w.L - .5, .8)], Y + 1.4, 1.8, "iron", "c_dark", step=3, vox=False) for w in (SW[0], SW[1], SW[3])]
        if kd == "markiza": [dorm(k, SW[0], x - x0, Y + 3, 3.6, 3.6, "w2a", up, tr, "c_dark", "arc", back=9, d=-1.6) for x in (18, 52)]; w = SW[0]; w.box(24, 36, Y + 1, Y + 6, -3, .3, up, skip="d"); w.dec(23.4, 36.6, Y + 6, Y + 6.7, -3.4, .9, tr); clock(w, 30, Y + 8.4, 1.9, .3) if 0 else None; w.poly([(23.4, Y + 6.7), (36.6, Y + 6.7), (30, Y + 9.6)], -3, .6, tr, skip=(0,)); w.quad(25.4, 34.6, Y + 2, Y + 5.2, .34, tr); w.quad(26, 34, Y + 2.5, Y + 4.7, .38, up)
    # парадный вход у каждого свой
    w = f; u = uc
    if kd == "portik":  # крыльцо на четырёх колоннах, на нём балкон
        w.box(u - 11.4, u + 11.4, 0, g0 - .02, 0, 6.2, "lim", skip="b"); [w.box(u - 6, u + 6, 0, g0 - .5 * (j + 1), 6.2 + j, 7.2 + j, "grn", skip="bd") for j in range(5)]; [col(k, *w.p2(u + a, 5), g0, 13, tr, 1.05, 8) for a in (-10, -4.4, 4.4, 10)]; w.box(u - 11.6, u + 11.6, 13, 14, 0, 6.4, tr, skip="b"); mold(k, [w.p2(u - 11.6), w.p2(u - 11.6, 6.4), w.p2(u + 11.6, 6.4), w.p2(u + 11.6)], [(0, 13.1), (.6, 13.6), (.6, 14), (0, 14)], tr, closed=False); rail(k, [w.p2(u - 11.2), w.p2(u - 11.2, 6), w.p2(u + 11.2, 6), w.p2(u + 11.2)], 14, 3.4, "bal", tr, step=1.4, post=0)
        dver(w, u - 3, u + 3, g0, 8.6, tr, "door1", por="none", wd=.9, step=0); gable(k, w, 0, w.L, Y + 1.4, 7, 13, up, tr, roof); [(urn(k, *w.p2(u + a, 5.6), g0, "stw", 1.), k.blob((w.p2(u + a, 5.6)[0], g0 + 4, w.p2(u + a, 5.6)[1]), (2.7, 2.6, 2.7), "c_leafy", seed=a, sub=2, rough=.12, flat=False, vox=False)) for a in (-7.2, 7.2)]
    if kd == "markiza":
        dver(w, u - 3, u + 3, g0, 8.6, "stw", "door1", por="glass", wd=1.4, step=1.); balk(w, u, 23, ys[2], 3.8, "iron", tr, "c_dark", step=1.5)
        for a in (-8, 0, 8): w.dec(u + a - 2.2, u + a + 2.2, ys[2] + 2.6, ys[2] + 3.5, 3.8, 4.5, "c_brown", skip="bu"); [k.blob(w.at(u + a + z, ys[2] + 3.7, 4.1), (2.4, 1.5, 1.4), m, seed=a + z, sub=1, vox=False) for z, m in ((-1.1, "c_leafy"), (1, "c_red" if a else "c_leafy"))]
    if kd == "bashnya":
        dver(w, u - 3, u + 3, g0, 8.6, "stw", "door1", por="iron", wd=1.2, step=1.); erker(k, w, 11.5, 13, 3.6, ys, up, tr, pics, cap="iron", ww=5.4, base=lo); tx, tz, r = x1 - 5, z1 - 5, 8.2; P = ngon(tx, tz, r, 10, .5); h = Y + 6
        for e, t in enumerate(sides(k, P)):
            out = t.at(t.L / 2, 0)[0] > x1 - .6 or t.at(t.L / 2, 0)[2] > z1 - .6; O = [(t.L / 2 - 1.7, t.L / 2 + 1.7, y + 2.4, y + 9, pics(e, y)) for y in ys[:2]] + [(t.L / 2 - 1.5, t.L / 2 + 1.5, Y + 2, Y + 4.8, "w2a")]; O = O if out else []
            wall(t, 0, t.L, 0, g0, lo); wall(t, 0, t.L, g0, h, up, O, rev=tr, ext=.3); [case(t, *o[:4], tr, "key" if n < 2 else "sill", wd=.2, th=.3) for n, o in enumerate(O)]
        for y in ys[1:]: slab(k, inset(P, 1.8), y, "floor", "c_white")
        mold(k, P, [(0, g0 - .5), (.7, g0 - .5), (.7, g0), (0, g0 + .3)], "stw"); mold(k, P, [(0, ys[1] - .9), (.8, ys[1] - .1), (.8, ys[1] + .5), (0, ys[1] + .8)], tr); mold(k, P, [(0, Y - 1), (.9, Y), (.9, Y + .5), (0, Y + .9)], tr); mold(k, P, [(0, h - 1.4), (.5, h - 1), (1.6, h - .4), (1.6, h + .3), (0, h + .6)], tr, vox=True)
        lathe(k, tx, tz, [(9.8, h + .3), (7.2, h + 3.2), (4.2, h + 8), (.4, h + 14.6)], 20, roof, soft=True, sc=2.5); lathe(k, tx, tz, [(.35, h + 14.4), (.75, h + 15.2), (0, h + 16.6)], 6, "c_dark", vox=False)
    if kd == "kolonny":  # портик на два этажа
        w.box(u - 15.4, u + 15.4, 0, g0 - .02, 0, 7, "trv", skip="b"); [w.box(u - 12, u + 12, 0, g0 - .5 * (j + 1), 7 + j, 8 + j, "grn", skip="bd") for j in range(5)]; [col(k, *w.p2(u + a, 5.4), g0, Y - 1, tr, 1.25, 10) for a in (-13.6, -8.4, -4.2 + .4, 4.2 - .4, 8.4, 13.6)]; w.box(u - 15.4, u + 15.4, Y - 1, Y + 1, 0, 7, tr, skip="b"); mold(k, [w.p2(u - 15.4), w.p2(u - 15.4, 7), w.p2(u + 15.4, 7), w.p2(u + 15.4)], [(0, Y + .2), (.9, Y + .6), (.9, Y + 1.2), (0, Y + 1.4)], tr, closed=False); gable(k, w, u - 15.4, u + 15.4, Y + 1.3, 8, 15, up, tr, roof, d=7)
        dver(w, u - 3, u + 3, g0, 8.6, tr, "door1", por="flat", wd=1.1, step=0); balk(w, u, 9, ys[1], 3, "iron", tr, "c_dark")
    k.mass = [(x0, 0, z0, x1, Y + 1.4, z1)] + ([(x0 + 2.6, Y + 1.9, z0 + 2.6, x1 - 2.6, top + .3, z1 - 2.6)] if top else [(x0 + 5, Y + 1.9, z0 + 4, x1 - 5, Y + 5.5, z1 - 4), (x0 + 13, Y + 6, z0 + 10, x1 - 13, Y + 10, z1 - 10)])  # зазор в полстада: иначе far выбросит крышу под надстройкой
    if kd == "portik": k.mass += [(23.6, 0, z1 + .5, 46.4, 17, z1 + 6.4), (26, Y + 1.9, z1 - 2, 44, Y + 6, z1 + 2)]
    if kd == "bashnya": k.mass += [(tx - 6.4, 0, tz - 6.4, tx + 7.4, h, tz + 7.4), (tx - 4.6, h, tz - 4.6, tx + 4.6, h + 8, tz + 4.6)]
    if kd == "kolonny": k.mass += [(19.6, 0, z1 + .5, 50.4, Y + 1.4, z1 + 7), (25, Y + 1.9, z1 - 5, 45, Y + 6, z1 + 7.4)]
