"""Лента кадров оружия глазами игрока: python poses.py out.jpg "ak12;aim" "ak12;pose;reload;0.3" …  Каждый кадр: оружие и команда GunTest."""
import json, os, re, shutil, subprocess, sys, uuid
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
def st(tool, d):
    f = "a_%s.json" % uuid.uuid4().hex[:6]; json.dump(d, open(H + "/" + f, "w", encoding="utf-8"), ensure_ascii=False)
    try: return subprocess.run([sys.executable, "-I", "mcp.py", "call", tool, "@" + f], env=dict(os.environ, STUDIO=open(H + "/studio.id").read().strip(), PYTHONIOENCODING="utf-8"), cwd=H, capture_output=True, text=True, encoding="utf-8", timeout=40).stdout
    finally: os.remove(H + "/" + f)
def lua(c): return st("execute_luau", {"code": c, "datamodel_type": "Client"})
ims = []; last = None
for a in sys.argv[2:]:
    q = a.split(";"); c = 'local T=game.ReplicatedStorage.GunTest '
    if q[0] != last: c += 'T:Invoke("pose") T:Invoke("aim",false) T:Invoke("take","%s") task.wait(0.75) ' % q[0]; last = q[0]
    if len(q) == 1: c += 'T:Invoke("pose") T:Invoke("aim",false) task.wait(0.4) '
    elif q[1] == "aim": c += 'T:Invoke("pose") T:Invoke("aim",true) task.wait(0.9) '
    elif q[1] == "pose": c += 'T:Invoke("aim",false) T:Invoke("pose","%s",%s%s) task.wait(0.35) ' % (q[2], q[3], ',"%s"' % q[4] if len(q) > 4 else "")
    elif q[1] == "lua": c += q[2]
    r = lua(c + " return 1")
    if "1" not in r: print(a, r[:200])
    r = st("screen_capture", {"datamodel_type": "Client", "capture_id": uuid.uuid4().hex[:10]}); m = re.search(r"C:.*?\.jpg", r)
    if not m: print(a, "нет кадра", r[:200]); continue
    P = m.group(0); im = Image.open(P).convert("RGB"); w, h = im.size; W = int(os.environ.get("W", "640")); im = im.resize((W, int(W * h / w))); W == 640 and ImageDraw.Draw(im).text((6, 4), a, fill=(255, 255, 0)); ims.append(im); os.remove(P)
if ims:
    n = 3 if len(ims) > 4 else 2; w, h = ims[0].size; S = Image.new("RGB", (w * n, h * ((len(ims) + n - 1) // n)))
    for i, im in enumerate(ims): S.paste(im, (i % n * w, i // n * h))
    S.save(sys.argv[1], quality=88); print("ok", len(ims))
