"""The snow in the wood (B-053), a scene without a story: python3 tools/shots/scenes/story_snow_wood.py

It needs nothing of story_kit.py. It writes a draft, out/quiet-snow-wood.scene.json."""
import json,math,os,random,sys
from pathlib import Path
sys.argv=sys.argv[:1];sys.path.insert(0,str(Path(__file__).resolve().parent.parent));os.environ['AGAIN']='1';Path(__file__).resolve().parents[3].joinpath('out').mkdir(exist_ok=True)
from quiet import *
L=72;s=Quiet('snow-wood',L);s.kind='../out/quiet';e=lambda x:2.718281828**x
def T(x):
    """the time plan was 98 s: here it is made shorter"""
    P=((0,0),(2,.6),(9.4,6),(12.5,7.6),(36,27),(69,45),(76,52),(200,176))
    for (a,b),(c,d) in zip(P,P[1:]):
        if x<=c:return b+(d-b)*(x-a)/(c-a)
BACK=lambda t:ss(7.6,27,t)
X0,Y0=1560,1690
END=lambda t:ss(54,68,t)
def cam(t):
    x,y,z=mix(X0+150,1440,BACK(t)),mix(Y0-60,1084,BACK(t)),mix(3.0,1.035,BACK(t)**.8);u=END(t)
    return mix(x,X0+150,u**.8),mix(y,Y0-40,u**.8),z*(3.0/1.035)**u
s.cam=cam
def lay(rig,x,y,z,nm,f=None,rate=1,pin=(0,0),depth=1):
    s.put(rig,x,y,1,whole=True,pivot=None,z=z,depth=depth,name=nm,f=f or (lambda t:dict(sx=1,sy=1)),rate=rate);s.pin(*pin)
lay('snowwood',0,0,-600,'background')
ST=[(17,33),(27,43),(38,53),(49,63),(59,76)]
ST=[(T(a),T(b)) for a,b in ST]
for n,(a,b) in enumerate(ST,1):lay(f'snowwood-{n}',0,0,-600+n,f'snow{n}');s.fade(lambda t,a=a,b=b,n=n:0 if n<5 and t>=ST[n][1]+.5 else ss(a,b,t),.5)
# the leaf near the eye, its shade and its snow
lay('rainshade-3',1560+6,1690+32,-561,'leafshade',lambda t:dict(sx=.62*4.2,sy=.56*4.2,turn=-6),1);s.fade(.45)
LK=.62;tw=lambda t:.5*noise(t,5,.5)
lay('snowleaf',X0,Y0+20,-560,'leaf',lambda t:dict(sx=LK,sy=LK*.9,turn=-6+tw(t)),4)
for n,(a,b) in enumerate(((15,29),(30,44),(47,64)),1):lay(f'snowleaf-{n}',X0,Y0+20,-560+n,f'leafsnow{n}',lambda t:dict(sx=LK,sy=LK*.9,turn=-6+tw(t)),4);s.fade(lambda t,a=T(a),b=T(b):ss(a,b,t),.5)
# ---- the one flake
A0,A1=.6,6.0;TX,TY=X0+30,Y0+18
def fl(t):
    u=min(1,max(0,(t-A0)/(A1-A0)));q=(1-u);w=ss(0,.16,q)
    return dict(x=TX+w*(86*sin(3.1*u*2+.4)+34*sin(9*u))+120*q*q,y=TY-560*(q*.86+.14*q*q)+10*w*sin(11*u),sx=.27*(1+.15*sin(7*t)*w),sy=(.27 if u<1 else .19)*(1-.2*sin(5*t)*w),turn=40*sin(2.2*t)*w)
lay('snowblob',0,0,-540,'one',fl,15);s.fade(lambda t:0 if t<A0 else 1-ss(12,18,t),1/30)
# a second and a third, that fall past
for i,(a,x,k) in enumerate(((6.9,X0+330,.18),(8.6,X0-280,.22),(9.6,X0+90,.16),(10.6,X0+520,.2),(11.2,X0-460,.18))):
    g=lambda t,a=a,x=x,i=i:dict(x=x+60*sin(.8*(t-a)+i)-14*(t-a),y=Y0-900+130*min(9,max(0,t-a)),turn=60*sin(t+i))
    lay('snowblob',0,0,-530,f'few{i}',lambda t,g=g,k=k:dict(g(t),sx=k,sy=k*1.05),10);s.fade(lambda t,a=a:1-ss(6,6.6,t-a) if t>=a else 0,.2)
# ---- the falling snow: sheets of real flakes, each one falls through the frame again and again
rr=random.Random(12);TALL=860
def sheet(kind,j,k,v,al,t0,t1,z,flip=1):
    t0,t1=T(t0),T(t1);tall=1720*k;span=max(tall*2,tall+2300);n=2
    for q in range(n):
        ph=q/n+rr.random()*.02;pos=lambda t,ph=ph:(t*v/span+ph)%1;x0=1440+rr.uniform(-60,60)
        def f(t,pos=pos,x0=x0,q=q):return dict(x=x0+160*(pos(t)-.5)*min(1,k)+40*sin(.5*t+j),y=-tall/2-70+pos(t)*span,sx=k*flip,sy=k)
        lay(f'snowfall-{kind}-{j}',0,0,z,f'{kind}{j}{q}{"m" if flip<0 else ""}',f,3,(0,0),0)
        gone=lambda t,pos=pos:pos(t)<1.05*v/span/3 or pos(t)>1-1.05*v/span/3
        s.fade(lambda t,gone=gone,al=al,t0=t0,t1=t1:0 if gone(t) else round(al*ss(t0,t1,t)*(1-.72*ss(50,67,t)),3),1/3)
sheet('far',1,1.62,150,.9,17,32,-300);sheet('far',2,2.0,200,.95,30,46,-299,-1)
sheet('mid',1,2.0,290,1,22,36,-200);sheet('mid',2,2.6,370,1,36,52,-199,-1)
sheet('near',1,2.4,520,.9,32,48,-100);sheet('near',2,4.2,760,.6,42,58,300,-1)
# ---- the branch: a real cedar branch, and the twelve heaps of snow of its photo (tools/shots/snowbough.py)
GO=45.0;BK=1.08;BX,BY=-125,800
HEAP=[(974.9, 547.8), (615.4, 644.2), (235.3, 983.7), (531.2, 1103.1), (350.0, 1123.3), (104.2, 1266.7), (294.6, 1506.2), (550.0, 1680.0), (1150.0, 1558.9), (674.3, 1468.6), (315.9, 367.5), (76.2, 478.0)]
#      when it begins to lie there, when it falls after GO (None: it stays)
WHEN=[(44,.62),(36,.30),(31,0),(39,.12),(43,.22),(47,.34),(33,.10),(46,.42),(37,.80),(50,None),(34,1.15),(41,None)]
WHEN=[(T(a),d) for a,d in WHEN]
def load(t):return sum(ss(a,43.5,t) for a,_ in WHEN)/len(WHEN)
def bend(t):
    w=-3.4+7.6*load(min(t,GO))**1.3+.22*noise(t,7,.35)
    if t>GO:u=t-GO;w=mix(4.2,-3.2,1-e(-u*5))-6.0*e(-u*.60)*sin(2*pi*.62*u)*(1-e(-u*6))+.22*noise(t,7,.35)
    return w
def tq(t):return dict(turn=bend(t),sx=BK,sy=BK)
def onbr(px,py,w):
    a=math.radians(w);X,Y=px*BK,(py-760)*BK;return BX+X*cos(a)-Y*sin(a),BY+X*sin(a)+Y*cos(a)
lay('snowbough',BX,BY,100,'twig',tq,15,(0,0))
lay('snowbough-white',BX,BY,101,'twigwhite',tq,15,(0,0));s.fade(lambda t:ss(17,33,t),.5)
for i,((px,py),(a,d)) in enumerate(zip(HEAP,WHEN)):
    out=GO+d if d is not None else 999
    def hp(t,px=px,py=py,a=a,out=out,i=i):
        k=mix(.30,1,ss(a,44,t))
        if t<=out:
            x,y=onbr(px,py,bend(t));return dict(x=x,y=y,turn=bend(t),sx=BK*(.45+.55*k),sy=BK*k)
        u=t-out;x,y=onbr(px,py,bend(out));v=1 if i%2 else -1
        return dict(x=x+(24+9*i)*u,y=y+90*u+1550*u*u,turn=bend(out)+v*(16+3*i)*u,sx=BK*(1-.12*u),sy=BK*(1-.12*u))
    lay(f'snowheap-{i+1}',0,0,104+i,f'heap{i}',hp,30,(0,0))
    s.fade(lambda t,a=a,out=out:ss(a,a+3,t) if t<=out+.45 else 1-ss(.45,.85,t-out),1/15)
# the powder: it falls behind the pieces, goes to one side with the air, and thins out
for i,(h,d,k) in enumerate(((3,.12,1.0),(7,.24,1.0),(2,.42,.85),(9,.95,.7),(11,1.3,.85),(3,.62,1.15),(8,.6,.6))):
    x0,y0=onbr(*HEAP[h-1],2)
    def pw(t,x0=x0,y0=y0,d=d,k=k,i=i):
        u=min(7,max(0,t-GO-d));return dict(x=x0+70*u+34*u*u,y=y0+260*(1-e(-2.2*u))+165*u,sx=k*(.42+.42*u)*(1 if i%2 else -1),sy=k*(.6+.50*u),turn=-10-7*(1-e(-u)))
    lay(f'snowpowder-{i%3+1}',0,0,103 if i%2 else 118,f'powder{i}',pw,30,(0,0));s.fade(lambda t,d=d:0 if t<GO+d else ss(0,.15,t-GO-d)*(.92*(1-ss(.7,3.0,t-GO-d))+.08*(1-ss(3,6.5,t-GO-d))),1/15)
lay('beddusk',1440,1080,900,'corners',lambda t:dict(sx=10,sy=10),1,(0,0),0);s.fade(.36)
s.black('dusk',lambda t:.03+.02*noise(t,9,8))
s.finish()
