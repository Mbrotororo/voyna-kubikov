"""art/hangar/parts.json + mesh.json (номера моделей) + up/ids.json (листы) -> src/shared/HangarParts.luau"""
import json, os
Z = os.environ.get("ZAL", "hangar"); LUA = {"hangar": "HangarParts", "hall": "HallParts"}[Z]   # ZAL=hall python tools/hangar/data.py: то же для начальной комнаты
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda p: json.load(open(R + "/art/%s/" % Z + p, encoding="utf-8")) if os.path.exists(R + "/art/%s/" % Z + p) else {}; P, Q, T = J("parts.json"), J("mesh.json"), J("up/ids.json"); n = lambda s: str(s).replace("rbxassetid://", ""); miss = []
o = ["-- Пишет tools/hangar/data.py, руками не править. Зал: номер модели, номер листа, середина куска (x, y, z от середины круга), размер.", "return {"]
for g, (c, s) in sorted(P.items()):
    m = Q.get(Z + "_" + g); t = T.get(g)
    if not m or not t: miss.append(g); continue
    o.append("\t%s = { %s, %s, %s, %s }," % (g, n(m[0]), n(t), ", ".join("%.4f" % (v + 0) for v in (-c[0], c[2], c[1])), ", ".join("%g" % v for v in m[1:])))
open(R + "/src/shared/%s.luau" % LUA, "w", encoding="utf-8", newline="\n").write("\n".join(o + ["}", ""])); print(LUA, len(o) - 3, "не хватает:", miss)
