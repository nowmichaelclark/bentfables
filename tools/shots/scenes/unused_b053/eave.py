import os,sys;from pathlib import Path;R0=Path(__file__).resolve().parents[4];S0=str(R0/'tools/shots/scenes/parts_b053')+'/';sys.path[:0]=[str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys;sys.argv=sys.argv[:1];pass
from quiet import *
from math import exp,log
L=72;s=Quiet('last-drop',L);s.kind='../out/quiet';RN=random.Random(12)
CAM=[(0,(1480,1080,1.04)),(8,(1500,1090,1.10)),(24,(1520,1050,3.0)),(38,(1500,1010,4.6)),(53,(1492,975,7.6)),(57,(1492,985,7.2)),(69,(1460,1080,1.12)),(72,(1450,1080,1.08))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:
            u=ss(a,b,t);z=exp(mix(log(p[2]),log(q[2]),u));w=(1/p[2]-1/z)/(1/p[2]-1/q[2]);return [mix(p[0],q[0],w),mix(p[1],q[1],w),z]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.35*(i-5)))) for i in range(11)]))
s.photo('background','ga-cabin',(1440,1080),1,z=-50,depth=1)
rain=lambda t:1-ss(10,25,t)
sun=lambda t:ss(40,52,t)
WS=[(1,4,9,.8),(15,18,23,.6),(34,37,42,.4),(58,61,67,.7)]
for i,(o,foot,a) in enumerate(([[(2900,560),(2500,560),(2200,520),(2040,640),(2100,720),(2300,790),(2500,830),(2900,800)],(2900,660),.8],[[(2900,330),(2500,350),(2100,300),(1900,360),(1960,440),(2100,520),(2500,560),(2900,540)],(2900,430),.7],[[(-60,620),(120,600),(330,660),(400,760),(300,840),(120,860),(-60,860)],(-60,740),1.0],[[(-60,1230),(100,1190),(280,1240),(330,1400),(200,1500),(-60,1500)],(-60,1400),.9])):
    s.plant(f'bough{i}','ga-cabin',(1440,1080),1,o,foot,(lambda i,a:lambda t:dict(turn=a*(.35*noise(t,i,1.7)+.9*gust(t-i*.2,WS)*(.7+.6*noise(t,i+20,.5))+.3*rain(t)*noise(t,i+40,.35))))(i,a),z=-49,depth=1,rate=4)
# a grey day, and then the sun on the roof and the grass
s.black('grey',lambda t:.36-.34*sun(t),z=5)
def pool(nm,x,y,w,h,g,n=12,slant=0,seed=1):
    r=random.Random(seed);wob=[r.uniform(.82,1.18) for _ in range(26)]
    for j in range(n):
        f=1-j/(n*1.15);s.paper(f'{nm}{j}',1440,1080,2.4,-30,1);s.inside([(x+w*f*wob[k]*cos(2*pi*k/26)+slant*h*f*sin(2*pi*k/26),y+h*f*wob[k]*sin(2*pi*k/26)) for k in range(26)]);s.fade(lambda t:g*sun(t))
pool('roof-sun',1500,740,640,190,.030,slant=.5);pool('wall-sun',1180,1400,330,300,.016,seed=2);pool('grass-sun',1700,1960,900,150,.030,seed=3)
# the wet roof steams in the sun
for i,(x,y,k,t0) in enumerate(((1100,640,.42,50),(1700,690,.46,53),(1350,560,.5,57),(2000,740,.4,60))):
    s.put('fog-ground',x,y,k,whole=True,pivot=None,z=-20,depth=1,name=f'steam{i}',flip=i%2>0,rate=2,f=(lambda t0,i:lambda t:dict(x=9*(t-t0),y=-11*max(0,t-t0)+10*sin(t/2+i),turn=2+4*sin(t/3+i),sy=1+.06*max(0,t-t0)))(t0,i));s.pin(1500,224);s.fade((lambda t0:lambda t:.26*ss(t0,t0+5,t)*(1-ss(t0+9,t0+16,t)))(t0))
s.finish()
fn=R+'out/quiet-last-drop.scene.json';d=json.load(open(fn));rig='../assets/rain-drop/rain-drop.rig.json'
def key(t,who,ease='linear',**k):
    if t<=L:d['keys'].append(dict(t=round(max(0,t),3),who=who,**k,ease=ease))
def member(nm,x,y,sx,sy,z,pin=(46,4)):d['cast'].append(dict(name=nm,rig=rig,at=[round(x,1),round(y,1)],scale=[round(sx,4),round(sy,4)],z=z,pin=list(pin)))
# rain: thin streaks, less and less
for i in range(130):
    w=f'rain{i}';far=i%3>0;ln=RN.uniform(90,150) if far else RN.uniform(170,260);dur=RN.uniform(.42,.55) if far else RN.uniform(.30,.38);member(w,0,0,.034 if far else .055,ln/280,-10 if far else 3)
    end=RN.uniform(9,24);t=RN.uniform(0,.5);a=RN.uniform(.38,.55) if far else RN.uniform(.42,.6)
    key(0,w,'step',fade=a);key(end-1.5,w,fade=round(a*.8,2));key(end,w,fade=0);key(0,w,'step',move=[0,-400])
    while t<end:
        x=RN.uniform(-60,2940);key(t,w,'step',move=[round(x),-160]);key(t+dur,w,move=[round(x-90),2240]);t+=dur+RN.uniform(.02,.2)
# drips from the edge of the roof
EDGE=[(700,928),(960,934),(1240,945),(1500,958),(1700,968),(1960,978),(2300,984),(2620,990)]
def edge(x):
    for (a,p),(b,q) in zip(EDGE,EDGE[1:]):
        if x<=b:return p+(q-p)*(x-a)/(b-a)
    return EDGE[-1][1]
GR=lambda x:1800-(x-900)*.05+RN.uniform(0,26)
def cut(w,x,e):d['cast'][-1]['inside']=dict(points=[[round(x-60),round(e-2)],[round(x+60),round(e+4)],[round(x+60),2300],[round(x-60),2300]])
def drip(w,t0,hang,x,fall,size):
    """it slides out from behind the edge, lets go, and falls faster and faster"""
    key(t0,w,'step',move=[0,-24]);key(t0+hang*.85,w,move=[0,-9]);key(t0+hang,w,move=[0,0]);T=(fall/2350)**.5
    for k in range(1,6):key(t0+hang+T*k/5,w,move=[0,round(fall*(k/5)**2)])
    return t0+hang+T
xs=[];x=760
while x<2600:
    xs.append(x+RN.uniform(-8,8));x+=RN.choice((38,46,60,84))
LX=1492
xs=[x for x in xs if abs(x-LX)>26]
n=0
for i,x in enumerate(xs):
    w=f'drip{i}';e=edge(x);member(w,x,e,.085,.085,-5);cut(w,x,e);key(0,w,'step',fade=.85);t=RN.uniform(0,1.0);stop=RN.uniform(22,36) if abs(x-LX)>150 else RN.uniform(31,42)
    while t<stop:
        slow=mix(.35,1.0,ss(6,20,t))+3.2*ss(18,38,t);h=slow*RN.uniform(.7,1.5);g=GR(x);hit=drip(w,t,h,x,g-e,1)
        # a small crown where it lands
        if n<150 and t>1 and i%2==0:
            sp=f'splash{i}'
            if not any(m['name']==sp for m in d['cast']):member(sp,x,g,.05,.03,-5,(46,276));key(0,sp,'step',fade=0)
            key(hit-.01,sp,'step',fade=0,);key(hit,sp,'step',fade=.6);key(hit,sp,'step',scale=[.6,.3]);key(hit+.09,sp,scale=[1.3,1.5]);key(hit+.2,sp,scale=[.8,.3]);key(hit+.2,sp,fade=0);n+=1
        t=hit+RN.uniform(.02,.3)
    key(t,w,'step',fade=0)
# the last drop: it gathers for a long time, trembles in the wind, takes the sun, and falls
e=edge(LX);w='last';member(w,LX,e,.135,.105,-4);cut(w,LX,e);key(0,w,'step',move=[0,-34]);key(41,w,'step',move=[0,-34]);t=41
while t<53.6:
    u=(t-41)/12.6;q=.03*sin(t*5.1)*(.4+u);key(t+.3,w,'inout',move=[round(1.2*sin(t*2.3)*gust(t,[(43,45,48,1)]),1),round(mix(-26,-7,u**.8)+.8*sin(t*3.1),1)]);key(t+.3,w,'inout',scale=[round(mix(.7,1.06,u)*(1-q),3),round(1+q,3)]);t+=.3
key(54.3,w,'inout',scale=[.95,1.1]);key(54.42,w,scale=[.85,1.1]);T=.62
key(54.3,w,'inout',move=[0,0])
for k in range(1,7):key(54.3+T*k/6,w,move=[0,round(840*(k/6)**2)])
key(54.93,w,'step',fade=0)
sp='last-splash'
for j,(dx,tu) in enumerate(((0,0),(-7,-28),(7,28))):
    m=f'{sp}{j}';member(m,LX+dx,e+842,.05,.035,-4,(46,276));d['cast'][-1]['turn']=tu;key(0,m,'step',fade=0);key(54.92,m,'step',fade=.85);key(54.92,m,'step',scale=[.6,.3]);key(55.04,m,scale=[1.2,1.8]);key(55.25,m,scale=[.6,.3]);key(55.25,m,fade=0)
# the point of sun in it
base=json.load(open(R+'assets/confetti-dot/confetti-dot.rig.json'))
d['cast'].append(dict(name='glint',rig='../assets/confetti-dot/confetti-dot.rig.json',at=[LX-2.0,round(e+16,1)],scale=.0058,z=-3,pin=[341,340]));key(0,'glint','step',fade=0);key(48,'glint','step',fade=0);t=49.5
while t<54:key(t,'glint','inout',fade=round(.75+.25*sin(t*4.3),2));t+=.4
key(54.25,'glint',fade=1);key(54.36,'glint',fade=0)
seen=set();K_=[]
for k in sorted(d['keys'],key=lambda k:k['t']):K_.append(k)
d['keys']=K_;json.dump(d,open(fn,'w'),separators=(',',':'))
