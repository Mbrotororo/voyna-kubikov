"""Вид издалека: каждая коробка из k.mass получает снимок своей стены, снимки лежат на общих листах cfar0..27.
k.mass = [(x0, y0, z0, x1, y1, z1), ...] в стадах. Подробности ближе 6 стадов к плоскости стены попадают на снимок (балконы, козырьки).
Дом на 5 тысяч граней превращается в 10-40 граней."""
import numpy as np, hashlib
import ckit, see

PX, PAD, N = 2, 2, 1024  # точек на стад, поле вокруг снимка, сторона листа
DEEP, OUT = 7, 7  # насколько вглубь и наружу от плоскости берём


def shots(k):
    """[(углы четырёхугольника 4x3 (низ слева, низ справа, верх справа, верх слева), нормаль, снимок h x w x 3)]"""
    s = see.Soup(); s.put(k); s.done(); o = []
    if getattr(k, "flat", None) is not None: # земля: один снимок сверху
        y = k.flat + .3; P = np.array([(0, y, k.D), (k.W, y, k.D), (k.W, y, 0), (0, y, 0)], float); return [(P, np.array((0, 1., 0)), snap(s, P[0], np.array((1., 0, 0)), np.array((0, 0, -1.)), np.array((0, 1., 0)), k.W, k.D, .68))]
    for (x0, y0, z0, x1, y1, z1) in k.mass:
        F = [((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1)), ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (0, 0, -1)),
             ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (1, 0, 0)), ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (-1, 0, 0)), ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (0, 1, 0))]
        for q in F:
            P = np.array(q[:4], float); n = np.array(q[4], float); r, u = P[1] - P[0], P[3] - P[0]; L, H = np.linalg.norm(r), np.linalg.norm(u); mid = P.mean(0) + n * .4
            if any(all(b[i] + .1 < mid[i] < b[i + 3] - .1 for i in range(3)) for b in k.mass): continue  # стена внутри другой коробки
            o.append((P, n, snap(s, P[0], r / L, u / H, n, L, H, 1 if n[1] else PX)))
    return o


def snap(s, o, r, u, n, L, H, px):
    """снимок прямо в стену без перспективы и света: только цвет и тени в углах"""
    w, h = max(4, int(round(L * px))), max(4, int(round(H * px))); Q = s.P - o; d = Q @ n; keep = (d.max(1) > -DEEP) & (d.min(1) < OUT) & ((s.N.mean(1) @ n) > .05); I = np.flatnonzero(keep)
    S = np.stack([Q[I] @ r / L * w, h - Q[I] @ u / H * h], -1); z, ids, bc = see.raster(S, d[I], w, h); on = ids >= 0; img = np.zeros((h, w, 3), np.float32)
    if not on.any(): img[:] = 120; return img.astype(np.uint8)
    t = I[ids[on]]; b = bc[on]; b = np.stack([1 - b[:, 0] - b[:, 1], b[:, 0], b[:, 1]], 1); ip = lambda A: np.einsum("ij,ijk->ik", b, A[t]); C, U = ip(s.C), ip(s.U); N_ = ip(s.N) @ n; dep = np.einsum("ij,ij->i", b, d[t]); c = np.zeros((len(t), 3), np.float32)
    for j, name in enumerate(s.names):
        m = s.S[t] == j
        if not m.any(): continue
        if name in see.NEON: c[m] = see.NEON[name]; continue
        if name == "glass": c[m] = (84, 104, 114); continue
        if name == "cpaint": c[m] = C[m] * 255; continue
        T = see.mips(name); T = T[min(len(T) - 1, 4 if px > 1 else 5)]; hh, ww = T.shape[:2]; a, e = U[m, 0] * ww - .5, U[m, 1] * hh - .5; i0, j0 = np.floor(a).astype(int), np.floor(e).astype(int); fa, fd = (a - i0)[:, None], (e - j0)[:, None]; G = lambda x, y: T[y % hh, x % ww]
        c[m] = ((G(i0, j0) * (1 - fa) + G(i0 + 1, j0) * fa) * (1 - fd) + (G(i0, j0 + 1) * (1 - fa) + G(i0 + 1, j0 + 1) * fa) * fd)[:, :3] * C[m]
    c *= (np.clip(.72 + .28 * N_, .6, 1) * np.where(dep < -.4, .86, 1))[:, None]; img[on] = c
    if not on.all(): img[~on] = np.median(c, 0)
    return np.clip(img, 0, 255).astype(np.uint8)


class Atlas:
    """общие листы: одинаковые снимки кладутся один раз"""
    def __init__(s, prefix="cfar", top=28): s.prefix, s.top = prefix, top; s.pages, s.rows, s.seen = [], [], {}
    def add(s, img):
        key = hashlib.md5(img.tobytes() + bytes(str(img.shape), "ascii")).digest()
        if key in s.seen: return s.seen[key]
        h, w = img.shape[:2]; a = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge"); H, W = a.shape[:2]
        if W > N or H > N: raise ValueError(f"стена {w}x{h} точек не влезает на лист")
        best = None
        for p, R in enumerate(s.rows):
            for q in R:
                if q[1] >= H and N - q[2] >= W and q[1] < H * 1.35 and (best is None or q[1] < best[1][1]): best = (p, q)
        if not best:
            for p, R in enumerate(s.rows):
                y = sum(q[1] for q in R)
                if N - y >= H: q = [y, H, 0]; R.append(q); best = (p, q); break
        if not best: s.pages.append(np.full((N, N, 3), 128, np.uint8)); q = [0, H, 0]; s.rows.append([q]); best = (len(s.pages) - 1, q)
        p, q = best; s.pages[p][q[0]:q[0] + H, q[2]:q[2] + W] = a; r = (p, (q[2] + PAD) / N, (q[0] + PAD) / N, w / N, h / N); q[2] += W; s.seen[key] = r; return r


def groups(k, S, atlas):
    """сетка вида издалека"""
    G = {}; mi = ckit.MIDS["cwin"]
    for P, n, img in S:
        p, u, v, w, h = atlas.add(img); V, F = G.setdefault((f"{atlas.prefix}{p}", (0, 0, 0)), ([], [])); a = len(V); e = .5 / N
        for q, uv in zip(P, ((u + e, v + h - e), (u + w - e, v + h - e), (u + w - e, v + e), (u + e, v + e))): V.append((tuple(int(round(x * 32)) for x in q), tuple(n), 205, uv, mi))
        F += [[a, a + 1, a + 2], [a, a + 2, a + 3]]
    return G


def lone(k):
    """для просмотра одного дома"""
    k.bake(); A = Atlas("cfar", 28); q = type("Q", (), {})(); q.groups = groups(k, shots(k), A); q.W, q.H, q.D, q.v = k.W, k.H, k.D, k.v
    for i, p in enumerate(A.pages): ckit._pic[f"cfar{i}"] = np.dstack([p, np.full(p.shape[:2], 255, np.uint8)]); see._mips.pop(f"cfar{i}", None)
    return q
