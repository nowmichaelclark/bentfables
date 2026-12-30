import os,sys;from pathlib import Path;R0=Path(__file__).resolve().parents[4];S0=str(R0/'tools/shots/scenes/parts_b053')+'/';sys.path[:0]=[str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys;sys.argv=sys.argv[:1];pass
from quiet import *
from PIL import Image
import numpy as np
L=72;s=Quiet('web-light',L);s.kind='../out/quiet';RN=random.Random(5)
K=2.0;PX,PY=825,850;WX,WY=1500,1080          # the middle of the web stands on WX, WY
W=lambda x,y:(WX+(x-PX)*K,WY+(y-PY)*K)
cam=[(0,(1440,2230,1.42)),(9,(1420,2080,1.38)),(24,(1470,1180,1.30)),(42,(1500,1080,1.36)),(58,(1480,1040,1.22)),(72,(1440,1000,1.12))]
def cm(t):
    for (a,p),(b,q) in zip(cam,cam[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return cam[-1][1]
s.cam=lambda t:tuple(sum(c)/13 for c in zip(*[cm(max(0,min(L,t+.45*(i-6)))) for i in range(13)]))
# the wood behind: moss that the camera saw out of focus, large and dark
s.photo('background','moss',(2050,330),4.2,x=1440,y=1300,z=-50,depth=.35,f=lambda t:dict(x=30*noise(t,1,9),y=20*noise(t,2,8)))
s.black('wood-dark',lambda t:.80-.26*ss(12,28,t)*(1-ss(54,68,t)),z=-45)
for i in range(6):
    s.put('leaf-shade',700+i*390,700+(i*577)%1500,1.0+.2*(i%3),whole=True,pivot=None,z=-44,depth=.5,name=f'shade{i}',rate=1,flip=i%2>0,f=(lambda i:lambda t:dict(x=90*noise(t,i,5),y=60*noise(t,i+9,4.4),turn=9*noise(t,i+20,6)))(i));s.pin(1100,872);s.fade(.5)
HIT=44.0;WS=[(12,14.5,19,.35),(30,32.5,38,1.0),(60,62.5,68,.5)]
hx,hy=1105,470
def sway(t):
    g=gust(t,WS);u=max(0,t-HIT);k=2.718**(-u*1.5)*sin(2*pi*3.1*u) if t>HIT else 0
    return dict(x=16*g*(1+.35*noise(t,3,.5))+3*noise(t,4,2.2)+7*k,y=-5*g+2*noise(t,5,2.6)+10*k,sx=1-.022*g-.004*noise(t,6,1.7),sy=1+.008*g+.005*k,turn=.5*g*(1+.3*noise(t,7,.7))+.12*noise(t,8,2.4)+.35*k)
sp=lambda t:-3+2.5*noise(t,11,2.8)+6*gust(t,WS)*noise(t,12,.45)+17*(ss(HIT+.35,HIT+.75,t)-.45*ss(HIT+1.9,HIT+2.2,t)-.55*ss(HIT+7,HIT+8.4,t))
def web(nm,z,rate):
    s.put('web-orb',WX,WY,K,whole=True,pivot=None,z=z,depth=1,name=nm,rate=rate,f=sway,parts={'spider':dict(rate=rate,f=lambda t:dict(turn=sp(t)))});s.pin(PX,PY)
web('web-dim',0,6);s.fade(lambda t:.05+.05*ss(20,30,t)*(1-ss(52,66,t)))
# the sun comes through a gap in the leaves: a soft patch that shows the web, and moves up
LP=[(5,(900,2750,.45)),(12,(1200,2350,.75)),(24,(1500,1250,1.0)),(32,(1500,1100,1.45)),(48,(1450,1050,1.4)),(58,(1350,820,.8)),(70,(1560,1000,.16))]
def lp(t):
    for (a,p),(b,q) in zip(LP,LP[1:]):
        if t<=b:
            u=max(0,min(1,(t-a)/(b-a)));return [mix(i,j,u) for i,j in zip(p,q)]
    return LP[-1][1]
lit=lambda t:ss(5,12,t)*(1-.35*ss(62,71,t))
def lpp(t):
    v=[lp(max(0,min(L,t+.5*(i-4)))) for i in range(9)];x,y,k=(sum(c)/9 for c in zip(*v));return x+40*noise(t,31,3),y+30*noise(t,32,3.4),k
s.paper('sun',1440,1080,1,-60,1,lambda t:dict(x=lpp(t)[0]-1440,y=lpp(t)[1]-1080,sx=lpp(t)[2],sy=lpp(t)[2]*.85),1);s.fade(0)
N=11;wob=[RN.uniform(.8,1.2) for _ in range(30)]
for j in range(N):
    f=(1-j/N)**.8;web(f'web{j}',1,6);s.inside([(1440+1150*f*wob[k]*cos(2*pi*k/30),1080+1150*f*wob[k]*sin(2*pi*k/30)) for k in range(30)],of='sun');s.fade(lambda t:.24*lit(t))
# the spokes: the photo lost them, but the kinks of the spiral show where they ran, and all of them meet at the spider
SP=[((284,8),(361,258)),((468,15),(430,256)),((660,70),(498,290)),((735,325),(545,370)),((750,450),(565,447)),((700,770),(500,540)),((567,836),(480,596)),((373,940),(384,620)),((172,913),(311,625)),((53,740),(290,530)),((28,262),(246,346)),((107,82),(235,226))]
SP=sorted(SP,key=lambda p:np.arctan2(p[0][1]-415,p[0][0]-403));s.paper('spoke-host',WX,WY,K,-60,1,sway,6);s.pin(PX,PY);s.fade(0)
for q,(w,g_) in enumerate(((1.7,.30),(.9,.42))):
    P_=[]
    for (x1,y1),(x2,y2) in SP:
        tx,ty=x1*2.048,y1*2.048;an=np.arctan2(ty-415*2.048,tx-403*2.048);h=(403*2.048+95*cos(an),415*2.048+95*sin(an));nx,ny=-sin(an)*w,cos(an)*w
        c0=(403*2.048,415*2.048);P_+=[c0,(h[0]+nx,h[1]+ny),(tx+nx*.6,ty+ny*.6),(tx-nx*.6,ty-ny*.6),(h[0]-nx,h[1]-ny)]
    s.paper(f'spokes{q}',1440,1080,2.4,0,1);s.inside(P_,of='spoke-host');s.fade((lambda g_:lambda t:g_*ss(17,30,t)*(1-ss(50,63,t)))(g_))
# dew: beads on the threads. A bead shines when the sun is on it, and twinkles
im=np.asarray(Image.open(R+'assets/web-orb/parts/body.png').convert('RGBA')).astype(float);A=im[:,:,3]*im[:,:,0]/255
ys,xs=np.nonzero(A>225);idx=list(range(len(xs)));RN.shuffle(idx);bd=[]
for i in idx:
    x,y=xs[i],ys[i]
    if 60<x<1480 and 40<y<1900 and all((x-a)**2+(y-b)**2>75**2 for a,b in bd) and (x-PX)**2+(y-PY)**2>170**2:bd.append((x,y))
    if len(bd)>=46:break
def ride(x,y):
    dx,dy=(x-PX)*K,(y-PY)*K
    def f(t):
        q=sway(t);a=q['turn']*pi/180;u,v=dx*q['sx'],dy*q['sy'];return q['x']+u*cos(a)-v*sin(a)-dx,q['y']+u*sin(a)+v*cos(a)-dy
    return f
for i,(x,y) in enumerate(bd):
    X,Y=W(x,y);r=RN.choice((4,5,5,6,7,9));g=ride(x,y);per=RN.uniform(2.2,5);ph=RN.uniform(0,6)
    def br(t,X=X,Y=Y,per=per,ph=ph):
        a,b,k=lpp(t);d=((X-a)**2+((Y-b)/.85)**2)**.5/(1150*k);return lit(t)*max(0,1-ss(.45,1.0,d))*(.62+.38*sin(2*pi*t/per+ph))
    s.put('confetti-dot',X,Y,2*r,pivot='mid',z=3,depth=1,name=f'dew{i}',rate=3,f=(lambda g:lambda t:dict(x=g(t)[0],y=g(t)[1]))(g));s.fade(br,.7)
# one drop falls from the twig above on the web, and the web shakes
X,Y=W(hx,hy)
s.put('confetti-dot',X,Y,20,pivot='mid',z=4,depth=1,name='falling',rate=30,f=lambda t:dict(y=-2600*max(0,HIT-t)**1.6 if t<HIT else 1500*max(0,t-HIT-.55)**2+ride(hx,hy)(t)[1]*(t<HIT+.55),x=ride(hx,hy)(t)[0] if HIT<=t<HIT+.55 else 0,sy=1.5 if t<HIT else 1.1,show=HIT-1.1<t<HIT+1.9))
# dust in the light
for i in range(22):
    x,y=RN.uniform(500,2400),RN.uniform(200,2100);sd=i+60;r=RN.uniform(3,7)
    s.put('confetti-dot',x,y,r,pivot='mid',z=RN.choice((-3,6)),depth=RN.uniform(.7,1.3),name=f'dust{i}',rate=1,f=(lambda sd:lambda t:dict(x=130*noise(t,sd,6)-60*gust(t,WS),y=-9*(t-36)+70*noise(t,sd+40,5)))(sd))
    s.fade((lambda sd:lambda t:.34*ss(20,28,t)*(1-ss(54,64,t))*(.55+.45*noise(t,sd+80,2.5)))(sd),1)
s.black('dark',lambda t:.7*(1-ss(0,4,t))+.55*ss(67,72,t),z=20)
s.finish()
