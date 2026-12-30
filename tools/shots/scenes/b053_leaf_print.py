"""The script of scenes/quiet-leaf-print.scene.json (B-053, B-054). It writes a draft, out/quiet-leaf-print.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
from quiet import *
from PIL import Image,ImageFilter
import numpy as np
src=open(S0+'reef.py').read();exec(src[src.index('def trace('):src.index('def parts(')])
L=72;s=Quiet('leaf-print',L);s.kind='../out/quiet';RN=random.Random(14)
CAM=[(0,(1500,1090,2.15)),(14,(1490,1085,1.85)),(30,(1470,1080,1.45)),(43,(1480,1080,1.62)),(56,(1480,1085,2.05)),(72,(1470,1080,1.5))]
def cm(t):
    for (a,p),(b,q) in zip(CAM,CAM[1:]):
        if t<=b:return [mix(i,j,ss(a,b,t)) for i,j in zip(p,q)]
    return CAM[-1][1]
s.cam=lambda t:tuple(sum(c)/11 for c in zip(*[cm(max(0,min(L,t+.4*(i-5)))) for i in range(11)]))
s.photo('background','pebbles',(1440,1080),1,z=-50,depth=1)
GO=46.0;LX,LY=1480,1080
im=Image.open(R+'assets/leaf-hawthorn/parts/body.png').convert('RGBA');K=560/max(im.size);r0=json.load(open(R+'assets/leaf-hawthorn/leaf-hawthorn.rig.json'))['parts'][0]
OUT=[((x-im.width/2)*K,(y-im.height/2)*K) for x,y in trace(im,5,110)]
wet=lambda t:ss(9.5,27,t)*(1-ss(56,71,t))
WET=.46
def blk(nm,z,pts,g,of=None):
    s.black(nm,g,z=z);q=s.cast[-1]['_'];s.cast[-1]['_']=q[:7]+(1,)+q[8:];s.inside(pts,of=of)
# all wet, but not below the leaf: the sheet has a hole in the shape of the leaf
def turned(P_,a,k):c,d=cos(a*pi/180),sin(a*pi/180);return [(LX+k*(x*c-y*d),LY+k*(x*d+y*c)) for x,y in P_]
A0=-24
for j,(k,f) in enumerate(((.97,.36),(.93,.34),(.88,.30))):
    H=turned(OUT,A0,k);H=H+[H[0]];i=min(range(len(H)),key=lambda i:H[i][0]);H=H[i:-1]+H[:i]+[H[i]]
    B=[(-900,H[0][1]),(-900,-900),(3800,-900),(3800,3100),(-900,3100),(-900,H[0][1])];blk(f'wet{j}',-9,B+H[::-1],(lambda f:lambda t:(1-(1-WET)**f)*wet(t))(f))
# the leaf, its shadow, and what makes it wet
trem=lambda t:gust(t,[(5,6,8,.35),(37,38,40,.5),(41.5,42.4,44,.8),(44.4,45.4,46.4,1.3)])
HIT=[9.6,15.3,18.2,20.4,22.1,23.6,24.7,26.0,27.1,28.4,29.6,31.0,32.8]
def lf(t):
    u=max(0,t-GO);n=sum(spring(t-a,4.2,7) for a in HIT)
    return dict(x=1500*u*u/(u+.7)+(60*sin(5*u) if u else 0),y=-980*u*u/(u+.9)+(70*sin(3.7*u+1)-70*sin(1) if u else 0),turn=A0+n*2.2+trem(t)*(2.2+2.4*noise(t,3,.16))+210*u-(8*ss(GO-.5,GO,t)),sx=1+.30*min(1.6,u)+n*.012,sy=(1+.30*min(1.6,u))*(1-.05*trem(t)*(1+noise(t,5,.14))-(.55*abs(sin(4.6*u)) if u else 0))+n*.03,show=t<GO+2.4)
s.put('photo-pine-edge' if 0 else 'confetti-dot',LX,LY,10,pivot='mid',z=-60,depth=1,name='seat',rate=1,f=lambda t:dict(show=False))
s.paper('shade-host',LX,LY,1,-60,1,lambda t:(lambda q,u:dict(x=q['x']+12+130*u,y=q['y']+17+190*u,turn=q['turn'],sx=q['sx'],sy=q['sy'],show=q['show']))(lf(t),max(0,min(1.5,t-GO))),24);s.fade(0)
for j in range(5):
    k=1.05-.035*j;blk(f'leaf-shade{j}',-7,[(1440+x*k,1080+y*k) for x,y in OUT],lambda t:(.12-.055*ss(GO,GO+.8,t))*(1),of='shade-host')
s.put('leaf-hawthorn',LX,LY,K,whole=True,pivot=None,z=-5,depth=1,name='leaf',rate=24,f=lf);s.pin(r0['at'][0]-r0['pin'][0]+im.width/2,r0['at'][1]-r0['pin'][1]+im.height/2)
s.paper('leaf-host',LX,LY,1,-60,1,lf,24);s.fade(0)
blk('leaf-wet',-4,[(1440+x,1080+y) for x,y in OUT],lambda t:.34+.20*ss(23,32,t),of='leaf-host')
def inleaf(x,y,P_):
    c=False
    for (a,b),(d,e) in zip(P_,P_[1:]+P_[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:c=not c
    return c
def blob(x,y,r,k=20):
    a=RN.uniform(0,6);e=RN.uniform(.85,1.0);p,q=RN.uniform(0,6),RN.uniform(0,6);R_=lambda v:r*(1+.07*sin(2*v+p)+.05*sin(3*v+q));return [(x+R_(2*pi*i/k)*cos(2*pi*i/k+a),y+e*R_(2*pi*i/k)*sin(2*pi*i/k+a)) for i in range(k)]
hits=[]
for i,a in enumerate(HIT[:11]):
    while True:
        x,y=RN.uniform(-250,250),RN.uniform(-250,250)
        if all(inleaf(x+16*c,y+16*d,OUT) for c,d in((1,0),(-1,0),(0,1),(0,-1))):break
    blk(f'leaf-spot{i}',-3,blob(1440+x,1080+y,RN.uniform(12,17)),(lambda a:lambda t:0 if t<a else .30*(1-ss(25,33,t)))(a),of='leaf-host')
    p=turned([(x,y)],A0,1)[0];hits.append((a,p[0],p[1]))
# each drop makes one whole stone dark, along its own edge. First one stone, then some, then too many to count
LS=turned(OUT,A0,1.0)
E_=open(S0+'dent.py').read();exec(E_[:E_.index('SH=(')])
def many(PP):
    o=[]
    for P in PP:o+=P+[P[0]]
    return o+[P[0] for P in PP[::-1]]
Q=3;ph=Image.open(R+'assets/bg-pebbles/parts/bg.png').convert('L');A=np.asarray(ph.resize((960,720),Image.BOX)).astype(float);lo=soft(A,16);M=(soft(A,1)>lo-9)
# take the stones apart: only the cores, then let each core grow back
K_=M.copy()
for _ in range(3):K_=K_&np.roll(K_,1,0)&np.roll(K_,-1,0)&np.roll(K_,1,1)&np.roll(K_,-1,1)
ST=[]
for c in comps(K_,12):
    c=c-2
    if len(c)>3600:continue
    y0,x0=c.min(0)-7;y1,x1=c.max(0)+8
    if y0<0 or x0<0 or y1>=720 or x1>=960:continue
    m=np.zeros((y1-y0,x1-x0),bool);m[c[:,0]-y0,c[:,1]-x0]=True;al=M[y0:y1,x0:x1]
    for _ in range(4):m=m|((np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1))&al)
    m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    o=np.zeros_like(m);o[0,:]=o[-1,:]=o[:,0]=o[:,-1]=True;o&=~m      # fill the holes in a stone
    while True:
        o2=(o|np.roll(o,1,0)|np.roll(o,-1,0)|np.roll(o,1,1)|np.roll(o,-1,1))&~m
        if (o2==o).all():break
        o=o2
    m=~o
    q=comps(m,12);P=[p for d_ in q for p in ringpts(d_)]
    if not P:continue
    P=[(round((x+x0+.5)*Q),round((y+y0+.5)*Q)) for x,y in max(P,key=len)];cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P)
    if 300<cx<2620 and 180<cy<1980:ST.append((cx,cy,P))
print('stones',len(ST))
# what is left (large stones, stones that touch): spots of about 80 px that join
cov=Image.new('L',(960,720),0);from PIL import ImageDraw
for _,_,P in ST:ImageDraw.Draw(cov).polygon([(x/Q,y/Q) for x,y in P],fill=255)
left=M&(np.asarray(cov)<128);gy_,gx_=np.mgrid[0:720,0:960];sd=[(x+RN.uniform(-9,9),y+RN.uniform(-9,9)) for y in range(10,720,25) for x in range(10,960,25)];best=np.full((720,960),1e9);who=np.zeros((720,960),int)
for i,(x,y) in enumerate(sd):
    a,b,c,e=max(0,int(y)-40),min(720,int(y)+40),max(0,int(x)-40),min(960,int(x)+40);d_=(gx_[a:b,c:e]-x)**2+(gy_[a:b,c:e]-y)**2;m=d_<best[a:b,c:e];best[a:b,c:e][m]=d_[m];who[a:b,c:e][m]=i
extra=[]
for i,(x,y) in enumerate(sd):
    if not(100<x<875 and 60<y<660):continue
    for c in comps(left&(who==i),45):
        for P in ringpts(c-2):cx_,cy_=sum(p[0] for p in P)/len(P)*Q,sum(p[1] for p in P)/len(P)*Q;extra.append((cx_,cy_,[(round(a),round(b)) for a,b in blob(cx_,cy_,min(40,(len(c)*9/pi)**.5*RN.uniform(.85,1.1)))]))
print('spots on the rest',len(extra));ST+=extra
RN.shuffle(ST);free_=[z for z in ST if not inleaf(z[0],z[1],LS)];mid=[z for z in free_ if 720<z[0]<2240 and 470<z[1]<1700];rest=[z for z in free_ if z not in mid]
order=mid[:34]+sorted(mid[34:]+rest,key=lambda z:RN.random());T=[3.2,5.4,7.0,8.1,9.0];t=9.6
while len(T)<len(order):T.append(t);t+=mix(.50,.0125,ss(8,17,t))*RN.uniform(.4,1.6)
print('last drop',round(T[-1],1));n=0;grp=[]
for i,((cx,cy,P),t0) in enumerate(zip(order,T)):
    hits.append((t0,cx,cy));grp.append((t0,P))
    if i<70 or len(grp)>=5 or i==len(order)-1:
        t1=grp[len(grp)//2][0];blk(f'stone{n}',-10,many([p for _,p in grp]) if len(grp)>1 else grp[0][1],(lambda t1:lambda t:max(0,1-(1-.92*WET)/(1-WET*wet(t)))*ss(t1,t1+.35,t) if t<40 else 0)(t1));n+=1;grp=[]
print('members',n)
# wet stones shine
g=np.asarray(Image.open(R+'assets/bg-pebbles/parts/bg.png').convert('L').filter(ImageFilter.GaussianBlur(7))).astype(float);GL=[]
for y in range(260,1900,16):
    for x in range(400,2540,16):
        w=g[y-26:y+27,x-26:x+27]
        if g[y,x]>205 and g[y,x]>=w.max()-1.5 and not inleaf(x,y,LS):GL.append((x,y))
RN.shuffle(GL);GL=GL[:120]
for i,(x,y) in enumerate(GL):
    a=RN.uniform(-.5,.5);w=RN.uniform(5,12);h=w*.38;d=RN.uniform(-1.5,2.5)
    s.paper(f'shine{i}',x,y,1,-8,1,None,1);s.inside([(x-4+w*cos(2*pi*k/9)*cos(a)-h*sin(2*pi*k/9)*sin(a),y-5+w*cos(2*pi*k/9)*sin(a)+h*sin(2*pi*k/9)*cos(a)) for k in range(9)]);s.fade((lambda d,i:lambda t:.62*ss(25+d,33+d,t)*(1-ss(53+d,62+d,t))*(.7+.3*noise(t,i,1.2)*(1-ss(34,38,t))+.35*ss(48,52,t)))(d,i))
# a grey sky, and then the sun, with the shade of leaves
s.black('grey',lambda t:.20*(1-ss(52,63,t)),z=8)
s.paper('sun',1440,1080,2.4,9,1);s.fade(lambda t:.07*ss(54,64,t))
for i,(x,y,k) in enumerate(((760,760,1.3),(2150,1420,1.3),(2050,560,1.0),(900,1560,1.1))):
    s.put('leaf-shade',x,y,k,whole=True,pivot=None,z=6,depth=1,name=f'tree{i}',rate=3,flip=i%2>0,f=(lambda i:lambda t:dict(x=60*noise(t,i,2.6),y=34*noise(t,i+4,2.2),turn=8*noise(t,i+30,2.8)))(i));s.pin(1100,872);s.fade(lambda t:.26*ss(48,56,t))
s.finish()
fn=R+'out/quiet-leaf-print.scene.json';d=json.load(open(fn));dot='../assets/confetti-dot/confetti-dot.rig.json'
def key(t,who,ease='linear',**k):d['keys'].append(dict(t=round(max(0,t),3),who=who,**k,ease=ease))
# each drop: a short streak, then four small drops that jump away. They are used again and again
hits.sort();t=31.0
while t<37:hits.append((t,RN.uniform(700,2260),RN.uniform(420,1740)));t+=RN.uniform(.10,.24)*(1+3*ss(33,37,t))
N=14;free=[0]*N
for i in range(N):
    for j in range(5):d['cast'].append(dict(name=f'drop{i}-{j}',rig=dot,at=[0,0],scale=.030 if j==0 else .016,z=-1,pin=[341,340]));key(0,f'drop{i}-{j}','step',fade=0)
for a,x,y in hits:
    i=min(range(N),key=lambda i:free[i])
    if free[i]>a-.14:continue
    free[i]=a+.36;w=f'drop{i}-0';key(a-.12,w,'step',move=[round(x+26),round(y-250)]);key(a-.12,w,'step',fade=.8);key(a-.12,w,'step',scale=[.7,3.2]);key(a,w,move=[round(x),round(y)]);key(a,w,'step',fade=0)
    for j in range(1,5):
        w=f'drop{i}-{j}';b=j*pi/2+RN.uniform(-.5,.5);q=RN.uniform(30,58);key(a,w,'step',move=[round(x),round(y)]);key(a,w,'step',fade=.85);key(a+.12,w,move=[round(x+q*.6*cos(b)),round(y+q*.5*sin(b)-20)]);key(a+.30,w,move=[round(x+q*cos(b)),round(y+q*.8*sin(b))]);key(a+.30,w,fade=0)
d['keys'].sort(key=lambda k:k['t']);json.dump(d,open(fn,'w'),separators=(',',':'))
