"""It writes the scene `quiet-footbridge` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=40
s=Sc("footbridge","bg-quay-men",277,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"
def rig(n): return f"../assets/{n}/{n}.rig.json"
s.d["cast"]=[{"name":n,"rig":rig(n),"at":[0,0],"scale":1,"pin":[0,0],"z":z} for n,z in(("footbridge-place",-60),("footbridge-water",0),("footbridge-land",5))]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.03,"ease":"step"}]
STEP,LAM,T,V=.03,.3,1.5,.2
parts=json.load(open(R+"assets/footbridge-water/footbridge-water.rig.json"))["parts"]
RMIN=min(int(p['name'][1:]) for p in parts)*STEP
def env(u):  # u: time since the front came
    if u<0: return 0
    return (1-math.cos(math.pi*min(1,u/2.2)))/2*math.exp(-max(0,u-4.6)/2.9)
for p in parts:
    n=int(p["name"][1:]); r=(n+.5)*STEP
    d=max(.9,r-4); A=6.5+16/d          # stage pixels
    up=min(A,.135*LAM*630*2.88/d**2); A=A*.75  # up and down: less than the wave allows, or the water folds
    t0=5.5+(r-RMIN)/V
    ph=(r/LAM)%1
    def val(t): return env(t-t0)*math.cos(2*math.pi*(ph-t/T))+.24*math.sin(2*math.pi*t/3.9+r*7)+.13*math.sin(2*math.pi*t/2.6-r*13)
    t=(ph*T)%(T/2)-T/2; first=True
    while t<L+T/2:
        q=max(0,min(L,t)); v=val(q)
        s.put(q,"footbridge-water",p["name"],"move",[round(A*v,1),round(-up*v,1)]); t+=T/2
s.save(); print(len(parts),len(s.keys))
