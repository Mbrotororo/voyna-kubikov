"""Светлые снимки оружия и техники для ленты убийств: один лист art/icons/feed/feed.png, места в rects.json. Потом залить лист и запустить data.py."""
import glob, json, os
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = R + "/art/icons/feed"; os.makedirs(O, exist_ok=True); W, CW, CH = 1024, 204, 64; rects = {}
ps = sorted(glob.glob(R + "/art/icons/hud/g_*.png") + glob.glob(R + "/art/icons/hud/s_*.png")); S = Image.new("RGBA", (W, 512), (226, 222, 206, 0))
for i, p in enumerate(ps):
    im = Image.open(p).convert("RGBA"); im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()); a = np.asarray(im).astype(np.float32) / 255; al = a[:, :, 3]; g = a[:, :, :3].mean(2); m = al > .5
    lo, hi = np.percentile(g[m], 4), np.percentile(g[m], 97); t = np.clip((g - lo) / max(hi - lo, .02), 0, 1) ** .8; col = np.array([232, 228, 214]) / 255; rgb = col[None, None] * (.5 + .5 * t[:, :, None]); k = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8))
    s = min((CW - 6) / k.width, (CH - 6) / k.height); k = k.resize((max(1, round(k.width * s)), max(1, round(k.height * s))), Image.LANCZOS); x, y = i % 5 * CW + 3, i // 5 * CH + 3; S.paste(k, (x, y)); rects["f_" + os.path.basename(p)[2:-4]] = [x, y, k.width, k.height]
S.save(O + "/feed.png"); json.dump(rects, open(O + "/rects.json", "w"), indent=0); print(len(ps), "снимков")
