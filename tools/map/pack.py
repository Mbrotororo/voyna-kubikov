"""_out/*.bin и картинки -> src/shared/Art/*.luau (сжатые данные). blender --python-expr не нужен: запускать питоном Blender или с модулем zstandard."""
import glob, os, base64, struct, sys, json
try: import zstandard as z; C = lambda b: z.ZstdCompressor(level=19).compress(b)
except ImportError:
    from compression import zstd as z; C = lambda b: z.compress(b, 19)
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, "..", "..", "src", "shared", "Art"); os.makedirs(ART, exist_ok=True)
for f in glob.glob(ART + "/*.luau"): os.remove(f)
items = [(os.path.basename(f)[:-4], open(f, "rb").read()) for f in sorted(glob.glob(HERE + "/_out/*.bin"))]
import numpy as np, bpy
def picture(n, soft=False):
    """картинка: яркость 6 бит на точку, цвет вчетверо реже, прозрачность одним битом (soft: 4 бита, для дыма). Глазом не отличить, а места втрое меньше"""
    im = bpy.data.images.load(HERE + f"/{n}.png"); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1] * 255; al = a[..., 3] > (6 if soft else 110); c = a[..., :3]; y = c @ np.array([.299, .587, .114], np.float32)
    D = lambda q: q.reshape(h // 4, 4, w // 4, 4).mean((1, 3)); g = al + 1e-3; cb, cr = [D((c[..., i] - y) * g) / D(g) for i in (2, 0)]
    Y = np.clip(np.round(y / 4), 0, 63).astype(np.int16); Y[~al] = 0; d = np.diff(Y, axis=1, prepend=0); d = (d & 63).astype(np.uint8); q = lambda v: np.clip(np.round(v / 2) + 128, 0, 255).astype(np.uint8).tobytes()
    if soft: s = np.clip(np.round(a[..., 3] / 17), 0, 15).astype(np.uint8); return struct.pack("<HHB", w, h, 2) + d.tobytes() + q(cb) + q(cr) + (s[:, ::2] | s[:, 1::2] << 4).tobytes()
    return struct.pack("<HHB", w, h, int(not al.all())) + d.tobytes() + q(cb) + q(cr) + (b"" if al.all() else np.packbits(al, bitorder="little").tobytes())
for n in ("leaves", "far", "tex0", "tex1", "tex2", "tex3", "road_forest", "road_winter", "road_desert"): items.append(("img_" + n, picture(n)))
items.append(("img_puff", picture("puff", True)))
LIM = 185000; part, size, no, index = [], 0, 1, {}
def flush():
    global part, size, no
    if part: open(f"{ART}/A{no}.luau", "w", encoding="utf-8", newline="\n").write("-- Собрано tools/map/pack.py из моделей Blender, руками не править\nreturn {\n" + "".join(part) + "}\n"); no += 1; part, size = [], 0
for n, b in items:
    s = base64.b64encode(C(b)).decode(); ch = [s[i:i + LIM - 200] for i in range(0, len(s), LIM - 200)]
    for i, c in enumerate(ch):
        if size + len(c) > LIM: flush()
        part.append(f'["{n}{"" if i == 0 else "+" + str(i)}"] = "{c}",\n'); size += len(c) + 40; index.setdefault(n, []).append(no)
    print(n, len(b), "->", len(s))
flush(); sys.path.insert(0, HERE); import kit, houses, things, nature
def true(n, c): return tuple(round(a * b) for a, b in zip(kit.STRIP[kit.SKIN[n]][3], kit.tint(n))) if n in kit.SKIN else c  # цвет кубика такой же, как у стены с текстурой
L = ["-- Собрано tools/map/pack.py, руками не править", "return {", "-- материалы: Roblox, цвет, номер кубика, имя, оттенок поверх текстуры", "mat = {"] + [f'{{ "{a}", {c[0]}, {c[1]}, {c[2]}, {v}, "{n}", {", ".join(str(round(q, 3)) for q in kit.tint(n))} }},' for n, (a, c, v) in ((n, (a, true(n, c), v)) for n, (a, c, v) in kit.MAT.items())]
L += ["},", "-- ширина, высота, глубина, сколько вариантов", "size = {"] + [f'{n.strip("_")} = {{ {g.size[0]}, {g.size[1]}, {g.size[2]}, {g.n} }},' for n, g in houses.BLD.items()]
L += ["},", "-- растения: ствол для пуль (радиус, высота), прочность", "nat = {"] + [f'{n} = {{ r = {q["r"]}, h = {q["h"]}, hp = {q["hp"]}, mat = "{q["mat"]}", n = {q["n"]}, c = {q["c"]} }},' for n, q in nature.NAT.items()]
L += ["},", "-- откуда у дома идёт дым", "smoke = {"] + [f'["{os.path.basename(f)[:-4]}"] = {{ {open(f).read()} }},' for f in sorted(glob.glob(HERE + "/_out/*.txt"))]
L += ["},", "-- в каких модулях лежит", "where = {"] + [f'["{n}"] = {{ {", ".join(map(str, v))} }},' for n, v in index.items()] + ["},", "}"]
open(ART + "/Index.luau", "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("ВСЕГО", sum(os.path.getsize(f) for f in glob.glob(ART + "/*.luau")) // 1024, "КБ, модулей", no)
