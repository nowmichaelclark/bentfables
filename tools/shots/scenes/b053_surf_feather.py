"""The script of scenes/quiet-surf-feather.scene.json (B-053, B-054). It writes a draft, out/quiet-surf-feather.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image,ImageFilter
import numpy as np
L=74;s=Quiet('surf-feather',L);s.kind='../out/quiet';RN=random.Random(4)
CAM=[(0,(1628,1752,4.6)),(7,(1622,1745,4.2)),(17,(1600,1580,1.95)),(30,(1590,1530,1.75)),(44,(1560,1500,1.62)),(52,(1500,1340,1.35)),(64,(1440,1130,1.03)),(74,(1440,1120,1.02))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/13 for c in zip(*[cm(max(0,min(L,t+.5*(i-6)))) for i in range(13)]))
C=(1440,1080);K=1.12;S=lambda x,y:(1440+(x-C[0])*K,1080+(y-C[1])*K)
g=np.asarray(Image.open(R+'assets/bg-sand-surf/parts/bg.png').convert('L').filter(ImageFilter.GaussianBlur(4))).astype(float)
CT=[]
for x in range(0,2880,30):
    if 2500<x<2600:continue
    c=g[:,min(x+2,2879)];sand=np.median(c[1500:1900]);y=1500
    while y>600 and c[y]<sand+22:y-=1
    CT.append((x,y+3))
CT=[p for p in CT if p[0]<=2500]+[(2530,1306),(2566,1300),(2562,1280),(2520,1250),(2500,1230)]+[p for p in CT if p[0]>=2600]
CT=[(-500,1080)]+CT+[(3400,1215)]
# sand: the photo, and over its foam two pieces of the same sand from below
s.photo('background','sand-surf',C,K,z=-50,depth=1)
def sand(nm,dy,y0,y1,z):
    X,Y=S(1440,1600+dy);s.photo(nm,'sand-surf',(1440,1600),K,x=X,y=Y,z=z,depth=1)
    w=lambda y,i:[S(x,y+14*sin(x/190+i)) for x in range(-300,3300,150)];s.inside(w(y0,1)+w(y1,2)[::-1])
sand('sand-a',-760,540,1130,-49);sand('sand-b',-290,1050,1560,-48)
BIG=47.0
sand('sand-new',290,1640,2170,-47);s.fade(lambda t:ss(BIG+.2,BIG+.6,t),.2)
# the sea behind: two copies of it drift and take turns
P=7.0
for q in 'ab':
    s.photo(f'sea-{q}','sand-surf',C,K,z=-31 if q=='a' else -30,depth=1);s.inside([S(-300,-300),S(3300,-300),S(3300,735)]+[S(x,730+16*sin(x/140)) for x in range(3200,-300,-160)]+[S(-300,735)])
s.photo('sea-still','sand-surf',C,K,z=-32,depth=1);s.inside([S(-300,-300),S(3300,-300),S(3300,735)]+[S(x,730+16*sin(x/140)) for x in range(3200,-300,-160)]+[S(-300,735)])
# waves: the water runs up fast, stops, and slides back
def reach(t,W,base=-250):
    v=base
    for a,r in W:
        u=(r-base)
        if a-2.6<t<=a:k=(t-a+2.6)/2.6;v=max(v,base+u*(1-(1-k)**2.2))
        elif a<t<a+7:k=(t-a)/7;v=max(v,base+u*(1-ss(.04,1,k)))
    return v
WA=[(6.5,70),(19,215),(33,120),(BIG,900),(61,60)];WB=[(12.3,0),(26,330),(40,30),(54.3,260),(68,150)]
Y0=690
def shape(t,W,ph):
    r=reach(t,W)+7*sin(t*1.3+ph);move=max(0,r-420)*.62;return S(0,Y0+move)[1],(610+r-move)/610
HP=lambda P_,fl:[(1440+(x-1440)*K*(-1 if fl else 1),1080+(y-Y0)*K) for x,y in P_]
def under(P_,h):return P_+[(x,y+h) for x,y in P_[::-1]]
for nm,W,fl,z,ph in(('wave-b',WB,True,-18,2),('wave-a',WA,False,-20,0)):
    X=1440
    s.paper(f'{nm}-host',X,S(0,Y0)[1],1,-60,1,(lambda W,ph:lambda t:dict(y=shape(t,W,ph)[0]-S(0,Y0)[1],sy=shape(t,W,ph)[1],x=8*sin(t/3+ph)))(W,ph),8);s.fade(0)
    for j,(h,a) in enumerate(((26,.10),(15,.16),(7,.25))):
        s.put('photo-pine-edge',1440,1080,1,pivot=None,z=z-1,depth=1,name=f'{nm}-edge{j}',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988);s.inside(HP(under(CT,h),fl),of=f'{nm}-host');s.fade(a)
    s.put('../assets/bg-sand-surf/bg-sand-surf.rig.json',X,S(0,Y0)[1],K,pivot=None,z=z,depth=1,name=nm,flip=fl,rate=8,f=(lambda W,ph:lambda t:dict(y=shape(t,W,ph)[0]-S(0,Y0)[1],sy=shape(t,W,ph)[1],x=8*sin(t/3+ph)))(W,ph));s.pin(1440,Y0)
    s.inside(HP([(3400,Y0-4),(-500,Y0-4)][::-1]+CT[::-1] if 0 else CT+[(3400,Y0+14)]+[(x,Y0+14+12*sin(x/110)) for x in range(3200,-500,-200)]+[(-500,Y0+14)],fl),of=f'{nm}-host')
    # wet sand stays dark for a time where the water was
    for i,(a,r) in enumerate(W):
        y,sy=shape(a,W,ph)
        for j,(h,f_) in enumerate(((0,.075),(-14,.05),(-34,.05))):
            s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-40,depth=1,name=f'{nm}-wet{i}-{j}',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988)
            s.inside([(1440+(x-1440)*K*(-1 if fl else 1),y+(yy+h-Y0)*K*sy) for x,yy in CT]+([(-2500,300),(5000,300)] if fl else [(5000,300),(-2500,300)]))
            s.fade((lambda a,f_:lambda t:f_*ss(a-.3,a,t)*(1-ss(a+3,a+13,t)))(a,f_))
# the feather
FW=[(0,1600,1690,-14,1),(BIG-1.3,1600,1690,-14,1),(BIG-.4,1585,1748,40,1),(BIG+1.0,1545,1765,130,1),(BIG+2.6,1500,1600,250,.97),(BIG+4.5,1450,1330,385,.90),(BIG+7,1370,1110,505,.80),(BIG+10,1330,1015,590,.72),(BIG+14,1250,930,665,.64),(BIG+20,1180,850,735,.56),(L,1130,800,775,.52)]
def fw(t):
    for i in range(len(FW)-1):
        a,b=FW[i],FW[i+1]
        if t<=b[0]:
            p,q=FW[max(0,i-1)],FW[min(len(FW)-1,i+2)];h=b[0]-a[0];u=(t-a[0])/h;o=[]
            for c in(1,2,3,4):
                m0=(b[c]-p[c])/max(.1,b[0]-p[0]) if i>1 else 0;m1=(q[c]-a[c])/max(.1,q[0]-a[0]) if i>0 else 0
                o.append((2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*h*m0+(3*u*u-2*u**3)*b[c]+(u**3-u*u)*h*m1)
            return o
    return FW[-1][1:]
wind=lambda t:gust(t,[(.4,1.2,3,.55),(3.6,4.4,6.2,.75),(7,8,10,.8),(21,22,24.5,1.0),(28,29,31,1.2),(36,37,39,.7),(42,43,45,1.0)])*(1 if t<BIG-1.4 else 0)
scoot=lambda t:(lambda v:(v*17*(1-fl_(t)),v*-4.0*(1-fl_(t))))(ss(7.4,8.6,t)+1.3*ss(21.4,23,t)-1.6*ss(28.4,30,t)+.7*ss(42.3,43.6,t))
fl_=lambda t:ss(BIG-1.3,BIG-.6,t)
X0,Y0_=S(1600,1690)
def ff(t,dy=0):
    x,y,a,k=fw(t);X,Y=S(x,y);q_=scoot(t)[0];return dict(x=X-X0+q_+fl_(t)*6*sin(2*pi*t/2.1),y=Y-Y0_+dy+fl_(t)*7*sin(2*pi*t/2.7),turn=a+scoot(t)[1]+wind(t)*(9+7*noise(t,3,.17))+1.1*noise(t,13,.5)*(1-fl_(t))+fl_(t)*9*sin(2*pi*t/2.3),sx=k*(1-.07*wind(t)*(1+noise(t,6,.2))),sy=k*(.84+.16*wind(t)*noise(t,5,.13)-.10*fl_(t)*(1+sin(2*pi*t/1.7))))
s.put('feather-owl',X0,Y0_,132,pivot='mid',z=-9,depth=1,name='feather',rate=15,f=ff)
s.paper('feather-host',X0,Y0_,1,-60,1,lambda t:(lambda q:dict(x=q['x'],y=q['y']+(9+10*wind(t))*q['sx'],turn=q['turn'],sx=q['sx'],sy=q['sy']))(ff(t)),12);s.fade(0)
for j in range(5):
    s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-10,depth=1,name=f'feather-shade{j}',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988);k_=1.02-.09*j
    s.inside([(1440+150*k_*cos(2*pi*i/28)-4,1080+56*k_*sin(2*pi*i/28)*(1-.25*cos(2*pi*i/28))) for i in range(28)],of='feather-host');s.fade(lambda t:.13-.05*fl_(t))
# sun on the sea and on the wet foam
for i in range(54):
    x=RN.uniform(-60,2940);y=RN.uniform(20,1000)**1;w=(5+16*y/1000)*RN.uniform(.6,1.4);per=RN.uniform(.9,2.4);ph=RN.uniform(0,6);X,Y=S(x,y)
    s.paper(f'glint{i}',X,Y,1,-8,1,None,1);s.inside([(X+w*cos(2*pi*k/8),Y+(1.2+2.2*y/1000)*sin(2*pi*k/8)) for k in range(8)]);s.fade((lambda per,ph:lambda t:.85*max(0,sin(2*pi*t/per+ph))**3)(per,ph),.3)
s.paper('noon',1440,1080,2.4,11,1);s.fade(.07)
s.finish()
fn=R+'out/quiet-surf-feather.scene.json';d=json.load(open(fn));d['keys']=[k for k in d['keys'] if k['who'] not in('sea-a','sea-b')]
for nm,ph in(('sea-a',0),('sea-b',P/2)):
    t=-ph;d['keys'].append(dict(t=0,who=nm,fade=0 if ph==0 else 1,ease='step'))
    while t<L:
        at=lambda u:[round(-14*(u-.5),1),round(40*(u-.5),1)];a=max(0,t)
        d['keys']+=[dict(t=round(a,3),who=nm,move=at((a-t)/P),ease='step'),dict(t=round(t+P-.004,3),who=nm,move=at(1),ease='linear')]
        for u,v in((.5,1),(1,0)):
            if t+u*P>0:d['keys'].append(dict(t=round(t+u*P,3),who=nm,fade=v,ease='linear'))
        t+=P
d['keys']=[k for k in d['keys'] if k['t']<=L];d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'))
