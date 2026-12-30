"""It writes the scene `quiet-reeds` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=44; r=random.Random(51); K=2160/2384
s=Sc("reeds","bg-quay-men",105,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=54"
def rig(n): return f"../assets/{n}/{n}.rig.json"
W=rig("reeds-water")
s.d["cast"]=[{"name":"water","rig":W,"at":[0,0],"scale":round(K,5),"pin":[0,0],"z":-50}]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[2520,840],2.2),(8.5,[2520,840],2.2),(13.5,[2330,1420],1.95),(21.5,[2330,1420],1.95),(28.5,[2400,1080],1.0),(L,[2400,1080],1.0)]]
def lin(who,ch,f,step=.2,part=None):
    t=0
    while t<=L+.01: s.put(min(t,L),who,part,ch,f(t)); s.keys[-1]["ease"]="linear"; t+=step
def q(x,y): return [round((x-62)*K,1),round((y-52)*K,1)]
# a breath of wind goes over the water, twice
def air(t): return 1+1.5*math.exp(-((t-17.5)/2.6)**2)+1.7*math.exp(-((t-34)/3)**2)
# the mirror images of the shore, in bands that go to and fro
B=[(748,790),(790,830),(830,870),(870,915),(915,965),(965,1020),(1020,1080),(1080,1150),(1150,1230)]
for i,(a,b) in enumerate(B):
    n=f"band{i+1}"; s.d["cast"].append({"name":n,"rig":W,"at":[2200,q(0,(a+b)/2)[1]],"scale":round(K,5),"pin":[round(2200/K),round((a+b)/2-52)],"z":-40+i,"inside":{"points":[[-60,q(0,a)[1]],[4500,q(0,a)[1]],[4500,q(0,b)[1]],[-60,q(0,b)[1]]]}})
    lin(n,"move",lambda t,i=i:[round(1.5*air(t)*(1.6+.75*i)*(math.sin(t*1.9-i*1.15)+.5*math.sin(t*3.1-i*1.9+1)),2),round(air(t)*(.4+.12*i)*math.sin(t*1.5-i*.9),2)])
# the boat glides, the man's back to the shore that he comes to; the mirror image goes with it
c=q(2900,1450)
def glide(t): return (-330*(t/L)+7*math.sin(t*.8), 34*(t/L)+3.6*math.sin(t*1.25))
def add(n,z):
    p=json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
    s.d["cast"].append({"name":n,"rig":rig(n),"at":c,"scale":round(K,5),"pin":[round(c[0]/K,1),round(c[1]/K,1)] if n=="reeds-mirror" else [round(c[0]/K+p[0],1),round(c[1]/K+p[1],1)],"z":z})
add("reeds-mirror",0); add("reeds-boat",1)
for n in("reeds-mirror","reeds-boat"):
    lin(n,"move",lambda t:[round(v,1) for v in glide(t)]); lin(n,"scale",lambda t:[round(1+.035*t/L,5)]*2)
lin("reeds-boat","turn",lambda t:round(.34*math.sin(t*1.25+.6)+.16*math.sin(t*.7),3))
for i in range(15):
    lin("reeds-mirror","move",lambda t,i=i:[round(1.25*air(t)*(.8+.75*i)*(math.sin(t*2.1-i*.85)+.45*math.sin(t*3.4-i*1.5+.8)),2),round(1.2*air(t)*.22*i*math.sin(t*1.7-i*.6),2)],.16,f"strip{i+1}")
# the evening goes on
s.d["cast"].append({"name":"dusk","rig":rig("cabin-dark"),"at":[2200,1080],"scale":[6.4,4.2],"pin":[360,270],"z":9})
for t,v in [(0,0),(22,0),(L,.5)]: s.put(t,"dusk",None,"fade",v)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
