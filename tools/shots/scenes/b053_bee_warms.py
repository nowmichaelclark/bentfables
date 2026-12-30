"""The script of scenes/quiet-bee-warms.scene.json (B-053, B-054). It writes a draft, out/quiet-bee-warms.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image,ImageFilter
import numpy as np
L=70;s=Quiet('bee-warms',L);s.kind='../out/quiet';RN=random.Random(41);GO=60.0
CAM=[(0,(1330,1130,1.75)),(14,(1360,1130,1.85)),(34,(1340,1110,2.35)),(52,(1350,1110,2.55)),(59,(1360,1090,2.2)),(70,(1420,1080,1.45))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.5*(i-5)))) for i in range(11)]))
PX,PY,K=1500,1130,1.5;BX,BY=1400,1290          # the photo's point PX, PY lies on BX, BY
def moss(nm,z,pts=None,f=None,rate=1):
    s.photo(nm,'moss',(PX,PY),K,x=BX,y=BY,z=z,depth=1,f=f,rate=rate)
    if pts:s.inside(pts)
moss('background',-50)
def blk(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=q[:7]+(1,)+q[8:];s.inside(pts,of=of)
kick=lambda t:spring(t-GO,2.2,1.5)
heat=lambda t:ss(15,52,t)
# her weight on the moss: a soft dark place
for j in range(7):blk(f'under{j}',-20,[(1360+(330-32*j)*cos(2*pi*k/28),1300+(62-6*j)*sin(2*pi*k/28)) for k in range(28)],lambda t:.11*(1-ss(GO,GO+.4,t)))
# the bee. She pumps with her abdomen, more and more, and shivers with the muscles of her wings
BK=.56
SHV=[(18.5,19.6,.3),(23,24.2,.35),(28,29.6,.45),(33.2,35.4,.6),(38.4,41,.75),(43.6,47,.9),(48.6,53.4,1.0),(54.4,GO,1.25)]
shv=lambda t:max(k*ss(a,a+.35,t)*(1-ss(b-.3,b,t)) for a,b,k in SHV) if t<GO else 0
def phase(f):
    """a phase whose speed changes with time"""
    T=[0];dt=.02
    for i in range(int((L+1)/dt)):T.append(T[-1]+f(i*dt)*dt)
    return lambda t:T[min(len(T)-1,int(max(0,t)/dt))]
pump=phase(lambda t:.8+3.2*heat(t));buzz=phase(lambda t:12.3)
wipe=lambda t:max(ss(a,a+.3,t)*(1-ss(b-.3,b,t)) for a,b in((1.2,3.4),(8.5,11.2),(30.4,32.2),(47.2,48.2)))
flw=lambda t:max(0,t-GO)
def bf(t):
    u=flw(t);b=shv(t)*sin(2*pi*buzz(t));step=ss(13.2,13.6,t)-ss(14.4,14.8,t)*.4
    return dict(x=1.5*b-10*step-(2300*u**1.9+120*u),y=1.1*b-(1500*u**1.6+300*u)+5*sin(2*pi*3*t)*(u>0),turn=-1.2*step+(14*min(1,u*3) if u else 0),sy=1+.006*sin(2*pi*pump(t))*(.5+heat(t)),show=t<GO+1.3)
def wing(t):
    if t<GO-.12:return dict(turn=-3+.6*noise(t,3,2.2)+3.2*shv(t)*sin(2*pi*buzz(t)+.6)+3*ss(56,59,t))
    return dict(turn=4 if int(t*30)%2 else -5,scale=(1,(1.0,-.55,.35,-1.0)[int(t*30)%4]))
s.put('photo-bumblebee',1400,1300,BK,whole=True,pivot=None,z=-10,depth=1,name='bee',rate=30,f=bf,parts={
    'abdomen':dict(rate=20,f=lambda t:dict(turn=(1.0+1.9*heat(t))*sin(2*pi*pump(t)),scale=(1+.016*(.4+heat(t))*sin(2*pi*pump(t)),1))),
    'head':dict(rate=20,f=lambda t:1.8*noise(t,7,1.7)+3.6*wipe(t)*sin(2*pi*3.1*t)-2.5*ss(57,58,t)),
    'mid_leg':dict(rate=20,f=lambda t:.7*noise(t,9,1.9)+3.5*wipe(t)*sin(2*pi*3.1*t+.8)+3*(ss(13.2,13.6,t)-ss(14.4,14.8,t))+4*ss(GO,GO+.1,t)),
    'wing':dict(rate=30,f=wing)});s.pin(511,787)
# moss in front of her feet: the same moss of the photo, in small stars that move a little when she moves
E_=open(S0+'dent.py').read();exec(E_[:E_.index('SH=(')])
def many(PP):
    o=[]
    for P in PP:o+=P+[P[0]]
    return o+[P[0] for P in PP[::-1]]
Q=2;im_=Image.open(R+'assets/bg-moss/parts/bg.png').convert('L');tx=lambda X:PX+(X-BX)/K;ty=lambda Y:PY+(Y-BY)/K
# two stars of the moss, their outlines followed by hand in the photo. They stand before her feet and her abdomen
OA=[(20,-107),(24,-88),(26,-66),(31,-58),(31,-44),(38,-39),(58,-48),(86,-67),(62,-41),(70,-36),(100,-46),(68,-30),(52,-14),(42,-6),(35,6),(38,12),(61,21),(38,15),(33,20),(38,46),(40,102),(34,62),(20,42),(10,28),(-10,30),(-19,64),(-16,38),(-44,46),(-78,69),(-46,42),(-36,24),(-14,8),(-62,8),(-38,0),(-46,-10),(-82,-12),(-44,-15),(-10,-16),(-40,-36),(-41,-47),(-78,-69),(-36,-47),(-6,-36),(0,-39),(-1,-54),(8,-64),(16,-102)]
OB=[(48,-56),(22,-44),(46,-37),(20,-32),(4,-10),(46,-4),(26,8),(-4,8),(14,20),(30,46),(50,62),(22,42),(-6,20),(4,66),(-12,30),(-18,18),(-32,30),(-60,48),(-58,34),(-36,14),(-46,8),(-88,-6),(-104,-13),(-58,-14),(-42,-26),(-50,-44),(-58,-64),(-76,-80),(-54,-64),(-32,-44),(-18,-24),(10,-48),(22,-58)]
STARS=[(1152,980,OA),(1671,1265,OB)]
for i,(x,y,n_,k,tn) in enumerate(((1120,1322,1,1.15,8),(1235,1330,0,.95,-24),(1345,1340,1,1.1,60),(1450,1322,0,1.0,14),(1545,1334,1,1.2,-18),(1625,1330,0,1.05,40),(1180,1382,0,1.1,75),(1400,1392,0,1.15,-50),(1530,1396,1,1.2,150),(1290,1402,1,1.2,-100))):
    sx_,sy_,P=STARS[n_];kk=K*k
    f_=(lambda i,tn:lambda t:dict(turn=tn+.8*noise(t,60+i,2.4)+.7*shv(t)*sin(2*pi*buzz(t)+i)+4.5*kick(t)*(1 if i%2 else -1),sy=.86+.05*kick(t)))(i,tn)
    s.paper(f'star{i}-host',x,y,1,-60,1,f_,15);s.fade(0)
    s.photo(f'star{i}','moss',(sx_,sy_),kk,x=x,y=y,z=-7+(y>1360),depth=1,f=f_,rate=15);s.inside([(1440+px*kk,1080+py*kk) for px,py in P],of=f'star{i}-host')
# dew on the points of the moss. It shines when the sun comes, and dries
g=np.asarray(Image.open(R+'assets/bg-moss/parts/bg.png').convert('L').filter(ImageFilter.GaussianBlur(3))).astype(float);W=[]
for y in range(700,1500,10):
    for x in range(700,2300,10):
        w=g[y-22:y+23,x-22:x+23]
        if g[y,x]>=w.max()-.5 and g[y,x]>128:W.append((BX+(x-PX)*K,BY+(y-PY)*K))
RN.shuffle(W);sx=lambda t:mix(-1500,3900,ss(5,31,t)**.85) if t>5 else -1500          # the edge of the sun goes from left to right
arr=lambda x:next((t/4 for t in range(0,280) if sx(t/4)>x),70)
for i,(x,y) in enumerate(W[:130]):
    a=arr(x+.35*(y-1100));q=RN.uniform(3,6.5);dr=a+RN.uniform(9,26);per=RN.uniform(1.4,3.2);ph=RN.uniform(0,6)
    s.paper(f'dew{i}',x,y,1,-4 if y>1330 else -30,1,None,1);s.inside([(x+q*cos(2*pi*k/9),y+q*1.1*sin(2*pi*k/9)) for k in range(9)]);s.fade((lambda a,dr,per,ph:lambda t:(.13+.75*ss(a,a+1.5,t)*(.62+.38*sin(2*pi*t/per+ph)))*(1-ss(dr,dr+5,t)))(a,dr,per,ph),.5)
# shade: soft black sheets whose edge leans, and goes away to the right
N=16
for j in range(N):
    s.paper(f'edge{j}-host',1440,1080,1,-60,1,(lambda j:lambda t:dict(x=sx(t)+j*46+26*noise(t,90,2.3)+18*noise(t,91,1.1)))(j),3);s.fade(0)
    e=random.Random(j//4);wob=[e.uniform(-70,70) for _ in range(15)];P=[(-40-.35*(y-1100)+wob[k],y) for k,y in enumerate(range(-1200,3500,340))]
    blk(f'shade{j}',4,P+[(9000,3500),(9000,-1200)],.040,of=f'edge{j}-host')
s.paper('sun',1440,1080,2.4,6,1);s.fade(lambda t:.09*ss(14,32,t))
s.finish()
