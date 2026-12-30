"""It writes the scene `quiet-net-mender` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=43; r=random.Random(94); X0,Y0,U=24,38,2880/1352
s=Sc("net-mender","bg-quay-men",239,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=50"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def pin(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
def P(x,y): return [round((x-X0)*U),round((y-Y0)*U)]
A=P(650,622); B=[1440,1080]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,A,3.3),(10,A,3.3),(21.5,B,1.0),(L,B,1.0)]]
s.d["cast"]=[]
def cast(name,n,z,at=(0,0),scale=1,p=None): s.d["cast"].append({"name":name,"rig":rig(n),"at":list(at),"scale":scale,"pin":p or pin(n),"z":z})
cast("sky","dunes-sky",-60,(-1330,-6),2); s.put(0,"sky",None,"move",[0,0]); s.put(L,"sky",None,"move",[1270,0]); s.keys[-1]["ease"]="linear"
cast("high","dunes-far-sky",-58,(-1850,-40),[4,3.2]); s.put(0,"high",None,"move",[0,0]); s.put(L,"high",None,"move",[1500,0]); s.keys[-1]["ease"]="linear"
for t,v in [(0,.6),(L,.6)]: s.put(t,"high",None,"fade",v)
cast("land","dunes-land",-40); cast("woman","net-mender",0)
def g(t,c,a,b=None): return math.exp(-((t-c)/(a if t<c else (b or a)))**2)
def wind(t,x): u=t-x/900; return .22+.6*g(u,4.2,1.5,2.4)+.5*g(u,14,2)+.75*g(u,25.5,1.8,3)+.5*g(u,35,1.6,2.4)
F=[(354,1491),(173,1613),(780,1755),(609,1990),(1372,1832),(1696,2049),(2335,1904),(2637,1619),(1529,2211)]
F=[F[i] for i in range(9)]
n=round(L/.2); ts=[round(L*i/n,3) for i in range(n+1)]
for i,q in enumerate(F):
    nm=f"dunes-grass-{i+1}"; k=1.5+.5*r.random(); cast(f"grass{i+1}",nm,2+i,q,1,[q[0]+pin(nm)[0],q[1]+pin(nm)[1]])
    for t in ts: s.put(t,f"grass{i+1}",None,"turn",round(k*wind(t,q[0])*(.7+.8*math.sin(t*2.2+i*1.7)+.3*math.sin(t*4.7+i)),2)); s.keys[-1]["ease"]="linear"
# the shade of a cloud goes over the land and over her, once
s.d["cast"].append({"name":"shade","rig":rig("cloud-shade"),"at":[-1900,1700],"scale":[4.6,3.8],"pin":[450,350],"z":20,"inside":{"points":[[-60,1098],P(120,554),P(200,557),P(270,561),P(350,568),P(640,572),P(700,567),P(760,563),P(830,558),P(900,564),P(970,572),P(1050,566),P(1130,559),P(1250,562),P(1376,564),[2940,1115],[2940,2220],[-60,2220]]}})
s.put(0,"shade",None,"fade",.34); s.put(23,"shade",None,"move",[0,0]); s.put(38.5,"shade",None,"move",[6700,0]); s.keys[-1]["ease"]="linear"
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
