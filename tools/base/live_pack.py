"""art/base/raw -> листы живого фона art/base/live/*.png и src/shared/ViewArt.luau (номера картинок после загрузки).  python tools/base/live_pack.py [ids]"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A, O = R + "/art/base/raw/", R + "/art/base/live/"; os.makedirs(O, exist_ok=True); M = json.load(open(A + "meta.json"))
op = lambda n, m="RGBA": Image.open(A + n + ".png").convert(m)
arr = lambda i: np.asarray(i).astype(np.float32) / 255
img = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def halves(im, n): w, h = im.size; [im.crop((i * w // 2, 0, (i + 1) * w // 2, h)).resize((1024, 1024), Image.LANCZOS).save(O + n + "%d.png" % (i + 1)) for i in range(2)]
def bleed(rgb, a):
    # краска под прозрачным краем: без неё по контуру будет светлая кайма
    k = (a > .9).astype(np.float32)[..., None]; c = img(rgb * k); m = img(k[..., 0]); c, m = (q.filter(ImageFilter.BoxBlur(2)) for q in (c, m)); m = arr(m)[..., None]; f = arr(c) / np.maximum(m, 1e-3); t = np.where(m > .02, f, rgb); return rgb * (a[..., None] > .97) + t * (a[..., None] <= .97)
if "ids" not in sys.argv:
    front, sky = arr(op("front", "RGB")), op("sky", "RGB"); halves(sky, "sky")
    for n in ("front", "near"): a = arr(op(n + "_a"))[..., 3]; halves(img(np.dstack([bleed(front, a), a])), n)
    # облака кольцом: лишняя треть справа вливается в начало
    c, a = arr(op("cloud_c", "RGB")), arr(op("cloud_a", "L")); W = c.shape[1]; w = W * 2 // 3; e = W - w; x = np.clip(np.arange(w) / e, 0, 1); x = x * x * (3 - 2 * x); q = np.dstack([c, a]); k = x[None, :, None]; t = q[:, :w] * k; t[:, :e] += q[:, w:w + e] * (1 - k[:, :e]); t[:, e:] = q[:, e:w]; h = t.shape[0]; y = np.linspace(0, 1, h)[:, None]; t[..., 3] *= np.clip((.72 - y) / .22, 0, 1) * .85; img(t).resize((1024, 512), Image.LANCZOS).save(O + "cloud.png")
    # блеск воды: только там, где на земле уже лежит отражение солнца; два разных узора переливаются
    H, W = front.shape[:2]; lu = front @ np.array((.3, .55, .15), np.float32); hz = int(H * .78); g = np.clip((lu - .62) / .3, 0, 1); g[:hz] = 0; g *= 1 - arr(op("near_a"))[..., 3]; rs = np.random.RandomState(3)
    for i in range(2):
        nz = arr(img(rs.rand(H // 3, W // 14)).resize((W, H), Image.BICUBIC)); n2 = arr(img(rs.rand(H // 2, W // 5)).resize((W, H), Image.BICUBIC)); m = np.clip((nz * .6 + n2 * .4 - .56) * 7, 0, 1) * g; s = img(np.dstack([np.full((H, W), 1), np.full((H, W), .93), np.full((H, W), .74), m])).crop((0, hz, W, H)); s.resize((1024, 256), Image.LANCZOS).save(O + "glit%d.png" % (i + 1))
    M["glit"] = hz / H
    # туман полосой по лесу, тоже кольцом
    n, h = 1024, 256; f = np.zeros((h, n), np.float32); X = np.arange(n) / n * 2 * math.pi; Y = np.arange(h) / h
    for k in range(1, 40): f += (np.sin(X[None] * k + rs.rand() * 6.3 + 5 * np.sin(Y[:, None] * rs.uniform(1, 6) + rs.rand() * 6)) / k ** 1.1).astype(np.float32)
    f = (f - f.min()) / (f.max() - f.min()); v = np.sin(np.pi * Y[:, None]) ** 1.6; img(np.dstack([np.ones((h, n)), np.full((h, n), .9), np.full((h, n), .78), np.clip((f - .35) * 1.8, 0, 1) * v])).save(O + "fog.png")
    # кадры по листам
    for n, q in M.items():
        if not isinstance(q, dict) or "n" not in q: continue
        fr = [op("%s_%02d" % (n, i)) for i in range(q["n"])]; w, h = fr[0].size
        if q["n"] == 1: k = min(1, 1000 / w); fr[0].resize((round(w * k), round(h * k)), Image.LANCZOS).save(O + n + ".png"); q["pw"], q["ph"] = round(w * k), round(h * k); continue
        co = 4; ro = math.ceil(q["n"] / co); k = min(1, 1024 / co / w, 1024 / ro / h); cw, ch = int(w * k), int(h * k); s = Image.new("RGBA", (cw * co, ch * ro)); [s.paste(f.resize((cw, ch), Image.LANCZOS), (i % co * cw, i // co * ch)) for i, f in enumerate(fr)]; s.save(O + n + ".png"); q["pw"], q["ph"] = cw, ch
    # птица: шесть положений крыла
    s = Image.new("RGBA", (6 * 64, 64)); 
    for i in range(6):
        b = Image.new("L", (512, 512)); d = ImageDraw.Draw(b); u = math.sin(i / 6 * 2 * math.pi); tip = 256 - u * 150; el = 256 - u * 70 - 20
        for sd in (-1, 1): d.polygon([(256, 236), (256 + sd * 110, el), (256 + sd * 236, tip), (256 + sd * 120, el + 40), (256, 286)], fill=255)
        d.ellipse((232, 214, 280, 316), fill=255); b = b.resize((64, 64), Image.LANCZOS); s.paste(Image.merge("RGBA", [Image.new("L", (64, 64), v) for v in (40, 34, 44)] + [b]), (i * 64, 0))
    s.save(O + "bird.png"); json.dump(M, open(R + "/art/base/live.json", "w"), indent=1); print("листов", len([f for f in os.listdir(O) if f.endswith(".png")]))
    # склейка для проверки
    v = op("sky"); [v.alpha_composite(Image.open(O + "cloud.png").resize((v.width, round(v.height)))), v.alpha_composite(img(np.dstack([front, arr(op("front_a"))[..., 3]])))]
    for n in ("radar", "sock", "flagr", "flagb"): q = M[n]; s = Image.open(O + n + ".png").crop((0, 0, q["pw"], q["ph"])).resize((max(1, round(q["w"] * v.width)), max(1, round(q["h"] * v.height)))); v.alpha_composite(s, (round(q["x"] * v.width), round(q["y"] * v.height)))
    for n, dx in (("c_truck", .02), ("c_jeep", -.1), ("c_btr", .32), ("c_tank", -.36)): q = M[n]; s = Image.open(O + n + ".png").resize((max(1, round(q["w"] * v.width)), max(1, round(q["h"] * v.height)))); v.alpha_composite(s, (round((q["x"] + dx) * v.width), round(q["y"] * v.height)))
    v.alpha_composite(img(np.dstack([front, arr(op("near_a"))[..., 3]]))); v.convert("RGB").resize((1400, round(1400 * v.height / v.width))).save(R + "/shots/_live.jpg", quality=90)
else:
    I = json.load(open(O + "ids.json")); M = json.load(open(R + "/art/base/live.json")); f = lambda v: ("%.5f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v); L = ["-- слои живого вида из ворот ангара: собирает tools/base/live_pack.py", "return {", "\tid = { " + ", ".join("%s = %s" % (k, I[k].split("//")[1]) for k in sorted(I)) + " },", "\tglit = %s," % f(M["glit"])]
    L += ["\t%s = { %s }," % (k, ", ".join("%s = %s" % (a, f(b)) for a, b in q.items())) for k, q in M.items() if isinstance(q, dict) and "n" in q]; L += ["\tspots = { " + ", ".join("%s = Vector2.new(%s, %s)" % (k, f(p[0]), f(1 - p[1])) for k, p in M["spots"].items()) + " },", "}"]; open(R + "/src/shared/ViewArt.luau", "w", encoding="utf-8").write("\n".join(L) + "\n"); print("ViewArt")
