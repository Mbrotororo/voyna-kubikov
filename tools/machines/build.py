"""blender -b --factory-startup -P tools/machines/build.py -- btr shot btr80 a b [draft]   снимки
blender -b --factory-startup -P tools/machines/build.py -- btr bake                      краска, куски, кубики, glb (pack.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; FILE = A[0]
def run(q): exec(compile(open(HERE + "/" + q, encoding="utf-8").read(), q, "exec"), globals())
SCRIPT = {**dict.fromkeys(("su27", "su30", "su33", "su34", "su35"), "flanker"), **dict.fromkeys(("mig29", "mig35"), "fulcrum"), **dict.fromkeys(("mig25", "mig31"), "foxbat"), **dict.fromkeys(("mig23", "mig27"), "flogger")}.get(FILE, FILE)
WHEELS, PLACE = [], []; run("lib.py"); run(SCRIPT + ".py")
if PLACE and ("shot" in A or "blend" in A or "icon" in A): run("arms.py"); [ARM[q]() for q in sorted({p["g"][4:] for p in PLACE})]
O = join(); GROUPS.update({g: dict(on="hull") for g in O if g.startswith("arm_") and FILE not in ("arms", "nuke", "tsar", "jet", "cab")}); print("ДЕТАЛИ", FILE, {g: tris(o) for g, o in O.items()})
VIEWS = dict(a=((-70, 30, -92), (0, 11.5, -3)), b=((74, 44, 62), (0, 12, 2)), c=((-120, 13, 0), (0, 12.5, 0)), d=((10, 17, -78), (0, 14, -10)), e=((-34, 38, -58), (0, 17, -14)), f=((52, 34, -20), (3, 16, 2)))
VIEWS.update(globals().get("VIEW2", {}))
def scene_of(kind):
    """Оставить одну машину: корпус, башня, колёса на местах."""
    K = KINDS[kind]; CAMO.update(K["camo"]); keep = set(K["parts"].values()) | set(K.get("extra", [])) | {g for g in O if GROUPS[g].get("into") in K["parts"].values()}
    for g, o in O.items(): o.hide_render = g not in keep
    for q in PLACE: o = O[q["g"]].copy(); sc.collection.objects.link(o); o.hide_render = False; o.location = B(*q["at"]); o.rotation_euler = (0, rad(q.get("roll", 0)), 0)
    for q in globals().get("ROTORS", []): o = O[q["g"]].copy(); sc.collection.objects.link(o); o.hide_render = False; o.location = B(*q["at"]); o.rotation_euler = (0, rad(q.get("cant", 0)), .4) if q["axis"] == "y" else (.5, rad(-q.get("cant", 0)), 0)
    for q in WHEELS: o = O[q.get("g", "wheel")].copy(); sc.collection.objects.link(o); o.hide_render = False; o.location = B(*q["at"]); o.rotation_euler = (R.random() * 6, 0, 0 if q["side"] > 0 else pi)
if "jets" in A: run("jets.py"); sys.exit()
if "patch" in A: run("patch.py"); sys.exit()
if "shot" in A:
    kind = A[A.index("shot") + 1]; scene_of(kind); shade(); link("PR"); gpu(24 if "draft" in A else 64); studio(); floor(); far = globals().get("FAR", 1)
    for n in [q for q in A if q in VIEWS] or ["a", "b"]: e, t = VIEWS[n]; snap("%s_%s" % (kind, n), tuple(t[i] + (e[i] - t[i]) * far for i in range(3)), t, lens=globals().get("LENS") or (52 if n in "ab" else 60))
if "blend" in A:                                                                    # для больших картинок: blend KIND [угол пушки] [поворот башни] [air]
    kind = A[A.index("blend") + 1]; scene_of(kind); shade(); link("PR"); num = [float(q) for q in A[A.index("blend") + 2:] if q.lstrip("-").replace(".", "").isdigit()] + [0, 0]; P_ = KINDS[kind]["parts"]; piv = lambda g: B(*GROUPS[g].get("pivot", (0, 0, 0)))
    if "gun" in P_ and any(num):
        tg, gg = P_["turret"], P_["gun"]; T_ = M.Translation(piv(tg)) @ M.Rotation(rad(num[1]), 4, "Z") @ M.Translation(-piv(tg)); G_ = T_ @ M.Translation(piv(gg)) @ M.Rotation(rad(-num[0]), 4, "X") @ M.Translation(-piv(gg)); up_ = {gg} | {g for g in O if GROUPS[g].get("on") == "gun" or GROUPS[g].get("into") == gg}; tu_ = {tg} | {g for g in O if GROUPS[g].get("on") == "turret" or GROUPS[g].get("into") == tg or g in ("mg", P_.get("mg"))}
        for g, o in O.items(): o.matrix_world = G_ @ o.matrix_world if g in up_ else T_ @ o.matrix_world if g in tu_ else o.matrix_world
    if "air" in A and "gear" in O: O["gear"].hide_render = True
    c_ = bpy.data.collections.new(kind); [c_.objects.link(o) for o in sc.objects if o.type == "MESH" and not o.hide_render]; [bpy.data.materials[m.name].__setattr__("name", kind + "_" + m.name) for m in MATS.values()]; bpy.data.libraries.write(OUT + "/%s%s.blend" % (kind, "_air" if "air" in A else ""), {c_}, compress=False); print("СОХРАНЕНО", kind, len(c_.objects))
if "icon" in A:                                                                     # иконки меню и экрана: icon KIND. v_ общий вид, s_ сбоку, h_ сверху носом вверх
    kind = A[A.index("icon") + 1]; scene_of(kind); shade(); link("PR"); gpu(40); studio(1.15); sc.render.film_transparent = True; ICO = ROOT + "/art/icons/hud"
    bpy.context.view_layer.update(); pts = np.array([o.matrix_world @ v.co for o in sc.objects if o.type == "MESH" and not o.hide_render for v in o.data.vertices]); lo, hi = V(pts.min(0)), V(pts.max(0)); c_ = (lo + hi) / 2; L_ = hi - lo; air = KINDS[kind].get("air") or FILE not in ("t90", "btr", "m1a2", "leo2", "m1151") and "turret" not in KINDS[kind]["parts"] and not KINDS[kind].get("ground") and kind != "strv103"
    def ico(name, d, w_, h, up="Y"):
        d = V(d).normalized(); q = (-d).to_track_quat("-Z", up); r_, u_ = q @ V((1, 0, 0)), q @ V((0, 1, 0)); P2 = np.stack([pts @ np.array(r_), pts @ np.array(u_)], 1); a, b_ = P2.min(0), P2.max(0); s_ = max(b_[0] - a[0], (b_[1] - a[1]) * w_ / h) * 1.03 if h <= w_ else max(b_ - a) * 1.03
        mid = c_ + V(r_) * float((a[0] + b_[0]) / 2 - c_.dot(r_)) + V(u_) * float((a[1] + b_[1]) / 2 - c_.dot(u_)); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = s_; cam.data.clip_end = 3000; cam.location = mid + d * 900; cam.rotation_euler = q.to_euler()
        sc.render.resolution_x, sc.render.resolution_y = w_, h; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = ICO + "/%s.png" % name; bpy.ops.render.render(write_still=True); return s_, mid
    ico("v_" + kind, (-1, -1.15, .42) if air else (-1, -1.05, .5), 640, 360)
    if air: s_, mid = ico("h_" + kind, (0, 0, 1), 512, 512); import json; f = ICO + "/top.json"; J = json.load(open(f)) if os.path.exists(f) else {}; J[kind] = [round(s_ * .357, 3), round(-mid.x * .357, 3), round(mid.y * .357, 3)]; json.dump(J, open(f, "w"), indent=0, sort_keys=True)
    print("ИКОНКИ", kind)
if "plan" in A:                                                                     # схема на экране: plan KIND. h_ корпус сверху, t_ башня с пушкой, серые, масштаб одинаковый (34 и 42 стада)
    import re; kind = A[A.index("plan") + 1]; WIDE = {a: float(b) for a, b in re.findall(r"(\w+) = ([\d.]+)", re.search(r"local WIDE = \{(.*?)\}", open(ROOT + "/src/client/Controllers/MachineHud.luau", encoding="utf-8").read()).group(1))}; scene_of(kind); P_ = KINDS[kind]["parts"]; gpu(40); "icon" in A or studio(1.15); sc.render.film_transparent = True; up_ = {P_[q] for q in ("turret", "gun", "mg") if q in P_}; up_ |= {g for g in O if GROUPS[g].get("into") in up_ or GROUPS[g].get("on") in ("turret", "gun", "mg")}
    m_ = bpy.data.materials.new("clay"); m_.use_nodes = True; N_ = m_.node_tree; ao = N_.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 3; ao.samples = 8; ao.inputs["Color"].default_value = (.17, .18, .18, 1); N_.links.new(ao.outputs["Color"], N_.nodes["Principled BSDF"].inputs["Base Color"]); N_.nodes["Principled BSDF"].inputs["Roughness"].default_value = .7; sc.view_layers[0].material_override = m_
    vis = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; tur = [O[g] for g in up_]
    if "side" in A:                                                                  # s_ сбоку для ленты убийств: светлый, носом вправо
        bpy.context.view_layer.update(); pts = np.array([o.matrix_world @ v.co for o in vis for v in o.data.vertices]); pts = pts[pts[:, 2] < np.percentile(pts[:, 2], 99.6) + 3]; lo, hi = pts.min(0), pts.max(0); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = max(hi[1] - lo[1], (hi[2] - lo[2]) * 512 / 190) * 1.03; cam.data.clip_end = 3000
        d = V((-1, 0, .02)).normalized(); cam.location = V((lo + hi) / 2) + d * 900; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.resolution_x, sc.render.resolution_y = 512, 190; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = ROOT + "/art/icons/hud/s_%s.png" % kind; bpy.ops.render.render(write_still=True)
    for n, W_, S_, z, L_ in (("h_", 300, 34, 0, [o for o in vis if o not in tur]), ("t_", 512, 42, GROUPS[P_["turret"]]["pivot"][2], tur)) if "turret" in P_ else (("h_", 300, 34, 0, vis),):   # без башни (Strv 103): всё на одной картинке
        for o in vis: o.hide_render = o not in L_
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = S_ * WIDE.get(kind, 1) / .357; cam.data.clip_end = 3000; cam.location = B(0, 900, z); cam.rotation_euler = (0, 0, pi)
        sc.render.resolution_x, sc.render.resolution_y = W_, 512; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = ROOT + "/art/icons/hud/%s%s.png" % (n, kind); bpy.ops.render.render(write_still=True)
    print("СХЕМА", kind)
if "arms" in A[1:]:                                                                  # иконки подвесок: arms arms. a_<имя>, носом вправо
    shade(); link("PR"); gpu(48); studio(1.25); sc.render.film_transparent = True; only = [q for q in A[2:]]
    for g in sorted(q for q in O if q.startswith("arm_")):
        if only and g[4:] not in only: continue
        for q, o in O.items(): o.hide_render = q != g
        pts = np.array([O[g].matrix_world @ v.co for v in O[g].data.vertices]); d = V((-1, -.42, .3)).normalized(); q = (-d).to_track_quat("-Z", "Y"); r_, u_ = q @ V((1, 0, 0)), q @ V((0, 1, 0)); P2 = np.stack([pts @ np.array(r_), pts @ np.array(u_)], 1); a, b_ = P2.min(0), P2.max(0); c_ = V(pts.mean(0)); mid = c_ + V(r_) * float((a[0] + b_[0]) / 2 - c_.dot(r_)) + V(u_) * float((a[1] + b_[1]) / 2 - c_.dot(u_))
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = max(b_[0] - a[0], (b_[1] - a[1]) * 2) * 1.04; cam.data.clip_end = 3000; cam.location = mid + d * 900; cam.rotation_euler = q.to_euler()
        sc.render.resolution_x, sc.render.resolution_y = 384, 192; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = ROOT + "/art/icons/hud/a_%s.png" % g[4:]; bpy.ops.render.render(write_still=True)
    print("ИКОНКИ подвесок")
if "bake" in A:
    if PLACE:                                                                       # авиация: листы по границе кусков, карты легче
        Q = GROUPS["hull"]; zc = Q["cuts"]["z"]; Q["sheet"] = sorted({min(zc, key=lambda v: abs(v - s)) for s in Q["sheet"]}); MAPS = dict(r=512)
    run("pack.py")
