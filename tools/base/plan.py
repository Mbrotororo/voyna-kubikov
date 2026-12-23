"""План базы: пишет src/shared/BasePlan.luau и снимает её целиком.
blender -b --factory-startup -P tools/base/plan.py -- write|shot [top eye back]
База смотрит в сторону -Z, начало в середине. Стады. Красные и Синие стоят одинаково, меняется только цвет круга, флагов и полос."""
import sys, os, json, math
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["write"]; P = []; put = lambda n, x, z, yaw=0, y=0: P.append((n, x, z, yaw, y))
# стены: спереди ворота, сзади открыто к полосе
for i in range(8): put("wall", -190 + i * 20, -150); put("wall", 50 + i * 20, -150)
for i in range(12): put("wall", -200, -140 + i * 20, 90); put("wall", 200, -140 + i * 20, -90)
put("gate", 0, -150)
for s in (-1, 1): put("watch", s * 186, -136, 45 * s); put("watch", s * 188, 86, 135 * s)
# стоянка танков слева под навесами
BAYS = [(-160, -112 + i * 32) for i in range(4)]
for x, z in BAYS: put("canopy", x, z, -90)
# укрытия самолётов у полосы, между ними вышка
HANG = [(-152, 62), (-76, 62), (76, 62), (152, 62)]
for x, z in HANG: put("shelter", x, z, 180); put("sgate", x, z, 180)
put("tower", 0, 58, 0); put("hut", 68, -114, 90); put("tanks", -76, -122, 0); put("radar", 180, -56, 0); put("radartop", 180, -56, 40, 11.5)
for x, z in ((-56, -96), (56, -76), (-50, 6), (50, 6)): put("mast", x, z, 0 if x < 0 else 180)
for s in (-1, 1): put("pole", s * 26, 34); put("flag", s * 26, 34); put("pole", s * 28, -130); put("flag", s * 28, -130)
for x, z, a in ((-46, 24, 10), (46, 24, -20), (104, -132, 0), (-104, -92, 70), (20, 82, 0)): put("crates", x, z, a)
for x, z, a in ((-24, -176, 20), (24, -176, -20), (-52, -172, 0), (52, -172, 0)): put("bags", x, z, a)
for i in range(3): put("jersey", -30 + i * 11, -196); put("jersey", 8 + i * 11, -212)
for x, z, a in ((-44, -122, 0), (178, 0, 8)): put("truck", x, z, a)      # заправщик у цистерн и второй у правой стены: не в стенах укрытий
for x, z in ((-114, 15), (30, 58)): put("socket", x, z, 0)
PADS = [(130, -96), (130, -20)]; RING = (0, -50, 42); RUN = (140, 50, 1240)
# краска на земле: x, z, ширина, длина, цвет (y жёлтый, w белый, s цвет стороны)
MARK = [(s * 18, -121, .7, 56, "w") for s in (-1, 1)] + [(0, -144 + i * 12, .8, 6, "y") for i in range(5)] + [(x, 119, .9, 42, "y") for x, _ in HANG] + [(-129, z - 16, 18, .7, "y") for _, z in BAYS] + [(-129, BAYS[-1][1] + 16, 18, .7, "y")]
MARK += [(0, RUN[0] + s * 23, RUN[2], .8, "w") for s in (-1, 1)] + [(-570 + i * 60, RUN[0], 32, 1.2, "w") for i in range(20)] + [(s * 606, RUN[0] - 19.25 + i * 5.5, 22, 2.6, "w") for s in (-1, 1) for i in range(8)]
# свободные места под вызванную технику: навесы, потом открытая площадка
SPOTS = [(x, z, -90) for x, z in BAYS] + [(-92, -66, -90), (-92, -4, -90), (84, -36, 90), (84, -14, 90), (84, 8, 90), (-20, 14, 0), (20, 14, 0)]
# где стоит техника команды: вид, x, z, поворот. Перед машины смотрит в -Z
CARS = [("btr80", -92, -46, -90), ("btr80", -92, -26, -90), ("m1151", 84, -58, 90), ("m1151", -92, 14, -90)]
# твёрдые коробки: середина x, y, z, размер, поворот
KIT = json.load(open(ROOT + "/art/base/parts.json")); SOL = dict(wall=[(0, 7.7, 0, 20, 15.4, 2)], jersey=[(0, 2, 0, 9.8, 4, 2.2)], bags=[(0, 2, .2, 14.6, 4, 5)], crates=[(1, 2.2, .3, 19, 4.4, 9)], watch=[(0, 11, 0, 9, 22, 9), (0, 24, 0, 13, 1, 13)], pole=[(0, 20, 0, 1, 40, 1)], mast=[(0, 26, 0, 2, 52, 2)], truck=[(0, 6, 0, 10, 11, 27)], socket=[(0, 5, 0, 2, 10, 2)], tanks=[(0, 8, 0, 38, 15.6, 32)], radar=[(3, 5, 2, 22, 10, 26)], tower=[(0, 20, 0, 26, 40, 26), (0, 54, 0, 34, 28, 30)], hut=[(0, 9, -1, 36, 18, 58)],
    gate=[(-30, 10, 0, 20, 20, 8), (30, 10, 0, 20, 20, 8), (0, 21, 0, 60, 3, 4)], canopy=[(-13, 9, 0, 1.4, 18, 42), (13, 9, 0, 1.4, 18, 42), (0, 18.6, 0, 28, 1, 43)], sgate=[(-33, 13, -38, 9, 26, 8), (33, 13, -38, 9, 26, 8), (0, 24.6, -38, 76, 4, 8)], shelter=[(-33, 12, 0, 5, 24, 70), (33, 12, 0, 5, 24, 70), (0, 28, 0, 60, 3, 70), (0, 14, 33, 62, 28, 3)])
if "write" in A:
    f = lambda v: ("%.3f" % v).rstrip("0").rstrip(".") if v % 1 else "%d" % v; o = ["-- Пишет tools/base/plan.py, руками не править. База смотрит в -Z, начало в середине, стады.", "-- list: кусок, x, z, поворот, высота. solid: твёрдые коробки куска. mid: середина модели от её места.", "return {", "\tring = { %s }, run = { %s }," % (", ".join(map(f, RING)), ", ".join(map(f, RUN)))]
    tb = lambda n, L, k: o.append("\t%s = {\n%s\n\t}," % (n, "\n".join("\t\t" + " ".join("{ %s }," % ", ".join('"%s"' % v if isinstance(v, str) else f(v) for v in q) for q in L[i:i + k]) for i in range(0, len(L), k))))
    tb("list", P, 6); tb("pads", PADS, 6); tb("bays", [(x, z) for x, z in BAYS], 6); tb("hang", HANG, 6); tb("cars", CARS, 4); tb("spots", SPOTS, 6); tb("mark", MARK, 5)
    M_ = json.load(open(ROOT + "/art/base/mesh.json")); T_ = json.load(open(ROOT + "/art/base/up/ids.json")); n = lambda s: str(s).replace("rbxassetid://", "")
    o.append("\tart = { -- номер модели, номер краски, середина x y z, размер"); [o.append("\t\t%s = { %s, %s, %s, %s }," % (g, n(M_["base_" + g][0]), n(T_[g]), ", ".join(f(round(v, 3)) for v in (-c[0] + 0, c[2], c[1])), ", ".join("%g" % v for v in M_["base_" + g][1:]))) for g, (c, s) in KIT.items()]; o.append("\t},")
    o.append("\tsolid = {"); [o.append("\t\t%s = { %s }," % (g, ", ".join("{ %s }" % ", ".join(map(f, q)) for q in L))) for g, L in SOL.items()]; o += ["\t},", "}", ""]
    open(ROOT + "/src/shared/BasePlan.luau", "w", encoding="utf-8", newline="\n").write("\n".join(o)); print("BasePlan", len(P), len(MARK))
if "shot" in A:
    import bpy; from mathutils import Vector as V, Matrix as M
    exec(compile(open(ROOT + "/tools/machines/lib.py", encoding="utf-8").read(), "lib.py", "exec"), globals()) if False else None
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; B = lambda x, y, z: V((-x, z, y)); rad = math.radians
    with bpy.data.libraries.load(ROOT + "/art/base/kit.blend") as (a, d): d.objects = [n for n in a.objects if n.startswith("base_")]
    KIT_ = {o.name[5:]: o for o in d.objects}
    def add(me, x, y, z, yaw=0): o = bpy.data.objects.new("o", me); o.location = B(x, y, z); o.rotation_euler = (0, 0, rad(yaw)); sc.collection.objects.link(o); return o
    def mt(c, r=.9): m = bpy.data.materials.new("m"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = [(v / 255) ** 2.2 for v in c] + [1]; m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = r; return m
    def box(x, y, z, sx, sy, sz, m): bpy.ops.mesh.primitive_cube_add(size=1, location=B(x, y, z)); o = bpy.context.object; o.scale = (sx, sz, sy); o.data.materials.append(m); return o
    def disc(x, z, r0, r1, y, m, n=72): me = bpy.data.meshes.new("d"); vs = [B(x + math.cos(2 * math.pi * i / n) * r, y, z + math.sin(2 * math.pi * i / n) * r) for i in range(n) for r in (r0, r1)]; me.from_pydata(vs, [], [(2 * i, 2 * i + 1, (2 * i + 3) % (2 * n), (2 * i + 2) % (2 * n)) for i in range(n)]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("d", me))
    for n, x, z, yaw, y in P: add(KIT_[n].data, x, y, z, yaw)
    con, asp, wh, red = mt((150, 148, 140)), mt((76, 77, 78)), mt((214, 212, 204)), mt((176, 44, 34)); box(0, -4, 0, 1400, 8, 1400, mt((96, 116, 62))); box(0, 0, -14, 398, .3, 272, con); box(0, 0, RUN[0], RUN[2], .34, RUN[1], asp); box(0, 0, -260, 40, .2, 240, asp); x, z, r = RING; disc(x, z, 0, r, .2, asp); disc(x, z, r - 4, r - 1, .24, red); disc(x, z, r * .5, r * .5 + 1, .24, wh); yel = mt((214, 164, 40)); [box(x, .13, z, w, .3, l_, dict(y=yel, w=wh, s=red)[c]) for x, z, w, l_, c in MARK]
    for x, z in PADS: disc(x, z, 0, 30, .2, asp); disc(x, z, 26, 28, .24, wh); [box(x + a, .1, z, 2, .32, 16, wh) for a in (-5, 5)]; box(x, .1, z, 10, .32, 2, wh)
    if "solid" in A:
        gl = mt((40, 160, 255)); gl.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .45
        for n, x, z, yaw, y in P:
            for q in SOL.get(n, ()): c, s = math.cos(rad(yaw)), math.sin(rad(yaw)); o = box(x + q[0] * c + q[2] * s, y + q[1], z - q[0] * s + q[2] * c, *q[3:], gl); o.rotation_euler = (0, 0, rad(yaw))
    def model(kind, x, z, yaw, y=0):
        f = ROOT + "/art/machines/%s.blend" % kind
        if not os.path.exists(f): return
        with bpy.data.libraries.load(f) as (a, d): d.collections = [kind]
        e = bpy.data.objects.new(kind, None); sc.collection.objects.link(e)
        for o in d.collections[0].objects: sc.collection.objects.link(o); o.parent = e; o.matrix_parent_inverse = M(); o.hide_render = False
        e.location = B(x, y, z); e.rotation_euler = (0, 0, rad(yaw)); e.scale = (.357,) * 3
    for x, z in BAYS[:3]: model("t90m", x, z, -90)
    for x, z in HANG[:3]: model("su27", x, z, 180)
    model("mi24", *PADS[0], 0); model("mi24", *PADS[1], 0); [model("btr82" if k == "btr80" else k, x, z, a) for k, x, z, a in CARS]
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .66, .82, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .7; l = bpy.data.lights.new("s", "SUN"); l.energy = 4; l.angle = .02; l.color = (1, .9, .76); o = bpy.data.objects.new("s", l); o.rotation_euler = (rad(52), 0, rad(-50)); sc.collection.objects.link(o)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1400, 800; sc.render.image_settings.file_format = "JPEG"; pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pf.devices]; sc.cycles.device = "GPU"
    for nm, e, t, le in (("top", (0, 470, -8), (0, 0, -7.9), 28), ("eye", (0, 5.5, -2), (-40, 9, -120), 20), ("back", (30, 60, 215), (0, 0, 0), 24), ("front", (-60, 70, -290), (0, 5, -40), 26), ("left", (-60, 12, -60), (-160, 8, -60), 24)):
        if nm not in A: continue
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = le; cam.data.clip_end = 4000; cam.location = B(*e); cam.rotation_euler = (B(*t) - B(*e)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = ROOT + "/shots/base_%s.jpg" % nm; bpy.ops.render.render(write_still=True)
    print("ГОТОВО база")
