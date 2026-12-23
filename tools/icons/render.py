"""Иконки и железные плашки для экрана: снимки настоящих моделей. Итог: art/icons/hud/*.png
blender -b --factory-startup -P tools/icons/render.py -- plates|shells|mods|guns|machines [имена]"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); A = sys.argv[sys.argv.index("--") + 1:]
G = {"__file__": ROOT + "/tools/guns/gk.py"}
for q in ("gk.py", "lib.py"): exec(compile(open(ROOT + "/tools/guns/" + q, encoding="utf-8").read(), q, "exec"), G)
globals().update({k: v for k, v in G.items() if not k.startswith("__")})
OUT = ROOT + "/art/icons/hud"; os.makedirs(OUT, exist_ok=True)
PAL.update({
 "armor": ((92, 98, 78), .62, .15, (168, 166, 150), .9), "armord": ((58, 62, 50), .66, .15, (128, 128, 112), .8), "hull": ((44, 47, 42), .7, .2, (110, 110, 100), .7), "screen": ((20, 24, 22), .55, .1, (40, 46, 42), .3),
 "amber": ((214, 150, 32), .5, .1, (246, 206, 120), .8), "bare": ((132, 134, 136), .38, .9, (206, 208, 212), .8), "tip": ((150, 48, 34), .5, .1, (206, 120, 100), .6), "hetip": ((66, 74, 48), .55, .1, (130, 136, 96), .6), "shellg": ((86, 96, 60), .5, .15, (150, 156, 112), .6),
 "skinh": ((206, 156, 120), .6, 0, (224, 184, 150), .2), "helm": ((40, 42, 38), .8, 0, (90, 90, 82), .5), "tarp": ((120, 104, 72), .9, 0, (160, 144, 106), .4),
})
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); PARTS.clear(); NET.clear()
    sc = bpy.context.scene; sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.62, .68, .76, 1); bg.inputs[1].default_value = .55
    sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.threads_mode = "FIXED"; sc.render.threads = 5
    try:
        pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pf.devices]; sc.cycles.device = "GPU"
    except Exception as e: print("без видеокарты", e)
    return sc
def full():
    """Материалы сборщика целиком: краска, потёртости, шероховатость, металл."""
    nodes()
    for q in NET.values():
        L = q["t"].links; L.new(q["col"], q["pr"].inputs["Base Color"]); L.new(q["rgh"], q["pr"].inputs["Roughness"]); L.new(q["met"], q["pr"].inputs["Metallic"]); L.new(q["pr"].outputs[0], q["out"].inputs[0])
def worn():
    """Плашки крупнее деталей оружия: шире сколы на кромках, крупнее пятна, царапины."""
    for n, q in NET.items():
        N, L = q["t"].nodes, q["t"].links
        for x in N:
            if x.type == "BEVEL": x.inputs["Radius"].default_value = .045; x.samples = 10
            if x.type == "AMBIENT_OCCLUSION": x.inputs["Distance"].default_value = .3
            if x.type == "TEX_NOISE" and abs(x.inputs["Scale"].default_value - 9) < .01: x.inputs["Scale"].default_value = 3.4; x.inputs["Detail"].default_value = 10
        if n not in ("armor", "armord", "amber", "hull"): continue
        tc = N.new("ShaderNodeTexCoord"); c = q["col"]
        for ang, th, col in ((24, .70, (150, 150, 140)), (-61, .715, (40, 42, 36)), (78, .72, (150, 150, 140))):
            mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(ang)); mp.inputs["Scale"].default_value = (.5, 26, 1); L.new(tc.outputs["Object"], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.3; no.inputs["Detail"].default_value = 3; L.new(mp.outputs[0], no.inputs[0])
            mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = th; mr.inputs[2].default_value = th + .03; mr.inputs[4].default_value = .5; L.new(no.outputs[0], mr.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0]); L.new(c, mx.inputs[6]); mx.inputs[7].default_value = [(v / 255) ** 2.2 for v in col] + [1]; c = mx.outputs[2]
        L.new(c, q["pr"].inputs["Base Color"])
def sun(e, en, an, col=(1, 1, 1)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = en; l.angle = math.radians(an); l.color = col; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(x) for x in e]; bpy.context.scene.collection.objects.link(o)
def studio(): sun((48, 0, -52), 4.2, 8, (1, .96, .9)); sun((60, 0, 120), 2.2, 20, (.8, .88, 1)); sun((100, 0, 200), 2.6, 14)
def shot(name, d, w, h, scale, at=(0, 0, 0), up="Y"):
    sc = bpy.context.scene; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = scale; cam.data.clip_end = 900
    d = V(d).normalized(); cam.location = V(at) + d * 300; cam.rotation_euler = (-d).to_track_quat("-Z", up).to_euler(); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = OUT + "/" + name + ".png"; bpy.ops.render.render(write_still=True); print("ГОТОВО", name)

# ---------- железные плашки: вид строго сверху, 1 единица = 100 точек ----------
def screwT(x, y, z, r=.1): cyl("p", "bare", (x, y, z), (x, y, z + .05), r, r * .9, 24, .012); a = random.uniform(0, 180); box("p", "hole", (x, y, z + .05), (r * 1.5, r * .3, .012), M.Rotation(math.radians(a), 4, "Z"), 0)
def bolt(x, y, z, r=.085): cyl("p", "armord", (x, y, z), (x, y, z + .025), r * 1.45, n=26, bevel=.008); cyl("p", "bare", (x, y, z), (x, y, z + .09), r, n=6, bevel=.014)
def frame(w, h, z, t, hgt, pal, bev=.03):
    for s in (-1, 1): box("p", pal, (0, s * (h - t) / 2, z), (w, t, hgt), None, bev, 3); box("p", pal, (s * (w - t) / 2, 0, z), (t, h - t * 1.0, hgt), None, bev, 3)
def done_ring(pal, prof, n):
    """Кольцо вращением профиля (радиус, высота) вокруг z."""
    bm = bmesh.new(); L = [[bm.verts.new((q * math.cos(2 * pi * i / n), q * math.sin(2 * pi * i / n), z)) for q, z in prof] for i in range(n)]
    for i in range(n):
        for j in range(len(prof)): k = (j + 1) % len(prof); bm.faces.new((L[i][j], L[(i + 1) % n][j], L[(i + 1) % n][k], L[i][k]))
    done(bm, "p", pal, 0, 1, 40); return True
def plate(name, w, h, kind):
    px = min(230, 1000 / max(w, h))
    random.seed(name); sc = reset(); M_ = .06; W, H_ = w - M_ * 2, h - M_ * 2
    if kind == "panel":  # толстый лист, вырез с тёмным дном, болты
        box("p", "armor", (0, 0, 0), (W, H_, .24), None, .05, 3); r = min(.34, H_ * .16); box("p", "screen", (0, 0, .125), (W - r * 2, H_ - r * 2, .02), None, 0); frame(W - r * 2 + .1, H_ - r * 2 + .1, .15, .07, .07, "armord", .022)
        for sx in (-1, 1):
            for sy in (-1, 1): bolt(sx * (W / 2 - r * .52), sy * (H_ / 2 - r * .52), .12, r * .27)
        for k in range(int(W * 1.2)): x = -W / 2 + r + (k + .5) * (W - 2 * r) / int(W * 1.2); [box("p", "armord", (x, s * (H_ / 2 - r * .5), .122), ((W - 2 * r) / int(W * 1.2) * .55, r * .16, .012), None, .004) for s in (-1, 1)]
    elif kind in ("slot", "slotOn"):  # гнездо под снаряд или оружие
        box("p", "amber" if kind == "slotOn" else "armord", (0, 0, 0), (W, H_, .2), None, .05, 3); r = .13; box("p", "screen", (0, 0, .105), (W - r * 2, H_ - r * 2, .012), None, 0); frame(W - r * 2 + .06, H_ - r * 2 + .06, .12, .045, .05, "hull", .016)
        for sx in (-1, 1): cyl("p", "bare", (sx * (W / 2 - r * .5), H_ / 2 - r * .5, .1), (sx * (W / 2 - r * .5), H_ / 2 - r * .5, .125), .035, n=14, bevel=.006); cyl("p", "bare", (sx * (W / 2 - r * .5), -H_ / 2 + r * .5, .1), (sx * (W / 2 - r * .5), -H_ / 2 + r * .5, .125), .035, n=14, bevel=.006)
    elif kind in ("tag", "tagOn"):  # бирка с номером
        box("p", "bare" if kind == "tag" else "amber", (0, 0, 0), (W, H_, .1), None, .035, 3); box("p", "hull", (0, 0, .045), (W - .1, H_ - .1, .02), None, .008)
    elif kind in ("btn", "btnOn"):  # выпуклая железная кнопка
        box("p", "armord", (0, 0, 0), (W, H_, .16), None, .05, 3); box("p", "amber" if kind == "btnOn" else "armor", (0, .015, .1), (W - .2, H_ - .22, .16), None, .06, 4); [screwT(s * (W / 2 - .3), .015, .18, .055) for s in (-1, 1)]
    elif kind == "bar":  # жёлоб под полоску
        box("p", "armord", (0, 0, 0), (W, H_, .16), None, .04, 3); box("p", "screen", (0, 0, .082), (W - .14, H_ - .14, .01), None, 0); frame(W - .1, H_ - .1, .09, .035, .04, "hull", .01)
    elif kind == "scope":  # круглый экран разведчика: стальное кольцо с болтами, тёмное стекло, кольца дальности
        PAL["etch"] = ((74, 112, 78), .7, 0, (90, 130, 94), .1); PAL["tube"] = ((13, 24, 18), .5, .1, (18, 32, 24), .1); r = W / 2
        ring = lambda pal, prof, n=96: [None for _ in [0] if done_ring(pal, prof, n)]
        ring("armor", [(r - .05, -.12), (r, -.06), (r, .1), (r - .05, .15), (r - .3, .15), (r - .33, .11), (r - .33, -.1)]); ring("armord", [(r - .31, .02), (r - .31, .17), (r - .36, .2), (r - .4, .17), (r - .4, .02)]); cyl("p", "tube", (0, 0, -.02), (0, 0, .03), r - .36, n=96, bevel=0); R0 = r - .42
        [ring("etch", [(R0 * q, .03), (R0 * q, .036), (R0 * q - .012, .036), (R0 * q - .012, .03)]) for q in (.334, .667, .995)]; [box("p", "etch", (0, 0, .032), s, None, 0) for s in ((R0 * 1.98, .01, .008), (.01, R0 * 1.98, .008))]
        for i in range(36): a = math.radians(i * 10); q = .12 if i % 9 == 0 else .09 if i % 3 == 0 else .05; box("p", "etch", (math.sin(a) * (R0 - q / 2), math.cos(a) * (R0 - q / 2), .034), (.014, q, .008), M.Rotation(-a, 4, "Z"), 0)
        for i in range(8): a = math.radians(22.5 + i * 45); bolt(math.sin(a) * (r - .17), math.cos(a) * (r - .17), .15, .062)
    elif kind == "fill": box("p", "white", (0, 0, 0), (w, H_, .2), None, .05, 3); [box("p", "hole", (x * .25 - w / 2, 0, .1), (.018, H_, .012), None, 0) for x in range(1, int(w * 4))]
    full(); worn(); sun((38, 0, -45), 3.4, 14, (1, .97, .92)); sun((52, 0, 130), .8, 40, (.8, .88, 1)); shot(name, (0, 0, 1), int(w * px), int(h * px), max(w, h))
PLATES = {"scope": (3.4, 3.4, "scope"), "status": (5.2, 4.3, "panel"), "wide": (7.6, 2.2, "panel"), "feed": (4.6, 1.0, "panel"), "slot": (2.1, 1.6, "slot"), "slotOn": (2.1, 1.6, "slotOn"), "gun": (4.6, 1.9, "panel"), "slotw": (2.5, 1.3, "slot"), "slotwOn": (2.5, 1.3, "slotOn"), "tag": (.56, .44, "tag"), "tagOn": (.56, .44, "tagOn"), "tagw": (1.3, .44, "tag"), "btn": (4.2, .96, "btn"), "btnOn": (4.2, .96, "btnOn"), "bar": (6.0, .44, "bar"), "fill": (6.0, .3, "fill"), "card": (3.6, 4.6, "panel"), "big": (9.6, 6.2, "panel")}

# ---------- большая плашка «Бой начался», «Победа», «Поражение»: r красные, b синие, n серая ----------
def pz(p, o, z, h, bev=.03, seg=2):
    """Лист по контуру: o точки (x, y), низ z, толщина h."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, z)) for x, y in o]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, h), verts=[q for q in r["geom"] if isinstance(q, bmesh.types.BMVert)]); return done(bm, "p", p, bev, seg, 40)
def paints(n):
    red, blue = (((158, 22, 18), .3, .1, (190, 66, 54), .5), ((86, 12, 12), .36, .1, (120, 40, 34), .4)), (((24, 66, 158), .3, .1, (70, 116, 200), .5), ((12, 32, 86), .36, .1, (40, 66, 124), .4)); PAL.update(enamr=red[0], enamrd=red[1], enamb=blue[0], enambd=blue[1])
def crest(c, k, a, b, g="gold"):
    """Щит стороны с кубиком: c середина, k размер, краски поля и края."""
    sh = lambda q: [(c[0] + x * q * k, c[1] + y * q * k) for x, y in ((-.5, .46), (-.26, .5), (0, .6), (.26, .5), (.5, .46), (.52, .0), (.4, -.36), (0, -.68), (-.4, -.36), (-.52, .0))][::-1]
    pz("armord", sh(1.14), .1, .16, .03 * k); pz(g, sh(1.07), .2, .12, .035 * k, 3); pz(b, sh(.95), .27, .07, .01); pz(a, sh(.86), .3, .06, .02 * k)
    u = .2 * k; m = V((c[0], c[1] + .02 * k, .5)); Q = M.Translation(m) @ V((1, 1, 1)).rotation_difference(V((0, 0, 1))).to_matrix().to_4x4(); up_ = Q.to_3x3() @ V((0, 0, 1)); Q = M.Translation(m) @ M.Rotation(math.atan2(up_.x, up_.y), 4, "Z") @ M.Translation(-m) @ Q
    for i in range(3):
        for j in range(3):
            for q in range(3):
                if (i, j, q) != (2, 2, 2): o = box("p", g, ((i - 1) * u, (j - 1) * u, (q - 1) * u), (u * .9,) * 3, None, .012 * k, 2); o.data.transform(Q)
def feathers(s, x0, x1, y0, rise, n=5, w=.2, dn=1):
    """Стальные перья от x0 к x1 (сторона s), поднимаются на rise; dn=-1 вниз."""
    for i in range(n):
        L_ = x1 - i * (x1 - x0) * .13; t = rise * (1 - i * .18); y = y0 - i * .05 * dn; q = [(s * x0, y - w * .4 * dn), (s * (x0 + .2), y + w * .6 * dn), (s * (L_ - .45), y + (t + .02) * dn), (s * L_, y + (t + .06) * dn), (s * (L_ - .14), y + (t - w * .7) * dn), (s * (L_ - .6), y + (t - w) * dn)]
        pz("bare" if i % 2 == 0 else "armord", q if s * dn > 0 else q[::-1], -.34 + i * .045, .05, .016); tube("p", "golddk" if i % 2 == 0 else "hull", [(s * (x0 + .3), y + .08 * dn, -.285 + i * .045), (s * (L_ - .28), y + (t - .05) * dn, -.285 + i * .045)], .012, 8)
def score():
    """Верхняя плашка боя: гербы сторон по краям, поля под счёт, желобки под полоски, часы посередине. 10 на 2.2"""
    PAL.update(gold=((206, 150, 58), .3, .95, (250, 214, 132), .7), golddk=((128, 82, 26), .42, .9, (190, 140, 66), .6)); paints(0); random.seed("score"); reset()
    for s, a, b in ((-1, "enamr", "enamrd"), (1, "enamb", "enambd")):
        feathers(s, 3.6, 4.95, .1, .72, 4, .17); feathers(s, 3.6, 4.8, -.12, .62, 3, .15, -1)
        wing = lambda d: [(s * (.9 + d * 1.2), .5 - d), (s * (4.05 - d), .5 - d), (s * (4.05 - d), -.36 + d * .6), (s * (3.75 - d), -.6 + d), (s * (1.25 + d * .8), -.6 + d)]; W = lambda d: wing(d)[::-1] if s > 0 else wing(d)
        pz("armord", W(0), -.1, .18, .05, 3); pz("gold", W(.06), .03, .09, .025, 3); pz("armor", W(.11), .07, .08, .02, 2); pz("golddk", W(.17), .11, .06, .012); pz(b, W(.195), .12, .06, 0); pz(a, W(.235), .175, .018, .006)
        [box("p", b, (s * 2.55, .16 - k * .04, .194), (2.35, .006, .002), None, 0) for k in range(9)]
        box("p", "golddk", (s * 2.5, -.3, .2), (2.12, .2, .05), None, .02, 2); box("p", "screen", (s * 2.5, -.3, .222), (2.04, .13, .012), None, 0)
        crest((s * 4.02, .03), .98, a, b); [bolt(s * x, .435, .13, .03) for x in (1.35, 2.5, 3.35)]
    H = lambda d: [(-1.42 + d, .0), (-1.0 + d * .6, .82 - d), (1.0 - d * .6, .82 - d), (1.42 - d, .0), (1.0 - d * .6, -.82 + d), (-1.0 + d * .6, -.82 + d)][::-1]
    pz("armord", H(0), .08, .22, .06, 3); pz("gold", H(.07), .25, .1, .035, 3); pz("armor", H(.14), .3, .09, .025, 2); pz("golddk", H(.25), .35, .07, .015); pz("screen", H(.28), .36, .07, 0)
    for s in (-1, 1): [screwT(s * .84, y, .385, .05) for y in (.64, -.64)]; [box("p", "gold", (s * .3 * k, s2 * .685, .39), (.14, .05, .02), None, .008) for k in (0, 1) for s2 in (-1, 1)]
    [q.data.transform(M.Rotation(pi, 4, "Z")) for q in PARTS["p"]]
    full(); worn(); sun((38, 0, -45), 3.6, 10, (1, .96, .9)); sun((58, 0, 130), 1.1, 40, (.8, .88, 1)); sun((66, 0, 10), 1.2, 10); shot("score", (0, 0, 1), 1000, 200, 10, (0, -.03, 0))
def banner(n):
    PAL.update(enamel={"r": ((158, 22, 18), .3, .1, (190, 66, 54), .5), "b": ((24, 66, 158), .3, .1, (70, 116, 200), .5), "n": ((84, 88, 88), .4, .2, (130, 134, 134), .6)}[n], enameld={"r": ((86, 12, 12), .36, .1, (120, 40, 34), .4), "b": ((12, 32, 86), .36, .1, (40, 66, 124), .4), "n": ((46, 49, 49), .45, .2, (84, 88, 88), .5)}[n],
        gold=((206, 150, 58), .3, .95, (250, 214, 132), .7) if n != "n" else ((126, 130, 134), .34, .95, (204, 208, 212), .7), golddk=((128, 82, 26), .42, .9, (190, 140, 66), .6) if n != "n" else ((74, 78, 82), .45, .9, (140, 144, 148), .6))
    random.seed("banner"); reset(); sx = (-1, 1); Y = -.42
    hexa = lambda w, h, c: [(-w, Y), (-w + c, Y + h), (w - c, Y + h), (w, Y), (w - c, Y - h), (-w + c, Y - h)]
    # крылья: стальные перья в два ряда
    for s in sx:
        for i in range(6):
            y0 = Y + .5 - i * .06; L_ = 4.92 - i * .34; t = 1.22 - i * .2; q = [(s * 1.0, y0 - .1), (s * 1.2, y0 + .16), (s * (L_ - .5), y0 + t + .02), (s * L_, y0 + t + .06), (s * (L_ - .16), y0 + t - .16), (s * (L_ - .7), y0 + t - .22)]
            pz("bare" if i % 2 == 0 else "armord", q if s > 0 else q[::-1], -.34 + i * .045, .05, .016); tube("p", "golddk" if i % 2 == 0 else "hull", [(s * 1.3, y0 + .1, -.285 + i * .045), (s * (L_ - .3), y0 + t - .05, -.285 + i * .045)], .013, 8)
    # основной лист: сталь, золотой кант, тёмное дно под слова
    pz("armord", hexa(4.5, .72, .62), -.12, .2, .06, 3); pz("gold", hexa(4.36, .66, .57), .02, .1, .03, 3); pz("armor", hexa(4.27, .61, .53), .06, .1, .03, 3); pz("golddk", hexa(3.42, .52, .45), .12, .07, .02); pz("enameld", hexa(3.36, .485, .42), .13, .065, 0); pz("enamel", hexa(3.24, .43, .37), .19, .02, .008); pz("enameld", hexa(3.2, .41, .355), .2, .02, .004); [box("p", "enamel", (0, Y - .37 + k * .037, .2205), (5.86 - abs(k * .037 - .37) * 1.7, .006, .002), None, 0) for k in range(21)]
    for s in sx:
        for i in range(3): x = 3.54 + i * .2; q = [(s * x, Y + .4 - i * .1), (s * (x + .13), Y + .4 - i * .1), (s * (x + .4), Y), (s * (x + .13), Y - .4 + i * .1), (s * x, Y - .4 + i * .1), (s * (x + .27), Y)]; pz("enamel" if i != 1 else "gold", q if s > 0 else q[::-1], .15, .045, .014)
        for dy in (-.53, .53): bolt(s * 3.62, Y + dy, .155, .042); bolt(s * 1.25, Y + dy * 1.055, .155, .034)
        for k in range(9): box("p", "hull", (s * (1.62 + k * .2), Y - .567, .162), (.1, .035, .012), None, .004)
    # венок: дубовые и лавровые листья за щитом
    c = V((0, .66, 0))
    for s in sx:
        P_ = [(c.x + s * .74 * math.sin(math.radians(a)), c.y - .02 - .68 * math.cos(math.radians(a)), .2) for a in range(14, 158, 6)]; tube("p", "golddk", P_, .026, 8)
        for i in range(1, len(P_) - 1, 2):
            (x, y, _), (x2, y2, _) = P_[i], P_[i + 1]; an = math.atan2(y2 - y, x2 - x)
            for d in (-1, 1):
                b = an + d * .6; L_ = .33 - i * .005; w = .068; R_ = M.Translation(V((x, y, .2 + (d > 0) * .02))) @ M.Rotation(b, 4, "Z") @ M.Rotation(d * -.35, 4, "X"); bm = bmesh.new(); m_ = 7; T_ = [(k / m_ * L_, w * math.sin(pi * (k / m_) ** .8) + .002) for k in range(m_ + 1)]
                top = [bm.verts.new((u, 0, .05 * math.sin(pi * u / L_) + .012)) for u, _ in T_]; l_ = [bm.verts.new((u, v, 0)) for u, v in T_]; r_ = [bm.verts.new((u, -v, 0)) for u, v in T_]; bt = [bm.verts.new((u, 0, -.03)) for u, _ in T_]
                for k in range(m_):
                    for A_, B_ in ((l_, top), (top, r_), (r_, bt), (bt, l_)): bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k]))
                bm.transform(R_); done(bm, "p", "gold", 0, 1, 34)
    # щит стороны и кубик с выбитым углом
    sh = lambda k: [(c.x + x * k, c.y + y * k) for x, y in ((-.5, .46), (-.26, .5), (0, .6), (.26, .5), (.5, .46), (.52, .0), (.4, -.36), (0, -.68), (-.4, -.36), (-.52, .0))][::-1]
    pz("armord", sh(1.14), .1, .16, .03); pz("gold", sh(1.07), .2, .12, .035, 3); pz("enameld", sh(.95), .27, .07, .01); pz("enamel", sh(.86), .3, .06, .02)
    u = .2; Q = M.Translation(V((c.x, c.y + .02, .5))) @ V((1, 1, 1)).rotation_difference(V((0, 0, 1))).to_matrix().to_4x4()
    up_ = (Q.to_3x3() @ V((0, 0, 1))); a_ = math.atan2(up_.x, up_.y); Q = M.Translation(V((c.x, c.y + .02, .5))) @ M.Rotation(a_, 4, "Z") @ M.Translation(-V((c.x, c.y + .02, .5))) @ Q
    for i in range(3):
        for j in range(3):
            for k in range(3):
                if (i, j, k) == (2, 2, 2): continue
                o = box("p", "gold", ((i - 1) * u, (j - 1) * u, (k - 1) * u), (u * .9,) * 3, None, .012, 2); o.data.transform(Q)
    [q.data.transform(M.Rotation(pi, 4, "Z")) for q in PARTS["p"]]
    full(); worn(); sun((38, 0, -45), 3.6, 10, (1, .96, .9)); sun((58, 0, 130), 1.1, 40, (.8, .88, 1)); sun((66, 0, 10), 1.2, 10); shot("banner_" + n, (0, 0, 1), 1000, 270, 10, (0, -.13, 0))

# ---------- снаряды ----------
def case(y, r, L, p="brass"): lathe("p", p, [(y, r * .9), (y - .03, r * 1.04), (y - .09, r * 1.04), (y - .12, r * .95), (y - .16, r), (y - L * .82, r * .97), (y - L, r * .8)], 0, 0, 40)
def s_ap():  # подкалиберный: стрела с поддоном
    case(2.2, .5, 2.5, "brass"); lathe("p", "bare", [(-.25, .4), (-.5, .42), (-.75, .42), (-.8, .3), (-1.0, .26), (-1.05, .4), (-1.25, .4), (-1.3, .16)], 0, 0, 36); lathe("p", "steel", [(-1.2, .13), (-3.0, .13), (-3.25, .02)], 0, 0, 20)
def s_heat():
    case(2.2, .5, 2.6); lathe("p", "hetip", [(-.35, .4), (-.45, .47), (-1.6, .47), (-1.75, .38), (-2.2, .2), (-2.35, .13)], 0, 0, 40); lathe("p", "amber", [(-1.0, .476), (-1.12, .476)], 0, 0, 40); lathe("p", "bare", [(-2.3, .12), (-3.0, .12), (-3.1, .06)], 0, 0, 20)
def s_he():
    case(2.2, .5, 2.6); lathe("p", "shellg", [(-.35, .4), (-.45, .47), (-.6, .48), (-1.5, .47), (-2.1, .36), (-2.5, .22)], 0, 0, 40); lathe("p", "copper", [(-.55, .5), (-.72, .5)], 0, 0, 40); lathe("p", "amber", [(-1.35, .482), (-1.46, .478)], 0, 0, 40); lathe("p", "bare", [(-2.48, .2), (-2.75, .13), (-2.85, .05)], 0, 0, 24)
def s_atgm():  # управляемая ракета
    lathe("p", "shellg", [(2.4, .3), (2.3, .36), (-1.9, .36), (-2.3, .3), (-2.7, .14), (-2.85, .03)], 0, 0, 36); lathe("p", "hull", [(-1.55, .366), (-1.8, .366)], 0, 0, 36); lathe("p", "amber", [(-1.2, .366), (-1.3, .366)], 0, 0, 36)
    for a in (45, 135, 225, 315): box("p", "hull", RY(a) @ V((0, 1.75, .62)), (.05, .8, .6), RY(a), .015); box("p", "hull", RY(a) @ V((0, -1.0, .46)), (.04, .36, .3), RY(a), .012)
def s_mg():  # лента
    for i in range(7): patron("p", (i - 3) * .52, 1.5 + math.sin(i * .9) * .1, 0, .2, 2.0, .95)
    for i in range(6): box("p", "gun", ((i - 2.5) * .52, .75 + math.sin((i + .5) * .9) * .1, .02), (.5, .34, .2), None, .03); box("p", "gun", ((i - 2.5) * .52, -.05 + math.sin((i + .5) * .9) * .1, .02), (.46, .2, .2), None, .03)
def s_sabot30():  # очередь 30 мм
    for i in range(3):
        x = (i - 1) * .9; lathe("p", "brass", [(2.0, .3), (1.96, .36), (1.88, .36), (1.84, .32), (-.1, .34), (-.45, .26), (-.7, .25)], 0, x, 26); lathe("p", ("tip", "steel", "tip")[i], [(-.7, .25), (-1.2, .24), (-1.9, .12), (-2.05, .03)], 0, x, 22)
def s_smoke(): cyl("p", "hetip", (0, 1.2, 0), (0, -1.2, 0), .55, n=36, bevel=.06); cyl("p", "amber", (0, -.5, 0), (0, -.62, 0), .56, n=36, bevel=0); cyl("p", "bare", (0, -1.2, 0), (0, -1.4, 0), .2, n=20)
def s_wrench(): prism("p", "bare", [(-1.9, -.16), (1.2, -.2), (1.45, -.52), (2.05, -.55), (2.1, -.26), (1.72, -.18), (1.72, .18), (2.1, .26), (2.05, .55), (1.45, .52), (1.2, .2), (-1.9, .16), (-2.2, 0)], .14, bevel=.04)
SHELLS = dict(ap=s_ap, heat=s_heat, he=s_he, atgm=s_atgm, mg=s_mg, auto=s_sabot30, smoke=s_smoke, wrench=s_wrench)
def shell(n):
    reset(); SHELLS[n](); full(); studio(); L = 1.5 if n in ("mg", "auto") else 1.0; at = (0, 0, 0); shot("sh_" + n, (-1, -.18, .42) if n not in ("mg", "auto") else (0, -.12, 1), 320, 200, 6.3 if n not in ("mg", "auto") else 5.4, at, "Y")

# ---------- значки магазина: жетон (валюта игры), замок, звание ----------
def k_dog():
    def tag(ox, oy, oz, a):
        R = M.Translation(V((ox, oy, oz))) @ M.Rotation(math.radians(a), 4, "Z"); had = set(PARTS.get("p", [])); n = 28; o = []
        for i in range(n): t = 2 * pi * i / n; o.append((math.copysign(abs(math.cos(t)) ** .62, math.cos(t)) * .95, math.copysign(abs(math.sin(t)) ** .8, math.sin(t)) * 1.62))
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in o]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, .13), verts=[q for q in r["geom"] if isinstance(q, bmesh.types.BMVert)]); done(bm, "p", "bare", .05, 3, 40)
        tube("p", "steel", [(x * .87, y * .9, .13) for x, y in o] + [(o[0][0] * .87, o[0][1] * .9, .13), (o[1][0] * .87, o[1][1] * .9, .13)], .045, 8); cyl("p", "gun", (0, 1.3, .1), (0, 1.3, .145), .14, n=20, bevel=.01)
        for k, w in enumerate((.95, 1.05, .7, .9)): box("p", "gun", (-.55 + w / 2, .7 - k * .42, .135), (w, .16, .03), None, .008)
        for q in PARTS["p"]:
            if q not in had: q.data.transform(R)
    tag(-.35, -.1, 0, 14); tag(.5, -.25, .2, -16); a = [(-.72, 1.15, .12), (-.8, 1.7, .3), (-.3, 2.15, .3), (.4, 2.1, .4), (.95, 1.6, .4), (.86, .98, .34)]; [ball("p", "steel", V(a[i]).lerp(V(a[i + 1]), t / 5), .085, 12) for i in range(5) for t in range(5)]
def k_lock(): box("p", "bare", (0, -.45, 0), (2.1, 1.7, .7), None, .2, 3); tube("p", "steel", [(-.68, .2, 0), (-.68, 1.0, 0), (-.4, 1.55, 0), (0, 1.72, 0), (.4, 1.55, 0), (.68, 1.0, 0), (.68, .2, 0)], .2, 16); cyl("p", "gun", (0, -.35, .3), (0, -.35, .39), .24, n=24, bevel=.02); box("p", "gun", (0, -.72, .36), (.15, .55, .05), None, .02)
def k_rank(): [prism_z("p", "brass", [(-1.3, z), (0, z + .85), (1.3, z), (1.3, z + .42), (0, z + 1.27), (-1.3, z + .42)]) for z in (-1.35, -.6, .15)]
def prism_z(g, p, o):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in o]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, .3), verts=[q for q in r["geom"] if isinstance(q, bmesh.types.BMVert)]); done(bm, g, p, .06, 3, 40)
def k_atom():  # везёт ядерную бомбу: стальной круг с красной эмалью и золотым трилистником
    PAL.update(gold=((206, 150, 58), .3, .95, (250, 214, 132), .7)); paints(0)
    cyl("p", "steel", (0, .1, 0), (0, .1, .2), 1.62, n=72, bevel=.05); cyl("p", "enamr", (0, .1, .16), (0, .1, .25), 1.42, n=72, bevel=.03); cyl("p", "gold", (0, .1, .2), (0, .1, .34), .27, n=40, bevel=.03)
    for k in range(3):
        a0 = -pi / 2 + k * 2 * pi / 3 - pi / 6; o = [(math.cos(a0 + pi / 3 * i / 14) * 1.2, .1 + math.sin(a0 + pi / 3 * i / 14) * 1.2) for i in range(15)] + [(math.cos(a0 + pi / 3 * (1 - i / 8)) * .42, .1 + math.sin(a0 + pi / 3 * (1 - i / 8)) * .42) for i in range(9)]
        pz("gold", o, .2, .14, .03)
def k_pt(a, b, rim="bare"):  # щит точки захвата: ничья (сталь), Красные, Синие. Буква или флажок кладутся сверху
    def f():
        PAL.update(gold=((206, 150, 58), .3, .95, (250, 214, 132), .7)); paints(0); c, k = (0, .12), 2.5
        sh = lambda q: [(c[0] + x * q * k, c[1] + y * q * k) for x, y in ((-.5, .46), (-.26, .5), (0, .6), (.26, .5), (.5, .46), (.52, .0), (.4, -.36), (0, -.68), (-.4, -.36), (-.52, .0))][::-1]
        pz("armord", sh(1.12), .1, .16, .07); pz(rim, sh(1.04), .2, .14, .08, 3); pz(b, sh(.86), .27, .09, .02); pz(a, sh(.78), .3, .08, .05)
    return f
def k_ptf():  # золотой флажок для точки в центре
    PAL.update(gold=((206, 150, 58), .3, .95, (250, 214, 132), .7)); paints(0)
    tube("p", "gold", [(-.62, -1.05, .5), (-.62, 1.2, .5)], .075, 14); ball("p", "gold", V((-.62, 1.28, .5)), .13, 20)
    top = [(-.56 + 1.35 * i / 14, 1.05 + .11 * math.sin(i / 14 * 6.6)) for i in range(15)]; low = [(x, y - .88) for x, y in top]
    pz("gold", (top + low[::-1])[::-1], .46, .1, .03)
SIGNS = dict(dog=(k_dog, 4.7), lock=(k_lock, 3.7), rank=(k_rank, 3.4), atom=(k_atom, 3.5),
    pt_n=(k_pt("armor", "gun"), 3.95), pt_r=(k_pt("enamr", "enamrd", "gold"), 3.95), pt_b=(k_pt("enamb", "enambd", "gold"), 3.95), pt_f=(k_ptf, 3.0))
def sign(n): reset(); SIGNS[n][0](); full(); studio(); shot("k_" + n, (0, -.25, 1), 200, 200, SIGNS[n][1], (0, .1, 0))

# ---------- модули и экипаж (на схеме машины, вид сверху) ----------
def m_crew(): ball("p", "helm", (0, 0, .5), .62, 32, (1, 1.08, .9)); [cyl("p", "gun", (s * .5, .05, .42), (s * .74, .05, .42), .24, n=24, bevel=.04) for s in (-1, 1)]; [tube("p", "gun", [(s * .14 * k, -.6 + .06 * k, .7 - .02 * k), (s * .14 * k, 0, 1.08 - .05 * k), (s * .14 * k, .6, .66)], .05) for s in (-1, 1) for k in (1, 2)]; box("p", "gun", (0, -.66, .5), (.5, .14, .2), None, .05, 2); box("p", "tarp", (0, .12, -.2), (1.9, .8, .5), None, .2, 4)
def m_engine():
    box("p", "bare", (0, 0, 0), (1.5, 1.9, .5), None, .06, 2)
    for i in range(4):
        for s in (-1, 1): cyl("p", "steel", (s * .42, -.68 + i * .45, .2), (s * .62, -.68 + i * .45, .52), .17, n=20, bevel=.02); tube("p", "copper", [(s * .62, -.68 + i * .45, .5), (s * .92, -.68 + i * .45, .4), (s * .98, -.5 + i * .45, .2)], .06)
    cyl("p", "gun", (0, -1.0, .2), (0, -1.12, .2), .5, n=30, bevel=.03); box("p", "gun", (0, .1, .36), (.36, 1.3, .3), None, .05)
def m_ammo():
    for i in range(4): x = (i - 1.5) * .46; cyl("p", "brass", (x, .95, 0), (x, -.35, 0), .2, n=22, bevel=.02); cyl("p", ("tip", "shellg")[i % 2], (x, -.35, 0), (x, -.95, 0), .17, .03, 22, 0)
def m_fuel(): box("p", "shellg", (0, 0, 0), (1.3, 1.7, .5), None, .14, 3); [box("p", "hetip", (0, 0, .26), (1.5, .09, .04), M.Rotation(math.radians(a), 4, "Z"), .01) for a in (52, -52)]; cyl("p", "bare", (.35, .65, .2), (.35, .65, .4), .16, n=20)
def m_breech(): box("p", "bare", (0, .55, 0), (.95, .8, .8), None, .08, 2); cyl("p", "steel", (0, .2, 0), (0, -1.05, 0), .3, n=28, bevel=.02); cyl("p", "gun", (0, -.1, 0), (0, -.5, 0), .4, n=28, bevel=.03); box("p", "gun", (.6, .5, 0), (.2, .5, .5), None, .05)
def m_wheel():  # колесо сверху, светлое: красится на экране
    PAL["clay"] = ((190, 192, 188), .7, 0, (220, 220, 214), .4); PAL["clayd"] = ((120, 122, 118), .8, 0, (170, 170, 166), .3); cyl("p", "clay", (-.36, 0, 0), (.36, 0, 0), .95, n=48, bevel=.12)
    for i in range(-3, 5): box("p", "clayd", (0, (i - .5) * .24, .9 - abs(i - .5) * .06), (.6, .07, .12), None, .02)
def m_track():
    for i in range(16): box("p", "bare", (0, (i - 7.5) * .5, 0), (1.05, .4, .2), None, .05, 2); [box("p", "gun", (s * .28, (i - 7.5) * .5, .1), (.3, .26, .12), None, .04, 2) for s in (-1, 1)]; box("p", "steel", (0, (i - 7.5) * .5, .12), (.14, .3, .2), None, .03)
MODS = dict(crew=(m_crew, 2.3), engine=(m_engine, 2.5), ammo=(m_ammo, 2.2), fuel=(m_fuel, 2.1), breech=(m_breech, 2.4), wheel=(m_wheel, 2.1))
def mod(n):
    reset()
    if n == "track": m_track(); full(); studio(); shot("m_track", (0, 0, 1), 72, 512, 8.0); return
    MODS[n][0](); full(); studio(); shot("m_" + n, (0, -.0, 1), 160, 160, MODS[n][1])

# ---------- фигурка бойца: шесть кусков в одном кадре, на экране каждый красится сам ----------
def man():
    LIM = {"head": [("clay", (0, 0, 5.05), (1.15, 1.1, 1.1), .3), ("clayd", (0, .04, 5.42), (1.4, 1.4, .72), .32), ("clayd", (0, -.62, 5.3), (.9, .2, .18), .06), ("clayd", (0, -.5, 4.62), (.7, .3, .12), .04)],
     "body": [("clay", (0, 0, 3.35), (2.0, 1.0, 2.0), .1), ("clayd", (0, -.12, 3.5), (1.7, 1.1, 1.5), .12), *[("clay", (x, -.76, 2.95), (.44, .26, .6), .07) for x in (-.52, 0, .52)], ("clayd", (0, 0, 2.38), (2.06, 1.08, .24), .05), *[("clay", (x * .62, -.5, 4.2), (.3, .3, .5), .06) for x in (-1, 1)]]}
    for n, x in (("larm", 1), ("rarm", -1)): LIM[n] = [("clay", (x * 1.53, 0, 3.75), (.94, .95, 1.15), .12), ("clay", (x * 1.53, 0, 2.95), (.88, .9, .95), .1), ("clayd", (x * 1.53, -.05, 3.18), (1.0, 1.02, .4), .1), ("clayd", (x * 1.53, 0, 2.3), (.8, .8, .42), .1)]
    for n, x in (("lleg", 1), ("rleg", -1)): LIM[n] = [("clay", (x * .52, 0, 1.75), (.95, .98, 1.1), .1), ("clay", (x * .52, 0, .9), (.88, .92, .9), .1), ("clayd", (x * .52, -.12, 1.32), (.82, .98, .46), .14), ("clayd", (x * .52, -.08, .3), (.98, 1.2, .6), .12)]
    for n, L in LIM.items():
        reset(); PAL["clay"] = ((176, 178, 174), .7, 0, (214, 214, 210), .5); PAL["clayd"] = ((132, 135, 130), .75, 0, (190, 190, 184), .5)
        for p, c, s, b in L: box("p", p, c, s, None, b, 4)
        full(); worn(); studio(); shot("b_" + n, (0, -1, .06), 232, 360, 6.5, (0, 0, 2.95))
# ---------- оружие: снимок сбоку, чуть сверху ----------
def coins(n, quick=False):  # набор жетонов: k_coins<n>.png для полки, v большой
    A_ = {1: (-.3, -1, .75), 2: (-.35, -1, .5), 3: (-1, -.75, .6), 4: (-1, -.55, .62), 5: (.42, -1, .3)}[n]; reset(); G2 = dict(G, HERE_=ROOT + "/tools/guns"); exec(compile(open(ROOT + "/tools/guns/coins%d.py" % n, encoding="utf-8").read(), "c", "exec"), G2); G2["build"](); full()
    studio(); bpy.context.view_layer.update(); O = [o for L in PARTS.values() for o in L]; d = V(A_).normalized(); R = (-d).to_track_quat("-Z", "Y").to_matrix().inverted(); P = [R @ v.co for o in O for v in o.data.vertices]; lo = [min(p[i] for p in P) for i in (0, 1)]; hi = [max(p[i] for p in P) for i in (0, 1)]
    at = R.inverted() @ V(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0)); shot("k_coins%d" % n, A_, 480, 300, max(hi[0] - lo[0], (hi[1] - lo[1]) * 1.6) * 1.04, at, "Y")
def gun(gid):
    import json
    sc = reset(); m = bpy.data.materials.new("B"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    for kind, inp, d in (("col", "Base Color", "lift"), ("rgh", "Roughness", "tex"), ("met", "Metallic", "tex"), ("nrm", None, "tex")):
        q = t.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load("%s/art/guns/%s/%s_%s.png" % (ROOT, d, gid, kind)); q.image.colorspace_settings.name = "sRGB" if kind == "col" else "Non-Color"
        if inp: t.links.new(q.outputs[0], b.inputs[inp])
        else: nn = t.nodes.new("ShaderNodeNormalMap"); t.links.new(q.outputs[0], nn.inputs["Color"]); t.links.new(nn.outputs[0], b.inputs["Normal"])
    bpy.ops.import_scene.gltf(filepath=ROOT + "/art/guns/glb/%s.glb" % gid); lo, hi = V((1e9,) * 3), V((-1e9,) * 3); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        o.data.materials.clear(); o.data.materials.append(m)
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3): lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
    studio(); d = V((-1, -.22, .2)).normalized(); c = (lo + hi) / 2; L = hi - lo; w, h = (512, 208) if L.y > L.z * 1.6 else (300, 300); s = max(L.y * 1.02 + L.x * .3, (L.z * 1.06 + L.x * .3) * w / h)
    shot("g_" + gid, d, w, h, s, c)

# ---------- техника по списку блоков из игры ----------
def load(gid, at=None, yaw=0):
    """Модель из списка блоков (машина или дом). at: куда поставить в сцене, yaw: поворот башни в градусах."""
    sc = bpy.context.scene; mats = {}; root = {}; P = []; at = at or M.Identity(4)
    for l in open(ROOT + "/art/icons/dump/%s.txt" % gid):
        q = l.split(); part, sh = q[0], q[1]; f = [float(x) for x in q[2:17]]; P.append((part, sh, f, q[17], q[18], float(q[19])))
    def material(hx, mt, clay):
        k = "clay" if clay else hx + mt
        if k in mats: return mats[k]
        m = bpy.data.materials.new(k); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]; c = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
        if clay: c = (.2, .21, .2)
        no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .9; no.inputs["Detail"].default_value = 8; tc = N.new("ShaderNodeTexCoord"); geo = N.new("ShaderNodeNewGeometry"); L.new(geo.outputs["Position"], no.inputs["Vector"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = [x * .72 for x in c] + [1]; mx.inputs[7].default_value = [min(1, x * 1.2) for x in c] + [1]; L.new(no.outputs[0], mx.inputs[0])
        bv = N.new("ShaderNodeBevel"); bv.inputs[0].default_value = .05; bv.samples = 4; dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; L.new(bv.outputs[0], dt.inputs[0]); L.new(geo.outputs["Normal"], dt.inputs[1]); ed = N.new("ShaderNodeMapRange"); ed.inputs[1].default_value = 1; ed.inputs[2].default_value = .9; ed.inputs[3].default_value = 0; ed.inputs[4].default_value = .35; L.new(dt.outputs["Value"], ed.inputs[0])
        m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; L.new(ed.outputs[0], m2.inputs[0]); L.new(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = [min(1, x * 1.7 + .05) for x in c] + [1]; L.new(m2.outputs[2], b.inputs["Base Color"]); L.new(bv.outputs[0], b.inputs["Normal"])
        b.inputs["Roughness"].default_value = .12 if mt == "Glass" else .62; b.inputs["Metallic"].default_value = .1
        if mt == "Neon": b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 1.5
        mats[k] = m; return m
    meshes = {}
    def mesh(sh):
        if sh in meshes: return meshes[sh]
        bm = bmesh.new()
        if sh == "Cy": bmesh.ops.create_cone(bm, cap_ends=True, segments=36, radius1=.5, radius2=.5, depth=1); bmesh.ops.rotate(bm, verts=bm.verts, matrix=M.Rotation(pi / 2, 3, "Y"))
        elif sh == "We":
            v = [bm.verts.new(p) for p in ((-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5))]
            for f in ((0, 1, 2, 3), (3, 2, 4, 5), (0, 5, 4, 1), (0, 3, 5), (1, 4, 2)): bm.faces.new([v[i] for i in f])
        else: bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(sh); bm.to_mesh(me); bm.free(); me.materials.append(None); meshes[sh] = me; return me
    # игра: верх Y, перёд −Z -> Blender: верх Z, перёд −Y
    B = M(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); B = M(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); O = []
    for part, sh, f, hx, mt, tr in P:
        if tr > .95: continue
        x, y, z = f[3:6]; r = f[6:]; W_ = M(((r[0], r[1], r[2], x), (r[3], r[4], r[5], y), (r[6], r[7], r[8], z), (0, 0, 0, 1))) @ M.Diagonal((f[0], f[1], f[2], 1)); o = bpy.data.objects.new(part, mesh(sh)); tw = part in ("turret", "gun", "mg"); pv = V((0, PIV.get(gid, 0) * .357, 0)); o.matrix_world = at @ (M.Translation(pv) @ M.Rotation(math.radians(yaw), 4, "Z") @ M.Translation(-pv) if tw else M.Identity(4)) @ B @ W_; sc.collection.objects.link(o)
        o.material_slots[0].link = "OBJECT"; o["hx"], o["mt"] = hx, mt; O.append(o)
    bpy.context.view_layer.update()
    def bounds(L):
        lo, hi = V((1e9,) * 3), V((-1e9,) * 3)
        for o in L:
            for c in o.bound_box:
                w = o.matrix_world @ V(c)
                for i in range(3): lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
        return lo, hi
    def dress(clay):
        for o in O: o.material_slots[0].material = material(o["hx"], o["mt"], clay)
    return O, dress, bounds
def machine(gid):
    sc = reset(); O, dress, bounds = load(gid)
    if "top" in A: studio(); dress(True); [setattr(o, "hide_render", o.name.split(".")[0] not in {"turret", "gun", "mg"}) for o in O]; shot("t_" + gid, (0, 0, 1), 512, 512, 42.0, (0, PIV.get(gid, 0) * .357, 0)); return
    studio(); dress(False); lo, hi = bounds(O); c = (lo + hi) / 2; L = hi - lo
    d = V((-1, -1.05, .5)).normalized(); s = (L.y + L.x) * .74; s = max(s, (L.z * .9 + (L.x + L.y) * .36) * 640 / 360); shot("v_" + gid, d, 640, 360, s * 1.02, c)
    sc.cycles.samples = 48; shot("s_" + gid, (-1, 0, .02), 512, 190, max(L.y, L.z * 512 / 190) * 1.03, c)
    dress(True); S = 34.0  # схема: одинаковый масштаб, корпус и башня отдельно, середина картинки = середина корпуса и ось башни
    T = {"turret", "gun", "mg"}; piv = V((0, 0, 0))
    for o in O: o.hide_render = o.name.split(".")[0] in T
    shot("h_" + gid, (0, 0, 1), 300, 512, S, (0, 0, 0))
    import re
    for o in O: o.hide_render = o.name.split(".")[0] not in T
    shot("t_" + gid, (0, 0, 1), 512, 512, 42.0, (0, PIV.get(gid, 0) * .357, 0))
PIV = {"t90m": -4, "m1a2": 1, "leo2": 1, "m1151": 3, "m1151t": 3, "btr80": -13, "btr82": -13}  # ось башни, кубики
if __name__ == "__main__":
    k, names = A[0], A[1:]
    if k == "plates": [plate(n, *PLATES[n]) for n in (names or PLATES)]
    if k == "score": score()
    if k == "banner": [banner(n) for n in (names or "rbn")]
    if k == "shells": [shell(n) for n in (names or SHELLS)]
    if k == "mods": [mod(n) for n in (names or [*MODS, "track"])]
    if k == "man": man()
    if k == "coins": [coins(int(n)) for n in (names or "12345")]
    if k == "signs": [sign(n) for n in (names or SIGNS)]
    if k == "guns": [gun(n) for n in names]
    if k == "machines": [machine(n) for n in names if n != "top"]
