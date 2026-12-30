"""The script of scenes/quiet-millipede-moss.scene.json (B-053, B-054). It writes a draft, out/quiet-millipede-moss.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json,math;sys.argv=sys.argv[:1]
from quiet import *
from bisect import bisect_right
import re
src=open(R+'tools/shots/millipede.py').read();FEET=eval(re.search(r'^FEET = (.*)$',src,re.M)[1]);K=2880/2048;STEP,LEG,HIP=26.5,92,96
rig=json.load(open(R+'assets/giant-millipede/giant-millipede.rig.json'));N=sum(1 for p in rig['parts'] if re.fullmatch(r'p\d+',p['name']));NL=sum(1 for p in rig['parts'] if re.fullmatch(r'l\d+',p['name']))
L=56;s=Quiet('millipede-moss',L);s.kind='../out/quiet';STAND=174
s.cam=lambda t:(mix(1500,1440,ss(0,L,t)),mix(1010,1030,ss(0,L,t)),mix(1.10,1.15,ss(0,L,t)))
# ---- the ground under the feet, and the middle of the body above it
P=[(x*K,y*K) for x,y in FEET];F=[]
for a,b,c,d in zip([P[0]]+P,P,P[1:],P[2:]+[P[-1]]):
    for i in range(40):
        t=i/40;F.append([.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in(0,1)])
def smoothline(V,n):
    for _ in range(3):
        o=[]
        for i in range(len(V)):
            a,b=max(0,i-n),min(len(V),i+n+1);m=min(i-a,b-1-i);w=V[i-m:i+m+1];o.append([sum(v[0] for v in w)/len(w),sum(v[1] for v in w)/len(w)])
        V=o
    return V
G=smoothline([list(v) for v in F],8);C=[]
for i in range(len(G)):
    a,b=G[max(0,i-3)],G[min(len(G)-1,i+3)];l=math.hypot(b[0]-a[0],b[1]-a[1]);tx,ty=(b[0]-a[0])/l,(b[1]-a[1])/l
    C.append([G[i][0]-ty*STAND,G[i][1]+tx*STAND])
C=smoothline(C,6);Q=[0]
for a,b in zip(C,C[1:]):Q.append(Q[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
def on(V,q):
    q=min(max(q,0),Q[-1]-1);i=min(len(V)-2,bisect_right(Q,q)-1);u=(q-Q[i])/(Q[i+1]-Q[i]);return V[i][0]+(V[i+1][0]-V[i][0])*u,V[i][1]+(V[i+1][1]-V[i][1])*u
def way(q):
    x,y=on(C,q);a=on(C,q-18);b=on(C,q+18);return x,y,(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))-180+540)%360-180
qx=lambda x:min((abs(v[0]-x),q) for v,q in zip(C,Q))[1]
S0,S1=qx(3060),qx(930);STOP=(S1-S0)/150+3.2;GO=STOP+9.6
# ---- how far the head's joint is. It slows down, stands, and goes on
def speed(t):return 150*ss(1.4,3.4,t)*(1-ss(STOP-1.6,STOP+.6,t))+168*ss(GO,GO+2.4,t)
D=[S0];DT=1/120
for i in range(L*120+2):D.append(D[-1]+speed(i*DT)*DT*(1+.07*sin(i*DT*1.9)))
dist=lambda t:D[min(len(D)-1,max(0,int(round(t*120))))]
print('stands',round(STOP,1),'goes',round(GO,1),'joint x at the stand',round(on(C,dist(GO))[0]),'tail out at',next((round(i/4,2) for i in range(int(GO*4),L*4) if on(C,dist(i/4)-N*STEP)[0]<60),None))
# ---- it lifts its front: the last pieces bend up from the way
UP0=STOP+.8;BL=470
lift=lambda t:ss(UP0,UP0+2.3,t)*(1-ss(UP0+5.9,UP0+8.0,t))
def pose(t):
    """(x, y, angle) of the head's joint and of each piece"""
    d=dist(t);A=lift(t);o=[None]*(N+1)
    for i in range(1,N+1):o[i]=way(d-STEP*(i-.5))
    o[0]=way(d)
    if A>.001:
        n=int(BL/STEP);x,y,a=o[n];pa=a
        for i in range(n-1,-1,-1):
            b=STEP*(i-.5) if i else 0;u=(BL-b)/BL;st=STEP if i>0 else STEP/2
            a=o[i][2]+A*(62+5*sin(1.15*t)+3*sin(2.3*t+1))*u**1.6+A*2.5*sin(1.7*t-i*.18)*u;m=math.radians((a+pa)/2);x-=math.cos(m)*st;y-=math.sin(m)*st;o[i]=(x,y,a);pa=a
    return o
# ---- the feet. A leg stands for DUTY of its step: its foot stays on one point of the moss. Each leg is a little later than the one behind it
STRIDE,DUTY,LAG=132,.62,1/12.5
def foot(i,t):
    """where the foot of leg i is"""
    d=dist(t);q=d-STEP*(i-.5);ph=(d/STRIDE+i*LAG)%1
    p0=on(G,q-(ph-DUTY/2)*STRIDE)
    if ph<DUTY:return p0
    p1=on(G,q-(ph-1-DUTY/2)*STRIDE);u=(ph-DUTY)/(1-DUTY);v=ss(0,1,u);return p0[0]+(p1[0]-p0[0])*v,p0[1]+(p1[1]-p0[1])*v-24*sin(pi*u)
def leg(i,t,o):
    x,y,a=o[i];m=math.radians(a);hx,hy=x-math.sin(m)*HIP,y+math.cos(m)*HIP;fx,fy=foot(i,t);dx,dy=fx-hx,fy-hy;l=math.hypot(dx,dy);w=-math.degrees(math.atan2(dx,dy))-a;w=(w+180)%360-180
    air=ss(100,135,l);k=min(1.12,l/LEG)
    if air>0:w=mix(w,13*sin(2*pi*(.55*t+i*.11))+6*sin(2*pi*(.23*t+i*.05)),air);k=mix(k,.97,air)
    return w,k
# ---- the place
s.put('mosslog',0,0,1,whole=True,pivot=None,z=-50,depth=1,name='background',rate=1);s.pin(0,0)
for j in range(0,N,5):
    b=STEP*(j+.5)
    def g(t,b=b):x,y=on(G,dist(t)-b);a=way(dist(t)-b)[2];return dict(x=x,y=y+2,turn=a,sx=1.35,sy=1.0)
    s.put('walk-shade',0,0,1,whole=True,pivot=None,z=5,depth=1,name=f'under{j}',f=g,rate=3);s.pin(0,0)
    s.fade(lambda t,b=b:.62*(1-.6*lift(t)*(b<BL-150)),.3333)
s.put('mosslog-front',0,0,1,whole=True,pivot=None,z=400,depth=1,name='front',rate=1);s.pin(0,0)
s.put('beddusk',1440,1080,1,whole=True,pivot=None,z=900,depth=0,name='corners',f=lambda t:dict(sx=10,sy=10),rate=1);s.pin(0,0)
s.black('dusk',lambda t:.02+.03*noise(t,9,8))
s.finish()
fn=R+'out/quiet-millipede-moss.scene.json';d=json.load(open(fn));d['cast'].append(dict(name='milli',rig='../assets/giant-millipede/giant-millipede.rig.json',at=[0,0],z=200));KY=d['keys']
def put(t,p,e='linear',**k):KY.append(dict(t=round(t,4),who='milli',part=p,**k,ease=e))
R4=5;T=[i/R4 for i in range(L*R4+1)];PO={t:pose(t) for t in T}
for i in range(N+1):
    p='head' if i==0 else f'p{i}';far=230 if i==0 else 130
    vis=[t for t in T if -far<PO[t][i][0]<2880+far]
    if not vis:put(0,p,'step',show=False);continue
    t0,t1=max(0,vis[0]-1/R4),min(L,vis[-1]+1/R4)
    if t0>0:put(0,p,'step',show=False);put(t0-.002,p,'step',show=True)
    if t1<L:put(t1,p,'step',show=False)
    last=None
    for t in T:
        if not t0-1e-6<=t<=t1+1e-6:continue
        x,y,a=PO[t][i];v=(round(x,1),round(y,1),round(a,2))
        if v==last:held=t;continue
        if last and held is not None:put(held,p,move=[last[0],last[1]],turn=last[2])
        put(t,p,move=[v[0],v[1]],turn=v[2]);last=v;held=None
    if not 1<=i<=NL:continue
    # the leg: keys at the turns of its step, and more often where it hangs in the air
    q=f'l{i}';E=set();ph0=None;t=t0
    MARK=[0,.2,.42,DUTY,DUTY+.12,DUTY+.25,1]
    pr=dist(t0)/STRIDE+i*LAG
    for n in range(int(t0*120),int(t1*120)+1):
        now=dist(n/120)/STRIDE+i*LAG
        for m in MARK[:-1]:
            if math.floor(pr-m)<math.floor(now-m):E.add(n/120)
        pr=now
    if i<20:E|={UP0-.2+n/7 for n in range(int(9.2*7))}
    E|={t0,t1}
    for t in sorted(E):
        if t0-1e-6<=t<=t1+1e-6:w,k=leg(i,t,pose(t));put(t,q,turn=round(w,1),scale=[1,round(k,3)])
# ---- the feelers: they tap while it walks, and feel wide while it stands with its front in the air
for j,(p,o_) in enumerate((('feeler1',0),('feeler2',1.9))):
    for n in range(int(min(L,GO+9)*8)+1):
        t=n/8;A=lift(t);w=(1-A)*(7*sin(2*pi*.9*t+o_)+4*sin(2*pi*1.7*t+2*o_))+A*(17*sin(2*pi*.42*t+o_)+7*sin(2*pi*.97*t+2.3*o_))
        put(t,p,turn=round(w,1))
d['keys']=sorted(KY,key=lambda k:k['t']);json.dump(d,open(fn,'w'));print(len(d['cast']),'cast',len(KY),'keys')
