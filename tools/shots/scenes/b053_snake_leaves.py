"""The script of scenes/quiet-snake-leaves.scene.json (B-053, B-054). It writes a draft, out/quiet-snake-leaves.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json,random,math;sys.argv=sys.argv[:1]
from quiet import *
from bisect import bisect_right
L=70;s=Quiet('snake-leaves',L);s.kind='../out/quiet';WIDE,STEP,HEAD,LONG=150,44,330,31*150
s.cam=lambda t:(mix(1560,1600,ss(4,L,t)),mix(1300,1270,ss(4,L,t)),mix(1.27,1.31,ss(0,L,t)))
# ---- the way, in stage pixels
P=[(-900,1700),(-450,1660),(-60,1560),(420,1330),(800,1450),(1180,1700),(1600,1530),(1830,1130),(2200,890),(2600,990),(2960,1190),(3500,1130),(4200,1000)]
W=[]
for a,b,c,d in zip([P[0]]+P,P,P[1:],P[2:]+[P[-1]]):
    for i in range(40):
        t=i/40;W.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in(0,1)))
W.append(P[-1]);Q=[0]
for a,b in zip(W,W[1:]):Q.append(Q[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
def at(q):
    """the place and the direction (degrees) after q pixels of the way"""
    if q>=Q[-1]:u=q-Q[-1];return W[-1][0]+u,W[-1][1],0
    q=max(0,q);i=min(len(W)-2,bisect_right(Q,q)-1);u=(q-Q[i])/(Q[i+1]-Q[i]);a,b=W[i],W[i+1]
    j=min(len(W)-1,i+3);h=max(0,i-2);return a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,math.degrees(math.atan2(W[j][1]-W[h][1],W[j][0]-W[h][0]))
where=lambda x:min((abs(w[0]-x),q) for w,q in zip(W,Q))[1]
# ---- the gaps in the leaves, by x
GAPS=[(690,1010),(1330,1500),(1690,2230),(2440,2720)];G=[(where(a),where(b)) for a,b in GAPS]
S0=where(1190)
# ---- how far the nose is at t: slow, a rest, then the whole long body goes by
def speed(t):
    v=46*ss(8,10.5,t)*(1-ss(28.6,30.6,t))+34*ss(19,22,t)*(1-ss(28.6,30.6,t))+186*ss(35.6,39.5,t)
    return v*(1+.16*sin(2*pi*t/5.3+1)+.10*sin(2*pi*t/2.9))
N_=[S0];DT=1/60
for i in range(L*60+2):N_.append(N_[-1]+speed(i*DT)*DT)
nose=lambda t:N_[min(len(N_)-1,max(0,int(round(t*60))))]
print('way',round(Q[-1]),'gaps',[(round(a),round(b)) for a,b in G],'nose at 0/21/30/40/70',[round(nose(t)) for t in(0,21,30,40,70)])
def half(u):
    """half its width, u behind the nose"""
    K=[(0,8),(40,40),(130,50),(330,40),(520,51),(800,60),(1200,69),(1700,75),(3000,73),(3700,56),(4200,30),(4520,11),(LONG,0)]
    if u<=0 or u>=LONG:return 0
    for (a,p),(b,q) in zip(K,K[1:]):
        if u<=b:return p+(q-p)*(u-a)/(b-a)
s.put('leafbed',1440,1080,1,whole=True,pivot=None,z=-50,depth=1,name='background',rate=1);s.pin(0,0)
def seen(q_of,lo=-260,hi=3140):
    T=[i/4 for i in range(L*4+1)];v=[t for t in T if lo<at(q_of(t))[0]<hi];return (max(0,min(v)-.5),min(L,max(v)+.5)) if v else None
# ---- the snake
n=int((LONG-HEAD)//STEP)
for i in range(n+1):
    back=HEAD if i==0 else HEAD+STEP*(i-.5);w=seen(lambda t:nose(t)-back)
    if not w:continue
    def f(t,back=back,i=i,w=w):
        t=min(max(t,w[0]),w[1]);x,y,a=at(nose(t)-back)
        if i==0:
            b=at(nose(t)-90);a=math.degrees(math.atan2(b[1]-y,b[0]-x))+1.6*sin(2*pi*t/4.7)*ss(27,29,t)*(1-ss(35.5,37,t))+.8*sin(nose(t)/95)
        br=1+.010*sin(2*pi*t/3.6-back/900)
        return dict(x=x,y=y,turn=a,sx=1,sy=br)
    s.put('bedleaf-1',0,0,1,whole=True,pivot=None,z=200-i,depth=1,name=f's{i}',f=f,rate=4);s.pin(0,0)
    s.fade(lambda t,w=w:1 if w[0]<=t<=w[1] else 0,.25)
for i in range(0,n+1,4):
    back=max(120,HEAD+STEP*(i-.5));w=seen(lambda t:nose(t)-back)
    if not w:continue
    def g(t,back=back,w=w):
        t=min(max(t,w[0]),w[1]);x,y,a=at(nose(t)-back);h=half(back);return dict(x=x+16,y=y+30,turn=a,sx=1.75,sy=h*2/40)
    s.put('walk-shade',0,0,1,whole=True,pivot=None,z=60,depth=1,name=f'under{i}',f=g,rate=3);s.pin(0,0);s.fade(lambda t,w=w:.9 if w[0]<=t<=w[1] else 0,.3333)
# ---- the leaves on its way. A leaf goes up when the body comes under it, and lies down behind the tail, a little farther on
rr=random.Random(21);LF=[]
q=where(-60)
while q<where(2960):
    gap=any(a-20<q<b+20 for a,b in G)
    if not gap:
        for side in(-1,1):LF.append((q+rr.uniform(-30,30),side*rr.uniform(25,85),1))
    q+=118
for a,b in G:                         # beside the gaps: they only touch the body
    k=a
    while k<b:
        for side in(-1,1):
            if rr.random()<.85:LF.append((k+rr.uniform(-30,30),side*rr.uniform(205,255),.35))
        k+=190
rr.shuffle(LF)
# over the first gap leaves lie at the start. The body takes them along a little, and they slip off to the side
SLIP={}
for i,(du,l,go,al) in enumerate(((20,-30,-250,120),(105,45,255,150),(185,-50,-270,95),(265,35,240,170),(345,-20,-235,110))):
    SLIP[len(LF)]=(go,al,14+30*i);LF.append((G[0][0]+du,l,1))
for x_,l_ in((430,30),(505,-55),(560,45),(615,-10)):LF.append((where(x_),l_,1))
for j,(q,l,m) in enumerate(LF):
    x,y,a=at(q);nx,ny=-math.sin(math.radians(a)),math.cos(math.radians(a));tx,ty=ny,-nx;X,Y=x+nx*l,y+ny*l
    kind=1+(j*7+rr.randrange(3))%10;t0=rr.uniform(0,360);k=rr.uniform(.86,1.04);a_=rr.uniform(5,11)*rr.choice((1,-1));ph=rr.uniform(0,6);sq=rr.uniform(.72,.92);sg=1 if l>0 else -1;res=rr.uniform(14,34)
    def up(t,q=q):
        u=nose(t)-q;return ss(-150,70,u)*max(half(max(70,u)),half(max(70,u-90)))/75 if u<LONG else 0
    slip=SLIP.get(j)
    def f(t,slip=slip,X=X,Y=Y,up=up,q=q,tx=tx,ty=ty,nx=nx,ny=ny,t0=t0,k=k,a_=a_,ph=ph,sq=sq,sg=sg,res=res,m=m):
        h=up(t)*m;u=nose(t)-q;X0,Y0,t1=X,Y,0
        if slip:
            w=ss(slip[2],slip[2]+170,nose(t)-S0);h*=1-.75*w;X0=X+nx*slip[0]*w+tx*slip[1]*w;Y0=Y+ny*slip[0]*w+ty*slip[1]*w;t1=w*slip[0]*.13
        gone=ss(60,900,u) if S0-q<60 else 1;rub=3.2*h*sin(nose(t)/38+ph)
        return dict(x=X0+nx*sg*26*h+tx*(rub+res*m*gone),y=Y0+ny*sg*26*h+ty*(rub+res*m*gone)-30*h,turn=t0+t1+a_*h+3*m*gone,sx=k*(1+.05*h),sy=k*sq*(1+.05*h-.06*h*sin(nose(t)/70+ph)))
    def g(t,f=f,up=up,m=m):
        d=f(t);h=up(t)*m;return dict(x=d['x']+7+15*h,y=d['y']+10+44*h,turn=d['turn'],sx=d['sx']*3,sy=d['sy']*3)
    s.put(f'bedshade-{kind}',0,0,1,whole=True,pivot=None,z=300+2*j,depth=1,name=f'lshade{j}',f=g,rate=4);s.pin(0,0);s.fade(.62)
    s.put(f'bedleaf-{kind}',0,0,1,whole=True,pivot=None,z=301+2*j,depth=1,name=f'leaf{j}',f=f,rate=7);s.pin(0,0)
s.put('beddusk',1440,1080,1,whole=True,pivot=None,z=900,depth=0,name='corners',f=lambda t:dict(sx=10,sy=10),rate=1);s.pin(0,0)
s.black('dusk',lambda t:.03+.03*noise(t,9,8))
s.finish()

# ---- the pieces become the parts of one snake
fn=R+'out/quiet-snake-leaves.scene.json';d=json.load(open(fn));K=[];C=[];first=True;last={}
is_s=lambda w:w[0]=='s' and w[1:].isdigit()
for c in d['cast']:
    if is_s(c['name']):
        if first:C.append(dict(name='snake',rig='../assets/ratsnake/ratsnake.rig.json',at=[0,0],z=200));first=False
        continue
    C.append(c)
BASE={c['name']:(c['at'],c.get('turn',0),c.get('scale',1)) for c in d['cast'] if is_s(c['name'])}
two=lambda v:v if isinstance(v,list) else [v,v]
there={c['name'][1:] for c in d['cast'] if is_s(c['name'])}
for i in range(n+1):
    if str(i) not in there:K.append(dict(t=0,who='snake',part=f'p{i}',show=False,ease='step'))
for k in sorted(d['keys'],key=lambda k:k['t']):
    w=k['who']
    if not is_s(w):K.append(k);continue
    p='p'+w[1:];e={a:b for a,b in k.items() if a in('t','ease')}
    if 'part' in k:continue
    if 'fade' in k:
        v=k['fade']>.5
        if last.get(p)!=v:last[p]=v;K.append(dict(t=k['t'],who='snake',part=p,show=v,ease='step'))
    g={a:k[a] for a in('move','scale','turn') if a in k};B=BASE[w]
    if 'move' in g:g['move']=[round(g['move'][0]+B[0][0],1),round(g['move'][1]+B[0][1],1)]
    if 'turn' in g:g['turn']=round(g['turn']+B[1],2)
    if 'scale' in g:g['scale']=[round(a*b,4) for a,b in zip(two(g['scale']),two(B[2]))]
    if g:K.append(dict(t=k['t'],who='snake',part=p,**g,ease=k['ease']))
d['cast']=C;d['keys']=sorted(K,key=lambda k:k['t']);
have={(k['part'],c) for k in d['keys'] if k['who']=='snake' for c in('move','turn') if c in k}
for w,B in BASE.items():
    for c,v in(('move',B[0]),('turn',B[1])):
        if ('p'+w[1:],c) not in have:d['keys'].insert(0,{'t':0,'who':'snake','part':'p'+w[1:],c:v,'ease':'step'})
json.dump(d,open(fn,'w'));print('one snake:',len(C),'cast',len(K),'keys')
