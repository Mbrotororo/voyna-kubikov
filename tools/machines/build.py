"""blender -b --factory-startup -P tools/machines/build.py -- btr shot btr80 a b [draft]   снимки
blender -b --factory-startup -P tools/machines/build.py -- btr bake                      краска, куски, кубики, glb (pack.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; FILE = A[0]
def run(q): exec(compile(open(HERE + "/" + q, encoding="utf-8").read(), q, "exec"), globals())
SCRIPT = {**dict.fromkeys(("su27", "su30", "su33", "su34", "su35"), "flanker"), **dict.fromkeys(("mig29", "mig35"), "fulcrum"), **dict.fromkeys(("mig25", "mig31"), "foxbat"), **dict.fromkeys(("mig23", "mig27"), "flogger")}.get(FILE, FILE)
WHEELS, PLACE = [], []; run("lib.py"); run(SCRIPT + ".py")
if PLACE and ("shot" in A or "blend" in A): run("arms.py"); [ARM[q]() for q in sorted({p["g"][4:] for p in PLACE})]
O = join(); GROUPS.update({g: dict(on="hull") for g in O if g.startswith("arm_") and FILE != "arms"}); print("ДЕТАЛИ", FILE, {g: tris(o) for g, o in O.items()})
VIEWS = dict(a=((-70, 30, -92), (0, 11.5, -3)), b=((74, 44, 62), (0, 12, 2)), c=((-120, 13, 0), (0, 12.5, 0)), d=((10, 17, -78), (0, 14, -10)), e=((-34, 38, -58), (0, 17, -14)), f=((52, 34, -20), (3, 16, 2)))
VIEWS.update(globals().get("VIEW2", {}))
def scene_of(kind):
    """Оставить одну машину: корпус, башня, колёса на местах."""
    K = KINDS[kind]; CAMO.update(K["camo"]); keep = set(K["parts"].values()) | set(K.get("extra", [])) | {g for g in O if GROUPS[g].get("into") in K["parts"].values()}
    for g, o in O.items(): o.hide_render = g not in keep
    for q in PLACE: o = O[q["g"]].copy(); sc.collection.objects.link(o); o.hide_render = False; o.location = B(*q["at"]); o.rotation_euler = (0, rad(q.get("roll", 0)), 0)
    for q in globals().get("ROTORS", []): o = O[q["g"]].copy(); sc.collection.objects.link(o); o.hide_render = False; o.location = B(*q["at"]); o.rotation_euler = (0, rad(q.get("cant", 0)), .4) if q["axis"] == "y" else (.5, rad(-q.get("cant", 0)), 0)
    for q in WHEELS: o = O[q.get("g", "wheel")].copy(); sc.collection.objects.link(o); o.hide_render = False; o.location = B(*q["at"]); o.rotation_euler = (R.random() * 6, 0, 0 if q["side"] > 0 else pi)
if "shot" in A:
    kind = A[A.index("shot") + 1]; scene_of(kind); shade(); link("PR"); gpu(24 if "draft" in A else 64); studio(); floor(); far = globals().get("FAR", 1)
    for n in [q for q in A if q in VIEWS] or ["a", "b"]: e, t = VIEWS[n]; snap("%s_%s" % (kind, n), tuple(t[i] + (e[i] - t[i]) * far for i in range(3)), t, lens=52 if n in "ab" else 60)
if "blend" in A:                                                                    # для больших картинок: blend KIND [угол пушки] [поворот башни] [air]
    kind = A[A.index("blend") + 1]; scene_of(kind); shade(); link("PR"); num = [float(q) for q in A[A.index("blend") + 2:] if q.lstrip("-").replace(".", "").isdigit()] + [0, 0]; P_ = KINDS[kind]["parts"]; piv = lambda g: B(*GROUPS[g].get("pivot", (0, 0, 0)))
    if "gun" in P_ and any(num):
        tg, gg = P_["turret"], P_["gun"]; T_ = M.Translation(piv(tg)) @ M.Rotation(rad(num[1]), 4, "Z") @ M.Translation(-piv(tg)); G_ = T_ @ M.Translation(piv(gg)) @ M.Rotation(rad(-num[0]), 4, "X") @ M.Translation(-piv(gg)); up_ = {gg} | {g for g in O if GROUPS[g].get("on") == "gun" or GROUPS[g].get("into") == gg}; tu_ = {tg} | {g for g in O if GROUPS[g].get("on") == "turret" or GROUPS[g].get("into") == tg or g in ("mg", P_.get("mg"))}
        for g, o in O.items(): o.matrix_world = G_ @ o.matrix_world if g in up_ else T_ @ o.matrix_world if g in tu_ else o.matrix_world
    if "air" in A and "gear" in O: O["gear"].hide_render = True
    c_ = bpy.data.collections.new(kind); [c_.objects.link(o) for o in sc.objects if o.type == "MESH" and not o.hide_render]; [bpy.data.materials[m.name].__setattr__("name", kind + "_" + m.name) for m in MATS.values()]; bpy.data.libraries.write(OUT + "/%s%s.blend" % (kind, "_air" if "air" in A else ""), {c_}, compress=False); print("СОХРАНЕНО", kind, len(c_.objects))
if "bake" in A:
    if PLACE:                                                                       # авиация: листы по границе кусков, карты легче
        Q = GROUPS["hull"]; zc = Q["cuts"]["z"]; Q["sheet"] = sorted({min(zc, key=lambda v: abs(v - s)) for s in Q["sheet"]}); MAPS = dict(r=512)
    run("pack.py")
