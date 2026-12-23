"""Собрать src/shared/ParkMods.luau: места экипажа, двигателя, баков и снарядов у новой техники.
python tools/machines/mods.py ответ_помощников.json …   Дописывает машины в tools/machines/mods.json и собирает файл заново."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = R + "/tools/machines/mods.json"
HP = dict(driver=60, gunner=60, commander=60, loader=60, engine=160, fuel=70, ammo=60, rack=60, breech=90)
CREW = ("driver", "gunner", "commander", "loader")
base = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}
for a in sys.argv[1:]:
    for job in json.load(open(a, encoding="utf-8")):
        for m in job["machines"]:
            seen, out = set(), []
            for q in m["mods"]:
                if q["id"] in seen or q["id"] not in HP: continue  # два бака одного имени: запас у них общий, хватает одного места
                seen.add(q["id"]); out.append([q["id"], q["part"], q["at"], q["r"]])
            e = base.setdefault(m["id"], {}); e["mods"] = out
            if m.get("tubes"): e["tubes"] = m["tubes"]
json.dump(base, open(F, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1, sort_keys=True)
n = lambda v: "%g" % v
L = ["--!strict", "-- Начинка новой техники: где сидит экипаж, где двигатель, баки и снаряды, откуда выходят ракеты. Собрано tools/machines/mods.py. Руками не править.",
     "local V = Vector3.new", "return {"]
for k in sorted(base):
    e = base[k]; L.append("\t%s = {" % k); L.append("\t\tmods = {")
    for i, p, at, r in e["mods"]:
        L.append('\t\t\t{ id = "%s", part = "%s", at = V(%s), r = %s, hp = %d%s },' % (i, p, ", ".join(map(n, at)), n(r), HP[i], ", crew = true" if i in CREW else ""))
    L.append("\t\t},")
    if e.get("tubes"): L.append("\t\ttubes = { %s }," % ", ".join("V(%s)" % ", ".join(map(n, t)) for t in e["tubes"]))
    L.append("\t},")
L.append("} :: { [string]: any }")
open(R + "/src/shared/ParkMods.luau", "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print(len(base), "машин:", " ".join(sorted(base)))
