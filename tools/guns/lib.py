"""Общие детали оружия поверх gk.py. View переводит точку бокового снимка в (Y, Z): x0, y0 точка на оси ствола, S сотен мм в пикселе."""
class View:
    def __init__(s, x0, y0, S, left=False, slope=0.0):
        s.x0, s.y0, s.S, s.k = x0, y0, S, 1 if left else -1; a = math.atan(slope); s.c, s.s = math.cos(a), math.sin(a)
    def P(s, x, y):
        x, y = x - s.x0, y - s.y0; return (s.k * (x * s.c + y * s.s) * s.S, (x * s.s - y * s.c) * s.S)
    def X(s, x): return s.k * (x - s.x0) / s.c * s.S  # Y для точки на оси
    def pts(s, a): return [s.P(*q) for q in a]
    def side(s, g, p, a, x, t, **k): return prism(g, p, s.pts(a), t, x0=x, **k)
    def both(s, g, p, a, x, t, **k): return [s.side(g, p, a, q, t, **k) for q in (-x, x)]
    def lathe(s, g, p, prof, z=0, x=0, n=28, **k): return lathe(g, p, [(s.X(a), r) for a, r in prof], z, x, n, **k)
    def tube(s, g, p, a, r, x=0, n=10): return tube(g, p, [((q[2] if len(q) > 2 else x), *s.P(q[0], q[1])) for q in a], r, n)
    def cyl(s, g, p, x, y, a, b, r, **k): return cyl(g, p, (a, *s.P(x, y)), (b, *s.P(x, y)), r, **k)


def rail(g, y0, y1, z, p="gun", up=0, x=0.0, step=.1):
    """Планка 21 мм от y0 до y1. up: 0 вверх, 90 вбок −X, 180 вниз, 270 вбок +X; (x, z) подошва."""
    a = math.radians(up); u = V((-math.sin(a), 0, math.cos(a))); R = RY(-up); y0, y1 = sorted((y0, y1)); c = V((x, (y0 + y1) / 2, z))
    box(g, p, c + u * .025, (.158, y1 - y0, .05), R, 0); n = int((y1 - y0) / step)
    for i in range(n): box(g, p, V((x, y0 + (i + .5) * (y1 - y0) / n, z)) + u * .067, (.212, .054, .036), R, .007)


def rr(w, z0, z1, r, n=4, x0=0.0):
    r = min(r, w * .95, (z1 - z0) * .48); o = []
    for cx, cz, a0 in ((w - r, z1 - r, 0), (-w + r, z1 - r, 90), (-w + r, z0 + r, 180), (w - r, z0 + r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); o.append((x0 + cx + r * math.cos(a), cz + r * math.sin(a)))
    return o


def slots(g, y0, y1, r, k=6, w=.022, z=0, x=0, p="hole", a0=0):
    """Продольные прорези по кругу (пламегаситель)."""
    for i in range(k): a = a0 + 2 * pi * i / k; box(g, p, (x + math.sin(a) * r, (y0 + y1) / 2, z + math.cos(a) * r), (w * 2, abs(y1 - y0), .012), RY(math.degrees(a)), 0)


def bore(g, y, r, z=0, x=0): cyl(g, "hole", (x, y - .004, z), (x, y + .3, z), r, n=20, bevel=0)


def ribs(g, p, a, b, n, x, s, r=None):
    """n полосок между точками a и b (Y, Z) на боку x, размер s=(dx, dy, dz)."""
    for i in range(n): q = V(a).lerp(V(b), i / max(1, n - 1)); box(g, p, (x, q.x, q.y), s, r, 0)


def magazine(g, p, v, A, B, w, ribsAt=(), base=None, pb="gun", rp=None):
    """Магазин между задним краем A и передним B (точки снимка), рёбра по долям ширины."""
    prism(g, p, v.pts(A) + v.pts(B)[::-1], w, bevel=.02, seg=2)
    for sx in (-1, 1):
        for f0, f1 in ribsAt:
            a = [tuple(V(q).lerp(V(e), f0)) for q, e in zip(A, B)]; b = [tuple(V(q).lerp(V(e), f1)) for q, e in zip(A, B)]; prism(g, rp or p, v.pts(a) + v.pts(b)[::-1], .011, x0=sx * (w + .006), bevel=.006, seg=1)
    if base: prism(g, pb, v.pts(base), w + .012, bevel=.012)


def scope(g, z, y0, y1, r=.15, ro=.26, re=.21, x=0.0, p="gun", o=.28, e=.25, turret=None):
    """Прицел: y0 перед (объектив), y1 зад (окуляр)."""
    L = y1 - y0; prof = [(y0, ro - .02), (y0 + .02, ro), (y0 + L * o * .8, ro), (y0 + L * o, r), (y1 - L * e, r), (y1 - L * e * .82, re), (y1 - .03, re), (y1, re - .02)]
    lathe(g, p, prof, z, x, 32); cyl(g, "lens", (x, y0 - .003, z), (x, y0 + .02, z), ro - .04, n=28, bevel=0); cyl(g, "lens", (x, y1 - .02, z), (x, y1 + .003, z), re - .045, n=24, bevel=0)
    for q in (.04, .1): lathe(g, p, [(y0 + q, ro), (y0 + q + .01, ro + .012), (y0 + q + .035, ro + .012), (y0 + q + .045, ro)], z, x, 28)
    t = turret or (y0 + L * .52); box(g, p, (x, t, z), (r * 2.15, .3, r * 2.15), None, .03, 2)
    cyl(g, p, (x, t, z), (x, t, z + r + .16), .1, n=20, bevel=.012); cyl(g, p, (x, t, z), (x - r - .15, t, z), .1, n=20, bevel=.012)
    for k in range(10): a = 2 * pi * k / 10; box(g, p, (x + math.sin(a) * .1, t + math.cos(a) * .1, z + r + .11), (.02, .02, .07), None, 0)


def legs(g, y0, y1, z0, z1, p="gun", w=.12, sp=.05, r=.045):
    """Сошки сложенные: от шарнира y0 до лап y1."""
    box(g, p, (0, y0, z0), (w * 2 + .1, .16, .12), None, .02)
    for sx in (-1, 1): tube(g, p, [(sx * w, y0, z0), (sx * (w + sp * .5), (y0 + y1) / 2, (z0 + z1) / 2), (sx * (w + sp), y1, z1)], [r, r, r * .8], 10); box(g, p, (sx * (w + sp), y1, z1 - .02), (.1, .14, .05), None, .012)


def fase(o, w, seg=2, sharp=40):
    """Фаска после вырезов: только наружные рёбра, без самопересечений."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts, edges=bm.edges)
    e = [q for q in bm.edges if q.is_manifold and q.calc_face_angle(0) > math.radians(sharp)]; bmesh.ops.bevel(bm, geom=e, offset=w, offset_type="OFFSET", segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(32)); return o


def crv(P, closed=True, sharp=58, n=4):
    """Плавная кривая через точки: пологие повороты скругляются, острые углы остаются."""
    P = [V(p) for p in P]; N_ = len(P); D = []
    for i in range(N_):
        a, b = (P[i] - P[i - 1]) if closed or i else None, (P[(i + 1) % N_] - P[i]) if closed or i < N_ - 1 else None
        D.append((a.normalized() if a else None, b.normalized() if b else None))
    ok = [d[0] is not None and d[1] is not None and d[0].angle(d[1], 0) < math.radians(sharp) for d in D]; o = []
    for i in range(N_ if closed else N_ - 1):
        j = (i + 1) % N_; p, q = P[i], P[j]; L = (q - p).length; u = (q - p).normalized()
        a = (D[i][0] + D[i][1]).normalized() if ok[i] else u; b = (D[j][0] + D[j][1]).normalized() if ok[j] else u; o.append(p)
        if max(a.angle(u, 0), b.angle(u, 0)) < math.radians(3): continue
        for k in range(1, n): t = k / n; o.append(p * (2 * t ** 3 - 3 * t * t + 1) + q * (3 * t * t - 2 * t ** 3) + a * L * (t ** 3 - 2 * t * t + t) + b * L * (t ** 3 - t * t))
    return [tuple(q) for q in (o if closed else o + [P[-1]])]


_prism, _tube = prism, tube
def prism(g, p, pts, hw, x0=0.0, bevel=.03, seg=2, taper=None, smooth=None):
    if smooth or smooth is None and (p in ("polyd", "plum", "wood", "rubber", "chk", "chkp") and bevel >= .045 or p == "hole" and len(pts) >= 8): pts = crv(pts)
    return _prism(g, p, pts, hw, x0, bevel, seg, taper)
def tube(g, p, pts, r, n=12):
    if len(pts) >= 4 and not isinstance(r, (list, tuple)): pts = crv(pts, False, 100, 4)
    elif len(pts) >= 4 and isinstance(r, (list, tuple)): q = crv([(*V(a), b) for a, b in zip(pts, r)], False, 100, 3) if False else None
    return _tube(g, p, pts, r, n)


def loop(g, p, x, y0, y1, z0, z1, r=.05, t=.012, n=4):
    """Выдавленная рамка на боку: скруглённый прямоугольник из тонкого валика."""
    a = rr((y1 - y0) / 2, z0, z1, r, n, (y0 + y1) / 2); return _tube(g, p, [(x, *q) for q in a] + [(x, *a[0]), (x, *a[1])], t, 6)


def patron(g, x, y, z, r, L, c, up=None):
    """Патрон вдоль ствола: y донышко, L гильза, c пуля."""
    lathe(g, "brass", [(y, r * .92), (y - .006, r), (y - .012, r), (y - .016, r * .86), (y - .026, r * .96), (y - L * .76, r * .9), (y - L * .88, r * .66), (y - L, r * .64)], z, x, 14); lathe(g, "copper", [(y - L + .01, r * .6), (y - L - c * .4, r * .58), (y - L - c * .8, r * .34), (y - L - c, r * .08)], z, x, 12)


def belt(g, path, y, r, L, c, n):
    """Лента патронов по пути (x, z) со звеньями."""
    Q = [V((a, b)) for a, b in crv(path, False, 100, 6)]; S_ = [0]
    for a, b in zip(Q, Q[1:]): S_.append(S_[-1] + (b - a).length)
    for i in range(n):
        s = S_[-1] * i / (n - 1); k = next(j for j in range(1, len(S_)) if S_[j] >= s - 1e-6); q = Q[k - 1].lerp(Q[k], (s - S_[k - 1]) / max(1e-6, S_[k] - S_[k - 1])); patron(g, q.x, y, q.y, r, L, c)
        for f in (.3, .52): lathe(g, "gun", [(y - L * f, r * 1.0), (y - L * f - .01, r * 1.12), (y - L * f - .07, r * 1.12), (y - L * f - .08, r)], q.y, q.x, 14)
        if i: box(g, "gun", ((q.x + w.x) / 2, y - L * .45, (q.y + w.y) / 2), (.03, .12, .03), None, 0)
        w = q


def aside(g, n, deg=78):
    """Детали группы g, начиная с номера n, повернуть вокруг ствола на правый бок: ручка для переноски не загораживает прицел."""
    from mathutils import Matrix
    M = Matrix.Rotation(-math.radians(deg), 4, "Y")
    for o in list(PARTS[g])[n:]: o.matrix_world = M @ o.matrix_world; o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)


def groove(g, y0, y1, zf, w=.066, x=0.0):
    """Сквозной вырез целика: в деталях группы g между y0 и y1 всё выше zf вынуто на ширину w. Через него и целятся."""
    for o in list(PARTS[g]): cut(o, box("t", "hole", (x, (y0 + y1) / 2, zf + .3), (w, abs(y1 - y0), .6), None, 0))


def irons(g, yr, yf, zr, h=.3, p="gun", r=.034):
    """Откидные прицелы на планке: целик колечком у yr, мушка у yf, планка на высоте zr. Линия прицела на zr + h."""
    z = zr + h; box(g, p, (0, yr, zr + .03), (.2, .22, .08), None, .014, 2); prism(g, p, [(yr - .06, zr + .03), (yr + .06, zr + .03), (yr + .035, z - .05), (yr - .035, z - .05)], .06, bevel=.01)
    cut(cyl(g, p, (0, yr - .03, z), (0, yr + .03, z), .1, n=26, bevel=.008), cyl("t", "hole", (0, yr - .2, z), (0, yr + .2, z), r, n=18, bevel=0)); cyl(g, p, (-.13, yr, zr + .06), (.13, yr, zr + .06), .035, n=12)
    box(g, p, (0, yf, zr + .03), (.22, .22, .08), None, .014, 2); cyl(g, p, (0, yf, zr), (0, yf, z), .014, n=10, bevel=.002); prism(g, p, [(yf - .05, zr + .03), (yf + .05, zr + .03), (yf + .025, z - .07), (yf - .025, z - .07)], .045, bevel=.008)
    for sx in (-1, 1): prism(g, p, [(yf - .06, zr + .05), (yf + .06, zr + .05), (yf + .05, z + .02), (yf + .02, z + .06), (yf - .02, z + .06), (yf - .05, z + .02)], .014, x0=sx * .095, bevel=.006, seg=1)


def spusk(v, a, r=.036, g="trigger", p="steel"):
    """Спусковой крючок: четыре точки снимка сверху вниз."""
    v.tube(g, p, a, [r, r * .92, r * .8, r * .55], 0, 12)


def skoba(b, v, a, w=.13, r=.022, p="gun"):
    """Скоба: лента шириной w по точкам снимка."""
    q = crv([v.P(*k) for k in a], False, 100, 4); n = []
    for i, k in enumerate(q): d = (V(q[min(i + 1, len(q) - 1)]) - V(q[max(i - 1, 0)])).normalized(); n.append((k[0] - d.y * r, k[1] + d.x * r))
    m = [(2 * k[0] - e[0], 2 * k[1] - e[1]) for k, e in zip(q, n)]; _prism(b, p, n + m[::-1], w / 2, 0, .008, 1)
