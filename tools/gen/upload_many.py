"""Залить много картинок в три потока: python -I tools/gen/upload_many.py art/guns/tex
Делит ещё не залитое на три папки, запускает upload_images.py на каждой и сводит id в <папка>/ids.json."""
import glob, json, os, shutil, subprocess, sys, tempfile
d = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); f = d + "/ids.json"; ids = json.load(open(f)) if os.path.exists(f) else {}
todo = [p for p in sorted(glob.glob(d + "/*.png")) if os.path.basename(p)[:-4] not in ids and not os.path.basename(p).startswith("_")]; T = tempfile.mkdtemp(); N = 3; ps = []
for i in range(N):
    q = "%s/%d" % (T, i); os.makedirs(q); [shutil.copy(p, q) for p in todo[i::N]]
    ps.append(subprocess.Popen([sys.executable, "-I", here + "/upload_images.py", q], env=dict(os.environ, PORT=str(8801 + i), PYTHONIOENCODING="utf-8"), stdout=subprocess.DEVNULL))
import time
while True:
    live = [p for p in ps if p.poll() is None]
    for i in range(N):
        g = "%s/%d/ids.json" % (T, i)
        try: ids.update(json.load(open(g)))
        except Exception: pass
    json.dump(ids, open(f + ".new", "w"), indent=1); os.replace(f + ".new", f)  # выключится компьютер посреди записи: старый файл цел
    if not live: break
    time.sleep(3)
print(len(ids), "ids, осталось", len([p for p in todo if os.path.basename(p)[:-4] not in ids])); shutil.rmtree(T)
