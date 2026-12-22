# Снайпер: лохматая накидка с капюшоном, трава и лоскуты, шарф на лице. Расцветки: трава, снег, песок.
exec(compile(open(HERE_ + "/army.py", encoding="utf-8").read(), "army.py", "exec"), globals()); import random
def _s(k, g1, g2, g3, t, sc, **q): v = _v(k, **q); li = lambda w, d=34: tuple(min(255, x + d) for x in w); v["pal"].update({"grass": (g1, .9, 0, li(g1), .3), "grassd": (g2, .92, 0, li(g2), .3), "burlap": (g3, .95, 0, li(g3), .3), "twig": (t, .9, 0, li(t), .3), "scarf": (sc, .95, 0, li(sc), .3)}); return v
VAR = {"trava": _s("les", (92, 104, 48), (52, 64, 32), (128, 108, 70), (78, 62, 42), (66, 74, 46), a=(84, 90, 62), b=(60, 66, 45), c=(70, 76, 52), bt=(62, 50, 38)), "sneg": _s("sneg", (232, 235, 238), (176, 184, 192), (206, 208, 206), (112, 104, 96), (214, 218, 222), a=(206, 209, 212), b=(176, 181, 186), c=(190, 194, 198), bt=(120, 120, 122), pd=(170, 174, 178)),
       "pesok": _s("pesok", (196, 166, 112), (142, 114, 74), (216, 192, 146), (104, 82, 56), (176, 146, 102), a=(170, 142, 100), b=(142, 116, 80), c=(154, 127, 88), bt=(150, 118, 78), so=(70, 58, 44), pd=(120, 98, 68))}
def fur(g, n, f, L, w=(.03, .055), mats=("grass", "grass", "grassd", "burlap", "twig"), seed=1):
    """n лоскутов: f(u, v) -> точка и направление наружу."""
    r = random.Random(seed)
    for i in range(n):
        a, o = f(r.random(), r.random()); a, o = V(a), V(o); d = (o * r.uniform(.35, .75) + V((r.uniform(-.45, .45), r.uniform(-.45, .45), -1))).normalized(); leaf(g, r.choice(mats), a, a + d * r.uniform(*L), r.uniform(*w), r.uniform(.02, .07))
def around(w, d, z0, z1, y0=-1.0):
    def f(u, v):
        a = 2 * pi * u; x, y = sq(a, .3); y = max(y, y0); return (x * w, y * d, z0 + (z1 - z0) * v), (x, y, .1)
    return f
def build():
    h = "head"; low = edge([(270, .3), (238, .22), (302, .22), (216, -.3), (324, -.3), (180, -.62), (0, -.62), (90, -.66)]); dome(h, "scarf", .69, .72, .76, low, z0=.12, e=.72, thick=.08, flare=.1)
    tub(h, "scarf", [(-.66, .64, .64, .24), (-.56, .655, .67, .24), (-.3, .635, .66, .24), (-.2, .615, .64, .24)], .03, 2); [tub(h, "scarf", [(z, .66, .69, .25), (z + .07, .668, .7, .25), (z + .13, .655, .685, .25)], .025, 2) for z in (-.6, -.42)]
    def hood(u, v): a = 2 * pi * u; x, y = sq(a, .72); t = (1 - v ** 2.4) ** .5; z = .1 + .64 * v; return (x * .7 * t, y * .73 * t, z), (x * t, y * t, .3 + v)
    fur(h, 150, hood, (.24, .5), seed=3); fur(h, 60, lambda u, v: ((math.cos(pi * u) * .72, abs(math.sin(pi * u)) * .74, -.05 - .45 * v), (math.cos(pi * u), abs(math.sin(pi * u)), .1)), (.24, .46), seed=4)
    for s in (-1, 1): [leaf(h, "twig", (s * .3, .1, .66), (s * (.42 + .1 * k), .2 - .14 * k, 1.08 - .06 * k), .022) for k in range(3)]; [leaf(h, "grass", (s * .34, .12 - .1 * k, .7), (s * (.6 + .05 * k), .3 - .2 * k, 1.0), .05, .04) for k in range(3)]
    c = "chest"; tub(c, "camo", [(-.86, .985, .52, .1), (.55, .985, .52, .12), (.79, .95, .5, .14), (.87, .7, .42, .14)], .03, 2); tub(c, "scarf", [(.2, 1.02, .62, .16), (.5, 1.03, .64, .18), (.84, .97, .58, .18), (.98, .6, .5, .18)], .05, 2)
    fur(c, 170, around(1.0, .62, .15, .86), (.3, .62), seed=5); fur(c, 150, around(.97, .55, -.7, .3), (.3, .6), seed=6); fur(c, 50, lambda u, v: (((u - .5) * 1.7, (v - .5) * 1.0, .93), ((u - .5) * 2, (v - .5) * 2, .8)), (.25, .45), seed=7)
    b = "belt"; belt(b); fur(b, 50, lambda u, v: (((u - .5) * 1.8, .56, .12), (0, 1, 0)), (.35, .6), seed=8)
    uarm("uarm"); fur("uarm", 95, around(.54, .54, -.3, .6), (.28, .52), seed=9); larm("larm"); fur("larm", 55, around(.53, .53, -.05, .5, -.6), (.24, .44), seed=10)
    uleg("uleg"); fur("uleg", 50, around(.52, .52, -.2, .6), (.26, .46), seed=11); lleg("lleg", pad="geard"); fur("lleg", 24, around(.52, .52, .1, .5, .1), (.24, .4), seed=12); foot("foot")
