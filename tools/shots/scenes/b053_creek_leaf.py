"""The script of scenes/quiet-creek-leaf.scene.json (B-053, B-054). It writes a draft, out/quiet-creek-leaf.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
L=62;s=Quiet('creek-leaf',L);s.kind='../out/quiet';RN=random.Random(7)
C=(1440,1080);K=1.2;D=1.0
S=lambda x,y:(1440+(x-C[0])*K,1080+(y-C[1])*K)
cam=[(0,(1440,1100,1.0)),(2.5,(1470,1120,1.05)),(10.5,(1670,1330,1.45)),(23,(1590,1745,2.15)),(41,(1570,1790,2.35)),(50,(1430,1745,1.8)),(62,(1420,1660,1.6))]
def cm(t):
    for (a,p),(b,q) in zip(cam,cam[1:]):
        if t<=b:return tuple(mix(i,j,ss(a,b,t)) for i,j in zip(p,q))
    return cam[-1][1]
import numpy as np
def smooth(t,w=2.2):
    v=[cm(max(0,min(L,t+w*(i-6)/6))) for i in range(13)];return tuple(sum(c)/13 for c in zip(*v))
s.cam=smooth
s.photo('background','creek',C,K,z=-50,depth=D)
FL=[]
def flow(nm,pts,d,P,z=-48):
    for q in 'ab':
        s.photo(f'{nm}-{q}','creek',C,K,z=z+(q=='b'),depth=D);s.inside([S(*p) for p in pts]);FL.append((f'{nm}-{q}',d,P,0 if q=='a' else P/2))
flow('rapids',[(60,1410),(300,1390),(600,1400),(740,1385),(900,1340),(1040,1290),(1200,1285),(1330,1300),(1190,1325),(1110,1390),(1100,1420),(1160,1445),(1090,1485),(900,1475),(780,1515),(690,1580),(560,1600),(480,1640),(400,1630),(270,1600),(60,1590)],(-52,17),2.6)
flow('pool',[(1130,1475),(1290,1452),(1440,1475),(1520,1498),(1610,1485),(1690,1425),(1860,1425),(1960,1440),(1900,1510),(1770,1570),(1690,1650),(1570,1690),(1505,1650),(1430,1590),(1380,1555),(1240,1555),(1140,1530)],(-44,18),4.2)
flow('channel',[(1525,1690),(1670,1670),(1690,1740),(1640,1810),(1700,1868),(1820,1885),(1860,1950),(1840,2010),(1600,1985),(1430,1970),(1390,1935),(1490,1905),(1525,1840)],(-14,44),3.4)
flow('falls',[(1420,2010),(1640,2010),(1840,2040),(1860,2200),(1000,2200),(990,2130),(1010,2070),(1090,2020),(1200,2055),(1330,2045)],(-56,24),2.2)
flow('low',[(540,1870),(700,1935),(830,1930),(880,2000),(780,1995),(700,2010),(560,2030),(400,1960),(390,1905)],(-26,16),4.6)
flow('left',[(-40,1620),(180,1600),(330,1640),(300,1690),(200,1770),(150,1850),(-40,1870)],(-40,18),3.8)
# grass and shade
for i,(x,y,k,a) in enumerate(((2350,1500,.55,.34),(2050,1750,.5,.32),(1230,1690,.42,.30),(2620,1900,.6,.3),(950,1560,.35,.26))):
    X,Y=S(x,y);s.put('leaf-shade',X,Y,k,whole=True,pivot=None,z=-20,depth=D,name=f'shade{i}',rate=2,f=(lambda i:lambda t:dict(x=26*noise(t,i,3)+12*noise(t,i+9,1.1),y=12*noise(t,i+4,2.6),turn=6*noise(t,i+30,3.2),sy=.6))(i));s.pin(1100,872);s.fade((lambda a,i:lambda t:a*(.75+.25*noise(t,i+50,5)))(a,i))
# a leaf: a small dark drop lies under it and carries it, so that it can turn flat on the water
def curve(P_,t):
    """smooth way through points (t, x, y)"""
    if t<=P_[0][0]:return P_[0][1:]
    if t>=P_[-1][0]:return P_[-1][1:]
    for i in range(len(P_)-1):
        a,b=P_[i],P_[i+1]
        if t<=b[0]:
            p,q=P_[max(0,i-1)],P_[min(len(P_)-1,i+2)];u=(t-a[0])/(b[0]-a[0]);h=b[0]-a[0];o=[]
            for c in(1,2):
                m0=(b[c]-p[c])/(b[0]-p[0]) if b[0]!=p[0] else 0;m1=(q[c]-a[c])/(q[0]-a[0]) if q[0]!=a[0] else 0
                o.append((2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*h*m0+(3*u*u-2*u**3)*b[c]+(u**3-u*u)*h*m1)
            return o
def leaf(nm,rig,size,way,turn,land,t0,t1,wob=None,sd=1):
    b=json.load(open(R+f'assets/{rig}/{rig}.rig.json'))['parts'][0];im=Image.open(R+f'assets/{rig}/{b["file"]}');k=size/max(im.size)
    x0,y0=S(*way[0][1:])
    def f(t):
        x,y=S(*curve(way,t));air=1-ss(land-.5,land+.25,t);w=wob(t) if wob else (0,0)
        fl=170*sin(1.7*(t-land)+.9)*air*min(1,max(0,land-t)/1.2)
        return dict(x=x-x0+fl+w[0],y=y-y0+w[1]+(3*sin(2*pi*t/2.3+sd) if t>land else 0),sy=mix(.40,.55+.35*sin(2.1*t+sd),air),sx=mix(1,.85,air),show=t0<=t<t1)
    kh=size/1750
    s.put('leaf-shade',x0,y0,kh,whole=True,pivot=None,z=4,depth=D,name=nm,rate=12,f=f);s.pin(1100,872);s.fade(lambda t:ss(t0,t0+1.2,t)*(1-ss(t1-.8,t1,t)),.4)
    s.put(rig,1090,872-9/kh/.4,k/kh,whole=True,pivot='mid',z=6,name=f'{nm}-leaf',rate=6,f=lambda t:dict(turn=turn(t)));s.pin(b['at'][0]-b['pin'][0]+im.size[0]/2,b['at'][1]-b['pin'][1]+im.size[1]/2);s.on(f'{nm}/{PART}')
from PIL import Image
PART=json.load(open(R+'assets/leaf-shade/leaf-shade.rig.json'))['parts'][0]['name']
A=[(2.2,2060,300),(5.5,1990,800),(9.5,1850,1440),(13,1780,1482),(16.5,1665,1555),(20,1580,1650),(22.6,1534,1738),(24,1530,1752),(41.2,1533,1756),(43.5,1560,1810),(46,1530,1895),(48.2,1430,1980),(49.6,1310,2050),(50.8,1170,2110),(52,1020,2170),(53,860,2260)]
hold=lambda t:ss(22.5,24,t)*(1-ss(41,42.5,t))
leaf('leaf-one','leaf-hawthorn',150,A,lambda t:mix(-60,40,ss(2,10,t))+110*ss(10,24,t)+hold(t)*9*noise(t,3,1.3)+34*ss(24,41,t)-230*ss(41,53,t),9.5,2.2,52.8,lambda t:(hold(t)*7*noise(t,5,.8),hold(t)*5*noise(t,6,.7)))
B=[(27,2060,1330),(31,1900,1425),(34.5,1740,1500),(38,1625,1610),(40.4,1578,1700),(41.3,1572,1722),(43,1590,1775),(45.4,1600,1860),(48,1540,1940),(50.4,1420,2010),(52,1290,2070),(53.4,1140,2130),(54.6,980,2230)]
leaf('leaf-two','leaf-fig',135,B,lambda t:200-9*(t-27)-60*ss(40,46,t)+170*ss(45,54,t),20,27,54.4,sd=3)
C_=[(50,2060,1330),(54,1905,1425),(57.5,1760,1500),(62,1640,1590)]
leaf('leaf-three','leaf-big',120,C_,lambda t:20+10*(t-50),20,50,70,sd=5)
# a ring where the leaf comes down
x,y=S(1850,1452);s.put('water-ripple',x,y,.1,whole=True,pivot='mid',z=3,depth=D,name='ring',rate=8,f=lambda t:dict(sx=.6+4.2*ss(9.4,12.5,t),sy=.45+2.6*ss(9.4,12.5,t),x=-50*max(0,t-9.5),y=14*max(0,t-9.5),show=9.4<t<12.6));s.fade(lambda t:.45*(1-ss(9.6,12.4,t)),.2)
# the sun really comes while the leaf waits: a gap in the leaves goes over the stone and the water, stops, and goes on
sun=lambda t:ss(25,30,t)*(1-ss(38.5,44,t))
s.paper('sun-host',1440,1080,1,-60,D,lambda t:dict(x=path([(24,960),(30,1610),(39,1640),(45,2250)],t)[0]-1440+14*noise(t,81,1.7),y=path([(24,1560),(30,1760),(39,1770),(45,1640)],t)[0]-1080+9*noise(t,82,1.9),sx=.55+.45*ss(25,31,t),sy=.5+.5*ss(25,31,t)),2);s.fade(0)
r=random.Random(3);wob=[r.uniform(.78,1.2) for _ in range(30)];N=18
for j in range(N):
    f=(1-j/N)**.75;P_=[(1440+640*f*wob[k]*cos(2*pi*k/30),1080+400*f*wob[k]*sin(2*pi*k/30)) for k in range(30)]
    ring=P_+[P_[0]];R_=[(-9000,-9000),(9000,-9000),(9000,9000),(-9000,9000),(-9000,-9000)]
    s.black(f'shade{j}',lambda t:.032*sun(t),z=3);s.cast[-1]['_']=s.cast[-1]['_'][:7]+(D,)+s.cast[-1]['_'][8:];s.inside(R_+ring[::-1]+[R_[0]],of='sun-host')
    if j%2==0:s.paper(f'sun{j}',1440,1500,2.4,3,D);s.inside(P_,of='sun-host');s.fade(lambda t:.034*sun(t))
s.beam('beam',1960,520,lambda t:.16*sun(t),z=10,depth=D,down=2150,n=14)
# the wood gets darker round the sun, so that the light is strong
s.black('dark',lambda t:.17*(1-sun(t)),z=2)
s.finish()
fn=R+'out/quiet-creek-leaf.scene.json';d=json.load(open(fn));n_={a for a,*_ in FL};d['keys']=[k for k in d['keys'] if k['who'] not in n_]
for nm,(dx,dy),P,ph in FL:
    t=-ph;d['keys'].append(dict(t=0,who=nm,fade=0 if ph==0 else 1,ease='step'))
    while t<L:
        at=lambda u:[round(dx*(u-.5),1),round(dy*(u-.5),1)]
        a=max(0,t);d['keys']+=[dict(t=round(a,3),who=nm,move=at((a-t)/P),ease='step'),dict(t=round(t+P-.004,3),who=nm,move=at(1),ease='linear')]
        for u,v in((.5,1),(1,0)):
            if t+u*P>0:d['keys'].append(dict(t=round(t+u*P,3),who=nm,fade=v,ease='linear'))
        t+=P
d['keys']=[k for k in d['keys'] if k['t']<=L];d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'))
