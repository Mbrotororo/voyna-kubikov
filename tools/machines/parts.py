"""После ввоза glb в Studio: номера моделей и листов краски -> src/shared/MachineParts.luau.
python tools/machines/parts.py ввезено.txt     (строки «имя|номер|x|y|z», их печатает tools/studio/mesh_ids.luau)"""
import json, os, re, sys, glob
sys.stdout.reconfigure(encoding="utf-8"); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A = ROOT + "/art/machines"; OUT = ROOT + "/src/shared/MachineParts.luau"; SAVE = ROOT + "/art/machines_ids.json"
ids = json.load(open(SAVE)) if os.path.exists(SAVE) else {}
for l in open(sys.argv[1], encoding="utf-8") if len(sys.argv) > 1 else []:
    q = l.strip().split("|")
    if len(q) == 5 and re.search(r"\d+$", q[1]): ids[q[0]] = [int(re.search(r"\d+$", q[1]).group())] + [round(float(x), 4) for x in q[2:]]
json.dump(ids, open(SAVE, "w"), indent=0); tex = {k: int(re.search(r"\d+$", v).group()) for k, v in json.load(open(A + "/up/ids.json")).items()}; L = ["-- Номера моделей и листов краски техники. Пишет tools/machines/parts.py, руками не править.", "-- parts: модель, размер, середина, лист; sheets: цвет, шероховатость, рельеф", "return {"]; miss = []; n = 0
for f in sorted(glob.glob(ROOT + "/src/shared/Machines/*.data.luau")):
    F = os.path.basename(f)[:-10]; src = open(f, encoding="utf-8").read(); PL = json.load(open(A + "/%s_parts.json" % F))
    for m in re.finditer(r"^\t(\w+) = \{ (?:cell|cam) = ", src, re.M):
        k = m.group(1); body = src[m.start():]; body = body[:body.index("\n\t\t} },")] if "\n\t\t} }," in body else body
        use = [q for q in PL if q.split("_", 1)[1] in set(re.findall(r'\{ "(\w+_\d+)", \d+', body)) | {g + "_1" for g in re.findall(r'\{ g = "(\w+)"', body)}] if k != "arms" else list(PL)
        L.append("\t%s = { parts = {" % k); sh = {}
        for q in use:
            p = PL[q]; i = ids.get(q)
            if not i: miss.append(q); continue
            if max(abs(a - b) for a, b in zip(i[1:], p["size"])) > .02: print("размер не сошёлся", q, i[1:], p["size"])
            L.append('\t\t%s = { %d, %g, %g, %g, %g, %g, %g, "%s" },' % (q.split("_", 1)[1], i[0], *i[1:], *p["at"], p["sheet"])); n += 1; sh[p["sheet"]] = [tex.get("%s_%s_%s" % (F, p["sheet"], s)) or tex.get("%s_%s_%s_%s" % (F, p["sheet"], k, s)) or 0 for s in "crn"]
        for s, t in sh.items():
            if not t[0]: print("нет краски", k, s)
        L += ["\t}, sheets = { %s } }," % ", ".join("%s = { %d, %d, %d }" % (s, *t) for s, t in sh.items())]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}"]) + "\n"); print("кусков", n, "нет номеров", len(miss), miss[:8])
