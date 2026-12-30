"""The script of scenes/quiet-nest-cups.scene.json (B-053, B-054). It writes a draft, out/quiet-nest-cups.scene.json."""
import os,sys;from pathlib import Path
R0=Path(__file__).resolve().parents[3];S0=str(Path(__file__).resolve().parent/'parts_b053')+'/';sys.argv=sys.argv[:1];sys.path[:0]=[S0,str(R0/'tools/shots')];os.environ['AGAIN']='1';(R0/'out').mkdir(exist_ok=True)
import sys,os,json,math,random;sys.argv=sys.argv[:1]
from quiet import *
L=58;s=Quiet('nest-cups',L);s.kind='../out/quiet';e=lambda x:2.718281828**x
OX,OY=416,56                         # the photo on the stage
P=lambda x,y:(x+OX,y+OY)
GO=lambda t:ss(5,29,t)
s.cam=lambda t:(mix(1440,1116,GO(t)),mix(1172,796,GO(t)),mix(1.425,2.2,GO(t)))
rr=random.Random(4);f30=lambda t:round(t*30)/30
def lay(rig,x,y,z,nm,f=None,rate=1,pin=(0,0)):
    s.put(rig,x,y,1,whole=True,pivot=None,z=z,depth=1,name=nm,f=f or (lambda t:dict(sx=1,sy=1)),rate=rate);s.pin(*pin)
lay('nestcups',1440,1080,-600,'background')
# the drops: (time, place on the photo, where it falls)
HIT=[(6.0,(1560,1300),'w1'),(12.4,(846,905),'ball'),(18.7,(1300,700),'w2'),(25.3,(545,478),'rim'),(32.6,(1140,1170),'w3'),(41.0,(372,745),'cup'),(52.4,(690,640),'ball2')]
HIT=[(f30(a),p,k) for a,p,k in HIT]
T={k:a for a,_,k in HIT};X=T['cup']
sh=lambda t,a,k=3.0,f=5.0:e(-(t-a)*k)*sin(2*pi*f*(t-a)) if t>=a else 0
# the left cup: it shakes when a drop falls on it
def cup(t):
    q=.7*sh(t,T['rim'],4,6)+1.3*sh(t,X,3.4,5.2);return dict(sx=1+.004*q,sy=1-.006*q,turn=.45*q,x=2.2*q,y=1.4*q)
lay('nestcup-left',*P(345,760),-500,'cup',cup,30)
def egg(t):d=cup(t);return dict(d,x=d['x'],y=d['y'])
lay('nestegg',*P(345,760),-490,'egg',egg,30,(10,94));s.fade(lambda t:1 if t<X else 0,1/30)
# wet places
for k,n in(('w1',1),('w2',2),('w3',3)):
    x,y=dict((q,p) for _,p,q in HIT)[k];lay(f'nestwet-{n}',*P(x,y),-590,k,lambda t,a=T[k]:(lambda g:dict(sx=g,sy=g))(mix(.45,1,1-e(-max(0,t-a)*1.6))),12);s.fade(lambda t,a=T[k]:1 if t>=a else 0,1/30)
# beads
def bead(nm,b,p,size,t0,z,f=None,t1=99,a0=1):
    def g(t):
        u=t-t0;a=(.8*e(-u*6)*cos(2*pi*4.2*u) if 0<=u<1.4 else 0);d=f(t) if f else {};q=d.get('size',1)*size
        return dict(x=d.get('x',0),y=d.get('y',0),turn=d.get('turn',0),sx=q*(1+.45*a),sy=q*(1-.5*a)*d.get('wy',1))
    lay(f'rainbead-{b}',*P(*p),z,nm,g,30);s.fade(lambda t:a0 if t0<=t<t1 else 0,1/30)
def down(t):
    u=ss(14.6,16.6,t)*.42+ss(19.6,23.6,t)*.58;v=(ss(14.6,16.6,t+.05)-ss(14.6,16.6,t-.05))*.42+(ss(19.6,23.6,t+.05)-ss(19.6,23.6,t-.05))*.58
    return dict(x=-26*sin(u*2.2),y=150*u,size=1-.12*u,wy=1+min(.3,v*6))
bead('b-ball',1,(846,905),.27,T['ball'],-400,down)
bead('b-ball-s',5,(742,968),.15,T['ball'],-400)
bead('b-rim',2,(552,500),.17,T['rim'],-400,lambda t:dict(x=-46*ss(27.2,30.4,t),y=74*ss(27.2,30.4,t),wy=1+.25*sin(pi*ss(27.2,30.4,t))))
bead('b-cup1',4,(470,672),.17,X,-400);bead('b-cup2',6,(352,842),.17,X,-400);bead('b-cup3',5,(205,610),.16,X,-400,lambda t:dict(x=20*ss(43,48,t),y=52*ss(43,48,t)))
bead('b-ball2',3,(690,640),.24,T['ball2'],-400)
# ---- the straw, near the eye
FX,FY=985,1850;SK=1.46;SW=.86;LEAN=4.0
def lean(t):return LEAN+.35*noise(t,3,.35)+(1.5*sh(t,X+.13,1.5,1.55) if t>X+.13 else 0)
def onstraw(u,t,side=0):
    a=math.radians(lean(t));r=u*1110*SK;return FX+r*sin(a)+side*cos(a),FY-r*cos(a)+side*sin(a)
lay('neststraw-shade',*P(FX+95,FY+45),-300,'strawsh',lambda t:dict(sx=4*SW*1.1,sy=4*SK,turn=lean(t)+3),15,(0,0));s.fade(.5)
lay('neststraw',*P(FX,FY),-200,'straw',lambda t:dict(sx=SW,sy=SK,turn=lean(t)),30)
# ---- the egg on its thread
K0=X+.17;U=.80;G=math.radians
def ball(t):
    """where the thrown egg is, on the photo; in front of the straw or behind it"""
    ax,ay=onstraw(U,t)
    if t<K0:
        u=(t-X)/(K0-X);return mix(335,ax+30,u),mix(666,ay+30,u)-150*u*(1-u)*1.6,1,1+.25*sin(pi*u)
    u=t-K0;w=1.25*2*pi*(1-e(-u*5.5))          # it goes round the straw; the thread gets shorter
    r=mix(150,34,min(1,u/.5));lon=e(-u*3.0);swing=30*e(-max(0,u-.45)*.62)*sin(2*pi*.95*(u-.45)) if u>.45 else 0
    ln=mix(60,THR,ss(.02,.55,u))
    x=ax+r*sin(w+.5)*lon+ln*sin(G(swing))+58*(1-lon);y=ay+ln*cos(G(swing))-60*sin(w)*lon*.4
    return x,y,(1 if u>.62 else (1 if cos(w)>-.1 else -1)),1
THR=176
def thr(t):
    ax,ay=onstraw(U,t,20);x,y,_,_=ball(t);
    if t<K0:                              # in the air the thread is behind the egg
        x1,y1,_,_=ball(max(X,t-1/30));ax,ay=(335,666) if t<X+2/30 else (x1,y1)
    a=math.degrees(math.atan2(-(x-ax),y-ay));d=max(20,math.hypot(x-ax,y-ay)-40);return dict(x=ax,y=ay,turn=a+2.2,sx=.42,sy=d/593)
def spin(t):
    u=t-K0;return 900*(t-X) if u<0 else 153+40+60*e(-u*1.4)*sin(2*pi*.8*u)+2.0*noise(t,6,.4)
def eg(t):
    x,y,_,k=ball(t);u=t-K0;d=dict(x=x,y=y,turn=spin(t),sx=.92,sy=.92)
    if t<K0:x1,y1,_,_=ball(t-1/60);d=dict(x=x,y=y,turn=-12,sx=1.35,sy=.8)
    return d
hold=lambda f:(lambda t:f(max(X+1/30,t)))
for nm,front in(('F',1),('B',-1)):
    z=-150 if front>0 else -210
    lay('nestthread',*P(0,0),z,'thread'+nm,hold(thr),30,(0,0));s.fade(lambda t,q=front:1 if t>=X+1/30 and ball(t)[2]==q else 0,1/30)
    lay('nestegg',*P(0,0),z+5,'egg'+nm,hold(eg),30,(0,0));s.fade(lambda t,q=front:(.88 if t<K0 else 1) if t>=X+1/30 and ball(t)[2]==q else 0,1/30)
# the thread, wound round the straw
for i,(du,a,k) in enumerate(((0,72,.105),(.010,99,.10),(-.008,80,.095))):
    lay('nestthread',*P(0,0),-149,f'wind{i}',lambda t,du=du,a=a,k=k:(lambda p:dict(x=p[0],y=p[1],turn=a+lean(t),sx=.5,sy=k))(onstraw(U+du,t,24)),30,(0,0));s.fade(lambda t,i=i:1 if t>=K0+.2+.12*i else 0,1/30)
# ---- each drop in the air, and the small ones it throws up
for q,(a,p,k) in enumerate(HIT):
    x,y=p
    def air(t,a=a,x=x,y=y):
        u=min(2,max(0,(a-t)*30));return dict(x=x-14*u,y=y+10-430*u,sx=.105,sy=.95)
    lay('leafdrop',*P(0,0),-100,f'air{q}',air,30,(0,356));s.fade(lambda t,a=a:.6 if a-2.2/30<=t<a-.2/30 else 0,1/30)
    n={'cup':16,'rim':9}.get(k,6)
    for i in range(n):
        an=rr.uniform(0,2*pi) if k=='cup' else rr.uniform(-pi*.95,-pi*.05);v=rr.uniform(500,1500)*(1.25 if k=='cup' else .75);z=rr.uniform(.020,.045)*(1.35 if k=='cup' else 1);lf=rr.uniform(.16,.34)
        def fly(t,an=an,v=v,z=z,a=a,x=x,y=y):
            u=min(.5,max(0,t-a));w=1-e(-u*5);return dict(x=x+cos(an)*v*w/5*1.6,y=y+sin(an)*v*w/5*1.1+1500*u*u,sx=z*(1-u),sy=z*(1.1-u),turn=math.degrees(an)+90)
        wetcup=True
        lay('rainbead-'+str(1+i%6) if wetcup else 'leafdrop',*P(0,0),-90,f'sp{q}-{i}',(lambda t,fly=fly:(lambda d:dict(d,sx=d['sx']*1.7,sy=d['sy']*1.7))(fly(t))) if wetcup else fly,30,(0,0) if wetcup else (0,178));s.fade(lambda t,a=a,lf=lf:.9 if a<=t<a+lf else 0,1/30)
lay('beddusk',1440,1080,900,'corners',lambda t:dict(sx=10,sy=10));s.pin(0,0);s.fade(.45)
s.black('dusk',lambda t:.02+.03*noise(t,9,8))
s.finish()
