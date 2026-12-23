"""Модели в модули игры: blender -b -P export.py -- номер/всего. Пишет _out/<имя>.bin, потом pack.py складывает в src/shared/Art."""
import sys, os, struct; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, kit, houses, things, nature, time
a = sys.argv[-1].split("/"); me, tot = int(a[0]), int(a[1]); OUT = HERE + "/_out"; os.makedirs(OUT, exist_ok=True)
SNOW = {"bunker", "cabin", "izba", "house", "barn", "tower", "stall", "saw", "hall", "rock", "stump", "fallen"}  # зимой свой вариант со снегом
ONLY = {"nytree", "snowman", "gift", "garland", "snowfir"}


def planes(v):
    """массив 16 бит: разности соседних, младшие и старшие байты отдельно (так лучше сжимается)"""
    v = np.asarray(v, np.int64); d = np.diff(v, prepend=0); d = ((d << 1) ^ (d >> 63)).astype(np.uint16); return (d & 255).astype(np.uint8).tobytes() + (d >> 8).astype(np.uint8).tobytes()


def mesh(k):
    """деталь (kit.SLOT), кусок, точки, углы граней (номер точки, нормаль, оттенок, материал, рисунок), тройки"""
    o = [struct.pack("<H", len(k.groups))]
    for (m, ck), (V, F) in sorted(k.groups.items(), key=lambda q: (q[0][1], q[0][0])):
        order = {}; T = []  # вершины в порядке обхода: рядом стоящие получаются похожими
        for f in F:
            for i in f:
                if i not in order: order[i] = len(order)
            T.append([order[i] for i in f])
        W = [V[i] for i in order]; pos = {}; I = [pos.setdefault(v[0], len(pos)) for v in W]; P = np.array(list(pos)); N = np.array([v[1] for v in W])
        n = N / np.abs(N).sum(1, keepdims=True); oct_ = n[:, [0, 2]].copy(); neg = n[:, 1] < 0
        oct_[neg] = (1 - np.abs(n[neg][:, [2, 0]])) * np.where(n[neg][:, [0, 2]] >= 0, 1, -1); oct_ = np.round((oct_ + 1) * 127).clip(0, 254).astype(np.uint8)
        T = np.array(T); o.append(struct.pack("<BBBBHHH", kit.SLOT.index(m), *ck, len(P), len(W), len(T))); assert len(W) < 65536
        o += [planes(P[:, 0]), planes(P[:, 1]), planes(P[:, 2]), planes(I), oct_[:, 0].tobytes(), oct_[:, 1].tobytes(), bytes(v[2] for v in W), bytes(v[4] for v in W)]
        U = np.round(np.array([v[3] for v in W]) * 1024).astype(int); o += [planes(U[:, 0]), planes(U[:, 1]), planes(T[:, 0]), planes(T[:, 1]), planes(T[:, 2])]
    return b"".join(o)


def rle(v):
    v = v.ravel(); cut = np.flatnonzero(np.diff(v)) + 1; s = np.concatenate([[0], cut]); e = np.concatenate([cut, [len(v)]]); o = bytearray()
    for a, b in zip(s, e):
        n = b - a
        while n > 0: c = min(n, 255); o += bytes((c, int(v[a]))); n -= c
    return bytes(o)


jobs = []
for n, g in houses.BLD.items():
    for i in range(g.n):
        if n not in ONLY: jobs.append((n, i, False))
        if n in SNOW or n in ONLY: jobs.append((n, i, True))
if os.environ.get("ONE"): jobs = [j for j in jobs if j[0].strip("_") in os.environ["ONE"].split(",")]
heavy = {"house": 9, "barn": 7, "cabin": 6, "izba": 6}; jobs.sort(key=lambda j: -heavy.get(j[0], 1)); t = time.time()
for n, i, sn in jobs[me::tot]:
    kit.K.snow = sn; nat = n in nature.NAT; k = houses.BLD[n](i).bake(0 if nat else 16, 20 if n not in heavy else 16); lo = b""
    if not nat: q = houses.BLD[n](i, "low").bake(0, 12); lo = mesh(q)
    if getattr(k, "smoke", None): open(f"{OUT}/{n.strip(chr(95))}{'_s' if sn else ''}_{i}.txt", "w").write("%s, %s, %s" % k.smoke)
    vox = b"" if nat else rle(kit.weld(k.v)); hi = mesh(k)
    open(f"{OUT}/{n.strip(chr(95))}{'_s' if sn else ''}_{i}.bin", "wb").write(struct.pack("<HHHIII", k.W, k.H, k.D, len(hi), len(lo), len(vox)) + hi + lo + vox)
print("OK", me, len(jobs[me::tot]), "моделей", round(time.time() - t, 1), "c")
