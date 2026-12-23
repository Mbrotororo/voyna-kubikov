"""Начальная комната: зал сбора с воротами Красных и Синих, стоянкой танка и оружейной. Свет запекается, как в ангаре.
blender -b --factory-startup -P tools/hall/hall.py -- shot a b c   снимки art/hall/shot_*.png
blender -b --factory-startup -P tools/hall/hall.py -- export       room.blend, room.glb, parts.json; дальше tools/hall/make.sh
Оси как в игре: ворота в −z, начало в середине пола, 1 единица = 1 стад. Кольца и твёрдые коробки: src/shared/HallPlan.luau."""
import os
ROOM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hangar", "room.py"); SRC = open(ROOM, encoding="utf-8").read(); __file__ = ROOM
exec(compile(SRC.split("# ---------- палуба ----------")[0], "room.py", "exec"), globals())
exec(compile(SRC[SRC.index("def cloth("):SRC.index("def left():")], "room.py", "exec"), globals())
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "art", "hall"); pi = math.pi
W, F, K, H = 58, -42, 42, 30                    # полуширина, перед, зад, высота
P("epox", (112, 114, 112), .55, .1, .75); P("redf", (128, 34, 28), .6, .3, .65); P("bluf", (30, 62, 124), .6, .3, .65); P("conc", (150, 147, 140), .9, .35, .75); P("ol", (92, 100, 78), .75, .4, .6); P("cream", (178, 176, 162), .8, .3, .6)
P("rst", (150, 36, 28), .55, .6, .45); P("bst", (34, 72, 142), .55, .6, .45); P("lampr", (255, 58, 40), 1, 0, 0); P("lampb", (64, 140, 255), 1, 0, 0); P("peg", (74, 70, 62), .85, .3, .4); P("m1", (96, 112, 66), .9, .1, .3); P("m2", (142, 128, 88), .9, .1, .3); P("m3", (70, 106, 124), .6, 0, .1); P("mat", (52, 54, 54), .95, .1, .5)
def stripes(g, x0, x1, z0, z1, y=.03, t=1.0, n=1.9):
    """Рамка из косых жёлто-чёрных полос на полу."""
    for a, d, hor in (((x0 + x1) / 2, z0, 1), ((x0 + x1) / 2, z1, 1), (x0, (z0 + z1) / 2, 0), (x1, (z0 + z1) / 2, 0)):
        L = (x1 - x0) if hor else (z1 - z0); b(g, "yel", a, y, d, L + t if hor else t, .04, t if hor else L + t, 0, 0)
        for i in range(int(L / n)): k = -L / 2 + (i + .5) * n; b(g, "blk", a + (k if hor else 0), y + .012, d + (0 if hor else k), .62, .04, t * 1.36, 45, 0)
def arrow(g, x, z, a, s=1.0):                   # белая стрелка-уголок
    q = At(g, x, z, a); [q.b("line", t * 1.35 * s, .03, .55 * s, 3.5 * s, .05, .95 * s, -t * 36, 0) for t in (-1, 1)]

def floors():
    for i in (0, 1):
        for k in (0, 1):
            g = "floor%d%d" % (i, k); x0, x1 = (-W, 0) if i == 0 else (0, W); z0, z1 = (F - 2, 0) if k == 0 else (0, K); s = -1 if i == 0 else 1; bm = bmesh.new()
            bm.faces.new([bm.verts.new(B(x, 0, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]); o = done(bm, g, "epox", 0); o.data.polygons[0].normal.z < 0 and o.data.flip_normals()
            for x in range(-48, 49, 12):        # швы плит
                if x0 < x < x1: b(g, "blk", x, .0, (z0 + z1) / 2, .12, .03, z1 - z0, 0, 0)
            for z in range(-36, 42, 12):
                if z0 < z < z1: b(g, "blk", (x0 + x1) / 2, .0, z, x1 - x0, .03, .12, 0, 0)
            if k == 0:                          # цветная дорожка к воротам своей стороны
                p = "redf" if s < 0 else "bluf"; b(g, p, s * 30, .012, -30.5, 22, .03, 25, 0, 0); [b(g, "line", s * 30 + t * 11.3, .02, -30.5, .6, .04, 25, 0, 0) for t in (-1, 1)]
                for j in range(3): arrow(g, s * (7.4 + j * 5.2), 1.6 - j * 6.2 - 3, -s * 40, 1.0)
                b(g, "steel", s * 30, .04, -42.2, 26, .1, 2.2, 0, 0); [b(g, "dark", s * 30, .1, -43 + j * .55, 26, .04, .18, 0, 0) for j in range(4)]
            else:
                if i == 1: [arrow(g, 0, 27 - j * 7, 0, 1.15) for j in range(4)]
                b(g, "line", s * 19.2, .02, 17, .5, .04, 46, 0, 0); b(g, "line", s * 33, .02, 40, 28, .04, .5, 0, 0)
def ring(g, x, z, r, p, lamp):
    """Кольцо на полу: стальной обод, цветная полоса, светящийся шов."""
    n = 48 if r > 7 else 32; q = lambda a0, a1, r0, r1, y0, y1, pal, k, bev=0: arcat(g, pal, x, z, r0, r1, y0, y1, a0, a1, k, bev)
    q(0, 360, r - 1.5, r, 0, .16, "dark", n * 2); q(0, 360, r - .62, r - .4, .16, .19, lamp, n * 2)
    for i in range(n): a = 360 / n * i; q(a + .8, a + 360 / n - .8, r - 1.36, r - .8, .16, .185, p if i % 2 == 0 else "line", 2)
    for i in range(12): a = 2 * pi * (i + .5) / 12; c(g, "steel", (x + math.sin(a) * (r - .2), .14, z + math.cos(a) * (r - .2)), (x + math.sin(a) * (r - .2), .22, z + math.cos(a) * (r - .2)), .11, n=8, bev=0)
def arcat(g, p, x, z, r0, r1, y0, y1, a0, a1, n, bev):
    o = arc(g, p, r0, r1, y0, y1, a0, a1, n, bev); o = o or PARTS[g][-1]; o.data.transform(M.Translation(B(x, 0, z))); return o
def rings():
    ring("rings", -30, -24, 9.5, "redf", "lampr"); ring("rings", 30, -24, 9.5, "bluf", "lampb")
    for x, z in ((-26, 17), (26, 7), (26, 26)): ring("rings2", x, z, 5.2, "yel", "lamp")

def front():
    for s in (-1, 1):
        g = "frontL" if s < 0 else "frontR"; z = F; cp, lp, st = ("rst", "lampr", "redf") if s < 0 else ("bst", "lampb", "bluf")
        b(g, "cream", s * 50.7, 15, z - .5, 15.4, 30, 1, 0, 0); b(g, "cream", s * 30, 23.6, z - .5, 26.2, 13, 1, 0, 0); b(g, "ol", s * 50.7, 3, z + .1, 15.4, 6, .5, 0, .05); b(g, "yel", s * 50.7, 6.2, z + .2, 15.4, .3, .6, 0, .03)
        for i in range(4): b(g, "cream", s * (45.2 + i * 3.7), 18, z + .15, .5, 24, .5, 0, .06)
        # рама ворот цвета стороны, лампы по краю, направляющие, барабан шторы
        for t in (-1, 1):
            x = s * 30 + t * 13.9; b(g, cp, x, 9, z + .5, 1.9, 18, 2.6, 0, .12); b(g, "dark", x - t * 1.05, 8.6, z + .4, .5, 17.2, 1.4, 0, .04); b(g, lp, x, 9.6, z + 1.86, .34, 14.6, .12, 0, 0); b(g, "dark", x, 9.6, z + 1.8, .7, 15, .14, 0, .02)
            b(g, "yel", x, 1.7, z + 1.78, 1.94, 3.2, .1, 0, 0); [b(g, "blk", x, .55 + j * .95, z + 1.84, 1.9, .42, .08, 0, 0, 0, 24 * t) for j in range(4)]; b(g, "conc", x, .3, z + .6, 2.6, .6, 3.4, 0, .1)
        b(g, cp, s * 30, 18.9, z + .7, 30, 3.4, 3, 0, .18); b(g, "dark", s * 30, 17.05, z + .3, 25.6, .5, 1.8, 0, .06); [b(g, cp, s * 30 - 13 + i * 3.71, 18.9, z + 2.24, .5, 2.9, .3, 0, .06) for i in range(8)]; b(g, lp, s * 30, 17.5, z + 2.26, 24, .3, .12, 0, 0)
        for i in range(3): b(g, "steel", s * 30, 16.6 - i * .62, z + .1, 25.8, .56, .3, 0, .06)     # низ поднятой шторы
        b(g, "yel", s * 30, 14.75, z + .1, 25.8, .5, .4, 0, .04); [b(g, "blk", s * 30 - 12 + i * 1.9, 14.75, z + .12, .8, .52, .4, 0, 0, 0, 30) for i in range(13)]
        # табло на кронштейнах: рамка, сам экран рисует игра
        b(g, "dark", s * 30, 24.3, z + 2.6, 24, 6.8, 1.2, 0, .16); b(g, "blk", s * 30, 24.3, z + 3.24, 22.8, 5.7, .06, 0, 0); [b(g, "steel", s * 30 + t * 9, 24.3, z + 1.1, .8, 5, 2, 0, .06) for t in (-1, 1)]; [b(g, "steel", s * 30 + t * 11.7, 24.3 + u * 3.1, z + 3.24, .3, .3, .1, 0, 0) for t in (-1, 1) for u in (-1, 1)]
        w(g, "cable", [(s * 30 + 8, 28.6, z + 1.8), (s * 30 + 9.4, 29.3, z + 1.4), (s * 30 + 10, 30, z + 1)], .13, 5, 6)
        # штанга флага на торцевой стене, пульт ворот, сирена
        b(g, "steel", s * 50.6, 22.3, z + 1, 13.4, .3, .3, 0, .06); [(b(g, "dark", s * 50.6 + t * 6.2, 22.3, z + .6, .5, .9, 1, 0, .06), w(g, "steel", [(s * 50.6 + t * 6.2, 22.3, z + 1), (s * 50.6 + t * 6.2, 14.6, z + 1)], .07, 0, 5)) for t in (-1, 1)]; b(g, "steel", s * 50.6, 14.5, z + 1, 13, .2, .2, 0, .04)
        x = s * 46.6; b(g, "yel", x, 5, z + .8, 2, 3, 1, 0, .1); [c(g, q, (x, 6 - j * .95, z + 1.3), (x, 6 - j * .95, z + 1.5), .3, n=14) for j, q in enumerate(("red", "green", "blk"))]; w(g, "cable", [(x, 6.4, z + .6), (x, 12, z + .5), (x - s * 1.6, 17, z + .6)], .15, 5, 6)
        [(c(g, "dark", (s * 30 + t * 13.8, 20.6, z + 1.4), (s * 30 + t * 13.8, 21.1, z + 1.4), .8, n=18), c(g, lp, (s * 30 + t * 13.8, 21.1, z + 1.4), (s * 30 + t * 13.8, 22, z + 1.4), .56, .4, 16)) for t in (-1, 1)]
        b(g, "red", s * 54.6, 3.4, z + 1, 3, 3.6, 1.2, 0, .08); b(g, "white", s * 54.6, 3.4, z + 1.64, 1.7, 1.7, .05, 0, 0); b(g, "red", s * 54.6, 3.4, z + 1.7, 1.2, .36, .05, 0, 0); b(g, "red", s * 54.6, 3.4, z + 1.7, .36, 1.2, .05, 0, 0)
    g = "frontM"; z = F                         # середина: окно на аэродром, пульт дежурного
    for s in (-1, 1): b(g, "conc", s * 14.6, 15, z, 5.4, 30, 3, 0, .15); b(g, "yel", s * 14.6, 2, z + 1.6, 5.3, 4, .1, 0, 0); [b(g, "blk", s * 14.6, .6 + j * 1.15, z + 1.66, 5.2, .55, .08, 0, 0, 0, 14 * s) for j in range(4)]; b(g, "dark", s * 14.6, 21, z + 1.7, 3, 3, .5, 0, .2); [c(g, "grill", (s * 14.6, 21 + t * .7, z + 1.9), (s * 14.6, 21 + t * .7, z + 2.05), .55, n=18, bev=0) for t in (-1, 1)]
    b(g, "cream", 0, 24, z - .5, 24, 12.2, 1, 0, 0); b(g, "conc", 0, 2, z - .3, 24, 4, 1.6, 0, .1); b(g, "dark", 0, 4.2, z, 24, .5, 2.6, 0, .08); b(g, "dark", 0, 17.9, z + .1, 24, .8, 1.8, 0, .06)
    [b(g, "dark", -12 + i * 4.8, 11, z, .45, 13.6, 1, 0, .05) for i in range(6)]; b(g, "dark", 0, 11, z, 24, .35, .8, 0, .04)
    for i in range(3): b(g, "dark", -7.6 + i * 7.6, 26, z + 1.4, 6.6, 4.4, .8, 0, .12); b(g, "scr" if i != 1 else "grill", -7.6 + i * 7.6, 26, z + 1.84, 5.8, 3.6, .06, 0, 0); [b(g, "dark", -7.6 + i * 7.6 - 2.4 + j * 1.2, 26, z + 1.88, .05, 3.5, .03, 0, 0) for j in range(5)]; [b(g, "dark", -7.6 + i * 7.6, 24.8 + j * .8, z + 1.88, 5.7, .05, .03, 0, 0) for j in range(4)]
    q = At(g, 0, z + 4.4, 0); q.b("ol", 0, 1.7, 0, 20, 3.4, 3, 0, .12); q.b("dark", 0, 3.6, .1, 20.6, .4, 3.8, 0, .08); [q.b("grill", -8 + i * 4, 1.8, 1.53, 2.6, 1.8, .06, 0, 0) for i in range(5)]
    for i in range(4): q.b("dark", -7.2 + i * 4.8, 5.2, -.7, 3, 2.2, .5, 0, .1, -8); q.b("scr", -7.2 + i * 4.8, 5.2, -.42, 2.6, 1.8, .06, 0, 0, -8); q.b("grey", -7.2 + i * 4.8, 3.9, .9, 2.4, .16, .9, 0, .04); [q.c(("red", "yel", "green")[j], (-5.4 + i * 4.8 + j * .4 - .3, 3.8, 1.3), (-5.4 + i * 4.8 + j * .4 - .3, 3.98, 1.3), .13, n=10, bev=0) for j in range(3)]

def side(s):
    g = "sideL" if s < 0 else "sideR"; x = s * W; zc, L = 0, K - F
    b(g, "cream", x + s * .5, 15, zc, 1, 30, L, 0, 0); b(g, "ol", x - s * .15, 3, zc, .5, 6, L, 0, .05); b(g, "yel", x - s * .3, 6.15, zc, .5, .3, L, 0, .03)
    for i in range(int(L / 4.2)): b(g, "cream", x - s * .15, 17.5, F + 2.1 + i * 4.2, .6, 22, .5, 0, .06)
    for i in range(7):
        z = F + 1 + i * 13.6; b(g, "beam", x - s * 1.4, 14, z, .4, 28, 2, 0, .04); [b(g, "beam", x - s * .7, 14, z + t * .9, 1.8, 28, .35, 0, .04) for t in (-1, 1)]; b(g, "yel", x - s * 1.5, 2.2, z, .5, 4.4, 2.06, 0, 0); [b(g, "blk", x - s * 1.56, .7 + j * 1.1, z, .46, .5, 2.04, 0, 0, 24) for j in range(4)]
        w(g, "beam", [(x - s * 1.4, 21, z), (x - s * 6.4, 28.4, z)], .28, 0, 8)
    for y, r, p in ((21.2, .42, "red"), (22.3, .3, "blue"), (23.1, .26, "yel")): c(g, p, (x - s * 2, y, F), (x - s * 2, y, K), r, n=12, bev=0); [c(g, "steel", (x - s * 2, y, F + 4 + j * 8.4), (x - s * 2, y, F + 4.4 + j * 8.4), r + .1, n=12, bev=.02) for j in range(10)]
    c(g, "steel", (x - s * 3.6, 26.4, F), (x - s * 3.6, 26.4, K), 1.4, n=22, bev=0); [c(g, "beam", (x - s * 3.6, 26.4, F + 2 + j * 6.2), (x - s * 3.6, 26.4, F + 2.4 + j * 6.2), 1.55, n=22, bev=.03) for j in range(14)]; [b(g, "grill", x - s * 4.6, 25.4, F + 8 + j * 16, 1.4, .3, 3, 0, 0, 0, s * 40) for j in range(5)]
def left():
    """Стоянка танка: рифлёный настил, верстак, тележки, лебёдка."""
    g = "plat"; b(g, "dark", -43, .12, 17, 21, .3, 37, 0, .06); b(g, "tread", -43, .3, 17, 20, .1, 36, 0, 0); stripes(g, -53, -33, -1, 35, .34, .9, 1.7)
    g = "left"; q = At(g, 0, 0)
    q.b("wood2", -55.2, 4, -14, 4.6, .4, 17, 0, .05); [q.b("dark", -55.2 + t * 1.8, 2, -14 + u * 7.8, .4, 4, .4, 0, .03) for t in (-1, 1) for u in (-1, 0, 1)]; q.b("red", -55, 1.8, -10, 3.8, 3.4, 5, 0, .1); [q.b("steel", -53.05, .9 + j * .8, -10, .12, .12, 3, 0, .02) for j in range(4)]; q.b("grey", -55, 1.8, -17, 3.8, 3.2, 5, 0, .1)
    q.b("peg", -56.1, 8.6, -14, .3, 6, 17, 0, .03)
    for j in range(15): zz = -21.6 + j * 1.08; h = R.uniform(1.1, 2.8); q.b(R.choice(("steel", "dark", "red", "yel")), -55.8, 10.8 - h / 2, zz, .2, h, .28, 0, .04); q.b("dark", -55.8, 10.8 - h, zz, .24, .5, .6, 0, .05)
    q.b("dark", -54.6, 4.8, -18, 1.6, 1.2, 2.2, 0, .1); q.c("steel", (-54.6, 5, -19.4), (-54.6, 5, -16.6), .3, n=12); q.b("steel", -54.4, 4.3, -8.4, 1.8, .16, .3, 30, .03); q.c("red", (-55.6, 4.2, -11.4), (-55.6, 5.3, -11.4), .4, n=14); q.b("lamp", -55.5, 12.4, -14, .7, .3, 14, 0, 0); q.b("dark", -55.7, 12.7, -14, 1.1, .3, 14.6, 0, .04)
    o = At(g, -30.4, 36, 0); o.b("red", 0, 2.5, 0, 5.2, 3.6, 2.8, 0, .1); [(o.b("red", 0, 1.1 + j * .62, -1.42, 4.8, .54, .12, 0, .03), o.b("steel", 0, 1.26 + j * .62, -1.52, 3.6, .1, .12, 0, 0)) for j in range(6)]; o.b("dark", 0, 4.4, 0, 5.4, .2, 3, 0, .04); [o.wheel(t * 2.1, .45, u, .45, .35) for t in (-1, 1) for u in (-1, 1)]; o.b("grey", -1.2, 5, .1, 2.2, 1, 1.2, 8, .08)
    for i, (x, z, p) in enumerate(((-55.6, 38.6, "olive"), (-52.8, 39, "olive"), (-54.4, 36, "red"), (-50, 39.2, "blue"))): c(g, p, (x, .1, z), (x, 3.7, z), 1.2, n=24, bev=.08); [c(g, p, (x, y, z), (x, y + .16, z), 1.27, n=24, bev=.02) for y in (1.2, 2.4)]
    for i, (x, z, h) in enumerate(((-55.4, 5, 3), (-55.4, 24, 2), (-55.2, 29, 3))): [(c(g, "rub", (x, .1 + j * 1.45, z), (x, 1.45 + j * 1.45, z), 2.1, n=28, bev=.35), c(g, "dark", (x, .1 + j * 1.45, z), (x, 1.5 + j * 1.45, z), 1, n=18)) for j in range(h)]
    w(g, "hose", [(-55.8, 4, 12), (-54.6, 1, 13), (-53.6, .5, 15), (-52, .5, 13.6), (-51.4, .5, 17), (-53.6, .5, 19)], .2, 8, 8)
def right():
    """Оружейная: щиты под оружие на стене, прилавок, ящики; подиум с формой."""
    g = "arm"; q = At(g, -1.3, 0)
    for k in range(3):
        z = -8 + k * 11.4; q.b("peg", 57, 11.4, z, .5, 11, 10.8, 0, .04); [q.b("steel", 56.8, y, z, .3, .4, 11, 0, .04) for y in (6, 16.9)]; [q.b("steel", 56.8, 11.4, z + t * 5.4, .3, 11, .4, 0, .04) for t in (-1, 1)]; q.b("dark", 55.6, 17.9, z, 1.4, .4, 9, 0, .05); q.b("lamp", 55.6, 17.66, z, .9, .14, 8.4, 0, 0)
        for y in (7.6, 10.4, 13.2, 16): [q.b("dark", 56.4, y - .5, z + t * 1.7, .9, .22, .3, 0, .03) for t in (-1, 1)]
    q.b("ol", 49.6, 1.9, 3.4, 3.4, 3.8, 32, 0, .1); q.b("wood", 49.6, 4, 3.4, 4.2, .4, 32.8, 0, .06); [q.b("dark", 47.86, 1.9, -11 + i * 4.1, .1, 3, 3.6, 0, .06) for i in range(8)]; [q.b("steel", 47.78, 3, -11 + i * 4.1, .1, .16, 1.2, 0, .02) for i in range(8)]; q.b("yel", 47.8, .35, 3.4, .1, .5, 31.8, 0, 0); q.b("mat", 49.4, 4.24, 3.4, 3.2, .08, 14, 0, .02)
    for z, p in ((-10, "olive"), (15.6, "olive")): q.b(p, 49.8, 5, z, 2.4, 1.6, 4, 6, .12); q.b("dark", 49.8, 5.3, z, 2.46, .16, 4.06, 6, .02)
    for i in range(5): q.c("brass", (49 + i * .34, 4.2, -5.6 + (i % 2) * .4), (49 + i * .34, 5.1, -5.6 + (i % 2) * .4), .13, n=10)
    g = "arm2"; q = At(g, 0, 0)
    q.b("dark", 50.4, .4, 30.6, 13.6, .8, 13.6, 0, .1); q.b("tread", 50.4, .84, 30.6, 13, .1, 13, 0, 0); q.b("yel", 43.55, .45, 30.6, .1, .5, 13.6, 0, 0); q.b("yel", 50.4, .45, 23.75, 13.6, .5, .1, 0, 0)
    for i in range(5): z = 25 + i * 2.8; q.b("blue" if i % 2 else "grey", 57 - .6, 5, z, 2.4, 8.4, 2.7, 0, .06); [q.b("grill", 55.18, 8 - j * .3, z + .5, .06, .13, 1, 0, 0) for j in range(4)]; q.b("steel", 55.14, 5, z - .9, .1, .9, .14, 0, .02)
    for x, z, a in ((38.6, 38.6, 6), (33, 39, -8)): crate(q, x, 0, z, 5, 3.4, 4.2, a, "olive" if x < 35 else None)
    crate(q, 38, 3.4, 38.6, 3.8, 2.6, 3.4, -9)
def back():
    g = "back"; z = K; b(g, "cream", 0, 15, z + .5, 2 * W, 30, 1, 0, 0); b(g, "ol", 0, 3, z - .1, 2 * W, 6, .5, 0, .05); b(g, "yel", 0, 6.2, z - .2, 2 * W, .3, .6, 0, .03); [b(g, "cream", -56 + i * 4.3, 17.5, z - .15, .5, 22, .5, 0, .06) for i in range(27)]
    b(g, "dark", 0, 5.4, z - .3, 11, 10.8, .6, 0, .08); [(b(g, "green", t * 2.6, 5, z - .7, 5, 9.8, .3, 0, .06), b(g, "glass", t * 2.6, 7.4, z - .9, 2.4, 2.4, .1, 0, 0), b(g, "steel", t * .7, 4.8, z - 1, .24, 2, .3, 0, .05), b(g, "yel", t * 2.6, .9, z - .88, 4.6, 1.2, .06, 0, 0)) for t in (-1, 1)]; b(g, "dark", 0, 12, z - .8, 5, 1.6, .8, 0, .1); b(g, "scr", 0, 12, z - 1.22, 4.4, 1.1, .06, 0, 0)
    for s in (-1, 1):                           # карта и доска объявлений, лавки, огнетушители
        b(g, "wood2", s * 16.5, 12.6, z - .5, 15, 9, .4, 0, .06); b(g, "paper" if s < 0 else "peg", s * 16.5, 12.6, z - .74, 14, 8, .08, 0, 0)
        if s < 0:
            for i in range(26): b(g, R.choice(("m1", "m1", "m2", "m2", "m3")), s * 16.5 + R.uniform(-5.6, 5.6), 12.6 + R.uniform(-2.8, 2.8), z - .8 - i * .001, R.uniform(1, 3.2), R.uniform(.8, 2), .02, 0, 0, 0, R.uniform(0, 90))
            [w(g, p, [(s * 16.5 + x0, 12.6 + y0, z - .88), (s * 16.5 + (x0 + x1) / 2 + .6, 12.6 + (y0 + y1) / 2 + .8, z - .88), (s * 16.5 + x1, 12.6 + y1, z - .88)], .07, 5, 5) for p, x0, y0, x1, y1 in (("red", -5, -2, 1, 1.6), ("red", -4.6, 1.4, .6, 2.6), ("blue", 5, 2.4, .8, -.8), ("blue", 5.4, -2, 1.4, -2.4))]
        else:
            for i in range(11): b(g, "paper", s * 16.5 - 5.6 + (i % 6) * 2.25, 14.4 - (i // 6) * 3.7, z - .82, 1.7, 2.3 + R.uniform(-.4, .4), .04, 0, 0, 0, R.uniform(-5, 5)); [b(g, "grill", s * 16.5 - 5.6 + (i % 6) * 2.25, 15 - (i // 6) * 3.7 - j * .3, z - .86, 1.2, .07, .02, 0, 0) for j in range(4)]
        for u in (0, 1):
            q = At(g, s * (12 + u * 9.6), z - 3.2, 0); [q.b("wood", 0, 2, -.6 + j * .62, 8.6, .22, .5, 0, .03) for j in range(3)]; [q.b("dark", t * 3.4, 1, 0, .3, 2, 1.8, 0, .04) for t in (-1, 1)]
        [(c(g, "red", (s * 7.4 + s * j * 1.1, .4, z - 1.2), (s * 7.4 + s * j * 1.1, 2.6, z - 1.2), .44, n=16, bev=.1), c(g, "blk", (s * 7.4 + s * j * 1.1, 2.6, z - 1.2), (s * 7.4 + s * j * 1.1, 3.1, z - 1.2), .15, n=8)) for j in range(2)]
        b(g, "grey", s * 41, 9.6, z - 1, 4, 5, 1.4, 0, .08); b(g, "dark", s * 41, 9.6, z - 1.74, .08, 4.4, .06, 0, 0); [w(g, "cable", [(s * 41 - 1 + j * .6, 12, z - .9), (s * 41 - 1 + j * .6, 18, z - .8), (s * 41 - 1 + j * .6, 27, z - .8)], .12, 0, 6) for j in range(4)]
def table():
    """Стол с рельефной картой боя посреди зала."""
    g = "table"; q = At(g, 0, -20, 0); q.b("ol", 0, 1.6, 0, 12, 3, 6.6, 0, .14); q.b("dark", 0, 3.3, 0, 14, .5, 8.6, 0, .1); q.b("wood2", 0, 3.7, 0, 13.6, .4, 8.2, 0, .06); [q.b("grill", t * 3, 1.7, 3.33, 3.6, 1.8, .06, 0, 0) for t in (-1, 1)]; [q.b("grill", t * 3, 1.7, -3.33, 3.6, 1.8, .06, 0, 0) for t in (-1, 1)]
    bm = bmesh.new(); N, D = 44, 26; hh = lambda u, v: .22 + max(0, .9 * math.sin(u * 5.1 + 1) * math.sin(v * 4.2 + .6)) * (abs(u - .5) * 2) ** .7 + .1 * math.sin(u * 23) * math.sin(v * 19) * abs(u - .5) * 2
    vs = [[bm.verts.new(B(-6.2 + 12.4 * i / N, 3.8 + (hh(i / N, j / D) if 0 < i < N and 0 < j < D else 0), -20 - 3.6 + 7.2 * j / D)) for j in range(D + 1)] for i in range(N + 1)]; [bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j])) for i in range(N) for j in range(D)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); done(bm, g, "m1", 0, 1, 50)
    q.b("m3", .4, 4.03, 0, .7, .06, 7, 12, 0); q.b("m2", 0, 4.06, .4, 12, .05, .34, 6, 0)
    for i in range(16): x, z = R.uniform(-2.2, 2.2), R.uniform(-2.6, 2.6); q.b(R.choice(("grey", "white", "cream")), x, 4.2, z, R.uniform(.25, .5), R.uniform(.3, .7), R.uniform(.25, .5), R.uniform(0, 40), .02)
    for s, p in ((-1, "red"), (1, "blue")): [(q.c("steel", (s * x, 4, z), (s * x, 5.4, z), .04, n=6, bev=0), q.b(p, s * x + .32, 5.2, z, .6, .4, .04, 0, 0)) for x, z in ((5, -2), (4.4, 1.6), (3.2, -.4))]
    q.c("yel", (4.8, 4.1, 3), (6.6, 4.1, 3.3), .09, n=6); q.b("paper", -5.6, 3.95, 3.3, 1.6, .04, 1.2, 14, 0)
    g = "tarps"; cloth(g, "tarp2", -44, -10.5, 8, 9, 4.4, 7, 24, 3); crate(At(g, 0, 0), 52, 0, -22, 6, 4, 5, 6); crate(At(g, 0, 0), 53, 0, -28, 5, 3, 5, -8); crate(At(g, 0, 0), 52.4, 4, -22, 4.4, 2.6, 4, -12); q = At(g, 0, 0); [q.b("olive", 46.4 + i * 1.5, 1.5, -26, 1.1, 2.8, 2.1, 0, .16) for i in range(3)]
def roof():
    for k in (0, 1):
        g = "roof%d" % k; z0, z1 = (F, 0) if k == 0 else (0, K); zc, L = (z0 + z1) / 2, z1 - z0; b(g, "wall2", 0, 30.6, zc, 2 * W + 2, .8, L, 0, 0); [b(g, "wall2", -56 + i * 4, 30, zc, .7, .5, L, 0, .03) for i in range(29)]
        for i in range(3):
            z = z0 + 7 + i * 14; b(g, "beam", 0, 29.6, z, 2 * W, .4, 2, 0, .04); b(g, "beam", 0, 26.8, z, 2 * W, .4, 1.6, 0, .04); [w(g, "beam", [(-56 + j * 4, 27 if j % 2 else 29.4, z), (-52 + j * 4, 29.4 if j % 2 else 27, z)], .16, 0, 6) for j in range(28)]
            for x in (-42, -21, 0, 21, 42): b(g, "dark", x, 25.9, z, 1.9, .7, 8.4, 0, .1); b(g, "lamp", x, 25.5, z, 1.4, .24, 8, 0, 0); [w(g, "steel", [(x, 26.2, z + t * 3.4), (x, 29.4, z + t * 3.4)], .07, 0, 5) for t in (-1, 1)]
        for x, r, p in ((-31, .9, "steel"), (-28.6, .4, "red"), (10.6, .5, "yel"), (31, 1.1, "steel"), (33.4, .35, "blue")): c(g, p, (x, 25.8, z0), (x, 25.8, z1), r, n=14, bev=0); [c(g, "beam", (x, 25.8, z0 + 3 + j * 7), (x, 25.8, z0 + 3.4 + j * 7), r + .12, n=14, bev=.02) for j in range(6)]
for f in (floors, rings, front, left, right, back, table, roof): f()
side(-1); side(1)

# материалы, склейка и запекание те же, что у ангара; окрашенные лампы светят своим цветом
S2 = SRC[SRC.index("def nodes_room():"):]; S2 = S2.replace('if n in ("sky", "lamp", "scr")', 'if n in ("sky", "lamp", "scr", "lampr", "lampb")').replace('{"sky": 3.2, "lamp": 5, "scr": 1.2}[n]', '{"sky": 3.2, "lamp": 5, "scr": 1.2, "lampr": 6, "lampb": 6}[n]').replace('{"sky": 1.5, "lamp": 1.8, "scr": 1.0}[n]', '{"sky": 1.5, "lamp": 1.8, "scr": 1.0, "lampr": 1.5, "lampb": 1.5}[n]')
S2 = S2.replace('"hangar_" + g', '"hall_" + g').replace("for x in (-25, 32) for y in (1.5, 45) for z in (6, 82)]", "for x in (-50, 0, 50) for y in (2, 24) for z in (-38, 0, 44)]").replace('g in ("ring", "disc")', 'g in ("rings", "rings2", "plat")').replace("ANGAR", "ZAL")
i = S2.index("for x in (-40, -20, 0, 20, 40):\n"); j = S2.index('sc.render.engine = "CYCLES"'); LIGHT = '''
for x in (-42, -21, 0, 21, 42):
    for z in (-35, -21, -7, 7, 21, 35): area((x, 25.2, z), (x, 0, z), 2.4, 8, 760, (1, .9, .74), 125)
for s in (-1, 1): area((s * 30, 8.6, F - 1.5), (s * 26, 3, 0), 25, 16, 9000, (1, .8, .62)); area((s * 30, 16.6, F + 3.4), (s * 30, 0, F + 12), 24, .6, 1500, (1, .22, .14) if s < 0 else (.2, .46, 1)); area((s * 50, 24, F + 8), (s * 50, 18, F), 10, 2, 420, (1, .95, .86))
area((0, 11, F - 1.5), (0, 3, 0), 23, 13, 6500, (1, .82, .66)); area((55, 17.2, 3), (57, 9, 3), 1, 30, 700, (1, .9, .74)); area((-55.6, 12, -14), (-56, 4, -14), 1, 14, 260, (1, .92, .8)); area((0, 24, 44), (0, 6, 0), 70, 8, 3000, (.92, .96, 1))
s = bpy.data.lights.new("s", "SUN"); s.energy = 10; s.color = (1, .62, .32); s.angle = .012; q = bpy.data.objects.new("s", s); q.rotation_euler = (B(.31, -.28, .91) - B(0, 0, 0)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(q)
'''
S2 = S2[:i] + LIGHT.lstrip("\n") + S2[j:]
a_, b_ = S2.index('    for n, p, to in ['), S2.index('        cam.location = B(*p)'); S2 = S2[:a_] + '    for n, p, to in [q for q in (("a", (0, 9, 40), (0, 7, -10)), ("b", (-6, 12, 8), (-46, 4, 10)), ("c", (8, 12, 8), (52, 6, 12)), ("d", (0, 12, -34), (0, 6, 30)), ("e", (0, 7, 4), (-30, 9, -34))) if q[0] in A]:\n' + S2[b_:]
S2 = S2.replace('sc.cycles.device = "CPU"', 'sc.cycles.device = "GPU"; pf_ = bpy.context.preferences.addons["cycles"].preferences; pf_.compute_device_type = "OPTIX"; pf_.get_devices(); [setattr(d_, "use", d_.type == "OPTIX") for d_ in pf_.devices]').replace("math.radians(62)", "math.radians(84)")
exec(compile(S2, "room.py", "exec"), globals())
