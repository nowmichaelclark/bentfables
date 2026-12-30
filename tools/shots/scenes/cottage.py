"""It writes the scene `quiet-cottage` as a draft in `out/` (see README.md)."""
import sys,math,json;
from kit_sc import *
L=51.0; F=1/30; A1,A2=21.0,34.5; LATE=.42
s=Sc("cottage","bg-quay-men",1860,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z,scale):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[0,0],"scale":scale,"pin":pin,"z":z})
def key(t,who,v,e="step"): s.put(max(0,round(t,3)),who,None,"fade",v); s.keys[-1]["ease"]=e
cast("far","cottage-far",-60,1); cast("near","cottage-near",-59,1.6)
key(0,"near",0); key(A1-.006,"near",1); key(A1-.006,"far",0); key(A2-.006,"near",0); key(A2-.006,"far",1)
P=[(0,0),(12,0),(13.2,.16),(14.6,.46),(16.0,.86),(17.2,1),(18.2,.93),(19.3,.66),(20.2,.72),(21.2,.92),(22.4,1),(24.2,1),(25.6,.88),(27.2,.6),(28.6,.40),(30.0,.16),(31.4,.03),(32.2,0),(37.5,0),(39.2,.22),(40.6,.40),(41.8,.36),(43.2,.18),(44.6,.05),(45.8,0),(99,0)]
def cloud(t):
    """through the points, smooth and never past them"""
    if t<=0: return 0
    i=max(j for j,p in enumerate(P) if p[0]<=t); d=[(P[j+1][1]-P[j][1])/(P[j+1][0]-P[j][0]) for j in range(len(P)-1)]
    m=lambda j: 0 if j<=0 or j>=len(P)-1 or d[j-1]*d[j]<=0 else 2*d[j-1]*d[j]/(d[j-1]+d[j])
    a,b=P[i],P[i+1]; h=b[0]-a[0]; u=(t-a[0])/h
    return (1+2*u)*(1-u)**2*a[1]+u*(1-u)**2*h*m(i)+u*u*(3-2*u)*b[1]+u*u*(u-1)*h*m(i+1)
for v in("far","near"):
    for i in range(7):
        n=f"{v}-shade{i}"; cast(n,f"cottage-{v}-shade-{i}",1+i,16); late=0 if i==0 else .25+LATE*(i-1)
        f=lambda t: round(cloud(t-late),3)
        spans=[(0,A1),(A2,L)] if v=="far" else [(A1,A2)]
        if v=="near": key(0,n,0)
        for a,b in spans:
            if a>0: key(a-.04,n,0); key(a-.006,n,f(a))
            else: key(0,n,f(0))
            last=f(a); t=a
            while t+.2<b-.1:
                t=round(t+.2,3); q=f(t)
                if q!=last or f(t+.2)!=q: key(t,n,q,"linear")
                last=q
            if b<L: key(b-.05,n,f(b-.05),"linear"); key(b-.006,n,0)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
