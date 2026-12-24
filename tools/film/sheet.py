"""sheet.py имя имя ...: пробы promo/work/<имя>.jpg одним листом promo/work/_l.jpg"""
import sys; from PIL import Image
L=[Image.open("../../promo/work/%s.jpg"%f) for f in sys.argv[1:]]; w=max(i.width for i in L); S=Image.new("RGB",(w,sum(i.height for i in L))); y=0
for i in L: S.paste(i,(0,y)); y+=i.height
S.save("../../promo/work/_l.jpg",quality=85); print(S.size)
