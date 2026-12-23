# Вернуть обшивку, которую чистка hidden() выбросила по ошибке (узкие желоба). blender -b … build.py -- su27 patch
# Пишет art/jets/patch/FILE.glb (исправленные куски с прежними именами) и FILE.json (их место и размер).
import json; from mathutils import interpolate; CELL = .357; PD = ROOT + "/art/jets/patch"; os.makedirs(PD, exist_ok=True); STEP = 2
hull = O["hull"]; Q = GROUPS["hull"]; cu = Q.get("cuts", {}); sh = sorted({min(cu["z"], key=lambda v: abs(v - s)) for s in Q["sheet"]}) if PLACE else Q["sheet"]; AX = dict(x=0, y=1, z=2)
cell = lambda q: tuple(sum(q[AX[a]] > v for v in cu.get(a, [])) for a in "xyz") + (sum(q[2] > v for v in sh),)
def load(f):
    old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=f); return {o.name.split(".")[0]: o for o in sc.objects if o not in old and o.type == "MESH"}
G = load(OUT + "/%s.glb" % FILE); J = load(ROOT + "/art/jets/%s.glb" % FILE) if os.path.exists(ROOT + "/art/jets/%s.glb" % FILE) else {}; bpy.context.view_layer.update()
def soup(L):
    v, f, s = [], [], []
    for o in L:
        o.data.calc_loop_triangles(); n = len(v); W_ = M.Scale(1 / CELL, 4) @ o.matrix_world; v += [W_ @ q.co for q in o.data.vertices]
        for t in o.data.loop_triangles: f.append([n + i for i in t.vertices]); s.append((o, t.index))
    return v, f, s
full = list(G.values()) + [o for n, o in J.items() if n not in G]; Fv, Ff, Fs = soup(full); T0_ = BVHTree.FromPolygons(Fv, Ff, all_triangles=True)               # что в игре есть (до вырезки сопел)
now = {**{n: o for n, o in G.items()}, **J}; Hn = {n: o for n, o in now.items() if n.startswith(FILE + "_hull_")}; Nv, Nf, Ns = soup(Hn.values()); TN = BVHTree.FromPolygons(Nv, Nf, all_triangles=True)
hb = bmesh.new(); hb.from_mesh(hull.data); hb.faces.ensure_lookup_table(); src = hull.data; cn = [q.vector.copy() for q in src.corner_normals]
Av = [v.co.copy() for v in src.vertices] + Fv; Af = [list(p.vertices) for p in src.polygons] + [[len(src.vertices) + i for i in f] for f in Ff]; TA = BVHTree.FromPolygons(Av, Af)   # всё, что может заслонить
def have(c_, n_):
    for h, nn, i, d in T0_.find_nearest_range(c_, .06):
        if nn.dot(n_) > .9: return True
    return False
lost = [f for f in hb.faces if f.calc_area() > .02 and not have(f.calc_center_median(), f.normal)]
NZ = [(B(*a), B(*X).normalized(), r0, l_) for a, X, r0, l_, r1 in NOZ]; DD = dirs(240)
def seen(p, n_):
    q = p + n_ * .03
    for a, X, r0, l_ in NZ:                                                         # внутри сопла стоит своя турбина
        t = (p - a).dot(X)
        if -14 < t < l_ + 1 and (p - a - X * t).length < r0 * .82: return False
    k = 0
    for d in DD:
        if d.dot(n_) > .06 and TA.ray_cast(q, d, 500)[0] is None:
            k += 1
            if k > 1: return True
    return False
keep = []
for f in lost:
    c_ = f.calc_center_median(); L_ = [v.co for v in f.verts]; pts = [c_]; per = max((v - c_).length for v in L_); n = min(8, int(per / 1.5) + 1)
    pts += [c_.lerp(v, (k + .5) / n) for v in L_ for k in range(n)] + [c_.lerp((L_[i] + L_[i - 1]) / 2, (k + .5) / n) for i in range(len(L_)) for k in range(n)]
    if any(seen(p, f.normal) for p in pts): keep.append(f.index)
print("ПОТЕРЯНО", FILE, len(lost), "видно из них", len(keep), "площадь", round(sum(hb.faces[i].calc_area() for i in keep) * CELL * CELL, 2))
if not keep: json.dump({}, open(PD + "/%s.json" % FILE, "w")); sys.exit()
# отдельная сетка: грани с номером исходной, режем мельче и по границам кусков
bm = bmesh.new(); fid = bm.faces.layers.int.new("fid")
for i in keep: p = src.polygons[i]; f = bm.faces.new([bm.verts.new(src.vertices[v].co) for v in p.vertices]); f[fid] = i
for ax, L_ in [(AX[a], L_) for a, L_ in cu.items()] + [(2, sh)]:
    for v in L_: co = [0, 0, 0]; co[ax] = v; no = [0, 0, 0]; no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=B(*co), plane_no=B(*no), dist=.002)
bmesh.ops.triangulate(bm, faces=bm.faces)
for _ in range(7):
    E_l = [e for e in bm.edges if e.calc_length() > STEP * 1.5]
    if not E_l: break
    bmesh.ops.subdivide_edges(bm, edges=E_l, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
PLJ = json.load(open(OUT + "/%s_parts.json" % FILE)); img = {}
def pix(sheet, uv):
    if sheet not in img: im = bpy.data.images.load(OUT + "/up/%s_%s_c.png" % (FILE, sheet), check_existing=True); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); img[sheet] = a.reshape(im.size[1], im.size[0], 4)
    a = img[sheet]; return a[min(a.shape[0] - 1, max(0, int(uv[1] * a.shape[0]))), min(a.shape[1] - 1, max(0, int(uv[0] * a.shape[1]))), :3]
where = {}
for n, o in Hn.items(): c_ = sum(((M.Scale(1 / CELL, 4) @ o.matrix_world) @ p.center for p in o.data.polygons), V()) / len(o.data.polygons); where.setdefault(cell(U(c_)), n)
SM = {}                                                                            # образцы краски: по каждому треугольнику куска цвет и место на листе
for i in range(len(Nf)):
    o, t = Ns[i]; nm = o.name.split(".")[0]; tr = o.data.loop_triangles[t]; uv = o.data.uv_layers.active.data; q = sum((uv[l].uv for l in tr.loops), V((0, 0))) / 3; SM[i] = (float(sum(pix(PLJ[nm]["sheet"], q))), tuple(q), nm, sum((Nv[k] for k in Nf[i]), V()) / 3, tr.area)
MED = {}
for nm in Hn:
    L_ = sorted((v[0], v[4]) for v in SM.values() if v[2] == nm); tot = sum(a for _, a in L_); k = 0
    for c_, a in L_:
        k += a
        if k >= tot / 2: MED[nm] = c_; break
out = {}
for f in bm.faces:
    c_ = f.calc_center_median(); n_ = f.normal; nm = where.get(cell(U(c_)))
    if not nm: continue
    L_ = []
    for r, dn, lo_ in ((2, .3, .8), (5, .3, .8), (10, .0, .8), (30, -2, .75), (30, -2, 0)):          # сначала рядом и той же стороны; тёмные места (люки, стыки, тени) не берём
        L_ = [(d, i) for h, nn, i, d in TN.find_nearest_range(c_, r) if SM[i][2] == nm and nn.dot(n_) > dn and SM[i][0] > MED[nm] * lo_]
        if len(L_) > 3: break
    if not L_: continue
    L_.sort(); C_ = sorted(SM[i][:2] for d, i in L_[:9]); out.setdefault(nm, []).append((f, C_[len(C_) // 2][1]))
res = {}
for nm, L_ in out.items():
    o = now[nm]; W_ = (M.Scale(1 / CELL, 4) @ o.matrix_world).inverted(); vs, fs, uv, nr = [], [], [], []
    for f, q in L_:
        p = src.polygons[f[fid]]; co = [src.vertices[v].co for v in p.vertices]; fs.append([len(vs) + k for k in range(3)])
        for v in f.verts: vs.append(W_ @ v.co); uv.append(q); w_ = interpolate.poly_3d_calc(co, v.co); nr.append((W_.to_3x3() @ sum((cn[l] * a for a, l in zip(w_, p.loop_indices)), V())).normalized())
    me = bpy.data.meshes.new("p"); me.from_pydata(vs, [], fs); lay = me.uv_layers.new(name=o.data.uv_layers.active.name); [d.__setattr__("uv", q) for d, q in zip(lay.data, uv)]; [p.__setattr__("use_smooth", True) for p in me.polygons]; me.normals_split_custom_set(nr); me.update()
    q = bpy.data.objects.new("p", me); sc.collection.objects.link(q); q.matrix_world = o.matrix_world; bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.materials.clear(); bpy.ops.object.join(); o.name = o.data.name = "tmp"
    res[nm] = o
bpy.context.view_layer.update(); R_ = {}
for o in list(sc.objects):
    if o not in res.values(): o.name = "old_" + o.name
for nm, o in res.items():
    o.name = nm; o.data.name = nm; P_ = np.array([U(o.matrix_world @ v.co) for v in o.data.vertices]); a, e = P_.min(0), P_.max(0); R_[nm] = dict(PLJ[nm], at=[round(float(x), 4) for x in (a + e) / 2], size=[round(float(x), 4) for x in e - a], tris=tris(o)); print("  кусок", nm, "добавлено", len(out[nm]), "стало", tris(o))
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in res.values()]
bpy.ops.export_scene.gltf(filepath=PD + "/%s.glb" % FILE, export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE", export_apply=False, export_tangents=False); json.dump(R_, open(PD + "/%s.json" % FILE, "w"), indent=0); print("ГОТОВО", FILE, len(R_))
