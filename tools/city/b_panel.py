"""Панельные жилые дома: khr5 пятиэтажка, khr9 девятиэтажка с лоджиями, pan16 башня. Общие приёмы сверху, дома снизу."""
import re
import ckit
from ckit import *

UP = np.array((0, 1., 0))


# ---------- общие приёмы ----------
def tidy(k):
    """по границам кусков режем целые многоугольники, а не треугольники: граней выходит заметно меньше"""
    dim = (k.W, k.H, k.D); put, face = k.put, k.face
    def split(V):
        P = [V]
        for a in range(3):
            for g in range(k.grid, dim[a], k.grid): P = [f for F in P for f in ([F] if min(q[0][a] for q in F) > g - 1.2 or max(q[0][a] for q in F) < g + 1.2 else [ckit._clip(F, lambda q: q[0][a], g, sg) for sg in (1, -1)])]
        return [F for F in P if len(F) > 2]
    def put2(m, P, N, t, ST):
        for F in split([(np.array(p, float), np.array(n, float), float(a), float(b)) for p, n, (a, b) in zip(P, N, ST)]): put(m, [q[0] for q in F], [q[1] for q in F], t, [q[2:] for q in F])
    def face2(m, P, N, t, uv=None, st=None):
        if m in SKIN: return face(m, P, N, t, uv, st)
        for F in split([(np.array(p, float), np.array(n, float), *map(float, q)) for p, n, q in zip(P, N if isinstance(N, list) else [N] * len(P), uv or [(0, 0)] * len(P))]): face(m, [q[0] for q in F], [q[1] for q in F], t, uv=[q[2:] for q in F])
    k.put, k.face = put2, face2
def vfill(k, x0, x1, y0, y1, z0, z1, m):
    """кубики по целым границам"""
    q = [(max(0, int(round(a))), min(n, int(round(b)))) for a, b, n in ((y0, y1, k.H), (z0, z1, k.D), (x0, x1, k.W))]; k.v[tuple(slice(*a) for a in q)] = m
def wq(w, u0, u1, y0, y1, d, m, t=1., ou=0., top=None, back=False):
    """грань стены, рисунок начинается от top: этаж ложится в одну полосу текстуры"""
    if u1 - u0 < .02 or y1 - y0 < .02: return
    f = 10 / 11 if m in SKIN and STRIP[SKIN[m]][2] == 10 and not back else 1; top = y1 if top is None else top
    P = [(u0, y0), (u1, y0), (u1, y1), (u0, y1)]; w.k.face(m, [w.at(u, y, d) for u, y in P], -w.n if back else w.n, t, st=[(u - ou, (top - y) * f) for u, y in P])
def part(w, u0, u1, y0, y1, d, name, f0=0., f1=1., g0=0., g1=1., t=1.):
    """кусок ячейки PIC: f0..f1 по ширине, g0..g1 сверху вниз"""
    sh, x, y, W, H = PIC[name]; S = PSIZE[sh]; e = .06; a, b, c, q = (x + e + (W - 2 * e) * f0) / S[0], (x + e + (W - 2 * e) * f1) / S[0], (y + e + (H - 2 * e) * g0) / S[1], (y + e + (H - 2 * e) * g1) / S[1]
    w.k.face(sh, [w.at(u0, y0, d), w.at(u1, y0, d), w.at(u1, y1, d), w.at(u0, y1, d)], w.n, t, uv=[(a, q), (b, q), (b, c), (a, c)])


def hole(w, u0, u1, c, e, d, th, p, rev, sill, deep=.7, far=False):
    """проём: откосы на всю толщину, стекло, отлив. p: имя ячейки, (имя, f0, f1) кусок ячейки, "board" забит досками, None открытый проход"""
    w.fill(u0, u1, c, e, d - th, d, 0); A = w.at
    for P, n in (([A(u0, c, d), A(u0, c, d - th), A(u0, e, d - th), A(u0, e, d)], w.u3), ([A(u1, c, d - th), A(u1, c, d), A(u1, e, d), A(u1, e, d - th)], -w.u3), ([A(u0, e, d - th), A(u1, e, d - th), A(u1, e, d), A(u0, e, d)], -UP)): w.k.face(rev, P, n, .86)
    if not p: return
    w.fill(u0, u1, c, e, d - th, d - th + 1, 5 if p == "board" else 7)
    if p == "board": w.pic(u0, u1, c, e, d - deep, "wdark"); [w.box(u0 - .2, u1 + .2, c + .1 + i * 2, c + 1.85 + i * 2, d - .1, d + .15, "old", vox=False, skip="budlr") for i in range(int((e - c) / 2))]
    elif isinstance(p, tuple): part(w, u0, u1, c, e, d - deep, *p)
    else: w.pic(u0, u1, c, e, d - deep, p)
    if sill and not far: w.box(u0 - .25, u1 + .25, c - .25, c + .02, d - th, d + .45, sill, vox=False, skip="bdlr", t=.95)
    else: q = d + (.35 if sill else 0); w.k.face(sill or rev, [A(u0, c, q), A(u1, c, q), A(u1, c, d - th), A(u0, c, d - th)], UP, .9)


def panels(w, us, ys, m, holes, d=0., th=2, seam=("c_grey", .24), rev="c_frame", sill="c_silver", tj=.09, seed=0, seen=99):
    """стена из панелей: us границы вдоль стены, ys полы этажей. m: материал или функция (i, j), None значит стены тут нет.
    holes(i, j) -> [(u0, u1, y0, y1, картинка)]. Стыки промазаны, глухие панели разного оттенка. Возвращает проёмы по этажам для lining"""
    r = random.Random(seed); mf = m if callable(m) else lambda i, j: m; N = len(us) - 1; out = []
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        run = e = pm = None; out.append([]); T = 1.03 - tj * .5 * r.random()
        for i in range(N + 1):
            mm = mf(i, j) if i < N else None; a = us[i]; H = sorted(holes(i, j) or []) if mm else []
            if pm and (mm != pm or not H or not ph): wq(w, e, a, y0, y1, d, pm, t, e - 2 - o); e = None  # простенок соседних окон одной гранью
            if mm:
                b = us[i + 1]; run = a if run is None else run; w.fill(a, b, y0, y1, d - th, d, MAT[mm][2]); out[-1] += H
                if e is None: e = a; o = r.randrange(2) * 16; t = T if H else 1.03 - tj * r.random()
                for u0, u1, c, q, p in H: wq(w, e, u0, y0, y1, d, mm, t, e - 2 - o); wq(w, u0, u1, y0, c, d, mm, t, e - 2 - o, y1); wq(w, u0, u1, q, y1, d, mm, t, e - 2 - o, y1); e = u1; hole(w, u0, u1, c, q, d, th, p, rev, sill if p and c > y0 + 1 else None, far=j >= seen)
            elif run is not None: seam and j and w.quad(run, a, y0 - .13, y0 + .13, d + .14, seam[0], .92); run = None
            pm, ph = mm, H
    for i in range(N + 1) if seam else ():
        J = [j for j in range(len(ys) - 1) if (i < N and mf(i, j)) or (i and mf(i - 1, j))]
        if J: q = seam[1] * r.choice((.6, .8, 1, 1.7)) / 2; u = min(max(us[i], us[0] + q), us[-1] - q); w.quad(u - q, u + q, ys[J[0]], ys[J[-1] + 1], d + .1, seam[0], .95)
    return out
def lining(w, a, b, ys, H, d=-2., seen=2, m="inw"):
    """наружная стена изнутри, от a до b. H: проёмы по этажам; окна видны на первых seen этажах, выше глухая грань"""
    if b - a < .1: return
    if seen < len(ys) - 1: y, T = ys[seen], ys[-1] - 1; w.k.face(m, [w.at(b, y, d), w.at(a, y, d), w.at(a, T, d), w.at(b, T, d)], -w.n, .9, st=[(u, (192 - q) * 10 / 32) for u, q in ((b, y), (a, y), (a, T), (b, T))])
    for j, y in enumerate(ys[:min(seen, len(ys) - 1)]):
        T = ys[j + 1] - 1; Q = sorted(h for h in H[j] if h[0] >= a - .1 and h[1] <= b + .1); e = a; g = lambda p, q, c, f: wq(w, p, q, c, min(f, T), d, m, .92, 0, T, True)
        for D in [h for h in Q if h[2] < y + 1] + [(b, b, y, T)]:
            W_ = [h for h in Q if h[2] >= y + 1 and e <= h[0] < D[0]]
            if W_:
                lo, hi = W_[0][2], W_[0][3]; g(e, D[0], y, lo); g(e, D[0], hi, T); q = e
                for h in W_: g(q, h[0], lo, hi); q = h[1]
                g(q, D[0], lo, hi)
            else: g(e, D[0], y, T)
            g(D[0], D[1], D[3], T); e = D[1]


def iw(k, ax, c, a, b, y0, y1, doors=(), m="inw", m2=None, vm=4, jamb=True):
    """перегородка толщиной 1 (от c до c + 1) вдоль оси ax от a до b, двери [(от, до)] высотой 8. m: сторона к минусу, m2: к плюсу"""
    P = []; e = a; pt = (lambda s, y, q: (s, y, q)) if ax == "x" else (lambda s, y, q: (q, y, s)); n = np.array((0, 0, 1.) if ax == "x" else (1., 0, 0)); al = np.array((1., 0, 0) if ax == "x" else (0, 0, 1.))
    for p, q in doors:
        P += [(e, p, y0), (p, q, y0 + 8)]; e = q
        for s, g in ((p, 1), (q, -1)) if jamb else (): k.face("c_brown", [pt(s, y0, c), pt(s, y0, c + 1), pt(s, y0 + 8, c + 1), pt(s, y0 + 8, c)], al * g, .9)
        jamb and k.face("c_brown", [pt(p, y0 + 8, c), pt(q, y0 + 8, c), pt(q, y0 + 8, c + 1), pt(p, y0 + 8, c + 1)], -UP, .8)
    f = min(1, 10 / (y1 - y0))
    for p, q, lo in P + [(e, b, y0)]:
        if q - p < .05 or y1 - lo < .05: continue
        vfill(k, *((p, q, lo, y1, c, c + 1) if ax == "x" else (c, c + 1, lo, y1, p, q)), vm)
        for s, g, mm in ((c, -1, m), (c + 1, 1, m2 or m)): k.face(mm, [pt(p, lo, s), pt(q, lo, s), pt(q, y1, s), pt(p, y1, s)], n * g, .93, st=[(p, (y1 - lo) * f), (q, (y1 - lo) * f), (q, 0), (p, 0)])


def slab(k, rects, y, m="floor", under="c_white", th=1, sv=1.):
    """перекрытие из прямоугольников (x0, x1, z0, z1)"""
    for a, b, c, d in rects:
        if b - a < .05 or d - c < .05: continue
        vfill(k, a, b, y - th, y, c, d, 3); k.face(m, [(a, y, d), (b, y, d), (b, y, c), (a, y, c)], UP, .95, st=[(a, 0), (b, 0), (b, (d - c) * sv), (a, (d - c) * sv)]); under and k.face(under, [(a, y - th, c), (b, y - th, c), (b, y - th, d), (a, y - th, d)], -UP, .8)


def stair(k, x0, x1, zf, dr, ys, run=8, land=4, m="cnc", rail="c_dark", real=1):
    """real: сколько нижних этажей с объёмными ступенями, выше ступени рисунком (кубики везде настоящие). Площадка этажа кончается на линии zf, марш уходит в сторону dr, там площадка между этажами. Проём в перекрытии: x0..x1, от zf на run + land"""
    hw = (x1 - x0 - 1) / 2; dz = np.array((0, 0, float(dr))); ux = np.array((1., 0, 0))
    for fl, (a, b) in enumerate(zip(ys, ys[1:])):
        half = int(math.ceil((b - a) / 2))
        for up, y, n, xa, xi in ((1, a, half, x0, x0 + hw), (0, a + half, int(b - a - half), x1 - hw, x1 - hw)):
            z = lambda i: zf + dr * run * (i / n if up else 1 - i / n); sd = -dz if up else dz; so = ux if up else -ux; yb = lambda i: y + i - .9
            for i in range(n):
                p, q, h = z(i), z(i + 1), y + i + 1; vfill(k, xa, xa + hw, h - 2 if i else h - 1, h, min(p, q), max(p, q), 3)
                if fl < real: k.face(m, [(xa, h, p), (xa + hw, h, p), (xa + hw, h, q), (xa, h, q)], UP, 1.); k.face(m, [(xa, h - 1, p), (xa + hw, h - 1, p), (xa + hw, h, p), (xa, h, p)], sd, .8)
            if fl >= real: s = np.array((0, float(run), 0)) - dz * n * (1 if up else -1); k.face("rbl", [(xa, y + .6, z(0)), (xa + hw, y + .6, z(0)), (xa + hw, y + n + .6, z(n)), (xa, y + n + .6, z(n))], s / np.linalg.norm(s), .85, st=[(0, 0), (0, 3.9), (n * .5, 3.9), (n * .5, 0)])
            s = np.array((0, -run, 0)) + dz * n * (1 if up else -1); k.face("c_silver", [(xa, yb(0), z(0)), (xa + hw, yb(0), z(0)), (xa + hw, yb(n), z(n)), (xa, yb(n), z(n))], s / np.linalg.norm(s), .7)
            k.face("c_silver", [(xi, yb(0), z(0)), (xi, yb(n), z(n)), (xi, y + n + 1, z(n)), (xi, y + 1, z(0))], so, .8); fl > 1 or k.beam((xi, y + 3.6, z(0)), (xi, y + n + 3.6, z(n)), .18, .3, rail, vox=False, skip="lrud")
        c = zf + dr * (run + land / 2); k.box(((x0 + x1) / 2, a + half - .5, c), (x1 - x0, 1, land), m, skip="lr" + ("b" if dr < 0 else "f"), t=.9)


def balcony(w, a, b, y, kind, col="c_blue", dep=4, h=3.8, cap=False, m="cnc", pic="wbalc", up=10.2):
    """балкон: bars прутья, sheet прутья и щит, board глухой щит, glaz застеклён (cap: своя крыша)"""
    w.box(a, b, y - .75, y, 0, dep, m, skip="bu" if kind == "glaz" else "b", vox=False); w.fill(a, b, y - 1, y, 0, dep, 3); d = dep - .15; V = 8 if kind != "glaz" else MAT[col][2]
    for p, q, e0, e1 in ((a, b, dep - 1, dep), (a, a + 1, 0, dep), (b - 1, b, 0, dep)): w.fill(p, q, y, y + 3 if kind != "glaz" else y + 4, e0, e1, V); kind == "glaz" and w.fill(p, q, y + 4, y + 10, e0, e1, 7)
    B = lambda *q, **o: w.box(*q, vox=False, **o)
    if kind in ("bars", "sheet"):
        B(a, b, y + h - .25, y + h, d - .2, d + .1, "c_dark", skip="dlr"); [B(p, p + .2, y + h - .25, y + h, 0, d, "c_dark", skip="dbf") for p in (a, b - .2)]; n = int((b - a) / 1.55)
        if kind == "bars": [B(a + (b - a - .18) * i / n, a + (b - a - .18) * i / n + .18, y, y + h - .2, d - .1, d, "c_dark", skip="udblr") for i in range(n + 1)]; [B(p, p + .1, y, y + h - .2, q, q + .18, "c_dark", skip="udfb" + ("r" if p < (a + b) / 2 else "l")) for p in (a + .05, b - .15) for q in (.6, 2.1)]
        else: B(a + .1, b - .1, y + .35, y + h - .55, d - .12, d - .02, col, skip="udlr"); [B(p, p + .1, y + .35, y + h - .55, .1, d, col, skip="udfb") for p in (a + .05, b - .15)]; [B(q, q + .16, y, y + h - .2, d, d + .06, "c_dark", skip="udblr") for q in (a, (a + b) / 2, b - .16)]
    else:
        B(a, b, y - .3, y + h, d - .15, d + .1, col, skip="dlr" if kind == "board" else "udblr"); [B(p, p + .2, y - .3, y + h, 0, d, col, skip="dbf" if kind == "board" else "udbf" + ("r" if p == a else "l")) for p in (a, b - .2)]
        if kind == "board": B(a - .1, b + .1, y + h, y + h + .22, d - .25, d + .2, "c_dark", skip="dblr")
        else:
            w.pic(a, b, y + h, y + up, d, pic); s = "f" if w.face in "lr" else "l"
            for u, g in ((a + .02, -1), (b - .02, 1)): P = [w.at(u, y + h, 0), w.at(u, y + h, d), w.at(u, y + up, d), w.at(u, y + up, 0)]; w.k.pic(pic, P if g < 0 else P[::-1][2:] + P[::-1][:2], w.u3 * g)
            if cap: B(a - .3, b + .3, y + up, y + up + .35, 0, dep + .3, "sheet", skip="b"); w.fill(a, b, y + 10, y + 11, 0, dep, 8)


def leaf(w, u, y, L=4.6, g=1, name="door2", h=8):
    """распахнутая наружу створка: стоит поперёк стены в точке u, g куда смотрит лицо"""
    w.box(u - .12, u + .12, y, y + h, .1, L, "c_steel", vox=False, skip="dblr"); [w.k.pic(name, [w.at(u + .14 * s, y, .1 if s < 0 else L), w.at(u + .14 * s, y, L if s < 0 else .1), w.at(u + .14 * s, y + h, L if s < 0 else .1), w.at(u + .14 * s, y + h, .1 if s < 0 else L)], w.u3 * s) for s in (-1, 1)]


def porch(w, u, y, style=0, col="cnc", W=5., g=1, door="door2"):
    """крыльцо: площадка, ступень, козырёк, створка, лампа, объявления"""
    top = y + 8.7; w.box(u - W, u + W, 0, y, 0, 3.4, "cnc", skip="bd"); y > 1.5 and w.box(u - W, u + W, 0, y - 1, 3.4, 4.8, "cnc", skip="bd")
    w.box(u - W - .4, u + W + .4, top, top + .8, 0, 4.8, "cnc", skip="b", vox=False); w.box(u - W - .5, u + W + .5, top + .8, top + 1.05, 0, 4.95, "c_dark" if style != 2 else "c_red", vox=False, skip="bd"); w.fill(u - W, u + W, math.floor(top), math.floor(top) + 1, 0, 5, 3)
    if style == 1: w.box(u - g * (W + .1) - .4, u - g * (W + .1) + .4, 0, top, 0, 4.4, col, skip="bud")
    for s in ((-1, 1) if style != 1 else (g,)): w.box(u + s * (W - .3) - .17, u + s * (W - .3) + .17, y - 1, top, 4.2, 4.54, "c_steel", vox=False, skip="ud")
    for s in ((-1, 1) if style == 2 else ()): w.box(u + s * (W - .3) - .1, u + s * (W - .3) + .1, y + 3.3, y + 3.6, .1, 4.3, "c_steel", vox=False, skip="bf")
    leaf(w, u + g * 2.65, y, g=g, name=door); w.box(u - .9, u + .9, top - .35, top, 1.6, 2.4, "lampY", vox=False, skip="u"); w.pic(u - g * 4.1 - .8, u - g * 4.1 + .8, y + 3.4, y + 5.6, .08, "misc2")


def ac(w, u, y, d=0.): w.box(u - 1.5, u + 1.5, y, y + 2.2, d, d + 1.1, "c_white", vox=False, skip="bf"); w.pic(u - 1.5, u + 1.5, y, y + 2.2, d + 1.1, "ac")
def dish(k, p, n, r=1.4):
    """тарелка"""
    p = np.array(p, float); n = np.array(n, float); n /= np.linalg.norm(n); k.log(p, p + n * .35, r * .5, "c_white", n=7, r2=r, ends="c_silver", vox=False, wob=0); k.beam(p, p - n * .9, .2, .2, "c_steel", vox=False, skip="lr")
def rim(k, x0, x1, z0, z1, y, h=1.1, m="cnc", cap="c_steel", th=1):
    """парапет: стенка и отлив по кругу"""
    for s in "fblr": w = Side(k, s, x0, x1, z0, z1); w.box(0, w.L, y, y + h, -th, 0, m, skip="udlr", uv0=(0, 0)); w.box(-.25, w.L + .25, y + h, y + h + .3, -th - .2, .3, cap, vox=False, skip="dlrb")
def shaft(k, x, z, y, w=5, d=2.6, h=3.6, m="fbr", gap=False):
    """вентшахта: кирпичный короб, щель и плита сверху"""
    k.box((x, y + h / 2, z), (w, h, d), m, skip="ud"); gap and k.box((x, y + h + .3, z), (w - .8, .6, d - .6), "c_black", vox=False, skip="ud"); k.box((x, y + h + (.8 if gap else .2), z), (w + 1, .45, d + 1), "cnc", vox=False)
def mast(k, x, z, y, h, n=3, a=0):
    """телевизионная антенна"""
    k.beam((x, y, z), (x, y + h, z), .22, .22, "c_steel", skip="lr", vox=False); c, s = math.cos(a), math.sin(a)
    for j in range(n): L = 1.8 - j * .3; q = y + h - .4 - (n - 1 - j) * 1.1; k.beam((x - c * L, q, z - s * L), (x + c * L, q, z + s * L), .12, .12, "c_steel", vox=False, skip="lr")
def pipe(w, u, y0, y1, d=.5, m="c_silver", r=.35):
    """водосточная труба с коленом"""
    w.k.log(w.at(u, y0 + .6, d), w.at(u, y1, d), r, m, n=5, ends=None, vox=False, wob=0); w.k.log(w.at(u, y0 + .7, d), w.at(u, y0, d + .8), r, m, n=5, ends="c_dark", vox=False, wob=0)
def booth(k, x0, x1, z0, z1, y, h, door, m="stg", hd=6.):
    """будка на крыше с настоящим проёмом на стороне door"""
    for s in "fblr": w = Side(k, s, x0, x1, z0, z1); c = w.L / 2; panels(w, [0, w.L], [y, y + h], m, lambda i, j: [(c - 2.5, c + 2.5, y, y + hd, None)] if s == door else [], th=1, seam=None, rev="c_grey")
    k.box(((x0 + x1) / 2, y + h + .3, (z0 + z1) / 2), (x1 - x0 + 1.4, .6, z1 - z0 + 1.4), "roof", t=1); vfill(k, x0, x1, y + h - 1, y + h, z0, z1, 3); w = Side(k, door, x0, x1, z0, z1); leaf(w, w.L / 2 + 2.6, y, h=hd)


def furn(k, x, z, y, kind, c="c_blue"):
    """простая мебель, x и z середина"""
    for dx, dy, dz, a, b, d, m in {"sofa": ((0, 0, 0, 8, 1.7, 3.2, c), (0, 1.7, -1.2, 8, 1.8, .9, c)), "bed": ((0, 0, 0, 5.5, 1.5, 7, "c_brown"), (0, 1.5, .4, 5.2, .7, 6, c)), "table": ((0, 2.2, 0, 5, .4, 3.2, "c_wood"), (0, 0, 0, .7, 2.2, .7, "c_brown")), "robe": ((0, 0, 0, 5, 7.4, 2, "c_wood"),),
                                   "kit": ((0, 0, 0, 8, 3, 2, "c_white"), (2.6, 3, 0, 2.4, 3.6, 2, "c_silver")), "tv": ((0, 0, 0, 5, 1.6, 1.6, "c_brown"), (0, 1.6, 0, 3.8, 2.4, .5, "c_black"))}[kind]: k.box((x + dx, y + dy + b / 2, z + dz), (a, b, d), m, skip="d")
def glass(r, kind, old=.4, bad=.02):
    """какое стекло стоит в этом окне"""
    q = r.random(); return "wbroke" if q < bad else ("woldb" if kind == "W" else r.choice(("wold", "woldb"))) if q < bad + old else r.choice(("w3a", "w3b", "w3a", "wtall")) if kind == "W" else r.choice(("w2a", "w2b", "w2c", "wblind", "w2a", "w2c", "w2b", "w2lit"))
def srows(ys):
    """ряды панелей лестничной клетки: сдвинуты на пол-этажа. Ряд 0 дверь, ряд 1 окошко над козырьком"""
    return [ys[0], ys[0] + 9] + [y + 5.5 for y in ys[1:-1]] + [ys[-1]]
def swin(ys, c, W=5., pic="wold"):
    """окна лестничной клетки: c середина столбца"""
    R_ = srows(ys); return lambda i, j: [(c - 2.5, c + 2.5, ys[0], ys[0] + 8, None)] if j == 0 else [(c - W / 2, c + W / 2, R_[1] + 1.4, R_[2] - 1.6, pic)] if j == 1 else [(c - W / 2, c + W / 2, R_[j] + 2.6, R_[j] + 8.2, pic)] if j < len(R_) - 2 else []


def shop(w, a, b, y, sign, pic, m, seed=0, col="c_white"):
    """магазин на первом этаже между a и b: две витрины, открытый вход, площадка, вывеска. Возвращает проёмы"""
    c = (a + b) / 2; H = panels(w, [a, b], [y, y + FH], m, lambda i, j: [(a + .9, c - 3.1, y + 1.4, y + 8, pic), (c - 2.5, c + 2.5, y, y + 8, None), (c + 3.1, b - .9, y + 1.4, y + 8, pic)], seam=None, seed=seed, rev="c_dark")[0]
    w.box(a, b, 0, y, 0, 3, "cnc", skip="bd"); w.box(c - 7, c + 7, y + 8.1, y + 10.3, .1, .6, col, vox=False, skip="b"); w.pic(c - 4.6, c + 4.6, y + 8.2, y + 10.2, .65, sign); leaf(w, c - 2.65, y, 3.4, name="door1"); return H
def fin(w, a, b, y0, y1, d0, d1, m, skip="", vox=None):
    """высокая стенка поперёк фасада (щека лоджии, пилон): потёки растянуты на 32 стада, граней мало"""
    w.fill(*(vox or (a, b)), y0, y1, d0, d1, MAT[m][2]); f = STRIP[SKIN[m]][2] / 32; A = w.at
    for q, P, n, v in (("f", [(a, d1), (b, d1)], w.n, (a, b)), ("l", [(a, d0), (a, d1)], -w.u3, (0, d1 - d0)), ("r", [(b, d1), (b, d0)], w.u3, (0, d1 - d0))):
        if q not in skip: w.k.face(m, [A(P[0][0], y0, P[0][1]), A(P[1][0], y0, P[1][1]), A(P[1][0], y1, P[1][1]), A(P[0][0], y1, P[0][1])], n, .97, st=[(v[0], (192 - y0) * f), (v[1], (192 - y0) * f), (v[1], (192 - y1) * f), (v[0], (192 - y1) * f)])
def rail(w, a, b, y, d, kind, col, pic="wbalc", h=3.7, up=10.2):
    """ограждение лоджии между щеками, d наружная грань"""
    B = lambda *q, **o: w.box(*q, vox=False, **o); w.fill(a, b, y, y + 4, d - 1, d, 8 if kind == "bars" else MAT[col][2])
    if kind == "bars": B(a, b, y + h - .25, y + h, d - .3, d - .05, "c_dark", skip="dlr"); n = int((b - a) / 1.5); [B(a + (b - a) * q / n - .09, a + (b - a) * q / n + .09, y, y + h - .2, d - .2, d - .1, "c_dark", skip="udblr") for q in range(1, n)]; B(a, b, y + .4, y + .6, d - .2, d - .08, "c_dark", skip="udblr")
    elif kind == "glaz": B(a, b, y, y + h, d - .25, d - .05, col, skip="udblr"); w.fill(a, b, y + 4, y + 10, d - 1, d, 7); w.pic(a, b, y + h, y + up, d - .12, pic)
    else: B(a, b, y, y + h, d - .3, d - .05, col, skip="dlr")
def loggia(w, us, ys, inn, out, mk, mb, holes, rails, base=0):
    """столбец лоджий на всю высоту: щёки от земли, плиты, ограждения, задняя стена в глубине inn. us границы ячеек"""
    a, b, top = us[0], us[-1], ys[-1]; n = len(us) - 1; C_ = [(a, a + 1)] + [(u - .5, u + .5) for u in us[1:-1]] + [(b - 1, b)]
    for i, (p, q) in enumerate(C_): fin(w, p, q, base, top, -inn, out, mk, vox=(math.floor(p), math.floor(p) + 1))
    O = panels(w, us, ys, mb, holes, d=-inn, seam=None, seen=2, seed=int(a), rev="c_silver"); lining(w, a, b, ys, O, d=-inn - 2.)
    for u, g in ((a, -1), (b, 1)): w.k.face("c_beige", [w.at(u, ys[0], -2), w.at(u, ys[0], -inn - 2), w.at(u, top - 1, -inn - 2), w.at(u, top - 1, -2)], w.u3 * g, .8)
    for y in ys[:-1]: w.box(a + 1, b - 1, y - .8, y, -inn, out, "cnc", skip="blr" + ("" if y > ys[0] else "d"), vox=False, t=1.); w.fill(a, b, y - 1, y, -inn, out, 3)
    w.box(a - .3, b + .3, top - .7, top + .5, -.4, out + .4, "cnc", skip="b", vox=False); w.fill(a, b, top - 1, top, -inn, out, 3); base or w.box(a, b, 0, .4, 0, out, "cnd", skip="budlr", vox=False)
    for i in range(n):
        for j in range(len(ys) - 1): rail(w, C_[i][1], C_[i + 1][0], ys[j], out, *rails(i, j))
def flats(k, x0, x1, z0, z1, ys, X_, sx, roof, Lf=(), Lb=(), arch=None, inn=0):
    """квартиры и лестницы. Лестница за линией z = 32, перед ней холл этажа, капитальная стена z = 19. X_ границы подъездов, sx лестницы, roof какие лестницы выходят на крышу,
    Lf и Lb столбцы лоджий на фасаде и сзади (x от, до), arch (x от, до) проезд на два этажа"""
    zb, zf, n = z0 + 2 + inn, z1 - 2 - inn, len(ys) - 1; near = lambda L, x: any(a - .1 < x < b + .1 for a, b in L)
    gaps = lambda L: [(a, b) for a, b in zip([x0 + 2] + [q[1] for q in L], [q[0] for q in L] + [x1 - 2]) if b > a] if L else []
    for j, y in enumerate(ys):
        T = j == n; X = [q for i, q in enumerate(sx) if j and (not T or i in roof)]; e = 0 if T else 2; A = arch if arch and j < 2 else None; cut = lambda a, b: [(a, b)] if not A or b <= A[0] or a >= A[1] else [q for q in ((a, A[0]), (A[1], b)) if q[1] > q[0]]
        xs = [x0 + e] + [v for q in X for v in q] + [x1 - e]; Z = [(z0, 20), (32, z1)] if T else [(zb, 20), (32, zf)]
        Q = [(*c, *q) for q in Z for c in cut(x0 + e, x1 - e)] + [(*c, 20, 32) for i in range(0, len(xs), 2) for c in cut(xs[i], xs[i + 1])]
        if not T: Q += [(*c, z0 + 2, zb) for g in gaps(Lb) for c in cut(*g)] + [(*c, zf, z1 - 2) for g in gaps(Lf) for c in cut(*g)]
        slab(k, Q, y, "roof" if T else "slabs" if not j else "floor" if j == 1 else "c_wood", sv=.4 if T else .6 if j == 1 else .45)
        for a, b in X: k.face("cnc", [(a, y - 1, 32), (b, y - 1, 32), (b, y, 32), (a, y, 32)], np.array((0, 0, -1.)), .85)
        if T: break
        Y = y + 11; col = ("iny", "inb", "inp", "inw", "ing"); J = j < 2; D = [(32, 37)]
        for i, (a, b) in enumerate(sx):
            iw(k, "z", a - 1, 20, zf if near(Lf, a - .5) else z1 - 2, y, Y, D if J or (i + j) % 2 else (), col[(i + j) % 5], "ing", jamb=not j); iw(k, "z", b, 20, zf if near(Lf, b + .5) else z1 - 2, y, Y, D if J or (i + j) % 2 == 0 else (), "ing", col[(i + j + 2) % 5], jamb=not j)
            if i and not (A and A[0] < X_[i] < A[1]): iw(k, "z", X_[i] - 1, zb if near(Lb, X_[i]) else z0 + 2, zf if near(Lf, X_[i]) else z1 - 2, y, Y - 1, (), col[(i + j) % 5], col[(i * 2 + j) % 5])
        d = [(v, v + 5) for i in range(len(sx)) for v in ((X_[i] + 3, X_[i + 1] - 9) if J else (X_[i] + 3,) if (i + j) % 2 else (X_[i + 1] - 9,))]
        for a, b in cut(x0 + 2, x1 - 2) if J or j % 3 == 2 else [(a - 1, b + 1) for a, b in sx]: iw(k, "x", 19, a, b, y, Y, [q for q in d if a < q[0] and q[1] < b], "inw", "iny", jamb=False)
    for i, (a, b) in enumerate(sx): stair(k, a, b, 32, -1, ys if i in roof else ys[:-1])


# ---------- пятиэтажка ----------
V5 = [dict(m="pan", acc="panw", seam=("c_grey", .3), col=("inb", "ing", "iny", "rbd", "stt"), kinds=("sheet", "glaz", "bars", "board", "sheet", "glaz"), old=.45, porch=0, ends=(1,), vent="fbr", bad=.02, pl="cnd"),
      dict(m="pbw", acc="pbb", seam=("c_silver", .3), col=("inb", "pbb", "c_navy", "pbb"), kinds=("board", "glaz", "board", "sheet"), old=.25, porch=1, ends=(2,), vent="fbg", bad=0, pl="grn", shop="sg_pharm"),
      dict(m="panw", acc="pant", seam=("c_brown", .16), col=("pant", "pant", "c_beige"), kinds=("glaz", "glaz", "board", "glaz"), old=0, porch=2, ends=(1,), vent="stt", bad=0, pl="grr", bands=1),
      dict(m="pang", acc="pan", seam=("c_dark", .4), col=("rust", "c_steel", "old", "ing", "rbd"), kinds=("sheet", "board", "glaz", "bars", "board"), old=.7, porch=0, ends=(1,), vent="fbd", bad=.12, pl="cnd", war=1)]
@model(170, 64, 50, 4)
def khr5(k, i):
    tidy(k); S = V5[i]; r = random.Random(50 + i); x0, x1, z0, z1 = 5, 165, 5, 45; ys = [1 + FH * j for j in range(6)]; top = ys[-1]; F = "WSwB" "BSw" "wSB" "BwSW"; G = "wwWB" "BwW" "WwB" "BWww"; N = 14; pw = 160 / N
    us = [pw * q for q in range(N + 1)]; cu = [pw * (q + .5) for q in range(N)]; X_ = [5, 51, 85, 119, 165]; sx = [(round(x0 + cu[q] - 5), round(x0 + cu[q] + 5)) for q in range(N) if F[q] == "S"]; war = S.get("war")
    mat = lambda q, j: S["acc"] if S.get("bands") and j in (0, 4) or i == 1 and F[q] == "B" else S["m"]
    for face, P in (("f", F), ("b", G)):
        w = Side(k, face, x0, x1, z0, z1); R1 = random.Random(9 + i * 7 + ord(face)); back = {5} if face == "b" else set(); shp = {3, 4} if face == "f" and S.get("shop") else set(); KD = {}
        for q in range(N):
            k0 = R1.randrange(9)
            for j in range(1, 5):
                if P[q] == "B": k0 += R1.choice((1, 2, 5)); kd = S["kinds"][k0 % len(S["kinds"])]; col = R1.choice(S["col"]); KD[q, j] = (kd, "c_beige" if kd == "glaz" and col in ("rust", "old", "stt") else col)
        def H(q, j):
            c = cu[q]; y = ys[j]; t = "w" if P[q] == "w" else "W"; e = 2.6 if t == "w" else 3.6
            if j == 0 and q in back: return [(c - 2.5, c + 2.5, y, y + 8, None)]
            if P[q] == "B" and j and KD[q, j][0] == "glaz": return [(c - 2.5, c + 2.5, y, y + 8, None)]
            if P[q] == "B" and j: return [(c - 3.4, c + 3.4, y + .3, y + 9, "wdark" if war and R1.random() < .2 else R1.choice(("w3a", "woldb", "wtall") if S["old"] > .3 else ("w3a", "wtall", "w3b")))]
            return [(c - e, c + e, y + 3, y + 9, "board" if war and R1.random() < .1 else glass(R1, t, S["old"], S["bad"]))]
        O = panels(w, us, ys, lambda q, j: None if P[q] == "S" or j == 0 and q in shp else mat(q, j), H, seam=S["seam"], seed=i * 5 + ord(face), rev="c_frame" if i else "c_silver", seen=2)
        for q, c in enumerate(cu):
            if P[q] == "S": panels(w, us[q:q + 2], srows(ys), S["acc"] if i in (1, 2) else S["m"], swin(ys, c, pic="wbalcb" if i in (1, 2) else "woldb"), seam=S["seam"], seed=q, seen=2, rev="c_silver"); O[0].append((c - 2.5, c + 2.5, 1, 9, None)); porch(w, c, 1, S["porch"], col=S["acc"], g=1 if q < 7 else -1)
            for j in range(1, 5) if P[q] == "B" else ():
                kd, col = KD[q, j]; balcony(w, us[q] + .3, us[q + 1] - .3, ys[j], kd, col, cap=j == 4, pic=R1.choice(("wbalc", "wbalcb", "wbalc", "w3a")))
                if kd != "glaz" and R1.random() < .12: dish(k, w.at(c + 4.6, ys[j] + 5.6, 1.2), w.n + UP * .35 + w.u3 * .3, 1.2)
            if P[q] in "wW" and R1.random() < (.1 if war else .35): ac(w, c + R1.choice((-4.2, 4.2)), ys[R1.randrange(1, 5)] + .3)
        if shp: O[0] += shop(w, us[3], us[5], 1, S["shop"], "shop2", S["acc"])
        lining(w, 2, 158, ys, O)
        # цоколь, продухи, трубы
        door = [cu[q] for q in range(N) if P[q] == "S" or q in back]; e = 0
        for c in ([a for a in door if not shp or a < us[3]] + [us[4] - 6.4, us[4] + 6.4] + [a for a in door if a > us[5]] if shp else door) + [165]: q = min(160, c - 5); w.box(e, q, 0, 2.6, 0, .35, S["pl"], vox=False, skip="bdlr"); e = c + 5
        w.fill(0, 160, 0, 1, -2, 0, 3); [w.box(c - 1, c + 1, .6, 1.9, .2, .42, "c_black", vox=False, skip="lrudb") for c in cu if all(abs(c - a) > 6 for a in door)]
        g = 11.4 if face == "f" else 10.5; w.box(0, 160, g, g + .32, .35, .7, "c_yellow", vox=False, skip="lrb")
        if face == "f": pipe(w, .7, .4, top + .6); pipe(w, 80, .4, top + .6); w.box(156.4, 159, .3, 3.6, .1, 1.2, "c_yellow", vox=False, skip="bd")
        for u in (us[2], us[5], us[9]) if face == "b" else (158.4,): w.box(u - .6, u - .3, .3 if face == "f" else g, g if face == "f" else top - 4, .35, .7, "c_yellow", vox=False, skip="udb")
        for c in back: porch(w, cu[c], 1, 0, W=4)
        for q in range(N) if S["old"] > .3 and not war else ():  # решётки на первом этаже
            if P[q] in "wW" and q not in back and R1.random() < .15: c = cu[q]; e = 2.6 if P[q] == "w" else 3.6; [w.box(c - e + e * 2 * n / 5 - .07, c - e + e * 2 * n / 5 + .07, 4, 10, .1, .22, "c_black", vox=False, skip="udblr") for n in range(1, 5)]; [w.box(c - e, c + e, y, y + .16, .1, .25, "c_black", vox=False, skip="dblr") for y in (4.8, 8.6)]
    for face in "lr":
        w = Side(k, face, x0, x1, z0, z1); R1 = random.Random(i * 3 + ord(face)); u4 = [0, 10, 20, 30, 40]
        O = panels(w, u4, ys, lambda q, j: S["acc"] if (S.get("bands") and (j in (0, 4) or q in (1, 2))) or (i == 1 and q in (1, 2)) else S["m"], lambda q, j: [(u4[q] + 2.6, u4[q] + 7.4, ys[j] + 3, ys[j] + 9, "board" if war and R1.random() < .15 else glass(R1, "w", S["old"], S["bad"]))] if q in S["ends"] else [], seam=S["seam"], seed=ord(face) + i, seen=2); lining(w, 2, 38, ys, O)
        w.box(0, 40, 0, 2.6, 0, .35, S["pl"], vox=False, skip="bdlr"); w.fill(0, 40, 0, 1, -2, 0, 3)
        if i in (0, 3): w.pic(24, 33, 3.6, 8.1, .1, f"tag{R1.randrange(4) + 1}", .95)
    flats(k, x0, x1, z0, z1, ys, X_, sx, (1,))
    for n in range(4): furn(k, X_[n] + 6, 11, 1, "bed", r.choice(("inb", "stt", "ing"))); furn(k, X_[n + 1] - 14, 10, 1 if n % 2 else 12, "sofa", r.choice(("c_brown", "c_navy", "c_green")))
    furn(k, 36, 30, 1, "kit"); furn(k, 80, 30, 1, "table"); furn(k, 132, 28, 1, "table")
    # крыша
    rim(k, x0, x1, z0, z1, top, 1.1, S["m"], "c_steel" if i != 2 else "c_brown"); a, b = sx[1]; booth(k, a - 1, b + 1, 19, 38, top, 6.4, "f", S["vent"])
    for n, (x, z) in enumerate(((13, 28), (40, 18), (92, 19), (112, 31), (124, 17), (156, 29))): shaft(k, x, z, top, m=S["vent"], w=6 if n % 2 else 4)
    for n, (a, b) in enumerate(sx): n != 1 and [k.box(((a + b) / 2, top + .8, 28), (4, 1.6, 4), "sheet", skip="d", vox=False), mast(k, a + 9, 14 + n % 2 * 4, top, 7.4, 3, n * .8)]
    [k.log((x, top, z), (x, top + 1.8, z), .5, "sheet", n=6, ends="c_dark", vox=False) for x, z in ((26, 38), (136, 37))]; k.beam((26, top + 6.2, 14), (152, top + 6.4, 18), .08, .08, "c_black", vox=False, skip="lr")
    k.mass = [(x0, 0, z0, x1, top + 1.1, z1), (sx[1][0] - 1, top, 19, sx[1][1] + 1, top + 6.8, 38)]


# ---------- девятиэтажка ----------
def tiles(w, P, d, m, top=100.):
    """плоская фигура из плитки на стене: P [(u, y)]"""
    w.k.face(m, [w.at(u, y, d) for u, y in P], w.n, 1., st=[(u, top - y) for u, y in P])
def mural(w, L, y0, y1):
    """панно на всю торцевую стену: солнце с лучами, холмы, волны"""
    c = L / 2; q = lambda a, b, e, f, d, m: tiles(w, [(a, e), (b, e), (b, f), (a, f)], d, m, y1); a, b = 3.5, L - 3.5; q(a, b, y0 + 13, y1 - 5, .1, "pbb"); s = y0 + 66
    ring = lambda r, n, o=0.: [(c + r * math.cos(o + 6.2832 * i / n), s + r * math.sin(o + 6.2832 * i / n)) for i in range(n)]
    for i in range(12): A = ring(16.6, 24, .1309); B = ring(9.6, 24, .1309); tiles(w, [B[i * 2], A[i * 2], A[i * 2 + 1], B[i * 2 + 1]], .2, "pby" if i % 2 else "pbo", y1)
    tiles(w, ring(8.6, 16), .2, "pbo", y1); tiles(w, ring(5.6, 12), .3, "pby", y1)
    for P, d, m in (([(a, y0 + 27), (a, y0 + 13), (c + 3, y0 + 13)], .2, "pbg"), ([(a, y0 + 34), (a, y0 + 27), (c + 3, y0 + 13), (c + 7, y0 + 13)], .2, "pbd"), ([(b, y0 + 44), (c - 4, y0 + 13), (b, y0 + 13)], .3, "pbg"), ([(b, y0 + 50), (c - 8, y0 + 13), (c - 4, y0 + 13), (b, y0 + 44)], .3, "pbo")): tiles(w, P, d, m, y1)
    for i in range(3): q(a, b, y0 + 14 + i * 3.4, y0 + 15.6 + i * 3.4, .45, ("pbw", "pbb", "pbw")[i])
    for i in range(5): u = a + 3.5 + (b - a - 7) * i / 4; tiles(w, [(u, y1 - 11.6), (u + 2.6, y1 - 9), (u, y1 - 6.4), (u - 2.6, y1 - 9)], .2, ("pby", "pbw")[i % 2], y1)


V9 = [dict(m="pbw", acc="pbb", seam=("c_silver", .3), par=("pbb",), ck="pan", kinds=("board", "board", "glaz", "bars", "glaz"), old=.3, bad=.01, vent="fbg", porch=0, end="stripe", pl="cnd"),
      dict(m="pan", acc="panw", seam=("c_grey", .34), par=("pbo", "pbo", "pby"), ck="pan", kinds=("board", "glaz", "board", "board", "glaz"), old=.4, bad=.03, vent="fbr", porch=1, end="mural", pl="cnd"),
      dict(m="panw", acc="pang", seam=("c_beige", .2), par=("pang", "pang", "panw"), ck="panw", kinds=("glaz", "glaz", "glaz", "board"), old=0, bad=0, vent="ste", porch=2, end="wave", pl="grn", shop="sg_food"),
      dict(m="pbd", acc="pbo", seam=("c_silver", .24), par=("pbo", "pan"), ck="pan", kinds=("board", "bars", "glaz", "board", "bars"), old=.35, bad=.05, vent="fbd", porch=1, end="blocks", pl="grn", arch=1)]
@model(150, 108, 54, 4)
def khr9(k, i):
    tidy(k); S = V9[i]; x0, x1, z0, z1 = 5, 145, 6, 48; ys = [1 + FH * j for j in range(10)]; top = ys[-1]; F = "WSwL" "LSw" "wSL" "LwSW"; G = "wLwL" + ("Lww" "wwL" if S.get("arch") else "LwL" "LwL") + "LwLw"; N = 14; us = [10 * q for q in range(N + 1)]
    X_ = [5, 45, 75, 105, 145]; sx = [(x0 + 10 * q, x0 + 10 * q + 10) for q in range(N) if F[q] == "S"]; arch = {6, 7} if S.get("arch") else set(); shp = {6, 7} if S.get("shop") else set(); inn, out = 3, 2; ends = S["end"]; RF = (0, 1, 3) if arch else (0, 1, 2, 3)
    mat = lambda q, j: S["acc"] if (i == 1 and F[q] == "S") or (i == 2 and (j in (0, 8) or j % 3 == q % 3 == 1)) or (i == 3 and j in (0, 1)) else S["m"]
    LX = {}
    for face, P in (("f", F), ("b", G)):
        w = Side(k, face, x0, x1, z0, z1); R1 = random.Random(19 + i * 7 + ord(face)); back = {2} if face == "b" else set(); KD = {(q, j): (S["kinds"][R1.randrange(5) % len(S["kinds"])], S["par"][(j + q // 5) % len(S["par"])], R1.choice(("wbalc", "wbalcb", "wbalc", "w3a"))) for q in range(N) for j in range(9)}; sh = shp if face == "f" else set()
        def H(q, j):
            c = us[q] + 5; y = ys[j]; e = 2.6 if P[q] == "w" else 3.5
            if j == 0 and q in back: return [(c - 2.5, c + 2.5, y, y + 8, None)]
            return [(c - e, c + e, y + 3, y + 9, glass(R1, "w" if e < 3 else "W", S["old"], S["bad"]))]
        O = panels(w, us, ys, lambda q, j: None if P[q] in "SL" or j < 2 and q in arch or j == 0 and q in sh else mat(q, j), H, seam=S["seam"], seed=i * 5 + ord(face), seen=2); L = [g.span() for g in re.finditer("L+", P)]; LX[face] = sorted((x0 + a * 10, x0 + b * 10) if face == "f" else (x1 - b * 10, x1 - a * 10) for a, b in L)
        for a, b in L: loggia(w, us[a:b + 1], ys, inn, out, S["ck"], S["m"], lambda q, j: [(us[a + q] + 2.2, us[a + q] + 7.8, ys[j], ys[j] + 9, R1.choice(("w3a", "wtall", "woldb", "w3b")))] if KD[a + q, j][0] != "glaz" else [(us[a + q] + 2.5, us[a + q] + 7.5, ys[j], ys[j] + 8, None)], lambda q, j: KD[a + q, j])
        for q in range(N):
            c = us[q] + 5
            if P[q] == "S": panels(w, us[q:q + 2], srows(ys), S["acc"] if i in (1, 2) else S["m"], swin(ys, c, pic="wstair"), seam=S["seam"], seed=q, seen=2, rev="c_silver"); O[0].append((c - 2.5, c + 2.5, 1, 9, None)); porch(w, c, 1, S["porch"], col=S["ck"], W=4.7, g=1 if q < 7 else -1)
            if P[q] in "wW" and R1.random() < .4: ac(w, c + R1.choice((-3.9, 3.9)), ys[R1.randrange(2, 9)] + .3)
        if sh: O[0] += shop(w, us[6], us[8], 1, S["shop"], "shop1", S["acc"])
        e = 0
        for a, b in sorted(L + ([(6, 8)] if arch else [])) + [(N, N)]: lining(w, max(2, us[e]), min(us[a], 138), ys, O); e = b
        arch and lining(w, us[6], us[8], ys[2:], O, seen=0)
        for c in back: porch(w, us[c] + 5, 1, 0, W=4)
        stop = sorted([(us[q], us[q + 1]) for q in range(N) if P[q] == "S" or q in back] + [(us[a], us[b]) for a, b in L] + ([(us[6], us[8])] if arch or sh else [])) + [(140, 140)]; e = 0
        for a, b in stop: a > e and w.box(e, a, 0, 2.6, 0, .35, S["pl"], vox=False, skip="bdlr"); w.fill(e, a, 0, 1, -2, 0, 3); e = b
        for q in range(N): P[q] in "wW" and q not in back | sh | arch and w.box(us[q] + 4, us[q] + 6, .6, 1.9, .2, .42, "c_black", vox=False, skip="lrudb")
    L = z1 - z0
    for face in "lr":  # торцы глухие
        w = Side(k, face, x0, x1, z0, z1); u4 = [0, 10.5, 21, 31.5, 42]
        O = panels(w, u4, ys, lambda q, j: S["acc"] if {"stripe": q in (1, 2), "wave": (j + (q if face == "r" else 3 - q)) % 5 in (0, 1), "blocks": (q + j) % 3 == 0 or j < 2}.get(ends, False) else S["m"], lambda q, j: [], seam=S["seam"], seed=ord(face) + i); lining(w, 2, 40, ys, O, seen=0); w.box(0, L, 0, 2.6, 0, .35, S["pl"], vox=False, skip="bdlr"); w.fill(0, L, 0, 1, -2, 0, 3)
        if ends == "mural": mural(w, L, ys[0], top)
        elif i == 0: w.pic(4, 14, 3.4, 8.4, .1, "tag2" if face == "l" else "tag4", .95)
    flats(k, x0, x1, z0, z1, ys, X_, sx, RF, LX["f"], LX["b"], arch=(x0 + 60, x0 + 80) if arch else None, inn=inn)
    if arch:  # проезд под домом
        for a, b, s in ((x0 + 60, x0 + 62, 1), (x0 + 78, x0 + 80, -1)): k.box(((a + b) / 2, 11.5, (z0 + z1) / 2), (2, 23, L), S["acc"], skip="ud", t=1.); x = b if s > 0 else a; k.box((x + s * .3, 1.4, (z0 + z1) / 2), (.6, 2.8, L - 1), "c_yellow", vox=False, skip="d" + ("l" if s > 0 else "r")); k.box((x + s * .5, 17, 27), (1, .6, 2.4), "lampY", vox=False, skip="l" if s > 0 else "r")
        for z, s in ((z0, -1), (z1, 1)): k.box((x0 + 70, 23.4, z + s * .5), (19, 1.6, 1), "cnc", vox=False, skip="b" if s > 0 else "f")
    r = random.Random(i)
    for n in range(4): furn(k, X_[n] + (14 if arch and n == 2 else 6), 15, 1, "bed", r.choice(("inb", "stt", "ing"))); arch and n == 1 or furn(k, X_[n + 1] - 9, 14, 12, r.choice(("sofa", "table", "kit")), r.choice(("c_brown", "c_navy", "c_green")))
    [k.pic("door3", [(b - .06, y, 45), (b - .06, y, 39), (b - .06, y + 8, 39), (b - .06, y + 8, 45)], (-1, 0, 0)) for a, b in sx for y in ys[:3]]
    # крыша: парапет, машинные отделения лифтов, шахты, антенны
    rim(k, x0, x1, z0, z1, top, 1.5, S["m"], "c_steel")
    for n, (a, b) in enumerate(sx): n in RF and booth(k, a - 1, b + 1, 19, 38, top, 6.6, "f", S["vent"]); shaft(k, a - 7, 24, top, m=S["vent"], h=3.2, d=3); n % 2 or mast(k, a + 14, 14 + n * 9, top, 7.2, 4, n * .8)
    for n, x in enumerate((22, 58, 92, 128)): k.box((x, top + 1, 12), (6, 1.4, 3), "sheet", vox=False, skip="d"); k.log((x + 6, top, 40), (x + 6, top + 2, 40), .6, "sheet", n=6, ends="c_dark", vox=False)
    t = top + 1.5; k.mass = ([(x0, 0, z0, x0 + 62, t, z1), (x0 + 78, 0, z0, x1, t, z1), (x0 + 62, 23, z0, x0 + 78, t, z1)] if arch else [(x0, 0, z0, x1, t, z1)]) + [(sx[n][0] - 1, top, 19, sx[n][1] + 1, top + 7, 38) for n in RF]


# ---------- башня ----------
def corner(k, R_, fz, fx, ys, mb, mk, rails, r):
    """угловые лоджии башни: место R_ (x0, x1, z0, z1), fz и fx куда открыты, столб на внешнем углу"""
    xa, xb, za, zb = R_; top = ys[-1]; L, D = xb - xa, zb - za; wb = Side(k, "f", xa, xb, za - 10, za) if fz == "f" else Side(k, "b", xa, xb, zb, zb + 10); wf = Side(k, "l", xb, xb + 10, za, zb) if fx == "l" else Side(k, "r", xa - 10, xa, za, zb)
    left, near = (fz == "f") == (fx == "l"), (fz == "f") == (fx == "r"); span = lambda n, first: (2, n) if first else (0, n - 2)  # с какого конца стены внешний угол
    O = panels(wb, [0, L], ys, mb, lambda i, j: [(L / 2 - 3.2, L / 2 + 3.2, ys[j], ys[j] + 9, r.choice(("w3a", "wtall", "w3b", "woldb")))] if rails[j][0] != "glaz" else [(L / 2 - 2.5, L / 2 + 2.5, ys[j], ys[j] + 8, None)], seam=None, seed=int(xa + za), seen=1); lining(wb, *((2, L + 2) if left else (-2, L - 2)), ys, O, seen=1)
    fin(wf, 0, D, ys[0], top, -2, 0, mk, skip="lr"); lining(wf, *((2, D + 2) if near else (-2, D - 2)), ys, [], seen=0)
    f, g = Side(k, fz, *R_), Side(k, fx, *R_); fin(f, *((0, 2) if left else (L - 2, L)), ys[0], top, -2, 0, mk); hide = ("b" if fz == "f" else "f") + ("r" if fx == "l" else "l")
    for j, y in enumerate(ys[:-1]): k.box(((xa + xb) / 2, y - .4, (za + zb) / 2), (L, .8, D), "cnc", skip=hide, vox=False, t=1.); vfill(k, xa, xb, y - 1, y, za, zb, 3); rail(f, *span(L, left), y, 0, *rails[j]); rail(g, *span(D, near), y, 0, *rails[j])


V16 = [dict(m="pbw", acc="pbg", seam=("c_silver", .3), par=("pbg", "pbg", "pan"), kinds=("board", "glaz", "board", "glaz", "bars"), ck="pan", old=.3, bad=.02, low="lim", signs=("sg_food", "shop1", "sg_pharm", "shop2"), vent="fbg", ribs="pan"),
       dict(m="panw", acc="pbo", seam=("c_grey", .24), par=("pbo", "pbo", "pby"), kinds=("board", "glaz", "glaz"), ck="panw", old=.1, bad=.01, low="grr", signs=("sg_cafe", "shop3", "sg_book", "shop4"), vent="fbr", ribs="pbo"),
       dict(m="pan", acc="pbb", seam=("c_silver", .2), par=("pan", "pbb", "pan"), kinds=("glaz", "glaz", "glaz", "board"), ck="pan", old=0, bad=0, low="grn", signs=("sg_bank", "wtall", "sg_food", "shop1"), vent="stg", ribs=None)]
@model(78, 186, 66, 3)
def pan16(k, i):
    tidy(k); S = V16[i]; r = random.Random(160 + i); x0, x1, z0, z1 = 6, 72, 7, 59; xa, xb, za, zb = 19, 59, 12, 54; ys = [1 + FH * j for j in range(17)]; Y = ys[1:]; top = ys[-1]; g = lambda R1, t: glass(R1, t, S["old"], S["bad"])
    def mat(q, j, n=4):
        if i == 0: return S["acc"] if 0 < q < n - 1 and j % 5 != 4 else S["m"]
        if i == 1: return S["acc"] if j < 2 or j == 14 or q in (0, n - 1) and j % 7 == 6 else S["m"]
        return S["acc"] if random.Random(q * 31 + j * 7 + n).random() < (j - 1) / 15 else S["m"]
    rl = lambda s: [(random.Random(s + j * 5).choice(S["kinds"]), S["par"][(j + s) % len(S["par"])], random.Random(s * 3 + j).choice(("wbalc", "wbalcb", "w3a", "wbalc"))) for j in range(15)]
    # жилые этажи
    for face in "fblr":
        fb = face in "fb"; w = Side(k, face, *((xa, xb, z0, z1) if fb else (x0, x1, za, zb))); P = {"f": "WwwW", "b": "wTTw"}.get(face, "wWw"); N = len(P); pw = w.L / N; us = [pw * q for q in range(N + 1)]; R1 = random.Random(ord(face) + i * 9)
        O = panels(w, us, Y, lambda q, j: None if P[q] == "T" else mat(q, j, N), lambda q, j: [(us[q] + pw / 2 - (3.5 if P[q] == "W" else 2.6), us[q] + pw / 2 + (3.5 if P[q] == "W" else 2.6), Y[j] + 3, Y[j] + 9, g(R1, P[q]))], seam=S["seam"], seed=ord(face) + i, seen=1)
        if face == "b": loggia(w, [10, 30], Y, 3, 1, S["ck"], S["m"], lambda q, j: [(17.5, 22.5, Y[j], Y[j] + 8, None)], lambda q, j: ("bars", "c_dark") if j % 5 == 2 else ("board", S["ck"]), base=12); lining(w, 2, 10, Y, O, seen=1); lining(w, 30, 38, Y, O, seen=1)
        else: lining(w, 2, w.L - 2, Y, O, seen=1)
        for q in range(N): P[q] != "T" and [ac(w, us[q] + pw / 2 + R1.choice((-2., 2.)), Y[j] + .3) for j in range(1, 15) if R1.random() < .07]
        if S["ribs"] and (face == "f" or i): [fin(w, u - .5, u + .5, 12, top, 0, 1, S["ribs"]) for u in us[1:-1]]
    for n, (R_, fz, fx) in enumerate((((x0, xa, zb, z1), "f", "l"), ((xb, x1, zb, z1), "f", "r"), ((x0, xa, z0, za), "b", "l"), ((xb, x1, z0, za), "b", "r"))): corner(k, R_, fz, fx, Y, S["m"], S["ck"], rl(n * 11 + i), random.Random(n + i))
    # первый этаж: магазины, вход в дом, хозяйственный вход сзади
    lo = ys[:2]
    for face in "fblr":
        w = Side(k, face, x0, x1, z0, z1); L = w.L
        if face == "f":
            a, b, c = 22, 44, 33; O = panels(w, [a, b], lo, S["low"], lambda q, j: [(a + 1.2, c - 3.2, 2.4, 9, "wbalcb"), (c - 2.5, c + 2.5, 1, 9, None), (c + 3.2, b - 1.2, 2.4, 9, "wbalcb")], seam=None, rev="c_dark"); O[0] += shop(w, 0, a, 1, S["signs"][0], S["signs"][1], S["low"], 1, "c_dark") + shop(w, b, L, 1, S["signs"][2], S["signs"][3], S["low"], 2, "c_dark"); porch(w, c, 1, 2 if i else 1, col=S["ck"], W=6)
        elif face == "b": us = [0, 13, 26, 40, 53, 66]; O = panels(w, us, lo, S["low"], lambda q, j: [(us[q] + 4, us[q] + 9, 1, 9, None)] if q == 1 else [(us[q] + 2, us[q] + 12, 1, 9, "gate")] if q == 3 else [(us[q] + 3.5, us[q] + 9.5, 4, 9, g(r, "w"))], seam=None, rev="c_grey"); porch(w, 19.5, 1, 0, W=4.5); w.box(41, 53, 0, 1, 0, 3, "cnc", skip="bd")
        else: us = [0, 17.3, 34.7, 52]; O = panels(w, us, lo, S["low"], lambda q, j: [(us[q] + 2, us[q] + 15.3, 2.4, 9, S["signs"][1 if face == "l" else 3])], seam=None, rev="c_dark"); [w.box(us[q] + 3, us[q] + 14.3, 9.4, 10.6, .1, .5, S["par"][0], vox=False, skip="b") for q in range(3)]
        lining(w, 2, L - 2, lo, O); w.fill(0, L, 0, 1, -2, 0, 3); w.box(0, L, 0, 1.2, 0, .25, "cnd", vox=False, skip="bdlr"); w.box(-2.4 if face in "fb" else 0, L + 2.4 if face in "fb" else L, 11.1, 12.1, 0, 2.4, "cnc", skip="b" + ("" if face in "fb" else "lr"), vox=False); w.fill(0, L, 11, 12, 0, 2, 3)
    # внутри: лестница, лифты, коридор, квартиры
    sa, sb = 29, 39
    for j, y in enumerate(ys):
        T = j == 16
        if not j: Q = [(8, 70, 9, 32), (8, 70, 32, 57)]
        elif T: Q = [(x0, x1, z0, 20), (x0, x1, 32, z1), (x0, sa, 20, 32), (sb, x1, 20, 32)]
        else: Q = [(8, 70, 14, 20), (8, 70, 32, 52), (8, sa, 20, 32), (sb, 70, 20, 32), (21, 57, 52, 57), (21, 29, 9, 14), (49, 57, 9, 14), (29, 49, 12, 14)] if j > 1 else [(8, 70, 9, 20), (8, 70, 32, 57), (8, sa, 20, 32), (sb, 70, 20, 32)]
        slab(k, Q, y, "roof" if T else "slabs" if j < 2 else "c_wood", sv=.4 if T else .25)
        if T: break
        t = y + 11; c = ("iny", "inb", "inw", "inp"); iw(k, "z", sa - 1, 20, 33, y, t, (), c[j % 4], "ing"); iw(k, "z", sb, 20, 33, y, t, (), "ing", "inw"); iw(k, "z", 50, 20, 33, y, t, (), "inw", c[(j + 1) % 4]); j and iw(k, "x", 20, sb + 1, 50, y, t, (), "ing", "inw")
        k.face("cnc", [(sa, y - 1, 20), (sb, y - 1, 20), (sb, y, 20), (sa, y, 20)], np.array((0, 0, 1.)), .85) if j else 0; [k.pic("door3", [(q + 2.2, y, 19.94), (q - 2.2, y, 19.94), (q - 2.2, y + 7.4, 19.94), (q + 2.2, y + 7.4, 19.94)], (0, 0, -1)) for q in (42.6, 47.4)] if j else [k.pic("door3", [(49.94, y, q - 2.2), (49.94, y, q + 2.2), (49.94, y + 7.4, q + 2.2), (49.94, y + 7.4, q - 2.2)], (-1, 0, 0)) for q in (23.6, 28.6)]
        iw(k, "x", 32, 8, 70, y, t, [(12, 17), (60, 65)] if j else [(16, 21), (42, 47), (60, 65)], c[(j + 2) % 4], c[(j + 3) % 4], jamb=j < 2)
        if j == 1 or j % 3 == 0 < j: iw(k, "z", 18, 14, 32, y, t, [(15, 20)], c[(j + 1) % 4], "ing", jamb=j < 2); iw(k, "z", 59, 14, 32, y, t, [(15, 20)], "ing", c[j % 4], jamb=j < 2)
        if j: iw(k, "z", 39, 33, 57, y, t, (), c[(j + 3) % 4], c[(j + 1) % 4])
        else: [iw(k, "z", q, 33, 57, y, t, (), "inw") for q in (27, 50)]
    stair(k, sa, sb, 20, 1, ys)
    [furn(k, x, z, 1, q, c) for x, z, q, c in ((14, 38, "robe", 0), (20, 38, "robe", 0), (13, 46, "kit", 0), (60, 38, "robe", 0), (66, 38, "robe", 0), (62, 46, "kit", 0), (34, 36, "sofa", "c_navy"))]; furn(k, 14, 42, 12, "bed", "stt"); furn(k, 60, 40, 12, "sofa", "c_green"); furn(k, 32, 40, 12, "table")
    # крыша: техэтаж, вентблоки, антенны
    rim(k, x0, x1, z0, z1, top, 1.6, S["m"], "c_steel"); a, b, c, d, h = 17, 61, 16, 48, 7
    for s in "fblr":
        w = Side(k, s, a, b, c, d); L = w.L; n = 4 if s in "fb" else 3; us = [L * q / n for q in range(n + 1)]; m = lambda q: (us[q] + us[q + 1]) / 2; O = panels(w, us, [top, top + h], S["acc"], lambda q, j: [(m(q) - 2.5, m(q) + 2.5, top, top + 6, None)] if s in "fb" and q == 1 else [(m(q) - 1.8, m(q) + 1.8, top + 2.6, top + 5, "vent")], seam=None, rev="c_grey"); lining(w, 2, L - 2, [top, top + h], O); s in "fb" and leaf(w, m(1) + 2.6, top, h=6)
    slab(k, [(a, b, c, 32), (a, b, 32, d)], top + h, "roof", sv=.25); rim(k, a - .4, b + .4, c - .4, d + .4, top + h, .6, S["m"], "c_steel"); V = [(11.5, 23), (66.5, 23), (11.5, 43), (66.5, 43)]
    for x, z in V: shaft(k, x, z, top, w=5, d=8, h=7.6, m=S["vent"], gap=True); [k.pic("vent", [(x + e * 2.56, top + 3, z + e * 1.8), (x + e * 2.56, top + 3, z - e * 1.8), (x + e * 2.56, top + 6.4, z - e * 1.8), (x + e * 2.56, top + 6.4, z + e * 1.8)], (e, 0, 0)) for e in (-1, 1)]
    q = top + h; [shaft(k, x, z, q, w=7, d=3, h=1.7, m=S["vent"], gap=False) for x, z in ((26, 24), (50, 40))]; k.box((44, q + 1, 22), (6, 2, 5), "c_silver", vox=False, skip="d"); k.log((44, q + 2, 22), (44, q + 2.3, 22), 1.9, "c_dark", n=10, vox=False)
    mast(k, 24, 11.5, top, 9.8, 4, .4); mast(k, 53, 54, top, 9.8, 4, 1.2); mast(k, 34, 44, q, 3.4, 2, .2)
    for x, z in ((18.5, 50.5), (59.5, 13.5)):  # вышка связи
        k.beam((x, top, z), (x, top + 10, z), .4, .4, "c_silver", vox=False, skip="lr"); [k.box((x + .7 * math.cos(e), top + 8, z + .7 * math.sin(e)), (.7, 3.4, .5), "c_white", vox=False, skip="d") for e in (.5, 2.6, 4.7)]; k.box((x, top + 10.2, z), (.4, .4, .4), "lampR", vox=False, skip="d")
    dish(k, (30, q + 1.6, 45), (.3, .5, 1), 1.6); dish(k, (40, top + 2.6, 56), (-.2, .4, 1), 1.5)
    k.mass = [(x0, 0, z0, x1, top + 1.6, z1), (a, top, c, b, top + h + .6, d)] + [(x - 2.5, top, z - 4, x + 2.5, top + 8.8, z + 4) for x, z in V]
