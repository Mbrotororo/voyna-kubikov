"""Номер окна Studio с этой игрой. Берёт из studio.id, а если окна с таким номером нет, ищет заново.
python find_studio.py [--new]   (--new искать заново)"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "studio.id")
NAMES = ("new.rbxlx", "voyna", "Война")  # имя файла места или имя игры в Roblox
def find():
    env = dict(os.environ, PYTHONIOENCODING="utf-8"); env.pop("STUDIO", None)
    out = subprocess.run([sys.executable, "-I", "mcp.py", "call", "list_roblox_studios"], cwd=HERE, env=env, capture_output=True, text=True, encoding="utf-8").stdout
    m = re.search(r"\{.*\}", out, re.S)
    for s in (json.loads(m.group(0)).get("studios", []) if m else []):
        if any(n.lower() in (s.get("name") or "").lower() for n in NAMES):
            open(F, "w").write(s["id"]); return s["id"]
    sys.exit("Окно Studio с игрой не найдено: открой place/new.rbxlx и включи в Studio сервер MCP")
def get():
    if os.environ.get("STUDIO"): return os.environ["STUDIO"]
    return open(F).read().strip() if os.path.exists(F) else find()
if __name__ == "__main__": print(find() if "--new" in sys.argv else get())
