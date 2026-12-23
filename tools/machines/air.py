# Набор для авиации: корпус, крыло с профилем, сопло, фонарь, шасси, швы. Размеры в дециметрах, как у наземной техники.
PAL.update({"blue2": ((44, 76, 120), .5, 0, .2, .2, 9), "radome": ((176, 182, 184), .55, 0, .15, .3, 21), "radomed": ((70, 74, 78), .6, 0, .15, .3, 22), "heat": ((86, 78, 72), .42, .75, .4, .5, 8), "heat2": ((52, 48, 46), .5, .6, .3, .5, 22), "cglass": ((26, 40, 46), .06, 0, 0, .05, 9), "gold": ((104, 84, 40), .08, .2, 0, .05, 9), "tyre": ((36, 36, 38), .85, 0, .15, .3, 7), "gearw": ((196, 200, 200), .5, 0, .3, .5, 21), "green": ((62, 96, 70), .55, 0, .2, .3, 2), "seam": ((38, 42, 46), .8, 0, 0, 0, 0), "mis": ((214, 214, 208), .5, 0, .2, .3, 21), "miso": ((96, 104, 84), .55, 0, .3, .3, 2), "plain": ((104, 112, 118), .55, 0, .2, .3, 22), "dglass": ((9, 12, 16), .14, 0, 0, .05, 9), "ylw": ((206, 160, 44), .5, 0, .2, .2, 20)})
CAMO.update(mud=.5, panel=(8.4, 5.2), drip=(1, .07, 1))
DUCTS, NOZ = [], []                                                               # входы и сопла: по ним jets.py строит каналы и вентиляторы
PLACE = []                                                                          # подвеска: dict(g=ракета, at=(x, y, z), roll=…)
def sup(cy, hw, ht, hb, n=2.2, k=28, x0=0.0, flat=0.0):
    """Сечение: полуширина hw, вверх ht, вниз hb; n: 2 овал, 4 почти коробка."""
    o = []
    for i in range(k):
        a = 2 * pi * (i + .5) / k; co, si = math.cos(a), math.sin(a); r_ = (abs(co) ** n + abs(si) ** n) ** (-1 / n); o.append((x0 + co * r_ * hw, cy + si * r_ * (ht if si > 0 else hb)))
    return o
def flow(st, sub):
    """Плавные станции между заданными."""
    P_ = []; Q = [st[0]] + list(st) + [st[-1]]
    for i in range(1, len(Q) - 2):
        for j in range(sub):
            t = j / sub; a, d, e, f = (np.array(q, float) for q in Q[i - 1:i + 3]); m0 = (e - a) / max(1e-6, e[0] - a[0]); m1 = (f - d) / max(1e-6, f[0] - d[0]); h = e[0] - d[0]; q = d * (2 * t ** 3 - 3 * t * t + 1) + m0 * h * (t ** 3 - 2 * t * t + t) + e * (3 * t * t - 2 * t ** 3) + m1 * h * (t ** 3 - t * t); q[0] = d[0] + h * t; P_.append(q)
    return P_ + [np.array(st[-1], float)]
def fus(g, p, st, sub=4, k=28, cap=True, both=False, sharp=40):
    """Обтекаемое тело. st = [(z, x0, cy, hw, ht, hb, n)…], между станциями плавно. both: зеркальная пара."""
    P_ = flow(st, sub); r_ = None
    for s in ((-1, 1) if both else (1,)): r_ = loft(g, p, [(q[0], sup(q[2], max(q[3], .02), max(q[4], .02), max(q[5], .02), q[6], k, s * q[1])) for q in P_], 0, 1, sharp, cap)
    return r_
PROF = ((0, 0), (.012, .34), (.05, .62), (.14, .88), (.32, 1), (.52, .9), (.74, .56), (.92, .18), (1, .03))
def wing(g, p, st, sides=(-1, 1), up=False, tip=True, low=.75):
    """Крыло. st = [(x, y, z передней кромки, z задней, толщина)…] от корня к концу. up: киль, толщина идёт по x."""
    for s in sides:
        bm = bmesh.new(); L = []
        for x, y, zl, zt, t in st:
            c_ = zt - zl; pts = [(zl + c_ * u, q * t / 2) for u, q in PROF] + [(zl + c_ * u, -q * t / 2 * (1 if up else low)) for u, q in PROF[-1:0:-1]]
            L.append([bm.verts.new(B(s * (x + h) if up else s * x, y if up else y + h, z)) for z, h in pts])
        n = len(L[0])
        for a, d in zip(L, L[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], d[(i + 1) % n], d[i]))
        bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); done(bm, g, p, 0, 1, 40)
def on_wing(st, u, v, side=1, off=.06):
    """Точка на крыле: u доля размаха, v доля хорды, side 1 сверху, −1 снизу."""
    k = u * (len(st) - 1); i = min(int(k), len(st) - 2); f = k - i; a, d = np.array(st[i]), np.array(st[i + 1]); x, y, zl, zt, t = a + (d - a) * f; h = np.interp(v, [q[0] for q in PROF], [q[1] for q in PROF]) * t / 2 * (1 if side > 0 else .75); return x, y, zl + (zt - zl) * v, h * side + off * side
def seam(g, st, pts, sides=(-1, 1), up=False, both=True, r=.07, p="seam"):
    """Шов на крыле по точкам (доля размаха, доля хорды)."""
    for q in ((1, -1) if both else (1,)):
        L = []
        for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
            n = 4
            for i in range(n + (1 if (u1, v1) == pts[-1] else 0)): t = i / n; L.append(on_wing(st, u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, q, -.02))
        for s in sides: w(g, p, [(s * (x + h), y, z) if up else (s * x, y + h, z) for x, y, z, h in L], r, 0, 4)
def nozzle(g, x, y, z, r0, r1, L_, n=18, tilt=0, col="heat", both=True, ax=None):
    """Сопло с лепестками, внутри темно."""
    for s in ((-1, 1) if both else (1,)):
        a = (s * x, y, z); X = ax or (0, tilt, 1); NOZ.append((a, X, r0, L_, r1)); fl = lambda i, k, r_: r_ * (1 - .045 * (i % 2)); lathe(g, "heat2", a, X, [(-1.2, r0 * 1.02), (0, r0 * 1.02), (.25, r0 * .98)], n * 2); lathe(g, col, a, X, [(0, r0 * .98), (L_ * .45, r0 * .93), (L_, r1), (L_, r1 * .93), (L_ * .4, r0 * .8), (-.8, r0 * .72)], n * 2, fl, 0, 60, cap=False); lathe(g, "hole", a, X, [(-.7, r0 * .74), (-.6, .001)], n)
        lathe(g, "heat2", a, X, [(-.55, r0 * .52), (-.5, r0 * .44), (.4, .001)], 14); [w(g, "heat2", [tuple(V(a) + V((math.cos(t) * r0 * .5, math.sin(t) * r0 * .5, -.4))), tuple(V(a) + V((math.cos(t) * r0 * .74, math.sin(t) * r0 * .74, -.4)))], .12, 0, 4) for t in [i * pi / 4 for i in range(8)]]
        for t in (.12, .5): lathe(g, "heat2", tuple(V(a) + V(X).normalized() * L_ * t), X, [(0, r0 * (.99 - t * .1)), (.22, r0 * (.99 - t * .1))], n * 2)
def canopy(g, st, bows=(), p="cglass", frame="paint", sub=5, rim=True, k=28):
    """Фонарь: st как у fus, стекло; переплёты bows в местах z."""
    fus(g, p, st, sub, k); a = np.array(flow(st, 12)); f = lambda z: [np.interp(z, a[:, 0], a[:, i]) for i in range(7)]
    for z, d in bows: L = [[z + q] + f(z + q)[1:] for q in (-d / 2, d / 2)]; loft(g, frame, [(q[0], sup(q[2], q[3] + .16, q[4] + .16, q[5] + .1, q[6], k, q[1])) for q in L], .05, 1, 50)
def tire(g, x, y, z, r, w_, s=1):
    lathe(g, "tyre", (x - w_ / 2, y, z), (1, 0, 0), [(0, r * .56), (0, r * .86), (w_ * .14, r * .97), (w_ * .32, r), (w_ * .68, r), (w_ * .86, r * .97), (w_, r * .86), (w_, r * .56)], 24); [lathe(g, "gearw", (x + q * w_ * .5, y, z), (q, 0, 0), [(-.3, r * .58), (.06, r * .56), (-.12, r * .42), (-.1, r * .2), (.22, r * .16), (.24, .001)], 18, cap=False) for q in (-1, 1)]
def leg(x, z, top, r, w_, twin=0.0, lean=(0, 0), d=.55, door=None, s=0, fork=True, tandem=0.0):
    """Стойка шасси с колесом на земле. top: высота крепления. twin: расстояние между парой колёс."""
    g = "gear"; X = x; y0 = r; tx, tz = x + lean[0], z + lean[1]; c(g, "gearw", (tx, top, tz), (x + lean[0] * .4, y0 + (top - y0) * .4, z + lean[1] * .4), d * 1.25, n=12); c(g, "bare", (x + lean[0] * .42, y0 + (top - y0) * .42, z + lean[1] * .42), (x, y0 + r * .2, z), d * .8, n=12); w(g, "gearw", [(tx, top - 1, tz + 3.4 * (1 if z < 0 else -1)), (x + lean[0] * .4, y0 + (top - y0) * .42, z + lean[1] * .4)], d * .5, 0, 7); w(g, "blk", [(tx + d * 1.4, top - .5, tz), (x + lean[0] * .4 + d * 1.4, y0 + (top - y0) * .5, z + d), (x + d, y0 + r * .6, z + d * .8)], .1, 4, 5)
    for dz in ((-tandem / 2, tandem / 2) if tandem else (0,)):
        if tandem: b(g, "gearw", x, y0, z, d * 1.3, d * 1.3, tandem, bev=.1)
        L = [-twin / 2, twin / 2] if twin else [s * (w_ / 2 + d * .9) if s else 0]
        for q in L: tire(g, X + q, y0, z + dz, r, w_)
        c(g, "gearw", (X + min(L) - .1, y0, z + dz), (X + max(L) + .1, y0, z + dz), d * .6, n=10)
        if not twin and not s and fork: [b(g, "gearw", X + q * (w_ / 2 + .3), y0 + r * .6, z, .3, r * 1.3, .7, bev=.06) for q in (-1, 1)]; b(g, "gearw", X, y0 + r * 1.25, z, w_ + 1, .5, 1, bev=.08)
    for q in door or []: b(g, "paint", *q, bev=.06)
def pylon(g, x, y, z, L_, h, w_=1.1, p="paint", sides=(-1, 1)):
    for s in sides: loft(g, p, [(z - L_ / 2, [(s * x - .06, y), (s * x + .06, y), (s * x + .06, y - .1), (s * x - .06, y - .1)]), (z - L_ * .3, [(s * x - w_ / 2, y), (s * x + w_ / 2, y), (s * x + w_ / 2, y - h), (s * x - w_ / 2, y - h)]), (z + L_ * .4, [(s * x - w_ / 2, y), (s * x + w_ / 2, y), (s * x + w_ / 2, y - h), (s * x - w_ / 2, y - h)]), (z + L_ / 2, [(s * x - .1, y), (s * x + .1, y), (s * x + .1, y - h * .7), (s * x - .1, y - h * .7)])], .05)
def hang(kind, pts, roll=0):
    for x, y, z in pts: PLACE.append(dict(g="arm_" + kind, at=(x, y, z), roll=roll)); PLACE.append(dict(g="arm_" + kind, at=(-x, y, z), roll=roll)) if abs(x) > .01 else None
def probe(g, a, d, r=.16): w(g, "bare", [a, d], r, 0, 7)
def stat(g, st, us, up=False, sides=(-1, 1)):
    """Стекатели на задней кромке."""
    for u in us:
        x, y, z, _ = on_wing(st, u, 1)
        for s in sides: w(g, "blk", [(s * x, y, z - .1), (s * x, y, z + 1.5)], .05, 0, 4)
def light(g, x, y, z, col, r=.35): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r); bmesh.ops.transform(bm, matrix=M.Translation(B(x, y, z)), verts=bm.verts); done(bm, g, col, 0)
def blade(g, x, y, z, h, L_, p="paint", down=False): q = -1 if down else 1; loft(g, p, [(z, [(x - .05, y), (x + .05, y), (x + .05, y + .05 * q), (x - .05, y + .05 * q)]), (z + L_ * .55, [(x - .14, y), (x + .14, y), (x + .08, y + h * q), (x - .08, y + h * q)]), (z + L_, [(x - .05, y), (x + .05, y), (x + .04, y + h * q * .95), (x - .04, y + h * q * .95)])])
def nac(g, st, zt, zb, zin=0.0, t=.4, deep=3.0, both=True, k=32, p="paint", sub=4):
    """Мотогондола с воздухозаборником. st как у fus, первая станция за входом. zt, zb: где верхняя и нижняя губа, zin: насколько дальше внутренний край."""
    st = [(max(st[0][0], max(zt, zb) + max(zin, 0) + deep + .3),) + tuple(st[0][1:])] + list(st[1:]); fus(g, p, st, sub, k, both=both); z0, x, cy, hw, ht, hb, n = st[0]
    for s in ((-1, 1) if both else (1,)):
        ring = lambda q: sup(cy, max(hw - q, .05), max(ht - q, .05), max(hb - q, .05), n, k, s * x); zf = lambda X, Y: zb + (zt - zb) * (Y - cy + hb) / (ht + hb) + zin * (x + hw - abs(X)) / (2 * hw) * (1 if both else 0); O_, I_ = ring(0), ring(t); DUCTS.append(dict(s=s, ring=[(X, Y, zf(X, Y)) for X, Y in I_], deep=deep, st=st)); bm = bmesh.new()
        L = [[bm.verts.new(B(X, Y, z0 + .1)) for X, Y in O_], [bm.verts.new(B(X, Y, zf(X, Y))) for X, Y in O_], [bm.verts.new(B(X, Y, zf(X, Y))) for X, Y in I_], [bm.verts.new(B(X, Y, zf(X, Y) + deep)) for X, Y in I_]]; m = len(O_)
        for a, d in zip(L, L[1:]): [bm.faces.new((a[i], a[(i + 1) % m], d[(i + 1) % m], d[i])) for i in range(m)]
        bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); done(bm, g, p, 0, 1, 40); bm = bmesh.new(); bm.faces.new([bm.verts.new(B(X, Y, zf(X, Y) + deep - .06)) for X, Y in I_][::-1 if s > 0 else 1]); done(bm, g, "hole", 0)
        bm = bmesh.new(); J = ring(t * .6); A_ = [bm.verts.new(B(X, Y, zf(X, Y) + deep * .35)) for X, Y in I_]; D_ = [bm.verts.new(B(x * s + (X - x * s) * .985, cy + (Y - cy) * .985, zf(X, Y) + deep)) for X, Y in I_]; [bm.faces.new((A_[i], D_[i], D_[(i + 1) % m], A_[(i + 1) % m])) for i in range(m)]; done(bm, g, "blk", 0)
def nose(p, F, rz, d=0.0, k=32, sub=4):
    """Обтекатель точно по корпусу до места rz: последнее тело режется, перед его красится иначе."""
    o = PARTS["hull"][-1]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=B(0, 0, rz), plane_no=B(0, 0, 1), dist=.001, clear_inner=True); bm.to_mesh(o.data); bm.free()
    L = flow(F, sub); a = np.array(L); L = [q for q in L if q[0] < rz - .05] + [np.array([rz] + [float(np.interp(rz, a[:, 0], a[:, i])) for i in range(1, 7)])]; loft("hull", p, [(q[0], sup(q[2], q[3] + d, q[4] + d, q[5] + d, q[6], k, q[1])) for q in L], 0, 1, 40)
def lens(hw, t, cy, k=.36): return mir([(0, cy - t * .5), (hw * .55, cy - t * .5), (hw * .86, cy - t * k), (hw, cy - .12), (hw, cy + .12), (hw * .86, cy + t * .5), (hw * .6, cy + t), (0, cy + t * 1.25)])
def glove(g, PL_, cy, sub=3):
    """Центроплан и наплывы: PL_ = [(z, полуширина, толщина)…]."""
    loft(g, "paint", [(q[0], lens(q[1], q[2], cy if len(q) < 4 else q[3])) for q in flow(PL_, sub)], 0, 1, 40)
def tint(c0, c1, c2, belly, seed, size=34): return dict(c=(c0, c1, c2), size=size, seed=seed, belly=belly)
def nums(s, x, y, z, size, col="white"): digits("hull", col, s, (x, y, z), size, (0, 0, -1), (0, 1, 0), .15); digits("hull", col, s, (-x, y, z), size, (0, 0, 1), (0, 1, 0), .15)
def plane(L_, cam, muz, zs, xs, sheet, y0=18.0, grid=2, extra=("gear",), up=None):
    """Общие данные машины: длина для съёмки, краска, срез пушки, где резать корпус."""
    global GRID, GROUPS, SHEETS, KINDS, FAR, VIEW2
    GRID = grid; GROUPS = dict(hull=dict(pivot=(0, 0, 0), fill=.14, cuts=dict(z=zs, x=xs), sheet=sheet[:1] if len(sheet) == 2 else sheet), **{q: dict(on="hull") for q in extra}); SHEETS = dict(gear=(list(extra), 512)); KINDS = {FILE: dict(parts=dict(hull="hull"), extra=list(extra), camo=cam, sheets=["hull", "gear"], muzzle=muz)}
    FAR = 2.9 * L_ / 219; VIEW2 = dict(a=((-60, 34, -84), (0, y0, -4)), b=((66, 42, 66), (0, y0, 4)), c=((-120, 20, 0), (0, y0 + 4, 0)), t=((0.1, 150, 4), (0, 20, 4)), d=((9, y0 - 4, -70), (0, y0, -10)), f=((-52, 5, -60), (0, y0, 0)))
