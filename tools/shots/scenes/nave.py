"""It writes the scene `quiet-nave` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=45; r=random.Random(99); U=2880/1400
s=Sc("nave","bg-quay-men",199,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def pin(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1,"ease":"step"}]
s.d["cast"]=[{"name":"room","rig":rig("nave-room"),"at":[0,0],"scale":1,"pin":[0,0],"z":-60}]
FLOOR=[(70,735),(330,738),(415,762),(600,765),(735,775),(830,776),(915,777),(1190,808),(1245,825),(1232,880),(1222,905),(1245,925),(1400,940),(1400,1080),(100,1080),(116,1040),(92,962),(92,905),(70,885)]
FL=[[round(x*U),round((y-22)*U)] for x,y in FLOOR]
s.d["cast"].append({"name":"sun","rig":rig("nave-sun"),"at":[0,0],"scale":1,"pin":[0,0],"z":-50,"inside":{"points":FL}})
# the sun of one day, from high windows behind us
F,fx,yh,xc=400.,1200.,650.,690.; Zw=.1; N,STEP=20,14
T0,T1=1.2,42.3
def day(t): return max(-1.18,min(1.18,-1.12+2.24*(t-T0)/(T1-T0)))
def place(h,t):
    q=day(t); sx=q*1.12; k=1.12+1.75*sx*sx
    Z=-Zw+h*k; return Z,(xc+fx*h*sx/Z),(yh+F/Z),k
h0,h1=1.0,1.62; dh=(h1-h0)/N
n=round(L/.4); ts=[round(L*i/n,3) for i in range(n+1)]
for i in range(N):
    h=h0+dh*(i+.5)
    for t in ts:
        Z,x,y,k=place(h,t); hh=F*k/(Z*Z)*dh*U
        s.put(t,"sun",f"strip{i+1}","move",[round(x*U,1),round((y-22)*U,1)]); s.keys[-1]["ease"]="linear"
        s.put(t,"sun",f"strip{i+1}","scale",[round(fx/Z/200*U,3),round(hh/STEP,4)]); s.keys[-1]["ease"]="linear"
for name,h in(("near",h0),("far",h1)):
    for t in ts:
        Z,x,y,k=place(h,t); hh=F*k/(Z*Z)*dh*U/STEP
        s.put(t,"sun",name,"move",[1440,round((y-22)*U,1)]); s.keys[-1]["ease"]="linear"; s.put(t,"sun",name,"scale",[60,3 if name=="near" else 1.6]); s.keys[-1]["ease"]="linear"
def keys(who,ch,pts):
    for t,v in pts: s.put(t,who,None,ch,v)
# how strong the sun is: a cloud goes before it in the morning, and one after noon
keys("sun","fade",[(0,.42),(6,.52),(38,.52),(L,.4)])
s.d["cast"].append({"name":"cloud","rig":rig("toys-night"),"at":[1440,1700],"scale":[90,60],"pin":[20,15],"z":-45,"inside":{"points":FL}})
keys("cloud","fade",[(0,.38),(1.2,.34),(4.5,.05),(7,0),(13.4,0),(14.8,.46),(16.4,.46),(17.8,0),(29,0),(30.2,.4),(31,.4),(32.4,.0),(38.5,.05),(42.4,.36),(L,.42)])
s.d["cast"].append({"name":"dim","rig":rig("cabin-dark"),"at":[1440,1080],"scale":[5,4.6],"pin":[360,270],"z":5})
keys("dim","fade",[(0,.66),(4.5,.42),(10,.28),(13.4,.26),(14.8,.4),(16.4,.4),(17.8,.18),(29,.18),(30.2,.32),(31,.32),(32.4,.24),(38,.42),(43,.72),(L,.76)])
s.d["cast"].append({"name":"glass","rig":rig("nave-windows"),"at":[0,0],"scale":1,"pin":pin("nave-windows"),"z":8})
keys("glass","fade",[(0,.55),(4,1),(40,1),(L,.45)])
for side,p in(("left",[(0,0),(.8,0),(3.2,.8),(7,0)]),("right",[(0,0),(36.5,0),(40,.8),(42.8,0)])):
    n_=f"nave-pillar-{side}"; s.d["cast"].append({"name":side,"rig":rig(n_),"at":[0,0],"scale":1,"pin":pin(n_),"z":7}); keys(side,"fade",p)
# a bird that got in: only its shadow on the floor
for j,(t0,d,a,b,k) in enumerate([(21.4,2.3,(1160,800),(380,1010),1.0),(25.6,1.9,(250,890),(1150,960),1.15)]):
    q=f"bird{j+1}"; s.d["cast"].append({"name":q,"rig":rig("nave-bird"),"at":[0,0],"scale":[-1,1] if b[0]>a[0] else 1,"pin":pin("nave-bird"),"z":-40,"inside":{"points":FL}}); s.put(0,q,None,"fade",0)
    m=round(d/.08)
    for i in range(m+1):
        u=i/m; t=t0+d*u; y=a[1]+(b[1]-a[1])*u+22*math.sin(u*7); x=a[0]+(b[0]-a[0])*u; g=k*(.28+.72*(y-770)/250)
        s.put(t,q,None,"move",[round(x*U),round((y-22)*U)]); s.keys[-1]["ease"]="linear"
        flap=1 if math.sin(u*d*21)>0 or u>.75 else .5
        s.put(t,q,None,"scale",[round(g*(.7+.3*flap),3),round(g*.62*flap,3)]); s.keys[-1]["ease"]="linear"
    s.put(t0,q,None,"fade",0); s.put(t0+.25,q,None,"fade",.62); s.put(t0+d-.25,q,None,"fade",.62); s.put(t0+d,q,None,"fade",0)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
