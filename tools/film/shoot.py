"""shoot.py сцена [look|rec] [секунд] [P|L] [ждать_до_съёмки]
look: проба, лист кадров promo/work/<сцена>.jpg (камера не набок). rec: дубль promo/raw/<сцена>_P.mp4, 60 к/с, с нуля часов сцены."""
import sys, os, time, subprocess, io
sys.stdout.reconfigure(encoding="utf-8"); H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H)
from mc import MC
name, mode = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "look"; sec = float(sys.argv[3]) if len(sys.argv) > 3 else 5
port = (sys.argv[4] if len(sys.argv) > 4 else "P") == "P"; pre = float(sys.argv[5]) if len(sys.argv) > 5 else 5
ex = sys.argv[6:]; var = "".join("local %s=%s " % (k, v if v.lstrip("-").replace(".", "").isdigit() else repr(v)) for k, v in (e.split("=") for e in ex if "=" in e)); out = name + "".join("_" + e.split("=")[1] for e in ex)  # KIND=ka50 NO=2: переменные сцены
R = "../../promo"; m = MC(); F = 'game.ReplicatedStorage:WaitForChild("Film")'
head = io.open("lib.luau", encoding="utf-8").read() + "\n" + var + "\n"; sc = io.open("shots/%s.luau" % name, encoding="utf-8").read()
m.lua('%s:Invoke("mode",true,%s) return 1' % (F, "true" if mode == "rec" and port else "false"))
sv = "shots/%s.server.luau" % name
if os.path.exists(sv): print(m.lua(io.open(sv, encoding="utf-8").read(), "Server")[:200])
print(m.lua(head + sc)[:300]); time.sleep(pre)
if mode == "look":
    from PIL import Image, ImageDraw
    m.lua('%s:Invoke("go",0.05,false) return 1' % F); t0 = time.time(); L = []; os.makedirs(R + "/work/look", exist_ok=True)
    step = max(.2, sec / 18)
    while time.time() - t0 < sec:
        t = time.time() - t0; f = R + "/work/look/%s_%02d.jpg" % (out, len(L)); m.shot(f); L.append((t, f)); time.sleep(max(0, step - (time.time() - t0 - t)))
    ims = []
    for t, f in L:
        i = Image.open(f); h = i.height; w = int(h * 9 / 16) if port else i.width; i = i.crop(((i.width - w) // 2, 0, (i.width + w) // 2, h)); i = i.resize((300 if port else 560, round(h * (300 if port else 560) / w))); ImageDraw.Draw(i).text((5, 4), "%.1f" % t, fill="red"); ims.append(i)
    c = 9 if port else 4; S = Image.new("RGB", (ims[0].width * min(c, len(ims)), ims[0].height * -(-len(ims) // c)))
    for k, i in enumerate(ims): S.paste(i, (k % c * i.width, k // c * i.height))
    S.save(R + "/work/%s.jpg" % out, quality=86); print("кадров", len(L))
else:
    import cv2
    hw, l, t, r, b = open("hwnd.txt").read().split(); raw = R + "/raw/%s_%s.mp4" % (out, "P" if port else "L"); tmp = R + "/work/%s_tmp.mp4" % out
    FF = "C:/1DEX1/tools/ffmpeg.exe"
    p = subprocess.Popen([FF, "-hide_banner", "-y", "-loglevel", "error", "-filter_complex", "gfxcapture=hwnd=%s:capture_cursor=0:max_framerate=60:crop_left=%s:crop_top=%s:crop_right=%s:crop_bottom=%s" % (hw, l, t, r, b), "-t", str(sec + 2.6), "-r", "60", "-c:v", "h264_nvenc", "-preset", "p5", "-g", "30", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-maxrate", "160M", "-bufsize", "320M", tmp])
    time.sleep(.9); m.lua('%s:Invoke("go",0.9,true) return 1' % F); p.wait()
    v = cv2.VideoCapture(tmp); n = 0; dark = None; k = None  # начало: первый светлый кадр после чёрного
    while True:
        ok, f = v.read()
        if not ok: break
        q = f[::60, ::60].mean()
        if q < 4: dark = n
        elif dark is not None: k = n; break
        n += 1
    v.release()
    if k is None: sys.exit("НЕ СНЯЛОСЬ: нет чёрной метки")
    subprocess.run([FF, "-hide_banner", "-y", "-loglevel", "error", "-ss", "%.4f" % (k / 60), "-i", tmp, "-t", str(sec), "-c:v", "h264_nvenc", "-preset", "p5", "-g", "30", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-maxrate", "160M", "-bufsize", "320M", raw]); os.remove(tmp)
    v = cv2.VideoCapture(raw); same = 0; prev = None; N = 0; L = []
    while True:
        ok, f = v.read()
        if not ok: break
        s = f[::24, ::24].astype(int); same += prev is not None and abs(s - prev).mean() < .02; prev = s
        if N % max(1, int(sec * 60 / 18)) == 0: g = cv2.rotate(f, cv2.ROTATE_90_COUNTERCLOCKWISE) if port else f; L.append(cv2.resize(g, (220, 391) if port else (560, 315)))
        N += 1
    import numpy as np
    c = 9 if port else 4
    while len(L) % c: L.append(np.zeros_like(L[0]))
    cv2.imwrite(R + "/work/%s_rec.jpg" % out, np.vstack([np.hstack(L[i:i + c]) for i in range(0, len(L), c)])); print("кадров", N, "повторов", same, f.shape if f is not None else "", raw)
m.p.kill()
