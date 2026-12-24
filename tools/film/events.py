"""events.py: в каких секундах дубля что-то резко меняется (выстрел, взрыв). Печатает сильнейшие рывки каждого файла promo/raw"""
import cv2, numpy as np, glob, os
from concurrent.futures import ThreadPoolExecutor
def one(p):
    v=cv2.VideoCapture(p); prev=None; D=[]; B=[]
    while True:
        ok,f=v.read()
        if not ok: break
        q=cv2.resize(f,(80,45),interpolation=cv2.INTER_AREA).astype(np.float32); B.append(q.mean()); D.append(0 if prev is None else np.abs(q-prev).mean()); prev=q
    D=np.array(D); L=[]; E=D.copy()
    for _ in range(6):
        k=int(E.argmax())
        if E[k]<4: break
        L.append((k,E[k])); E[max(0,k-14):k+15]=0
    return "%-26s %.1fс  "%(os.path.basename(p)[:-6],len(D)/60)+"  ".join("%.2f(%d)"%(k/60,e) for k,e in sorted(L))
with ThreadPoolExecutor(4) as x: print("\n".join(x.map(one,sorted(glob.glob("../../promo/raw/*_P.mp4")))))
