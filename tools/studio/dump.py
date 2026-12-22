"""Выгрузить блоки машин из запущенной игры в art/icons/dump/<id>.txt: python dump.py t90m m1a2 …"""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "../../art/icons/dump"); os.makedirs(D, exist_ok=True)
sys.path.insert(0, H); os.environ["PYTHONIOENCODING"] = "utf-8"
code = open(H + "/dump_machines.luau", encoding="utf-8").read()
def lua(c):
    f = "a_dump%d.json" % os.getpid(); json.dump({"code": c, "datamodel_type": "Client"}, open(H + "/" + f, "w", encoding="utf-8"), ensure_ascii=False)
    try: return subprocess.run([sys.executable, "-I", "mcp.py", "call", "execute_luau", "@" + f], env=dict(os.environ, STUDIO=open(H + "/studio.id").read().strip()), cwd=H, capture_output=True, text=True, encoding="utf-8", timeout=60).stdout
    finally: os.remove(H + "/" + f)
for g in sys.argv[1:]:
    if g.isdigit(): code = open(H + "/dump_house.luau", encoding="utf-8").read()
    out, at, n = [], 1, 1
    while at <= n:
        r = lua('game.ReplicatedStorage:SetAttribute("DumpId","%s") game.ReplicatedStorage:SetAttribute("DumpAt",%d)\n' % (g, at) + code).strip().split("\n")
        if not r[0].isdigit(): print(g, r[0][:300]); break
        n = int(r[0]); out += [x for x in r[1:] if x.count(" ") == 19]; at += 400 if g.isdigit() else 450
    open(D + "/" + ("house" if g.isdigit() else "") + g + ".txt", "w").write("\n".join(out)); print(g, n, len(out))
