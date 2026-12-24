"""Листы карты для загрузки в Roblox обычными картинками: у них есть уменьшенные копии для дали, поэтому крыши и стены не рябят, и память сеток они не занимают.
python tools/map/up.py -> art/map/*.png, потом python -I tools/gen/upload_images.py art/map --force и PYTHONUTF8=1 python tools/map/up.py ids -> src/shared/MapArt.luau"""
import json, os, sys, numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", ".."); O = os.path.join(R, "art", "map"); os.makedirs(O, exist_ok=True)
NAMES = ["tex0", "tex1", "tex2", "tex3", "leaves", "far", "road_desert", "road_winter", "road_forest"]
if sys.argv[1:] == ["ids"]:
    ids = json.load(open(O + "/ids.json")); c = R + "/art/city/ids.json"  # листы города лежат отдельно (tools/city)
    if os.path.exists(c): q = json.load(open(c)); NAMES += sorted(q, key=lambda n: (n.rstrip("0123456789"), len(n), n)); ids.update(q)
    open(R + "/src/shared/MapArt.luau", "w", encoding="utf-8", newline="\n").write("-- Номера картинок карты в Roblox. Собрано tools/map/up.py ids, руками не править\nreturn {\n" + "".join(f'\t{n} = "{ids[n]}",\n' for n in NAMES if n in ids) + "}\n"); print(len(ids)); sys.exit()
def tone(a, k=.9, hi=.62):
    """светлое чуть темнее: на солнце белая штукатурка и бетон выгорали до белого пятна"""
    l = (a @ np.array([.3, .59, .11]))[..., None] / 255; m = np.where(l > hi, hi + (l - hi) * .62, l) * k / .97; return np.clip(a * m / np.maximum(l, 1e-3), 0, 255)
def box(a, r):
    for ax in (0, 1):
        q = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)]).cumsum(ax); n = a.shape[ax]; k = 2 * r + 1
        a = (np.take(q, range(k, n + k), ax) - np.take(q, range(n), ax)) / k
    return a
for n in NAMES:
    im = Image.open(f"{H}/{n}.png")
    if n.startswith("tex"):
        a = np.asarray(im.convert("RGB"), np.float64).copy()
        if n == "tex1":  # гофра: волна раз в полстада, вдали ей хватает половины размаха
            s = a[768:]; soft = np.asarray(Image.fromarray(s.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), np.float64); a[768:] = soft + (s - soft) * .7
        b = tone(a)
        if n == "tex3": b[384:] = a[384:]  # снег остаётся белым
        Image.fromarray(b.astype(np.uint8)).save(f"{O}/{n}.png")
    else:  # под прозрачным продолжаем цвет листа, иначе в уменьшенных копиях вылезет кайма
        a = np.asarray(im.convert("RGBA"), np.float64); al = a[..., 3:] / 255; c = a[..., :3] * al; w = al.copy(); out = np.where(al > .5, a[..., :3], 0); done = al[..., 0] > .5
        for r in (2, 4, 8, 16, 32, 64, 160):
            pc = box(c, r); pw = box(w[..., 0], r)
            f = ~done & (pw > 1e-3); out[f] = pc[f] / pw[f][:, None]; done |= f
        al8 = a[..., 3].astype(np.uint8)
        Image.fromarray(np.dstack([np.clip(out, 0, 255).astype(np.uint8), np.maximum(al8, 1)])).save(f"{O}/{n}.png")
    print(n)
