"""Прочность построек: во сколько раз поднять предел, чтобы целая не падала сама. python hard.py номер/всего, потом hard.py join"""
import sys, os, glob, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../studio"); sys.stdout.reconfigure(encoding="utf-8")
if sys.argv[1] == "join":
    o = {}
    for f in glob.glob(HERE + "/_out/hard_*"):
        for k, h in json.load(open(f)): o[k] = max(o.get(k, 1), h)
    open(HERE + "/../../src/shared/Art/Hard.luau", "w", encoding="utf-8", newline="\n").write("-- Собрано tools/map/hard.py, руками не править\nreturn { " + ", ".join(f"{k} = {round(h * 1.9, 1)}" for k, h in sorted(o.items()) if h > 1) + " }\n"); print("прочность", {k: h for k, h in o.items() if h > 1}); sys.exit()
hp = HERE + "/../../src/shared/Art/Hard.luau"
if not os.path.exists(hp): open(hp, "w").write("return {}\n")
from luapy import *
HERE = os.path.dirname(os.path.abspath(__file__))  # luapy приносит своё HERE
a = list(map(int, sys.argv[1].split("/"))); g = Game(); V = g.shared("Vox"); H = g.shared("MapHomes"); H["Hard"].d.clear(); J = []
for k in H["Size"].d:
    if k in H["Nat"].d or k in ("frame", "portal", "cellar", "stairs"): continue
    J += [(k, v, w) for v in range(int(H["Count"][k])) for w in (False, True) if not w or H["name"](k, v, True) != H["name"](k, v, False)]
J.sort(key=lambda q: -H["Size"][q[0]].X * H["Size"][q[0]].Y * H["Size"][q[0]].Z); R = []
for k, v, w in J[a[0]::a[1]]:
    best = None
    for h in (1, 1.5, 2, 3, 4, 6, 8, 12, 20):
        b = H["make"](k, v, 0, w); b["hard"] = h; P = V["collapse"](b, 0, b["ny"] - 1, None).arr(); s = sum(p["body"]["n"] for p in P)
        if best is None or s < best[1] - 60: best = (h, s)
        if s < 12: break
    R.append((k, best[0])); best[1] >= 12 and print("  ", H["name"](k, v, w), "прочность", best[0], "падает само", best[1])
json.dump(R, open(f"{HERE}/_out/hard_{a[0]}", "w"))
