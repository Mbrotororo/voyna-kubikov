"""beats.py ролик.mp4 T [столбцов]: кадр посреди каждого удара, лист promo/work/_l.jpg"""
import sys, cv2, numpy as np
v=cv2.VideoCapture(sys.argv[1]); T=float(sys.argv[2]); C=int(sys.argv[3]) if len(sys.argv)>3 else 13; N=int(v.get(7)); L=[]
want=[int((k+.45)*T*60) for k in range(int(N/60/T)+1)]; k=0
while True:
    ok,f=v.read()
    if not ok: break
    if k in want: g=cv2.resize(f,(203,361),interpolation=cv2.INTER_AREA); cv2.putText(g,str(want.index(k)),(4,18),0,.6,(0,0,255),2); L.append(g)
    k+=1
while len(L)%C: L.append(np.zeros((361,203,3),np.uint8))
cv2.imwrite("../../promo/work/_l.jpg",np.vstack([np.hstack(L[i:i+C]) for i in range(0,len(L),C)]),[1,88]); print(k,"кадров")
