"""The script of scenes/quiet-wren-busy.scene.json (B-053, B-054). It writes a draft, out/quiet-wren-busy.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json;sys.argv=sys.argv[:1]
from quiet import *
L=47.5;s=Quiet('wren-busy',L);s.kind='../out/quiet'
s.cam=lambda t:(mix(1440,1470,ss(0,L,t)),mix(1080,1070,ss(0,L,t)),mix(1.02,1.07,ss(0,L,t)))
sp=lambda x,y:((x-190)*1.55,(y-90)*1.55)
def fig(nm,which,z,f=None,rate=1,at=(1440,1080)):
    s.put('wren-'+which,*at,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate);s.pin(*at)
fig('background','place',-50)
# ---- what it does: (time, photo). None: it is not there
ACT=[(4.1,6),(4.55,3),(4.9,6),(5.35,2),(8.9,4),(9.25,5),(9.7,12),(13.2,10),(14.05,6),(14.3,10),(16.1,17),(16.45,1),(19.3,16),(20.9,11),(22.4,None),
     (28.7,17),(29.3,10),(29.75,16),(30.0,1),(33.9,6),(34.2,3),(34.45,6),(34.9,3),(38.3,2),(38.75,5),(39.2,11),(40.75,17),(41.05,1),(42.1,None)]
ACT=[(round(t*30)/30,p) for t,p in ACT]
def pose(t):
    p=None
    for a,q in ACT:
        if t+1e-6>=a:p=q
    return p
CH=[a for a,_ in ACT]
since=lambda t:min([t-a for a in CH if a<=t+1e-6] or [9])
# a wren bobs: a quick dip on its legs, by no beat
BOB=[4.75,6.2,6.55,7.9,10.6,11.9,12.15,15.2,17.3,17.65,18.6,21.5,21.8,31.0,31.35,32.9,35.8,36.2,37.4,40.1,40.35,41.3]
def dip(t):
    v=sum(sin(pi*(t-a)/.2) for a in BOB if a<t<a+.2)
    q=since(t);return v+(.7*2.718**(-q*16) if q<.4 else 0)
IN1,OUT1,IN2,OUT2=4.1,22.4,28.7,42.1
def way(t):
    """it comes and goes in a few frames"""
    for a,x,y in((IN1,-1500,260),(IN2,1500,120)):
        if a-.2<=t<a+.17:u=min(1,1-(t-a)/.17);return x*u,-y*sin(pi*u)*.8-40*u
    for a,x,y in((OUT1,1700,520),(OUT2,-1700,700)):
        if a-.17<=t<a+.2:u=min(1,1-(a-t)/.17);return x*u**1.5,-y*u
    return 0,0
FT=sp(1220,1030)
def bird(t):
    d=dip(t);x,y=way(t);b=.004*sin(2*pi*t/.95)
    return dict(x=x,y=y+9*d,sy=1-.026*d+b,sx=1+.010*d+b*.5,turn=-.5*d)
for p in(1,2,3,4,5,6,10,11,12,16,17):fig(f'w{p}',str(p),10,bird,30,at=FT)
s.put('walk-shade',FT[0],FT[1]+6,1,whole=True,pivot=None,z=5,depth=1,name='shade',rate=6,f=lambda t:dict(sx=.62,sy=.34));s.pin(0,0)
s.fade(lambda t:.55 if pose(t) and since(t) >-1 and way(t)==(0,0) else 0,.0667)
# ---- the dead leaf behind it rocks when it comes and when it goes
HIT=[(IN1+.15,2.2),(OUT1-.1,4.6),(IN2+.15,1.6),(OUT2-.1,3.4),(13.3,1.0),(34.9,.9)]
rock=lambda t,o=0:sum(k*2.718**(-(t-a)*.95)*sin(2*pi*1.55*(t-a)+o) for a,k in HIT if t>a)
LF=sp(1440,738)
fig('leaf','leaf',-20,lambda t:dict(turn=2.4*rock(t),sx=1.015,sy=1.015+.012*rock(t,1)),15,at=LF)
ST=sp(1700,1480)
fig('stem','stem',30,lambda t:dict(turn=.16*rock(t,.6)+.05*noise(t,3,2.4)),12,at=ST)
# ---- one leaf comes down in the empty time
def fall(t):
    u=max(0,min(1,(t-23.9)/4.2))
    return dict(x=-560*u+170*sin(2.6*t),y=2750*u,turn=-60*sin(2.1*t)-110*u,sx=.46,sy=.46*(.45+.55*abs(sin(2.5*t))))
s.put('fall-leaf-pale',1330,-160,1,whole=True,pivot=None,z=20,depth=1,name='fall',rate=15,f=fall);s.pin(0,0);s.fade(lambda t:1 if 23.85<t<28.2 else 0,.05)
# ---- a cloud goes over
s.black('dusk',lambda t:.05+.09*ss(18,26,t)*(1-ss(31,38,t))+.03*noise(t,9,6))
s.finish()
fn=R+'out/quiet-wren-busy.scene.json';d=json.load(open(fn))
SW={f'w{p}':(lambda t,p=p:pose(t)==p) for p in(1,2,3,4,5,6,10,11,12,16,17)}
K=[k for k in d['keys'] if not(k['who'] in SW and 'show' in k)]
for w,g in SW.items():
    last=None
    for q in range(int(L*30)+1):
        v=bool(g(q/30))
        if v!=last:last=v;K.append(dict(t=max(0,round(q/30-.004,4)),who=w,part='body',show=v,ease='step'))
d['keys']=sorted(K,key=lambda k:k['t']);json.dump(d,open(fn,'w'))
