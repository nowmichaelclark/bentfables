"""It writes the scene `quiet-cat` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=46; r=random.Random(29)
s=Sc("cat","bg-quay-men",251,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=50"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def J(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"]
s.d["cast"]=[]
def cast(n,z): s.d["cast"].append({"name":n,"rig":rig(n),"at":[1300,1860],"scale":1,"pin":[1300,1860],"z":z})
cast("cat-room",-60); cast("cat-body",0); cast("cat-breath",1)
A=[1300,1800]; B=[1440,1080]; C=[1330,960]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,A,3.0),(5,A,3.0),(13,C,1.42),(L,C,1.42)]]
def key(t,who,ch,v,part=None,e="inout"): s.put(t,who,part,ch,v); s.keys[-1]["ease"]=e
# she breathes: the chest swells, the body lifts a little, and the head goes with it
F=1/30; br=[round(i*.1,3) for i in range(int(L*10)+1)]
def per(t): return 3.2 if t<17 or t>42.5 else 2.7
ph=[0.]
for t in br[1:]: ph.append(ph[-1]+.1/per(t))
def b(t):  # in quickly, out slowly, then a short rest
    i=min(int(t*10),len(ph)-1); u=(ph[i]+(t-br[i])/per(t))%1
    return .5-.5*math.cos(math.pi*u/.4) if u<.4 else (.5+.5*math.cos(math.pi*(u-.4)/.48) if u<.88 else 0.)
for t in br:
    key(t,"cat-body","scale",[round(1+.006*b(t),5),round(1+.019*b(t),5)],None,"linear")
    key(t,"cat-body","scale",[round(1+.022*b(t),5),round(1+.055*b(t),5)],"chest","linear")
    key(t,"cat-breath","fade",round(.55*b(t),3),None,"linear")
# which head is there, and when. Each change is quick: 0.14 s
H=[("down",0,20.9),("window",20.9,26.2),("side",26.2,29.0),("back",29.0,31.6),("look",31.6,40.6),("down",40.6,L)]
names=[]
for n,_,_ in H:
    if n not in names: names.append(n)
def hcast(n,z): cast(n,z); s.d["cast"][-1].update(at=[1400,1500],pin=[1400,1500])
for i,n in enumerate(names): hcast(f"cat-head-{n}",3+i)
def step(t,who,v): key(t-.005 if t>0 else 0,who,"fade",v,None,"step")
for n in names:
    for m,a,e in H:
        if m==n:
            if a==0 or m!="down": step(0,f"cat-head-{n}",1 if a==0 else 0)
            if a>0: step(a,f"cat-head-{n}",1)
            if e<L: step(e,f"cat-head-{n}",0)
# a change of the head: the old one starts toward the new pose, one cut, the new one comes from a little short and settles
EYE={"down":(1590,1158,-3),"window":(1638,973,8),"side":(1743, 925, 8),"back":(1352,1077,8),"look":(1322,1015,2)}
OFF={n:{} for n in names}
for (m,_,a),(n,_,_) in zip(H,H[1:]):
    d=[q-p for p,q in zip(EYE[m],EYE[n])]; k=min(1,190/math.hypot(d[0],d[1])); tw=d[2] if abs(d[2])>5 else math.copysign(5,d[0])
    for j,u in ((-4,0),(-3,.06),(-2,.16),(-1,.3)): OFF[m][round(a+j*F,3)]=[d[0]*k*u,d[1]*k*u,tw*u*1.3]
    for j,u in ((0,.28),(1,.17),(2,.1),(3,.055),(4,.03),(6,.01),(8,0)): OFF[n][round(a+j*F,3)]=[-d[0]*k*u,-d[1]*k*u,-tw*u*1.3]
def pose(who,n):
    O=OFF[n]; K=sorted(O)
    def at(t):
        if not K or t<=K[0]: return O[K[0]] if K and any(a>0 and m==n for m,a,_ in H) and n!="down" else [0,0,0]
        for p,q in zip(K,K[1:]):
            if t<=q: u=(t-p)/(q-p); return [x+(y-x)*u for x,y in zip(O[p],O[q])]
        return O[K[-1]]
    for t in sorted(set(br)|set(K)):
        if 0<=t<=L:
            x,y,w=at(t); key(t,who,"move",[round(x,1),round(y-7*b(t),1)],None,"linear")
    key(0,who,"turn",at(0)[2],None,"linear")
    for t in K: key(t,who,"turn",O[t][2],None,"linear")
for n in names: pose(f"cat-head-{n}",n)
def turn(n,pts,part=None):
    for t,v in pts: key(t,f"cat-head-{n}","turn",v,part)
# lids. shut and half shut are short; most of the time she only dozes with narrow eyes
for k in("half","shut"):
    for n in("down","look"): hcast(f"cat-lids-{k}-{n}",12)
def lids(n,k,pts):
    who=f"cat-lids-{k}-{n}"; s.put(0,who,None,"fade",pts[0][1])
    for t,v in pts[1:]: key(t,who,"fade",v)
lids("down","half",[(0,1),(18.9,1),(19.25,0),(40.594,0),(40.595,1),(L,1)])
lids("down","shut",[(0,0),(13.6,0),(13.9,1),(16.4,1),(16.8,0),(43.3,0),(43.7,1),(L,1)])
lids("look","half",[(0,0),(36.0,0),(36.12,1),(36.9,1),(37.05,0),(39.6,0),(39.8,1),(40.594,1),(40.595,0),(L,0)])
lids("look","shut",[(0,0),(36.1,0),(36.22,1),(36.55,1),(36.75,0),(L,0)])
for k in("half","shut"):
    for n in("down","look"): pose(f"cat-lids-{k}-{n}",n)
# the ears lead
turn("down",[(0,0),(8.2,0),(8.32,-9),(8.6,0),(17.3,0),(17.42,8),(17.8,5),(18.6,6),(20.6,4),(40.5,0),(44.6,0),(44.72,-8),(45.0,0)],"ear_right")
turn("down",[(0,0),(17.9,0),(18.05,7),(18.4,4),(20.6,4),(40.5,0)],"ear_left")
turn("window",[(20.8,0),(23.3,0),(23.42,-9),(23.8,-5),(25.2,-5),(25.4,3),(26.2,3)],"ear_left"); turn("window",[(20.8,0),(24.3,0),(24.42,8),(24.7,0)],"ear_right")
turn("look",[(31.5,-9),(32.2,0),(34.4,0),(34.5,-7),(34.75,0),(38.6,0),(38.75,-8),(39.4,-5),(40.8,-5)],"ear_left"); turn("look",[(31.5,9),(32.3,0),(38.9,0),(39.1,7),(40.8,5)],"ear_right")
# the window light, so slow that nobody sees it come
s.d["cast"].append({"name":"dim","rig":rig("cabin-dark"),"at":[1500,1080],"scale":[5,4.6],"pin":[360,270],"z":20})
for t,v in [(0,.17),(L,0)]: s.put(t,"dim",None,"fade",v)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
