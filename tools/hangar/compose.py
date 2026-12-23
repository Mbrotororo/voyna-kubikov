"""Свести краску и свет в готовые листы art/hangar/up/*.png: экспозиция, плёночная кривая, лёгкая контрастность.  python compose.py [EXP]"""
import numpy as np, os, sys, glob
from PIL import Image
R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", os.environ.get("ZAL", "hangar")); UP = R + "/up"; os.makedirs(UP, exist_ok=True); EXP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
def film(x): return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)   # плёночная кривая: светлое не выгорает
for f in sorted(glob.glob(R + "/tex/*.npz")):
    n = os.path.basename(f)[:-4]; z = np.load(f); col, li, m = (z[k].astype(np.float32) for k in ("col", "light", "mask")); m = m[:, :, None]
    lum = li.mean(2, keepdims=True); li = lum + (li - lum) * 1.15                       # свет чуть цветнее
    li = li * np.clip((lum + .05) / 2.6, .02, 4) ** -.3                                 # тени светлее, солнце не выжигает
    x = col * li * EXP * .78 * (m < .01) + film(col * m * .9) * 0; y = film(x); y = np.where(m > .01, np.clip(col * m, 0, 1), y)
    g = y.mean(2, keepdims=True); y = np.clip(g + (y - g) * 1.06, 0, 1); a = (y ** (1 / 2.2) * 255 + .5).astype(np.uint8); Image.fromarray(a).save("%s/%s.png" % (UP, n), optimize=True)
print("листов", len(glob.glob(UP + "/*.png")))
