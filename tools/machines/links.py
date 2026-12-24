"""Трак для каждой гусеничной машины: из готовой ленты (art/machines/*.glb, деталь trkL) вынимается один трак и путь, по которому лента идёт вокруг катков.
python -X utf8 tools/machines/links.py  -> art/machines/links.glb (все траки сразу, один ввоз в Studio) и art/machines/links.json (путь, шаг, середина)"""
import glob, json, os, struct, sys
import numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art", "machines")
T = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}; N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(p):
    d = open(p, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = N[a["type"]]
        return np.frombuffer(b, T[a["componentType"]], a["count"] * k, o).reshape(-1, k)
    return j, acc


def mat(q):
    if "matrix" in q: return np.array(q["matrix"], float).reshape(4, 4).T
    m = np.eye(4); x, y, z, w = q.get("rotation", (0, 0, 0, 1)); s = q.get("scale", (1, 1, 1))
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s)
    m[:3, 3] = q.get("translation", (0, 0, 0)); return m


def track(p):
    j, acc = load(p); out = []
    for q in j["nodes"]:
        if "_trkL" in q["name"] and "mesh" in q:
            m = mat(q)
            for r in j["meshes"][q["mesh"]]["primitives"]:
                a = r["attributes"]; P = acc(a["POSITION"]).astype(float) @ m[:3, :3].T + m[:3, 3]; Nn = acc(a["NORMAL"]).astype(float) @ m[:3, :3].T
                out.append((q["name"], P, Nn, acc(a["TEXCOORD_0"]).astype(float), acc(r["indices"]).reshape(-1, 3).astype(int)))
    return out


def comps(P, F):
    _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True); w = w.ravel(); f = w[F]; par = np.arange(w.max() + 1)
    while True:  # метки растекаются по треугольникам
        lo = par[f].min(axis=1); new = par.copy()
        for k in range(3): np.minimum.at(new, f[:, k], lo)
        new = new[new]
        if (new == par).all(): break
        par = new
    return par[f[:, 0]]


def anchors(P, F):
    """Опорный кусок каждого трака: одинаковая деталь, которая повторяется вдоль всей ленты по разу на трак. Возвращает метки кусков и опоры по порядку."""
    c = comps(P, F); first = {}
    for i, x in enumerate(c): first.setdefault(x, i)
    ids = sorted(first, key=first.get); T_ = {}
    for i in ids:
        f = F[c == i]; q = P[np.unique(f)]; e1, e2 = P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]; T_.setdefault((len(f), round(float(q[:, 0].mean()), 1), round(float(np.ptp(q[:, 0])), 1), round(float(np.linalg.norm(np.cross(e1, e2), axis=1).sum()), 1)), []).append(i)
    best = None
    for k, L in T_.items():
        if len(L) < 40: continue
        t = [P[F[c == i]].mean(axis=1)[:, [2, 1]] for i in L]; m = np.array([x.mean(0) for x in t]); d = np.hypot(*(m - np.roll(m, 1, 0)).T); e = max(fit(t[0] - m[0], x)[2] for x in t)
        ok = e < .03 and d.max() < 1.6 * np.median(d) and d.min() > .4 * np.median(d)
        if ok and (best is None or (len(L), -k[3]) < best[0]): best = ((len(L), -k[3]), L, t)
    return (c, ids) + (best[1:] if best else (None, None))


def fit(a, b):
    """Поворот и сдвиг в плоскости борта (z, y), переводящие точки a в b."""
    ca, cb = a.mean(0), b.mean(0); h = ((a - ca)[:, :, None] * (b - cb)[:, None, :]).sum(0); t = np.arctan2(h[0, 1] - h[1, 0], h[0, 0] + h[1, 1]); r = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    return t, cb - r @ ca, np.abs((a - ca) @ r.T + cb - b).max()


def write(path, items):
    """Свой glb без картинок: имя, точки, нормали, развёртка, треугольники."""
    B, V, C, M_, Nd = b"", [], [], [], []
    def put(a, t, kind, **k):
        nonlocal B
        V.append({"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes}); C.append({"bufferView": len(V) - 1, "componentType": t, "count": len(a) if kind != "SCALAR" else a.size, "type": kind, **k}); B += a.tobytes() + b"\0" * (-a.nbytes % 4); return len(C) - 1
    for name, P, Nn, U, F in items:
        P = P.astype("f4"); at = {"POSITION": put(P, 5126, "VEC3", min=P.min(0).tolist(), max=P.max(0).tolist()), "NORMAL": put(Nn.astype("f4"), 5126, "VEC3"), "TEXCOORD_0": put(U.astype("f4"), 5126, "VEC2")}
        name = "link_" + name; M_.append({"name": name, "primitives": [{"attributes": at, "indices": put(F.astype("u4").ravel(), 5125, "SCALAR")}]}); Nd.append({"name": name, "mesh": len(M_) - 1, "translation": [len(Nd) * 3.0, 0, 0]})
    j = json.dumps({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(Nd)))}], "nodes": Nd, "meshes": M_, "accessors": C, "bufferViews": V, "buffers": [{"byteLength": len(B)}]}).encode(); j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(B)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(B), b"BIN\0") + B)


if __name__ == "__main__":
    out, items = {}, []
    for p in sorted(glob.glob(A + "/*.glb")):
        g = os.path.basename(p)[:-4]
        if g.startswith("_") or g in ("links", "links_new"): continue
        t = track(p)
        if not t: continue
        _, P, Nn, U, F = t[0]; c, ids, L, tr = anchors(P, F)
        if not L: print(g, "НЕ РАЗОБРАНА"); continue
        m = np.array([x.mean(0) for x in tr]); lo = m[:, 1].min(); mid = P[:, 2].min() / 2 + P[:, 2].max() / 2; pit = float(np.median(np.hypot(*(m - np.roll(m, 1, 0)).T)))
        # образец: нижний трак ближе всего к середине машины, он лежит ровно; к нему относятся все куски в пределах шага ленты
        flat = [i for i in range(len(L)) if m[i][1] < lo + .04 and abs(m[i][1] - m[i - 1][1]) < .02]; r = min(flat, key=lambda i: abs(m[i][0] - mid)); q0 = {i: P[F[c == i]].reshape(-1, 3).mean(0) for i in ids}
        near = [i for i in ids if abs(q0[i][1] - m[r][1]) < .9 and -pit / 2 - .001 <= q0[i][2] - m[r][0] < pit / 2 - .001]; a0 = m[r]
        path, err = [], 0
        for b in tr: th, sh, e = fit(tr[r] - a0, b); err = max(err, e); path.append([round(float(sh[0]), 3), round(float(sh[1]), 3), round(float(th), 3)])
        th0 = path[r][2]; f = F[np.isin(c, near)]; u = np.unique(f); re = np.full(len(P), -1); re[u] = np.arange(len(u)); q = P[u].copy(); x0 = (q[:, 0].min() + q[:, 0].max()) / 2; q -= [x0, a0[1], a0[0]]
        step = np.hypot(*(np.diff(np.array(path + path[:1])[:, :2], axis=0)).T); lo_, hi_ = q.min(0), q.max(0)
        out[g] = {"path": path, "x": round(float(x0), 3), "size": [round(float(v), 4) for v in hi_ - lo_], "mid": [round(float(v), 4) for v in (hi_ + lo_) / 2], "n": len(L)}
        items.append((g, q, Nn[u], U[u], re[f])); print(g, "траков", len(L), "кусков", len(near), "из", round(len(ids) / len(L), 1), "треуг", len(f), "ошибка %.3f" % err, "шаг %.2f..%.2f" % (step.min(), step.max()), "x %.2f" % x0, "размер", np.round(hi_ - lo_, 2))
    json.dump(out, open(A + "/links.json", "w")); write(A + "/links_new.glb", items); print("машин", len(items))
