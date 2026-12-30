"""The script of scenes/quiet-mushroom-lifts.scene.json (B-053, B-054). It writes a draft, out/quiet-mushroom-lifts.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np
L=68;s=Quiet('mushroom-lifts',L);s.kind='../out/quiet';RN=random.Random(4);X=json.load(open(S0+'leafx.json'))['X'];g=np.asarray(Image.open(R+'assets/bg-moss/parts/bg.png').convert('L')).astype(float)
D=10.;night=lambda t:(1+cos(2*pi*(t-3)/D))/2          # 1 in the middle of a night: 3, 13, 23 ... s
NG=[(.8,5.2,60),(10.6,15.6,150),(20.5,25.6,190),(30.4,35.8,190),(40.6,45.6,130),(50.8,55.4,90)]
H=lambda t:sum(h*ss(a,b,t) for a,b,h in NG)+.9*t     # it grows in the wet nights, and nearly not by day
HM=H(L);GY=1262;MX=1440
s.cam=lambda t:(mix(1450,1490,ss(12,50,t)),mix(1120,905,ss(10,52,t)),mix(2.15,1.38,ss(9,54,t)))
moss=lambda nm,z,f=None,rate=5,at=(1440,1080):s.photo(nm,'moss',at,1,x=at[0],y=at[1],z=z,depth=1,f=f,rate=rate)
def black(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=(1440,1080,1,q[3],lambda t:dict(sx=80,sy=20),{},False,1,1);s.inside(pts,of=of)
moss('back',-50)
# the front edge of the moss: the real outline of its small stars near one line
def edge(x0,x1,y0,step=5,up=95,lv=118):
    o=[]
    for x in range(x0,x1,step):
        y=y0+14*sin(x/61)+9*sin(x/23)
        while y>y0-up and g[int(y),int(x)]>lv*(.92+.1*sin(x/40)):y-=2
        o.append((x,y))
    return o
moss('front',5);s.inside([(-900,3400)]+[(-900,GY)]+edge(20,2860,GY)+[(3800,GY),(3800,3400)])
# the moss swells, opens, and closes round the stem
sw=lambda t:ss(0,70,H(t))*(1-.72*ss(230,560,H(t)))
for nm,x0,x1,px,sd in(('left',1120,1452,1130,-1),('right',1428,1770,1760,1)):
    op=(lambda sd:lambda t:dict(turn=sd*(-9*ss(20,75,H(t))+14*ss(75,250,H(t))-9*ss(330,700,H(t)))+.4*noise(t,sd+3,.8),y=-46*sw(t)-20*ss(450,800,H(t)),sy=1+.16*sw(t)))(sd)
    moss(nm+'-h',-60,op,5,(px,1345));s.fade(0);E_=edge(x0,x1,GY+4)
    for j,(o,lowest) in enumerate(((.55,1420),(.55,1375),(.6,1330))):
        moss(f'{nm}{j}',6,op,5,(px,1345));s.fade(o);s.inside([(x0+14*j,GY+40)]+E_[3*j:len(E_)-3*j or None]+[(x1-14*j,GY+40)]+[(x,GY+40+(lowest-GY-40)*max(0,sin(pi*(x-x0)/(x1-x0)))**.6+13*sin(x/17+j)) for x in range(x1-25,x0,-25)],of=nm+'-h')
# small tufts move: time goes fast
for i,(x,y,r) in enumerate(((760,985,150),(1090,1150,130),(2260,900,150),(1960,1130,120),(520,1230,140),(2520,1050,140),(1330,1290,90),(1640,1330,100))):
    f=(lambda i:lambda t:dict(turn=3.2*noise(t,20+i,.9)+2.4*sin(2*pi*(t+i)/D),sy=1+.05*noise(t,40+i,1.7)))(i)
    z=7 if y>1200 else -48
    moss(f'tuft{i}-h',-60,f,4,(x,y+r*.8));s.fade(0)
    for j in(0,1):moss(f'tuft{i}-{j}',z,f,4,(x,y+r*.8));s.fade(.5);s.inside([(x+r*(1-.22*j)*(1+.16*(k%2))*cos(2*pi*k/26),y+r*(.8-.18*j)*(1+.16*(k%2))*sin(2*pi*k/26)) for k in range(26)],of=f'tuft{i}-h')
# small stars of moss grow in front of the foot
for i,(sx_,sy_,x,dy,a,b,w_) in enumerate(((1310,1140,1405,48,24,46,120),(960,1130,1500,56,34,56,110),(1290,1130,1462,74,42,60,130))):
    f=(lambda a,b,i:lambda t:dict(y=95*(1-ss(a,b,t)),sy=.45+.6*ss(a,b,t),turn=2*noise(t,80+i,1.1)))(a,b,i)
    s.photo(f'star{i}-h','moss',(sx_,sy_+60),1.05,x=x,y=GY+dy,z=-60,depth=1,f=f,rate=5);s.fade(0)
    for j,(o,c) in enumerate(((.5,1),(.55,.86),(.6,.72))):
        w=w_*c;s.photo(f'star{i}{j}','moss',(sx_,sy_+60),1.05,x=x,y=GY+dy,z=8,depth=1,f=f,rate=5)
        s.inside(edge(int(sx_-w),int(sx_+w),sy_+22,5,120,108)+[(sx_+w*cos(pi*k/14),sy_+22+(78*c+9*sin(k*2.3))*sin(pi*k/14)) for k in range(1,14)],of=f'star{i}-h');s.fade(lambda t,a=a,o=o:o*ss(a-1,a+2,t))
# the mushroom
OX,OY=152,139
kk=lambda t:mix(.33,.66,(H(t)/HM)**.8);top=lambda t:GY+26-H(t)
lean=lambda t:2.2*sin(2*pi*(t-6)/D)*ss(100,400,H(t))+1.2*noise(t,60,2.1)
s.put('photo-mushroom-round',MX,GY,1,whole=True,pivot=None,z=0,depth=1,name='mushroom',rate=8,f=lambda t:dict(y=26-H(t)+0*t,sx=kk(t),sy=kk(t)*(1.04-.06*ss(200,700,H(t))),turn=lean(t)*.5));s.pin(500+OX,2+OY)
# its shade goes round it with the sun, low on the moss
for j in range(5):
    q=1-j*.15;P=[(1440+210*q*cos(2*pi*k/24),1080+58*q*sin(2*pi*k/24)) for k in range(24)]
    f=lambda t:dict(x=MX-1440+230*sin(2*pi*(t-8)/D),y=GY-1080+4,sx=.5+.9*ss(60,600,H(t)));s.paper(f'low{j}-h',1440,1080,1,-60,1,f,3);s.fade(0);black(f'low{j}',-2,P,lambda t:.10*(1-night(t))*ss(40,260,H(t)),f'low{j}-h')
# the leaf: it lies on the moss, the mushroom carries it, then its own weight takes it
LC=(1650,668);T1=45.2
slip=lambda t:7*ss(31,35,t)+13*ss(35.5,39.5,t)+22*ss(41,44.6,t)+30*max(0,min(1,(t-44.6)/(T1-44.6)))**2
def lpos(t):
    lie=(MX+18,GY-34-46*sw(t),-7.,.40);y=top(t);RR=1019*kk(t)/2;ph=slip(t)*pi/180;w=ss(38,95,H(t))
    on=(MX+RR*1.02*sin(ph)+6,y+RR*.92*(1-cos(ph))-10,slip(t)*.95-7+3.4*noise(t,70,1.6)+4*sin(2*pi*t/D)*ss(60,200,H(t)),.40+.13*ss(60,300,H(t)))
    p=[mix(a,b,w) for a,b in zip(lie,on)]
    if t>T1:
        q=t-T1;a=lpos(T1);u=min(1,q/.55);e=(2055,1318,14.,.36);b=2.718**(-max(0,q-.55)*4)*abs(sin(max(0,q-.55)*9))
        p=[mix(a[0],e[0],u),mix(a[1],e[1],u*u)-(26*b if q>.55 else 0),mix(a[2],96 if u<.6 else 96-(u-.6)/.4*82,min(1,u*1.6)) if u<1 else 14+5*b+2*noise(t,71,1.5),mix(a[3],e[3],u)]
    return p
KL=2.75
def lf(dx=0,dy=0,sq=1):
    def f(t):x,y,a,v=lpos(t);return dict(x=x-1440+dx,y=y-1080+dy,turn=a-8,sx=KL*(1+.03*noise(t,72,3)),sy=KL*v*sq*(1+.05*sin(2*pi*t/D)))
    return f
zl=9
def host(nm,f):s.photo(nm,'leaves-ground',LC,1,x=1440,y=1080,z=-60,depth=1,f=f,rate=12);s.fade(0)
for i,(dx,dy,o) in enumerate(((6,14,.26),(12,30,.18))):host(f'ls{i}-h',lf(dx,dy));black(f'ls{i}',zl-1,X,o,f'ls{i}-h')
host('leaf-h',lf());s.photo('leaf','leaves-ground',LC,1,x=1440,y=1080,z=zl,depth=1,f=lf(),rate=12);s.inside(X,of='leaf-h');black('leaf-tone',zl+1,X,.05,'leaf-h')
# days and nights: shadows of trees go over, and the light comes and goes
for tr,(o,w,sl) in enumerate(((-.12,330,300),(.24,460,360))):
    for j in range(14):
        q=1.35-j*.093
        f=lambda t,o=o:dict(x=1900*(((t-3)%D)/D*2-1+o))
        nm=f'trunk{tr}-{j}';s.paper(nm+'-h',1440,1080,1,-60,1,f,2);s.fade(0)
        black(nm,20,[(1440-w*q/2+sl,-900),(1440+w*q/2+sl,-900),(1440+w*q/2-sl,3100),(1440-w*q/2-sl,3100)],lambda t:.048*(ss(1.2,3,(t-3)%D)*(1-ss(7,8.8,(t-3)%D)))*(t>3),nm+'-h')
s.black('night',lambda t:.02+.62*night(t)**1.6,z=25)
s.finish()
