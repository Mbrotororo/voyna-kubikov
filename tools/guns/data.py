"""art/guns/parts.json + номера моделей (art/guns/mesh.json) + номера картинок (tex/ids.json, art/fx/ids.json) -> src/shared/GunParts.luau"""
import json, os
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda p: json.load(open(R + "/art/" + p, encoding="utf-8"))
parts, mesh, tex, fx = J("guns/parts.json"), J("guns/mesh.json"), {**J("guns/tex/ids.json"), **J("guns/lift/ids.json")}, J("fx/ids.json") if os.path.exists(R + "/art/fx/ids.json") else {}
def avg(g):  # средний цвет: им закрашена деталь, пока картинка не подгрузилась
    a = np.asarray(Image.open(R + "/art/guns/lift/%s_col.png" % g).convert("RGB").resize((256, 256))).reshape(-1, 3); m = a[a.sum(axis=1) > 95]; return tuple(int(v) for v in np.median(m, axis=0)) if len(m) else (60, 62, 66)
n = lambda s: s.replace("rbxassetid://", ""); o = ["-- Пишет tools/guns/data.py, руками не править. Модели и картинки оружия: номер модели, середина и размер в стадах.", "return {", "\tfx = { %s }," % ", ".join("%s = %s" % (k, n(v)) for k, v in sorted(fx.items())), "\tguns = {"]; miss = []
for g in sorted(parts):
    t = [tex.get("%s_%s" % (g, k)) for k in ("col", "nrm", "met", "rgh")]; miss += [g] if None in t else []
    o.append("\t\t%s = { tex = { %s }, avg = { %d, %d, %d }, parts = {" % ((g, ", ".join(n(x) if x else "0" for x in t)) + avg(g)))
    for p, (c, s) in parts[g]["parts"].items(): m = mesh["%s_%s" % (g, p)]; o.append("\t\t\t%s = { %s, %s, %s }," % (p, n(m[0]), ", ".join("%g" % (x + 0) for x in c), ", ".join("%g" % x for x in m[1:])))
    o.append("\t\t} },")
open(R + "/src/shared/GunParts.luau", "w", encoding="utf-8", newline="\n").write("\n".join(o + ["\t},", "}", ""])); print("GunParts:", len(parts), "без картинок:", miss)
