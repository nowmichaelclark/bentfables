"""It writes the scene `quiet-reader` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=40.4; CUT,BACK=10.0,35.6; GO=29.4; F=1/30; K=.92; r=random.Random(1865)
def st(x,y): return ((x-392)*2,(y-705)*2)
s=Sc("newspaper","bg-quay-men",1865,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"},{"t":CUT,"at":[722,1840],"zoom":2.0,"ease":"step"},{"t":BACK,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z,at=(0,0),sc=1):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
HIP=[(23.65,-10.3),(0.75,-18.45),(-21.0,-22.95),(36.1,10.15),(-1.25,20.3),(-9.65,23.15)]; FOOT=[(68.8,-24.1),(21.05,-36.6),(-45.05,-42.45),(72.9,11.4),(7.65,46.7),(-25.5,47.7)]
LEN=[math.dist(a,b) for a,b in zip(HIP,FOOT)]; TRI=((0,2,4),(1,3,5))
# the fly's way: (from, to, x, y in the photo, the way it looks). Between two runs it stands still
P0=(580,1652,58); T0=5.1
RUNS=[(6.8,7.2,602,1690,52),(8.5,8.7,612,1703,40),(14.2,14.5,614,1704,2),(15.7,16.4,690,1703,-3),(17.8,18.4,738,1722,24),(21.0,21.4,740,1722,-16),(21.6,22.1,788,1716,-10),(23.6,23.9,806,1712,-8),(25.0,25.3,827,1711,-5)]
RUB=[(10.9,12.9),(19.2,20.1)]
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pose(t):
    x,y,a=P0
    for t0,t1,X,Y,A in RUNS:
        if t<=t0: break
        u=max(0,min(1,(t-t0-.05)/(t1-t0-.05))); u=.6*u+.4*ease(u); x,y,a=x+(X-x)*u,y+(Y-y)*u,a+(A-a)*u
    X,Y=st(x,y); return X,Y,a
def world(p,q):
    c,n=math.cos(math.radians(p[2])),math.sin(math.radians(p[2])); return p[0]+K*(q[0]*c-q[1]*n),p[1]+K*(q[0]*n+q[1]*c)
jit=[(r.uniform(-2.5,2.5),r.uniform(-2.5,2.5)) for _ in range(6)]
feet=[world(pose(T0),(f[0]+j[0],f[1]+j[1])) for f,j in zip(FOOT,jit)]
H=3 # a half of a step: three pictures
fr=[round(T0/F)+i for i in range(round((GO-T0)/F)+1)]
track={i:[None]*6 for i in fr}; cur=feet[:]
swing={}; NOW=feet[:]
for t0,t1,*_ in RUNS:
    a,b=round(t0/F),round(t1/F); n=max(2,round((b-a)/H)); far=lambda T:sum(math.dist(NOW[l],world(pose(t1),FOOT[l])) for l in T); step=0 if far(TRI[1])>=far(TRI[0]) else 1
    for m in range(n+1):
        f0=a+m*H; end=pose(min(t1,(f0+H*1.5)*F))
        step+=1
        for l in TRI[step%2]: swing[(f0,l)]=end; NOW[l]=world(end,FOOT[l])
rubk=lambda t:max([ease((t-a)/.2)*(1-ease((t-b+.2)/.2)) for a,b in RUB])
act={}
for i in fr:
    t=i*F; p=pose(t); out=[]
    for l in range(6):
        if (i,l) in swing:
            e=swing[(i,l)]; g=(FOOT[l][0]+r.uniform(-2,2),FOOT[l][1]+r.uniform(-2,2)); act[l]=(i,cur[l],world(e,g))
        if l in act:
            f0,o,g=act[l]; u=min(1,(i-f0)/H); cur[l]=(o[0]+(g[0]-o[0])*u,o[1]+(g[1]-o[1])*u)
            if u==1: del act[l]
        w=cur[l]; k=rubk(t)
        if l in(0,3) and k>0:
            sgn=1 if l==0 else -1; to=t-11; ph=math.sin(2*math.pi*(3.1*to+.35*math.sin(to*2.3)))*(.75+.25*math.sin(to*3.7))
            q=world(p,(60+4.5*sgn*ph,-1-1.5*sgn)); w=(w[0]+(q[0]-w[0])*k,w[1]+(q[1]-w[1])*k)
        out.append(w)
    track[i]=(p,out)
cast("place","reader-place",-60); X,Y,A=pose(T0)
cast("shade","page-fly-shade",1,(0,0),K)
for l in range(6): cast(f"leg{l+1}",f"page-fly-leg-{l+1}",2,(0,0),K)
cast("fly","page-fly-body",3,(0,0),K); cast("in","page-fly-air",4,(0,0),K); cast("out","page-fly-air",4,(0,0),K)
who=["shade","fly"]+[f"leg{l+1}" for l in range(6)]
last={}
def put(i,w,ch,v):
    """a key only where something moves, so that what stands still is really still"""
    o=last.get((w,ch))
    if o and o[1]==v: last[(w,ch)]=(o[0],v,i); return
    if o and o[2]>o[0]: key(o[2]*F,w,ch,v=o[1])
    key(i*F,w,ch,v); last[(w,ch)]=(i,v,i)
worst=[9,0]
for i in fr:
    p,ft=track[i]
    put(i,"fly","move",[round(p[0],1),round(p[1],1)]); put(i,"fly","turn",round(p[2],2))
    put(i,"shade","move",[round(p[0]+4,1),round(p[1]+6,1)]); put(i,"shade","turn",round(p[2],2))
    for l in range(6):
        h=world(p,HIP[l]); d=math.dist(h,ft[l]); a=math.degrees(math.atan2(ft[l][1]-h[1],ft[l][0]-h[0])); o=last.get((f"leg{l+1}","turn"))
        if o: a=o[1]+((a-o[1]+180)%360-180)
        q=d/K/LEN[l]; worst=[min(worst[0],q),max(worst[1],q)]; q>1.42 and print(round(i*F,2),l,round(q,2),end=" | ")
        put(i,f"leg{l+1}","move",[round(h[0],1),round(h[1],1)]); put(i,f"leg{l+1}","turn",round(a,2)); put(i,f"leg{l+1}","scale",[round(q*K,3),K])
for w in who:
    for t,v in ((0,0),(T0,1),(GO,0)): key(t,w,"fade",v,"step")
def air(w,t,pts):
    key(0,w,"fade",0,"step")
    for j,(dx,dy,a,f) in enumerate(pts): key(t+j*F,w,"move",[round(dx,1),round(dy,1)],"step"); key(t+j*F,w,"turn",a,"step"); key(t+j*F,w,"fade",f,"step")
    key(t+len(pts)*F,w,"fade",0,"step")
Xg,Yg,_=pose(GO); air("in",T0-2*F,[(X-210,Y-95,24,.45),(X-75,Y-34,24,.8)]); air("out",GO,[(Xg-95,Yg-4,3,.85),(Xg-330,Yg-20,5,.5)])
# the fly stays on the page: never over the person
PAGE=[(545,1552),(655,1560),(725,1580),(800,1640),(852,1672),(862,1690),(868,1712),(890,1745),(930,1775),(975,1795),(985,1850),(940,1920),(870,1990),(505,1990)]
def isin(x,y):
    c=False
    for (a,b),(d,e) in zip(PAGE,PAGE[1:]+PAGE[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
for i in fr:
    p,ft=track[i]
    for q in ft+[world(p,v) for v in((56,0),(-58,-22),(-58,22),(30,15),(30,-15))]:
        x,y=q[0]/2+392,q[1]/2+705; assert isin(x,y),(i*F,x,y)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),"legs",[round(v,2) for v in worst])
