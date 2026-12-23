# Каналы от входа к вентилятору для самолёта FILE. blender -b … build.py -- su27 jets
# Пишет art/jets/FILE.glb (канал и куски корпуса, из которых вырезана глухая стенка) и art/jets/FILE.json (где стоят вентиляторы и турбины).
import json; CELL = .357; JD = ROOT + "/art/jets"; os.makedirs(JD, exist_ok=True)
CFG = {"f4": 4.7, "mig23": 4.4, "mig27": 4.4, "su24": 5.8, "su25": 3.2, "mig25": 3.8, "mig31": 4.4, "mig29": 4.5, "mig35": 4.5, "su57": 4.9, "tu160": 8.3, "m3": 8.0, "sr71": 7.0, "mig21": 4.3, "su17": 5.7, "b2": 4.5}   # радиус вентилятора, дм
rf = CFG.get(FILE, 5.4); two = FILE == "b2"; spin = FILE in ("tu160", "m3", "b2", "sr71"); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); fans = []
def cyl(z, st): a = np.array(st, float); return [float(np.interp(z, a[:, 0], a[:, i])) for i in range(1, 6)]
IN = {"mig25": 6.68, "mig31": 7.28}.get(FILE, 0)                                          # бок фюзеляжа служит внутренней стенкой входа
for D_ in DUCTS:
    D_["ring0"] = D_["ring"]
    if IN: D_["ring"] = [(D_["s"] * max(abs(q[0]), IN), q[1], q[2]) for q in D_["ring"]]
    R0 = D_["ring"]; m = len(R0); s = D_["s"]; zr = max(q[2] for q in R0); zf_ = zr + rf * (1.5 if spin and not two else 1.75 if not two else 2.2); x, cy, hw, ht, hb = cyl(zf_, D_["st"]); cx0, cy0 = sum(q[0] for q in R0) / m, sum(q[1] for q in R0) / m
    if abs(x) < .01: cx = 0
    else: cx = s * min(x, x + hw - rf - .45); cx = s * max(abs(cx), IN + rf + .06) if IN else cx                                            # узкий вход: канал уходит к середине корпуса
    cy += (ht - hb) / 2; cy = cy if ht + hb > 2 * rf + 1 else cy
    end = [(cx + math.cos(a) * rf * .996, cy + math.sin(a) * rf * .996) for a in [2 * pi * (i + .5) / m for i in range(m)]]
    if two: end = [(cx0 + (q[0] - cx0) * .98, cy0 + (q[1] - cy0) * .98 - .6) for q in R0]
    N = 7; rows = []; per = sum(math.dist(R0[i][:2], R0[(i + 1) % m][:2]) for i in range(m)); rep = max(2, round(per / 16)); dn = max(1.5, (zf_ - zr) / 9)
    for k in range(N + 1):
        t = k / N; e = t * t * (3 - 2 * t); row = []
        for i in range(m): X, Y, Z = R0[i]; sx, sy = X, Y; z0 = Z + .01; row.append(bm.verts.new(B(sx + (end[i][0] - sx) * e, sy + (end[i][1] - sy) * e, z0 + (zf_ - rf / 5 * (.7 if spin else 1.56) * (not two) - z0) * t)))
        rows.append(row)
    for k in range(N):
        for i in range(m):
            j = (i + 1) % m; f = bm.faces.new((rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i])); c_ = f.calc_center_median(); f.normal_update(); mid = B(cx0 + (cx - cx0) * k / N, cy0 + (cy - cy0) * k / N, 0); inw = V((mid.x - c_.x, 0, mid.z - c_.z))
            for l, (a, d) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))): l[uv].uv = (a / m * rep, 1 - d / N)
            if f.normal.dot(inw) < 0: f.normal_flip()
            f.smooth = True
    if two:
        f = bm.faces.new(rows[-1]); f.normal_update(); [l[uv].__setattr__("uv", (.5, .02)) for l in f.loops]
        if f.normal.dot(B(0, 0, -1)) < 0: f.normal_flip()
        fans += [(cx0 + q * 5.3, cy0 - .6, zf_ - .6, rf) for q in (-1, 1)]
    else: fans.append((cx, cy, zf_, rf))
me = bpy.data.meshes.new("duct"); bm.to_mesh(me); bm.free(); duct = bpy.data.objects.new("jet_duct%s_1" % FILE, me); sc.collection.objects.link(duct); me.transform(M.Scale(CELL, 4)); print("КАНАЛ", FILE, tris(duct), "вентиляторы", [[round(v, 1) for v in q] for q in fans])
# куски корпуса: вырезать глухую стенку, которая закрывает канал
for o in list(O.values()): o.hide_render = True
old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=OUT + "/%s.glb" % FILE); PL = json.load(open(OUT + "/%s_parts.json" % FILE)); new = [o for o in sc.objects if o not in old and o.type == "MESH"]; ch = []
def inside(x, y, P_):
    c_ = False; n = len(P_)
    for i in range(n):
        (x0, y0), (x1, y1) = P_[i][:2], P_[i - 1][:2]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c_ = not c_
    return c_
CUT = []                                                                            # что вынуть целиком: (точки контура, ось, от, до)
for D_ in DUCTS:
    if D_.get("plug"): P_ = [B(*p) for p in D_["ring"]]; zc = sum(p[2] for p in D_["ring"]) / len(P_); CUT.append((P_, B(0, 0, 1), min(p[2] for p in D_["ring"]) - zc + .1, 12))
for a, X, r0, l_, r1 in NOZ:
    ci = lambda r: [B(*a) + B(math.cos(t), math.sin(t), 0) * r for t in [2 * pi * i / 20 for i in range(20)]]
    CUT += [(ci(r0 * .765), B(*X).normalized(), -9, l_ * .4), (ci(min(r0 * .74, r1 * .86)), B(*X).normalized(), l_ * .39, l_ * .98)]
def carve(bm):
    """Вынуть из корпуса всё, что попало внутрь сопла или канала: режем грани по контуру и убираем внутренние."""
    n = 0
    for P_, X, t0, t1 in CUT:
        C_ = sum(P_, V()) / len(P_); m = len(P_); PLN = [(C_ + X * t0, -X), (C_ + X * t1, X)]
        for i in range(m): no = (P_[(i + 1) % m] - P_[i]).cross(X).normalized(); no = no if no.dot(P_[i] - C_) > 0 else -no; PLN.append((P_[i], no))
        F = [f for f in bm.faces if not any(all((v.co - c_).dot(q) > -.003 for v in f.verts) for c_, q in PLN)]
        if not F: continue
        for c_, q in PLN: F = [f for f in F if f.is_valid]; r = bmesh.ops.bisect_plane(bm, geom=list({x for f in F for x in [f, *f.edges, *f.verts]}), plane_co=c_, plane_no=q, dist=.002); F = [x for x in r["geom"] if isinstance(x, bmesh.types.BMFace)]
        D = [f for f in F if f.is_valid and all((f.calc_center_median() - c_).dot(q) < .001 for c_, q in PLN)]; n += len(D); bmesh.ops.delete(bm, geom=D, context="FACES")
    return n
for o in new:
    nm = o.name.split(".")[0]
    if nm not in PL or PL[nm]["g"] != "hull": continue
    bm = bmesh.new(); bm.from_mesh(o.data); dead = []; W_ = o.matrix_world
    for f in bm.faces:
        q = W_ @ f.calc_center_median() / CELL; x, y, z = U(q); nz = abs((W_.to_3x3() @ f.normal).normalized().dot(B(0, 0, 1)))
        for D_ in DUCTS:
            if D_.get("plug"): continue
            R0 = D_["ring0"]
            k_ = .78 if D_.get("plug") else .985
            if abs(D_["st"][0][1]) > .01 and x * D_["s"] < -.5 or not inside(x, y, R0) or not all(inside(*[a * k_ + b_ * (1 - k_) for a, b_ in zip(U(W_ @ v.co / CELL)[:2], (sum(p[0] for p in R0) / len(R0), sum(p[1] for p in R0) / len(R0)))], R0) for v in f.verts): continue
            zn = min(R0, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2); zz = np.average([p[2] for p in R0], weights=[1 / ((p[0] - x) ** 2 + (p[1] - y) ** 2 + .05) for p in R0]); lo, hi = min(p[2] for p in R0), max(p[2] for p in R0)
            ok = nz > .3 and (z > lo - .4 and z < hi + D_["deep"] + 2 if D_.get("plug") else z > lo + D_["deep"] - .6 and z < hi + D_["deep"] + .8 and nz > .45)
            if ok: dead.append(f); break
    n = 0
    if dead: n = len(dead); bmesh.ops.delete(bm, geom=dead, context="FACES")
    T_ = M.Scale(1 / CELL, 4) @ W_; bm.transform(T_); k = carve(bm); bm.transform(T_.inverted())
    if n or k: bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(o.data); ch.append(o); print("  вырезано", nm, n, "и", k)
    bm.free()
J = dict(fans=[[round(v * CELL, 4) for v in q] for q in fans], spin=spin, turbs=[[round((a[i] + V(X).normalized()[i] * (l_ * .4 + .1 - 4.1 * r0 * .16)) * CELL, 4) for i in range(3)] + [round(r0 * .8 * CELL, 4), round(X[1], 4)] for a, X, r0, l_, r1 in NOZ]); P_ = np.array([U(v.co) for v in duct.data.vertices]); a, e = P_.min(0), P_.max(0); J["duct"] = dict(at=[round(float(v), 4) for v in (a + e) / 2], size=[round(float(v), 4) for v in e - a], tris=tris(duct))
J["pieces"] = {o.name.split(".")[0]: PL[o.name.split(".")[0]] for o in ch}
for o in ch: P_ = np.array([U(o.matrix_world @ v.co) for p in o.data.polygons for v in [o.data.vertices[i] for i in p.vertices]]); a, e = P_.min(0), P_.max(0); q = J["pieces"][o.name.split(".")[0]] = dict(PL[o.name.split(".")[0]]); d = max(abs(float(x) - y) for x, y in zip((a + e) / 2, q["at"])); q["at"], q["size"] = [round(float(v), 4) for v in (a + e) / 2], [round(float(v), 4) for v in e - a]; print("  место сдвинулось", round(d, 4))
json.dump(J, open(JD + "/%s.json" % FILE, "w"), indent=0)
if "look" in A:                                                                     # снимок спереди и сзади: корпус как в игре, канал серый
    for o in new: o.hide_render = False
    m_ = lambda n, c_: (lambda q: (q.__setattr__("use_nodes", True), q.node_tree.nodes["Principled BSDF"].inputs["Base Color"].__setattr__("default_value", c_), q)[2])(bpy.data.materials.new(n)); H, K, Fm = m_("H", (.35, .42, .3, 1)), m_("K", (.5, .5, .52, 1)), m_("F", (.8, .3, .1, 1))
    for q in (H, K, Fm): q.use_backface_culling = True; nt = q.node_tree; geo = nt.nodes.new("ShaderNodeNewGeometry"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes["Material Output"]; nt.links.new(geo.outputs["Backfacing"], mx.inputs[0]); nt.links.new(nt.nodes["Principled BSDF"].outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    for o in new: o.data.materials.clear(); o.data.materials.append(H)
    duct.data.materials.append(K)
    ex = set(sc.objects); bpy.ops.import_scene.gltf(filepath=OUT + "/jet.glb"); JP = {o.name.split(".")[0]: o for o in sc.objects if o not in ex and o.type == "MESH"}; sheet = lambda n: json.load(open(OUT + "/jet_parts.json"))["jet_arm" + n + "_1"]["sheet"]
    def put(n, x, y, z, r, tilt=0):
        o = JP["jet_arm" + n + "_1"].copy(); sc.collection.objects.link(o); w0 = o.matrix_world.copy(); o.matrix_world = M.Translation(B(x, y, z)) @ M.Rotation(math.atan(tilt), 4, "X") @ M.Scale(r / (5 * CELL), 4) @ w0; o.hide_render = False; q = m_(n, (1, 1, 1, 1)); nt = q.node_tree; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(OUT + "/up/jet_%s_c.png" % sheet(n), check_existing=True); nt.links.new(im.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(q)
    for o in JP.values(): o.hide_render = True
    im = K.node_tree.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(OUT + "/up/jet_duct_c.png"); K.node_tree.links.new(im.outputs[0], K.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for x, y, z, r in J["fans"]: [put(n, x, y, z, r) for n in ("fan", "case", "spin" if spin else "igv")]
    for x, y, z, r, t in J["turbs"]: put("turb", x, y, z, r, t)
    gpu(24); studio(); xs = [abs(q[0]) for q in J["fans"]]; zz = min(p[2] for D_ in DUCTS for p in D_["ring"]) * CELL; cy = J["fans"][0][1]; r = J["fans"][0][3]; x0 = max(q[0] for q in J["fans"])
    snap("../jets/%s_a" % FILE, (x0 + r * 2.2, cy + r * .8, zz - r * 8.5), (x0, cy, zz + r), 640, 480, lens=70)
    if J["turbs"]: x, y, z, r, t = J["turbs"][-1]; snap("../jets/%s_b" % FILE, (x + r * (.4 if FILE == "f4" else 2.4), y + r * 1.6, z + r * 11), (x, y, z + r), 640, 480, lens=70)
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ch + [duct]]; [o.data.materials.clear() for o in ch + [duct]]
bpy.ops.export_scene.gltf(filepath=JD + "/%s.glb" % FILE, export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE", export_apply=False, export_tangents=False)
