# своя музыка для ролика про технику: 132 удара в минуту, фонк. Начало 8 ударов, дроп на 8-м, провал 38..40, второй дроп на 40-м, конец на 64-м.
# python -I music.py out.wav
import sys,wave,numpy as np
SR=48000;T=60/132;B=64;D=B*T;N=int(SR*(D+3));rng=np.random.default_rng(5);DUCK=np.ones(N)
class Bus:
    def __init__(s): s.L=np.zeros(N);s.R=np.zeros(N)
    def add(s,x,b,g=1,p=0.):
        i=int(round(b*T*SR));n=min(len(x),N-i)
        if n>0:s.L[i:i+n]+=x[:n]*g*np.sqrt((1-p)/2)*1.41;s.R[i:i+n]+=x[:n]*g*np.sqrt((1+p)/2)*1.41
dr,ml,bs,fx=Bus(),Bus(),Bus(),Bus()
tt=lambda d:np.arange(int(SR*d))/SR
hz=lambda m:440*2**((m-69)/12)
def lp(x,k): w=np.hanning(k+2)[1:-1];return np.convolve(x,w/w.sum(),'same')
def hp(x,k): return x-lp(x,k)
def kick():
    t=tt(.36);return np.tanh(4*np.sin(2*np.pi*(47*t+190*(1-np.exp(-t*42))/42))*np.exp(-t*8))+np.exp(-t*900)*.4
def clap():
    t=tt(.34);x=hp(rng.normal(size=len(t)),9);e=np.exp(-t*17)+sum(.6*np.exp(-np.abs(t-q)*340) for q in(.0,.011,.023));return np.tanh(x*e*.8)
def hat(d=.05,q=80):
    t=tt(d);return np.diff(np.diff(rng.normal(size=len(t)),prepend=0),prepend=0)*np.exp(-t*q)*.25
def cow(m,d=.30): # ковбелл
    t=tt(d);f=hz(m);sq=lambda f:np.sign(np.sin(2*np.pi*f*t));y=lp(sq(f)+.75*sq(f*1.4983)+.25*sq(f*2.01),5);return np.tanh(2.2*y*np.exp(-t*10))*np.minimum(1,t/.0008)
def sub(m,d,sl=0): # 808 с перегрузом
    t=tt(d);f=hz(m)*(1+.5*np.exp(-t*30))*2**(sl*np.clip(t/d,0,1)/12);y=np.tanh(4.2*np.sin(2*np.pi*np.cumsum(f)/SR));return lp(y,14)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.03)*np.exp(-t*.7)
def boom(d=2.6):
    t=tt(d);return np.tanh(3.4*np.sin(2*np.pi*(32*t+100*(1-np.exp(-t*9))/9))*np.exp(-t*1.6))+lp(rng.normal(size=len(t)),50)*3.4*np.exp(-t*3)
def crash(d=2.2):
    t=tt(d);x=rng.normal(size=len(t));return hp(x,6)*np.exp(-t*2.6)*.6
def riser(d):
    t=tt(d);u=t/d;x=hp(rng.normal(size=len(t)),8);return (x*.5+.4*np.sin(2*np.pi*np.cumsum(140+1300*u**2.4)/SR))*u**2.4
def pad(m,d):
    t=tt(d);y=sum(((hz(m)*(1+q)*t)%1*2-1) for q in(-.006,0,.007));return lp(lp(y,70),70)*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.15)
def brass(m,d): # низкий рёв
    t=tt(d);y=sum(((hz(m)*(1+q)*t)%1*2-1) for q in(-.008,-.003,.004,.009));k=lp(y,40);return np.tanh(k*2.2)*np.minimum(1,t/.03)*np.exp(-t*1.1)*np.minimum(1,(d-t)/.05)
K,C=kick(),clap()
def kk(b,g=.95):
    dr.add(K,b,g);i=int(b*T*SR);n=int(.24*SR);u=np.arange(n)/n;e=min(N,i+n);DUCK[i:e]=np.minimum(DUCK[i:e],(.18+.82*u**.8)[:e-i])
# мелодия в ля миноре: (доля, нота)
M1=[(0,69),(.5,69),(1,72),(1.5,69),(2,67),(2.5,69),(3.25,64),(4,69),(4.5,69),(5,72),(5.5,74),(6,72),(6.5,67),(7,64),(7.5,62)]
M2=[(0,76),(.5,74),(1,72),(1.5,69),(2,72),(2.75,69),(3.5,67),(4,76),(4.5,74),(5,72),(5.5,74),(6,69),(6.5,67),(7,69),(7.5,72)]
BA=[(0,33,1.4),(1.5,33,.45),(2.5,36,.9),(3.5,31,.45),(4,29,1.4),(5.5,29,.45),(6.5,31,.9),(7.5,32,.45)]
# вступление: гул мотора, редкие удары, подъём
fx.add(boom(2.2),0,.75)
for m in(33,40,45):fx.add(pad(m,8*T),0,.16)
for i,b in enumerate((0,2,4,5,6,6.5,7,7.25,7.5,7.75)):dr.add(K,b,.35+.05*i)
for o,m in M1[:8]:ml.add(cow(m),o+0,.10,.2)
for o,m in M1[8:12]:ml.add(cow(m),o,.13,-.2)
fx.add(riser(6*T),2,.42)
def groove(a,b,mel,hard):
    fx.add(crash(),a,.5);fx.add(boom(1.4),a,.45)
    x=a
    while x<b-1e-6:
        k=int(round(x-a))
        kk(x)
        if k%4==3:dr.add(K,x+.75,.6)
        if k%2:dr.add(C,x,.55)
        for h in range(4):dr.add(hat(.12,26) if h==2 else hat(),x+h/4,.40 if h==2 else .20,.3*(-1)**h)
        if hard and k%8==7:
            for h in range(6):dr.add(hat(.04,95),x+.5+h/12,.34,.4)
        x+=1
    x=a
    while x<b-1e-6:
        for o,m in mel:
            if x+o<b:ml.add(cow(m),x+o,.21,.12);ml.add(cow(m),x+o+.5,.055,-.7);ml.add(cow(m-12),x+o,.10,-.12)
        for o,m,d in BA:
            if x+o<b:bs.add(sub(m,d*T,-2 if o in(3.5,7.5) else 0),x+o,.62)
        if hard:ml.add(brass(33,3*T),x,.20,.4);ml.add(brass(29,3*T),x+4,.20,-.4)
        x+=8
groove(8,24,M1,False);groove(24,38,M2,True)
# провал: тишина, вдох
fx.add(riser(1.9*T),38,.5);ml.add(cow(81,.5),38,.12);bs.add(sub(33,1.6*T,-12),38,.5)
groove(40,60,M2,True)
fx.add(boom(2.8),40,.7)
fx.add(boom(3.0),60,.9);fx.add(crash(3),60,.5)
for m in(33,45,52,57):fx.add(pad(m,4*T+.8),60,.12)
L=fx.L+dr.L*.95+1.7*ml.L*(.45+.55*DUCK)+bs.L*DUCK;R=fx.R+dr.R*.95+1.7*ml.R*(.45+.55*DUCK)+bs.R*DUCK
for n,q,g in(("удары",dr,.95),("мелодия",ml,1.7),("бас",bs,1),("фон",fx,1)):
    a=int(10*T*SR);z=int(22*T*SR);print(n,"%.3f"%(g*np.sqrt((q.L[a:z]**2).mean())),end=" ")
x=np.stack([L,R],1);x=np.tanh(x*.72);x=x[:int(D*SR)];x/=abs(x).max()*1.04
w=wave.open(sys.argv[1],"wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32000).astype(np.int16).tobytes());w.close();print("%.2f с, удар %.5f"%(D,T))
