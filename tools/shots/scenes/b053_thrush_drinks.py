"""The script of scenes/quiet-thrush-drinks.scene.json (B-053, B-054). It writes a draft, out/quiet-thrush-drinks.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json,random;sys.argv=sys.argv[:1]
from quiet import *
L=72;s=Quiet('thrush-drinks',L);s.kind='../out/quiet'
s.cam=lambda t:(mix(1440,1434,ss(0,L,t)),1076,mix(1.006,1.024,ss(0,L,t)))
def fig(nm,which,z,f=None,rate=1,at=(1440,1080)):
    s.put('thrush-'+which,*at,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate);s.pin(*at)
fig('background','place',-50)
# ---- the creek: the same water at five moments, one after the other
R0=random.Random(7);ST=[];a=0;last=0
while a<L+1:
    k=R0.choice([q for q in range(1,5) if q!=last]);d=R0.uniform(.62,.98);ST.append((a,a+d,k));a+=d;last=k
def lay(k):
    def al(t):
        return max([ss(b-.4,b+.4,t)*(1-ss(e-.4,e+.4,t)) for b,e,q in ST if q==k and b-.42<=t<=e+.42] or [0])
    def mv(t):
        for b,e,q in ST:
            if q==k and b-.42<=t<=e+.42:return dict(x=-34*((t-b)/(e-b)-.5),y=3*((t-b)/(e-b)-.5))
        return dict(x=0,y=0)
    return al,mv
for k in range(1,5):
    al,mv=lay(k);fig(f'water{k}',f'water-{k}',-40+k,mv,5);s.fade(lambda t,al=al:round(al(t),2),.14)
# ---- what it does: (time, photo). None: it is not there
IN,OUT=6.0,61.0
ACT=[(IN,8),(12.6,7),(16.5,8),(19.9,7),(22.6,8),(29.2,2),(33.7,1),(37.3,5),(40.4,3),(42.7,5),(45.9,3),(48.6,4),(52.9,1),(55.2,4),(57.9,3),(OUT,None)]
ACT=[(round(t*30)/30,p) for t,p in ACT]
FT={1:(986,1808),2:(1351,1648),3:(1095,1699),4:(1022,1772),5:(1022,1772),7:(1424,1750),8:(1336,1772)}
def pose(t):
    p=None
    for a,q in ACT:
        if t+1e-6>=a:p=q
    return p
# how the old picture leaves and the new one comes: (from,to): (turn,x,y) at the cut
CUT={(8,7):((9,0,0),(-9,0,0)),(7,8):((-9,0,0),(9,0,0)),(8,2):((0,0,16),(0,0,18)),(2,1):((-3,-170,-90),(3,200,-70)),(1,5):((-7,0,0),(8,0,0)),(5,3):((9,0,0),(-8,0,0)),(3,5):((-8,0,0),(8,0,0)),(3,4):((-4,0,8),(3,0,0)),(4,1):((2,0,0),(0,0,16)),(1,4):((0,0,10),(3,0,8)),(4,3):((3,0,6),(-4,0,0))}
SIP={7:[(13.7,.5,2.2),(14.9,.35,1.4),(20.9,.5,2.0),(21.8,.3,1.2)],5:[(38.5,.5,2.0),(39.5,.35,1.3),(43.9,.5,2.2),(44.9,.35,1.5)]}
GULP={8:[(16.75,1.3,5),(22.85,1.5,5)],3:[(40.6,1.2,2.6),(46.1,1.3,2.2)]}
hump=lambda t,a,d:ss(a,a+d*.4,t)*(1-ss(a+d*.55,a+d*1.2,t))
NIB=[(48.9,.9),(50.2,.7),(51.4,1.0),(55.5,.8),(56.7,.7)]
def bird(p):
    def f(t):
        tu=x=y=0
        for (a,q),(b,r) in zip([(0,None)]+ACT,ACT+[(L+9,None)]):
            if q!=p:continue
            if (q,r) in CUT and b-.16<=t<b:
                v,X,Y=CUT[q,r][0];u=ss(b-.16,b,t);tu+=v*u;x+=X*u;y+=Y*u
        for (o,q),(a,r) in zip(ACT,ACT[1:]):
            if r==p and (q,r) in CUT and a<=t<a+.5:
                v,X,Y=CUT[q,r][1];u=2.718**(-(t-a)*11)*cos((t-a)*5);tu+=v*u;x+=X*u;y+=Y*u
        fl=1 if p in(7,8) else -1            # faces right or left: + lifts the head
        for a,d,g in SIP.get(p,[]):tu-=fl*g*hump(t,a,d)
        for a,d,g in GULP.get(p,[]):tu-=fl*g*hump(t,a,d)
        if p==4:
            for a,d in NIB:
                if a<t<a+d:tu-=1.1*abs(sin(2*pi*3.1*(t-a)))
        if p==8 and IN-.2<=t<IN+.2:u=max(0,min(1,(IN+.2-t)/.2));x-=1900*u;y-=520*sin(pi*min(1,u))*.6+60*u;tu-=10*u
        if p==3 and OUT-.2<=t<=OUT+.1:u=max(0,1-(OUT-t)/.2);x-=1750*u**1.4;y-=900*u;tu+=8*u
        q=sin(2*pi*t/1.55)
        return dict(x=x,y=y,turn=tu+.12*noise(t,p,1.7),sy=1+.0045*q,sx=1+.0022*q)
    return f
for p in FT:
    fig(f'near{p}',f'near-{p}',-20,None,1);
    s.fade(lambda t,p=p:round(max([ss(a+.05,a+.45,t)*(1-ss(b-.1,b+.5,t)) for (a,q),(b,_) in zip(ACT,ACT[1:]) if q==p] or [0])*(.74+.24*sin(2*pi*t/1.37+p)),2),.2)
    fig(f't{p}',str(p),10,bird(p),30,at=FT[p])
for g,(P,X,Y,WX) in enumerate((((2,7,8),1400,1754,.62),((1,3,4,5),1040,1764,.5))):
    s.put('walk-shade',X,Y,1,whole=True,pivot=None,z=5,depth=1,name=f'shade{g}',rate=1,f=lambda t,WX=WX:dict(sx=WX,sy=.26));s.pin(0,0)
    s.fade(lambda t,P=P:.6*max([ss(a-.03,a+.1,t)*(1-ss(b-.1,b+.05,t)) for (a,q),(b,_) in zip(ACT,ACT[1:]) if q in P] or [0]),.0667)
# ---- one leaf comes down the creek
def lf(t):
    u=(t-54)/17
    return dict(x=-2300*u+26*sin(2*pi*t/5.3),y=60*u+7*sin(2*pi*t/2.3),turn=-8+12*sin(2*pi*t/9.7)+4*sin(2*pi*t/2.9),sx=.56,sy=.27+.018*sin(2*pi*t/2.3))
s.put('walk-shade',3040,1992,1,whole=True,pivot=None,z=19,depth=1,name='leafshade',rate=4,f=lambda t:(lambda d:dict(x=d['x']-6,y=d['y'],sx=.17,sy=.1))(lf(t)));s.pin(0,0);s.fade(lambda t:.8 if t>53.5 else 0,.2)
s.put('fall-leaf-pale',3040,1972,1,whole=True,pivot=None,z=20,depth=1,name='leaf',rate=8,f=lf);s.pin(0,0);s.fade(lambda t:1 if t>53.5 else 0,.2)
s.black('dusk',lambda t:.04+.03*noise(t,9,7))
s.finish()
fn=R+'out/quiet-thrush-drinks.scene.json';d=json.load(open(fn))
K=[k for k in d['keys'] if not(k['who'][0]=='t' and k['who'][1:].isdigit() and 'show' in k)]
for p in FT:
    last=None
    for q in range(int(L*30)+1):
        v=pose(q/30)==p
        if v!=last:last=v;K+=[dict(t=max(0,round(q/30-.004,4)),who=f't{p}',part=n,show=v,ease='step') for n in((['body','tail']) if p==8 else ['body'])]
# the tail goes up fast and sinks slowly
def tail(t):
    v=0
    for a,h in((7.3,15),(10.4,9),(18.2,8),(25.2,16),(27.3,7)):
        v=max(v,h*ss(a,a+.13,t)*(1-ss(a+.2,a+2.0,t)))
    return v
was=None
for q in range(int(6*12),int(29.4*12)):
    v=round(tail(q/12),2)
    K.append(dict(t=round(q/12,4),who='t8',part='tail',turn=v,ease='linear'))
d['keys']=sorted(K,key=lambda k:k['t']);json.dump(d,open(fn,'w'))
