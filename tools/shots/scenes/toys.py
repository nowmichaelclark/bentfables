"""It writes the scene `quiet-toys` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=43; r=random.Random(56)
s=Sc("toys","bg-quay-men",187,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=52"
def rig(n): return f"../assets/{n}/{n}.rig.json"
s.d["cast"]=[{"name":"room","rig":rig("toys-room"),"at":[0,0],"scale":1,"pin":[0,0],"z":-60}]
A=[1610,1700]; B=[1440,1080]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,A,2.35),(10,A,2.35),(18,B,1.0),(34.5,B,1.0),(42.2,[1560,1570],1.85),(L,[1560,1570],1.85)]]
def lin(who,ch,f,ts,part=None):
    for t in ts: s.put(t,who,part,ch,f(t)); s.keys[-1]["ease"]="linear"
def grid(a,b,st): n=round((b-a)/st); return [round(a+(b-a)*i/n,3) for i in range(n+1)]
# the sun through a window we do not see; a tree before it
s.d["cast"].append({"name":"shade","rig":rig("toys-shade"),"at":[1540,1880],"scale":4.3,"pin":[915,690],"z":5})
s.put(0,"shade",None,"move",[0,0]); s.put(17,"shade",None,"move",[300,-190]); s.keys[-1]["ease"]="linear"
for t,v in [(0,.55),(8,.55),(13,.0)]: s.put(t,"shade",None,"fade",v)
for i,(x,y,k,tu,v) in enumerate([(1965,1490,.62,0,.62),(2120,1880,.6,-25,.5)]):
    n=f"leaves{i+1}"; s.d["cast"].append({"name":n,"rig":rig("toys-leaves"),"at":[x,y],"scale":k,"pin":[450,450],"turn":tu,"z":4})
    for t,w in [(0,v),(7,v),(11.5,0)]: s.put(t,n,None,"fade",w)
    gust=lambda t:.6+1.1*math.exp(-((t-2.6)/1.3)**2)+1.3*math.exp(-((t-6.6)/1.4)**2)
    lin(n,"turn",lambda t:round(gust(t)*(3.4*math.sin(t*1.7+i*2)+1.6*math.sin(t*3.3+i)),2),grid(0,12,.2)); lin(n,"move",lambda t:[round(gust(t)*(22*math.sin(t*1.3+i)+9*math.sin(t*2.9+i)),1),round(gust(t)*13*math.sin(t*1.9+i*2),1)],grid(0,12,.2))
# evening
s.d["cast"].append({"name":"night","rig":rig("toys-night"),"at":[1440,1080],"scale":[90,90],"pin":[20,15],"z":10})
for t,v in [(0,0),(7.5,0),(13,.42),(21,.84),(34,.84),(41,.78),(L,.78)]: s.put(t,"night",None,"fade",v)
# the lamp, which burned all the time
s.d["cast"].append({"name":"lamplight","rig":rig("toys-lamplight"),"at":[0,0],"scale":1,"pin":[0,0],"z":12})
def flick(t): return .955+.022*math.sin(t*2.3)+.014*math.sin(t*5.9+1)+.012*math.sin(t*9.7+2)
def up(t): return max(0,min(1,(t-8)/12))**1.3
lin("lamplight","fade",lambda t:round(min(1,up(t)*flick(t)),3),grid(0,8,8)+grid(8.2,L,.2))
F=[806,943]
s.d["cast"].append({"name":"glow","rig":rig("low-sun"),"at":[806,905],"scale":1.5,"pin":[250,250],"z":14}); lin("glow","fade",lambda t:round((.1+.42*up(t))*flick(t)**3,3),grid(0,8,8)+grid(8.2,L,.2))
s.d["cast"].append({"name":"flame","rig":rig("low-sun"),"at":F,"scale":[.09,.2],"pin":[250,250],"z":15}); lin("flame","scale",lambda t:[round(1+.05*math.sin(t*5.1),3),round(1+.09*math.sin(t*3.7)+.05*math.sin(t*8.3),3)],grid(0,L,.2)); s.put(0,"flame",None,"fade",1)
# the shadow of a moth: large, without an outline, never at rest. Three short visits.
s.d["cast"].append({"name":"moth","rig":rig("toys-moth"),"at":F,"scale":1.0,"pin":[318,170],"z":13}); s.put(0,"moth",None,"fade",0)
for a,b,ph,mx in [(20.6,23.3,.4,.42),(26.3,28.8,3.6,.38),(31.2,34.0,1.9,.4)]:
    n=b-a; M=grid(a,b,.06)
    s.put(a,"moth",None,"fade",0); s.put(a+.5,"moth",None,"fade",mx); s.put(b-.6,"moth",None,"fade",mx*.9); s.put(b,"moth",None,"fade",0)
    ang=ph; pts=[]; 
    for j,t in enumerate(M):
        u=(t-a)/n; far=1+1.6*abs(2*u-1)**2.2
        ang+=.06*(5.2+3.4*math.sin(u*17+ph)+r.uniform(-5,5))
        rad=(250+130*math.sin(u*13+ph*2)+r.uniform(-34,34))*far
        size=1.55+.75*math.sin(u*11+ph)+.28*math.sin(u*29+ph)+r.uniform(-.12,.12)
        s.put(t,"moth",None,"move",[round(math.cos(ang)*rad*1.15,1),round(-90+math.sin(ang)*rad*.8,1)]); s.keys[-1]["ease"]="linear"
        s.put(t,"moth",None,"scale",[round(size,3)]*2); s.keys[-1]["ease"]="linear"
        s.put(t,"moth",None,"turn",round(40*math.sin(ang)+r.uniform(-22,22),1)); s.keys[-1]["ease"]="linear"
        for p in("wing_left","wing_right"): s.put(t,"moth",p,"scale",[round(r.uniform(.3,1.05),2),round(r.uniform(.85,1.1),2)]); s.keys[-1]["ease"]="linear"
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
