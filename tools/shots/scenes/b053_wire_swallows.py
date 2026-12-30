"""The script of scenes/quiet-wire-swallows.scene.json (B-053, B-054). It writes a draft, out/quiet-wire-swallows.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np,math
src=open(S0+'reef.py').read();exec(src[src.index('def trace('):src.index('def sil(')])
L=72;s=Quiet('wire-swallows',L);s.kind='../out/quiet';RN=random.Random(31)
CAM=[(0,(1180,900,2.35)),(16,(1330,900,2.0)),(44,(1440,960,1.22)),(57,(1440,1000,1.08)),(72,(1440,1010,1.06))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.5*(i-5)))) for i in range(11)]))
# the sky drifts behind the trees
im=np.asarray(Image.open(R+'assets/bg-orchard/parts/bg.png').convert('L')).astype(float);K=1.12;S=lambda x,y:(1440+(x-1440)*K,1080+(y-1080)*K)
s.photo('background','orchard',(1440,1080),K*1.08,x=1440,y=1230,z=-50,depth=.6,f=lambda t:dict(x=70-2.0*t))
def top(x):
    c=im[1000:1500,max(0,x-1):x+2].mean(1)
    for i in range(470):
        if c[i:i+13].mean()<88 and c[i]<100:return 1000+i
    return 1470
TP=[top(x) for x in range(0,2880,5)];TP=[min(TP[max(0,i-1):i+2]) for i in range(len(TP))];LINE=[S(5*i,y+9) for i,y in enumerate(TP)];s.photo('land','orchard',(1440,1080),K,z=-40,depth=.6);s.inside([(-900,LINE[0][1])]+LINE+[(3800,LINE[-1][1]),(3800,3400),(-900,3400)])
s.paper('noon',1440,1080,2.6,-30,.6);s.fade(.13)
# three wires. A wire dips when a bird lands, and swings when it goes
WY=[560,820,1060];SG=[60,74,66];SL=[-.045,-.030,-.018]
curve=lambda w,x:SG[w]*(1-((x-1440)/1900)**2)+SL[w]*(x-1440)
KICK=[[],[],[]]
def wd(w,t):
    v=2.2*noise(t,w,2.1)+3*noise(t,w+9,5)
    for a,f in KICK[w]:
        if a<t<a+7:v+=f*2.718**(-(t-a)*.62)*sin(2*pi*1.05*(t-a))
    return v
wy=lambda w,x,t:WY[w]+curve(w,x)+wd(w,t)*(1-((x-1440)/2300)**2)
# outlines: a swallow that sits, and one that flies
def comp(rig,pose,size):
    pt=parts(rig);C=Image.new('RGBA',(size,size));b=pt['body'][0];ox,oy=250,350
    def put(n,x,y,o=(0,1,1)):
        p,i=pt[n];a,kx,ky=o;T=Image.new('RGBA',C.size);px,py=p['pin'];i2=i.resize((max(2,int(i.width*kx)),max(2,int(i.height*ky))));T.paste(i2,(int(x+p['at'][0]-px*kx),int(y+p['at'][1]-py*ky)));return T.rotate(-a,center=(x+p['at'][0],y+p['at'][1]),resample=Image.BILINEAR) if a else T
    C=Image.alpha_composite(C,put('body',ox,oy));bx,by=ox+b['at'][0]-b['pin'][0],oy+b['at'][1]-b['pin'][1]
    for n in pt:
        if n!='body':C=Image.alpha_composite(C,put(n,bx,by,pose.get(n,(0,1,1))))
    return trace(C,9,64)
SIT={k:comp('swallow',v,1500) for k,v in dict(rest={},up={'head':(16,1,1)},look={'head':(-14,1,1)},preen={'head':(-46,1,1),'tail':(-7,1,1)}).items()}
FLY={k:comp('swift',v,1600) for k,v in dict(open={},half={'wing':(0,.9,.55),'wing_far':(0,.9,.55)},shut={'wing':(0,.8,.22),'wing_far':(0,.8,.24)}).items()}
_p,_i=parts('swallow')['tail'];_c=Image.new('RGBA',(900,900));_c.paste(_i,(200,200));TL=trace(_c,9,40);px_,py_=200+_p['pin'][0],200+_p['pin'][1]
_a=math.atan2(sum(p[1] for p in TL)/len(TL)-py_,sum(p[0] for p in TL)/len(TL)-px_);TL=[((x-px_)*cos(-_a)-(y-py_)*sin(-_a),(x-px_)*sin(-_a)+(y-py_)*cos(-_a)) for x,y in TL];TLL=max(p[0] for p in TL);print('tail',len(TL),TLL)
def fork(P,sq):
    o=max(p[0] for p in P);E=[p for p in P if p[0]>o-60];ty=sum(p[1] for p in E)/len(E);k=430/TLL
    T=[(o-150+x*k,ty+y*k*sq) for x,y in TL];return P+[P[0]]+T+[T[0],P[0]]
FLY={k:fork(P,q) for (k,P),q in zip(FLY.items(),(2.3,1.7,1.1))}
mid=lambda P:(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P))
r=SIT['rest'];fx0=min(p[0] for p in r);FOOT=(fx0+250,max(p[1] for p in r if p[0]<fx0+300));FC=mid(FLY['shut']);print('foot',FOOT,fx0)
KS,KF=.150,.185
SITP={k:[(1440+(x-FOOT[0])*KS,1080+(y-FOOT[1])*KS) for x,y in P] for k,P in SIT.items()};FLYP={k:[(1440+(x-FC[0])*KF,1080+(y-FC[1])*KF) for x,y in P] for k,P in FLY.items()}
# each bird has its own size and build, and more ways to sit
def shape(P,sz,fat,dip,neck,front):
    o=[]
    for x,y in P:
        u,v=(x-1440)/KS,(y-1080)/KS                    # the foot is at 0, 0; the head is up and to the left
        cu,cv=-20,-150;d=((u-cu)**2+(v-cv)**2)**.5;w=max(0,1-(d/330)**2);u=cu+(u-cu)*(1+fat*w);v=cv+(v-cv)*(1+.55*fat*w)
        v+=neck*ss(-190,-330,v)*70                     # the head drawn in
        q=ss(40,200,u);a=dip*q*pi/180;u0,v0=40,-60;u,v=u0+(u-u0)*cos(a)-(v-v0)*sin(a),v0+(u-u0)*sin(a)+(v-v0)*cos(a)
        o.append((1440+u*KS*sz*front,1080+v*KS*sz))
    return o
WAYS=dict(rest=('rest',0,0,0,1),up=('up',-.04,-4,0,1),look=('look',0,2,0,1),preen=('preen',.06,-8,0,1),fluff=('rest',.36,5,.9,1),dip=('up',0,19,0,1),front=('look',.24,9,.7,.74))
# who sits where. GAP: they keep the same small distance, and make room for each other
GAP=112;B=[]
class Bird:
    def __init__(b,w,x,t0,t1=None,fr=None):b.w,b.x0,b.t0,b.t1,b.fr,b.st,b.to=w,x,t0,t1,fr,[],None;b.like=RN.choice((1,1,1,1,1,-1));b.dir=b.like;b.sz=RN.uniform(.86,1.10);b.fat=RN.uniform(-.05,.12);B.append(b)
    def x(b,t):
        v=b.x0
        for a,n in b.st:v=mix(v,n,ss(a,a+.16,t))
        return v
    def here(b,t):return b.t0<=t and (b.t1 is None or t<b.t1)
for w,xs in((0,(700,850,1010,1560,1700)),(1,(560,900,1020,1150,1290,1960)),(2,(1100,1240,1900,2050))):
    for x in xs:Bird(w,x+RN.uniform(-14,14),-20)
def room(w,t,x):
    """the birds beside a new one step aside, one after the other"""
    for sg in(-1,1):
        line=sorted([b for b in B if b.w==w and b.here(t) and (b.x(t+9)-x)*sg>=0 and abs(b.x(t+9)-x)>.1],key=lambda b:abs(b.x(t+9)-x));e=x;d=.22
        for b in line:
            if (b.x(t+9)-e)*sg<GAP-6:e=e+sg*(GAP+RN.uniform(-4,8));b.st.append((t+d,e));d+=RN.uniform(.12,.26)
            else:break
EV=[(2.2,'in',1,1085),(5.0,'out',0,None),(7.4,'in',1,1215),(10.2,'in',0,930),(12.6,'out',1,None),(15.0,'in',2,1170),(17.4,'in',1,960),(19.3,'out',2,None),(21.2,'in',0,1630),(22.6,'in',2,1970),(25.0,'in',1,1700),(26.5,'out',0,None),(28.6,'in',1,1760),(30.2,'in',2,1500),(32.0,'in',0,1160),(33.1,'out',1,None),(34.8,'in',2,1560),(36.6,'in',1,1500),(38.0,'in',0,1240),(39.6,'in',2,820),(41.0,'out',2,None),(42.4,'in',1,740),(43.8,'in',0,2000),(45.4,'in',2,900),(47.4,'in',1,1880),(49.2,'in',0,1940)]
for t,k,w,x in EV:
    if k=='in':
        near=[b.x(t+9) for b in B if b.w==w and b.here(t)];sd=RN.choice((-1,1));Bird(w,x,t,None,(x+sd*RN.uniform(1500,2000),RN.uniform(-500,500)));room(w,t,x);KICK[w].append((t,9))
    else:
        c=[b for b in B if b.w==w and b.here(t) and b.t0<t-6];b=RN.choice(c);b.t1=t;KICK[w].append((t,-7))
ALL=56.4          # nobody knows why: all of them go
al=[b for b in B if b.t1 is None];o=RN.choice(al);print('on the wire at the end',len(al),'birds',len(B))
for b in al:b.t1=ALL+abs(b.x(ALL)-1300)/1500*.55+RN.uniform(0,.28)
for w in range(3):KICK[w]+=[(ALL+.15,-20),(ALL+.45,-15)]
last=Bird(1,1250,66.4,None,(3100,250));last.dir=1;KICK[1].append((66.4,11))
def crowded(b,t):          # one that sits close on the left: with their tails together they make a V
    return any(c is not b and c.w==b.w and c.here(t) and 0<b.x(t)-c.x(t)<215 for c in B)
s.wires=[]
def blk(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=q[:7]+(1,)+q[8:];s.inside(pts,of=of)
for w in range(3):
    X=[-500+i*130 for i in range(31)];s.paper(f'wire{w}-host',1440,WY[w],1,-60,1,(lambda w:lambda t:dict(y=wd(w,t)))(w),10);s.fade(0)
    # the ends of the wire hold still: the middle moves more
    blk(f'wire{w}',-12,[(x,1080+curve(w,x)-(2.6-.3*w)) for x in X]+[(x,1080+curve(w,x)+(2.6-.3*w)) for x in X[::-1]],.86,of=f'wire{w}-host')
s.finish()
fn=R+'out/quiet-wire-swallows.scene.json';d=json.load(open(fn));pine=[m for m in d['cast'] if m['name']=='wire0'][0];hst=[m for m in d['cast'] if m['name']=='wire0-host'][0]
wy=lambda w,x,t:WY[w]+curve(w,x)+wd(w,t)
def key(t,who,ease='linear',**k):
    if -.001<=t<=L:d['keys'].append(dict(t=round(max(0,t),3),who=who,**k,ease=ease))
for n,b in enumerate(B):
    h=f'bird{n}';m=json.loads(json.dumps(hst));m['name']=h;m['at']=[0,0];m['scale']=1;d['cast'].append(m);key(0,h,'step',fade=0)
    b.ivs={}                      # pose -> list of (from, to)
    def show(p,a,c):
        a=max(0,a);c=min(L+1,c)
        if c>a:b.ivs.setdefault(p,[]).append((a,c))
    P=[];FT=1.7 if b.t0<60 else 2.3
    # it comes: fast, then slow with the wings open
    if b.fr:
        x1=b.x0;y1=wy(b.w,x1,b.t0);x0,y0=x1+b.fr[0]-x1 if False else b.fr[0],y1+b.fr[1];cx,cy=mix(x0,x1,.62),y1+RN.choice((-1,1))*RN.uniform(80,260);N=17
        b.dir=1 if x1<x0 else -1
        for i in range(N+1):
            u=i/N;e=1-(1-u)**1.55;x=(1-e)**2*x0+2*e*(1-e)*cx+e*e*x1;y=(1-e)**2*y0+2*e*(1-e)*cy+e*e*(y1-34);vx=2*(1-e)*(cx-x0)+2*e*(x1-cx);vy=2*(1-e)*(cy-y0)+2*e*(y1-cy);a=math.degrees(math.atan2(-vy,-vx if vx<0 else vx)) if False else math.degrees(math.atan2(vy,abs(vx)))*(-1 if vx<0 else 1);a=max(-50,min(50,a));a=mix(a,34*(1 if vx<0 else -1),ss(.75,1,u))
            P.append((b.t0-FT*(1-u),x,y,a))
        t=b.t0-FT;i=0
        while t<b.t0:
            p=('open','half','shut','half')[i%4];g=.07 if (i//10)%2==0 or b.t0-t<.7 else .22;show(p if g<.1 else 'shut',t,min(b.t0,t+g));t+=g;i+=1
    if not b.fr and b.dir<0 and crowded(b,0):b.dir=1
    dirs=[(max(0,b.t0),b.dir)]
    if b.fr:
        want=-1 if b.like<0 and not crowded(b,b.t0+2) else 1
        if want!=b.dir:dirs.append((b.t0+RN.uniform(.35,.7),want))
    ts=max(0,b.t0);te=b.t1 if b.t1 is not None else L+1
    # it sits: short looks, some care of the feathers, now and then it turns round
    t=ts;cur='rest' if b.fr else RN.choice(('rest','fluff','front','look','rest','up'))
    while t<te:
        du={'rest':RN.uniform(.7,3.2),'up':RN.uniform(.3,1.1),'look':RN.uniform(.4,1.4),'preen':RN.uniform(.5,1.3),'fluff':RN.uniform(2,7),'dip':RN.uniform(.25,.5),'front':RN.uniform(1.5,5)}[cur];show(cur,t,min(te,t+du));t+=du;cur=RN.choice(('up','look','look','preen','dip','fluff','front')) if cur=='rest' else RN.choice(('rest','rest','up','look','fluff'))
        if RN.random()<.03 and t<te and (dirs[-1][1]<0 or not crowded(b,t)):dirs.append((t,-dirs[-1][1]))
    if b.t1 is not None:
        x0=b.x(b.t1);y0=wy(b.w,x0,b.t1);dr=dirs[-1][1];FT2=RN.uniform(1.3,1.7);x1=x0-dr*RN.uniform(1700,2300);y1=y0-RN.uniform(250,1000)*(1 if b.t1>ALL-1 else RN.choice((1,1,-.5)));cx,cy=mix(x0,x1,.3),y0+RN.uniform(20,130);N=15
        for i in range(N+1):
            u=i/N;e=.45*u+.55*u*u;x=(1-e)**2*x0+2*e*(1-e)*cx+e*e*x1;y=(1-e)**2*(y0-30)+2*e*(1-e)*cy+e*e*y1;vx=2*(1-e)*(cx-x0)+2*e*(x1-cx);vy=2*(1-e)*(cy-y0+30)+2*e*(y1-cy);a=math.degrees(math.atan2(vy,abs(vx)))*(-1 if vx<0 else 1);P.append((b.t1+FT2*u,x,y,max(-55,min(55,a))))
        t=b.t1;i=0
        while t<b.t1+FT2:show(('open','half','shut','half')[i%4],t,min(b.t1+FT2,t+.067));t+=.067;i+=1
    # keys of the place
    K_=[];ev=sorted([a for a,_ in b.st]);t=ts
    while t<min(te,L+.01):K_.append(t);t+=.25 if any(a<t<a+3 for a,_ in KICK[b.w]) else .5
    for a in ev:K_+=[a,a+.08,a+.16]
    for t in sorted(set(round(k,3) for k in K_ if ts<=k<=te)):
        hop=sum(sin(pi*min(1,max(0,(t-a)/.16))) for a in ev);x=b.x(t);key(t,h,'step' if t==round(ts,3) else 'linear',move=[round(x,1),round(wy(b.w,x,t)-9*hop,1)])
    lean=RN.uniform(-9,7)*b.dir
    if not b.fr:key(ts,h,'step',turn=round(lean,1))
    for i,(t,x,y,a) in enumerate(P):
        f=i==0 or (b.t1 is not None and abs(t-b.t1)<1e-6);key(t,h,'step' if f else 'linear',move=[round(x,1),round(y,1)]);key(t,h,'step' if f else 'linear',turn=round(a,1))
    if b.fr:key(b.t0+.22,h,'inout',turn=round(lean,1));(b.t1 is not None) and key(b.t1-.02,h,'step',turn=round(lean,1))
    fd=b.dir
    if b.fr:key(max(0,b.t0-FT),h,'step',scale=[fd,1])
    for t,q in dirs:key(t,h,'step',scale=[q,1])
    for p,iv in b.ivs.items():
        fly=p in FLYP;w=f'{h}-{p}';c=json.loads(json.dumps(pine));c['name']=w;c['z']=-8 if not fly else -6;c['inside']=dict(of=h,points=[[round(x,1),round(y,1)] for x,y in (FLYP[p] if fly else shape(SITP[WAYS[p][0]],b.sz,b.fat+WAYS[p][1],WAYS[p][2],WAYS[p][3],WAYS[p][4]))]);d['cast'].append(c);iv.sort()
        if iv[0][0]>0:key(0,w,'step',fade=0)
        for i,(a,c_) in enumerate(iv):
            if not(i and abs(iv[i-1][1]-a)<1e-6):key(a,w,'step',fade=.9)
            if not(i+1<len(iv) and abs(iv[i+1][0]-c_)<1e-6):key(c_,w,'step',fade=0)
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))
