# Ракеты, бомбы, блоки. Каждая висит в нуле: верх y = 0, нос в −z, середина по длине z = 0. Размеры настоящие, в дециметрах.
ARM = {}
if FILE == "arms": run("air.py"); MAPS = {}
def arm(n):
    def q(f): ARM[n] = lambda: f("arm_" + n); return f
    return q
def body(g, r, L_, nose=2.0, col="mis", tail=0, nz="heat2", ogive=True, y=None):
    y = -r if y is None else y; z0 = -L_ / 2; n_ = nose * r * 1.6; pr = [(0, .001)] + ([(n_ * t, r * math.sin(t * pi / 2) ** .75) for t in (.04, .12, .25, .45, .7, 1)] if ogive else [(n_ * .25, r * .55), (n_ * .6, r * .9), (n_, r)]); lathe(g, col, (0, y, z0), (0, 0, 1), pr + [(L_ - tail, r), (L_, r * (.72 if tail else 1)), (L_, r * .6), (L_ - r, r * .5), (L_ - r, .001)], 20); return y
def fins(g, y, r, z0, z1, h, sw=.5, tipc=.5, n=4, a0=45, t=.09, p="mis"):
    """n перьев вокруг: корень z0…z1, высота h, sw: сдвиг передней кромки, tipc: доля хорды на конце."""
    for i in range(n): a = rad(a0 + 360 / n * i); X, Y = math.cos(a), math.sin(a); L_ = z1 - z0; o = [(r * .9, z0), (r + h, z0 + L_ * sw), (r + h, z0 + L_ * sw + L_ * tipc), (r * .9, z1)]; nx, ny = -Y * t, X * t; loft_pts = [[(X * u + q * nx, y + Y * u + q * ny, z) for u, z in o] for q in (-1, 1)]; bm = bmesh.new(); A_, D_ = [[bm.verts.new(B(*v)) for v in L] for L in loft_pts]; bm.faces.new(A_); bm.faces.new(D_[::-1]); [bm.faces.new((A_[j], A_[(j + 1) % 4], D_[(j + 1) % 4], D_[j])) for j in range(4)]; done(bm, g, p, 0)
def ring(g, y, r, z, L_, col): lathe(g, col, (0, y, z), (0, 0, 1), [(0, r + .02), (L_, r + .02)], 20)
def rail(g, L_, w_=.7, h=.8): b(g, "plain", 0, -h / 2, 0, w_, h, L_, bev=.08)
@arm("r73")
def _(g): rail(g, 24); r = .85; y = body(g, r, 29, 1.6, y=-1.7); lathe(g, "cglass", (0, y, -14.6), (0, 0, 1), [(0, .001), (.12, .3), (.5, .52), (.8, .56)], 14); fins(g, y, r, -12.9, -11.6, 1.3, .3, .6); fins(g, y, r, -10.8, -8.6, 1.7, .55, .45); fins(g, y, r, 9.2, 13.2, 1.9, .45, .55); ring(g, y, r, -7.5, .3, "miso"); ring(g, y, r, 2, .3, "miso"); ring(g, y, r, -4.6, .5, "ylw")
@arm("r60")
def _(g): rail(g, 17); r = .62; y = body(g, r, 21, 1.6, y=-1.4); lathe(g, "cglass", (0, y, -10.6), (0, 0, 1), [(0, .001), (.1, .24), (.4, .4)], 12); fins(g, y, r, -8.6, -6.4, 1.3, .6, .4); fins(g, y, r, 4.6, 10, 1.5, .5, .5); ring(g, y, r, -4, .3, "miso")
@arm("r27")
def _(g): rail(g, 26, .9, 1); r = 1.15; y = body(g, r, 40.8, 2.6, y=-2.1); lathe(g, "miso", (0, y, -20.45), (0, 0, 1), [(0, .001), (.6, .42), (1.7, .78), (3.2, 1.06), (4.8, 1.17)], 20); fins(g, y, r, -13.2, -11.8, 1.6, .2, .8); fins(g, y, r, -7.2, 1.0, 3.6, -.12, .72); fins(g, y, r, 14.2, 19.6, 2.8, .45, .5); [ring(g, y, r, z, .35, "miso") for z in (-9, 3, 11)]
@arm("r77")
def _(g):
    rail(g, 24, .9, .9); r = 1.0; y = body(g, r, 36, 2.8, y=-1.95); fins(g, y, r, -8, 7, 1.0, .1, .85); [ring(g, y, r, z, .3, "miso") for z in (-11, 9)]
    for i in range(4): a = rad(45 + 90 * i); q = M.Translation(B(0, y, 16.4)) @ M.Rotation(a, 4, "Y") @ M.Translation(B(2.1, 0, 0)); o = b(g, "steel", 0, 0, 0, 2.3, 1.5, .3, bev=0); o.data.transform(q)
@arm("r33")
def _(g): rail(g, 22, 1.2, 1); r = 1.9; y = body(g, r, 41.5, 1.9, y=-2.8); lathe(g, "miso", (0, y, -20.8), (0, 0, 1), [(0, .001), (1, .9), (3, 1.55), (5.4, 1.92)], 20); fins(g, y, r, -3, 13, 1.6, .5, .45); fins(g, y, r, 14.6, 20, 2.6, .4, .55); [ring(g, y, r, z, .4, "miso") for z in (-11, 2)]
@arm("r40")
def _(g): rail(g, 36, 1.3, 1.2); r = 1.55; y = body(g, r, 62, 2.6, y=-2.7); lathe(g, "miso", (0, y, -31.05), (0, 0, 1), [(0, .001), (1.4, .6), (3.6, 1.15), (6.4, 1.57)], 20); fins(g, y, r, -20.5, -16.4, 1.8, .45, .4); fins(g, y, r, 1, 28, 5.4, .62, .34); [ring(g, y, r, z, .5, "miso") for z in (-13, -2, 22)]; fins(g, y, r, 24, 29, 5.6, .1, .8, 2, 45)
@arm("r23")
def _(g): rail(g, 26, 1, .9); r = 1.0; y = body(g, r, 44.6, 2.6, y=-1.9); fins(g, y, r, -15, -13.4, 1.3, .3, .6); fins(g, y, r, -3, 13, 3.0, .62, .3); fins(g, y, r, 15.6, 20.6, 1.9, .4, .5); [ring(g, y, r, z, .35, "miso") for z in (-10, 14)]
@arm("aim9")
def _(g): rail(g, 25); r = .64; y = body(g, r, 30.2, 1.5, y=-1.45); lathe(g, "cglass", (0, y, -15.2), (0, 0, 1), [(0, .001), (.1, .26), (.4, .42)], 12); fins(g, y, r, -11.6, -9, 1.6, .75, .22); fins(g, y, r, 9.6, 14.8, 2.5, .5, .5); [ring(g, y, r, z, .35, q) for z, q in ((-7, "ylw"), (-1, "miso"))]
@arm("aim7")
def _(g): r = 1.0; y = body(g, r, 36.6, 3.2, y=-1.0); fins(g, y, r, -4.6, .6, 3.9, .85, .2); fins(g, y, r, 13.2, 17.8, 3.0, .6, .3); [ring(g, y, r, z, .35, q) for z, q in ((-9.4, "ylw"), (3, "miso"))]
@arm("kh29")
def _(g): rail(g, 24, 1.2, 1); r = 1.95; y = body(g, r, 39, 1.2, "mis", ogive=False, y=-2.9); lathe(g, "cglass", (0, y, -19.7), (0, 0, 1), [(0, .001), (.15, .7), (.6, 1.15), (1, 1.2)], 18); fins(g, y, r, -14.6, -11.8, 1.5, .5, .4); fins(g, y, r, 1, 18.6, 3.6, .55, .42); [ring(g, y, r, z, .5, q) for z, q in ((-9, "ylw"), (0, "miso"))]
@arm("kh25")
def _(g): rail(g, 24, 1, .9); r = 1.38; y = body(g, r, 37, 1.6, y=-2.25); lathe(g, "cglass", (0, y, -18.6), (0, 0, 1), [(0, .001), (.2, .5), (.8, .85)], 16); fins(g, y, r, -13.4, -11, 1.4, .55, .35); fins(g, y, r, 2, 15.6, 2.5, .62, .36); [ring(g, y, r, z, .4, "miso") for z in (-8, 1)]
@arm("fab500")
def _(g): r = 2.0; y = body(g, r, 24.7, 1.3, "miso", 7.5, "miso", y=-2.3); fins(g, y, r * .7, 6.4, 12, 1.4, .3, .7, p="miso"); [b(g, "steel", 0, -.25, z, .5, .6, .9, bev=.08) for z in (-2.5, 2.5)]; [ring(g, y, r, z, .4, "ylw") for z in (-7.4,)]
@arm("mk82")
def _(g): r = 1.37; y = body(g, r, 22, 2.2, "miso", 7, "miso", y=-1.6); fins(g, y, r * .7, 6, 10.8, 1.1, .3, .7, p="miso"); [b(g, "steel", 0, -.2, z, .4, .5, .8, bev=.06) for z in (-2, 2)]; ring(g, y, r, -5.6, .35, "ylw")
@arm("kab500")
def _(g): rail(g, 12, .9, .6); r = 1.75; y = body(g, r, 30.5, 1.1, "miso", ogive=False, y=-2.3); lathe(g, "cglass", (0, y, -15.4), (0, 0, 1), [(0, .001), (.2, .6), (.8, 1.0)], 16); fins(g, y, r, -12.4, -9.4, 1.5, .4, .5, p="miso"); fins(g, y, r, 6, 14.6, 2.3, .4, .55, p="miso"); ring(g, y, r, -7.4, .4, "ylw")
def pod(g, r, L_, n1, n2, rr, col="plain"):
    y = -r - .5; lathe(g, col, (0, y, -L_ / 2), (0, 0, 1), [(0, r * .9), (.5, r), (L_ * .72, r), (L_, r * .5), (L_, .001)], 26); rail(g, L_ * .5, 1, .8); c(g, "hole", (0, y, -L_ / 2 - .01), (0, y, -L_ / 2 - .03), r * .86, n=24, bev=0)
    for k, q in ((n1, r * .64), (n2, r * .3)):
        for i in range(k): t = i * 2 * pi / k; p_ = (q * math.cos(t), y + q * math.sin(t), -L_ / 2 - .04); lathe(g, "steel", p_, (0, 0, -1), [(0, rr), (.12, rr), (.12, rr * .8), (0, rr * .8)], 12, cap=False); lathe(g, "miso", p_, (0, 0, -1), [(-.1, rr * .78), (0, rr * .6), (.25, .001)], 10)
@arm("b8")
def _(g): pod(g, 2.6, 27.6, 13, 6, .42)
@arm("b13")
def _(g): pod(g, 2.05, 35, 5, 0, .64)
@arm("ub32")
def _(g): pod(g, 2.4, 21, 16, 8, .32)
@arm("hydra")
def _(g): pod(g, 2.0, 17, 12, 6, .36)
@arm("ptb")
def _(g): fus(g, "plain", [(-30, 0, -3.2, .1, .1, .1, 2), (-26, 0, -3.2, 1.3, 1.3, 1.3, 2), (-18, 0, -3.2, 2.7, 2.7, 2.7, 2), (-6, 0, -3.2, 3.1, 3.1, 3.1, 2), (8, 0, -3.2, 3.1, 3.1, 3.1, 2), (20, 0, -3.2, 2.2, 2.2, 2.2, 2), (29, 0, -3.2, .4, .4, .4, 2)], 3, 22); fins(g, -3.2, 1.6, 21, 27, 2.4, .5, .5, 2, 0, p="plain"); b(g, "plain", 0, -.2, 0, .9, .8, 9, bev=.1)
@arm("ptb21")
def _(g): fus(g, "plain", [(-27, 0, -2.6, .1, .1, .1, 2), (-22, 0, -2.6, 1.4, 1.4, 1.4, 2), (-10, 0, -2.6, 2.4, 2.4, 2.4, 2), (8, 0, -2.6, 2.4, 2.4, 2.4, 2), (22, 0, -2.6, 1.2, 1.2, 1.2, 2), (27, 0, -2.6, .3, .3, .3, 2)], 3, 20); fins(g, -2.6, 1.2, 18, 25, 2.2, .5, .5, 3, 30, p="plain")
@arm("ataka")            # две трубы с ракетами на конце крыла вертолёта
def _(g): b(g, "plain", 0, -.3, 0, 3.4, .5, 8, bev=.1); [(lathe(g, "miso", (x, -1.3, -9.2), (0, 0, 1), [(0, .66), (.3, .72), (18, .72), (18.4, .6), (18.4, .001)], 16), c(g, "ylw", (x, -1.3, -9.2), (x, -1.3, -9.3), .6, n=16, bev=0), [lathe(g, "steel", (x, -1.3, z), (0, 0, 1), [(0, .8), (.35, .8)], 16) for z in (-5, 5)]) for x in (-.95, .95)]
@arm("hellfire")         # четыре ракеты на раме
def _(g):
    b(g, "steel", 0, -.8, 0, 1.2, 1.6, 9, bev=.12); [b(g, "steel", s * 1.3, y, 0, .3, .3, 12, bev=.04) for s in (-1, 1) for y in (-1.5, -3.9)]; b(g, "steel", 0, -2.7, 0, 2.6, .3, 3, bev=.05); b(g, "steel", 0, -2.4, 0, .4, 3.2, 7, bev=.05)
    for s in (-1, 1):
        for y in (-1.0, -3.4): X = s * 1.6; lathe(g, "miso", (X, y - .1, -8.2), (0, 0, 1), [(0, .001), (.12, .5), (.5, .78), (1, .88), (16, .88), (16.2, .6), (16.2, .001)], 16); lathe(g, "cglass", (X, y - .1, -8.24), (0, 0, 1), [(0, .001), (.12, .48), (.4, .72)], 14); [(lambda a: b(g, "miso", X + math.cos(a) * 1.05, y - .1 + math.sin(a) * 1.05, 6.4, .9 if abs(math.cos(a)) > .9 else .7, .06, 2.6, 0, 0, -math.degrees(a), 0))(rad(45 + 90 * i)) for i in range(4)]
if FILE == "arms":
    for q in ARM: ARM[q]()
    GROUPS = {"arm_" + q: dict(wheel=1) for q in ARM}; ks = sorted(ARM); SHEETS = dict(a=(["arm_" + q for q in ks[::2]], 1024), b=(["arm_" + q for q in ks[1::2]], 1024)); KINDS = dict(arms=dict(parts={}, camo=dict(c=((104, 112, 118),) * 3, size=30, seed=1), sheets=["a", "b"], muzzle=(0, 0, 0)))
