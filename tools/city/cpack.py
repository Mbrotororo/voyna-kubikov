"""Модели города в модули игры (src/shared/ArtCity). Без Blender.
python cpack.py build [модель ...]   собрать модели (все или только эти) в tools/city/_out
python cpack.py pack [модель ...]    снимки на общие листы art/city/cfar*.png, данные в src/shared/ArtCity/*.luau
python cpack.py both ...             и то и другое. После pack залить листы: см. up.py рядом"""
import sys, os, struct, glob, pickle, base64, subprocess, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, "_out"); ART = os.path.join(HERE, "..", "..", "src", "shared", "ArtCity"); PIC_ = os.path.join(HERE, "..", "..", "art", "city")
import numpy as np
SKIP = {"b_test"}


def planes(v):
    v = np.asarray(v, np.int64); d = np.diff(v, prepend=0); d = ((d << 1) ^ (d >> 63)).astype(np.uint16); return (d & 255).astype(np.uint8).tobytes() + (d >> 8).astype(np.uint8).tobytes()
def mesh(G):
    """группы (лист, кусок) -> байты: тот же вид, что у tools/map/export.py"""
    import ckit
    o = []; cnt = 0
    for (m, ck), (V, F) in sorted(G.items(), key=lambda q: (q[0][1], q[0][0])):
        F = np.asarray(F); parts = [F] if len(F) < 21000 else np.array_split(F, len(F) // 20000 + 1)
        for F_ in parts:
            order = {}; T = []
            for f in F_.tolist():
                for i in f:
                    if i not in order: order[i] = len(order)
                T.append([order[i] for i in f])
            W = [V[i] for i in order]; pos = {}; I = [pos.setdefault(v[0], len(pos)) for v in W]; P = np.array(list(pos)); N = np.array([v[1] for v in W], float)
            n = N / np.abs(N).sum(1, keepdims=True); oct_ = n[:, [0, 2]].copy(); neg = n[:, 1] < 0; oct_[neg] = (1 - np.abs(n[neg][:, [2, 0]])) * np.where(n[neg][:, [0, 2]] >= 0, 1, -1); oct_ = np.round((oct_ + 1) * 127).clip(0, 254).astype(np.uint8)
            T = np.array(T); o.append(struct.pack("<BBBBHHH", ckit.SLOT.index(m), *ck, len(P), len(W), len(T))); assert len(W) < 65536; cnt += 1
            o += [planes(P[:, 0]), planes(P[:, 1]), planes(P[:, 2]), planes(I), oct_[:, 0].tobytes(), oct_[:, 1].tobytes(), bytes(v[2] for v in W), bytes(v[4] for v in W)]; U = np.round(np.array([v[3] for v in W]) * 1024).astype(int); o += [planes(U[:, 0]), planes(U[:, 1]), planes(T[:, 0]), planes(T[:, 1]), planes(T[:, 2])]
    return struct.pack("<H", cnt) + b"".join(o)
def rle(v):
    v = v.ravel(); cut = np.flatnonzero(np.diff(v)) + 1; s = np.concatenate([[0], cut]); e = np.concatenate([cut, [len(v)]]); L = e - s; m = v[s]; k = (L + 254) // 255; o = np.zeros((int(k.sum()), 2), np.uint8); at = np.cumsum(k) - 1; o[:, 0] = 255; o[at, 0] = L - (k - 1) * 255; o[:, 1] = np.repeat(m, k); return o.tobytes()


def load():
    import ckit
    for f in sorted(glob.glob(HERE + "/b_*.py")):
        n = os.path.basename(f)[:-3]
        if n in SKIP and not os.environ.get("TEST"): continue
        try: __import__(n)
        except Exception as e: print("НЕ ЧИТАЕТСЯ", n, repr(e)[:200])
    return ckit.BLD
def one(job):
    import ckit, far; load(); n, i = job; t = time.time(); g = ckit.BLD[n]; k = g(i); flat = getattr(k, "flat", None) is not None; prop = g.prop is not None
    k.bake(64 if flat else 0 if prop else 16); S = far.shots(k) if (k.mass or flat and k.H <= 10) else None; bad = ckit.check(k)
    vox = b"" if flat or prop else rle(ckit.kit.weld(k.v) if os.environ.get("WELD") else k.v)
    pickle.dump(dict(size=(k.W, k.H, k.D), hi=mesh(k.groups), vox=vox, shots=S, smoke=getattr(k, "smoke", None), base=getattr(k, "flat", None), tri=sum(len(f) for _, f in k.groups.values()), cubes=int((k.v > 0).sum())), open(f"{OUT}/{n}_{i}.pkl", "wb")); return f"{n}:{i} граней {sum(len(f) for _, f in k.groups.values())} {round(time.time() - t, 1)} с" + "".join("\n   ОШИБКА " + q for q in bad)
def build(only):
    from multiprocessing import Pool; os.makedirs(OUT, exist_ok=True); B = load(); J = [(n, i) for n, g in B.items() if not only or n in only for i in range(g.n)]
    for n in only: [os.remove(f) for f in glob.glob(f"{OUT}/{n}_[0-9]*.pkl")]
    with Pool(2) as p:
        for r in p.imap_unordered(one, J, 1): print(r, flush=True)


def pack(only):
    import ckit, far; from PIL import Image; os.makedirs(ART, exist_ok=True); B = load(); A = far.Atlas("cfar", 28); L = {}
    for f in glob.glob(OUT + "/*.pkl"):
        n, i = os.path.basename(f)[:-4].rsplit("_", 1)
        if n in B and int(i) < B[n].n and (not only or n in only): L[(n, int(i))] = pickle.load(open(f, "rb"))
    class Q: pass
    low = {}  # сначала высокие стены: листы заполняются плотнее
    order = sorted(((max(s[2].shape[0] for s in d["shots"]), j) for j, d in L.items() if d["shots"]), reverse=True)
    for _, j in order: low[j] = mesh(far.groups(None, L[j]["shots"], A))
    for f in glob.glob(PIC_ + "/cfar*.png"): os.remove(f)
    for i, p in enumerate(A.pages): Image.fromarray(p).save(f"{PIC_}/cfar{i}.png")
    tmp = OUT + "/_z"; os.makedirs(tmp, exist_ok=True); names = []
    for j, d in sorted(L.items()): lo = low.get(j, b""); nm = f"{j[0]}_{j[1]}"; names.append(nm); open(f"{tmp}/{nm}.bin", "wb").write(struct.pack("<HHHIII", *d["size"], len(d["hi"]), len(lo), len(d["vox"])) + d["hi"] + lo + d["vox"])
    json.dump(names, open(tmp + "/list.json", "w")); subprocess.run(["node", "-e", "const z=require('zlib'),f=require('fs'),d=process.argv[1];for(const n of JSON.parse(f.readFileSync(d+'/list.json')))f.writeFileSync(d+'/'+n+'.b64',z.zstdCompressSync(f.readFileSync(d+'/'+n+'.bin'),{params:{[z.constants.ZSTD_c_compressionLevel]:19}}).toString('base64'))", tmp.replace("\\", "/")], check=True)
    for f in glob.glob(ART + "/A*.luau"): os.remove(f)
    LIM = 185000; part, size, no, index = [], 0, 1, {}
    def flush():
        nonlocal part, size, no
        if part: open(f"{ART}/A{no}.luau", "w", encoding="utf-8", newline="\n").write("-- Собрано tools/city/cpack.py, руками не править\nreturn {\n" + "".join(part) + "}\n"); no += 1; part, size = [], 0
    total = 0
    for n in names:
        s = open(f"{tmp}/{n}.b64").read(); total += len(s); ch = [s[i:i + LIM - 200] for i in range(0, len(s), LIM - 200)]
        for i, c in enumerate(ch):
            if size + len(c) > LIM: flush()
            part.append(f'["{n}{"" if i == 0 else "+" + str(i)}"] = "{c}",\n'); size += len(c) + 40; index.setdefault(n, []).append(no)
    flush(); K = sorted({j[0] for j in L}); T = ["-- Собрано tools/city/cpack.py, руками не править", "return {", f"base = {ckit.BASE}, -- столько материалов у карт друга, наши идут следом", "-- материалы: Roblox, цвет, номер кубика, имя, оттенок поверх текстуры, рисунок обломков", "mat = {"]
    for n in ckit.MID[ckit.BASE:]:
        a, c, v = ckit.MAT[n]; T.append(f'{{ "{a}", {c[0]}, {c[1]}, {c[2]}, {v}, "{n}", {", ".join(str(round(q, 3)) for q in ckit.tint(n))}, "{ckit.DEBRIS.get(ckit.SKIN.get(n, ""), "metal")}" }},')
    T += ["},", "slot = { " + ", ".join(f'"{s}"' for s in ckit.SLOT[9:]) + " },", "-- ширина, высота, глубина, сколько вариантов", "size = {"] + [f"{n} = {{ {B[n].size[0]}, {B[n].size[1]}, {B[n].size[2]}, {B[n].n} }}," for n in K] + ["},", "-- плитки земли: высота проезжей части над низом", "flat = {"] + [f"{n} = {B[n].flat}," for n in K if hasattr(B[n], "flat")]
    T += ["},", "-- столбы и деревья: ствол для пуль (радиус, высота), прочность", "nat = {"] + [f'{n} = {{ r = {q["r"]}, h = {q["h"]}, hp = {q["hp"]}, mat = "{q["mat"]}", n = {B[n].n}, c = {q["c"]} }},' for n in K for q in [B[n].prop] if q] + ["},", "smoke = {"] + [f'["{n}_{i}"] = {{ {", ".join(str(round(q, 1)) for q in d["smoke"])} }},' for (n, i), d in sorted(L.items()) if d["smoke"]] + ["},", "where = {"] + [f'["{n}"] = {{ {", ".join(map(str, v))} }},' for n, v in index.items()] + ["},", "}"]
    open(ART + "/Index.luau", "w", encoding="utf-8", newline="\n").write("\n".join(T) + "\n")
    if not os.path.exists(ART + "/Hard.luau"): open(ART + "/Hard.luau", "w", encoding="utf-8", newline="\n").write("-- прочность построек города, считает tools/studio/cityhard.luau\nreturn {}\n")
    print(f"моделей {len(L)}, листов вдали {len(A.pages)}, данных {total // 1024} КБ, модулей {no - 1}")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); w, only = sys.argv[1], sys.argv[2:]
    if w in ("build", "both"): build(only)
    if w in ("pack", "both"): pack(only)
