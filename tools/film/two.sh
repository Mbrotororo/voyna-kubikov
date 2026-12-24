#!/bin/bash
# two.sh сцена а б [x y]: два кадра пробы крупно в promo/work/_z.jpg
cd "$(dirname "$0")"; python -c "
from PIL import Image; import sys
S=Image.new('RGB',(1810,562)); x,y=int('${4:-0}'),int('${5:-250}')
for k,f in enumerate(['$2','$3']): S.paste(Image.open('../../promo/work/look/$1_%02d.jpg'%int(f)).crop((x,y,x+900,y+562)),(k*910,0))
S.save('../../promo/work/_z.jpg',quality=92)"
