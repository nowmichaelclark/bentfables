"""It writes the scene `quiet-sunrise` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=37; r=random.Random(95)
s=Sc("sunrise","bg-quay-men",149,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=52"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def pin(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
def cast(name,n,z,at=(0,0),**k): s.d["cast"].append(dict({"name":name,"rig":rig(n),"at":list(at),"scale":1,"pin":[at[0]+pin(n)[0],at[1]+pin(n)[1]],"z":z},**k))
s.d["cast"]=[]; cast("field","sunrise-field",-60)
A=[1270,1090]; B=[2960,1010]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,A,1.5),(7,A,1.5),(18.5,B,1.45),(L,B,1.45)]]
def lin(who,ch,f,step=.2,part=None):
    t=0
    while t<=L+.01: s.put(min(t,L),who,part,ch,f(t)); s.keys[-1]["ease"]="linear"; t+=step
def g(t,c,w): return math.exp(-((t-c)/w)**2)
def wind(t,x=0): # a breath goes from left to right
    u=t-x/2500; return .3+1.1*g(u,1.6,1.1)+1.2*g(u,5,1.4)+.8*g(u,12,3)+1.0*g(u,24.5,1.8)+.9*g(u,32.5,1.8)
# the bush: three parts, on one root
s.d["cast"].append({"name":"bush","rig":rig("sunrise-bush"),"at":[1773,1217],"scale":1,"pin":[1773,1217],"z":2})
for p,k,ph in(("left",1,0),("middle",.8,1.1),("right",1.15,2)):
    lin("bush","turn",lambda t:round(wind(t,1750)*k*2.1*(.9+.75*math.sin(t*2.3+ph)+.3*math.sin(t*5.1+ph*2)),3),.16,p)
G=[(3461,1300),(3005,1517),(2276,1566),(3829,1553),(794,2159),(358,2083),(1199,2173),(2406,1833)]
for i,q in enumerate(G):
    n=f"sunrise-grass-{i+1}"; cast(f"grass{i+1}",n,3+i,q)
    lin(f"grass{i+1}","turn",lambda t,i=i,q=q:round(wind(t,q[0])*(2.6 if i==0 else 1.7)*(.35+.55*math.sin(t*2.1+i*1.3)+.2*math.sin(t*4.3+i)),3),.2)
# the horses
s.d["cast"].append({"name":"horse","rig":rig("sunrise-horse"),"at":[3015,1130],"scale":1,"pin":[3015,1130],"z":1})
s.d["cast"].append({"name":"low","rig":rig("sunrise-horse-low"),"at":[2590,1140],"scale":1,"pin":[2590,1140],"z":1})
s.breathe("low",4.2,.018); s.breathe("horse",3.8,.008)
# it pulls at the grass, stops, and pulls again
P=json.load(open(R+"assets/sunrise-horse/sunrise-horse.rig.json"))["parts"][1]
t=0
while t<L:
    if any(a<t<b for a,b in[(22.2,27)]): t+=.4; continue
    s.put(t,"horse","head","turn",0); s.put(t+.45,"horse","head","turn",r.uniform(1.6,2.6)); s.put(t+.8,"horse","head","turn",.3); t+=r.uniform(1.3,2.1)
s.put(22.3,"horse","head","turn",0); s.put(23.6,"horse","head","turn",-24); s.put(26,"horse","head","turn",-21); s.put(27.4,"horse","head","turn",0)
# its breath in the cold
def breath(i,t,x,y):
    n=f"breath{i}"; s.d["cast"].append({"name":n,"rig":rig("low-sun"),"at":[x,y],"scale":[.8,.5],"pin":[250,250],"z":2,"turn":-20}); s.put(0,n,None,"fade",0)
    s.put(t,n,None,"fade",0); s.put(t+.5,n,None,"fade",.5); s.put(t+2.4,n,None,"fade",0)
    s.put(t,n,None,"scale",[.25,.3]); s.put(t+2.4,n,None,"scale",[1.3,1.35]); s.put(t,n,None,"move",[0,0]); s.put(t+2.4,n,None,"move",[60,-26])
for i,t in enumerate([17.4,20.6,24.1,25.7,29.6,32.8]): breath(i+1,t,*((3104,1096) if i in(2,3) else (3078,1128)))
# mist: low over the meadow, and thin over all
for i,(x,y,k,v,z) in enumerate([(700,1090,[2.2,1.0],.6,-5),(2700,1090,[-2.6,1.3],1,4),(3500,1060,[2.0,1.1],.9,1.5),(1700,1130,[2.4,.8],.7,-4)]):
    q=f"mist{i+1}"; s.d["cast"].append({"name":q,"rig":rig("shore-mist"),"at":[x,y],"scale":k,"pin":[750,130],"z":int(z)})
    lin(q,"move",lambda t,i=i:[round((16+5*i)*1.5*(t-13),1),round(-.6*t,1)],1)
    for t,w in [(0,v),(16,v),(27+i,.25*v),(L,.2*v)]: s.put(t,q,None,"fade",w)
for i,(x,k,v) in enumerate([(700,[4.6,5.2],.14),(3750,[-5.4,5.2],.85)]):
    q=f"thick{i+1}"; s.d["cast"].append({"name":q,"rig":rig("thick-mist"),"at":[x,900],"scale":k,"pin":[480,270],"z":14+i})
    lin(q,"move",lambda t,i=i:[round([60,34][i]*(t-9),1),0],1)
    for t,w in ([(0,v),(9,.2*v),(17,0)],[(0,v),(13,v),(24.5,0)])[i]: s.put(t,q,None,"fade",w)
# before the sun: grey. Then it comes through
s.d["cast"].append({"name":"dawn","rig":rig("cabin-dark"),"at":[2009,1080],"scale":[7,5],"pin":[360,270],"z":20})
for t,v in [(0,.3),(14,.3),(27,0)]: s.put(t,"dawn",None,"fade",v)
s.d["cast"].append({"name":"glow","rig":rig("low-sun"),"at":[3012,528],"scale":3.2,"pin":[250,250],"z":21})
for t,v in [(0,0),(13.5,.1),(26,.85),(L,.95)]: s.put(t,"glow",None,"fade",v)
s.put(13.5,"glow",None,"scale",[.6,.6]); s.put(27,"glow",None,"scale",[1,1])
s.d["cast"].append({"name":"light","rig":rig("sunrise-light"),"at":[0,0],"scale":2,"pin":pin("sunrise-light"),"z":22})
for t,v in [(0,0),(16,0),(29,1),(L,1)]: s.put(t,"light",None,"fade",v)
# the frost begins to sparkle
for i in range(3):
    cast(f"frost{i+1}",f"sunrise-frost-{i+1}",23+i); n=f"frost{i+1}"; s.put(0,n,None,"fade",0); s.put(19.5+i*.7,n,None,"fade",0); t=20.7+i*.7; up=True
    while t<L: s.put(t,n,None,"fade",(r.uniform(.75,1) if up else r.uniform(0,.12))); up=not up; t+=r.uniform(.7,1.3)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
