"""The script of scenes/quiet-fox-dusk.scene.json (B-053, B-054). It writes a draft, out/quiet-fox-dusk.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json;sys.argv=sys.argv[:1]
from quiet import *
L=52;s=Quiet('fox-dusk',L);s.kind='../out/quiet'
s.cam=lambda t:(mix(1400,1345,ss(6,34,t)),mix(1215,1235,ss(6,34,t)),mix(1.2,1.33,ss(6,34,t)))
def key(t,P):
    if t<=P[0][0]:return P[0][1]
    for (a,p),(b,q) in zip(P,P[1:]):
        if t<=b:return mix(p,q,ss(a,b,t))
    return P[-1][1]
def fig(nm,which,z,px,py,x,y,k,f=None,rate=2,flip=1,depth=1,parts={}):
    if which.startswith('walk-'):px=py=0
    g=f or (lambda t:{})
    s.put(which,x,y,1,whole=True,pivot=None,z=z,depth=depth,name=nm,f=lambda t:(lambda d:dict(d,sx=k*flip*d.get('sx',1),sy=k*d.get('sy',1)))(g(t)),rate=rate,parts=parts);s.pin(px,py)
# ---- the wood
fig('background','grayfox-wood',-8000,960,600,1440,960,1.86,depth=.8)
fig('dark1','grayfox-dark-far',-5500,360,270,1440,1080,4.6)
fig('dark2','grayfox-dark-near',-3000,360,270,1440,1080,4.6)
# the floor, small and soft far away, large and sharp near
n_=0
for r,(w,Y,k,sq,D,o) in enumerate((('far',1300,.34,.26,.86,.55),('far',1370,.44,.30,.88,.8),('far',1460,.58,.36,.92,1),('ground',1580,.72,.42,.96,1),('ground',1720,.9,.5,1,1),('ground',2000,1.15,.6,1.06,1),('ground',2260,1.5,.64,1.12,1))):
    step=2048*k*.6;q0=-500+(r*377)%step*.4
    for q in range(int(3700/step)+1):
        fig(f'floor{n_}','mephitis-'+w,(-7200 if r<5 else -4000)+n_,1024,768,q0+q*step,Y+((q*53+r*29)%40-20)*k,k,lambda t,sq=sq:dict(sy=sq),flip=1 if (q+r)%2 else -1,rate=1,depth=D);s.fade(o);n_+=1
# ---- trees near: one at the left edge, and the big one that she goes behind
fig('tree2','walk-tree-168',-6500,209,2079,330,1520,1.15,depth=.95)
fig('tree1','walk-tree-158',-4500,331,2616,2560,1800,1.16,depth=1.02)
for j,(x,y,k,f_,m,z) in enumerate(((2340,1806,.50,1,2,-4490),(2540,1834,.55,-1,1,-4489),(2750,1812,.52,1,2,-4488),(250,1540,.30,1,1,-6490),(390,1546,.32,-1,2,-6489))):
    fig(f'heap{j}',f'walk-mound-{m}',z,(350,435)[m-1],(297,480)[m-1],x,y,k,flip=f_,rate=1,depth=1.02 if z>-5000 else .95)
# ---- her times
T1=7.6;T2=22.2;T3=26.6;T4=34.4;T5=37.6;GO=39.3;GONE=42.6
K=.86;G=(1190,1690)
def pose(t):
    if t<T1:return 'left',key(t,[(0,0),(1.8,0),(2.1,1.4),(4.2,1.2),(4.5,-.0),(6.2,0),(6.5,2),(T1-.1,2)])
    if t<T2 or T3<=t<T4:
        if t<T2:return 'look',key(t,[(T1,3),(T1+.5,0),(12.0,0),(12.35,1),(15.1,1),(15.5,0),(18.4,0),(18.8,2),(21.2,2),(21.6,0),(T2,0)])
        return 'look',key(t,[(T3,1),(T3+.4,0),(30.2,0),(30.6,2),(32.6,2),(32.9,0),(T4,0)])
    if t<T3:return 'back',key(t,[(T2,1),(T2+.4,0),(24.0,0),(24.4,2),(25.8,2),(26.2,0),(T3,0)])
    return ('over',0) if t<T5 else ('away',0) if t<GONE else (None,0)
NS=dict(left=3,look=4,back=3)
def name(t):
    a,b=pose(t);return f'{a}-{max(0,min(NS[a]-1,round(b)))}' if a in NS else a
br=lambda t:dict(sy=1+.0075*sin(2*pi*t/2.3),sx=1+.003*sin(2*pi*t/2.3))
turnin=lambda t:1-.42*ss(T4-.12,T4,t);turnout=lambda t:.58+.42*ss(T4,T4+.17,t)
ALL=[f'{p}-{i}' for p,n in NS.items() for i in range(n)]
for a in ALL:fig(a,'grayfox-'+a,-5000,960,1270,*G,K,(lambda t:dict(br(t),sx=turnin(t),x=40*ss(T4-.12,T4,t))) if a.startswith('look') else br,30 if a.startswith('look-0') else 6)
for i in range(4):fig(f'lids{i}',f'grayfox-lids-{i}',-4995,960,1270,*G,K,br,6)
G2=(G[0]+80,G[1]+4)
fig('over','grayfox-over',-5000,1040,1330,*G2,K*.885,lambda t:dict(br(t),sx=turnout(t)),30)
ph=lambda t:max(0,t-GO)*2*pi*1.55
w=lambda t:ss(GO,GO+.35,t)
X=lambda t:1420*(max(0,t-GO)/(GONE-GO))**1.18
leg=lambda o,a:(lambda t:w(t)*a*sin(ph(t)+o)+.0)
P={'leg_front_near':dict(rate=20,f=lambda t:dict(turn=leg(0,17)(t))),'leg_hind_near':dict(rate=20,f=lambda t:dict(turn=leg(1.9,15)(t))),'leg_front_far':dict(rate=20,f=lambda t:dict(turn=leg(pi,17)(t))),'leg_hind_far':dict(rate=20,f=lambda t:dict(turn=leg(pi+1.9,15)(t)))}
fig('away','grayfox-away',-5000,880,1290,G2[0]+8,G2[1],K*.917,lambda t:dict(br(t),x=X(t),y=-5*w(t)*abs(sin(ph(t)))-22*ss(GO,GONE,t),turn=.7*w(t)*sin(2*ph(t))),20,parts=P)
# ---- her shade, and the leaves before her feet
sh=lambda t:dict(x=X(t) if t>GO else 0)
for j,(dx,k_,o) in enumerate(((-320,.62,.7),(250,.62,.7),(-20,1.25,.6))):fig(f'shade{j}','mephitis-shade',-5100+j,900,1105,G[0]+dx,G[1]-8,k_,sh,12);s.fade(lambda t,o=o:o*(1-ss(GONE-.5,GONE,t)))
for j,(x,y,k,fl) in enumerate(((700,1706,.42,1),(1030,1716,.46,-1),(1370,1710,.46,1),(1720,1716,.48,-1),(2070,1716,.48,1))):
    fig(f'hem{j}','mephitis-hem',-4900+j,960,985,x,y,k,flip=fl,rate=1)
# ---- a leaf comes down when she is gone, and one before
for j,(x,t0,n,k,dy) in enumerate(((1960,14.0,2,.40,1500),(1650,45.2,4,.36,1660))):
    u=lambda t,t0=t0:max(0,min(1,(t-t0)/5.2))
    fig(f'fall{j}',f'walk-leaf-{n}',-4800+j,140,210,x,-80,k,lambda t,j=j,u=u,dy=dy:dict(x=230*u(t)+100*sin(2.1*t+j)*(1-ss(.9,1,u(t))),y=(dy+80)*u(t),turn=70*sin(1.7*t+j)*(1-ss(.85,1,u(t)))+80*u(t),sy=.4+.6*abs(sin(2.3*t+j))*(1-ss(.85,1,u(t)))),15);s.fade(lambda t,t0=t0:ss(t0-.05,t0,t))
# ---- dusk
s.black('dusk',lambda t:mix(.0,.20,ss(12,52,t)))
s.finish()
fn=R+'out/quiet-fox-dusk.scene.json';d=json.load(open(fn))
BL=[(3.3,.1),(10.4,.12),(14.3,.10),(17.0,.55),(20.3,.1),(28.6,.12),(31.7,.35)]
SW={**{a:(lambda t,a=a:name(t)==a) for a in ALL},'over':lambda t:name(t)=='over','away':lambda t:name(t)=='away',**{f'lids{i}':(lambda t,i=i:name(t)==f'look-{i}' and any(a<=t<a+h for a,h in BL)) for i in range(4)}}
K_=[k for k in d['keys'] if not(k['who'] in SW and 'show' in k)]
for wn,g in SW.items():
    parts=['body']+(list(P) if wn=='away' else [])
    last=None
    for q in range(L*30+1):
        v=bool(g(q/30))
        if v!=last:
            last=v
            for p in parts:K_.append(dict(t=max(0,round(q/30-.004,4)),who=wn,part=p,show=v,ease='step'))
d['keys']=sorted(K_,key=lambda k:k['t']);json.dump(d,open(fn,'w'))
