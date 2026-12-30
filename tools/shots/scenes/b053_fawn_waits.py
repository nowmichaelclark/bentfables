"""The script of scenes/quiet-fawn-waits.scene.json (B-053, B-054). It writes a draft, out/quiet-fawn-waits.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image
import numpy as np
L=50;s=Quiet('fawn-waits',L);s.kind='../out/quiet';RN=random.Random(4)
s.cam=lambda t:(mix(1450,1400,ss(3,46,t)),mix(1060,1010,ss(3,46,t)),mix(1.06,1.19,ss(3,46,t)))
def fig(nm,which,z,at,f=None,rate=10,k=1,to=None,parts={}):
    s.put(which,*(to or at),k,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate,parts=parts);s.pin(*at)
el=lambda x,y,a,b,sd=0,n=32:[(x+a*(1+.07*sin(3*q+sd)+.05*sin(5*q+2*sd))*cos(q),y+b*(1+.08*sin(4*q+sd)+.05*sin(7*q+sd))*sin(q)) for q in [2*pi*i/n for i in range(n)]]
exec(open(S0+'dent.py').read().split('SH=(')[0])
def many(PP):
    o=[]
    for P in PP:o+=P+[P[0]]
    return o+[P[0] for P in PP[::-1]]
_d=open(S0+'doe2.py').read();exec(_d[_d.index("def rings(M,least):"):_d.index("def lit(nm,")])
OR=dict(look=(391,86),side=(260,0),back=(897,104))
PATCH=dict(look=[([(1530,1590),(1560,1550),(1620,1520),(1690,1520),(1735,1545),(1738,1600),(1728,1680),(1640,1700),(1560,1690),(1520,1650)],22,130),([(1345,1890),(1400,1860),(1470,1900),(1510,2000),(1520,2180),(1340,2180)],-0+112,0),([(1285,2055),(1320,2030),(1380,2025),(1500,2040),(1510,2190),(1285,2190)],0,140)],side=[([(1340,1590),(1400,1540),(1500,1505),(1640,1490),(1760,1510),(1790,1600),(1770,1700),(1600,1730),(1400,1730),(1335,1690)],0,125),([(1345,1890),(1400,1860),(1470,1900),(1510,2000),(1520,2180),(1340,2180)],-0+112,0),([(1285,2055),(1320,2030),(1380,2025),(1500,2040),(1510,2190),(1285,2190)],0,140)],back=[([(1400,1600),(1430,1530),(1600,1520),(1760,1520),(1815,1580),(1815,1700),(1700,1740),(1500,1740),(1395,1700)],-12,120)])
def shape(rig_,part,Q,sig,th,least=30):
    p=[q for q in json.load(open(f'{R}assets/{rig_}/{rig_}.rig.json'))['parts'] if q['name']==part][0];im=np.asarray(Image.open(f"{R}assets/{rig_}/{p['file']}").convert('RGBA')).astype(float)
    n_=rig_.replace('fawn-head-','')
    if part=='head' and n_ in PATCH:
        from PIL import ImageDraw
        ox,oy=OR[n_];src=im.copy()
        for P,dx,dy in PATCH[n_]:
            m=Image.new('L',(im.shape[1],im.shape[0]));cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P);ImageDraw.Draw(m).polygon([(cx+(x-cx)*.92-ox,cy+(y-cy)*.92-oy) for x,y in P],fill=1);m=(np.asarray(m)>0)&(np.roll(src,(dy,dx),(0,1))[...,3]>250);im[m]=np.roll(src,(dy,dx),(0,1))[m]
    h,w=im.shape[0]//Q,im.shape[1]//Q;bl=lambda A:A[:h*Q,:w*Q].reshape(h,Q,w,Q).mean((1,3));al=bl(im[...,3])/255;lu=soft(bl(im[...,0]*im[...,3]/255),sig)/np.maximum(.05,soft(al,sig));PP=rings((lu>th)&(al>.95),least)
    return many([[((x+.5)*Q,(y+.5)*Q) for x,y in P] for P in PP]) if PP else None
# ---- high summer: the grass, bright, and it moves a little
AIR=[(1,3.5,8,.7),(17,20,26,1),(33,36.5,43,.8)]
fig('background','fawn-grass',-50,(1440,1080))
for i,(x,y,a,b,am) in enumerate(((300,1100,330,420,1),(760,560,330,360,.8),(2250,520,330,420,1.1),(2640,1050,300,420,1),(1950,900,300,380,.9),(480,1780,360,300,.8),(1200,1050,300,360,.7))):
    f=lambda t,i=i,am=am:dict(turn=am*(.7*noise(t,i,2.3)+1.5*gust(t-.3*i,AIR)*(.45+.55*sin(1.8*t+i))));fig(f'grass{i}h','fawn-grass',-60,(x,y+b),f,6);s.fade(0)
    for j in range(4):fig(f'grass{i}{j}','fawn-grass',-48,(x,y+b),f,6);s.inside(el(x,y,a*(1.1-.19*j),b*(1.1-.19*j),i+j*.2),of=f'grass{i}h');s.fade((.3,.45,.65,.9)[j])
for j,(th,o) in enumerate([(76+7*k,.026) for k in range(12)]):
    P=shape('fawn-grass','body',15,2.2,th,30);s.paper(f'sungrass{j}',1440,1080,2.8,-40,1);s.inside(P);s.fade(lambda t,o=o:o*(1+.25*noise(t,70,5)))
# ---- the light that lies on a part of her, and goes with it
def sunon(fg,rig_,parts_,lev):
    for part in parts_:
        h=f'{fg}-{part}-h';s.put('../assets/bg-old-paper/bg-quiet.rig.json',0,0,1,pivot=None,z=2,name=h,rate=1);s.pin(1000,1000);s.on(f'{fg}/{part}');s.fade(0)
        for j,(th,o) in enumerate(lev):
            P=shape(rig_,part,8,1.6,th)
            if P is None:continue
            s.put('../assets/bg-old-paper/bg-quiet.rig.json',0,0,2.8,pivot=None,z=6,name=f'{fg}-{part}-s{j}',rate=1);s.pin(1440,1080);s.on(f'{fg}/{part}');s.inside([(x+1000,y+1000) for x,y in P],of=h);s.fade(o)
LEV=[(72+11*k,.050) for k in range(9)]
br=lambda t:sin(2*pi*t/2.6)+.2*sin(2*pi*t/7.7)
tw=lambda t:sum(sin(2*pi*10*(t-a))*(1-(t-a)/.4) for a in(7.1,24.6,25.2) if a<t<a+.4)
fig('body','fawn-body',0,(2500,2200),lambda t:dict(sy=1+.006*br(t),sx=1+.003*br(t),x=2.2*tw(t)),15);sunon('body','fawn-body',('body',),LEV)
# ---- her head. An insect goes past: she follows it to the left, over us, and over her shoulder
PLAN=[('look',-1),('side',9.4),('look',12.6),('back',14.3),('look',19.4),('end',99)]
SW=.10;dirn=dict(side=-1,look=0,back=1);NK=(1289,2160)
doze=lambda t:ss(32,45,t)
def headpose(i,t):
    n,a=PLAN[i];b=PLAN[i+1][1];q=t-a;e=2.718**(-max(0,q)*6.5) if a>0 else 0;last=i+2>=len(PLAN);o=0 if last else ss(b-SW,b,t);me=dirn[n];pv=dirn[PLAN[i-1][0]] if i else me;nx=me if last else dirn[PLAN[i+1][0]]
    # she smells at the flower before her nose
    sm=ss(24.0,25.2,t)*(1-ss(28.6,29.8,t));nod=doze(t)-.55*ss(41.6,42.0,t)*(1-ss(43.0,45.5,t))
    return dict(x=62*(pv-me)*e+50*(nx-me)*o+7*noise(t,20+i,2.2)*(1-.6*doze(t)),y=-9*sin(pi*min(1,max(0,q/.32)))*(a>0)+16*sm+3.5*sm*sin(2*pi*2.1*t)+26*nod-2.0*br(t),turn=2.3*(pv-me)*e+1.8*(nx-me)*o+.8*noise(t,30+i,2.6)*(1-.6*doze(t))+1.5*nod,sx=1-.06*e*(a>0)-.08*o)
# the ears: each one for itself. The left hears the insect first
EAR=dict(ear_left=[(1.3,2.6,-6),(4.6,6.2,5),(8.2,9.6,-9),(13.0,14.4,5),(15.2,17.2,-5),(20.4,22.6,-7),(26.0,27.4,6),(30.3,31.6,-6),(37.4,38.6,5),(41.7,43.4,7)],ear_right=[(2.9,4.2,7),(6.4,7.6,-6),(8.8,9.6,-5),(12.7,14.4,8),(16.0,18.6,7),(21.4,23.4,7),(27.2,28.8,-6),(34.2,35.4,6),(41.8,43.8,-7)])
def ear(n,m):
    def f(t):
        v=sum(k*ss(a,a+.15,t)*(1-ss(b,b+.32,t)) for a,b,k in EAR[n]);fl=sum(5*sin(2*pi*7*(t-a))*(1-(t-a)/.45) for a in((5.2,29.4,46.9) if n=='ear_left' else (22.9,39.7)) if a<t<a+.45)
        return dict(turn=v+fl+.7*noise(t,40+m,1.6)+m*7*doze(t)*(1-.6*ss(41.7,42,t)*(1-ss(43.4,45.6,t))),scale=(1-.010*abs(v),1))
    return dict(rate=20,f=f)
BL=[(3.4,.08),(7.7,.07),(21.0,.08),(23.2,.08),(28.9,.10),(31.2,.22)]
HV=[(0,0),(33.0,0),(34.2,.45),(35.0,.30),(36.4,.70),(37.2,.45),(38.8,1),(41.5,1),(41.75,.12),(43.0,.20),(44.6,.70),(45.2,.62),(46.4,1),(L+1,1)]
def shut(t):
    v=max([0]+[ss(a,a+.08,t)*(1-ss(a+.08+h,a+.24+h,t)) for a,h in BL])
    for (a,p),(b,q) in zip(HV,HV[1:]):
        if a<=t<=b:v=max(v,mix(p,q,ss(a,b,t)))
    return v
for i,(n,a) in enumerate(PLAN[:-1]):
    b=PLAN[i+1][1];nm=f'head{i}';ht=lambda t,i=i:headpose(i,max(PLAN[i][1],min(PLAN[i+1][1],t)))
    fig(nm,f'fawn-head-{n}',3,NK,ht,20,parts={} if n=='side' else dict(ear_left=ear('ear_left',-1),ear_right=ear('ear_right',1)));s.fade(lambda t,a=a,b=b:ss(a-.05,a+.01,t)*(1-ss(b,b+.05,t)),.03)
    sunon(nm,f'fawn-head-{n}',('head',) if n=='side' else ('ear_left','ear_right','head'),LEV)
    if n in PATCH:
        # her neck beside the flower: her own fur, from a little above and from beside
        ox,oy=OR[n];h=f'{nm}-neck-h';s.put('../assets/bg-old-paper/bg-quiet.rig.json',0,0,1,pivot=None,z=2,name=h,rate=1);s.pin(1000,1000);s.on(f'{nm}/head');s.fade(0)
        for c,(Q,dx,dy) in enumerate(PATCH[n]):
            cx=sum(p[0] for p in Q)/len(Q);cy=sum(p[1] for p in Q)/len(Q)
            for j,(k,o) in enumerate(((1.0,.3),(.93,.45),(.86,.7),(.79,1))):
                s.put(f'fawn-head-{n}',dx,dy,1,whole=True,pivot=None,z=5,name=f'{nm}-neck{c}{j}',rate=1);s.pin(ox,oy);s.on(f'{nm}/head');s.inside([(cx+(x-cx)*k-ox+1000,cy+(y-cy)*k-oy+1000) for x,y in Q],of=h);s.fade(o)
    if n=='look':
        # the lids come down from above
        TOP=(1279,948);OX,OY=1289-898,2035-1949
        s.put('../assets/fawn-lids/fawn-lids.rig.json',TOP[0]-OX,TOP[1]-OY,1,pivot=None,z=5,name=f'lids{i}',rate=25,f=lambda t:dict(sy=.30+.70*shut(t)));s.pin(*TOP);s.on(f'{nm}/head');s.fade(lambda t:min(1,shut(t)*9),.04)
        # the nose works
        NX,NY=1278-OX,1405-OY;H=f'nose{i}h';pf='../assets/fawn-head-look/fawn-head-look.rig.json'
fig('milkweed','fawn-milkweed',30,(1642,2160),lambda t:dict(turn=.45*noise(t,60,2.1)+.5*gust(t,AIR)*sin(1.9*t),x=2.5*ss(25.0,25.5,t)*(1-ss(28.4,29.2,t))*sin(2*pi*1.05*t)),12)
# ---- the insect: a bumble bee, too near and too fast to be sharp
WB=[(7.6,-250,700),(8.8,330,620),(9.6,560,820),(10.8,420,980),(12.0,640,600),(12.9,1250,260),(13.8,2050,420),(14.8,2380,760),(16.2,2300,980),(17.4,2650,700),(18.4,3300,380)]
def wp(t):
    if t<=WB[0][0]:return WB[0][1:]
    for i in range(len(WB)-1):
        a,b_=WB[i],WB[i+1]
        if t<=b_[0]:
            p,q=WB[max(0,i-1)],WB[min(len(WB)-1,i+2)];u=(t-a[0])/(b_[0]-a[0]);return tuple(.5*(2*a[c]+(b_[c]-p[c])*u+(2*p[c]-5*a[c]+4*b_[c]-q[c])*u*u+(3*a[c]-p[c]-3*b_[c]+q[c])*u**3) for c in(1,2))
    return WB[-1][1:]
for j,(dt,o) in enumerate(((0,.55),(.012,.35),(.024,.25),(.036,.15))):
    f=lambda t,dt=dt:(lambda p,q:dict(x=p[0]-1440+9*sin(31*t),y=p[1]-1080+16*sin(9*t)+7*sin(23*t),turn=14*sin(5*t),sx=-1 if q[0]>p[0] else 1,show=7.6<t<18.4))(wp(t-dt),wp(t-dt+.1))
    s.put('photo-bumblebee',1440,1080,118,z=35,pivot='mid',name=f'bee{j}',rate=30,f=f);s.fade(o)
s.finish()
# one head goes and the next one comes in the same moment: no frame shows both
fn=R+'out/quiet-fawn-waits.scene.json';d=json.load(open(fn));H={f'head{i}' for i in range(len(PLAN)-1)};d['keys']=[k for k in d['keys'] if not(k['who'] in H and 'fade' in k and 'part' not in k)]
for i,(n,a) in enumerate(PLAN[:-1]):
    b=PLAN[i+1][1];d['keys'].append(dict(t=0,who=f'head{i}',fade=1 if a<0 else 0,ease='step'))
    if a>0:d['keys'].append(dict(t=a,who=f'head{i}',fade=1,ease='step'))
    if b<L:d['keys'].append(dict(t=b,who=f'head{i}',fade=0,ease='step'))
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'))
