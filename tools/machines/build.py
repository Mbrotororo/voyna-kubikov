"""blender -b --factory-startup -P tools/machines/build.py -- btr shot btr80 a b [draft]   снимки
blender -b --factory-startup -P tools/machines/build.py -- btr bake                      краска, куски, кубики, glb (pack.py)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; FILE = A[0]
def run(q): exec(compile(open(HERE + "/" + q, encoding="utf-8").read(), q, "exec"), globals())
SCRIPT = {**dict.fromkeys(("su27", "su30", "su33", "su34", "su35"), "flanker"), **dict.fromkeys(("mig29", "mig35"), "fulcrum"), **dict.fromkeys(("mig25", "mig31"), "foxbat"), **dict.fromkeys(("mig23", "mig27"), "flogger")}.get(FILE, FILE)
WHEELS, PLACE = [], []; run("lib.py"); run(SCRIPT + ".py")
if PLACE and "shot" in A: run("arms.py"); [ARM[q]() for q in sorted({p["g"][4:] for p in PLACE})]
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
if "bake" in A:
    if PLACE:                                                                       # авиация: листы по границе кусков, карты легче
        Q = GROUPS["hull"]; zc = Q["cuts"]["z"]; Q["sheet"] = sorted({min(zc, key=lambda v: abs(v - s)) for s in Q["sheet"]}); MAPS = dict(r=512)
    run("pack.py")
