"""The script of scenes/quiet-snow-story.scene.json (B-053, B-054). It writes a draft, out/quiet-snow-story.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
sys.path.insert(0,S0)
from quiet import *
from PIL import Image
import numpy as np
src=open(S0+'reef.py').read();exec(src[src.index('def trace('):src.index('def parts(')])
L=76;s=Quiet('snow-story',L);s.kind='../out/quiet';RN=random.Random(23)
ex,ey=4780,1070          # where the tracks end
WAY=[(560,1180),(900,1120),(1300,1190),(1750,1290),(2200,1230),(2650,1050),(3100,960),(3550,1030),(3950,1150),(4300,1160),(4560,1100)]
def curve(u):
    n=len(WAY)-1;i=min(n-1,int(u*n));f=u*n-i;P=[WAY[max(0,min(n,i+k))] for k in(-1,0,1,2)]
    return tuple(.5*((2*P[1][c])+(-P[0][c]+P[2][c])*f+(2*P[0][c]-5*P[1][c]+4*P[2][c]-P[3][c])*f*f+(-P[0][c]+3*P[1][c]-3*P[2][c]+P[3][c])*f**3) for c in(0,1))
CAM=[(0,(760,1120,2.1)),(4,(860,1130,2.2)),(29,(4420,1110,2.35)),(33,(4560,1090,2.3)),(43,(4760,1070,1.22)),(52,(4760,1070,1.2)),(76,(4560,1080,1.3))]
def cm(t):
    if 4<=t<=29:
        u=(t-4)/25;u=u*u*(3-2*u)*.35+u*.65;x=mix(860,4420,u);v=min(range(101),key=lambda i:abs(curve(i/100)[0]-x-60))/100;return [x,mix(1080,curve(v)[1],.75),mix(2.2,2.35,u)]
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/17 for c in zip(*[cm(max(0,min(L,t+.22*(i-8)))) for i in range(17)]))
SNOW=lambda t:ss(47,55,t);GONE=lambda t:1-ss(50,71,t)          # it snows, and the story goes
s.photo('background','sand-surf',(1000,1650),3.6,x=3000,y=1080,z=-50,depth=1)
for j in range(2):s.paper(f'snow{j}',3000,1080,4.2,-49+j,1);s.fade((.70,.34)[j])
def blk(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=(pts[0][0] if False else 3000,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(pts,of=of)
def pap(nm,z,pts,g):s.paper(nm,3000,1080,4.2,z,1);s.inside(pts);s.fade(g)
def many(PP):
    """many shapes as one: thin bridges with no width join them"""
    o=[];
    for P in PP:o+=P+[P[0]]
    return o+[P[0] for P in PP[::-1]]
# the ground is not flat: wide soft hollows
for i,(x,y,w,h) in enumerate(((1200,1700,900,190),(2500,560,1000,200),(3600,1650,1100,220),(5300,480,900,200),(5600,1750,900,200))):
    for j in range(8):
        f=1-j/9;blk(f'hollow{i}-{j}',-46,[(x+w*f*cos(2*pi*k/30),y+h*f*sin(2*pi*k/30)*(1+.2*cos(2*pi*k/30))) for k in range(30)],.012)
# long shadows of trees, low sun from the upper left. They move a little, and go when the cloud comes
WS=[(3,6,10,.6),(16,19,24,.8),(36,39,44,.6)]
wm=mask('winter-tree')
for i,(x,y,h,a) in enumerate(((900,-900,3300,146),(2150,-1200,3700,150))):
    k=h/(wm[3]-wm[1])
    for j,(dx,dy) in enumerate(((-12,-5),(10,-10),(-5,10),(12,7),(0,0))):
        s.put('winter-tree',x,y,k,whole=True,pivot=None,z=-44,depth=1,name=f'tree{i}-{j}',rate=3,f=(lambda i,a,dx,dy:lambda t:dict(x=dx,y=dy,turn=a+.4*noise(t,i,2.6)+.8*gust(t-i,WS)))(i,a,dx,dy));s.pin((wm[0]+wm[2])/2,wm[3]);s.fade(lambda t:.040*(1-ss(44,52,t)))
# REAL prints. The mouse: each jump is one group of prints from the photo, on its own place on the way
G=[(419,217,62),(481,209,63),(544,203,70),(618,200,70),(686,188,69),(756,177,78),(839,154,78),(914,130,82),(1000,110,92),(1097,96,88)]
exec(open(S0+'dent.py').read())
_a=np.asarray(Image.open(R+'assets/mouse-tracks/parts/body.png').convert('RGBA')).astype(float);AL=_a[...,3]/255
def hug(gy,gx,sp):
    # the outline of one group: its own marks and the light behind it, and it goes round them, so that no cut shows
    m=soft(AL*(_a[...,0]<128),1.0)>.30;yy,xx=np.mgrid[0:AL.shape[0],0:AL.shape[1]];m&=(yy>gy-.50*sp)&(((yy-gy-.02*sp)/(.60*sp))**2+((xx-gx+(yy-gy)*.12)/(.55*sp))**2<1)
    c=max(comps(m),key=lambda c:len(c)-20*abs(c[:,1].mean()-2-gx)-0);M2=np.zeros((AL.shape[0]+4,AL.shape[1]+4),bool);M2[c[:,0],c[:,1]]=True;M2=soft(M2.astype(float),1.5)>.45
    c=max(comps(M2),key=len)-4;ys,xs=c[:,0],c[:,1];cx,cy=xs.mean(),ys.mean();O=[]
    for q in range(32):       # seen from its middle, the farthest point in each direction
        a=2*pi*q/32;d=(xs-cx)*cos(a)+(ys-cy)*sin(a);e=np.abs(-(xs-cx)*sin(a)+(ys-cy)*cos(a))<2.2;O.append(max([d[e].max() if e.any() else 8,8])+1.5)
    return [(cx+O[q]*cos(2*pi*q/32),cy+O[q]*sin(2*pi*q/32)) for q in range(32)]
HUG=[hug(*g) for g in G]
def real(nm,rig,X,Y,k,an,at,outl,z,g,flip=False,step=.5,wide=1):
    fl=-1 if flip else 1;c,d=cos(an*pi/180),sin(an*pi/180)
    s.put(rig,X,Y,k,whole=True,pivot=None,z=z,depth=1,name=nm,rate=.1,flip=flip,f=lambda t:dict(turn=an,sx=wide));s.pin(*at)
    s.inside([(X+(x-at[0])*k*wide*fl*c-(y-at[1])*k*d,Y+(x-at[0])*k*wide*fl*d+(y-at[1])*k*c) for x,y in outl]);s.fade(g,step)
SHARP=lambda q=0:lambda t:1-ss(48+q,60+q,t)
SOFT=lambda n,a,q=0:lambda t:a/n*ss(48+q,58+q,t)*(1-ss(59+q,71+q,t))
u=.004;i=0;last=[-1,-1]
while u<.985:
    x,y=curve(u);x2,y2=curve(min(1,u+.012));an=np.arctan2(y2-y,x2-x)*180/pi
    st=mix(235,190,ss(0,.6,u));st=mix(st,84,ss(.66,.95,u))*RN.uniform(.78,1.2)
    q=RN.uniform(-1.5,1.5);c_,d_=cos(an*pi/180),sin(an*pi/180);px,py=x+RN.uniform(-5,5),y+RN.uniform(-9,9);tw=RN.uniform(-9,9)
    for sd in(-1,1):          # two feet side by side, and one is a little in front
        n=RN.choice([g for g in range(len(G)) if g not in last]);last=[last[1],n];gy,gx,sp=G[n];k=RN.uniform(28,34)/(.62*sp);fw=RN.uniform(1,9)*sd;sw=sd*RN.uniform(14.5,18)
        X,Y=px+fw*c_-sw*d_,py+fw*d_+sw*c_;tn=an-90+tw+RN.uniform(-14,14);fl=RN.random()<.5
        real(f'track{i}{"ab"[sd>0]}','mouse-tracks',X,Y,k,tn,(gx,gy),HUG[n],-40,lambda t,g=SHARP(q):.27*g(t),fl)
        for j,(dx,dy) in enumerate(((-3,-2),(3,2))):real(f'track{i}{"ab"[sd>0]}-soft{j}','mouse-tracks',X+dx,Y+dy,k,tn,(gx,gy),HUG[n],-41,lambda t,g=SOFT(2,.30,q),h=SHARP(q):.07*h(t)+g(t),fl)
    u+=st/4180;i+=1
print('jumps',i)
# the owl: the body and both wings
from wing import FAN
BODY=[(590,440),(630,400),(690,395),(735,420),(752,470),(750,530),(722,580),(670,600),(620,590),(590,545),(578,490)]
WD={'wing-near':1.6,'wing-far':1.7,'body':1.15};D=-10;ox,oy=ex+10,ey+10;BC=(690,500)
def shrink(P,f):
    cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P);return [(cx+(x-cx)*f,cy+(y-cy)*f) for x,y in P]
def rot(x,y):c,d=cos(D*pi/180),sin(D*pi/180);return ox+x*c-y*d,oy+x*d+y*c
for nm,P,at,(X,Y),k,an,fl,g0 in(('wing-near',FAN,(690,690),rot(2,64),1.06,180-17+D,False,.46),('wing-far',FAN,(690,690),rot(8,-58),.99,14+D,True,.46),('body',BODY,BC,rot(0,0),1.1,180+D,False,.42)):
    N=4
    for j in range(N):        # four copies, one in the other: a soft edge, and a slight blur
        f=1.0-.055*j*(2.6 if nm=='body' else .7);a=j*pi/2+.4
        real(f'owl-{nm}{j}','owl-print',X+2.2*cos(a),Y+2.2*sin(a),k,an,at,shrink(P,f),-39,lambda t,g=SHARP(1),g0=g0:g0/N*1.15*g(t),fl,wide=WD[nm])
        real(f'owl-{nm}-soft{j}','owl-print',X+10*cos(a),Y+10*sin(a),k,an,at,shrink(P,f),-39,lambda t,g=SOFT(N,1,1),g0=g0:g0*.8*g(t),fl,wide=WD[nm])
# dry grass: the mouse came from there. Its shadow lies on the snow
for i,(x,y,h,tn) in enumerate(((470,1190,620,-12),(520,1215,760,-3),(560,1200,560,9),(430,1230,520,-20),(610,1225,430,16),(5480,640,600,-6),(5590,655,480,8),(2380,1760,520,-5),(2430,1775,400,10),(3500,480,420,-8))):
    w=(lambda i,tn:lambda t:tn+1.0*noise(t,100+i,1.7)-7*gust(t-x/3000,WS)*(.7+.6*noise(t,130+i,.45))+3*SNOW(t))(i,tn)
    s.put('bluestem',x,y,h,z=-20,depth=1,name=f'grass{i}',rate=4,flip=i%2>0,f=(lambda w:lambda t:dict(turn=w(t)))(w))
    s.put('bluestem',x,y,h,z=-43,depth=1,name=f'grass-shade{i}',rate=3,flip=i%2>0,f=(lambda w:lambda t:dict(turn=122+w(t)*.7,sy=1.25))(w));s.fade(lambda t:.20*(1-ss(44,52,t)))
    dentr=[(x+3+26*cos(2*pi*k/14),y+2+9*sin(2*pi*k/14)) for k in range(14)];blk(f'grass-foot{i}',-42,dentr,.10)
    for q in range(4):pap(f'grass-snow{i}-{q}',-19,[(x+(30-6*q)*cos(2*pi*k/16),y+6+(9-1.6*q)*sin(2*pi*k/16)) for k in range(16)],.42)
# crystals that catch the sun
for i in range(70):
    x,y=RN.uniform(300,5700),RN.uniform(520,1650);per=RN.uniform(1.5,4);ph=RN.uniform(0,6);a=RN.uniform(1.6,3)
    pap(f'crystal{i}',-36,[(x+a*(1 if k%2 else .35)*1.8*cos(pi*k/4),y+a*(1 if k%2 else .35)*1.8*sin(pi*k/4)) for k in range(8)],(lambda per,ph:lambda t:(1-ss(44,50,t))*max(0,sin(2*pi*t/per+ph))**4)(per,ph))
s.black('cloud',lambda t:.14*ss(43,52,t),z=8)
s.finish()
# it snows: soft flakes, first a few
fn=R+'out/quiet-snow-story.scene.json';d=json.load(open(fn));dot='../assets/confetti-dot/confetti-dot.rig.json';pp='../assets/bg-old-paper/bg-quiet.rig.json'
def key(t,who,ease='linear',**k):
    if t<=L:d['keys'].append(dict(t=round(max(0,t),2),who=who,**k,ease=ease))
for i in range(210):
    near=i%5==0;rr=RN.uniform(13,22) if near else RN.uniform(6,10);w=f'flake{i}';t=RN.uniform(43.5,46) if i<12 else RN.uniform(45,54);d['cast'].append(dict(name=w,rig='../assets/fog-ground/fog-ground.rig.json',at=[0,0],scale=[round(rr*2.6/3000,5),round(rr*2.6/449,5)],z=5 if near else 3,pin=[1500,224]));key(0,w,'step',fade=0);key(t,w,'step',fade=round(RN.uniform(.6,.85) if near else 1,2))
    while t<L:
        D=RN.uniform(4.2,5.6) if near else RN.uniform(6,9);x=RN.uniform(2900,6500);dr=RN.uniform(-260,-60);y0,y1=-60,2250
        for k in range(5):
            u=k/4
            if t+D*u>L:
                pu=(k-1)/4;f=(L-t-D*pu)/(D/4);key(L,w,move=[round(mix(x+dr*pu+34*sin((k-1)*2.3+i),x+dr*u+34*sin(k*2.3+i),f)),round(mix(mix(y0,y1,pu),mix(y0,y1,u),f))]);break
            key(t+D*u,w,'step' if k==0 else 'linear',move=[round(x+dr*u+34*sin(k*2.3+i)),round(mix(y0,y1,u))])
        t+=D+.05
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))
