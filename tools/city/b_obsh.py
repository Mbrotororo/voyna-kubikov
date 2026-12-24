"""Общественные здания: торговый центр, кинотеатр, больница, музей, вокзал, магазин у дома"""
from ckit import *

# ---------- общие приёмы ----------
def neat(k):
    """резать по кускам целыми многоугольниками, а не треугольниками: граней выходит на треть меньше"""
    face0, put0, size = k.face, k.put, (k.W, k.H, k.D)
    def cut(F, a, lim, sg):
        o = []
        for p, q in zip(F, F[1:] + F[:1]):
            d, e = (p[0][a] - lim) * sg, (q[0][a] - lim) * sg
            if d >= 0: o.append(p)
            if d * e < 0: f = d / (d - e); o.append(tuple(x + (y - x) * f for x, y in zip(p, q)))
        return o
    def parts(P, N, T):
        R_ = [[tuple(np.array(q, float) for q in v) for v in zip(P, N, T)]]
        for a in range(3):
            for lim in range(k.grid, size[a], k.grid):
                out = []
                for F in R_: d = [q[0][a] - lim for q in F]; out += [F] if min(d) > -1.2 or max(d) < 1.2 else [g for g in (cut(F, a, lim, 1), cut(F, a, lim, -1)) if len(g) > 2]
                R_ = out
        return [([q[0] for q in F], [q[1] for q in F], [tuple(q[2]) for q in F]) for F in R_]
    def put(m, P, N, t, ST): [put0(m, p, n, t, s) for p, n, s in parts(P, N, ST)]
    def face(m, P, N, t, uv=None, st=None):
        if m in SKIN: return face0(m, P, N, t, uv, st)
        for p, n, u in parts(P, N if isinstance(N, list) else [N] * len(P), uv or [(0, 0)] * len(P)): face0(m, p, n, t, uv=u)
    k.put = put
    k.face = face

def rects(u0, u1, y0, y1, H):
    """прямоугольник без проёмов H [(от, до, низ, верх, ...)] на прямоугольные куски"""
    X = sorted({u0, u1, *[min(max(q, u0), u1) for h in H for q in h[:2]]}); out = []
    for a, b in zip(X, X[1:]):
        if b - a < .02: continue
        m, y, I = (a + b) / 2, y0, []
        for h in sorted((h for h in H if h[0] < m < h[1]), key=lambda h: h[2]):
            if h[2] > y + .02: I.append((y, h[2]))
            y = max(y, h[3])
        if y < y1 - .02: I.append((y, y1))
        if out and out[-1][2] == I: out[-1][1] = b
        else: out.append([a, b, I])
    return [(a, b, c, d) for a, b, I in out for c, d in I]

def tiles(u0, u1, y0, y1, H):
    """то же, но полосами вдоль или поперёк: как выйдет меньше граней (полоса текстуры около 8 стадов, кусок 32)"""
    A = rects(u0, u1, y0, y1, H); B = [(a, b, c, d) for c, d, a, b in rects(y0, y1, u0, u1, [(h[2], h[3], h[0], h[1]) for h in H])]
    return min(A, B, key=lambda R_: sum((math.ceil((d - c) / 8) + .5) * math.ceil((b - a) / 32 + .3) for a, b, c, d in R_))

def fas(S, u0, u1, y0, y1, m, H=(), th=2, inner="inw", rev=None, t=1., sill=None, deep=.7, ins=False):
    """стена с проёмами. H: (от, до, низ, верх, что[, глубина]); что: имя картинки, материал, "glass" сквозное стекло, None открытый проём. ins: окна видно и изнутри"""
    rev = rev or m; S.fill(u0, u1, y0, y1, -th, 0, MAT[m][2])
    for r in tiles(u0, u1, y0, y1, H): S.quad(*r, 0, m, t)
    if inner:
        for r in tiles(u0, u1, y0, y1, [h for h in H if h[4] in (None, "glass")]): S.quad(*r, -th, inner, .9, back=True)
    for h in H:
        a, b, c, d, p = h[:5]; g = th if p in (None, "glass") else h[5] if len(h) > 5 else deep; S.fill(a, b, c, d, -th, 0, 0); p and S.fill(a, b, c, d, -th, 1 - th, 7)
        for P, n in () if g < .35 else (([(a, c, 0), (a, c, -g), (a, d, -g), (a, d, 0)], S.u3), ([(b, c, -g), (b, c, 0), (b, d, 0), (b, d, -g)], -S.u3), ([(a, c, 0), (b, c, 0), (b, c, -g), (a, c, -g)], np.array((0, 1., 0))), ([(a, d, -g), (b, d, -g), (b, d, 0), (a, d, 0)], np.array((0, -1., 0)))): S.k.face(rev, [S.at(*q) for q in P], n, .9)
        if p == "glass": S.quad(a, b, c, d, -.8, "glass"); S.quad(a, b, c, d, -.9, "glass", back=True)
        elif p in PIC:
            S.pic(a, b, c, d, -g, p)
            if ins: S.k.pic(p, [S.at(b, c, -th - .06), S.at(a, c, -th - .06), S.at(a, d, -th - .06), S.at(b, d, -th - .06)], -S.n, 1.1)
        elif p: S.quad(a, b, c, d, -g, p)
        if sill and p: S.box(a - .3, b + .3, c - .35, c, -.2, .5, sill, vox=False, skip="bd")

def part(k, name, P, n, x0=0., x1=1., y0=0., y1=1., t=1.):
    """кусок картинки-ячейки (доли ширины и высоты, y вниз) на четырёхугольник"""
    sh, x, y, w, h = PIC[name]; W, H = PSIZE[sh]; u0, u1, v0, v1 = (x + w * x0 + .05) / W, (x + w * x1 - .05) / W, (y + h * y0 + .05) / H, (y + h * y1 - .05) / H; k.face(sh, P, np.array(n, float), t, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])

def leaf(S, u, y, w=3, h=8, d=0., glass=True):
    """распахнутая створка поперёк стены"""
    S.box(u - .14, u + .14, y, y + h, d, d + w, "c_dark", vox=False)
    for sg in (1, -1): A = [S.at(u + sg * .17, y, d + w), S.at(u + sg * .17, y, d), S.at(u + sg * .17, y + h, d), S.at(u + sg * .17, y + h, d + w)]; A = A if sg > 0 else [A[1], A[0], A[3], A[2]]; part(S.k, "door3" if glass else "door2", A, S.u3 * sg, 0, .5 if glass else 1)

def vit(S, u0, u1, y0, y1, du=6, dy=6, fr="c_dark", doors=(), dh=8, m="glass", w=.55, d=.8, back=True):
    """витраж: стекло в раме, doors [(от, до)] открытые проёмы высотой dh"""
    H = [(a, b, y0, y0 + dh) for a, b in doors]; S.fill(u0, u1, y0, y1, -1, 0, 7); [S.fill(a, b, c, e, -1, 0, 0) for a, b, c, e in H]
    for r in rects(u0, u1, y0, y1, H): S.quad(*r, -.45, m); back and S.quad(*r, -.55, m, back=True)
    n = max(1, round((u1 - u0) / du))
    for i in range(n + 1): u = u0 + (u1 - u0) * i / n; lo = y0 + dh if any(a - .1 < u < b + .1 for a, b in doors) else y0; S.box(max(u0, u - w / 2), min(u1, u + w / 2), lo, y1, -.5 - d / 2, d / 2 - .5, fr, vox=False, skip="ud", t=1)
    n = max(1, round((y1 - y0) / dy))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        for a, b, _, _ in rects(u0, u1, y - .01, y + .03, H): S.box(a, b, max(y0, y - w / 2), min(y1, y + w / 2), -.4 - d / 2, d / 2 - .6, fr, vox=False, skip="lr", t=1)
    for a, b in doors:
        for e in (a, b): S.box(e - .25, e + .25, y0, y0 + dh, -1, .1, fr, vox=False, skip="d", t=1)
        S.box(a - .25, b + .25, y0 + dh, y0 + dh + .5, -1, .1, fr, vox=False, t=1); leaf(S, a + .1, y0, (b - a) / 2, dh, .1); leaf(S, b - .1, y0, (b - a) / 2, dh, .1)

GL = {"А": ["0,0 2,6 4,0", ".7,2 3.3,2"], "Б": ["3.7,6 0,6 0,0 3.2,0 4,.8 4,2.5 3.2,3.3 0,3.3"], "Ф": [".8,1.9 0,2.7 0,4.3 .8,5 3.6,5 4.4,4.3 4.4,2.7 3.6,1.9 .8,1.9", "2.2,6 2.2,0"], "В": ["0,0 0,6 3,6 3.7,5.3 3.7,4 3,3.3 0,3.3", "3,3.3 4,2.5 4,.8 3.2,0 0,0"], "Г": ["0,0 0,6 3.6,6"], "Е": ["3.8,6 0,6 0,0 3.8,0", "0,3.1 3.2,3.1"], "З": ["0,5.2 .8,6 3.2,6 3.9,5.3 3.9,4 3.2,3.2 1.2,3.2", "3.2,3.2 4,2.4 4,.8 3.2,0 .8,0 0,.8"], "И": ["0,6 0,0 4,6 4,0"], "Й": ["0,6 0,0 4,6 4,0", "1.1,7.45 2.9,7.45"],
      "К": ["0,0 0,6", "3.9,6 .2,3.1 4,0"], "Л": ["0,0 1.3,6 4,6 4,0"], "М": ["0,0 0,6 2.2,2.4 4.4,6 4.4,0"], "Н": ["0,0 0,6", "4,0 4,6", "0,3.1 4,3.1"], "О": ["1,0 0,1 0,5 1,6 3,6 4,5 4,1 3,0 1,0"], "П": ["0,0 0,6 4,6 4,0"], "Р": ["0,0 0,6 3.2,6 4,5.2 4,3.4 3.2,2.6 0,2.6"], "С": ["4,5 3,6 1,6 0,5 0,1 1,0 3,0 4,1"], "Т": ["0,6 4,6", "2,6 2,0"], "У": ["0,6 2.2,2.3", "4,6 1.7,.8 1,0 .1,0"], "Ц": ["0,6 0,0 4.4,0 4.4,-1", "3.8,6 3.8,0"], "Ы": ["0,6 0,0 2,0 2.6,.6 2.6,2.7 2,3.3 0,3.3", "4.2,0 4.2,6"], "Ь": ["0,6 0,0 3.2,0 4,.8 4,2.5 3.2,3.3 0,3.3"]}
def word(S, u, y, h, text, m="c_white", d=0., dep=.6, sw=1., gap=1.7, rail=None):
    """объёмные буквы из полос, середина в u, низ y, высота h; sw толщина полосы (шестая доля высоты = 1)"""
    q = h / 6; wd = lambda c: 2.4 if c == " " else max(float(p.split(",")[0]) for l in GL[c] for p in l.split()); L = sum(wd(c) + gap for c in text) - gap; x = u - L * q / 2; rail and [S.box(u - L * q / 2 - q, u + L * q / 2 + q, y + h * f, y + h * f + .3, d - .3, d, rail, vox=False) for f in (.2, .75)]
    for c in text:
        for l in GL.get(c, ()):
            P = [S.at(x + float(a) * q, y + float(b) * q, d + dep / 2) for a, b in (p.split(",") for p in l.split())]
            E = [(b - a) / np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; shut = np.allclose(P[0], P[-1]); J = [.5 * sw * q * math.tan(math.acos(max(-1, min(1, e @ f))) / 2) if e @ f > -.2 else .3 * sw * q for e, f in zip(E, E[1:])]; J = [J[0] if shut else 0] + J + [J[0] if shut else 0]  # концы полос доходят до угла стыка
            for a, b, e, j0, j1 in zip(P, P[1:], E, J, J[1:]): S.k.box((a + b + e * (j1 - j0)) / 2, (np.linalg.norm(b - a) + j0 + j1, sw * q, dep), m, np.stack([e, np.cross(S.n, e), S.n], 1), vox=False, t=1, skip="lrudb" if h < 2.5 else "" if d > .1 else "b")
        x += (wd(c) + gap) * q

def zprism(k, P, a, b, m, t=1., vox=True, skip=""):
    """выпуклый многоугольник P [(x, y)] против часовой стрелки, вытянутый по z от a до b. skip: f перед, b зад"""
    n = len(P); c = k.c
    if vox:
        w = k._win((min(p[0] for p in P), min(p[1] for p in P), a), (max(p[0] for p in P), max(p[1] for p in P), b))
        if w:
            c = k.c[w]; ok = np.ones(c.shape[:3], bool)
            for i in range(n): (u0, v0), (u1, v1) = P[i], P[(i + 1) % n]; ok &= (u1 - u0) * (c[..., 1] - v0) - (v1 - v0) * (c[..., 0] - u0) >= -.35 * math.hypot(u1 - u0, v1 - v0)
            k.v[w][ok] = MAT[m][2]
    if "f" not in skip: k.face(m, [(x, y, b) for x, y in P], np.array((0, 0, 1.)), t)
    if "b" not in skip: k.face(m, [(x, y, a) for x, y in P[::-1]], np.array((0, 0, -1.)), t)
    for i in range(n):
        (u0, v0), (u1, v1) = P[i], P[(i + 1) % n]; e = np.array((v1 - v0, u0 - u1, 0.)); L = np.linalg.norm(e)
        if L > 1e-6: k.face(m, [(u0, v0, b), (u0, v0, a), (u1, v1, a), (u1, v1, b)], e / L, t)

def flight(k, x0, x1, z, y0, y1, run=1., m="lim", sg=1):
    """ступени поперёк z: верхняя у z на высоте y1, вниз в сторону sg"""
    n = int(round(y1 - y0))
    for i in range(n): a = z + sg * run * i; b = z + sg * run * (i + 1); k.box(((x0 + x1) / 2, (y0 + y1 - i) / 2, (a + b) / 2), (x1 - x0, y1 - i - y0, run), m, skip="d" + ("b" if sg > 0 else "f"), t=1)

def booth(k, x0, x1, z0, z1, y, h=9, m="stg", face="f", th=1, cap="roof", at=None):
    """выход на крышу: будка с открытой дверью над лестницей"""
    for s in "fblr":
        S = Side(k, s, x0 if s in "fb" else x0, x1, z0 if s in "fb" else z0, z1, oy=y); c = at if at and s == face else S.L / 2; fas(S, 0, S.L, y, y + h, m, [(c - 2.5, c + 2.5, y, y + 8, None)] if s == face else [(c - 2, c + 2, y + 4, y + 7, "vent")] if S.L > 7 else [], th=th)
        if s == face: leaf(S, c - 2.5, y, 5, 8, 0, False)
    k.box(((x0 + x1) / 2, y + h + .5, (z0 + z1) / 2), (x1 - x0 + 1.6, 1, z1 - z0 + 1.6), cap, t=1)

def lid(k, x, y, z, r, h=.6, n=9, m="c_steel", top="c_black"):
    """круглая крышка: вентилятор на крыше, стол, тумба"""
    k.log((x, y, z), (x, y + h, z), r, m, n=n, vox=False, wob=0, ends=None, t=1); k.face(top, [(x + r * .9 * math.sin(q), y + h - .05, z + r * .9 * math.cos(q)) for q in np.arange(n) * 6.2832 / n], np.array((0, 1., 0)), 1)

def ahu(k, x, z, y, w=10, d=6, h=5, fans=2):
    """вентиляционная установка на крыше"""
    k.box((x, y + h / 2, z), (w, h, d), "c_silver", skip="d", t=1); k.fill(np.array((x, y + h / 2 - .5, z)), np.array((w / 2 - 1, h / 2 - .5, d / 2 - 1)), np.eye(3), 0)
    for sg in (1, -1):
        zz = z + sg * (d / 2 + .06)
        for j in range(max(1, int(w // 5))): a = x - w / 2 + .5 + j * (w - 1) / max(1, int(w // 5)); b = a + (w - 1) / max(1, int(w // 5)) - .4; P = [(a, y + 1.1, zz), (b, y + 1.1, zz), (b, y + h - .5, zz), (a, y + h - .5, zz)]; k.pic("vent", P if sg > 0 else [P[1], P[0], P[3], P[2]], (0, 0, sg))
    for j in range(fans): a = x + (j - (fans - 1) / 2) * w / fans; r = min(w / fans, d) * .36; lid(k, a, y + h, z, r)

def duct(k, P, y, s=2, m="als"):
    """короб по точкам [(x, z)] на крыше"""
    for (a, b), (c, d) in zip(P, P[1:]): k.box(((a + c) / 2, y + s / 2, (b + d) / 2), (abs(c - a) + s, s, abs(d - b) + s), m, t=1)

def acu(S, u, y, w=4, h=3.4):
    S.box(u, u + w, y, y + h, 0, 1.8, "c_white", vox=False, skip="b", t=.95); S.pic(u + .1, u + w - .1, y + .1, y + h - .1, 1.85, "ac")
def pipe(S, u, y0, y1, r=.38, m="c_silver"):
    S.k.log(S.at(u, y0, .6), S.at(u, y1, .6), r, m, n=6, vox=False, wob=0, ends=None, t=1); [S.box(u - .6, u + .6, y, y + .3, 0, .6, m, vox=False, skip="b") for y in np.arange(y0 + 3, y1, 11)]
def spot(S, u, y): S.box(u - .5, u + .5, y, y + .8, 0, 1.2, "c_dark", vox=False, skip="b"); S.box(u - .4, u + .4, y - .15, y, .2, 1.1, "lampY", vox=False, skip="bu")
def post(k, x, z, h=3.4, m="c_yellow"): k.log((x, 0, z), (x, h, z), .4, m, n=8, wob=0, ends=m, vox=False, t=1)
def pillar(k, x, z, y0, y1, s=2, m="cnc"): k.box((x, (y0 + y1) / 2, z), (s, y1 - y0, s), m, skip="ud", t=1)

def shelf(k, x0, x1, z0, z1, y, h=6, n=1, wall=""):
    """стеллаж с товаром: картинка витрины на длинных сторонах. wall: сторона, прижатая к стене"""
    k.box(((x0 + x1) / 2, y + h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0), "c_silver", skip="d", t=.9); r = random.Random(int(x0 * 7 + z0 * 3 + y)); along = x1 - x0 > z1 - z0
    for face in (("f", "b") if along else ("l", "r")):
        if face in wall: continue
        S = Side(k, face, x0, x1, z0, z1); c = max(1, round(S.L / 5.5))
        for j in range(c): a, b = S.L * j / c + .1, S.L * (j + 1) / c - .1; p = r.choice(("shop1", "shop2", "shop3", "shop4")); e = r.randrange(3) / 3; part(k, p, [S.at(a, y + .4, .06), S.at(b, y + .4, .06), S.at(b, y + h - .3, .06), S.at(a, y + h - .3, .06)], S.n, e + .03, e + .29, .26, .84, 1.1)
def desk(k, x, z, y, w=6, d=2.4, m="c_wood", top="c_grey"): k.box((x, y + 1.5, z), (w, 3, d), m, skip="d", t=1); k.box((x, y + 3.15, z), (w + .4, .3, d + .4), top, vox=False)
def tubes(k, x0, x1, z0, z1, y, nx, nz, w=6):
    """плоские светильники под потолком y"""
    for a in range(nx):
        for b in range(nz): x, z = x0 + (x1 - x0) * (a + .5) / nx, z0 + (z1 - z0) * (b + .5) / nz; k.box((x, y - .2, z), (w, .3, 1.2), "c_white", vox=False, skip="u", t=1.2)

def seat(k, x, z, y, L=8, ax="x", back=0, m="c_wood"):
    """лавка на двух ножках; back: спинка с этой стороны (-1, 0, 1)"""
    g = lambda a, b, c: (a, b, c) if ax == "x" else (c, b, a); k.box((x, y + 1.7, z), g(L, .35, 1.8), m, vox=False, t=1); [k.box(np.add((x, y + .75, z), g(q * L * .36, 0, 0)), g(.4, 1.5, 1.5), "c_dark", vox=False, skip="ud") for q in (-1, 1)]
    if back: k.box(np.add((x, y + 3, z), g(0, 0, back * .9)), g(L, 1.4, .25), m, vox=False, t=1)

def deck(k, R, y, m="slabs", holes=(), under="inw"):
    """перекрытие из прямоугольников R [(x0, x1, z0, z1)] с проёмами holes"""
    for a, b, c, d in R:
        for q in tiles(a, b, c, d, holes): plate(k, *q, y, m, under=under)

def drum(k, c, r, y0, y1, a0, a1, n, m="glass", fr="c_white", dy=5, gap=None, vm=None):
    """стена по дуге вокруг c (x, z): угол в градусах от +z к +x. gap (полширины, высота) проём посередине"""
    A = [math.radians(a0 + (a1 - a0) * j / n) for j in range(n + 1)]; P = [np.array((c[0] + r * math.sin(a), 0, c[1] + r * math.cos(a))) for a in A]; Y = np.array((0, 1., 0)); w = k._win((c[0] - r - 1, y0, c[1] - r - 1), (c[0] + r + 1, y1, c[1] + r + 1)); q = k.c[w]; dx, dz = q[..., 0] - c[0], q[..., 2] - c[1]; R_ = np.hypot(dx, dz); an = np.degrees(np.arctan2(dx, dz)); k.v[w][(R_ < r + .1) & (R_ > r - 1.35) & (an >= a0 - .5) & (an <= a1 + .5) & ~((np.abs(dx) < gap[0]) & (q[..., 1] < gap[1]) & (dz > 0) if gap else np.False_)] = vm or MAT[m][2]
    for j in range(n):
        p, q = P[j], P[j + 1]; e = (p + q) / 2 - (c[0], 0, c[1]); e /= np.linalg.norm(e); lo = gap[1] if gap and abs((p[0] + q[0]) / 2 - c[0]) < gap[0] else y0; f = [p + Y * lo, q + Y * lo, q + Y * y1, p + Y * y1]; k.face(m, f, e, 1, st=[(r * (A[i]), -y) for i, y in ((j, lo), (j + 1, lo), (j + 1, y1), (j, y1))] if m in SKIN else None); m == "glass" and k.face(m, [v - e * .1 for v in f[::-1]], -e, 1)
        if fr: [k.beam(p + Y * y, q + Y * y, .6, .35, fr, vox=False, skip="lr", t=1) for y in np.linspace(y0, y1, max(2, round((y1 - y0) / dy) + 1)) if y >= lo]; k.beam(p + Y * lo, p + Y * y1, .5, .6, fr, vox=False, skip="lr", t=1)

def disc(k, c, r, y, m, a0, a1, n, under="inw", zmin=-1e9, vox=3):
    """перекрытие в форме сегмента круга, хорда на z = zmin"""
    P = [(c[0] + r * math.sin(a), c[1] + r * math.cos(a)) for a in np.radians(np.linspace(a0, a1, n + 1))]; k.face(m, [(x, y, z) for x, z in P], np.array((0, 1., 0)), 1); under and k.face(under, [(x, y - 1, z) for x, z in P], np.array((0, -1., 0)), .85)
    w = k._win((c[0] - r, y - 1, max(zmin, c[1] - r)), (c[0] + r, y, c[1] + r)); q = k.c[w]; k.v[w][np.hypot(q[..., 0] - c[0], q[..., 2] - c[1]) < r - .5] = vox

def rail(k, a, b, y, h=3.4, m="c_silver"):
    """стеклянное ограждение из точки a (x, z) в b вдоль оси"""
    c = ((a[0] + b[0]) / 2, y + h / 2, (a[1] + b[1]) / 2); s = (max(.2, abs(b[0] - a[0])), h, max(.2, abs(b[1] - a[1]))); k.box(c, s, "glass", skip="d", t=1); k.box((c[0], y + h + .1, c[2]), (s[0] + .15, .3, s[2] + .15), m, vox=False, t=1)

def escal(k, xa, xb, z, y0, y1, w=4.5):
    """эскалатор вдоль x из (xa, y0) вверх в (xb, y1)"""
    n = int(y1 - y0); d = (xb - xa) / n; sg = 1 if d > 0 else -1
    for j in range(n): c = (xa + d * (j + .5), y0 + j + .5, z); k.box(c, (abs(d) + .02, 1, w - 1), "c_steel" if j % 2 else "c_dark", skip="dfb" + ("r" if sg > 0 else "l"), vox=False, t=1.1); k.fill(np.array(c) - (0, .5, 0), np.array((abs(d) / 2, 1, w / 2 - .5)), np.eye(3), 8)
    zprism(k, [(xa, y0 - .02), (xa + sg * 2, y0 - .02), (xb, y1 - 2.2), (xb, y1)], z - w / 2, z + w / 2, "c_silver", vox=False, skip="")
    for e in (-1, 1):
        zz = z + e * (w / 2 - .2); P = [(xa, y0, zz), (xb, y1, zz), (xb, y1 + 3.2, zz), (xa, y0 + 3.2, zz)]
        for q in (1, -1): k.face("glass", [np.add(v, (0, 0, q * .05)) for v in (P if q > 0 else P[::-1])], np.array((0, 0, float(q))), 1)
        k.beam((xa - sg * 1.5, y0 + 3.3, zz), (xa, y0 + 3.3, zz), .5, .4, "c_rubber", vox=False); k.beam((xa, y0 + 3.3, zz), (xb, y1 + 3.3, zz), .5, .4, "c_rubber", vox=False); k.beam((xa, y0 + .4, zz), (xb, y1 + .4, zz), .5, .7, "c_silver", vox=False)

def skylight(k, x0, x1, z0, z1, y, h=4, step=8, fr="c_white"):
    """стеклянный фонарь на крыше с коньком вдоль x, под ним должен быть проём"""
    for a, b, c, d in ((x0 - 1, x1 + 1, z0 - 1, z0), (x0 - 1, x1 + 1, z1, z1 + 1), (x0 - 1, x0, z0, z1), (x1, x1 + 1, z0, z1)): k.box(((a + b) / 2, y + 1, (c + d) / 2), (b - a, 2, d - c), "alw", skip="d", t=1)
    zc = (z0 + z1) / 2; hz = (z1 - z0) / 2 + .6; L = math.hypot(hz, h); up = np.array((0, y + 2 + h, zc))
    for sg in (1, -1):
        lo = np.array((0, y + 2, zc + sg * hz)); n = np.array((0, hz, sg * h)) / L; P = [lo + (x0 - .6, 0, 0), lo + (x1 + .6, 0, 0), up + (x1 + .6, 0, 0), up + (x0 - .6, 0, 0)]; k.face("glass", P, n, 1); k.face("glass", [v - n * .1 for v in P[::-1]], -n, 1)
        M = np.stack([np.array((1., 0, 0)), n, np.cross((1., 0, 0), n)], 1); k.fill((lo + up) / 2 + ((x0 + x1) / 2, 0, 0), np.array(((x1 - x0) / 2 + .5, .72, L / 2)), M, 7)
        for j in range(int((x1 - x0) // step) + 1): x = x0 + (x1 - x0) * j / int((x1 - x0) // step); k.beam(lo + (x, .1, 0), up + (x, .1, 0), .35, .5, fr, vox=False, skip="lrd")
    k.beam((x0 - .8, y + h + 2.2, zc), (x1 + .8, y + h + 2.2, zc), .6, .5, fr, vox=False)
    for x, g in ((x0 - .5, -1), (x1 + .5, 1)): k.prism([(z0 - .6, y + 2), (z1 + .6, y + 2), (zc, y + 2 + h)], x - .3, x + .3, "glass", t=1)

def bill(S, u, y, w=24, name="bill1", d=0., fr="c_dark"):
    """рекламный щит шириной w (вдвое ниже) в раме с лампами"""
    S.box(u - .5, u + w + .5, y - .5, y + w / 2 + .5, d, d + .7, fr, vox=False, skip="" if d else "b", t=1); S.pic(u, u + w, y, y + w / 2, d + .77, name, 1.1)
    for q in (.17, .5, .83): S.box(u + w * q - .12, u + w * q + .12, y + w / 2 + .8, y + w / 2 + 1, d, d + 2.4, "c_dark", vox=False, skip="b"); S.box(u + w * q - .8, u + w * q + .8, y + w / 2 + .5, y + w / 2 + 1.1, d + 2, d + 2.8, "c_steel", vox=False); S.box(u + w * q - .7, u + w * q + .7, y + w / 2 + .4, y + w / 2 + .5, d + 2.1, d + 2.7, "lampY", vox=False, skip="u")

def shoprow(k, x0, x1, z, zb, y, h, face, n, r):
    """ряд магазинов галереи: витрины на плоскости z смотрят в сторону face, перегородки до глубины zb"""
    S = Side(k, face, x0, x1, z, z); w = (x1 - x0) / n; sg = 1 if zb > z else -1; lo, hi = min(z + sg, zb), max(z + sg, zb)
    for j in range(n):
        a = S.L * j / n; b = a + w; g = round(a + 2 + (r.random() < .5) * (w - 10)); L = (round(a) + 1.5, g - .8) if g - a > w / 2 else (g + 6.8, round(b) - 1.5); fas(S, a, b, y, y + h, r.choice(("stw", "stg", "std")), [(g, g + 6, y, y + 9, None), (*L, y + 1, y + 10, r.choice(("shop2", "shop4", "shop2", "shop1")))], th=1, deep=.3)
        q = r.choice(("sg_cafe", "sg_book", "sg_pharm", None, None)); u = (a + b) / 2; c = r.choice(("c_red", "c_blue", "c_orange", "c_green", "c_dark", "c_navy")); S.box(a + 1.5, b - 1.5, y + 10.6, y + 13.8, 0, .5, c, vox=False, skip="b", t=1); q and S.pic(u - 5.2, u + 5.2, y + 10.7, y + 13.7, .56, q)
        x = x0 + w * (j + 1); j < n - 1 and partition(k, (round(x), lo), (round(x), hi), y, y + h, "inw", r.choice(("iny", "ing", "inb", "inp")))
        c = x0 + w * (j + .5); m = (lo + hi) / 2; q = (hi - lo) * .3; shelf(k, c - 5, c - 3, m - q, m + q, y, 5.5); y < 9 and shelf(k, c + 3, c + 5, m - q, m + q, y, 5.5); desk(k, c, (lo if sg < 0 else hi) - 0 + sg * -3 if sg > 0 else lo + 3, y, 5, 2, "c_beige")

def pw(k, x0, x1, z, y0, y1, doors, m="inw", m2=None, ax="x"):
    """перегородка с несколькими дверями [(от, до, открыта)] вдоль x (плоскость z смотрит на нас) или вдоль z (ax="z", x0..x1 это z, плоскость смотрит вправо)"""
    S = Side(k, "f", x0, x1, z - 1, z) if ax == "x" else Side(k, "r", z - 1, z, x0, x1); g = (lambda a, b: (a - x0, b - x0)) if ax == "x" else (lambda a, b: (x1 - b, x1 - a))
    fas(S, 0, x1 - x0, y0, y1, m, [(*g(a, b), y0, y0 + 8, None if o else "door2", .2) for a, b, o in doors], th=1, inner=m2 or m)
    for a, b, o in doors:
        if not o: u, v = g(a, b); k.pic("door2", [S.at(v, y0, -1.05), S.at(u, y0, -1.05), S.at(u, y0 + 8, -1.05), S.at(v, y0 + 8, -1.05)], -S.n)

def stair(k, x0, z0, ys, w=9, l=14, m="cnc", rm="c_dark", face="f"):
    """лестница вдоль z в шахте w на l. Этажные площадки шириной 4 у стороны face (f: большие z, b: малые) это само перекрытие, межэтажные напротив. Проём в перекрытиях даёт well()"""
    hw = (w - 1) / 2; run = l - 8; Z = (lambda z: 2 * z0 + l - z) if face == "f" else (lambda z: z); fw, bk = "bf" if face == "f" else "fb"
    for a, b in zip(ys, ys[1:]):
        half = round((b - a) / 2)
        for sg, y, n, xa in ((1, a, half, x0), (-1, a + half, int(b - a - half), x0 + w - hw)):
            for q in range(n): z = Z(z0 + 4 + ((q + .5) / n * run if sg > 0 else run - (q + .5) / n * run)); k.box((xa + hw / 2, y + q + .5, z), (hw, 1, run / n + .02), m, skip="d" + (fw + "l" if sg > 0 else bk + "r"), t=.95, vox=False); k.fill(np.array((xa + hw / 2, y + q, z)), np.array((hw / 2, 1, run / n / 2)), np.eye(3), 3)
            x = xa + (hw if sg > 0 else 0); e, f = Z(z0 + 4 + (0 if sg > 0 else run)), Z(z0 + 4 + (run if sg > 0 else 0)); [k.beam((x, y + v, e), (x, y + n + v, f), q, q * 1.5, rm, vox=False, skip="lr") for v, q in ((3.4, .2), (1.7, .12))]; k.face(m, [(xa, y - .6, e), (xa + hw, y - .6, e), (xa + hw, y + n - .6, f), (xa, y + n - .6, f)], np.array((0, -1., 0)), .8)
        k.box((x0 + w / 2, a + half - .5, Z(z0 + l - 2)), (w, 1, 4), m, t=1)
def well(x0, z0, w=9, l=14, face="f"): return (x0, x0 + w, z0, z0 + l - 4) if face == "f" else (x0, x0 + w, z0 + 4, z0 + l)

def cross(S, u, y, w, d=0., bg="c_green"):
    """белый крест на зелёном щите"""
    S.box(u - w / 2, u + w / 2, y, y + w, d, d + .8, bg, vox=False, skip="" if d else "b", t=1); c = y + w / 2; a, b = w * .37, w * .125
    S.box(u - a, u + a, c - b, c + b, d + .8, d + 1.2, "c_white", vox=False, skip="b", t=1.15); [S.box(u - b, u + b, *q, d + .8, d + 1.2, "c_white", vox=False, skip="b", t=1.15) for q in ((c + b, c + a), (c - a, c - b))]

def helipad(k, x, z, r, y, y0):
    """площадка для вертолёта: восьмиугольник на опорах от y0, круг и буква Н"""
    A = [math.pi / 8 + math.pi / 4 * j for j in range(8)]; P = [(x + r * math.sin(a), z + r * math.cos(a)) for a in A]; k.face("asph", [(a, y, b) for a, b in P], np.array((0, 1., 0)), 1); k.face("cnd", [(a, y - 1, b) for a, b in P], np.array((0, -1., 0)), .8); c = r * math.cos(math.pi / 8)
    w = k._win((x - r, y - 1, z - r), (x + r, y, z + r)); q = k.c[w]; dx, dz = np.abs(q[..., 0] - x), np.abs(q[..., 2] - z); k.v[w][(dx < c) & (dz < c) & (dx + dz < c * 1.414)] = 3
    for (a, b), (e, f) in zip(P, P[1:] + P[:1]): k.beam((a, y - .5, b), (e, y - .5, f), .6, 1.3, "c_white", vox=False, skip="lr"); n = np.array(((a + e) / 2 - x, 0, (b + f) / 2 - z)); n /= np.linalg.norm(n); v = [np.array((a, y - .9, b)), np.array((e, y - .9, f))]; k.beam(v[0] + n * 2, v[1] + n * 2, .2, .2, "c_steel", vox=False, skip="lr"); [k.beam(q, q + n * 2, .2, .2, "c_steel", vox=False, skip="lr") for q in v]; k.box((a * .97 + x * .03, y + .2, b * .97 + z * .03), (.7, .5, .7), "lampY", vox=False, skip="d")
    n = 20; R0, R1 = r * .72, r * .78; g = lambda q, R: (x + R * math.sin(q), y + .06, z + R * math.cos(q)); up = np.array((0, 1., 0))
    for j in range(n): a, b = 6.2832 * j / n, 6.2832 * (j + 1) / n; k.face("c_yellow", [g(a, R0), g(a, R1), g(b, R1), g(b, R0)], up, 1)
    for a, b, c_, d in ((-6, -4, -7, 7), (4, 6, -7, 7), (-4, 4, -1, 1)): k.face("c_white", [(x + p * r / 19, y + .07, z + q * r / 19) for p, q in ((a, d), (b, d), (b, c_), (a, c_))], up, 1.15)
    for a in (-1, 1):
        for b in (-1, 0, 1): pillar(k, round(x + a * r * .55), round(z + b * r * .55), y0, y - 1, 2, "c_steel")
    x -= c; z += 4; n = int(y - y0); [k.box((x - 1.3 * (n - q) + .65, y0 + (q + 1) / 2, z), (1.32, q + 1, 4), "c_steel", skip="dr", t=1) for q in range(n)]; [k.beam((x - 1.3 * n, y0 + 3.6, z + e), (x, y + 3.4, z + e), .2, .2, "c_yellow", vox=False, skip="lr") for e in (-1.9, 1.9)]; [k.beam((x - 1.3 * n * f, y0 + n * (1 - f), z + e), (x - 1.3 * n * f, y0 + n * (1 - f) + 3.5, z + e), .2, .2, "c_yellow", vox=False, skip="ud") for e in (-1.9, 1.9) for f in (0, 1)]

def bed(k, x, z, y): k.box((x, y + 1.4, z), (3.4, 1.2, 7), "c_white", t=1); k.box((x, y + 2.2, z - 2.4), (2.6, .5, 1.6), "c_silver", vox=False, skip="d"); k.fill(np.array((x, y + .5, z)), np.array((1, .5, 2)), np.eye(3), 9); k.box((x, y + .4, z), (2.6, .8, 6), "c_dark", vox=False, skip="ud")

def dock(k, x0, x1, zw, zi, y=4, gates=(), out=7, hall=1, run=14, m="cnd", side=-1, steps=None):
    """разгрузка сзади: платформа у стены zw (смотрит в -z) с пандусом вдоль x и склад на той же высоте внутри до zi"""
    k.box(((x0 + x1) / 2, y / 2, zw - out / 2), (x1 - x0, y, out), m, skip="df", t=1); k.fill(np.array(((x0 + x1) / 2, y / 2 - .5, zw - out / 2)), np.array(((x1 - x0) / 2 - 1, y / 2 - .5, out / 2 - 1)), np.eye(3), 0); a = x0 if side < 0 else x1; b = a + side * run
    zprism(k, [(b, 0), (a, 0), (a, y)] if side < 0 else [(a, 0), (b, 0), (a, y)], zw - out, zw - 1, m)
    k.box(((x0 + x1) / 2, y - .5, zw - out - .1), (x1 - x0, .7, .3), "c_yellow", vox=False); S = Side(k, "b", x0, x1, zw, zi)
    for g in gates:
        for e in (1, 8): S.box(x1 - g - e - .5, x1 - g - e + .5, .8, 3.2, out, out + .6, "c_rubber", vox=False, skip="b")
    for e in (-1, 0): # перила пандуса
        A, B = (a, y + 3.4, zw - out + .3), (b, 3.4, zw - out + .3); k.beam(tuple(np.add(A, (0, e * 1.5, 0))), tuple(np.add(B, (0, e * 1.5, 0))), .2, .2, "c_yellow", vox=False)
    for f in (0, .5, 1): x = a + (b - a) * f; k.beam((x, y * (1 - f), zw - out + .3), (x, y * (1 - f) + 3.4, zw - out + .3), .25, .25, "c_yellow", vox=False)

# ---------- магазин у дома ----------
@model(110, 30, 76, 3)
def super(k, i):
    neat(k)
    x0, x1, z0, z1, zi = 4, 106, 13, 60, 27; W = x1 - x0; top = (15, 13, 16)[i]; m = ("pbw", "fbr", "rbd")[i]; dx = 62; F, B, Lf, Rt = (Side(k, s, x0, x1, z0, z1, oy=1) for s in "fblr"); sl = ("c_white", "cnc", "c_dark")[i]
    # перед: витрины и открытый вход шириной 12 (по x от en до en + 12)
    en = (42, 46, 80)[i]
    H = [[(a, a + 16, 2, 11, p) for a, p in ((4, "shop2"), (22, "shop4"), (62, "shop2"), (81, "shop4"))], [(a, a + 14.2, 2, 10, "shop3") for a in (4, 24, 64)] + [(83, 88, 1, 9, None), (90, 98, 3, 9, "wtall")], [(3, 70, 1.6, 13, "glass")]][i]
    fas(F, 0, W, 0, top, m, H + [(en - 4 - 2 * (i == 0), en + 8 + 6 * (i == 0), 1, 10, None)], sill=sl, ins=i < 2)
    for S in (Lf, Rt): fas(S, 0, S.L, 0, top, m, [(a, a + 6, 6, 11, "wblind") for a in ((8, 20, 32) if S is Lf else (9, 21, 33))], sill=sl, ins=True)
    fas(B, 0, W, 0, top, m, [(x1 - 80, x1 - 70, 4, 12, "gate"), (x1 - 98, x1 - 88, 4, 12, None), (77, 82, 1, 9, None)] + [(a, a + 6, 6, 10, "wdark") for a in (48, 62, 92)], sill=sl)
    dock(k, 66, 103, z0, zi, 4, (70, 88), run=16); leaf(B, 77, 1, 5, 8, 0, False); B.box(75, 84, 0, 1, 0, 4, "cnc", t=1); B.box(74.5, 84.5, 9.6, 10.1, 0, 4, "c_dark", vox=False)
    B.box(1, 38, 12.6, 13.2, 0, 6.6, "rbl", t=1, vox=False); [k.beam((x, 13, z0 - 6), (x, 15.4 if i != 1 else 12.8, z0), .25, .25, "c_dark", vox=False) for x in (68, 85, 103)]; B.box(4, 14, 4, 12, .1, .5, "c_steel", vox=False, skip="b"); [acu(B, u, 7) for u in (55, 70, 86)]; [pipe(S, u, .5, top) for S, u in ((B, 40), (Lf, 1.5), (Rt, S.L - 1.5))]; B.pic(42, 45, 4, 7, .1, "meter")
    # полы, перегородки, товар
    plate(k, x0 + 2, x1 - 2, z0 + 2, z1 - 2, 1, "slabs"); plate(k, dx, x1 - 2, z0 + 2, zi, 4, "slabs"); plate(k, x0 + 2, x1 - 2, z0 + 2, z1 - 2, top, "roof")
    k.box(((dx + x1 - 2) / 2, 2.5, zi + .5), (x1 - 2 - dx, 3, 1), "cnc", t=1); flight(k, 78, 84, zi + 1, 1, 4, 1.4, "cnc")
    partition(k, (dx, zi), (x1 - 2, zi), 4, top - 1, "inw", door=(16, 22)); partition(k, (x0 + 2, zi), (dx, zi), 1, top - 1, "inw", door=(40, 45)); partition(k, (dx, z0 + 2), (dx, zi), 1, top - 1, "ing"); partition(k, (30, z0 + 2), (30, zi), 1, top - 1, "iny", door=(4, 9))
    for x in (14, 26, 38, 62, 74, 88): shelf(k, x, x + 3, 34, 49, 1)
    shelf(k, 7, 45, zi + 1, zi + 3, 1, 7, wall="b"); shelf(k, x0 + 2, x0 + 4, 34, 52, 1, 7, wall="l"); shelf(k, x1 - 4, x1 - 2, 34, 52, 1, 7, wall="r"); shelf(k, 66, 74, 17, 19, 4, 7); shelf(k, 88, 100, 23, 26, 4, 7)
    for x in (54, 62, 70): desk(k, x, 52, 1, 2.6, 6, "c_dark"); k.box((x + .4, 5, 50.6), (1.4, 1.4, 1), "c_black", vox=False)
    desk(k, 16, 20, 1); k.box((9, 4.5, 24), (4, 7, 3), "c_grey"); [k.box((66 + 5 * q, 5.5 + (q % 2) * .5, 24), (4, 3 + q % 2, 4), "c_wood") for q in range(3)]; [pillar(k, x, z, 1, top - 1) for x in (33, 57, 84) for z in (31, 55)]; tubes(k, 8, 102, 30, 58, top - 1, 6, 3)
    k.mass = [(x0, 0, z0, x1, top + 2, z1)]
    if i != 1:
        parapet(k, x0, x1, z0, z1, top, h=2, m=m if i else "cnc", cap="c_dark"); ahu(k, 22, 26, top, 12, 7, 5, 2); ahu(k, 60, 24, top, 8, 6, 4, 1); duct(k, [(28, 26), (44, 26), (44, 40)], top); [k.log((x, top, z), (x, top + 3, z), .8, "sheet", n=8) for x, z in ((70, 44), (18, 44), (88, 30))]; k.box((92, top + 1.5, 24), (6, 3, 5), "stg", skip="d")
    if i == 0:
        for S in (F, B, Lf, Rt): S.box(0, S.L, 0, 1.4, 0, .35, "grn", vox=False, skip="bd"); S.box(0, S.L, top - 2.4, top + 2.2, 0, .5, "alr", vox=False, skip="b", t=1)
        G = dict(fr="c_dark"); vit(Side(k, "f", 38, 62, 58, 68, oy=1), 0, 24, 1, 11, 6, 10, doors=[(3, 9), (15, 21)], **G); [vit(Side(k, s, 38, 62, 60, 68), 0, 8, 1, 11, 4, 10, **G) for s in "lr"]
        k.box((50, .5, 67), (30, 1, 14), "slabs", t=1); k.box((50, 15, 65), (28, 8, 10), "alr", t=1); k.box((50, 19.3, 65), (28.8, .6, 10.8), "c_dark", vox=False); S = Side(k, "f", 36, 64, 60, 70); S.box(1.5, 26.5, 11.8, 18.2, 0, .5, "c_dark", vox=False, skip="b"); S.pic(2, 26, 12.2, 17.8, .56, "sg_food"); [post(k, x, 74) for x in (38, 44, 50, 56, 62)]; k.mass += [(36, 0, 60.35, 64, 19, 70)]
        F.box(3, 34, 12.6, 13, 0, 3.4, "c_red", vox=False); F.box(62, 98, 12.6, 13, 0, 3.4, "c_red", vox=False)
    if i == 1:  # скатная крыша, кирпичные столбы, крыльцо с фронтоном
        zc = (z0 + z1) / 2
        for sg in (1, -1):
            A = np.array((x0 - 2, 12.4, zc + sg * 27)); T = np.array((x0 - 2, 25.6, zc)); d = T - A; L = np.linalg.norm(d); n = np.array((0, d[2] * -sg, 0)) ; n = np.array((0., abs(d[2]), sg * d[1])) / L; M = np.stack([np.array((1., 0, 0)), n, np.cross((1., 0, 0), n)], 1); k.box((A + T) / 2 + np.array((W / 2 + 2, 0, 0)), (W + 4, 1.6, L + .8), "tile", M, t=1); k.box((55, 12.2, zc + sg * 27.1), (W + 4, 1, .8), "c_white", vox=False, t=1)
        for x in (x0, x1 - 1.5): k.prism([(z0, 13), (z1, 13), (zc, 25)], x, x + 1.5, "fbb", t=1); S = Rt if x > 50 else Lf; S.box(S.L / 2 - 2.4, S.L / 2 + 2.4, 15.4, 20.4, 0, .3, "c_white", vox=False, skip="b"); S.pic(S.L / 2 - 2, S.L / 2 + 2, 15.8, 19.8, .36, "vent")
        for S in (F, B, Lf, Rt): S.box(0, S.L, 0, 1.6, 0, .5, "cnd", vox=False, skip="bd"); S.box(0, S.L, 11.6, 12.4, 0, .4, "fbb", vox=False, skip="b")
        for u in (.4, 20.6, 40.6, 60.6, 80.3, 100): F.box(u - .9 + .5, u + 1.1, 1.6, 11.6, 0, .6, "fbb", vox=False, skip="b", t=1)
        k.box((52, .5, 66), (18, 1, 12), "slabs", t=1); [pillar(k, x, 69, 1, 11, 2, "fbb") for x in (45, 59)]; zprism(k, [(42, 11), (62, 11), (62, 12.6), (52, 20), (42, 12.6)], 58, 70.4, "stw"); S = Side(k, "f", 42, 62, 60, 70.4); S.pic(3, 17, 11.2, 14.7, .1, "sg_food"); F.pic(82.2, 92.2, 9.4, 12.4, .5, "sg_pharm"); leaf(F, 83, 1, 5, 8); k.box((89.5, .5, 63), (12, 1, 6), "slabs", t=1); leaf(F, 42, 1, 6, 8); leaf(F, 54, 1, 6, 8)
        for sg in (1, -1): k.beam((52, 20.6, 64.4), (52 + sg * 11.4, 12.2, 64.4), 13.4, .7, "tile", vox=False, t=1)
        k.box((24, 23, zc - 7), (4, 8, 4), "fbr", t=1); k.box((24, 27.3, zc - 7), (5, .6, 5), "cnc", vox=False); k.mass += [(x0 - 1, 13.35, zc - 17, x1 + 1, 19, zc + 17), (x0 - 1, 19.35, zc - 7, x1 + 1, 25, zc + 7), (42, 0, 60.35, 62, 16, 70)]; k.mass[0] = (x0, 0, z0, x1, 13, z1)
    if i == 2:  # тёмный профлист, яркий угловой объём со входом, стеклянная стена
        for u in np.arange(3, 70.1, 6.1): F.box(u - .2, u + .2, 1.6, 13, -.9, .3, "c_dark", vox=False, skip="ud")
        F.box(2, 71, 13, 13.5, 0, 5, "c_dark", vox=False); F.box(2, 71, 1, 1.6, 0, .6, "c_dark", vox=False); [k.beam((x, 13.4, z1 + 4.8), (x, 16, z1), .2, .2, "c_steel", vox=False) for x in range(10, 74, 10)]
        X = Side(k, "f", 74, 108, 46, 66, oy=1); hh = 23; fas(X, 0, 34, 0, hh, "alw", [(4, 28, 1, 11, None)], rev="c_orange", deep=1.4); [Side(k, s, 74, 108, 46, 66, oy=1).wall(*((0, 20) if s == "r" else (0, 20)), 0 if s == "r" else 0, hh, "alw") for s in "r"]; Side(k, "l", 74, 108, 46, 66, oy=1).wall(14, 20, 0, hh, "alw"); Side(k, "l", 74, 108, 46, 66, oy=1).wall(0, 14, 16, hh, "alw"); Side(k, "b", 74, 108, 46, 66, oy=1).wall(0, 32, 16, hh, "alw"); plate(k, 76, 104, 48, 64, hh, "roof"); plate(k, 76, 104, 48, 64, 1, "slabs"); parapet(k, 74, 108, 46, 66, hh, 1, "alw", "c_orange")
        vit(Side(k, "f", 78, 102, 46, 63, oy=1), 0, 24, 1, 11, 6, 10, doors=[(6, 12), (12.5, 18)]); X.box(0, 32, 14, 21, 0, .6, "c_orange", vox=False, skip="b", t=1); word(X, 16, 15.5, 4, "МАГАЗИН", "c_white", .6, .5); k.box((90, .5, 69), (32, 1, 10), "slabs", t=1); k.mass += [(74, 0, 46, 108, 24, 66)]
        S = Side(k, "f", 0, 72, 0, 63); [seat(k, 12 + q * 16, 68, 0, 7) for q in range(4)]
del super

# ---------- торговый центр ----------
@model(200, 60, 130, 2)
def mall(k, i):
    neat(k)
    x0, x1, z0, z1, R, y2 = 4, 196, 28, 106, 31, 16; r = random.Random(7 + i * 5); a0, a1 = ((76, 124), (38, 90))[i]; hall = ("rbl", "alw")[i]; low = "grn"
    V = [[(4, 60, 60, 112, 40, "alr"), (130, 196, 66, 110, 37, "ald")], [(98, 196, 56, 112, 41, "trv")]][i]  # большие объёмы: x, z, высота, отделка
    F, B, Lf, Rt = (Side(k, s, x0, x1, z0, z1, oy=1) for s in "fblr"); st = [(6, 15, 30, 50), (185, 194, 80, 100)]; hol = [well(6, 30, 9, 20), well(185, 80, 9, 20, "b")]
    # наружные стены
    for a, b in ([(60, 76), (124, 130)], [(4, 38), (90, 98)])[i]: fas(F, a - 4, b - 4, 0, R, ("alw", "alb")[i], [(a, a + 14, 2, 10, "shop4") for a in ((2, 18) if i and a == 4 else ())])
    for S, fx in ((Lf, x0), (Rt, x1)):
        v = [q for q in V if fx in q[:2]]; zf = v[0][2] if v else z1; g = (lambda z: z - z0) if S is Lf else (lambda z: z1 - z); P = [(z0, zf, hall)] + ([(zf, z1, v[0][5])] if v else [])
        for a, b, m in P:
            u0, u1 = sorted((g(a), g(b))); fas(S, u0, u1, 0, R, m, [(q, q + 5, 1, 9, None) for q in [g(41 if S is Lf else 74) - 2.] if u0 < q < u1])
        D = g(41 if S is Lf else 74) - 2; leaf(S, D, 1, 5, 8, 0, False); S.box(D - 2, D + 7, 9.6, 10.2, 0, 3.6, "c_dark", vox=False); S.box(D - 2, D + 7, 0, 1, 0, 3.6, "cnc", t=1); S.box(0, S.L, 0, 2, 0, .4, low, vox=False, skip="bd") if 0 else None
        for q in range(3): u = g(zf - 8 - q * 13); u > 3 and u < S.L - 3 and S.box(u - 1.2, u + 1.2, 12, 29, 0, .5, ("c_red", "c_orange", "c_yellow")[q] if i == 0 else "alb", vox=False, skip="b", t=1)
    gates = (122, 140, 158, 172); fas(B, 0, 192, 0, R, hall, [(x1 - q - 10, x1 - q, 5, 14, None if q == 140 else "gate") for q in gates] + [(x1 - 24, x1 - 19, 1, 9, None), (x1 - 60, x1 - 50, 1, 9, "gate")] + [(x1 - q - 8, x1 - q, 22, 28, "vent") for q in (30, 62, 94)])
    leaf(B, x1 - 24, 1, 5, 8, 0, False); B.box(x1 - 26, x1 - 17, 0, 1, 0, 4, "cnc", t=1); dock(k, 118, 184, z0, 46, 5, gates, out=8, run=22); B.box(x1 - 186, x1 - 116, 15.6, 16.4, 0, 8, "rbd", t=1, vox=False); [k.beam((x, 16.2, z0 - 7.5), (x, 21, z0), .3, .3, "c_dark", vox=False) for x in range(118, 187, 17)]; [pipe(B, u, .5, R) for u in (1.5, 80, 130, 190)]; [acu(B, u, 11) for u in (96, 104, 112)]; B.box(150, 182, 22, 26, 0, 2.5, "sheet", vox=False, skip="b")
    for a, b, c, d, h, m in V:
        S = Side(k, "f", a, b, c, d, oy=1); w = b - a; n = int(w // 18); g = (w - n * 16) / (n + 1); W = [(g + j * (16 + g), g + j * (16 + g) + 16, 2, 11, ("shop2", "shop4", "shop1", "shop2")[(j + i) % 4]) for j in range(n)]
        if i == 1: W = W[:-2] + [(w - 38, w - 4, 1.6, 34, None)]
        fas(S, 0, w, 0, h, m, W + ([(5, w - 5, 19, 27, "glass")] if m == "ald" else []), sill="c_dark"); S.box(0, w, 0, 1.5, 0, .4, low, vox=False, skip="bd", t=1)
        for f in "lr": T = Side(k, f, a, b, c, d, oy=1); e = d - z1; p, q = (T.L - e, T.L) if f == "l" else (0, e); T.wall(p, q, 0, h, m); T.wall(*((0, p) if f == "l" else (q, T.L)), R, h, m, th=1)
        Side(k, "b", a, b, c, d, oy=1).wall(0, w, R, h, m, th=1); deck(k, [(a + 2, b - 2, c + 2, d - 2)], h - 2, "rofl")
        for f in "fblr": T = Side(k, f, a, b, c, d); T.box(-.3, T.L + .3, h, h + .5, -2.2, .4, "c_dark", vox=False, t=1)
        for u, v, *_ in W[:3 if i else 4]: S.box(u - .6, v + .6, 11.4, 12, 0, 3.4, "c_dark", vox=False, t=1)
    # полы и крыша
    X = [(6, 194, z0 + 2, 104)] + [(a + 2, b - 2, 104, d - 2) for a, b, c, d, h, m in V]; vd = [(24, a0 + 12, 56, 68), (a1 - 12, 176, 56, 68)] if i == 0 else [(24, 50, 56, 68), (66, 176, 56, 68)]; atr = (a0 + 3, a1 - 3, 78, 110)
    deck(k, X, 1, "plaza", under=None); deck(k, X, y2, "slabs", vd + hol + [atr]); lan = [(46, 154)] if i == 0 else [(28, 58), (70, 100 - 6)]; deck(k, X[:1], R, "roof", [(a, b, 56, 68) for a, b in lan] + hol[:1] + [(a + 2, b - 2, c + 2, 104) for a, b, c, d, h, m in V] + [(a0 + 2, a1 - 2, 92, 104)])
    k.box((150, 4.5, 38), (68, 1, 16), "cnd", skip="d", t=1); k.fill(np.array((150, 3, 46.5)), np.array((34, 2, .5)), np.eye(3), 3); k.box((150, 2.5, 46.5), (68, 3, 1), "cnc", vox=False, t=1); flight(k, 128, 136, 47, 1, 5, 1.2, "cnc")
    # галерея
    for x in range(30, 180, 24):
        for z in (52, 72):
            if not (a0 < x < a1 and z == 72): pillar(k, x, z, 1, R - 1, 2, "alw")
    for y in (1, y2):
        h = 14; shoprow(k, 16, a0, 75, 104, y, h, "b", 2 if i == 0 else 1, r); shoprow(k, a1, 184, 75, 104, y, h, "b", 3 if i == 0 else 4, r)
        if y == 1: shoprow(k, 16, 42, 48, 30, y, h, "f", 1, r); partition(k, (117, 30), (117, 49), y, y + h); partition(k, (117, 48), (194, 48), y, y + h, "inw", "ing", door=(12, 18)); [shelf(k, x, x + 3, 31, 42, 1, 7) for x in (52, 63, 74, 85, 96)]; [desk(k, x, 46, 1, 2.6, 6, "c_dark") for x in (57, 68, 79, 90)]; partition(k, (42, 30), (42, 49), y, y + h)
        else: shoprow(k, 16, 184, 48, 30, y, h, "f", 6, r)
        for a, b, c, d in st: xx = b if a < 50 else a - 1; partition(k, (xx, c), (xx, d), y, y + h, "inw", door=(14, 19) if a < 50 else None); partition(k, (a, d if a < 50 else c - 1), (b, d if a < 50 else c - 1), y, y + h, door=None if a < 50 else (2, 7))
    stair(k, 6, 30, [1, y2, R], 9, 20); booth(k, 5, 16, 29, 51, R); stair(k, 185, 80, [1, y2], 9, 20, face="b")
    for a, b, c, d in vd: rail(k, (a, 55.5), (b, 55.5), y2); rail(k, (a, 68.5), (b, 68.5), y2); rail(k, (a - .5, 56), (a - .5, 68), y2) if a in (24,) else None; rail(k, (b + .5, 56), (b + .5, 68), y2) if b == 176 else None
    a, b, c, d = atr; rail(k, (a, c - .5), (b, c - .5), y2); q = [(a0 + 12, -1, 59), (a0 + 12, -1, 65), (a1 - 12, 1, 65)] if i == 0 else [(66, 1, 59), (66, 1, 65)]
    for x, sg, z in q: escal(k, x + sg * 27, x, z, 1, y2)
    for x in (34, 100, 160): seat(k, x, 62 if i else 64, 1, 9); k.box((x + 8, 2, 62), (4, 2, 4), "c_wood", t=1); k.blob((x + 8, 5, 62), (4.4, 5, 4.4), "c_leafy", seed=x, sub=2, vox=False)
    [skylight(k, a, b, 56, 68, R) for a, b in lan]; tubes(k, 20, 180, 50, 54, y2 - 1, 8, 1); tubes(k, 20, 180, 70, 74, R - 1, 8, 1)
    # крыша: ряды вентиляции
    parapet(k, x0, x1, z0, z1 if i == 0 else z1, R, 2, "rbl", "c_dark") if 0 else None
    for f, p, q in (("b", 0, 192), ("l", 0, V[0][2] - z0 if i == 0 else 78), ("r", z1 - V[-1][2], 78)): T = Side(k, f, x0, x1, z0, z1); T.box(p, q, R, R + 2.4, -1.4, 0, hall, skip="d", t=1); T.box(p - .2, q + .2, R + 2.4, R + 2.8, -1.7, .3, "c_dark", vox=False)
    for j in range(5): ahu(k, 40 + j * 28, 37, R, 14, 8, 6, 2); duct(k, [(40 + j * 28, 41), (40 + j * 28, 46)], R)
    duct(k, [(40, 47), (152, 47)], R, 2.4); [k.log((x, R, z), (x, R + 4, z), 1, "sheet", n=8) for x, z in ((30, 52), (54, 32), (110, 52), (170, 44))]; ahu(k, 168, 80, V[-1][4] - 2, 16, 8, 6, 3); ahu(k, 146, 80, V[-1][4] - 2, 12, 8, 5, 2)
    k.mass = [(x0, 0, z0, x1, R + 2, z1)] + [(a, R + 2.35, c, b, h, z1 + .35) for a, b, c, d, h, m in V] + [(a, 0, z1 + .35, b, h, d) for a, b, c, d, h, m in V]
    if i == 0:  # стеклянный куб атриума в белой раме
        A = Side(k, "f", a0, a1, 90, 120, oy=1); vit(A, 0, 48, 1, 41, 6, 5, "c_white", [(9, 15), (18, 24), (24.5, 30), (33, 39)], 8)
        for f in "lr": T = Side(k, f, a0, a1, 90, 120); p, q = (16, 30) if f == "l" else (0, 14); vit(T, p, q, 1, 41, 7, 5, "c_white"); vit(T, *((0, 16) if f == "l" else (14, 30)), R, 41, 8, 4, "c_white")
        vit(Side(k, "b", a0, a1, 90, 120), 0, 48, R, 41, 6, 4, "c_white"); deck(k, [(a0 + 1, a1 - 1, 104, 119)], 1, "plaza"); deck(k, [(a0, a1, 90, 120)], 42, "rofl"); [pillar(k, x, z, 1, 41, 2, "c_white") for x in (a0 + 2, a1 - 2) for z in (92, 118)]
        for x in (a0 - 1.5, a1 + 1.5): k.box((x, 22, 117.5), (3, 44, 9), "alw", skip="d", t=1)
        k.box((100, 43.5, 117.5), (54, 3, 9), "alw", t=1); k.box((100, .5, 123.5), (54, 1, 7), "plaza", skip="d", t=1); A.box(4, 44, 11, 12.4, 0, 7.5, "alw", t=1); A.box(4, 44, 10.8, 11, .5, 7, "c_white", vox=False); [spot(A, u, 10.6) for u in (12, 21, 27, 36)]
        word(Side(k, "f", 76, 124, 0, 122), 24, 45.2, 5, "ТОРГОВЫЙ ЦЕНТР", "c_red", -2, .8, 1.05); S = Side(k, "f", 4, 60, 60, 112); bill(S, 5, 18, 32, "bill2"); S.box(42, 52, 14, 38, 0, .6, "c_white", vox=False, skip="b", t=1); S.pic(43, 51, 27, 35, .66, "misc4"); S.pic(43, 51, 17, 25, .66, "misc4"); S = Side(k, "f", 130, 196, 66, 110)
        for j in range(12): S.box(3 + j * 5.4, 3.9 + j * 5.4, 13, 36, 0, 1.6, ("c_orange", "c_silver", "c_silver", "c_yellow")[j % 4], vox=False, skip="b", t=1)
        bill(Side(k, "r", 130, 196, 66, 110), 8, 17, 26, "bill4"); bill(Side(k, "l", 4, 60, 60, 112), 10, 17, 30, "bill1"); k.mass += [(a0, 0, z1 + .35, a1, 44, 120)]
    else:  # стеклянный полукруг и каменный объём с пилоном
        c = (64, 90); drum(k, c, 32, 1, R, -60, 60, 16, gap=(8.5, 12)); drum(k, c, 32, R, 41, -90, 90, 22, dy=5); drum(k, c, 33, 41, 45, -90, 90, 22, "alw", None); vit(Side(k, "b", 32, 96, 90, 120), 0, 64, R, 45, 8, 5, "c_white")
        disc(k, c, 32, 1, "plaza", -60, 60, 16, None, 104); disc(k, c, 32.8, 43, "rofl", -90, 90, 22, "inw", 90); [pillar(k, x, z, 1, 42, 2, "c_white") for x, z in ((46, 100), (82, 100), (56, 114), (72, 114))]
        for x in (54, 74): k.box((x, 6.5, 120), (2, 13, 12), "alb", skip="d", t=1)
        k.box((64, 13.5, 120), (24, 3, 14), "alb", t=1); vit(Side(k, "f", 55, 73, 110, 124), 0, 18, 1, 12, 6, 11, "c_dark", [(1, 6), (6.5, 11.5), (12, 17)]); k.box((64, .5, 124.5), (30, 1, 7), "plaza", skip="d", t=1); P = Side(k, "f", 52, 76, 110, 127); S = Side(k, "f", 98, 196, 56, 112); vit(Side(k, "f", 98, 196, 56, 111), 60, 94, 1, 34, 6.8, 5.5, "c_dark")
        word(S, 30, 27.5, 6.6, "УНИВЕРМАГ", "c_navy", .3, 1); bill(S, 4, 13, 20, "bill3"); bill(S, 33, 13, 20, "bill1"); bill(Side(k, "r", 98, 196, 56, 112), 12, 18, 30, "bill2")
        for u in (0, 27, 57): S.box(u, u + 1.6, 1.5, 26 if u == 27 else 41, 0, .8, "lim", vox=False, skip="b", t=1)
        k.box((93, 27, 108), (9, 54, 10), "alb", skip="d", t=1); k.fill(np.array((93, 26, 108)), np.array((2.5, 26, 3)), np.eye(3), 0); T = Side(k, "f", 88.5, 97.5, 103, 113); k.box((93, 54.3, 108), (9.6, .6, 10.6), "c_white", vox=False); [T.pic(.8, 8.2, y, y + 7.4, .1, "misc4") for y in (20, 30, 40)]; k.mass += [(37, 0, z1 + .35, 87.6, 45, 119), (33, R + 2.35, 90, 87.6, 45, z1 + .35), (88, 0, 103, 97.7, 54, 113)]

# ---------- больница ----------
@model(170, 94, 70, 2)
def boln(k, i):
    neat(k); r = random.Random(3 + i); m, st = (("alw", "ste"), ("alw", "alb"))[i]; C = [[(6, 164, 12, 44, 7, 70)], [(6, 104, 8, 42, 7, 70), (106, 164, 12, 50, 4, 108)]][i]  # корпуса: x, z, этажи, лестница
    V = lambda j: r.choice(("w2b", "w2b", "w2c", "w3a", "wblind", "wblind", "w2lit" if j else "w2b"))
    for n, (x0, x1, z0, z1, N, sx) in enumerate(C):
        F = [1 + FH * j for j in range(N + 1)]; top = F[-1]; hole = well(sx, z0 + 2); za, zb = z0 + 17, z1 - 10; f, b, l, rt = (Side(k, s, x0, x1, z0, z1, oy=1) for s in "fblr"); W = x1 - x0
        for j, y in enumerate(F): deck(k, [(x0 + 2, x1 - 2, z0 + 2, z1 - 2)], y, "roof" if j == N else "slabs", [hole] if j else [], under="inw" if j else None)
        stair(k, sx, z0 + 2, F); booth(k, sx - 1, sx + 10, z0 + 1, z0 + 17, top, 9, "stg")
        for j, y in enumerate(F[:-1]):  # коридор, палаты
            D = [(x, x + 5, x - x0 != 96 if j > 1 else j == 0 or (x // 15 + j) % 3 > 0) for x in range(x0 + 6, x1 - 8, 15 if j < 2 else 30)]; pw(k, x0 + 2, x1 - 2, zb, y, y + 10, D, "inw", ("ing", "inb", "iny")[j % 3]); w = sx + 10
            if j < 3: pw(k, w, x1 - 2, za, y, y + 10, [(x, x + 5, x - w != 45) for x in range(w + 11, x1 - 8, 17)], ("ing", "inb", "iny")[j % 3], "inw")
            pw(k, z0 + 2, z0 + 16, sx, y, y + 10, [], "inw", ax="z"); pw(k, z0 + 2, z0 + 16, sx + 10, y, y + 10, [], "inw", ax="z")
            for x in range(x0 + 17, x1 - 8, 15 if j < 2 else 45): partition(k, (x, zb), (x, z1 - 2), y, y + 10, "inw", "inb")
            for x in range(sx + 27, x1 - 8, 34): partition(k, (x, z0 + 2), (x, za - 1), y, y + 10, "inw", "ing") if j < 3 else None
            if j == 1: [bed(k, x, z1 - 6, y) for x in range(x0 + 9, x1 - 6, 15)]
            if j == 0: [desk(k, x, z0 + 6, y, 6, 2.6) for x in range(sx + 16, x1 - 8, 17)]
            tubes(k, x0 + 4, x1 - 4, za + 1, zb - 1, y + 10, int(W // 30), 1) if j < 3 else None
        k.box((sx + 14, 5, za - 4), (6, 8, 6), "stg", skip="d", t=1); f_ = za - .95; k.pic("door3", [(sx + 11.5, 1, f_), (sx + 16.5, 1, f_), (sx + 16.5, 8.6, f_), (sx + 11.5, 8.6, f_)], (0, 0, 1))
        # крыша
        parapet(k, x0, x1, z0, z1, top, 2, m, "c_dark"); [ahu(k, x, z0 + 10, top, 12, 7, 5, 2) for x in ((22, 44) if n == 0 else ())]; n == 0 and duct(k, [(29, z0 + 10), (37, z0 + 10)], top); [k.log((x, top, z0 + 24), (x, top + 3.5, z0 + 24), .9, "als", n=8) for x in range(x0 + 14, sx, 14)]
        # задняя стена и торцы
        Q = [(u, u + 6) for u in np.arange(6, W - 8, 11.9 if n == 0 else 11)]; out = (x1 - sx + 4, x1 - sx + 10) if sx - 12 > x0 else (x1 - sx - 24, x1 - sx - 18); H = [(*q, y + 3, y + 9, V(j)) for q in Q for j, y in enumerate(F[:-1]) if not (j == 0 and q[0] < out[1] + 1 and q[1] > out[0] - 1)] + [(*out, 1, 9, None)]
        fas(b, 0, W, 0, top, m, H); leaf(b, out[0], 1, 5, 8, 0, False); b.box(out[0] - 2, out[1] + 2, 0, 1, 0, 5, "cnc", t=1); b.box(out[0] - 2, out[1] + 2, 9.8, 10.5, 0, 5, "c_dark", vox=False)
        for S in (l, rt):
            if (n, S.face) in ((0, "r"), (1, "l")) and i: S.wall(0, S.L, 0, top, m); continue
            c = S.L / 2; fas(S, 0, S.L, 0, top, m, [(c - 3, c + 3, y + 1, y + 9, "wstair") for y in F[1:-1]] + [(c - 2.5, c + 2.5, 1, 9, None)]); leaf(S, c - 2.5, 1, 5, 8, 0, False); S.box(c - 4, c + 4, 0, 1, 0, 4, "cnc", t=1); S.box(c - 4, c + 4, 10, 10.6, 0, 4, "c_dark", vox=False)
            [S.box(c + e - .5, c + e + .5, 12, top + 2.4, 0, .6, st, vox=False, skip="b", t=1) for e in (-4, 4)]
        for S in (b, l, rt): [S.box(-.2, S.L + .2, y - .5, y + .5, 0, .35, st if y in (F[1], F[-1]) else "c_silver", vox=False, skip="b", t=1) for y in F[1:]]; S.box(0, S.L, 0, 1, 0, .4, "grn", vox=False, skip="bd")
        [acu(b, u, y + 4) for u, y in ((13, 23), (37, 34), (13, 45), (49, 12)) if y < top - 9]; [pipe(b, u, 1, top) for u in (3, W - 3)]
        k.mass.append((x0, 0, z0, x1, top + 2, z1))
        if i == 0: H = [(a, a + 6, y, y + 8, None) if j == 2 and 100 < a < 105 else (a, a + 6, y + 3, y + 9, V(j)) for a in [q[0] for q in Q] for j, y in enumerate(F[:-1]) if j > 1 or a > 116 and j or a > 142 or a < 14]; H = [h for h in H if not (68 < h[1] and h[0] < 90)] + [(q, q + w, y, y + 9, None) for q, w, y in ((22, 6, 1), (56, 24, 1), (100, 6, 1), (30, 6, 12), (62, 8, 12), (100, 6, 12), (128, 12, 1))]; fas(f, 0, W, 0, top, m, H); [f.box(-.2, W + .2, y - .5, y + .5, 0, .35, st if y in (F[2], F[-1]) else "c_silver", vox=False, skip="b", t=1) for y in F[2:]]
    globals()["_boln%d" % i](k, C, m, st)

def _ambul(k, x0, x1, z0, z1, y=12.):
    """навес приёмного покоя на столбах и пологий въезд"""
    k.box(((x0 + x1) / 2, y + .75, (z0 + z1) / 2), (x1 - x0, 1.5, z1 - z0), "alw", t=1); S = Side(k, "f", x0, x1, z0, z1); S.box(0, S.L, y - .4, y + 1.9, 0, .4, "c_green", vox=False, t=1); word(S, S.L / 2 + 3, y - .05, 1.35, "ПРИЕМНЫЙ ПОКОЙ", "c_white", .4, .3, 1.1); cross(S, 3.4, y - 1.4, 4.4, .4)
    [pillar(k, x, z, 0, y, 2, "c_white") for x in (x0 + 2, x1 - 2) for z in (z1 - 2,)]; [k.box((x, y - .15, z), (3, .3, 3), "c_white", vox=False, t=1.2) for x in (x0 + 9, x1 - 9) for z in (z0 + 6, z1 - 7)]
    k.box(((x0 + x1) / 2, .5, z0 + 2.5), (x1 - x0, 1, 5), "slabs", skip="d", t=1); [post(k, x, z0 + 6, 3, "c_yellow") for x in (x0 + 5, x1 - 5)]

def _boln0(k, C, m, st):
    x0, x1, z0, z1 = 28, 120, 44, 58; f, l, r = (Side(k, s, x0, x1, z0, z1, oy=1) for s in "flr"); W = x1 - x0  # приёмный корпус в 2 этажа
    f.fill(0, W, 0, 1, -2, 0, 3); f.box(0, W, 0, 1, -1.5, .3, "grn", vox=False); vit(f, 0, W, 1, 11, 6, 5, "c_dark", [(37, 43), (43.6, 49.4), (50, 56)], back=True); fas(f, 0, W, 11, 25, m, [(a, a + 12, 14, 20, "w3b" if q % 2 else "w3a") for q, a in enumerate((3, 17, 63, 77))] + [(35, 41, 13, 21, "wtall"), (43, 49, 13, 21, "wtall"), (51, 57, 13, 21, "wtall")], sill="c_silver")
    for S in (l, r): fas(S, 0, 14, 0, 25, m, [(4, 10, 3, 9, "w2b"), (4, 10, 14, 20, "w2b")])
    deck(k, [(x0 + 2, x1 - 2, z0, z1 - 1)], 1, "plaza", under=None); deck(k, [(x0 + 2, x1 - 2, z0, z1 - 2)], 12, "slabs"); deck(k, [(x0 + 2, x1 - 2, z0, z1 - 2)], 23, "rofl"); [k.box(q, w, "c_dark", vox=False) for q, w in (((74, 25.2, 58), (92.6, .4, 2.4)), ((28.9, 25.2, 51), (2.4, .4, 14)), ((119.1, 25.2, 51), (2.4, .4, 14)))]; [pillar(k, x, 56, 1, 11, 2, "c_white") for x in (36, 49, 62, 87, 100, 113)]
    f.box(0, W, 11, 12.4, 0, .5, st, vox=False, skip="b", t=1); k.box((74, 12.6, 63), (32, 1.6, 10), "alw", t=1); [pillar(k, x, 66.5, 1, 12, 2, "c_white") for x in (61, 87)]; k.box((74, .5, 63.5), (36, 1, 11), "slabs", skip="d", t=1); [k.box((x, 11.7, 62), (3, .3, 3), "c_white", vox=False, t=1.2) for x in (66, 74, 82)]; S = Side(k, "f", 58, 90, 58, 68); word(S, 16, 13.8, 4.2, "БОЛЬНИЦА", "c_green", -1.2, .6)
    desk(k, 74, 46, 1, 16, 3, "c_wood"); [seat(k, x, 50, 1, 9, back=-1, m="c_blue") for x in (38, 50, 98, 110)]; [shelf(k, x, x + 8, 44.2, 46, 12, 7, wall="b") for x in (40, 108)]; k.box((62, 5, 45), (6, 6, .6), "c_white", vox=False); k.pic("misc3", [(59.4, 2.4, 45.4), (64.6, 2.4, 45.4), (64.6, 7.6, 45.4), (59.4, 7.6, 45.4)], (0, 0, 1))
    T = Side(k, "f", 74, 96, 38, 47, oy=1); fas(T, 0, 22, 25, 89, st, [(a, a + 6, y + 1.5, y + 9.5, "wstair") for a in (3.5, 12.5) for y in range(34, 78, 11)], inner=None); [Side(k, s, 74, 96, 44, 47, oy=1).wall(0, 3, 25, 89, st, inner=None) for s in "lr"]; [Side(k, s, 74, 96, 38, 47, oy=1).wall(*((0, 6) if s == "l" else (3, 9)), 79, 89, st) for s in "lr"]; Side(k, "b", 74, 96, 38, 47, oy=1).wall(0, 22, 79, 89, st); k.box((85, 89.3, 42.5), (22.8, .6, 9.8), "c_white", t=1); cross(T, 11, 78.2, 9.6); k.fill(np.array((85, 24, 46)), np.array((11, 1, 1)), np.eye(3), 3)
    _ambul(k, 124, 162, 44, 66); helipad(k, 136, 27, 18, 84, 78); k.box((117, 81, 27), (6, 1, 3), "c_steel", vox=False) if 0 else None
    k.mass += [(x0, 0, z0 + .35, x1, 25, z1), (74, 25, 44.35, 96, 89, 47), (124, 11, 44, 162, 14, 66), (119, 82, 10, 153, 84, 44)]

def _boln1(k, C, m, st):
    A, B = (Side(k, "f", *q[:4], oy=1) for q in C)
    for S, N, z in ((A, 7, 42), (B, 4, 50)):
        W = S.L; S.curtain(3, W - 3, 12, 1 + 11 * N, "glb", inner="inw"); S.fill(3, W - 3, 12, 1 + 11 * N, -1, 0, 7); [S.fill(3, W - 3, y, y + 3, -2, 0, 8) for y in range(12, 11 * N, 11)]; [S.wall(a, b, 0, 1 + 11 * N, m) for a, b in ((0, 3), (W - 3, W))]
        for y in range(12, 2 + 11 * N, 11): S.box(2.6, W - 2.6, y - .4, y + .2, 0, 1.1, "c_silver", vox=False, skip="b", t=1)
        for u in np.arange(14, W - 8, 11): S.box(u - .35, u + .35, 12, 1 + 11 * N, 0, .9, "c_white", vox=False, skip="bd", t=1)
    fas(A, 3, 95, 0, 12, "grn", [(5, 16, 2, 10, "glass"), (18, 29, 2, 10, "glass"), (48, 64, 1, 10, None), (83, 93, 2, 10, "glass")]); fas(B, 3, 55, 0, 12, "grn", [(3.5, 9.5, 3, 9, "w2b"), (18, 30, 1, 10, None), (48, 54, 3, 9, "w2b")])
    for u in (5, 8.7, 12.3, 16, 18, 21.7, 25.3, 29, 83, 86.3, 89.7, 93): A.box(u - .25, u + .25, 2, 10, -1.2, .1, "c_dark", vox=False, skip="ud")
    c = (62, 38); drum(k, c, 24, 1, 13, -80, 80, 20, dy=6, gap=(7, 10)); disc(k, c, 24, 1, "plaza", -80, 80, 20, None, 42); disc(k, c, 25.5, 14, "rofl", -80, 80, 20, "inw", 42); drum(k, c, 26, 12, 15, -80, 80, 20, st, None); [pillar(k, x, z, 1, 13, 2, "c_white") for x, z in ((46, 50), (77, 50))]  # стеклянный вестибюль
    S = Side(k, "f", 53, 71, 42, 62); [S.box(u, u + 1.4, 0, 10.6, -2.4, 3, "alw", t=1) for u in (.6, 16)]; S.box(.6, 17.4, 10, 11.6, -2.4, 4, "alw", t=1); [leaf(S, u, 1, 3, 9, .1) for u in (2.4, 8.7, 9.3, 15.6)]; S.box(8.9, 9.1, 1, 10, -.4, 0, "c_dark", vox=False); k.box((62, .5, 63), (26, 1, 7), "slabs", skip="d", t=1)
    desk(k, 62, 45, 1, 12, 3, "c_wood"); [seat(k, x, 46, 1, 8, "z", m="c_blue") for x in (48, 76)]
    word(Side(k, "f", 6, 104, 8, 42), 49, 80.6, 7, "БОЛЬНИЦА", "c_navy", -1.6, .8); [k.beam((x, 78, 37), (x, 87, 40), .4, .4, "c_steel", vox=False) for x in range(24, 92, 12)]; k.box((55, 83.4, 40), (66, .4, .4), "c_steel", vox=False)
    cross(Side(k, "r", 6, 104, 8, 42), 17, 60, 13); T = Side(k, "l", 6, 104, 8, 42); cross(T, 7, 62, 11)
    _ambul(k, 114, 156, 50, 67); helipad(k, 143, 31, 19, 51, 45); k.log((160, 45, 47), (160, 58, 47), .25, "c_steel", n=6, vox=False); k.log((160, 57, 47), (157, 56, 47), .9, "c_orange", n=8, r2=.5, vox=False, ends="c_orange")
    k.mass += [(38, 0, 42, 86, 15, 60), (114, 11, 50, 156, 14, 67), (125, 49, 13, 161, 51, 49)]

# ---------- музей ----------
def pilaster(S, u, y0, y1, w=3, d=.8, m="lim"):
    """плоская колонна на стене: база, ствол, капитель"""
    S.box(u - w / 2, u + w / 2, y0 + 1.4, y1 - 1.6, 0, d, m, vox=False, skip="bud", t=1); S.box(u - w / 2 - .4, u + w / 2 + .4, y0, y0 + 1.4, 0, d + .4, m, vox=False, skip="bd", t=1); S.box(u - w / 2 - .5, u + w / 2 + .5, y1 - 1.6, y1, 0, d + .5, m, vox=False, skip="b", t=1)

def column(k, x, z, y0, y1, r=2.2, m="lim", n=12):
    """круглая колонна с утонением, базой и капителью"""
    k.log((x, y0 + 1.8, z), (x, y1 - 2.2, z), r, m, n=n, r2=r * .84, wob=0, ends=None, t=1); k.fill(np.array((x, (y0 + y1) / 2, z)), np.array(((y1 - y0) / 2, r, r)), rot(rz=90), MAT[m][2], r); k.box((x, y0 + .5, z), (r * 2.7, 1, r * 2.7), m, skip="d", t=1, vox=False); k.log((x, y0 + 1, z), (x, y0 + 1.8, z), r * 1.24, m, n=n, r2=r * 1.05, wob=0, ends=None, t=1, vox=False)
    k.log((x, y1 - 2.2, z), (x, y1 - 1.1, z), r * .9, m, n=n, r2=r * 1.3, wob=0, ends=None, t=1, vox=False); k.box((x, y1 - .55, z), (r * 2.8, 1.1, r * 2.8), m, skip="u", t=1, vox=False)

def cornice(k, x0, x1, z0, z1, y, h=2.4, d=1.6, m="lim", sides="fblr", teeth=0):
    """карниз в две ступени вокруг коробки; teeth: шаг зубчиков"""
    for s in sides:
        S = Side(k, s, x0, x1, z0, z1); S.box(-d * .5, S.L + d * .5, y, y + h * .45, 0, d * .5, m, vox=False, skip="b", t=1); S.box(-d, S.L + d, y + h * .45, y + h, -.6, d, m, vox=False, skip="", t=1)
        if teeth: n = int(S.L // teeth); [S.box(u - .5, u + .5, y - .9, y, 0, d * .45, m, vox=False, skip="bu", t=1) for u in ((q + .5) * S.L / n for q in range(n))]

@model(150, 66, 90, 1)
def muzei(k, i):
    neat(k); x0, x1, z0, z1, B, T = 6, 144, 6, 60, 7, 39; m = "trv"; f, b, l, rt = (Side(k, s, x0, x1, z0, z1, oy=B) for s in "fblr"); px0, px1, pz = 37, 113, 72  # портик
    fl = B + 16  # второй ярус в крыльях
    # цоколь и стены
    for S, D in ((f, [(62, 76)]), (b, [(110, 115), (30, 35)]), (l, []), (rt, [(20, 25)])):
        fas(S, 0, S.L, 0, B, "grn", [(u, u + 5, 2, 5, "wdark") for u in np.arange(9, S.L - 9, 14.6) if S is not f or not 28 < u < 108], th=2)
        big = [(u, u + 6, y, y + h, p) for u in ((5, 14, 23, 109, 118, 127) if S is f else np.arange(8, S.L - 10, 14.5 if S is b else 12.6)) for y, h, p in ((B + 3, 9, "wtall"), (fl + 3, 8, "wtall")) if not any(a - 6 < u < c + 1 for a, c in D)] if S is not f else [(u, u + 6, y, y + h, "wtall") for u in (5, 14, 23, 109, 118, 127) for y, h in ((B + 3, 9), (fl + 3, 8))] + [(u, u + 6, B + 6, B + 22, "wtallb") for u in (38, 50, 82, 94)]
        fas(S, 0, S.L, B, T, m, big + [(a, c, B, B + (12 if S is f else 8), None) for a, c in D], rev="lim", sill="lim", deep=1, ins=True); S.box(0, S.L, B - .9, B + .5, 0, .7, "lim", vox=False, skip="b", t=1)
    for S, w in ((b, 14.5), (l, 12.6), (rt, 12.6)): [pilaster(S, u, B + .5, T - 4) for u in [2.2, S.L - 2.2] + [u for u in np.arange(8 - (w - 6) / 2 + 2 * w * (S is b), S.L - 12, 2 * w if S is b else w) if u > 5]]
    [pilaster(f, u, B + .5, T - 4) for u in (2, 29, 34, 47, 60, 78, 91, 104, 109 - 1.6, 136)]
    for S in (f, b, l, rt): S.box(0, S.L, T - 4, T - 2.4, 0, 1, "lim", vox=False, skip="b", t=1)
    cornice(k, x0, x1, z0, z1, T, 2.6, 1.8, teeth=4.6); parapet(k, x0, x1, z0, z1, T, 5, m, "lim")
    # задние и боковой входы с лесенками
    for S, u in ((b, 110), (b, 30), (rt, 20)):
        leaf(S, u, B, 5, 8, 0, False); S.box(u - 1.5, u + 6.5, B - 1, B, 0, 4, "cnd", t=1); S.fill(u - 1, u + 6, 0, B, 0, 1, 3); [S.box(u - 1.5, u + 6.5, 0, B - 1 - q, 4 + q * 0, 4, "cnd") for q in ()]
    # портик: ступени, колонны, фронтон
    flight(k, px0 - 4, px1 + 4, pz + 3, 0, B, 1.7, "lim"); k.box(((px0 + px1) / 2, B / 2, (z1 + pz + 3) / 2), (px1 - px0 + 8, B, pz + 3 - z1), "lim", skip="db", t=1); k.fill(np.array((75, B / 2 - .5, (z1 + pz + 3) / 2)), np.array(((px1 - px0 + 8) / 2 - 2, B / 2 - .5, (pz + 3 - z1) / 2 - 2)), np.eye(3), 0); k.face("plaza", [(px0 - 4, B + .04, pz + 3), (px1 + 4, B + .04, pz + 3), (px1 + 4, B + .04, z1), (px0 - 4, B + .04, z1)], np.array((0, 1., 0)), 1)
    for x in (px0 + 8, px1 - 8): k.box((x, B + 19, 68), (6, 18, .4), "c_red", vox=False, t=1); k.pic("misc4", [(x - 2.7, B + 20, 68.26), (x + 2.7, B + 20, 68.26), (x + 2.7, B + 25.4, 68.26), (x - 2.7, B + 25.4, 68.26)], (0, 0, 1)); k.beam((x - 3.4, B + 28.2, 68), (x + 3.4, B + 28.2, 68), .5, .5, "c_dark", vox=False)
    for x in (px0 - 7, px1 + 7): k.box((x, 4.5, 79), (6, 9, 14), "grn", skip="d", t=1); k.box((x, 9.3, 79), (6.8, .7, 14.8), "lim", vox=False, t=1); k.log((x, 9.6, 82), (x, 11, 82), 1.5, "lim", n=10, wob=0, vox=False); k.log((x, 11, 82), (x, 15, 82), .35, "c_dark", n=6, vox=False); k.blob((x, 16.2, 82), (2.6, 2.6, 2.6), "lampY", rough=0, sub=2, vox=False)
    for j in range(8): column(k, px0 + 3 + j * 10, pz, B, T - 4)
    k.box((75, T - 1.5, 65.5), (px1 - px0 + 2, 5, 15), "lim", t=1, skip="b"); S = Side(k, "f", px0 - 1, px1 + 1, z1, 73); word(S, 39, T - 3.55, 2.7, "МУЗЕЙ", "c_dark", 0, .4)
    cornice(k, px0 - 1, px1 + 1, z1, 73, T + 1, 2, 1.6, sides="flr", teeth=3.2); zprism(k, [(px0 - 1, T + 3), (px1 + 1, T + 3), (75, T + 16)], 58, 71.8, "trv")
    for sg in (1, -1): k.beam((75, T + 17, 66), (75 + sg * 41, T + 3.6, 66), 16.4, 1.3, "lim", vox=False, t=1); k.beam((75, T + 15.2, 72.2), (75 + sg * 36, T + 3.6, 72.2), .8, .8, "lim", vox=False, t=1)
    S.k.log((75, T + 7.4, 71.6), (75, T + 7.4, 72.4), 3.6, "lim", n=16, vox=False, wob=0); S.k.log((75, T + 7.4, 72.2), (75, T + 7.4, 72.7), 2.7, "grn", n=16, vox=False, wob=0, ends="c_dark")
    # внутри: зал в два света, крылья в два яруса
    hx0, hx1 = 40, 110; sth = (125, 134, 8, 24); sth_ = well(125, 8, 9, 16); deck(k, [(x0 + 2, x1 - 2, z0 + 2, z1 - 2)], B, "plaza", under=None); deck(k, [(x0 + 2, hx0, z0 + 2, z1 - 2), (hx1, x1 - 2, z0 + 2, z1 - 2), (hx0, hx1, z0 + 2, 14)], fl, "floor", [sth_]); lan = (54, 96, 20, 40); deck(k, [(x0 + 2, x1 - 2, z0 + 2, z1 - 2)], T, "roof", [lan, sth_]); skylight(k, *lan, T, 5, 7)
    stair(k, sth[0], sth[2], [B, fl, T], 9, 16, "lim"); booth(k, 124, 135, 7, 25, T, 9, "trv", cap="rofl"); rail(k, (hx0 + 1, 13.5), (hx1 - 1, 13.5), fl); k.fill(np.array((75, T + 2, 65)), np.array((38, 1, 8)), np.eye(3), 3)
    for x, dd in ((hx0, [(24, 32, 1), (42, 46, 1)]), (hx1 + 1, [(24, 32, 1), (42, 46, 1)])): pw(k, z0 + 2, z1 - 2, x, B, fl - 1, dd, "inp", "ing", "z"); pw(k, z0 + 2, z1 - 2, x, fl, T - 1, [(8.6, 13.4, 1), (24, 32, 1)], "inp", "iny", "z"); rail(k, (x - .5, 24), (x - .5, 32), fl)
    pw(k, x0 + 2, hx0 - 1, 32, B, fl - 1, [(16, 22, 1)], "ing", "inb"); pw(k, hx1 + 1, x1 - 2, 32, B, fl - 1, [(120, 126, 1)], "iny", "ing"); pw(k, x0 + 2, hx0 - 1, 32, fl, T - 1, [(24, 30, 1)], "iny", "inb")
    for x in (46, 102): [column(k, x, z, B, T - 1, 1.6, "lim", 9) for z in (18, 30, 42)]
    [pillar(k, x, 14, B, fl - 1, 2, "lim") for x in (58, 75, 92)]
    def stand(x, z, y, w, h, q):
        k.box((x, y + h / 2, z), (w, h, w), "lim", skip="d", t=1); y += h
        if q == 0: k.log((x, y, z), (x, y + 2, z), .6, "c_brown", n=9, r2=1.5, vox=False, wob=0); k.log((x, y + 2, z), (x, y + 4, z), 1.5, "c_brown", n=9, r2=.6, vox=False, wob=0, ends="c_dark")
        elif q == 1: k.box((x, y + 1.7, z), (w - .4, 3.4, w - .4), "glass", vox=False, t=1); k.blob((x, y + 1, z), (1.6, 1.6, 1.6), "c_yellow", sub=1, vox=False)
        elif q == 2: k.log((x, y, z), (x, y + 3, z), .9, "c_steel", n=8, r2=.7, vox=False); k.blob((x, y + 3.9, z), (1.9, 2.3, 1.9), "c_steel", sub=2, rough=.08, flat=False, vox=False)
        else: k.box((x, y + 2.4, z), (1.6, 4.8, 1.6), "c_chrome", rot(ry=30, rz=12), vox=False)
    for j, (x, z) in enumerate(((58, 22), (75, 20), (92, 22), (58, 40), (92, 40), (20, 20), (30, 44), (18, 44), (118, 44), (130, 42))): stand(x, z, B, 4 if j < 5 else 3, 3, j % 4)
    k.box((75, B + 1, 34), (14, 2, 10), "grn", skip="d", t=1)  # большой экспонат: пушка на постаменте
    k.log((72, B + 4.2, 34), (84, B + 6, 34), .7, "c_green", n=10, r2=.5, vox=False, wob=0); k.box((71.5, B + 4, 34), (4, 1.8, 2), "c_green", rot(rz=8), vox=False); [k.log((73, B + 3.8, 34 + e * 1.9), (73, B + 3.8, 34 + e * 2.5), 1.9, "c_dark", n=12, vox=False, wob=0, ends="c_steel") for e in (-1, 1)]; k.beam((70, B + 3.4, 34), (66, B + 2.2, 34), .8, .6, "c_green", vox=False)
    for x in (12, 28): [k.pic("bill%d" % q, [(x - 4, y, 32.06), (x + 4, y, 32.06), (x + 4, y + 4, 32.06), (x - 4, y + 4, 32.06)], (0, 0, 1)) for q, y in ((1, B + 4), (4, fl + 4))]
    [ahu(k, x, 14, T, 10, 6, 4, 2) for x in (30, 60)]; k.mass = [(x0, 0, z0, x1, T + 5, z1), (px0 - 4, 0, z1 + .35, px1 + 4, B, pz + 8), (px0 - 1, B, z1 + .35, px1 + 1, T + 7, 66.5), (px0 + 14, T + 7.35, 58, px1 - 14, T + 13, 66.5)]

# ---------- вокзал ----------
def arcvox(k, cx, cy, r0, r1, z0, z1, val, y0=None):
    """кубики полукольца в плоскости (x, y): радиусы r0..r1, от z0 до z1"""
    w = k._win((cx - r1, cy if y0 is None else y0, z0), (cx + r1, cy + r1, z1)); q = k.c[w]; d = np.hypot(q[..., 0] - cx, np.maximum(0, q[..., 1] - cy)); k.v[w][(d >= r0) & (d < r1)] = val

def archband(k, cx, cy, r0, r1, z0, z1, m, n=18):
    """каменная арка: полукольцо r0..r1 толщиной z0..z1"""
    arcvox(k, cx, cy, r0, r1, z0, z1, MAT[m][2]); g = lambda a, r, z: np.array((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for j in range(n):
        a, b = math.pi * j / n, math.pi * (j + 1) / n; c = np.array((math.cos((a + b) / 2), math.sin((a + b) / 2), 0)); L = r1 * (b - a)
        for sg, z in ((1, z1), (-1, z0)): k.face(m, [g(a, r0, z), g(a, r1, z), g(b, r1, z), g(b, r0, z)], np.array((0, 0, float(sg))), 1, st=[(j * L, 0), (j * L, r1 - r0), (j * L + L, r1 - r0), (j * L + L, 0)])
        for sg, r in ((1, r1), (-1, r0)): k.face(m, [g(a, r, z0), g(a, r, z1), g(b, r, z1), g(b, r, z0)], c * sg, 1, st=[(j * L, 0), (j * L, z1 - z0), (j * L + L, z1 - z0), (j * L + L, 0)])

def clock(k, x, y, z, r):
    """часы на фасаде: циферблат, ободок, деления и стрелки"""
    k.log((x, y, z - .6), (x, y, z + .5), r, "c_dark", n=20, vox=False, wob=0, ends=None, t=1); g = lambda q, R, d: (x + R * math.sin(q), y + R * math.cos(q), z + d); F = np.array((0, 0, 1.)); A = [6.2832 * j / 20 for j in range(20)]
    k.face("c_white", [g(q, r * .9, .3) for q in A], F, 1.15); k.face("c_white", [g(q, r * .9, -.55) for q in A[::-1]], -F, 1)
    for a, b in zip(A, A[1:] + A[:1]): k.face("c_yellow", [g(a, r * .88, .5), g(b, r * .88, .5), g(b, r, .5), g(a, r, .5)], F, .8)
    for j in range(12): q = 6.2832 * j / 12; k.beam(g(q, r * .68, .4), g(q, r * .83, .4), .12, r * (.09 if j % 3 else .15), "c_black", vox=False, skip="lr") if 0 else k.box(g(q, r * .75, .38), (r * (.05 if j % 3 else .1), r * .17, .16), "c_black", rot(rz=-math.degrees(q)), vox=False, skip="b")
    for q, L, w in ((math.radians(305), .5, .11), (math.radians(48), .74, .07)): k.box(g(q, r * L * .42, .55), (r * w, r * L, .16), "c_black", rot(rz=-math.degrees(q)), vox=False, skip="b", t=1)
    k.log((x, y, z + .3), (x, y, z + .8), r * .08, "c_black", n=8, vox=False, wob=0, ends="c_black")

@model(200, 76, 80, 1)
def vokzal(k, i):
    neat(k); cx, R, sp, zb, zf = 100, 36, 29, 16, 60; hx0, hx1 = cx - R - 2, cx + R + 2; m = "fbr"; tr = "lim"; F = [1, 12, 23]; Y = np.array((0, 1., 0))
    P = lambda a, r=R: np.array((cx + r * math.cos(a), sp + r * math.sin(a), 0.)); n = 18; A = [math.pi * j / n for j in range(n + 1)]
    # свод: снизу металл, выше стекло между стальными рёбрами
    arcvox(k, cx, sp, R - .8, R + .9, zb, zf, 7); arcvox(k, cx, sp, R - .8, R + .9, zb, zf, 8, None) if 0 else None
    for z in range(zb, zf + 1, 11): arcvox(k, cx, sp, R - .8, R + .9, z, z + 1, 8)
    for j in range(n):
        a, b = P(A[j]), P(A[j + 1]); e = P((A[j] + A[j + 1]) / 2, 1) - (cx, sp, 0); f = [a + (0, 0, zf), a + (0, 0, zb), b + (0, 0, zb), b + (0, 0, zf)]; g = "als" if j < 3 or j >= n - 3 else "glass"; st = [(q[2], A[j if w in (0, 1) else j + 1] * R * (1 if j < n / 2 else -1)) for w, q in enumerate(f)] if g == "als" else None
        k.face(g, f, e, 1, st=st); k.face(g if g == "glass" else "c_grey", [v - e * .15 for v in f[::-1]], -e, .9)
        for z in range(zb, zf + 1, 11): k.beam(a + (0, 0, min(max(z, zb + .6), zf - .6)), b + (0, 0, min(max(z, zb + .6), zf - .6)), .9, 1.5, "c_steel", vox=False, skip="lr", t=1)
        if 2 < j < n - 2: k.beam(a + (0, 0, zb), a + (0, 0, zf), .4, .5, "c_steel", vox=False, skip="lr", t=1)
    k.box((cx, sp + R + 1.4, (zb + zf) / 2), (9, 2.6, zf - zb - 8), "als", t=1); k.fill(np.array((cx, sp + R, (zb + zf) / 2)), np.array((4, 1.5, (zf - zb) / 2 - 4)), np.eye(3), 8); k.box((cx, sp + R + 3, (zb + zf) / 2), (11, .5, zf - zb - 6), "c_dark", vox=False)
    for s, z in (("f", zf), ("b", zb)):  # торцы: стеклянная арка в каменном обрамлении
        S = Side(k, s, hx0, hx1, zb, zf, oy=1); sg = 1 if s == "f" else -1; W = S.L; D = [(W / 2 + q - 3.5, W / 2 + q + 3.5, 1, 11, None) for q in ((-24, -12, 0, 12, 24) if s == "f" else (-18, 0, 18))]; fas(S, 0, W, 0, 13, tr, D, deep=1)
        [leaf(S, u, 1, 3.2, 9, -.4) for d in D for u in (d[0] + .2, d[1] - .2)]; arcvox(k, cx, sp, -1, R, z - 1 if sg > 0 else z, z if sg > 0 else z + 1, 7, 13); S.fill(0, 2, 13, sp, -2, 0, 3); S.fill(W - 2, W, 13, sp, -2, 0, 3); G = [P(a) + (0, 0, z - sg * .5) for a in A] + [np.array((cx - R, 13, z - sg * .5)), np.array((cx + R, 13, z - sg * .5))]; k.face("glass", G, S.n, 1); k.face("glass", [q - S.n * .1 for q in G[::-1]], -S.n, 1); [S.quad(a, b, 13, sp, 0, tr) for a, b in ((0, 2), (W - 2, W))]
        for x in np.arange(-R + 7.2, R - 1, 7.2): t = sp + math.sqrt(R * R - x * x); k.box((cx + x, (13 + t) / 2, z - sg * .5), (.6, t - 13, 1.2), "c_steel", vox=False, skip="ud", t=1)
        for y in (20, 28, 36, 44, 52): h = math.sqrt(R * R - max(0, y - sp) ** 2); k.box((cx, y, z - sg * .5), (2 * h, .6, 1), "c_steel", vox=False, skip="lr", t=1)
        archband(k, cx, sp, R, R + 3.6, z - 3, z + 3, tr); archband(k, cx, sp, R + 2.4, R + 4.4, z - 1 + sg * 2, z + 1 + sg * 2.4, tr) if sg > 0 else None
        for e in (1, -1): k.box((cx + e * (R + 1.8), (sp) / 2, z), (3.7, sp, 6), tr, skip="d", t=1); k.box((cx + e * (R + 1.8), sp - .4, z), (4.8, 1.4, 7), tr, vox=False, t=1)
        k.box((cx, sp + R + 2.6, z), (6, 7, 7.4), tr, vox=False, t=1)
        S.box(8, W - 8, 12, 13.6, 0, 9 if s == "f" else 1, "als" if s == "f" else tr, t=1, vox=s == "f")
    S = Side(k, "f", hx0, hx1, zb, zf + 9); word(S, 38, 14, 6.6, "ВОКЗАЛ", "c_white", -1.4, .9, 1.1); S.box(8, 68, 11.6, 12, -8.6, -.2, "c_white", vox=False, skip="u", t=1); [pillar(k, x, zf + 7, 1, 12, 2, "c_steel") for x in (74, 91, 109, 126)]; clock(k, cx, 46, zf + .8, 7.6); [k.box((x, 11.4, zf + 4), (3, .3, 3), "lampY", vox=False, skip="u") for x in (82, 100, 118)]
    flight(k, 60, 140, zf + 14, 0, 1, 2, "slabs"); k.box((cx, .5, zf + 7), (84, 1, 14), "slabs", skip="d", t=1)
    # боковые стены зала и пол
    for s in "lr": S = Side(k, s, hx0, hx1, zb, zf, oy=1); fas(S, 0, S.L, 0, sp + 1, m, [(a, a + 8, 1, 11, None) for a in (10, 26)], rev=tr); S.box(0, S.L, sp - .6, sp + 1, 0, 1, tr, vox=False, skip="b", t=1)
    deck(k, [(hx0 + 2, hx1 - 2, zb + 2, zf - 2)], 1, "plaza", under=None)
    # крылья с башенками на концах
    r = random.Random(5)
    for sg in (-1, 1):
        a, b = (24, hx0) if sg < 0 else (hx1, 176); c, d = 20, 54; e0, e1 = (6, 26) if sg < 0 else (174, 194); hole = well(hx0 - 12 if sg < 0 else hx1 + 3, c + 2)
        for s in "fb":
            S = Side(k, s, a, b, c, d, oy=1); q = 7.4; N = int((S.L - 4) // q); g = (S.L - N * q) / 2; H = [(g + j * q + 1.2, g + j * q + 6.2, y, y + h, p) for j in range(N) for y, h, p in ((3, 8, "wtall"), (14.6, 7, "wold" if j % 3 else "woldb"))]
            if s == "b": H = [h for h in H if abs((h[0] + h[1]) / 2 - S.L / 2) > 5 or h[2] > 10] + [(S.L / 2 - 2.5, S.L / 2 + 2.5, 1, 9, None)]; leaf(S, S.L / 2 - 2.5, 1, 5, 8, 0, False)
            fas(S, 0, S.L, 0, 26, m, H, rev=tr, sill=tr, deep=1, ins=True); S.box(0, S.L, 0, 2.4, 0, .6, "grn", vox=False, skip="bd", t=1) if s == "f" else None; S.box(0, S.L, 12, 13.2, 0, .6, tr, vox=False, skip="b", t=1); cornice(k, a, b, c, d, 23.4, 2.2, 1.4, tr, s, teeth=0)
            [S.box(h[0] - .5, h[1] + .5, h[3], h[3] + 1.1, 0, .5, tr, vox=False, skip="b", t=1) for h in H]
            [S.box(g + j * q - .7, g + j * q + .7, 2.4, 23.4, 0, .7, m if j % 2 else tr, vox=False, skip="bud", t=1) for j in range(0, N + 1)]
        [Side(k, s, a, b, c, d).box(0, b - a, 26, 26.5, -2.3, .4, tr, vox=False, t=1) for s in "fb"]
        for y in F: deck(k, [(min(a, e0) + 2 if y > 1 and 0 else a + (2 if sg < 0 else 0), b - (0 if sg < 0 else 2), c + 2, d - 2)], y, "roof" if y == 23 else "slabs" if y == 1 else "floor", [hole] if y > 1 else [], under=None if y == 1 else "inw")
        stair(k, hole[0], hole[2], F); booth(k, hole[0] - 1, hole[1] + 1, c + 1, c + 17, 23, 9, m, cap="roof")
        k.fill(np.array(((a + b) / 2, .5, (c + d) / 2)), np.array(((b - a) / 2, .5, (d - c) / 2)), np.eye(3), 3)
        # башенка
        for s in "fblr":
            S = Side(k, s, e0, e1, 16, 58, oy=1); L = S.L; out = s == ("l" if sg < 0 else "r"); inn = s == ("r" if sg < 0 else "l"); U = [(L / 2 - 2.5, L / 2 + 2.5)] if L < 25 else [(6, 11), (L - 11, L - 6)] + ([(L / 2 - 2.5, L / 2 + 2.5)])
            H = [(u, v, y, y + h, p) for u, v in U for y, h, p in ((3, 8, "wtall"), (14.6, 7, "wold"), (25, 6, "wold"))] if not inn else [(L / 2 - 4, L / 2 + 4, 1, 10, None), (L / 2 - 3, L / 2 + 3, 12, 20, None), (L / 2 - 3, L / 2 + 3, 23, 31, None)]
            if out: H = [h for h in H if not (h[0] == L / 2 - 2.5 and h[2] == 3)] + [(L / 2 - 2.5, L / 2 + 2.5, 1, 9, None)]; leaf(S, L / 2 - 2.5, 1, 5, 8, 0, False); S.box(L / 2 - 4, L / 2 + 4, 0, 1, 0, 3, "slabs"); S.box(L / 2 - 4, L / 2 + 4, 10, 10.6, 0, 3, "c_dark", vox=False)
            fas(S, 0, L, 0, 34, m, H, rev=tr, sill=tr, deep=1, ins=True); [S.box(u - .1, u + 2, 0, 33, 0, .7, tr, vox=False, skip="bd", t=1) for u in (-.6, L - 1.3)]; S.box(0, L, 12, 13.2, 0, .6, tr, vox=False, skip="b", t=1); S.box(0, L, 23, 24, 0, .6, tr, vox=False, skip="b", t=1)
            if not inn: [S.box(h[0] - .5, h[1] + .5, h[3], h[3] + 1.1, 0, .5, tr, vox=False, skip="b", t=1) for h in H]
        cornice(k, e0, e1, 16, 58, 32.4, 2.4, 1.8, tr); [deck(k, [(e0 + 2, e1 - 2, 18, 56)], y, "slabs" if y == 1 else "floor" if y < 30 else "roof", under=None if y == 1 else "inw") for y in (1, 12, 23, 34)]
        xc = (e0 + e1) / 2; H = 41  # шатёр
        for q in range(2): S = Side(k, "fb"[q], e0 + 1, e1 - 1, 22, 52); pz = 52 if q == 0 else 22; k.face("tile", [(e0, 34.8, pz + 4 - 8 * q), (e1, 34.8, pz + 4 - 8 * q), (xc, H + 3, pz - 9 + 18 * q)], np.array((0, .75, .6 - 1.2 * q)), 1)
        for q in (1, -1): k.face("tile", [(xc + q * 10, 34.8, 18), (xc + q * 10, 34.8, 56), (xc, H + 3, 43), (xc, H + 3, 31)], np.array((q * .7, .7, 0)), 1)
        for j in range(9): t = j / 9; k.box((xc, 34.5 + j, 37), (0, 0, 0), "tile", vox=False) if 0 else k.fill(np.array((xc, 34.5 + j, 37)), np.array((10 * (1 - t), .5, 19 - 13 * t)), np.eye(3), 6); k.fill(np.array((xc, 33.5 + j, 37)), np.array((max(0.6, 10 * (1 - t) - 2), .5, 19 - 13 * t - 2)), np.eye(3), 0) if 0 < j < 7 else None
        k.log((xc, H + 2, 37), (xc, H + 10, 37), .3, "c_steel", n=6, vox=False)
        # внутри крыла
        x_ = [hx0 - 26, hx0 - 13] if sg < 0 else [hx1 + 26, hx1 + 13]; pw(k, a + (2 if sg < 0 else 0), b - (0 if sg < 0 else 2), 40, 12, 22, [(x, x + 4, x % 2) for x in range(int(a) + 5, int(b) - 6, 10)], "inp", "ing"); [partition(k, (x, 41), (x, d - 2), 12, 22, "inw", "iny") for x in x_]
        [desk(k, x_[0], z, 12, 5, 2.4) for z in (46,)]; [seat(k, x_[0] - 4 + 8 * j, 50, 1, 7, back=1) for j in range(2)]
        if sg > 0: pw(k, c + 2, d - 2, b - 22, 1, 11, [(26, 31, 1)], "iny", "inw", "z"); [desk(k, b - 24, z, 1, 2.4, 6, "c_wood") for z in (34, 46)]
        [ahu(k, (a + b) / 2 - sg * 8, 46, 23, 10, 6, 4, 2)]
    # зал: табло, лавки, киоски, кассы
    k.box((cx, 19, zb + 2.4), (44, 10, .8), "c_black", vox=False, t=1); [k.pic("misc2", [(x, 14.8, zb + 2.9), (x + 9, 14.8, zb + 2.9), (x + 9, 23.2, zb + 2.9), (x, 23.2, zb + 2.9)], (0, 0, 1)) for x in (79.5, 90, 101, 111.5)]
    for x in (82, 100, 118):
        for z in (32, 44): seat(k, x, z, 1, 11, back=0)
    for x in (71, 129): k.box((x, 5, 53), (9, 8, 6), "alb", skip="d", t=1); [k.pic("shop4", P_, (0, 0, g)) for g, P_ in ((1, [(x - 4.2, 2.6, 56.06), (x + 4.2, 2.6, 56.06), (x + 4.2, 7.4, 56.06), (x - 4.2, 7.4, 56.06)]), (-1, [(x + 4.2, 2.6, 49.94), (x - 4.2, 2.6, 49.94), (x - 4.2, 7.4, 49.94), (x + 4.2, 7.4, 49.94)]))]; k.box((x, 9.3, 53), (10, .6, 7), "c_dark", vox=False)
    # перрон сзади: навес на столбах
    k.box((100, .5, 9), (180, 1, 14), "slabs", skip="d", t=1); k.box((100, .75, 2.4), (180, .6, .8), "c_yellow", vox=False); k.box((100, 14.5, 10), (148, 1, 12), "rbd", t=1)
    for x in range(30, 172, 14): pillar(k, x, 7, 1, 14, 2, "c_steel"); [k.beam((x, 10.5, 7), (x, 13.8, 7 + e), .5, .5, "c_steel", vox=False, skip="lr") for e in (-3.4, 5)]
    k.box((100, 13.6, 4.2), (148, 1, .4), "c_white", vox=False); [seat(k, x, 11, 1, 9) for x in (37, 65, 135, 163)]
    k.mass = [(hx0, 0, zb, hx1, 47, zf + 3), (75, 47.35, zb, 125, 67, zf + 3), (26, 0, 20, hx0 - .4, 26, 54), (hx1 + .4, 0, 20, 174, 26, 54), (6, 0, 16, 26, 38, 58), (174, 0, 16, 194, 38, 58)]

# ---------- кинотеатр ----------
@model(130, 64, 90, 1)
def kino(k, i):
    neat(k); hx0, hx1, hz0, hz1, HT = 8, 122, 8, 50, 46; x0, x1, z0, z1, T = 4, 126, 50, 70, 29; y2 = 15; cx = 65; mh, mf = "fbd", "sty"
    # зрительный зал: глухие кирпичные стены с лопатками
    for s in "fblr":
        S = Side(k, s, hx0, hx1, hz0, hz1, oy=0); L = S.L
        if s == "f": S.fill(0, L, 0, HT, -2, 0, 1); fas(S, 0, L, 0, T, "inp", [(u, u + 6, 1, 10, None) for u in (4, L - 10)] + [(u, u + 6, y2, y2 + 9, None) for u in (30, L - 36)], inner="inp"); S.wall(0, L, T, HT, mh, inner="inp"); continue
        D = [(8, 14, 1, 10, None), (L - 14, L - 8, 1, 10, None)] if s == "b" else []; fas(S, 0, L, 0, HT, mh, D, inner="inp"); n = 8 if s == "b" else 3
        for j in range(n + 1): u = 1.2 + (L - 2.4) * j / n; S.box(u - 1.2, u + 1.2, 2.4, HT - 3, 0, 1, "fbr", vox=False, skip="bud", t=1)
        S.box(0, L, 0, 2.4, 0, 1.2, "cnd", vox=False, skip="bd", t=1) if s != "b" else [S.box(a, b, 0, 2.4, 0, 1.2, "cnd", vox=False, skip="bd", t=1) for a, b in ((0, 7.5), (14.5, L - 14.5), (L - 7.5, L))]; S.box(0, L, HT - 3, HT - 1, 0, 1.2, "stw", vox=False, skip="b", t=1)
        for d in D: leaf(S, d[0], 1, 6, 9, 0, False); S.box(d[0] - 2, d[1] + 2, 0, 1, 0, 5, "cnc", t=1); S.box(d[0] - 2, d[1] + 2, 10.8, 11.4, 0, 5, "c_dark", vox=False); spot(S, d[0] + 3, 12.4)
        if s == "b": pipe(S, 22, 1, HT); pipe(S, L - 22, 1, HT); S.box(38, 76, 30, 34, 0, 2.6, "als", vox=False, skip="b"); [S.pic(u, u + 6, 20, 26, .06, "vent") for u in (34, 74)]; S.pic(30, 38, 3, 7, .1, "tag2")
    bill(Side(k, "r", hx0, hx1, hz0, hz1), 9, 18, 24, "bill3", 1); bill(Side(k, "l", hx0, hx1, hz0, hz1), 9, 18, 24, "bill1", 1)
    lad = (30, 39, 9, 9); deck(k, [(hx0 + 2, hx1 - 2, hz0 + 2, hz1 - 2)], HT, "roof"); parapet(k, hx0, hx1, hz0, hz1, HT, 1.6, "stw", "c_dark"); [ahu(k, x, 20, HT, 14, 8, 5, 2) for x in (28, 50)]; duct(k, [(39, 32), (90, 32), (90, 20)], HT, 2.4); [k.log((x, HT, 40), (x, HT + 4, 40), 1.1, "als", n=8) for x in (24, 100)]; k.box((104, HT + 2, 18), (10, 4, 8), "stg", skip="d", t=1)
    # фойе в два яруса
    f, l, r = (Side(k, s, x0, x1, z0, z1, oy=1) for s in "flr"); W = x1 - x0; cz = cx - x0
    fas(f, 0, W, 0, T + 2, mf, [(cz - 27, cz + 27, 1, 13, None)] + [(u, u + 6, 17, 26, "wtallb") for u in (4, 14, 24, W - 30, W - 20, W - 10)], deep=1, rev="std", ins=True); vit(Side(k, "f", x0, x1, z0, z1 - 1), cz - 27, cz + 27, 1, 13, 6.75, 12, "c_dark", [(cz - 24, cz - 17), (cz - 10.5, cz - 3.5), (cz + 3.5, cz + 10.5), (cz + 17, cz + 24)], 9)
    for S in (l, r): c = S.L / 2; fas(S, 0, S.L, 0, T + 2, mf, [(c - 2.5, c + 2.5, 1, 9, None), (c - 7, c - 1, 17, 26, "wtallb"), (c + 1, c + 7, 17, 26, "wtallb")], deep=1, ins=True); leaf(S, c - 2.5, 1, 5, 8, 0, False); S.box(c - 4, c + 4, 0, 1, 0, 3.4, "cnc", t=1); S.box(c - 4, c + 4, 10, 10.6, 0, 3.4, "c_dark", vox=False)
    b = Side(k, "b", x0, x1, z0, z1); [b.wall(u, v, 0, T + 2, mf) for u, v in ((0, 4), (W - 4, W))]
    for S in (f, l, r):
        L = S.L; [S.box(a, b_, 0, 3, 0, .5, "grn", vox=False, skip="bd", t=1) for a, b_ in (((0, cz - 27), (cz + 27, L)) if S is f else ((0, L / 2 - 4), (L / 2 + 4, L)))]; S.box(-.3, L + .3, T + 2, T + 2.5, -1.8, .7, "c_dark", vox=False, t=1)
        for y in (14.4, 27.6, 28.8): S.box(0, L, y, y + .6, 0, .5, "alr", vox=False, skip="b", t=1)
    st = (8, 17, 53, 67); deck(k, [(x0 + 2, x1 - 2, z0, z1 - 1)], 1, "plaza", under=None); deck(k, [(x0 + 2, x1 - 2, z0, z1 - 2)], y2, "floor", [well(8, 53), (52, 78, 60, 68)]); deck(k, [(x0 + 2, x1 - 2, z0, z1 - 2)], T, "roof", [well(8, 53)]); stair(k, st[0], st[2], [1, y2, T]); booth(k, 7, 18, 52, 68, T, 9, mf, "r", at=3.5); rail(k, (52, 59.5), (78, 59.5), y2); rail(k, (51.5, 60), (51.5, 68), y2); rail(k, (78.5, 60), (78.5, 68), y2)
    # башня с рёбрами и вертикальной вывеской
    V = Side(k, "f", cx - 12, cx + 12, 58, 73, oy=0)
    for s in "fblr": S = Side(k, s, cx - 12, cx + 12, 58, 73); lo = 14 if s == "f" else T; fas(S, 0, S.L, lo, 54, "stw" if s == "f" else mf, [(S.L / 2 - 2, S.L / 2 + 2, T + 14, T + 20, "vent")] if s != "f" else [], inner=None)
    k.fill(np.array((cx, 14.5, 71.5)), np.array((12, .5, 1.5)), np.eye(3), 4); deck(k, [(cx - 10, cx + 10, 60, 71)], 53, "rofl"); k.box((cx, 54.3, 65.5), (24.8, .6, 15.8), "c_dark", vox=False)
    for j, (u, h) in enumerate(((9.5, 58), (12.2, 53), (14.9, 47), (17.6, 41), (20.3, 36))):
        for e in (-1, 1): k.box((cx + e * u, (14 + h) / 2, 72 if j < 1 else 71.4), (1.3, h - 14, 5.4 if j < 1 else 3.6), "stw", skip="d", t=1, vox=False); k.box((cx + e * u, h + .2, 72 if j < 1 else 71.4), (1.7, .5, 5.8 if j < 1 else 4), "alr", vox=False, t=1)
    k.box((cx, 41, 74.4), (11, 38, 2.6), "alr", vox=False, t=1); k.fill(np.array((cx, 40, 73.5)), np.array((5, 18, .5)), np.eye(3), 8); Z = Side(k, "f", cx - 5.5, cx + 5.5, 60, 75.7)
    for j, c in enumerate("КИНО"): word(Z, 5.5, 51.6 - j * 8.6, 6.4, c, "c_white", .1, .7, 1.15)
    for u in (.35, 10.65): Z.box(u - .2, u + .2, 22.6, 59.4, 0, .5, "lampR", vox=False, skip="b")
    for y in (22.6, 59.2): Z.box(.2, 10.8, y - .2, y + .2, 0, .5, "lampR", vox=False, skip="b")
    # козырёк-маркиза в лампочках
    a, b_, c, d, y0, y1 = cx - 31, cx + 31, 70, 84, 13.6, 19.6; k.box((cx, (y0 + y1) / 2, 77), (b_ - a, y1 - y0, d - c), "alr", t=1); k.fill(np.array((cx, 16.5, 76)), np.array((29, 1.5, 5)), np.eye(3), 0)
    for s in "flr":
        S = Side(k, s, a, b_, c, d); L = S.L; S.box(1.4, L - 1.4, y0 + 1.3, y1 - 1.3, 0, .2, "c_white", vox=False, skip="b", t=1.2); n = int(L // 1.8)
        for j in range(n): u = (j + .5) * L / n; [S.box(u - .28, u + .28, y - .28, y + .28, 0, .45, "lampY", vox=False, skip="blr") for y in (y0 + .65, y1 - .65)]
    S = Side(k, "f", a, b_, c, d); S.pic(L_ := 25, 37, y0 + 1.45, y1 - 1.45, .26, "sg_cine"); [S.box(u, u + w, y, y + .5, .2, .3, "c_dark", vox=False, skip="b") for u, w, y in ((4, 17, 17), (4, 13, 16), (4, 15, 15.2), (41, 15, 17), (41, 17, 16), (41, 11, 15.2))]
    up = np.array((0, -1., 0))
    for x in np.arange(a + 2.6, b_ - 1, 5.2):
        for z in (72, 75.6, 79.2, 82.6): k.face("lampY", [(x - .45, y0 - .06, z - .45), (x + .45, y0 - .06, z - .45), (x + .45, y0 - .06, z + .45), (x - .45, y0 - .06, z + .45)], up, 1)
    for e in (-1, 1): k.beam((cx + e * 24, 36, 70.5), (cx + e * 24, y1, 82), .35, .35, "c_dark", vox=False)
    flight(k, a, b_, 80, 0, 1, 2, "slabs"); k.box((cx, .5, 75), (b_ - a, 1, 10), "slabs", skip="d", t=1); [pillar(k, x, 80.5, 0, y0, 2, "c_dark") for x in (a + 2, b_ - 2)]
    # афиши
    for u in (3.5, 14, 24.6, W - 32.6, W - 22, W - 11.5): S = f; S.box(u - .5, u + 8.5, 4, 13, 0, .6, "c_dark", vox=False, skip="b", t=1); S.pic(u, u + 8, 4.5, 12.5, .66, "misc4"); spot(S, u + 4, 13.3)
    # кассы и буфет
    [desk(k, x, 53, 1, 12, 2.4, "c_navy") for x in (48, 82)]; [k.box((x, 9.5, 51.2), (12, 5, .4), "c_black", vox=False) for x in (48, 82)]; [k.pic("misc2", [(x - 5, 7.4, 51.5), (x + 5, 7.4, 51.5), (x + 5, 11.6, 51.5), (x - 5, 11.6, 51.5)], (0, 0, 1)) for x in (48, 82)]; [seat(k, x, 56, 1, 8, back=-1, m="c_red") for x in (28, 104)]; desk(k, 100, 53.4, y2, 16, 2.4, "c_wood"); [lid(k, x, y2 + 2.6, 64, 1.6, .3, 9, "c_dark", "c_wood") or k.box((x, y2 + 1.3, 64), (.4, 2.6, .4), "c_dark", vox=False) for x in (32, 44, 88, 100, 112)]; pw(k, z0, z1 - 1, 107, 1, 14, [(56, 62, 1)], "inp", "iny", "z"); pw(k, z0, z1 - 1, 19, 1, 14, [(62, 68, 1)], "iny", "inp", "z")
    # зал: пол, экран, сцена, ряды ступенями
    deck(k, [(hx0 + 2, hx1 - 2, hz0 + 2, hz1 - 2)], 1, "floor", under=None); ax0, ax1 = 20, 110; [pw(k, 20, hz1 - 2, x, 1, 21, [], "inp", "inp", "z") for x in (ax0, ax1 + 1)]
    for j in range(7):
        z = 20 + j * 4; h = 1 + 2 * (j + 1); k.box((cx, h - 1, z + 2 if j < 6 else z + 2), (ax1 - ax0 - .02, 2, 4), "c_dark", skip="dlr", t=1); k.fill(np.array((cx, h - 2, z + 2)), np.array(((ax1 - ax0) / 2, 2, 2)), np.eye(3), 3)
        for a, b_ in ((ax0 + 5, cx - 4), (cx + 4, ax1 - 5)): k.box(((a + b_) / 2, h + .8, z + 1.8), (b_ - a, 1, 1.5), "c_red", vox=False, skip="d", t=.95); k.box(((a + b_) / 2, h + 1.7, z + 3), (b_ - a, 3.4, .6), "c_red", skip="d", t=.8); [k.box((q, h + 1.2, z + 2), (.3, 1.9, 2.2), "c_black", vox=False, skip="d") for q in np.linspace(a, b_, 8)]
        for x in (cx, ax0 + 2.5, ax1 - 2.5): k.box((x, h - 1.5, z - .7), (4.6, 1, 1.4), "c_grey", skip="db", t=1)
    k.box((cx, 2.5, 13), (84, 3, 6), "c_brown", skip="d", t=1); k.fill(np.array((cx, 2, 13)), np.array((41, 1, 2)), np.eye(3), 0); k.box((cx, 21, 10.7), (72, 30, .8), "c_black", t=1); k.face("c_white", [(cx - 34, 7.6, 11.2), (cx + 34, 7.6, 11.2), (cx + 34, 34.4, 11.2), (cx - 34, 34.4, 11.2)], np.array((0, 0, 1.)), 1.2)
    for e in (-1, 1): [k.box((cx + e * (38 + j * 1.8), 20, 12 + (j % 2) * .8), (1.9, 32, 1), "c_red", vox=False, skip="ud", t=.7 + .2 * (j % 2)) for j in range(5)]
    k.box((cx, 37.6, 12.4), (94, 5, 1.4), "c_red", vox=False, t=.8); [k.box((x, 30, z), (.8, 9, 5), "c_dark", vox=False) for x in (10.6, 119.4) for z in (24, 38)]; k.box((cx, 26, 47.6), (14, 3, .6), "c_black", vox=False)
    k.mass = [(hx0, 0, hz0, hx1, HT + 1, hz1), (x0, 0, z0, cx - 1.5, T + 2, z1), (cx + 1.5, 0, z0, x1, T + 2, z1), (cx - 31, 13, 70, cx + 31, 20, 84), (cx - 12, 0, 57, cx + 12, 55, 74)]
