"""Форма бойцов поверх tools/guns/gk.py. Единица = 1 стад. Лицо смотрит в −Y, верх +Z, правая рука бойца в −X.
Каждая деталь лепится вокруг середины своей части тела (стандартный блочный боец Roblox), правая рука и нога годятся и для левых."""
# середина части тела в обычной стойке и размер самой части
BODY = {"head": ((0, 0, 1.674), (1.16, 1.16, 1.18)), "chest": ((0, 0, .25), (1.943, 1.004, 1.698)), "belt": ((0, 0, -.8), (1.99, 1.004, .4)), "uarm": ((-1.472, 0, .428), (1, 1, 1.242)), "larm": ((-1.472, 0, -.202), (1, 1, 1.118)),
        "hand": ((-1.472, 0, -.865), (.984, 1.028, .316)), "uleg": ((-.498, 0, -1.471), (.993, .973, 1.363)), "lleg": ((-.498, 0, -2.334), (.993, .973, 1.301)), "foot": ((-.498, 0, -3.036), (1.009, 1.001, .312))}
# для запекания части разнесены, чтобы не затеняли друг друга. top и low: два листа картинок
SHEET = {"top": {"head": (0, 0, 4), "chest": (0, 0, 0), "belt": (0, 0, -3)}, "low": {"uarm": (0, 0, 4), "larm": (4, 0, 4), "hand": (8, 0, 4), "uleg": (0, 0, 0), "lleg": (4, 0, 0), "foot": (8, 0, 0)}}
CAMO = {
 "les": [(48, 54, 36), (82, 92, 56), (104, 84, 56), (146, 140, 100)], "pesok": [(140, 112, 76), (186, 156, 112), (208, 184, 142), (168, 136, 92)],
 "sneg": [(150, 158, 166), (216, 220, 224), (238, 240, 242), (190, 197, 204)], "gorod": [(50, 53, 58), (94, 99, 105), (128, 133, 138), (160, 164, 168)],
}
PAL.update({
 "camo": ((222, 222, 222), .92, 0, (255, 255, 255), .12), "camoh": ((226, 226, 226), .86, 0, (255, 255, 255), .2),
 "gear": ((78, 84, 60), .9, 0, (112, 118, 90), .35), "geard": ((56, 61, 43), .92, 0, (92, 98, 72), .35), "web": ((66, 71, 50), .94, 0, (104, 110, 82), .3), "boot": ((66, 54, 42), .62, 0, (112, 96, 78), .45), "sole": ((26, 25, 24), .9, 0, (52, 50, 48), .4),
 "pad": ((46, 47, 48), .62, 0, (96, 98, 100), .5), "clip": ((34, 35, 36), .46, 0, (84, 86, 88), .5), "visor": ((18, 22, 28), .08, .3, (40, 46, 54), .1), "grass": ((78, 92, 44), .9, 0, (120, 134, 70), .3), "grassd": ((46, 58, 30), .92, 0, (80, 92, 52), .3), "burlap": ((122, 102, 68), .95, 0, (160, 140, 102), .3), "twig": ((74, 58, 40), .9, 0, (110, 92, 70), .3),
 "scarf": ((62, 70, 44), .95, 0, (92, 100, 70), .3), "blk": ((34, 35, 38), .88, 0, (64, 66, 70), .35), "arm": ((92, 98, 88), .5, .25, (176, 178, 170), .8), "armd": ((56, 60, 56), .55, .25, (130, 134, 128), .8), "acc": ((206, 118, 30), .5, .1, (240, 180, 110), .6), "glow": ((255, 186, 62), .3, 0, (255, 220, 150), 0), "white1": ((206, 208, 206), .42, .05, (240, 240, 238), .5), "white2": ((150, 154, 158), .5, .1, (200, 204, 206), .6), "gold": ((206, 136, 40), .1, .7, (240, 190, 110), .2), "skinm": ((236, 180, 142), .6, 0, (240, 190, 150), 0),
})
HIDE = False  # лицо закрыто шлемом
PIX = .085  # сторона пятнышка цифрового камуфляжа
COL = {"camo": CAMO["les"], "camoh": CAMO["les"]}
_n0 = nodes
def nodes():
    _n0()
    for n, q in NET.items():
        if n not in COL: continue
        N, L = q["t"].nodes, q["t"].links; tc = N.new("ShaderNodeTexCoord"); sn = N.new("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (PIX,) * 3; ad = N.new("ShaderNodeVectorMath"); ad.operation = "ADD"; ad.inputs[1].default_value = (.0131, .0117, .0143); L.new(tc.outputs["Object"], ad.inputs[0]); L.new(ad.outputs[0], sn.inputs[0])
        cur = None; lin = lambda c: [(x / 255) ** 2.2 for x in c] + [1]; C = COL[n]
        for k, (sc, off, lim) in enumerate(((.95, 0, 0), (1.25, 7.3, .53), (1.5, 21.7, .585), (1.9, 41.1, .62))):
            if k == 0: rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = lin(C[1]); cur = rgb.outputs[0]; continue
            mv = N.new("ShaderNodeVectorMath"); mv.operation = "ADD"; mv.inputs[1].default_value = (off, off * .7, -off); L.new(sn.outputs[0], mv.inputs[0]); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = sc; ns.inputs["Detail"].default_value = 2.4; ns.inputs["Roughness"].default_value = .62; L.new(mv.outputs[0], ns.inputs["Vector"])
            gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = lim; L.new(ns.outputs[0], gt.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(gt.outputs[0], mx.inputs[0]); L.new(cur, mx.inputs[6]); mx.inputs[7].default_value = lin(C[(0, 2, 0, 3)[k]] if k != 3 else C[3]); cur = mx.outputs[2]
        ml = N.new("ShaderNodeMix"); ml.data_type = "RGBA"; ml.blend_type = "MULTIPLY"; ml.inputs[0].default_value = 1; L.new(q["col"], ml.inputs[6]); L.new(cur, ml.inputs[7]); q["col"] = ml.outputs[2]


def okt(w, d, c, k=1.0):
    """Сечение: прямоугольник 2w на 2d со срезанными углами c."""
    w, d, c = w * k, d * k, c * k; return [(-w, -d + c), (-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c)]
def tub(g, p, rings, bevel=.02, seg=2, at=(0, 0), sharp=24):
    """Брусок по высоте: rings = [(z, полуширина, полуглубина, срез[, сдвиг x, сдвиг y])…] сверху вниз или снизу вверх."""
    bm = bmesh.new(); R = []
    for r in rings: z, w, d, c = r[:4]; ox, oy = (*r[4:], 0, 0)[:2]; R.append([bm.verts.new((x + ox + at[0], y + oy + at[1], z)) for x, y in okt(w, d, c)])
    for a, b in zip(R, R[1:]): [bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i])) for i in range(8)]
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return done(bm, g, p, bevel, seg, sharp)
def sq(a, e): return math.copysign(abs(math.cos(a)) ** e, math.cos(a)), math.copysign(abs(math.sin(a)) ** e, math.sin(a))
def dome(g, p, hw, hd, top, low, z0=.12, e=.72, n=48, m=16, thick=.07, pw=2.5, oy=0.0, flare=0.0, sharp=36):
    """Каска: low(угол) нижний край (угол 0 вправо −X… см. A: −90 это лицо), толщина thick. e: 1 круглая, меньше квадратнее."""
    bm = bmesh.new(); O = []; I = []
    for j in range(m + 1):
        s = math.sin(j / m * pi / 2) if j < m else 1; ro, ri = [], []
        for i in range(n):
            a = 2 * pi * i / n; cx, cy = sq(a, e); zl = low(math.degrees(a) % 360); z = zl + (top - zl) * s
            q = lambda t, W, D, T: (cx * W * t, cy * D * t + oy, T)
            t = max(0, 1 - max(0, (z - z0) / (top - z0)) ** pw) ** (1 / 2.1) if z > z0 else 1 + flare * min(1, (z0 - z) / .4) ** 2
            if j < m: ro.append(bm.verts.new(q(t, hw, hd, z))); ri.append(bm.verts.new(q(t, hw - thick, hd - thick, z - (thick * .8 if z > z0 else 0))))
        if j < m: O.append(ro); I.append(ri)
    for a, b in zip(O, O[1:]): [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
    for a, b in zip(I, I[1:]): [bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n])) for i in range(n)]
    t = bm.verts.new((0, oy, top)); [bm.faces.new((O[-1][i], O[-1][(i + 1) % n], t)) for i in range(n)]; t = bm.verts.new((0, oy, top - thick)); [bm.faces.new((I[-1][(i + 1) % n], I[-1][i], t)) for i in range(n)]
    [bm.faces.new((O[0][(i + 1) % n], O[0][i], I[0][i], I[0][(i + 1) % n])) for i in range(n)]
    return done(bm, g, p, 0, 1, sharp)
def edge(P):
    """Нижний край каски: P = [(угол, z)…], угол 270 лицо, 90 затылок, 0 и 180 уши. Между точками плавно."""
    P = sorted(P); Q = [(P[-1][0] - 360, P[-1][1])] + P + [(P[0][0] + 360, P[0][1])]
    def f(a):
        for (x0, y0), (x1, y1) in zip(Q, Q[1:]):
            if x0 <= a <= x1: t = (a - x0) / max(1e-6, x1 - x0); t = t * t * (3 - 2 * t); return y0 + (y1 - y0) * t
        return Q[-1][1]
    return f
def cuff(g, p, P, r): return tube(g, p, P, r, 8)
def band(g, p, z, w, d, c, h, t=.03, bevel=.01, at=(0, 0)): return tub(g, p, [(z - h / 2, w + t, d + t, c + t * .4), (z + h / 2, w + t, d + t, c + t * .4)], bevel, 1, at)
def buckle(g, c, s, p="clip", r=None):
    x, y, z = c; w, d, h = s; box(g, p, c, s, r, min(s) * .3, 2)
    n = (r or M()) @ V((0, -1, 0)); q = V(c) + n * (d / 2 + .001); box(g, "hole", q, (w * .5, .006, h * .16), r, 0)
def pouch(g, c, s, p="gear", pf="geard", face=1, flap=.42, clip=True, r=None):
    """Подсумок на груди (face=1 смотрит вперёд, −1 назад): коробка, клапан, лента, застёжка."""
    x, y, z = c; w, d, h = s; f = -face; box(g, p, c, s, r, min(w, d) * .16, 2); box(g, pf, (x, y + f * d * .06, z + h / 2 - h * flap / 2 + .012), (w * 1.05, d * 1.06, h * flap), r, min(w, d) * .14, 2)
    yy = y + f * (d * .59); box(g, "web", (x, yy + f * .006, z), (w * .26, .022, h * .96), r, .006); box(g, "web", (x, yy + f * .001, z - h * .38), (w * 1.02, .018, h * .09), r, .004)
    if clip: box(g, "clip", (x, yy + f * .026, z + h * .06), (w * .36, .04, h * .15), r, .012, 2); box(g, "hole", (x, yy + f * .047, z + h * .06), (w * .2, .006, h * .035), r, 0)
def molle(g, x0, x1, y, z0, z1, rows, p="web", face=1, step=.17):
    """Ряды строп с прострочкой на пластине y."""
    f = -face
    for i in range(rows):
        z = z0 + (z1 - z0) * (i + .5) / rows; box(g, p, ((x0 + x1) / 2, y + f * .01, z), (x1 - x0, .022, (z1 - z0) / rows * .5), None, .005); n = max(1, int((x1 - x0) / step))
        for k in range(1, n): box(g, "hole", (x0 + (x1 - x0) * k / n, y + f * .0215, z), (.012, .003, (z1 - z0) / rows * .5), None, 0)
def seam(g, p, pts, r=.011): return _tube(g, p, pts, r, 5)
def sleeve(g, p, L, w, d, c, z0, k=((0, 1), (.18, 1.035), (.5, 1.0), (.72, 1.045), (1, .985)), hem=True, bevel=.02):
    """Ткань на руке или ноге: брусок с мягкими складками по высоте, шов и подгиб."""
    tub(g, p, [(z0 + L * t, w * q, d * q, c) for t, q in k], bevel, 2)
    if hem: band(g, p, z0 + .05, w * k[0][1], d * k[0][1], c, .1, .022)
def boot(g, p="boot", ps="sole", w=.53, zt=.5, laces=True, high=True):
    """Ботинок: g=foot подошва и носок."""
    tub(g, p, [(-.12, w, .55, .13, 0, -.05), (.08, w, .54, .15, 0, -.04), (.17, w - .015, .5, .16, 0, 0)], .03, 2)
    tub(g, p, [(-.1, w + .012, .2, .1, 0, -.42), (.02, w + .012, .2, .13, 0, -.42), (.09, w - .06, .13, .13, 0, -.4)], .04, 3)
    tub(g, ps, [(-.175, w + .02, .6, .15, 0, -.06), (-.1, w + .03, .6, .15, 0, -.06)], .014, 1)
    for i in range(7): y = -.56 + i * .165; box(g, ps, (0, y, -.185), (w * 2 + .02, .09, .05), None, .01)
    for s in (-1, 1): box(g, "hole", (s * (w + .031), -.06, -.137), (.004, 1.05, .012), None, 0)


def stub(g, p, w, d, z0, z1): return tub(g, p, [(z0, w, d, .12), (z1, w * .96, d * .96, .12)], .03, 2)  # заход в сустав: при сгибе не видно дыры
def slab(g, p, o, y0, y1, k=.96, bevel=.03, seg=2, x0=0.0, z0=0.0, r=None):
    """Пластина: контур o в (x, z), от y0 до y1 (наружная сторона меньше в k раз)."""
    bm = bmesh.new(); A = [bm.verts.new((x, y0, z)) for x, z in o]; B = [bm.verts.new((x * k, y1, z * k)) for x, z in o]; n = len(o); bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]
    bmesh.ops.transform(bm, matrix=M.Translation((x0, 0, z0)) @ (r or M()), verts=bm.verts); return done(bm, g, p, bevel, seg, 24)
def side(g, p, o, x0, x1, k=.96, bevel=.03, seg=2, y=0.0, z=0.0):
    """То же сбоку: контур o в (y, z), от x0 до x1."""
    bm = bmesh.new(); A = [bm.verts.new((x0, a + y, b + z)) for a, b in o]; B = [bm.verts.new((x1, a * k + y, b * k + z)) for a, b in o]; n = len(o); bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]
    return done(bm, g, p, bevel, seg, 24)
def oct_(w, h, c): return [(-w, -h + c), (-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c)]
def leaf(g, p, a, b, w, bend=0.0):
    """Травинка или лоскут: длинный тонкий клин от a к b."""
    a, b = V(a), V(b); u = (b - a).normalized(); s = u.cross(V((0, 0, 1))); s = (s if s.length > .05 else V((1, 0, 0))).normalized(); o = s.cross(u); c = (a + b) / 2 + o * bend; bm = bmesh.new()
    A = [bm.verts.new(a + s * w), bm.verts.new(a - s * w), bm.verts.new(a + o * w * .5)]; C = [bm.verts.new(c + s * w * .8), bm.verts.new(c - s * w * .8), bm.verts.new(c + o * w * .4)]; t = bm.verts.new(b)
    for i in range(3): j = (i + 1) % 3; bm.faces.new((A[i], A[j], C[j], C[i])); bm.faces.new((C[i], C[j], t))
    bm.faces.new(A[::-1]); return done(bm, g, p, 0)


# ---------- тяжёлая броня: заклёпки, шланги, шарниры, окантовка, цепи ----------
MIR = ()  # какие детали правой стороны отразить для левой (имя + "l")
WORN = {}  # краска: (металл под сколами, ржавчина или грязь, сила)
MESH = {}  # краска: (цвет сетки, клетка, толщина нити)
HAZ = {}  # краска: (второй цвет, ширина косой полосы)
_n1 = nodes
def nodes():
    _n1()
    for n, q in NET.items():
        if n not in WORN and n not in HAZ and n not in MESH: continue
        N, L = q["t"].nodes, q["t"].links; tc = N.new("ShaderNodeTexCoord"); lin = lambda c: [(x / 255) ** 2.2 for x in c] + [1]
        def ma(op, a, b, cl=False):
            z = N.new("ShaderNodeMath"); z.operation = op; z.use_clamp = cl
            for i, v in enumerate((a, b)): L.new(v, z.inputs[i]) if not isinstance(v, (int, float)) else setattr(z.inputs[i], "default_value", v)
            return z.outputs[0]
        def ns(sc, scale, rot=(0, 0, 0), det=6, ro=.6):
            mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; mp.inputs["Rotation"].default_value = rot; L.new(tc.outputs["Object"], mp.inputs["Vector"]); z = N.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = sc; z.inputs["Detail"].default_value = det; z.inputs["Roughness"].default_value = ro; L.new(mp.outputs[0], z.inputs["Vector"]); return z.outputs["Fac"]
        def mix(f, a, b, bt="MIX"):
            z = N.new("ShaderNodeMix"); z.data_type = "RGBA"; z.blend_type = bt; L.new(f, z.inputs[0]) if not isinstance(f, (int, float)) else setattr(z.inputs[0], "default_value", f)
            for i, v in ((6, a), (7, b)): setattr(z.inputs[i], "default_value", v) if isinstance(v, list) else L.new(v, z.inputs[i])
            return z.outputs[2]
        c = q["col"]
        if n in HAZ:
            c2, w = HAZ[n]; sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); t = ma("ADD", ma("ADD", sp.outputs[0], sp.outputs[1]), sp.outputs[2]); c = mix(ma("GREATER_THAN", ma("FRACT", ma("DIVIDE", ma("ADD", t, 40.0), w * 2 * 1.41), 0), .5), c, lin(c2))
        if n in MESH:
            c2, w, th = MESH[n]; sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); u = ma("ADD", sp.outputs[0], sp.outputs[1]); c = mix(ns(3.2, (1, 1, 1), det=5), c, lin([x * .45 for x in q.get("rgb", PAL[n][0])]))
            for sg in ("ADD", "SUBTRACT"): f = ma("ABSOLUTE", ma("SUBTRACT", ma("FRACT", ma("DIVIDE", ma("ADD", ma(sg, sp.outputs[2], u), 40.0), w), 0), .5), 0); c = mix(ma("LESS_THAN", f, th), c, lin(c2))
        if n in WORN:
            bare, rust, k = WORN[n]; f = ns(2.6, (1, 1, 1), det=9, ro=.74)
            c = mix(ma("MULTIPLY", ma("SUBTRACT", ns(1.0, (9, 9, .7), det=4), .52), 3.2 * k, True), c, mix(.55, c, lin(rust), "MULTIPLY"))  # потёки вниз
            c = mix(ma("MULTIPLY", ma("SUBTRACT", f, .635 - .05 * k), 11, True), c, lin(rust)); c = mix(ma("MULTIPLY", ma("SUBTRACT", f, .69 - .05 * k), 22, True), c, lin(bare))  # скол: кайма ржавчины, внутри металл
            c = mix(ma("MULTIPLY", ma("SUBTRACT", ns(1.0, (46, 46, 1.6), (.5, .35, 0), 3), .66), 5 * k, True), c, lin(bare))  # царапины
        q["col"] = c

def rv(g, p, q, n, r=.026, h=.016):
    """Заклёпка в точке q, шляпкой по n."""
    q, n = V(q), V(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); bm = bmesh.new(); c = lambda a, R, o: bm.verts.new(q + (u * math.cos(a) + w * math.sin(a)) * R + n * o); A = [c(i * pi / 4, r, -.004) for i in range(8)]; B = [c(i * pi / 4, r * .7, h) for i in range(8)]
    bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i])) for i in range(8)]; return done(bm, g, p, 0, 1, 70)
def rvl(g, p, a, b, k, n, r=.026): a, b = V(a), V(b); [rv(g, p, a.lerp(b, i / max(1, k - 1)), n, r) for i in range(k)]
def hose(g, pts, r, p="rub", rp="rubd", step=.09, n=8, caps=None):
    """Гофрированный шланг с кольцами; caps: краска хомутов на концах."""
    P = [V(q) for q in crv(pts, False, 100, 4)] if len(pts) > 2 else [V(q) for q in pts]; _tube(g, p, P, r, n); d = 0; nxt = step * .5; E = []
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        while nxt <= d + L and L > 1e-6: t = (nxt - d) / L; E.append((a.lerp(b, t), (b - a).normalized())); nxt += step
        d += L
    for i, (c, u) in enumerate(E): e = caps and i in (0, len(E) - 1); cyl(g, caps if e else rp, c - u * step * (.5 if e else .27), c + u * step * (.5 if e else .27), r * (1.34 if e else 1.2), n=n, bevel=0)
def basis(n, a=0): return rot(V(n)) @ M.Rotation(a, 4, "Z")
def hub(g, c, n, r, d=.07, p="arm", pi_="armd", ps="steel", k=6):
    """Круглый шарнир: обод, тёмное дно, спицы, болт."""
    c, n = V(c), V(n).normalized(); cyl(g, p, c, c + n * d, r, r * .96, 22, r * .06); cyl(g, "hole", c + n * d, c + n * (d + .003), r * .8, n=22, bevel=0)
    for i in range(k): R = basis(n, 2 * pi * i / k); box(g, pi_, c + n * (d + .008) + (R @ V((r * .5, 0, 0))), (r * .56, r * .26, .03), R, r * .03)
    cyl(g, ps, c + n * d, c + n * (d + .05), r * .3, r * .26, 18, r * .04); cyl(g, ps, c + n * (d + .05), c + n * (d + .07), r * .15, n=6, bevel=0); [rv(g, ps, c + n * d + (basis(n, 2 * pi * (i + .5) / k) @ V((r * .89, 0, 0))), n, r * .07, .012) for i in range(k)]
def shell(g, p, pt, hw, hd, top, low, ox=0.0, oz=0.0, tilt=0, trim=.05, e=.8, z0=.1, flare=0.0, thick=.07, pw=2.4):
    """Наплечник: купол с неровным нижним краем и окантовкой. low(угол): 180 наружу (−X), 0 к шее, 270 вперёд."""
    X = M.Translation((ox, 0, oz)) @ RY(tilt); o = dome(g, p, hw, hd, top, low, z0, e, 36, 10, thick, pw, 0.0, flare); o.data.transform(X)
    if pt:
        R = []
        for i in range(40): a = 2 * pi * i / 40; cx, cy = sq(a, e); z = low(math.degrees(a)); t = 1 + flare * min(1, max(0, z0 - z) / .4) ** 2; R.append(X @ V((cx * hw * t, cy * hd * t, z)))
        _tube(g, pt, R + R[:2], trim, 6)
    return X
def plate(g, p, pts, y0, y1, k=.95, bevel=.03, seg=2, pt=None, t=.022, ax="y"):
    """Плита по контуру (сама находит середину), pt: окантовка по краю. ax="x": контур в (y, z), толщина по x."""
    cx = sum(a for a, _ in pts) / len(pts); cz = sum(b for _, b in pts) / len(pts); O = [(a - cx, b - cz) for a, b in pts]
    if ax == "y": slab(g, p, O, y0, y1, k, bevel, seg, cx, cz); E = [(cx + a * k * .985, y1, cz + b * k * .985) for a, b in O]
    else: side(g, p, O, y0, y1, k, bevel, seg, cx, cz); E = [(y1, cx + a * k * .985, cz + b * k * .985) for a, b in O]
    if pt: _tube(g, pt, E + E[:2], t, 6)
    return E
def emblem(g, c, n, r, p="acc", d=.03):
    """Свой знак: шестерня с кубиком внутри."""
    c, n = V(c), V(n).normalized(); cyl(g, p, c, c + n * d, r * .82, n=28, bevel=r * .04); cyl(g, "armd", c + n * d, c + n * (d + .004), r * .6, n=28, bevel=0)
    for i in range(10): R = basis(n, 2 * pi * i / 10); box(g, p, c + n * d * .5 + (R @ V((r * .88, 0, 0))), (r * .26, r * .28, d), R, r * .04)
    cyl(g, p, c + n * d, c + n * (d + r * .16), r * .42, r * .34, 6, r * .03); [box(g, "armd", c + n * (d + r * .162) + (basis(n, math.radians(a)) @ V((r * .15, 0, 0))), (r * .3, r * .05, .006), basis(n, math.radians(a)), 0) for a in (30, 150, 270)]
def chain(g, pts, r=.05, p="steel"):
    P = [V(q) for q in crv(pts, False, 100, 8)]; d = 0; nxt = 0; k = 0
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        while nxt <= d + L:
            c, u = a.lerp(b, (nxt - d) / L), (b - a).normalized(); w = u.cross(V((0, 1, 0))).normalized(); w = w if k % 2 == 0 else u.cross(w); R = [c + u * math.cos(t) * r * 1.25 + w * math.sin(t) * r * .8 for t in (2 * pi * i / 7 for i in range(7))]; _tube(g, p, R + R[:2], r * .32, 4); nxt += r * 1.75; k += 1
        d += L
def crest(g, p, f, a0, a1, w, t, X, k=14, rp=None, step=2):
    """Полоса поверх купола: f(угол дуги) -> точка (y, z) на поверхности; w полуширина, t толщина, rp: заклёпки по краям."""
    bm = bmesh.new(); R = []; c = V((0, 0, 0)); N_ = []
    for i in range(k + 1):
        q = [V((0, *f(a0 + (a1 - a0) * (i + d) / k))) for d in (-.02, 0, .02)]; u = (q[2] - q[0]).normalized(); n = V((0, -u.z, u.y)); n = n if n.dot(q[1]) > 0 else -n; N_.append((q[1] + n * t, n)); R.append([bm.verts.new(X @ v) for v in (q[1] + V((-w, 0, 0)) - n * .03, q[1] + V((-w, 0, 0)) + n * t, q[1] + V((w, 0, 0)) + n * t, q[1] + V((w, 0, 0)) - n * .03)])
    for a, b in zip(R, R[1:]): [bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])) for i in range(4)]
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); done(bm, g, p, .008, 1, 50); m = X.to_3x3()
    if rp: [rv(g, rp, X @ (q + V((s * w * .72, 0, 0))), m @ n, .02) for q, n in N_[1:-1:step] for s in (-1, 1)]
def over(hd, top, z0, pw): return lambda a: (lambda s, z: (-math.copysign(hd * max(0, 1 - (max(0, z - z0) / (top - z0)) ** pw) ** (1 / 2.1), math.cos(math.radians(a))), z))(0, z0 + (top - z0) * math.sin(math.radians(a if a < 90 else 180 - a)))  # дуга купола: 0 лицо, 90 макушка, 180 затылок
def grab(g, a, b, out, r=.03, p="steel"): a, b, o = V(a), V(b), V(out); tube(g, p, [a, a + o * .8, a.lerp(b, .12) + o, a.lerp(b, .88) + o, b + o * .8, b], r, 8); [cyl(g, p, q, q + o.normalized() * .02, r * 1.9, n=14, bevel=.004) for q in (a, b)]
def piston(g, a, b, r=.05, pa="armd", pb="steel"): a, b = V(a), V(b); m = a.lerp(b, .56); cyl(g, pa, a, m, r, n=16, bevel=.01); cyl(g, pb, m, b, r * .58, n=14, bevel=.004); cyl(g, pb, m - (b - a) * .04, m, r * 1.14, n=16, bevel=.006); [ball(g, pa, q, r * 1.2, 10) for q in (a, b)]
def bellows(g, z0, z1, w, d, c, k, p="rub", t=.045):
    """Гофра на руке, ноге или животе."""
    R = []
    for i in range(k): a = z0 + (z1 - z0) * i / k; h = (z1 - z0) / k; R += [(a + h * .08, w, d, c), (a + h * .3, w + t, d + t, c), (a + h * .7, w + t, d + t, c), (a + h * .92, w, d, c)]
    return tub(g, p, R, .012, 1)


def vent(g, x, y, z, w, n, h=.05, st=.09, f=-1, p="hole"): [box(g, p, (x, y + f * .002, z + k * st), (w, .012, h), None, 0) for k in range(n)]


def finish_suit(gid, args, variants):
    import json
    sc = bpy.context.scene; O = {}; info = {}; base = (dict(PAL), dict(COL)); ONE = os.environ.get("ONE")  # ONE=low_olive: перезапечь одну расцветку
    for g, objs in [q for q in PARTS.items() if q[1]]:
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = o.data.name = gid + "_" + g; O[g] = o; v = [q.co for q in o.data.vertices]; info[g] = [[(min(q[i] for q in v) + max(q[i] for q in v)) / 2 for i in range(3)], [max(q[i] for q in v) - min(q[i] for q in v) for i in range(3)]]
    print("SUIT", gid, {g: sum(len(p.vertices) - 2 for p in o.data.polygons) for g, o in O.items()}, flush=True)
    for g in MIR: info[g + "l"] = [[-info[g][0][0], *info[g][0][1:]], info[g][1]]
    if "card" not in args: json.dump({"parts": info, "sheets": {s: [z for g in q if g in O for z in ((g, g + "l") if g in MIR else (g,))] for s, q in SHEET.items()}, "variants": list(variants)}, open("%s/%s.json" % (GLB, gid), "w"))
    if "card" in args and "bake" not in args:  # карточки: берём готовые модели, у них та же развёртка, что у картинок
        for o in O.values(): bpy.data.objects.remove(o)
        O = {}; had = set(sc.objects); bpy.ops.import_scene.gltf(filepath="%s/%s.glb" % (GLB, gid))
        for o in set(sc.objects) - had: o.data.transform(o.matrix_world); o.matrix_world = M(); O[o.name.split("_")[1]] = o
        nodes(); show(gid, O, variants, args); return
    if "bake" in args:
        for s, q in SHEET.items():
            L = [O[g] for g in q if g in O]
            if not L: continue
            for g in q:
                if g in O: O[g].data.transform(M.Translation(q[g]))
            bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0018, area_weight=.2); bpy.ops.object.mode_set(mode="OBJECT")
        SHEET_ = SHEET
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; [setattr(o, "hide_render", True) for o in O.values()]
        for s, q in SHEET_.items():
            L = [O[g] for g in q if g in O]; cp = []
            if not L or os.environ.get("ONLY", s) != s: continue  # ONLY=arm: запечь один лист
            for o in L: c = o.copy(); c.data = o.data.copy(); c.hide_render = False; sc.collection.objects.link(c); cp.append(c)
            bpy.ops.object.select_all(action="DESELECT"); [c.select_set(True) for c in cp]; bpy.context.view_layer.objects.active = cp[0]
            if len(cp) > 1: bpy.ops.object.join()
            big = bpy.context.view_layer.objects.active
            for i, (vn, vp) in enumerate(variants.items()):
                if ONE and ONE != "%s_%s" % (s, vn): continue
                PAL.clear(); PAL.update(base[0]); COL.clear(); COL.update(base[1]); PAL.update(vp.get("pal", {})); COL.update(vp.get("camo", {})); nodes(); bake_suit(big, "%s_%s" % (gid, s), vn, i == 0 and not ONE, 1024)
            bpy.data.objects.remove(big)
        for s, q in SHEET.items():
            for g in q:
                if g in O: O[g].data.transform(M.Translation(-V(q[g])))
        [setattr(o, "hide_render", False) for o in O.values()]
    else: nodes()
    for g in MIR:  # левая сторона: то же самое в зеркале, картинки общие
        c = O[g].copy(); c.data = O[g].data.copy(); c.data.transform(M.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals(); c.name = c.data.name = "%s_%sl" % (gid, g); sc.collection.objects.link(c); O[g + "l"] = c
    show(gid, O, variants, args)
    if "export" in args:
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in O.values()]; bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (GLB, gid), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_materials="NONE")
def bake_suit(o, name, vn, full, px):
    sc = bpy.context.scene
    for kind in ("col", "rgh", "met", "nrm") if full else ("col",):
        fn = "%s_%s_%s" % (name, vn, kind) if kind == "col" else "%s_%s" % (name, kind); im = bpy.data.images.new(fn, px, px); im.colorspace_settings.name = "sRGB" if kind == "col" else "Non-Color"
        for q in NET.values():
            q["img"].image = im; q["t"].nodes.active = q["img"]
            if kind == "nrm": q["t"].links.new(q["pr"].outputs[0], q["out"].inputs[0])
            else: q["t"].links.new(q[kind], q["em"].inputs[0]); q["t"].links.new(q["em"].outputs[0], q["out"].inputs[0])
        sc.cycles.samples = 10 if kind == "col" else 5; sc.render.bake.margin = 6; bpy.ops.object.bake(type="NORMAL" if kind == "nrm" else "EMIT"); im.filepath_raw = "%s/%s.png" % (TEX, fn); im.file_format = "PNG"; im.save()
def show(gid, O, variants, args):
    """Снимок бойца спереди и сзади: по человеку на каждую расцветку."""
    sc = bpy.context.scene; card = "card" in args; made = "bake" in args or card; have = {s for s, q in SHEET.items() for g in q if g in O}
    def pic(vn, s):
        m = bpy.data.materials.new("B"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
        for kind, inp in (("col", "Base Color"), ("rgh", "Roughness"), ("met", "Metallic"), ("nrm", None)):
            f = "%s/%s_%s_%s.png" % (TEX, gid, s, vn + "_col" if kind == "col" else kind); q = t.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(f, check_existing=False); q.image.colorspace_settings.name = "sRGB" if kind == "col" else "Non-Color"
            if inp: t.links.new(q.outputs[0], b.inputs[inp])
            else: nn = t.nodes.new("ShaderNodeNormalMap"); t.links.new(q.outputs[0], nn.inputs["Color"]); t.links.new(nn.outputs[0], b.inputs["Normal"])
        return m
    if not made:
        for n, q in NET.items(): b = q["pr"]; q["t"].links.new(q["col"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = PAL[n][1]; b.inputs["Metallic"].default_value = PAL[n][2]; q["t"].links.new(b.outputs[0], q["out"].inputs[0])
    sk = bpy.data.materials.new("sk"); sk.use_nodes = True; b = sk.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = [(x / 255) ** 2.2 for x in (236, 180, 142)] + [1]; b.inputs["Roughness"].default_value = .7
    ink = bpy.data.materials.new("ink"); ink.use_nodes = True; ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .008, .006, 1); VS = list(variants) if made else list(variants)[:1]; people = []
    def cube(c, s, m, bev=.03, r=None):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.transform(bm, matrix=M.Translation(V(c)) @ (r or M()) @ M.Diagonal((*s, 1)), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, offset_type="OFFSET", segments=3, profile=.5, affect="EDGES"); me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new("c", me); sc.collection.objects.link(o); return o
    n = len(VS) * 2
    for i in range(n):
        if card and not "bake" in args and i % 2: continue
        n0 = set(sc.objects); vn = VS[i // 2]; T = M.Translation(((i - (n - 1) / 2) * 4.6, 0, 0)) @ M.Rotation(math.radians(24 if i % 2 == 0 else 180 - 28), 4, "Z"); ms = {s: pic(vn, s) for s in have} if made else {}
        for g, (c, s) in BODY.items():
            for side in ((1, -1) if g in ("uarm", "larm", "hand", "uleg", "lleg", "foot") else (1,)):
                C = V((c[0] * side, c[1], c[2])); X = T @ M.Translation(C)
                if g == "head" and HIDE: o = None
                elif g == "head": o = cube((0, 0, 0), (s[0], s[1], s[2]), sk, .27)
                elif g in O: o = None
                else: o = cube((0, 0, 0), [q * .985 for q in s], sk, .03)
                if o: o.matrix_world = X
                if g == "head" and not HIDE: [setattr(cube((sx * .17, -.581, .03), (.075, .01, .16), ink, .004), "matrix_world", X) for sx in (-1, 1)]; setattr(cube((0, -.581, -.2), (.3, .01, .035), ink, .004), "matrix_world", X)
                if g in O:
                    gl = g + "l" if side == -1 and g + "l" in O else g; k = O[gl].copy(); k.data = O[gl].data.copy(); sc.collection.objects.link(k); k.matrix_world = X
                    if made: k.data.materials.clear(); k.data.materials.append(ms[[s for s, q in SHEET.items() if g in q][0]]); [setattr(p, "material_index", 0) for p in k.data.polygons]
        if i % 2: people += [o for o in sc.objects if o not in n0]
    for o in O.values(): o.hide_render = True
    sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.5, .55, .62, 1); bg.inputs[1].default_value = .8
    for e, en in (((48, 0, -34), 3.4), ((60, 0, 120), 1.1), ((75, 0, 60), .8)): l = bpy.data.lights.new("s", "SUN"); l.energy = en; l.angle = .2; q = bpy.data.objects.new("s", l); q.rotation_euler = [math.radians(x) for x in e]; sc.collection.objects.link(q)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = n * 4.6; sc.render.resolution_x = min(2000, 620 * n); sc.render.resolution_y = int(sc.render.resolution_x * 6.7 / (n * 4.6)); d = V((0, -1, .16)); cam.location = V((0, 0, -.3)) + d * 30; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = "%s/%s.png" % (PREV, gid)
    if not card or "bake" in args: bpy.ops.render.render(write_still=True)
    if made and gid[0] != "h":  # развёртка каждый раз чуть другая, поэтому карточки снимаем в тот же заход, что и запекание. снимок для карточки магазина: боец на прозрачном фоне
        for o in people: o.hide_render = True
        sc.render.film_transparent = True; cam.data.ortho_scale = 7.1; sc.render.resolution_x, sc.render.resolution_y = 400, 560
        for i in range(0, n, 2): cam.location = V(((i - (n - 1) / 2) * 4.6, 0, -.45)) + d * 30; sc.render.filepath = "%s/art/icons/hud/u_%s_%s.png" % (ROOT, gid, VS[i // 2]); bpy.ops.render.render(write_still=True)
