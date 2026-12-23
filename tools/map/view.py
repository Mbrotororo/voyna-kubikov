"""Кусок карты в Blender: рельеф, постройки и деревья как в игре. blender -b -P view.py -- имя out.jpg ex ey ez tx ty tz [snow]: y глаза и цели считаются от земли под ними"""
import sys, os, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, kit, houses, things, nature, preview
A = sys.argv[sys.argv.index("--") + 1:]; name, out = A[:2]; e = list(map(float, A[2:8])); snow = "snow" in A; kit.K.snow = snow; sc = preview.scene((.1, .1, .1)); bpy.data.objects.remove(bpy.context.object)
D = np.load(HERE + f"/_out/reg_{name}.npz"); J = json.load(open(HERE + f"/_out/reg_{name}.json")); H, X, Z, col = D["A"], D["X"], D["Z"], D["col"]; n = len(X); hh = lambda x, z: float(H[min(n - 1, max(0, round((z - Z[0]) / 7))), min(n - 1, max(0, round((x - X[0]) / 7)))])
me = bpy.data.meshes.new("land"); xx, zz = np.meshgrid(X, Z); V = np.stack([xx, -zz, H], -1).reshape(-1, 3); q = np.arange(n * n).reshape(n, n); F = np.stack([q[1:, :-1], q[1:, 1:], q[:-1, 1:], q[:-1, :-1]], -1).reshape(-1, 4); me.from_pydata(V.tolist(), [], F.tolist()); c = me.color_attributes.new("c", "BYTE_COLOR", "POINT"); C = np.concatenate([(col.reshape(-1, 3) / 255.), np.ones((n * n, 1))], 1); c.data.foreach_set("color_srgb", C.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
m = bpy.data.materials.new("land"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "c"; no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .35; no.inputs["Detail"].default_value = 9; rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs[3].default_value = .7; rm.inputs[4].default_value = 1.25; tc = nt.nodes.new("ShaderNodeTexCoord"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L = nt.links.new; L(tc.outputs["Object"], no.inputs[0]); L(no.outputs[0], rm.inputs[0]); L(vc.outputs[0], mx.inputs[6]); L(rm.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 1; me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("land", me))
eye = (e[0], hh(e[0], e[2]) + e[1], e[2]); to = (e[3], hh(e[3], e[5]) + e[4], e[5]); lib = {}
def get(kind, var, low):
    kind = kind if kind in houses.BLD else kind + "_"; key = (kind, var, low)
    if key not in lib:
        before = set(bpy.data.objects); nat = kind in nature.NAT; k = houses.BLD[kind](var, "low" if low and not nat else False).bake(0, 8); preview.put(k); lib[key] = [o for o in bpy.data.objects if o not in before]
        for o in lib[key]: sc.collection.objects.unlink(o)
    return lib[key]
from mathutils import Matrix
def place(objs, M):
    for o in objs: p = o.copy(); p.matrix_world = M @ Matrix.Translation(o.location); sc.collection.objects.link(p)
for kind, var, r, x, y, z, w, d in J["items"]:
    if r % 2: w, d = d, w
    ox, oz = ((0, 0), (d, 0), (w, d), (0, w))[int(r)]; far = math.hypot(x - eye[0], z - eye[2]) > 240
    place(get(kind, var, far), Matrix.Translation((x + ox, -(z + oz), y)) @ Matrix.Rotation(-r * math.pi / 2, 4, "Z"))
for kind, var, x, y, z, s, a in J["props"]:
    c = nature.NAT[kind]["c"]; place(get(kind, var, False), Matrix.Translation((x, -z, y)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((-c, c, 0)))
# трава и мелочь у ног: те же правила, что в игре (MapLand.patch)
import random; R = random.Random(3); kind_ = "winter" if snow else "desert" if "desert" in A else "forest"; tall = [1, 2, 0, 1, 4, 2] if kind_ == "forest" else [3, 3, 2]; stone = "redrock" if kind_ == "desert" else "rock"
from mathutils import noise as mn
for i in range(-19, 19):
    for j in range(-19, 19):
        x, z = eye[0] + (i + R.random()) * 10.7, eye[2] + (j + R.random()) * 10.7; a, b = round((z - Z[0]) / 7), round((x - X[0]) / 7); d = math.hypot(x - eye[0], z - eye[2])
        if d > 200 or not (1 < a < n - 2 and 1 < b < n - 2) or not D["free"][a, b] or (x - eye[0]) * (to[0] - eye[0]) + (z - eye[2]) * (to[2] - eye[2]) < -900: continue
        c = str(D["cov"][a, b]); q, e_ = R.random(), R.random(); lush = mn.noise((x / 74, z / 74, 8.8)); bald = c in ("bare", "gravel", "rock", "burn"); y = hh(x, z); gx, gz = (hh(x + 7, z) - hh(x - 7, z)) / 14, (hh(x, z + 7) - hh(x, z - 7)) / 14; up = Matrix.Identity(4) if abs(gx) + abs(gz) < .02 else __import__("mathutils").Vector((-gx, gz, 1)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        def thing(name, s, v=None, flat=True): N = nature.NAT[name]; co = N["c"]; v = R.randrange(N["n"]) if v is None else v; place(get(name, v, False), Matrix.Translation((x, -z, y - .2)) @ (up if flat else Matrix.Identity(4)) @ Matrix.Rotation(R.random() * 6.28, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((-co, co, 0)))
        if bald: thing(stone, .1 + e_ * .17) if q < .34 else thing("grass", .55 + e_ * .3, 3) if q < .55 else None
        elif kind_ == "forest":
            if q < .6 + lush * .5: thing("grass", .85 + e_ * .5, tall[int(e_ * 5.99)])
            elif q < .78: thing("fern", .7 + e_ * .5)
            elif q < .86: thing("bush", .7 + e_ * .6, None, False)
            elif q < .9: thing("fir", .14 + e_ * .16, None, False)
            elif q < .93: thing("rock", .16 + e_ * .16)
            else: thing("grass", 1 + e_ * .3, 5)
        elif q < .24 + lush * .3: thing("grass", .5 + e_ * .5, tall[int(e_ * 2.99)])
        elif q < .32: thing(stone, .12 + e_ * .2)
        elif snow and q < .38: thing("snowfir", .14 + e_ * .2, None, False)
sun = next(o for o in sc.objects if o.type == "LIGHT"); sun.data.color = (1, .85, .66) if kind_ != "winter" else (1, .92, .84); sun.data.energy = 5; sun.rotation_euler = (math.radians(62), 0, math.radians(52))
w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = {"winter": (.62, .7, .84, 1), "desert": (.74, .66, .54, 1), "forest": (.6, .68, .74, 1)}[kind_]; w.inputs[1].default_value = .8
# дымка: чем дальше, тем больше цвета неба
fog = {"winter": (.62, .7, .8), "desert": (.74, .62, .46), "forest": (.56, .63, .65)}[kind_]
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; o = next((q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"), None)
    if not o or not o.inputs[0].links: continue
    src = o.inputs[0].links[0].from_socket; cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value = 60, 1500, .86; em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*fog, 1); em.inputs[1].default_value = .8; mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(cd.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], mix.inputs[0]); nt.links.new(src, mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], o.inputs[0])
preview.shot(os.path.abspath(out), eye, to, res=(1200, 640), fov=62)
