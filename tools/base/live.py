"""Слои живого вида из ворот: чистое небо, облака, передний план, ближние машины, радар, флаги, ветроуказатель и машины по кадрам.
blender -b --factory-startup -P tools/base/live.py -- main|parts full   -> art/base/raw/*.png, потом python tools/base/live_pack.py"""
import sys, os, re, json
HERE_ = os.path.dirname(os.path.abspath(__file__)); WHAT = sys.argv[sys.argv.index("--") + 1]
src = open(HERE_ + "/view.py", encoding="utf-8").read().split('sys.path.insert(0, ROOT + "/tools/icons")')[0].replace("os.path.abspath(__file__)", repr(HERE_ + "/view.py"))
if WHAT == "flags": src = src.replace("5200 if FULL else 2600", "3").replace("range(1500)", "range(3)").replace("q_ = 1 if FULL else .6", "q_ = .05")
exec(compile(src, "view", "exec")); sys.path.insert(0, ROOT + "/tools/icons"); import film
RAW = ROOT + "/art/base/raw"; os.makedirs(RAW, exist_ok=True); H_ = sc.render.resolution_y; META = {}
HAZE = dict(sun=(SX, SY), cam=cam, haze=[(1500, 16000, .48, 1.25)], tint=((.36, .33, .49), (1.2, .58, .27)), rays=.32, sat=1.4, flare=0)
every = [o for o in bpy.data.objects if o.type == "MESH" and o.name in sc.objects]
kind = lambda o: re.sub(r"\.\d+$", "", o.data.name).replace("base_", "")
moving = [o for o in every if kind(o) in ("radartop", "socket")]
def only(l): s = set(l); [setattr(o, "hide_render", o not in s) for o in bpy.data.objects if o.type == "MESH"]
def mid(o): return sum((o.matrix_world @ V(c) for c in o.bound_box), V((0, 0, 0))) / 8
def shot(path, spp, pct=100, box=None):
    sc.use_nodes = False; sc.render.film_transparent = True; sc.cycles.samples = spp; sc.render.resolution_percentage = pct; sc.render.use_border = sc.render.use_crop_to_border = box is not None
    if box: sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = box
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = path; bpy.ops.render.render(write_still=True); sc.render.film_transparent = False; sc.render.resolution_percentage = 100; sc.render.use_border = False
BG = N["Background"].inputs[0]; clear = mixc(halo, base, (9, 5.2, 2.2, 1))
bpy.context.view_layer.update()
if WHAT == "main":
    L.new(clear, BG); only([o for o in every if o not in moving]); film.shoot(sc, RAW + "/front.png", **HAZE)
    only([]); film.shoot(sc, RAW + "/sky.png", **HAZE)
    sc.use_nodes = False; only([o for o in every if o not in moving]); shot(RAW + "/front_a.png", 48)
    near_ = [o for o in every if o not in moving and mid(o).y > -345 and kind(o) != "s" and abs(mid(o).x) < 220]; only(near_); shot(RAW + "/near_a.png", 48)
    # облака: цвет без солнца рядом и плотность отдельно, кадр в полтора раза шире, чтобы склеить в кольцо
    only([]); a0, s0, r0 = cam.data.angle, cam.data.shift_y, (sc.render.resolution_x, sc.render.resolution_y); cam.data.angle = 2 * math.atan(.75); cam.data.shift_y = s0 / 1.5; sc.render.resolution_x, sc.render.resolution_y = 2048, round(2048 / 2.4 / 1.5)
    L.new(ramp(lit, (0, (.24, .2, .3)), (.45, (.6, .37, .37)), (.75, (1.2, .66, .4)), (1, (1.7, 1.1, .66))), BG); sc.cycles.samples = 16; sc.use_nodes = False; sc.render.image_settings.color_mode = "RGB"; sc.render.filepath = RAW + "/cloud_c.png"; bpy.ops.render.render(write_still=True)
    L.new(den, BG); vt, lk, ev = sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; sc.render.filepath = RAW + "/cloud_a.png"; bpy.ops.render.render(write_still=True)
else:
    if WHAT == "flags": [bpy.data.objects.remove(o) for o in every]
    L.new(clear, BG); TW, TH = 1.0, 1 / 2.4; y0 = .1125 - TH / 2
    def uv(p): q = p - cam.location; d = -q.y; return -q.x / d / TW + .5, (q.z / d - y0) / TH      # доля кадра: x вправо, y вверх
    def book(name, objs, n, pose, pct, pad=.08):
        pts = []
        for i in range(n): pose(i / n); bpy.context.view_layer.update(); pts += [uv(o.matrix_world @ v.co) for o in objs for v in list(o.data.vertices)[::max(1, len(o.data.vertices) // 400)]]
        x0, x1, b0, b1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts); px, py = (x1 - x0) * pad, (b1 - b0) * pad; x0 -= px; x1 += px; b0 -= py; b1 += py; only(objs); META[name] = dict(x=x0, y=1 - b1, w=x1 - x0, h=b1 - b0, n=n)
        for i in range(n): pose(i / n); shot("%s/%s_%02d.png" % (RAW, name, i), 40, pct, (x0, x1, b0, b1))
    if WHAT == "parts":
        rt = [o for o in moving if kind(o) == "radartop"]; r0 = rt[0].rotation_euler.z; book("radar", rt, 16, lambda t: [setattr(o, "rotation_euler", (0, 0, r0 + t * 2 * math.pi)) for o in rt], 250)
        so = [o for o in moving if kind(o) == "socket"]; q0 = so[0].rotation_euler.z; book("sock", so, 12, lambda t: [setattr(o, "rotation_euler", (0, 0, q0 + math.radians(13) * math.sin(t * 2 * math.pi) + math.radians(4) * math.sin(t * 6 * math.pi))) for o in so], 250)
    # флаги сторон на двух мачтах: волна бежит от древка
    def flag(png, x, z, FW=25, FH=14.6):
        m = bpy.data.materials.new("fl"); m.use_nodes = True; Q, K = m.node_tree.nodes, m.node_tree.links; p = Q["Principled BSDF"]; p.inputs["Roughness"].default_value = .62; p.inputs["Sheen Weight"].default_value = .35; im = Q.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(ROOT + "/art/base/%s.png" % png); K.new(im.outputs[0], p.inputs["Base Color"])
        tr = Q.new("ShaderNodeBsdfTranslucent"); K.new(im.outputs[0], tr.inputs[0]); mx = Q.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .42; K.new(p.outputs[0], mx.inputs[1]); K.new(tr.outputs[0], mx.inputs[2]); tp = Q.new("ShaderNodeBsdfTransparent"); m2 = Q.new("ShaderNodeMixShader"); K.new(im.outputs[1], m2.inputs[0]); K.new(tp.outputs[0], m2.inputs[1]); K.new(mx.outputs[0], m2.inputs[2]); K.new(m2.outputs[0], Q["Material Output"].inputs[0])
        nx, ny = 90, 40; me = bpy.data.meshes.new("fl"); me.from_pydata([(0, 0, 0)] * ((nx + 1) * (ny + 1)), [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); me.materials.append(m); uvl = me.uv_layers.new(); [setattr(uvl.data[l.index], "uv", ((l.vertex_index % (nx + 1)) / nx, 1 - (l.vertex_index // (nx + 1)) / ny)) for l in me.loops]; [setattr(f, "use_smooth", True) for f in me.polygons]; o = bpy.data.objects.new("fl", me); sc.collection.objects.link(o); rest.objects.link(o)
        def pose(t):
            T = 2 * math.pi * t; co = []
            for j in range(ny + 1):
                for i in range(nx + 1):
                    # крупная волна бежит от древка, по ней две мелкие наискось; у верхнего угла складки от подвески
                    u, v = i / nx, j / ny; w = T - u * 8.6 + v * .9; a = u ** .75; zz = 2.3 * a * math.sin(w) + .75 * a * math.sin(2 * T - u * 17 - v * 3.2) + .28 * a * math.sin(3 * T - u * 31 + v * 5) + .5 * (1 - v) * math.exp(-u * 5) * math.sin(v * 16 + T)
                    co.extend(B(x + FW * u * .93 + .5 * a * math.cos(w), 39.4 - FH * v - 2.1 * u ** 1.6 + .55 * a * math.sin(w + 1.1) + .2 * a * math.sin(2 * T - u * 14), z + zz))
            me.vertices.foreach_set("co", co); me.update()
        return o, pose
    if WHAT == "flags":
        for nm, x in (("flagr", -30), ("flagb", 30)): o, ps = flag("flag_r" if nm == "flagr" else "flag_b", x, -258); ps(0); book(nm, [o], 16, ps, 300, .05)
        M_ = json.load(open(RAW + "/meta.json")); M_.update(META); json.dump(M_, open(RAW + "/meta.json", "w"), indent=1); print("ГОТОВО"); sys.exit()
    # машины едут по полосе: каждая снята сбоку в середине кадра
    for nm, gid, z in (("c_truck", None, -366), ("c_jeep", "m1151", -372), ("c_btr", "btr82", -360), ("c_tank", "t90m", -372)):
        had = set(bpy.data.objects); put("truck", 0, z, 90) if gid is None else mach(gid, 0, z, 90); l = [o for o in bpy.data.objects if o not in had and o.type == "MESH"]; [rest.objects.link(o) for o in l]; bpy.context.view_layer.update(); book(nm, l, 1, lambda t: None, 300, .04)
    META["spots"] = {k: uv(B(*p)) for k, p in dict(tower=(84, 87, -424), mast1=(-66, 50, -176), mast2=(46, 50, -176), mast3=(-47, 50, -316), mast4=(44, 50, -316), radar=(24, 27, -430)).items()}; json.dump(META, open(RAW + "/meta.json", "w"), indent=1)
print("ГОТОВО")
