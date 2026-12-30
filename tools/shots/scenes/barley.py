"""It writes the scene `quiet-barley` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=36; r=random.Random(88); X0,Y0,U=46,193,2880/1416
s=Sc("barley","bg-quay-men",211,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=62"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def J(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"]
def P(x,y): return [round((x-X0)*U),round((y-Y0)*U)]
A=P(1222,615); A=[min(A[0],2880-490),A[1]]; B=[1440,1080]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,A,2.95),(9.5,A,2.95),(20,B,1.0),(L,B,1.0)]]
s.d["cast"]=[{"name":"field","rig":rig("barley-field"),"at":[0,0],"scale":1,"pin":[0,0],"z":-60}]
def g(t,c,a,b=None): return math.exp(-((t-c)/(a if t<c else (b or a)))**2)
# the wind comes from the right and goes over the field to the left
def gust(t,x): u=t-(2880-x)/620; return .16+.75*g(u,2.0,1.2,1.7)+1.0*g(u,6.6,1.3,2.0)+.6*g(u,12.5,1.8)+2.2*g(u,22.2,1.6,2.8)+1.2*g(u,28,1.6)+1.6*g(u,33.2,1.5,3)
def lean(t,x,y): return gust(t,x)*(.62+.38*math.sin(t*2.35+x/165-y/260)+.12*math.sin(t*5.2+x/61))
n=round(L/.2); ts=[round(L*i/n,3) for i in range(n+1)]
s.d["cast"].append({"name":"rows","rig":rig("barley-rows"),"at":[0,0],"scale":1,"pin":[0,0],"z":-40})
for p in J("barley-rows"):
    x,y=p["at"]; k=3.7+.5*r.random(); row=int(p["name"][1])
    for t in ts: s.put(t,"rows",p["name"],"turn",round(-k*lean(t,x,y),2)); s.keys[-1]["ease"]="linear"
s.d["cast"].append({"name":"trees","rig":rig("barley-trees"),"at":[0,0],"scale":1,"pin":[0,0],"z":-50})
for t in ts: s.put(t,"trees","trees","turn",round(-.55*gust(t,2500)*(1+.6*math.sin(t*3.1)),3)); s.keys[-1]["ease"]="linear"
# light and shade run through the barley with the wind
FL=[P(20,574),P(300,558),P(620,542),P(980,529),P(1160,526),P(1500,524),P(1500,905),P(1240,900),P(900,890),P(600,900),P(420,1000),P(20,1080)]
for i,(t0,k,y,v) in enumerate([(-2.6,[2.5,1.05],690,.7),(1.7,[2.8,-1.1],690,.8),(7.6,[-2.5,1.05],700,.6),(16.7,[2.9,1.2],720,.8),(20.2,[-2.7,-1.2],730,.75),(26.4,[2.5,1.1],710,.6)]):
    q=f"wave{i+1}"; s.d["cast"].append({"name":q,"rig":rig("barley-wave"),"at":[4300,P(0,y)[1]],"scale":k,"pin":[500,150],"z":-30+i,"inside":{"points":FL}})
    a,b=t0,t0+9.4; a0=max(0,a)
    s.put(a0,q,None,"move",[round(-620*(a0-a)),0]); s.put(b,q,None,"move",[round(-620*9.4),40]); s.keys[-1]["ease"]="linear"; s.put(0,q,None,"fade",v)
s.d["cast"].append({"name":"men","rig":rig("barley-men"),"at":[0,0],"scale":1,"pin":J("barley-men")[0]["pin"],"z":0})
# the shadow of a cloud goes over the field and the men
GR=[P(20,574),P(300,558),P(620,542),P(700,280),P(990,280),P(985,527),P(1160,524),P(1500,522),[2940,2220],[-60,2220],[-60,700]]
s.d["cast"].append({"name":"cloud","rig":rig("cloud-shade"),"at":[4300,1500],"scale":[4.4,4.6],"pin":[450,350],"z":12,"inside":{"points":[[-60,-60],[2940,-60],[2940,2220],[-60,2220]]}})
s.put(0,"cloud",None,"fade",.34); s.put(22.5,"cloud",None,"move",[0,0]); s.put(35.5,"cloud",None,"move",[-6300,0]); s.keys[-1]["ease"]="linear"
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
