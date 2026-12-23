# Общее для вертолётов: винты, стёкла по борту, подкосы. Подключается после air.py.
CAMO.update(panel=(7.4, 5.0)); ROTORS = []; PAL.update({"bladep": ((46, 50, 50), .6, 0, .25, .3, 22), "hub": ((92, 98, 100), .45, .4, .3, .5, 8)})
def spin(g, i0, a, ax): q = M.Rotation(a, 4, "Z" if ax == "y" else "X"); [o.data.transform(q) for o in PARTS[g][i0:]]
def rotor(g, at, n, R_, ch, r0, axis="y", sweep=0.0, droop=1.6, angs=None, cant=0, tipc="ylw"):
    """Винт: n лопастей длиной R_, хорда ch, лопасть начинается с r0. Стоит в нуле, ось y (несущий) или x (рулевой)."""
    for i in range(n):
        i0 = len(PARTS.get(g, [])); up = axis == "x"; S = []; q = lambda r, dz=0, t=.7, c_=1: (S.append((0, r, -ch * .3 + dz, -ch * .3 + ch * c_ + dz, t) if up else (r, -droop * (r / R_) ** 2, -ch * .3 + dz, -ch * .3 + ch * c_ + dz, t)))
        q(r0, 0, .8, .7); q(r0 + (R_ - r0) * .08, 0, .75); q(R_ * .92, 0, .55); q(R_ * .995, sweep, .4, .86); wing(g, "bladep", S, (1,), up=up, low=.7); a, d = np.array(S[2]), np.array(S[3]); a[-1] += .06; d[-1] += .06; wing(g, tipc, [tuple(a + (d - a) * .35), tuple(a + (d - a) * .8)], (1,), up=up, low=.7)
        L = (lambda r, h=0, z=0: (h, r, z)) if up else (lambda r, h=0, z=0: (r, h, z)); k = 1 if not up else .6
        c(g, "hub", L(k * 1.5), L(r0 + 1), .85 * k, .6 * k, n=12); c(g, "steel", L(r0 * .55), L(r0 * .8), 1.15 * k, n=12); w(g, "steel", [L(k * 2.4, .5 * k, 1.4 * k), L(r0 * .9, .2, 1.1 * k)], .3 * k, 0, 7); w(g, "bare", [L(r0 * .5, -.4 * k, -1.0 * k), L(k * 2.6, -3.4 * k, -1.8 * k)], .2 * k, 0, 6); spin(g, i0, rad((angs or [360 / n * j for j in range(n)])[i]), axis)
    if axis == "y": lathe(g, "hub", (0, -4.4, 0), (0, 1, 0), [(0, 1.5), (.6, 2.9), (1.1, 2.9), (1.5, 1.6), (3.2, 1.7), (3.6, 2.8), (5.4, 2.8), (5.9, 1.9), (6.6, 1.6), (6.9, .001)], 20)
    else: lathe(g, "hub", (-1.3, 0, 0), (1, 0, 0), [(0, .8), (.4, 1.5), (2.2, 1.5), (2.6, .8), (2.8, .001)], 16)
    ROTORS.append(dict(g=g, at=at, axis=axis, cant=cant))
def pane(g, x, y, z, h, L_, p="cglass", rim="paint", off=.02, sides=(-1, 1), ry=0):
    """Окно в борту: рамка и стекло."""
    for s in sides: b(g, rim, s * x, y, z, .24, h + .7, L_ + .7, 0, 0, s * ry, .1); b(g, p, s * (x + off + .06), y, z, .26, h, L_, 0, 0, s * ry, .5)
def copter(cam, muz, zs, xs, sheet, y0, far=2.4):
    plane(170, cam, muz, zs, xs, sheet, y0); GROUPS.update({q["g"]: dict(wheel=1) for q in ROTORS}); SHEETS.update(rotor=([q["g"] for q in ROTORS], 512)); KINDS[FILE]["sheets"].append("rotor"); globals().update(FAR=far, VIEW2=dict(a=((-60, 30, -84), (0, y0 + 4, 14)), b=((66, 42, 74), (0, y0 + 4, 20)), c=((-120, 26, 16), (0, y0 + 4, 18)), t=((.1, 150, 20), (0, 20, 20)), d=((14, y0 + 4, -66), (0, y0 + 1, -20))))
