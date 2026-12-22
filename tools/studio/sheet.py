import sys
from PIL import Image
ims=[Image.open(f) for f in sys.argv[2:]]
w,h=ims[0].size; w2,h2=w*10//19,h*10//19
o=Image.new('RGB',(w2*2,h2*((len(ims)+1)//2)))
for i,m in enumerate(ims): o.paste(m.resize((w2,h2)),((i%2)*w2,(i//2)*h2))
o.save(sys.argv[1],quality=88)
