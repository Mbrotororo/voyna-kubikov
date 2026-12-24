# edit.py план.py [только_куски через запятую] — монтаж по ударам: python -I edit.py plan_tt.py
# План — питоновский файл: OUT, W, H, FPS, T (удар, с), MUSIC (файл, откуда), LOOK (dict), CUTS = [dict(f, a, b, n, …)], TAIL (затухание, с)
# кусок: f — дубль (без .mp4), a..b — секунды исходника, n — длина в ударах, ramp: lin|in|out|io|hit, p — крутизна,
#        z — крупность, dx/dy — сдвиг кадра, punch — толчок крупности, flash, shake, zb/ze — смаз в начале/конце, rgb, pulse — пульс на ударах, flow — плавное замедление
import sys, os, json, hashlib, subprocess, runpy, math, time
import numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); PROMO = os.path.join(HERE, "..", "..", "promo")
FF = "C:/1DEX1/tools/ffmpeg.exe"; VER = "8"; OVER = 1.15

def ramp(kind, u, n, p):
    if kind == "in": return 1 - (1 - u) ** p
    if kind == "out": return u ** p
    if kind == "io": return u - math.sin(2 * math.pi * u) / (2 * math.pi) * -0.75 * min(1, p / 2)
    if kind == "hit":  # рывок на каждом ударе, потом замедление
        x = u * n; k = min(int(x), math.ceil(n) - 1); f = min(1, (x - k) / min(1, n - k)); seg = min(1, n - k)
        return (k + seg * (0.22 * f + 0.78 * (1 - (1 - f) ** p))) / n
    return u

def read(src, a, b, w, h, port, cx=.5):  # cx — где в широком кадре вырезать высокий: 0 слева, 1 справа
    vf = ("transpose=2," if port else "crop='min(iw,ih*%d/%d)':ih:(iw-ow)*%.4f:0," % (w, h, cx) if h > w else "") + "scale=%d:%d:flags=area" % (w, h)
    p = subprocess.Popen([FF, "-hide_banner", "-loglevel", "quiet", "-ss", "%.4f" % max(0, a), "-t", "%.4f" % (b - a + .12), "-i", src, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=w * h * 3)
    n = w * h * 3; out = []
    while True:
        d = p.stdout.read(n)
        if len(d) < n: break
        yield np.frombuffer(d, np.uint8).reshape(h, w, 3)
    p.wait()

class Src:  # кадры исходника по порядку, держит последние
    def __init__(s, *a): s.it = read(*a); s.buf = {}; s.n = -1; s.end = False
    def get(s, i):
        i = max(0, i)
        while s.n < i and not s.end:
            try: f = next(s.it); s.n += 1; s.buf[s.n] = f
            except StopIteration: s.end = True
            for k in [k for k in s.buf if k < s.n - 14]: del s.buf[k]
        i = min(i, s.n)
        return s.buf[i] if i in s.buf else s.buf[min(s.buf)]

def lut(con, gam):
    x = np.linspace(0, 1, 256) ** gam; y = x + con * (x - .5) * (1 - np.abs(2 * x - 1)) * 2 * x * 0 + con * np.sin(2 * np.pi * (x - .5)) / (2 * np.pi)
    return np.clip(y * 255, 0, 255).astype(np.uint8)

def job(a):
    P, c, f0, f1, beat0, out = a
    cv2.setNumThreads(3)
    W, H, FPS, T, L = P["W"], P["H"], P["FPS"], P["T"], P["LOOK"]
    port = c["f"].endswith("_P"); sw, sh = int(round(W * OVER / 2)) * 2, int(round(H * OVER / 2)) * 2
    N = f1 - f0; A, B = c["a"], c["b"]; src = Src(os.path.join(PROMO, "raw", c["f"] + ".mp4"), A, B, sw, sh, port, c.get("cx", .5))
    enc = subprocess.Popen([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "11", "-b:v", "0", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", out], stdin=subprocess.PIPE)
    kind, p, n = c.get("ramp", "lin"), c.get("p", 2.0), c["n"]
    pos = lambda u: (B - A) * ramp(kind, min(1, max(0, u)), n, p) * 60
    table = lut(L.get("contrast", 0), L.get("gamma", 1)); sat = L.get("sat", 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((xx - W / 2) / (W * .72)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2)
    vig = (1 - L.get("vig", 0) * np.clip(r - .45, 0, 1) ** 1.6)[..., None].astype(np.float32) if L.get("vig") else None
    dis = None; rng = np.random.default_rng(f0); ph = rng.uniform(0, 6.28, 4)
    ba, bb = P.get("bias_P" if port else "bias_L", (0, 0)); z0 = 1.0
    if c.get("fit"): z0, ba, bb = W / sw, 0, 0  # весь кадр дубля без запаса по краям (окна игры)
    for i in range(N):
        t = i / FPS; u = i / N; s0, s1 = pos(u), pos((i + 1) / N); v = s1 - s0
        if v > 1.25:  # смаз: среднее по пройденным кадрам
            k = int(min(9, max(2, math.ceil(v * .75)))); acc = None
            for j in range(k):
                fr = src.get(int(s0 + v * .75 * j / k)); acc = fr.astype(np.uint16) if acc is None else cv2.add(acc, fr, dtype=cv2.CV_16U)
            img = (acc / k).astype(np.uint8) if k not in (2, 4, 8) else np.right_shift(acc, {2: 1, 4: 2, 8: 3}[k]).astype(np.uint8)
        elif c.get("flow") and v < .9:
            i0 = int(s0); q = s0 - i0; fa, fb = src.get(i0), src.get(i0 + 1)
            if q < .06: img = fa
            else:
                dis = dis or cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
                sm = (sw // 3, sh // 3); ga, gb = (cv2.cvtColor(cv2.resize(z, sm, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for z in (fa, fb))
                fl = cv2.resize(dis.calc(ga, gb, None), (sw, sh)) * 3; gy, gx = np.mgrid[0:sh, 0:sw].astype(np.float32)
                wa = cv2.remap(fa, gx - fl[..., 0] * q, gy - fl[..., 1] * q, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                wb = cv2.remap(fb, gx + fl[..., 0] * (1 - q), gy + fl[..., 1] * (1 - q), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                img = cv2.addWeighted(wa, 1 - q, wb, q, 0)
        else: img = src.get(int(round(s0)))
        # движение кадра
        z = c.get("z", z0) + c.get("zoom", 0) * u + c.get("punch", 0) * math.exp(-t * 9)
        bt = (beat0 + t / T) % 1
        if c.get("pulse") and t > .05: z += c["pulse"] * math.exp(-bt * T * 11)
        sk = c.get("shake", 0) * math.exp(-t * 6.5); m = 46 * W / 1080
        ox = sk * m * math.sin(t * 71 + ph[0]) + c.get("dx", 0) * W; oy = sk * m * math.sin(t * 59 + ph[1]) + c.get("dy", 0) * H
        ang = sk * 1.1 * math.sin(t * 47 + ph[2])
        bl = c.get("zb", 0) * math.exp(-t * 16) + c.get("ze", 0) * max(0, 1 - (N - 1 - i) / 6) ** 1.5
        def warp(im, zz):
            zz = max(z0, zz); M = cv2.getRotationMatrix2D((sw / 2 + ba, sh / 2 + bb), ang, zz)
            mx = (sw * zz - W) / 2; my = (sh * zz - H) / 2
            M[0, 2] += W / 2 - (sw / 2 + ba) + float(np.clip(ox, -mx * .5, mx * .5)); M[1, 2] += H / 2 - (sh / 2 + bb) + float(np.clip(oy, -my * .5, my * .5))
            return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if bl > .012:
            K = 7; acc = np.zeros((H, W, 3), np.float32)
            for j in range(K): cv2.accumulate(warp(img, z * (1 + bl * j / K)), acc)
            fr = (acc / K).astype(np.uint8)
        else: fr = warp(img, z)
        sh_ = L.get("sharp", 0)
        if sh_: g = cv2.GaussianBlur(fr, (0, 0), 1.6); fr = cv2.addWeighted(fr, 1 + sh_, g, -sh_, 0)
        fr = cv2.LUT(fr, table)
        if sat != 1:
            gray = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); fr = cv2.addWeighted(fr, sat, gray, 1 - sat, 0)
        if L.get("glow"):
            q = cv2.resize(fr, (W // 6, H // 6), interpolation=cv2.INTER_AREA); q = cv2.subtract(q, (150, 150, 150, 0)); q = cv2.GaussianBlur(q, (0, 0), W / 130); fr = cv2.add(fr, cv2.convertScaleAbs(cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR), alpha=L["glow"]))
        rgb = c.get("rgb", 0) * math.exp(-t * 14)
        if rgb > .04:
            d = rgb * 14 * W / 1080; bch, gch, rch = cv2.split(fr)
            rch = cv2.warpAffine(rch, np.float32([[1, 0, d], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE); bch = cv2.warpAffine(bch, np.float32([[1, 0, -d], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE); fr = cv2.merge((bch, gch, rch))
        if c.get("dark"): fr = np.full_like(fr, (22, 19, 18))  # тёмный экран под список
        fl = c.get("flash", 0) * math.exp(-t * 12); g = 1.0
        if c.get("fadein"): g *= min(1, t / c["fadein"])
        if c.get("fadeout"): g *= min(1, (N - 1 - i) / FPS / c["fadeout"])
        if vig is not None or fl > .01 or g < 1:
            x = fr.astype(np.float32)
            if vig is not None: x *= vig
            if fl > .01: x += (255 - x) * fl
            fr = np.clip(x * g, 0, 255).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); return out

if __name__ == "__main__":
    P = runpy.run_path(os.path.join(HERE, sys.argv[1])); t0 = time.time()
    G = {k: P[k] for k in ("W", "H", "FPS", "T", "LOOK")}
    for k in ("bias_P", "bias_L"): G[k] = P.get(k, (0, 0))
    W = os.path.join(PROMO, "work", "cut"); os.makedirs(W, exist_ok=True); J = []; files = []; b = 0
    for c in P["CUTS"]:
        f0, f1 = round(b * P["T"] * P["FPS"]), round((b + c["n"]) * P["T"] * P["FPS"])
        st = os.stat(os.path.join(PROMO, "raw", c["f"] + ".mp4")).st_mtime
        h = hashlib.md5(json.dumps([VER, G, c, f1 - f0, round(b % 1, 4), st], sort_keys=True).encode()).hexdigest()[:14]; o = os.path.join(W, h + ".mp4"); files.append(o)
        if not os.path.exists(o): J.append((G, c, f0, f1, b, o + ".tmp.mp4"))
        b += c["n"]
    print("ударов %g, длина %.2f с, кусков %d, рисовать %d" % (b, b * P["T"], len(files), len(J)))
    J.sort(key=lambda j: -(j[3] - j[2]) * (1 + (j[1]["b"] - j[1]["a"])))
    with ProcessPoolExecutor(3) as ex:
        for o in ex.map(job, J): os.replace(o, o[:-8])
    lst = os.path.join(W, "list.txt"); open(lst, "w").write("".join("file '%s'\n" % os.path.basename(f) for f in files))
    D = round(b * P["T"] * P["FPS"]) / P["FPS"]; m, ms = P["MUSIC"]; fo = P.get("TAIL", .6); fi = P.get("HEAD", .02)
    out = os.path.join(PROMO, P["OUT"])
    vid = ["-f", "concat", "-safe", "0", "-i", lst]; rd = wr = None
    if P.get("TEXTS") or P.get("CARD"):  # надписи: кадры идут через питон
        import words
        ww, hh, fps = P["W"], P["H"], P["FPS"]; items = words.make(ww, hh, P); rd = subprocess.Popen([FF, "-hide_banner", "-loglevel", "error", *vid, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=ww * hh * 3)
        vid = ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (ww, hh), "-r", str(fps), "-i", "-"]
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-y", *vid, "-ss", "%.4f" % ms, "-t", "%.4f" % D, "-i", os.path.join(PROMO, "work", "music", m), "-map", "0:v", "-map", "1:a", "-af", "afade=t=in:d=%g,afade=t=out:st=%.3f:d=%g,loudnorm=I=-12:TP=-1.0:LRA=11,aresample=48000" % (fi, D - fo, fo), "-c:v", "libx264", "-preset", P.get("PRESET", "medium"), "-crf", str(P.get("CRF", 17)), "-maxrate", P.get("MAXRATE", "28M"), "-bufsize", "56M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", "%.4f" % D, out]
    if rd:
        wr = subprocess.Popen(cmd, stdin=subprocess.PIPE); i = 0
        while True:
            d = rd.stdout.read(ww * hh * 3)
            if len(d) < ww * hh * 3: break
            fr = np.frombuffer(d, np.uint8).reshape(hh, ww, 3).copy()
            for q in items: q.draw(fr, i / fps)
            wr.stdin.write(fr.tobytes()); i += 1
        wr.stdin.close(); assert wr.wait() == 0; rd.wait()
    else: subprocess.run(cmd, check=True)
    print("готово за %.0f с: %s, %.1f МБ" % (time.time() - t0, P["OUT"], os.path.getsize(out) / 1e6))
