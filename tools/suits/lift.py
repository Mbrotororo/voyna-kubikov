"""Осветлить краску и убрать лишний металл для Roblox: там тёмный металл выглядит чёрным. Из art/guns/tex в art/guns/lift."""
import glob, os
import numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/suits")); os.makedirs(R + "/lift", exist_ok=True)
for p in glob.glob(R + "/tex/*_col.png"):
    a = np.asarray(Image.open(p).convert("RGB")).astype(float); l = a.mean(axis=2, keepdims=True)
    Image.fromarray(np.clip(a + 30 * np.clip(1 - l / 130, 0, 1), 0, 255).astype("uint8")).save(p.replace("tex", "lift"))
for p in glob.glob(R + "/tex/*_met.png"):
    a = np.asarray(Image.open(p).convert("L")).astype(float) * 0.42
    Image.fromarray(a.astype("uint8")).convert("RGB").save(p.replace("tex", "lift"))
