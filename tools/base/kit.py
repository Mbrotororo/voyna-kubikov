"""Постройки военной базы: каждая отдельной моделью со своей картинкой, базу из них собирает игра (src/shared/BasePlan.luau).
blender -b --factory-startup -P tools/base/kit.py -- shot [кусок …]   снимки в art/base/shot_*.png
blender -b --factory-startup -P tools/base/kit.py -- export           kit.blend, kit.glb, parts.json
Оси как в игре: вещь смотрит в −z, стоит на y = 0, 1 единица = 1 стад (метр = 3.57)."""
import os
ROOM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hangar", "room.py"); SRC = open(ROOM, encoding="utf-8").read(); __file__ = ROOM
exec(compile(SRC.split("# ---------- палуба ----------")[0], "room.py", "exec"), globals())
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "art", "base")
for q in (("conc", (158, 154, 144), .9, .35, .75), ("conc2", (124, 121, 113), .9, .35, .8), ("corr", (112, 122, 104), .7, .45, .6), ("corr2", (134, 140, 132), .7, .45, .6), ("roofd", (84, 92, 86), .75, .45, .6), ("wire", (142, 146, 148), .5, .2, .2), ("plas", (176, 170, 152), .85, .3, .6),
          ("brick", (126, 82, 62), .9, .3, .6), ("win", (44, 66, 78), .1, .1, .1), ("sock", (214, 92, 30), .8, .2, .3), ("cloth", (214, 214, 212), .9, .1, .25), ("lampw", (250, 244, 224), .6, 0, .05), ("cam1", (96, 104, 66), .9, .2, .3), ("cam2", (126, 112, 76), .9, .2, .3)): P(*q)
pi = math.pi
def vault(g, p, rx, ry, z0, z1, th=.5, n=30, wave=0.0, nz=1, y0=0.0):
    """Свод: полуэллипс вдоль z. wave: глубина гофра."""
    bm = bmesh.new(); L = []
    for k in range(nz + 1):
        z = z0 + (z1 - z0) * k / nz; d = wave * (k % 2); ring = []
        for r in (0, -th): ring.append([bm.verts.new(B(math.cos(pi * i / n) * (rx + r - d), y0 + math.sin(pi * i / n) * (ry + r - d), z)) for i in range(n + 1)])
        L.append(ring)
    for k in range(nz):
        for i in range(n): a, d = L[k], L[k + 1]; bm.faces.new((a[0][i], a[0][i + 1], d[0][i + 1], d[0][i])); bm.faces.new((a[1][i], d[1][i], d[1][i + 1], a[1][i + 1]))
    for k in (0, nz):
        for i in range(n): bm.faces.new((L[k][0][i], L[k][1][i], L[k][1][i + 1], L[k][0][i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return done(bm, g, p, 0, 1)
def cap(g, p, rx, ry, z, th=.5, n=30, hole=None, y0=0.0):
    """Торец свода. hole = (полуширина, высота) проёма."""
    bm = bmesh.new(); hw, hh = hole or (0, 0); S = []
    for i in range(n + 1):
        a = pi * i / n; x, y = math.cos(a) * rx, math.sin(a) * ry; ix = max(-hw, min(hw, x)); iy = hh if abs(x) < hw else min(y, hh) if hole else 0; S.append((x, y, ix if hole else x, iy))
    for dz in (0, th): globals().setdefault("_c", {})[dz] = [(bm.verts.new(B(x, y0 + y, z + dz)), bm.verts.new(B(ix, y0 + iy, z + dz))) for x, y, ix, iy in S]
    F, K = _c[0], _c[th]
    for i in range(n):
        for A_ in (F, K):
            try: bm.faces.new((A_[i][0], A_[i + 1][0], A_[i + 1][1], A_[i][1]))
            except ValueError: pass
        for j in (0, 1):
            try: bm.faces.new((F[i][j], F[i + 1][j], K[i + 1][j], K[i][j]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.001); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return done(bm, g, p, 0, 1)
def coil(q, x0, x1, y, z, r=.95, turns=13, t=.045):
    n = turns * 9; q.w("wire", [(x0 + (x1 - x0) * i / n, y + r * math.sin(2 * pi * i / 9), z + r * math.cos(2 * pi * i / 9)) for i in range(n + 1)], t, 0, 4)
def bags(q, x0, x1, z, rows, a=0, y=0):
    n = int((x1 - x0) / 2.1)
    for j in range(rows):
        for i in range(n - (j % 2)): q.b(R.choice(("sand", "cam2", "sand")), x0 + 1.05 + i * 2.1 + (j % 2) * 1.05, y + .5 + j * .88, z + R.uniform(-.08, .08), 2.22, .95, 1.5, a + R.uniform(-5, 5), .38)
def ladder(q, x, z, y0, y1, w_=1.6, p="steel"):
    [q.w(p, [(x + s * w_ / 2, y0, z), (x + s * w_ / 2, y1, z)], .11, 0, 6) for s in (-1, 1)]; [q.w(p, [(x - w_ / 2, y, z), (x + w_ / 2, y, z)], .08, 0, 5) for y in [y0 + .8 + i * 1.1 for i in range(int((y1 - y0) / 1.1))]]
def lampb(q, x, y, z, sx=2.4, sy=1.7, tilt=-28, a=0): q.b("dark", x, y, z, sx, sy, .8, a, .12, tilt); q.b("lampw", x, y - .06, z - .42, sx * .84, sy * .78, .12, a, 0, tilt)
def door(q, x, z, w_=3.8, h=7.6, p="dark", y=0): q.b("conc2", x, y + h / 2 + .1, z, w_ + .8, h + .5, .3, 0, .05); q.b(p, x, y + h / 2, z - .14, w_, h, .24, 0, .05); q.b(p, x, y + h * .72, z - .28, w_ * .7, h * .3, .08, 0, .03); q.b(p, x, y + h * .28, z - .28, w_ * .7, h * .36, .08, 0, .03); q.b("steel", x + w_ * .38, y + h * .5, z - .36, .2, .7, .2, 0, .04)
def window(q, x, y, z, sx, sy, n=2, side=0):
    a = 90 if side else 0; q.b("conc2", x, y, z, sx + .6, sy + .6, .3, a, .05); o = At(q.g, *[q.p(x, 0, z)[i] for i in (0, 2)], q.a + a * (side or 1), q.y); o.b("win", 0, y, -.16, sx, sy, .08, 0, 0); [o.b("white", -sx / 2 + sx * i / n, y, -.22, .18, sy, .14, 0, .02) for i in range(n + 1)]; o.b("white", 0, y, -.22, sx, .18, .14, 0, .02); o.b("conc", 0, y - sy / 2 - .3, -.4, sx + .9, .22, .7, 0, .04)

def wall():
    q = At("wall", 0, 0); q.b("conc", 0, 6.6, 0, 19.7, 12.2, .9, 0, .08); q.b("conc2", 0, .55, 0, 19.9, 1.1, 3.4, 0, .2); q.b("conc", 0, 12.75, 0, 19.9, .5, 1.3, 0, .08)
    for x in (-9.3, 9.3): q.b("conc", x, 6.4, -.1, 1.1, 12, 1.5, 0, .1)
    for i in range(4):
        x = -6.6 + i * 4.4
        for y in (3.9, 8.9): q.b("conc2", x, y, -.47, 3.7, 4.2, .1, 0, .04); q.b("conc", x, y, -.56, 3, 3.5, .14, 0, .12); q.b("conc2", x, y, .47, 3.7, 4.2, .1, 0, .04); q.b("conc", x, y, .56, 3, 3.5, .14, 0, .12)
    [q.w("steel", [(x, 12.9, 0), (x, 14, 0), (x, 15.4, -1.2)], .1, 0, 6) for x in (-9.3, -3.1, 3.1, 9.3)]; [q.w("wire", [(-9.9, y, z), (9.9, y, z)], .035, 0, 4) for y, z in ((13.5, 0), (14.2, -.2), (14.8, -.7), (15.3, -1.1))]; coil(q, -9.9, 9.9, 14.1, .5)
def watch():
    q = At("watch", 0, 0); [q.b("conc2", s * 4.4, .5, t * 4.4, 2, 1, 2, 0, .12) for s in (-1, 1) for t in (-1, 1)]
    for s in (-1, 1):
        for t in (-1, 1): q.w("green", [(s * 4.4, .8, t * 4.4), (s * 3.9, 22, t * 3.9)], .34, 0, 8)
    for y0, y1, w0, w1 in ((1.4, 11, 4.38, 4.15), (11, 21, 4.15, 3.92)):
        for s in (-1, 1): q.w("green", [(-w0, y0, s * w0), (w1, y1, s * w1)], .16, 0, 6); q.w("green", [(w0, y0, s * w0), (-w1, y1, s * w1)], .16, 0, 6); q.w("green", [(s * w0, y0, -w0), (s * w1, y1, w1)], .16, 0, 6); q.w("green", [(s * w0, y0, w0), (s * w1, y1, -w1)], .16, 0, 6); q.w("green", [(-w1, y1, s * w1), (w1, y1, s * w1)], .2, 0, 6); q.w("green", [(s * w1, y1, -w1), (s * w1, y1, w1)], .2, 0, 6)
    q.b("wood2", 0, 22.2, 0, 12.4, .5, 12.4, 0, .05); [q.b("wood", -5.6 + i * 1.25, 22.5, 0, 1.1, .16, 12.2, 0, .02) for i in range(10)]
    for s in (-1, 1): q.b("corr", 0, 24.4, s * 4.9, 10.2, 3.8, .36, 0, .05); q.b("corr", s * 4.9, 24.4, 0, .36, 3.8, 10.2, 0, .05); [q.b("green", x, 24.4, s * 5.12, .3, 3.8, .16, 0, .02) for x in (-4.6, -2.3, 0, 2.3, 4.6)]; [q.b("green", s * 5.12, 24.4, x, .16, 3.8, .3, 0, .02) for x in (-4.6, -2.3, 0, 2.3, 4.6)]; bags(q, -5.2, 5.2, s * 5.7, 2, 0, 22.5)
    [q.b("green", s * 4.8, 27.8, t * 4.8, .45, 5, .45, 0, .04) for s in (-1, 1) for t in (-1, 1)]; [q.b("win", 0, 28, s * 4.85, 9.2, 3, .1, 0, 0) for s in (-1, 1)]; [q.b("win", s * 4.85, 28, 0, .1, 3, 9.2, 0, 0) for s in (-1, 1)]; [q.b("white", 0, y, s * 4.9, 9.4, .22, .2, 0, .02) for y in (26.4, 29.6) for s in (-1, 1)]; [q.b("white", s * 4.9, y, 0, .2, .22, 9.4, 0, .02) for y in (26.4, 29.6) for s in (-1, 1)]; [q.b("white", x, 28, s * 4.92, .2, 3.2, .2, 0, .02) for x in (-1.6, 1.6) for s in (-1, 1)]; [q.b("white", s * 4.92, 28, x, .2, 3.2, .2, 0, .02) for x in (-1.6, 1.6) for s in (-1, 1)]
    q.b("roofd", 0, 30.6, 0, 13, .4, 13, 0, .05); [q.b("corr", 0, 31.1 + i * .55, 0, 12.2 - i * 2.7, .6, 12.2 - i * 2.7, 0, .06) for i in range(4)]; q.w("steel", [(3, 31, 3), (3, 37, 3)], .08, 0, 6); q.w("steel", [(-4, 31, 3), (-4, 35, 3)], .06, 0, 6)
    q.c("dark", (0, 31, -5.6), (0, 32.4, -5.6), .3, n=10); q.c("dark", (0, 33, -4.6), (0, 32.6, -6.6), 1.05, .95, 20); q.c("lampw", (0, 32.6, -6.6), (0, 32.56, -6.72), .84, n=20, bev=0)
    ladder(q, 0, 6.4, .4, 24.4); [q.w("steel", [(-.8, y, 6.4), (-1.1, y, 7.8), (1.1, y, 7.8), (.8, y, 6.4)], .06, 0, 5) for y in (8, 11, 14, 17, 20, 23)]
def gate():
    q = At("gate", 0, 0)
    for s in (-1, 1):
        x = s * 23; q.b("conc", x, 8.6, 0, 8, 17.2, 8, 0, .25); q.b("conc2", x, .8, 0, 9, 1.6, 9, 0, .2); q.b("conc2", x, 17.5, 0, 9, .8, 9, 0, .12); q.b("conc2", x, 13.4, -4.08, 6, 3.4, .2, 0, .05); [q.b("conc2", x + d, 7.4, -4.1, .5, 8, .24, 0, .04) for d in (-3, 0, 3)]
        bags(q, x - 4.2, x + 4.4, -3.4, 2, 0, 17.8); bags(q, x - 4.2, x + 4.4, 3.4, 2, 0, 17.8); lampb(q, s * 19.6, 15.6, -4.2, 2.6, 1.8); door(q, x, 4.12 + .28, 3.6, 7.4) if False else None
        for i in range(8): q.b(("yel", "blk")[i % 2], s * 18.9, 1.6 + i * .9, 0, .16, .92, 8, 0, 0)
        # створки сдвинуты в стороны
        q.b("green", s * 33.5, 6.6, 2.6, 13, 12.4, .5, 0, .08); [q.b("green", s * (27.4 + i * 3.05), 6.6, 2.2, .5, 12.6, .7, 0, .05) for i in range(5)]; [q.b("green", s * 33.5, y, 2.2, 13, .6, .6, 0, .05) for y in (.9, 6.6, 12.4)]; q.b("dark", s * 27.8, .3, 2.6, 20, .3, 1, 0, .05)
        # шлагбаум поднят
        z = -9; xx = s * 14.6; q.b("dark", xx, 1.7, z, 1.8, 3.4, 1.8, 0, .12); q.b("yel", xx, 3.6, z, 1.9, .5, 1.9, 0, .06); an = math.radians(66)
        for i in range(8): r0, r1 = i * 1.7, (i + 1) * 1.7; q.c(("white", "red")[i % 2], (xx - s * math.cos(an) * r0, 3.4 + math.sin(an) * r0, z), (xx - s * math.cos(an) * r1, 3.4 + math.sin(an) * r1, z), .24, n=10, bev=0)
        q.b("dark", xx + s * 1.1, 2.7, z, 1.7, 1.4, 1, 0, .1)
    # балка над въездом
    q.b("dark", 0, 19.4, 0, 54, .6, .6, 0, .05); q.b("dark", 0, 22.2, 0, 54, .6, .6, 0, .05); [q.w("dark", [(-26 + i * 4, 19.4 if i % 2 else 22.2, 0), (-22 + i * 4, 22.2 if i % 2 else 19.4, 0)], .16, 0, 6) for i in range(13)]; [lampb(q, x, 18.6, -.6, 2.2, 1.5) for x in (-12, 0, 12)]; [q.b("dark", s * 26, 20, 0, .7, 5.4, .7, 0, .05) for s in (-1, 1)]
    # будка
    q = At("gate", 28, -9.5); q.b("conc2", 0, .4, 0, 9, .8, 9, 0, .1); q.b("plas", 0, 2.9, 0, 7.4, 4.4, 7.4, 0, .08); [q.b("white", s * 3.5, 6.4, t * 3.5, .5, 3, .5, 0, .04) for s in (-1, 1) for t in (-1, 1)]; [q.b("win", 0, 6.3, s * 3.55, 6.6, 2.6, .1, 0, 0) for s in (-1, 1)]; [q.b("win", s * 3.55, 6.3, 0, .1, 2.6, 6.6, 0, 0) for s in (-1, 1)]; q.b("roofd", 0, 8.1, 0, 9, .6, 9, 0, .1); q.b("dark", 0, 8.6, 1, 2.6, 1, 2, 0, .1); q.b("grey", 4, 6, 0, .8, 2, 2.4, 0, .1); bags(q, -5, 5, -5.4, 4)
def small():
    q = At("jersey", 0, 0); q.b("conc", 0, .5, 0, 9.8, 1, 2.6, 0, .14); q.b("conc", 0, 1.5, 0, 9.8, 1.2, 1.7, 0, .3); q.b("conc", 0, 2.8, 0, 9.8, 1.9, .95, 0, .12)
    for i in range(6): q.b(("yel", "blk")[i % 2], -4.05 + i * 1.62, 3, 0, 1.6, .9, 1.02, 0, 0)
    [q.w("steel", [(x, 3.6, 0), (x, 4.2, 0), (x + .9, 4.2, 0), (x + .9, 3.6, 0)], .08, 0, 6) for x in (-3, 2.1)]
    q = At("bags", 0, 0)
    for j in range(5):
        for i in range(8 - (j % 2)): a = -58 + (i + (j % 2) * .5) * 16.6; r = 7.6; q.b(R.choice(("sand", "cam2", "sand")), r * math.sin(math.radians(a)), .5 + j * .88, 5 - r * math.cos(math.radians(a)), 2.3, .95, 1.6, -a + R.uniform(-4, 4), .38)
    q.b("olive", 2.4, .9, 1.2, 3, 1.7, 1.6, 24, .1); q.b("olive", -1.8, .7, 2, 2.6, 1.3, 1.4, -12, .1); q.b("dark", 2.4, 1.2, .38, .5, .4, .1, 24, 0)
    q = At("crates", 0, 0)
    for x, z, a, k in ((-5.4, .6, 4, 4), (3, -1, -6, 3)):
        o = At("crates", x, z, a); [o.b("wood3", 0, .5, -3 + i * 1.2, 7, .16, 1, 0, .02) for i in range(6)]; [o.b("wood2", d, .22, 0, .5, .42, 6.6, 0, .02) for d in (-3.2, 0, 3.2)]; [crate(o, -1.7 + 3.4 * (i % 2), .6 + 1.95 * (i // 2), 0, 3.2, 1.9, 5.8, 0, "olive" if k == 4 else None) for i in range(k)]
    for i in range(5): x = 7.4 + (i % 3) * 1.4; z = -2.4 + (i // 3) * 2.4; q.b("olive", x, 1.5, z, 1.1, 2.8, 2.1, 0, .16); q.b("olive", x, 3.2, z, .2, .3, 1.3, 0, .03); q.c("dark", (x, 2.9, z + .75), (x, 3.3, z + .85), .2, n=8)
    [(q.c("green" if i else "red", (7.8 + i * 2.4, 0, 4.4), (7.8 + i * 2.4, 3.3, 4.4), 1.05, n=20, bev=.06), [q.c("dark", (7.8 + i * 2.4, y, 4.4), (7.8 + i * 2.4, y + .14, 4.4), 1.12, n=20, bev=0) for y in (.1, 1.1, 2.2, 3.16)]) for i in range(2)]
    q = At("mast", 0, 0); q.b("conc2", 0, .8, 0, 4.4, 1.6, 4.4, 0, .15); q.c("steel", (0, 1.4, 0), (0, 46, 0), .75, .36, 14); [q.c("dark", (0, y, 0), (0, y + .5, 0), .82 - y * .008, n=14) for y in (1.5, 16, 31)]; ladder(q, 0, .95, 3, 44, 1.1); q.b("dark", 0, 45.4, 0, 9, .4, 3.4, 0, .05); rail("mast", [(-4.4, 45.6, -1.6), (4.4, 45.6, -1.6), (4.4, 45.6, 1.6), (-4.4, 45.6, 1.6), (-4.4, 45.6, -1.6)], 2.4, "steel", 3)
    [(lampb(q, x, y, -2, 2.1, 1.7, -34), lampb(At("mast", 0, 0, 180), x, y, -2, 2.1, 1.7, -34)) for x in (-3.3, -1.1, 1.1, 3.3) for y in (47, 49.2)]; [q.b("dark", 0, y, 0, 8.8, .3, .5, 0, .04) for y in (47, 49.2)]; q.b("grey", 1.6, 4.4, 0, 1.3, 2.4, 1.8, 0, .08); q.w("steel", [(0, 49, 0), (0, 53, 0)], .07, 0, 6)
    q = At("socket", 0, 0); q.b("conc2", 0, .3, 0, 2.4, .6, 2.4, 0, .1); q.c("white", (0, .5, 0), (0, 22, 0), .24, .16, 10); [q.c("red", (0, y, 0), (0, y + 2.4, 0), .26, .24, 10, 0) for y in (3, 8, 13, 18)]
    for i in range(5): z0, z1 = .4 + i * 1.7, .4 + (i + 1) * 1.7; q.c(("sock", "white")[i % 2], (0, 21.4 - i * .16, z0), (0, 21.24 - i * .16, z1), 1.05 - i * .13, .92 - i * .13, 14, 0)
    q = At("pole", 0, 0); q.b("conc2", 0, .5, 0, 5, 1, 5, 0, .15); q.b("conc", 0, 1.3, 0, 3.4, .7, 3.4, 0, .12); q.c("white", (0, 1.5, 0), (0, 40, 0), .34, .18, 14); q.c("brass", (0, 40, 0), (0, 40.7, 0), .36, .1, 14, 0); q.w("wire", [(.32, 3, 0), (.32, 39.6, 0)], .035, 0, 4)
    bm = bmesh.new(); N, K = 22, 10; G_ = [[bm.verts.new(B(.4 + 17 * i / N, 38.8 - 10.6 * k / K - .7 * (i / N) ** 2, math.sin(i * .62 + k * .12) * .95 * (i / N) ** .7)) for k in range(K + 1)] for i in range(N + 1)]
    F_ = [bm.faces.new((G_[i][k], G_[i + 1][k], G_[i + 1][k + 1], G_[i][k + 1])) for i in range(N) for k in range(K)]; bmesh.ops.solidify(bm, geom=F_, thickness=.09); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); done(bm, "flag", "cloth", 0, 1)
def shelter():
    g = "shelter"; rx, ry = 34, 30; q = At(g, 0, 0); vault(g, "corr", rx, ry, -34, 34, .8, 26, .34, 34)
    for z in (-34.2, -17, 0, 17, 34): vault(g, "conc" if abs(z) > 30 else "beam", rx + (.9 if abs(z) > 30 else -.7), ry + (.9 if abs(z) > 30 else -.7), z - .7, z + .7, 2.2 if abs(z) > 30 else .9, 26)
    cap(g, "corr2", rx - .6, ry - .6, 33.2, .5, 26); [q.b("beam", x, 13, 32.9, .5, 26 - abs(x) * .34, .5, 0, .04) for x in (-18, -9, 0, 9, 18)]; [q.b("beam", 0, y, 32.8, 58 - y * .9, .5, .5, 0, .04) for y in (8, 17)]
    for s in (-1, 1): q.b("conc2", s * 34, 1.6, 0, 3, 3.2, 70, 0, .2); q.w("steel", [(s * 31, 11, -32), (s * 31, 11, 32)], .4, 0, 8); q.w("red", [(s * 31.8, 8.6, -32), (s * 31.8, 8.6, 32)], .22, 0, 8)
    [(q.b("dark", x, 27.2 - abs(x) * .28, z, .9, .5, 9, 0, .05), q.b("lampw", x, 26.9 - abs(x) * .28, z, .7, .2, 8.6, 0, 0)) for x in (-10, 10) for z in (-22, 0, 22)]
    o = At(g, -24, 25, 0); [o.b("red", 0, 1.1 + j * 1.05, 0, 6, 1, 3, 0, .06) for j in range(4)]; o.b("dark", 0, 4.9, 0, 6.2, .2, 3.2, 0, .04); [o.b("steel", 0, 1.2 + j * 1.05, -1.56, 3.4, .14, .14, 0, .02) for j in range(4)]; crate(q, 23, 0, 26, 6, 4, 5, 8); crate(q, 24, 4, 26, 4.6, 2.6, 4, -10); crate(q, 25, 0, 18, 5, 3.4, 5, -4); [q.c("red", (-28.6 + i * 1.2, 0, 14), (-28.6 + i * 1.2, 3, 14), .46, n=14, bev=.1) for i in range(3)]
def sgate():
    """Ворота укрытия: стальная рама с балкой, три раздвижные створки с каждой стороны на рельсах, открыты."""
    g = "sgate"; q = At(g, 0, 0); X, H = 37, 22.4; bm = bmesh.new()
    for z in (-34.9, -34.4):                    # стенка между сводом и рамой
        xs = [-X + i * 2 * X / 74 for i in range(75)]; lo = [30 * math.sqrt(max(0, 1 - (x / 34) ** 2)) if abs(x) < 34 else 0 for x in xs]; row = [(bm.verts.new(B(x, min(y, 26.6), z)), bm.verts.new(B(x, 26.6, z))) for x, y in zip(xs, lo)]
        for i in range(74):
            if lo[i] < 26.6 or lo[i + 1] < 26.6:
                try: bm.faces.new((row[i][0], row[i + 1][0], row[i + 1][1], row[i][1]))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.001); done(bm, g, "corr2", 0, 1)
    for s in (-1, 1):
        q.b("conc2", s * X, .7, -38.4, 2.6, 1.4, 9, 0, .15); q.b("corr2", s * (X + .1), 13.5, -38.4, .4, 25.6, 7.6, 0, .03); [q.b("corr2", s * (X + .35), 13.5, -42 + i * .9, .3, 25.4, .45, 0, .05) for i in range(9)]
        for z in (-42, -35.2): q.b("beam", s * (X - .3), 13.4, z, 1.5, 26, 1.1, 0, .08)
        q.b("yel", s * (X - .3), 3.4, -42.6, 1.54, 4, .1, 0, 0); [q.b("blk", s * (X - .3), 1.9 + i * 1.15, -42.64, 1.5, .55, .1, 0, 0, 0, 24 * s) for i in range(4)]
        for k in range(3):                      # створки уходят одна за другую
            x, z = s * (31.6 - k * .75), -36.4 - k * 1.75; w_, h = 10.2, H - .5; q.b("green", x, h / 2 + .35, z, w_, h, .35, 0, .03)
            for u in (-w_ / 2 + .35, w_ / 2 - .35): q.b("green", x + u, h / 2 + .35, z - .1, .7, h, .8, 0, .06)
            for y in (.75, 7.6, 14.4, h): q.b("green", x, y, z - .1, w_, .75, .8, 0, .06)
            [q.b("green", x - w_ / 2 + 1.35 + i * .94, 9.7, z - .28, .34, 10.8, .3, 0, .05) for i in range(9)]
            [(q.b("dark", x + u, 17.9, z - .3, 2.7, 4.2, .16, 0, .03), q.b("win", x + u, 17.9, z - .4, 2.2, 3.7, .06, 0, 0), q.b("green", x + u, 17.9, z - .45, .16, 3.7, .08, 0, 0), q.b("green", x + u, 17.9, z - .45, 2.2, .16, .08, 0, 0)) for u in (-3, 0, 3)]
            q.b("yel", x, 2.5, z - .34, w_ - 1.4, 2.6, .12, 0, 0); [q.b("blk", x - w_ / 2 + 1.7 + i * 1.75, 2.5, z - .42, .8, 2.62, .06, 0, 0, 0, 28) for i in range(5)]
            [(q.c("dark", (x + u, .42, z - .25), (x + u, .42, z + .25), .5, n=16), q.b("steel", x + u, .85, z - .52, 1.6, .5, .12, 0, .03), q.b("dark", x + u, h + .55, z, 1.5, .5, .9, 0, .05), q.c("steel", (x + u, h + .95, z - .3), (x + u, h + .95, z + .3), .4, n=14)) for u in (-3.4, 3.4)]
            q.w("steel", [(x - s * 4.2, 8.6, z - .55), (x - s * 4.2, 8.6, z - 1), (x - s * 4.2, 11.4, z - 1), (x - s * 4.2, 11.4, z - .55)], .12, 0, 6)
        # калитка в передней створке, пульт и лампа на стойке
        x, z = s * 31.2, -40.5; q.b("dark", x, 6.6, z - .1, 3.6, 7.4, .3, 0, .04); q.b("green", x, 6.6, z - .24, 3.2, 7, .2, 0, .05); q.b("steel", x + s * 1.1, 6.4, z - .42, .2, 1, .2, 0, .04)
        q.b("yel", s * (X - .3), 7.4, -42.9, 1.3, 2, .6, 0, .08); q.c("red", (s * (X - .3), 7.8, -43.2), (s * (X - .3), 7.8, -43.4), .28, n=12); q.c("scr", (s * (X - .3), 7, -43.2), (s * (X - .3), 7, -43.4), .22, n=12); q.w("cable", [(s * (X - .3), 8.4, -42.8), (s * (X - .3), 22.6, -42.8)], .13, 0, 6)
        lampb(q, s * 21, 27.6, -43.4, 3.4, 1.8, -30)
    for k in range(3): q.b("steel", 0, .1, -36.4 - k * 1.75, 2 * X - 2, .22, .35, 0, .02); q.b("steel", 0, H + 1.5, -36.4 - k * 1.75, 2 * X - 2, .4, .5, 0, .03)
    q.b("conc2", 0, .04, -38.2, 2 * X, .1, 7.6, 0, .02)
    # балка над воротами: пояса, раскосы, обшивка, козырёк
    q.b("green", 0, 24.6, -42, 2 * X + .6, 3.6, .5, 0, .05); [q.b("green", 0, y, -42.3, 2 * X + .8, .7, 1, 0, .08) for y in (22.9, 26.5)]; [q.b("green", -X + 1 + i * 4.5, 24.6, -42.4, .5, 3, .6, 0, .05) for i in range(17)]
    q.b("yel", 0, 22.75, -42.85, 2 * X - 3, .55, .14, 0, 0); [q.b("blk", -X + 3 + i * 2.35, 22.75, -42.9, 1, .56, .14, 0, 0, 0, 30) for i in range(30)]
    q.b("roofd", 0, 27.1, -38.6, 2 * X + 1.2, .4, 8.8, 0, .05); [q.b("corr", -X + .4 + i * 1.85, 27.4, -38.6, .8, .4, 8.8, 0, .08) for i in range(40)]
    q.b("dark", 0, 28.2, -42.4, 1.3, 1.6, 1.3, 0, .1); q.c("red", (0, 29, -42.4), (0, 30.3, -42.4), .55, .4, 16)
    [q.b("dark", x, 21.9, -41.2, 5, .4, .8, 0, .05) for x in (-12, 0, 12)]; [q.b("lampw", x, 21.66, -41.2, 4.6, .14, .6, 0, 0) for x in (-12, 0, 12)]
def canopy():
    g = "canopy"; q = At(g, 0, 0); W_ = 27.6
    for s in (-1, 1):
        for z in (-19, 0, 19): q.b("conc2", s * 13.2, .4, z, 1.9, .8, 1.9, 0, .1); q.b("green", s * 13.2, 8.4 + (z + 19) * .03, z, .8, 16, .8, 0, .06); q.w("green", [(s * 13.2, 12.6, z), (s * 9.6, 16.4, z)], .22, 0, 6)
        q.b("green", s * 13.2, 16.4, 0, .7, .9, 40, 0, .05); [q.w("green", [(s * 13.2, 1.2, z), (s * 13.2, 14.8, z + 19)], .12, 0, 5) for z in (-19, 0)]; [q.w("green", [(s * 13.2, 14.8, z), (s * 13.2, 1.2, z + 19)], .12, 0, 5) for z in (-19, 0)]
    for z in (-19, -9.5, 0, 9.5, 19): q.b("green", 0, 16.8, z, W_, .6, .5, 0, .04); q.b("green", 0, 18.9, z, W_, .5, .5, 0, .04); [q.w("green", [(-13.2 + i * 3.3, 16.8 if i % 2 else 18.9, z), (-9.9 + i * 3.3, 18.9 if i % 2 else 16.8, z)], .13, 0, 5) for i in range(8)]
    q.b("roofd", 0, 19.4, 0, W_, .3, 43, 0, .03); [q.b("corr", -13.3 + i * 1.4, 19.75, 0, .75, .45, 43.2, 0, .1) for i in range(20)]; q.b("dark", 0, 19.3, -21.7, W_, .9, .4, 0, .05)
    q.b("conc", 0, 3.4, 20.6, W_, 6.8, .8, 0, .08); q.b("corr2", 0, 12, 20.6, W_, 10.6, .3, 0, .03); [q.b("corr2", -13 + i * 1.86, 12, 20.4, .7, 10.4, .3, 0, .08) for i in range(15)]
    [q.b("dark", x, 16.2, 0, .8, .4, 12, 0, .05) for x in (-6, 6)]; [q.b("lampw", x, 15.95, 0, .6, .16, 11.6, 0, 0) for x in (-6, 6)]
    q.b("wood2", -6.5, 3.6, 18.4, 11, .4, 3.6, 0, .04); [q.b("dark", -6.5 + s * 5, 1.8, 18.4, .4, 3.4, 3.2, 0, .04) for s in (-1, 1)]; q.b("red", -9, 4.6, 18.4, 3, 1.6, 1.6, 8, .1); q.b("steel", -5, 4, 18, 3, .3, .5, 24, .05); q.b("dark", -3, 4.5, 18.8, 1.6, 1.3, 1.4, 0, .1)
    [(q.c("rub", (7 + (i % 2) * 4.4, .1 + (i // 2) * 1.5, 17.4), (7 + (i % 2) * 4.4, 1.5 + (i // 2) * 1.5, 17.4), 2.1, n=22, bev=.3), q.c("dark", (7 + (i % 2) * 4.4, .1 + (i // 2) * 1.5, 17.4), (7 + (i % 2) * 4.4, 1.56 + (i // 2) * 1.5, 17.4), 1.1, n=16)) for i in range(5)]
def tower():
    g = "tower"; q = At(g, 0, 0); q.b("plas", 0, 8, 4, 40, 16, 26, 0, .15); q.b("conc2", 0, 1, 4, 40.8, 2, 26.8, 0, .12); q.b("conc2", 0, 16.4, 4, 41.4, 1, 27.4, 0, .1); q.b("roofd", 0, 16.7, 4, 39.6, .6, 25.6, 0, .05); [window(q, x, 6, -9, 5, 3.6) for x in (-15, -8, 8, 15)]; [window(q, x, 12.2, -9, 5, 3.2) for x in (-15, -8, 0, 8, 15)]; door(q, 0, -9.05, 5, 7.6, "green"); q.b("conc", 0, 9.2, -11, 9, .5, 5, 0, .08); [q.b("conc2", s * 3.8, 4.6, -13, .6, 9, .6, 0, .05) for s in (-1, 1)]; [q.b("conc2", 0, .2 + i * .3, -12.4 + i * 1, 8, .5, 2, 0, .04) for i in range(3)]
    for s in (-1, 1): [window(q, s * 20, y, z, 5, 3.4, 2, s) for y in (6, 12.2) for z in (0, 8)]; q.w("steel", [(s * 19, 16, -9.4), (s * 19, .4, -9.4)], .26, 0, 8); q.b("grey", s * 12, 18, 9, 4.6, 2.6, 4, 0, .15); q.c("dark", (s * 12, 19.3, 9), (s * 12, 19.6, 9), 1.5, n=20)
    q.b("conc", 0, 30, 6, 14, 28, 14, 0, .2); [q.b("conc2", s * 7, 30, 6 + t * 7, 1, 28, 1, 0, .08) for s in (-1, 1) for t in (-1, 1)]; [q.b("win", 0, y, -1.06, 2.4, 4, .1, 0, 0) for y in (22, 29, 36)]; [q.b("white", 0, y, -1.12, 2.8, .3, .2, 0, .02) for y in (20, 24, 27, 31, 34, 38)]
    pr = lambda r, k=8: [(r * math.cos(2 * pi * (i + .5) / k), r * math.sin(2 * pi * (i + .5) / k)) for i in range(k)]
    def oct_(p, r0, r1, y0, y1): bm = bmesh.new(); a, d = [[bm.verts.new(B(x, y, 6 + z)) for x, z in pr(r)] for r, y in ((r0, y0), (r1, y1))]; [bm.faces.new((a[i], a[(i + 1) % 8], d[(i + 1) % 8], d[i])) for i in range(8)]; bm.faces.new(a[::-1]); bm.faces.new(d); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return done(bm, g, p, .06, 1)
    oct_("conc", 8, 13, 44, 47); oct_("conc2", 15.4, 15.4, 47, 47.8); oct_("plas", 11.6, 11.8, 47.8, 50.6); oct_("win", 11.7, 13, 50.6, 57); oct_("white", 13.6, 13.6, 57, 57.7); oct_("roofd", 14.6, 13.4, 57.7, 59)
    for i in range(8):
        a, d = pr(11.9)[i], pr(13.2)[i]; q.w("white", [(a[0], 50.5, 6 + a[1]), (d[0], 57.1, 6 + d[1])], .3, 0, 6); a2, d2 = pr(11.9)[(i + 1) % 8], pr(13.2)[(i + 1) % 8]; q.w("white", [((a[0] + a2[0]) / 2, 50.5, 6 + (a[1] + a2[1]) / 2), ((d[0] + d2[0]) / 2, 57.1, 6 + (d[1] + d2[1]) / 2)], .14, 0, 6)
        e, e2 = pr(15)[i], pr(15)[(i + 1) % 8]; [q.w("yel", [(e[0], y, 6 + e[1]), (e2[0], y, 6 + e2[1])], .1, 0, 6) for y in (49.4, 51)]; [q.w("yel", [(e[0] + (e2[0] - e[0]) * t, 47.8, 6 + e[1] + (e2[1] - e[1]) * t), (e[0] + (e2[0] - e[0]) * t, 51, 6 + e[1] + (e2[1] - e[1]) * t)], .1, 0, 6) for t in (0, .33, .66)]
    q.c("steel", (0, 59, 6), (0, 66, 6), .5, .4, 12); q.c("white", (0, 66, 6), (0, 69.4, 6), 2.4, 2.4, 24, .3); q.c("white", (0, 69.4, 6), (0, 70.6, 6), 2.4, .8, 24, .1); [q.w("steel", [(x, 59, z), (x, 59 + h, z)], .09, 0, 6) for x, z, h in ((-7, 2, 12), (7, 2, 9), (-6, 11, 7), (6, 12, 14))]; [q.b("red", x, 59 + h, z, .5, .7, .5, 0, .08) for x, z, h in ((-7, 2, 12), (6, 12, 14))]; q.c("grey", (5, 60, 6), (6.4, 61.4, 3.4), 2, 1.5, 20)
def hut():
    g = "hut"; q = At(g, 0, 0); rx, ry = 17, 15.6; vault(g, "corr", rx, ry, -28, 28, .5, 22, .26, 40, .6); q.b("conc2", 0, .4, 0, 36, .8, 58, 0, .12); cap(g, "corr2", rx - .3, ry - .3, -27.6, .5, 22, None, .6); cap(g, "corr2", rx - .3, ry - .3, 27.1, .5, 22, None, .6); [vault(g, "green", rx + .3, ry + .3, z - .5, z + .5, 1.1, 22, y0=.6) for z in (-28, 28)]
    door(q, 0, -28, 5.6, 8, "green", .6); window(q, -8.6, 6, -27.9, 4.4, 3.4); window(q, 8.6, 6, -27.9, 4.4, 3.4); q.b("roofd", 0, 9.8, -30, 9, .4, 4.4, 0, .06, 8); [q.w("green", [(s * 4, 9.6, -31.8), (s * 4, 7, -28)], .14, 0, 6) for s in (-1, 1)]; [q.b("conc", 0, .2 + i * .2, -31.4 + i * .8, 7, .4, 1.6, 0, .04) for i in range(2)]; q.b("dark", 0, 12.2, -28.2, 3, 1.4, .3, 0, .05); [q.b("grill", 0, 11.8 + j * .26, -28.38, 2.7, .1, .08, 0, 0) for j in range(4)]
    for s in (-1, 1):
        for z in (-16, -2, 12): q.b("green", s * 14.6, 7.4, z, 5.6, 6, 6.4, 0, .1); q.b("win", s * 17.45, 7.4, z, .1, 3.8, 4.6, 0, 0); q.b("white", s * 17.5, 7.4, z, .14, 3.9, .2, 0, .02); q.b("white", s * 17.5, 7.4, z, .14, .2, 4.7, 0, .02); q.b("roofd", s * 14.8, 10.6, z, 6.6, .4, 7.4, 0, .06)
        q.b("grey", s * 18.6, 2.6, 21, 2.6, 3.6, 4.4, 0, .12); q.b("grill", s * 19.95, 2.9, 21, .08, 2.6, 3.6, 0, 0)
    [(q.c("steel", (0, 15.6, z), (0, 18.6, z), .7, n=14), q.c("dark", (0, 18.6, z), (0, 19, z), 1.1, n=14)) for z in (-14, 6)]; bags(q, -14, -5, -34, 4); bags(q, 5, 14, -34, 4)
def fuelp():
    g = "tanks"; q = At(g, 0, 0); q.b("conc2", 0, .3, 0, 40, .6, 34, 0, .1); [q.b("conc", 0, 1.4, s * 16.6, 40, 2.2, .8, 0, .08) for s in (-1, 1)]; [q.b("conc", s * 19.6, 1.4, 0, .8, 2.2, 34, 0, .08) for s in (-1, 1)]
    for z in (-7.6, 7.6):
        q.c("white", (-14, 7.6, z), (14, 7.6, z), 5.4, n=32, bev=.1); [q.c("white", (s * 14, 7.6, z), (s * 15.6, 7.6, z), 5.4, 3, 32, .1) for s in (-1, 1)]; [q.c("grey", (x, 7.6, z), (x + .3, 7.6, z), 5.5, n=32, bev=0) for x in (-9.4, 0, 9.2)]; [q.b("conc", x, 2.2, z, 2, 3.4, 9, 0, .1) for x in (-9.4, 9.4)]; q.c("red", (-3, 7.6, z), (-1.6, 7.6, z), 5.46, n=32, bev=0); [(q.c("steel", (x, 12.8, z), (x, 14, z), .9, n=16), q.c("dark", (x, 14, z), (x, 14.3, z), 1.1, n=16)) for x in (-6, 6)]
        q.b("steel", 0, 13.2, z, 24, .2, 2.4, 0, .02); [rail(g, [(-12, 13.2, z + d), (12, 13.2, z + d)], 2.6, "yel", 4) for d in (-1.2, 1.2)]; ladder(q, -15.9, z, .6, 15.6, 1.4); q.w("steel", [(12, 2.6, z), (12, 1.6, z), (17.6, 1.6, z), (17.6, 1.6, 0)], .4, 4, 10)
    q.b("green", 17.4, 2.6, 0, 3, 4, 5, 0, .12); q.b("scr", 15.86, 3.4, 0, .06, .9, 1.6, 0, 0); [q.c("red", (17.4, 4.6, z), (17.4, 5.4, z), .7, n=16) for z in (-1.4, 1.4)]; q.w("hose", [(17.4, 2, -2.6), (18, .9, -6), (14, .9, -11), (17, .9, -14), (12, .9, -14)], .3, 8, 8)
def radar():
    g = "radar"; q = At(g, 0, 0); q.b("green", 0, 5.4, 0, 9, 5.6, 20, 0, .15); q.b("dark", 0, 2.2, 0, 3.6, 1, 24, 0, .1); [q.wheel(s * 3.6, 1.9, z, 1.9, 1.3) for s in (-1, 1) for z in (4.4, 8.6)]; [q.b("green", s * 4.56, 5.4, z, .16, 5.2, .4, 0, .03) for s in (-1, 1) for z in (-9, -4.5, 0, 4.5, 9)]; [(q.w("steel", [(s * 4.4, 2.8, z), (s * 7.6, 2.4, z), (s * 7.6, .4, z)], .26, 0, 8), q.c("dark", (s * 7.6, .05, z), (s * 7.6, .4, z), 1, n=16)) for s in (-1, 1) for z in (-9, 1)]
    door(q, 0, -10.05, 3.4, 5, "green", 2.8); [q.b("steel", 0, .5 + i * .8, -12.4 + i * .6, 3, .16, .8, 0, .02) for i in range(4)]; q.b("grey", 0, 8.6, -6, 5, 1, 4, 0, .1); q.c("dark", (0, 8.2, 3), (0, 10.6, 3), 2.2, 1.8, 24); q.c("steel", (0, 10.6, 3), (0, 11.2, 3), 1.4, n=24); q.w("cable", [(4.4, 4, 9), (6, 1, 11), (10, .2, 12), (13, .2, 8), (15, .2, 11)], .2, 8, 8); q.b("olive", 15.6, 2, 13, 5, 4, 7, 10, .2); q.b("grill", 13.4, 2.4, 12.6, .3, 2, 4, 10, 0)
    g = "radartop"; q = At(g, 0, 0); q.c("dark", (0, 0, 0), (0, 2.6, 0), 1.2, .8, 18); q.b("dark", 0, 3, .4, 6, 1, 1.6, 0, .1); N = 14
    bm = bmesh.new(); G_ = [[bm.verts.new(B(-11 + 22 * i / N, 3 + 9 * k / 5, -1.6 + 1.9 * ((i / N * 2 - 1) ** 2) * -1 + .9 * abs(k / 5 - .5))) for k in range(6)] for i in range(N + 1)]; F_ = [bm.faces.new((G_[i][k], G_[i + 1][k], G_[i + 1][k + 1], G_[i][k + 1])) for i in range(N) for k in range(5)]; bmesh.ops.solidify(bm, geom=F_, thickness=.2); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); done(bm, g, "olive", 0, 1)
    f_ = lambda x: -1.6 - 1.9 * (x / 11) ** 2; [q.w("dark", [(x, 3, f_(x) + .7), (x, 7.5, f_(x) + .1), (x, 12, f_(x) + .7)], .16, 4, 6) for x in (-10.8, -7.2, -3.6, 0, 3.6, 7.2, 10.8)]; [q.w("dark", [(x, y, f_(x) + (.5 if y != 7.5 else .1)) for x in (-10.8, -7.2, -3.6, 0, 3.6, 7.2, 10.8)], .14, 4, 6) for y in (3.2, 7.5, 11.8)]; [q.w("dark", [(s * 2.6, 3, .4), (s * 3.6, 9, f_(3.6) + .4)], .2, 0, 6) for s in (-1, 1)]; q.w("dark", [(0, 2.6, -.4), (0, 3.4, -6), (0, 6.8, -8)], .2, 4, 8); q.b("grey", 0, 7.2, -8, 1.8, 1.2, 1, 0, .1)
def fueltruck():
    s_ = SRC[SRC.index("def truck():"):SRC.index("def shop_():")].replace('g = "fuel"; q = At(g, 25, -63, 24)', 'g = "truck"; q = At(g, 0, 0, 180)').replace("math.radians(24)", "math.radians(180)"); i = s_.index('; txt(g, "stl"'); s_ = s_[:i] + "\n"; exec(s_, globals()); truck()
ALL = dict(wall=wall, watch=watch, gate=gate, small=small, shelter=shelter, sgate=sgate, canopy=canopy, tower=tower, hut=hut, fuelp=fuelp, radar=radar, fueltruck=fueltruck); PICK = [a for a in A if a in ALL] or list(ALL); SUF = "" if len(PICK) == len(ALL) else "_new"; [ALL[k]() for k in PICK]
exec(compile(SRC[SRC.index("def nodes_room():"):SRC.index("O = {}\nfor g, objs")], "room.py", "exec"), globals())
O = {}
for g, objs in PARTS.items():
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = "base_" + g; O[g] = o
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9 and f.calc_center_median().z < .12], context="FACES"); bm.to_mesh(o.data); bm.free()
print("BAZA", {g: sum(len(p.vertices) - 2 for p in o.data.polygons) for g, o in O.items()})
box_ = lambda o: [(min(v.co[i] for v in o.data.vertices), max(v.co[i] for v in o.data.vertices)) for i in range(3)]
if "shot" in A:
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.62, .76, 1, 1); bg.inputs[1].default_value = .9
    s = bpy.data.lights.new("s", "SUN"); s.energy = 4; s.angle = .02; so = bpy.data.objects.new("s", s); so.rotation_euler = (B(10, -14, 9) - B(0, 0, 0)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(so); sc.render.film_transparent = "cut" in A; "cut" in A or bpy.ops.mesh.primitive_plane_add(size=900)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(38); cam.data.clip_end = 2000; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 760, 560; sc.view_settings.view_transform = "Standard"
    for g, o in O.items():
        [setattr(k, "hide_render", k != o) for k in O.values()]; bb = box_(o); c0 = V([(a + d) / 2 for a, d in bb]); r = math.sqrt(sum((d - a) ** 2 for a, d in bb)) / 2; cam.location = c0 + V((.62, -1, .42)).normalized() * r * (4 if g in ("tower", "watch", "mast", "pole", "socket") else 3.3); cam.rotation_euler = (c0 - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = OUT + ("/cut_%s.png" if "cut" in A else "/shot_%s.png") % g; bpy.ops.render.render(write_still=True)
if "export" in A:
    import json
    for g, o in O.items(): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0014, area_weight=0); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "/kit%s.blend" % SUF, compress=True); P0 = json.load(open(OUT + "/parts.json")) if SUF else {}; json.dump({**P0, **{g: [[(a + d) / 2 for a, d in box_(o)], [d - a for a, d in box_(o)]] for g, o in O.items()}}, open(OUT + "/parts.json", "w"), indent=0)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in O.values()]; [o.data.materials.clear() for o in O.values()]; bpy.ops.export_scene.gltf(filepath=OUT + "/kit%s.glb" % SUF, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_materials="NONE")
print("OK")
