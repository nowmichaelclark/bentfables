"""It writes the scene `quiet-couple` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=39; r=random.Random(77); X0,Y0,U=98,50,2880/1233
s=Sc("couple","bg-quay-men",223,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=54"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def pin(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
def P(x,y): return [round((x-X0)*U),round((y-Y0)*U)]
A=P(618,600); B=[1440,1080]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,A,3.9),(11,A,3.9),(20,B,1.0),(L,B,1.0)]]
s.d["cast"]=[{"name":"room","rig":rig("couple-room"),"at":[0,0],"scale":1,"pin":[0,0],"z":-60}]
def keys(who,pts):
    for t,v in pts: s.put(t,who,None,"fade",v)
s.d["cast"].append({"name":"sun","rig":rig("couple-sun"),"at":[0,0],"scale":2,"pin":pin("couple-sun"),"z":-50})
keys("sun",[(0,.5),(3.5,.5),(6.5,0),(27,0),(33,.85),(L,.8)])
for i in range(4):
    n=f"couple-cloud-{i+1}"; s.d["cast"].append({"name":f"cloud{i+1}","rig":rig(n),"at":[0,0],"scale":1,"pin":pin(n),"z":-40+i}); d=i*.75
    keys(f"cloud{i+1}",[(0,0),(3.4+d,0),(8.6+d,.96),(14,.96),(17,.84),(20.5,.97),(23+d,.97),(30.5+d*1.5,0),(L,0)])
# a trace of dust, only where the light is, only when it is back
for j,(x,y,k,t0) in enumerate([(520,330,.62,0),(585,420,-.55,3)]):
    q=f"dust{j+1}"; s.d["cast"].append({"name":q,"rig":rig("attic-dust"),"at":P(x,y),"scale":[k,abs(k)],"pin":[400,300],"turn":40+90*j,"z":6,"inside":{"points":[P(400,215),P(640,150),P(645,470),P(420,470)]}})
    keys(q,[(0,0),(28,0),(33,.3),(L,.3)])
    for t in range(26,L+1): s.put(t,q,None,"move",[round((t-26)*3.2+9*math.sin(t*.7+j),1),round(-(t-26)*2.1+7*math.sin(t*.9+2*j),1)]); s.keys[-1]["ease"]="linear"
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
