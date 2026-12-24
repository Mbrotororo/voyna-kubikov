"""Замена модулей Blender для набора tools/map/kit.py: нужны только повороты и шум. Подключается сама из ckit.py"""
import sys, types, math, random
import numpy as np


class Vector:
    def __init__(s, v=(0, 0, 0)): s.a = np.array([float(q) for q in v])
    def __iter__(s): return iter(s.a)
    def __getitem__(s, i): return s.a[i]
    def __len__(s): return len(s.a)
    def __add__(s, o): return Vector(s.a + np.array(list(o)))
    def __sub__(s, o): return Vector(s.a - np.array(list(o)))
    def __mul__(s, k): return Vector(s.a * k)
    __rmul__ = __mul__
    def dot(s, o): return float(s.a @ np.array(list(o)))
    @property
    def length(s): return float(np.linalg.norm(s.a))
    def normalized(s): return Vector(s.a / (np.linalg.norm(s.a) or 1))


class Euler:
    def __init__(s, r, order="XYZ"): s.r = r
    def to_matrix(s):
        (a, b, c) = s.r; ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
        X = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]); Y = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]); Z = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]); return Z @ Y @ X


_r = random.Random(11); _p = list(range(256)); _r.shuffle(_p); _p += _p
_g = [(math.cos(i * 2.4) * math.sqrt(1 - (2 * (i + .5) / 64 - 1) ** 2), 2 * (i + .5) / 64 - 1, math.sin(i * 2.4) * math.sqrt(1 - (2 * (i + .5) / 64 - 1) ** 2)) for i in range(64)]
def noise(v):
    x, y, z = v; i, j, k = math.floor(x), math.floor(y), math.floor(z); x -= i; y -= j; z -= k; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, w, q = f(x), f(y), f(z); o = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): g = _g[_p[_p[_p[(i + a) & 255] + ((j + b) & 255)] + ((k + c) & 255)] & 63]; o += (g[0] * (x - a) + g[1] * (y - b) + g[2] * (z - c)) * (u if a else 1 - u) * (w if b else 1 - w) * (q if c else 1 - q)
    return o


class BVHTree: pass
if "bpy" not in sys.modules:
    mu, nz, bv, bp, bm = (types.ModuleType(n) for n in ("mathutils", "mathutils.noise", "mathutils.bvhtree", "bpy", "bmesh"))
    nz.noise = noise; bv.BVHTree = BVHTree; mu.Vector, mu.Euler, mu.Matrix, mu.noise, mu.bvhtree = Vector, Euler, object, nz, bv
    sys.modules.update({"mathutils": mu, "mathutils.noise": nz, "mathutils.bvhtree": bv, "bpy": bp, "bmesh": bm})
