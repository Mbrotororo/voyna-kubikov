"""Подсветка повреждений на схеме техники: из снимков сверху (h_*.png, t_*.png) режет светлые куски по модулям и частям.
Вход: tools/icons/mods.json (места модулей в стадах, пишет tools/studio/mods.luau). Выход: art/icons/hud/x_<id>.png, сетка по 256 точек, 4 в ряд:
куски идут в порядке c.mods, у танков в конце левая и правая гусеница. Белые, цвет даёт игра. python tools/icons/scheme.py [id ...]"""
import json, os, re, sys
import numpy as np
from PIL import Image, ImageFilter
class nd:
    @staticmethod
    def gaussian_filter(a, r): k = max(a.max(), 1e-6); return np.asarray(Image.fromarray((a / k * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))).astype(float) / 255 * k
    @staticmethod
    def label(m):
        o = np.zeros(m.shape, int); n = 0; h, w = m.shape
        for y, x in zip(*np.nonzero(m)):
            if o[y, x]: continue
            n += 1; o[y, x] = n; st = [(y, x)]
            while st:
                a, b = st.pop()
                for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= c < h and 0 <= d < w and m[c, d] and not o[c, d]: o[c, d] = n; st.append((c, d))
        return o, n
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = R + "/art/icons/hud/"
M = json.load(open(R + "/tools/icons/mods.json"))
TOP = {a: [float(q) for q in b.split(",")] for a, b in re.findall(r"^\t(\w+) = \{ ([-\d., ]+) \},$", open(R + "/src/client/Controllers/MachineHud.luau", encoding="utf-8").read().split("local TOP")[1].split("\n}")[0], re.M)}
WIDE = {a: float(b) for a, b in re.findall(r"(\w+) = ([\d.]+)", re.search(r"local WIDE = \{(.*?)\}", open(R + "/src/client/Controllers/MachineHud.luau", encoding="utf-8").read()).group(1))}
def pic(n): return np.asarray(Image.open(D + n + ".png").convert("RGBA")).astype(float)
def light(a):  # серый снимок с ровной яркостью: детали видны, краска нет
    al = a[..., 3] / 255; g = a[..., :3].mean(2); w = nd.gaussian_filter(al, 26) + 1e-3; m = nd.gaussian_filter(g * al, 26) / w
    return np.clip(205 + (g - m) * .9, 120, 255), al
def grid(a, k, ox=0, oz=0): h, w = a.shape[:2]; return ((np.arange(w) + .5 - w / 2) * k + ox)[None, :].repeat(h, 0), ((np.arange(h) + .5 - h / 2) * k + oz)[:, None].repeat(w, 1)
def near(X, Z, q, ok):  # чей кусок: ближайший модуль с поправкой на размер
    d = np.stack([np.hypot(X - x, Z - z) - r * .9 for _, _, x, z, r in q]); return np.where(ok, d.argmin(0), -1)
def ground(i, m):
    T = {}
    for n, k, on in (("h_", 34 / 512 * WIDE.get(i, 1), True), ("t_", 42 / 512 * WIDE.get(i, 1), False)):
        if not os.path.exists(D + n + i + ".png"): continue  # у танка без башни снимка башни нет
        a = pic(n + i); g, al = light(a); X, Z = grid(a, k); ok = al > .02
        q = [v for v in m["mods"] if (v[1] == "hull") == on]
        if not on: q = [[v[0], v[1], v[2], v[3] - m["tz"], v[4]] for v in q]
        if not q: continue  # в башне нет ни одного узла (одни трубы или ракеты)
        side = np.zeros_like(ok)
        if on and m["kind"] == "tank":
            e = m["nx"] / 2 * .357 - 2.0; side = np.abs(X) > e
            T["trackL"], T["trackR"] = (g, al * (side & (X < 0))), (g, al * (side & (X > 0)))
        w = near(X, Z, q, ok & ~side)
        for j, v in enumerate(q): T[v[0]] = (g, al * (w == j))
        if not on and "breech" in T: s = Z < min(v[3] for v in q) - 1.2; T["breech"] = (g, al * ((w == [v[0] for v in q].index("breech")) | s))
    return T
def air(i, m):
    a = pic("h_" + i); g, al = light(a); s = TOP[i]; X, Z = grid(a, s[0] / 512, s[1], s[2]); ok = al > .02; q = {v[0]: v[2:] for v in m["mods"]}; T = {}; L = m["len"]
    if m["kind"] == "heli":
        hw = abs(q["engineL"][0]) + 1.6; tz = q["trotor"][1] if "trotor" in q else 1e9; body = np.abs(X) < hw; stab = Z > tz - 11
        T["rotor"] = (g, al * (~body & ~stab)); boom = q["fuel"][1] + 7
        mid = body & (Z <= boom)
        if "trotor" in q: T["trotor"] = (g, al * ((Z > boom) & (body | stab)))
        else: mid = body  # соосные винты: хвостового нет, балка вместе с баком
        ez = q["engineL"][1]
        a1, a2 = (q["gunner"][1] + q["pilot"][1]) / 2 if "gunner" in q else -1e9, (q["pilot"][1] + min(ez, q["fuel"][1])) / 2 + .6
        T.update({"gunner": (g, al * (mid & (Z < a1)))} if "gunner" in q else {}); T["pilot"] = (g, al * (mid & (Z >= a1) & (Z < a2))); rest = mid & (Z >= a2)
        cut = max(ez, q["fuel"][1]) + 1.2 if abs(ez - q["fuel"][1]) < 2 else (ez + q["fuel"][1]) / 2
        eng = rest & (Z < cut); T["engineL"], T["engineR"] = (g, al * (eng & (X < 0))), (g, al * (eng & (X >= 0))); T["fuel"] = (g, al * (rest & (Z >= cut)))
        return T
    hw = m["wing"] * .15; out = ok & (np.abs(X) > hw); lab, n = nd.label(out); wing = np.zeros_like(ok); tail = np.zeros_like(ok)
    nose = np.zeros_like(ok)
    for c in range(1, n + 1):
        p = lab == c; z0, z1 = Z[p].min(), Z[p].max()
        if z1 < q["pilot"][1] * .3 and p.sum() > 40: nose |= p  # переднее оперение: вместе с носом
        elif p.sum() < 60: wing |= p
        elif z0 > L * .22: tail |= p
        elif z1 < L * .4: wing |= p
        else:  # крыло и стабилизатор слиплись: режем там, где сбоку уже всего
            rows = np.arange(p.shape[0]); w_ = p.sum(1); zz = Z[:, 0]; r = (zz > L * .24) & (zz < L * .44); cut = zz[r][w_[r].argmin()]
            wing |= p & (Z < cut); tail |= p & (Z >= cut)
    body = ok & (~out | nose); e = q.get("engineL") or q["engine"]; far = abs(e[0]) > hw
    zf = min(q["fuel"][1], e[1] - 2); a1 = (q["pilot"][1] + zf) / 2; a2 = (zf + e[1]) / 2 if not far else 1e9
    if tail.sum() < ok.sum() * .02: wing |= tail; tail = body & (Z > (e[1] + Z[ok].max()) / 2 + 1); body &= ~tail
    T["wingL"], T["wingR"] = (g, al * (wing & (X < 0))), (g, al * (wing & (X > 0)))
    if far: rear = body & (Z > L * .3); tail |= rear; body &= ~rear
    T["pilot"] = (g, al * (body & (Z < a1))); T["fuel"] = (g, al * (body & (Z >= a1) & (Z < a2))); T["tail"] = (g, al * tail)
    if far:
        for s_, k in ((-1, "engineL"), (1, "engineR")): p = ok & (np.abs(X - s_ * abs(e[0])) < e[2] * .8) & (np.abs(Z - e[1]) < e[2] * 1.6); T[k] = (g, al * p); [T.__setitem__(w, (g, T[w][1] * ~p)) for w in ("wingL", "wingR", "fuel")]
    elif "engine" in q: T["engine"] = (g, al * (body & (Z >= a2)))
    else: T["engineL"], T["engineR"] = (g, al * (body & (Z >= a2) & (X < 0))), (g, al * (body & (Z >= a2) & (X >= 0)))
    return T
def save(i):
    m = M[i]; T = ground(i, m) if m["kind"] in ("tank", "wheel") else air(i, m); names = [v[0] for v in m["mods"]] + (["trackL", "trackR"] if m["kind"] == "tank" else [])
    W = Image.new("RGBA", (1024, 256 * ((len(names) + 3) // 4)), (255, 255, 255, 0))
    for k, n in enumerate(names):
        g, al = T[n]; al = nd.gaussian_filter(al, .8); h, w = al.shape
        t = Image.fromarray(np.dstack([g, g, g, al * 255]).clip(0, 255).astype("uint8"), "RGBA").resize((w // 2, h // 2), Image.LANCZOS); W.paste(t, (k % 4 * 256 + 128 - t.width // 2, k // 4 * 256))
    W.save(D + "x_%s.png" % i); return names, T
if __name__ == "__main__":
    ids = sys.argv[1:] or list(M); C = [(255, 90, 60), (90, 200, 255), (255, 200, 60), (120, 255, 120), (230, 120, 255), (255, 150, 200), (160, 160, 255), (255, 255, 255), (60, 220, 200), (200, 140, 80)]
    P = Image.new("RGB", (8 * 230, (len(ids) + 7) // 8 * 240), (50, 52, 50))
    for j, i in enumerate(ids):
        names, T = save(i); x = j % 8 * 230; y = j // 8 * 240
        for k, n in enumerate(names):
            g, al = T[n]; h, w = al.shape; t = Image.fromarray(np.dstack([g * C[k % 10][0] / 255, g * C[k % 10][1] / 255, g * C[k % 10][2] / 255, al * 255]).clip(0, 255).astype("uint8"), "RGBA"); f = 225 / 512; t = t.resize((int(w * f), int(h * f))); ofs = 0
            if h != w: ofs = 0
            elif M[i]["kind"] in ("tank", "wheel"): t = t.resize((int(225 * 42 / 34), int(225 * 42 / 34))); P.paste(t.crop((60, 0, 200, 230)), (x + 100, y + 5), t.crop((60, 0, 200, 230))); continue
            P.paste(t, (x, y + 5), t)
    P.save(R + "/shots/_x.jpg"); print(len(ids))
