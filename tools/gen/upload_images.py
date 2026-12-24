"""Залить PNG из папки в Roblox через Studio MCP (upload_image) и записать id в <папка>/ids.json.
python tools/gen/upload_images.py art/ui/plastic   (файлы, начинающиеся с "_", пропускаются; уже залитые тоже)"""
import functools, glob, http.server, json, os, re, subprocess, sys, threading
d = os.path.abspath(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
studio = os.path.join(os.path.dirname(here), "studio")
ids_f = os.path.join(d, "ids.json")
ids = json.load(open(ids_f)) if os.path.exists(ids_f) else {}
PORT = int(os.environ.get("PORT", "8791"))
force = "--force" in sys.argv
files = [f for f in sorted(glob.glob(os.path.join(d, "*.png"))) if not os.path.basename(f).startswith("_")]
todo = [os.path.basename(f) for f in files if force or os.path.basename(f)[:-4] not in ids]
def keep(): json.dump(ids, open(ids_f + ".new", "w"), indent=1); os.replace(ids_f + ".new", ids_f)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(H, directory=d))
threading.Thread(target=srv.serve_forever, daemon=True).start()
sys.path.insert(0, studio); import find_studio; sid = find_studio.get()
env = dict(os.environ, STUDIO=sid, PYTHONIOENCODING="utf-8")
for i in range(0, len(todo), 10):
    urls = [f"http://127.0.0.1:{PORT}/" + n for n in todo[i:i + 10]]
    out = subprocess.run([sys.executable, "-I", "mcp.py", "call", "upload_image", json.dumps({"imagePaths": urls})], cwd=studio, env=env, capture_output=True, text=True, encoding="utf-8").stdout
    print(out[:600])
    for n in todo[i:i + 10]:
        m = re.search("/" + re.escape(n) + r'"?\s*:\s*"?(rbxassetid://\d+)', out)
        if m: ids[n[:-4]] = m.group(1)
    keep()  # после каждой пачки: обрыв не теряет залитое
keep()
print(len(ids), "ids")
