"""Начальная комната: зал сбора с воротами Красных и Синих, стоянкой танка и оружейной. Свет запекается, как в ангаре.
blender -b --factory-startup -P tools/hall/hall.py -- shot a b c   снимки art/hall/shot_*.png
blender -b --factory-startup -P tools/hall/hall.py -- export       room.blend, room.glb, parts.json; дальше tools/hall/make.sh
Оси как в игре: ворота в −z, начало в середине пола, 1 единица = 1 стад. Кольца и твёрдые коробки: src/shared/HallPlan.luau."""
import os
ROOM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hangar", "room.py"); SRC = open(ROOM, encoding="utf-8").read(); __file__ = ROOM
exec(compile(SRC.split("# ---------- палуба ----------")[0], "room.py", "exec"), globals())
exec(compile(SRC[SRC.index("def cloth("):SRC.index("def left():")], "room.py", "exec"), globals())
ROOT_ = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(ROOT_, "art", "hall"); pi = math.pi
W, F, K, H = 58, -42, 42, 30                    # полуширина, перед, зад, высота
P("exit", (34, 150, 92), 1, 0, 0); P("rel", (110, 120, 70), .95, 0, 0); P("flg", (200, 200, 200), .85, 0, 0); P("hs1", (186, 160, 130), .85, .1, .1); P("rf1", (150, 66, 44), .85, .1, .1); P("rf2", (104, 78, 60), .85, .1, .1); P("rf3", (92, 94, 98), .8, .1, .1); P("winb", (44, 58, 70), .3, 0, 0); P("tr1", (52, 78, 38), .95, 0, 0); P("tr2", (74, 98, 46), .95, 0, 0); P("pf", (20, 30, 28), .5, 0, 0); P("pb", (200, 190, 160), .85, 0, .15); P("epox", (118, 118, 113), .55, .1, .1); P("redf", (128, 34, 28), .6, .3, .65); P("bluf", (30, 62, 124), .6, .3, .65); P("conc", (150, 147, 140), .9, .35, .75); P("ol", (92, 100, 78), .75, .4, .6); P("cream", (178, 176, 162), .8, .3, .6)
P("linw", (196, 190, 172), .8, .2, 1.1); P("seam", (74, 72, 68), .9, 0, .5); P("bolt", (126, 124, 116), .5, .5, .5); P("rst", (150, 36, 28), .55, .6, .45); P("bst", (34, 72, 142), .55, .6, .45); P("lampr", (255, 58, 40), 1, 0, 0); P("lampb", (64, 140, 255), 1, 0, 0); P("peg", (74, 70, 62), .85, .3, .4); P("m1", (96, 112, 66), .9, .1, .3); P("m2", (142, 128, 88), .9, .1, .3); P("m3", (70, 106, 124), .6, 0, .1); P("mat", (52, 54, 54), .95, .1, .5)
def stripes(g, x0, x1, z0, z1, y=.03, t=1.0, n=1.9):
    """Рамка из косых жёлто-чёрных полос на полу."""
    for a, d, hor in (((x0 + x1) / 2, z0, 1), ((x0 + x1) / 2, z1, 1), (x0, (z0 + z1) / 2, 0), (x1, (z0 + z1) / 2, 0)):
        L = (x1 - x0) if hor else (z1 - z0); b(g, "yel", a, y, d, L + t if hor else t, .04, t if hor else L + t, 0, 0)
        for i in range(int(L / n)): k = -L / 2 + (i + .5) * n; b(g, "blk", a + (k if hor else 0), y + .012, d + (0 if hor else k), .62, .04, t * 1.36, 45, 0)

def floors():
    XS, ZS = (-W, -30, 0, 30, W), (F - 2, -17.5, 11, K)
    for i in range(4):
        for k in range(3):
            g = "floor%d%d" % (i, k); x0, x1 = XS[i:i + 2]; z0, z1 = ZS[k:k + 2]; bm = bmesh.new()
            bm.faces.new([bm.verts.new(B(x, 0, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]); o = done(bm, g, "epox", 0); o.data.polygons[0].normal.z < 0 and o.data.flip_normals()
            for x in range(-48, 49, 12):        # швы плит
                if x0 < x < x1: b(g, "seam", x, .0, (z0 + z1) / 2, .07, .02, z1 - z0, 0, 0)
            for z in range(-36, 42, 12):
                if z0 < z < z1: b(g, "seam", (x0 + x1) / 2, .0, z, x1 - x0, .02, .07, 0, 0)
    def lay(p, x0, x1, z0, z1, y, h):           # полоса краски режется по кускам пола
        for i in range(4):
            for k in range(3):
                a, d, e, f = max(x0, XS[i]), min(x1, XS[i + 1]), max(z0, ZS[k]), min(z1, ZS[k + 1])
                if d - a > .01 and f - e > .01: b("floor%d%d" % (i, k), p, (a + d) / 2, y, (e + f) / 2, d - a, h, f - e, 0, 0)
    for s in (-1, 1):                           # цветная дорожка к воротам своей стороны, порог, границы зон
        lay("redf" if s < 0 else "bluf", s * 30 - 11, s * 30 + 11, -43, -12.2, .012, .03); [lay("linw", s * 30 + t * 11.3 - .3, s * 30 + t * 11.3 + .3, -43, -12.2, .02, .04) for t in (-1, 1)]; lay("linw", s * 30 - 11.6, s * 30 + 11.6, -12.5, -11.9, .02, .04)
        lay("steel", s * 30 - 13, s * 30 + 13, -43.3, -41.1, .04, .1); [lay("dark", s * 30 - 13, s * 30 + 13, -43.09 + j * .55, -42.91 + j * .55, .1, .04) for j in range(4)]
        lay("linw", s * 19.2 - .25, s * 19.2 + .25, -6, 40, .02, .04); lay("linw", min(s * 19, s * 47), max(s * 19, s * 47), 39.75, 40.25, .02, .04)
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
        b(g, "dark", s * 50.7, 15, z - .6, 15.4, 30, .6, 0, 0); sheet(g, "cream", (s * 50.7, z - .25), "x", 15.4, 6.2, 30, 1); b(g, "dark", s * 30, 23.6, z - .6, 26.2, 13, .6, 0, 0); sheet(g, "cream", (s * 30, z - .25), "x", 26.2, 17.2, 30, 1); base(g, (s * 50.7, z - .1), "x", 15.4, 1)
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
    for i in range(3): b(g, "dark", -7.6 + i * 7.6, 26, z + 1.4, 6.6, 4.4, .8, 0, .12); b("scrn", "pf", -7.6 + i * 7.6, 26, z + 1.84, 5.8, 3.6, .06, 0, 0); [b(g, "grill", -7.6 + i * 7.6 + t * 3.1, 26, z + 1.82, .14, 3.8, .06, 0, 0) for t in (-1, 1)]; [c(g, "steel", (-7.6 + i * 7.6 + t * 2.9, 28.7, z + .4), (-7.6 + i * 7.6 + t * 2.9, 28.7, z + 1.5), .12, n=8, bev=0) for t in (-1, 1)]
    # табло: сколько осталось до боя, цифры рисует игра (HallPlan.clock)
    b(g, "dark", 0, 21, z + .7, 17, 4.6, 1.5, 0, .14); b(g, "blk", 0, 21, z + 1.48, 15.8, 3.5, .06, 0, 0); [b(g, "steel", t * 8.2, 21 + u * 2, z + 1.47, .3, .3, .1, 0, 0) for t in (-1, 1) for u in (-1, 1)]; [b(g, "steel", t * 6, 18.5, z + .5, .5, .8, .9, 0, .05) for t in (-1, 1)]; b(g, "dark", 0, 23.55, z + 1.5, 17.4, .22, 1.2, 0, .04)
    [b(g, "ol", t * 10.2, 21, z + .3, 2.4, 3.4, .8, 0, .08) for t in (-1, 1)]; [w(g, "cable", [(t * 8.4, 20.4, z + .6), (t * 9, 19.6, z + .5), (t * 9.6, 20.2, z + .6)], .12, 5, 6) for t in (-1, 1)]
    q = At(g, 0, z + 4.4, 0); q.b("ol", 0, 1.7, 0, 20, 3.4, 3, 0, .12); q.b("dark", 0, 3.6, .1, 20.6, .4, 3.8, 0, .08); [q.b("grill", -8 + i * 4, 1.8, 1.53, 2.6, 1.8, .06, 0, 0) for i in range(5)]
    for i in range(4): q.b("dark", -7.2 + i * 4.8, 5.2, -.7, 3, 2.2, .5, 0, .1, -8); At("scrn", 0, z + 4.4, 0).b("pf", -7.2 + i * 4.8, 5.2, -.42, 2.6, 1.8, .06, 0, 0, -8); q.b("grey", -7.2 + i * 4.8, 3.9, .9, 2.4, .16, .9, 0, .04); [q.c(("red", "yel", "green")[j], (-5.4 + i * 4.8 + j * .4 - .3, 3.8, 1.3), (-5.4 + i * 4.8 + j * .4 - .3, 3.98, 1.3), .13, n=10, bev=0) for j in range(3)]

def sheet(g, p, at, along, L, y0, y1, out, step=2.1, dep=.34):
    """Профлист: трапеция шагом step. at: середина низа (x, z), along: вдоль какой оси, out: куда смотрит лицо."""
    bm = bmesh.new(); n = int(L / step); step = L / n; V_ = []
    for i in range(n):
        a = -L / 2 + i * step
        for t, d in ((0, 0), (.42, 0), (.56, dep), (.86, dep)): V_.append((a + t * step, d))
    V_.append((L / 2, 0)); q = lambda t, d, y: B(at[0] + t, y, at[1] + d * out) if along == "x" else B(at[0] + d * out, y, at[1] + t)
    R0 = [bm.verts.new(q(t, d, y0)) for t, d in V_]; R1 = [bm.verts.new(q(t, d, y1)) for t, d in V_]
    for i in range(len(V_) - 1): bm.faces.new((R0[i], R0[i + 1], R1[i + 1], R1[i]))
    want = B(0, 0, out) if along == "x" else B(out, 0, 0); o = done(bm, g, p, 0)          # done сам разворачивает грани, лицо ставим после него
    if o.data.polygons[0].normal.dot(want) < 0: o.data.flip_normals()
    for i in range(0, n, 2):                    # саморезы с шайбами по поясам
        t = -L / 2 + (i + .21) * step
        for y in (y0 + 2.2, (y0 + y1) / 2, y1 - 2.2): c(g, "bolt", tuple(at_(at, along, t, 0, y, out)), tuple(at_(at, along, t, .09, y, out)), .13, n=6, bev=0)
def at_(at, along, t, d, y, out): return (at[0] + t, y, at[1] + d * out) if along == "x" else (at[0] + d * out, y, at[1] + t)
def base(g, at, along, L, out):
    """Низ стены: стальные щиты со стыками, отбойник и плинтус."""
    n = max(1, int(L / 7)); st = L / n
    for i in range(n):
        t = -L / 2 + (i + .5) * st; x, _, z = at_(at, along, t, .16, 0, out); X, _, Z = at_(at, along, t, .3, 0, out); hor = along == "x"
        b(g, "ol", x, 3.1, z, st - .12 if hor else .3, 5.7, .3 if hor else st - .12, 0, .05); b(g, "dark", X, .35, Z, st if hor else .16, .7, .16 if hor else st, 0, .03)
        for k in (-1, 1):
            for y in (1.2, 5.3): p0, p1 = at_(at, along, t + k * (st / 2 - .5), .3, y, out), at_(at, along, t + k * (st / 2 - .5), .4, y, out); c(g, "bolt", p0, p1, .14, n=6, bev=0)
    x, _, z = at_(at, along, 0, .3, 0, out); b(g, "yel", x, 6.2, z, L if along == "x" else .5, .34, .5 if along == "x" else L, 0, .05)
def side(s):
    g = "sideL" if s < 0 else "sideR"; x = s * W; zc, L = 0, K - F
    b(g, "dark", x + s * .5, 15, zc, .4, 30, L, 0, 0); sheet(g, "cream", (x, zc), "z", L, 6.2, 30, -s); base(g, (x, zc), "z", L, -s)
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
    q.b("ol", 49.6, 1.9, 3.4, 3.4, 3.8, 32, 0, .1); q.b("wood", 49.6, 4, 3.4, 4.2, .4, 32.8, 0, .06); [q.b("dark", 47.86, 1.9, -11 + i * 4.1, .1, 3, 3.6, 0, .06) for i in range(8)]; [q.b("steel", 47.78, 3, -11 + i * 4.1, .1, .16, 1.2, 0, .02) for i in range(8)]; q.b("yel", 47.8, .35, 3.4, .1, .5, 31.8, 0, 0); q.b("mat", 49.4, 4.24, 3.4, 3.2, .08, 14, 0, .02)
    for z, p in ((-10, "olive"), (15.6, "olive")): q.b(p, 49.8, 5, z, 2.4, 1.6, 4, 6, .12); q.b("dark", 49.8, 5.3, z, 2.46, .16, 4.06, 6, .02)
    for i in range(5): q.c("brass", (49 + i * .34, 4.2, -5.6 + (i % 2) * .4), (49 + i * .34, 5.1, -5.6 + (i % 2) * .4), .13, n=10)
    g = "arm2"; q = At(g, 0, 0)
    q.b("dark", 50.4, .4, 30.6, 13.6, .8, 13.6, 0, .1); q.b("tread", 50.4, .84, 30.6, 13, .1, 13, 0, 0); q.b("yel", 43.55, .45, 30.6, .1, .5, 13.6, 0, 0); q.b("yel", 50.4, .45, 23.75, 13.6, .5, .1, 0, 0)
    for i in range(5): z = 25 + i * 2.8; q.b("blue" if i % 2 else "grey", 57 - .6, 5, z, 2.4, 8.4, 2.7, 0, .06); [q.b("grill", 55.18, 8 - j * .3, z + .5, .06, .13, 1, 0, 0) for j in range(4)]; q.b("steel", 55.14, 5, z - .9, .1, .9, .14, 0, .02)
    for x, z, a in ((38.6, 38.6, 6), (33, 39, -8)): crate(q, x, 0, z, 5, 3.4, 4.2, a, "olive" if x < 35 else None)
    crate(q, 38, 3.4, 38.6, 3.8, 2.6, 3.4, -9)
def back():
    z = K
    for t in (-1, 1): h = "backL" if t < 0 else "backR"; b(h, "dark", t * W / 2, 15, z + .5, W, 30, .4, 0, 0); sheet(h, "cream", (t * W / 2, z), "x", W, 6.2, 30, -1); base(h, (t * 31.8, z), "x", 52.4, -1)
    g = "back"
    b(g, "dark", 0, 5.4, z - .3, 11, 10.8, .6, 0, .08); [(b(g, "green", t * 2.6, 5, z - .7, 5, 9.8, .3, 0, .06), b(g, "glass", t * 2.6, 7.4, z - .9, 2.4, 2.4, .1, 0, 0), b(g, "steel", t * .7, 4.8, z - 1, .24, 2, .3, 0, .05), b(g, "yel", t * 2.6, .9, z - .88, 4.6, 1.2, .06, 0, 0)) for t in (-1, 1)]; b(g, "dark", 0, 12, z - .8, 5, 1.6, .8, 0, .1); b(g, "exit", 0, 12, z - 1.22, 4.4, 1.1, .06, 0, 0); b(g, "white", -.9, 12, z - 1.27, 1.2, .24, .04, 0, 0); [b(g, "white", -1.5, 12 + u * .17, z - 1.27, .6, .2, .04, 0, 0, 0, u * 42) for u in (-1, 1)]; b(g, "white", 1.2, 12, z - 1.27, .62, .84, .04, 0, 0); b(g, "exit", 1.2, 12, z - 1.3, .44, .66, .04, 0, 0)
    for s in (-1, 1):                           # карта и доска объявлений, лавки, огнетушители
        [b(g, "wood2", s * 16.5 + t * 7.3, 12.6, z - .72, .5, 9.1, .56, 0, .06) for t in (-1, 1)]; [b(g, "wood2", s * 16.5, 12.6 + t * 4.3, z - .72, 15.1, .5, .56, 0, .06) for t in (-1, 1)]; b("pics", "pb", s * 16.5, 12.6, z - .66, 14.2, 8.2, .1, 0, 0)
        b(g, "dark", s * 16.5, 17.9, z - 1.5, 9, .5, .7, 0, .1); b(g, "lamp", s * 16.5, 17.62, z - 1.5, 8.4, .1, .4, 0, 0); [w(g, "steel", [(s * 16.5 + t * 3.6, 17.9, z - 1.5), (s * 16.5 + t * 3.6, 18.6, z - .9), (s * 16.5 + t * 3.6, 18.4, z - .3)], .08, 4, 6) for t in (-1, 1)]
        for u in (0, 1):
            q = At(g, s * (12 + u * 9.6), z - 3.2, 0); [q.b("wood", 0, 2, -.6 + j * .62, 8.6, .22, .5, 0, .03) for j in range(3)]; [q.b("dark", t * 3.4, 1, 0, .3, 2, 1.8, 0, .04) for t in (-1, 1)]
        [(c(g, "red", (s * 7.4 + s * j * 1.1, .4, z - 1.2), (s * 7.4 + s * j * 1.1, 2.6, z - 1.2), .44, n=16, bev=.1), c(g, "blk", (s * 7.4 + s * j * 1.1, 2.6, z - 1.2), (s * 7.4 + s * j * 1.1, 3.1, z - 1.2), .15, n=8)) for j in range(2)]
        b(g, "grey", s * 41, 9.6, z - 1, 4, 5, 1.4, 0, .08); b(g, "dark", s * 41, 9.6, z - 1.74, .08, 4.4, .06, 0, 0); [w(g, "cable", [(s * 41 - 1 + j * .6, 12, z - .9), (s * 41 - 1 + j * .6, 18, z - .8), (s * 41 - 1 + j * .6, 27, z - .8)], .12, 0, 6) for j in range(4)]
    # вентиляция с лопастями, короб с кабелями, рупоры, часы
    for s in (-1, 1):
        x = s * 31; b(g, "steel", x, 22, z - .5, 7, 7, 1, 0, .1); b(g, "blk", x, 22, z - 1.02, 6, 6, .06, 0, 0); c(g, "dark", (x, 22, z - 1), (x, 22, z - 1.5), 3.1, n=40); c(g, "blk", (x, 22, z - 1.5), (x, 22, z - 1.56), 2.8, n=40); c(g, "steel", (x, 22, z - 1.4), (x, 22, z - 1.9), .6, n=18)
        for k in range(5): a = math.radians(k * 72 + 12); b(g, "grey", x + math.sin(a) * 1.6, 22 + math.cos(a) * 1.6, z - 1.66, 1, 2.3, .1, 0, .04, 0, 0) if False else tube(g, "grey", [B(x + math.sin(a) * .5, 22 + math.cos(a) * .5, z - 1.66), B(x + math.sin(a) * 2.6, 22 + math.cos(a) * 2.6, z - 1.66)], .3, 8)
        for r_ in (1.1, 1.9, 2.7): arcw(g, "steel", x, 22, z - 1.92, r_)
        [w(g, "steel", [(x - 3, 22 + t * 1, z - 1.92), (x + 3, 22 + t * 1, z - 1.92)], .05, 0, 5) for t in (-2, 0, 2)]
        c(g, "ol", (s * 22, 25.6, z - .6), (s * 22, 25.6, z - 1.4), .5, n=14); c(g, "ol", (s * 22, 25.6, z - 1.4), (s * 22, 25.2, z - 3), .5, 1.5, 20); b(g, "steel", s * 47.6, 13, z - .5, .5, 14, .5, 0, .05)
    b(g, "steel", 0, 20.2, z - .8, 116, .2, 1.4, 0, .03); [b(g, "steel", 0, 20.6, z - t, 116, .7, .1, 0, .02) for t in (.2, 1.5)]; [w(g, q, [(-57, 20.5 + (k % 2) * .16, z - .45 - k * .2), (57, 20.5 + (k % 2) * .16, z - .45 - k * .2)], .12, 0, 6) for k, q in enumerate(("cable", "red", "cable", "yel", "cable"))]
    c(g, "dark", (0, 16.4, z - .3), (0, 16.4, z - .8), 1.7, n=36); c(g, "white", (0, 16.4, z - .8), (0, 16.4, z - .84), 1.5, n=36, bev=0)
    for k in range(12): a = math.radians(k * 30); b(g, "blk", math.sin(a) * 1.26, 16.4 + math.cos(a) * 1.26, z - .86, .1, .3 if k % 3 == 0 else .16, .03, 0, 0, 0, -k * 30)
    b(g, "blk", .3, 16.75, z - .88, .13, .9, .03, 0, 0, 0, -40); b(g, "blk", -.42, 16.2, z - .9, .09, 1.2, .03, 0, 0, 0, 66)
    # вещи бойцов у лавок: баулы, каски, канистры
    g = "gear"; q = At(g, 0, 0)
    for x, z_, a, p_ in ((-9.6, 38.6, 12, "olive"), (-22.4, 38.7, -8, "tarp2"), (13.4, 38.6, -14, "tarp2"), (22.8, 38.8, 6, "olive")): bag(g, x, z_, a, p_)
    for x, z_ in ((-13.6, 38.8), (-19.6, 38.7), (10, 38.9), (19.4, 38.8), (26.2, 38.7)): helm(g, x, 2.15, z_)
    for i, (x, z_, a) in enumerate(((29.6, 39.6, 4), (31, 39.7, -5), (32.5, 39.5, 8), (30.2, 37.7, 20))): jerry(g, x, z_, a, "olive" if i != 2 else "red")
    for x, y, z_, a in ((-31, 0, 38.6, 5), (-36.4, 0, 38.8, -6), (-33.4, 2.6, 38.7, 12)): ammo(g, x, y, z_, a)
def arcw(g, p, x, y, z, r):
    pts = [B(x + math.sin(2 * pi * i / 28) * r, y + math.cos(2 * pi * i / 28) * r, z) for i in range(29)]; tube(g, p, pts, .05, 5)
def soft(g, p, x, y, z, sx, sy, sz, a, e=.42):
    """Мягкая вещь: коробка с сильно скруглёнными краями."""
    return b(g, p, x, y, z, sx, sy, sz, a, 0) if min(sx, sy, sz) < .1 else box(g, p, B(x, y, z), (sx, sz, sy), M.Rotation(math.radians(a), 4, "Z"), min(sx, sy, sz) * e, 4)
def bag(g, x, z, a, p):
    q = At(g, x, z, a, 2.1); soft(g, p, x, 3.1, z, 4.4, 1.9, 1.9, a); [q.b("dark", t * 1.1, .98, 0, .26, 1.98, 1.98, 0, .05) for t in (-1, 1)]; q.w("dark", [(-1, 1.9, -.2), (-.6, 2.4, 0), (.6, 2.4, 0), (1, 1.9, -.2)], .1, 5, 6); q.b("steel", 0, 1.96, 0, 3.4, .05, .12, 0, 0)
def helm(g, x, y, z):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=12, radius=1); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.12], context="VERTS"); bmesh.ops.transform(bm, matrix=M.Translation(B(x, y + .12, z)) @ M.Diagonal((.72, .86, .74, 1)), verts=bm.verts); done(bm, g, "olive", 0)
    arcy(g, "dark", x, y + .06, z, .74, .88, .07); b(g, "dark", x, y + .5, z - .8, .4, .3, .12, 0, .03)
def arcy(g, p, x, y, z, rx, rz, r): tube(g, p, [B(x + math.sin(2 * pi * i / 24) * rx, y, z + math.cos(2 * pi * i / 24) * rz) for i in range(25)], r, 6)
def jerry(g, x, z, a, p):
    q = At(g, x, z, a); q.b(p, 0, 1.3, 0, .8, 2.4, 1.9, 0, .16); [q.b(p, t * .42, 1.3, 0, .06, .16, 1.9, 0, .02, 45 * u) for t in (-1, 1) for u in (-1, 1)]; [q.w(p, [(t * .26, 2.44, -.5), (t * .26, 2.86, -.4), (t * .26, 2.86, .3), (t * .26, 2.44, .4)], .07, 4, 6) for t in (-1, 0, 1)]; q.c("dark", (0, 2.4, -.72), (0, 2.76, -.9), .22, n=12)
def ammo(g, x, y, z, a):
    q = At(g, x, z, a, y); q.b("olive", 0, 1.3, 0, 5, 2.5, 2.6, 0, .08); q.b("olive", 0, 2.3, 0, 5.14, .5, 2.74, 0, .08); [q.b("steel", t * 1.7, 2.0, -1.36, .4, .8, .12, 0, .03) for t in (-1, 1)]; [q.b("dark", t * 2.6, 1.5, 0, .16, .4, 1.4, 0, .04) for t in (-1, 1)]; q.b("yel", 0, 1.2, -1.32, 1.7, .5, .03, 0, 0)
def model():
    """Макет: рельеф из relief.py, река с мостом, городок, лес, маленькая техника и флажки сторон."""
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT_, "tools", "hall")); import relief as Q; T = random.Random(11); Z = np.load(OUT + "/pics/relief.npy"); nh, nw = Z.shape; N, D = 112, 64
    hh = lambda u, v: float(Z[min(nh - 1, max(0, round(v * (nh - 1)))), min(nw - 1, max(0, round(u * (nw - 1))))]); at = lambda u, v: (-6.2 + 12.4 * u, -23.6 + 7.2 * v)
    bm = bmesh.new(); vs = [[bm.verts.new(B(at(i / N, j / D)[0], 3.94 + hh(i / N, j / D), at(i / N, j / D)[1])) for j in range(D + 1)] for i in range(N + 1)]; [bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j])) for i in range(N) for j in range(D)]; o = done(bm, "relief", "rel", 0, 1, 50)
    if o.data.polygons[N * D // 2].normal.z < 0: o.data.flip_normals()
    g = "town"; [b("table", "wood2", x, 4.02, -20, .3, .5, 7.5, 0, .05) for x in (-6.35, 6.35)]; [b("table", "wood2", 0, 4.02, -20 + t * 3.75, 13, .5, .3, 0, .05) for t in (-1, 1)]
    def free(u, v, m=.012):
        A = 12.4 / 7.2
        if abs(u - Q.river(v)) * A < .066 + m or abs(v - Q.road(u)) < .017 + m: return False
        for k, a, p, q in Q.STREET:
            x, y = (u, v) if k == "v" else (v, u)
            if p - .02 < y < q + .02 and abs(x - a) * (A if k == "v" else 1) < .012 + m: return False
        return .04 < u < .96 and .06 < v < .94
    def house(u, v, a, w_, l, h, kind):
        x, z = at(u, v); y = 3.94 + hh(u, v); q = At(g, x, z, a, y); wl = T.choice(("cream", "white", "wall", "stl", "hs1"))
        if kind == "tall":
            q.b(wl, 0, h / 2, 0, w_, h, l, 0, 0); q.b("grey", 0, h + .015, 0, w_ + .02, .03, l + .02, 0, 0); n = max(2, int(h / .13))
            for i in range(n): [q.b("winb", t * (w_ / 2 + .004), .09 + i * .13, 0, .01, .06, l * .86, 0, 0) for t in (-1, 1)]; [q.b("winb", 0, .09 + i * .13, t * (l / 2 + .004), w_ * .82, .06, .01, 0, 0) for t in (-1, 1)]
            q.b("dark", w_ * .2, h + .05, -l * .2, .07, .07, .07, 0, 0); return
        q.b(wl, 0, h / 2, 0, w_, h, l, 0, 0); rf = T.choice(("rf1", "rf1", "rf2", "rf3")); e = w_ * .34 + .03; bm = bmesh.new(); pr = [(-w_ / 2 - .03, h - .01), (w_ / 2 + .03, h - .01), (0, h + e)]; F0, F1 = ([bm.verts.new(B(*q.p(px, py, t * (l / 2 + .03)))) for px, py in pr] for t in (-1, 1)); bm.faces.new(F0); bm.faces.new(F1[::-1]); [bm.faces.new((F0[i], F1[i], F1[(i + 1) % 3], F0[(i + 1) % 3])) for i in range(3)]; done(bm, g, rf, 0)
        [q.b("winb", t * (w_ / 2 + .004), h * .56, k * l * .25, .01, h * .34, l * .16, 0, 0) for t in (-1, 1) for k in (-1, 1)]; q.b("wood3", 0, h * .3, l / 2 + .004, w_ * .22, h * .6, .01, 0, 0); q.b("rf3", w_ * .22, h + e * .7, l * .2, .05, e * .8, .05, 0, 0)
    P_ = []
    def near(u, v, d): return any(((u - a) * 1.72) ** 2 + (v - c_) ** 2 < d * d for a, c_ in P_)
    n = 0
    for _ in range(5000):                       # городок вдоль улиц
        if n >= 92: break
        u, v = T.gauss(.51, .1), T.gauss(.52, .15)
        if not free(u, v, .022) or near(u, v, .052): continue
        tall = abs(u - .53) < .1 and abs(v - .52) < .17 and T.random() < .4; P_.append((u, v)); n += 1; house(u, v, T.choice((0, 90)), T.uniform(.2, .3), T.uniform(.26, .4), T.uniform(.36, .85) if tall else T.uniform(.13, .22), "tall" if tall else "low")
    for cu, cv in ((.13, .52), (.88, .56), (.24, .2)):                 # деревни
        k = 0
        for _ in range(200):
            if k >= 8: break
            u, v = T.gauss(cu, .03), T.gauss(cv, .05)
            if free(u, v, .02) and not near(u, v, .045): P_.append((u, v)); k += 1; house(u, v, T.uniform(0, 180), .19, .27, .13, "low")
    x, z = at(.7, .26); y = 3.94 + hh(.7, .26); q = At(g, x, z, 8, y); q.b("hs1", 0, .14, 0, .8, .28, .46, 0, 0); [q.b("rf3", -.27 + i * .27, .32, 0, .2, .1, .46, 0, 0) for i in range(3)]; q.c("rf1", (.52, 0, .1), (.52, .95, .1), .06, .04, 10); q.c("white", (.52, .8, .1), (.52, .86, .1), .052, n=10, bev=0); [q.c("grey", (.6, 0, -.3 + k * .3), (.6, .24, -.3 + k * .3), .11, n=14) for k in (0, 1)]
    img = bpy.data.images.load(OUT + "/pics/relief.png"); iw, ih = img.size; px = np.empty(iw * ih * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(ih, iw, 4)[::-1]; bm = bmesh.new(); bm2 = bmesh.new(); k = 0
    for _ in range(9000):                       # лес там, где он нарисован
        if k >= 330: break
        u, v = T.uniform(.05, .95), T.uniform(.07, .93); c_ = px[int(v * (ih - 1)) - 6:int(v * (ih - 1)) + 7, int(u * (iw - 1)) - 6:int(u * (iw - 1)) + 7, :3].mean((0, 1))
        if not (c_[1] > c_[0] * 1.08 and c_[1] < .34 and c_[1] > c_[2]) or not free(u, v, .008) or near(u, v, .03): continue
        k += 1; x, z = at(u, v); y = 3.92 + hh(u, v); h = T.uniform(.17, .32); m = bm if T.random() < .6 else bm2
        for t0, t1, r_ in ((.1, .7, .3), (.42, 1, .22)): bmesh.ops.create_cone(m, cap_ends=False, segments=6, radius1=h * r_, radius2=0, depth=h * (t1 - t0), matrix=M.Translation(B(x, y + h * (t0 + t1) / 2, z)) @ M.Rotation(T.uniform(0, 1), 4, "Z"))
    done(bm, "trees", "tr1", 0); done(bm2, "trees", "tr2", 0)
    v = .5                                      # мост
    for _ in range(9): v = Q.road(Q.river(v))
    x, z = at(Q.river(v), v); q = At(g, x, z, 0, 3.94 + .19); q.b("dark", 0, .0, 0, 1.15, .06, .17, 0, 0); q.b("grey", 0, .035, 0, 1.15, .02, .14, 0, 0); [q.b("steel", 0, .11, t * .085, 1.15, .02, .015, 0, 0) for t in (-1, 1)]; [q.b("steel", -.5 + i * .143, .07, t * .085, .014, .09, .014, 0, 0) for i in range(8) for t in (-1, 1)]; [q.b("conc", k * .26, -.13, 0, .08, .24, .16, 0, 0) for k in (-1, 0, 1)]
    def tank(u, v, a, p_):
        x, z = at(u, v); q = At(g, x, z, a, 3.95 + hh(u, v)); q.b(p_, 0, .1, 0, .2, .07, .44, 0, .02); [q.b("dark", t * .125, .06, 0, .06, .1, .46, 0, .03) for t in (-1, 1)]; q.b(p_, 0, .165, .02, .16, .07, .2, 0, .025); q.c(p_, (0, .17, -.05), (0, .18, -.4), .014, n=6, bev=0)
    def jet(u, v, a, p_, y=.7):
        x, z = at(u, v); q = At(g, x, z, a, 3.95 + hh(u, v)); q.c("steel", (0, 0, 0), (0, y, 0), .012, n=6, bev=0); q.c(p_, (0, y, .3), (0, y, -.26), .045, n=10); q.c(p_, (0, y, -.26), (0, y, -.44), .045, .004, 10); bm = bmesh.new()
        for pg in (((.0, -.1), (.36, .16), (.36, .24), (0, .2)), ((0, .2), (.16, .3), (.16, .36), (0, .32))):
            for t in (-1, 1): f = [bm.verts.new(B(*q.p(t * a_, y + e_, b_))) for e_ in (0, .014) for a_, b_ in pg]; bm.faces.new(f[:4]); bm.faces.new(f[4:][::-1]); [bm.faces.new((f[i], f[(i + 1) % 4], f[4 + (i + 1) % 4], f[4 + i])) for i in range(4)]
        done(bm, g, p_, 0); [q.b(p_, t * .05, y + .09, .24, .012, .14, .1, 0, 0) for t in (-1, 1)]
    for s, p_ in ((-1, "red"), (1, "blue")):
        X = lambda u: u if s < 0 else 1 - u
        for u, v, a in ((.12, .44, 90), (.19, .5, 84), (.26, .6, 96), (.16, .68, 78), (.29, .43, 90)): tank(X(u), v, -a if s < 0 else a, p_)
        jet(X(.2), .3, -70 if s < 0 else 70, p_, .85); jet(X(.12), .8, -84 if s < 0 else 84, p_, .7)
        for u, v in ((.07, .2), (.09, .62), (.31, .72)):               # флажок на круглой ножке, полотно волной
            x, z = at(X(u), v); y = 3.94 + hh(X(u), v); c(g, "steel", (x, y, z), (x, y + .05, z), .13, n=14); c(g, "steel", (x, y, z), (x, y + 1.25, z), .025, n=8, bev=0); c(g, "brass", (x, y + 1.24, z), (x, y + 1.31, z), .04, .02, 8); bm = bmesh.new()
            F_ = [[bm.verts.new(B(x + .02 + i * .1, y + 1.2 - j * .4 - i * .008, z + math.sin(i * 1.1) * .035 * (i / 6 + .2) + k * .014)) for i in range(7)] for j in (0, 1) for k in (0, 1)]; [(bm.faces.new((F_[0][i], F_[0][i + 1], F_[2][i + 1], F_[2][i])), bm.faces.new((F_[1][i], F_[3][i], F_[3][i + 1], F_[1][i + 1]))) for i in range(6)]; o = done(bm, g, p_, 0)
FL = []
def flags():
    """Флаги стран, чья техника есть в игре: настольные, на чёрных подставках, все вместе на столе-горке в углу у красных ворот. Рисунки: flags.py."""
    sys.path.insert(0, os.path.join(ROOT_, "tools", "hall")); import flags as Q; n = len(Q.LIST); r = random.Random(5)
    q = At("flagp", -49.3, -33, 45); q.b("ol", 0, 1.6, -.1, 13, 3, 5.2, 0, .14); q.b("dark", 0, 3.24, 0, 14.4, .4, 6.4, 0, .1); q.b("wood2", 0, 3.5, 0, 14.1, .3, 6.1, 0, .06); [q.b("grill", t * 4.2, 1.7, 2.52, 3.4, 1.7, .06, 0, 0) for t in (-1, 0, 1)]
    q.b("ol", 0, 4.05, -1, 13.7, .9, 4, 0, .06); q.b("wood2", 0, 4.56, -1, 13.8, .14, 4.1, 0, .04); q.b("ol", 0, 5.05, -2, 13.7, .9, 2, 0, .06); q.b("wood2", 0, 5.56, -2, 13.8, .14, 2.1, 0, .04)
    SP = [(-5.7 + i * 2.75, 5.63, -2.05) for i in range(5)] + [(-4.7 + i * 2.95, 4.63, -.05) for i in range(4)] + [(-5.9 + i * 2.95, 3.65, 2) for i in range(4)]
    
    for k, (x, y, z) in enumerate(SP[:n]):
        P0 = q.p(x, y, z); o = At("flagp", P0[0], P0[2], 45 + r.uniform(-16, 10), P0[1]); f1, f2, f3 = (r.uniform(0, 6) for _ in range(3)); sag = r.uniform(.34, .5)
        o.c("blk", (0, 0, 0), (0, .16, 0), .52, n=24, bev=.03); o.c("brass", (0, .16, 0), (0, .2, 0), .46, n=24, bev=0); o.c("blk", (0, .2, 0), (0, .36, 0), .42, .36, 24, .03); o.c("dark", (0, .36, 0), (0, 4, 0), .05, n=10, bev=0); o.c("blk", (0, 3.96, 0), (0, 4.08, 0), .11, n=12, bev=.02); o.c("blk", (0, 4.06, 0), (0, 4.42, 0), .09, .012, 12, 0)
        FL.append([Q.LIST[k], *[round(float(v), 3) for v in P0], round(o.a if hasattr(o, 'a') else 0, 3), round(sag, 3)])
def table():
    """Стол с рельефной картой боя посреди зала."""
    g = "table"; q = At(g, 0, -20, 0); q.b("ol", 0, 1.6, 0, 12, 3, 6.6, 0, .14); q.b("dark", 0, 3.3, 0, 14, .5, 8.6, 0, .1); q.b("wood2", 0, 3.7, 0, 13.6, .4, 8.2, 0, .06); [q.b("grill", t * 3, 1.7, 3.33, 3.6, 1.8, .06, 0, 0) for t in (-1, 1)]; [q.b("grill", t * 3, 1.7, -3.33, 3.6, 1.8, .06, 0, 0) for t in (-1, 1)]
    model()
    q.c("yel", (4.8, 4.1, 3), (6.6, 4.1, 3.3), .09, n=6); q.b("paper", -5.6, 3.95, 3.3, 1.6, .04, 1.2, 14, 0)
    g = "tarps"; cloth(g, "tarp2", -44, -10.5, 8, 9, 4.4, 7, 24, 3); crate(At(g, 0, 0), 52, 0, -22, 6, 4, 5, 6); crate(At(g, 0, 0), 53, 0, -28, 5, 3, 5, -8); crate(At(g, 0, 0), 52.4, 4, -22, 4.4, 2.6, 4, -12); q = At(g, 0, 0); [q.b("olive", 46.4 + i * 1.5, 1.5, -26, 1.1, 2.8, 2.1, 0, .16) for i in range(3)]
def roof():
    for k in (0, 1):
        g = "roof%d" % k; z0, z1 = (F, 0) if k == 0 else (0, K); zc, L = (z0 + z1) / 2, z1 - z0; b(g, "wall2", 0, 30.6, zc, 2 * W + 2, .8, L, 0, 0); [b(g, "wall2", -56 + i * 4, 30, zc, .7, .5, L, 0, .03) for i in range(29)]
        for i in range(3):
            z = z0 + 7 + i * 14; b(g, "beam", 0, 29.6, z, 2 * W, .4, 2, 0, .04); b(g, "beam", 0, 26.8, z, 2 * W, .4, 1.6, 0, .04); [w(g, "beam", [(-56 + j * 4, 27 if j % 2 else 29.4, z), (-52 + j * 4, 29.4 if j % 2 else 27, z)], .16, 0, 6) for j in range(28)]
            for x in (-42, -21, 0, 21, 42): b(g, "dark", x, 25.9, z, 1.9, .7, 8.4, 0, .1); b(g, "lamp", x, 25.5, z, 1.4, .24, 8, 0, 0); [w(g, "steel", [(x, 26.2, z + t * 3.4), (x, 29.4, z + t * 3.4)], .07, 0, 5) for t in (-1, 1)]
        for x, r, p in ((-47, .9, "steel"), (-49.4, .4, "red"), (10.6, .5, "yel"), (47, 1.1, "steel"), (49.6, .35, "blue")): c(g, p, (x, 25.8, z0), (x, 25.8, z1), r, n=14, bev=0); [c(g, "beam", (x, 25.8, z0 + 3 + j * 7), (x, 25.8, z0 + 3.4 + j * 7), r + .12, n=14, bev=.02) for j in range(6)]
for f in (floors, rings, front, left, right, back, table, roof, flags): f()
import json; json.dump(FL, open(os.path.join(ROOT_, "art", "hall", "flags.json"), "w"))
side(-1); side(1)

# материалы, склейка и запекание те же, что у ангара; окрашенные лампы светят своим цветом
S2 = SRC[SRC.index("def nodes_room():"):]; S2 = S2.replace('if n in ("sky", "lamp", "scr")', 'if n in ("sky", "lamp", "scr", "lampr", "lampb", "exit")').replace('{"sky": 3.2, "lamp": 5, "scr": 1.2}[n]', '{"sky": 3.2, "lamp": 5, "scr": 1.2, "lampr": 6, "lampb": 6, "exit": 1.6}[n]').replace('{"sky": 1.5, "lamp": 1.8, "scr": 1.0}[n]', '{"sky": 1.5, "lamp": 1.8, "scr": 1.0, "lampr": 1.5, "lampb": 1.5, "exit": 1.1}[n]')
S2 = S2.replace('"hangar_" + g', '"hall_" + g').replace("for x in (-25, 32) for y in (1.5, 45) for z in (6, 82)]", "for x in (-50, 0, 50) for y in (2, 24) for z in (-38, 0, 44)]").replace('g in ("ring", "disc")', 'g in ("rings", "rings2", "plat")').replace("ANGAR", "ZAL")
i = S2.index("for x in (-40, -20, 0, 20, 40):\n"); j = S2.index('sc.render.engine = "CYCLES"'); LIGHT = '''
for x in (-42, -21, 0, 21, 42):
    for z in (-35, -21, -7, 7, 21, 35): area((x, 25.2, z), (x, 0, z), 2.4, 8, 760, (1, .9, .74), 125)
for s in (-1, 1): area((s * 30, 8.6, F - 1.5), (s * 26, 3, 0), 25, 16, 9000, (1, .8, .62)); area((s * 30, 16.6, F + 3.4), (s * 30, 0, F + 12), 24, .6, 1500, (1, .22, .14) if s < 0 else (.2, .46, 1)); area((s * 50, 24, F + 8), (s * 50, 18, F), 10, 2, 420, (1, .95, .86))
area((0, 11, F - 1.5), (0, 3, 0), 23, 13, 6500, (1, .82, .66)); area((55, 17.2, 3), (57, 9, 3), 1, 30, 700, (1, .9, .74)); area((-55.6, 12, -14), (-56, 4, -14), 1, 14, 260, (1, .92, .8)); area((0, 24, 44), (0, 6, 0), 70, 8, 3000, (.92, .96, 1))
s = bpy.data.lights.new("s", "SUN"); s.energy = 7.5; s.color = (1, .62, .32); s.angle = .012; q = bpy.data.objects.new("s", s); q.rotation_euler = (B(.31, -.28, .91) - B(0, 0, 0)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(q)
'''
S2 = S2[:i] + LIGHT.lstrip("\n") + S2[j:]
a_, b_ = S2.index('    for n, p, to in ['), S2.index('        cam.location = B(*p)'); S2 = S2[:a_] + '    for n, p, to in [q for q in (("a", (0, 9, 40), (0, 7, -10)), ("b", (-6, 12, 8), (-46, 4, 10)), ("c", (8, 12, 8), (52, 6, 12)), ("d", (0, 12, -34), (0, 6, 30)), ("e", (0, 7, 4), (-30, 9, -34)), ("f", (0, 10, -12.5), (0, 3.4, -20.6)), ("g", (20, 11, 24), (56, 17, -14)), ("h", (-38.5, 9.5, -21), (-49.6, 5.9, -33.4)), ("i", (-14, 10, 4), (-44, 7, -32))) if q[0] in "".join(A[1:])]:\n' + S2[b_:]
S2 = S2.replace('sc.cycles.device = "CPU"', 'sc.cycles.device = "GPU"; pf_ = bpy.context.preferences.addons["cycles"].preferences; pf_.compute_device_type = "OPTIX"; pf_.get_devices(); [setattr(d_, "use", d_.type == "OPTIX") for d_ in pf_.devices]').replace("math.radians(62)", "math.radians(84)")
S2 = S2.replace('nodes_room()\nfor n, q in NET.items():', 'nodes_room(); pics()\nfor n, q in NET.items():'); assert "pics()" in S2
k_ = "    import json; json.dump({g: [[(min("; assert S2.count(k_) == 1; S2 = S2.replace(k_, '    [o.data.uv_layers.remove(o.data.uv_layers["SRC"]) for o in O.values() if "SRC" in o.data.uv_layers]\n' + k_)
def pics():
    """Карта, доска и экраны: картинка лежит на стене по координатам комнаты (окна те же, что в pics.py)."""
    for n, f, (x0, x1, y0, y1), left in (("pf", "front", (-12, 12, 3.6, 28.6), 1), ("pb", "back", (-24, 24, 7.6, 17.6), 0)):
        t = MATS[n].node_tree; N, L = t.nodes, t.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); img = N.new("ShaderNodeTexImage"); img.name = "IMG"; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
        def rng_(o, a, d): q = N.new("ShaderNodeMapRange"); q.clamp = False; q.inputs[1].default_value = a; q.inputs[2].default_value = d; L.new(o, q.inputs[0]); return q.outputs[0]
        cx = N.new("ShaderNodeCombineXYZ"); L.new(rng_(sp.outputs[0], -x0, -x1) if left else rng_(sp.outputs[0], -x1, -x0), cx.inputs[0]); L.new(rng_(sp.outputs[2], y0, y1), cx.inputs[1])
        im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(OUT + "/pics/%s.png" % f); im.interpolation = "Cubic"; im.extension = "EXTEND"; L.new(cx.outputs[0], im.inputs[0])
        if n == "pf": pr = N.new("ShaderNodeEmission"); pr.inputs[1].default_value = 1.2; L.new(im.outputs[0], pr.inputs[0])
        else: pr = N.new("ShaderNodeBsdfPrincipled"); pr.inputs["Roughness"].default_value = .8; L.new(im.outputs[0], pr.inputs["Base Color"])
        L.new(pr.outputs[0], out.inputs[0]); NET[n] = dict(t=t, img=img, col=im.outputs[0], out=out, pr=pr, **({"lamp": 1.0} if n == "pf" else {}))
    for n, f in (("rel", "relief"),):
        t = MATS[n].node_tree; N, L = t.nodes, t.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); img = N.new("ShaderNodeTexImage"); img.name = "IMG"; im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(OUT + "/pics/%s.png" % f, check_existing=True); im.interpolation = "Cubic"; im.extension = "EXTEND"
        if n == "flg": uv = N.new("ShaderNodeUVMap"); uv.uv_map = "SRC"; L.new(uv.outputs[0], im.inputs[0])
        else:
            tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (.5, .5 - 20 / 7.2, 0); mp.inputs["Scale"].default_value = (-1 / 12.4, -1 / 7.2, 1); L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], im.inputs[0])
        pr = N.new("ShaderNodeBsdfPrincipled"); pr.inputs["Roughness"].default_value = .9; L.new(im.outputs[0], pr.inputs["Base Color"]); L.new(pr.outputs[0], out.inputs[0]); NET[n] = dict(t=t, img=img, col=im.outputs[0], out=out, pr=pr)
# пол: бетон с мелким зерном, трещинами, следами колёс и масла
FLOOR = '''        if n == "epox":
            sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); X, Y = sp.outputs[0], sp.outputs[1]
            c0 = mx(ma("MULTIPLY", ma("SUBTRACT", ns(7, 4), .5), 1.6), c0, lin((82, 82, 78))); c0 = mx(ma("MULTIPLY", ma("SUBTRACT", ns(5, 5), .56), 2.2), c0, lin((158, 156, 148)))
            c0 = mx(ma("MULTIPLY", ma("SUBTRACT", ns(.11, 9), .56), 2.4), c0, lin((78, 74, 68)))
            nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .5; nz.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], nz.inputs["Vector"]); vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY_ADD"; L.new(nz.outputs["Color"], vm.inputs[0]); vm.inputs[1].default_value = (3.4, 3.4, 3.4); L.new(tc.outputs["Object"], vm.inputs[2])
            vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = .075; L.new(vm.outputs[0], vo.inputs["Vector"]); cr = ma("MULTIPLY", ma("LESS_THAN", vo.outputs["Distance"], .0036), ma("MULTIPLY", ma("SUBTRACT", ns(.06, 3), .5), 9)); c0 = mx(ma("MULTIPLY", cr, .8), c0, lin((44, 42, 40)))
            wob = ma("MULTIPLY", ma("SINE", ma("MULTIPLY", Y, .09, False), 0, False), 1.3, False); ax = ma("ABSOLUTE", ma("SUBTRACT", ma("ADD", ma("ABSOLUTE", X, 0, False), wob, False), 30, False), 0, False); lug = ma("ADD", .55, ma("MULTIPLY", ma("GREATER_THAN", ma("FRACT", ma("MULTIPLY", Y, 1.7, False), 0, False), .42), .45))
            for r_, w_ in ((3.4, .55), (4.6, .3)): c0 = mx(ma("MULTIPLY", ma("MULTIPLY", ma("LESS_THAN", ma("ABSOLUTE", ma("SUBTRACT", ax, r_, False), 0, False), w_), lug), ma("MULTIPLY", ma("SUBTRACT", ns(.45, 6), .36), 1.7)), c0, lin((52, 50, 48)))
            c0 = mx(ma("MULTIPLY", ma("SUBTRACT", ns(.8, 9, (1, .1, 1)), .64), 2.4), c0, lin((152, 150, 144))); c0 = mx(ma("MULTIPLY", ma("SUBTRACT", ns(.8, 9, (.1, 1, 1)), .66), 2.4), c0, lin((70, 68, 64)))
            for ox, oy, rr in ((36, 12, 5), (30, 24, 4), (-14, -20, 3), (-34, 2, 3.4)):
                dx, dy = ma("SUBTRACT", X, ox, False), ma("SUBTRACT", Y, oy, False); ds = ma("SQRT", ma("ADD", ma("MULTIPLY", dx, dx, False), ma("MULTIPLY", dy, dy, False), False), 0, False); c0 = mx(ma("MULTIPLY", ma("MULTIPLY", ma("SUBTRACT", 1, ma("DIVIDE", ds, rr, False)), ma("MULTIPLY", ma("SUBTRACT", ns(.7, 7), .42), 6)), .8), c0, lin((38, 34, 30)))
'''
k_ = '        ao = N.new("ShaderNodeAmbientOcclusion")'; assert S2.count(k_) == 1; S2 = S2.replace(k_, FLOOR + k_)
exec(compile(S2, "room.py", "exec"), globals())
