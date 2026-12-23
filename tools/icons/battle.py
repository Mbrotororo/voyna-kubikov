"""Картинка загрузки: Т-90М крупно справа, взрыв дома в середине, вторая машина слева, самолёты с дымом на закате. 1 единица = 10 см.
Сначала модели: build.py -- t90 blend t90m 12 28 ; btr blend btr82 4 -10 ; su27 blend su27 air ; mi24 blend mi24 air. Потом: blender -b --factory-startup -P tools/icons/battle.py -- draft|full"""
import os, sys, math, random, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); FULL = sys.argv[-1] == "full"; SELF = HERE + "/render.py"
exec(compile(open(SELF, encoding="utf-8").read().split('if __name__ == "__main__"')[0].replace("os.path.abspath(__file__)", "os.path.abspath(SELF)"), "render", "exec")); from mathutils import noise as mn
sc = reset(); random.seed(11); np.random.seed(11); B = lambda x, y, z: V((-x, z, y)); rad = math.radians; pi = math.pi; ART = ROOT + "/art/machines/"; add = sc.collection.objects.link
sc.render.film_transparent = False; sc.cycles.samples = 120 if FULL else 28; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 2 if FULL else 1; sc.cycles.volume_step_rate = .22 if FULL else .5; sc.cycles.volume_max_steps = 700; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .05
SX, SY = -.36, .105                                                                 # солнце в кадре
src = open(ROOT + "/tools/base/view.py", encoding="utf-8").read(); cutx = lambda a, b_: exec(compile(src[src.index(a):src.index(b_)], "view", "exec"), globals()); cutx("def mt(n, c", "def slab("); cutx("def fir(seed)", "for i in range(1500)"); cutx("def vn(x", "q_ = 1 if FULL")
q_ = 1 if FULL else .55; gap = lambda u, w, k, c_=SX: 1 - k * np.exp(-((u - c_) / w) ** 2); up_ = lambda t, a: np.clip(t / a, 0, 1) ** 1.2 * (1 - .55 * np.clip((t - .7) / .3, 0, 1))
def machine(kind, x, z, rot, y=0, pitch=0, roll=0):
    with bpy.data.libraries.load(ART + kind + ("_air" if kind in ("su27", "mi24") else "") + ".blend") as (a, d): d.collections = [kind]
    e = bpy.data.objects.new(kind, None); add(e); L = []
    for o in d.collections[0].objects: L.append(o); add(o); m = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = M(); o.hide_render = False
    e.matrix_world = M.Translation(B(x, y, z)) @ M.Rotation(rad(rot), 4, "Z") @ M.Rotation(rad(-pitch), 4, "X") @ M.Rotation(rad(roll), 4, "Y"); return L
# ---- земля: поле с колеями, дальше холмы и горы
def gh(x, z): return mn.noise(V((x * .011, z * .011, 3.1))) * 5 + mn.noise(V((x * .04, z * .04, 7))) * 1.7 + mn.noise(V((x * .16, z * .16, 1))) * .5
HX, HZ, HR = 40, -84, 117; FL = [(HX, HZ, 52), (-104, -236, 44), (-40, -420, 46)]
def flat(x, z): return min([1] + [max(0, min(1, (math.hypot(x - a, z - c) - r * .72) / (r * .7))) for a, c, r in FL])
def field(x, z): return gh(x, z) * flat(x, z) - .25
def patch(name, x0, x1, z0, z1, nx, nz, mat, off=0):
    xs, zs = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz)); me = bpy.data.meshes.new(name); co = [B(x, field(x, z) + off, z) for x, z in zip(xs.ravel(), zs.ravel())]; a = np.arange(nx * nz).reshape(nz, nx); f = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4).tolist(); me.from_pydata(co, [], f); me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); o = bpy.data.objects.new(name, me); add(o); me.materials.append(mat); me.calc_loop_triangles()
    if me.polygons[0].normal.z < 0: me.flip_normals()
    return o
def earth():
    m = bpy.data.materials.new("earth"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; g = N.new("ShaderNodeNewGeometry"); P = g.outputs["Position"]
    def no(s, d=10, r=.6): q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = s; q.inputs["Detail"].default_value = d; q.inputs["Roughness"].default_value = r; L.new(P, q.inputs[0]); return q.outputs[0]
    def ss(v, a, b_, c=0, d=1): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; L.new(v, q.inputs[0]); [setattr(q.inputs[i + 1], "default_value", w) for i, w in enumerate((a, b_, c, d))]; return q.outputs[0]
    def mix(f, a, b_): q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; L.new(f, q.inputs[0]); [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", [(c / 255) ** 2.2 for c in w] + [1]) for i, w in ((6, a), (7, b_))]; return q.outputs[2]
    c = mix(ss(no(.05), .4, .62), (74, 58, 42), (112, 90, 62)); c = mix(ss(no(.022, 8), .5, .62), c, (84, 84, 48)); c = mix(ss(no(.9, 8), .55, .7), c, (52, 42, 32)); wet = ss(no(.018, 6, .5), .53, .6); w2 = N.new("ShaderNodeMath"); w2.operation = "MULTIPLY"; L.new(wet, w2.inputs[0]); w2.inputs[1].default_value = .55; c = mix(w2.outputs[0], c, (34, 28, 22)); L.new(c, p.inputs["Base Color"]); L.new(ss(wet, 0, 1, .92, .12), p.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 1.1; L.new(ss(wet, 0, 1, .9, .12), bp.inputs["Strength"]); L.new(no(.55, 13, .66), bp.inputs["Height"]); L.new(bp.outputs[0], p.inputs["Normal"]); return m
E_ = earth(); k = 1 if FULL else .6; patch("near", -150, 150, -260, 6, int(620 * k), int(560 * k), E_); patch("midf", -1500, 1500, -4200, -250, int(420 * k), int(520 * k), E_, -.4)
# следы гусениц
def ruts(cx, cz, rot, L_, gauge, w_):
    d = V((-math.sin(rad(rot)), 0, -math.cos(rad(rot)))); bm = bmesh.new(); s = V((d.z, 0, -d.x))
    for sd in (-1, 1):
        for i in range(int(L_ / 1.5)):
            c = V((cx, 0, cz)) - d * (i * 1.5 + 6) + s * sd * gauge; bmesh.ops.create_cube(bm, size=1, matrix=M.Translation(B(c.x, max(field(c.x, c.z), -.3) + .12, c.z)) @ M.Rotation(rad(rot), 4, "Z") @ M.Diagonal((w_, .7, .5, 1)))
    me = bpy.data.meshes.new("rut"); bm.to_mesh(me); bm.free(); me.materials.append(mt("rut", (48, 38, 29), var=.3, sc_=.4)); add(bpy.data.objects.new("rut", me))
o1, *_ = land("near", -2600, -7000, 6400, int(700 * q_), int(300 * q_), 700, 1700, 5, lambda u, t: up_(t, .8) * gap(u, .16, .55)); o1.data.materials.append(ground("mnear", 2400, 0, 700))
o2, *_ = land("mid", -7000, -15000, 12000, int(1300 * q_), int(560 * q_), 2900, 4300, 31, lambda u, t: up_(t, .75) * gap(u, .14, .6)); o2.data.materials.append(ground("mmid", 950, 1900, 2600))
o3, *_ = land("far", -16000, -33000, 23000, int(1700 * q_), int(700 * q_), 7600, 9800, 57, lambda u, t: up_(t, .6) * gap(u, .1, .5)); o3.data.materials.append(ground("mfar", 1300, 2500, 7000))
for i in range(900 if FULL else 420): z = -900 - random.random() ** 1.3 * 2600; x = random.uniform(-1, 1) * (-z) * .7; o = bpy.data.objects.new("t", random.choice(T_)); o.location = B(x, field(x, z) - 2, z); s = random.uniform(2, 4.2); o.scale = (s, s, s * random.uniform(.9, 1.2)); o.rotation_euler = (0, 0, random.uniform(0, 6)); add(o) if abs(x / -z + .1) > .13 or z < -1700 else None
# трава пучками и камни у камеры
def tuft(sd):
    R_ = random.Random(sd); bm = bmesh.new()
    for i in range(26):
        a, r = R_.uniform(0, 6.3), R_.uniform(0, 1.5); h = R_.uniform(1.4, 4.4); l = R_.uniform(.3, 1.7); p = V((math.cos(a) * r, math.sin(a) * r, -.3)); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)) * .09; v = [bm.verts.new(p + s), bm.verts.new(p - s), bm.verts.new(p + d * l * .35 - s * .7 + V((0, 0, h * .62))), bm.verts.new(p + d * l * .35 + s * .7 + V((0, 0, h * .62))), bm.verts.new(p + d * l + V((0, 0, h)))]; bm.faces.new(v[:4]); bm.faces.new((v[3], v[2], v[4]))
    me = bpy.data.meshes.new("tuft"); bm.to_mesh(me); me.materials.append(GR[sd % 2]); return me
GR = [mt("gr1", (126, 108, 64), var=.4, sc_=.3, c2=(158, 132, 84)), mt("gr2", (92, 90, 50), var=.4, sc_=.3, c2=(128, 112, 64))]; TF = [tuft(i) for i in range(8)]; RK = []
for i in range(5):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    for v in bm.verts: v.co *= 1 + mn.noise(v.co * 1.3 + V((i * 9, 0, 0))) * .7; v.co.z *= .6
    me = bpy.data.meshes.new("rk"); bm.to_mesh(me); me.materials.append(mt("rk", (104, 96, 86), var=.35, sc_=.5)); RK.append(me)
n = 0
while n < (6500 if FULL else 2600):
    z = -8 - random.random() ** 1.7 * 330; x = random.uniform(-1, 1) * (-z * .66 + 8); g = mn.noise(V((x * .03, z * .03, 21))); n += 1
    if flat(x, z) < .25 or g < random.uniform(-.35, .25): continue
    o = bpy.data.objects.new("g", random.choice(TF)); s = random.uniform(.5, 1.25); o.scale = (s, s, s * random.uniform(.6, 1.15)); o.location = B(x, field(x, z), z); o.rotation_euler = (0, 0, random.uniform(0, 6)); add(o)
for i in range(420): z = -9 - random.random() ** 1.5 * 260; x = random.uniform(-1, 1) * (-z * .66 + 6); s = random.random() ** 4 * 1.8 + .16; o = bpy.data.objects.new("r", random.choice(RK)); o.scale = (s, s, s); o.location = B(x, field(x, z) + s * .1, z); o.rotation_euler = (0, 0, random.uniform(0, 6)); add(o)
# ---- техника
hero = machine("t90m", HX, HZ, HR); ruts(HX, HZ, HR, 260, 13, 5.8)
btr = machine("btr82", -96, -236, 146); far_t = machine("t90m", -40, -420, 118)
su1 = machine("su27", -480, -1150, 62, 410, 7, -30); su2 = machine("su27", -560, -1900, 66, 850, 9, -26); mi = machine("mi24", 330, -780, 138, 330, -6, 6)
if FULL:
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.frame_set(1)
    for o in mi:
        if "rotor" in o.name:
            ax = 0 if "tail" in o.name else 2; r0 = o.rotation_euler[ax]
            for f in (0, 2): o.rotation_euler[ax] = r0 + rad(22) * (f - 1); o.keyframe_insert("rotation_euler", index=ax, frame=f)
            [setattr(kp, "interpolation", "LINEAR") for fc in o.animation_data.action.fcurves for kp in fc.keyframe_points]
    sc.frame_set(1)
# ---- дом из наших кубиков, взрыв и летящие кубики
EX = (-95, -760); load("house2", M.Translation(B(EX[0], 0, EX[1])) @ M.Rotation(rad(24), 4, "Z") @ M.Scale(2.8, 4), 0)[1](False); load("house2", M.Translation(B(-560, 0, -1080)) @ M.Rotation(rad(-30), 4, "Z") @ M.Scale(2.8, 4), 0)[1](False)
hx = [mt("d%d" % i, c, var=.2, sc_=.2) for i, c in enumerate(((184, 150, 92), (150, 150, 146), (126, 74, 52), (212, 206, 194), (60, 52, 46)))]; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); CB = []
for m in hx: me = bpy.data.meshes.new("cb"); bm.to_mesh(me); me.materials.append(m); CB.append(me)
for i in range(340):
    d = V((random.gauss(0, 1), random.gauss(0, 1), abs(random.gauss(0, 1)) * .9 + .12)).normalized(); r = random.uniform(60, 230) * random.uniform(.7, 1); o = bpy.data.objects.new("fly", random.choice(CB)); s = 2.8 * random.choice((1, 1, 1, 2, 2, 3)); o.scale = (s, s * random.choice((1, 1, 2)), s); o.location = B(EX[0], 62, EX[1]) + d * r + V((0, 0, -r * r * .0011)); o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]; o.location.z = max(o.location.z, 1.4); add(o)
for i in range(300): x, z = random.gauss(-60, 90), random.uniform(-680, -110); s = random.choice((2.8, 2.8, 2.8, 5.6)); o = bpy.data.objects.new("lie", random.choice(CB)); o.scale = (s, s, s); o.location = B(x, field(x, z) + s * .3, z); o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]; add(o) if flat(x, z) > .6 else None
def vol(name, dens, cen, rr, ns_, thr, soft, col, fire=0.0, aniso=.2, sq=(1, 1, 1), seed=0.0, temp=.62, tube=None):
    """Клубы: шар (или труба) с рваным краем. fire добавляет огонь в середине и в щелях."""
    if tube: ob = tube
    else: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=20, location=cen); ob = bpy.context.object; ob.scale = [rr * 1.35 * s for s in sq]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Anisotropy"].default_value = aniso; g = N.new("ShaderNodeNewGeometry"); P = g.outputs["Position"]
    def ma(op, a, b_=0.0, cl=False): q = N.new("ShaderNodeMath"); q.operation = op; q.use_clamp = cl; [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", w) for i, w in enumerate((a, b_))]; return q.outputs[0]
    def vm(op, a, b_): q = N.new("ShaderNodeVectorMath"); q.operation = op; [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", w) for i, w in enumerate((a, b_))]; return q
    def no(s, d, r, off=0, dist=0): mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (seed + off, seed * 1.7, off * 2.1); L.new(P, mp.inputs[0]); q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = s; q.inputs["Detail"].default_value = d; q.inputs["Roughness"].default_value = r; q.inputs["Distortion"].default_value = dist; L.new(mp.outputs[0], q.inputs[0]); return q.outputs[0]
    if tube: f = ma("ADD", no(ns_, 6, .62), 0.0); w = f
    else: p = vm("DIVIDE", vm("SUBTRACT", P, tuple(cen)).outputs[0], tuple(rr * s for s in sq)); r = vm("LENGTH", p.outputs[0], (0, 0, 0)).outputs["Value"]; n1 = no(ns_ / rr, 9, .6, dist=.35); w = ma("ADD", ma("SUBTRACT", 1, r), ma("MULTIPLY", ma("SUBTRACT", n1, .5), 2.4))
    k_ = N.new("ShaderNodeMapRange"); k_.interpolation_type = "SMOOTHSTEP"; L.new(w, k_.inputs[0]); k_.inputs[1].default_value = thr; k_.inputs[2].default_value = thr + soft; L.new(ma("MULTIPLY", k_.outputs[0], dens), v.inputs["Density"]); v.inputs["Color"].default_value = (*col, 1)
    if fire:
        t = ma("ADD", ma("SUBTRACT", temp, r), ma("MULTIPLY", ma("SUBTRACT", no(ns_ * 1.25 / rr, 8, .62, 9.3, .5), .5), 2.5)); rp = N.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position, e[1].position = .12, .95; e[0].color, e[1].color = (0, 0, 0, 1), (1, .9, .42, 1)
        for a, c in ((.3, (.34, .075, .002)), (.48, (1, .37, .015)), (.7, (1, .62, .07))): e.new(a).color = (*c, 1)
        L.new(t, rp.inputs[0]); L.new(rp.outputs[0], v.inputs["Emission Color"]); L.new(ma("MULTIPLY", k_.outputs[0], fire), v.inputs["Emission Strength"])
    L.new(v.outputs[0], N["Material Output"].inputs["Volume"]); ob.data.materials.clear(); ob.data.materials.append(m); return ob
E0 = lambda x, y, z: tuple(B(EX[0] + x, y, EX[1] + z))
vol("ball", .16, E0(10, 105, 30), 92, 2.3, .12, .3, (.05, .042, .038), 1.0, seed=3, temp=.8); vol("ball2", .16, E0(-70, 70, 40), 55, 2.2, .12, .3, (.05, .042, .038), 1.0, seed=9, temp=.74); vol("ball3", .16, E0(84, 60, 50), 50, 2.2, .12, .3, (.05, .042, .038), 1.0, seed=14, temp=.74)
vol("cap", .09, E0(40, 250, -20), 105, 2.6, .1, .35, (.045, .04, .04), .25, sq=(1, 1, 1.1), seed=21, temp=.4); vol("plume", .05, E0(120, 400, -60), 130, 2.4, .1, .45, (.06, .055, .055), sq=(1.3, 1, 1), seed=33); vol("ring", .03, E0(0, 18, 60), 190, 5, .3, .5, (.5, .38, .27), sq=(1.25, 1, .2), seed=41)
def lamp(p, e, r, col): l = bpy.data.lights.new("f", "POINT"); l.energy = e; l.shadow_soft_size = r; l.color = col; o = bpy.data.objects.new("f", l); o.location = p; add(o); return o
lamp(E0(0, 120, 130), 2.2e7, 40, (1, .42, .12))
def mesh_curve(pts, r0, r1, res=10):
    cu = bpy.data.curves.new("tr", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 3; cu.use_fill_caps = True; s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4; s.resolution_u = res
    for i, (p, q) in enumerate(zip(s.points, pts)): p.co = (*q, 1); p.radius = r0 + (r1 - r0) * (i / (len(pts) - 1)) ** .7
    o = bpy.data.objects.new("tr", cu); add(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("trail", me); add(q); bpy.data.objects.remove(o); return q
def back(lst, k, side=0, up=0): e = lst[0].parent.matrix_world; return e @ B(side, 14 + up, k)
# хвосты осколков: огонь на конце, дым следом
for i in range(15):
    a = random.uniform(0, 6.28); el = random.uniform(.35, 1.2); v0 = random.uniform(150, 260); d = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * .6, math.sin(el))); P0 = V(E0(0, 60, 0)); path = [P0 + d * v0 * t + V((0, 0, -95 * t * t)) for t in np.linspace(1.15, .3, 7)]; t_ = mesh_curve(path, .8, 6); vol("spike", .12, None, 0, .16, .42, .2, (.28, .2, .15), seed=i, tube=t_); o = bpy.data.objects.new("hot", CB[4]); o.scale = (3, 3, 3); o.location = path[0]; add(o)
# дым за самолётами
for L_, sd, bend in ((su1, 5, 1), (su2, 6, -1)):
    pts = [back(L_, 104 + 1500 * t, bend * 520 * t * t, -260 * t * t) for t in np.linspace(0, 1, 9)]; vol("trail", .11, None, 0, .03, .33, .3, (.82, .78, .76), aniso=.45, seed=sd, tube=mesh_curve(pts, 4, 40, 14))
for i in range(5): d = B(1, 0, 0); vol("dust%d" % i, .02, B(HX + 34 + i * 13, 5 + i * 1.6, HZ - 34 - i * 11), 13 + i * 4, 2.4, .2, .7, (.55, .43, .31), sq=(1.4, 1, .6), seed=50 + i)
[vol("db%d" % i, .012, B(-90 + i * 20, 9, -266 - i * 24), 22 + i * 5, 2.4, .2, .7, (.55, .43, .31), sq=(1.4, 1, .6), seed=60 + i) for i in range(3)]
em = bpy.data.materials.new("trc"); em.use_nodes = True; N = em.node_tree.nodes; N["Principled BSDF"].inputs["Emission Color"].default_value = (1, .42, .1, 1); N["Principled BSDF"].inputs["Emission Strength"].default_value = 26
for i in range(9): f = i / 9; p0 = B(-250 + 60 * f, 60, -900); d = B(-.05 - .02 * math.sin(i * 2.1), .52, -.5).normalized(); a = p0 + d * (120 + 150 * i); q = mesh_curve([a, a + d * 22, a + d * 44, a + d * 60], 1.1, .7, 2); q.data.materials.clear(); q.data.materials.append(em)
# ---- небо и свет
wn = sc.world.node_tree; cutx("SUN = B(SX", "def sunl(") if False else None
s_ = src[src.index("SUN = B(SX"):src.index("def sunl(")]; exec(compile(s_, "sky", "exec"), globals()); cutx("def sunl(", "main, side =")
main = sunl(SUN, 6.0, (1, .62, .33), .012); key = sunl(B(-.72, .5, .62).normalized(), 2.6, (1, .74, .5), .12); fill = sunl(B(.45, .8, .5).normalized(), .5, (.66, .78, 1), .9); side = sunl(B(-1, .42, .12).normalized(), 7, (1, .64, .38), .01)
far_ = bpy.data.collections.new("far"); rest = bpy.data.collections.new("rest"); [far_.objects.link(o) for o in (o1, o2, o3)]; [rest.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and o not in (o1, o2, o3)]; [setattr(l.light_linking, "receiver_collection", rest) for l in (main, key, fill)]; side.light_linking.receiver_collection = far_
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); add(cam); sc.camera = cam; cam.location = B(0, 8.4, 0); cam.rotation_euler = B(0, 0, -1).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = 2 * math.atan(.62); cam.data.shift_y = .135; cam.data.clip_start = 1; cam.data.clip_end = 90000; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 74; cam.data.dof.aperture_fstop = 1.4
def mask():
    """Где клубы закрывают даль, дымку гор не накладываем: иначе огонь розовеет."""
    hid = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and not (o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(("ball", "cap", "plume", "ring", "trail")))]; [setattr(o, "hide_render", True) for o in hid]; q = (sc.cycles.samples, sc.render.use_motion_blur, sc.render.filepath); sc.render.film_transparent = True; sc.cycles.samples = 12; sc.render.resolution_percentage = 50; f = ROOT + "/shots/_mask.png"; sc.render.use_motion_blur = False; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    sc.render.film_transparent = False; sc.render.resolution_percentage = 100; sc.cycles.samples, sc.render.use_motion_blur, sc.render.filepath = q; sc.render.image_settings.color_mode = "RGB"; [setattr(o, "hide_render", False) for o in hid]; im = bpy.data.images.load(f); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, 3]; return np.clip(film.samp(film.blur(a[..., None], 2), (np.arange(H_) + .5) / 2 - .5, (np.arange(W_) + .5) / 2 - .5, grid=True)[..., 0], 0, 1)
W_, H_ = (2048, 1152) if FULL else (1024, 576); sc.render.resolution_x, sc.render.resolution_y = W_, H_; sys.path.insert(0, HERE); import film; clear = mask()
film.shoot(sc, ROOT + ("/art/icons/battle.png" if FULL else "/shots/battle.png"), sun=(SX, SY), cam=cam, haze=[(700, 42000, .72, 1.1)], tint=((.42, .34, .44), (1.25, .62, .3)), rays=.4, sat=1.16, clear=clear); print("ГОТОВО битва")
