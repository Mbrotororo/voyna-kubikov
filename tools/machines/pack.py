# Запекание и упаковка: листы краски, куски корпуса, кубическая копия, glb и чертёж для игры.
import time; T0 = time.time(); TEX = OUT + "/up"; os.makedirs(TEX, exist_ok=True); CELL = .357; say = lambda *a: print("%5.1f" % (time.time() - T0), *a, flush=True)
GR_ = globals().get("GRID", 1); MAPS = globals().get("MAPS", dict(r=1024, n=1024))          # GRID: сколько дециметров в кубике; MAPS: какие карты кроме цвета и какого размера
AX = dict(x=0, y=1, z=2); EV = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-./:;"          # знаки для записи кубиков
def grid_solid(me):
    """Доля кубика, занятая телом: 9 столбиков снизу вверх, вход и выход по нормалям."""
    vs = [v.co for v in me.vertices]; T = BVHTree.FromPolygons(vs, [list(p.vertices) for p in me.polygons]); P_ = np.array([U(v) for v in vs]) / GR_; lo = np.floor(P_.min(0)).astype(int); hi = np.ceil(P_.max(0)).astype(int); n = hi - lo; F = np.zeros(n, np.float32); up = V((0, 0, 1))
    for i in range(n[0]):
        for k in range(n[2]):
            for a in (.17, .5, .83):
                for d in (.17, .5, .83):
                    p = B((lo[0] + i + a + .003) * GR_, (lo[1] - 1) * GR_, (lo[2] + k + d + .002) * GR_); w_, y0 = 0, 0
                    for _ in range(90):
                        h, nr, _i, _d = T.ray_cast(p, up)
                        if h is None: break
                        s = -1 if nr.z > 0 else 1
                        if w_ > 0:
                            y1 = h.z / GR_ - lo[1]
                            for y in range(max(0, int(y0)), min(n[1], int(y1) + 1)): F[i, y, k] += max(0, min(y1, y + 1) - max(y0, y)) / 9
                        w_ += s; y0 = h.z / GR_ - lo[1]; p = h + up * .0015
    return lo, F
def text(a):
    a = a.ravel().tolist(); o = []; i = 0
    while i < len(a):
        j = i
        while j < len(a) and a[j] == a[i]: j += 1
        o.append(EV[a[i]] + (str(j - i) if j - i > 1 else "")); i = j
    return "".join(o)
SOL = {g: grid_solid(o.data) for g, o in O.items() if not GROUPS[g].get("wheel") and not GROUPS[g].get("on")}; say("кубики", {g: s[1].shape for g, s in SOL.items()})
hidden(O); say("лишнее убрано")
# куски: режем по плоскостям, номер куска записан на грани
CH, LAST = {}, {}
for g, o in sorted(O.items(), key=lambda q: (bool(GROUPS[q[0]].get("into")), bool(GROUPS[q[0]].get("on")))):
    Q = GROUPS[g]; cu = Q.get("cuts", {}); sh = Q.get("sheet", []); slice_(o, [(AX[a], v) for a, L in cu.items() for v in L] + [(2, v) for v in sh]); me = o.data; at = me.attributes.new("ch", "INT", "FACE"); ids = {}; val = []; own = Q.get("into") or g; n0 = LAST.get(own, 0)
    if Q.get("on"):                                       # надпись живёт вместе с куском, на котором нарисована
        h = O[Q["on"]].data; T = BVHTree.FromPolygons([v.co for v in h.vertices], [list(p.vertices) for p in h.polygons]); hc = h.attributes["ch"].data; val = [hc[T.find_nearest(p.center)[2]].value for p in me.polygons]
    else:
        for p in me.polygons: q = U(p.center); k = tuple(sum(q[AX[a]] > v for v in cu.get(a, [])) for a in "xyz") + (sum(q[2] > v for v in sh),); val.append(ids.setdefault(k, n0 + len(ids) + 1))
        LAST[own] = n0 + len(ids)
    at.data.foreach_set("value", val); gr = me.attributes.new("gr", "INT", "FACE"); gr.data.foreach_set("value", [list(O).index(g)] * len(val)); CH[g] = ids
MAIN = next((g for g in O if not any(GROUPS[g].get(k) for k in ("into", "on", "wheel", "up"))), None); WL = [LAST[MAIN] + 1 + i for i in range(len(globals().get("WHEELS", [])))]; assert max(WL + ([v for g, v in LAST.items() if not GROUPS[g].get("wheel")] or [0])) < len(EV), LAST
say("куски", {g: len(q) for g, q in CH.items()})
# листы
SH = {}
for g, o in list(O.items()):
    sh = GROUPS[g].get("sheet")
    if not sh: continue
    for i in range(len(sh) + 1):
        q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); lay = bm.faces.layers.int["ch"]; ok = {v for k, v in CH[g].items() if k[3] == i}; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] not in ok], context="FACES"); bm.to_mesh(q.data); bm.free(); SH["%s%d" % (g, i)] = (q, 1024)
for n, (L, px) in SHEETS.items():
    qs = []
    for g in L: q = O[g].copy(); q.data = O[g].data.copy(); sc.collection.objects.link(q); qs.append(q)
    bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in qs]; bpy.context.view_layer.objects.active = qs[0]
    if len(qs) > 1: bpy.ops.object.join()
    SH[n] = (bpy.context.view_layer.objects.active, px)
for n, (q, px) in SH.items():
    q.name = "sheet_" + n; bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); bpy.context.view_layer.objects.active = q; q.data.uv_layers.new(name="UVMap") if not q.data.uv_layers else None
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=rad(58), island_margin=0, area_weight=.2, scale_to_bounds=False); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, margin=.0025, margin_method="FRACTION", shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
    a = np.empty(len(q.data.loops) * 2, np.float32); q.data.uv_layers.active.data.foreach_get("uv", a); a = a.reshape(-1, 2); say("лист", n, tris(q), "uv", a.min(0).round(2), a.max(0).round(2))
gpu(8); sc.cycles.use_denoising = False
def bake(q, node, px, spp, kind="EMIT"):
    im = bpy.data.images.new("b", px, px, float_buffer=True); im.colorspace_settings.name = "Non-Color"; link(node); sc.cycles.samples = spp; sc.render.bake.margin = 6
    for m in MATS.values(): t = m.node_tree.nodes; t["IMG"].image = im; t.active = t["IMG"]
    bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.bake(type=kind); a = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(px, px, 4)[..., :3]
def save(name, a):
    px = a.shape[0]; im = bpy.data.images.new("o", px, px); im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones((px, px, 1))]).astype(np.float32).ravel()); im.filepath_raw = "%s/%s_%s.png" % (TEX, FILE, name); im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
for o in sc.objects: o.hide_render = True
def fam(n): return [k for k in KINDS if any(n == s or n.startswith(s) and n[len(s):].isdigit() for s in KINDS[k]["sheets"])]
BASE = {}
for n, (q, px) in SH.items():
    ks = fam(n); mates = [SH[m][0] for m in SH if m[:-1] == n[:-1] and m[-1].isdigit() and n[-1].isdigit() and m[:-1] in [k for k in GROUPS if GROUPS[k].get("sheet")]] or [q]
    for m in mates: m.hide_render = False                  # соседние куски корпуса дают тень в углах
    seen = []
    for k in ks:
        CAMO.update(KINDS[k]["camo"]); sig = str(KINDS[k]["camo"]) if n != "wheel" else ""
        if sig in seen: continue
        seen.append(sig); shade(); tag = n if len(ks) == 1 or n == "wheel" else "%s_%s" % (n, k)
        save(tag + "_c", np.clip(bake(q, "COL", px, 24), 0, 1) ** (1 / 2.2)); BASE[n, k] = bake(q, "BASE", 512, 2)
        if len(seen) == 1: [(save(n + "_r", np.clip(bake(q, "RGH", min(px, s_), 8), 0, 1)) if m_ == "r" else save(n + "_n", bake(q, "PR", min(px, s_), 16, "NORMAL"))) for m_, s_ in MAPS.items() if px > 512 or m_ == "r" and "n" in MAPS]
    for m in mates: m.hide_render = True
    say("запечено", n, ks)
# кубики: цвет и номер куска от ближайшей грани
NEAR = {}
def near(g):
    if g in NEAR: return NEAR[g]
    vs, fs, src = [], [], []; gi = list(O).index(g)
    for n, (q, px) in SH.items():
        me = q.data; gr = [d.value for d in me.attributes["gr"].data]; ch = [d.value for d in me.attributes["ch"].data]; uv = me.uv_layers.active.data; b0 = len(vs); vs += [v.co.copy() for v in me.vertices]
        for p in me.polygons:
            if gr[p.index] == gi: fs.append([b0 + i for i in p.vertices]); src.append((n, ch[p.index], me.materials[p.material_index].name, [tuple(uv[l].uv) for l in p.loop_indices], [vs[b0 + i] for i in p.vertices]))
    NEAR[g] = (BVHTree.FromPolygons(vs, fs), src); return NEAR[g]
def cells(main, k):
    gs = [main] + [g for g in O if GROUPS[g].get("into") == main]; lo = np.min([SOL[g][0] for g in gs], 0); hi = np.max([SOL[g][0] + SOL[g][1].shape for g in gs], 0); n = hi - lo; v = np.zeros(n, np.int32); l = np.zeros(n, np.int32); cam_ = np.array(KINDS[k]["camo"]["c"], float) / 255
    for g in gs:
        l0, F = SOL[g]; T, src = near(g); th = GROUPS[g].get("fill", .32)
        for x, y, z in np.argwhere(F > th):
            c0 = B((l0[0] + x + .5) * GR_, (l0[1] + y + .5) * GR_, (l0[2] + z + .5) * GR_); h, _, i, d = T.find_nearest(c0); sh, ch, mt, uv, co = src[i]; m = PAL[mt][5]
            if m == 0 or m == 10:
                w3 = [1 / ((h - q).length + .05) for q in co]; s = sum(w3); u_, v_ = sum(a * q[0] for a, q in zip(w3, uv)) / s, sum(a * q[1] for a, q in zip(w3, uv)) / s; im = BASE.get((sh, k)); im = im if im is not None else next(b_ for (s_, _k), b_ in BASE.items() if s_ == sh); px = im[min(511, int(v_ * 512)), min(511, int(u_ * 512))] ** (1 / 2.2); m = m + int(((cam_ - px) ** 2).sum(1).argmin()) + (0 if m else 1)
            q = tuple(l0 - lo + (x, y, z)); v[q] = m; l[q] = ch
    if main == MAIN:
        for wl, q in zip(WL, globals().get("WHEELS", [])):
            cx, cy, cz = q["at"]
            for x in range(n[0]):
                if abs(lo[0] + x + .5 - cx) > q["w"]: continue
                for y in range(n[1]):
                    for z in range(n[2]):
                        r2 = math.hypot(lo[1] + y + .5 - cy, lo[2] + z + .5 - cz)
                        if r2 <= q["r"] and v[x, y, z] not in (4, 5): v[x, y, z] = 7 if r2 > q["rim"] else 6; l[x, y, z] = wl
    s = np.pad(v > 0, 1); inner = s[:-2, 1:-1, 1:-1] & s[2:, 1:-1, 1:-1] & s[1:-1, :-2, 1:-1] & s[1:-1, 2:, 1:-1] & s[1:-1, 1:-1, :-2] & s[1:-1, 1:-1, 2:]; v[inner] = 63; w_ = np.argwhere(v > 0); a, e = w_.min(0), w_.max(0) + 1; v, l = v[a[0]:e[0], a[1]:e[1], a[2]:e[2]], l[a[0]:e[0], a[1]:e[1], a[2]:e[2]]
    return [int(q) for q in lo + a], v.transpose(1, 2, 0), l.transpose(1, 2, 0)          # порядок как в игре: x, потом z, потом y
VX = {}
for k, K in KINDS.items():
    for role, g in K["parts"].items():
        VX[g, k] = cells(g, k); say("кубики", k, g, VX[g, k][1].shape, int((VX[g, k][1] > 0).sum()))
# куски в glb и список мест
PL = {}; bpy.ops.object.select_all(action="DESELECT"); names = list(O)
for n, (q, px) in SH.items():
    me = q.data; gr = np.array([d.value for d in me.attributes["gr"].data]); ch = np.array([d.value for d in me.attributes["ch"].data])
    for gi, c_ in sorted(set(zip(gr.tolist(), ch.tolist()))):
        o = q.copy(); o.data = me.copy(); sc.collection.objects.link(o); o.name = o.data.name = "%s_%s_%d" % (FILE, names[gi].replace("_", ""), c_); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero((gr != gi) | (ch != c_))[0]], context="FACES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(o.data); bm.free(); o.data.transform(M.Scale(CELL, 4)); P_ = np.array([U(v.co) for v in o.data.vertices]); a, e = P_.min(0), P_.max(0)
        [o.data.attributes.remove(o.data.attributes[x]) for x in ("ch", "gr")]; o.data.materials.clear(); PL[o.name] = dict(g=names[gi], ch=c_, sheet=n, at=[round(float(x), 4) for x in (a + e) / 2], size=[round(float(x), 4) for x in e - a], tris=tris(o)); o.hide_render = False; o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT + "/%s.glb" % FILE, export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE", export_apply=False, export_tangents=False)
json.dump(PL, open(OUT + "/%s_parts.json" % FILE, "w"), indent=0); say("glb", len(PL), "кусков", sum(p["tris"] for p in PL.values()), "треугольников, самый большой", max(p["tris"] for p in PL.values()))
# чертёж для игры
lua = lambda t: "{ %s }" % ", ".join("%g" % round(x, 3) for x in t); L = ["-- Собрано tools/machines/pack.py из модели %s.py. Руками не править." % FILE, "return {"]
for k, K in KINDS.items():
    L.append("\t%s = { cell = %g, rotors = { %s }, arms = { %s }, cam = { %s }, muzzle = %s, sheets = { %s }," % (k, CELL * GR_, ", ".join('{ g = "%s", at = %s, axis = "%s", cant = %g }' % (q["g"], lua([x / GR_ for x in q["at"]]), q["axis"], q.get("cant", 0)) for q in globals().get("ROTORS", [])), ", ".join('{ "%s", %s, %g }' % (q["g"][4:], ", ".join("%g" % round(x * CELL, 3) for x in q["at"]), q.get("roll", 0)) for q in PLACE), ", ".join(lua(c_) for c_ in K["camo"]["c"]), lua([x / GR_ for x in K["muzzle"]]), ", ".join('"%s"' % s for s in K["sheets"]))); L.append("\t\twheels = { %s }," % ", ".join("{ g = \"%s\", at = %s, side = %d%s, r = %g, ch = %d }" % (q.get("g", "wheel"), lua(q["at"]), q["side"], ", steer = true" if q.get("steer") else "", q["r"], WL[i]) for i, q in enumerate(globals().get("WHEELS", [])))); L.append("\t\tparts = {")
    for role, g in K["parts"].items():
        at, v, l = VX[g, k]; ms = [(n_, q) for n_, q in PL.items() if q["g"] == g or GROUPS[q["g"]].get("into") == g or GROUPS[q["g"]].get("on") == g and q["g"] in K.get("extra", [])]
        L.append('\t\t\t{ name = "%s", at = %s, pivot = %s%s, nx = %d, ny = %d, nz = %d,\n\t\t\t\tm = { %s },\n\t\t\t\tv = "%s",\n\t\t\t\tl = "%s" },' % (role, lua(at), lua([x / GR_ for x in GROUPS[g]["pivot"]]), ', parent = "%s"' % GROUPS[g]["up"] if GROUPS[g].get("up") else "", v.shape[2], v.shape[0], v.shape[1], ", ".join('{ "%s", %d, %s }' % (n_.split("_", 1)[1], q["ch"], ", ".join("%g" % x for x in q["at"])) for n_, q in ms), text(v), text(l)))
    L.append("\t\t} },")
L += ['\t%s = { "%s", %s },' % (q["g"][4:], n_.split("_", 1)[1], ", ".join("%g" % x for x in q["at"])) for n_, q in PL.items() if q["g"].startswith("arm_")]; L.append("}"); open(ROOT + "/src/shared/Machines/%s.data.luau" % FILE, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); say("готово")
