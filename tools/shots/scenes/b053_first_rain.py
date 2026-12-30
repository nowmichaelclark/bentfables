"""The script of scenes/quiet-first-rain.scene.json (B-053, B-054). It writes a draft, out/quiet-first-rain.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json,math,random;sys.argv=sys.argv[:1]
from quiet import *
L=74;s=Quiet('first-rain',L);s.kind='../out/quiet';e=lambda x:2.718281828**x
GO=lambda t:ss(46,68,t)
s.cam=lambda t:(mix(mix(1230,1190,ss(8,42,t)),1440,GO(t)),mix(mix(1050,1090,ss(8,42,t)),1080,GO(t)),mix(mix(1.34,1.52,ss(8,42,t)),1.03,GO(t)))
WET=lambda t:round(ss(45,69,t),3)
def pair(dry,wet,x,y,z,nm,f,rate,pin=(0,0),fade=None):
    s.put(dry,x,y,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f,rate=rate);s.pin(*pin)
    s.put(wet,x,y,1,whole=True,pivot=None,z=z+1,depth=1,name=nm+'w',f=f,rate=rate);s.pin(*pin);s.fade(lambda t:WET(t),.5)
# ---- the bed: near banks, small and high up at the back, large in front
rr=random.Random(8)
for _ in range(8):rr.random()          # rain.py laid the bed with these
pair('rainbed','rainbed-wet',0,0,-600,'background',lambda t:dict(sx=1,sy=1),1)
# ---- single leaves: (figure, x, y, size, z, flip, how soft it nods, the point where it holds)
SZ={1:(1326,905),2:(822,570),3:(875,543),4:(910,538),5:(782,414),6:(629,319),7:(741,361),8:(709,400),9:(729,476)}
LV=[(1,1150,930,1.32,-220,1,1.0),(2,2250,1290,.98,-190,1,.35),(3,540,1330,.92,-195,1,.8),(4,2330,640,.70,-370,-1,.7),(5,420,640,.66,-375,1,.6),(6,1080,420,.60,-440,1,.7),(7,1730,330,.58,-445,-1,.8),(8,2560,1720,1.0,-130,-1,.7),(9,880,1840,1.0,-125,-1,.6),
    (3,1650,1790,.86,-128,-1,.9),(6,2560,330,.52,-442,-1,.6),(7,300,1840,1.0,-122,1,.8),(5,1950,2010,1.05,-70,1,.5),(2,560,320,.50,-446,-1,.6)]
HOLD={0:(170,40)}
# ---- the drops: (time, leaf, place in the pixels of the leaf, strength)
TIP=(626,816);HIT1,HIT2,HIT3,FALL=6.5,17.4,26.2,43.4
HITS=[(HIT1,0,(566,520),1.0),(HIT2,1,(330,300),.8),(HIT3,0,(590,452),1.1)]
t=46.0
while t<L-.8:
    j=rr.choice([q for q in range(len(LV)) if q!=(HITS[-1][1])]);w,h=SZ[LV[j][0]];HITS.append((round(t,2),j,(w*rr.uniform(.36,.66),h*rr.uniform(.36,.66)),rr.uniform(.45,.95)))
    u=ss(46,64,t);t+=rr.expovariate(1)*mix(1.7,.17,u)+mix(.5,.05,u)
def nod(j,t):
    v=0
    for a,q,_,k in HITS:
        if q==j and t>a:
            u=t-a
            if u<3.2:v+=k*(1-e(-u*26))*e(-u*2.5)*(.35+.65*cos(2*pi*1.75*u))
    if j==0 and t>FALL:u=t-FALL;v-=.55*(1-e(-u*24))*e(-u*2.2)*cos(2*pi*1.9*u)
    return v
hang=lambda t:ss(34.4,43,t)          # how heavy the drop at the tip is
def pose(j,t):
    n,x,y,k,z,fl,so=LV[j];v=nod(j,t)*so;w=0
    if j==0:w=(.32*ss(6.5,6.9,t)+.35*ss(26.2,26.7,t)+.75*hang(t))*(1-ss(FALL,FALL+.05,t))
    return dict(turn=(4.7*v+w)*fl,y=16*v*k,sx=k*fl,sy=k*(1-.07*v))
def spot(j,p,t):
    """a place of leaf j on the stage"""
    n,x,y,k,z,fl,so=LV[j];d=pose(j,t);w,h=SZ[n];c=HOLD.get(j,(w/2,h/2));a=math.radians(d['turn']);X,Y=(p[0]-c[0])*d['sx'],(p[1]-c[1])*d['sy'];return x+BX[j]+X*cos(a)-Y*sin(a),y+BY[j]+d['y']+X*sin(a)+Y*cos(a)
BX,BY={},{}
for j,(n,x,y,k,z,fl,so) in enumerate(LV):
    w,h=SZ[n];c=HOLD.get(j,(w/2,h/2));BX[j]=(c[0]-w/2)*k*fl;BY[j]=(c[1]-h/2)*k
    sh=lambda t,j=j:(lambda d:dict(d,x=16*LV[j][3],y=d['y']+30*LV[j][3]-14*nod(j,t),sx=d['sx']*4,sy=d['sy']*4))(pose(j,t))
    s.put(f'rainshade-{n}',x+BX[j],y+BY[j],1,whole=True,pivot=None,z=z-1,depth=1,name=f'sh{j}',f=sh,rate=8);s.pin((c[0]-w/2)/4,(c[1]-h/2)/4);s.fade(.6)
    pair(f'rainleaf-{n}',f'rainleaf-wet-{n}',x+BX[j],y+BY[j],z,f'L{j}',lambda t,j=j:pose(j,t),20,(c[0]-w/2,c[1]-h/2))
# ---- beads that lie on a leaf
def bead(nm,j,b,at,size,t0,t1=99,f=None):
    w0,h0={1:(448,480),2:(408,440),3:(392,400),4:(320,320),5:(288,304),6:(272,304)}[b]
    def g(t):
        u=t-t0;a=(.75*e(-u*7)*cos(2*pi*5.2*u) if 0<=u<1.2 else 0)+.10*nod(j,t)*sin(9*t);d=f(t) if f else {}
        z=d.get('size',1)*size;return dict(x=d.get('x',0),y=d.get('y',0),turn=d.get('turn',0),sx=z*(1+.55*a)*d.get('wx',1),sy=z*(1-.6*a)*d.get('wy',1))
    s.put(f'rainbead-{b}',at[0],at[1],1,whole=True,pivot=None,z=LV[j][4]+3,depth=1,name=nm,f=g,rate=30 if f or t0<30 else 15);s.pin(0,0);s.on(f'L{j}/leaf')
    s.fade(lambda t:1 if t0<=t<t1 else 0,1/30)
A,B_=HITS[0][2],HITS[2][2];JOIN=HIT3+1.15
# the way along the vein, in the pixels of the big leaf
VEIN=[A,(588,560),(612,612),(634,668),(650,722),(655,764),(643,798),TIP]
def along(u):
    q=min(max(u,0),1)*(len(VEIN)-1);i=min(len(VEIN)-2,int(q));w=q-i;a,b=VEIN[i],VEIN[i+1];return a[0]+(b[0]-a[0])*w,a[1]+(b[1]-a[1])*w
run=lambda t:.34*ss(JOIN+1.1,JOIN+2.3,t)+.10*ss(JOIN+3.0,JOIN+3.5,t)+.56*ss(JOIN+4.6,JOIN+6.9,t)
END=JOIN+6.9
def fa(t):
    x,y=along(run(t));v=(run(t+.05)-run(t-.05))*10;g=ss(JOIN-.1,JOIN+.25,t);late=ss(.82,1,run(t));w=.16*e(-(t-JOIN)*4)*cos(2*pi*3*(t-JOIN)) if t>JOIN else 0
    return dict(x=x-A[0],y=y-A[1],size=(1+.26*g)*(1-.30*late),wy=1+.45*min(1,v*1.5)-w,wx=1-.12*min(1,v*1.5)+w,turn=-18*min(1,v)*(1 if run(t)<.7 else -1))
bead('beadA',0,1,A,.235,HIT1,END,fa)
bead('beadC',0,2,B_,.185,HIT3,JOIN+.12,lambda t:(lambda u:dict(x=(A[0]-B_[0])*u,y=(A[1]-B_[1])*u*.8,wy=1+.5*u*(1-u)*4))(ss(HIT3+.55,JOIN+.1,t)))
bead('beadB',1,2,HITS[1][2],.27,HIT2)
# ---- the drop at the tip. It gets heavier, and falls
def heavy(t):return .105+.062*hang(t)
def fh(t):
    h=hang(t);tr=(.03+.03*h)*sin(2*pi*2.1*t)*(.4+.6*noise(t,3,1.3))+.05*nod(0,t);n=ss(42.5,FALL,t)
    return dict(sx=.84*heavy(t)*(1+tr-.05*n),sy=1.26*heavy(t)*(1.0+.12*h-tr+.12*n),turn=-pose(0,t)['turn']+1.5*sin(1.3*t))
s.put('leafdrop',TIP[0]+9,TIP[1]-22,1,whole=True,pivot=None,z=LV[0][4]-1,depth=1,name='hang',f=fh,rate=15);s.pin(0,0);s.on('L0/leaf');s.fade(lambda t:ss(END-.25,END+.1,t) if t<FALL else 0,1/30)
def fall(t):
    x,y=spot(0,TIP,FALL);u=max(0,t-FALL);return dict(x=x,y=y+20+.5*7200*u*u,sx=.14*(1-.2*ss(0,.2,u)),sy=.215*(1+.5*ss(0,.25,u)))
s.put('leafdrop',0,0,1,whole=True,pivot=None,z=-60,depth=1,name='gone',f=lambda t:fall(min(max(t,FALL),FALL+.6)),rate=30);s.pin(0,250);s.fade(lambda t:1 if FALL<=t<FALL+.6 and fall(t)['y']<2500 else 0,1/30)
# ---- each drop in the air: two pictures. And its bead
seen={}
for q,(a,j,p,k) in enumerate(HITS):
    a=round(a*30)/30;x,y=spot(j,p,a);sc=LV[j][3]
    def air(t,a=a,x=x,y=y,sc=sc):
        u=min(1,max(0,(a-t)*30/2));return dict(x=x-26*u,y=y-10-860*u*sc,sx=.045*sc,sy=.34*sc,turn=-2)
    s.put('leafdrop',0,0,1,whole=True,pivot=None,z=LV[j][4]+8,depth=1,name=f'air{q}',f=air,rate=30);s.pin(0,250);s.fade(lambda t,a=a:.62 if a-2.2/30<=t<a-.2/30 else 0,1/30)
    if q>2:
        seen.setdefault(j,[]).append(p)
        bead(f'b{q}',j,rr.choice((1,2,4,5,6)),p,rr.uniform(.13,.24)/max(.75,sc),a)
# ---- beads on the bed itself
r2=random.Random(21);n=0
while n<20:
    x,y=r2.uniform(380,2500),r2.uniform(560,1950)
    if min(math.hypot(x-(q[1]),y-(q[2]))/(620*q[3]) for q in LV)<.75 or math.hypot(x-1095,y-1500)<240:continue
    z=mix(.10,.21,(y-560)/1400)*r2.uniform(.8,1.2);a=round(r2.uniform(47,67)*30)/30;n+=1
    def g(t,a=a,z=z):u=t-a;w=.75*e(-u*7)*cos(2*pi*5.2*u) if 0<=u<1.2 else 0;return dict(sx=z*(1+.4*w),sy=z*(1-.5*w))
    s.put(f'rainbead-{r2.choice((1,2,4,5,6))}',x,y,1,whole=True,pivot=None,z=-590,depth=1,name=f'g{n}',f=g,rate=15);s.pin(0,0);s.fade(lambda t,a=a:1 if t>=a else 0,1/30)
s.put('beddusk',1440,1080,1,whole=True,pivot=None,z=900,depth=0,name='corners',f=lambda t:dict(sx=10,sy=10),rate=1);s.pin(0,0);s.fade(.7)
s.black('dusk',lambda t:.02+.02*noise(t,9,8))
s.finish();print(len(HITS),'drops')
