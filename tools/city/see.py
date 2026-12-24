"""Посмотреть здание без Blender и Studio (секунд 5-15). Картинка ложится в shots/<имя>.jpg
python see.py имя.jpg модель[:вариант] ... [far] [vox] [cut] [views=1|2|3|4] [eye=x,y,z look=x,y,z] [fov=50] [hit=x,y,z,r]
Без eye рисует лист: угол с улицы, другой угол сверху, вид пешехода вплотную, вид сзади. Несколько моделей встают в ряд.
far: вид издалека (коробки mass с запечёнными стенами); vox: кубики, на которые дом рассыпается; cut: передняя половина срезана, видно внутри; hit: пробоина (вместе с vox)"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import ckit

SUN = np.array((.52, .62, .58)); SUN = SUN / np.linalg.norm(SUN)
NEON = {"neonR": (255, 84, 72), "neonY": (255, 206, 110), "neonB": (96, 168, 255)}
_mips = {}
def mips(name):
    if name not in _mips:
        a = ckit.image(name).astype(np.float32); L = [a]
        while min(L[-1].shape[:2]) > 8: b = L[-1]; L.append((b[::2, ::2] + b[1::2, ::2] + b[::2, 1::2] + b[1::2, 1::2]) / 4)
        _mips[name] = L
    return _mips[name]


def raster(P, Z, w, h):
    """P (n, 3, 2) точки экрана, Z (n, 3) чем больше, тем ближе. Возвращает номер треугольника и вес вершин в каждой точке"""
    zb = np.full((h, w), -1e30); idb = np.full((h, w), -1, np.int32); bb = np.zeros((h, w, 2), np.float32)
    x0 = np.clip(np.floor(P[..., 0].min(1)), 0, w).astype(int); x1 = np.clip(np.ceil(P[..., 0].max(1)) + 1, 0, w).astype(int); y0 = np.clip(np.floor(P[..., 1].min(1)), 0, h).astype(int); y1 = np.clip(np.ceil(P[..., 1].max(1)) + 1, 0, h).astype(int)
    A = P[:, 1] - P[:, 0]; B = P[:, 2] - P[:, 0]; D = A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0]
    for i in np.flatnonzero((x1 > x0) & (y1 > y0) & (np.abs(D) > 1e-9)):
        a, b, c, d = x0[i], x1[i], y0[i], y1[i]; X = np.arange(a, b) + .5 - P[i, 0, 0]; Y = (np.arange(c, d) + .5 - P[i, 0, 1])[:, None]
        u = (X * B[i, 1] - Y * B[i, 0]) / D[i]; v = (Y * A[i, 0] - X * A[i, 1]) / D[i]; on = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        if not on.any(): continue
        z = Z[i, 0] + u * (Z[i, 1] - Z[i, 0]) + v * (Z[i, 2] - Z[i, 0]); q = zb[c:d, a:b]; on &= z > q
        if on.any(): q[on] = z[on]; idb[c:d, a:b][on] = i; bb[c:d, a:b][on] = np.stack([np.broadcast_to(u, on.shape), np.broadcast_to(v, on.shape)], -1)[on]
    return zb, idb, bb


class Soup:
    """куча треугольников в мире: точки, нормали, оттенок, рисунок, лист"""
    def __init__(s): s.P, s.N, s.C, s.U, s.S = [], [], [], [], []; s.names = []
    def add(s, name, P, N, C, U):
        if name not in s.names: s.names.append(name)
        s.P.append(P); s.N.append(N); s.C.append(C); s.U.append(U); s.S.append(np.full(len(P), s.names.index(name)))
    def put(s, k, at=(0, 0, 0), rot=0):
        tn = np.array([ckit.tint(m) for m in ckit.MID], np.float32); W, D = k.W, k.D
        for (name, ck), (V, F) in k.groups.items():
            F = np.array(F); P = np.array([v[0] for v in V], float) / 32; N = np.array([v[1] for v in V], float); C = np.minimum(1, np.array([v[2] for v in V])[:, None] / 205 * tn[[v[4] for v in V]]); U = np.array([v[3] for v in V], float)
            for _ in range(rot % 4): P = np.stack([D - P[:, 2], P[:, 1], P[:, 0]], 1); N = np.stack([-N[:, 2], N[:, 1], N[:, 0]], 1); W, D = D, W
            if rot % 4: W, D = k.W, k.D
            s.add(name, (P + at)[F], N[F], C[F], U[F])
    def done(s): s.P, s.N, s.C, s.U, s.S = (np.concatenate(q) for q in (s.P, s.N, s.C, s.U, s.S)); return s
    def ground(s, x0, z0, x1, z1, name="cground1", c=(.9, .9, .9)):
        """пол: плитка 32 на 32 стада"""
        n = 6; X = np.linspace(x0, x1, n + 1); Z = np.linspace(z0, z1, n + 1); P, U = [], []
        for a, b in zip(X, X[1:]):
            for d, e in zip(Z, Z[1:]): P += [((a, 0, e), (b, 0, e), (b, 0, d)), ((a, 0, e), (b, 0, d), (a, 0, d))]
        P = np.array(P); s.add("floor", P, np.tile((0, 1., 0), (len(P), 3, 1)), np.tile(np.array(c, float), (len(P), 3, 1)), P[..., [0, 2]] / 8)


def camera(eye, look, fov, w, h):
    f = np.array(look, float) - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); return np.array(eye, float), np.stack([r, np.cross(r, f), f]), w / 2 / math.tan(math.radians(fov / 2))


def shade(s, eye, look, fov=50, size=(1100, 700), sun=None):
    w, h = size; e, M, f = camera(eye, look, fov, w, h); P = (s.P - e) @ M.T; near = .5; keep = P[..., 2].max(1) > near; idx = np.flatnonzero(keep); P = P[idx]; cross = P[..., 2].min(1) <= near
    # треугольники, задевающие плоскость камеры, режем
    A = [(P[~cross], idx[~cross], np.tile(np.eye(3), ((~cross).sum(), 1, 1)))]
    for q, i in zip(P[cross], idx[cross]):
        o = []
        for a in range(3):
            b = (a + 1) % 3; za, zb = q[a, 2] - near, q[b, 2] - near; wa, wb = np.eye(3)[a], np.eye(3)[b]
            if za > 0: o.append((q[a], wa))
            if za * zb < 0: t = za / (za - zb); o.append((q[a] + (q[b] - q[a]) * t, wa + (wb - wa) * t))
        for j in range(1, len(o) - 1): A.append((np.array([[o[0][0], o[j][0], o[j + 1][0]]]), np.array([i]), np.array([[o[0][1], o[j][1], o[j + 1][1]]])))
    P, idx, W = (np.concatenate(q) for q in zip(*A)); iz = 1 / np.maximum(P[..., 2], 1e-3); S = np.stack([w / 2 + P[..., 0] * f * iz, h / 2 - P[..., 1] * f * iz], -1)
    z, ids, bc = raster(S, iz, w, h); img = np.zeros((h, w, 3), np.float32); yy = np.arange(h)[:, None] / h; img[:] = (np.array((104, 150, 206))[None, None] * (1 - yy[..., None]) + np.array((206, 218, 228))[None, None] * yy[..., None])
    on = ids >= 0; t = ids[on]; b = bc[on]; b = np.stack([1 - b[:, 0] - b[:, 1], b[:, 0], b[:, 1]], 1); b = b * iz[t]; b /= b.sum(1, keepdims=True); b = np.einsum("ij,ijk->ik", b, W[t]); g = idx[t]
    ip = lambda A: np.einsum("ij,ijk->ik", b, A[g]); X = ip(s.P); N = ip(s.N); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; C = ip(s.C); U = ip(s.U); col = np.zeros((len(t), 3), np.float32); V = X - e; dist = np.linalg.norm(V, axis=1); V /= dist[:, None]
    al = np.ones(len(t)); glow = np.zeros(len(t), bool); refl = np.zeros(len(t))
    ar = lambda Q: np.abs((Q[:, 1, 0] - Q[:, 0, 0]) * (Q[:, 2, 1] - Q[:, 0, 1]) - (Q[:, 1, 1] - Q[:, 0, 1]) * (Q[:, 2, 0] - Q[:, 0, 0]))
    pa = ar(S)[t] + 1e-6; ua = ar(np.einsum("ijk,ikl->ijl", W, s.U[idx]))[t]
    for j, name in enumerate(s.names):
        m = s.S[g] == j
        if not m.any(): continue
        if name in NEON: col[m] = NEON[name]; glow[m] = True; continue
        if name == "glass": col[m] = (70, 92, 104); refl[m] = .45; continue
        if name == "cpaint": col[m] = C[m] * 255; refl[m] = .04; continue
        if name == "floor": q = U[m] % 1; ln = np.minimum(np.minimum(q[:, 0], 1 - q[:, 0]), np.minimum(q[:, 1], 1 - q[:, 1])) < .012; col[m] = np.where(ln[:, None], 118, 138) * C[m]; continue
        L = mips(name); H0, W0 = L[0].shape[:2]; lv = np.clip(np.round(.5 * np.log2(np.maximum(ua[m] * H0 * W0 / pa[m], 1))), 0, len(L) - 1).astype(int); out = np.zeros((m.sum(), 4), np.float32); u, v = U[m, 0], U[m, 1]
        for q in np.unique(lv):
            T = L[q]; hh, ww = T.shape[:2]; k = lv == q; a, d = u[k] * ww - .5, v[k] * hh - .5; i0, j0 = np.floor(a).astype(int), np.floor(d).astype(int); fa, fd = (a - i0)[:, None], (d - j0)[:, None]; G = lambda x, y: T[y % hh, x % ww]
            out[k] = (G(i0, j0) * (1 - fa) + G(i0 + 1, j0) * fa) * (1 - fd) + (G(i0, j0 + 1) * (1 - fa) + G(i0 + 1, j0 + 1) * fa) * fd
        col[m] = out[:, :3] * C[m]; name in ("cglass", "cwin") and refl.__setitem__(m, .22 if name == "cglass" else .1); name[:4] == "cfag" and refl.__setitem__(m, .16)
    lit = np.clip(N @ SUN, 0, 1)
    if sun is not None: lit = lit * sun(X + N * .35)
    F = np.clip(1 + (V * N).sum(1), 0, 1) ** 3; amb = .40 + .16 * N[:, 1:2] * .5 + .02; lum = amb * np.array((.92, 1., 1.12)) + lit[:, None] * np.array((.92, .84, .7)) * 1.02
    c = col * np.where(glow[:, None], 1.1, lum); r = (refl + (1 - refl) * F * (refl > .05) * .7)[:, None]; Ry = np.clip((V - 2 * (V * N).sum(1, keepdims=True) * N)[:, 1:2], -.2, 1); sky = np.array((206, 218, 228)) * (1 - np.clip(Ry, 0, 1)) + np.array((84, 132, 196)) * np.clip(Ry, 0, 1); sky = np.where(Ry < -.02, 90, sky); c = c * (1 - r) + sky * r
    haze = np.clip(dist / 6000, 0, .8)[:, None]; c = c * (1 - haze) + np.array((206, 218, 228)) * haze; img[on] = c; return np.clip(img, 0, 255).astype(np.uint8)


def shadow(s, n=1800):
    """карта теней от солнца"""
    r = np.cross((0, 1, 0), SUN); r /= np.linalg.norm(r); u = np.cross(SUN, r); use = np.array([q != "floor" for q in s.names])[s.S]; Q = s.P[use]; A = Q @ np.stack([r, u], 1); lo, hi = A.reshape(-1, 2).min(0) - 2, A.reshape(-1, 2).max(0) + 2; k = n / (hi - lo).max(); z, _, _ = raster((A - lo) * k, Q @ SUN, n, n)
    def f(X):
        q = (X @ np.stack([r, u], 1) - lo) * k; d = X @ SUN; o = np.zeros(len(X))
        for a, b in ((0, 0), (1.2, .4), (-.4, 1.2), (-1.2, -.4), (.4, -1.2)): i, j = np.clip((q[:, 0] + a).astype(int), 0, n - 1), np.clip((q[:, 1] + b).astype(int), 0, n - 1); o += (z[j, i] < d + .25) & True
        out = ((q < 0) | (q >= n)).any(1); return np.where(out, 1, o / 5)
    return f


def voxels(v, eye, look, fov=50, size=(900, 600)):
    """кубики тела лучами: быстро и без сетки"""
    H, D, W = v.shape; w, h = size; e, M, f = camera(eye, look, fov, w, h); yy, xx = np.mgrid[0:h, 0:w]; d = (np.stack([(xx + .5 - w / 2) / f, (h / 2 - yy - .5) / f, np.ones((h, w))], -1) @ M).reshape(-1, 3); d /= np.linalg.norm(d, axis=1, keepdims=True); d = np.where(np.abs(d) < 1e-9, 1e-9, d); box = np.array((W, H, D), float)
    a, b = -e / d, (box - e) / d; t0 = np.maximum(np.minimum(a, b).max(1), 0) + 1e-4; t1 = np.maximum(a, b).min(1); act = np.flatnonzero(t1 > t0); img = np.zeros((h * w, 3), np.float32); img[:] = (188, 206, 222); gy = (d[:, 1] < 0) & True; gt = np.where(gy, -e[1] / d[:, 1], 1e9); img[gy] = (126, 128, 126)
    p = e + d[act] * t0[act, None]; c = np.clip(np.floor(p), 0, box - 1).astype(int); st = np.sign(d[act]).astype(int); td = np.abs(1 / d[act]); tm = np.where(st > 0, c + 1 - p, p - c) * td; ax = np.argmin(np.abs(p - np.round(p)), 1); B = kit_colors()
    for _ in range(W + H + D):
        if not len(act): break
        m = v[c[:, 1], c[:, 2], c[:, 0]]; hit = m > 0
        if hit.any():
            i = act[hit]; n = np.zeros((hit.sum(), 3)); n[np.arange(hit.sum()), ax[hit]] = -st[hit, ax[hit]]; k = .5 + .5 * np.clip(n @ SUN, 0, 1); q = c[hit]; j = ((q[:, 0] * 73 + q[:, 1] * 179 + q[:, 2] * 283) % 17 / 17 - .5) * .12; img[i] = B[m[hit]] * (k + j)[:, None]
            r = ~hit; act, c, st, td, tm, ax = act[r], c[r], st[r], td[r], tm[r], ax[r]
            if not len(act): break
        ax = tm.argmin(1); r = np.arange(len(act)); c[r, ax] += st[r, ax]; tm[r, ax] += td[r, ax]; inn = ((c >= 0) & (c < (W, H, D))).all(1); act, c, st, td, tm, ax = act[inn], c[inn], st[inn], td[inn], tm[inn], ax[inn]
    return np.clip(img, 0, 255).astype(np.uint8).reshape(h, w, 3)
def kit_colors():
    B = np.zeros((256, 3), np.float32); B[:] = 140
    for n, c in {1: (168, 96, 76), 2: (190, 160, 120), 3: (172, 170, 164), 4: (206, 196, 176), 5: (150, 112, 76), 6: (96, 90, 88), 7: (120, 176, 210), 8: (128, 134, 142), 9: (230, 230, 224), 10: (170, 130, 90), 11: (86, 118, 140), 12: (92, 92, 94), 14: (200, 164, 122), 16: (84, 116, 60), 20: (200, 176, 110), 21: (160, 90, 76)}.items(): B[n] = c; B[n + 64] = np.array(c) * .45
    return B


def turn():
    """не больше трёх сборок сразу: ждём свободное место"""
    import msvcrt, tempfile; d = os.path.join(tempfile.gettempdir(), "voyna_city"); os.makedirs(d, exist_ok=True)
    try: import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception: pass
    while True:
        for i in range(3):
            f = open(os.path.join(d, f"slot{i}"), "a+")
            try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return f
            except OSError: f.close()
        time.sleep(.4)


def main():
    sys.stdout.reconfigure(encoding="utf-8"); hold = turn()
    A = sys.argv[1:]; out = A[0]; O = {q.split("=")[0]: q.split("=")[1] for q in A[1:] if "=" in q}; W_ = {"far", "vox", "cut"}; flags = W_ & set(A); L = [q for q in A[1:] if "=" not in q and q not in W_]; import glob
    for f in sorted(glob.glob(HERE + "/b_*.py")):  # только те файлы, где лежат нужные модели: чужая недоделка не мешает
        if any(f"def {q.split(':')[0]}(" in open(f, encoding="utf-8").read() for q in L): __import__(os.path.basename(f)[:-3])
    ks, x = [], 0; t = time.time()
    for a in L:
        n, i = (a.split(":") + ["0"])[:2]
        if n not in ckit.BLD: sys.exit(f"нет модели {n}. Есть: " + " ".join(ckit.BLD))
        k = ckit.BLD[n](int(i)); W, H, D = k.W, k.H, k.D
        if "hit" in O: import vox; q = list(map(float, O["hit"].split(","))); vox.blast(k.v, *q)
        if "vox" in flags: ks.append((k, x)); x += W + 10; continue
        if "far" in flags: import far; k = far.lone(k)
        else:
            if "cut" in flags: k.tri = [q for q in k.tri if min(p[2] for p in q[1]) < D / 2]
            k.bake()
        print(a, f"{W}x{H}x{D}", "треугольников", sum(len(f) for _, f in k.groups.values()), "кусков", len(k.groups), "кубиков", int((k.v > 0).sum()), "секунд", round(time.time() - t, 1), flush=True); [print("   ОШИБКА:", q) for q in (ckit.check(k) if "far" not in flags else [])]; ks.append((k, x)); x += W + 10
    W = x - 10; H = max(k.H for k, _ in ks); D = max(k.D for k, _ in ks); R = max(W, H * .9, D); c = (W / 2, H * .42, D / 2)
    V = [((W / 2 + R * .75, H * .35 + 14, D + R * 1.05), c, 50), ((W / 2 - R * .95, H * 1.05 + R * .25, D + R * .75), (W / 2, H * .5, D / 2), 46), ((W * .5 - 14, 5.5, D + 30), (W * .5 + 10, 13, D * .5), 70), ((W / 2 - R * .8, H * .6 + 10, -R * 1.0), c, 50)]
    flat = all(getattr(k, "flat", None) is not None for k, _ in ks)
    if flat: V = [((W / 2, max(W, D) * 1.05, D / 2 + 1), (W / 2, 0, D / 2), 56), ((W * .5, 60, D + max(W, D) * .35), (W / 2, 0, D * .45), 60), ((W * .35, 9, D * .9), (W * .55, 1, D * .3), 70), ((-W * .1, 90, -D * .1), (W * .5, 0, D * .5), 60)]
    if "eye" in O: V = [(tuple(map(float, O["eye"].split(","))), tuple(map(float, O["look"].split(","))), float(O.get("fov", 55)))]
    V = V[:int(O.get("views", 4))]; sz = (1500, 950) if len(V) == 1 else (900, 640); I = []
    if "vox" in flags:
        v = np.zeros((H, D, W), np.uint8)
        for k, x in ks: v[:k.H, :k.D, x:x + k.W] = k.v
        if "cut" in flags: v[:, D // 2:] = 0
        I = [voxels(v, *q, size=sz) for q in V]
    else:
        s = Soup(); [s.put(k, (x, 0, 0)) for k, x in ks]; flat or s.ground(-R * 1.5, -R * 1.5, W + R * 1.5, D + R * 2.2); s.done(); f = shadow(s); I = [shade(s, *q, size=sz, sun=f) for q in V]
    n = 1 if len(I) == 1 else 2; r = [np.concatenate(I[i:i + n] + [np.zeros_like(I[0])] * (n - len(I[i:i + n])), 1) for i in range(0, len(I), n)]; p = os.path.join(HERE, "..", "..", "shots", out); Image.fromarray(np.concatenate(r, 0)).save(p, quality=88); print("готово", os.path.normpath(p), round(time.time() - t, 1), "с")
if __name__ == "__main__": main()
