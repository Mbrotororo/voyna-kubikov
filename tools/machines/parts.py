"""После ввоза glb в Studio: номера моделей и листов краски -> src/shared/MachineParts.luau.
python tools/machines/parts.py ввезено.txt     (строки «имя|номер|x|y|z», их печатает tools/studio/mesh_ids.luau)"""
import json, os, re, sys, glob, numpy as np; from PIL import Image
sys.stdout.reconfigure(encoding="utf-8"); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A = ROOT + "/art/machines"; OUT = ROOT + "/src/shared/MachineParts.luau"; SAVE = ROOT + "/art/machines_ids.json"
ids = json.load(open(SAVE)) if os.path.exists(SAVE) else {}; CUT = ROOT + "/art/jets/pieces.json"; CUT = json.load(open(CUT)) if os.path.exists(CUT) else {}
for l in open(sys.argv[1], encoding="utf-8") if len(sys.argv) > 1 else []:
    q = l.strip().split("|")
    if len(q) == 5 and re.search(r"\d+$", q[1]): ids[q[0]] = [int(re.search(r"\d+$", q[1]).group())] + [round(float(x), 4) for x in q[2:]]
json.dump(ids, open(SAVE, "w"), indent=0); PATCHED = {k for q in glob.glob(ROOT + "/art/jets/patch/*.json") for k in json.load(open(q))}; tex = {k: int(re.search(r"\d+$", v).group()) for k, v in json.load(open(A + "/up/ids.json")).items()}; L = ["-- Номера моделей и листов краски техники. Пишет tools/machines/parts.py, руками не править.", "-- parts: модель, размер, середина, лист; sheets: картинка, шероховатость, рельеф, средний цвет (им машина окрашена, пока картинка не скачалась)", "return {"]; miss = []; n = 0; avg = {}
def mean(f):
    if not os.path.exists(f): print("нет листа", f); return 110, 114, 96
    a = np.asarray(Image.open(f).convert("RGB").resize((128, 128), Image.BOX), float).reshape(-1, 3); a = a[a.max(1) > 26] if (a.max(1) > 26).sum() > 400 else a      # чёрные поля листа не считаем
    return tuple(int(x) for x in a.mean(0))
for f in sorted(glob.glob(ROOT + "/src/shared/Machines/*.data.luau")):
    F = os.path.basename(f)[:-10]; src = open(f, encoding="utf-8").read(); PL = json.load(open(A + "/%s_parts.json" % F)); PL.update({k: v for k, v in CUT.items() if k in PL}); pj = ROOT + "/art/jets/patch/%s.json" % F; PL.update({k: v for k, v in (json.load(open(pj)) if os.path.exists(pj) else {}).items() if k in PL and ids.get(k) and max(abs(x - y) for x, y in zip(ids[k][1:], v["size"])) < .02 and k in PATCHED})      # куски с прорезанными входами: место и размер после jets.py
    for m in re.finditer(r"^\t(\w+) = \{ (?:cell|cam) = ", src, re.M):
        k = m.group(1); body = src[m.start():]; body = body[:body.index("\n\t\t} },")] if "\n\t\t} }," in body else body
        use = [q for q in PL if q.split("_", 1)[1] in set(re.findall(r'\{ "(\w+_\d+)", \d+', body)) | {g + "_1" for g in re.findall(r'\{ g = "(\w+)"', body)}] if k not in ("arms", "nuke", "tsar", "jet", "cab", "cabg") else list(PL)
        L.append("\t%s = { parts = {" % k); sh = {}
        for q in use:
            p = PL[q]; i = ids.get(q)
            if not i: miss.append(q); continue
            if max(abs(a - b) for a, b in zip(i[1:], p["size"])) > .02: print("размер не сошёлся", q, i[1:], p["size"])
            L.append('\t\t%s = { %d, %g, %g, %g, %g, %g, %g, "%s" },' % (q.split("_", 1)[1], i[0], *i[1:], *p["at"], p["sheet"])); n += 1; sh[p["sheet"]] = [tex.get("%s_%s_%s" % (F, p["sheet"], s)) or tex.get("%s_%s_%s_%s" % (F, p["sheet"], k, s)) or 0 for s in "crn"]; one = A + "/up/%s_%s_c.png" % (F, p["sheet"]); avg.setdefault((k, p["sheet"]), mean(one if os.path.exists(one) else A + "/up/%s_%s_%s_c.png" % (F, p["sheet"], k)))
        for s, t in sh.items():
            if not t[0]: print("нет краски", k, s)
        L += ["\t}, sheets = { %s } }," % ", ".join("%s = { %d, %d, %d, %d, %d, %d }" % (s, *t, *avg[k, s]) for s, t in sh.items())]
# в скрипт Roblox влезает не больше 200 тысяч знаков, поэтому список лежит частями src/shared/Parts/P1, P2, …, а MachineParts.luau их сводит
i0 = next(i for i, l in enumerate(L) if l.startswith("return {")); head, body = L[:i0 + 1], L[i0 + 1:]; packs, cur, size = [], [], 0
for l in body:
    if l.endswith("= { parts = {") and size > 110000: packs.append(cur); cur, size = [], 0
    cur.append(l); size += len(l.encode()) + 1
packs.append(cur); D_ = ROOT + "/src/shared/Parts"; os.makedirs(D_, exist_ok=True)
for i, q in enumerate(packs, 1): open(D_ + "/P%d.luau" % i, "w", encoding="utf-8", newline="\n").write("\n".join(head + q + ["}"]) + "\n")
for f in glob.glob(D_ + "/P*.luau"):
    if int(re.search(r"P(\d+)\.luau$", f).group(1)) > len(packs): os.remove(f)
print("кусков", n, "нет номеров", len(miss), miss[:8])
