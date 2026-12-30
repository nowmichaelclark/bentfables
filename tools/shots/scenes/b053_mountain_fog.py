"""The script of scenes/quiet-mountain-fog.scene.json (B-053, B-054). It writes a draft, out/quiet-mountain-fog.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
L=80;s=Quiet('mountain-fog',L);s.kind='../out/quiet';RN=random.Random(21)
s.cam=lambda t:(mix(1330,1470,ss(0,L,t)),mix(1050,1085,ss(0,L,t)),mix(1.20,1.02,ss(0,L,t)))
C=(1440,1080);K=1.08;D=.42
S=lambda x,y:(1440+(x-C[0])*K,1080+(y-C[1])*K)
W=[(3,6,11,.5),(18,22,28,.7),(38,41,48,1.0),(60,63,69,.5),(71,74,81,.9)]
G=lambda t,x:gust(max(0,t-x/2880*1.6),W)
# how much fog there is: it fills the valleys, climbs, hides all, and tears open
full=lambda t:ss(12,30,t)*(1-ss(40,58,t))
s.photo('background','ga-mountains',C,K*1.12,x=1440,y=1185,z=-50,depth=.25,f=lambda t:dict(x=-60+2.6*(t-20)))
s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-49,depth=0,name='sky-dark',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988);s.fade(.26)
def land(nm,z,pts):
    s.photo(nm,'ga-mountains',C,K,z=z,depth=D);s.inside([S(*p) for p in pts])
low=[(3500,2900),(-700,2900)]
FAR=[(-700,940),(0,932),(180,915),(350,908),(520,928),(640,936),(780,888),(1010,880),(1090,858),(1300,848),(1480,830),(1570,816),(1660,825),(1780,834),(1850,836),(1960,812),(2070,822),(2130,846)]
MID=[(-700,1200),(0,1044),(130,1010),(330,944),(490,934),(600,966),(780,944),(960,914),(1060,918),(1140,946),(1210,932),(1300,972),(1420,950),(1500,915),(1700,858),(1830,842),(1940,860),(2130,900)]
LEFT=[(-700,1040),(0,1108),(180,1140),(330,1185),(560,1190),(700,1225),(780,1270),(1000,1400)]
RIGHT=[(500,1420),(740,1290),(860,1215),(960,1150),(1080,1110),(1200,1068),(1290,1050),(1330,1010),(1440,968),(1600,955),(1740,944),(1880,936),(1990,900),(2110,838),(2180,805),(2250,765),(2330,712),(2400,682),(2520,632),(2650,575),(2760,530),(2880,484),(3500,250)]
def rough(P_,a,n=5,seed=1):
    q=random.Random(seed);o=[]
    for (x,y),(u,v) in zip(P_,P_[1:]):
        o.append((x,y))
        for k in range(1,n):o.append((mix(x,u,k/n),mix(y,v,k/n)+q.uniform(-a,a)))
    return o+[P_[-1]]
INNER=[(-700,1300),(60,1165),(200,1110),(330,1062),(480,1000),(620,974),(800,968),(950,984),(1100,1028),(1230,1080),(1400,1200)]
MIDR=[(1240,1000),(1320,972),(1420,948),(1500,913),(1600,882),(1700,856),(1830,840),(1940,858),(2060,880),(2160,900)]
MIDL=[p for p in MID if p[0]<=1310]+[(1400,1010)]
import numpy as np
im=np.asarray(Image.open(R+'assets/bg-ga-mountains/parts/bg.png').convert('L')).astype(float)
RT=[(-700,1580),(0,1560),(300,1480)]+rough([(x,y+(15 if x>2100 else 1)) for x,y in RIGHT],7,7,6)
land('far',-46,[(x,y+7) for x,y in FAR]+[(2200,2900),(-700,2900)]);land('midr',-44,[(x,y+4) for x,y in MIDR]+[(2160,2900),(1240,2900)]);land('midl',-42,[(x,y+4) for x,y in MIDL]+[(1400,2900),(-700,2900)]);land('inner',-40,INNER+[(1400,2900),(-700,2900)]);land('left',-38,rough(LEFT,3)+low);land('right',-34,RT+low)
# fog: (x, y, size, speed, thin fade, thick fade, how far it climbs, z)
F=[(500,960,.9,7,.12,.9,30,-44),(1700,930,.9,6,.08,.9,30,-44),(2500,900,1.0,7,.08,.8,30,-44),
 (300,1150,1.0,9,.55,.95,60,-40),(1000,1110,1.05,10,.6,.95,70,-40),(1750,1020,1.0,9,.3,.9,60,-40),(500,1210,1.1,11,.9,1,70,-40),
 (250,1330,1.1,13,.7,1,90,-36),(1050,1290,1.15,12,.55,.9,110,-36)]
for i,(x,y,k,v,a,b,up,z) in enumerate(F):
    X,Y=S(x,y);o={-44:7,-40:4,-36:1,-30:-1,-29:0,-26:-2}[z]+RN.uniform(-1,1);d=.42;z={-44:-43,-40:-39,-36:-37}.get(z,z)
    g=lambda t,a=a,b=b,o=o:mix(a*(1-.75*ss(62+o,80,t)*(up>100)),b,full(t+o))
    s.put('fog-ground',X,Y,k*1.05,whole=True,pivot=None,z=z,depth=d,flip=i%2>0,name=f'fog{i}',rate=2,f=(lambda X,v,up,o:lambda t:dict(x=v*1.6*(t-L/2),y=-up*full(t+o)+16*sin(2*pi*t/15+X),sy=1+.75*full(t+o)))(X,v,up,o));s.pin(1500,224);s.fade(g)
# the fog comes from the valley at the left and runs up the slope: large soft tongues, each with its own time
def tongue(nm,z,p,q,sx,sy,turn,a,i0,i1,o0,o1,d=D,flip=False):
    (x0,y0),(x1,y1)=S(*p),S(*q);r=random.Random(nm);w0=i0-3;w1=o1+1;ph=r.uniform(0,6);still=z==-24
    s.put('fog-ground',x0,y0,1,whole=True,pivot=None,z=z,depth=d,flip=flip,name=nm,rate=1.5,f=(lambda t:dict(sx=sx,sy=sy,turn=turn)) if still else lambda t:(lambda u:dict(x=(x1-x0)*u,y=(y1-y0)*u+34*sin(t/3.1+ph),sx=sx*(.62+.38*ss(i0,i1,t)+.10*u),sy=sy*(.45+.55*ss(i0,i1+2,t))*(1+.07*sin(t/2.3+ph)),turn=turn+3*sin(t/4+ph)))(max(0,min(1,(t-w0)/(w1-w0)))));s.pin(1500,224)
    s.fade(lambda t:a*ss(i0,i1,t)*(1-ss(o0,o1,t)))
#            z    from          to           wide high turn thick  comes   goes
T=[(-45,(-300,980),(700,800),.75,1.5,-6,.95,9,15,57,67),(-45,(700,1040),(1700,850),.7,1.4,-9,.95,11,17,55,65),(-45,(1500,1000),(2300,800),.6,1.3,-12,.9,13,19,54,63),
 (-43,(-200,1060),(800,880),.8,1.5,-6,.97,12,18,52,60),(-43,(900,1040),(1800,840),.75,1.4,-10,.95,14,20,50,58),
 (-39,(-300,1130),(700,960),.8,1.5,-6,.97,15,20,47,55),(-39,(600,1130),(1300,960),.6,1.3,-10,.95,16,21,46,53),
 (-36,(-300,1330),(600,1100),.9,1.9,-8,1,17,22,44,51),(-36,(400,1330),(1100,1120),.7,1.5,-14,.95,18,23,43,50),
 # up the slope, one after the other
 (-27,(-200,1500),(900,1240),.62,1.7,-20,.95,17,22,41,49),(-27,(300,1430),(1450,1080),.55,1.5,-27,.95,19,24,42,51),(-27,(900,1290),(1950,960),.55,1.6,-24,.95,21,26,43,52),(-27,(1300,1160),(2400,800),.55,1.6,-27,.95,23,28,44,53),(-27,(1800,1060),(2900,560),.6,1.8,-28,.95,25,29,45,55),
 (-26,(100,1750),(1300,1450),.7,2.0,-16,.8,21,27,40,47),(-26,(1200,1640),(2500,1200),.75,2.3,-22,.9,24,29,41,49),
 # the sky gets pale, in two uneven parts
 (-47,(-100,820),(1000,700),1.2,5.2,-4,.9,15,24,48,62),(-47,(1500,840),(2500,700),1.1,5.2,-6,.9,20,28,46,58),(-47,(600,760),(1700,640),1.3,5.6,-4,.85,22,30,45,57),
 # the thick of it: three very large ones hide all
 (-24,(1100,1080),(1500,1080),1.6,6.6,-7,.96,22,28,36,43),(-24,(2100,1060),(2600,1000),1.6,6.8,-9,.96,24,29,37,44),(-24,(1500,860),(1900,820),1.6,6.8,-6,.95,24,30,38,46)]
for i,(z,p,q,sx,sy,tn,a,i0,i1,o0,o1) in enumerate(T):tongue(f'tongue{i}',z,p,q,sx,sy,tn,a,i0,i1,o0,o1,flip=i%3==1)
# a pine near us stays clear the whole time
# shade of clouds, and sun, go over the slope when it is open
def patch(nm,black,w,h,g,x0,y0,v,tf,n=11,z=-33,vy=0):
    wob=[RN.uniform(.82,1.18) for _ in range(24)];X,Y=S(x0,y0)
    s.paper(f'{nm}-host',X,Y,1,-60,D,lambda t:dict(x=v*(t-tf),y=vy*(t-tf)));s.fade(0)
    for j in range(n):
        f=1-j/(n*1.15)
        if black:s.put('photo-pine-edge',1440,1080,1,pivot=None,z=z,depth=D,name=f'{nm}{j}',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988)
        else:s.paper(f'{nm}{j}',1440,1500,2.4,z,D)
        s.inside([(1440+w/2*f*wob[k]*cos(2*pi*k/24)-.45*h/2*f*wob[k]*sin(2*pi*k/24)*(-1),1080+h/2*f*wob[k]*sin(2*pi*k/24)) for k in range(24)],of=f'{nm}-host');s.fade(g)
op=lambda t:ss(42,54,t)
patch('shade-a',True,1500,620,lambda t:.08*op(t),2300,1250,-26,64,vy=9)
patch('shade-b',True,1300,460,lambda t:.072*op(t),900,1450,-22,64,vy=7)
patch('sun',False,1300,480,lambda t:.03*ss(58,68,t)*(1-.4*ss(80,90,t)),1500,1180,-24,64,vy=8)
s.beam('ray',900,900,lambda t:.34*ss(54,61,t)*(1-ss(68,80,t)),z=-27,depth=D,down=1900,n=12)
# the bush near us
for i,(o,foot,a) in enumerate(([[(1110,1900),(1150,1720),(1290,1660),(1240,1590),(1290,1520),(1400,1510),(1440,1640),(1420,1880)],(1330,1900),1.0],[[(1400,1900),(1420,1640),(1410,1510),(1560,1505),(1690,1560),(1690,1900)],(1550,1900),.9],[[(1680,1930),(1700,1580),(1900,1580),(2040,1570),(2060,1700),(2000,1930)],(1850,1930),1.1],[[(440,1960),(420,1800),(480,1655),(560,1760),(680,1800),(660,1960)],(560,1960),1.6],[[(2440,1960),(2560,1760),(2600,1500),(2640,1450),(2700,1600),(2860,1620),(2860,1960)],(2660,1960),1.5],[[(980,2100),(960,1880),(1080,1760),(1200,1900),(1180,2100)],(1090,2100),1.2],[[(2370,1900),(2390,1650),(2430,1640),(2470,1800),(2440,1900)],(2410,1900),2.0])):
    s.plant(f'leaves{i}','ga-mountains',C,K,o,foot,(lambda i,a,x:lambda t:dict(turn=a*(.35*noise(t,i,1.5)+1.2*G(t,x)*(.7+.6*noise(t,i+20,.55)))))(i,a,S(*foot)[0]),z=-32,depth=D,rate=4)
# thin fog passes in front of the bush, and drops fall from its leaves
for i,(x,y,k,v,b,o) in enumerate(((600,1900,2.2,46,.42,0),(2300,1750,2.3,52,.40,4),(1300,2050,2.2,40,.35,8))):
    X,Y=S(x,y);s.put('fog-ground',X,Y,k,whole=True,pivot=None,z=-10,depth=.7,name=f'near{i}',rate=2,flip=i==1,f=(lambda v,i:lambda t:dict(x=v*(t-38),y=20*sin(t/3+i)))(v,i));s.pin(1500,224);s.fade((lambda b,o:lambda t:b*ss(20+o,32+o,t)*(1-ss(45+o,56+o,t)))(b,o))
for i in range(10):
    x,y=RN.choice(((1290,1660),(1345,1575),(1500,1640),(1640,1600),(1800,1660),(2050,1720),(560,1790),(700,1830),(2400,1690),(2640,1600),(1100,1800)));t0=28+i*1.3+RN.uniform(-.5,.5);X,Y=S(x+RN.uniform(-14,14),y)
    s.put('rain-drop',X,Y,.13,whole=True,pivot='mid',z=-24,depth=D,name=f'drip{i}',rate=24,f=(lambda t0:lambda t:dict(y=2300*max(0,t-t0)**2,sx=.7,sy=.3+.7*ss(t0-1.4,t0,t),show=t0-1.4<t<t0+.55))(t0))
s.put('photo-pine-edge',600,2620,2500,f=lambda t:dict(turn=.9*(.4*noise(t,71,1.9)+1.2*G(t,300)*(.8+.5*noise(t,72,.6)))),z=12,depth=1.25,name='pine',rate=4);s.inside([(1750,-900),(5000,-900),(5000,3600),(1750,3600)])
s.black('dark',lambda t:.60*(1-ss(0,13,t))+.06)
s.finish()
