"""Камуфляжная полоса экрана загрузки: форма и тени от fill.png, краска пятнами. python tools/icons/camo.py -> art/icons/hud/fillcamo.png"""
import numpy as np
from PIL import Image, ImageFilter
f = np.asarray(Image.open("art/icons/hud/fill.png").convert("RGBA")).astype(float); h, w = f.shape[:2]; rng = np.random.default_rng(11)
def blob(s, sx=1.6):
    """Шум без шва слева направо: куски стоят встык."""
    q = rng.random((h * 3, w)).astype(np.float32); t = Image.fromarray((np.hstack([q, q, q]) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(s)); a = np.asarray(t).astype(float)[h:h * 2, w:w * 2]; return (a - a.mean()) / a.std()
col = np.zeros((h, w, 3)); col[:] = (104, 112, 70)                      # зелёный лес
for s, th, c in ((9, .35, (60, 72, 44)), (8, .62, (112, 84, 54)), (6, 1.05, (30, 33, 26)), (7, 1.25, (158, 150, 108))): m = blob(s) > th; col[m] = c
lum = f[..., :3].mean(2); lum = np.clip(lum / np.percentile(lum[f[..., 3] > 200], 60), 0, 1.25)
out = np.dstack([np.clip(col * lum[..., None] * 1.12, 0, 255), f[..., 3]]).astype("uint8"); Image.fromarray(out).save("art/icons/hud/fillcamo.png"); print("готово")
