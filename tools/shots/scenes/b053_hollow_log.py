"""The script of scenes/quiet-hollow-log.scene.json (B-053, B-054). It writes a draft, out/quiet-hollow-log.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from math import exp,log
L=66;s=Quiet('hollow-log',L);s.kind='../out/quiet';RN=random.Random(10)
CAM=[(0,(1440,1080,1.0)),(4,(1450,1090,1.03)),(19,(1636,1392,5.2)),(30,(1634,1402,6.4)),(44,(1630,1408,7.0)),(50,(1634,1396,5.6)),(63,(1470,1150,1.22)),(66,(1460,1130,1.17))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:
            u=ss(a,b,t);z=exp(mix(log(p[2]),log(q[2]),u));w=(1/p[2]-1/z)/(1/p[2]-1/q[2]) if p[2]!=q[2] else u
            return [mix(p[0],q[0],w),mix(p[1],q[1],w),z]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.35*(i-5)))) for i in range(11)]))
s.photo('background','trail-leaves',(1440,1080),1,z=-50,depth=1)
WS=[(2,4,8,.7),(24,26,30,.4),(39,41,45,.8),(55,58,63,.7)]
for i,(o,foot,a) in enumerate(([[(1790,1830),(1880,1810),(1960,1880),(1950,1960),(1900,2080),(1840,2060),(1800,1950)],(1900,2060),1.6],[[(2310,1780),(2420,1770),(2500,1880),(2450,1950),(2360,1920)],(2440,1940),1.6],[[(1470,1330),(1545,1270),(1580,1265),(1555,1450),(1530,1450)],(1540,1440),1.3],[[(1920,1580),(2020,1555),(2060,1640),(2000,1680),(1910,1670)],(2050,1640),1.4],[[(1727,1373),(1738,1374),(1745,1412),(1737,1426),(1723,1488),(1712,1490),(1729,1422),(1734,1408)],(1718,1488),1.6])):
    s.plant(f'fern{i}','trail-leaves',(1440,1080),1,o,foot,(lambda i,a:lambda t:dict(turn=a*(.5*noise(t,i,1.7)+1.2*gust(t-i*.2,WS)*(.7+.6*noise(t,i+20,.5)))))(i,a),z=-9 if i in(2,4) else -40,depth=1,rate=5)
# the squirrel: quick moves and full stops. The hole hides what is still inside
HOLE=[(1597,1337),(1620,1320),(1650,1311),(1685,1314),(1708,1327),(1723,1350),(1731,1380),(1730,1420),(1725,1475),(1720,1530),(1430,1530),(1430,1380),(1588,1380)]
def steps(t,P_):
    v=P_[0][1]
    for a,x,d in P_[1:]:
        if t>=a:v=mix(v,x,ss(0,1,(t-a)/d))
    return v
PX=[(0,1880),(21.4,1768,.30),(22.6,1748,.18),(24.7,1840,.16),(26.8,1752,.24),(27.9,1732,.16),(30.0,1712,.17),(30.8,1690,.18),(31.7,1672,.20),(35.6,1664,.16),(44.02,1900,.001),(52.6,1766,.3),(54.2,1735,.2),(56.4,1696,.2),(57.3,1672,.2)]
MOVES=[a for a,_,_ in PX[1:]]if 0 else [p[0] for p in PX[1:]]
hop=lambda t:sum(sin(pi*min(1,max(0,(t-p[0])/p[2]))) for p in PX[1:] if p[0]<43 or p[0]>50)
HD=[(0,0),(22.0,5,.12),(23.2,-5,.10),(24.0,3,.10),(27.2,-4,.1),(28.6,6,.12),(29.4,0,.1),(32.6,-7,.12),(33.9,2,.1),(34.7,-3,.1),(36.6,7,.12),(37.8,-8,.12),(39.2,-1,.1),(40.4,5,.1),(41.8,-9,.14),(43.2,-4,.1),(53.4,5,.12),(55.0,-6,.12),(58.4,4,.1),(60.1,-6,.12),(62.2,2,.12)]
TL=lambda t:3*noise(t,4,1.1)+sum(10*spring(t-a,3.0,3.4) for a in(32.2,34.4,34.8,38.1,38.5,38.9,41.0,58.0,60.6))
CK=.080;SWAP,SEE,RUN_=34.90,43.38,44.02;OUT_=37.55      # it hears something, goes back into the dark, and comes out with a nut. A leaf lands, it stops, and it is gone
dep=lambda x:-6*ss(1690,1790,x)
def four(t):
    x=steps(t,PX);return dict(x=x-1880,y=-5.5*hop(t)+dep(x),turn=-7+2.5*hop(t),sy=1+.010*sin(2*pi*t*2.6)+.04*hop(t),sx=1+.05*hop(t),show=t<SWAP or t>50)
hq=lambda t:max(-5,min(5,.62*steps(t,HD)))
SX=steps(SWAP,PX)+3
for j,(w,a) in enumerate(((66,.09),(58,.10),(50,.11),(41,.12),(32,.13),(22,.13))):
    s.paper(f'under{j}-host',1880,1472,1,-60,1,lambda t:dict(x=steps(t,PX)-1892),12);s.fade(0)
    s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-16,depth=1,name=f'under{j}',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988);s.inside([(1440+w*cos(2*pi*k/20),1080+w*.2*sin(2*pi*k/20)) for k in range(20)],of=f'under{j}-host');s.fade((lambda a:lambda t:a*(1-ss(1690,1760,steps(t,PX)))*(1-ss(SWAP+.05,SWAP+.4,t)+ss(38.2,38.6,t)))(a),.1)
s.put('chipmunk',1880,1476,CK,whole=True,pivot=None,z=-14,depth=1,name='chipmunk',rate=30,f=four,parts={'head':dict(rate=30,f=lambda t:hq(t)+.4*sin(2*pi*t*2.6)),'ear':dict(rate=12,f=lambda t:-9*ss(34.35,34.45,t)*(t<36)+7*spring(t-32.3,4,5)-7*spring(t-33.4,4,5)+7*spring(t-58.3,4,5)),'front_leg':dict(rate=30,f=lambda t:10*hop(t)),'tail':dict(rate=20,f=lambda t:-6+1.4*TL(t)),'tail_mid':dict(rate=20,f=lambda t:-6+1.2*TL(t-.07)),'tail_tip':dict(rate=20,f=lambda t:-4+1.3*TL(t-.14))});s.pin(1050,1262);s.inside(HOLE)
# it sits and eats. Bites come in quick rows, and between them it stops and listens
BT=[(39.2,40.5),(41.0,41.7),(42.2,SEE)]
NX=lambda t:steps(t,[(0,1885),(OUT_,1792,.24),(38.15,1722,.17),(38.42,SX,.17)])
nh=lambda t:sum(sin(pi*min(1,max(0,(t-a)/d))) for a,d in((OUT_,.24),(38.15,.17),(38.42,.17)))
eat=lambda t:max(ss(a,a+.12,t)*(1-ss(b-.06,b,t)) for a,b in BT)
bite=lambda t:eat(t)*sin(2*pi*5.6*t)
s.put('chipmunk-nut',SX,1476,CK,whole=True,pivot=None,z=-14,depth=1,name='chipmunk-nut',rate=30,f=lambda t:dict(x=NX(t)-SX,y=-6*nh(t)+dep(NX(t)),turn=-5*nh(t),sy=1+.010*sin(2*pi*t*2.4)*(t<SEE or t>SEE+.4)+.004*bite(t),show=OUT_-.2<=t<RUN_),parts={'head':dict(rate=30,f=lambda t:1.5*bite(t)+2.6*eat(t)-3.2*(ss(37.85,37.95,t)-ss(39.0,39.15,t)+ss(40.55,40.65,t)-ss(40.9,41.0,t)+ss(41.75,41.85,t)-ss(42.05,42.2,t)+ss(SEE+.04,SEE+.12,t))),'paws':dict(rate=30,f=lambda t:-2.2*bite(t+.03)-2*eat(t)),'ear':dict(rate=15,f=lambda t:8*spring(t-38.8,4,5)+8*spring(t-40.7,4,5)-9*ss(SEE+.05,SEE+.15,t)),'tail':dict(rate=12,f=lambda t:.35*TL(t)),'tail_tip':dict(rate=12,f=lambda t:3*noise(t,44,1.2)+.5*TL(t-.1))});s.pin(1010,1172);s.inside(HOLE)
# it turns round in one jump and runs in with its head first: first when it hears something, then for good
for nm,R0,x0 in(('chipmunk-back',SWAP,SX-14),('chipmunk-in',RUN_,SX-14)):
    bk=lambda t,R0=R0,x0=x0:mix(x0,1900,ss(R0+.10,R0+.52,t))
    rn=lambda t,R0=R0:abs(sin(2*pi*(t-R0-.1)/.3))*(R0+.1<t<R0+.6)
    s.put('chipmunk',1880,1476,CK,whole=True,pivot=None,z=-14,depth=1,name=nm,flip=True,rate=30,f=lambda t,R0=R0,bk=bk,rn=rn:dict(x=bk(t)-1880,y=-10*sin(pi*min(1,max(0,(t-R0)/.16)))-7*rn(t)+dep(bk(t)),turn=7-8*rn(t),sx=.80+.27*ss(R0,R0+.13,t),sy=1.02,show=R0<=t<R0+.7),parts={'front_leg':dict(rate=30,f=lambda t,R0=R0:13*sin(2*pi*(t-R0)/.3)),'hind_foot':dict(rate=30,f=lambda t,R0=R0:5+8*sin(2*pi*(t-R0)/.3)),'tail':dict(rate=30,f=lambda t:-16)});s.pin(1050,1262);s.inside(HOLE)
# its feet are in the leaves: the same leaves of the photo lie before them
r_=random.Random(5);TOPL=[(1560,1476)]
for x in range(1572,1742,9):TOPL.append((x,1467+r_.uniform(-3.5,3)+(3 if x<1610 else 0)))
s.photo('leaves-before','trail-leaves',(1440,1080),1,z=-13,depth=1);s.inside(TOPL+[(1745,1560),(1560,1560)])
# it is dark in the log: the squirrel gets light as it comes out
for j in range(9):
    x=1628+j*11;s.put('photo-pine-edge',1440,1080,1,pivot=None,z=-12,depth=1,name=f'inlog{j}',rate=1,f=lambda t:dict(sx=30,sy=14.5),whole=True);s.pin(156,988)
    s.inside([(x,1312),(1685,1314),(1708,1327),(1723,1350),(1731,1380),(1730,1420),(1725,1468-j),(x-6,1462-j*2)] if x<1684 else [(x,1322),(max(x+1,1712),1334),(1725,1352),(1731,1380),(1730,1420),(1724,1460),(x-6,1450)]);s.fade(.13)
# leaves come down now and then. One lands beside it
def leaf(nm,rig,size,x0,y0,x1,y1,t0,t1,sd,z):
    m=mask(rig);h=size*(m[3]-m[1])/max(m[2]-m[0],m[3]-m[1])
    def f(t):
        u=max(0,min(1,(t-t0)/(t1-t0)));air=1-ss(t1-.12,t1,t);w=sin(1.9*(t-t1)+sd)
        return dict(x=(x1-x0)*u+size*1.1*w*air*min(1,(t1-t)/.7 if t<t1 else 0),y=(y1-y0)*u,turn=sd*50+38*w*air+30*u,sy=mix(.55,.45+.5*abs(sin(2.6*t+sd)),air),show=t0<=t)
    s.put(rig,x0,y0,h,pivot='mid',z=z,depth=1,name=nm,rate=12,f=f)
leaf('leaf-near','leaf-hawthorn',44,1500,1160,1556,1478,38.9,43.38,1,-6)
for i,(rg,sz,x0,x1,y1,t0,d) in enumerate((('leaf-fig',46,900,1010,1700,1.0,9),('leaf-hawthorn',40,2000,1880,1560,-3,8.5),('leaf-big',40,500,640,1500,3.5,9),('leaf-fig',22,1690,1772,1440,24.6,5.5),('leaf-hawthorn',44,1050,1180,1620,54,9),('leaf-big',42,2150,2060,1760,56,9))):
    leaf(f'leaf{i}',rg,sz,x0,y1-1500 if sz>30 else 1150,x1,y1,t0,t0+d,i+2,-6)
# sun through the branches moves on the ground
for i,(x,y,k,a) in enumerate(((800,1650,1.0,.26),(1350,1750,.9,.24),(2100,1950,.9,.22),(1100,1350,.7,.2),(1520,1500,.16,.30),(1800,1330,.16,.26))):
    s.put('leaf-shade',x,y,k,whole=True,pivot=None,z=-8 if k<.3 else -30,depth=1,name=f'shade{i}',rate=2,flip=i%2>0,f=(lambda i,k:lambda t:dict(x=k*(70*noise(t,i,2.6)+60*gust(t,WS)),y=k*30*noise(t,i+4,2.2),turn=8*noise(t,i+30,2.8),sy=.5))(i,k));s.pin(1100,872);s.fade((lambda a,i:lambda t:a*(.7+.3*noise(t,i+50,3.5)))(a,i))
s.paper('day',1440,1080,2.4,11,1);s.fade(.07)
s.finish()
