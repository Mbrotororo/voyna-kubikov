"""art/sky/ids.json -> src/shared/SkyArt.luau"""
import json, os
r = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); d = json.load(open(os.path.join(r, "art", "sky", "ids.json"))); o = {}
for k, v in sorted(d.items()): m, s = k.split("_"); o.setdefault(m, []).append("%s = %s" % (s, str(v).split("/")[-1]))
open(os.path.join(r, "src", "shared", "SkyArt.luau"), "w", encoding="utf-8", newline="\n").write("-- Стороны неба каждой карты. Создаёт tools/gen/sky_data.py\nreturn {\n" + "".join("\t%s = { %s },\n" % (m, ", ".join(l)) for m, l in o.items()) + "}\n")
print({m: len(l) for m, l in o.items()})
