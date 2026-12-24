import sys
from PIL import Image
n=sys.argv[1]; k0=int(sys.argv[2]); S=Image.new('RGB',(1740,1220))
for k in range(6):
    i=Image.open('../../promo/work/look/%s_%02d.jpg'%(n,k+k0)).resize((868,406)); S.paste(i,(k%2*870,k//2*406))
S.save('../../promo/work/_z.jpg')
