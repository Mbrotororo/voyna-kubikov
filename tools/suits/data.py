"""art/suits/parts.json + mesh.json (номера моделей) + tex/ids.json -> src/shared/SuitParts.luau"""
import json, os
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda p: json.load(open(R + "/art/suits/" + p, encoding="utf-8")); parts, mesh, tex = J("parts.json"), J("mesh.json"), J("lift/ids.json"); n = lambda s: s.replace("rbxassetid://", ""); miss = []
def T(k):
    if k not in tex: miss.append(k)
    return n(tex.get(k, "0"))
o = ["-- Пишет tools/suits/data.py, руками не править. Форма бойцов: номер модели, сдвиг от середины части тела, размер; листы картинок по расцветкам.", "return {"]
for g, q in sorted(parts.items()):
    o.append("\t%s = {" % g); o.append("\t\tparts = {")
    for s, L in q["sheets"].items():
        for p in L: m = mesh["%s_%s" % (g, p)]; c = q["parts"][p][0]; o.append("\t\t\t%s = { %s, \"%s\", %s, %s }," % (p, n(m[0]), s, ", ".join("%g" % (x + 0) for x in c), ", ".join("%g" % x for x in m[1:])))
    o.append("\t\t},"); o.append("\t\tsheets = {")
    for s in q["sheets"]:
        if not q["sheets"][s]: continue
        o.append("\t\t\t%s = { nrm = %s, met = %s, rgh = %s, col = { %s } }," % (s, T("%s_%s_nrm" % (g, s)), T("%s_%s_met" % (g, s)), T("%s_%s_rgh" % (g, s)), ", ".join("%s = %s" % (v, T("%s_%s_%s_col" % (g, s, v))) for v in q["variants"])))
    o += ["\t\t},", "\t},"]
open(R + "/src/shared/SuitParts.luau", "w", encoding="utf-8", newline="\n").write("\n".join(o + ["}", ""])); print("SuitParts", len(parts), "без картинок:", miss)
