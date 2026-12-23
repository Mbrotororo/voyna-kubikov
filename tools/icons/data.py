"""art/icons/hud/*.png и их номера (art/icons/hud/ids.json) -> src/shared/HudArt.luau: номер картинки и нужный кусок без пустых полей.
С папкой в аргументе сначала забирает оттуда свежие номера hud_*: python tools/icons/data.py <папка с ids.json>"""
import glob, json, os, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = R + "/art/icons/hud/"; f = D + "ids.json"; ids = json.load(open(f)) if os.path.exists(f) else {}
for d in sys.argv[1:]: ids.update({k[4:]: v for k, v in json.load(open(d + "/ids.json")).items() if k.startswith("hud_")})
json.dump(ids, open(f, "w"), indent=0, sort_keys=True); o = ["-- Пишет tools/icons/data.py, руками не править. Картинки экрана: номер, затем нужный кусок (x, y, ширина, высота) в точках.", "return {"]; miss = []
for p in sorted(glob.glob(D + "*.png")):
    n = os.path.basename(p)[:-4]
    if n not in ids: miss.append(n); continue
    im = Image.open(p).convert("RGBA"); w, h = im.size; b = (0, 0, w, h)
    if n.split("_")[0] in ("sh", "g", "s", "v", "m", "a") and "_" in n: q = im.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox(); b = (max(q[0] - 3, 0), max(q[1] - 3, 0), min(q[2] + 3, w), min(q[3] + 3, h))
    o.append("\t%s = { %s, %d, %d, %d, %d }," % (n, str(ids[n]).replace("rbxassetid://", ""), b[0], b[1], b[2] - b[0], b[3] - b[1]))
F = R + "/art/icons/feed/"; fi = json.load(open(F + "ids.json")).get("feed") if os.path.exists(F + "ids.json") else None
if fi: o += ["\t%s = { %s, %d, %d, %d, %d }," % (n, str(fi).replace("rbxassetid://", ""), *b) for n, b in sorted(json.load(open(F + "rects.json")).items())]   # светлые снимки для ленты убийств
open(R + "/src/shared/HudArt.luau", "w", encoding="utf-8", newline="\n").write("\n".join(o + ["}", ""])); print("HudArt:", len(o) - 3, "без номера:", miss)
