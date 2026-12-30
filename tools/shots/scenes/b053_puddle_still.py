"""The script of scenes/quiet-puddle-still.scene.json (B-053, B-054). It writes a draft, out/quiet-puddle-still.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np
L=74;s=Quiet('puddle-still',L);s.kind='../out/quiet';RN=random.Random(16);HZ=1132
CAM=[(0,(1460,1180,1.12)),(6,(1480,1225,1.18)),(24,(1530,1525,1.75)),(42,(1525,1720,3.1)),(50,(1505,1722,3.9)),(57,(1510,1725,3.7)),(74,(1540,1590,2.0))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.5*(i-5)))) for i in range(11)]))
s.photo('background','ga-road',(1440,1080),1,z=-50,depth=1)
# the puddle in the road
CX,CY,RX,RY=1555,1745,800,272;ph=[RN.uniform(0,6.28) for _ in range(6)]
def edge(a,k=1.0):
    r=1+.10*sin(2*a+ph[0])+.075*sin(3*a+ph[1])+.05*sin(5*a+ph[2])+.028*sin(9*a+ph[3])+.016*sin(17*a+ph[4]);return CX+RX*r*k*cos(a),CY+RY*r*k*sin(a)*(1 if sin(a)>0 else .94)
OUT=[edge(2*pi*i/120) for i in range(120)]
def sheet(nm,z,pts,g):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=q[:7]+(1,)+q[8:];s.inside(pts)
for j in range(8):sheet(f'mud{j}',-45,[edge(2*pi*i/80,1.11-.013*j) for i in range(80)],.085)
def row(y):
    xs=[]
    for (a,b),(c,d) in zip(OUT,OUT[1:]+OUT[:1]):
        if (b>y)!=(d>y):xs.append(a+(c-a)*(y-b)/(d-b))
    return (min(xs),max(xs)) if xs else None
Y0=min(p[1] for p in OUT);Y1=max(p[1] for p in OUT);Y=[Y0+.5]
while Y[-1]<Y1-3:Y.append(min(Y1-1,Y[-1]+6+6*(Y[-1]-Y0)/(Y1-Y0)))
ST=[]
s.photo('mirror-all','ga-road',(1440,HZ),1,x=1440,y=HZ,z=-41,depth=1,f=lambda t:dict(sy=-1));s.inside(OUT)
for i,(a,b) in enumerate(zip(Y,Y[1:])):
    m=(a+b)/2;P=[row(y) for y in(a,m,b)]
    if None in P:continue
    pts=[(P[0][0],a),(P[0][1],a),(P[1][1],m),(P[2][1],b+1.2),(P[2][0],b+1.2),(P[1][0],m)]
    s.photo(f'mirror{i}','ga-road',(1440,HZ),1,x=1440,y=HZ,z=-40,depth=1,f=lambda t:dict(sy=-1));s.inside(pts);ST.append((f'mirror{i}',m))
print('strips',len(ST))
sheet('water-dark',-36,OUT,.16)
# the edge of the water: a thin line of light at the far side
s.paper('rim',1440,1080,2.4,-35,1);F=[edge(pi+pi*i/60,1.0) for i in range(4,57)];s.inside(F+[(x,y+3.2) for x,y in F[::-1]]);s.fade(.34)
# stones that stand in the water at its edge, each one with its image
for i,(a,k,w) in enumerate(((3.55,.965,74),(3.72,.95,40),(4.35,.97,34),(5.35,.965,52),(5.52,.95,30),(5.9,.95,66),(.62,.93,96),(.80,.945,54),(2.25,.95,84),(2.45,.93,44))):
    x,y=edge(a,k);h=w*(.42+.1*(i%3));bm=mask('rock-mossy');f=w/h*(bm[3]-bm[1])/(bm[2]-bm[0])
    s.put('rock-mossy',x,y,h,z=-12 if a<3 else -33,depth=1,name=f'stone{i}',flip=i%2>0,rate=1,f=(lambda f:lambda t:dict(sx=f))(f))
    s.put('rock-mossy',x,y-2,h,z=-37,depth=1,name=f'stone-mirror{i}',flip=i%2>0,rate=1,f=(lambda f:lambda t:dict(sx=f,sy=-.9))(f));s.inside(OUT);s.fade(.8)
# the leaf, and its image, which comes up from below to meet it
LX,LY,TL=1500,1712,50.0
S0=S0+'';src=open(S0+'reef.py').read();exec(src[src.index('def trace('):src.index('def parts(')])
im=Image.open(R+'assets/leaf-hawthorn/parts/body.png').convert('RGBA');r0=json.load(open(R+'assets/leaf-hawthorn/leaf-hawthorn.rig.json'))['parts'][0]
def way(t):
    u=max(0,min(1,(t-42.6)/(TL-42.6)));h=930*(1-u);w=sin(1.75*(t-TL));air=min(1,max(0,(TL-t))/1.0);return LX+165*w*air*(.55+.45*min(1,h/420)),h
def fly(t,sg):
    x,h=way(t);air=min(1,max(0,TL-t)/.6);w=sin(1.75*(t-TL));q=max(0,t-TL)
    return dict(x=x-LX+(7*sin(q*.5)+1.5*q if q else 0),y=-sg*h+(2.2*sin(q*2.6)*2.718**(-q*.25) if q else 0),turn=sg*(24+42*cos(1.75*(t-TL))*air)+3.5*q*.6,sy=sg*mix(.50,.46+.42*abs(sin(1.9*(t-TL))),air),show=t>=42.6 and (sg>0 or t<TL+.10))
b=mask('leaf-hawthorn');HH=62*(b[3]-b[1])/max(b[2]-b[0],b[3]-b[1])
s.put('leaf-hawthorn',LX,LY,HH,pivot='mid',z=-10,depth=1,name='leaf',rate=15,f=lambda t:fly(t,1))
s.put('leaf-hawthorn',LX,LY+5,HH,pivot='mid',z=-38,depth=1,name='leaf-mirror',rate=15,f=lambda t:fly(t,-1));s.inside(OUT);s.fade(lambda t:.85)
OL=[((x-im.width/2)*HH/(b[3]-b[1]),(y-im.height/2)*HH/(b[3]-b[1])) for x,y in trace(im,6,90)]
for nm,sg,z,g in(('leaf',1,-9,lambda t:.52),('leaf-mirror',-1,-37,lambda t:.50*(1-ss(190,235,way(t)[1])))):
    s.paper(nm+'-host',LX,LY+(5 if sg<0 else 0),1,-60,1,(lambda sg:lambda t:fly(t,sg))(sg),15);s.fade(0)
    s.black(nm+'-dark',g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=q[:7]+(1,)+q[8:];s.inside([(1440+x,1080+y) for x,y in OL],of=nm+'-host')
# light: a grey day that opens
s.black('grey',lambda t:.30*(1-ss(16,36,t)),z=8);s.paper('sun',1440,1080,2.4,9,1);s.fade(lambda t:.06*ss(20,38,t))
s.finish()
fn=R+'out/quiet-puddle-still.scene.json';d=json.load(open(fn))
def key(t,who,ease='linear',**k):
    if t<=L:d['keys'].append(dict(t=round(max(0,t),3),who=who,**k,ease=ease))
def amp(t):return 15*(1-ss(9,19,t))+15*(1-ss(11,34,t))*.55
from math import exp
for nm,y in ST:
    dep=.55+.75*(y-Y0)/(Y1-Y0);t=0.0;last=None
    while t<=L:
        a=amp(t);q=t-TL;v=dep*a*(sin(y*.115-t*5.2)+.6*sin(y*.21+t*6.7+1)+.35*sin(y*.052-t*2.1))
        if q>0:
            r=q*150;dy=abs(y-LY)/.36;w=exp(-((dy-r)/150)**2)+.45*exp(-((dy-r*.55)/120)**2);v+=19*dep*exp(-q*.24)*w*sin(dy*.055-q*6.5)
        v=round(v,1)
        if abs(v)<.35:v=0
        if last!=v or t==0:
            if last==0 and t>0:key(t-.2,nm,move=[0,0])
            key(t,nm,move=[v,round(v*.12,1)])
        last=v;t+=.2
# rings of the rain, a real ripple, clipped to the water. Fewer and fewer
rp='../assets/water-ripple/water-ripple.rig.json';rb=json.load(open(R+'assets/water-ripple/water-ripple.rig.json'))['parts'][0];W=mask('water-ripple');pin=[(W[0]+W[2])/2,(W[1]+W[3])/2];Wd=W[2]-W[0]
N=22;free=[0]*N
for i in range(N):d['cast'].append(dict(name=f'ring{i}',rig=rp,at=[0,0],scale=1,z=-34,pin=pin,inside=dict(points=[[round(x),round(y)] for x,y in OUT])));key(0,f'ring{i}','step',fade=0)
t=.1
while t<27:
    a=RN.uniform(0,6.28);r=RN.random()**.5*.93;x,y=CX+RX*r*cos(a),CY+RY*r*sin(a);i=min(range(N),key=lambda i:free[i]);k=RN.uniform(.75,1.25)*(.7+.6*(y-Y0)/(Y1-Y0))
    if free[i]<t:
        w=f'ring{i}';D=1.15;free[i]=t+D+.02;f=.72;key(t,w,'step',move=[round(x),round(y)]);key(t,w,'step',scale=[round(16*k/Wd,4),round(9*k/Wd,4)]);key(t+D,w,scale=[round(210*k/Wd,4),round(120*k/Wd,4)]);key(t,w,'step',fade=f);key(t+D,w,fade=0)
    t+=mix(.055,1.9,ss(7,26,t)**1.6)*RN.uniform(.5,1.5)
for j,(dt,sz,f) in enumerate(((0,560,.5),(.45,470,.36),(1.0,400,.26))):
    w=f'big{j}';d['cast'].append(dict(name=w,rig=rp,at=[LX,LY],scale=1,z=-34,pin=pin,inside=dict(points=[[round(x),round(y)] for x,y in OUT])));T=TL+dt;key(0,w,'step',fade=0);key(T,w,'step',fade=f);key(T+5,w,fade=0);key(T,w,'step',scale=[round(34/Wd,4),round(19/Wd,4)]);key(T+5,w,scale=[round(sz*1.5/Wd,4),round(sz*.62/Wd,4)])
# rain in the air
for i in range(90):
    w=f'rain{i}';far=i%3>0;ln=RN.uniform(80,130) if far else RN.uniform(150,230);dur=RN.uniform(.42,.55) if far else RN.uniform(.30,.38);d['cast'].append(dict(name=w,rig='../assets/rain-drop/rain-drop.rig.json',at=[0,0],scale=[.034 if far else .05,round(ln/280,3)],z=-9 if far else 5,pin=[46,140]))
    e=RN.uniform(5,20);a=RN.uniform(.28,.42);t=RN.uniform(0,.5);key(0,w,'step',fade=a);key(e-1.5,w,fade=round(a*.8,2));key(e,w,fade=0);key(0,w,'step',move=[0,-400])
    while t<e:x=RN.uniform(-60,2940);key(t,w,'step',move=[round(x),-160]);key(t+dur,w,move=[round(x-60),RN.randint(1500,2240)]);t+=dur+RN.uniform(.02,.25)
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))
from collections import Counter
