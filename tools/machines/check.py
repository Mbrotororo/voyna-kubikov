"""Проверка собранного: куски из glb с картинками и кубики с пробоиной.
blender -b --factory-startup -P tools/machines/check.py -- btr btr80 [дыра x y z r]"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; FILE, KIND = A[0], A[1]; exec(compile(open(HERE + "/lib.py", encoding="utf-8").read(), "lib.py", "exec"), globals()); CELL = .357; TEX = OUT + "/up/"
PL = json.load(open(OUT + "/%s_parts.json" % FILE)); src = open(ROOT + "/src/shared/Machines/%s.data.luau" % FILE, encoding="utf-8").read(); i = src.index("\t%s = {" % KIND); src = src[i:]; src = src[:src.index("\n\t\t} },")]
bpy.ops.import_scene.gltf(filepath=OUT + "/%s.glb" % FILE); OB = {o.name: o for o in sc.objects if o.type == "MESH"}
SHEETS_ = re.search(r'sheets = \{ (.*?) \}', src).group(1).replace('"', "").split(", "); PARTS_ = re.findall(r'\{ name = "(\w+)", at = \{ (.*?) \}.*?nx = (\d+), ny = (\d+), nz = (\d+),\s+m = \{ (.*?) \},\n\s+v = "(.*?)",\s+l = "(.*?)"', src, re.S); EV = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-./:;"
def tex(n):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; pr = N["Principled BSDF"]; q = {}
    for s in "crn":
        if s != "c" and not os.path.exists(TEX + "%s_%s_%s.png" % (FILE, n, s)): continue
        f = TEX + "%s_%s_%s.png" % (FILE, n, s)
        if not os.path.exists(f): f = TEX + "%s_%s_%s_%s.png" % (FILE, n, KIND, s)
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); q[s] = t
        if s != "c": t.image.colorspace_settings.name = "Non-Color"
    L.new(q["c"].outputs[0], pr.inputs["Base Color"]); L.new(q["r"].outputs[0], pr.inputs["Roughness"]) if "r" in q else 0
    if "n" in q: nm = N.new("ShaderNodeNormalMap"); L.new(q["n"].outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], pr.inputs["Normal"])
    return m
G_ = {FILE + "_" + n: (p[0], int(c_)) for p in PARTS_ for n, c_ in re.findall(r'"(\w+)", (\d+)', p[5])}; hole = [float(q) for q in A[2:6]] if len(A) > 5 else None; gone = set(); _c = re.search(r"cell = ([\d.]+)", src); CELL = float(_c.group(1)) if _c else CELL
def grid(p):
    nx, ny, nz = map(int, p[2:5]); dec = lambda s: np.array([x for c, n in re.findall(r"(\D)(\d*)", s) for x in [EV.index(c)] * int(n or 1)]); return dec(p[6]).reshape(ny, nz, nx), dec(p[7]).reshape(ny, nz, nx), [float(q) for q in p[1].split(", ")]
CO = {1: None, 2: None, 3: None, 7: (36, 35, 34), 6: (76, 86, 54), 63: (74, 72, 68), 22: (66, 68, 72), 9: (60, 110, 130), 13: (38, 40, 36), 8: (104, 106, 110), 18: (20, 20, 22), 19: (112, 100, 70), 21: (220, 220, 214), 15: (236, 228, 200), 23: (226, 120, 24), 17: (168, 30, 22)}
cm = re.search(r"cam = \{ (.*?) \}, muz", src).group(1); cm = [tuple(float(x) for x in q.split(",")) for q in re.findall(r"\{ (.*?) \}", cm + " }")]; CO.update({i + k: c_ for i, c_ in enumerate(cm) for k in (1, 10)}); CO.update({4: (46, 44, 42), 5: (66, 62, 57), 14: (132, 92, 56), 20: (214, 164, 40)})
def cubes(g, v, at, pick, name):
    for m in np.unique(v[pick]):
        if m == 0: continue
        bm = bmesh.new()
        for y, z, x in np.argwhere(pick & (v == m)): bmesh.ops.create_cube(bm, size=.985 * CELL, matrix=M.Translation(B(at[0] + x + .5, at[1] + y + .5, at[2] + z + .5) * CELL))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); q = bpy.data.materials.new("v%d" % m); q.use_nodes = True; q.node_tree.nodes["Principled BSDF"].inputs[0].default_value = lin(CO.get(int(m), (255, 0, 255))); q.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .8; me.materials.append(q)
def open_(v): s = np.pad(v > 0, 1); return (v > 0) & ~(s[:-2, 1:-1, 1:-1] & s[2:, 1:-1, 1:-1] & s[1:-1, :-2, 1:-1] & s[1:-1, 2:, 1:-1] & s[1:-1, 1:-1, :-2] & s[1:-1, 1:-1, 2:])
for p in PARTS_:
    v, l, at = grid(p)
    if hole:
        Y, Z, X = np.indices(v.shape); d = np.sqrt((X + .5 + at[0] - hole[0]) ** 2 + (Y + .5 + at[1] - hole[1]) ** 2 + (Z + .5 + at[2] - hole[2]) ** 2); hit = set(np.unique(l[(d < hole[3] * 1.55 + 1.6) & (v > 0)]).tolist()); v = v.copy(); v[d < hole[3] * (.8 + .4 * np.random.rand(*v.shape))] = 0; gone |= {(p[0], c_) for c_ in hit}; cubes(p[1], v, at, open_(v) & np.isin(l, list(hit)), p[0]) if hit else None
    elif "vox" in A: cubes(p[1], v, at, open_(v), p[0])
for n, o in OB.items(): q = PL[n]; o.data.materials.clear(); o.data.materials.append(tex(q["sheet"])); o.hide_render = n not in G_ or "vox" in A or G_[n] in gone
if "vox" not in A:
    for g, a, s, ch in re.findall(r'\{ g = "(\w+)", at = \{ (.*?) \}, side = (-?\d).*?ch = (\d+) \}', src):
        if ("hull", int(ch)) in gone: continue
        o = OB["%s_%s_1" % (FILE, g)].copy(); sc.collection.objects.link(o); o.hide_render = False; o.rotation_mode = "XYZ"; o.matrix_world = M.Translation(B(*[float(x) for x in a.split(",")]) * CELL) @ M.Rotation(0 if s == "1" else pi, 4, "Z") @ M.Rotation(R.random() * 6, 4, "X")
FAR = float(A[A.index("far") + 1]) if "far" in A else 1; gpu(32); studio(); floor(); k = CELL * FAR; nm = "_chk_%s%s" % (KIND, "_v" if "vox" in A else "_h" if hole else ""); snap(nm, (-70 * k, 30 * k, -92 * k), (0, 11.5 * k, -3 * k), lens=52)
if hole: snap(nm + "2", ((hole[0] * 3.2) * k, (hole[1] + 14) * k, (hole[2] - 20) * k), tuple(q * k for q in hole[:3]), lens=42)
