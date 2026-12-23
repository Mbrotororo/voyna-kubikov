"""Двигатели: art/jets/*.json (jets.py) и art/machines/jet_parts.json (jet.py) -> src/shared/Machines/jet.data.luau, а вырезанные куски корпуса -> art/jets/pieces.json.
python tools/machines/jets_data.py, потом parts.py"""
import json, glob, os, sys
sys.stdout.reconfigure(encoding="utf-8"); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = json.load(open(ROOT + "/art/machines/jet_parts.json")); P = {k: v for k, v in P.items() if "_arm" in k}
f = lambda q: "{ " + ", ".join("%g" % round(x, 4) for x in q) + " }"; L = ["-- Двигатели самолётов: канал, вентиляторы и турбины. Пишет tools/machines/jets_data.py, руками не править.", "-- fans: x, y, z, радиус (стады); turbs: x, y, z, радиус, наклон; spin: крутится кок, иначе спереди неподвижные лопатки", "return {", "\tjet = { cam = {} },"]; C = {}
for n in ("fan", "spin", "case", "igv", "turb"): L.append('\t%s = { "arm%s_1", %s },' % (n, n, ", ".join("%g" % x for x in P["jet_arm%s_1" % n]["at"])))
for q in sorted(glob.glob(ROOT + "/art/jets/*.json")):
    k = os.path.basename(q)[:-5]
    if k == "pieces": continue
    d = json.load(open(q)); P["jet_duct%s_1" % k] = dict(g="duct" + k, ch=1, sheet="duct", **d["duct"]); C.update(d["pieces"])
    L.append("\t%s = { duct = %s, spin = %s, fans = { %s }, turbs = { %s } }," % (k, f(d["duct"]["at"]), str(d["spin"]).lower(), ", ".join(map(f, d["fans"])), ", ".join(map(f, d["turbs"]))))
open(ROOT + "/src/shared/Machines/jet.data.luau", "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}"]) + "\n"); json.dump(P, open(ROOT + "/art/machines/jet_parts.json", "w")); json.dump(C, open(ROOT + "/art/jets/pieces.json", "w")); print("самолётов", len(L) - 10, "кусков корпуса", len(C))
