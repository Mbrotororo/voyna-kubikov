"""Набор для настоящего оружия: детали, материалы, запекание, проверочные кадры, вывоз в glb.
Единица = 100 мм. Дуло смотрит в −Y, верх +Z, правая сторона −X, ось ствола проходит через ноль.
blender -b --factory-startup -P tools/guns/build.py -- [bake] [export] [quick] ak74m …"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V, Matrix as M
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "art", "guns"); TEX = OUT + "/tex"; PREV = OUT + "/preview"; GLB = OUT + "/glb"
for d in (OUT, TEX, PREV, GLB): os.makedirs(d, exist_ok=True)
pi = math.pi
# имя: цвет, шероховатость, металл, цвет потёртости, сила потёртости
PAL = {
 "steel": ((84, 86, 90), .36, .85, (176, 178, 184), .7), "gun": ((52, 54, 58), .44, .6, (138, 140, 146), .7), "bolt": ((150, 152, 156), .28, 1, (226, 228, 232), .5),
 "poly": ((42, 43, 45), .6, 0, (80, 82, 84), .45), "polyd": ((33, 34, 36), .7, 0, (66, 68, 70), .4), "plum": ((76, 27, 22), .34, 0, (140, 70, 56), .4), "chk": ((36, 37, 39), .66, 0, (76, 78, 80), .4), "chkp": ((72, 26, 21), .4, 0, (136, 66, 52), .4), "boxg": ((44, 66, 48), .52, 0, (98, 120, 98), .5), "tin": ((74, 80, 52), .55, .25, (158, 158, 148), .8),
 "rubber": ((28, 28, 29), .92, 0, (40, 40, 42), .4), "hole": ((5, 5, 6), .9, 0, (5, 5, 6), 0), "brass": ((190, 138, 58), .28, 1, (246, 214, 140), .5), "copper": ((172, 92, 52), .3, 1, (236, 170, 120), .5),
 "mark": ((206, 208, 200), .7, 0, (206, 208, 200), 0), "red": ((160, 26, 24), .5, 0, (200, 90, 80), .3),
 "olive": ((70, 76, 46), .66, .1, (128, 132, 92), .6), "olived": ((50, 56, 34), .7, .1, (104, 108, 74), .5), "tan": ((166, 138, 96), .66, 0, (210, 184, 142), .6),
 "wood": ((128, 58, 22), .36, 0, (182, 112, 58), .4), "woodl": ((156, 104, 58), .56, 0, (200, 150, 100), .5), "lens": ((26, 58, 96), .04, .2, (26, 58, 96), 0),
 "glove": ((74, 68, 54), .92, 0, (112, 104, 84), .35), "gloved": ((34, 33, 32), .72, 0, (70, 68, 64), .4), "sleeve": ((92, 96, 68), .95, 0, (126, 130, 98), .25), "sleeved": ((74, 78, 54), .95, 0, (110, 114, 84), .3),
 "glass": ((72, 96, 60), .1, 0, (120, 150, 110), .2), "cloth": ((176, 164, 138), .95, 0, (200, 190, 168), .2), "orange": ((206, 92, 24), .5, .1, (240, 160, 100), .5), "yellow": ((206, 160, 32), .5, .1, (240, 210, 120), .5), "white": ((214, 214, 208), .6, 0, (190, 190, 186), .3), "smoke": ((92, 80, 66), .22, 0, (130, 116, 98), .25), "brown": ((74, 62, 44), .6, 0, (112, 98, 74), .4),
}
MATS = {}; PARTS = {}


def mat(n):
    if n in MATS: return MATS[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; MATS[n] = m; return m


def done(bm, g, pal, bevel=0.0, seg=2, sharp=32):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if bevel:
        e = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > math.radians(sharp)]
        if e: bmesh.ops.bevel(bm, geom=e, offset=bevel, offset_type="OFFSET", segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(g); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(sharp)); me.materials.append(mat(pal))
    o = bpy.data.objects.new(g + "_p", me); bpy.context.scene.collection.objects.link(o); PARTS.setdefault(g, []).append(o); return o


def rot(v): return V((0, 0, 1)).rotation_difference(V(v).normalized()).to_matrix().to_4x4()
RX = lambda d: M.Rotation(math.radians(d), 4, "X")
RY = lambda d: M.Rotation(math.radians(d), 4, "Y")


def box(g, p, c, s, r=None, bevel=.012, seg=1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.transform(bm, matrix=M.Translation(V(c)) @ (r or M()) @ M.Diagonal((*s, 1)), verts=bm.verts); return done(bm, g, p, bevel, seg)


def cyl(g, p, a, b, r0, r1=None, n=24, bevel=.006):
    a, b = V(a), V(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r0, radius2=r0 if r1 is None else r1, depth=(b - a).length)
    bmesh.ops.transform(bm, matrix=M.Translation((a + b) / 2) @ rot(b - a), verts=bm.verts); return done(bm, g, p, bevel, 1, 40)


def lathe(g, p, prof, z, x=0, n=32, flute=None):
    """Тело вращения вдоль Y: prof = [(y, r)…]. flute = (число, глубина, y0, y1) — долы."""
    bm = bmesh.new(); R = []
    for y, r in prof:
        ring = []
        for i in range(n):
            a = 2 * pi * i / n; q = r
            if flute and flute[2] >= y >= flute[3]:
                w = math.cos(a * flute[0]); q = r - flute[1] * max(0, w) ** .6
            ring.append(bm.verts.new((x + q * math.sin(a), y, z + q * math.cos(a))))
        R.append(ring)
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return done(bm, g, p, 0, 1, 34)


def prism(g, p, pts, hw, x0=0.0, bevel=.03, seg=2, taper=None):
    """Профиль YZ, толщина ±hw; taper(y, z) — множитель толщины."""
    bm = bmesh.new(); vs = [bm.verts.new((x0 - hw, y, z)) for y, z in pts]; f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=V((2 * hw, 0, 0)), verts=[q for q in r["geom"] if isinstance(q, bmesh.types.BMVert)])
    if taper:
        for q in bm.verts: q.co.x = x0 + (q.co.x - x0) * taper(q.co.y, q.co.z)
    return done(bm, g, p, bevel, seg, 28)


def tube(g, p, pts, r, n=12):
    pts = [V(q) for q in pts]; bm = bmesh.new(); R = []; up = V((1, 0, 0))
    for i, q in enumerate(pts):
        ax = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = up - ax * up.dot(ax)
        if u.length < .1: u = V((0, 0, 1)) - ax * ax.z   # кольца идут друг за другом без перекрута: каждое берёт поворот прошлого
        u.normalize(); up = u; w = ax.cross(u); rr = r[i] if isinstance(r, (list, tuple)) else r
        R.append([bm.verts.new(q + (u * math.cos(2 * pi * k / n) + w * math.sin(2 * pi * k / n)) * rr) for k in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return done(bm, g, p, 0, 1, 40)


def ball(g, p, c, r, n=12, s=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=r); bmesh.ops.transform(bm, matrix=M.Translation(V(c)) @ M.Diagonal((*s, 1)), verts=bm.verts); return done(bm, g, p, 0)


def screw(g, x, y, z, r=.026, p="gun"):
    s = 1 if x > 0 else -1
    cyl(g, p, (x, y, z), (x + s * .014, y, z), r, n=12, bevel=0); cyl(g, "hole", (x + s * .0135, y, z), (x + s * .0155, y, z), r * .5, n=6, bevel=0)



def loft(g, p, secs, bevel=0.0, seg=1, sharp=32):
    """Сечения вдоль Y: [(y, [(x, z)…])…], во всех одинаковое число точек."""
    bm = bmesh.new(); R = [[bm.verts.new((x, y, z)) for x, z in s] for y, s in secs]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return done(bm, g, p, bevel, seg, sharp)


def arch(w, z0, z1, k=.5, n=10, x0=0.0):
    """Сечение: плоский низ, круглый верх. w половина ширины, k доля высоты под скругление."""
    h = (z1 - z0) * k; P = [(x0 + w, z0), (x0 + w, z1 - h)]
    P += [(x0 + w * math.cos(pi * i / n), z1 - h + h * math.sin(pi * i / n)) for i in range(1, n)]
    return P + [(x0 - w, z1 - h), (x0 - w, z0)]


def rivet(g, y, z, x, r=.035, p="gun"):
    s = 1 if x > 0 else -1; cyl(g, p, (x - s * .01, y, z), (x + s * .012, y, z), r, r * .82, 14, .003)


def hole(g, y, z, x, r):
    s = 1 if x > 0 else -1; cyl(g, "hole", (x - s * .02, y, z), (x + s * .002, y, z), r, n=16, bevel=0)


def cut(o, *tools):
    """Вычесть из детали o другие (они исчезают)."""
    for t in tools:
        md = o.modifiers.new("b", "BOOLEAN"); md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = t
        bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.modifier_apply(modifier="b")
        for L in PARTS.values():
            if t in L: L.remove(t)
        bpy.data.objects.remove(t)
    o.data.set_sharp_from_angle(angle=math.radians(32)); return o


def nodes():
    for n, m in MATS.items():
        col, rg, me, wc, ws = PAL[n]; t = m.node_tree; N = t.nodes; L = t.links; N.clear(); lin = lambda c: [(x / 255) ** 2.2 for x in c] + [1]
        out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); pr = N.new("ShaderNodeBsdfPrincipled"); img = N.new("ShaderNodeTexImage"); img.name = "IMG"
        geo = N.new("ShaderNodeNewGeometry"); bev = N.new("ShaderNodeBevel"); bev.samples = 6; bev.inputs["Radius"].default_value = .02; dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; L.new(bev.outputs[0], dot.inputs[0]); L.new(geo.outputs["Normal"], dot.inputs[1])
        ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = .16
        tc = N.new("ShaderNodeTexCoord"); n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 9; n1.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], n1.inputs["Vector"]); n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 130; n2.inputs["Detail"].default_value = 2; L.new(tc.outputs["Object"], n2.inputs["Vector"])
        def math_(op, a, b, c=False):
            q = N.new("ShaderNodeMath"); q.operation = op; q.use_clamp = c
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)): q.inputs[i].default_value = v
                elif v is not None: L.new(v, q.inputs[i])
            return q.outputs[0]
        edge = math_("MULTIPLY", math_("SUBTRACT", 1, dot.outputs["Value"]), 9, True); edge = math_("MULTIPLY", edge, math_("MULTIPLY", math_("SUBTRACT", n1.outputs["Fac"], .32), 3.6, True)); edge = math_("MULTIPLY", edge, ws, True)
        def mix(f, a, b, bt="MIX"):
            q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; q.blend_type = bt
            L.new(f, q.inputs[0]) if not isinstance(f, (int, float)) else setattr(q.inputs[0], "default_value", f)
            for i, v in ((6, a), (7, b)): (setattr(q.inputs[i], "default_value", v) if isinstance(v, list) else L.new(v, q.inputs[i]))
            return q.outputs[2]
        lo, hi = [x * .8 for x in lin(col)[:3]] + [1], [min(1, x * 1.22) for x in lin(col)[:3]] + [1]
        c = mix(math_("ADD", math_("MULTIPLY", n1.outputs["Fac"], .6), math_("MULTIPLY", n2.outputs["Fac"], .4)), lo, hi); c = mix(edge, c, lin(wc))
        occ = math_("ADD", math_("MULTIPLY", math_("POWER", ao.outputs["AO"], 1.5), .68), .32); cc = N.new("ShaderNodeCombineColor"); [L.new(occ, cc.inputs[i]) for i in range(3)]; c = mix(1.0, c, cc.outputs[0], "MULTIPLY")
        r = math_("ADD", math_("SUBTRACT", rg, math_("MULTIPLY", edge, .14)), math_("MULTIPLY", math_("SUBTRACT", n1.outputs["Fac"], .5), .22), True)
        mt = math_("ADD", me, math_("MULTIPLY", edge, .8 if me > .3 else 0), True)
        # фактура: насечка, волокна дерева, мелкая зернистость пластика и краски
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0]); hgt, force = n2.outputs["Fac"], .05 if n.startswith(("poly", "boxg", "tin", "olive", "rubber")) else .018
        if n.startswith("chk"):
            wv = lambda sg: math_("ABSOLUTE", math_("SINE", math_("MULTIPLY", math_("ADD", sep.outputs["Y"], math_("MULTIPLY", sep.outputs["Z"], sg)), 96), 0), 0)
            hgt = math_("MINIMUM", wv(.62), wv(-.62)); force = .3; c = mix(math_("MULTIPLY", math_("SUBTRACT", 1, hgt), .55, True), c, lin([x * .45 for x in col]))
        if n.startswith("wood"):
            mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (9, .55, 9); L.new(tc.outputs["Object"], mp.inputs["Vector"]); g1 = N.new("ShaderNodeTexNoise"); g1.inputs["Scale"].default_value = 3.2; g1.inputs["Detail"].default_value = 9; g1.inputs["Distortion"].default_value = 1.1; L.new(mp.outputs[0], g1.inputs["Vector"])
            gr = math_("MULTIPLY", math_("SUBTRACT", g1.outputs["Fac"], .4), 4.2, True); c = mix(math_("MULTIPLY", math_("SUBTRACT", 1, gr), .6, True), c, lin([x * .42 for x in col])); hgt, force = gr, .04
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = min(1, force * 2); bp.inputs["Distance"].default_value = .012; L.new(hgt, bp.inputs["Height"]); L.new(bev.outputs[0], bp.inputs["Normal"]); L.new(bp.outputs[0], pr.inputs["Normal"]); m["o"] = 1
        NET[n] = dict(t=t, out=out, em=em, pr=pr, img=img, col=c, rgh=r, met=mt)


NET = {}


def bake(o, name, px):
    sc = bpy.context.scene; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    for kind in ("col", "rgh", "met", "nrm"):
        im = bpy.data.images.new("%s_%s" % (name, kind), px, px); im.colorspace_settings.name = "sRGB" if kind == "col" else "Non-Color"
        for q in NET.values():
            q["img"].image = im; q["t"].nodes.active = q["img"]
            if kind == "nrm": q["t"].links.new(q["pr"].outputs[0], q["out"].inputs[0])
            else: q["t"].links.new(q[kind], q["em"].inputs[0]); q["t"].links.new(q["em"].outputs[0], q["out"].inputs[0])
        sc.cycles.samples = 12 if kind == "col" else 6; sc.render.bake.margin = 6
        bpy.ops.object.bake(type="NORMAL" if kind == "nrm" else "EMIT"); im.filepath_raw = "%s/%s_%s.png" % (TEX, name, kind); im.file_format = "PNG"; im.save()

def finish(gid, args, px=1024):
    """Склеить группы, развернуть, запечь, вывезти, снять."""
    sc = bpy.context.scene; O = {}
    for g, objs in [q for q in PARTS.items() if q[1]]:
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = o.data.name = gid + "_" + g; O[g] = o
    lo = [min(v.co[i] for o in O.values() for v in o.data.vertices) for i in range(3)]; hi = [max(v.co[i] for o in O.values() for v in o.data.vertices) for i in range(3)]
    print("GUN", gid, "длина %.0f высота %.0f ширина %.0f мм" % ((hi[1] - lo[1]) * 100, (hi[2] - lo[2]) * 100, (hi[0] - lo[0]) * 100), {g: sum(len(p.vertices) - 2 for p in o.data.polygons) for g, o in O.items()})
    import json; json.dump({"parts": {g: [[(min(v.co[i] for v in o.data.vertices) + max(v.co[i] for v in o.data.vertices)) / 2 for i in range(3)], [max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices) for i in range(3)]] for g, o in O.items()}, "lo": lo, "hi": hi}, open("%s/%s.json" % (GLB, gid), "w"))
    nodes()
    if "quick" in args:
        for n, q in NET.items(): col, rg, me = PAL[n][:3]; b = q["pr"]; b.inputs["Base Color"].default_value = [(x / 255) ** 2.2 for x in col] + [1]; b.inputs["Roughness"].default_value = rg; b.inputs["Metallic"].default_value = me; q["t"].links.new(b.outputs[0], q["out"].inputs[0])
    else:
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in O.values()]; bpy.context.view_layer.objects.active = next(iter(O.values()))
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0015, area_weight=.2); bpy.ops.object.mode_set(mode="OBJECT")
        if "bake" in args:
            sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; cp = []; bpy.ops.object.select_all(action="DESELECT")
            for o in O.values(): c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); o.hide_render = True; cp.append(c)
            for c in cp: c.select_set(True)
            bpy.context.view_layer.objects.active = cp[0]
            if len(cp) > 1: bpy.ops.object.join()
            big = bpy.context.view_layer.objects.active; bake(big, gid, px); bpy.data.objects.remove(big)
            for o in O.values(): o.hide_render = False
        m = bpy.data.materials.new("B_" + gid); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
        for kind, inp in (("col", "Base Color"), ("rgh", "Roughness"), ("met", "Metallic"), ("nrm", None)):
            q = t.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load("%s/%s_%s.png" % (TEX, gid, kind), check_existing=True); q.image.colorspace_settings.name = "sRGB" if kind == "col" else "Non-Color"
            if inp: t.links.new(q.outputs[0], b.inputs[inp])
            else: nn = t.nodes.new("ShaderNodeNormalMap"); t.links.new(q.outputs[0], nn.inputs["Color"]); t.links.new(nn.outputs[0], b.inputs["Normal"])
        for o in O.values():
            o.data.materials.clear(); o.data.materials.append(m)
            for p in o.data.polygons: p.material_index = 0
        if "export" in args:
            bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in O.values()]
            bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (GLB, gid), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_materials="NONE")
    # кадры: правый бок точно сбоку (сверять с фото), три четверти справа и слева
    sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 20; sc.view_settings.view_transform = "Standard"
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.66, .7, .76, 1); bg.inputs[1].default_value = 1.0
    for e, en, an in (((40, 0, -60), 4.5, 6), ((55, 0, 130), 2.4, 20), ((120, 0, -90), 1.2, 30)): l = bpy.data.lights.new("s", "SUN"); l.energy = en; l.angle = math.radians(an); q = bpy.data.objects.new("s", l); q.rotation_euler = [math.radians(x) for x in e]; sc.collection.objects.link(q)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    c = V([(a + b) / 2 for a, b in zip(lo, hi)]); L = max(hi[1] - lo[1], (hi[2] - lo[2]) * 2.2, (hi[0] - lo[0]) * 1.7)
    def shot(n, d, w, h, ortho=None, at=c):
        sc.render.resolution_x, sc.render.resolution_y = w, h; cam.data.type = "ORTHO" if ortho else "PERSP"
        if ortho: cam.data.ortho_scale = ortho
        cam.data.lens = 60; cam.location = at + V(d); cam.rotation_euler = (-V(d)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = "%s/%s_%s.png" % (PREV, gid, n); bpy.ops.render.render(write_still=True)
    shot("side", (-20, 0, 0), 1500, 520, max(L, (hi[2] - lo[2]) * 3) * 1.03); shot("right", (-L * 1.75, -L * .8, L * .5), 1400, 620); shot("left", (L * 1.65, L * 1.0, L * .6), 1400, 620)
