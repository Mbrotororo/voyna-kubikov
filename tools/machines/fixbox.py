"""Сверить места и размеры кусков с самим glb (лишние точки без граней портят их): python tools/machines/fixbox.py tiger2 kv2 ...  Правит <файл>_parts.json и <файл>.data.luau."""
import json, os, re, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.stdout.reconfigure(encoding="utf-8")
for F in sys.argv[1:]:
    b = open(ROOT + "/art/machines/%s.glb" % F, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n])
    pj = ROOT + "/art/machines/%s_parts.json" % F; P = json.load(open(pj)); dl = ROOT + "/src/shared/Machines/%s.data.luau" % F; s = open(dl, encoding="utf-8").read(); k = 0
    for m in j["meshes"]:
        q = P.get(m["name"])
        if not q: continue
        A = [j["accessors"][p["attributes"]["POSITION"]] for p in m["primitives"]]; lo = [min(a["min"][i] for a in A) for i in range(3)]; hi = [max(a["max"][i] for a in A) for i in range(3)]
        size = [round(h - l, 4) for l, h in zip(lo, hi)]; at = [round((h + l) / 2, 4) for l, h in zip(lo, hi)]; at = [-at[0], at[1], -at[2]]
        if q["g"] in ("road", "wheel", "idler", "sprocket") or max(abs(x - y) for x, y in zip(size + at, q["size"] + q["at"])) < .02: continue
        was = q["at"]; 
        nm = m["name"].split("_", 1)[1]; pat = r'\{ "%s", (\d+), [^}]*\}' % re.escape(nm); s, c = re.subn(pat, lambda r: '{ "%s", %s, %g, %g, %g }' % (nm, r.group(1), *at), s); q["at"], q["size"] = at, size; k += 1
        print(m["name"], was, "->", at, "в данных", c)
    if k: json.dump(P, open(pj, "w")); open(dl, "w", encoding="utf-8", newline="\n").write(s)
    print(F, "поправлено", k)
