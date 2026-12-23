"""Объёмная даль для меню: холмы, горы и лес из tools/base/view.py моделями, краска и закатный свет запечены.
blender -b --factory-startup -P tools/base/hills.py -- all|near|mid|far|wood   ->  art/hills/*.png, art/hills/<часть>.glb, <часть>.json
Оси и место как у ангара: середина круга в нуле, ворота смотрят в −z. Дальние слои сжаты к глазу, поэтому вид тот же, а весь мир короче."""
import os, sys, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); A = sys.argv[sys.argv.index("--") + 1:]; OUTH = ROOT + "/art/hills"; os.makedirs(OUTH, exist_ok=True)
src = open(HERE + "/view.py", encoding="utf-8").read(); __file__ = HERE + "/view.py"
head = src[:src.index("with bpy.data.libraries.load")]; exec(compile(head, "view_head", "exec"))
def cut(a, b): return src[src.index(a):src.index(b)]
exec(compile(cut("def mt(", "def slab("), "mt", "exec"))
# деревья легче, чем для снимка: их больше тысячи
TREE = cut("def fir(seed)", "for i in range(1500)").replace("subdivisions=3", "subdivisions=1").replace("range(9)", "range(6)").replace("t = k / 9", "t = k / 6").replace("n = 13", "n = 9").replace("(74, 92, 44)", "(60, 84, 40)").replace("(112, 116, 56)", "(92, 106, 48)"); exec(compile(TREE, "tree", "exec"))
exec(compile(cut("import numpy as np", "q_ = 1 if FULL"), "terr", "exec")); import bmesh
gap = lambda u, w, k: 1 - k * np.exp(-((u - SX) / w) ** 2); up = lambda t, a: np.clip(t / a, 0, 1) ** 1.2 * (1 - .55 * np.clip((t - .7) / .3, 0, 1))
sc.render.engine = "CYCLES"; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3
bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.5, .47, .62, 1); bg.inputs[1].default_value = .62
def sunl(d, e, col, an): s = bpy.data.lights.new("s", "SUN"); s.energy = e; s.angle = an; s.color = col; o = bpy.data.objects.new("s", s); o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o
side = sunl(B(-1, .42, .12).normalized(), 5.2, (1, .66, .42), .01); front = sunl(B(.3, .8, .9).normalized(), .9, (.8, .84, 1), .5)
def bake(o, name, px, spp, gain=1.0):
    im = bpy.data.images.new(name, px, px, float_buffer=True); im.colorspace_settings.name = "Non-Color"
    for m in o.data.materials: q = m.node_tree.nodes.new("ShaderNodeTexImage"); q.image = im; m.node_tree.nodes.active = q
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = spp; sc.render.bake.margin = 6; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT", "COLOR"})
    a = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(px, px, 4)[:, :, :3] * gain; a = a / (1 + a * .22) * 1.12; a = np.clip(a, 0, 1) ** (1 / 2.2); g_ = a.mean(-1, keepdims=True); a = np.clip(g_ + (a - g_) * 1.18, 0, 1)
    r = bpy.data.images.new(name + "o", px, px); r.pixels.foreach_set(np.dstack([a, np.ones((px, px, 1), np.float32)]).astype(np.float32).ravel()); r.filepath_raw = "%s/%s.png" % (OUTH, name); r.file_format = "PNG"; r.save(); print("BAKED", name, flush=True)
def out(objs, name):
    json.dump({o.name: [[(min(v.co[i] for v in o.data.vertices) + max(v.co[i] for v in o.data.vertices)) / 2 for i in range(3)], [max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices) for i in range(3)], len(o.data.polygons)] for o in objs}, open(OUTH + "/%s.json" % name, "w"), indent=0)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; [o.data.materials.clear() for o in objs]; bpy.ops.export_scene.gltf(filepath=OUTH + "/%s.glb" % name, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_materials="NONE"); print("OUT", name, {o.name: len(o.data.polygons) for o in objs}, flush=True)
EYE = [B(x, y, z) for x in (-220, 220) for y in (4, 120) for z in (-240, 320)]
def layer(name, k, z0, z1, wid, nx, nz, H, scale, sd, env, mat, parts, tri, wood=False):
    """k: во сколько раз слой сжат к глазу. UV: вдоль склона по длине пути, поэтому крутое не смазано."""
    o, X, Z, Y = land(name, z0, z1, wid, nx, nz, H, scale, sd, env); bpy.data.objects.remove(o); r = []
    step = (nx - 1) // parts
    for p in range(parts):
        i0, i1 = p * step, (p + 1) * step + 1; x, z, y = X[:, i0:i1], Z[:, i0:i1], Y[:, i0:i1]; n, m = x.shape; co = np.stack([-x, z, y], -1).astype(np.float32)
        s = np.concatenate([np.zeros((1, m)), np.cumsum(np.sqrt(np.diff(z, axis=0) ** 2 + (np.diff(y, axis=0) * 1.6) ** 2), 0)]); s /= s[-1:]; u = np.repeat(np.linspace(.004, .996, m)[None], n, 0); uv = np.stack([u, .004 + s * .992], -1)
        a = np.arange(n * m).reshape(n, m); q = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4); F = co.reshape(-1, 3); q = q if np.cross(F[q[0, 1]] - F[q[0, 0]], F[q[0, 3]] - F[q[0, 0]])[2] > 0 else q[:, ::-1]
        me = bpy.data.meshes.new(name); me.vertices.add(n * m); me.vertices.foreach_set("co", co.ravel()); c = len(q); me.loops.add(c * 4); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32)); me.polygons.add(c); me.polygons.foreach_set("loop_start", np.arange(c) * 4); me.polygons.foreach_set("loop_total", np.full(c, 4)); me.polygons.foreach_set("use_smooth", np.ones(c, bool)); me.update(); me.uv_layers.new(name="UV").data.foreach_set("uv", uv.reshape(-1, 2)[q.ravel()].astype(np.float32).ravel())
        o = bpy.data.objects.new("%s%d" % (name, p), me); sc.collection.objects.link(o); me.materials.append(mat); r.append(o)
    for o in r: bake(o, o.name, 1024, 24)
    for o in r:
        o.data.transform(M.Scale(k, 4)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(f.normal.dot(e - f.calc_center_median()) <= 0 for e in EYE)], context="FACES"); bm.to_mesh(o.data); bm.free()
        d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, tri / (len(o.data.polygons) * 2)); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
    out(r, name); return X * k, Z * k, Y * k
ALL = "all" in A
if ALL or "near" in A: G1 = layer("near", .55, -900, -2300, 2700, 1121, 361, 330, 620, 5, lambda u, t: up(t, .8) * gap(u, .1, .35), ground("mnear", 900, 0, 260), 4, 12000)
if ALL or "mid" in A: layer("mid", .5, -2300, -4800, 4900, 1201, 421, 980, 1500, 31, lambda u, t: up(t, .75) * gap(u, .09, .5) * (1 - .25 * np.exp(-((u - .03) / .06) ** 2)), ground("mmid", 330, 640, 900), 4, 15000)
if ALL or "far" in A: layer("far", .27, -5200, -11000, 10000, 1601, 561, 2750, 3300, 57, lambda u, t: up(t, .6) * gap(u, .07, .42), ground("mfar", 420, 820, 2400), 4, 18000)
if ALL or "wood" in A:
    # восемь лоскутов леса: опушка сразу за стеной и дальше вверх по холмам, деревья стоят по высотам холмов
    X, Z, Y = [q * .55 for q in (lambda r: (r[1], r[2], r[3]))(land("n", -900, -2300, 2700, 1121, 361, 330, 620, 5, lambda u, t: up(t, .8) * gap(u, .1, .35)))]; bpy.data.objects.remove(bpy.data.objects["n"])
    T = T_[:3] + T_[4:6]; cols = 5
    for i, me in enumerate(T):                       # по пять клеток на листе: у каждого дерева своя
        me.uv_layers.new(name="UV") if not me.uv_layers else None; o = bpy.data.objects.new("t", me); sc.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=.01); bpy.ops.object.mode_set(mode="OBJECT")
        for l in me.uv_layers.active.data: l.uv = ((i % 3 + .02 + l.uv[0] * .96) / 3, (i // 3 + .02 + l.uv[1] * .96) / 2)
        o.location = (i * 60, 0, 0)
    ob = [o for o in sc.collection.objects if o.type == "MESH" and o.data in T]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active = ob[0]
    keep = [(o.data.copy()) for o in ob]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.join(); J = bpy.context.view_layer.objects.active; bake(J, "wood", 1024, 48, 1.25); bpy.data.objects.remove(J)
    R_ = random.Random(3); rows = [[] for _ in range(16)]; n = 0
    while n < 2600:
        e = R_.random()
        if e < .3: x, z, y = R_.uniform(-1, 1) * 760, -478 - R_.random() * 40, -1
        else: k = int(R_.random() ** 1.5 * Z.shape[0] * .66); l = R_.randrange(Z.shape[1]); x, z, y = X[k, l], Z[k, l], Y[k, l] - 1.5
        if abs(x) > (-z + 330) * .82: continue
        s = R_.uniform(.62, 1.15) * (1 if e < .3 else .85); kind = R_.randrange(3) if R_.random() < .72 else R_.randrange(3, 5); g = min(15, max(0, int((x / (-z + 330) / .82 + 1) * 8)))
        if sum(len(keep[t].polygons) for t, *_ in rows[g]) > 17500: n += 1; continue
        rows[g].append((kind, x, y, z, s)); n += 1
    done_ = []
    for g, L_ in enumerate(rows):
        os_ = []
        for kind, x, y, z, s in L_: o = bpy.data.objects.new("w", keep[kind].copy()); o.data.transform(M.Translation(B(x, y, z)) @ M.Rotation(R_.uniform(0, 6), 4, "Z") @ M.Diagonal((s, s, s * R_.uniform(1, 1.25), 1))); sc.collection.objects.link(o); os_.append(o)
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = "wood%d" % g; done_.append(o)
    out(done_, "wood")
print("ГОТОВО")
