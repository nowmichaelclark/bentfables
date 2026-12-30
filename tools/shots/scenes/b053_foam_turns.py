"""The script of scenes/quiet-foam-turns.scene.json (B-053, B-054). It writes a draft, out/quiet-foam-turns.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=66;s=Quiet('foam-turns',L);s.kind='../out/quiet';RN=random.Random(8);LF=dict(Q=json.load(open(S0+'leafx.json'))['X'])
s.cam=lambda t:(mix(1400,1320,ss(6,56,t)),mix(1090,1160,ss(6,56,t)),mix(1.03,1.34,ss(8,60,t)))
# the ground of the creek, dark, under the water
s.photo('ground','pebbles',(1440,1080),1.35,x=1500,y=1080,z=-50,depth=.94)
s.black('water',.80,z=-48)
def turn0(nm,rig,x,y,k,at,z,flip=False):
    s.put(rig,x,y,k,whole=True,pivot=None,z=z,depth=1,name=nm,flip=flip);s.pin(*at)
T=12;KEYS=[]
def swirl(nm,rig,X,Y,k,at,R,n,w0,w1,core,wind,z,op,flip=False,sign=1):
    """n rings. Each turns at its own speed: the inner ones faster. Two copies take turns, so that the foam never tears.
    w0, w1: degrees a second outside and inside. wind: how much more it is wound up at the end"""
    from math import log
    r=lambda i:R if i>=n else R*core*(-log(1-i/n*(1-2.718**(-(1/core)**2))))**.5      # each ring is one equal step of speed
    for i in range(-1,n):
        ri,ro=r(max(0,i)),r(min(n,i+2));e=1-(i+.5)/n
        c=lambda q,d:[(X+q*cos(d*2*pi*j/44),Y+q*sin(d*2*pi*j/44)) for j in range(45)]
        P=c(ro,1)+(c(ri,-1) if i>0 else [])
        a=f'{nm}{i+1}';turn0(a,rig,X,Y,k,at,z,flip);s.inside(P);s.fade(op)
        for t in range(0,L+1,11):          # one slow turn; the inside goes ahead, so the spiral winds up
            KEYS.append(dict(t=t,who=a,turn=round(sign*(w0*t+e*mix(-16,wind,t/L)),2),ease='linear' if t else 'step'))
CX,CY=1300,1180
swirl('big','foam-swirl-2',CX,CY,2.35,(941,820),1750,20,2.9,0,.45,20,-20,.72)
# thin foam between them drifts
for i,(x,y,k,a,v,fl) in enumerate(((300,250,1.5,20,9,False),(2650,1900,1.7,200,-8,True),(150,2000,1.4,100,7,True))):
    s.put('foam-field',x,y,k,whole=True,pivot=None,z=-24,depth=1,name=f'thin{i}',flip=fl,rate=.5,f=(lambda a,v:lambda t:dict(x=v*(t-L/2),y=5*sin(t/9+a),turn=a+.35*v/9*t*3))(a,v));s.pin(800,900);s.fade(.20)
# a leaf: the water takes it round and in
wr=lambda m:2.9+1.03*2.718**(-(m/.42)**2)
LP=[];an=-150.;DT=.1
for i in range(int(L/DT)+3):
    t=i*DT;R_=mix(1500,95,ss(0,60,t)**.9 if t>0 else 0);an+=wr(R_/1750)*DT*1.05;LP.append((CX+R_*cos(an*pi/180),CY+R_*.97*sin(an*pi/180),an))
def lp(t,k):i=t/DT;a=min(len(LP)-2,int(i));return LP[a][k]*(1-i+a)+LP[a+1][k]*(i-a)
WC=(1650,668)
def leaf(dx,dy):return lambda t:dict(x=lp(t,0)+dx,y=lp(t,1)+dy,turn=lp(t,2)*1.12+9*noise(t,3,3.3),sx=1+.02*noise(t,4,2),sy=1+.02*noise(t,5,2.3))
def host(nm,f):s.photo(nm,'leaves-ground',WC,1.25,x=0,y=0,z=-60,depth=1,f=f,rate=4);s.fade(0)
for i,(dx,dy,g) in enumerate(((10,14,.42),(24,32,.28))):
    host(f'shade{i}-h',leaf(dx,dy));s.black(f'shade{i}',g,z=-12);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(LF['Q'],of=f'shade{i}-h')
host('leaf-h',leaf(0,0));s.photo('leaf','leaves-ground',WC,1.25,x=0,y=0,z=-10,depth=1,f=leaf(0,0),rate=4);s.inside(LF['Q'],of='leaf-h')
s.black('leaf-dark',.10,z=-9);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(LF['Q'],of='leaf-h')
s.finish()
fn=R+'out/quiet-foam-turns.scene.json';d=json.load(open(fn));d['keys']=sorted(d['keys']+KEYS,key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))
