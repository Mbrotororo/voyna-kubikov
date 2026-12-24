"""recsheet.py дубль ...: лист кадров каждого дубля promo/raw/<дубль>_P.mp4 (по 9 в ряд) в promo/work/_l.jpg; печатает число кадров и повторы"""
import sys, cv2, numpy as np
R="../../promo"; rows=[]
for n in sys.argv[1:]:
    v=cv2.VideoCapture(R+"/raw/%s_P.mp4"%n); N=int(v.get(7)); L=[]; same=0; prev=None; k=0; step=max(1,N//9)
    while True:
        ok,f=v.read()
        if not ok: break
        q=f[::24,::24].astype(int); same+=prev is not None and abs(q-prev).mean()<.02; prev=q
        if k%step==0 and len(L)<9: L.append(cv2.resize(cv2.rotate(f,cv2.ROTATE_90_COUNTERCLOCKWISE),(214,380)))
        k+=1
    while len(L)<9: L.append(np.zeros((380,214,3),np.uint8))
    cv2.putText(L[0],n[:20],(4,16),0,.45,(0,0,255),1); rows.append(np.hstack(L)); print(n,"кадров",k,"повторов",same)
cv2.imwrite(R+"/work/_l.jpg",np.vstack(rows))
