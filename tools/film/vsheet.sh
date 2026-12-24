#!/bin/bash
# vsheet.sh файл удар_с столбцов от_удара до_удара шаг_в_ударах сдвиг → promo/work/v.jpg: кадры готового ролика по ударам
cd "$(dirname "$0")/../../promo"; f=$1 T=$2 c=$3 a=$4 b=$5 s=$6 o=${7:-0.25} w=${8:-190}
python -I - "$@" <<'P'
import sys,cv2,numpy as np
f,T,c,a,b,s=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]);o=float(sys.argv[7]) if len(sys.argv)>7 else .25;w=int(sys.argv[8]) if len(sys.argv)>8 else 190
v=cv2.VideoCapture(f);F=v.get(5);L=[];x=a
want={}
while x<b-1e-6: want.setdefault(int(round((x+o)*T*F)),x);x+=s
i=0;m=max(want)
while i<=m:
    if not v.grab(): break
    if i in want:
        _,g=v.retrieve();h=int(g.shape[0]*w/g.shape[1]);g=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA);cv2.putText(g,"%g"%want[i],(4,16),0,.5,(0,0,0),3);cv2.putText(g,"%g"%want[i],(4,16),0,.5,(255,255,255),1);L.append(g)
    i+=1
while len(L)%c: L.append(np.zeros_like(L[0]))
cv2.imwrite("work/v.jpg",np.vstack([np.hstack(L[k:k+c]) for k in range(0,len(L),c)]),[1,88]);print(len(L),int(v.get(7)),F)
P
