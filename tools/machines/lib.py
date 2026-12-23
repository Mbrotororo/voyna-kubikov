"""Подробная техника: гладкие модели, запечённая краска, та же форма из кубиков для пробоин.
blender -b --factory-startup -P tools/machines/build.py -- btr80 [shot] [bake] [export] [draft]
Оси как в игре: x вправо, y вверх, перед в −z. 1 единица = 1 дециметр = 1 кубик техники (в игре 0.357 стада)."""
import bpy, bmesh, math, os, sys, random, json
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = ROOT + "/art/machines"
pi = math.pi; rad = math.radians; R = random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
B = lambda x, y, z: V((-x, z, y))
U = lambda v: (-v.x, v.z, v.y)
# краска: цвет, шероховатость, металл, потёртость, грязь, номер кубика (Kit.I)
PAL = {
 "paint": ((92, 104, 66), .62, 0, .55, .6, 0), "pdark": ((58, 68, 44), .66, 0, .5, .6, 2), "plain": ((92, 104, 66), .62, 0, .5, .5, 1), "sand": ((176, 156, 114), .7, 0, .4, .5, 3),
 "rub": ((38, 37, 36), .92, 0, .15, .3, 7), "steel": ((84, 86, 88), .42, .8, .7, .4, 22), "bare": ((132, 134, 136), .34, .9, .4, .3, 8), "gun": ((44, 46, 48), .46, .5, .7, .2, 22), "blk": ((20, 20, 21), .7, 0, .2, .2, 18), "hole": ((4, 4, 5), .95, 0, 0, 0, 18),
 "glass": ((30, 66, 78), .08, 0, 0, .15, 9), "lens": ((236, 228, 200), .12, 0, 0, .1, 15), "red": ((168, 30, 22), .35, 0, .1, .2, 17), "amber": ((226, 120, 24), .3, 0, .1, .2, 23), "grill": ((40, 42, 38), .7, .2, .5, .5, 13),
 "track": ((66, 60, 54), .6, .5, .8, 1, 4), "tread": ((78, 72, 64), .5, .7, .9, .8, 5), "canv": ((112, 100, 70), .95, 0, .05, .6, 19), "wood": ((132, 92, 56), .85, 0, .2, .5, 14), "rope": ((96, 92, 82), .6, .5, .3, .6, 22), "white": ((214, 212, 202), .6, 0, .5, .4, 21), "yel": ((214, 164, 40), .55, 0, .5, .4, 20), "era": ((92, 104, 66), .7, 0, .6, .6, 10), "burn": ((52, 42, 36), .8, .3, .3, .6, 13),
}
CAMO = dict(c=((92, 104, 66), (54, 64, 42), (164, 146, 106)), size=15, seed=3, t=(.44, .6), dust=(150, 132, 102), mud=9)
MATS, PARTS = {}, {}
def mat(n):
    if n not in MATS: m = bpy.data.materials.new(n); m.use_nodes = True; MATS[n] = m
    return MATS[n]
def done(bm, g, p, bev=0.0, seg=1, sharp=32):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if bev:
        e = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > rad(sharp)]
        if e: bmesh.ops.bevel(bm, geom=e, offset=bev, offset_type="OFFSET", segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(g); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=rad(sharp)); me.materials.append(mat(p))
    o = bpy.data.objects.new(g, me); sc.collection.objects.link(o); PARTS.setdefault(g, []).append(o); return o
def rot(v): return V((0, 0, 1)).rotation_difference(V(v).normalized()).to_matrix().to_4x4()
def E_(ry=0, rx=0, rz=0): return M.Rotation(rad(ry), 4, "Z") @ M.Rotation(rad(rx), 4, "X") @ M.Rotation(rad(rz), 4, "Y")
def b(g, p, x, y, z, sx, sy, sz, ry=0, rx=0, rz=0, bev=.12, seg=1):
    """Коробка: середина, размеры, поворот вокруг y, x, z. rx > 0 поднимает зад."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.transform(bm, matrix=M.Translation(B(x, y, z)) @ E_(ry, rx, rz) @ M.Diagonal((sx, sz, sy, 1)), verts=bm.verts); return done(bm, g, p, min(bev, min(sx, sy, sz) * .3), seg)
def c(g, p, a, d, r, r1=None, n=16, bev=.05):
    a, d = B(*a), B(*d); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r1 is None else r1, depth=(d - a).length)
    bmesh.ops.transform(bm, matrix=M.Translation((a + d) / 2) @ rot(d - a), verts=bm.verts); return done(bm, g, p, min(bev, r * .3) if bev else 0, 1, 40)
def lathe(g, p, a, ax, prof, n=32, flute=None, bev=0, sharp=34, cap=True):
    """Тело вращения: точка a, направление оси ax, prof = [(вдоль оси, радиус)…]. flute(i, k, r) меняет радиус."""
    A, X = B(*a), B(*ax).normalized(); q = rot(X); u, w_ = q @ V((1, 0, 0)), q @ V((0, 1, 0)); bm = bmesh.new(); L = []
    for k, (t, r) in enumerate(prof): L.append([bm.verts.new(A + X * t + (u * math.cos(2 * pi * i / n) + w_ * math.sin(2 * pi * i / n)) * (flute(i, k, r) if flute else r)) for i in range(n)])
    for s, d in zip(L, L[1:]):
        for i in range(n): bm.faces.new((s[i], s[(i + 1) % n], d[(i + 1) % n], d[i]))
    if cap and prof[0][1] > .001: bm.faces.new(L[0])
    if cap and prof[-1][1] > .001: bm.faces.new(L[-1][::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); return done(bm, g, p, bev, 1, sharp)
def crv(P_, k=6):
    P_ = [V(q) for q in P_]; Q = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]; o = []
    for i in range(1, len(Q) - 2):
        for j in range(k): t = j / k; a, d, e, f = Q[i - 1:i + 3]; o.append(.5 * ((2 * d) + (e - a) * t + (2 * a - 5 * d + 4 * e - f) * t * t + (3 * d - a - 3 * e + f) * t ** 3))
    return o + [P_[-1]]
def w(g, p, pts, r, k=5, n=8):
    """Труба или трос по точкам. k = 0: прямые колена."""
    pts = [B(*q) for q in (crv(pts, k) if len(pts) > 2 and k else pts)]; bm = bmesh.new(); L = []; u = None
    for i, q in enumerate(pts):
        ax = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None: u = ax.orthogonal()
        u = (u - ax * u.dot(ax)).normalized(); w_ = ax.cross(u); L.append([bm.verts.new(q + (u * math.cos(2 * pi * j / n) + w_ * math.sin(2 * pi * j / n)) * r) for j in range(n)])
    for s, d in zip(L, L[1:]):
        for i in range(n): bm.faces.new((s[i], s[(i + 1) % n], d[(i + 1) % n], d[i]))
    bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); return done(bm, g, p, 0, 1, 50)
def plate(g, p, pts, th, bev=.1, seg=1):
    """Лист по углам (как в игре), толщина th наружу по нормали: обход против часовой, если смотреть снаружи."""
    P_ = [B(*q) for q in pts]; n = sum(((P_[i] - P_[0]).cross(P_[i + 1] - P_[0]) for i in range(1, len(P_) - 1)), V()).normalized(); bm = bmesh.new(); a = [bm.verts.new(q) for q in P_]; d = [bm.verts.new(q + n * th) for q in P_]; k = len(P_)
    bm.faces.new(a[::-1]); bm.faces.new(d); [bm.faces.new((a[i], a[(i + 1) % k], d[(i + 1) % k], d[i])) for i in range(k)]; return done(bm, g, p, bev, seg)
def loft(g, p, secs, bev=0.0, seg=1, sharp=24, cap=True):
    """Сечения вдоль z: [(z, [(x, y)…])…], везде поровну точек."""
    bm = bmesh.new(); L = [[bm.verts.new(B(x, y, z)) for x, y in s] for z, s in secs]; n = len(L[0])
    for s, d in zip(L, L[1:]):
        for i in range(n):
            try: bm.faces.new((s[i], s[(i + 1) % n], d[(i + 1) % n], d[i]))
            except ValueError: pass
    if cap: bm.faces.new(L[0]); bm.faces.new(L[-1][::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.002); return done(bm, g, p, bev, seg, sharp)
def mir(half): return [(x, y) for x, y in half] + [(-x, y) for x, y in reversed(half) if abs(x) > 1e-6]
def cut(o, *tools):
    for t in tools:
        md = o.modifiers.new("b", "BOOLEAN"); md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = t; bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.modifier_apply(modifier="b")
        [L.remove(t) for L in PARTS.values() if t in L]; bpy.data.objects.remove(t)
    o.data.set_sharp_from_angle(angle=rad(24)); return o
def bolts(g, a, d, n, r=.16, nr=None, p="paint", h=.12):
    """Ряд болтов от a до d; nr: куда торчат."""
    nr = V(nr or (0, 1, 0)).normalized()
    for i in range(n): t = i / max(1, n - 1); q = V(a) + (V(d) - V(a)) * t; bm = bmesh.new(); A = B(*q); X = B(*nr); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * .85, depth=h); bmesh.ops.transform(bm, matrix=M.Translation(A + X * h / 2) @ rot(X), verts=bm.verts); done(bm, g, p, 0)
def weld(g, pts, r=.09, p="paint"): return w(g, p, pts, r, 0, 5)
def handle(g, a, d, out, r=.11, p="paint"):
    a, d, o = V(a), V(d), V(out); return w(g, p, [tuple(a), tuple(a + o * .85 + (d - a) * .04), tuple(a + o + (d - a) * .14), tuple(d + o - (d - a) * .14), tuple(d + o * .85 - (d - a) * .04), tuple(d)], r, 3, 7)
def digits(g, p, s, at, size, right, up, th=.03):
    """Трафаретные цифры на броне: точка, куда вправо и вверх идёт строка."""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.resolution_u = 2; cu.offset = size * .02; o = bpy.data.objects.new("t", cu); sc.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); X, Y = B(*right).normalized(), B(*up).normalized(); Z = X.cross(Y); m = M((X, Y, Z)).transposed().to_4x4(); me.transform(M.Translation(B(*at) + Z * th) @ m); me.materials.clear(); me.materials.append(mat(p)); q = bpy.data.objects.new(g, me); sc.collection.objects.link(q); PARTS.setdefault(g, []).append(q); return q
# ---------- краска узлами ----------
NET = {}
def lin(q): return [(x / 255) ** 2.2 for x in q] + [1]
def shade():
    for n, m in MATS.items():
        col, rg, me, ws, gr, _ = PAL[n]; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); out.name = "OUT"; pr = N.new("ShaderNodeBsdfPrincipled"); pr.name = "PR"; img = N.new("ShaderNodeTexImage"); img.name = "IMG"; L.new(pr.outputs[0], out.inputs[0])
        def nd(k, **kw):
            q = N.new("ShaderNode" + k)
            for a, v in kw.items(): setattr(q, a, v)
            return q
        def ma(op, a, d=0.0, cl=False):
            q = nd("Math", operation=op, use_clamp=cl); [setattr(q.inputs[i], "default_value", v) if isinstance(v, (int, float)) else L.new(v, q.inputs[i]) for i, v in enumerate((a, d))]; return q.outputs[0]
        def mx(f, a, d, bt="MIX"):
            q = nd("Mix", data_type="RGBA", blend_type=bt)
            for i, v in ((0, f), (6, a), (7, d)): setattr(q.inputs[i], "default_value", v) if isinstance(v, (int, float, list)) else L.new(v, q.inputs[i])
            return q.outputs[2]
        def st(x, a, d): q = nd("MapRange", interpolation_type="SMOOTHSTEP"); L.new(x, q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value = a, d; return q.outputs[0]
        tc = nd("TexCoord").outputs["Object"]
        def ns(s, det=5, k=(1, 1, 1), off=0, ro=.5): mp = nd("Mapping"); mp.inputs["Scale"].default_value = k; mp.inputs["Location"].default_value = (off * 7.3, off * 3.1, off * 5.7); L.new(tc, mp.inputs[0]); q = nd("TexNoise"); q.inputs["Scale"].default_value = s; q.inputs["Detail"].default_value = det; q.inputs["Roughness"].default_value = ro; L.new(mp.outputs[0], q.inputs["Vector"]); return q.outputs["Fac"]
        geo = nd("NewGeometry"); sp = nd("SeparateXYZ"); L.new(tc, sp.inputs[0]); H = sp.outputs[2]; sn = nd("SeparateXYZ"); L.new(geo.outputs["Normal"], sn.inputs[0]); up = sn.outputs[2]
        big, fine, dot = ns(.18), ns(1.7, 6), ns(9, 2)
        if n in ("paint", "era"):
            c1, c2, c3 = [lin(q) for q in CAMO["c"]]; s = 1 / CAMO["size"]; e = ma("MULTIPLY", ma("SUBTRACT", fine, .5), .035); n1 = ma("ADD", ns(s, 1.2, (1, 1, .8), CAMO["seed"], .35), e); n2 = ma("ADD", ns(s * .9, 1.2, (1, 1, .8), CAMO["seed"] + 4, .35), e); a0, a1 = CAMO["t"]; k0 = mx(st(n1, a1 - .006, a1 + .006), c1, c2); k0 = mx(st(n2, a1 - .012, a1), k0, c3) if len(CAMO["c"]) > 2 else k0
            if CAMO.get("belly"): k0 = mx(ma("MULTIPLY", st(up, -.05, -.42), st(sp.outputs[2], CAMO.get("belly_y", 999) + 1, CAMO.get("belly_y", 999) - 1)), k0, lin(CAMO["belly"]))
        else: k0 = lin(col); q = nd("RGB"); q.outputs[0].default_value = k0; k0 = q.outputs[0]
        base = k0; k = mx(ma("ADD", ma("MULTIPLY", big, .55), ma("MULTIPLY", fine, .45)), [.70, .70, .69, 1], [1.28, 1.28, 1.26, 1]); c0 = mx(1.0, k0, k, "MULTIPLY"); c0 = mx(ma("MULTIPLY", st(up, .55, .95), .16 if n not in ("glass", "lens", "hole") else 0), c0, lin((196, 188, 160)))        # выгорела сверху
        bv = nd("Bevel", samples=4); bv.inputs["Radius"].default_value = .14; dt = nd("VectorMath", operation="DOT_PRODUCT"); L.new(geo.outputs["Normal"], dt.inputs[0]); L.new(bv.outputs[0], dt.inputs[1]); ed = ma("MULTIPLY", ma("MULTIPLY", ma("SUBTRACT", 1, dt.outputs["Value"]), 7, True), ma("MULTIPLY", ma("SUBTRACT", fine, .36), 4.5, True), True)
        ao = nd("AmbientOcclusion", samples=10); ao.inputs["Distance"].default_value = 3.2; occ = ma("SUBTRACT", 1, ao.outputs["AO"])
        if gr > 0:                              # подтёки вниз по бортам, грязь в углах, пыль снизу
            drip = st(ns(.55, 5, CAMO.get("drip", (1, 1, .09)), 2), .56, .74); c0 = mx(ma("MULTIPLY", ma("MULTIPLY", drip, ma("SUBTRACT", 1, st(up, .3, .8))), .42 * gr), c0, lin((44, 38, 30))); c0 = mx(ma("MULTIPLY", st(occ, .15, .85), .6 * gr), c0, lin((52, 44, 34)))
            hd = ma("SUBTRACT", 1, st(ma("ADD", H, ma("MULTIPLY", ma("SUBTRACT", big, .5), 9)), CAMO["mud"] * .35, CAMO["mud"] * 1.7)); c0 = mx(ma("MULTIPLY", hd, ma("ADD", .42 * gr, ma("MULTIPLY", fine, .4 * gr)), True), c0, lin(CAMO["dust"])); c0 = mx(ma("MULTIPLY", ma("MULTIPLY", st(ns(3.4, 7, off=5), .6, .72), hd), gr), c0, lin((84, 68, 50)))
        if ws > 0:
            wc = (168, 164, 156) if me > .3 else (58, 54, 50) if n in ("paint", "pdark", "era", "plain", "sand") else (96, 94, 90); c0 = mx(ma("MULTIPLY", ed, ws * .85), c0, lin(wc)); ch = ma("MULTIPLY", st(ns(4.6, 8, off=9), .69, .72), st(ns(.5, 2, off=3), .5, .62)); c0 = mx(ma("MULTIPLY", ch, ws * .9), c0, lin((62, 48, 40)))
        if CAMO.get("panel") and n in ("paint", "plain", "pdark"):        # листы обшивки: сверху и снизу по x и z, с боков по y и z
            fac = []
            for iu in (0, 2):
                cb = nd("CombineXYZ"); L.new(sp.outputs[1], cb.inputs[0]); L.new(sp.outputs[iu], cb.inputs[1]); bk = nd("TexBrick"); L.new(cb.outputs[0], bk.inputs["Vector"]); bk.inputs["Scale"].default_value = 1; bk.inputs["Brick Width"].default_value, bk.inputs["Row Height"].default_value = CAMO["panel"]; bk.offset, bk.offset_frequency, bk.squash, bk.squash_frequency = .37, 3, 1.7, 2; bk.inputs["Mortar Size"].default_value = .04; bk.inputs["Mortar Smooth"].default_value = .1; bk.inputs["Bias"].default_value = 0; bk.inputs[1].default_value = (.97, .97, .97, 1); bk.inputs[2].default_value = (1.03, 1.03, 1.03, 1); bk.inputs[3].default_value = (.6, .6, .61, 1); fac.append(bk.outputs[0])
            c0 = mx(1.0, c0, mx(st(ma("ABSOLUTE", up), .5, .62), fac[1], fac[0]), "MULTIPLY")
        c0 = mx(1.0, c0, mx(st(occ, 0, 1), [1, 1, 1, 1], [.34, .34, .36, 1]), "MULTIPLY")
        rgh = ma("ADD", ma("ADD", rg, ma("MULTIPLY", ma("SUBTRACT", fine, .5), .3)), ma("MULTIPLY", ed, -.18 * ws), True)
        hg = ma("ADD", ma("MULTIPLY", dot, .3 if n not in ("glass", "lens") else 0), ma("MULTIPLY", big, .8 if n in ("paint", "era", "canv") else 0)); bp = nd("Bump"); bp.inputs["Strength"].default_value = .22; bp.inputs["Distance"].default_value = .12; L.new(hg, bp.inputs["Height"]); L.new(bv.outputs[0], bp.inputs["Normal"]); L.new(bp.outputs[0], pr.inputs["Normal"])
        L.new(c0, pr.inputs["Base Color"]); L.new(rgh, pr.inputs["Roughness"]); pr.inputs["Metallic"].default_value = me; pr.inputs["Specular IOR Level"].default_value = .35
        for nm, s in (("COL", c0), ("RGH", rgh), ("BASE", base)): e = nd("Emission"); e.name = nm; L.new(s, e.inputs[0])
def link(node):
    for m in MATS.values(): N = m.node_tree.nodes; m.node_tree.links.new(N[node].outputs[0], N["OUT"].inputs[0])
def gpu(sp=48):
    sc.render.engine = "CYCLES"; sc.cycles.samples = sp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; sc.view_settings.view_transform = "Standard"
    try: pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pf.devices]; sc.cycles.device = "GPU"
    except Exception as e: print("без видеокарты", e)
# ---------- склейка, чистка, куски ----------
def join():
    O = {}
    for g, L in PARTS.items():
        if not L: continue
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = o.data.name = g; O[g] = o
    return O
def dirs(n=60):
    g = pi * (3 - 5 ** .5); return [V((math.cos(g * i) * (1 - y * y) ** .5, y, math.sin(g * i) * (1 - y * y) ** .5)) for i in range(n) for y in (1 - 2 * (i + .5) / n,)]
def hidden(O, also=()):
    """Убрать грани, которых снаружи не видно: лучи из них никуда не вылетают. Пробы по всей грани: иначе пропадают те, у которых болтом или складкой закрыта одна середина."""
    D = dirs()
    for g, o in O.items():
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); T = BVHTree.FromBMesh(bm); TR = {}; dead = []; [TR.setdefault(t[0].face.index, []).append([l.vert.co for l in t]) for t in bm.calc_loop_triangles()]
        for f in bm.faces:
            pts = [(f.calc_center_median(), f.normal)] + ([(f.calc_center_median().lerp(v.co, .93), f.normal) for v in f.verts] if f.calc_area() > .3 else []); ok = False
            for t in TR.get(f.index, []):
                nr = (t[1] - t[0]).cross(t[2] - t[0])
                if nr.length > 1e-7: nr.normalize(); m = (t[0] + t[1] + t[2]) / 3; pts += [(m, nr)] + [(m.lerp(v, .7), nr) for v in t]
            for i, (q, nr) in enumerate(pts):
                if any(d.dot(nr) > .08 and T.ray_cast(q + nr * .02, d, 400)[0] is None for d in (D if i == 0 else D[::3])): ok = True; break
            if not ok: dead.append(f)
        n = len(bm.faces); bmesh.ops.delete(bm, geom=dead, context="FACES"); bm.to_mesh(o.data); bm.free(); print("  видно", g, len(o.data.polygons), "из", n)
def slice_(o, planes):
    """Разрезать по плоскостям (ось, место), чтобы куски отделялись ровно."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for ax, v in planes: co = [0, 0, 0]; co[ax] = v; no = [0, 0, 0]; no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=B(*co), plane_no=B(*no), dist=.004)
    bm.to_mesh(o.data); bm.free()
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def studio(k=1.0):
    sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.60, .68, .80, 1); bg.inputs[1].default_value = .75
    for e, en, an, cl in (((50, 0, -40), 3.6 * k, 2, (1, .95, .86)), ((62, 0, 130), 1.1 * k, 20, (.8, .88, 1))): l = bpy.data.lights.new("s", "SUN"); l.energy = en; l.angle = rad(an); l.color = cl; q = bpy.data.objects.new("s", l); q.rotation_euler = [rad(x) for x in e]; sc.collection.objects.link(q)
def floor(): bpy.ops.mesh.primitive_plane_add(size=900); o = bpy.context.object; m = bpy.data.materials.new("fl"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.30, .29, .27, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9; o.data.materials.append(m); return o
def snap(name, eye, to, w_=1500, h=760, lens=60, ortho=None):
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 3000; cam.data.lens = lens
    if ortho: cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    cam.location = B(*eye); cam.rotation_euler = (B(*to) - B(*eye)).to_track_quat("-Z", "Y").to_euler(); sc.render.resolution_x, sc.render.resolution_y = w_, h; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92; sc.render.filepath = OUT + "/%s.jpg" % name; bpy.ops.render.render(write_still=True)
# ---------- общее для танков ----------
def stack(g, p, lev, bev=0.0, seg=1, sharp=24):
    """Слои по высоте: [(y, [(x, z)…])…], везде поровну точек."""
    bm = bmesh.new(); L = [[bm.verts.new(B(x, y, z)) for x, z in s] for y, s in lev]; n = len(L[0])
    for s, d in zip(L, L[1:]):
        for i in range(n):
            try: bm.faces.new((s[i], s[(i + 1) % n], d[(i + 1) % n], d[i]))
            except ValueError: pass
    bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); return done(bm, g, p, bev, seg, sharp)
def mz_(half): return list(half) + [(-x, z) for x, z in reversed(half) if abs(x) > 1e-6]
def along(L, t):
    """Точка на ломаной L при доле t от 0 до 1."""
    d = [math.dist(a, b_) for a, b_ in zip(L, L[1:])]; s = t * sum(d)
    for (a, b_), q in zip(zip(L, L[1:]), d):
        if s <= q + 1e-6: k = s / q if q else 0; return tuple(x + (y - x) * k for x, y in zip(a, b_))
        s -= q
    return tuple(L[-1])
def band(g, p, A_, D_, cuts_, th, gap=.12, bev=.08, flip=False, bolt=True):
    """Ряд плит между двумя ломаными (точки x, y, z); cuts_: доли, где швы."""
    for t0, t1 in zip(cuts_, cuts_[1:]):
        L = sum(math.dist(a, b_) for a, b_ in zip(A_, A_[1:])); e = gap / 2 / L; q = [along(A_, t0 + e), along(A_, t1 - e), along(D_, t1 - e), along(D_, t0 + e)]; q = q[::-1] if flip else q; plate(g, p, q, th, bev)
        if bolt:
            n = (V(q[1]) - V(q[0])).cross(V(q[3]) - V(q[0])).normalized()
            if (B(*q[1]) - B(*q[0])).cross(B(*q[3]) - B(*q[0])).dot(B(*n)) < 0: n = -n
            for a, b_ in ((.16, .16), (.84, .16), (.84, .84), (.16, .84)): r_ = (V(q[0]).lerp(V(q[1]), a)).lerp(V(q[3]).lerp(V(q[2]), a), b_) + n * th; c(g, "pdark", tuple(r_ - n * .05), tuple(r_ + n * .1), .15, n=6, bev=0)
def loop_path(F, K, tops, wy, wr, z0, z1):
    """Лента гусеницы: F и K = (z, y, r) переднего и заднего колеса, tops = [(z, y)…] верхняя ветвь. Отдаёт точки (z, y)."""
    arc_ = lambda C, a0, a1, n: [(C[0] + C[2] * math.cos(rad(a0 + (a1 - a0) * i / n)), C[1] + C[2] * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    P_ = arc_((z0, wy, wr), 236, 270, 4) + arc_((z1, wy, wr), 270, 304, 4); return P_ + arc_(K, -48, 92, 12) + [(z, y) for z, y in reversed(tops)] + arc_(F, 88, 228, 12) + P_[:1]
def tread(g, x, path, pitch, w_, kind=0):
    """Траки по пути. kind 0: РМШ с грунтозацепами и гребнем, 1: с резиновыми подушками и двумя гребнями."""
    L = [math.dist(a, b_) for a, b_ in zip(path, path[1:])]; S_ = sum(L); n = round(S_ / pitch); done_ = []
    for i in range(n):
        s = i / n * S_; k = 0
        while s > L[k] and k < len(L) - 1: s -= L[k]; k += 1
        (z0, y0), (z1, y1) = path[k], path[k + 1]; t = s / L[k]; z, y = z0 + (z1 - z0) * t, y0 + (y1 - y0) * t; a = math.degrees(math.atan2(y1 - y0, z1 - z0)); m = M.Translation(B(x, y, z)) @ E_(0, a)
        def bx(p, dx, dy, dz, sx, sy, sz): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.transform(bm, matrix=m @ M.Translation(B(dx, dy, dz)) @ M.Diagonal((sx, sz, sy, 1)), verts=bm.verts); done_.append((done(bm, g, p, 0)))
        P2 = pitch
        if kind == 0:
            bx("track", 0, 0, 0, w_ * .94, .34, P2 * .72); bx("tread", 0, -.27, -P2 * .16, w_ * .88, .26, P2 * .2); [bx("tread", q * w_ * .26, -.25, P2 * .16, w_ * .3, .24, P2 * .22) for q in (-1, 1)]; [bx("tread", q * w_ * .47, 0, 0, w_ * .07, .46, P2 * .92) for q in (-1, 1)]; bx("track", 0, .55, 0, .5, .8, P2 * .5)
        else:
            [bx("track", q * w_ * .26, 0, 0, w_ * .42, .36, P2 * .62) for q in (-1, 1)]; [bx("rub", q * w_ * .25, -.3, 0, w_ * .36, .28, P2 * .56) for q in (-1, 1)]; [bx("tread", q * w_ * .485, 0, 0, w_ * .06, .44, P2 * .94) for q in (-1, 1)]; bx("track", 0, .2, 0, w_ * .1, .34, P2 * .5); bx("track", 0, .7, 0, .55, .75, P2 * .42)
def slats(g, p, a, d, y0, y1, n, posts, th=.14, out=None):
    """Решётка: n полос от точки a (x, z) до d между высотами, стойки."""
    L = math.dist(a, d); ry = math.degrees(math.atan2(a[0] - d[0], a[1] - d[1])); mx_, mz = (a[0] + d[0]) / 2, (a[1] + d[1]) / 2
    for i in range(n): b(g, p, mx_, y0 + (y1 - y0) * i / (n - 1), mz, th, .34, L, ry, bev=0)
    for i in range(posts): t = i / (posts - 1); b(g, p, a[0] + (d[0] - a[0]) * t, (y0 + y1) / 2, a[1] + (d[1] - a[1]) * t, .3, y1 - y0 + .5, .3, ry, bev=0)
def gun_smooth(g, p, x, y, z0, L_, segs, r0=1.0, n=22): return lathe(g, p, (x, y, z0), (0, 0, -1), segs, n)
# ---------- помощники: лист сам разворачивается наружу, стенка вдоль линии, бойницы и решётки ----------
def pl(g, p, pts, th, out, bev=.08, seg=1):
    """Лист по углам в любом порядке обхода: толщина идёт в сторону out."""
    P_ = [B(*q) for q in pts]; n = sum(((P_[i] - P_[0]).cross(P_[i + 1] - P_[0]) for i in range(1, len(P_) - 1)), V()); return plate(g, p, pts if n.dot(B(*out)) > 0 else pts[::-1], th, bev, seg)
def wall(g, p, a, d, y, h, th, bev=.1, seg=1, rz=0):
    """Коробка вдоль линии a → d в плане (x, z): середина по высоте y, высота h, толщина th."""
    return b(g, p, (a[0] + d[0]) / 2, y, (a[1] + d[1]) / 2, th, h, math.dist(a, d), math.degrees(math.atan2(a[0] - d[0], a[1] - d[1])), 0, rz, bev, seg)
def louv(g, x, y, z, sx, sy, n, face="z", s=1, tilt=35, p="paint", d=.55, frame=.45):
    """Жалюзи в раме. face z: стенка смотрит вперёд или назад (s), x: вбок, y: вверх (sy вдоль z)."""
    if face == "y":
        b(g, "blk", x, y, z, sx, .2, sy, bev=0); [b(g, p, x, y + .22, z - sy / 2 + (i + .5) * sy / n, sx, .1, sy / n * .72, 0, tilt, 0, .02) for i in range(n)]; [b(g, p, x + q * sx / 2, y + .2, z, frame, .5, sy + frame, bev=.05) for q in (-1, 1)]; [b(g, p, x, y + .2, z + q * sy / 2, sx + frame, .5, frame, bev=.05) for q in (-1, 1)]
    elif face == "z":
        b(g, "blk", x, y, z, sx, sy, .2, bev=0); [b(g, p, x, y - sy / 2 + (i + .5) * sy / n, z + s * .25, sx, .1, d, 0, s * tilt, 0, .02) for i in range(n)]; [b(g, p, x + q * sx / 2, y, z + s * .22, frame, sy + frame, .6, bev=.05) for q in (-1, 1)]; [b(g, p, x, y + q * sy / 2, z + s * .22, sx + frame, frame, .6, bev=.05) for q in (-1, 1)]
    else:
        b(g, "blk", x, y, z, .2, sy, sx, bev=0); [b(g, p, x + s * .22, y - sy / 2 + (i + .5) * sy / n, z, d, .1, sx, 0, 0, s * tilt, .02) for i in range(n)]; [b(g, p, x + s * .2, y, z + q * sx / 2, .55, sy + frame, frame, bev=.05) for q in (-1, 1)]; [b(g, p, x + s * .2, y + q * sy / 2, z, .55, frame, sx + frame, bev=.05) for q in (-1, 1)]
def tubes(g, x, y, z, ax, rows, cols, dx=1.3, dy=1.25, r=.55, L=2.6, right=(1, 0, 0)):
    """Блок дымовых труб: rows на cols, смотрят вдоль ax."""
    A = V(ax).normalized(); X = V(right).normalized(); Y = X.cross(A).normalized(); Y = Y if Y.y > 0 else -Y
    for i in range(rows):
        for j in range(cols): q = V((x, y, z)) + X * dx * (j - (cols - 1) / 2) + Y * dy * i; lathe(g, "pdark", tuple(q), tuple(A), [(0, .001), (0, r * .9), (.3, r), (L - .3, r), (L - .2, r * 1.14), (L, r * 1.14), (L, r * .84), (L - .3, .001)], 12); lathe(g, "rub", tuple(q + A * (L - .28)), tuple(A), [(0, r * .82), (.2, r * .8), (.3, .001)], 12)
def m2(g, x, y, z, box=1):
    """Крупнокалиберный пулемёт 12,7 мм: коробка до z, ствол вперёд. box: сторона короба с лентой, 0 без короба."""
    b(g, "gun", x, y, z - 1.2, 1.05, 1.5, 6.4, bev=.1); b(g, "gun", x, y + .85, z - 1.6, .95, .4, 4.6, bev=.12); b(g, "steel", x, y + 1.15, z - 3.2, .5, .25, 1, bev=.05); [b(g, "gun", x + s * .62, y + .1, z - 2.2, .25, .7, 2.2, bev=.06) for s in (-1, 1)]
    lathe(g, "gun", (x, y + .1, z - 4.4), (0, 0, -1), [(0, .62), (2.2, .6), (2.3, .42), (10.2, .34), (10.3, .5), (11.4, .52), (11.45, .3), (11.1, .2), (11.1, .001)], 14); [c(g, "hole", (x + .58 * math.cos(a), y + .1 + .58 * math.sin(a), z - 4.9 - i * .7), (x + .63 * math.cos(a), y + .1 + .63 * math.sin(a), z - 4.9 - i * .7), .2, n=8, bev=0) for i in range(3) for a in [q * pi / 3 for q in range(6)]]
    c(g, "steel", (x + .5, y - .1, z - .6), (x + 1.3, y - .1, z - .6), .16, n=8)
    if box: b(g, "plain", x + box * 1.7, y - .5, z - 2.6, 1.5, 2.2, 3.4, bev=.12); b(g, "pdark", x + box * 1.7, y + .66, z - 2.6, 1.6, .2, 3.5, bev=.05); [b(g, "yel", x + box * (.7 + i * .16), y + .52 + .1 * math.sin(i), z - 2.6, .1, .22, 1.1, bev=0) for i in range(5)]
