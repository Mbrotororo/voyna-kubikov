"""Номера траков (вывод _new24.luau) + art/machines/links.json -> src/shared/Links.luau. python -X utf8 tools/machines/links_data.py номера.txt"""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); J = json.load(open(R + "/art/machines/links.json")); f = R + "/art/machines/links_ids.json"; ids = json.load(open(f)) if os.path.exists(f) else {}
if len(sys.argv) > 1:
    for s in open(sys.argv[1], encoding="utf-8"):
        q = s.strip().split("|")
        if q[0].startswith("link_"): ids[q[0][5:]] = [int(q[1].split("//")[1])] + [float(x) for x in q[2:5]]
    json.dump(ids, open(f, "w"), indent=0)
for d in (J, ids):
    if "t90" in d: d["t90m"] = d.pop("t90")  # файл модели t90, в игре t90m
g = lambda v: ("%.3f" % v).rstrip("0").rstrip(".").replace("-0.", "-.").lstrip("0") or "0"
o = ["-- Пишет tools/machines/links_data.py, руками не править. Гусеницы: один трак и путь, по которому траки бегут вокруг катков.", "-- mesh: модель и размер трака, mid: середина модели от оси, x: где лента от середины машины, path: z, y, наклон каждого трака (в стадах от начала корпуса)", "return {"]
for k in sorted(J):
    if k not in ids: print("нет модели", k); continue
    q = J[k]; P = [(-z, y, t) for z, y, t in q["path"]]; n = len(P)  # в игре машина повёрнута носом в -z
    b = min(range(n), key=lambda i: P[i][1]); low = [i for i in range(n) if P[i][1] < P[b][1] + .05]; i = low[len(low) // 2]
    if P[(i + 1) % n][0] < P[i][0]: P = P[::-1]  # едем вперёд: нижние траки уходят назад, к +z
    m = q["mid"]; o.append("\t%s = { mesh = { %d, %s }, mid = { %s, %s, %s }, x = %s, path = { %s } }," % (k, ids[k][0], ", ".join(g(v) for v in ids[k][1:]), g(-m[0]), g(m[1]), g(-m[2]), g(q["x"]), ", ".join(g(v) for p in P for v in p)))
o.append("}"); open(R + "/src/shared/Links.luau", "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n"); print("траков", len(o) - 4, "КБ", os.path.getsize(R + "/src/shared/Links.luau") // 1024)
