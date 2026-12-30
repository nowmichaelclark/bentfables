"""The script of scenes/quiet-cotton-lets-go.scene.json (B-053, B-054). It writes a draft, out/quiet-cotton-lets-go.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from math import atan2
L=67;s=Quiet('cotton-lets-go',L);s.kind='../out/quiet';RN=random.Random(5)
W=[(3,5.5,9,.45),(12,14.5,18.5,.65),(23,26,30.5,.8),(34,37.5,42,.95),(47,52.5,60,1.35),(60.5,63.5,69,.7)]
wind=lambda t:gust(t,W)*(1+.22*noise(t,3,.55)+.12*noise(t,4,.23))+.13*max(0,noise(t,5,1.7)+.3)+.05*noise(t,6,.5)
TG=52.2                 # it lets go
s.cam=lambda t:(mix(1330,1120,ss(8,50,t))-60*ss(TG,TG+4,t)+150*ss(59,68,t),mix(1010,1000,ss(8,50,t)),mix(1.32,1.12,ss(6,48,t))+.10*ss(59,69,t))
# the field, far and soft
for j,(dx,dy,f) in enumerate(((0,0,1),(16,8,.5),(-14,12,.34),(4,-18,.25))):
    s.photo(f'field{j}','ga-cotton',(1440,640),2.05,x=1440+dx,y=1215+dy,z=-50+j,depth=.35,f=lambda t:dict(x=5*noise(t,60,4)));s.fade(f)
# no level line between the field and the trees: high plants, here and there, soft
for j in range(7):
    up=18+17*j;P=[(x,1032-up*max(0,.35+.75*sin(x/(330+37*j)+j*1.9)+.45*sin(x/(83+9*j)+j))-16*abs(sin(x/31+j))) for x in range(-300,3300,30)]
    s.photo(f'plants{j}','ga-cotton',(1440+90*j-250,640),2.05,x=1440,y=1215-up,z=-45,depth=.35);s.fade(.30);s.inside(P+[(3300,1120+9*j),(-300,1120+9*j)])
s.black('dim',.22,z=-40)
K=1.3;BX,BY=1750,2290;PX,PY=1000,1278
sway=lambda t:-2.6*wind(t)+.5*noise(t,10,2.2)-.8*sin(2.4*t)*wind(t)*.3
s.put('photo-cotton-boll',BX,BY,K,whole=True,pivot=None,z=0,depth=1,name='boll',rate=10,f=lambda t:dict(turn=sway(t)));s.pin(PX,PY)
def on_boll(x,y,t):
    a=sway(t)*pi/180;u,v=(x-PX)*K,(y-PY)*K;return BX+u*cos(a)-v*sin(a),BY+u*sin(a)+v*cos(a)
AX,AY=868,196           # here it holds
N=4;DT=1/60
grow=lambda t:6+30*ss(4,7,t)+62*ss(12.5,16.5,t)+80*ss(24,28.5,t)+95*ss(35.5,40.5,t)+30*ss(42,47,t)+190*ss(48,52,t)
SIM=[];th,vt=112.,0.;x=v=None;fx=fy=0;rot=0;vr=0
for i in range(int(L/DT)+2):
    t=i*DT;w=max(0,wind(t));d=grow(t)*(1+.13*w+.05*noise(t,20,.5))
    want=180-(26+34*ss(40,260,d))*(1-min(1,w*1.25))+16*min(1.4,w)+7*noise(t,21,.42)*(.3+w)
    vt+=((want-th)*16-vt*3.4)*DT;th+=vt*DT
    ax,ay=on_boll(AX,AY,t)
    if t<TG:
        ex,ey=ax+d*cos(th*pi/180),ay+d*sin(th*pi/180)*1.0;rot=th-93;fx,fy=ex,ey;vx=-140.;vy=-60.
    else:
        q=t-TG;vx+=(-(500+170*sin(q*1.7))-vx)*1.6*DT;vy+=((40*sin(q*2.3+1)-34+20*q)-vy)*2*DT;fx+=vx*DT;fy+=vy*DT;rot+=(-34-26*sin(q*2.1))*DT;ex,ey=fx,fy
    SIM.append((ax,ay,ex,ey,th,d,rot,w))
def S(t,k):i=t/DT;a=min(len(SIM)-2,int(i));f=i-a;return SIM[a][k]*(1-f)+SIM[a+1][k]*f
def curve(u,t):
    """the string of cotton, from the boll (0) to the lock (1)"""
    ax,ay,ex,ey=[S(t,k) for k in range(4)]
    if t>=TG and u<=.5:       # what stays on the boll goes back, and it waves
        q=t-TG;r=30+130*2.718**(-q*2.6)+18*S(t,7);a=(195+20*S(t,7)-38*(1-min(1,S(t,7)))+9*noise(t,30,.33))*pi/180;return ax+r*2*u*cos(a),ay+r*2*u*sin(a)+10*u*u
    if t>=TG:                 # what goes away trails behind the lock
        q=t-TG;r=(1-u)*2*(60+110*2.718**(-q*1.1));a=(8+20*noise(t-.12*(1-u)*4,31,.6))*pi/180;return ex+r*cos(a),ey+r*sin(a)+14*sin(q*5+u*6)*(1-u)
    d=S(t,5);w=S(t,7);cx,cy=ax-.42*d,ay-.10*d-.10*d*min(1,w);wa=d*.045*w*sin(t*4.1-u*4)*sin(pi*u)
    return (1-u)**2*ax+2*u*(1-u)*cx+u*u*ex,(1-u)**2*ay+2*u*(1-u)*cy+u*u*ey+wa
OX,OY=52,89          # the part starts here in the figure
def jag(P,sd,amp=9,step=15):
    """a torn edge: thin teeth, as fibres"""
    q=random.Random(sd);o=[];n=len(P)
    for i in range(n):
        (x0,y0,c0),(x1,y1,_)=P[i],P[(i+1)%n];l=((x1-x0)**2+(y1-y0)**2)**.5
        if not c0:o.append((x0,y0));continue
        m=max(1,int(l/step));lo=0;nx,ny=(y1-y0)/l,-(x1-x0)/l
        for k in range(m):
            u=k/m;lo=.6*lo+.55*q.uniform(-1,1);a=amp*(lo+.7*q.uniform(-1,1)*(k%2));o.append((x0+(x1-x0)*u+nx*a,y0+(y1-y0)*u+ny*a))
    return o
def piece(nm,at,outs,z,f,g,rate=15):
    """a piece of the real cotton. outs: outlines, one on the other, so that the edge is soft"""
    s.put('photo-cotton-open',0,0,1,whole=True,pivot=None,z=-60,depth=1,name=f'{nm}-h',rate=rate,f=f);s.pin(at[0]+OX,at[1]+OY);s.fade(0)
    for j,P in enumerate(outs):
        s.put('photo-cotton-open',0,0,1,whole=True,pivot=None,z=z,depth=1,name=f'{nm}-{j}',rate=rate,f=f);s.pin(at[0]+OX,at[1]+OY);s.inside([(x+OX,y+OY) for x,y in P],of=f'{nm}-h');s.fade(g,.2)
def tube(cx,cy,a,b,sd):return jag([(cx-a,cy-b*.8,1),(cx+a,cy-b*.8,1),(cx+a,cy+b*.8,1),(cx-a,cy+b*.8,1)],sd,b*.22,a/4)
SRC=[(470,820),(420,760),(520,900),(380,740),(620,960),(450,880)]
# the string: three thin strands of short pieces, thinner when it gets longer
for st,(e,thin,op) in enumerate(((0,1,.95),(1,.45,.6),)):
    for i in range(N):
        u0,u1=i/N,(i+1)/N;cx,cy=SRC[(i+st*2)%6]
        def f(t,u0=u0,u1=u1,i=i,e=e,thin=thin,st=st):
            lo,hi=(u0,min(u1,.5)) if u1<=.5 else (max(u0,.5001),u1)
            def pt(u):
                x,y=curve(u,t);b=e*sin(pi*u)*(8+.05*S(t,5))*(1+.5*sin(t*1.3+u*4+st));return x+b*.3,y+b
            x0,y0=pt(lo);x1,y1=pt(hi);l=((x1-x0)**2+(y1-y0)**2)**.5;d=S(t,5) if t<TG else 330+60*min(4,t-TG);u=(u0+u1)/2
            w_=mix(.40,.10,ss(20,380,d))*(1+1.5*abs(2*u-1)**3)*(1+.25*sin(i*2.4+st))*thin
            return dict(x=(x0+x1)/2,y=(y0+y1)/2,turn=(atan2(y1-y0,x1-x0)*180/pi)%360,sx=max(.06,l/165),sy=max(.05,w_))
        piece(f'string{st}{i}',(cx,cy),[tube(cx,cy,118,60,i+10*st),tube(cx,cy,108,42,i+50+10*st)][:1],4,f,lambda t,op=op:op*mix(.25,1,ss(90,230,S(t,5))),6)
# where it is torn out, the cotton stands up as a small cone
piece('cone',(437,950),[jag([(425,850,1),(455,850,1),(500,915,1),(500,960,1),(470,1000,0),(445,1062,0),(425,1062,0),(405,1000,1),(372,955,1),(378,910,1)],j,9,7) for j in(1,)],3,
      lambda t:dict(x=S(t,0)+16,y=S(t,1)+20,turn=mix(S(t,4),180,.45)-90+(10*noise(t,33,.4)*(t>TG)),sx=mix(.5,.95,ss(10,200,S(t,5))),sy=mix(.4,1.25,ss(10,300,S(t,5)))*(1-.25*ss(TG,TG+1,t))),.95,5)
# the lock: four thin pieces of real cotton, one after the other, each a little later than the one before
OUT=dict(a=[(550,598,1),(620,700,1),(680,820,1),(730,930,1),(752,1120,0),(560,1124,0),(300,1010,0),(290,860,1),(400,700,1)],
b=[(110,560,1),(230,600,1),(310,700,1),(300,800,0),(200,830,0),(80,820,0),(-10,690,0),(20,600,0)],
c=[(400,740,1),(500,800,1),(550,900,1),(560,1010,0),(440,1075,0),(320,990,0),(290,870,0),(320,790,1)],
d=[(620,860,1),(700,880,1),(752,960,1),(760,1124,0),(640,1115,0),(545,1050,0),(530,940,1)])
#   piece: its point nearest to the boll, how far out it lies, size across and along, delay, side, thickness
PC=[('a',(545,640),0,.40,.40,0,0,.62),('b',(150,600),62,.52,.62,.16,-22,.58),('c',(430,780),104,.50,.60,.30,20,.60),('d',(640,890),150,.50,.62,.46,-6,.52)]
def lockpose(t,off,kx,ky,late,side,j):
    q=max(0,t-TG);a=max(0,t-late) if t<TG or q>late else TG-.02;d=S(t,5);w=S(a,7)
    g=mix(.10,1,ss(4,215,d));st=(1+.55*w+.16*noise(t-late,50+j,.7))*g        # the wind makes it long and thin
    an=S(a,4)+(6*sin(5.1*t-1.3*j)*w+6*noise(t-late,60+j,.5))*(.4+.3*j)
    ex,ey=S(t,2),S(t,3)
    if q:an=S(TG-.02,4)+q*(-30+4*j)+13*noise(t,60+j,.5)*(1+j);st=g*(1.7-.35*ss(0,1.6,q));side=side*(1+.4*min(q,3));off=off*(1-.10*ss(.2,2,q))
    ca,sa=cos(an*pi/180),sin(an*pi/180);z=1-.32*ss(TG,TG+4,t);ln=(off*st*1.05-.88*min(d,190)*(1-ss(120,250,d))*(q==0))*z;sd=side*g*(1+.5*sin(t*2.1+j*2)*w)*z
    return dict(x=ex+ca*ln-sa*sd,y=ey+sa*ln+ca*sd,turn=an-91+(5+4*j)*sin(3.3*t-j),sx=max(.03,kx*g*z*(1-.30*min(1,w)*(q==0)+.22*ss(0,1.5,q)*(1+.4*sin(q*3+j)))),sy=max(.03,ky*st*z))
for j,(n,at_,off,kx,ky,late,side,op) in enumerate(PC):
    f=lambda t,a=(off,kx,ky,late,side,j):lockpose(t,*a)
    pale=lambda t:1-.45*ss(TG+.5,TG+4,t)
    cx,cy=[sum(p[i] for p in OUT[n])/len(OUT[n]) for i in(0,1)];small=[(cx+(x-cx)*.70,cy+(y-cy)*.80,1) for x,y,c in OUT[n]]
    s.put('photo-cotton-open',0,0,1,whole=True,pivot=None,z=-60,depth=1,name=f'lock{n}-h',rate=6,f=f);s.pin(at_[0]+OX,at_[1]+OY);s.fade(0)
    for m,(P,o) in enumerate(((jag(OUT[n],70+j,34,6),op*.62),(jag(small,80+j,30,7),op*.75))):
        s.put('photo-cotton-open',0,0,1,whole=True,pivot=None,z=6+(3-j),depth=1,name=f'lock{n}-{m}',rate=6,f=f);s.pin(at_[0]+OX,at_[1]+OY);s.inside([(x+OX,y+OY) for x,y in P],of=f'lock{n}-h');s.fade(lambda t,o=o:o*pale(t),.3)
s.finish()
