"""It writes the scene `quiet-team` as a draft in `out/` (see README.md)."""
import sys,math,json;
from kit_sc import *
L=37.5; F=1/30; U=2880/2560; A1,A2=8.0,24.5
s=Sc("team","bg-quay-men",1935,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=52"; s.d["cast"]=[]
def st(x,y): return ((x-150)*U,(y-124)*U)
whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
def cam(x,y,z): p=st(x,y); return {"at":[round(min(max(p[0],1440/z),2880-1440/z)),round(min(max(p[1],1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":A1-.006,**cam(1850,1000,2.2)},{"t":A2-.006,**whole}]
def cast(n,a,z,at):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0]),round(at[1])],"scale":1,"pin":pin,"z":z})
def key(t,who,v): s.put(max(0,round(t,3)),who,None,"fade",v); s.keys[-1]["ease"]="step"
cast("place","team-place",-60,(0,0))
for k in range(1,25): cast(f"e{k}",f"team-ear-{k:02d}",2,st(1340,600))
for k in range(1,7): cast(f"b{k}",f"team-breath-{k}",1,st(130,1130))
def steps(pre,n,f):
    k0=f(0)
    for k in range(1,n+1):
        if k!=k0: key(0,f"{pre}{k}",0)
    seen=k0
    for i in range(1,int(L*30)+1):
        k=f(i*F)
        if k!=seen:
            if seen: key(i*F-.006,f"{pre}{seen}",0)
            if k: key(i*F-.006,f"{pre}{k}",1)
            seen=k
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def go(t,t0,d): return ease((t-t0)/d)
def ear(t):
    v=24*go(t,11.6,.55)-5*go(t,13.3,.5)+4*go(t,14.6,.45)-23*go(t,17.6,1.9)     # to the person, holds with a little life, and back slower
    v+=21*go(t,29.2,.7)-3*go(t,31.4,.7)                                        # once more, and it stays there
    return max(0,min(24,round(v)))
steps("e",24,ear)
def breath(t):
    p=(t/4.1+.2)%1; return round(6*(ease(p/.42) if p<.42 else 1-ease((p-.42)/.5)))
steps("b",6,breath)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
