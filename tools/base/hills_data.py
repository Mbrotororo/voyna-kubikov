"""Горы и лес для меню: номера моделей и красок -> src/shared/HillsPlan.luau.
python tools/base/hills_data.py ввезено.txt [папка]    (строки «имя|номер|x|y|z», их печатает tools/studio/mesh_ids.luau)"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = ROOT + "/art/" + (sys.argv[2] if len(sys.argv) > 2 else "hills"); SAVE = D + "/mesh.json"
ids = json.load(open(SAVE)) if os.path.exists(SAVE) else {}; J = {}
for p in ("near", "mid", "far", "wood"): J.update(json.load(open(D + "/%s.json" % p)))
for l in open(sys.argv[1], encoding="utf-8"):
    q = l.strip().split("|")
    if q[0] in J: ids[q[0]] = [int(re.search(r"\d+$", q[1]).group())] + [round(float(v), 3) for v in q[2:5]]
json.dump(ids, open(SAVE, "w"), indent=0); T = {k: int(re.search(r"\d+$", v).group()) for k, v in json.load(open(D + "/ids.json")).items()}; o = ["-- Пишет tools/base/hills_data.py, руками не править. Горы и лес за базой: номер модели, номер краски, середина x y z, размер, поворот.", "return {"]
for k, (c, s, _) in J.items():
    if k not in ids: print("нет номера", k); continue
    flip = c[1] > 0; x, y, z = (c[0], c[2], -c[1]) if flip else (-c[0], c[2], c[1])          # первая выпечка стояла зеркально
    if max(abs(a - b) for a, b in zip(ids[k][1:], (s[0], s[2], s[1]))) > .1: print("размер не сошёлся", k, ids[k][1:], s)
    o.append("\t%s = { %d, %d, %g, %g, %g, %g, %g, %g, %d }," % (k, ids[k][0], T["wood" if k.startswith("wood") else k], round(x, 3), round(y, 3), round(z, 3), *ids[k][1:], 180 if flip else 0))
open(ROOT + "/src/shared/HillsPlan.luau", "w", encoding="utf-8", newline="\n").write("\n".join(o + ["}", ""])); print("HillsPlan", len(o) - 2)
