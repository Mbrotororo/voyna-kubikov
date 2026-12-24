#!/bin/bash
# burst.sh имя сколько шаг: череда кадров игрока подряд в shots/<имя>_NN.jpg и лист shots/<имя>.jpg
cd "$(dirname "$0")"; mkdir -p ../../shots/_burst
for i in $(seq -w 1 $2); do ( f=$(T=20 ./st.sh screen_capture "{\"datamodel_type\":\"Client\",\"capture_id\":\"b$RANDOM$RANDOM\"}" | grep -o 'C:.*\.jpg'); cp "$f" ../../shots/_burst/$1_$i.jpg ) & sleep $3; done; wait
cd ../../shots; python -c "
import sys,glob
from PIL import Image,ImageDraw
F=sorted(glob.glob('_burst/$1_*.jpg'))[:$2]; W=640; ims=[Image.open(f) for f in F]; h=int(ims[0].height*W/ims[0].width); c=3; r=-(-len(F)//c)
S=Image.new('RGB',(W*c,h*r))
for i,m in enumerate(ims): m=m.convert('RGB').resize((W,h)); ImageDraw.Draw(m).text((6,4),str(i+1),fill='red'); S.paste(m,(i%c*W,i//c*h))
S.save('$1.jpg',quality=88)"
