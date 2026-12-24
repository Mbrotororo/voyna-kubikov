"""Набор для зданий мегаполиса. Как tools/map/kit.py (одна постройка сразу даёт сетку и кубики), но без Blender, со своими листами текстур и помощниками для высоких домов.
Координаты как в Roblox: x вправо, y вверх, z на нас, в стадах, от угла коробки W x H x D. 1 м = 3,57 стада, этаж FH = 11 стадов. Как пользоваться: ZADANIE_GOROD.md"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "..", "map"))
import slot
import noblender
import numpy as np
from PIL import Image
import kit
from kit import R, RU, rot, jit, MAT, STRIP, SKIN, TINT, SHEET_H as _OLD_H

FH = 11  # высота этажа
BASE = len(MAT)  # материалы друга идут первыми, наши после них

# ---------- листы текстур: номер: (имя, ширина и высота в стадах) ----------
SHEET = {0: ("tex0", 32, 32), 1: ("tex1", 32, 32), 2: ("tex2", 32, 32), 3: ("tex3", 32, 16),
         10: ("cwall0", 32, 32), 11: ("cwall1", 32, 32), 12: ("cglass", 32, 32), 13: ("cground0", 32, 32), 14: ("cground1", 32, 32), 15: ("cground2", 32, 32)}
_pic = {}
def image(name):
    """картинка листа (r, g, b, a) 0..255. Наши лежат в art/city, листы друга в tools/map"""
    if name not in _pic:
        for p in (os.path.join(HERE, "..", "..", "art", "city", name + ".png"), os.path.join(HERE, "..", "map", name + ".png")):
            if os.path.exists(p): _pic[name] = np.array(Image.open(p).convert("RGBA")); break
        else: _pic[name] = np.full((1024, 1024, 4), 190, np.uint8)
    return _pic[name]
def _avg(sheet, top, h):
    n, W, H = SHEET[sheet]; a = image(n); q = a[int(top / H * a.shape[0]) + 2:int((top + h) / H * a.shape[0]) - 2, :, :3]; return tuple(int(v) for v in q.reshape(-1, 3).mean(0))

# полосы: лист, верх и высота в стадах, средний цвет, рисунок вдоль длинной стороны
for n, (sh, top, h) in {"panel": (10, 0, 11), "panelb": (10, 11, 11), "stucco": (10, 22, 10), "facing": (11, 0, 8), "stoneb": (11, 8, 8), "clad": (11, 16, 8), "ribs": (11, 24, 4), "roofing": (11, 28, 4),
                        "gla": (12, 0, 11), "glb": (12, 11, 11), "glc": (12, 22, 10),
                        "lane": (13, 0, 12), "laneb": (13, 12, 12), "asph": (13, 24, 8), "pave": (14, 0, 8), "plaza": (14, 8, 8), "slabs": (14, 16, 6), "zebra": (14, 22, 8), "curb": (14, 30, 2), "lawn": (15, 0, 16), "dirt": (15, 16, 8), "sport": (15, 24, 4), "sandb": (15, 28, 4)}.items(): STRIP[n] = (sh, top, h, _avg(sh, top, h), 0)

def _m(name, skin, tint, vox, rb="Concrete"):
    """материал: полоса текстуры, оттенок поверх неё, номер кубика"""
    a = STRIP[skin][3]; MAT[name] = (rb, tuple(int(p * q) for p, q in zip(a, tint)), vox); SKIN[name] = skin; TINT[name] = tint
def _t(r, g, b): return (r / 255, g / 255, b / 255)
# стены: панель, крашеная панель, штукатурка, облицовочный кирпич, камень, алюминий, рёбра, кровля
for n, s, t, v in (("pan", "panel", (.98, .97, .94), 3), ("panw", "panel", (.96, .88, .74), 3), ("pang", "panel", (.78, .84, .78), 3), ("panb", "panel", (.62, .74, .86), 3), ("pant", "panel", (.86, .6, .48), 3),
                   ("pbw", "panelb", (.97, .96, .94), 3), ("pby", "panelb", (.95, .8, .5), 3), ("pbo", "panelb", (.9, .56, .34), 3), ("pbg", "panelb", (.62, .74, .58), 3), ("pbb", "panelb", (.5, .66, .82), 3), ("pbd", "panelb", (.42, .43, .46), 3),
                   ("stw", "stucco", (.97, .96, .93), 4), ("sty", "stucco", (.93, .8, .54), 4), ("stp", "stucco", (.9, .7, .62), 4), ("stg", "stucco", (.72, .73, .74), 4), ("stt", "stucco", (.76, .46, .34), 4), ("std", "stucco", (.34, .35, .38), 4), ("stb", "stucco", (.62, .72, .8), 4), ("ste", "stucco", (.66, .76, .64), 4),
                   ("fbr", "facing", (.82, .46, .36), 1), ("fbb", "facing", (.93, .83, .66), 1), ("fbd", "facing", (.46, .34, .31), 1), ("fbg", "facing", (.66, .66, .66), 1),
                   ("trv", "stoneb", (.97, .92, .82), 3), ("lim", "stoneb", (.9, .9, .88), 3), ("grn", "stoneb", (.36, .37, .4), 3), ("grr", "stoneb", (.62, .44, .4), 3),
                   ("alw", "clad", (.95, .96, .97), 8), ("als", "clad", (.7, .73, .76), 8), ("ald", "clad", (.28, .3, .34), 8), ("alb", "clad", (.36, .5, .66), 8), ("alr", "clad", (.7, .3, .24), 8),
                   ("rbl", "ribs", (.86, .87, .88), 8), ("rbd", "ribs", (.32, .34, .37), 8), ("rbb", "ribs", (.4, .52, .62), 8), ("roof", "roofing", (.5, .5, .5), 6), ("rofl", "roofing", (.78, .78, .77), 6),
                   ("gla", "gla", (1, 1, 1), 7), ("glb", "glb", (1, 1, 1), 7), ("glc", "glc", (1, 1, 1), 7), ("glg", "gla", (.8, .98, .88), 7), ("gld", "gla", (.62, .66, .72), 7),
                   ("lane", "lane", (1, 1, 1), 12), ("laneb", "laneb", (1, 1, 1), 12), ("asph", "asph", (1, 1, 1), 12), ("pave", "pave", (1, 1, 1), 3), ("plaza", "plaza", (1, 1, 1), 3), ("slabs", "slabs", (1, 1, 1), 3), ("zebra", "zebra", (1, 1, 1), 12), ("curb", "curb", (1, 1, 1), 3), ("lawn", "lawn", (1, 1, 1), 12), ("dirt", "dirt", (1, 1, 1), 12), ("sport", "sport", (.62, .3, .24), 12), ("sportg", "sport", (.3, .46, .34), 12), ("sandb", "sandb", (1, 1, 1), 12),
                   # внутри домов: стены комнат
                   ("inw", "stucco", (.9, .88, .82), 4), ("iny", "stucco", (.86, .76, .56), 4), ("ing", "stucco", (.62, .7, .6), 4), ("inb", "stucco", (.58, .66, .74), 4), ("inp", "stucco", (.8, .66, .6), 4), ("cnc", "stucco", (.76, .76, .74), 3), ("cnd", "stucco", (.52, .52, .52), 3)): _m(n, s, t, v)
# гладкая краска без текстуры (машины, рамы, перила, столбы): лист cpaint, цвет прямо из оттенка
PAINT = {"c_white": (236, 236, 232), "c_black": (26, 27, 30), "c_grey": (120, 124, 128), "c_silver": (176, 180, 184), "c_dark": (58, 61, 66), "c_red": (168, 34, 30), "c_blue": (36, 78, 140), "c_navy": (30, 42, 66), "c_yellow": (226, 176, 40), "c_green": (46, 98, 62), "c_orange": (214, 104, 34),
         "c_brown": (92, 62, 42), "c_beige": (200, 184, 152), "c_rubber": (34, 34, 36), "c_wood": (142, 98, 60), "c_frame": (228, 228, 224), "c_glass": (30, 38, 46), "c_chrome": (206, 210, 214), "c_leafy": (70, 96, 48), "c_steel": (96, 104, 112)}
for n, c in PAINT.items(): MAT[n] = ("SmoothPlastic", c, 5 if n in ("c_wood", "c_brown") else 7 if n == "c_glass" else 16 if n == "c_leafy" else 12 if n == "c_rubber" else 8); TINT[n] = _t(*c)
MAT["cwin"] = ("Glass", (92, 104, 112), 7); MAT["csign"] = ("SmoothPlastic", (150, 146, 140), 8); MAT["cpanel"] = ("Concrete", (170, 168, 162), 3)  # картинки: окна, вывески и двери, всё прочее

# ---------- картинки-ячейки: имя: (лист, x, y, ширина, высота) в стадах, лист 32 на 32 стада ----------
PIC = {}
for i, n in enumerate(("w2a", "w2b", "w2c", "w2lit", "w3a", "w3b", "wold", "woldb", "wbalc", "wbalcb", "wtall", "wtallb", "wblind", "wstair", "wbroke", "wdark")): PIC[n] = ("cwin", i % 4 * 8, i // 4 * 8, 8, 8)
PIC.update({"shop1": ("csign", 0, 0, 16, 9), "shop2": ("csign", 16, 0, 16, 9), "shop3": ("csign", 0, 9, 16, 9), "shop4": ("csign", 16, 9, 16, 9),
            "door1": ("csign", 0, 18, 4, 8), "door2": ("csign", 4, 18, 4, 8), "door3": ("csign", 8, 18, 6, 8), "gate": ("csign", 14, 18, 10, 8), "vent": ("csign", 24, 18, 4, 4), "ac": ("csign", 28, 18, 4, 4), "meter": ("csign", 24, 22, 4, 4), "hatch": ("csign", 28, 22, 4, 4),
            "sg_food": ("csign", 0, 26, 12, 3), "sg_pharm": ("csign", 12, 26, 10, 3), "sg_cafe": ("csign", 22, 26, 10, 3), "sg_book": ("csign", 0, 29, 10, 3), "sg_metro": ("csign", 10, 29, 6, 3), "sg_cine": ("csign", 16, 29, 8, 3), "sg_bank": ("csign", 24, 29, 8, 3)})
for i in range(4): PIC[f"bill{i + 1}"] = ("cbill", i % 2 * 16, i // 2 * 8, 16, 8)  # щиты
for i in range(4): PIC[f"car{i + 1}"] = ("cbill", i * 8, 16, 8, 4)  # морда, зад, колесо и борт машин: рисует художник по таблице в задании
for i in range(4): PIC[f"tag{i + 1}"] = ("cbill", i * 8, 20, 8, 4)  # граффити
for i in range(4): PIC[f"misc{i + 1}"] = ("cbill", i * 8, 24, 8, 8)
PSIZE = {"cwin": (32, 32), "csign": (32, 32), "cbill": (32, 32)}
MAT["cbill"] = ("SmoothPlastic", (150, 146, 140), 8)
FLAT = {n: "cpaint" for n in PAINT}; FLAT.update({"cwin": "cwin", "csign": "csign", "cbill": "cbill", "foil": "leaves", "glass": "glass", "lampR": "neonR", "lampY": "neonY", "lampB": "neonB"})
SLOT = ["tex0", "tex1", "tex2", "tex3", "leaves", "glass", "neonR", "neonY", "neonB", "cwall0", "cwall1", "cglass", "cground0", "cground1", "cground2", "cwin", "csign", "cbill", "cpaint"] + [f"cfar{i}" for i in range(28)]
kit.SLOT[:] = SLOT
MID = list(MAT); MIDS = {m: i for i, m in enumerate(MID)}
def slot(m): return SHEET[STRIP[SKIN[m]][0]][0] if m in SKIN else FLAT[m]
def tint(m): return kit.tint(m) if m in SKIN else TINT.get(m, (1., 1., 1.))
# чем рассыпается: имя рисунка обломков (tools/map/cubes.py)
DEBRIS = {"panel": "concrete", "panelb": "concrete", "stucco": "plaster", "facing": "brick", "stoneb": "masonry", "clad": "metal", "ribs": "sheet", "roofing": "dull", "lane": "concrete", "laneb": "concrete", "asph": "concrete", "pave": "concrete", "plaza": "masonry", "slabs": "concrete", "zebra": "concrete", "curb": "concrete", "lawn": "concrete", "dirt": "concrete", "sport": "concrete", "sandb": "concrete"}


class K(kit.K):
    """grid: сторона куска, на которые режется модель (16 мелкая, 32 дом). mass: коробки для вида издалека"""
    def __init__(s, W, H, D, seed=1, grid=32):
        super().__init__(W, H, D, seed=seed, low=False); s.grid = grid; s.mass = []; s.glassy = False; RU.seed(seed)

    def put(s, m, P, N, t, ST):
        sh, top, h, _, _ = STRIP[SKIN[m]]; _, W, H = SHEET[sh]; Q = [(np.array(p, float), np.array(n, float), float(a), float(b)) for p, n, (a, b) in zip(P, N, ST)]
        lo = min(q[3] for q in Q); hi = max(q[3] for q in Q); k0 = math.floor(lo / h + 1e-4); k1 = max(k0 + 1, math.ceil(hi / h - 1e-4)); base = math.floor(min(q[2] for q in Q) / W) * W
        for k in range(k0, k1):
            F = Q
            if lo < k * h - 1e-3: F = _clip(F, lambda q: q[3], k * h, 1)
            if hi > (k + 1) * h + 1e-3: F = _clip(F, lambda q: q[3], (k + 1) * h, -1)
            if len(F) < 3: continue
            uv = [((q[2] - base) / W, (top + .04 + min(1, max(0, (q[3] - k * h) / h)) * (h - .08)) / H) for q in F]
            for i in range(1, len(F) - 1): s.tri.append((m, (F[0][0], F[i][0], F[i + 1][0]), (F[0][1], F[i][1], F[i + 1][1]), t, (uv[0], uv[i], uv[i + 1])))

    def blob(s, c, size, m, seed=0, sub=2, rough=.22, flat=True, vox=True, t=None, base=None):
        """камень, куст, куча: сфера, помятая шумом"""
        c = np.array(c, float); h = np.array(size, float) / 2; t = (1 + jit(.1)) if t is None else t; V_, F_ = _ico(max(0, sub - 1)); P = []
        for v in V_: q = v * 1.4 + (seed * 3.7, seed * 1.3, 5); w = v * (1 + rough * (noblender.noise(q) * 1.5 + noblender.noise(q * 2.3) * .6)); P.append(np.array((w[0], w[1] if base is None else max(base, w[1]), w[2])))
        if vox:
            w = s._win(c - h, c + h)
            if w: l = (s.c[w] - c.astype(np.float32)) / np.maximum(h, .6); s.v[w][(l ** 2).sum(-1) <= 1] = MAT[m][2]
        o = (RU.random() * 32, RU.random() * 8)
        for a, b, d in F_:
            q = [c + P[i] * h for i in (a, b, d)]; n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / (np.linalg.norm(n) or 1); n = n if n @ (q[0] + q[1] + q[2] - 3 * c) > 0 else -n; g = int(np.abs(n).argmax())
            st = [((p[0], p[2]) if g == 1 else (p[2], -p[1]) if g == 0 else (p[0], -p[1])) for p in q]; NN = [n] * 3 if flat else [(lambda e: e / (np.linalg.norm(e) or 1))((p - c) / h / h) for p in q]
            s.face(m, q, NN, t * (1 + jit(.04) if flat else 1), st=[(x + o[0], y + o[1]) for x, y in st])

    def pic(s, name, P, n, t=1.):
        """ячейка PIC на четырёхугольник P (низ слева, низ справа, верх справа, верх слева, если смотреть снаружи)"""
        sh, x, y, w, h = PIC[name]; W, H = PSIZE[sh]; e = .06; u0, u1, v0, v1 = (x + e) / W, (x + w - e) / W, (y + e) / H, (y + h - e) / H; s.face(sh, P, np.array(n, float), t, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])

    # ---- итог: разрезать по кускам, посчитать тени по кубикам, сжать одинаковые вершины ----
    def bake(s, cut=None, ao=18):
        cut = s.grid if cut is None else cut; T = s.tri
        if cut:
            for a in range(3):
                for k in range(cut, (s.W, s.H, s.D)[a], cut):
                    out = []
                    for q in T:
                        d = [p[a] - k for p in q[1]]
                        if min(d) > -1.2 or max(d) < 1.2: out.append(q); continue
                        lo, hi = [], []; V_ = [(q[1][i], q[2][i], np.array(q[4][i])) for i in range(3)]
                        for i in range(3):
                            j = (i + 1) % 3
                            if d[i] <= 0: lo.append(V_[i])
                            if d[i] >= 0: hi.append(V_[i])
                            if d[i] * d[j] < 0: f = d[i] / (d[i] - d[j]); x = tuple(g + (e - g) * f for g, e in zip(V_[i], V_[j])); lo.append(x); hi.append(x)
                        for g in (lo, hi):
                            for i in range(1, len(g) - 1): out.append((q[0],) + tuple((g[0][e], g[i][e], g[i + 1][e]) for e in (0, 1)) + (q[3], (g[0][2], g[i][2], g[i + 1][2])))
                    T = out
        if not T: s.groups = {}; return s
        P = np.array([q[1] for q in T], float); N = np.array([q[2] for q in T], float); U = np.array([q[4] for q in T], float); t = np.array([q[3] for q in T], float); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(fn, axis=1); ok = L > 1e-6
        P, N, U, t, fn, L = P[ok], N[ok], U[ok], t[ok], fn[ok], L[ok]; name = [q[0] for q, o in zip(T, ok) if o]; fn = fn / L[:, None]; fl = (fn * N.sum(1)).sum(1) < 0
        for A in (P, N, U): A[fl] = A[fl][:, [0, 2, 1]]
        fn[fl] *= -1; mid = P.mean(1, keepdims=True); big = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1)
        r = np.random.default_rng(4); dirs = r.normal(size=(ao, 3)); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        o = (P + (mid - P) * .06 + fn[:, None] * .25).reshape(-1, 3); nn = np.repeat(fn, 3, 0); dark = np.zeros(len(o)); full = s.v > 0; shape = np.array((s.W, s.H, s.D))
        for d in dirs:
            g = np.where((nn @ d)[:, None] > 0, d, -d); hit = np.full(len(o), 99.); free = np.zeros(len(o), bool)
            for k in (.9, 1.8, 2.8, 4, 5.4, 7, 9, 11.5, 14):
                q = np.floor(o + g * k).astype(int); inn = ((q >= 0) & (q < shape)).all(1); f = q[:, 1] < 0; q = np.clip(q, 0, shape - 1); f |= inn & full[q[:, 1], q[:, 2], q[:, 0]]
                free |= ~f; hit = np.where(f & (free | (k > 2.5)) & (hit > 90), k, hit)
            dark += np.where(hit < 90, 1 - .75 * hit / 14, 0)
        sh = (1 - .6 * (dark / ao).reshape(-1, 3) * np.minimum(1, 5 / big + .34)[:, None]); s.groups = {}; groups = {}
        Q = np.round(P * 32).astype(int); C_ = np.clip(sh * t[:, None] * 205, 0, 255).astype(int); G_ = np.round(U * 1024).astype(int); NK = np.round(N * 12).astype(int); NN = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        ck = np.clip(mid[:, 0], 0, shape - 1) // (cut or 1e9)
        for i, m in enumerate(name):
            V, F, D = groups.setdefault((slot(m), tuple(int(q) for q in ck[i])), ([], [], {})); idx = []; mi = MIDS[m]
            for w in range(3):
                q, g, c = tuple(Q[i, w]), tuple(G_[i, w]), int(C_[i, w]); kk = (q, tuple(NK[i, w]), c // 10, g, mi)
                if kk not in D: D[kk] = len(V); V.append((q, tuple(NN[i, w]), c, (g[0] / 1024, g[1] / 1024), mi))
                idx.append(D[kk])
            if len(set(idx)) == 3: F.append(idx)
        s.groups = {k: (g[0], g[1]) for k, g in groups.items() if g[1]}; return s


def _clip(F, val, lim, sg):
    o = []
    for a, b in zip(F, F[1:] + F[:1]):
        da, db = (val(a) - lim) * sg, (val(b) - lim) * sg
        if da >= 0: o.append(a)
        if da * db < 0: f = da / (da - db); o.append(tuple(x + (y - x) * f for x, y in zip(a, b)))
    return o
_icos = {}
def _ico(n):
    if n not in _icos:
        g = (1 + 5 ** .5) / 2; V = [np.array(v, float) / math.hypot(1, g) for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
        F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        for _ in range(n):
            M = {}; G = []
            def mid(a, b):
                k = (min(a, b), max(a, b))
                if k not in M: q = V[a] + V[b]; V.append(q / np.linalg.norm(q)); M[k] = len(V) - 1
                return M[k]
            for a, b, c in F: x, y, z = mid(a, b), mid(b, c), mid(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
            F = G
        _icos[n] = (V, F)
    return _icos[n]


# ---------- реестр ----------
BLD = {}
def model(W, H, D, n=1, grid=32, prop=None):
    """@model(ширина, высота, глубина, сколько вариантов, сторона куска). prop: {r, h, hp, mat, c} для мелочи, которая стоит как дерево (столбы, фонари, скамейки)"""
    def deco(f):
        def g(i=0): k = K(W, H, D, seed=sum((q + 1) * ord(c) for q, c in enumerate(f.__name__)) + i * 77, grid=0 if prop else grid); k.name = f.__name__; k.var = i; f(k, i); return k
        g.size = (W, H, D); g.n = n; g.grid = grid; g.prop = prop; BLD[f.__name__] = g; return g
    return deco


def tile(W, D, n=1, H=6, base=1.):
    """@tile(ширина, глубина, сколько вариантов, высота коробки, base): кусок земли без кубиков, проезжая часть на высоте base, тротуары и дворы на base + 0,5"""
    def deco(f):
        def g(i=0): k = K(W, H, D, seed=sum((q + 1) * ord(c) for q, c in enumerate(f.__name__)) + i * 77, grid=64); k.name = f.__name__; k.var = i; k.flat = base; f(k, i); return k
        g.size = (W, H, D); g.n = n; g.grid = 64; g.prop = None; g.flat = base; BLD[f.__name__] = g; return g
    return deco
def ground(k, x0, x1, z0, z1, y, m, along="x", t=1., v0=0., u0=0.):
    """горизонтальный лист земли с текстурой m. along: вдоль какой оси идёт рисунок полосы (для дороги вдоль движения); v0, u0 сдвиг рисунка"""
    f = (lambda x, z: (x - x0 + u0, z - z0 + v0)) if along == "x" else (lambda x, z: (z - z0 + u0, x1 - x + v0))
    P = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]; k.face(m, P, np.array((0, 1., 0)), t, st=[f(p[0], p[2]) for p in P])


# ---------- проверка ----------
def check(k):
    """что не так с моделью: список строк"""
    o = []; T = {}
    for (s, _), g in k.groups.items(): T[s] = T.get(s, 0) + len(g[1])
    big = {s: n for s, n in T.items() if n > 18000}; big and o.append(f"слишком много граней на один лист (предел 18000): {big}")
    lo = min((v[0][1] for g in k.groups.values() for v in g[0]), default=0) / 32; hi = [max((v[0][a] for g in k.groups.values() for v in g[0]), default=0) / 32 for a in range(3)]; low = [min((v[0][a] for g in k.groups.values() for v in g[0]), default=0) / 32 for a in range(3)]
    if min(low) < -2 or any(h > s + 2 for h, s in zip(hi, (k.W, k.H, k.D))): o.append(f"вылезает за коробку: от {[round(q, 1) for q in low]} до {[round(q, 1) for q in hi]} при размере {(k.W, k.H, k.D)}")
    if getattr(k, "flat", None) is not None: return o
    n = int((k.v > 0).sum()); n or o.append("нет кубиков: дом нельзя сломать")
    if n:
        d = (k.v > 0); a = np.zeros_like(d); a[0] = d[0]; q = a.copy()
        while q.any():  # всё, что держится за землю через грани кубиков
            r = np.zeros_like(d); r[1:] |= q[:-1]; r[:-1] |= q[1:]; r[:, 1:] |= q[:, :-1]; r[:, :-1] |= q[:, 1:]; r[:, :, 1:] |= q[:, :, :-1]; r[:, :, :-1] |= q[:, :, 1:]; q = r & d & ~a; a |= q
        w = d & ~a; m = int(w.sum())
        if m > n * .002 + 6: y, z, x = np.nonzero(w); o.append(f"висит в воздухе {m} кубиков из {n}: например около x {x.min()}..{x.max()}, y {y.min()}..{y.max()}, z {z.min()}..{z.max()}")
    return o


# ---------- стена как плоскость ----------
_MAP = {"f": dict(l="l", r="r", b="b", f="f"), "b": dict(l="r", r="l", b="f", f="b"), "r": dict(l="f", r="b", b="l", f="r"), "l": dict(l="b", r="f", b="r", f="l")}
class Side:
    """Наружная стена дома-коробки (x0..x1, z0..z1). face: f смотрит на нас (+z), b назад (-z), l влево (-x), r вправо (+x).
    Свои координаты: u вдоль стены слева направо, ЕСЛИ СМОТРЕТЬ СНАРУЖИ, y вверх, d наружу от плоскости (минус: внутрь дома). s.L длина стены"""
    def __init__(s, k, face, x0, x1, z0, z1, oy=0):
        s.k, s.face, s.oy = k, face, oy; s.o, s.U, s.N, s.L = {"f": ((x0, z1), (1, 0), (0, 1), x1 - x0), "b": ((x1, z0), (-1, 0), (0, -1), x1 - x0), "r": ((x1, z1), (0, -1), (1, 0), z1 - z0), "l": ((x0, z0), (0, 1), (-1, 0), z1 - z0)}[face]
        s.n = np.array((s.N[0], 0, s.N[1]), float); s.u3 = np.array((s.U[0], 0, s.U[1]), float)
    def at(s, u, y, d=0.): return np.array((s.o[0] + s.U[0] * u + s.N[0] * d, y, s.o[1] + s.U[1] * u + s.N[1] * d), float)
    def box(s, u0, u1, y0, y1, d0, d1, m, skip="", **q):
        """коробка; skip: какие грани не рисовать, глядя снаружи: l r d u, b к стене, f наружу"""
        a, b = s.at(u0, y0, d0), s.at(u1, y1, d1); s.k.box((a + b) / 2, np.abs(b - a), m, skip="".join(_MAP[s.face].get(c, c) for c in skip), **q)
    def fill(s, u0, u1, y0, y1, d0, d1, vox):
        """только кубики: номер материала, 0 воздух"""
        a, b = s.at(u0, y0, d0), s.at(u1, y1, d1); w = s.k._win(np.minimum(a, b) + 1e-6, np.maximum(a, b) - 1e-6)
        if w: s.k.v[w] = vox
    def quad(s, u0, u1, y0, y1, d, m, t=1., ou=0., back=False):
        """одна грань без кубиков. back: смотрит внутрь дома"""
        if u1 - u0 < .02 or y1 - y0 < .02: return
        P = [s.at(u0, y0, d), s.at(u1, y0, d), s.at(u1, y1, d), s.at(u0, y1, d)]; n = -s.n if back else s.n
        s.k.face(m, P[::-1] if back else P, n, t, st=[(u - ou, s.oy - y) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))][::-1 if back else 1])
    def pic(s, u0, u1, y0, y1, d, name, t=1.): s.k.pic(name, [s.at(u0, y0, d), s.at(u1, y0, d), s.at(u1, y1, d), s.at(u0, y1, d)], s.n, t)
    def wall(s, u0, u1, y0, y1, m, th=2, inner="inw", t=1.):
        """глухая стена: кубики толщиной th, грань снаружи и грань внутри"""
        s.fill(u0, u1, y0, y1, -th, 0, MAT[m][2]); s.quad(u0, u1, y0, y1, 0, m, t); inner and s.quad(u0, u1, y0, y1, -th, inner, .9, back=True)
    def windows(s, u0, u1, y0, y1, m, cols, rows, pic="w2a", th=2, deep=.7, inner="inw", rev=None, sill=None, t=1.):
        """стена с сеткой окон. cols [(u от, до)], rows [(y от, до)] по возрастанию. pic: имя ячейки PIC, None (окна нет) или функция (столбец, ряд) -> имя.
        deep: насколько стекло утоплено; rev: чем отделан откос; sill: материал отлива под окном"""
        f = pic if callable(pic) else (lambda i, j: pic); rev = rev or m; cols = [c for c in cols if c[0] >= u0 - .01 and c[1] <= u1 + .01]; rows = [r for r in rows if r[0] >= y0 - .01 and r[1] <= y1 + .01]
        s.fill(u0, u1, y0, y1, -th, 0, MAT[m][2]); inner and s.quad(u0, u1, y0, y1, -th, inner, .9, back=True); e = u0
        for i, (a, b) in enumerate(cols):
            s.quad(e, a, y0, y1, 0, m, t); e = b; g = y0
            for j, (c, d) in enumerate(rows):
                p = f(i, j)
                if not p: continue
                s.quad(a, b, g, c, 0, m, t); g = d; s.fill(a, b, c, d, -th, 0, 0); s.fill(a, b, c, d, -th, 1 - th, 7); s.pic(a, b, c, d, -deep, p)
                for P, n in (([s.at(a, c, 0), s.at(a, c, -deep), s.at(a, d, -deep), s.at(a, d, 0)], s.u3), ([s.at(b, c, -deep), s.at(b, c, 0), s.at(b, d, 0), s.at(b, d, -deep)], -s.u3), ([s.at(a, c, 0), s.at(b, c, 0), s.at(b, c, -deep), s.at(a, c, -deep)], np.array((0, 1., 0))), ([s.at(a, d, -deep), s.at(b, d, -deep), s.at(b, d, 0), s.at(a, d, 0)], np.array((0, -1., 0)))): s.k.face(rev, P, n, .9)
                if sill: s.box(a - .3, b + .3, c - .3, c, -.2, .5, sill, vox=False, skip="bd")
            s.quad(a, b, g, y1, 0, m, t)
        s.quad(e, u1, y0, y1, 0, m, t)
    def curtain(s, u0, u1, y0, y1, m="gla", th=1, inner=None):
        """стеклянный фасад: полоса этажа 11 стадов повторяется вверх от oy"""
        s.fill(u0, u1, y0, y1, -th, 0, 7); s.quad(u0, u1, y0, y1, 0, m); inner and s.quad(u0, u1, y0, y1, -th, inner, .8, back=True)
    def balcony(s, u0, u1, y, dep=4, rail="bars", m="cnc", rm="c_dark", h=3.6):
        """балкон: плита и ограждение. rail: bars прутья, glass стекло, solid глухое (материал rm)"""
        s.box(u0, u1, y - .8, y, 0, dep, m, skip="b"); s.fill(u0, u1, math.floor(y - 1), math.floor(y), 0, dep, MAT[m][2]); d = dep - .25
        for a, b, e0, e1 in ((u0, u1, d - .15, d + .15), (u0, u0 + .3, 0, d), (u1 - .3, u1, 0, d)):
            if rail == "bars":
                s.box(a, b, y + h - .3, y + h, e0, e1, rm, vox=False); n = max(1, int(max(b - a, e1 - e0) / 1.6))
                for i in range(n + 1): q = i / n; w = (a + (b - a) * q, (e0 + e1) / 2) if b - a > .5 else ((a + b) / 2, e0 + (e1 - e0) * q); s.box(w[0] - .09, w[0] + .09, y, y + h - .3, w[1] - .09, w[1] + .09, rm, vox=False, skip="ud")
            else: s.box(a, b, y + (.25 if rail == "glass" else 0), y + h, e0, e1, "glass" if rail == "glass" else rm, vox=False)
            rail == "glass" and s.box(a, b, y + h, y + h + .2, e0 - .05, e1 + .05, rm, vox=False)
        for a, b, e0, e1 in ((u0, u1, dep - 1, dep), (u0, u0 + 1, 0, dep), (u1 - 1, u1, 0, dep)): s.fill(a, b, math.floor(y), math.floor(y + h), e0, e1, 8 if rail == "bars" else 7 if rail == "glass" else MAT[rm][2])


def cells(u0, u1, w, gap, edge=None):
    """ровный ряд проёмов шириной w с простенками gap, по середине отрезка: [(от, до)]"""
    n = int((u1 - u0 - (edge or gap) * 2 + gap) // (w + gap)); a = (u0 + u1) / 2 - (n * (w + gap) - gap) / 2; return [(a + i * (w + gap), a + i * (w + gap) + w) for i in range(n)]
def levels(y0, n, lo=3, h=6, fh=FH):
    """окна по этажам: y0 пол первого из n этажей, lo подоконник над полом, h высота окна"""
    return [(y0 + i * fh + lo, y0 + i * fh + lo + h) for i in range(n)]


def plate(k, x0, x1, z0, z1, y, m="floor", under="inw", th=1, hole=None, vox=None):
    """перекрытие: верх на высоте y, толщина th. hole (x0, x1, z0, z1): проём под лестницу"""
    P = [(x0, x1, z0, z1)] if not hole else [q for q in ((x0, hole[0], z0, z1), (hole[1], x1, z0, z1), (hole[0], hole[1], z0, hole[2]), (hole[0], hole[1], hole[3], z1)) if q[1] - q[0] > .05 and q[3] - q[2] > .05]
    for a, b, c, d in P:
        k.fill(((a + b) / 2, y - th / 2, (c + d) / 2), np.array(((b - a) / 2, th / 2, (d - c) / 2)), np.eye(3), vox or 3)
        k.face(m, [(a, y, d), (b, y, d), (b, y, c), (a, y, c)], np.array((0, 1., 0)), 1.); under and k.face(under, [(a, y - th, c), (b, y - th, c), (b, y - th, d), (a, y - th, d)], np.array((0, -1., 0)), .85)


def partition(k, a, b, y0, y1, m="inw", m2=None, door=None, th=1):
    """перегородка из точки a (x, z) в точку b вдоль оси; door: (от, до) вдоль неё, проём высотой 8. m и m2: цвета двух сторон"""
    a, b = (np.array(q, float) for q in (min(a, b), max(a, b))); ax = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1; L = b[ax] - a[ax]
    for p, q, lo in ([(0, L, y0)] if not door else [(0, door[0], y0), (door[1], L, y0), (door[0], door[1], y0 + 8)]):
        if q - p < .05 or y1 - lo < .05: continue
        c = [0, (lo + y1) / 2, 0]; z = [th, y1 - lo, th]; i = 0 if ax == 0 else 2; c[i] = a[ax] + (p + q) / 2; c[2 - i] = a[1 - ax]; z[i] = q - p; vis = ("lr" if ax == 0 else "bf") if not door else ""
        k.fill(np.array(c), np.array(z) / 2, np.eye(3), 4)
        for mm, hide in ((m, "f" if ax == 0 else "r"), (m2 or m, "b" if ax == 0 else "l")): k.box(c, z, mm, vox=False, skip="ud" + hide + (vis if mm is m else "lr" if ax == 0 else "bf"), t=.95)


def stairs(k, x0, z0, ys, w=9, l=16, m="cnc", rail="c_dark", flip=False):
    """лестница с площадками вдоль z в шахте w на l: из каждого уровня ys в следующий. Проём для plate: (x0, x0 + w, z0, z0 + l)"""
    for a, b in zip(ys, ys[1:]):
        h = b - a; half = int(round(h / 2)); hw = (w - 1) / 2; run = l - 8
        for sg, y, n, xa in ((1, a, half, x0), (-1, a + half, int(round(h - half)), x0 + w - hw)):
            for i in range(n):
                q = (i + .5) / n * run; z = z0 + 4 + (q if sg > 0 else run - q); k.box((xa + hw / 2, y + i + .5, z), (hw, 1, run / n + .02), m, skip="d", t=.95); k.fill(np.array((xa + hw / 2, y + i - .5, z)), np.array((hw / 2, .5, run / n / 2)), np.eye(3), 3)
            k.beam((xa + hw * (1 if sg > 0 else 0), y + 3.4, z0 + 4 + (0 if sg > 0 else run)), (xa + hw * (1 if sg > 0 else 0), y + n + 3.4, z0 + 4 + (run if sg > 0 else 0)), .2, .3, rail, vox=False)
        k.box((x0 + w / 2, a + half - .5, z0 + l - 2), (w, 1, 4), m)  # площадка между этажами


def parapet(k, x0, x1, z0, z1, y, h=3, m="cnc", cap="cnc", th=1.4):
    """парапет по краю крыши с отливом сверху"""
    for a, b, c, d in ((x0, x1, z0, z0 + th), (x0, x1, z1 - th, z1), (x0, x0 + th, z0 + th, z1 - th), (x1 - th, x1, z0 + th, z1 - th)):
        k.box(((a + b) / 2, y + h / 2, (c + d) / 2), (b - a, h, d - c), m, skip="d", t=1); k.box(((a + b) / 2, y + h + .15, (c + d) / 2), (b - a + .5, .4, d - c + .5), cap, vox=False)
def rooftop(k, x0, x1, z0, z1, y, seed=0, n=5):
    """мелочь на плоской крыше: будка выхода, вентиляция, короба, антенны"""
    r = random.Random(seed); cx, cz = x0 + (x1 - x0) * r.uniform(.3, .7), z0 + (z1 - z0) * r.uniform(.35, .65); w, d = min(14, (x1 - x0) * .4), min(12, (z1 - z0) * .4)
    k.box((cx, y + 4.5, cz), (w, 9, d), "stg", skip="d", t=1); k.box((cx, y + 9.3, cz), (w + 1.6, .7, d + 1.6), "roof"); k.pic("door1", [(cx - 2, y, cz + d / 2 + .05), (cx + 2, y, cz + d / 2 + .05), (cx + 2, y + 8, cz + d / 2 + .05), (cx - 2, y + 8, cz + d / 2 + .05)], (0, 0, 1))
    for i in range(n):
        a, b = r.uniform(x0 + 5, x1 - 5), r.uniform(z0 + 5, z1 - 5)
        if abs(a - cx) < w / 2 + 5 and abs(b - cz) < d / 2 + 5: continue
        q = r.randrange(4)
        if q == 0: k.box((a, y + 1.6, b), (5, 3.2, 4), "c_silver", skip="d"); k.log((a, y + 3.2, b), (a, y + 3.5, b), 1.4, "c_dark", n=10, vox=False)  # кондиционер
        elif q == 1: k.log((a, y, b), (a, y + 3, b), .7, "sheet", n=8); k.log((a, y + 3, b), (a, y + 3.7, b), 1.1, "sheet", n=8, r2=.2)  # грибок
        elif q == 2: k.box((a, y + 1.2, b), (8, 1.8, 2), "sheet"); k.box((a - 3, y + .3, b), (.6, .8, 2.2), "c_dark", vox=False)  # короб
        else: k.beam((a, y, b), (a, y + 13, b), .3, .3, "c_steel"); [k.beam((a - 1.6 + j * .3, y + 8 + j * 1.6, b), (a + 1.6 - j * .3, y + 8 + j * 1.6, b), .15, .15, "c_steel", vox=False) for j in range(3)]  # антенна
