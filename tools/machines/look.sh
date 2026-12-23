#!/bin/bash
# Черновой лист видов одной машины: look.sh ФАЙЛ ВИД a b c [draft]  -> shots/_mm_ВИД.jpg
cd "$(dirname "$0")/../.."; f=$1; k=$2; shift 2
"/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -P tools/machines/build.py -- $f shot $k $* 2>&1 | grep -i "error\|Trace\|line \|ДЕТАЛИ" | tail -12
python -I - $k $* <<'P'
import sys, os
from PIL import Image
k, v = sys.argv[1], [q for q in sys.argv[2:] if len(q) == 1]; ims = [Image.open('art/machines/%s_%s.jpg' % (k, q)) for q in v]
W = Image.new('RGB', (1500, 760 * len(ims))); [W.paste(i, (0, 760 * n)) for n, i in enumerate(ims)]; W.save('shots/_mm_%s.jpg' % k, quality=88)
P
