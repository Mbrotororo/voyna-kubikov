"""Набор для построек карты. Одна и та же постройка сразу даёт два вида: сетку (как выглядит целой) и кубики (на что рассыпается).
Координаты как в Roblox: x вправо, y вверх, z на нас, в стадах, от угла коробки W x H x D."""
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree

# имя: (материал Roblox, цвет, материал кубика из Vox.Mat, шероховатость и цвет для пробной картинки берутся отсюда же)
MAT = {
    "log": ("Wood", (134, 96, 62), 15), "end": ("Wood", (186, 146, 98), 15), "plank": ("WoodPlanks", (142, 106, 70), 5), "old": ("WoodPlanks", (112, 96, 80), 5),
    "board": ("Wood", (124, 90, 58), 5), "floor": ("WoodPlanks", (150, 116, 80), 10), "white": ("Wood", (226, 222, 212), 9), "blue": ("Wood", (74, 112, 134), 11), "green": ("Wood", (72, 104, 78), 11),
    "shingle": ("Wood", (92, 74, 62), 6), "tile": ("Slate", (138, 66, 52), 6), "sheet": ("Metal", (116, 122, 128), 8), "rust": ("CorrodedMetal", (146, 96, 68), 8),
    "stone": ("Rock", (132, 130, 126), 3), "cobble": ("Cobblestone", (138, 134, 128), 3), "concrete": ("Concrete", (158, 156, 150), 3), "brick": ("Brick", (150, 84, 66), 1),
    "plaster": ("Plaster", (222, 206, 178), 4), "clay": ("Sandstone", (206, 172, 128), 14), "clay2": ("Sandstone", (186, 146, 102), 14), "metal": ("Metal", (96, 102, 108), 8), "dark": ("Metal", (52, 54, 58), 8),
    "glass": ("Glass", (150, 188, 204), 7), "snow": ("Snow", (240, 246, 252), 13), "leaf": ("Grass", (44, 92, 62), 16), "hay": ("Fabric", (204, 172, 100), 20), "cloth": ("Fabric", (176, 60, 52), 21), "canvas": ("Fabric", (148, 140, 104), 21),
    "sand": ("Fabric", (178, 158, 118), 20), "lampR": ("Neon", (255, 84, 72), 17), "lampY": ("Neon", (255, 206, 110), 18), "lampB": ("Neon", (96, 168, 255), 19), "foil": ("SmoothPlastic", (255, 255, 255), 16), "bark": ("Wood", (92, 70, 52), 5), "birch": ("Wood", (214, 210, 200), 5), "pine": ("Wood", (150, 98, 64), 5), "palmw": ("Wood", (148, 118, 84), 5), "cactus": ("Grass", (90, 100, 70), 16), "redrock": ("Sandstone", (190, 128, 88), 3), "moss": ("Grass", (92, 120, 58), 16),
    "red": ("Metal", (170, 52, 44), 8), "paint": ("SmoothPlastic", (236, 236, 230), 9),
}
R = random.Random(1)
RU = random.Random(7)  # сдвиги рисунка: отдельно, чтобы форма построек от них не зависела
# полосы на листах текстур (tex.py): лист, верх полосы и высота в стадах, средний цвет, рисунок вдоль длинной стороны
STRIP = {"planks": (0, 0, 8, (143, 128, 111), 1), "painted": (0, 8, 8, (192, 188, 180), 1), "shingle": (0, 16, 8, (120, 111, 98), 0), "brick": (0, 24, 8, (126, 102, 91), 0),
         "plaster": (1, 0, 8, (208, 203, 195), 0), "concrete": (1, 8, 8, (170, 166, 158), 0), "masonry": (1, 16, 8, (131, 127, 119), 0), "sheet": (1, 24, 8, (150, 144, 139), 0),
         "tile": (2, 0, 8, (143, 107, 91), 0), "rock": (2, 8, 8, (146, 143, 136), 0), "log": (2, 16, 4, (143, 119, 96), 1), "beam": (2, 20, 4, (162, 143, 120), 1), "bark": (2, 24, 4, (116, 109, 99), 1), "fabric": (2, 28, 4, (189, 183, 172), 1),
         "ends": (3, 0, 4, (144, 121, 97), 0), "birch": (3, 4, 4, (201, 196, 190), 1), "metal": (3, 8, 2, (203, 197, 193), 1), "rust": (3, 10, 2, (143, 111, 90), 1), "snow": (3, 12, 4, (231, 235, 241), 0)}
SHEET_H = (32, 32, 32, 16)
SKIN = {"log": "log", "end": "ends", "plank": "planks", "old": "planks", "board": "beam", "floor": "planks", "white": "painted", "blue": "painted", "green": "painted", "shingle": "shingle", "tile": "tile", "sheet": "sheet", "rust": "rust", "stone": "masonry", "cobble": "masonry", "concrete": "concrete", "brick": "brick",
        "plaster": "plaster", "clay": "plaster", "clay2": "plaster", "metal": "metal", "dark": "metal", "snow": "snow", "leaf": "fabric", "hay": "bark", "cloth": "fabric", "canvas": "fabric", "sand": "fabric", "bark": "bark", "birch": "birch", "pine": "bark", "palmw": "bark", "cactus": "fabric", "redrock": "rock", "road": "concrete", "moss": "fabric", "red": "metal", "paint": "metal", "rocks": "rock"}
MAT["rocks"] = ("Rock", (128, 124, 116), 3); MAT["road"] = ("Asphalt", (66, 66, 68), 12)
SLOT = ["tex0", "tex1", "tex2", "tex3", "leaves", "glass", "neonR", "neonY", "neonB"]  # из каких деталей состоит модель
# оттенки приглушённые: краска выгорела, дерево серое. Чего тут нет, считается по цвету материала
TINT = {"road": (.4, .4, .41), "log": (.84, .8, .76), "end": (.92, .87, .8), "plank": (.95, .9, .84), "old": (.8, .79, .79), "board": (.66, .6, .54), "floor": (.92, .87, .82), "white": (.95, .94, .91), "blue": (.5, .62, .68), "green": (.5, .58, .48), "shingle": (.82, .78, .75), "tile": (.98, .9, .86), "sheet": (.86, .88, .9), "rust": (.9, .82, .78),
        "stone": (.94, .92, .88), "cobble": (.86, .84, .82), "concrete": (.96, .95, .92), "brick": (.98, .92, .88), "plaster": (.97, .93, .85), "clay": (.96, .82, .63), "clay2": (.86, .7, .52), "snow": (.97, .98, 1.), "bark": (.72, .64, .57), "birch": (1., .98, .95), "pine": (1., .76, .6), "palmw": (1., .88, .72), "redrock": (1., .73, .55), "rocks": (.86, .84, .8), "red": (.62, .24, .2), "paint": (.96, .95, .92), "metal": (.44, .46, .48), "dark": (.22, .23, .25), "cloth": (.6, .27, .23), "canvas": (.6, .58, .43), "sand": (.72, .65, .5), "hay": (1., .86, .56), "moss": (.42, .48, .27)}
def slot(m): return f"tex{STRIP[SKIN[m]][0]}" if m in SKIN else {"foil": "leaves", "glass": "glass", "lampR": "neonR", "lampY": "neonY", "lampB": "neonB"}[m]
def tint(m):
    """оттенок, на который умножается текстура, чтобы вышел цвет материала"""
    if m not in SKIN: return (1., 1., 1.)
    if m in TINT: return TINT[m]
    a = STRIP[SKIN[m]][3]; c = MAT[m][1]; q = [x / y for x, y in zip(c, a)]; g = max(q); return tuple(min(1., x / max(1., g)) for x in q)


def rot(rx=0, ry=0, rz=0): return np.array(Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix())


def jit(a): return R.uniform(-a, a)


class K:
    def __init__(s, W, H, D, seed=1, low=False):
        s.W, s.H, s.D, s.low = W, H, D, low
        s.v = np.zeros((H, D, W), np.uint8); s.tri = []; s.name = ""; s.glazed = False; s.grid = 0 if low else 16
        R.seed(seed)
        y, z, x = np.mgrid[0:H, 0:D, 0:W]; s.c = np.stack([x + .5, y + .5, z + .5], -1).astype(np.float32)

    # ---- кубики ----
    def _win(s, lo, hi):
        a = [max(0, int(math.floor(q))) for q in lo]; b = [min(n, int(math.ceil(q))) for q, n in zip(hi, (s.W, s.H, s.D))]
        return (slice(a[1], b[1]), slice(a[2], b[2]), slice(a[0], b[0])) if all(p < q for p, q in zip(a, b)) else None

    def fill(s, c, half, M, m, round_=0):
        """ориентированная коробка (или цилиндр вдоль x, если round_) в кубики"""
        h = np.maximum(half, .5); e = np.abs(M) @ h; w = s._win(c - e, c + e)
        if not w: return
        l = (s.c[w] - np.array(c, np.float32)) @ M
        ok = (np.abs(l[..., 0]) <= h[0] + 1e-3)
        ok &= ((l[..., 1] ** 2 + l[..., 2] ** 2) <= (max(round_, .72)) ** 2) if round_ else ((np.abs(l[..., 1]) <= h[1] + 1e-3) & (np.abs(l[..., 2]) <= h[2] + 1e-3))
        s.v[w][ok] = m

    def air(s, x0, y0, z0, x1, y1, z1):
        w = s._win((x0, y0, z0), (x1, y1, z1))
        if w: s.v[w] = 0

    # ---- сетка ----
    def put(s, m, P, N, t, ST):
        """выпуклый многоугольник: точки P, нормали N, рисунок ST в стадах (вдоль, поперёк вниз). Режется там, где кончается полоса текстуры"""
        sh, top, h, _, _ = STRIP[SKIN[m]]; H = SHEET_H[sh]; Q = [(np.array(p, float), np.array(n, float), float(a), float(b)) for p, n, (a, b) in zip(P, N, ST)]
        lo = min(q[3] for q in Q); hi = max(q[3] for q in Q); k0 = math.floor(lo / h + 1e-4); k1 = max(k0 + 1, math.ceil(hi / h - 1e-4)); base = math.floor(min(q[2] for q in Q) / 32) * 32
        def clip(F, val, lim, sg):
            o = []
            for a, b in zip(F, F[1:] + F[:1]):
                da, db = (val(a) - lim) * sg, (val(b) - lim) * sg
                if da >= 0: o.append(a)
                if da * db < 0: f = da / (da - db); o.append(tuple(x + (y - x) * f for x, y in zip(a, b)))
            return o
        parts = [Q]
        if s.grid:  # по кускам 16 на 16 на 16, целыми многоугольниками: так граней меньше
            for a in range(3):
                for lim in range(s.grid, (s.W, s.H, s.D)[a], s.grid):
                    out = []
                    for F in parts:
                        d = [q[0][a] - lim for q in F]
                        if min(d) > -2.2 or max(d) < 2.2: out.append(F)
                        else: out += [clip(F, lambda q: q[0][a], lim, g) for g in (1, -1)]
                    parts = out
        for F0 in parts:
            if len(F0) < 3: continue
            lo = min(q[3] for q in F0); hi = max(q[3] for q in F0)
            for k in range(max(k0, math.floor(lo / h + 1e-4)), min(k1, max(math.floor(lo / h + 1e-4) + 1, math.ceil(hi / h - 1e-4)))):
                F = F0
                if lo < k * h - 1e-3: F = clip(F, lambda q: q[3], k * h, 1)
                if hi > (k + 1) * h + 1e-3: F = clip(F, lambda q: q[3], (k + 1) * h, -1)
                if len(F) < 3: continue
                uv = [((q[2] - base) / 32, (top + .03 + min(1, max(0, (q[3] - k * h) / h)) * (h - .06)) / H) for q in F]
                for i in range(1, len(F) - 1): s.tri.append((m, (F[0][0], F[i][0], F[i + 1][0]), (F[0][1], F[i][1], F[i + 1][1]), t, (uv[0], uv[i], uv[i + 1])))

    def face(s, m, P, N, t, uv=None, st=None):
        """многоугольник; N одна на всех или по точкам, t яркость, uv готовое место на картинке (листва), st рисунок в стадах"""
        P = [np.array(p, float) for p in P]; N = N if isinstance(N, list) else [N] * len(P)
        if m not in SKIN:
            uv = uv or [(0., 0.)] * len(P)
            for i in range(1, len(P) - 1): s.tri.append((m, (P[0], P[i], P[i + 1]), (N[0], N[i], N[i + 1]), t, (uv[0], uv[i], uv[i + 1])))
            return
        if st is None:
            n = np.abs(np.cross(P[1] - P[0], P[2] - P[0])); a = int(n.argmax()); st = [((p[0], p[2]) if a == 1 else (p[2], -p[1]) if a == 0 else (p[0], -p[1])) for p in P]
        s.put(m, P, N, t, st)

    def box(s, c, size, m, r=None, b=0.0, t=None, vox=True, skip="", vm=None, st=None, uv0=None):
        """коробка по середине c; skip каких сторон не видно (l r d u b f); st рисунок: "h" вдоль горизонтали, "v" стоймя, иначе сам; uv0 сдвиг рисунка (иначе случайный)"""
        M = np.eye(3) if r is None else r; c = np.array(c, float); h = np.array(size, float) / 2
        t = (1 + jit(.1)) if t is None else t
        if vox: s.fill(c, h, M, vm or MAT[m][2])
        if s.low == "off": return
        if s.low:  # издалека мелочь и короткие палки не видны, у тонких досок не видны торцы, низ не виден никогда
            g = sorted(h * 2)
            if g[2] < 2.2 or g[1] < 1.2 and g[2] < 8: return
            if g[0] < 1.3: j = int(np.argmin(h)); skip += "".join(q for q, a in zip("lrdubf", (0, 0, 1, 1, 2, 2)) if a != j)
            if r is None: skip += "d"
        skin = m in SKIN; S_ = STRIP[SKIN[m]] if skin else None; o = uv0 or (RU.random() * 32, RU.random() * (S_[2] if skin else 1))
        if uv0 is None and skin and h.max() > 5 and not S_[4]: o = (o[0], 0)
        for a, g, k in ((0, -1, "l"), (0, 1, "r"), (1, -1, "d"), (1, 1, "u"), (2, -1, "b"), (2, 1, "f")):
            if k in skip: continue
            u, v = [(1, 2), (2, 0), (0, 1)][a]; n = np.zeros(3); n[a] = g; q = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3); p[a] = g * h[a]; p[u] = su * h[u]; p[v] = sv * h[v]; q.append(c + M @ p)
            if g < 0: q.reverse()
            if not skin: s.face(m, q, M @ n, t); continue
            hu, hv = abs(M[1, u]), abs(M[1, v]); e = u if h[u] >= h[v] else v  # какая сторона вдоль рисунка
            if st == "h" or (st is None and not S_[4]): e = (u if hu < hv else v) if abs(hu - hv) > .1 else e
            elif st == "v": e = (u if hu > hv else v) if abs(hu - hv) > .1 else e
            f = v if e == u else u; A, B = M[:, e], M[:, f]; B = -B if B[1] > .05 else B; s.put(m, q, [M @ n] * 4, t, [(p @ A + o[0], p @ B + o[1]) for p in q])

    def beam(s, p, q, w, h, m, **k):
        """брус из точки p в точку q"""
        a, b = p, q
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); x = d / L
        up = np.array((0, 1, 0.)) if abs(x[1]) < .95 else np.array((0, 0, 1.))
        z = np.cross(x, up); z /= np.linalg.norm(z); y = np.cross(z, x)
        s.box((a + b) / 2, (L, h, w), m, np.stack([x, y, z], 1), **k)

    def log(s, a, b, r, m="log", n=8, r2=None, ends="end", t=None, vox=True, smooth=True, wob=.05):
        """бревно, труба, столб"""
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); x = d / L
        up = np.array((0, 1, 0.)) if abs(x[1]) < .95 else np.array((0, 0, 1.))
        z = np.cross(x, up); z /= np.linalg.norm(z); y = np.cross(z, x); M = np.stack([x, y, z], 1); r2 = r if r2 is None else r2
        t = (1 + jit(.13)) if t is None else t
        if vox: s.fill((a + b) / 2, np.array((L / 2, max(r, r2), max(r, r2))), M, MAT[m][2], (r + r2) / 2)
        if s.low == "off": return
        if s.low:
            if max(r, r2) < .7 and L < 8: return
            n = 3 if max(r, r2) < .7 else 4 if max(r, r2) < 2 else max(4, n // 2); ends = ends if max(r, r2) > 1.2 else None
        ph = jit(3.14); A, B, NN = [], [], []
        for i in range(n):
            q = ph + 2 * math.pi * i / n; u = math.cos(q) * y + math.sin(q) * z; k = 1 + (jit(wob) if n > 5 else 0)
            A.append(a + u * r * k); B.append(b + u * r2 * k); NN.append(u)
        skin = m in SKIN; S_ = STRIP[SKIN[m]] if skin else (0, 0, 4, 0, 1); rm = max(r, r2); o = RU.random() * 32
        for i in range(n):
            j = (i + 1) % n; N = [NN[i], NN[i], NN[j], NN[j]] if smooth else (NN[i] + NN[j]) / np.linalg.norm(NN[i] + NN[j]); P = [A[i], B[i], B[j], A[j]]
            if S_[4]: w = S_[2] * max(1, round(6.283 * rm / S_[2])) / n; st = [(o, i * w), (o + L, i * w), (o + L, i * w + w), (o, i * w + w)]  # волокна вдоль
            else: w = 6.283 * rm / n; g = -1 if x[1] > 0 else 1; st = [(i * w, g * (a[1] if x[1] else 0)), (i * w, g * (a[1] if x[1] else 0) + g * L * 1.), (i * w + w, g * (a[1] if x[1] else 0) + g * L), (i * w + w, g * (a[1] if x[1] else 0))]
            s.face(m, P, N, t, st=st if skin else None)
        if ends:
            for F, c_, sg, rr in ((A, a, -1, r), (B[::-1], b, 1, r2)):
                j = RU.randrange(8) * 4 + 2; w = 1.78 / rr if ends == "end" else 1; s.face(ends, F, sg * x, t, st=[(j + (p - c_) @ y * w, 2 + (p - c_) @ z * w) for p in F] if ends in SKIN else None)

    def bag(s, c, size, m="sand", ax=0, t=None):
        """мешок с песком: пухлая середина, поджатые концы"""
        c = np.array(c, float); h = np.array(size, float) / 2; t = (1 + jit(.12)) if t is None else t; s.fill(c, h * (1, .9, 1), np.eye(3), MAT[m][2])
        if s.low == "off": return
        if s.low: s.box(c, np.array(size) * .92, m, t=t, vox=False); return
        e = np.eye(3)[ax]; w = np.eye(3)[2 - ax]; n = 6; o = RU.random() * 32; g = jit(.12); G = []
        for f, k in ((-1, .5), (-.45, 1.02), (.45, 1.02), (1, .5)):
            row = []
            for i in range(n): q = (i + .5) / n * 6.283; u = w * math.cos(q) * h[2 - ax] * k + np.array((0, math.sin(q) * h[1] * k * 1.06, 0)); row.append((c + e * h[ax] * f + u + w * g * f, u / np.linalg.norm(u) + e * f * .5, (o + f * h[ax], i * 4 / n)))
            G.append(row)
        for a, b in zip(G, G[1:]):
            for i in range(n): j = (i + 1) % n; q = [a[i], b[i], b[j], a[j]]; y1 = a[i][2][1] + 4 / n; s.face(m, [v[0] for v in q], [v[1] for v in q], t, st=[q[0][2], q[1][2], (q[2][2][0], y1), (q[3][2][0], y1)])

    def prism(s, P, a, b, m, t=None, vox=True, st=None):
        """выпуклый многоугольник P [(u, v)] в плоскости (z, y), вытянутый по x от a до b"""
        t = (1 + jit(.06)) if t is None else t
        n = len(P); area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); P = P if area > 0 else P[::-1]
        if vox:
            w = s._win((min(a, b), min(p[1] for p in P), min(p[0] for p in P)), (max(a, b), max(p[1] for p in P), max(p[0] for p in P)))
            if w:
                c = s.c[w]; ok = np.ones(c.shape[:3], bool)
                for i in range(n):
                    (u0, v0), (u1, v1) = P[i], P[(i + 1) % n]; ok &= (u1 - u0) * (c[..., 1] - v0) - (v1 - v0) * (c[..., 2] - u0) >= -.35 * math.hypot(u1 - u0, v1 - v0)
                s.v[w][ok] = MAT[m][2]
        if s.low == "off": return
        g = (lambda q: [(-p[1], p[2]) for p in q]) if st == "v" else (lambda q: [(p[2], -p[1]) for p in q]); q = [(b, v, u) for u, v in P][::-1]; s.face(m, q, np.array((1., 0, 0)), t, st=g(q)); q = [(a, v, u) for u, v in P]; s.face(m, q, np.array((-1., 0, 0)), t, st=g(q))
        for i in range(n):
            (u0, v0), (u1, v1) = P[i], P[(i + 1) % n]; q = np.array((0, -(u1 - u0), v1 - v0), float); L = np.linalg.norm(q)
            if L > 1e-6: s.face(m, [(a, v0, u0), (a, v1, u1), (b, v1, u1), (b, v0, u0)][::-1], q / L, t)

    def blob(s, c, size, m, seed=0, sub=2, rough=.22, flat=True, vox=True, t=None, base=None):
        """камень, сугроб, крона: сфера, помятая шумом"""
        from mathutils import noise
        c = np.array(c, float); h = np.array(size, float) / 2; t = (1 + jit(.1)) if t is None else t
        if s.low and s.low != "off" and max(size) < 2.4: s.low, was = "off", s.low; s.blob(c, size, m, seed, sub, rough, flat, vox, t, base); s.low = was; return
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=max(1, sub - (1 if s.low else 0)), radius=1)
        for v in bm.verts:
            q = v.co * 1.4 + Vector((seed * 3.7, seed * 1.3, 5)); v.co *= 1 + rough * (noise.noise(q) * 1.5 + noise.noise(q * 2.3) * .6)
            if base is not None and v.co.y < base: v.co.y = base
        bm.normal_update()
        if vox:
            w = s._win(c - h, c + h)
            if w: l = (s.c[w] - c.astype(np.float32)) / np.maximum(h, .6); s.v[w][(l ** 2).sum(-1) <= 1] = MAT[m][2]
        if s.low != "off":
            o = (RU.random() * 32, RU.random() * 8)
            for f in bm.faces:
                P = [c + np.array(v.co) * h for v in f.verts]; a = int(np.abs(np.array(f.normal) / h).argmax()); q = [((p[0], p[2]) if a == 1 else (p[2], -p[1]) if a == 0 else (p[0], -p[1])) for p in P]
                g = lambda n: (lambda q: q / np.linalg.norm(q))(np.array(n) / h)
                s.face(m, P, g(f.normal) if flat else [g(v.normal) for v in f.verts], t * (1 + jit(.04) if flat else 1), st=[(x_ + o[0], y_ + o[1]) for x_, y_ in q])
        bm.free()

    # ---- итог: разрезать по кускам 16, посчитать тени, сжать одинаковые вершины ----
    def bake(s, cut=16, ao=20):
        T = s.tri
        if cut:
            for a in range(3):
                for k in range(cut, (s.W, s.H, s.D)[a], cut):
                    out = []
                    for q in T:
                        d = [p[a] - k for p in q[1]]
                        if min(d) > -2.2 or max(d) < 2.2: out.append(q); continue
                        lo, hi = [], []; V_ = [(q[1][i], q[2][i], np.array(q[4][i])) for i in range(3)]
                        for i in range(3):
                            j = (i + 1) % 3
                            if d[i] <= 0: lo.append(V_[i])
                            if d[i] >= 0: hi.append(V_[i])
                            if d[i] * d[j] < 0: f = d[i] / (d[i] - d[j]); x = tuple(g + (e - g) * f for g, e in zip(V_[i], V_[j])); lo.append(x); hi.append(x)
                        for g in (lo, hi):
                            for i in range(1, len(g) - 1): out.append((q[0],) + tuple((g[0][e], g[i][e], g[i + 1][e]) for e in (0, 1)) + (q[3], (g[0][2], g[i][2], g[i + 1][2])))
                    T = out
        flatv = [Vector(p) for q in T for p in q[1]]
        g = [Vector(p) for p in ((-60, 0, -60), (s.W + 60, 0, -60), (s.W + 60, 0, s.D + 60), (-60, 0, s.D + 60))]; n0 = len(flatv)
        tree = BVHTree.FromPolygons(flatv + g, [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(T))] + [(n0, n0 + 3, n0 + 2, n0 + 1)])
        rs = random.Random(4); dirs = []
        while len(dirs) < ao:
            d = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)))
            if .1 < d.length < 1: dirs.append(d.normalized())
        seen = {}; groups = {}
        for m, P, N, t, uv in T:
            mid = (P[0] + P[1] + P[2]) / 3; ck = tuple(int(min(max(mid[a], 0), (s.W, s.H, s.D)[a] - 1) // cut) if cut else 0 for a in range(3))
            G = groups.setdefault((slot(m), ck), ([], [], {})); idx = []; leaf = m == "foil"; mi = MIDS[m]
            fn = np.cross(P[1] - P[0], P[2] - P[0]); L = np.linalg.norm(fn)
            if L < 1e-7: continue
            fn /= L
            if fn @ (N[0] + N[1] + N[2]) < 0: P = (P[0], P[2], P[1]); N = (N[0], N[2], N[1]); fn = -fn; uv = (uv[0], uv[2], uv[1])
            for w, (p, n) in enumerate(zip(P, N)):
                n = n / (np.linalg.norm(n) or 1); q = tuple(np.round(p * 32).astype(int)); nk = tuple(np.round(n * 12).astype(int)); key = (q, nk)
                if leaf: seen[key] = 1
                if key not in seen:
                    o = Vector(p + (mid - p) * .06 + fn * .07); nv = Vector(fn); k = 0.
                    for d in dirs:
                        d = d if d.dot(nv) > 0 else -d; h = tree.ray_cast(o, d, 14)
                        if h[0] is not None: k += 1 - .75 * h[3] / 14
                    big = max(np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[1]), np.linalg.norm(P[0] - P[2])); seen[key] = 1 - .6 * k / len(dirs) * min(1, 5 / big + .28)  # на больших гранях тень в углу не должна заливать всю стену
                c = int(max(0, min(255, seen[key] * t * 205))); g = (int(round(uv[w][0] * 1024)), int(round(uv[w][1] * 1024))); kk = (q, nk, c // 10, g, mi)
                if kk not in G[2]: G[2][kk] = len(G[0]); G[0].append((q, tuple(n), c, (g[0] / 1024, g[1] / 1024), mi))
                idx.append(G[2][kk])
            if len(set(idx)) == 3: G[1].append(idx)
        s.groups = {k: (g[0], g[1]) for k, g in groups.items() if g[1]}
        return s


MID = list(MAT); MIDS = {m: i for i, m in enumerate(MID)}


def labels(v):
    """связные куски кубиков (через грани): номера и списки"""
    L = np.zeros(v.shape, np.int32); H, D, W = v.shape; out = []; full = v > 0
    for s0 in zip(*np.nonzero(full)):
        if L[s0]: continue
        n = len(out) + 1; L[s0] = n; q = [s0]
        for y, z, x in q:
            for a, b, c in ((y + 1, z, x), (y - 1, z, x), (y, z + 1, x), (y, z - 1, x), (y, z, x + 1), (y, z, x - 1)):
                if 0 <= a < H and 0 <= b < D and 0 <= c < W and full[a, b, c] and not L[a, b, c]: L[a, b, c] = n; q.append((a, b, c))
        out.append(q)
    return L, out


def weld(v):
    """сцепить кубики: соседние наискосок получают перемычку, висящие куски тянутся к ближайшей опоре. Иначе вышка рассыплется от первого касания"""
    for ax in (1, 2):  # тонкий свод: кубики, идущие вверх наискосок, получают общую грань по всей длине, а не в одном месте
        for g in (-1, 1):
            up = v[1:] > 0; side = np.zeros_like(up); low = np.zeros_like(v[:-1]); A = [slice(None)] * 3; B = [slice(None)] * 3
            A[ax], B[ax] = (slice(1, None), slice(None, -1)) if g < 0 else (slice(None, -1), slice(1, None)); A, B = tuple(A), tuple(B)
            low[A] = v[:-1][B]; side[A] = v[1:][B] > 0; need = up & (v[:-1] == 0) & (low > 0) & ~side; v[:-1][need] = v[1:][need]
    for gz in (-1, 1):  # ноги вышек уходят наискосок сразу в две стороны: им нужны две перемычки
        for gx in (-1, 1):
            for y, z, x in zip(*np.nonzero((v[1:] > 0) & (v[:-1] == 0))):
                a, b = z + gz, x + gx; lo = v[y]
                if 0 <= a < v.shape[1] and 0 <= b < v.shape[2] and lo[a, b] and not (lo[a, x] or lo[z, b] or v[y + 1, a, x] or v[y + 1, z, b]): lo[z, x] = lo[z, b] = v[y + 1, z, x]
    for _ in range(2):
        L, P = labels(v)
        if len(P) < 2: return v
        for dy in (0, 1):
            for dz in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if abs(dy) + abs(dz) + abs(dx) < 2 or (dy == 0 and (dz, dx) < (0, 0)): continue
                    S = lambda d, n: (slice(max(0, -d), n - max(0, d)), slice(max(0, d), n - max(0, -d)))
                    (a0, b0), (a1, b1), (a2, b2) = (S(d, n) for d, n in zip((dy, dz, dx), v.shape)); A, B = L[a0, a1, a2], L[b0, b1, b2]
                    for i, j, k in zip(*np.nonzero((A > 0) & (B > 0) & (A != B))):
                        y, z, x = i + max(0, -dy), j + max(0, -dz), k + max(0, -dx); m = v[y, z, x]
                        if dy: y += dy; v[y, z, x] = v[y, z, x] or m
                        if dz and (dx or not dy): z += dz; v[y, z, x] = v[y, z, x] or m
                        if dx and not dy and dz: continue
                        if dx and dz: continue
    for _ in range(30):
        L, P = labels(v); up = [p for p in P if min(q[0] for q in p) > 0]
        if not up: break
        base = np.array([q for p in P if min(q[0] for q in p) == 0 for q in p]); up.sort(key=lambda p: -len(p)); did = 0
        for p in up:
            p = np.array(p); s = p[np.random.RandomState(1).permutation(len(p))[:500]]; b = base[np.abs(base - s.mean(0)).max(1) < np.abs(s - s.mean(0)).max() + 14]
            if not len(b): continue
            d = np.concatenate([np.abs(c[:, None] - b[None]).sum(-1) for c in np.array_split(s, 8) if len(c)]); lo = d.min()
            if lo > 12: continue
            want = max(1, min(24, len(p) // 60)); got = []
            for i in np.argsort(d.min(1)):
                if d[i].min() > lo + 2 or len(got) >= want: break
                if any(np.abs(s[i] - g).sum() < 4 for g in got): continue
                got.append(s[i]); y, z, x = s[i]; Y, Z, X = b[d[i].argmin()]; m = v[y, z, x]
                while (y, z, x) != (Y, Z, X):
                    if z != Z: z += np.sign(Z - z)
                    elif x != X: x += np.sign(X - x)
                    else: y += np.sign(Y - y)
                    v[y, z, x] = v[y, z, x] or m
            did += 1
        if not did: break
    return v


CELLS = {n: (i % 4 / 4, i // 4 / 4) for i, n in enumerate(("fir", "firs", "birch", "oak", "tuft", "palm", "fern", "grass", "fir2", "bush", "weeds", "dry", "litter", "ivy", "reed", "lawn"))}


def card(k, p, d, up, w, l, cell, bend=0., n=None, t=1., seg=2, mid=False):
    """лист с картинкой: из точки p вдоль d, шириной w, длиной l; bend провисание конца; n нормаль для мягкого света"""
    p, d, up = (np.array(q, float) for q in (p, d, up)); d /= np.linalg.norm(d); s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d); cu, cv = CELLS[cell]; e = .004
    if n is None: n = u
    n = np.array(n, float); n /= np.linalg.norm(n); row = []
    for i in range(seg + 1):
        f = i / seg; c = p + d * l * (f - (.5 if mid else 0)) + np.array((0, -bend * f * f, 0)); v = cv + e + (1 - f) * (.25 - 2 * e); row.append(((c - s * w / 2, (cu + e, v)), (c + s * w / 2, (cu + .25 - e, v))))
    for a, b in zip(row, row[1:]): k.face("foil", [a[0][0], a[1][0], b[1][0], b[0][0]], n, t, [a[0][1], a[1][1], b[1][1], b[0][1]])


# ---------- общие части домов ----------
def shingles(k, x0, x1, y, z, ang, L, m="shingle", w=2.6, row=2.6, th=.35):
    """скат с кровлей из текстуры, снизу доски. (y, z) нижний край у стены, ang наклон (градусы), знак показывает сторону, L длина ската"""
    a = math.radians(abs(ang)); sg = 1 if ang > 0 else -1; dz, dy = math.cos(a) * sg, math.sin(a); M = rot(rx=-abs(ang) * sg)
    c = np.array(((x0 + x1) / 2, y + dy * L / 2, z + dz * L / 2)); low = M @ np.array((0, 0, -1. if M[1, 2] > 0 else 1.)); e = c + low * L / 2
    k.box(c, (x1 - x0, .5, L), m, M, vm=MAT[m][2], t=1.02, uv0=(RU.random() * 32, -(e @ low)))
    if k.low: return
    k.box(c - M[:, 1] * .32, (x1 - x0 - .1, .16, L - .2), "old", M, vox=False, skip="lrbfu", t=.75)
    q = x0 + .6; n = max(2, int((x1 - x0) / 5.5))  # стропила торчат из-под края
    for i in range(n + 1): p = np.array((q + (x1 - x0 - 1.2) * i / n, *(c - M[:, 1] * .75)[1:])); k.box(p, (.45, .75, L - .5), "board", M, vox=False, skip="u", t=.8)


def blanket(k, o, U, V, up, h, open_=False, m="snow"):
    """снежное покрывало на прямоугольнике o + U*u + V*v толщиной h; open_: верхний край (v = 1) без завала"""
    from mathutils import noise
    n1, n2 = (2, 1) if k.low else (max(3, int(np.linalg.norm(U) / 5.2)), max(2, int(np.linalg.norm(V) / 4.6))); sd = R.random() * 90
    e = lambda q: 1 - max(0, 1 - q) ** 2.2
    def P(i, j):
        u, v = i / n1, j / n2; du = min(u, 1 - u) * np.linalg.norm(U); dv = (v if open_ else min(v, 1 - v)) * np.linalg.norm(V)
        g = e(du / 1.5) * e(dv / 1.5) if not k.low else 1; w = noise.noise(Vector((u * np.linalg.norm(U) * .16 + sd, v * np.linalg.norm(V) * .16, sd)))
        return o + U * u + V * (v - (.03 * (w + .4) if j == 0 else 0)) + up * (h * g * (1 + .45 * w) + .05)
    G = [[P(i, j) for j in range(n2 + 1)] for i in range(n1 + 1)]
    def N(i, j):
        a = G[min(i + 1, n1)][j] - G[max(i - 1, 0)][j]; b = G[i][min(j + 1, n2)] - G[i][max(j - 1, 0)]; q = np.cross(a, b); q = q / (np.linalg.norm(q) or 1); return q if q @ up > 0 else -q
    if s_ok(k):
        for i in range(n1):
            for j in range(n2): c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); k.face(m, [G[a][b] for a, b in c], [N(a, b) for a, b in c], 1.1, st=[(a * np.linalg.norm(U) / n1 + sd, b * np.linalg.norm(V) / n2) for a, b in c])
        rim = [(i, 0) for i in range(n1 + 1)] + [(n1, j) for j in range(1, n2 + 1)] + ([] if open_ else [(i, n2) for i in range(n1 - 1, -1, -1)] + [(0, j) for j in range(n2 - 1, -1, -1)])
        runs = [rim] + ([[(0, j) for j in range(n2 + 1)]] if open_ else [])
        for r_ in runs:
            for (a, b), (c, d) in zip(r_, r_[1:]):
                p, q = G[a][b], G[c][d]; b0 = o + U * a / n1 + V * b / n2 - up * .1; b1 = o + U * c / n1 + V * d / n2 - up * .1; nn = np.cross(q - p, up); nn = nn / (np.linalg.norm(nn) or 1); mid = o + U / 2 + V / 2; nn = nn if nn @ (p - mid) > 0 else -nn
                k.face(m, [p, q, b1, b0], nn, 1.0)
    L1, L2 = np.linalg.norm(U), np.linalg.norm(V); Mx = np.stack([U / L1, up, np.cross(U / L1, up)], 1); k.fill(o + U / 2 + V / 2 + up * h / 2, np.array((L1 / 2, h / 2, L2 / 2)), Mx, 13)
def s_ok(k): return k.low != "off"


def gable_roof(k, x0, x1, z0, z1, y, ang, over=2.4, side=2.2, m="shingle", snow=False, wall="plank", inset=.6):
    """двускатная крыша вдоль x; фронтоны из досок"""
    a = math.radians(ang); half = (z1 - z0) / 2; zc = (z0 + z1) / 2; L = (half + over) / math.cos(a); ridge = y + math.tan(a) * half
    for sg in (1, -1): shingles(k, x0 - side, x1 + side, y - math.tan(a) * over, zc - sg * (half + over), ang * sg, L, m)
    k.beam((x0 - side - .2, ridge + .75, zc), (x1 + side + .2, ridge + .75, zc), 1.5, .5, "board", t=.8)
    for x in (x0 + inset, x1 - inset):  # фронтон
        k.prism([(z0, y - (0 if k.low else .4)), (z1, y - (0 if k.low else .4)), (zc, ridge)], x - .45, x + .45, wall, st="v", t=1)
    for x in (x0 - side, x1 + side):  # ветровые доски
        for sg in (1, -1): k.beam((x, y - math.tan(a) * over + .1, zc - sg * (half + over)), (x, ridge + .6, zc), .4, 1.3, "white" if m == "tile" else "board")
    if snow:
        for sg in (1, -1):
            up = np.array((0, math.cos(a), -math.sin(a) * sg)); o = np.array((x0 - side - .1, y - math.tan(a) * over, zc - sg * (half + over))) + up * .55
            blanket(k, o, np.array((x1 - x0 + 2 * side + .2, 0, 0)), np.array((0, math.sin(a), math.cos(a) * sg)) * (L + .2), up, 1.5, open_=True)
        k.box(((x0 + x1) / 2, ridge + 1.9, zc), (x1 - x0 + 2 * side + .3, 1.1, 3), "snow", b=.5, t=1.05)
    return ridge


def log_wall(k, a, b, y0, y1, r=1.02, holes=(), over=1.3, odd=0, m="log"):
    """сруб из точки a (x, z) в b; holes: (от, до, низ, верх) вдоль стены"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L
    P = lambda s, y: (a[0] + d[0] * s, y, a[1] + d[1] * s)
    if k.low:
        cuts = [h for h in sorted(holes) if h[2] <= y0 + .5]; s = 0  # окна рисует window поверх стены
        for h in cuts:
            k.beam(P(s, (y0 + y1) / 2), P(h[0], (y0 + y1) / 2), 2 * r, y1 - y0, m, t=.95, st='h')
            if h[2] > y0 + .5: k.beam(P(h[0], (y0 + h[2]) / 2), P(h[1], (y0 + h[2]) / 2), 2 * r, h[2] - y0, m, t=.95)
            if h[3] < y1 - .5: k.beam(P(h[0], (y1 + h[3]) / 2), P(h[1], (y1 + h[3]) / 2), 2 * r, y1 - h[3], m, t=.95)
            s = h[1]
        k.beam(P(s, (y0 + y1) / 2), P(L, (y0 + y1) / 2), 2 * r, y1 - y0, m, t=.95); return
    y = y0 + r + odd * r * .85; step = r * 1.72
    while y < y1 + .2:
        seg = [(-over - jit(.25), L + over + jit(.25))]
        for h in holes:
            if h[2] - r * .5 < y < h[3] + r * .5:
                n = []
                for p, q in seg:
                    if h[0] > p and h[1] < q: n += [(p, h[0]), (h[1], q)]
                    else: n.append((p, q))
                seg = n
        for p, q in seg: k.log(P(p, y + jit(.05)), P(q, y + jit(.05)), r * R.uniform(1., 1.08), m, n=6, r2=r * R.uniform(.98, 1.06), ends='end' if p < 0 or q > L else None)
        y += step


def window(k, c, w, h, ax, m="white", shut=None, glass=True):
    """окно по середине c; ax: вдоль какой оси стена ('x' или 'z')"""
    c = np.array(c, float); U = np.array((1, 0, 0.)) if ax == "x" else np.array((0, 0, 1.)); V = np.array((0, 1, 0.)); N = np.cross(U, V)
    S = lambda u, v, n: tuple(np.abs(U) * u + V * v + np.abs(N) * n)
    if k.low == "low":  # издалека проёма в стене нет: рама и два тёмных стекла поверх стены
        def pane(u, w_, h_, n, q, t): o = c + U * u + N * n; k.face(q, [o - U * w_ / 2 - V * h_ / 2, o + U * w_ / 2 - V * h_ / 2, o + U * w_ / 2 + V * h_ / 2, o - U * w_ / 2 + V * h_ / 2], N * np.sign(n), t)
        for sg in (-1, 1):
            pane(0, w + 2.2, h + 2.2, sg * 1.3, m, .95)
            for u in (-1, 1): pane(u * (w / 4 + .1), w / 2 - .3, h, sg * 1.4, "dark", .8)
        return
    if glass: k.box(c, S(w, h, .2), "glass", t=1)
    if k.low: return
    e = "lr" if ax == "x" else "bf"  # какие грани прячутся в стене
    for sg in (-1, 1): k.box(c + U * sg * (w / 2 + .3), S(.8, h + 1, 2.7), m, skip="ud"); k.box(c + V * sg * (h / 2 + .3), S(w + 2.2, .8, 2.9 if sg > 0 else 3.4), m)
    k.box(c, S(.32, h, .6), m, vox=False, skip="ud"); k.box(c + V * h * .15, S(w, .32, .6), m, vox=False, skip=e)
    if shut:
        for sg in (-1, 1): q = c + U * sg * (w * .75 + 1.1) + N * shut[1] * 1.55; k.box(q, S(w / 2 + .2, h + .8, .35), shut[0], vox=False, st="v", t=.92); [k.box(q + N * shut[1] * .25 + V * h * o, S(w / 2, .5, .25), shut[0], t=.75, vox=False, skip="ud") for o in (-.28, .28)]
    if R.random() < .16 and w < 7:  # окно заколочено
        for o in (-.22, .16): k.box(c + V * h * o + N * 1.45, S(w + 1.6, 1., .22), "old", rot(rz=jit(9)) if ax == "x" else rot(rx=jit(9)), vox=False, t=.95)


def chimney(k, x, z, y0, y1, w=4, m="cobble", snow=False):
    if k.low: k.box((x, (y0 + y1) / 2, z), (w, y1 - y0, w), m); return
    k.smoke = (round(x, 1), round(y1 + 2, 1), round(z, 1))  # отсюда идёт дым
    k.box((x, (y0 + y1) / 2, z), (w, y1 - y0, w), m, skip="d", uv0=(RU.random() * 32, 0))
    k.box((x, y1 + .4, z), (w + 1.2, .9, w + 1.2), "concrete", b=.2); k.box((x, y1 + 1.1, z), (w - 1.4, .8, w - 1.4), "dark", t=.4)
    if snow: k.box((x, y1 + 1.3, z), (w + 1, .9, w + 1), "snow", b=.4, t=1.05)


def stones(k, x0, x1, z0, z1, h=1.8, m="stone"):
    """каменный цоколь"""
    if k.low: k.box(((x0 + x1) / 2, h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0), m); return
    k.box(((x0 + x1) / 2, h / 2, (z0 + z1) / 2), (x1 - x0 + .8, h, z1 - z0 + .8), m, skip="d", st="h", uv0=(RU.random() * 32, 0))
    for _ in range(7): p = R.choice(((R.uniform(x0, x1), z0 - .4), (R.uniform(x0, x1), z1 + .4), (x0 - .4, R.uniform(z0, z1)), (x1 + .4, R.uniform(z0, z1)))); k.blob((p[0], .3, p[1]), (R.uniform(1.6, 3), R.uniform(1, 1.8), R.uniform(1.6, 2.6)), "rocks", seed=R.random() * 90, sub=1, rough=.2, vox=False, flat=False)


def planks(k, x0, x1, z0, z1, y, m="floor", ax="x", w=1.9, th=.6, hole=None):
    """дощатый пол; hole (x0, x1, z0, z1): проём"""
    P = [(x0, x1, z0, z1)] if not hole else [(x0, x1, z0, hole[2]), (x0, x1, hole[3], z1), (x0, hole[0], hole[2], hole[3]), (hole[1], x1, hole[2], hole[3])]
    for a, b, c, d in P:
        if b - a < .15 or d - c < .15: continue
        q = [np.array(v, float) for v in ((a, y + th / 2, c), (a, y + th / 2, d), (b, y + th / 2, d), (b, y + th / 2, c))]; s_ = lambda v: (v[0], v[2]) if ax == "x" else (v[2], v[0])
        k.box(((a + b) / 2, y, (c + d) / 2), (b - a, th, d - c), m, skip="u" if k.low else "ud", t=.9); k.low == "off" or k.face(m, q, np.array((0, 1., 0)), 1., st=[s_(v) for v in q])


def wall(k, a, b, y0, y1, th, m, holes=(), b_=0.0, t=None, st="h"):
    """ровная стена из точки a (x, z) в b с проёмами (от, до, низ, верх)"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; t = 1 if t is None else t
    def seg(p, q, lo, hi):
        if q - p > .05 and hi - lo > .05: k.beam((a[0] + d[0] * p, (lo + hi) / 2, a[1] + d[1] * p), (a[0] + d[0] * q, (lo + hi) / 2, a[1] + d[1] * q), th, hi - lo, m, t=t, st=st, uv0=(sh, 0), skip="d" if lo <= y0 and y0 < 4 else "")
    s = 0; sh = RU.random() * 32
    if k.low == "low" and k.glazed: holes = [h for h in holes if h[2] <= y0 + .5]  # окна рисует window поверх стены
    for h in sorted(holes):
        seg(s, h[0], y0, y1); seg(h[0], h[1], y0, h[2]); seg(h[0], h[1], h[3], y1); s = h[1]
    seg(s, L, y0, y1)


def siding(k, a, b, y0, y1, th, m, holes=(), w=1.8, vert=False, t0=1.0, side=(1, -1)):
    """стена, обшитая досками с двух сторон"""
    wall(k, a, b, y0, y1, th - .1, m, holes, t=t0, st="v" if vert else "h")


def crate(k, c, s, m="plank", r=0, vox=True):
    M = rot(ry=r); c = np.array(c, float); k.box(c, (s, s, s), m, M, vox=vox, t=.8)
    if k.low: return
    for a in (-1, 1):
        for b in (-1, 1): k.box(c + M @ np.array((a * s / 2, 0, b * s / 2)), (.35, s + .1, .35), "board", M, vox=False, skip="ud" + ("l" if a > 0 else "r") + ("b" if b > 0 else "f"))
        k.box(c + M @ np.array((0, s / 2, a * s / 2)), (s + .1, .35, .35), "board", M, vox=False, skip="dlr" + ("b" if a > 0 else "f")); k.box(c + M @ np.array((a * s / 2, s / 2, 0)), (.35, .35, s + .1), "board", M, vox=False, skip="dbf" + ("l" if a > 0 else "r"))


def barrel(k, x, y, z, m="rust", r=1.35, h=4.2, vox=True):
    k.log((x, y, z), (x, y + h, z), r, m, n=10, vox=vox, wob=0, ends="dark" if m != "board" else "end")
    if not k.low:
        for q in (.06, .5, .95): k.log((x, y + h * q - .12, z), (x, y + h * q + .12, z), r + .1, m if m != "board" else "dark", n=10, vox=False, wob=0, t=.8, ends=None)


def ladder(k, a, b, w=2.2, m="board"):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); s = np.array((1, 0, 0.)) if abs(d[2]) >= abs(d[0]) else np.array((0, 0, 1.))
    for sg in (-1, 1): k.beam(a + s * sg * w / 2, b + s * sg * w / 2, .35, .45, m, vox=sg > 0)
    if not k.low:
        for i in range(1, int(L / 1.5)): p = a + d * i / int(L / 1.5); k.beam(p - s * w / 2, p + s * w / 2, .3, .3, m, vox=False, skip='lr')


def ivy(k, a, b, y0, y1, n, out=1.3):
    """плющ по стене из точки a (x, z) в b"""
    if k.low: return
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; nn = np.array((-d[1], 0, d[0])) * np.sign(out)
    for _ in range(n): w = R.uniform(4, 7); s = R.uniform(w / 2, L - w / 2); h = R.uniform(.55, 1) * (y1 - y0); q = a + d * s; card(k, (q[0] + nn[0] * abs(out), y1 - h, q[1] + nn[2] * abs(out)), (0, 1, 0), nn, w, h, "ivy", n=nn + (0, .5, 0), t=R.uniform(.7, 1.), seg=1)


def weeds(k, x0, x1, z0, z1, n, cells=("weeds", "grass", "reed", "bush")):
    """бурьян вокруг дома"""
    if k.low or k.snow: n = 0 if k.low else n // 3; cells = ("weeds", "dry")
    for i in range(n):
        s = i % 4; x, z = [(R.uniform(x0, x1), z0 - R.uniform(.3, 2.4)), (R.uniform(x0, x1), z1 + R.uniform(.3, 2.4)), (x0 - R.uniform(.3, 2.4), R.uniform(z0, z1)), (x1 + R.uniform(.3, 2.4), R.uniform(z0, z1))][s]; h = R.uniform(1.8, 4.2); a = R.uniform(0, 3.14)
        for q in (0, 1.4): card(k, (x, -.35, z), (0, 1, 0), (math.cos(a + q), 0, math.sin(a + q)), h * 1.3, h, R.choice(cells), n=(0, 1, 0), t=R.uniform(.72, 1.), seg=1)
