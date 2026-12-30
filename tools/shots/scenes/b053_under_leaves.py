"""The script of scenes/quiet-under-leaves.scene.json (B-053, B-054). It writes a draft, out/quiet-under-leaves.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=66;s=Quiet('under-leaves',L);s.kind='../out/quiet';RN=random.Random(11);LF=json.load(open(S0+'leaves.json'))
# where the small animal is under the leaves (photo pixels), and when. Nobody sees it
WAY=[(0,600,1045),(4.0,600,1045),(4.35,750,1030),(4.6,868,1015),(4.95,1000,1060),(12,1000,1060),(12.45,1115,970),(32.4,1115,970),(32.65,1212,1035),(32.9,1300,1025),(33.12,1385,960),(33.35,1475,995),(51.4,1475,995),(51.65,1555,1080),(51.95,1650,1010),(52.3,1745,1070),(57.4,1745,1070),(57.7,1855,1000),(58.1,2050,960),(62.0,2050,960),(62.4,1860,1000),(L,1860,1000)]
def at(t):
    for (a,*p),(b,*q) in zip(WAY,WAY[1:]):
        if t<=b:u=ss(a,b,t);return mix(p[0],q[0],u),mix(p[1],q[1],u)
    return WAY[-1][1:]
# while it stops it looks for food: short pushes. (time, strength)
NOSE=[(7.4,.9),(7.75,.7),(8.2,.8),(14.3,.9),(14.65,.6),(31.0,.6),(35.6,.8),(35.95,1),(36.4,.6),(39.6,.6),(54.6,.9),(54.95,.7),(55.4,.9),(63.4,.8),(63.75,.6),(64.8,.7)]
push=lambda t:sum(k*max(0,1-abs(t-a)/.17) for a,k in NOSE)
# leaf: the point that stays (its stem), how far it can lift, its turn when it lifts, and how it lies after that
J=dict(C=(815,1020,1,-5,-3.5,3,4),D=(880,1062,1,7,4,-2,1),O=(1002,1000,.8,4,-2,2,3),A=(1168,942,1.1,-7,-2.4,3,2),B=(1115,908,.35,3,1,0,-1),P=(1224,998,1,6,3.5,3,-2),Q=(1312,993,.8,-5,-3,2,2),J=(1415,955,.7,6,3,3,0),R=(1455,947,1,-4,3,2,-3),U=(1313,1140,.4,-3,-1,0,2),F=(1602,1085,1.1,7,4,-3,3),M=(1657,975,.9,-8,-5,2,2),G=(1787,1024,1.1,5,-3,-3,2),T=(1897,975,1,-6,3,2,-2),H=(1512,808,.2,2,0,0,0),I=(1857,862,.35,3,1,1,0))
Z=dict(H=0,I=1,O=2,C=3,Q=4,U=5,P=6,B=7,D=8,A=9,R=10,J=11,T=12,M=13,G=14,F=15)
def life(n):
    P=LF[n];cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P);jx,jy,amt,tn,rest,rx,ry=J[n]
    T=[i/30 for i in range(L*30+1)];v=0;h=0;H=[];K=[];best=0
    for t in T:
        x,y=at(t);d=((x-cx)**2+((y-cy)*1.15)**2)**.5;near=max(0,1-(d/125)**2);sp=((at(t+.03)[0]-at(t-.03)[0])**2+(at(t+.03)[1]-at(t-.03)[1])**2)**.5/.06
        want=near*(.10+.90*min(1,sp/120)+.42*push(t))*amt
        # it goes up fast, it falls with weight and stops with a very small bounce
        for _ in range(2):v+=((want-h)*(520 if want>h else 260)-v*(30 if want>h else 23))/60;h+=v/60
        best=max(best,min(1,max(0,h)/.6));H.append(max(-.04,h));K.append(best)
    return H,K
LIFE={n:life(n) for n in J}
look=lambda A,t:A[min(len(A)-1,max(0,int(t*30+.5)))]
def pose(n,g=1,ox=0,oy=0):
    jx,jy,amt,tn,rest,rx,ry=J[n]
    def f(t):
        h,b=look(LIFE[n][0],t),look(LIFE[n][1],t)*0+look(LIFE[n][1],t)
        return dict(x=.35*rx*b+ox*(h*1.0+.05*b),y=.35*ry*b-4*h*(g==1)+oy*(h+.05*b),turn=2.1*tn*h+.35*rest*b*amt,sx=1+.12*h*(1 if ord(n)%2 else -.6),sy=1+.12*h*(-.6 if ord(n)%2 else 1))
    return f
CAM=[(0,(985,1000,4.8)),(21.8,(985,1000,4.8)),(29.6,(1320,1005,4.8)),(41,(1320,1005,4.8)),(48.8,(1655,1025,4.8)),(L,(1655,1025,4.8))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/17 for c in zip(*[cm(max(0,min(L,t+.1*(i-8)))) for i in range(17)]))
P0=lambda nm,z,f=None,rate=1,at=(1440,1080):s.photo(nm,'leaves-ground',at,1,x=at[0],y=at[1],z=z,depth=1,f=f,rate=rate)
P0('background',-50)
def sheet(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(pts,of=of)
def leaf(n,z,f,shade,j,rate=15):
    """one leaf of the photo: its shadow, itself, its tone"""
    for i,(ox,oy,g) in enumerate(((7,11,.24),(15,24,.20),(24,38,.14))):
        P0(f'{n}-low{i}',-60,shade(ox,oy),rate,j);s.fade(0);sheet(f'{n}-shade{i}',z,LF[n],g,f'{n}-low{i}')
    P0(f'{n}-host',-60,f,rate,j);s.fade(0);P0(f'{n}-leaf',z+1,f,rate,j);s.inside(LF[n],of=f'{n}-host')
from PIL import Image
import numpy as np
_g=np.asarray(Image.open(R+'assets/bg-leaves-ground/parts/bg.png').convert('L')).astype(float);_c=np.pad(_g.cumsum(0).cumsum(1),((1,0),(1,0)))
def under(P):
    # what lies under a leaf: a dark place of the same photo, grass and old leaves
    x0,y0=[min(p[i] for p in P) for i in(0,1)];x1,y1=[max(p[i] for p in P) for i in(0,1)];w,h=x1-x0,y1-y0
    return min((abs(-82+(_c[Y+h,X+w]-_c[Y,X+w]-_c[Y+h,X]+_c[Y,X])/(w*h)),X-x0,Y-y0) for X in range(20,2860-w,16) for Y in range(20,2140-h,16))[1:]
for n in Z:
    z=-45+3*Z[n];dx,dy=under(LF[n]);s.photo(f'{n}-under','leaves-ground',(1440+dx,1080+dy),1,z=-49,depth=1);s.inside(LF[n]);GP=lambda t,n=n:min(1,max(0,look(LIFE[n][0],t))*5);s.fade(GP,.1);sheet(f'{n}-gap',-48,LF[n],lambda t,GP=GP:.38*GP(t)+.10*(look(LIFE[n][1],t)>.5)*(1-GP(t)));s.of_last(fade=(lambda t,n=n,GP=GP:.26*GP(t)+.10*look(LIFE[n][1],t)*(1-GP(t)),.1))
    leaf(n,z,pose(n),lambda ox,oy,n=n:pose(n,0,ox,oy),J[n][:2])
    sheet(f'{n}-tone',z+2,LF[n],lambda t,n=n:.17*max(0,look(LIFE[n][0],t)),f'{n}-host')
# the stems of three leaves stand up: they tremble in the air while all waits, and they go with their leaf
STEM=dict(O=(976,906,0,[(361,168,14),(328,205,13),(300,250,10),(268,310,9),(238,370,9),(205,435,9),(180,500,9),(164,575,8)]),
P=(1193,881,530,[(824,160,10),(818,210,9),(795,265,8),(772,330,7),(757,400,7),(742,470,7),(728,550,8),(712,610,9),(690,682,8)]),
M=(1629,882,988,[(1350,150,14),(1344,200,12),(1328,265,10),(1303,330,9),(1270,400,9),(1235,455,9),(1200,510,9),(1165,560,9)]))
def band(n,wide):
    x0,y0,off,Q_=STEM[n];C_=[(x0+(a-off)/6-.5,y0+b/6-.5,w/6+wide) for a,b,w in Q_];l,r_=[],[]
    for i,(x,y,w) in enumerate(C_):
        a,b=C_[max(0,i-1)],C_[min(len(C_)-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];q=(dx*dx+dy*dy)**.5;l.append((x-dy/q*w,y+dx/q*w));r_.append((x+dy/q*w,y-dx/q*w))
    return l+r_[::-1]
for i,n in enumerate(STEM):
    jx,jy=J[n][:2];sh=(-12,-6)
    s.photo(f'stem{n}-bg','leaves-ground',(1440+sh[0],1080+sh[1]),1,z=3,depth=1);s.inside(band(n,1.6))
    def st(t,n=n,i=i):
        b=pose(n)(t);e=max(0,.45+.75*noise(t,200+i,2.3))+.5*gust(t,[(15,18,22,.8),(42,45,49,.7)])
        b['turn']+=e*(2.6*sin(2*pi*1.9*t+i)+1.7*sin(2*pi*3.1*t+2*i))+2.2*noise(t,210+i,1.6);b['sx']=b['sy']=1;return b
    for k,(ox,oy,g) in enumerate(((4,6,.20),(8,12,.14))):
        f=lambda t,ox=ox,oy=oy,st=st:(lambda b:dict(b,x=b['x']+ox,y=b['y']+oy))(st(t));P0(f'stem{n}-low{k}',-60,f,10,(jx,jy));s.fade(0);sheet(f'stem{n}-shade{k}',4,band(n,.3),g,f'stem{n}-low{k}')
    P0(f'stem{n}-host',-60,st,20,(jx,jy));s.fade(0);P0(f'stem{n}',5,st,20,(jx,jy));s.inside(band(n,.2),of=f'stem{n}-host')
# a leaf comes down, and it lies there after that
LX,LY,T0,T1=1190,1035,17.0,20.2;WC=(1887,692)
def fall(ox=0,oy=0,sh=0):
    def f(t):
        u=max(0,min(1,(t-T0)/(T1-T0)));hi=(1-u)**1.25;w=sin(2*pi*(t-T0)/1.55)*min(1,hi*2.2);hp,bp=look(LIFE['P'][0],t),look(LIFE['P'][1],t);hq=look(LIFE['Q'][0],t)
        x=330*hi*hi+120*w*hi**.5+7*bp+3*hq;y=-520*hi-3*(hp+hq);k=1+1.5*hi
        if sh:k=1+.35*hi;y+=300*hi;x+=60*hi
        k*=1+.05*max(hp,hq);z=1-.45*abs(sin(2*pi*(t-T0)/1.55+.5))*min(1,hi*3)
        return dict(x=x+ox*(1+.8*max(hp,hq)),y=y+oy*(1+.8*max(hp,hq)),turn=35-150*hi+22*w+5*hp-4*hq+6*bp,sx=k*z*(1+.10*exp_(t)),sy=k*(1-.06*exp_(t)))
    return f
def exp_(t):return 0 if t<T1 else 2.718**(-(t-T1)*3.2)*cos((t-T1)*9)      # it rocks a little when it lands
def low(nm,z,f,g):
    s.photo(nm+'-low','leaves-ground',WC,1,x=LX,y=LY,z=-60,depth=1,f=f,rate=15);s.fade(0);sheet(nm,z,LF['W'],g,nm+'-low')
for i,(ox,oy,g) in enumerate(((3,5,.26),(7,11,.20))):low(f'W-shade{i}',7,fall(ox*(1),oy,1),lambda t,g=g:g*ss(T0+.8,T1,t))
s.photo('W-host','leaves-ground',WC,1,x=LX,y=LY,z=-60,depth=1,f=fall(),rate=24);s.fade(0)
s.photo('W-leaf','leaves-ground',WC,1,x=LX,y=LY,z=8,depth=1,f=fall(),rate=24);s.inside(LF['W'],of='W-host');s.fade(lambda t:ss(T0-.01,T0,t),.1)
# the shade of the trees, with a pool of sun on the way of the animal. It breathes with the wind
WS=[(15,18,22,.8),(42,45,49,.7)]
for j in range(12):
    f=j/11;up,dn=mix(85,300,f),mix(90,320,f)
    top=[(x,955-up*(1+.24*sin(x/97+1.3)+.15*sin(x/41+j*.12))) for x in range(300,2500,45)];bot=[(x,1045+dn*(1+.22*sin(x/83)+.15*sin(x/37+2+j*.12))) for x in range(300,2500,45)]
    P0(f'sun{j}-host',-60,(lambda j:lambda t:dict(x=15*noise(t,70,2.6)+24*gust(t,WS),y=9*noise(t,71,3.1)))(j),3);s.fade(0)
    sheet(f'shade-up{j}',20,[(300,-900)]+top+[(2480,-900)],.062,f'sun{j}-host');sheet(f'shade-down{j}',20,[(300,3000)]+bot+[(2480,3000)],.062,f'sun{j}-host')
s.finish()
