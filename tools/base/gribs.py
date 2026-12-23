"""Ядерный гриб: шляпка, ножка и юбка из дыма. Клубы запечены в краску вместе с тенью, жар внизу шляпки в отдельной карте свечения.
blender -b --factory-startup -P tools/base/gribs.py [-- draft]   ->  art/hills/nuke.glb, nuke_<часть>.png, nuke_<часть>_e.png, nuke.json
Начало каждой части на оси гриба: у шляпки в её середине, у ножки и юбки внизу."""
import bpy, bmesh, math, os, sys, json, random
import numpy as np
from mathutils import Vector as V, noise
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = ROOT + "/art/hills"; os.makedirs(OUT, exist_ok=True); A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.55, .62, .74, 1); bg.inputs[1].default_value = .7
try:
    pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pf.devices]; sc.cycles.device = "GPU"
except Exception as e: print("без видеокарты", e)
def sun(d, e, col, an): s = bpy.data.lights.new("s", "SUN"); s.energy = e; s.angle = an; s.color = col; o = bpy.data.objects.new("s", s); o.rotation_euler = (-V(d)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
sun((-.8, -.5, .55), 3.4, (1, .86, .68), .15); sun((.7, .6, .3), .7, (.72, .82, 1), .6)
R = random.Random(8); pi = math.pi
def puffs(name, L, vox, nz, tri):
    """Шары разного размера слить в одно тело, помять шумом до курчавых клубов."""
    bm = bmesh.new()
    for p, r in L:
        q = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); bmesh.ops.translate(bm, vec=p, verts=q["verts"])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; bpy.ops.object.modifier_apply(modifier="r"); m = o.modifiers.new("s", "SMOOTH"); m.factor = .5; m.iterations = 3; bpy.ops.object.modifier_apply(modifier="s")
    me = o.data; no = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, no):
        d = 0; a = 1; f = 1 / nz
        for k in range(4): c = noise.voronoi(v.co * f + V((k * 7.3, 3.1, k * 2.7)))[0][0]; d += (math.sqrt(max(0, 1 - (c / .82) ** 2)) - .55) * a; a *= .52; f *= 2.1
        v.co += n * d * nz * .62
    for p in me.polygons: p.use_smooth = True
    # внутренние пузыри не видны: остаётся самое большое тело
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); mark = {}; sizes = []
    for v0 in bm.verts:
        if v0 in mark: continue
        k = len(sizes); st = [v0]; mark[v0] = k; n = 0
        while st:
            v = st.pop(); n += 1
            for e in v.link_edges:
                u = e.other_vert(v)
                if u not in mark: mark[u] = k; st.append(u)
        sizes.append(n)
    best = sizes.index(max(sizes)); bmesh.ops.delete(bm, geom=[v for v in bm.verts if mark[v] != best], context="VERTS")
    if name != "cap": bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -4], context="FACES")          # под землёй ничего
    bm.to_mesh(me); bm.free(); return o
def unwrap(o):
    """Развёртка: сначала сгладить нормали, чтобы лоскуты вышли крупными, потом вернуть форму."""
    me = o.data; co = [v.co.copy() for v in me.vertices]; bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(14): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free(); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=.006); bpy.ops.object.mode_set(mode="OBJECT")
    for v, c in zip(o.data.vertices, co): v.co = c
def cap():
    L = []
    for i in range(46): a = i * 2.39996; r = 158 + R.uniform(-22, 20); L.append((V((math.cos(a) * r, math.sin(a) * r, R.uniform(-30, 26))), R.choice((40, 52, 66, 78))))
    for i in range(34): a = i * 2.39996; r = 122 * math.sqrt((i + .5) / 34); L.append((V((math.cos(a) * r, math.sin(a) * r, 74 - r * .32 + R.uniform(-10, 16))), R.choice((46, 58, 72, 84))))
    for i in range(26): a = i * 2.39996; k = R.uniform(150, 215); L.append((V((math.cos(a) * k, math.sin(a) * k, -52 + R.uniform(-14, 10))), R.uniform(22, 40)))
    return puffs("cap", L, 4.6, 74, 9000)
def stem():
    L = []; H = 560
    for i in range(70): t = (i + .5) / 70; r = 34 + 62 * (1 - t) ** 2.6 + 52 * t ** 4; a = i * 2.39996; k = r * .42; L.append((V((math.cos(a) * k, math.sin(a) * k, t * H)), r * R.uniform(.62, .82)))
    for i in range(18): a = i * 2 * pi / 18; L.append((V((math.cos(a) * 76, math.sin(a) * 76, 400 + R.uniform(-10, 10))), R.uniform(12, 25)))      # кольцо облака на ножке
    return puffs("stem", L, 4.2, 44, 7000)
def skirt():
    L = []
    for q, h, n in ((270, 13, 46), (222, 24, 36), (160, 36, 26), (92, 50, 14)):
        for i in range(n): a = i * 2 * pi / n + q; k = q * R.uniform(.92, 1.08); L.append((V((math.cos(a) * k, math.sin(a) * k, h * R.uniform(.35, .8))), h * R.uniform(.9, 1.25) + 8))
    return puffs("skirt", L, 5.4, 46, 6000)
def mat(o, hot):
    m = bpy.data.materials.new(o.name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 60; ao.samples = 12; g = N.new("ShaderNodeNewGeometry"); r = N.new("ShaderNodeValToRGB"); K.new(g.outputs["Pointiness"], r.inputs[0])
    lo, hi = ((.10, .078, .066), (.62, .55, .49)) if o.name != "skirt" else ((.17, .135, .10), (.64, .56, .45)); r.color_ramp.elements[0].position = .43; r.color_ramp.elements[1].position = .56; r.color_ramp.elements[0].color = (*lo, 1); r.color_ramp.elements[1].color = (*hi, 1)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .95; K.new(r.outputs[0], mx.inputs[6]); K.new(ao.outputs["AO"], mx.inputs[7]); K.new(mx.outputs[2], b.inputs["Base Color"])
    # жар: светится то, что глубже и ниже
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = hot; mr.inputs[3].default_value, mr.inputs[4].default_value = 1, 0; mr.interpolation_type = "SMOOTHSTEP"; K.new(sp.outputs[2], mr.inputs[0])
    iv = N.new("ShaderNodeMapRange"); iv.inputs[1].default_value = .38; iv.inputs[2].default_value = .53; iv.inputs[3].default_value = 1; iv.inputs[4].default_value = .05; K.new(g.outputs["Pointiness"], iv.inputs[0]); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; K.new(mr.outputs[0], ml.inputs[0]); K.new(iv.outputs[0], ml.inputs[1])
    e = N.new("ShaderNodeEmission"); K.new(ml.outputs[0], e.inputs[0]); o.data.materials.clear(); o.data.materials.append(m); return m, b, e, N["Material Output"]
TRI = dict(cap=9000, stem=7500, skirt=7000); HOT = dict(cap=(-90, 60), stem=(-60, 640), skirt=(-10, 70)); D = {}; O = []
for f in (cap, stem, skirt):
    o = f(); n = o.name; m, b, e, out = mat(o, HOT[n]); bpy.context.view_layer.objects.active = o
    hi = o.copy(); hi.data = o.data.copy(); d = o.modifiers.new("d", "DECIMATE"); t0 = sum(len(p.vertices) - 2 for p in o.data.polygons); d.ratio = min(1, TRI[n] / t0); bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); unwrap(o)
    # краска с подробного тела на лёгкое
    sc.collection.objects.link(hi); sc.render.bake.use_selected_to_active = True; sc.render.bake.cage_extrusion = 9; sc.render.bake.max_ray_distance = 22; o.data.materials.clear(); lm = bpy.data.materials.new(n + "lo"); lm.use_nodes = True; o.data.materials.append(lm)
    def two(name, kind, spp):
        im = bpy.data.images.new(name, 1024, 1024, float_buffer=True); im.colorspace_settings.name = "Non-Color"; q = lm.node_tree.nodes.new("ShaderNodeTexImage"); q.image = im; lm.node_tree.nodes.active = q; bpy.ops.object.select_all(action="DESELECT"); hi.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = spp; sc.render.bake.margin = 24; o.hide_render = False
        bpy.ops.object.bake(type=kind, pass_filter={"DIRECT", "INDIRECT", "COLOR"} if kind == "DIFFUSE" else set(), use_selected_to_active=True, cage_extrusion=9, max_ray_distance=24); a = np.empty(1024 * 1024 * 4, np.float32); im.pixels.foreach_get(a); a = np.clip(a.reshape(1024, 1024, 4)[:, :, :3], 0, 1); a = a ** (1 / 2.2) if kind == "DIFFUSE" else a; no = a.sum(-1) < .012; a[no] = a[~no].mean(0) if kind == "DIFFUSE" else 0
        r = bpy.data.images.new(name + "o", 1024, 1024); r.pixels.foreach_set(np.dstack([a, np.ones((1024, 1024, 1), np.float32)]).astype(np.float32).ravel()); r.filepath_raw = "%s/nuke_%s.png" % (OUT, name); r.file_format = "PNG"; r.save(); print("ЗАПЕЧЕНО", name, a.mean().round(3), flush=True)
    two(n, "DIFFUSE", 16 if "draft" in A else 48); m.node_tree.links.new(e.outputs[0], out.inputs[0]); two(n + "_e", "EMIT", 8); m.node_tree.links.new(b.outputs[0], out.inputs[0]); hi.hide_render = True; hi.hide_set(True); o.hide_render = True
    co = np.array([v.co for v in o.data.vertices]); lo, up = co.min(0), co.max(0); D[n] = [((lo + up) / 2).round(3).tolist(), (up - lo).round(3).tolist(), sum(len(p.vertices) - 2 for p in o.data.polygons)]; O.append((o, hi))
# снимок: лёгкие тела с готовой краской, как в игре
for o, hi in O:
    hi.hide_render = True; o.hide_render = False; t = o.data.materials[0].node_tree; im = t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load("%s/nuke_%s.png" % (OUT, o.name)); e = t.nodes.new("ShaderNodeEmission"); t.links.new(im.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes["Material Output"].inputs[0]); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
O[0][0].location = (0, 0, 560); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (-1500, -900, 330); cam.rotation_euler = (V((0, 0, 330)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 60; cam.data.clip_end = 9000; sc.render.resolution_x, sc.render.resolution_y = 900, 900; sc.cycles.samples = 12; sc.view_settings.view_transform = "Standard"; sc.render.filepath = ROOT + "/shots/_grib.png"; bpy.ops.render.render(write_still=True); O[0][0].location = (0, 0, 0)
bpy.ops.object.select_all(action="DESELECT")
for o, hi in O: bpy.data.objects.remove(hi); o.hide_render = False; o.data.materials.clear(); [setattr(o, "name", "nuke_" + o.name)]; o.data.name = o.name; o.select_set(True)
S = .1; [o.data.transform(__import__("mathutils").Matrix.Scale(S, 4)) for o, _ in O]      # ввозим в 10 раз меньше: у моделей есть предел размера
bpy.ops.export_scene.gltf(filepath=OUT + "/nuke.glb", export_format="GLB", use_selection=True, export_apply=True, export_yup=True); json.dump(D, open(OUT + "/nuke.json", "w"), indent=0); print("ГОТОВО", D)
