# grid.py out.jpg a.jpg b.jpg ... — склеить кадры в один лист
import sys
from PIL import Image
a = [Image.open(p).convert('RGB') for p in sys.argv[2:]]
w, h = 960, round(960 * a[0].height / a[0].width)
o = Image.new('RGB', (w * min(2, len(a)), h * ((len(a) + 1) // 2)))
for i, x in enumerate(a): o.paste(x.resize((w, h)), ((i % 2) * w, (i // 2) * h))
o.save(sys.argv[1], quality=88)
