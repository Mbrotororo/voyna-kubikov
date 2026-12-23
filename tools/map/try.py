import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, houses, preview
for q in ("things", "nature"):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), q + ".py")): __import__(q)
A = sys.argv[sys.argv.index("--") + 1:]; out = A[0]; preview.scene((.8, .84, .9) if "snow" in A else (.10, .13, .05)); x = 0
kit.K.snow = "snow" in A
for a in A[1:]:
    if a in ("snow", "low", "in", "tight", "tall"): continue
    n, i = (a.split(":") + ["0"])[:2]; t = time.time(); k = houses.BLD[n](int(i), "low" in A).bake(0 if n in getattr(sys.modules.get('nature'), 'NAT', ()) else 16); W, H, D = houses.BLD[n].size
    print(a, "треугольников", sum(len(f) for _, f in k.groups.values()), "вершин", sum(len(v) for v, _ in k.groups.values()), "кусков", len(k.groups), "кубиков", int((k.v > 0).sum()), "c", round(time.time() - t, 1), flush=True)
    preview.put(k, (x, 0, 0)); x += W * (.7 if "tight" in A else 1) + (0 if "tight" in A else 8)
x -= 8
"tall" in A and (preview.shot(out, (x * .5 + 30, 14, D + 78), (x * .5, 34, D * .4), fov=58), sys.exit())
preview.shot(out, (x * .5 + x * .42 + 16, 26, D + 46 + x * .35), (x * .5, 13, D * .4))
