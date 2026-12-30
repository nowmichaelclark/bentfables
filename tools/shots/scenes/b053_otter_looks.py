"""The script of scenes/quiet-otter-looks.scene.json (B-053, B-054). It writes a draft, out/quiet-otter-looks.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json;sys.argv=sys.argv[:1]
from quiet import *
L=54;s=Quiet('otter-looks',L);s.kind='../out/quiet'
s.cam=lambda t:(mix(1440,1290,ss(8,36,t)),mix(1080,1040,ss(8,36,t)),mix(1.0,1.27,ss(8,36,t)))
def key(t,P):
    if t<=P[0][0]:return P[0][1]
    for (a,p),(b,q) in zip(P,P[1:]):
        if t<=b:return mix(p,q,ss(a,b,t))
    return P[-1][1]
def fig(nm,which,z,f=None,rate=6,at=(1440,1080),parts={}):
    s.put(which,*at,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate,parts=parts);s.pin(*at)
fig('background','otter-water',-50,lambda t:dict(sx=1.03,sy=1.03),1)
COME=13.5;UP=17.6;SEE=21.0;DOWN=39.2;SHUT=41.6
stir=lambda t:ss(COME,UP,t)*(1-.55*ss(SEE,SEE+6,t))+.75*ss(DOWN,SHUT,t)*(1-ss(SHUT,SHUT+8,t))-.45*ss(DOWN,SHUT,t)*1
def band(i):
    far=i/21;am=1.2+6.5*far
    return dict(rate=5,f=lambda t:dict(x=am*2.6*noise(t,i,2.6)+am*sin(2*pi*(t/4.6-i*.17)),y=am*(1+1.1*max(0,stir(t)))*sin(2*pi*(t/3.4-i*.21))))
fig('bands','otter-bands',-45,parts={f'b{i}':band(i) for i in range(22)})
# ---- first light on the near water: the photo's own bands drift, and come and go
only=lambda k:{f'l{i}':(lambda t,v=i==k:dict(show=v)) for i in range(6)}
for k in range(6):
    fig(f'light{k}','otter-light',-40+k,lambda t,k=k:dict(x=(10+12*k)*sin(2*pi*t/(9+k)+k),y=(2.5+3.2*k)*sin(2*pi*(t/3.6-k*.3)),sx=1.05),5,at=(1440,1115+190*k),parts=only(k))
    s.fade(lambda t,k=k:(.36+.13*ss(0,50,t))*(.8+.04*k)*(1+.35*sin(2*pi*(t/3.6-k*.3))+.3*noise(t,30+k,2.2)),.4)
# ---- the ripples
C=(1444,1358);O=(870,952)
def ring(nm,t0,life,k,r0,r1,z=-20):
    g=lambda t:min(1,max(0,(t-t0)/life))
    fig(nm,'otter-rings',z,lambda t:dict(x=O[0]-C[0]+30*g(t),y=O[1]-C[1]+6,sx=mix(r0,r1,g(t)**.8),sy=mix(r0*.8,r1*.62,g(t)**.8)),8,at=C)
    s.fade(lambda t:k*ss(t0,t0+.9,t)*(1-ss(t0+life*.45,t0+life,t)),.3)
for j,(t0,l,k,a,b) in enumerate(((COME,6.5,.55,.10,.62),(15.4,7,.7,.12,.85),(UP,9,.85,.16,1.1),(19.4,10,.6,.2,1.2),(24.5,10,.38,.22,1.1),(31,10,.36,.22,1.1),(DOWN+.4,8,.7,.18,1.0),(SHUT-.5,9,.9,.10,1.1),(SHUT+1.0,9.5,.6,.10,1.0))):ring(f'ring{j}',t0,l,k,a,b)
# ---- the otter
bob=lambda t:3.4*sin(2*pi*t/3.1)+1.6*sin(2*pi*t/5.3)
HY=lambda t:key(t,[(UP,250),(18.6,120),(19.2,128),(SEE-.3,0),(27,0),(28.2,10),(33.5,4),(DOWN,0),(39.9,34),(SHUT,262)])
HX=lambda t:5*sin(2*pi*t/7.7)+key(t,[(UP,-10),(30,10),(DOWN,14)])
tilt=lambda t:key(t,[(UP,0),(25.2,0),(25.9,2.0),(29.6,2.0),(30.4,-1.2),(35.6,-1.2),(36.4,0),(L,0)])
LINE=[(480,-200),(1560,-200),(1560,905),(1330,905),(1240,915),(1180,938),(1090,955),(980,958),(860,962),(740,958),(660,950),(480,945)]
PH=(860,1100)
def hd(t):return dict(x=HX(t),y=HY(t)+bob(t),turn=tilt(t))
NO=[(21.8,.7),(26.4,.5),(30.9,.8),(34.2,.5),(37.6,.6)]
nose=lambda t:next((1+int((t-a)*8)%2 for a,h in NO if a<=t<a+h),0)
for i in range(3):fig(f'head{i}',f'otter-head-{i}',10,hd,12,at=PH);s.inside(LINE,of='background')
fig('lids','otter-lids',12,hd,12,at=PH);s.inside(LINE,of='background')
fig('mirror','otter-mirror',4,lambda t:dict(x=HX(t)+5*sin(2*pi*t/1.9),y=-.75*HY(t)-bob(t),sx=1+.02*sin(2*pi*t/2.3)),12,at=(870,1080))
s.inside([(480,962),(740,972),(980,972),(1240,950),(1240,1300),(480,1300)],of='background');s.fade(lambda t:.85*(1-ss(10,170,HY(t))),.2)
fig('lines','otter-lines',14,lambda t:dict(x=7*sin(2*pi*t/5.1),y=.5*bob(t),sx=1+.03*sin(2*pi*t/4.1)),6,at=(900,960));s.fade(lambda t:(.65+.3*sin(2*pi*t/2.7))*ss(18.4,21.5,t)*(1-ss(DOWN+.8,SHUT+2,t)),.3)
# ---- one leaf on the water
def lf(t):
    p=mix(0,1,min(1,t/L));w=max(0,stir(t))
    return dict(x=880*p+18*sin(2*pi*t/8.3),y=-14*p+(4+10*w)*sin(2*pi*t/3.4),turn=22*sin(2*pi*t/21)+26*p+(2+4*w)*sin(2*pi*t/3.4),sx=.85,sy=.36+.035*sin(2*pi*t/3.4))
s.put('mephitis-leaf-1',1080,1690,1,whole=True,pivot=None,z=20,depth=1,name='leaf',rate=8,f=lf);s.pin(1527,964)
s.put('walk-shade',1092,1722,.24,whole=True,pivot=None,z=19,depth=1,name='leafshade',rate=4,f=lambda t:(lambda d:dict(x=d['x'],y=d['y'],sy=.5))(lf(t)));s.pin(0,0);s.fade(.8)
s.black('dark',lambda t:.10*(1-ss(0,40,t)))
s.finish()
fn=R+'out/quiet-otter-looks.scene.json';d=json.load(open(fn))
BL=[(23.4,.12),(28.6,.5),(32.4,.12),(36.9,.14)]
SW={**{f'head{i}':(lambda t,i=i:UP<=t<SHUT and nose(t)==i) for i in range(3)},'lids':lambda t:any(a<=t<a+h for a,h in BL),'mirror':lambda t:UP<=t<SHUT}
K=[k for k in d['keys'] if not(k['who'] in SW and 'show' in k)]
for w,g in SW.items():
    last=None
    for q in range(L*30+1):
        v=bool(g(q/30))
        if v!=last:last=v;K.append(dict(t=max(0,round(q/30-.004,4)),who=w,part='body',show=v,ease='step'))
d['keys']=sorted(K,key=lambda k:k['t']);json.dump(d,open(fn,'w'))
