import os,sys;from pathlib import Path;R0=Path(__file__).resolve().parents[4];S0=str(R0/'tools/shots/scenes/parts_b053')+'/';sys.path[:0]=[str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys;sys.argv=sys.argv[:1];pass
from quiet import *
L=74;s=Quiet('attic-dust',L);s.kind='../out/quiet';RN=random.Random(18)
CAM=[(0,(1500,960,1.12)),(8,(1500,950,1.16)),(26,(1340,860,2.0)),(42,(1260,930,2.35)),(50,(1200,1000,2.3)),(61,(700,1430,2.7)),(74,(760,1400,2.3))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.5*(i-5)))) for i in range(11)]))
s.photo('background','attic-room',(1440,1080),1,z=-50,depth=1)
sun=lambda t:ss(6,15,t)*(1-.30*ss(29,32,t)*(1-ss(33,37,t)))*(1-.93*ss(63,71,t))
DR=[(37.5,40.5,47,1.0)];air=lambda t:gust(t,DR)
for i,(o,foot,a) in enumerate(([[(1335,600),(1700,600),(1700,880),(1690,1230),(1590,1230),(1590,720),(1440,720),(1440,1000),(1430,1240),(1335,1240)],(1515,600),.5],[[(2090,600),(2510,590),(2500,1210),(2430,1230),(2420,710),(2200,710),(2190,1230),(2100,1230)],(2300,600),.5])):
    s.plant(f'curtain{i}','attic-room',(1440,1080),1,o,foot,(lambda i,a:lambda t:dict(turn=a*(.2*noise(t,i,2.4)+1.6*air(t)*(.6+.6*noise(t,i+9,.9)))))(i,a),z=-49,depth=1,rate=4)
s.black('room-dark',lambda t:.24+.10*sun(t),z=-40)
# the beam: from the high window down to the keys of the piano. The bars of the window make gaps in it
W0,W1,H0,H1=1772,2030,96,322
def panes(k=0):
    xs=[W0,(W0+W1)/2-9,(W0+W1)/2+9,W1];return [(xs[0]+k,xs[1]-k),(xs[2]+k,xs[3]-k)]
KEYS=lambda t:(mix(560,690,t/L),mix(1500,1440,t/L))
BX,BY=620,1480      # where the middle of the light falls
def quad(a,b,g,e=0):
    """one pane as a band of light: a, b are x at the window, g is how much smaller it is"""
    m0=(W0+W1)/2;u=(a-m0)/(W1-W0),(b-m0)/(W1-W0);c=(u[0]+u[1])/2;h=(u[1]-u[0])/2*g
    top=[(m0+(c-h)*(W1-W0),H0+30*(1-g)),(m0+(c+h)*(W1-W0),H1-30*(1-g))];wide=640
    end=[(BX+(c-h)*wide-70,BY-150*g+(c-h)*-120),(BX+(c+h)*wide+70,BY+150*g+(c+h)*-120)]
    return [top[0],(top[0][0],top[1][1]) if 0 else (top[1][0],top[0][1]),(top[1][0],top[1][1]),end[1],(end[0][0]*.5+end[1][0]*.5-40,end[1][1]+20),end[0]]
n=0
for a,b in panes():
    for j in range(9):
        g=1-j/10;s.paper(f'beam{n}',1440,1080,2.6,-20,1,None,1);s.inside(quad(a,b,g));s.fade(lambda t:.030*sun(t));n+=1
# light on the keys and the wood: two soft pools
for i,(cx,cy,w,h,g_,sl) in enumerate(((BX+10,BY,330,120,.045,-.42),(BX-60,BY-170,250,90,.022,-.40),(BX+250,1700,220,70,.02,-.1))):
    r=random.Random(i);wob=[r.uniform(.88,1.12) for _ in range(28)]
    for j in range(9):
        f=1-j/10.5;s.paper(f'pool{i}-{j}',1440,1080,2.6,-19,1,None,1);s.inside([(cx+w*f*wob[k]*cos(2*pi*k/28),cy+h*f*wob[k]*sin(2*pi*k/28)+sl*w*f*wob[k]*cos(2*pi*k/28)) for k in range(28)]);s.fade((lambda g_:lambda t:g_*sun(t)*(1 if g_>.03 else .9))(g_))
s.finish()
fn=R+'out/quiet-attic-dust.scene.json';d=json.load(open(fn));dot='../assets/confetti-dot/confetti-dot.rig.json'
def key(t,who,ease='linear',**k):
    if t<=L:d['keys'].append(dict(t=round(max(0,t),2),who=who,**k,ease=ease))
def inbeam(x,y):
    """0 outside of the beam, 1 in its middle"""
    A=((W0+W1)/2,(H0+H1)/2);B=(BX,BY);dx,dy=B[0]-A[0],B[1]-A[1];LL=dx*dx+dy*dy;u=((x-A[0])*dx+(y-A[1])*dy)/LL
    if u<0 or u>1:return 0
    p=(A[0]+dx*u,A[1]+dy*u);v=((x-p[0])*-dy+(y-p[1])*dx)/LL**.5;w=mix(135,330,u);e=abs(v)/w;gap=1-.8*max(0,1-abs(v)/(w*.07));return max(0,1-ss(.72,1.0,e))*gap
N=230
for i in range(N):
    u=RN.random();A=((W0+W1)/2,(H0+H1)/2);w=mix(135,330,u);v=RN.uniform(-1.5,1.5)*w;dx,dy=BX-A[0],BY-A[1];q=(dx*dx+dy*dy)**.5
    x0,y0=A[0]+dx*u-dy/q*v,A[1]+dy*u+dx/q*v;big=i%13==0;r=RN.uniform(6,9) if big else RN.choice((1.8,2.2,2.6,3.2,4.2));sd=500+i*3;w_=f'mote{i}';per=RN.uniform(1.5,4);ph=RN.uniform(0,6.28);al=.22 if big else RN.uniform(.55,1.0);swx,swy,sr,ss_=RN.uniform(-1,1),RN.uniform(-1,1),RN.uniform(40,190),RN.uniform(.8,1.7)
    d['cast'].append(dict(name=w_,rig=dot,at=[round(x0),round(y0)],scale=round(r*2/671,4),z=-10 if i%2 else -12,pin=[341,340]))
    def pos(t):
        x=46*noise(t,sd,7)+22*noise(t,sd+1,3.1);y=40*noise(t,sd+2,6)+2.2*(t-37)*(.4+.6*(r<3))
        z=ss(38.2,41,t);
        if z:
            k=t-38.2;e=2.718**(-max(0,k)*.17);an=ss_*2.6*(1-e)*3+ph;x+=z*(-150*(1-e)+sr*(cos(an)-cos(ph)));y+=z*(-130*(1-e)*(.6+.4*swy)+sr*.6*(sin(an)-sin(ph)))
        return x,y
    T=[];t=0
    while t<=L:T.append(t);t+=.5 if 38<=t<50 else 2.0
    lf=None
    for t in T:
        x,y=pos(t);key(t,w_,'inout' if not 38<=t<50 else 'linear',move=[round(x),round(y)])
        f=al*inbeam(x0+x,y0+y)*sun(t)*(.72+.28*sin(2*pi*t/per+ph));f=0 if f<.03 else round(f,2)
        if f!=lf or f:key(t,w_,fade=f)
        lf=f
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))
