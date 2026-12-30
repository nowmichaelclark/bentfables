"""It writes the scene `quiet-attic` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
L=50; r=random.Random(11)
s=Sc("attic","bg-attic-room",98,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=60"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1960,900],1.75),(4,[1950,910],1.72),(14,[1500,1080],1.12),(28.5,[690,1440],2.75),(42,[640,1475],3.1),(L,[700,1440],2.5)]]
B="../assets/bg-attic-room/bg-attic-room.rig.json"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def put(n,pts,pin,z=-40): s.d["cast"].append({"name":n,"rig":B,"at":pin,"pin":pin,"z":z,"inside":{"points":pts}})
def fig(n,f,at,k,pin,z,**x): s.d["cast"].append({"name":n,"rig":rig(f),"at":list(at),"scale":k,"pin":pin,"z":z,**x})
# the lace: strips of the photo that swing from the top
for n,x0,x1,a in [("lace1",1322,1400,.7),("lace2",1622,1698,.7),("lace3",2102,2206,.8),("lace4",2440,2512,.7)]:
    put(n,[[x0,690],[x1,690],[x1,1238],[x0,1238]],[(x0+x1)//2,640]); t=0;i=0
    while t<L: air=1+2.6*math.exp(-((t-36.4)/1.6)**2); s.put(t,n,None,"turn",a*air*(1 if i%2 else -1)*(.35+.65*r.random())); t+=(1.6+r.random())/(air**.5); i+=1
# light
fig("dark","attic-dark",(1440,1080),4,[360,270],0)
for t,v in [(0,1),(5,1),(10,.62),(30,.62),(43,.66),(L,.85)]: s.put(t,"dark",None,"fade",v)
# where the sun falls, and when
ST=[(1700,1890,2,7.5,15),(1090,1690,12,17,22.5),(800,1420,19,24.5,31),(600,1510,27,32,45)]
W=(2310,900)
fig("beam","attic-beam",W,2,[1000,150],5)
def ang(x,y): return math.degrees(math.atan2(W[1]-y,W[0]-x))   # the beam goes to the left
A=[ang(x,y) for x,y,*_ in ST]; D=[math.hypot(W[0]-x,W[1]-y) for x,y,*_ in ST]
for t,i,f in [(0,0,0),(2,0,0),(7.5,0,.34),(17,1,.34),(24.5,2,.30),(32,3,.30),(42,3,.26),(48,3,0)]:
    s.put(t,"beam",None,"turn",A[i]); s.put(t,"beam",None,"scale",[round(D[i]/1690,3),round(.62+.10*i/3,3)]); s.put(t,"beam",None,"fade",f)
for i,(x,y,a,b,c) in enumerate(ST):
    n=f"lit{i+1}"; rx=[330,300,250,330][i]; fig(n,f"attic-lit-{i+1 if i<3 else 5}",(x,y),1,[rx+60,rx],2)
    for t,v in [(0,0),(a,0),(b,.9),(c,.9),(c+5.5 if i<3 else 47.5,0 if i<3 else .35)]: s.put(t,n,None,"fade",v)
fig("bars","attic-bars",(600,1510),1,[450,280],3)
for t,v in [(0,0),(27,0),(32,.95),(45,.95),(47.5,0)]: s.put(t,"bars",None,"fade",v)
t=27
while t<=48: 
    w=0 if t<36.2 else 7*math.exp(-(t-36.2)/1.8)*math.sin((t-36.2)*5.5)
    s.put(t,"bars",None,"move",[round(95-10.5*(t-27)+w,1),round(-36+4.6*(t-27)-w*.5,1)]); s.keys[-1]["ease"]="linear"; t+=.2
# dust in the beam
P=[[0,60],[1000,60],[1000,240],[0,240]]
for i,(x,y,k,a,b) in enumerate([(1900,1300,1.0,4,17),(1750,1500,.8,8,20),(1450,1250,1.1,14,28),(1150,1350,.9,17,34),(900,1350,1.0,22,47),(640,1430,.6,26,47),(760,1330,.5,27,46),(560,1480,.45,29,48)]):
    n=f"dust{i+1}"; fig(n,"attic-dust",(x,y),[-k,k] if i%2 else k,[400,300],6,turn=r.randint(0,359),inside={"of":"beam","points":P})
    s.put(0,n,None,"fade",0); s.put(a,n,None,"fade",0); s.put(a+3,n,None,"fade",.65); s.put(b-3,n,None,"fade",.65); s.put(b,n,None,"fade",0)
    vx,vy=r.uniform(-7,7),r.uniform(2,7)*(1 if i%3 else -1); t=a; ph=r.uniform(0,6.28); sp=r.uniform(.8,1.25)*(1 if i%2 else -1)
    def gust(t): return 0 if t<36 else (1-math.exp(-(t-36)/.7))*math.exp(-max(0,t-37)/3.2)
    X=Y=T=0; dt=.25
    while t<b+1:
        s.put(t,n,None,"move",[round(X+10*math.sin((t-a)*1.1+i),1),round(Y+8*math.cos((t-a)*.77+i),1)]); s.keys[-1]["ease"]="linear"; s.put(t,n,None,"turn",round(T,2)); s.keys[-1]["ease"]="linear"
        w=gust(t); X+=dt*(vx-w*85*math.cos((t-36)*1.5*sp+ph)-w*28); Y+=dt*(vy-w*75*abs(sp)*math.sin((t-36)*1.3+ph)-w*46); T+=dt*(1.1*(1 if i%2 else -1)+w*13*sp); t+=dt
s.n="attic"
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
