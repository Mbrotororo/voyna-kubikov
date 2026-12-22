"""Вид из ворот ангара: аэродром, лес, горы, небо. blender -b --factory-startup -P tools/base/view.py -- draft|full  -> art/base/view.png
Снимок точно под точку, откуда смотрит камера ангара (0, 10, 40): в игре картинка стоит за воротами и продолжает пол."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); FULL = sys.argv[-1] == "full"; SELF = ROOT + "/tools/icons/render.py"; sys.argv += ["--"] if "--" not in sys.argv else []
exec(compile(open(SELF, encoding="utf-8").read().split('if __name__ == "__main__"')[0].replace("os.path.abspath(__file__)", "os.path.abspath(SELF)"), "render", "exec")); import mathutils; from mathutils import noise as mn
sc = reset(); random.seed(7); B = lambda x, y, z: V((-x, z, y)); sc.render.film_transparent = False; sc.cycles.samples = 160 if FULL else 32; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .12
with bpy.data.libraries.load(ROOT + "/art/base/kit.blend") as (a, d): d.objects = [n for n in a.objects if n.startswith("base_")]
KIT = {o.name[5:]: o for o in d.objects}
def put(n, x, z, yaw=0, s=1, y=0): o = bpy.data.objects.new(n, KIT[n].data); o.location = B(x, y, z); o.rotation_euler = (0, 0, math.radians(yaw)); o.scale = (s, s, s); sc.collection.objects.link(o); return o
def mach(gid, x, z, rot, yaw=0): O, dress, _ = load(gid, M.Translation(B(x, 0, z)) @ M.Rotation(math.radians(rot), 4, "Z"), yaw); dress(False)
def mt(n, c, r=.95, var=.35, sc_=.05, c2=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = r; p.inputs["Specular IOR Level"].default_value = .2; g = N.new("ShaderNodeNewGeometry"); q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = sc_; q.inputs["Detail"].default_value = 10; L.new(g.outputs["Position"], q.inputs[0]); rr = N.new("ShaderNodeValToRGB"); lin = lambda c, k: [min(1, (v / 255) ** 2.2 * k) for v in c] + [1]
    rr.color_ramp.elements[0].position = .36; rr.color_ramp.elements[1].position = .66; rr.color_ramp.elements[0].color = lin(c, 1 - var); rr.color_ramp.elements[1].color = lin(c2 or c, 1 + var); L.new(q.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], p.inputs["Base Color"]); return m
def slab(x0, x1, z0, z1, y, m): bm = bmesh.new(); f = bm.faces.new([bm.verts.new(B(x, y, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]); f.normal_update(); f.normal.z < 0 and f.normal_flip(); me = bpy.data.meshes.new("s"); bm.to_mesh(me); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("s", me))
CONC, ASPH, PAINT, YEL, GRASS = mt("conc", (150, 148, 140), var=.22, sc_=.12), mt("asph", (74, 75, 76), var=.25, sc_=.08), mt("paint", (214, 212, 204), var=.15), mt("yel", (204, 158, 48), var=.15), mt("grass", (92, 104, 58), var=.4, sc_=.02, c2=(128, 124, 76))
slab(-3000, 3000, -3000, 60, -.4, GRASS); slab(-150, 150, -262, 60, 0, CONC); slab(-26, 26, -330, -262, 0, CONC); slab(-900, 900, -400, -330, .02, ASPH); JOINT = mt("joint", (92, 90, 84), var=.1)
for i in range(-7, 8): slab(i * 20 - .2, i * 20 + .2, -262, 60, .03, JOINT)
for i in range(16): slab(-150, 150, 40 - i * 20 - .2, 40 - i * 20 + .2, .03, JOINT)
slab(-.7, .7, -330, 60, .06, YEL); [slab(s * 22 - .5, s * 22 + .5, -262, 60, .05, PAINT) for s in (-1, 1)]; [slab(-880 + i * 60, -850 + i * 60, -366, -364, .08, PAINT) for i in range(30)]; [slab(-900, 900, z - .5, z + .5, .08, PAINT) for z in (-396, -334)]
# постройки и техника по сторонам, середина открыта до гор
for z in (-206, -284): put("shelter", -122, z, -90)
put("tower", 84, -424, 0, 1.15); put("shelter", -118, -424, 180); put("shelter", -44, -426, 180); put("hut", 124, -330, 90); put("hut", 128, -214, 60); put("tanks", 126, -262, 20); put("truck", 62, -196, 200); put("truck", 74, -204, 200); put("radar", 24, -430, 20, 1.3); r_ = put("radartop", 24, -430, 40, 1.3, 14.5); put("truck", 30, -250, 150)
for x, z in ((-66, -176), (46, -176), (-47, -316), (44, -316), (150, -330), (-170, -330)): put("mast", x, z, 0 if x < 0 else 180)
for x, z, a in ((34, -186, 0), (34, -240, 40), (-50, -222, -20)): put("crates", x, z, a)
for i in range(3): put("jersey", 48 + i * 11, -172, 0)
put("socket", 40, -322, 70); [put("pole", s * 30, -258, 0) for s in (-1, 1)]
for i in range(60): put("wall", -590 + i * 20, -452, 0)
for x in (-230, -90, 90, 230): put("watch", x, -444, 180)
for g_, x, z, rot, yaw in (("t90m", -48, -190, -28, 0), ("t90m", -60, -214, -28, 0), ("m1a2", -46, -246, -30, 0), ("btr82", 52, -226, 24, 0), ("btr80", 60, -248, 24, 0), ("m1151", 22, -206, 14, 0), ("t90m", -27, -196, -24, 0), ("leo2", -33, -236, -24, 0)): mach(g_, x, z, rot, yaw)
# лес: ели и лиственные, сотни копий
def fir(seed):
    R_ = random.Random(seed); bm = bmesh.new()
    for k in range(9):
        t = k / 9; r = (1 - t) * 5.2 + .5; y = 3 + t * 21; n = 13; top = bm.verts.new((0, 0, y + 5)); ring = [bm.verts.new((math.cos(2 * math.pi * i / n + k) * r * R_.uniform(.62, 1.15), math.sin(2 * math.pi * i / n + k) * r * R_.uniform(.62, 1.15), y - R_.uniform(0, 1.4))) for i in range(n)]
        [bm.faces.new((ring[i], ring[(i + 1) % n], top)) for i in range(n)]
    bmesh.ops.create_cone(bm, segments=6, radius1=.8, radius2=.5, depth=6, matrix=M.Translation((0, 0, 2.5))); me = bpy.data.meshes.new("fir"); bm.to_mesh(me); me.materials.append(FIR); return me
def oak(seed):
    R_ = random.Random(seed); bm = bmesh.new()
    for k in range(9): a = R_.uniform(0, 6.3); d = R_.uniform(0, 4.4); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=R_.uniform(2.6, 4.4), matrix=M.Translation((math.cos(a) * d, math.sin(a) * d, R_.uniform(9, 17))))
    for v in bm.verts: v.co += v.co.normalized() * 0 + mn.noise_vector(v.co * .9) * 1.5
    bmesh.ops.create_cone(bm, segments=7, radius1=.9, radius2=.5, depth=11, matrix=M.Translation((0, 0, 5))); me = bpy.data.meshes.new("oak"); bm.to_mesh(me); me.materials.append(OAK); return me
FIR, OAK = mt("fir", (38, 58, 36), var=.45, sc_=.3), mt("oak", (74, 92, 44), var=.45, sc_=.25, c2=(112, 116, 56)); T_ = [fir(i) for i in range(4)] + [oak(i) for i in range(4)]
for i in range(1500):
    z = -475 - random.random() ** 1.6 * 700; x = random.uniform(-1, 1) * (260 + (-z) * .62); o = bpy.data.objects.new("t", random.choice(T_[:4] if random.random() < .62 else T_[4:])); o.location = B(x, -1, z); s = random.uniform(.8, 1.7); o.scale = (s, s, s * random.uniform(.9, 1.25)); o.rotation_euler = (0, 0, random.uniform(0, 6)); sc.collection.objects.link(o)
# горы: высоты считаются шумом, который сам промывает склоны (крутое получает меньше мелочи), дальше скала, снег, осыпи и лес по высоте и крутизне
import numpy as np
SX, SY = -.17, .15 # где солнце в кадре: сдвиг и высота на единицу глубины
def vn(x, y, sd):
    R_ = np.random.RandomState(sd).rand(256, 256); ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - ix, y - iy; ux, uy = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10); dx, dy = 30 * fx * fx * (fx * (fx - 2) + 1), 30 * fy * fy * (fy * (fy - 2) + 1)
    a, b, c, d = (R_[(iy + q) & 255, (ix + p) & 255] for p, q in ((0, 0), (1, 0), (0, 1), (1, 1))); k1, k2, k4 = b - a, c - a, a - b - c + d
    return a + k1 * ux + k2 * uy + k4 * ux * uy, dx * (k1 + k4 * uy), dy * (k2 + k4 * ux)
def terr(x, y, sd, octs=11):
    a = np.zeros_like(x); b = 1.0; dx = np.zeros_like(x); dy = np.zeros_like(x)
    for k in range(octs): n, ex, ey = vn(x, y, sd + k); dx += ex; dy += ey; a += b * n / (1 + dx * dx + dy * dy); b *= .5; x, y = (.8 * x - .6 * y) * 2, (.6 * x + .8 * y) * 2
    return a
def land(name, z0, z1, wid, nx, nz, H, scale, sd, env):
    xs, zs = np.meshgrid(np.linspace(-wid, wid, nx), np.linspace(z0, z1, nz)); h = terr(xs / scale + 40, zs / scale + 40, sd); h = (h - h.min()) / (h.max() - h.min()); t = (zs - z0) / (z1 - z0); y = H * h * env(xs / -zs, t); me = bpy.data.meshes.new(name); co = np.stack([-xs, zs, y], -1).astype(np.float32)
    me.vertices.add(nx * nz); me.vertices.foreach_set("co", co.ravel()); a = np.arange(nx * nz).reshape(nz, nx); q = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4); v0, v1, v3 = co.reshape(-1, 3)[q[0, 0]], co.reshape(-1, 3)[q[0, 1]], co.reshape(-1, 3)[q[0, 3]]; q = q if np.cross(v1 - v0, v3 - v0)[2] > 0 else q[:, ::-1]; n = len(q)
    me.loops.add(n * 4); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n) * 4); me.polygons.foreach_set("loop_total", np.full(n, 4)); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o, xs, zs, y
def ground(name, tree, snow, S):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = .9; p.inputs["Specular IOR Level"].default_value = .15; g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0]); ns = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], ns.inputs[0])
    def no(s, d=10, sq=1): mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, sq); L.new(g.outputs["Position"], mp.inputs[0]); q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = s; q.inputs["Detail"].default_value = d; q.inputs["Roughness"].default_value = .62; L.new(mp.outputs[0], q.inputs[0]); return q.outputs[0]
    def mm(op, a, b_): q = N.new("ShaderNodeMath"); q.operation = op; [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", w) for i, w in enumerate((a, b_))]; return q.outputs[0]
    def ss(v, a, b_): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; L.new(v, q.inputs[0]); q.inputs[1].default_value = a; q.inputs[2].default_value = b_; return q.outputs[0]
    def mix(f, a, b_): q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; L.new(f, q.inputs[0]); [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", [(c / 255) ** 2.2 for c in w] + [1]) for i, w in ((6, a), (7, b_))]; return q.outputs[2]
    rock = mix(ss(no(12 / S, 12, 5), .4, .62), (84, 78, 74), (142, 130, 118)); rock = mix(ss(no(50 / S, 6), .42, .66), rock, (62, 58, 60)); scree = mix(no(30 / S), (136, 124, 104), (112, 104, 88)); wood = mix(ss(no(260 / S, 6), .4, .6), (22, 34, 22), (58, 74, 38)); meadow = mix(no(20 / S), (104, 108, 62), (78, 92, 50))
    nz, hh = ns.outputs[2], mm("ADD", sp.outputs[2], mm("MULTIPLY", mm("SUBTRACT", no(9 / S, 9), .5), S * .5)); c = mix(ss(nz, .66, .82), rock, scree); c = mix(mm("MULTIPLY", mm("SUBTRACT", 1, ss(hh, tree * 1.0, tree * 1.45)), ss(nz, .5, .7)), c, meadow); c = mix(mm("MULTIPLY", mm("SUBTRACT", 1, ss(hh, tree * .72, tree * 1.02)), ss(mm("ADD", nz, mm("MULTIPLY", no(40 / S), .3)), .74, .86)), c, wood)
    if snow: c = mix(mm("MULTIPLY", ss(hh, snow, snow * 1.35), ss(mm("ADD", nz, mm("MULTIPLY", mm("SUBTRACT", no(60 / S, 8), .5), .25)), .6, .74)), c, (236, 240, 248))
    L.new(c, p.inputs["Base Color"]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .75; bp.inputs["Distance"].default_value = S * .02; L.new(no(110 / S, 12), bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"]); return m
q_ = 1 if FULL else .6; gap = lambda u, w, k: 1 - k * np.exp(-((u - SX) / w) ** 2); up = lambda t, a: np.clip(t / a, 0, 1) ** 1.2 * (1 - .55 * np.clip((t - .7) / .3, 0, 1))
o1, X1, Z1, Y1 = land("near", -900, -2300, 2200, int(700 * q_), int(300 * q_), 330, 620, 5, lambda u, t: up(t, .8) * gap(u, .1, .35)); o1.data.materials.append(ground("mnear", 900, 0, 260))
o2, *_ = land("mid", -2300, -4800, 3800, int(1300 * q_), int(560 * q_), 980, 1500, 31, lambda u, t: up(t, .75) * gap(u, .09, .5) * (1 - .25 * np.exp(-((u - .03) / .06) ** 2))); o2.data.materials.append(ground("mmid", 330, 640, 900))
o3, *_ = land("far", -5200, -11000, 7600, int(1900 * q_), int(800 * q_), 2750, 3300, 57, lambda u, t: up(t, .6) * gap(u, .07, .42)); o3.data.materials.append(ground("mfar", 420, 820, 2400))
for i in range(5200 if FULL else 2600):
    k = random.randrange(int(Z1.shape[0] * .85)); l = random.randrange(Z1.shape[1]); o = bpy.data.objects.new("t", random.choice(T_[:4] if random.random() < .8 else T_[4:])); o.location = B(X1[k, l], Y1[k, l] - 1.5, Z1[k, l]); s = random.uniform(.9, 1.7); o.scale = (s, s, s * random.uniform(1, 1.3)); o.rotation_euler = (0, 0, random.uniform(0, 6)); sc.collection.objects.link(o)
# мокрый бетон: лужи в низинках, в них небо и солнце
for m_, w0 in ((CONC, .5), (ASPH, .46), (PAINT, .52), (YEL, .52), (JOINT, .5)):
    N, L = m_.node_tree.nodes, m_.node_tree.links; p = N["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry"); a_ = N.new("ShaderNodeTexNoise"); a_.inputs["Scale"].default_value = .045; a_.inputs["Detail"].default_value = 7; a_.inputs["Roughness"].default_value = .55; L.new(g.outputs["Position"], a_.inputs[0]); r_ = N.new("ShaderNodeMapRange"); r_.interpolation_type = "SMOOTHSTEP"; r_.inputs[1].default_value = w0; r_.inputs[2].default_value = w0 + .07; r_.inputs[3].default_value = .42; r_.inputs[4].default_value = .035; L.new(a_.outputs[0], r_.inputs[0]); L.new(r_.outputs[0], p.inputs["Roughness"]); p.inputs["Specular IOR Level"].default_value = .5
    dk = N.new("ShaderNodeMapRange"); dk.inputs[1].default_value = w0 - .06; dk.inputs[2].default_value = w0 + .06; dk.inputs[3].default_value = .8; dk.inputs[4].default_value = .34; L.new(a_.outputs[0], dk.inputs[0]); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; old = p.inputs["Base Color"].links[0].from_socket; L.new(old, vm.inputs[0]); L.new(dk.outputs[0], vm.inputs[3]); L.new(vm.outputs[0], p.inputs["Base Color"])
    b2 = N.new("ShaderNodeTexNoise"); b2.inputs["Scale"].default_value = 1.4; b2.inputs["Detail"].default_value = 8; L.new(g.outputs["Position"], b2.inputs[0]); bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .05; st = N.new("ShaderNodeMapRange"); st.inputs[1].default_value = w0; st.inputs[2].default_value = w0 + .07; st.inputs[3].default_value = .5; st.inputs[4].default_value = .02; L.new(a_.outputs[0], st.inputs[0]); L.new(st.outputs[0], bp.inputs["Strength"]); L.new(b2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"])
# небо заката: у солнца золото, выше синева, облака с горящим краем
SUN = B(SX, SY, -1).normalized(); wn = sc.world.node_tree; N, L = wn.nodes, wn.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
def ma(op, a, b_=0.0, cl=False): q = N.new("ShaderNodeMath"); q.operation = op; q.use_clamp = cl; [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", w) for i, w in enumerate((a, b_))]; return q.outputs[0]
def ramp(v, *st): q = N.new("ShaderNodeValToRGB"); e = q.color_ramp.elements; e[0].position, e[1].position = st[0][0], st[-1][0]; e[0].color, e[1].color = (*st[0][1], 1), (*st[-1][1], 1); [setattr(e.new(a), "color", (*c, 1)) for a, c in st[1:-1]]; L.new(v, q.inputs[0]); return q.outputs[0]
def mixc(f, a, b_, bl="MIX"): q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = bl; [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", w) for i, w in ((0, f), (6, a), (7, b_))]; return q.outputs[2]
dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; L.new(tc.outputs["Generated"], dt.inputs[0]); dt.inputs[1].default_value = SUN; ca = ma("MAXIMUM", dt.outputs["Value"], 0); near = ma("POWER", ca, 26); halo = ma("POWER", ca, 420)
base = ramp(ma("MAXIMUM", sp.outputs[2], 0), (0, (.98, .56, .3)), (.09, (.86, .52, .38)), (.17, (.5, .42, .5)), (.3, (.14, .25, .5)), (1, (.04, .1, .32))); base = mixc(ma("MULTIPLY", near, .75), base, (1.5, .82, .36, 1))
zz = ma("ADD", ma("MAXIMUM", sp.outputs[2], 0), .13); cb = N.new("ShaderNodeCombineXYZ"); L.new(ma("DIVIDE", sp.outputs[0], zz), cb.inputs[0]); L.new(ma("DIVIDE", sp.outputs[1], zz), cb.inputs[1])
def cloud(off): mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = off; mp.inputs["Scale"].default_value = (.62, 1.15, 1); L.new(cb.outputs[0], mp.inputs[0]); q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 1.25; q.inputs["Detail"].default_value = 13; q.inputs["Roughness"].default_value = .6; L.new(mp.outputs[0], q.inputs[0]); return q.outputs[0]
c1, c2 = cloud((5.3, 2.2, 0)), cloud((5.3 + SX * -.7, 2.2 + .09, 0)); den = ma("MULTIPLY", ma("SUBTRACT", c1, .47), 6, True); lit = ma("ADD", ma("MULTIPLY", ma("SUBTRACT", c1, c2), 5), .45, True)
cl = ramp(lit, (0, (.2, .17, .27)), (.45, (.55, .33, .34)), (.75, (1.25, .62, .34)), (1, (1.9, 1.15, .62))); cl = mixc(ma("MULTIPLY", near, .8), cl, (2.6, 1.5, .7, 1)); sky = mixc(ma("MULTIPLY", den, .92), base, cl); sky = mixc(halo, sky, (9, 5.2, 2.2, 1)); L.new(sky, N["Background"].inputs[0]); N["Background"].inputs[1].default_value = 1
def sunl(d, e, col, an): s = bpy.data.lights.new("s", "SUN"); s.energy = e; s.angle = an; s.color = col; o = bpy.data.objects.new("s", s); o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o
main, side = sunl(SUN, 5.5, (1, .66, .36), .012), sunl(B(-1, .42, .12).normalized(), 7.5, (1, .64, .38), .01)
far_ = bpy.data.collections.new("far"); rest = bpy.data.collections.new("rest"); [far_.objects.link(o) for o in (o1, o2, o3)]; [rest.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and o not in (o1, o2, o3)]; main.light_linking.receiver_collection = rest; side.light_linking.receiver_collection = far_
fill = sunl(B(.5, .7, .9).normalized(), .55, (.72, .82, 1), .8); fill.light_linking.receiver_collection = rest
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = B(0, 10, 40); cam.rotation_euler = B(0, 0, -1).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = 2 * math.atan(.5); cam.data.shift_y = .1125; cam.data.clip_start = 100; cam.data.clip_end = 20000
cam.data.clip_end = 30000; W_ = 2048 if FULL else 1100; sc.render.resolution_x, sc.render.resolution_y = W_, round(W_ / 2.4)
sys.path.insert(0, ROOT + "/tools/icons"); import film; film.shoot(sc, ROOT + ("/art/base/view.png" if FULL else "/shots/view.png"), sun=(SX, SY), cam=cam, haze=[(1500, 16000, .48, 1.25)], tint=((.36, .33, .49), (1.2, .58, .27)), rays=.32, sat=1.4); print("ГОТОВО")
