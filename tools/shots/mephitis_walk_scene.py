"""The way of the eye in scenes/quiet-mephitis-walk: a small world in metres (B-055).

    python3 tools/shots/mephitis_walk_scene.py

It writes the scene file. Each trunk, heap, leaf and strip of floor has a place
(X to the side, Z ahead, in metres). The eye has a height, steps and a slow turn
of the head. The keys of `move` and `scale` follow from these. To tune the walk,
change the numbers here (STEPS, height, pan, the trees of each place), not the
keys. The pictures come from tools/shots/mephitis_walk.py.
"""

import json
import math
import random
from pathlib import Path

from PIL import Image

R = str(Path(__file__).resolve().parent.parent.parent) + "/"


class Sc:
    """The scene in the making: `d` is the file, `keys` its keys."""

    def __init__(s, length, seed, request):
        s.keys = []
        s.d = {"format": "bentfables-scene 1", "length": length, "drawn_fps": 30, "seed": seed, "paper": {"grey": 0.8, "grain": 0.05},
               "music": {"seed": seed, "request": request}, "camera": [], "cast": []}

    def put(s, t, who, part, ch, v):
        k = {"t": round(t, 3), "who": who}
        if part:
            k["part"] = part
        k[ch] = v if isinstance(v, list) else round(v, 3)
        k["ease"] = "inout"
        s.keys.append(k)

    def save(s):
        s.d["keys"] = sorted([k for k in s.keys if k["t"] <= s.d["length"]], key=lambda k: k["t"])
        out, items = ["{"], list(s.d.items())
        for i, (k, v) in enumerate(items):
            c = "," if i < len(items) - 1 else ""
            if isinstance(v, list):
                out.append(f' "{k}": [')
                out += ["  " + json.dumps(x) + ("," if j < len(v) - 1 else "") for j, x in enumerate(v)]
                out.append(" ]" + c)
            else:
                out.append(f' "{k}": {json.dumps(v)}{c}')
        Path(R + "scenes/quiet-mephitis-walk.scene.json").write_text("\n".join(out + ["}"]) + "\n")


L=48.0; r=random.Random(48)
s=Sc(L,291,"bpm=46")
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
DT=.1
def cast(name,asset,z,run=False,**k):
    m={"name":name,"rig":f"../assets/{asset}/{asset}.rig.json","at":[0,0],"scale":1,"pin":[0,0],"z":z}
    if run: m["run"]=0.0
    m.update(k); s.d["cast"].append(m)
def key(t,who,ch,v,part=None,e="linear"): s.put(t,who,part,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def frames(a,b):
    n=round((b-a)/DT); return [round(a+i*DT,3) for i in range(n+1)]
def show(who,a,b):
    if a>0: s.put(0,who,None,"fade",0); s.keys[-1]["ease"]="step"; key(a-.005,who,"fade",1,None,"step")
    if b<L: key(b-.005,who,"fade",0,None,"step")
def track(who,ts,f,turn=False):
    """f(t) -> x, y, sx, sy, (turn); thinned where nothing changes"""
    last=None
    for i,t in enumerate(ts):
        v=f(t); v=(round(v[0],1),round(v[1],1),round(v[2],4),round(v[3],4))+tuple(round(q,2) for q in v[4:])
        nxt=None
        if last is not None and v==last and i<len(ts)-1:
            held=t; continue
        if last is not None and ts[i-1]!=lt: put(who,ts[i-1],last)
        put(who,t,v); last=v; lt=t
def put(who,t,v):
    key(t,who,"move",[v[0],v[1]]); key(t,who,"scale",[v[2],v[3]])
    if len(v)>4: key(t,who,"turn",v[4])

# ---- the steps: (time, how long). 0.8 s each, slower at the end
STEPS=[]; t=25.2
while t<43.0: STEPS.append((t,.8,.62)); t+=.8
for d,l in ((1.0,.56),(1.2,.46),(1.5,.34)): STEPS.append((t,d,l)); t+=d
STOP=t
def gone(t):
    m=0
    for a,d,l in STEPS:
        if t<=a: break
        u=min(1,(t-a)/d); m+=l*(u-.09*math.sin(2*math.pi*u))
    return m
def beat(t):
    """how he sways: metres to the side, metres down, stage pixels of the whole view"""
    x=dy=py=0
    for i,(a,d,l) in enumerate(STEPS):
        if a<=t<a+d:
            u=(t-a)/d; k=l/.62*(ease((t-25.2)/1.2) if t<26.4 else 1)
            x=.022*k*math.sin(math.pi*u)*(1 if i%2 else -1); dy=.02*k*(math.cos(2*math.pi*u)*.5+.5-1 if False else -(math.sin(math.pi*u)**2)+.0)
            py=5*k*math.exp(-((u-.1)/.13)**2)
    m=max(.0,min(1,(height(t)-.16)/1.44)); x+=(.0012+.011*m)*math.sin(t*.55)+(.0+.003*m)*math.sin(t*1.1+1); dy+=(.0008+.003*m)*math.sin(t*1.5)
    return x,dy,py
# ---- the eye: height, and the look to the side in pixels
def height(t):
    if t<10.2: return .16+.0011*math.sin(t*1.7)
    a=ease((t-10.2)/2.3); b=ease((t-13.9)/2.9)
    return .16+.62*a+.82*b-.05*math.exp(-((t-13.1)/.5)**2)-.05*math.exp(-((t-17.2)/.45)**2)
PAN=3440
def pan(t): return PAN*ease((t-18.0)/3.0)+120*ease((t-21.3)/1.5)-190*ease((t-22.9)/1.7)+70*ease((t-24.7)/1.5)
def look(t,H=900): 
    # small tilts of the head while he gets up
    q=34*math.exp(-((t-11.4)/.55)**2)-46*math.exp(-((t-15.4)/.7)**2)
    return H+q
F=2400
class Shot:
    def __init__(o,n,a,b,F=2400,H=900,floor="near",zmin=2.9,zmax=4.7,eye=None,px=None,s0=None):
        o.n,o.a,o.b,o.F,o.H,o.eye,o.px=n,a,b,F,H,eye or (lambda t:1.6),px or (lambda t:0); o.g0=gone(a); o.ts=frames(a,b)
        if floor: o.floor(floor,zmin,zmax)
    def s(o,t): return gone(t)-o.g0
    def view(o,t):
        x,dy,py=beat(t); return x,o.eye(t)+dy,(o.H(t) if callable(o.H) else o.H)+py
    def floor(o,kind,zmin,zmax):
        across,deep={"near":(800,250),"down":(1100,900)}[kind]; D=1.75/8; end=zmax+o.s(o.b)
        n=math.floor(zmin/D)
        rr=random.Random(7+o.n); shift={}
        while n*D<end:
            z=n*D; who=f"f{o.n}-{n}"; tile=n//8
            sh=shift.setdefault(tile,rr.uniform(-.9,.9))
            ts=[t for t in o.ts if z+D-o.s(t)>zmin*.93 and z-o.s(t)<zmax]
            if len(ts)>1:
                part=8-n%8   # part 8 is the nearest of a tile
                cast(who,f"walk-floor-{kind}-{part}",-z,True)
                def f(t):
                    x,h,H=o.view(t); d=max(z-o.s(t),zmin*.6); e=d+D; y0,y1=H+o.F*h/e,H+o.F*h/d
                    return 1440+(sh-x)*o.F/(d+D/2)-o.px(t),y0,o.F/(d+D/2)/across,(y1-y0)/(D*deep)
                track(who,ts,f); seen=lambda t: round(max(0,min(1,(zmax-(z-o.s(t)))/.9)),3)
                last=ts[-1]+DT if ts[-1]<o.b-.01 else o.b
                if ts[0]>0: s.put(0,who,None,"fade",0); s.keys[-1]["ease"]="step"
                pv=None
                for i,t in enumerate(ts):
                    if t>last-.01 and last<L: break
                    v=seen(t)
                    if pv is None: key(t-.005 if t>0 else 0,who,"fade",v,None,"step")
                    elif v!=pv: key(t,who,"fade",v)
                    elif i+1<len(ts) and seen(ts[i+1])!=v: key(t,who,"fade",v)
                    pv=v
                if last<L: key(last-.005,who,"fade",0,None,"step")
            n+=1
    def back(o,asset,Zb,k=1.5,px0=0,z=-80):
        who=f"b{o.n}"; cast(who,asset,z); show(who,o.a,o.b)
        def f(t):
            x,h,H=o.view(t); q=Zb/(Zb-o.s(t)); return 1440+px0-o.px(t)-x*o.F/Zb,H+(h-1.6)*o.F/Zb,k*q,k*q
        track(who,o.ts,f)
    def tree(o,tr,X,Z,ppm,flip=False,size=1.):
        who=f"t{o.n}-{tr}-{round(Z*10)}"; ts=[t for t in o.ts if Z-o.s(t)>.45]
        cast(who,f"walk-tree-{tr}",-Z-.01); show(who,ts[0],ts[-1]+DT if ts[-1]<o.b-.01 else o.b)
        def f(t):
            x,h,H=o.view(t); d=Z-o.s(t); k=o.F/d/ppm*size; return 1440+(X-x)*o.F/d-o.px(t),H+o.F*h/d,-k if flip else k,k
        track(who,ts,f)
WIDE={"467":.30,"262":.72,"158":.62,"25":.3,"168":.5}
def foot(shot,tr,X,Z,px=None,a=None):
    """leaves lie against the foot of a trunk, so that it has no cut line"""
    rr=random.Random(round(Z*100)+shot.n); w=WIDE[tr]; n=max(3,round(w/.13))
    for j in range(n):
        dx=-w*.72+1.44*w*(j+.5)/n+rr.uniform(-.03,.03); k=rr.uniform(.95,1.35); fl=rr.random()<.5; mo=rr.choice((1,2,2)); lo=rr.uniform(.05,.12)
        who=f"h{shot.n}-{tr}-{round(Z*10)}-{j}"; ts=[t for t in shot.ts if Z-shot.s(t)>.5 and t>=(a or 0)]; cast(who,f"walk-mound-{mo}",-Z+.05+j*.01)
        show(who,ts[0],ts[-1]+DT if ts[-1]<shot.b-.01 else shot.b)
        def f(t):
            x,h,H=shot.view(t); d=Z-shot.s(t)-.06; q=shot.F/d/3000*k; return 1440+(px(t) if px else -shot.px(t))+(X+dx-x)*shot.F/d,H+shot.F*(h+lo)/d,-q if fl else q,q*.85
        track(who,ts,f)
PPM={"158":434,"262":335,"467":434,"440":600,"25":250,"168":250}

# ==== 1. he lies at the creek, gets up, turns away, stands, and begins to walk (0-30.0)
A=Shot(1,0,30.0,H=look,eye=height,px=pan,zmin=1.2,zmax=4.3)
A.back("walk-wood-1",14,1.72,px0=PAN)
who="creek"; cast(who,"bg-georgia-woods",-79,pin=[1314,1420]); show(who,0,21.1)
ts=[t for t in A.ts if t<=21.1]
def creek(t):
    x,h,H=A.view(t); u=(h-.16)/1.44; k=1.55-.28*u; return 1470-60*u-pan(t)-x*300,H+30+F*h/8*.93,k
def c0(t): x,y,k=creek(t); return x,y,k,k
track(who,ts,c0)
# the water: pictures of it slide inside an opening, two by turns
FALLS=[(835,1150),(1000,925),(1240,925),(1420,1030),(1560,1000),(1830,1010),(1800,1190),(1620,1425),(835,1425)]
STREAM=[(0,1700),(500,1660),(1000,1560),(1500,1530),(1700,1600),(1450,1740),(1500,1900),(1100,2100),(0,2160)]
for nm,poly,per,dx,dy,top in(("falls",FALLS,1.3,-6,95,.85),("stream",STREAM,2.6,-90,26,.6)):
    for j in(0,1):
        who=f"{nm}{j+1}"; cast(who,f"walk-{nm}",-78+j*.1,inside={"of":"creek","points":[list(p) for p in poly]})
        t=-per*(.5 if j else 0)
        while t<21.1:
            for q in range(9):
                u=q/8; T=t+per*u
                if T<0 or T>21.1: continue
                x,y,k=creek(min(T,21.1)); e=.01 if q==0 else(-.01 if q==8 else 0); TT=max(0,T+e)
                key(TT,who,"move",[round(x-1314*k+dx*k*(u-.5),1),round(y-1420*k+dy*k*(u-.5),1)]); key(TT,who,"scale",[round(k,4),round(k,4)])
                key(TT,who,"fade",round(top*math.sin(math.pi*u),3) if 0<q<8 else 0)
            t+=per
        key(21.1,who,"fade",0,None,"step")
# leaves that stand up before the eye
def row(who,X,Z,flip,k=1.,low=0,end=16.5,soft=False):
    cast(who,"walk-heap-soft" if soft else "walk-heap",-Z)
    def f(t):
        x,h,H=A.view(t); q=F/Z/3000*k*(3 if soft else 1); return 1440+(X-x)*F/Z-pan(t),H+F*(h+low)/Z,-q if flip else q,q
    ts=[t for t in A.ts if t<=end]; show(who,0,end); track(who,ts,f)
for i,(X,Z,fl,k,lo) in enumerate([(-2.6,4.2,0,1.3,.02),(-1.5,4.1,1,1.2,.04),(-.35,4.25,0,1.2,.05),(.8,4.15,1,1.25,.03),(1.9,4.2,0,1.2,.05),(2.9,4.1,1,1.3,.02)]): row(f"bank{i}",X,Z,fl,k,lo,21.1)
# far to near. Each heap stands alone, so that no edge meets its own mirror
for i,(X,Z,fl,k,lo) in enumerate([(-.95,2.3,0,1.2,0),(.0,2.25,1,1.1,.02),(.75,2.2,0,1.2,.0),(1.35,2.15,1,1.1,0),(-.55,1.4,1,1.1,.03),(.12,1.36,0,1.1,.045),(.7,1.33,1,1.15,.01),
    (-.36,.82,0,1.05,.03),(.2,.79,1,1.0,.055),(.55,.76,0,1.1,.02),(-.02,.62,0,.95,.085),(-.27,.36,1,1.15,.06),(.31,.33,0,1.2,.075)]): row(f"heap{i}",X,Z,fl,k,lo,soft=Z<.5)
# the twig near the eye. It falls away when he gets up. The ants go along it
TW=[1180,1640]; 
def twig(t):
    x,h,H=A.view(t); u=max(0,t-10.9); g=u*u*900; lift=(h-.16)*1500 if u<=0 else 0
    return 2400-x*2600+u*120,1600+lift*.4+g+(height(10.9)-.16)*600*(u>0),1.55,1.55,-81+8*ease((t-10.2)/.8)+u*70
cast("twig","walk-twig",3); ts=[t for t in A.ts if t<=12.6]; show("twig",0,12.6); track("twig",ts,twig)
def ant(who,asset,a,b,p0,p1,k,flip,z,f=5.2,stops=()):
    cast(who,asset,z); show(who,a,b); ts=frames(a,b); T=b-a
    way=[0.]
    for t in ts[1:]:
        v=1.0+.45*math.sin(t*2.3+k*9)
        for c,d in stops:
            if c<=t<c+d: v=.02
        way.append(way[-1]+v)
    ang=math.degrees(math.atan2(p1[1]-p0[1],p1[0]-p0[0])); ang=ang if not flip else ang-180
    def f1(t):
        i=min(len(ts)-1,round((t-a)/DT)); u=way[i]/way[-1]; x=p0[0]+(p1[0]-p0[0])*u; y=p0[1]+(p1[1]-p0[1])*u+5*math.sin(u*37)
        return x,y,k,k,ang+3*math.sin(u*29)
    track(who,ts,f1)
    ph=0; 
    for i,t in enumerate([a+.05*j for j in range(int(T/.05)+1)]):
        w=way[min(len(ts)-1,int((t-a)/DT))]; ph=w*f*.62
        for part,q,A_ in(("a",0,13),("b",2.1,15),("c",4.2,14)): key(t,who,"turn",round(A_*math.sin(ph+q),1),part)
def on(u,up=34): return (2400-u*2300,1600-u*365-up)   # a place on the twig, 0 at its thick end
ant("ant1","walk-ant-2",1.2,8.6,on(-.2,40),on(.98,38),.38,True,4,stops=((4.4,.7),))
ant("ant2","walk-ant-1",3.6,10.2,on(1.04,36),on(.12,40),.35,False,4.2,stops=((6.3,.5),(8.4,.4)))
ant("ant3","walk-ant-2",.0,6.4,(1750,1420),(760,1330),.26,True,2.5,stops=((2.6,.6),))
# the trees of the first place
A.tree("440",0,1.55,600)  # stands between the creek and the wood. Placed by hand below
k0=[k for k in s.keys if k["who"]=="t1-440-16"]; s.keys=[k for k in s.keys if k["who"]!="t1-440-16"]
s.d["cast"]=[m for m in s.d["cast"] if m["name"]!="t1-440-16"]; cast("seam","walk-tree-440",-1.5)
def seam(t):
    x,h,H=A.view(t); d=1.7; return 1440+PAN*.55-pan(t)*1.12+260-x*F/d,H+F*h/d,F/d/600,F/d/600
ts=[t for t in A.ts if 16.8<=t<=22.5]; show("seam",16.8,22.5); track("seam",ts,seam)
def put_tree(shot,tr,X,Z,flip=False,a=None):
    """a tree of the first place: it comes in with the turn"""
    who=f"t{shot.n}-{tr}-{round(Z*10)}"; ts=[t for t in shot.ts if t>=a and Z-shot.s(t)>.45]; cast(who,f"walk-tree-{tr}",-Z-.01)
    show(who,ts[0],shot.b); 
    def f(t):
        x,h,H=shot.view(t); d=Z-shot.s(t); k=shot.F/d/PPM[tr]; return 1440+PAN-pan(t)+(X-x)*shot.F/d,H+shot.F*h/d,-k if flip else k,k
    track(who,ts,f)
foot(A,"467",1.75,5.6,lambda t:PAN-pan(t),17.6); foot(A,"262",-2.75,8.2,lambda t:PAN-pan(t),17.6)
put_tree(A,"262",-2.75,8.2,False,17.6); put_tree(A,"467",1.75,5.6,False,17.6); put_tree(A,"158",3.9,8.8,True,17.6); foot(A,"158",3.9,8.8,lambda t:PAN-pan(t),17.6)

cast("wake","walk-wake",90,at=[1440,1080],scale=[4.1,4.1]); s.put(0,"wake",None,"fade",1); key(.5,"wake","fade",1); key(2.6,"wake","fade",0,None,"inout")
cast("dark","walk-dark",91,at=[1440,1080],scale=[400,300]); s.put(0,"dark",None,"fade",1); key(.35,"dark","fade",.96); key(2.1,"dark","fade",.12,None,"inout"); key(3.2,"dark","fade",0,None,"inout")

# ==== 2. deeper in the wood (30.0-34.8)
B=Shot(2,30.0,34.8); B.back("walk-wood-2",15,1.55)
B.tree("25",-1.05,5.6,250); B.tree("158",1.55,4.6,434); B.tree("467",-2.7,7.6,434,True); B.tree("262",3.3,9.5,335)
foot(B,"467",-2.7,7.6); foot(B,"158",1.55,4.6); foot(B,"262",3.3,9.5)

def mist(o,Z,top,a=None,px=None):
    who=f"m{o.n}-{round(Z*10)}"; a=o.a if a is None else a; cast(who,"walk-mist",-Z,at=[0,0]); show0=[(a,top),(o.b,top)]
    if a>0: s.put(0,who,None,"fade",0); s.keys[-1]["ease"]="step"
    key(a-.005 if a else 0,who,"fade",top,None,"step")
    if o.b<L: key(o.b-.005,who,"fade",0,None,"step")
    track(who,[t for t in o.ts if t>=a],lambda t:(1440+(px(t) if px else 0),o.view(t)[2]-20,420,8.5))
def mound(o,X,Z,n,flip,k,a=None,px=None):
    who=f"d{o.n}-{round(Z*100)}-{round(X*100)+300}"; ts=[t for t in o.ts if t>=(a or 0) and 1.9<Z-o.s(t)<7.5]
    if len(ts)<3: return
    for w,asset,dz in((who+"s","walk-shade",.02),(who,f"walk-mound-{n}",0)):
        cast(w,asset,-Z-dz); soft=ts[0]>o.a+.05 and not a
        if ts[0]>0: s.put(0,w,None,"fade",0); s.keys[-1]["ease"]="step"
        key(ts[0]-(.005 if not soft else 0),w,"fade",0 if soft else 1,None,"step")
        e=ts[-1]+DT if ts[-1]<o.b-.01 else o.b
        if soft: key(min(ts[0]+.6,e-.02),w,"fade",1)
        if e<L: key(e-.005,w,"fade",0,None,"step")
        def f(t):
            x,h,H=o.view(t); d=Z-o.s(t); q=o.F/d/3000*k; X0=1440+(px(t) if px else -o.px(t))+(X-x)*o.F/d; Y=H+o.F*h/d
            return (X0,Y+14*q,q*4.3,q*2.1) if dz else (X0,Y,-q if flip else q,q*.78)
        track(w,ts,f)
def mounds(o,n,Z0,Z1,seed,free=None,**kw):
    rr=random.Random(seed)
    for i in range(n):
        Z=Z0+(Z1-Z0)*(i+rr.random()*.8)/n; X=rr.choice((-1,1))*rr.uniform(.3,2.3)*(1 if Z<6 else 1.4)
        if free and free(X,Z): continue
        mound(o,X,Z,rr.choice((1,2,2)),rr.random()<.5,rr.uniform(.8,1.9),**kw)
def steps(o,ahead,seed,n=7):
    """at each step a low wave of leaves: left, then right"""
    rr=random.Random(seed)
    for q,(a1,d1,l1) in enumerate(STEPS):
        if not o.a-.2<=a1<o.b-.3: continue
        th=a1+.35*d1; Xf=.22 if q%2 else -.22; Z0=o.s(th)+ahead
        for j in range(n):
            X=Xf+rr.gauss(0,.15); Z=Z0+rr.uniform(-.22,.3); kind=rr.choice((1,2,3,2,3,4)); size=rr.uniform(1.8,2.7); who=f"w{o.n}-{q}-{j}"
            ts=[t for t in o.ts if 2.3<Z-o.s(t)<6.4 and t>21.5]
            if len(ts)<4: continue
            cast(who,f"walk-leaf-{kind}",-Z+.35); e=ts[-1]+DT if ts[-1]<o.b-.01 else o.b
            s.put(0,who,None,"fade",0); s.keys[-1]["ease"]="step"; soft=ts[0]>o.a+.05
            key(ts[0]-(0 if soft else .005),who,"fade",0 if soft else 1,None,"step")
            if soft: key(min(ts[0]+.4,e-.02),who,"fade",1)
            if e<L: key(e-.005,who,"fade",0,None,"step")
            sd=1 if X>Xf else -1; if_=rr.uniform(.8,1.3); hit=th+rr.uniform(0,.14); a0=rr.uniform(0,360)
            def f(t):
                x,h,H=o.view(t); d=Z-o.s(t); g=up=0
                if t>hit: u=t-hit; g=(1-math.exp(-u/.15))*(.68+.32*math.exp(-max(0,u-.5)/.5)); up=.035*if_*math.exp(-((u-.17)/.12)**2)
                XX=X+sd*.36*if_*g; dd=d+.10*g; k=o.F/dd/2500*size
                return 1440+(XX-x)*o.F/dd-(o.px(t)-PAN if o.n==1 else 0),H+o.F*(h-up)/dd,k,k*(.5+2*up)
            track(who,ts,f); key(0,who,"turn",round(a0,1),"leaf","step"); key(hit,who,"turn",round(a0,1),"leaf","step"); key(hit+.35,who,"turn",round(a0+sd*70*if_,1),"leaf","inout"); key(hit+1.2,who,"turn",round(a0+sd*52*if_,1),"leaf","inout")
# loose leaves: something goes through them, they go aside and come half back
def leaves(o,n,X0,Z0,Z1,reach,seed,big=1.):
    rr=random.Random(seed)
    for i in range(n):
        X=rr.uniform(-X0,X0); Z=Z0+(Z1-Z0)*(i+rr.random())/n; kind=rr.choice((1,2,3,1,2,3,4,5)); size=rr.uniform(.75,1.15)*big
        who=f"l{o.n}-{i}"; ts=[t for t in o.ts if .62<Z-o.s(t)<(6.2 if o.n!=3 else o.zmax-.1)]
        if len(ts)<3: continue
        hit=None; strong=0; sd=1
        for q,(a1,d1,l1) in enumerate(STEPS):
            th=a1+.42*d1
            if not o.a-.3<=a1<o.b: continue
            Xf=.15 if q%2 else -.15; dz=Z-o.s(th)-reach
            if abs(dz)<.34 and abs(X-Xf)<.34:
                hit=th+max(0,dz)*.35; strong=math.exp(-((X-Xf)/.26)**2-(dz/.28)**2)*rr.uniform(.7,1.25); sd=1 if X>Xf else -1; break
        a0=rr.uniform(0,360)
        cast(who,f"walk-leaf-{kind}",-Z+.4); show(who,ts[0],ts[-1]+DT if ts[-1]<o.b-.01 else o.b)
        if ts[0]>o.a+.05:
            s.keys=[k for k in s.keys if not(k["who"]==who and "fade" in k)]
            s.put(0,who,None,"fade",0); key(ts[0],who,"fade",0); key(min(ts[0]+.5,o.b-.02),who,"fade",1); key((ts[-1]+DT if ts[-1]<o.b-.01 else o.b)-.005,who,"fade",0,None,"step")
        spin=rr.uniform(25,75)*sd*rr.choice((1,1,-1)); push=rr.uniform(.16,.34)
        def f(t):
            x,h,H=o.view(t); d=Z-o.s(t); g=up=0
            if hit is not None and t>hit:
                u=t-hit; g=(1-math.exp(-u/.16))*(.62+.38*math.exp(-max(0,u-.45)/.5)); up=.035*math.exp(-((u-.16)/.13)**2)
            XX=X+sd*push*strong*g; dd=d+.10*strong*g; q=o.F/dd/2500*size; fl=min(1,h/dd*1.05)
            return 1440+(XX-x)*o.F/dd,H+o.F*(h-up*strong)/dd,q,q*fl
        track(who,ts,f)
        key(0,who,"turn",round(a0,1),"leaf","step")
        if hit is not None:
            key(hit,who,"turn",round(a0,1),"leaf","step"); key(hit+.3,who,"turn",round(a0+spin*strong,1),"leaf","inout"); key(hit+1.1,who,"turn",round(a0+spin*strong*.7,1),"leaf","inout")
A.zmax=B.zmax=4.7
leaves(B,24,.8,3.1,8.0,3.45,21)

# ==== 3. he looks down: his way through the leaves (34.8-39.6)
C=Shot(3,34.8,39.6,F=3115,H=-1993,floor="down",zmin=1.15,zmax=3.4); C.zmax=3.0
leaves(C,125,.8,1.0,6.6,1.72,33)

# ==== 4. the last place: slower, and he stops (39.6-48)
D4=Shot(4,39.6,48.0); D4.zmax=4.7; D4.back("walk-wood-3",16,1.55)
D4.tree("168",-1.6,9.7,250); D4.tree("158",1.45,4.3,434); D4.tree("467",-3.3,7.2,434); D4.tree("262",3.35,10.4,335,True); foot(D4,"467",-3.3,7.2); foot(D4,"158",1.45,4.3); foot(D4,"262",3.35,10.4)
leaves(D4,24,.8,3.1,8.0,3.45,44)
W1=lambda t:PAN-pan(t)
mist(A,9.5,.15,17.6,W1); mist(A,6.6,.07,17.6,W1); mist(B,8.5,.15); mist(B,6.6,.07); mist(D4,9.0,.15); mist(D4,6.6,.06)
mounds(A,30,2.9,9.0,5,None,a=17.6,px=W1); mounds(B,30,2.9,9.0,6); 
sk=lambda X,Z: Z-D4.s(48)>5.4 and .8<X<3
mounds(D4,36,2.9,10.2,9,sk)
steps(A,3.4,61,7); steps(B,3.4,62,7); steps(D4,3.4,64,7)


# she lies there from the first moment of the last place, small and still (the figures and numbers of the second part)
xe,he,He=D4.view(L); dS=F*he/(1455-He); ZS=D4.s(L)+dS
for w,asset,z,pin,at,sc in (("mephitis-shade","mephitis-shade",-70.40,[880,1120],(2010,1455),.21875),("mephitis-3","mephitis-3",-70.30,[880,1120],(2010,1455),.21875),("mephitis-hem","mephitis-hem",-70.01,[1024,970],(2050,1427),.235)):
    cast(w,asset,z,pin=pin); show(w,D4.a,L)
    def f(t):
        x,h,H=D4.view(t); d=ZS-D4.s(t); q=dS/d; XS=(at[0]-1440)*dS/F+xe; YS=(at[1]-1455)/F*dS
        return 1440+(XS-x)*F/d,H+F*(h+YS)/d,sc*q,sc*q
    track(w,D4.ts,f); key(L,w,"fade",0,None,"step")
# leaves over the line where the near floor ends, in the last picture
rr=random.Random(17)
for i in range(13): mound(D4,-2.7+5.4*(i+rr.uniform(.1,.9))/13,D4.s(L)+rr.uniform(4.2,4.75),rr.choice((1,2)),rr.random()<.5,rr.uniform(1.0,1.7))
print("she lies at",round(dS,2),"m, scale at the cut",round(.21875*dS/(ZS-D4.s(D4.a)),3))
# ---- take out what no frame shows, and thin the keys
def thin():
    from bisect import bisect_right
    by={}
    for k in sorted(s.keys,key=lambda k:k["t"]):
        for c in("move","scale","turn","fade"):
            if c in k: by.setdefault((k["who"],k.get("part"),c),[]).append([k["t"],k[c],k["ease"]])
    def val(ks,t):
        if not ks: return None
        i=bisect_right([k[0] for k in ks],t+1e-9)-1
        if i<0: return ks[0][1]
        if i+1>=len(ks) or ks[i+1][2]=="step": return ks[i][1]
        a,b=ks[i],ks[i+1]; u=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1
        return [p+(q-p)*u for p,q in zip(a[1],b[1])] if isinstance(a[1],list) else a[1]+(b[1]-a[1])*u
    rigs={}; out=set(); n0=len(s.keys)
    for m in s.d["cast"]:
        w=m["name"]
        if "run" in m or w in("wake","dark","creek") or w.startswith(("m","b","falls","stream")): continue
        if m["rig"] not in rigs:
            P=json.load(open(R+m["rig"][3:]))["parts"]; box=[]
            for p in P:
                im=Image.open(R+m["rig"][3:].rsplit("/",1)[0]+"/"+p["file"]); x0,y0=p["at"][0]-p["pin"][0],p["at"][1]-p["pin"][1]; box.append((x0,y0,x0+im.width,y0+im.height))
            rigs[m["rig"]]=(min(b[0] for b in box),min(b[1] for b in box),max(b[2] for b in box),max(b[3] for b in box))
        b=rigs[m["rig"]]; rad=max(abs(v) for v in b)*1.42; turned=(w,None,"turn") in by or any(k[0]==w and k[2]=="turn" for k in by)
        mv,sc,fa=by.get((w,None,"move"),[]),by.get((w,None,"scale"),[]),by.get((w,None,"fade"),[]); seen=False
        for i in range(int(L*10)+1):
            t=i/10
            if fa and t>=fa[0][0]-1e-9 and val(fa,t)<=.004: continue  # before its first key a figure shows
            x,y=val(mv,t); q=val(sc,t); q=q if isinstance(q,list) else [q,q]
            if turned: X0,X1,Y0,Y1=x-rad*abs(q[0]),x+rad*abs(q[0]),y-rad*max(map(abs,q)),y+rad*max(map(abs,q))
            else: xs=sorted((x+b[0]*q[0],x+b[2]*q[0])); X0,X1,Y0,Y1=xs[0],xs[1],y+b[1]*q[1],y+b[3]*q[1]
            if X1>-20 and X0<2900 and Y1>-20 and Y0<2180: seen=True; break
        if not seen: out.add(w)
    s.d["cast"]=[m for m in s.d["cast"] if m["name"] not in out]
    keys=[]
    for (w,p,c),ks in by.items():
        if w in out: continue
        lin=lambda i: ks[i][2]=="linear"
        big=max((max(abs(v) for v in k[1]) if isinstance(k[1],list) else abs(k[1])) for k in ks) or 1
        fine=w[0] in "ft" or w.startswith(("creek","mephitis","heap")); tol={"move":.7 if fine else 1.4,"scale":big*(.0012 if fine else .004),"turn":.5,"fade":.015}[c]; keep=[]; i=0
        while i<len(ks):
            keep.append(ks[i]); j=i+1
            while j+1<len(ks) and lin(j) and lin(j+1):
                a,z=ks[i],ks[j+1]; ok=True
                for m in range(i+1,j+1):
                    u=(ks[m][0]-a[0])/(z[0]-a[0]) if z[0]>a[0] else 0; A_=a[1] if isinstance(a[1],list) else [a[1]]; Z_=z[1] if isinstance(z[1],list) else [z[1]]; M=ks[m][1] if isinstance(ks[m][1],list) else [ks[m][1]]
                    if any(abs(aa+(zz-aa)*u-mm)>tol for aa,zz,mm in zip(A_,Z_,M)): ok=False; break
                if not ok or z[0]-a[0]>4: break
                j+=1
            i=j
        for t,v,e in keep:
            k={"t":t,"who":w}
            if p: k["part"]=p
            k[c]=v; k["ease"]=e; keys.append(k)
    one={}; rest=[]
    for k in keys:
        q=(k["t"],k["who"],k.get("part"),k["ease"]); e=k.pop("ease")
        if q in one: one[q].update({c:k[c] for c in("move","scale","turn","fade") if c in k})
        else: one[q]=k; rest.append((k,e))
    keys=[]
    for k,e in rest: k["ease"]=e; keys.append(k)
    s.keys=keys; print("taken out",len(out),"members; keys",n0,"->",len(keys))
for m in s.d["cast"]: m["z"]=round(m["z"]*100)
thin()
# no figure of a place may stay after its cut
for w in {k["who"] for k in s.keys}:
    if w[1:2] in "123" and w[0] in "fltdhwbm" and w[2:3]=="-" or w in("b1","b2","b3"):
        fk=[k for k in sorted(s.keys,key=lambda k:k["t"]) if k["who"]==w and "fade" in k]; end={"1":30.0,"2":34.8,"3":39.6}[w[1]]
        assert fk and fk[-1]["fade"]==0 and fk[-1]["t"]<=end,(w,fk[-2:])
s.save(); print(len(s.d["cast"]),len(s.keys),"stops at",round(STOP,2),"m",round(gone(48),2))
