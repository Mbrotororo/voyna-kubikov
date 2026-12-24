"""Большие сооружения города: недострой, башенный кран, многоуровневая парковка, заправка, трибуны стадиона, мосты через реку"""
from ckit import *
from ckit import _MAP

# ---------- общие приёмы ----------
def neat(k):
    """перед выпечкой собрать веера треугольников обратно в многоугольники и резать их по сетке кусков целиком: граней на треть меньше при любом шаге (see.py печёт по 32, сборка cpack.py по 16)"""
    old, S = k.bake, (k.W, k.H, k.D)
    def half(F, a, c, sg):
        o = []
        for q, e in zip(F, F[1:] + F[:1]):
            da, db = (q[0][a] - c) * sg, (e[0][a] - c) * sg
            if da >= 0: o.append(q)
            if da * db < 0: f = da / (da - db); o.append(tuple(x + (y - x) * f for x, y in zip(q, e)))
        return o
    def bake(cut=None, ao=18):
        g = k.grid if cut is None else cut; L, T = [], []
        for m, P, N, t, U in k.tri:
            if L and L[-1][0] == m and L[-1][1] == t and L[-1][2][0][0] is P[0] and L[-1][2][-1][0] is P[1]: L[-1][2].append((P[2], N[2], np.array(U[2], float)))
            else: L.append((m, t, [(p, n, np.array(u, float)) for p, n, u in zip(P, N, U)]))
        for m, t, F in L:
            parts = [F]
            for a in range(3) if g else ():
                lo, hi = min(q[0][a] for q in F), max(q[0][a] for q in F)
                for c in range((int(max(0, lo) // g) + 1) * g, min(S[a], int(math.ceil(hi))), g):
                    parts = [h for f in parts for h in ([f] if min(q[0][a] for q in f) > c - 1.2 or max(q[0][a] for q in f) < c + 1.2 else [half(f, a, c, s) for s in (1, -1)]) if len(h) > 2]
            for f in parts: T += [(m,) + tuple((f[0][e], f[i][e], f[i + 1][e]) for e in (0, 1)) + (t, (f[0][2], f[i][2], f[i + 1][2])) for i in range(1, len(f) - 1)]
        k.tri = T; return old(cut, ao)
    k.bake = bake
def bx(k, x0, x1, y0, y1, z0, z1, m, skip="", **q):
    """коробка по краям. Рисунок полосы начинается сверху коробки: меньше лишних разрезов"""
    if m in SKIN and not STRIP[SKIN[m]][4] and y1 - y0 > 2: q.setdefault("uv0", (RU.random() * 32, y1))
    q.setdefault("t", 1 + jit(.04)); k.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, skip=skip, **q)
def on(k, x0, x1, y0, y1, z, g, dep, m, skip="", **q):
    """накладка на стену z = const: торчит на dep в сторону g (1 к нам, -1 назад), спрятанная грань у стены не рисуется"""
    bx(k, x0, x1, y0, y1, *sorted((z, z + g * dep)), m, skip=skip + ("b" if g > 0 else "f"), **q)
def part(k, a, b, y0, y1, m="inw", door=None, th=1):
    """перегородка из точки a (x, z) в b вдоль оси, door (от, до) вдоль неё, проём высотой 8. Одна коробка на простенок, лишних граней нет"""
    a, b = (np.array(q, float) for q in (min(a, b), max(a, b))); ax = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1; L = b[ax] - a[ax]; e = ("l", "r") if ax == 0 else ("b", "f"); c = a[1 - ax]
    for p, q, lo, s in ([(0, L, y0, "")] if not door else [(0, door[0], y0, e[1]), (door[1], L, y0, e[0]), (door[0], door[1], y0 + 8, "d")]):
        if q - p < .05: continue
        X = (a[0] + p, a[0] + q, c - th / 2, c + th / 2) if ax == 0 else (c - th / 2, c + th / 2, a[1] + p, a[1] + q); bx(k, X[0], X[1], lo, y1, X[2], X[3], m, skip="".join(w for w in "ud" + e[0] + e[1] if w not in s), vm=4 if m in ("inw", "inb", "iny") else None, t=.97)
def line(k, a, b, vox):
    """ряд кубиков из a в b, каждый следующий касается прошлого гранью"""
    a, b = np.array(a, float), np.array(b, float); n = int(np.abs(b - a).max() * 3) + 1; p = None; S = (k.W, k.H, k.D)
    for i in range(n + 1):
        c = np.floor(a + (b - a) * i / n + 1e-6).astype(int); p = c.copy() if p is None else p
        for ax in (1, 0, 2):
            while True:
                if all(0 <= p[j] < S[j] for j in range(3)): k.v[p[1], p[2], p[0]] = vox
                if p[ax] == c[ax]: break
                p[ax] += 1 if c[ax] > p[ax] else -1
def rod(k, a, b, w, m, vox=0, h=None, ends=False, t=None):
    """труба или уголок из a в b; vox: из чего кубики (0 нет)"""
    t = 1 + jit(.05) if t is None else t
    if w <= .35 and not h and not ends: k.log(a, b, w * .6, m, n=3, ends=None, vox=False, smooth=False, t=t)
    else: k.beam(a, b, w, h or w, m, vox=False, skip="" if ends else "lr", t=t)
    vox and line(k, a, b, vox)
def rail(k, a, b, h=3.6, step=6, m="c_dark", mid=1, w=.25, vox=8):
    """перила из точки a в точку b (низ)"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L / step)); up = np.array((0, 1., 0))
    for j in range(n + 1): p = a + (b - a) * j / n; rod(k, p, p + up * h, w, m, vox)
    for j in range(mid + 1): rod(k, a + up * h * (j + 1) / (mid + 1), b + up * h * (j + 1) / (mid + 1), w, m, vox if j == mid else 0)
def slab(k, x0, x1, z0, z1, y, th=1, m="concrete", under="cnc", edge="cnc", hole=None):
    """перекрытие, у которого видны торцы"""
    plate(k, x0, x1, z0, z1, y, m=m, under=under, th=th, hole=hole); bx(k, x0, x1, y - th, y, z0, z1, edge, skip="ud", vox=False, uv0=(0, y))
    if hole: a, b, c, d = hole; [k.face(edge, [(p, y - th, r), (q, y - th, s), (q, y, s), (p, y, r)], np.array(n, float), .8) for p, r, q, s, n in ((a, c, a, d, (1, 0, 0)), (b, c, b, d, (-1, 0, 0)), (a, c, b, c, (0, 0, 1)), (a, d, b, d, (0, 0, -1)))]
def tri_truss(k, a, b, up, half, n, m, w=.5, vox=8):
    """стрела крана: два нижних пояса на расстоянии half от оси a-b (вдоль z), верхний пояс на высоте up, раскосы"""
    a, b = np.array(a, float), np.array(b, float); z = np.array((0, 0, half)); u = np.array((0, up, 0.)); P = [a + (b - a) * j / n for j in range(n + 1)]
    rod(k, a - z, b - z, w, m, vox); rod(k, a + z, b + z, w, m, vox); rod(k, P[0] + (P[1] - P[0]) / 2 + u, P[-1] - (P[1] - P[0]) / 2 + u, w, m, vox)
    for j in range(n):
        c = (P[j] + P[j + 1]) / 2 + u
        for s in (-1, 1): rod(k, P[j] + z * s, c, w * .55, m, vox if j % 2 == 0 else 0); rod(k, c, P[j + 1] + z * s, w * .55, m)
        rod(k, P[j] - z, P[j] + z, w * .55, m, vox)
def pallet(k, x, y, z, kind=0, ax=0):
    """поддон: 0 кирпич, 1 мешки, 2 блоки, 3 доски"""
    w, d = (5.4, 4.4) if ax == 0 else (4.4, 5.4)
    bx(k, x - w / 2 + .5, x + w / 2 - .5, y, y + .45, z - d / 2 + .1, z + d / 2 - .1, "board", skip="ud", vox=False, t=.5); bx(k, x - w / 2, x + w / 2, y + .45, y + .8, z - d / 2, z + d / 2, "board", vm=5, skip="d"); k.fill((x, y + .5, z), np.array((w / 2, .5, d / 2)), np.eye(3), 5)
    if kind == 0: bx(k, x - w / 2 + .3, x + w / 2 - .3, y + .8, y + 4.2, z - d / 2 + .3, z + d / 2 - .3, "brick", skip="d"); bx(k, x - w / 2 + .3, x + .4, y + 4.2, y + 4.9, z - d / 2 + .3, z + .6, "brick", skip="d", vox=False)
    elif kind == 2: bx(k, x - w / 2 + .2, x + w / 2 - .2, y + .8, y + 5, z - d / 2 + .2, z + d / 2 - .2, "lim", skip="d")
    elif kind == 3: [bx(k, x - w / 2 - 2, x + w / 2 + 2 - q, y + .8 + q * .6, y + 1.35 + q * .6, z - d / 2 + q * .3, z + d / 2 - q * .4, "board", skip="d", vox=q == 1) for q in range(3)]
    else:
        for q in range(3): k.bag((x + ((-.25, .25, 0)[q]) * w, y + (1.6, 1.6, 2.8)[q], z), (w * .5, 1.6, d * .95), "canvas", ax=2)


def crop(k, r, P, n, t=1., sh="cbill"):
    """кусок листа (x0, y0, x1, y1 в стадах листа) на четырёхугольник P (низ слева, низ справа, верх справа, верх слева)"""
    a, b, c, d = (q / 32 for q in r); k.face(sh, P, np.array(n, float), t, uv=[(a, d), (c, d), (c, b), (a, b)])
def car(k, x, y, z, face="f", col="c_red", van=False):
    """машина стоит серединой в (x, z), носом в сторону face: покатый капот, арки, литые диски"""
    L, W, h = 15.6, 6.6, 7 if van else 5.4; hx, hz = (W / 2, L / 2) if face in "fb" else (L / 2, W / 2); w = Side(k, face, x - hx, x + hx, z - hz, z + hz); b = Side(k, _MAP[face]["b"], x - hx, x + hx, z - hz, z + hz); at = w.at
    # кузов: борт одним многоугольником, сверху полосы от бампера до бампера
    Q = [(-.25, .95), (0, 1.5), (-.1, 2.55), (-.9, 3.05), (-4.6, 3.6), (-15.2, 3.7), (-15.5, 3.2), (-15.6, 1.6), (-15.3, .95)]
    for u, n in ((0, -w.u3), (W, w.u3)): k.face(col, [at(u, y + v, d) for d, v in Q], n, .97)
    for (d0, v0), (d1, v1) in zip(Q, Q[1:]): n = w.n * (v0 - v1) * (1 if v1 > v0 else 1) + np.array((0, d0 - d1, 0.)); n = w.n * (v1 - v0) + np.array((0, abs(d1 - d0), 0.)) if v1 >= v0 else -w.n * (v0 - v1) + np.array((0, abs(d1 - d0), 0.)); n[1] = abs(n[1]); n /= np.linalg.norm(n); k.face(col, [at(0, y + v0, d0), at(W, y + v0, d0), at(W, y + v1, d1), at(0, y + v1, d1)], n, 1.02)
    # фары, решётка, фонари, номера
    e = .04; P = lambda s, a, c, v0, v1, d: [s.at(a, y + v0, d), s.at(c, y + v0, d), s.at(c, y + v1, d), s.at(a, y + v1, d)]
    crop(k, (.2, 16.75, 7.8, 18.05), P(w, .15, W - .15, 1.62, 2.5, e), w.n); crop(k, (2.1, 18.1, 5.95, 19.4), P(w, 1.7, W - 1.7, .98, 1.6, e), w.n)
    for a, c, r in ((.1, 1.6, (8.1, 16.6, 10.3, 18.)), (W - 1.6, W - .1, (13.7, 16.6, 15.9, 18.)), (W / 2 - 1.1, W / 2 + 1.1, (10.6, 16.8, 13.4, 17.9))): crop(k, r, P(b, a, c, 2.2, 3.1, .12), b.n)
    b.box(.2, W - .2, y + .95, y + 1.5, -.1, .12, "c_dark", vox=False, skip="b")
    # крыша и стёкла
    p, q, r, s = (-15, -3.6, -14.7, -5.8) if van else (-14.2, -4.4, -11.8, -7.6); g = .2; o = .75; m, T = y + 3.62, y + h; A = [at(g, m, q), at(W - g, m, q), at(W - g, m, p), at(g, m, p)]; B = [at(o, T, s), at(W - o, T, s), at(W - o, T, r), at(o, T, r)]; C = (A[0] + A[2]) / 2
    for i in range(4):
        j = (i + 1) % 4; P_ = [A[i], A[j], B[j], B[i]]; n = np.cross(P_[1] - P_[0], P_[3] - P_[0]); n = n / np.linalg.norm(n); n = n if n @ (P_[0] - C) > 0 else -n; k.face(col, P_, n, .95); f = lambda a, v: (P_[0] * (1 - a) + P_[1] * a) * (1 - v) + (P_[3] * (1 - a) + P_[2] * a) * v + n * .05
        for a, c in (((.07, .93),) if i % 2 == 0 else ((.09, .49), (.53, .9))): k.face("c_glass", [f(a, .1), f(c, .1), f(c, .88), f(a, .88)], n, 1)
    k.face(col, B, np.array((0, 1., 0)), 1.04)
    # кубики
    w.fill(0, W, math.floor(y + 1), math.floor(y + 3.6), -L, 0, 8); w.fill(1, W - 1, math.floor(y + 3.6), math.floor(T), p, q, 8); w.fill(1, W - 1, math.floor(y), math.floor(y) + 1, -L + 1, -1, 12)
    # колёса: диск с листа машин, покрышка, чёрная арка
    for i, d in enumerate((-2.9, -12.5)):
        for u, sg in ((0, -1), (W, 1)):
            n = w.u3 * sg; c = lambda r, a, e: at(u + sg * e, y + 1.3 + math.sin(a) * r, d + math.cos(a) * r); k.face("c_black", [c(1.62, a, .03) for a in np.linspace(-.22, math.pi + .22, 7)], n, .8); O = [2 * math.pi * j / 9 for j in range(9)]
            k.face("cbill", [c(1.3, a, .16) for a in O], n, 1., uv=[((18 + 4 * i + math.cos(a) * 1.86) / 32, (18 - math.sin(a) * 1.86) / 32) for a in O]); [k.face("c_rubber", [c(1.3, a, .16), c(1.3, f, .16), c(1.3, f, -.9), c(1.3, a, -.9)], [w.n * math.cos(v) + np.array((0, math.sin(v), 0)) for v in (a, f, f, a)], 1.) for a, f in zip(O, O[1:] + O[:1])]
def sloped(k, x0, x1, z0, z1, a, b, th, m, top=None, vth=2):
    """наклонная плита вдоль x: верх на высоте a у x0 и b у x1, толщина th; vth: сколько кубиков в толщину"""
    n = np.array((a - b, x1 - x0, 0.)); n /= np.linalg.norm(n); P = lambda e, z: [(x0, a - e, z), (x1, b - e, z)]
    k.face(top or m, [(x0, a, z1), (x1, b, z1), (x1, b, z0), (x0, a, z0)], n, 1.); k.face(m, [(x0, a - th, z0), (x1, b - th, z0), (x1, b - th, z1), (x0, a - th, z1)], -n, .85)
    for z, g in ((z1, 1), (z0, -1)): q = P(th, z) + P(0, z)[::-1]; k.face(m, q if g > 0 else q[::-1], np.array((0, 0, float(g))), .95, st=[(x, (a + (b - a) * (x - x0) / (x1 - x0)) - y) for x, y, _ in (q if g > 0 else q[::-1])] if m in SKIN and not STRIP[SKIN[m]][4] else None)
    for x in range(int(x0), int(x1)): y = round(a + (b - a) * (x + .5 - x0) / (x1 - x0)); k.v[max(0, y - vth):y, int(z0):int(z1), x] = MAT[top or m][2]
def letter_p(w, u, y, h, d, m="c_white"):
    """буква P из плашек (знак парковки)"""
    e = h * .2; [w.box(u + a * h, u + b * h, y + c * h, y + f * h, 0, d, m, vox=False) for a, b, c, f in ((0, .2, 0, 1), (.2, .55, .8, 1), (.2, .55, .38, .58), (.5, .7, .45, .93))]


def doorway(w, u0, u1, y0, y1, yt, m, inner="inw", th=2, leaf="c_dark", side=1):
    """настоящий проём в стене w от y0 до y1, стена над ним до yt, откосы и распахнутая створка справа (side 1) или слева (-1)"""
    w.wall(u0, u1, y1, yt, m, th, inner); at = w.at
    for P, n in (([at(u0, y0, 0), at(u0, y0, -th), at(u0, y1, -th), at(u0, y1, 0)], w.u3), ([at(u1, y0, -th), at(u1, y0, 0), at(u1, y1, 0), at(u1, y1, -th)], -w.u3), ([at(u0, y1, -th), at(u1, y1, -th), at(u1, y1, 0), at(u0, y1, 0)], np.array((0, -1., 0)))): w.k.face("c_frame", P, n, .9)
    a = u1 if side > 0 else 2 * u0 - u1; w.box(a, a + u1 - u0, y0 + .1, y1 - .2, .25, .55, leaf, vox=False); leaf == "glass" and [w.box(a, a + u1 - u0, p, p + .35, .2, .6, "c_frame", vox=False) for p in (y0, y1 - .5)]


# ---------- недострой ----------
def infill(w, u0, u1, y0, y1, m, kind, r, th=2, d=-1, pic=None):
    """простенок между колоннами: 1 окно, 2 дверной проём, 3 кладка не закончена, 4 глухой, 5 низкая стенка"""
    a, b = d - th, d; c, e, s, t = {1: (u0 + 3, u1 - 3, y0 + 2.6, y0 + 8.6), 2: (u0 + 3.5, u1 - 3.5, y0, y0 + 8.4)}.get(kind, (0, 0, 0, 0)); T = 1 + r.uniform(-.05, .05)
    if kind in (1, 2):
        s > y0 and w.box(u0, u1, y0, s, a, b, m, skip="lrd", t=T); w.box(u0, c, s, y1, a, b, m, skip="lud", t=T); w.box(e, u1, s, y1, a, b, m, skip="rud", t=T); w.box(c, e, t + .8, y1, a, b, m, skip="lru", t=T); w.box(c - .8, e + .8, t, t + .8, a - .05, b + .08, "cnc", skip="lru")
        if pic: w.pic(c, e, s, t, d - .8, pic)
    elif kind == 3:
        n = 4; f = r.random() < .5; g = r.uniform(5, 7.5)
        for j in range(n): h = g - (j if f else n - 1 - j) * 1.5; h = max(1, round(h)); p, q = u0 + (u1 - u0) * j / n, u0 + (u1 - u0) * (j + 1) / n; w.box(p, q, y0, y0 + h, a, b, m, skip="d" + ("l" if j and f is False else "") + ("r" if j < n - 1 and f else ""), t=T)
    elif kind == 4: w.box(u0, u1, y0, y1, a, b, m, skip="lrud", t=T)
    elif kind == 5: w.box(u0, u1, y0, y0 + 3, a, b, m, skip="lrd", t=T)

def scaffold(k, x0, n, lv, z0, z1, bay=8, net=(), r=None, top=None, loose=()):
    """леса вдоль x: n пролётов, настилы на высотах lv; net: пролёты, закрытые сеткой, loose: (ярус, пролёт), где угол полотнища сорван"""
    top = top or lv[-1] + 5; x1 = x0 + n * bay
    for j in range(n + 1):
        for z in (z0, z1): rod(k, (x0 + j * bay, 0, z), (x0 + j * bay, top, z), .3, "c_steel", 8)
        bx(k, x0 + j * bay - .7, x0 + j * bay + .7, 0, .3, z1 - .7, z1 + .7, "board", vox=False, skip="d")
    for q, y in enumerate(lv):
        bx(k, x0, x1, y - .35, y, z0 + .3, z1 - .3, "board", vox=False, skip="lr"); k.fill(((x0 + x1) / 2, y - .5, (z0 + z1) / 2), np.array(((x1 - x0) / 2, .5, (z1 - z0) / 2 + .5)), np.eye(3), 5)
        for h in (0, 3.6): rod(k, (x0, y + h, z1), (x1, y + h, z1), .24, "c_steel")
        rod(k, (x0, y, z0), (x1, y, z0), .24, "c_steel")
        for j in range(n):
            if (j + q) % 3 == 0: rod(k, (x0 + j * bay, y, z1 + .1), (x0 + j * bay + bay, y + 10, z1 + .1), .2, "c_orange")
        a = x0 + (1.2 if q % 2 else (n - 1) * bay + 3); [rod(k, (a + e, y - 10.8, z0 + .9), (a + e, y + 3, z0 + .9), .2, "c_orange") for e in (0, 1.8)]; [rod(k, (a, y - 9.6 + 1.6 * e, z0 + .9), (a + 1.8, y - 9.6 + 1.6 * e, z0 + .9), .16, "c_orange") for e in range(7)]  # лестница с яруса на ярус
    for q, y in list(enumerate(lv))[::2]:  # сетка складками, полотнища по два этажа внахлёст
        for j in net:
            up = (22.4 if q < len(lv) - 1 else 13); a = x0 + j * bay; T = r.uniform(.9, 1.12); lo = r.choice((-.8, -.5, -1.4)); Z = [[z1 + .45 + (r.uniform(.15, .9) if s in (1, 2) else 0) for s in range(4)] for _ in (0, 1)]; Y = [y + up] * 4; o = r.random() * 32
            if (q, j) in loose: Y = [y + up, y + up * .82, y + up * .6, y + up * .42]; Z[1] = [z1 + .45, z1 + 1, z1 + 1.5, z1 + 1.1]
            for s in range(3):
                P = [(a + bay * s / 3, y + lo, Z[0][s]), (a + bay * (s + 1) / 3, y + lo, Z[0][s + 1]), (a + bay * (s + 1) / 3, Y[s + 1], Z[1][s + 1]), (a + bay * s / 3, Y[s], Z[1][s])]; e = np.cross(np.array(P[1]) - P[0], np.array(P[3]) - P[0]); e /= np.linalg.norm(e); st = [(o + p[1], (p[0] - a) * .45 + .1) for p in P]
                for A in ((0, 1, 2), (0, 2, 3)): k.face("leaf", [P[i] for i in A], e, T * (1, .86, 1.08)[s], st=[st[i] for i in A]); k.face("leaf", [tuple(np.array(P[i]) - (0, 0, .06)) for i in A[::-1]], -e, T * .75, st=[st[i] for i in A[::-1]])
            (q, j) in loose or k.fill((a + bay / 2, y + (up + lo) / 2, z1 + 1), np.array((bay / 2, (up - lo) / 2, .5)), np.eye(3), 21)

@model(110, 124, 62, 2)
def stroika(k, i):
    neat(k)
    r = random.Random(31 + i * 7); X = [16.5 + 16 * j for j in range(6)]; Z = [8.5, 32.5, 48.5]; x0, x1, z0, z1 = 14, 99, 6, 51; n = 9 if i == 0 else 7; F = [1 + 11 * j for j in range(n + 1)]; M = "fbr" if i == 0 else "lim"
    hole = (52, 62, 13, 26); core = ((51, 52, 13, 27), (62, 63, 13, 27), (52, 62, 26, 27))
    bx(k, x0 - 1, x1 + 1, 0, .9, z0 - 1, z1 + 1, "cnd", skip="d")
    for j, y in enumerate(F): slab(k, x0, x1, z0, z1, y, hole=hole if j else None, m="concrete" if j < 2 else "cnd", under="cnc" if j < 3 else "c_silver")
    for y in F[:-1]:
        for x in X:
            for z in Z: bx(k, x - 1.5, x + 1.5, y, y + 10, z - 1.5, z + 1.5, "cnc", skip="ud")
        for a, b, c, d in core: bx(k, a, b, y, y + 10, c, d, "cnd", skip="ud" + ("lr" if b - a > 5 else ""))
    stairs(k, 52, 9, F, w=10, l=17)
    # верх: выпуски арматуры, у второго варианта опалубка следующего этажа и шахта лифта
    y = F[-1]
    for x in X:
        for z in Z:
            h = y
            if i == 1 and x < 50: h = y + 10; bx(k, x - 1.5, x + 1.5, y, h, z - 1.5, z + 1.5, "cnc", skip="d")
            for a in (-1, 1):
                for b in (-1, 1): rod(k, (x + a, h, z + b), (x + a + r.uniform(-.3, .3), h + r.uniform(3.4, 5.4), z + b + r.uniform(-.3, .3)), .24, "rust")
            bx(k, x - 1.15, x + 1.15, h + 1.8, h + 2, z - 1.15, z + 1.15, "rust", vox=False, skip="ud")
    if i == 1:
        for a, b, c, d in core: bx(k, a, b, y, y + 17, c, d, "cnd", skip="d" + ("lr" if b - a > 5 else ""))
        slab(k, 14, 50, 6, 51, y + 11, m="plank", under="board", edge="board")
        for x in range(20, 50, 8):
            for z in (15, 24, 40): rod(k, (x + .5, y, z + .5), (x + .5, y + 10, z + .5), .32, "c_orange", 8)
        for q in range(8): rod(k, (16, y + 11.3, 10 + q * 5), (48, y + 11.3, 10 + q * 5), .22, "rust"); rod(k, (17 + q * 4.2, y + 11.5, 8), (17 + q * 4.2, y + 11.5, 49), .22, "rust")
        rail(k, (14.5, y + 11, 50.5), (49.5, y + 11, 50.5), m="c_orange", step=9); rail(k, (14.5, y + 11, 6.5), (14.5, y + 11, 50.5), m="c_orange", step=9); rail(k, (52, y, 50.5), (98.5, y, 50.5), m="c_orange", step=9); rail(k, (98.5, y, 28), (98.5, y, 50.5), m="c_orange", step=9)
    else:
        for a, b in (((14.5, 6.5), (98.5, 6.5)), ((98.5, 28), (98.5, 50.5)), ((14.5, 6.5), (14.5, 50.5)), ((80, 50.5), (98.5, 50.5))): rail(k, (a[0], y, a[1]), (b[0], y, b[1]), m="c_orange", step=9)
    # стены между колоннами: внизу сложены, выше кладка обрывается
    for s in "fblr":
        w = Side(k, s, x0, x1, z0, z1); C = [(a + 1.5, b - 1.5) for a, b in zip(X, X[1:])] if s in "fb" else [(10, 20.5), (20.5, 31), (34, 47)]; o = x0 if s in "fb" else z0; C = [(a - o, b - o) if s in "fl" else (w.L - b + o, w.L - a + o) for a, b in C]; C.sort()
        for j, y in enumerate(F[:-1]):
            for g, (a, b) in enumerate(C):
                lift = s == "r" and g > 0
                p = j / n + r.uniform(-.16, .16) + (.16 if s == "f" else -.2 if s == "b" else 0); kind = 1 if p < .5 else 3 if p < .68 else 5 if p < .76 else 0; kind = 4 if kind == 1 and s in "lr" and g == i else kind
                if j == 0: kind = 2 if s in "fb" and g in (1, 3) else 0 if s == "f" and g == 2 else 1
                if lift: kind = 0  # сюда причаливает подъёмник
                if kind: infill(w, a, b, y, y + 10, M, kind, r, pic="wdark" if kind == 1 and 0 < j < 3 and s != "f" and (g + j) % 4 else None)
                if j and kind in (0, 3) and not lift: [rod(k, w.at(a, y + h, -.6), w.at(b, y + h, -.6), .24, "c_orange") for h in ((3.4, 1.8) if s in "fr" else (3.4,))]
    if i == 1:  # отделка нижних этажей кассетами, окна уже стоят, последняя полоса ещё не закрыта
        w = Side(k, "f", x0, x1, z0, z1 + 1, oy=34); w.windows(0, w.L, 11, 34, "alw", [(x - x0 + 4.5, x - x0 + 11.5) for x in X[:-1]], levels(12, 2, 2.6, 6), "wdark", th=1, inner=None, rev="c_dark"); [w.box(a - .3, b + .3, y - .32, y - .02, -.2, .5, "c_silver", vox=False, skip="b") for a, b in [(x - x0 + 4.5, x - x0 + 11.5) for x in X[:-1]] for y in (14.6, 25.6)]
        for q in range(11): w.box(2 + q * 8, 2.35 + q * 8, 34, 41 + (q * 5 % 3) * 2, -.6, -.1, "c_silver", vox=False, skip="b")  # направляющие под следующие кассеты
        bx(k, x0, x1, 10.6, 11, z1, z1 + 1.1, "c_silver", vox=False, skip="b")
    # этажи: перегородки, поддоны, бочки, лампы на времянке
    for j, y in enumerate(F[:-1]):
        if j < 4: part(k, (66, 32.5), (95, 32.5), y, y + 10, M, door=(6 + j % 3 * 7, 11 + j % 3 * 7)); part(k, (80.5, 34), (80.5, 47), y, y + 10, M, door=(3, 8)); part(k, (18, 32.5), (47, 32.5), y, y + 10, M, door=(17, 22))
        for q in range(1 if j % 3 else 2): pallet(k, (70, 88, 24, 40, 29)[(j * 2 + q * 3) % 5] + r.uniform(-1.5, 1.5), y, (41, 40, 19)[(j + q) % 3] + r.uniform(-2, 2), (j + q * 2 + i) % 4, r.randrange(2))
        if j % 3 == 0: x, z = r.choice(((40, 42), (90, 44), (70, 20))); k.log((x, y, z), (x, y + 4.2, z), 1.4, ("rust", "c_blue")[j // 3 % 2], n=8, ends="c_dark")
        if j < 5: [bx(k, x - .35, x + .35, y + 8.6, y + 9.4, z - .35, z + .35, "lampY", vox=False, skip="u") or bx(k, x - .15, x + .15, y + 9.4, y + 10, z - .15, z + .15, "c_black", vox=False, skip="ud") for x, z in ((57, 11), (40, 40), (74, 24))]
    for q in range(4): pallet(k, (72, 86, 90, 30 if i == 0 else 58)[q], F[-1], (40, 20, 42, 40)[q], (0, 3, 2, 1)[q])
    # леса и сетка на фасаде
    if i == 0: scaffold(k, 14.5, 8, F[1:-1], 52.5, 56.5, net=range(6), r=r, top=F[-1] + 4, loose=((2, 5), (6, 3), (6, 4)))
    else: scaffold(k, 50.5, 6, F[1:], 53.5, 57.5, net=range(1, 6), r=r, top=F[-1] + 5, loose=((2, 1), (4, 1)))
    # рукав для мусора сзади и бункер под ним
    for q in range(int(F[-1] - 8) // 6): y = 6 + q * 6; k.log((90, y, 3.4), (90, y + 6.6, 3.4), .85, "c_orange", n=7, r2=1.4, ends=None, vox=False, t=1 if q % 2 else .88)
    k.log((90, F[-1] - 1, 3.4), (90, F[-1] + 1.6, 3.4), 1.3, "c_orange", n=7, r2=2, ends=None, vox=False)
    for y in F[1:]: rod(k, (90, y - .5, 3.4), (90, y - .5, 6), .4, "c_steel")
    for a, b, c, d in ((84, 96, .8, 1.2), (84, 96, 5, 5.4), (84, 84.4, 1.2, 5), (95.6, 96, 1.2, 5)): bx(k, a, b, .4, 4.6, c, d, "c_blue" if i else "rust", vox=False, skip="d")
    k.fill((90, 2, 3), np.array((6, 2, 2)), np.eye(3), 8); bx(k, 84.4, 95.6, .5, 3.6, 1.2, 5, "concrete", vox=False, skip="dlrbf", t=.8); k.blob((90, 3.6, 3.2), (7, 2.4, 3.2), "concrete", seed=4, sub=1, base=0, vox=False, t=.85)
    # подъёмник справа: мачта, клеть, мостики на этажах
    top = 110 if i == 0 else 93; mx, mz = 103, 14
    for a in (-1, 1):
        for b in (-1, 1): bx(k, mx + a - .18, mx + a + .18, 0, top, mz + b - .18, mz + b + .18, "c_yellow", vox=False, skip="ud")
    k.fill((mx, top / 2, mz), np.array((1, top / 2, 1)), np.eye(3), 8)
    for q in range(int(top / 7)):
        for a, b, c, d in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1)): rod(k, (mx + a, q * 7, mz + b), (mx + c, q * 7 + 7, mz + d), .2, "c_yellow")
    for y in F[1:]: bx(k, 99, mx, y - 1, y - .5, mz - .4, mz + .4, "c_steel", vm=8, skip="l"); bx(k, 98.2, 98.6, y, y + 4, 17, 25, "c_red" if i else "c_orange", vox=False); bx(k, 99, 100.4, y - .4, y, 17, 25, "board", vox=False, skip="l")
    cy = F[5] if i == 0 else F[3]; cb = "c_orange" if i == 0 else "c_red"; k.fill((104.5, cy + 4, 20.5), np.array((4, 4.5, 4.5)), np.eye(3), 8); k.air(101.5, cy + 1, 17, 107.5, cy + 8, 24); k.fill((mx, cy + .5, 16), np.array((1, .5, 1)), np.eye(3), 8)
    bx(k, 100.5, 108.5, cy - .5, cy, 16, 25, "c_steel", vox=False); bx(k, 100.5, 108.5, cy + 8.5, cy + 9.2, 16, 25, cb, vox=False)
    for x in (100.8, 108.2):
        for z in (16.3, 20.5, 24.7): bx(k, x - .25, x + .25, cy, cy + 8.5, z - .25, z + .25, cb, skip="ud", vox=False)
        bx(k, x - .1, x + .1, cy, cy + 4, 16.4, 24.6, cb, vox=False)
    for q in range(7): rod(k, (101 + q * 1.2, cy, 24.7), (101 + q * 1.2, cy + 8.5, 24.7), .2, cb)
    bx(k, 100, 109, 0, 1.4, 9, 27, "cnd", skip="d"); k.box((mx, top + .5, mz), (1, 1, 1), "lampR", vox=False)
    # двор: бытовки в два яруса с наружной лестницей, поддоны, песок
    for q, m in enumerate(("rbb", "rbl") if i == 0 else ("rbl", "rbd")):
        y = q * 8.6; bx(k, 1, 11, y, y + 8, 8, 30, m, skip="d"); bx(k, .8, 11.2, y + 8, y + 8.5, 7.8, 30.2, "c_dark", vm=8); k.air(2, math.floor(y) + 1, 9, 10, math.floor(y) + 7, 29); k.pic("door2", [(2, y + .3, 30.06), (5.4, y + .3, 30.06), (5.4, y + 7, 30.06), (2, y + 7, 30.06)], (0, 0, 1)); k.pic("w2b", [(6.6, y + 2.6, 30.06), (10.2, y + 2.6, 30.06), (10.2, y + 6.4, 30.06), (6.6, y + 6.4, 30.06)], (0, 0, 1))
        for z in (11, 21): k.pic("w2a", [(.94, y + 2.6, z), (.94, y + 2.6, z + 5), (.94, y + 6.6, z + 5), (.94, y + 6.6, z)], (-1, 0, 0))
        bx(k, 11, 11.8, y + 3.4, y + 5.6, 12, 15.4, "c_white", vox=False, skip="l"); [bx(k, .9, 1.3, y, y + 8, z, z + .5, "c_dark", vox=False, skip="r") for z in (8, 29.5)]
    for q in range(9): bx(k, 1.4, 5.4, .3 + q * 1.02, .6 + q * 1.02, 40 - q * 1.1, 41.2 - q * 1.1, "c_steel", vox=False)
    for x in (1.3, 5.5): k.beam((x, 0, 41.2), (x, 9, 31.6), .25, .8, "c_steel", vox=False, t=1); rod(k, (x, 4, 41), (x, 13, 31.5), .22, "c_orange"); rod(k, (x, 0, 41), (x, 4, 41), .22, "c_orange"); rod(k, (x, 9.2, 31.8), (x, 13, 31.8), .22, "c_orange"); rod(k, (x, 0, 31.6), (x, 9, 31.6), .3, "c_steel")
    [k.fill((3.5, .5 + q, 40.5 - q * 1.1), np.array((2, .5 + (q > 0), .6)), np.eye(3), 8) for q in range(9)]; bx(k, 1.2, 5.6, 8.8, 9.2, 30, 32, "c_steel", vm=8); k.fill((3.5, 4.5, 31.5), np.array((2, 4.5, .5)), np.eye(3), 8)
    pallet(k, 84 if i == 0 else 20, 0, 56.5, 0); pallet(k, 92 if i == 0 else 29, 0, 56, 2); k.blob((102 if i == 0 else 40, 0, 50), (13, 7, 10), "sandb", seed=3 + i, base=0, vox=False, sub=2, rough=.14, flat=False) if i == 0 else k.blob((41, 0, 57), (13, 7, 8), "sandb", seed=4, base=0, vox=False, sub=2, flat=False, rough=.14)
    H = F[-1]; k.mass = [(102, 0, 13, 104, top, 15), (1, 0, 8, 11, 17.6, 30), (14, 0, 6, (63, 58)[i], H, 52), ((63, 58)[i], 0, 6, 99, H, 52)] + ([] if i == 0 else [(14, H, 6, 49.6, H + 11, 51), (50, H, 13, 63, H + 17, 27)])  # сетку на лесах снимок стены захватывает сам


# ---------- башенный кран ----------
@model(100, 190, 20, 1)
def kran(k, i):
    neat(k)
    cx, cz, h = 74, 10, 4; top = 158; Y = "c_yellow"; n = 19; st = (top - 6) / n
    # опора: крест и бетонные грузы
    bx(k, 62, 86, 0, 1.5, 1, 19, "cnd", skip="d")
    for x in (64, 79): bx(k, x, x + 5, 1.5, 6, 2, 18, "cnc"); [bx(k, x - .1, x + 5.1, 2.9 + q * 1.5, 3.05 + q * 1.5, 1.9, 18.1, "c_dark", vox=False) for q in range(2)]
    bx(k, 69, 79, 1.5, 6, 5, 15, Y); bx(k, 63.5, 84.5, 6, 7, 9, 11, Y, vm=8)
    C = [(-h + .8, -h + .8), (h - .8, -h + .8), (h - .8, h - .8), (-h + .8, h - .8)]
    for a, b in C: bx(k, cx + a - .7, cx + a + .7, 6, top, cz + b - .7, cz + b + .7, Y, skip="ud", vox=False); k.fill((cx + a * 3 / 3.2, (6 + top) / 2, cz + b * 3 / 3.2), np.array((1, (top - 6) / 2, 1)), np.eye(3), 8)
    for q in range(n + 1):
        y = 6 + q * st
        for j in range(4):
            a, b = C[j], C[(j + 1) % 4]; p0, p1 = (cx + a[0], y, cz + a[1]), (cx + b[0], y, cz + b[1]); rod(k, p0, p1, .5, Y); s = 1 if (q + j) % 2 else -1
            if q < n: g, e = (a, b) if s > 0 else (b, a); rod(k, (cx + g[0], y, cz + g[1]), (cx + e[0], y + st, cz + e[1]), .45, Y)
        k.fill((cx, math.floor(y) + .5, cz), np.array((h, .5, h)), np.eye(3), 8); k.air(cx - 2, math.floor(y), cz - 2, cx + 2, math.floor(y) + 1, cz + 2)
        if q % 4 == 2: bx(k, cx - 3, cx + 3, y, y + .3, cz - 3, cz + .5, "c_steel", vox=False)  # площадка отдыха
    for a in (-.8, .8): rod(k, (cx + a, 7, cz + 2.6), (cx + a, top, cz + 2.6), .2, "c_steel")
    for q in range(int((top - 8) / 2.2)): rod(k, (cx - .8, 8 + q * 2.2, cz + 2.6), (cx + .8, 8 + q * 2.2, cz + 2.6), .14, "c_steel")
    # поворотная часть
    k.log((cx, top, cz), (cx, top + 2, cz), 5.4, "c_dark", n=16, ends="c_dark"); bx(k, cx - 6, cx + 6, top + 2, top + 3.6, cz - 5, cz + 5, Y); k.fill((cx, top + 1.5, cz), np.array((5, 2.5, 5)), np.eye(3), 8)
    B = top + 4; A = 187
    for b in (-2.6, 2.6):  # оголовок
        rod(k, (cx - 3.4, top + 3, cz + b), (cx, A, cz + b * .25), .8, Y, 8); rod(k, (cx + 3.4, top + 3, cz + b), (cx, A, cz + b * .25), .8, Y, 8)
        for q in range(4): f = (q + .8) / 5; g = (A - top - 3) * f; w = 3.4 * (1 - f); c = b * (1 - .75 * f); rod(k, (cx - w, top + 3 + g, cz + c), (cx + w, top + 3 + g, cz + c), .4, Y, 8)
    for q in range(4): f = (q + .8) / 5; g = (A - top - 3) * f; w = 3.4 * (1 - f); c = 2.6 * (1 - .75 * f); [rod(k, (cx + s * w, top + 3 + g, cz - c), (cx + s * w, top + 3 + g, cz + c), .4, Y, 8) for s in (-1, 1)]
    bx(k, cx - 1, cx + 1, A - 1, A + 1, cz - 1, cz + 1, Y); k.box((cx, A + 1.4, cz), (.8, .8, .8), "lampR", vox=False); rod(k, (cx + .7, A, cz), (cx + .7, A + 3, cz), .12, "c_steel")
    # стрела влево, противовес вправо
    tri_truss(k, (cx - 5, B, cz), (4, B, cz), 5.4, 2.6, 13, Y, .6); bx(k, 3, 4.6, B - 1, B + 1.2, cz - 3.2, cz + 3.2, Y); k.box((3, B + 1.7, cz), (.8, .8, .8), "lampR", vox=False)
    for b in (-2.8, 2.8): bx(k, cx + 5, 98, B - .8, B + .6, cz + b - .5, cz + b + .5, Y)
    bx(k, cx + 5, 97, B + .6, B + .8, cz - 2.4, cz + 2.4, "c_steel", vm=8); [rail(k, (cx + 6, B + .8, cz + b), (91, B + .8, cz + b), m=Y, step=5, vox=0) for b in (-3.4, 3.4)]
    for q in range(3): bx(k, 89 + q * 2.9, 91.6 + q * 2.9, B - 9, B + 1.4, cz - 2.2, cz + 2.2, "cnc"); bx(k, 89 + q * 2.9 + .9, 91.6 + q * 2.9 - .9, B + 1.4, B + 2.4, cz - 1, cz + 1, "c_dark", vox=False)
    bx(k, 81, 86, B + .8, B + 5, cz - 2, cz + 2, "c_grey"); k.log((87.3, B + 2.4, cz - 2), (87.3, B + 2.4, cz + 2), 1.4, "c_dark", n=10, ends="c_steel")
    for x, y in ((48, B + 5.4), (22, B + 5.4), (94, B + .6)):
        for b in (-.5, .5): rod(k, (cx, A - .4, cz + b), (x, y, cz + b * (1 if x < 80 else 5)), .22, "c_dark")
    # кабина под стрелой
    x, y = cx - 12.4, top - 5.6; bx(k, x, x + 7, y, y + .8, cz + 4, cz + 10, "c_white"); bx(k, x, x + 7, y + 7.4, y + 8.2, cz + 4, cz + 10, "c_white"); bx(k, x + 3.6, x + 7, y + .8, y + 7.4, cz + 4, cz + 10, "c_white", skip="ud"); bx(k, x + .3, x + 3.6, y + .8, y + 3, cz + 4.2, cz + 9.8, "c_white", skip="ud"); bx(k, x + .4, x + 3.6, y + 3, y + 7.4, cz + 4.3, cz + 9.7, "c_glass", skip="ud")
    for z in (4.2, 9.8): bx(k, x + .2, x + .6, y + 3, y + 7.4, cz + z - .2, cz + z + .2, "c_white", vox=False)
    k.quad = None; k.pic("w2b", [(x + 4, y + 2.6, cz + 10.06), (x + 6.6, y + 2.6, cz + 10.06), (x + 6.6, y + 6.4, cz + 10.06), (x + 4, y + 6.4, cz + 10.06)], (0, 0, 1)); bx(k, x + 5, cx - 3, y + 7, y + 9.2, cz + 3, cz + 6, Y)
    # тележка, тросы, крюк
    tx, hy = 30, 96; bx(k, tx - 3, tx + 3, B - 1.4, B - .4, cz - 3.2, cz + 3.2, "c_dark")
    for a in (-1.3, 1.3): rod(k, (tx + a, hy + 5, cz), (tx + a, B - 1, cz), .18, "c_dark")
    line(k, (tx, hy, cz), (tx, B, cz), 8); bx(k, tx - 2, tx + 2, hy + 2, hy + 5.4, cz - .8, cz + .8, Y, vm=8); [bx(k, tx - 2.05, tx + 2.05, hy + 2.6 + q, hy + 3.1 + q, cz - .85, cz + .85, "c_black", vox=False) for q in (0, 1.2)]
    for p, q in (((0, 2), (0, .4)), ((0, .4), (.9, -.5)), ((.9, -.5), (.6, -1.5)), ((.6, -1.5), (-.4, -1.7)), ((-.4, -1.7), (-1, -1))): rod(k, (tx + p[0], hy + p[1], cz), (tx + q[0], hy + q[1], cz), .5, "c_dark", ends=True)
    k.mass = [(62, 0, 1, cx - 4, 6, 19), (cx + 4, 0, 1, 86, 6, 19), (cx - 4, 0, cz - 4, cx + 4, top + 4, cz + 4), (3, B - .5, cz - 2.6, cx - 4, B + 5.4, cz + 2.6), (cx + 4, B - .5, cz - 3, 88, B + 1, cz + 3), (88, B - 9, cz - 2.5, 98, B + 1.4, cz + 2.5), (cx - 2, top + 4, cz - 1.5, cx + 2, A + 1, cz + 1.5)]


# ---------- многоуровневая парковка ----------
@model(120, 70, 100, 1)
def gar(k, i):
    neat(k); r = random.Random(5); x0, x1, z0, z1 = 4, 116, 5, 95; Y = [1, 15, 29, 43, 57]; X = [5.5, 27.5, 49.5, 71.5, 93.5, 114.5]; Z = [6.5, 27.5, 49.5, 73.5, 93.5]; R0, R1 = 29, 88; st = (98, 107, 81, 93)  # пандус вдоль x от R0 до R1, полоса z 8..26
    bx(k, x0 - 1, x1 + 1, 0, .9, z0 - 1, z1 + 1, "cnd", skip="d")
    # перекрытия: дырка под пандус и под лестницу
    for j, y in enumerate(Y):
        top = "asph" if j < 4 else "roof"
        if not j: slab(k, x0, x1, z0, z1, y, m=top); continue
        slab(k, x0, x1, z0, 27, y, m=top, hole=(R0, R1, 8, 26)); slab(k, x0, 96, 27, z1, y, m=top); slab(k, 96, x1, 27, z1, y, m=top, hole=st)
        for x in X: bx(k, x - 1, x + 1, y - 2, y - 1, 26 if R0 < x < R1 else z0, z1, "cnc", skip="ufb", vox=False)
    for y in Y[:-1]:
        for x in X:
            for z in Z:
                out = x in (X[0], X[-1]) or z in (Z[0], Z[-1]); bx(k, x - 1.5, x + 1.5, y, y + 13, z - 1.5, z + 1.5, "c_dark" if out else "cnc", skip="ud", vm=3, t=1.08 if out else 1)  # наружный ряд графитовый: белые пояса как будто парят
                if 40 < z < 80: bx(k, x - 1.55, x + 1.55, y + .1, y + 3.4, z - 1.55, z + 1.55, "c_yellow", skip="ud", vox=False); bx(k, x - 1.6, x + 1.6, y + 1.2, y + 2.3, z - 1.6, z + 1.6, "c_black", skip="ud", vox=False)
    # пандусы и бортики вдоль них
    for j, y in enumerate(Y[:-1]):
        sloped(k, R0, R1, 8, 26, y, y + 14, 1.2, "cnc", "asph"); sloped(k, R0, R1, 6, 7, y + 3.6, y + 17.6, 4.8, "c_dark", "c_silver", vth=5)
        for q in range(9): x = R0 + 4 + q * 6.2; e = (x - R0) / (R1 - R0) * 14; k.face("c_white" if q % 3 else "c_yellow", [(x, y + e + .09, 25), (x + .7, y + e + .26, 25), (x + .7, y + e + .26, 9), (x, y + e + .09, 9)], np.array((-.23, .97, 0)), .8)
    for j, y in enumerate(Y):
        for a, b in zip(X[1:4] , X[2:5]): bx(k, a + 1.5, b - 1.5, y, y + 3.4, 26.8, 27.8, "cnc", skip="dlr") if j else None
        if j == 4: bx(k, R0 - 1, R0, y, y + 3.4, 8, 26, "cnc", skip="d")
    a, y = R0, Y[0]  # под нижним пандусом глухая стенка
    k.face("cnc", [(R0 + 6, y, 26.05), (R1, y, 26.05), (R1, y + 12.8, 26.05), (R0 + 6, y + .3, 26.05)], np.array((0, 0, 1.)), .9); k.face("cnc", [(R1, y, 26), (R1, y, 8), (R1, y + 12.8, 8), (R1, y + 12.8, 26)], np.array((1., 0, 0)), .9)
    for x in range(R0 + 6, R1): k.v[1:1 + int((x - R0) / 59 * 14), 25, x] = 3
    k.v[1:14, 8:26, R1 - 1] = 3
    # фасады: пояса-ограждения и вертикальные ламели
    for s in "fblr":
        w = Side(k, s, x0, x1, z0, z1); G = [(0, 91)] if s == "f" else [(0, R1 - R0 - 31 + 0), (x1 - R0, w.L)] if s == "b" else [(20, w.L)] if s == "r" else [(0, w.L)]
        G = [(0, x1 - R1), (x1 - R0, w.L)] if s == "b" else G
        for j, y in enumerate(Y[1:]):
            for a, b in G: w.box(a, b, y - 1.6, y + 3.4, 0, 1, "alw" if j < 3 else "als", t=1); w.box(a, b, y + 3.4, y + 3.8, -.2, 1.2, "c_dark", vox=False, skip="d")
        if s != "f": continue
        for q in range(29):
            u = 24.5 + q * 2.3; c = ("c_orange", "c_silver", "c_silver", "c_orange", "c_beige")[(q * q // 3 + q) % 5]; lo = 13.4 + (q * 5 % 4) * 2.2 if u < 46 else 13.4; w.box(u, u + .8, lo, 62.5 - (q * 7 % 5) * 1.6, 1, 2.6, c, vox=False, skip="b")
    w = Side(k, "f", x0, x1, z0, z1); l = Side(k, "l", x0, x1, z0, z1); rr = Side(k, "r", x0, x1, z0, z1)
    # цокольный ярус: стенки между колоннами, въезды спереди и слева открыты
    for a, b in ((47, 66), (69, 88), (3, 22)): w.box(a, b, 1, 4.4, -1.6, -.6, "cnc", skip="dlr")
    for a, b in ((0 + 24, 43), ): l.box(a, b, 1, 4.4, -1.6, -.6, "cnc", skip="dlr")
    for a, b in ((23, 43), (47, 66)): rr.box(a, b, 1, 4.4, -1.6, -.6, "cnc", skip="dlr")
    for a in (25.2, 43.8): bx(k, x0 + a - .6, x0 + a + .6, 1, 5, 96.2, 97.4, "c_yellow", vox=False)
    w.box(25, 44, 12.45, 13.3, .2, 1.2, "c_yellow", vox=False); [w.box(26 + q * 3, 27.4 + q * 3, 12.4, 13.35, .15, 1.26, "c_black", vox=False, skip="lrb") for q in range(6)]  # габарит въезда
    bx(k, 29.2, 32, 1, 1.5, 83, 92, "curb", vox=False); bx(k, 29.6, 31.6, 1.5, 6, 84, 86, "c_orange"); rod(k, (31, 5, 85), (33.5, 12, 85), .34, "c_white"); bx(k, 29.4, 31.8, 1.5, 8.6, 88, 91.6, "c_white"); bx(k, 29.3, 31.9, 8.6, 9.1, 87.6, 92, "c_orange"); bx(k, 31.75, 31.9, 4.4, 7.6, 88.6, 91, "c_glass", vox=False)  # будка и поднятый шлагбаум
    # лестничная башня с лифтом
    tw = Side(k, "f", 95, 117, 75, 96, oy=68); tr = Side(k, "r", 95, 117, 75, 96, oy=68); tl = Side(k, "l", 95, 117, 75, 96, oy=68); tb = Side(k, "b", 95, 117, 75, 96, oy=68)
    tw.wall(0, 2.5, 1, 68, "als", th=1); tw.curtain(2.5, 13, 11, 66, "gla", inner="inw"); tw.wall(2.5, 13, 66, 68, "als", th=1); tw.wall(13, 22, 1, 68, "als", th=1); tw.wall(2.5, 4, 1, 11, "als", th=1); tw.wall(11, 13, 1, 11, "als", th=1); tw.wall(4, 11, 9.4, 11, "als", th=1)
    tr.wall(0, 21, 1, 68, "alw", th=1); tl.wall(0, 2.5, 57, 68, "alw", th=1); tl.wall(8, 21, 57, 68, "alw", th=1); tl.wall(2.5, 8, 65.5, 68, "alw", th=1); tb.wall(0, 22, 57, 68, "alw", th=1)
    for y in range(12, 66, 11): tr.box(6, 15, y, y + 7, 0, .3, "c_dark", vox=False); tr.pic(6.4, 14.6, y + .4, y + 6.6, .35, "wstair")
    bx(k, 95, 117, 68, 69, 75, 96, "roof"); bx(k, 94.6, 117.4, 67.6, 69.3, 74.6, 96.4, "als", vox=False, skip="ud")
    for j, y in enumerate(Y):
        e = 10 if j == 4 else 13
        if j < 4: partition(k, (95.5, 76), (95.5, 92), y, y + e, "iny", door=(1.5, 7)); bx(k, 96, 115, y, y + e, 75, 76, "iny", skip="ud")
        bx(k, 107.6, 108.4, y, y + e, 77, 94, "inw", skip="ud"); k.pic("door3", [(107.5, y, 88), (107.5, y, 82), (107.5, y + 8, 82), (107.5, y + 8, 88)], (-1, 0, 0))
        j and tl.box(1, 20, y - 1.6, y + 1, 0, .4, "als", vox=False, skip="b")
    for j, y in enumerate(Y[:-1]):  # трубы под потолком, пожарные шкафы, свет и номер яруса на лестнице
        k.log((5, y + 12.45, 56), (95, y + 12.45, 56), .3, "c_red", n=5, ends=None, vox=False); [k.log((5, y + 12.4, z), (115, y + 12.4, z), .38, "c_silver", n=5, ends=None, vox=False) for z in (67.4, 68.6)]
        for x in (X[1], X[3]): bx(k, x - 1.1, x + 1.1, y + 4.2, y + 7.4, 51, 51.7, "c_red", vox=False, skip="b"); bx(k, x - .8, x + .8, y + 5.6, y + 7, 51.7, 51.76, "c_white", vox=False, skip="blrud")
        bx(k, 100, 105, y + 12.6, y + 13, 77.4, 78.2, "lampY", vox=False, skip="u"); bx(k, 96, 96.1, y + .2, y + 4, 76, 93, "c_dark", vox=False, skip="ldbf"); [bx(k, 98.2 + q * 1.4, 98.9 + q * 1.4, y + 6, y + 8.6, 76, 76.1, "c_orange", vox=False, skip="b") for q in range(j + 1)]
    stairs(k, 98, 77, Y, w=9, l=16); tw.box(3, 14, 10, 10.6, 0, 3.4, "c_orange"); tw.box(3.7, 4, 1, 9.4, 0, 3, "c_dark", vox=False)
    tw.box(14, 21, 54, 64, 0, .6, "c_blue"); tw.k = k; pw = Side(k, "f", 95, 117, 75, 96.6); letter_p(pw, 15.6, 55.4, 7.2, .35)
    # разметка, машины, светильники
    cols = ("c_red", "c_white", "c_blue", "c_silver", "c_dark", "c_green", "c_beige", "c_navy")
    for j, y in enumerate(Y):
        SA = [(X[1] + 1.5 + g * 22 + h * 9.5, 1) for g in range(3) for h in range(2)]; SB = [(X[0] + 1.5 + g * 22 + h * 9.5, 0) for g in range(4) for h in range(2) if j or g != 1]
        for u, row in SA + SB:
            a, b = (30, 47.5) if row else (76, 92); L = [u] + ([u + 9.5] if (u - 7) % 22 > 5 else []); [k.face("c_white", [(q - .2, y + .1, b), (q + .2, y + .1, b), (q + .2, y + .1, a), (q - .2, y + .1, a)], np.array((0, 1., 0)), .85) for q in L]
            if r.random() < (.17 if j else .3): car(k, u + 4.7, y, 39 if row else 84, r.choice("fb"), r.choice(cols), van=r.random() < .25)
        if j < 4:
            for x in (16.5, 38.5, 60.5, 82.5, 104.5): bx(k, x - 4, x + 4, y + 12.6, y + 12.9, 61.5, 62.3, "c_white", vox=False, skip="u"); bx(k, x - 3.8, x + 3.8, y + 12.5, y + 12.6, 61.7, 62.1, "lampY", vox=False, skip="u")
        for x in (30, 74): k.face("c_white", [(x, y + .1, 62.4), (x + 7, y + .1, 62.4), (x + 7, y + .1, 61.6), (x, y + .1, 61.6)], np.array((0, 1., 0)), .85); k.face("c_white", [(x - 3, y + .1, 62), (x, y + .1, 63.6), (x, y + .1, 60.4)], np.array((0, 1., 0)), .85)
    for x in (27.5, 71.5):
        for z in (49.5, 73.5): rod(k, (x, 57, z), (x, 68, z), .5, "c_dark", 8); bx(k, x - 3, x + 3, 68, 68.5, z - .6, z + .6, "c_dark", vox=False); bx(k, x - 2.8, x + 2.8, 67.9, 68, z - .4, z + .4, "lampY", vox=False, skip="u")
    k.mass = [(11, 0, 12.6, 109, 54.5, 87.9), (95, 0, 75, 117, 69, 96), (28.5, 13.4, 95.2, 93.7, 62.5, 97)] + [(4, y - 1.6, 5, 116, y + 3.6, 95.9) for y in Y[1:]]  # тёмная сердцевина, башня, ламели и четыре пояса: открытые ярусы издалека тоже тёмные


# ---------- заправка ----------
PIC["shop1r"] = ("csign", 5.2, 0, 10.7, 9)  # правые две трети витрины с продуктами
def pump(k, x, z, y, c):
    """топливная колонка: корпус, экран, пистолеты со шлангами с двух сторон"""
    bx(k, x - 1.9, x + 1.9, y, y + 5.4, z - 1, z + 1, "c_white", skip="d"); bx(k, x - 2.1, x + 2.1, y + 5.4, y + 7.4, z - 1.15, z + 1.15, c); bx(k, x - 2, x + 2, y, y + .7, z - 1.1, z + 1.1, "c_dark", vox=False, skip="d")
    for g in (-1, 1):
        a, b = sorted((z + g * 1.0, z + g * 1.08)); bx(k, x - 1.4, x + 1.4, y + 3.7, y + 5.1, a, b, "c_glass", vox=False, skip="ud"); a, b = sorted((z + g * 1.0, z + g * 1.45))
        for q, e in ((-1.2, "c_green"), (0, "c_red"), (1.2, "c_black")): bx(k, x + q - .28, x + q + .28, y + 1.9, y + 3.2, a, b, e, vox=False)
        for q in (-1.9, 1.9): P = [(x + q, y + 5.2, z + g * .8), (x + q * 1.5, y + 3.4, z + g * 1.5), (x + q * 1.35, y + 1.4, z + g * 1.5), (x + q * .65, y + 2.1, z + g * 1.4)]; [rod(k, a, b, .24, "c_black") for a, b in zip(P, P[1:])]
def shelf(k, x0, x1, z, y, h=5, seed=0):
    """магазинный стеллаж с товаром"""
    r = random.Random(seed); bx(k, x0, x1, y, y + h, z - .9, z + .9, "c_silver", skip="d")
    for q in range(3):
        for g in (-1, 1):
            u = x0 + .2
            while u < x1 - 1.2: w = r.uniform(.9, 2.2); a, b = sorted((z + g * .9, z + g * 1.3)); bx(k, u, min(u + w, x1 - .1), y + .4 + q * 1.6, y + 1.5 + q * 1.6, a, b, r.choice(("c_red", "c_yellow", "c_blue", "c_green", "c_white", "c_orange")), vox=False, skip="du" if q else "d"); u += w + .1

@model(96, 30, 62, 2)
def azs(k, i):
    neat(k); C1, C2, W1 = (("c_red", "c_white", "alw"), ("c_navy", "c_orange", "als"))[i]; r = random.Random(8 + i)
    ground(k, 1, 95, 1, 61, .15, "asph", t=.95); [k.face("curb", P, np.array(n, float), 1.) for P, n in (([(1, 0, 61), (95, 0, 61), (95, .15, 61), (1, .15, 61)], (0, 0, 1)), ([(95, 0, 61), (95, 0, 1), (95, .15, 1), (95, .15, 61)], (1, 0, 0)), ([(1, 0, 1), (1, 0, 61), (1, .15, 61), (1, .15, 1)], (-1, 0, 0)))]
    # магазин
    a, b, c, d = 42, 93, 3, 20; bx(k, a - .5, b + .5, 0, 1, c - .5, d + 3, "slabs", vm=3); f, bk, le, ri = (Side(k, q, a, b, c, d, oy=15) for q in "fblr"); L = b - a
    f.windows(0, 19, 1, 15, W1, [(2.3, 17)], [(2.4, 10)], "shop1", rev="c_dark"); doorway(f, 19, 24.6, 1, 10, 15, W1, leaf="glass"); f.windows(24.6, L, 1, 15, W1, [(26, 34), (36, 48.7)], [(2.4, 10)], lambda p, q: ("shop1r", "shop3")[p], rev="c_dark")
    bk.windows(0, 20, 1, 15, W1, [(6, 12)], [(5, 10)], "wblind", sill="c_silver"); doorway(bk, 20, 25, 1, 9, 15, W1); bk.windows(25, L, 1, 15, W1, [(34, 40)], [(5, 10)], "wblind", sill="c_silver"); bk.box(18, 27, 9.8, 10.3, 0, 3, C1); bk.box(19, 27, 0, .96, .5, 2.4, "cnc", skip="bd")
    for w in (le, ri): w.windows(0, 17, 1, 15, W1, [(5, 13)], [(3, 10)], "w3b" if w is ri else "wtall", sill="c_silver")
    for w in (f, le, ri, bk): w.box(-.4, w.L + .4, 11.2, 14.4, 0, .9 if w is f else .4, C1, vox=False, skip="b"); w.box(-.45, w.L + .45, 10.9, 11.2, 0, 1 if w is f else .5, C2, vox=False, skip="b"); [w.box(p, q, 1, 2, 0, .2, "c_dark", vox=False, skip="bd") for p, q in ({"f": ((0, 19), (24.6, w.L)), "b": ((0, 20), (25, w.L))}.get(w.face, ((0, w.L),)))]
    f.pic(3, 14.2, 11.4, 14.2, .95, "sg_food"); f.pic(37, 46.3, 11.4, 14.2, .95, "sg_cafe"); f.box(17.4, 26.2, 10.2, 10.9, 0, 4.4, C1); [rod(k, f.at(u, 13.6, .8), f.at(u, 10.9, 4), .2, "c_steel") for u in (18, 25.6)]
    plate(k, a + 2, b - 2, c + 2, d - 2, 1.05, m="plaza", under=None); [k.face("plaza", [(p, 1.05, u + 2), (q, 1.05, u + 2), (q, 1.05, u), (p, 1.05, u)], np.array((0, 1., 0)), 1.) for p, q, u in ((a + 19, a + 24.6, d - 2), (b - 25, b - 20, c))]; plate(k, a, b, c, d, 15, m="roof", under="inw"); parapet(k, a, b, c, d, 15, h=1.2, m=W1, cap="c_silver", th=1)
    for x in (52, 72): bx(k, x, x + 5, 15, 18, 7, 12, "c_silver", skip="d"); k.pic("ac", [(x + .4, 15.3, 12.05), (x + 3, 15.3, 12.05), (x + 3, 17.8, 12.05), (x + .4, 17.8, 12.05)], (0, 0, 1)); k.log((x + 2.5, 18, 9.5), (x + 2.5, 18.3, 9.5), 1.7, "c_dark", n=10, ends="c_black", vox=False)
    bx(k, 82, 90, 15.4, 16.8, 9, 10.6, "sheet"); k.log((64, 15, 6), (64, 18.5, 6), .6, "sheet", n=8, ends="c_dark")
    shelf(k, 46, 56, 12, 1, seed=1); shelf(k, 46, 56, 8, 1, seed=2); shelf(k, 70, 78, 12, 1, seed=3); bx(k, 82, 88, 1, 4.4, 8, 10, C1, skip="d"); bx(k, 81.8, 88.2, 4.4, 4.8, 7.8, 10.2, "c_dark", vox=False); bx(k, 84, 85.4, 4.8, 6, 8.4, 9.4, "c_black", vox=False); [bx(k, x, x + 3.6, 1, 8, 5, 7, "c_white", skip="d") or bx(k, x + .3, x + 3.3, 1.8, 7.6, 7, 7.1, "c_glass", vox=False) for x in (55.4, 59.4, 63.4)]
    for q in range(3):  # товар за стеклом холодильников, стеллажи вдоль стен, потолочные светильники, меню над прилавком
        for x in (55.4, 59.4, 63.4): [bx(k, x + .5 + e * .72, x + 1 + e * .72, 2.1 + q * 1.8, 3.2 + q * 1.8, 7.02, 7.22, ("c_red", "c_blue", "c_green", "c_orange", "c_white")[(q * 2 + e + int(x)) % 5], vox=False, skip="bd") for e in range(4)]
        bx(k, 44, 45.6, 1.4 + q * 2.1, 1.7 + q * 2.1, 7, 17.6, "c_silver", vox=False, skip="l"); u = 7.3
        while u < 16.4: g = r.uniform(.9, 1.9); bx(k, 44.1, 45.3, 1.7 + q * 2.1, 2.9 + q * 2.1, u, u + g, r.choice(("c_red", "c_yellow", "c_blue", "c_green", "c_white", "c_orange", "board")), vox=False, skip="ld"); u += g + .15
    for x in (50, 60, 70, 84): bx(k, x - 3, x + 3, 13.6, 13.95, 10.2, 11.4, "lampY", vox=False, skip="u")
    bx(k, 81, 90.6, 9.2, 12, 5, 5.2, "c_dark", vox=False, skip="b"); [bx(k, 81.5 + q * 3.1, 84.2 + q * 3.1, 9.6, 11.6, 5.2, 5.26, ("c_beige", "c_white", "c_orange")[q], vox=False, skip="blrud") for q in range(3)]; bx(k, 82, 90.6, 1, 4.2, 5, 6.6, "c_grey", skip="db"); bx(k, 83, 85, 4.2, 6.6, 5.1, 6.4, "c_black", vox=False, skip="db"); k.log((87.5, 4.2, 5.9), (87.5, 5.8, 5.9), .6, "c_steel", n=8, ends="c_dark", vox=False)
    bx(k, 61.6, 66, 1.05, 1.12, 13.6, 17.6, "c_dark", vox=False, skip="dlrfb"); i and part(k, (80, 5), (80, 18), 1, 14, door=(8, 13))
    # навес на четырёх колоннах
    x0, x1, z0, z1 = 32, 93, 25, 57; T = 17
    if i == 0:
        bx(k, x0, x1, T, T + 3.4, z0, z1, C1, vox=False, skip="u"); bx(k, x0 - .15, x1 + .15, T + 1.2, T + 1.9, z0 - .15, z1 + .15, C2, vox=False, skip="ud"); bx(k, x0 + 1, x1 - 1, T - .12, T, z0 + 1, z1 - 1, "c_white", vox=False, skip="u"); bx(k, x0 + .6, x1 - .6, T + 2.6, T + 2.8, z0 + .6, z1 - .6, "rofl", vox=False, skip="lrdbf")
        for p, q, u, v in ((x0, x1, z0, z0 + .6), (x0, x1, z1 - .6, z1), (x0, x0 + .6, z0, z1), (x1 - .6, x1, z0, z1)): bx(k, p, q, T + 2.8, T + 3.4, u, v, C1, vox=False, skip="d")
        k.fill(((x0 + x1) / 2, T + 1.5, (z0 + z1) / 2), np.array(((x1 - x0) / 2, 1.5, (z1 - z0) / 2)), np.eye(3), 8)
    else:
        k.prism([(z0, T + 2.4), (z0 + 4, T), (z1 - 4, T), (z1, T + 2.4), (z1, T + 3), (z0, T + 3)], x0, x1, "c_white"); [bx(k, x0 - .1, x1 + .1, T + 2.3, T + 3.2, z - .15, z + .15, C1, vox=False) for z in (z0, z1)]; [k.prism([(z0, T + 2.3), (z1, T + 2.3), (z1, T + 3.2), (z0, T + 3.2)], x - .15, x + .15, C1, vox=False) for x in (x0, x1)]; bx(k, x0 + .4, x1 - .4, T + 3, T + 3.1, z0 + .4, z1 - .4, "rbl", vox=False, skip="lrdbf")
    IX, IZ = (48, 78), (34, 48)
    for z in IZ:
        for x in IX:
            bx(k, x - 8, x + 8, 0, 1, z - 2, z + 2, "curb", vm=3); [bx(k, x + g * 8 - .3, x + g * 8 + .3, 1, 3.2, z - 1.6, z + 1.6, "c_yellow", vox=False) for g in (-1, 1)]
            pump(k, x - 3.4, z, 1, C1); bx(k, x + 2.5, x + 5.5, 1, T, z - 1.5, z + 1.5, "c_white", skip="ud"); bx(k, x + 2.4, x + 5.6, 1, 4, z - 1.6, z + 1.6, C1, vox=False, skip="ud"); bx(k, x + 5.52, x + 5.8, 5, 8, z - 1, z + 1, "c_red", vox=False)
            for u in (-9, 0, 9): bx(k, x + u - 2, x + u + 2, T - .3, T - .1, z - 5.4 if z < 40 else z + 4, z - 4 if z < 40 else z + 5.4, "lampY", vox=False, skip="u")
    for z in (41, 57.5, 27.5):
        for x in (22, 63): k.face("c_white", [(x, .3, z + .4), (x + 6, .3, z + .4), (x + 6, .3, z - .4), (x, .3, z - .4)], np.array((0, 1., 0)), .85); k.face("c_white", [(x - 3, .3, z), (x, .3, z + 1.5), (x, .3, z - 1.5)], np.array((0, 1., 0)), .85)
    car(k, 47, .15, 40.6, "l", ("c_blue", "c_silver")[i]); car(k, 79, .15, 29.2, "r", ("c_silver", "c_red")[i], van=i == 0)
    # стела с пустыми строками
    x, z = 7, 54; bx(k, x - 4, x + 4, 0, 1.2, z - 2, z + 2, "cnc", skip="d"); bx(k, x - 3, x + 3, 1.2, 28, z - .8, z + .8, "c_white"); bx(k, x - 3.2, x + 3.2, 21, 28.4, z - 1, z + 1, C1, vox=False); bx(k, x - 3.25, x + 3.25, 20.2, 21, z - 1.05, z + 1.05, C2, vox=False)
    for q, e in enumerate(("c_green", "c_blue", "c_red", "c_yellow")):
        y = 16.6 - q * 3.4; bx(k, x - 2.6, x + 2.6, y, y + 2.8, z - .95, z + .95, "c_black", vox=False); bx(k, x - 2.3, x - .9, y + .5, y + 2.3, z - 1.02, z + 1.02, e, vox=False); [bx(k, x - .3 + p * .95, x + .3 + p * .95, y + .7, y + 2.1, z - 1, z + 1, "lampY", vox=False) for p in range(3)]
    if i == 0:  # газовая ёмкость за сеткой, стойка воздуха, шины
        for u in (11, 25): bx(k, u - 1, u + 1, 0, 3.6, 7, 13, "cnc", skip="d")
        k.log((7, 6.4, 10), (29, 6.4, 10), 3.6, "c_white", n=14, ends="c_white", wob=0); k.log((16, 9.6, 10), (16, 11.4, 10), 1, "c_grey", n=8, ends="c_dark"); [k.log((u, 6.4, 10), (u + .6, 6.4, 10), 3.68, C1, n=14, ends=None, vox=False, wob=0) for u in (12, 23)]; rod(k, (17, 10.6, 10), (30, 10.6, 10), .4, "c_yellow", 8); rod(k, (30, 0, 10), (30, 10.6, 10), .4, "c_yellow", 8)
        for p, q in (((3, 3), (34, 3)), ((34, 3), (34, 18)), ((3, 3), (3, 18)), ((3, 18), (13, 18)), ((19, 18), (34, 18))): rail(k, (p[0] + .5, 0, p[1] + .5), (q[0] + .5, 0, q[1] + .5), h=7, step=5, mid=3, m="c_steel")
        bx(k, 5, 8, 0, 5, 30, 32, C1, skip="d"); k.pic("meter", [(5.3, 2, 32.05), (7.7, 2, 32.05), (7.7, 4.4, 32.05), (5.3, 4.4, 32.05)], (0, 0, 1)); rod(k, (8, 3, 31), (10, .6, 32), .24, "c_black"); [k.log((11 + p * .2, .2 + p * .9, 30), (11 + p * .2, 1.1 + p * .9, 30), 1.5, "c_rubber", n=9, ends="c_dark", vox=p < 2) for p in range(4)]
    else:  # мойка на два поста, ворота насквозь
        a, b, c, d = 3, 37, 4, 34; f, bk, le, ri = (Side(k, q, a, b, c, d, oy=16) for q in "fblr"); bx(k, a - .5, b + .5, 0, .8, c - 1, d + 1, "cnd", vm=3); G = [(2.5, 15.5), (18.5, 31.5)]
        for w in (f, bk):
            for p, q in ((0, 2.5), (15.5, 18.5), (31.5, 34)): w.box(p, q, .8, 13, -2, 0, W1, skip="ud")
            w.box(0, 34, 13, 16, -2, 0, W1, skip="u"); w.box(-.3, 34.3, 13.2, 15.8, 0, .7, C1, vox=False, skip="b"); w.box(-.35, 34.35, 12.8, 13.2, 0, .8, C2, vox=False, skip="b")
            for p, q in G: [w.box(e, e + .5, .8, 12.96, -2.1, .3, "c_yellow", vox=False) for e in (p - .1, q - .4)]; w.box(p, q, 11.6, 13, -1.6, -.8, "c_silver", vox=False, skip="ulr")
        le.windows(0, 30, .8, 16, W1, [(4, 11), (13, 20), (22, 27)], [(5, 10)], "wtall", inner="inb", sill="c_silver"); ri.windows(0, 30, .8, 16, W1, [(4, 11), (13, 20), (22, 27)], [(5, 10)], "wtall", inner="inb", sill="c_silver"); bx(k, 19, 21, .8, 15, 8, 30, "inb", skip="ud"); plate(k, a, b, c, d, 16, m="rofl", under="inw"); parapet(k, a, b, c, d, 16, h=1.2, m=W1, cap="c_silver", th=1)
        for x in (12, 28):
            for z in (13, 24): [k.log((x + g * 4.6, 1, z), (x + g * 4.6, 10, z), 1.3, ("c_blue", "c_red")[z > 20], n=9, ends="c_dark", vox=False) for g in (-1, 1)]; k.log((x - 4, 10.6, z + 3), (x + 4, 10.6, z + 3), 1.2, "c_blue", n=9, ends="c_dark", vox=False); [rod(k, (x + g * 6, .8, z + 3), (x + g * 6, 12, z + 3), .5, "c_steel", 8) for g in (-1, 1)]; rod(k, (x - 6, 12, z + 3), (x + 6, 12, z + 3), .5, "c_steel", 8)
            k.face("c_dark", [(x - 1, .9, 32), (x + 1, .9, 32), (x + 1, .9, 6), (x - 1, .9, 6)], np.array((0, 1., 0)), .8)
        bx(k, 8, 14, 16, 19.6, 10, 16, "c_silver", skip="d"); k.log((26, 16, 12), (26, 20, 12), 1.6, "c_blue", n=10, ends="c_dark"); car(k, 28.2, .15, 47, "b", "c_white")
    k.mass = [(42, 0, 3, 93, 16.2, 20.5), (x0, 17, z0, x1, 20.4, z1), (4, 0, 53, 10, 28.4, 55)] + ([(7, 2.8, 6.4, 29, 10, 13.6)] if i == 0 else [(3, 0, 4, 37, 17.2, 34.5)]) + [(x, 0, 46.5, x + 3, 17, 49.5) for x in (50.5, 80.5)]  # задние колонны навеса издалека закрыты магазином


# ---------- стадион ----------
class Sweep:
    """Профиль трибуны (d поперёк: 0 улица, 70 поле; y вверх), протянутый вдоль: прямо на 180 стадов или по дуге вокруг угла поля (70, 70). s от 0 до 1 вдоль"""
    def __init__(q, k, arc):
        q.k, q.arc, q.n = k, arc, 10 if arc else 1; x, z = np.meshgrid(np.arange(k.W) + .5, np.arange(k.D) + .5)
        q.D, q.S = (70 - np.hypot(70 - x, 70 - z), np.arctan2(70 - x, 70 - z) / (math.pi / 2)) if arc else (z, x / k.W)
    def len(q, d): return (70 - d) * math.pi / 2 if q.arc else q.k.W
    def dir(q, s): a = s * math.pi / 2; return np.array((math.sin(a), 0, math.cos(a))) if q.arc else np.array((0, 0, 1.))
    def at(q, s, y, d): return np.array((70, 0, 70.)) - q.dir(s) * (70 - d) + (0, y, 0) if q.arc else np.array((s * q.k.W, y, d), float)
    def cuts(q, a, b): return [a] + [c / q.n for c in range(1, q.n) if a + .004 < c / q.n < b - .004] + [b]
    def quad(q, a, b, p, r, m, out, t=1., v0=None):
        """полоса между точками профиля p и r (d, y); out: куда смотрит (d, y); v0: откуда идёт рисунок поперёк"""
        L = math.hypot(r[0] - p[0], r[1] - p[1]); C = q.cuts(a, b); R = q.len((p[0] + r[0]) / 2)
        for c, e in zip(C, C[1:]):
            P = [q.at(c, p[1], p[0]), q.at(e, p[1], p[0]), q.at(e, r[1], r[0]), q.at(c, r[1], r[0])]; ns = [q.dir(s) * out[0] + (0, out[1], 0) for s in (c, e, e, c)]; n = np.cross(P[1] - P[0], P[2] - P[0]); u = [c * R, e * R, e * R, c * R]; v = [L, L, 0, 0]
            if n @ ns[0] < 0: P, ns, u, v = P[::-1], ns[::-1], u[::-1], v[::-1]
            q.k.face(m, P, ns, t, st=list(zip(u, v)))
    def fill(q, a, b, d0, d1, y0, y1, vox): M = (q.S >= a - 1e-6) & (q.S < b + 1e-6) & (q.D >= d0) & (q.D < d1); q.k.v[max(0, int(round(y0))):int(round(y1)), M] = vox
    def box(q, a, b, d0, d1, y0, y1, m, skip="", vox=True, t=1., vm=None):
        """брус вдоль: skip u d (верх, низ), f (к полю), b (к улице), l r (торцы)"""
        if vox: q.fill(a, b, d0, d1, y0, y1, vm or MAT[m][2])
        for c, p, r, o in (("u", (d1, y1), (d0, y1), (0, 1)), ("d", (d1, y0), (d0, y0), (0, -1)), ("f", (d1, y0), (d1, y1), (1, 0)), ("b", (d0, y0), (d0, y1), (-1, 0))):
            if c not in skip: q.quad(a, b, p, r, m, o, t * (.85 if c == "d" else 1))
        for c, s, g in (("l", a, -1), ("r", b, 1)):
            if c not in skip: f = q.dir(s); q.k.face(m, [q.at(s, y0, d0), q.at(s, y0, d1), q.at(s, y1, d1), q.at(s, y1, d0)], np.array((f[2], 0, -f[0])) * g, t)
    def seat(q, s, y, d, m):
        f = q.dir(s); e = np.array((f[2], 0, -f[0])) * .98; p = q.at(s, y, d); U = lambda h, g: (p + f * g + (0, h, 0) - e, p + f * g + (0, h, 0) + e); a, b, c, g, h = U(1.5, .15), U(1.6, 1.6), U(1.15, 1.6), U(3.2, 0), U(1.5, .32)
        for A, B, n, t in ((b, h, (0, 1., 0), 1), (c, b, f, .9), (h, U(3.2, .18), f, .97), (g, a, -f, .7)): q.k.face(m, [A[0], A[1], B[1], B[0]], np.array(n), t)

def tribune(k, arc):
    neat(k); q = Sweep(k, arc); r = random.Random(3); W = 180; N = 8; RS, RD = 2, 3
    AI = [1 / 3, 2 / 3] if arc else [22.5 * j / W for j in range(1, 8)]; FR = [1 / 6, 1 / 2, 5 / 6] if arc else [(11.25 + 22.5 * j) / W for j in range(8)]; VO = AI if arc else [AI[j] for j in (0, 2, 4, 6)]; hw = lambda w, d: w / q.len(d)  # ширина w стадов в долях длины
    ROW = [(5 + RS * j, 66 - RD * j) for j in range(N)] + [(28 + RS * j, 37 - RD * j) for j in range(N)]; tun = None if arc else (84 / W, 96 / W)
    # ступени и кресла
    for j, (y, d) in enumerate(ROW):
        for a, b in (((0, tun[0]), (tun[1], 1)) if tun and j < 3 else ((0, 1),)):
            q.quad(a, b, (d, y), (d - RD, y), "cnc", (0, 1), .94); j != N and q.quad(a, b, (d, y - (RS if j else 4)), (d, y), "cnc", (1, 0), .9); q.fill(a, b, d - RD, d, y - 3 if j not in (0, N) else y - 3 - (j == 0), y, 3)
        if j == N: [q.fill(a - hw(3.2, 37), a + hw(3.2, 37), d - RD, d, y - 3, y - 1, 0) for a in VO]  # над входом с улицы плита тоньше
        n = int(q.len(d - 2) / 2.55); L = q.len(d - 2)
        for g in range(n):
            s = (g + .5) / n
            if min(abs(s - a) for a in AI) * L < 2.7 or tun and j < 3 and tun[0] - .01 < s < tun[1] + .01: continue
            if j >= N and j < N + 1 and min(abs(s - a) for a in VO) * L < 4.6: continue
            u = s * (9 if arc else 24) + j * .42 + (1.4 if j >= N else 0); q.seat(s, y, d - RD, "c_white" if u % 3 < 1 else "c_blue")
        if j % N < N - 1:
            for a in AI:
                if tun and j < 3 and abs(a - .5) < .01: continue
                w = hw(1.5, d - RD); q.box(a - w, a + w, d - RD, d - RD + 1.4, y, y + 1, "cnc", skip="db", vox=False); q.quad(a - w, a + w, (d - .05, y + .06), (d - .4, y + .06), "c_yellow", (0, 1))
    # низ трибун виден из-под навеса и из коридоров
    E = [0]; [E.extend((a - hw(3.2, 37), a + hw(3.2, 37))) for a in VO]; E.append(1); U = [(8, a, b) for a, b in zip(E[::2], E[1::2])] + [(9, a, b) for a, b in zip(E[1::2], E[2::2])] + ([(0, 0, tun[0]), (0, tun[1], 1), (3, *tun)] if tun else [(0, 0, 1)])
    for j, a, b in U: (y, d), (y1, d1) = ROW[j], ROW[7 if j < 8 else 15]; q.quad(a, b, (d - 1, y - 3), (d1 - 3, y1 - 3), "cnd", (-.5, -.8), .8); j == 9 and q.quad(a, b, (36, 27), (33, 27), "cnc", (0, -1), .85)
    # борт у поля, проход между ярусами, перила
    for a, b in (((0, tun[0]), (tun[1], 1)) if tun else ((0, 1),)): q.box(a, b, 66, 67, 0, 6, "cnc", skip="lrd"); q.box(a, b, 66.2, 66.6, 7.6, 8, "c_silver", skip="lr", vox=False); q.box(a, b, 67.3, 67.9, 0, 3.4, "c_navy", skip="lrdb", vox=False); q.box(a, b, 67.3, 67.95, 3.4, 3.7, "c_white", skip="lrdb", vox=False)
    for g in range(1, int(q.len(66) / 6)):
        s = g * 6 / q.len(66)
        if not (tun and tun[0] < s < tun[1]): rod(k, q.at(s, 6, 66.4), q.at(s, 7.7, 66.4), .3, "c_silver")
    q.quad(0, 1, (42, 19), (37, 19), "cnd", (0, 1)); q.fill(0, 1, 7, 42, 18, 19, 3)
    for a in VO: w = hw(3.2, 37); q.box(a - w, a + w, 36, 37, 27, 28.02, "cnc", skip="lru", vox=False); [q.box(a + g * w - hw(.4, 37), a + g * w + hw(.4, 37), 33, 37.2, 19, 28.6, "c_blue", skip="d", vox=False) for g in (-1, 1)]
    for a, b in zip(E[::2], E[1::2]): q.box(a, b, 36, 37, 19, 28, "cnc", skip="lrud")
    q.box(0, 1, 36.6, 37.1, 31, 31.4, "c_silver", skip="lr", vox=False); q.box(0, 1, 36.7, 37, 28, 31, "glass", skip="lrud", vox=False)
    # полы коридоров
    q.quad(0, 1, (62, 1), (7, 1), "slabs", (0, 1)); q.fill(0, 1, 6, 66, 0, 1, 3); q.quad(0, 1, (42, 18), (7, 18), "inw", (0, -1), .85); q.quad(0, 1, (36, 19), (7, 19), "slabs", (0, 1)) if arc else None
    # рамы: колонны и пилоны, фермы козырька
    top = lambda d: 52 + (d - 3) * .12  # низ кровли
    for f in FR:
        for d, y in ((50, 12), (36, 24), (20, 36)):
            w = hw(1.2, d); q.box(f - w, f + w, d - 1.2, d + 1.2, 1, 18 if d < 40 else y, "cnc", skip="ud"); d < 30 and q.box(f - w, f + w, d - 1.2, d + 1.2, 19, y, "cnc", skip="ud")
        w = hw(1.4, 4); q.box(f - w, f + w, 1.5, 6.5, 0, 53, "lim", skip="d"); w2 = hw(.5, 4); q.box(f - w2, f + w2, .9, 1.5, 6, 52, "c_blue", skip="f", vox=False)
        P = lambda d, y: q.at(f, y, d); B = [(6, 43), (14, 45.5), (26, 49), (38, 52), (50, 55), (61, 58)]; T_ = [(d, top(d) - .2) for d, _ in B]
        rod(k, P(6, 43), P(61, 58.2), .7, "c_white", 8); rod(k, P(5, top(5) - .3), P(62, top(62) - .3), .6, "c_white", 8)
        for j in range(5): rod(k, P(*B[j]), P(*T_[j]), .45, "c_white", 8); rod(k, P(*T_[j]), P(*B[j + 1]), .4, "c_white")
        rod(k, P(14.5, 42), P(14.5, 45.6), 1.4, "c_white", 8, ends=False); q.fill(f - hw(1, 14), f + hw(1, 14), 13, 15, 40, 47, 8)
    # козырёк
    q.quad(0, 1, (63, top(63) + .8), (2.5, top(2.5) + .8), "rbl", (-.1, 1)); q.quad(0, 1, (63, top(63)), (2.5, top(2.5)), "c_white", (.1, -1), .8); q.box(0, 1, 62.6, 63.6, top(63) - .8, top(63) + 1.4, "c_blue", skip="lr", vox=False); q.box(0, 1, 2, 3, top(2.5) - .6, top(2.5) + 1.2, "c_blue", skip="lr", vox=False)
    for d in range(2, 63): q.fill(0, 1, d, d + 1, round(top(d + .5)), round(top(d + .5)) + (2 if d < 62 and round(top(d + 1.5)) != round(top(d + .5)) else 1), 8)
    for d in (16, 32, 48): q.box(0, 1, d, d + .5, top(d) - .5, top(d), "c_silver", skip="lru", vox=False)
    n = 7 if arc else 24
    for g in range(n): s = (g + .5) / n; w = min(hw(1.3, 60), .03); q.box(s - w, s + w, 61, 62.2, top(61) - 1.1, top(61) - .3, "lampY" if g % 2 == 0 else "c_dark", skip="ulr", vox=False)
    # фасад на улицу: цоколь из камня, над входами стекло, вверху пояс с жалюзи
    q.quad(0, 1, (13, 42), (13, 46), "cnc", (1, 0)); q.fill(0, 1, 13, 14, 38, 46, 3); q.quad(0, 1, (6, 44), (13, 44), "roof", (0, 1)); q.fill(0, 1, 6, 14, 43, 44, 3); q.box(0, 1, 5.6, 6.6, 44, 46, "cnc", skip="lrd")
    D0 = []; e = 0
    for a in VO if not arc else AI: w = hw(5, 6); D0.append((a - w, a + w))
    for a, b in D0 + [(1, 1)]:
        if a - e > .001: q.quad(e, a, (6, 1), (6, 19), "lim", (-1, 0)); q.quad(e, a, (7, 1), (7, 18), "inw", (1, 0), .9); q.fill(e, a, 6, 8, 0, 19, 3)
        e = b
    for a, b in D0:
        q.quad(a, b, (6, 11), (6, 19), "lim", (-1, 0)); q.quad(a, b, (7, 11), (7, 18), "inw", (1, 0), .9); q.fill(a, b, 6, 8, 11, 19, 3); w = hw(.4, 6); q.box(a - w * 4, b + w * 4, 1.6, 6, 11, 11.8, "c_blue"); q.box(a, b, 5.6, 7, 10.6, 11, "c_dark", skip="lru", vox=False)
        for g in range(4): u = a + (b - a) * g / 3; q.box(u - w / 2, u + w / 2, 5.6, 7, 1, 10.8, "c_dark", skip="ud", vox=False)
        for g in range(3): u = a + (b - a) * (g + .5) / 3; q.box(u - w, u + w, 12, 13.6, 1, 4.6, "c_silver", skip="d"); q.box(u - w * .4, u + w * 2.6, 12.6, 12.8, 3.6, 3.9, "c_red", vox=False)
        w = hw(.7, 5)
    q.quad(0, 1, (6, 20.5), (6, 42.5), "gla", (-1, 0)); q.quad(0, 1, (7, 19), (7, 43), "gla", (1, 0), .8); q.fill(0, 1, 6, 7, 19, 43, 7); q.box(0, 1, 5.2, 6.4, 19, 20.5, "cnc", skip="lr"); q.box(0, 1, 5.2, 6.4, 42.5, 44, "cnc", skip="lr"); q.box(0, 1, 5.5, 6.2, 31, 31.7, "c_silver", skip="lrf", vox=False)
    n = int(q.len(5) / 3.2)
    for g in range(n):
        s = (g + .5) / n
        if min(abs(s - f) for f in FR) * q.len(5) > 2: w = hw(.17, 5); q.box(s - w, s + w, 4.4, 6, 20.5, 42.5, "c_white" if g % 5 else "c_blue", skip="udf", vox=False)
    # окна касс в цоколе, скамья полос
    for a, b in zip([0] + [x[1] for x in D0], [x[0] for x in D0] + [1]):
        L = (b - a) * q.len(6); n = int(L // 11)
        for g in range(n):
            s = a + (b - a) * (g + .5) / n; w = hw(2.6, 6)
            if min(abs(s - f) for f in FR) * q.len(6) < 4.4: continue
            q.box(s - w, s + w, 5.7, 6, 6, 13, "c_dark", skip="f", vox=False); q.quad(s - w * .9, s + w * .9, (5.62, 6.4), (5.62, 12.6), "gla", (-1, 0))
    # торцы: стенка под ступенями с проходами
    for s, g in ((0, 1), (1, -1)):
        a, b = sorted((s, s + g * hw(1.5, 40)))
        for j, (y, d) in enumerate(ROW):
            q.box(a, b, d - RD, d, 1 if j < N else 19, y - 3 if j else y - 4, "cnc", skip="udfb") if (d - RD < 34 or j < N) and not 7 < d < 7 else None; q.box(a, b, d - RD, d, y - 3, y, "cnc", skip="udfb", vox=False)
        q.box(a, b, 37, 42, 1, 19, "cnc", skip="udfb"); q.box(a, b, 7, 13, 11, 18, "cnc", skip="ub"); q.box(a, b, 7, 13, 28, 43, "cnc", skip="ub")
    return q, FR, AI, D0

@model(180, 70, 70, 1)
def trib(k, i):
    q, FR, AI, D0 = tribune(k, False)
    # выход команд на поле
    for x in (84, 96): g = 1 if x < 90 else -1; a, b = sorted((x, x + g)); bx(k, a, b, 0, 11, 57, 67.6, "cnc", skip="d"); bx(k, a - .1, b + .1, 11, 11.5, 56, 68, "c_blue", vox=False)
    bx(k, 85, 95, 9.6, 11, 56, 67.6, "cnc"); bx(k, 85, 95, 9, 11.4, 67.6, 68.2, "c_blue", vox=False); k.air(85, 1, 38, 95, 9, 68); bx(k, 85, 95, 0, 1.08, 57, 68, "sportg", skip="d", vox=False); k.fill((90, .5, 64), np.array((5, .5, 4)), np.eye(3), 3); bx(k, 84, 96, 8, 9.6, 55.8, 57, "cnc", vox=False)
    # скамейки запасных у кромки
    for x in (52, 128): bx(k, x - 9, x + 9, 0, .5, 67.8, 69.8, "c_dark", vox=False)
    # лестницы с первого уровня на проход
    for x in (45 - 4.5, 135 - 4.5): stairs(k, x, 13, [1, 10, 19], w=9, l=20)
    H = [(40.5, 49.5), (130.5, 139.5)]; e = 0  # пол второго уровня с проёмами под лестницы
    for a, b in H + [(180, 180)]: k.face("slabs", [(e, 19, 36), (a, 19, 36), (a, 19, 7), (e, 19, 7)], np.array((0, 1., 0)), 1.); e = b; b < 180 and [k.face("slabs", [(a, 19, d), (b, 19, d), (b, 19, c), (a, 19, c)], np.array((0, 1., 0)), 1.) for c, d in ((7, 17), (33, 36))]
    for a, b in H: k.air(a, 18, 17, b, 19, 33); rail(k, (a - .3, 19, 17), (a - .3, 19, 33)); rail(k, (b + .3, 19, 17), (b + .3, 19, 33))
    for x in (62, 118, 160): bx(k, x - 5, x + 5, 1, 4.6, 24, 27, "c_blue", skip="d"); bx(k, x - 5.2, x + 5.2, 4.6, 5, 23.8, 27.4, "c_white", vox=False)
    k.mass = [(0, 0, 54, 180, 9, 67), (0, 2, 42, 180, 17, 54), (0, 3, 25, 180, 32, 42), (0, 21, 5, 180, 44, 25), (0, 0, 5, 180, 21, 25), (0, 53, 2, 180, 56.5, 33), (0, 56, 33, 180, 60, 63.6), (0, 44, 2, 180, 53, 7)]

@model(70, 70, 70, 1)
def tribu(k, i):
    q, FR, AI, D0 = tribune(k, True); stairs(k, 26, 26, [1, 10, 19], w=9, l=18); k.air(26, 18, 30, 35, 19, 44)
    # мачта прожекторов в углу за фасадом
    bx(k, 2, 14, 0, 2, 2, 14, "cnd", skip="d"); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; hh = lambda y: 3.2 - y * .026
    for y0, y1 in zip(range(2, 58, 7), range(9, 65, 7)):
        for j in range(4):
            a, b = C[j], C[(j + 1) % 4]; h, g = hh(y0), hh(y1); p = lambda c, y, w: (8 + c[0] * w, y, 8 + c[1] * w); rod(k, p(a, y0, h), p(a, y1, g), .7, "c_silver"); rod(k, p(a, y1, g), p(b, y1, g), .4, "c_silver"); rod(k, p(a, y0, h), p(b, y1, g), .36, "c_silver")
    bx(k, 6, 10, 2, 60, 6, 10, "c_silver", skip="lrudbf"); u, n = np.array((1, 0, -1)) / 2 ** .5, np.array((1, 0, 1)) / 2 ** .5; M = np.stack([u, (0, 1., 0), n], 1); c = np.array((8, 63.5, 8.)) + n * 1.2
    k.box(c, (15, 9.6, .8), "c_dark", M, vm=8)
    for a in range(5):
        for b in range(3): k.box(c + u * (a - 2) * 2.9 + np.array((0, (b - 1) * 3., 0)) + n * .7, (2.3, 2.3, .8), "c_silver", M, vox=False, skip="b"); k.box(c + u * (a - 2) * 2.9 + np.array((0, (b - 1) * 3., 0)) + n * 1.15, (1.9, 1.9, .1), "lampY", M, vox=False, skip="blrud")
    k.mass = [(6, 0, 40, 34, 37, 70), (40, 0, 6, 70, 37, 34), (15, 0, 15, 40, 37, 40), (34, 0, 34, 66, 13, 66), (3, 53, 34, 34, 57, 70), (34, 53, 3, 70, 57, 34), (14, 53, 14, 34, 57, 34), (5.5, 0, 5.5, 10.5, 58, 10.5), (3, 58, 3, 14, 69, 14)]


# ---------- мосты ----------
SPANS = ((44, 100), (120, 248), (268, 324)); TOP = 26
def roadway(k, D):
    """полотно: три слоя кубиков, полосы движения, бордюры, плитка тротуаров, швы"""
    W = k.W; k.v[TOP - 3:TOP] = 3; Z = [(12, 24, "laneb", 1)]; z = 24
    while z + 12 <= D / 2 - 4: Z.append((z, z + 12, "lane", 0)); z += 12
    Z.append((z, D - z, "asph", 0)); Z += [(D - b, D - a, m, 0) for a, b, m, _ in Z[:-1][::-1]]
    for a, b, m, f in Z: k.face(m, [(0, TOP, b), (W, TOP, b), (W, TOP, a), (0, TOP, a)], np.array((0, 1., 0)), 1., st=[(x, (b - q if f else q - a)) for x, q in ((0, b), (W, b), (W, a), (0, a))])
    for q in (-.9, .9): k.face("c_white", [(0, TOP + .06, D / 2 + q + .25), (W, TOP + .06, D / 2 + q + .25), (W, TOP + .06, D / 2 + q - .25), (0, TOP + .06, D / 2 + q - .25)], np.array((0, 1., 0)), .85)
    for g in (0, 1):
        F = lambda a, b: (a, b) if not g else (D - b, D - a)
        a, b = F(1.2, 11.4); ground(k, 0, W, a, b, TOP + .5, "pave"); a, b = F(11.4, 12); bx(k, 0, W, TOP, TOP + .56, a, b, "curb", vox=False, skip="lrd")
    for x in (44, 110, 258, 324): bx(k, x - .5, x + .5, TOP + .02, TOP + .1, 12, D - 12, "c_dark", vox=False, skip="d"); [bx(k, x - .5, x + .5, TOP + .5, TOP + .6, *((1.2, 11.4) if not g else (D - 11.4, D - 1.2)), "c_dark", vox=False, skip="d") for g in (0, 1)]
def hollow(k, x0, x1, y0, y1, z0, z1, th, cross=0):
    """пустая внутри опора из кубиков: стенки толщиной th и поперечные переборки"""
    x0, x1, z0, z1 = (int(q) for q in (x0, x1, z0, z1)); keep = k.v[y0:y1, z0 + th:z1 - th, x0 + th:x1 - th].copy(); k.v[y0:y1, z0:z1, x0:x1] = 3; k.v[y0:y1, z0 + th:z1 - th, x0 + th:x1 - th] = keep
    for q in range(1, cross + 1): z = z0 + (z1 - z0) * q // (cross + 1); k.v[y0:y1, z - 1:z + 1, x0:x1] = 3
def lamp_old(k, x, z, y, g):
    """чугунный фонарь с двумя шарами"""
    k.log((x, y, z), (x, y + 1.6, z), .62, "c_dark", n=6, r2=.36, ends=None, vox=False); k.log((x, y + 1.6, z), (x, y + 8, z), .26, "c_dark", n=5, ends=None, vox=False); line(k, (x, y, z), (x, y + 8, z), 8)
    for s in (-1, 1): rod(k, (x, y + 6.4, z), (x + s * 1.8, y + 7.4, z), .24, "c_dark"); k.log((x + s * 1.8, y + 7.3, z), (x + s * 1.8, y + 7.7, z), .45, "c_dark", n=6, r2=.6, ends=None, vox=False); k.blob((x + s * 1.8, y + 8.5, z), (1.7, 1.8, 1.7), "c_white", sub=1, rough=0, flat=False, vox=False, t=1.05)
    k.blob((x, y + 9.1, z), (1.9, 2.1, 1.9), "lampY", sub=1, rough=0, flat=False, vox=False)
def lamp_new(k, x, z, y, g, h=13):
    """мачта с консолью над дорогой; g: в какую сторону по z дорога"""
    k.log((x, y, z), (x, y + h, z), .5, "c_silver", n=6, r2=.26, ends=None, vox=False); line(k, (x, y, z), (x, y + h - 1, z), 8); rod(k, (x, y + h - .3, z), (x, y + h + .2, z + g * 7), .3, "c_silver"); a, b = sorted((z + g * 4.6, z + g * 8)); bx(k, x - .6, x + .6, y + h - .15, y + h + .25, a, b, "c_dark", vox=False); bx(k, x - .45, x + .45, y + h - .25, y + h - .15, a + .3, b - .3, "lampY", vox=False, skip="u")

@model(368, 40, 80, 1, grid=32)
def most(k, i):
    """каменный мост о трёх арках"""
    neat(k); D = 80; W = 368; Z0, Z1 = 5, D - 5; YS, H = 5, 23; roadway(k, D); r = random.Random(2)
    xs = np.arange(W) + .5; ys = np.arange(H) + .5; X, Y = np.meshgrid(xs, ys)
    for a, b in SPANS:
        m, h = (a + b) / 2, (b - a) / 2; c = (20.4 if h > 40 else 18.6) - YS; n = 22 if h > 40 else 14; P = [(m - h * math.cos(math.pi * q / n), YS + c * math.sin(math.pi * q / n)) for q in range(n + 1)]
        inside = ((X - m) / h) ** 2 + ((Y - YS) / c) ** 2 < 1; out = ((X - m) / (h + 2.2)) ** 2 + ((Y - YS) / (c + 2.2)) ** 2 < 1; span = (X > a) & (X < b); ring = out & ~inside & span & (Y > YS - 1); wall = span & ~inside & (Y > YS - 1)
        for y, x in zip(*np.nonzero(ring)): k.v[y, Z0:Z1, x] = 3
        for y, x in zip(*np.nonzero(wall)): k.v[y, Z0:Z0 + 3, x] = 3; k.v[y, Z1 - 3:Z1, x] = 3; k.v[y, D // 2 - 1:D // 2 + 1, x] = 3
        s = 0
        for j, (p, q) in enumerate(zip(P, P[1:])):
            L = math.dist(p, q); nn = np.array((m - (p[0] + q[0]) / 2, 0, 0)) / h ** 2 + np.array((0, YS - (p[1] + q[1]) / 2, 0)) / c ** 2; nn /= np.linalg.norm(nn)
            k.face("lim", [(p[0], p[1], Z0 - .4), (q[0], q[1], Z0 - .4), (q[0], q[1], Z1 + .4), (p[0], p[1], Z1 + .4)], nn, .9, st=[(Z0, s), (Z0, s + L), (Z1, s + L), (Z1, s)]); s += L
            O = [(m + (e[0] - m) * (h + 3) / h, YS + (e[1] - YS) * (c + 2.3) / c) for e in (p, q)]; O = [(max(a, min(b, e[0])), min(22.6, e[1])) for e in O]; T = 1.06 if j % 2 else .9
            for z, g in ((Z1, 1), (Z0, -1)):
                N = np.array((0, 0, float(g))); F = lambda A, z: A if g > 0 else A[::-1]; w = z + g * .4
                k.face("trv", F([(p[0], p[1], w), (q[0], q[1], w), (*O[1], w), (*O[0], w)], w), N, T); k.face("trv", [(*O[0], z), (*O[1], z), (*O[1], w), (*O[0], w)], np.array((0, 1., 0)), .9)
                k.face("lim", F([(p[0], p[1], z), (q[0], q[1], z), (q[0], H, z), (p[0], H, z)], z), N, .97, st=F([(e, H - y) for e, y in ((p[0], p[1]), (q[0], q[1]), (q[0], H), (p[0], H))], z))
        for z, g in ((Z1, 1), (Z0, -1)): e = sorted((z, z + g * 1.1)); bx(k, m - 1.8, m + 1.8, YS + c - .6, 22.6, *e, "trv", vox=False)  # замковый камень
    # быки с ледорезами
    for x0, x1 in ((100, 120), (248, 268)):
        m = (x0 + x1) / 2; hollow(k, x0, x1, 0, H, Z0, Z1, 3, 1); bx(k, x0 - 2, x1 + 2, 0, 3, Z0 - 1, Z1 + 1, "grn", skip="d", vm=3); bx(k, x0, x1, 3, YS + 1, Z0, Z1, "lim", skip="udbf", vox=False)
        for z, g in ((Z1, 1), (Z0, -1)):
            for o, y0, y1, mm in ((0, 0, 13.6, "grn"), (.5, 13.6, 14.8, "trv")):  # нос быка и каменная плита на нём
                A, B, C = (x0 - .6 - o, z), (x1 + .6 + o, z), (m, z + g * (4.3 + o)); T = lambda p, y: (p[0], y, p[1])
                for p, q in ((A, C), (C, B)): n = np.array((p[1] - q[1], 0, q[0] - p[0]), float); n = n / np.linalg.norm(n); n = n if n[2] * g > 0 else -n; L = math.dist(p, q); k.face(mm, [T(p, y0), T(q, y0), T(q, y1), T(p, y1)], n, 1.12, st=[(0, y1 - y0), (L, y1 - y0), (L, 0), (0, 0)])
                if o: k.face(mm, [T(A, y0), T(B, y0), T(C, y0)], np.array((0, -1., 0)), .8); y = y1; k.face(mm, [T(A, y1), T(B, y1), T(C, y1)], np.array((0, 1., 0)), 1.)
            for q in range(5): w = (x1 - x0) / 2 * (1 - q / 4.6); zz = z + g * (q + .5); k.v[0:int(y) + 1, int(zz), int(m - w):int(m + w)] = 3
            k.face("lim", [(x0, YS, z), (x1, YS, z), (x1, H, z), (x0, H, z)][::g], np.array((0, 0, float(g))), .97, st=[(x, H - y) for x, y in ((x0, YS), (x1, YS), (x1, H), (x0, H))][::g]); e = sorted((z, z + g * 2.6)); bx(k, m - 6, m + 6, 15, H, *e, "trv", vm=3); bx(k, m - 6.8, m + 6.8, 21.6, H, *sorted((z, z + g * 3.6)), "lim", vm=3)
    # береговые опоры
    for x0, x1 in ((0, 44), (324, 368)):
        hollow(k, x0, x1, 0, H, Z0, Z1, 3, 2); e = x1 if x0 == 0 else x0; n = 1 if x0 == 0 else -1; k.face("lim", [(e, 0, Z1), (e, 0, Z0), (e, YS + 1, Z0), (e, YS + 1, Z1)][::n], np.array((float(n), 0, 0)), .9)
        for z, g in ((Z1, 1), (Z0, -1)):
            k.face("lim", [(x0, 0, z), (x1, 0, z), (x1, H, z), (x0, H, z)][::g], np.array((0, 0, float(g))), .97, st=[(x, H - y) for x, y in ((x0, 0), (x1, 0), (x1, H), (x0, H))][::g]); bx(k, x0 + .2, x1 - .2, 0, 4, *sorted((z, z + g * 1)), "grn", skip="d", vox=False)
            for a in ((x0 + 1, x0 + 8), (x1 - 8, x1 - .6)): bx(k, *a, 0, H, *sorted((z, z + g * 1.8)), "trv", skip="d", vm=3)
            a, b = x0 + 12, x1 - 12; bx(k, a, b, 6.5, 19, *sorted((z, z + g * .5)), "trv", vox=False); bx(k, a + 1.2, b - 1.2, 7.7, 17.8, *sorted((z, z + g * .55)), "grn", vox=False)
    # карниз, консоли, парапет с решёткой, фонари
    for g in (0, 1):
        F = lambda a, b: (a, b) if not g else (D - b, D - a); bx(k, 0, W, 21.9, 23, *F(3.4, 5), "trv", vox=False, skip="lr"); bx(k, 0, W, 23, 25, *F(.7, 5), "lim", vox=False, skip="lru"); bx(k, 0, W, 25, TOP + .6, *F(.2, 1.4), "trv", vox=False, skip="lr")
        for q in range(46): x = 4 + q * 8; min(abs(x - 110), abs(x - 258)) > 7.7 and bx(k, x - .8, x + .8, 21, 23, *F(1.4, 5), "trv", vox=False, skip="u")
        zc = .9 if not g else D - .9; PX = [36, 73, 110, 147, 184, 221, 258, 295, 332]; bx(k, 0, W, TOP + 3.9, TOP + 4.4, zc - .45, zc + .45, "c_dark", vox=False, skip="lr"); bx(k, 0, W, TOP + .9, TOP + 1.2, zc - .3, zc + .3, "c_dark", vox=False, skip="lrd")
        for x in PX + [2, 366]: bx(k, x - 1.5, x + 1.5, TOP + .5, TOP + 5, zc - .85, zc + .85, "trv", skip="d"); bx(k, x - 1.8, x + 1.8, TOP + 5, TOP + 5.5, zc - .88, zc + .88, "lim", vox=False)
        for q in range(int(W / 2)):
            x = q * 2 + 1
            if min(abs(x - p) for p in PX + [2, 366]) > 1.6: k.log((x, TOP + 1.2, zc), (x, TOP + 3.9, zc), .17, "c_dark", n=3, ends=None, vox=False, smooth=False)
        k.fill((W / 2, TOP + 4, zc), np.array((W / 2, .5, .5)), np.eye(3), 8); [k.fill((x + .5, TOP + 2, zc), np.array((.5, 2, .5)), np.eye(3), 8) for x in range(4, W, 6)]
        for x in PX: lamp_old(k, x, zc, TOP + 5.5, 1 if not g else -1)
    for x in (184,): [k.box((x, 21.2, z), (.9, .9, .5), "lampR", vox=False) for z in (3.6, D - 3.6)]
    k.mass = [(0, 21, 1, W, TOP + .3, D - 1), (0, 0, 5, 48, 21, D - 5), (320, 0, 5, W, 21, D - 5), (100, 0, 3, 120, 14, D - 3), (248, 0, 3, 268, 14, D - 3), (91, 14, 5, 134, 21, D - 5), (234, 14, 5, 277, 21, D - 5)]

@model(368, 40, 128, 1, grid=32)
def mostb(k, i):
    """широкий бетонный мост: рёбра арок, стойки под полотном"""
    neat(k); D = 128; W = 368; roadway(k, D); RZ = [6, 35, 64, 93, 122]; H = 23; RW = 2.2; YS = 4
    k.face("cnc", [(0, H, 1), (W, H, 1), (W, H, D - 1), (0, H, D - 1)], np.array((0, -1., 0)), .98)
    for a, b in ((44, 103), (117, 251), (265, 324)):
        m, h = (a + b) / 2, (b - a) / 2; c = (19 if h > 40 else 17.6) - YS; n = 18 if h > 40 else 10; f = lambda x: YS + c * (1 - ((x - m) / h) ** 2); th = lambda x: 2.6 + 1.6 * abs((x - m) / h) ** 2; P = [a + (b - a) * j / n for j in range(n + 1)]
        for z in RZ:
            z0, z1 = z - RW, z + RW; s = 0
            for p, q in zip(P, P[1:]):
                L = math.hypot(q - p, f(q) - f(p)); n0 = np.array((-(f(q) - f(p)), q - p, 0)) / L; n1 = np.array((-(f(q) + th(q) - f(p) - th(p)), q - p, 0)); n1 = n1 / np.linalg.norm(n1)
                k.face("cnc", [(p, f(p), z0), (q, f(q), z0), (q, f(q), z1), (p, f(p), z1)], -n0, .85, st=[(s, 0), (s + L, 0), (s + L, 5), (s, 5)]); k.face("cnc", [(p, f(p) + th(p), z1), (q, f(q) + th(q), z1), (q, f(q) + th(q), z0), (p, f(p) + th(p), z0)], n1, 1., st=[(s, 5), (s + L, 5), (s + L, 0), (s, 0)])
                for zz, g in ((z1, 1), (z0, -1)): k.face("cnc", [(p, f(p), zz), (q, f(q), zz), (q, f(q) + th(q), zz), (p, f(p) + th(p), zz)][::g], np.array((0, 0, float(g))), 1., st=[(s, 5), (s + L, 5), (s + L, 1), (s, 1)][::g])
                s += L
            for x in range(int(a), int(b)): y = f(x + .5); k.v[int(round(y)):int(round(y + 3 + 1.4 * abs((x + .5 - m) / h))), round(z) - 2:round(z) + 2, x] = 3
        # стойки и поперечные балки под полотном
        n = 14 if h > 40 else 6
        for j in range(n + 1):
            x = a + (b - a) * j / n; x = min(max(x, a + 1.2), b - 1.2); y = f(x) + th(x) - .6; bx(k, x - 1.1, x + 1.1, H - 2, H, 2.6, D - 2.6, "cnc", skip="u", vox=False); k.fill((x, H - .5, D / 2), np.array((1, .5, D / 2 - 3)), np.eye(3), 3)
            if y < H - 3: [bx(k, x - 1, x + 1, y, H - 2, z - 1.8, z + 1.8, "cnc", skip="ud") for z in RZ]
        for x in (m - h * .62, m + h * .62): y = f(x) + 1.4; [bx(k, x - .8, x + .8, y - 1, y + 1, p + RW, q - RW, "cnc", skip="fb") for p, q in zip(RZ, RZ[1:])]
    # быки: общий ростверк, три широких столба, ригель
    for x0, x1 in ((103, 117), (251, 265)):
        m = (x0 + x1) / 2; bx(k, x0 - 3, x1 + 3, 0, 4, 2, D - 2, "cnd", skip="d", vox=False); hollow(k, x0 - 3, x1 + 3, 0, 4, 2, D - 2, 2, 3); k.v[3, 2:D - 2, x0 - 3:x1 + 3] = 3; bx(k, x0, x1, 19.6, H, 2.4, D - 2.4, "cnc", skip="u", vox=False); k.fill((m, 21.5, D / 2), np.array((7, 1.5, D / 2 - 2.4)), np.eye(3), 3)
        for z, q in ((17.4, 14.6), (63, 14.6), (108.6, 14.6)): hollow(k, x0, x1, 4, 20, round(z - q), round(z + q), 2); bx(k, x0, x1, 4, 19.6, z - q, z + q, "cnc", skip="ud", vox=False); [bx(k, x0 - .4, x1 + .4, 4, 6.5, z + g * q - .4, z + g * q + .4, "cnd", vox=False) for g in (-1, 1)]
        for z in (1.2, D - 1.2): bx(k, x0 - 1, x1 + 1, 8, TOP + .5, *((0.1, 2.4) if z < 5 else (D - 2.4, D - .1)), "lim", vm=3); bx(k, m - 1.4, m + 1.4, 8.6, 25, *((0, .1) if z < 5 else (D - .1, D)), "c_steel", vox=False, skip="f" if z < 5 else "b")
    for x0, x1 in ((0, 44), (324, 368)):
        hollow(k, x0, x1, 0, H, 4, D - 4, 2, 1); k.v[0:H, 6:D - 6, 1 if x0 == 0 else W - 2] = 0; e = x1 if x0 == 0 else x0; n = 1 if x0 == 0 else -1; k.face("cnc", [(e, 0, D - 4), (e, 0, 4), (e, H, 4), (e, H, D - 4)][::n], np.array((float(n), 0, 0)), .95, st=[(q, H - y) for q, y in ((D - 4, 0), (4, 0), (4, H), (D - 4, H))][::n])
        for z, g in ((D - 4, 1), (4, -1)):
            k.face("lim", [(x0, 0, z), (x1, 0, z), (x1, H, z), (x0, H, z)][::g], np.array((0, 0, float(g))), 1., st=[(x, H - y) for x, y in ((x0, 0), (x1, 0), (x1, H), (x0, H))][::g])
            for q in range(5): x = x0 + 2.2 + q * 9.9; bx(k, x - 1.2, x + 1.2, 0, H, *sorted((z, z + g * 1.8)), "cnc", skip="d", vox=False)
            bx(k, x0, x1, 0, 3, *sorted((z, z + g * 1)), "cnd", skip="d", vox=False)
    # край полотна, перила, мачты
    for g in (0, 1):
        F = lambda a, b: (a, b) if not g else (D - b, D - a); bx(k, 0, W, 22.4, TOP + .7, *F(.5, 1.3), "alw", vox=False, skip="lr"); bx(k, 0, W, 23.6, 24.1, *F(.3, .5), "c_blue", vox=False, skip="lr"); zc = .95 if not g else D - .95
        for q in range(93): x = min(max(q * 4, .4), W - .4); bx(k, x - .16, x + .16, TOP + .7, TOP + 4.3, zc - .3, zc + .3, "c_steel", vox=False, skip="ud")
        for y in (1.6, 2.4, 3.2): k.log((0, TOP + y, zc), (W, TOP + y, zc), .13, "c_silver", n=3, ends=None, vox=False, smooth=False, wob=0)
        bx(k, 0, W, TOP + 4.2, TOP + 4.6, zc - .35, zc + .35, "c_silver", vox=False, skip="lr"); k.fill((W / 2, TOP + 4, zc), np.array((W / 2, .5, .5)), np.eye(3), 8); [k.fill((x + .5, TOP + 2, zc), np.array((.5, 2, .5)), np.eye(3), 8) for x in range(0, W, 6)]
        for q in range(10): lamp_new(k, 18.4 + q * 36.8, 10.2 if not g else D - 10.2, TOP + .5, 1 if not g else -1, h=12.6)
    for x in (184,): [bx(k, x - .6, x + .6, 21.6, 22.4, *e, "lampR", vox=False) for e in ((0, .5), (D - .5, D))]
    k.mass = [(0, 21.4, .6, W, TOP + .3, D - .6), (0, 0, 4, 48, 21.4, D - 4), (320, 0, 4, W, 21.4, D - 4), (102, 0, 1.5, 118, 13, D - 1.5), (250, 0, 1.5, 266, 13, D - 1.5), (91, 13, 4, 138, 21.4, D - 4), (230, 13, 4, 277, 21.4, D - 4)]
