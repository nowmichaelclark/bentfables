"""The way of the eye in scenes/quiet-mephitis-walk: a small world in metres (B-055).

    python3 tools/shots/mephitis_walk_scene.py

It writes the scene file. Each trunk, heap, leaf and strip of floor has a place
(X to the side, Z ahead, in metres). The eye has a height, steps and a slow turn
of the head. The keys of `move` and `scale` follow from these. To tune the walk,
change the numbers here (STEPS, height, pan, the trees of each place), not the
keys. The ground is rows of leaf banks (tools/shots/rows.py): no floor of a photo. The pictures come from tools/shots/mephitis_walk.py.
"""

import json
import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rows import KINDS, ground, spread  # noqa: E402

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


L=60.0; T0=29.0; CUT=(35.4,42.0,48.2);  # the first step, the cuts between the places
r=random.Random(48)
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
STEPS=[]; t=T0
for _ in range(31): STEPS.append((round(t,3),.8,.62)); t+=.8
for d,l in ((1.0,.56),(1.15,.48),(1.35,.38),(1.7,.26)): STEPS.append((round(t,3),d,l)); t+=d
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
            u=(t-a)/d; k=l/.62*(ease((t-T0)/1.2) if t<T0+1.2 else 1)
            x=.022*k*math.sin(math.pi*u)*(1 if i%2 else -1); dy=.02*k*(math.cos(2*math.pi*u)*.5+.5-1 if False else -(math.sin(math.pi*u)**2)+.0)
            py=5*k*math.exp(-((u-.1)/.13)**2)
    m=max(.0,min(1,(height(t)-.16)/1.44)); x+=(.0012+.011*m)*math.sin(t*.55)+(.0+.003*m)*math.sin(t*1.1+1); dy+=(.0008+.003*m)*math.sin(t*1.5)
    return x,dy,py
# ---- the eye: height, and the look to the side in pixels
def height(t):
    if t<13: return .16+.0011*math.sin(t*1.7)
    a=ease((t-13)/3.1); b=ease((t-17.9)/3.9)
    return .16+.62*a+.82*b-.05*math.exp(-((t-16.9)/.6)**2)-.05*math.exp(-((t-22.2)/.55)**2)
PAN=3440
def pan(t): return PAN*ease((t-22.8)/3.4)+120*ease((t-26.3)/1.2)-190*ease((t-27.5)/1.3)+70*ease((t-28.6)/1.2)
def look(t,H=900): 
    # small tilts of the head while he gets up
    q=34*math.exp(-((t-14.6)/.7)**2)-46*math.exp(-((t-19.9)/.9)**2)
    return H+q
CREST=.15  # metres: so high the leaves of a row reach over its ground line
F=2400
class Shot:
    def __init__(o,n,a,b,F=2400,H=900,floor=None,zmin=2.9,zmax=4.7,eye=None,px=None,s0=None):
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
    def rows(o,near,far,seed,low=0,only=None,name="r",**kw):
        """banks of leaves from near to far: close together where he walks, wider apart far away"""
        rr=random.Random(seed); end=o.s(o.b)+4.5; Zs=[]; z=near
        while z<min(end,far): Zs.append(round(z,2)); z+=.40+.03*rr.random()
        while z<far: Zs.append(round(z,2)); z=(z-o.s(o.b)*.5)*1.13+o.s(o.b)*.5
        o.Z=getattr(o,"Z",[])+Zs
        for i,Z in enumerate(Zs):
            dmin=max(Z-o.s(o.b),1.2 if o.n==1 else 2.3); kind="far" if dmin>8 else "big" if Z<end-1.2 or Z<end+1.6 and rr.random()<.5 else "wide"
            ppm,wide,_=KINDS[kind]; who=f"{name}{o.n}-{i}"; sh=rr.uniform(-.5,.5)*min(wide/ppm,2.6); fl=rr.random()<.5; tall=rr.uniform(.92,1.08)
            ts=[t for t in o.ts if Z-o.s(t)>.4 and (o.eye(t)-.42)*o.F/(Z-o.s(t))<1330]
            cast(who,f"bank-{kind}-{rr.choice((1,2,3) if kind=='big' else (1,2))}",-Z,True,**kw)
            show(who,ts[0],ts[-1]+DT if ts[-1]<o.b-.01 else o.b)
            turned=PAN if o.n==1 else 0  # the eye has turned by PAN before it walks: the rows grow from the middle of that picture, as the trees do
            def f(t):
                x,h,H=o.view(t); d=Z-o.s(t); k=o.F/d/ppm; return 1440+turned-o.px(t)+(sh-turned*Z/o.F-x)*o.F/d,H+o.F*(h-o.g(Z)+low)/d,-k if fl else k,k*tall
            track(who,ts,f)
    def g(o,Z):
        """the ground: flat where he walks, then a hollow, a low rise, and the slope far behind"""
        e=o.s(o.b); return ground(Z)-.20*math.exp(-((Z-e-9.2)/1.5)**2)+.16*math.exp(-((Z-e-12.2)/1.8)**2)
    def lay(o,asset,X,Z,k,turn=0,up=0,flip=False,name="h",**kw):
        """one thing that lies there: a mound, a log, a branch"""
        who=f"{name}{o.n}-{round(Z*10)}-{round(X*10)+500}"; ts=[t for t in o.ts if Z-o.s(t)>1.4]; cast(who,asset,-Z,**({"turn":turn} if turn else {}),**kw); show(who,ts[0],ts[-1]+DT if ts[-1]<o.b-.01 else o.b)
        def f(t):
            x,h,H=o.view(t); d=Z-o.s(t); q=k*o.F/d; return 1440+(X-x)*o.F/d-o.px(t),H+o.F*(h-o.g(Z)-up)/d,-q if flip else q,q
        track(who,ts,f)
    def stand(o,Z):
        """a place just behind a row, so that its leaves cover the foot of a trunk"""
        return round(min((z for z in o.Z),key=lambda z:abs(z-Z))+.12,2)
    def back(o,asset,Zb,k=1.5,px0=0,z=-80,flip=False):
        who=f"b{o.n}"; cast(who,asset,z); show(who,o.a,o.b)
        def f(t):
            x,h,H=o.view(t); q=Zb/(Zb-o.s(t)); return 1440+px0-o.px(t)-x*o.F/Zb,H+(h-1.6)*o.F/Zb,-k*q if flip else k*q,k*q
        track(who,o.ts,f)
    def tree(o,tr,X,Z,flip=False,size=1.):
        Z=o.stand(Z); ppm=PPM[tr]
        who=f"t{o.n}-{tr}-{round(Z*10)}"; ts=[t for t in o.ts if Z-o.s(t)>.45]
        cast(who,f"walk-tree-{tr}",-Z-.01); show(who,ts[0],ts[-1]+DT if ts[-1]<o.b-.01 else o.b)
        def f(t):
            x,h,H=o.view(t); d=Z-o.s(t); k=o.F/d/ppm*size; return 1440+(X-x)*o.F/d-o.px(t),H+o.F*(h-o.g(Z)+.05)/d,-k if flip else k,k
        track(who,ts,f)
        # it must reach over the upper edge, and leave the picture whole
        im=Image.open(R+f"assets/walk-tree-{tr}/parts/tree.png"); pin=json.loads(Path(R+f"assets/walk-tree-{tr}/walk-tree-{tr}.rig.json").read_text())["parts"][0]["pin"]
        for i,t in enumerate(ts):
            x,y,kx,ky=f(t); a,b=sorted((x-pin[0]*kx,x+(im.width-pin[0])*kx)); inside=b>0 and a<2880
            if inside: assert y-pin[1]*ky<-5,("ends below the upper edge",who,t,round(y-pin[1]*ky))
            if inside and t==ts[-1] and t<o.b-DT*1.5: raise AssertionError(("goes while it is still seen",who,t,round(a),round(b)))
PPM={"158":434,"262":335,"467":434,"440":600,"25":250,"168":250}

# ==== 1. he lies at the creek, gets up, turns away, stands, and begins to walk
A=Shot(1,0,CUT[0],H=look,eye=height,px=pan)
A.back("walk-wood-3",16,2.2,px0=PAN-460)  # the right part of it: there the trees stand upright
END1=26.4  # the creek is out of the picture
who="creek"; cast(who,"bg-georgia-woods",-79,pin=[1314,1420]); show(who,0,END1)
ts=[t for t in A.ts if t<=END1]
def creek(t):
    x,h,H=A.view(t); u=(h-.16)/1.44; k=1.55-.28*u; return 1470-60*u-pan(t)-x*300,H+30+F*h/8*.93,k
def c0(t): x,y,k=creek(t); return x,y,k,k
track(who,ts,c0)
# The near rows lie everywhere. The far ones only in the wood: they end behind the trunk at the edge of the creek.
A.rows(1.25,4.7,71,low=.05)
A.rows(4.85,40,72,name="q",inside={"of":"creek","points":[[2840,-9000],[14000,-9000],[14000,9000],[2840,9000]]})
# leaves that stand up before the eye
def row(who,X,Z,flip,k=1.,low=0,end=21.6,soft=False):
    cast(who,"walk-heap-soft" if soft else "walk-heap",-Z)
    def f(t):
        x,h,H=A.view(t); q=F/Z/3000*k*(3 if soft else 1); return 1440+(X-x)*F/Z-pan(t),H+F*(h+low)/Z,-q if flip else q,q
    ts=[t for t in A.ts if t<=end]; show(who,0,end); track(who,ts,f)
for i,(X,Z,fl,k,lo) in enumerate([(-2.6,4.2,0,1.3,.02),(-1.5,4.1,1,1.2,.04),(-.35,4.25,0,1.2,.05),(.8,4.15,1,1.25,.03),(1.9,4.2,0,1.2,.05),(2.9,4.1,1,1.3,.02)]): row(f"bank{i}",X,Z,fl,k,lo,END1)
# far to near. Each heap stands alone, so that no edge meets its own mirror
for i,(X,Z,fl,k,lo) in enumerate([(-.95,2.3,0,1.2,0),(.0,2.25,1,1.1,.02),(.75,2.2,0,1.2,.0),(1.35,2.15,1,1.1,0),(-.55,1.4,1,1.1,.03),(.12,1.36,0,1.1,.045),(.7,1.33,1,1.15,.01),
    (-.36,.82,0,1.05,.03),(.2,.79,1,1.0,.055),(.55,.76,0,1.1,.02),(-.02,.62,0,.95,.085),(-.27,.36,1,1.15,.06),(.31,.33,0,1.2,.075)]): row(f"heap{i}",X,Z,fl,k,lo,soft=Z<.5)
# the twig near the eye. It falls away when he gets up. The ants go along it
TW=[1180,1640]; 
def twig(t):
    x,h,H=A.view(t); u=max(0,t-13.9); g=u*u*900; lift=(h-.16)*1500 if u<=0 else 0
    return 2400-x*2600+u*120,1600+lift*.4+g+(height(13.9)-.16)*600*(u>0),1.55,1.55,-81+8*ease((t-13.1)/.8)+u*70
cast("twig","walk-twig",3); ts=[t for t in A.ts if t<=15.6]; show("twig",0,15.6); track("twig",ts,twig)
def ant(who,asset,a,b,p0,p1,k,flip,z,f=5.2,stops=(),edge=None):
    cast(who,asset,z); show(who,a,b); ts=frames(a,b); T=b-a
    way=[0.]
    for t in ts[1:]:
        v=1.0+.45*math.sin(t*2.3+k*9)
        for c,d in stops:
            if c<=t<c+d: v=.02
        way.append(way[-1]+v)
    ang=math.degrees(math.atan2(p1[1]-p0[1],p1[0]-p0[0])); ang=ang if not flip else ang-180
    def f1(t):
        i=min(len(ts)-1,round((t-a)/DT)); u=way[i]/way[-1]; x=p0[0]+(p1[0]-p0[0])*u; y=(edge(x) if edge else p0[1]+(p1[1]-p0[1])*u)+4*math.sin(u*37)
        tilt=math.degrees(math.atan((edge(x+40)-edge(x-40))/80)) if edge else ang
        return x,y,k,k,tilt+3*math.sin(u*29)
    track(who,ts,f1)
    ph=0; 
    for i,t in enumerate([a+.05*j for j in range(int(T/.05)+1)]):
        w=way[min(len(ts)-1,int((t-a)/DT))]; ph=w*f*.62
        for part,q,A_ in(("a",0,13),("b",2.1,15),("c",4.2,14)): key(t,who,"turn",round(A_*math.sin(ph+q),1),part)
EDGE=[(380,1545),(518,1462),(678,1484),(798,1450),(1094,1455),(1212,1460),(1612,1480),(1892,1510),(2072,1540),(2260,1575)]
def edge(x,up=26):
    """the upper edge of the twig on the stage"""
    q=[i for i in range(len(EDGE)-1) if EDGE[i][0]<=x] or [0]; (x0,y0),(x1,y1)=EDGE[q[-1]],EDGE[q[-1]+1]; return y0+(y1-y0)*ease((x-x0)/(x1-x0))-up
# Leaves lie on the twig and on the ground. Each ant comes from behind the edge of the picture or a leaf, and ends behind a leaf
def cover(who,asset,X,Y,k,turn,z,end=15.6,onto=None):
    cast(who,asset,z,turn=turn); show(who,0,end)
    def f(t):
        if not onto: return X,Y,k,k
        x,y,_,_,a=twig(t); x0,y0,_,_,a0=twig(0); q=math.radians(a-a0); dx,dy=X-x0,Y-y0
        return x+dx*math.cos(q)-dy*math.sin(q),y+dx*math.sin(q)+dy*math.cos(q),k,k,turn+a-a0
    track(who,[t for t in A.ts if t<=end],f)
cover("leaf-far","bank-leaf-1",470,1452,.92,24,4.6,onto=True)
cover("leaf-near","bank-leaf-2",2190,1540,.92,-24,4.7,onto=True)
cast("leaf-low","bank-leaf-1",2.9,turn=164)  # it lies on the ground, 0.62 m from the eye
def low(t):
    x,h,H=A.view(t); return 1440-692*1-x*F/.62-pan(t),H+F*(h-.0483)/.62,-.78,.70
ts=[t for t in A.ts if t<=END1]; show("leaf-low",0,END1); track("leaf-low",ts,low)
ant("ant1","walk-ant-2",1.0,10.2,(2195,0),(462,0),.38,True,4,stops=((4.4,.7),),edge=edge)
ant("ant2","walk-ant-1",4.0,12.6,(470,0),(2215,0),.33,False,4.2,stops=((7.3,.6),(10.2,.5)),edge=edge)
ant("ant3","walk-ant-2",.0,8.4,(1750,1420),(752,1332),.26,True,2.5,stops=((2.6,.6),))
# the trees of the first place. The first one stands between the creek and the wood
cast("seam","walk-tree-440",-1.5)
def seam(t):
    x,h,H=A.view(t); d=1.7-A.s(t); X=(PAN*.55-pan(t)*1.12+260)*1.7/F  # metres to the side
    return 1440+(X-x)*F/d,H+F*h/d,F/d/600,F/d/600
ts=[t for t in A.ts if 21.6<=t and 1.7-A.s(t)>.42]; show("seam",21.6,ts[-1]+DT); track("seam",ts,seam)
A.px=lambda t:pan(t)-PAN  # the trees of the wood
for tr,X,Z,fl in (("262",-2.75,8.2,0),("467",2.9,8.6,0),("25",-1.2,11.6,0),("467",-4.6,14.0,1),("25",1.1,15.2,1),("25",4.9,13.0,1)): A.tree(tr,X,Z,fl)

# ==== 2. deeper in the wood
B=Shot(2,CUT[0],CUT[1]); B.back("walk-wood-2",18,1.55); B.rows(2.2,40,81)
for tr,X,Z,fl in (("25",-1.35,6.3,0),("158",1.6,4.8,0),("467",-2.9,8.4,1),("262",3.0,10.4,0),("467",1.5,13.6,0),("158",-1.9,14.8,0),("25",4.2,15.4,1)): B.tree(tr,X,Z,fl)

MASK={"of":"creek","points":[[2840,-9000],[14000,-9000],[14000,9000],[2840,9000]]}  # the wood, not the creek
def mist(o,Z,top,a=None,px=None):
    who=f"m{o.n}-{round(Z*10)}"; a=o.a if a is None else a; cast(who,"walk-mist",-Z,at=[0,0],**({"inside":MASK} if o.n==1 else {})); show0=[(a,top),(o.b,top)]
    if a>0: s.put(0,who,None,"fade",0); s.keys[-1]["ease"]="step"
    key(a-.005 if a else 0,who,"fade",top,None,"step")
    if o.b<L: key(o.b-.005,who,"fade",0,None,"step")
    track(who,[t for t in o.ts if t>=a],lambda t:(1440+(px(t) if px else 0),o.view(t)[2]-20,420,8.5))
# ==== 3. one more part of the wood: thinner trunks, close together
C=Shot(3,CUT[1],CUT[2]); C.back("walk-wood-3",26,2.0,px0=260,flip=True); C.rows(2.2,40,86)
CT=(("440",-1.75,5.6,0),("25",.95,7.0,1),("168",2.35,8.8,0),("467",-.55,10.6,0),("25",-3.3,11.6,0),("158",3.9,14.2,1),("467",1.7,15.6,1))
for tr,X,Z,fl in CT: C.tree(tr,X,Z,fl)

# ==== 4. the last place: slower, and he stops
D4=Shot(4,CUT[2],L); D4.back("walk-wood-2",24,2.05,px0=430,flip=True); D4.rows(2.2,40,91)  # the second wood, another part of it, mirrored
LAST=(("168",-1.6,10.9,0),("158",1.45,4.6,0),("467",-3.3,7.4,0),("262",3.35,12.4,1),("25",-4.6,18.0,1),("467",.55,15.8,0),("25",3.3,20.0,0))
for tr,X,Z,fl in LAST: D4.tree(tr,X,Z,fl)
def air(o,a=None):
    """pale air between the rows: thick here, thin there, and nowhere a line"""
    rr=random.Random(40+o.n); a=o.a if a is None else a
    for i,(Z,y,top,wide,tall) in enumerate(((34,-60,.80,2.3,1.5),(24,-20,.62,1.9,1.1),(17.5,35,.50,2.6,1.0),(13.3 if o.n==4 else 12.5,120,.34,2.2,1.1))):
        who=f"m{o.n}a{i}"; cast(who,"walk-air",-Z,True,**({"inside":MASK} if o.n==1 else {})); show(who,a,o.b); off=rr.uniform(-1400,1400)
        s.keys=[k for k in s.keys if not(k["who"]==who and k.get("fade")==1)]; key(a,who,"fade",top,None,"step")
        track(who,[t for t in o.ts if t>=a],lambda t:(1440+off-o.px(t)-o.view(t)[0]*o.F/Z,o.view(t)[2]+y,wide,tall))
def pool(o,X,Z,wide,deep,dark,a=None):
    """a soft shade that lies on the leaves: at the foot of a trunk, and here and there under the trees"""
    who=f"d{o.n}-{round(Z*100)}-{round(X*100)+900}"; a=o.a if a is None else a; ts=[t for t in o.ts if t>=a and Z-o.s(t)>1.7]
    cast(who,"walk-shade",-Z+.5,**({"inside":MASK} if o.n==1 else {})); e=ts[-1]+DT if ts[-1]<o.b-.01 else o.b; show(who,a,e)
    s.keys=[k for k in s.keys if not(k["who"]==who and k.get("fade")==1)]; key(a,who,"fade",dark,None,"step")
    def f(t):
        x,h,H=o.view(t); d=Z-o.s(t); return 1440+(X-x)*o.F/d-o.px(t),H+o.F*(h-CREST-o.g(Z))/d,wide*o.F/d/240,deep*o.F/d/90
    track(who,ts,f)
W1=(("262",-2.75,8.2),("467",2.9,8.6),("25",-1.2,11.6)); W2=(("25",-1.35,6.3),("158",1.6,4.8),("467",-2.9,8.4),("262",3.0,10.4),("467",1.5,13.6)); W3=[q[:3] for q in LAST[:6]]
W5=[q[:3] for q in CT[:5]]
WIDTH={"440":1.0,"467":.9,"262":1.7,"158":1.7,"25":1.0,"168":1.9}
# mounds, logs and branches: (X, Z, how large, which)
for o,hills,logs,twigs in (
    (A,((-3.1,7.75,.55,1),(3.6,10.4,.8,2)),(),((-.75,7.0,-74,0),)),
    (B,((-3.4,8.0,.6,2),(3.1,12.6,.85,1)),(),((-.55,8.3,-83,1),(2.4,9.4,-70,0))),
    (C,((3.3,7.6,.55,2),(-3.4,12.2,.8,1)),((1.9,12.6,.45,-7,1),),((-.2,8.6,-78,1),)),
    (D4,((-2.7,10.5,.42,2),(4.1,12.0,.45,1),(-1.0,17.4,.8,1)),((-.45,14.3,.5,8,0),),((-.55,10.0,-80,0),))):
    for X,Z,k,n in hills: o.lay(f"bank-hill-{n}",X,Z,k/300,0,-.02,round(abs(X)*10)%2==1)
    for i,Z in enumerate((21.5,27.5,35.5)):  # the far edge: soft, uneven, one behind the other
        who=f"q{o.n}-rise{i}"; cast(who,f"bank-rise-{1+i%2}",-Z-.2,True,**({"inside":MASK} if o.n==1 else {})); off=(o.n*3.7+i*8.3)%27-13; tall=(.7,.9,1.0)[i]
        def f(t):
            x,h,H=o.view(t); d=Z-o.s(t); q=o.F/d/110; return 1440-o.px(t)+(off-x)*o.F/d,H+o.F*(h-o.g(Z))/d,q,q*tall
        track(who,o.ts,f); show(who,o.a,o.b)
    for X,Z,k,turn,fl in logs: o.lay("walk-log",X,o.stand(Z)-.05,k/350,turn,.24,fl)
    for X,Z,turn,fl in twigs: o.lay("walk-twig",X,o.stand(Z)-.2,1/1150,turn,.13,fl,"y")
for o,trees,a,seed in ((A,W1,22.6,5),(B,W2,None,6),(C,W5,None,9),(D4,W3,None,7)):
    for tr,X,Z in trees: pool(o,X+.1,o.stand(Z),WIDTH[tr]*1.5,.55,.75,a)
    rr=random.Random(seed)
    for i in range(9):
        Z=5.5+i*1.5+rr.uniform(-.5,.5); X=rr.uniform(-.42,.42)*Z
        if o is D4 and abs(X-(570*(Z-6)/2400))<1.6 and 10.5<Z<14.5: X-=3
        pool(o,X,o.stand(Z),rr.uniform(3.5,7),rr.uniform(.5,1.1),rr.uniform(.35,.6),a)
for o,a in ((A,22.6),(B,None),(C,None),(D4,None)): mist(o,14.0,.10,a); air(o,a)


# not only leaves: bare earth, roots before the trunks, moss, a stone. (figure, X, Z, metres wide, metres deep, mirrored)
SIZE={"floor-earth-1":(800,800),"floor-earth-2":(800,800),"floor-earth-3":(800,800),"floor-earth-near":(2000,2000),"floor-roots":(800,800),"floor-moss-1":(1300,1300),"floor-moss-2":(1300,1300)}
FLOOR={1:(("floor-earth-1",-.75,6.3,1.0,1.0,0),("floor-roots",-2.7,7.17,1.15,1.2,0),("floor-moss-2",.55,5.5,1,1,0),("floor-earth-2",1.9,7.6,1.2,1.1,1),("floor-earth-3",.3,9.9,1.5,1.4,0),("floor-moss-1",2.0,6.0,1,1,0),("floor-earth-3",-3.4,10.6,1.6,1.5,1)),
 2:(("floor-earth-3",.55,6.7,1.1,1.0,1),("floor-roots",1.6,3.82,1.0,.9,1),("floor-moss-1",-.65,5.3,1,1,0),("floor-earth-1",-1.7,8.9,1.4,1.3,0),("floor-roots",3.0,9.42,1.2,1.2,0),("floor-moss-2",.95,8.1,1,1,1),("floor-earth-2",1.2,11.3,1.6,1.5,0)),
 3:(("floor-earth-2",.15,6.2,1.1,1.0,0),("floor-roots",-1.75,4.67,.95,.9,0),("floor-moss-2",1.45,5.7,1,1,0),("floor-earth-1",-1.35,9.1,1.4,1.3,1),("floor-roots",2.35,7.77,1.2,1.1,1),("floor-earth-3",1.3,11.4,1.7,1.6,0),("floor-moss-1",-.1,8.2,1,1,1)),
 4:(("floor-earth-3",.45,6.4,1.1,1.0,0),("floor-roots",1.45,3.67,1.0,.9,1),("floor-moss-1",-.55,8.6,1,1,0),("floor-earth-2",-.35,10.6,1.15,1.0,1),("floor-roots",-1.6,9.92,1.25,1.1,0),("floor-moss-2",.42,9.75,1,1,0),("floor-earth-near",.93,11.92,.85,.55,0),("floor-earth-1",2.75,9.9,1.2,1.1,0))}
def flat(o,asset,X,Z,wide,deep,fl,i):
    """it lies flat on the ground; the leaves of the next row lie over its near edge"""
    who=f"g{o.n}-{i}"; pw,pd=SIZE[asset]; big=1 if "moss" in asset else 1.7 if "earth-near" not in asset else 1.0; wide*=big; deep*=big*1.12; reach=.42*deep if big>1 else .18*deep
    half=Image.open(R+f"assets/{asset}/parts/body.png").height/2; back_=deep*half/pd  # pixels and metres from its middle to its far end
    ts=[t for t in o.ts if (Z-o.s(t)+back_)>2.36 and Z-o.s(t)>.5]
    cast(who,asset,-(Z-reach)+.03,**({"inside":MASK} if o.n==1 else {})); show(who,ts[0],ts[-1]+DT if ts[-1]<o.b-.01 else o.b)
    up=1.7 if "moss" in asset else 1.15 if "roots" in asset else 1.  # a cushion and a root stand up a little
    def f(t):
        x,h,H=o.view(t); d=Z-o.s(t); k=o.F/d; c=h-CREST-o.g(Z); return 1440+(X-x)*k-o.px(t),H+k*c,(-1 if fl else 1)*wide*k/pw,k*max(.02,c)*(1-d/(d+back_))/half*up  # its far end lies where the ground has it
    track(who,ts,f)
for o in (A,B,C,D4):
    for i,q in enumerate(FLOOR[o.n]): flat(o,*q,i)

# she lies there from the first moment of the last place, small and still (the figures and numbers of the second part)
xe,he,He=D4.view(L); dS=F*(he-CREST)/(1455-He); ZS=D4.s(L)+dS
for w,asset,z,pin,at,sc in (("mephitis-shade","mephitis-shade",-ZS+.43,[880,1120],(2010,1455),.21875),("mephitis-3","mephitis-3",-ZS+.44,[880,1120],(2010,1455),.21875),("mephitis-hem","mephitis-hem",-ZS+.45,[1024,970],(2050,1427),.235)):
    cast(w,asset,z,pin=pin); show(w,D4.a,L)
    def f(t):
        x,h,H=D4.view(t); d=ZS-D4.s(t); q=dS/d; XS=(at[0]-1440)*dS/F+xe; YS=(at[1]-1455)/F*dS-CREST
        return 1440+(XS-x)*F/d,H+F*(h+YS)/d,sc*q,sc*q
    track(w,D4.ts,f); key(L,w,"fade",0,None,"step")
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
        if "run" in m or w=="creek" or w[0]=="b" and w[1:2].isdigit() or w[0] in "md" and w[1:2].isdigit(): continue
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
        fine=w[0] in "ftrqhyg" or w.startswith(("creek","mephitis","heap")); tol={"move":.7 if fine else 1.4,"scale":big*(.0012 if fine else .004),"turn":.5,"fade":.015}[c]; keep=[]; i=0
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
    if w[1:2] in "123" and w[0] in "fltrqwbmhydg" and w[2:3]=="-" or w in("b1","b2","b3"):
        fk=[k for k in sorted(s.keys,key=lambda k:k["t"]) if k["who"]==w and "fade" in k]; end=CUT[int(w[1])-1]
        assert fk and fk[-1]["fade"]==0 and fk[-1]["t"]<=end,(w,fk[-2:])
s.save(); print(len(s.d["cast"]),len(s.keys),"stops at",round(STOP,2),"m",round(gone(L),2))
