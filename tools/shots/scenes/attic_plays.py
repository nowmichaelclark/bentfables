"""It writes the scene `quiet-attic-plays` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
L=50; r=random.Random(11)
s=Sc("attic-plays","bg-attic-room",98,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=60"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1960,900],1.75),(4,[1950,910],1.72),(14,[1500,1080],1.12),(29.5,[570,1490],3.7),(43,[530,1515],4.15),(L,[600,1460],3.0)]]
B="../assets/bg-attic-room/bg-attic-room.rig.json"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def put(n,pts,pin,z=-40): s.d["cast"].append({"name":n,"rig":B,"at":pin,"pin":pin,"z":z,"inside":{"points":pts}})
def fig(n,f,at,k,pin,z,**x): s.d["cast"].append({"name":n,"rig":rig(f),"at":list(at),"scale":k,"pin":pin,"z":z,**x})
# the lace: strips of the photo that swing from the top
for n,x0,x1,a in [("lace1",1322,1400,.7),("lace2",1622,1698,.7),("lace3",2102,2206,.8),("lace4",2440,2512,.7)]:
    put(n,[[x0,690],[x1,690],[x1,1238],[x0,1238]],[(x0+x1)//2,640]); t=0;i=0
    while t<L: s.put(t,n,None,"turn",a*(1 if i%2 else -1)*(.35+.65*r.random())); t+=1.6+r.random(); i+=1
# light
fig("dark","attic-dark",(1440,1080),4,[360,270],0)
for t,v in [(0,1),(5,1),(10,.62),(30,.62),(43,.66),(L,.85)]: s.put(t,"dark",None,"fade",v)
# where the sun falls, and when
ST=[(1700,1890,2,7.5,15),(1090,1690,12,17,22.5),(800,1420,19,24.5,31),(560,1530,27,32,45)]
W=(2310,900)
fig("beam","attic-beam",W,2,[1000,150],5)
def ang(x,y): return math.degrees(math.atan2(W[1]-y,W[0]-x))   # the beam goes to the left
A=[ang(x,y) for x,y,*_ in ST]; D=[math.hypot(W[0]-x,W[1]-y) for x,y,*_ in ST]
for t,i,f in [(0,0,0),(2,0,0),(7.5,0,.34),(17,1,.34),(24.5,2,.30),(32,3,.30),(42,3,.26),(48,3,0)]:
    s.put(t,"beam",None,"turn",A[i]); s.put(t,"beam",None,"scale",[round(D[i]/1690,3),round(.62+.10*i/3,3)]); s.put(t,"beam",None,"fade",f)
for i,(x,y,a,b,c) in enumerate(ST):
    n=f"lit{i+1}"; rx=[330,300,250,270][i]; fig(n,f"attic-lit-{i+1}",(x,y),1,[rx+60,rx],2)
    for t,v in [(0,0),(a,0),(b,.9),(c,.9),(c+5.5 if i<3 else 47.5,0 if i<3 else .35)]: s.put(t,n,None,"fade",v)
# dust in the beam
P=[[0,60],[1000,60],[1000,240],[0,240]]
for i,(x,y,k,a,b) in enumerate([(1900,1300,1.0,4,17),(1750,1500,.8,8,20),(1450,1250,1.1,14,28),(1150,1350,.9,17,34),(900,1350,1.0,22,47),(640,1430,.6,26,47),(760,1330,.5,27,46),(560,1480,.45,29,48)]):
    n=f"dust{i+1}"; fig(n,"attic-dust",(x,y),[-k,k] if i%2 else k,[400,300],6,turn=r.randint(0,359),inside={"of":"beam","points":P})
    s.put(0,n,None,"fade",0); s.put(a,n,None,"fade",0); s.put(a+3,n,None,"fade",.65); s.put(b-3,n,None,"fade",.65); s.put(b,n,None,"fade",0)
    vx,vy=r.uniform(-7,7),r.uniform(2,7)*(1 if i%3 else -1); t=a;j=0
    while t<b+1: s.put(t,n,None,"move",[round(vx*(t-a)+10*math.sin(j*1.9+i),1),round(vy*(t-a)+8*math.cos(j*1.3+i),1)]); s.put(t,n,None,"turn",round(1.1*(t-a)*(1 if i%2 else -1),2)); t+=1.7; j+=1
# the keys: the opening stays, the photo in it goes down
E=[122,163,206,246,286,326,364,401,438,475,509,543,577,610,642,675,706,738,768,797,827,856,883,911,938]
def st(px,py): return [round(300+px/2.5,1),round(1310+py/2.5,1)]
top=lambda x:770-(x-90)*.5
def key(k):
    a,b=E[k],E[k+1]; h=62-26*(a-90)/870
    return [st(a+1,top(a)+h),st(a+1,top(a)-2),st(a-165+a*.03,top(a)-14),st(b-165+a*.03,top(b)-8),st(b,top(b)-2),st(b,top(b)+h-2)]
T0=0.085
tune=[(32,13),(33,15),(34,17),(35,12),(36,10),(36.5,12),(37,15),(38,8),(39,10),(40,13),(41,6),(43,4),(47.5,9)]
for k in sorted({k for _,k in tune}):
    n=f"key{k}"; pts=key(k); fig(n,"attic-lit-4",(560,1530),1,[330,270],3,inside={"points":pts}); put(n+"s",pts,pts[0],4); s.d["cast"][-1].update(rig=rig("attic-dark"),scale=8,at=pts[0],pin=[60,500])
    s.put(0,n+"s",None,"fade",0)
    for t,v in [(0,0),(27,0),(32,.9),(45,.9),(47.5,.35)]: s.put(t,n,None,"fade",v)
    for b,kk in tune:
        if kk!=k: continue
        t=T0+b; hold=.55 if b<43 else 1.6
        for dt,v in [(-.09,0),(0,1),(hold,1),(hold+.2,0)]: s.put(t+dt,n,None,"move",[0,round(5*v,1)]); s.put(t+dt,n+"s",None,"fade",.5*v)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
