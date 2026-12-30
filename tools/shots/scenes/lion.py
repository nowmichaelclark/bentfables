"""It writes the scene `quiet-lion` as a draft in `out/` (see README.md)."""
import sys,math,json;
from kit_sc import *
from lnc import at
L=52.0; F=1/30; A1,A2=16.0,33.0; TAIL0=41.0; NT=78
s=Sc("lion","bg-quay-men",1879,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=40"; s.d["cast"]=[]
Z=1.2; s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"},{"t":A1-.006,"at":[1240,1000],"zoom":Z,"ease":"step"},{"t":A2-.006,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z,p):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":list(p),"scale":1,"pin":pin,"z":z})
def key(t,who,v): s.put(max(0,round(t,3)),who,None,"fade",v); s.keys[-1]["ease"]="step"
def view(t): return "near" if A1-.02<t<A2-.02 else "far"
cast("far","lion-far",-60,(0,0)); cast("near","lion-near",-59,(0,0))
key(0,"near",0); key(A1-.006,"near",1); key(A1-.006,"far",0); key(A2-.006,"near",0); key(A2-.006,"far",1)
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def steps(names,z,p,f):
    """names[k] is shown while f(t) == k; f gives None for the plain photo"""
    for n,a in names.items(): cast(n,a,z,p)
    seen=f(0)
    for n in names:
        if n!=seen: key(0,n,0)
    for i in range(1,int(L*30)+1):
        k=f(i*F)
        if k!=seen:
            if seen: key(i*F-.006,seen,0)
            if k: key(i*F-.006,k,1)
            seen=k
def breath(t):
    p=(t/5.2+.08)%1; return round(5*(sm(p/.42) if p<.42 else 1-sm((p-.46)/.44)))
for v in("far","near"):
    steps({f"{v}-b{k}":f"lion-{v}-breath-{k}" for k in range(1,6)},1,at(v,"breath"),lambda t: f"{v}-b{breath(t)}" if view(t)==v and breath(t) else None)
def eye(t):
    k=round(7*(sm((t-23.6)/1.5)-.18*sm((t-25.6)/.6)+.18*sm((t-26.7)/.7)-sm((t-28.2)/1.3))); return f"eye{k}" if k>0 and view(t)=="near" else None
steps({f"eye{k}":f"lion-near-eye-{k}" for k in range(1,8)},2,at("near","eye"),eye)
def tail(t):
    i=round((t-TAIL0)*30); return f"tail{i}" if 0<=i<NT and view(t)=="far" and (R and i in HAVE) else None
import os
HAVE=[i for i in range(NT) if os.path.exists(R+f"assets/lion-tail-{i:02d}/lion-tail-{i:02d}.rig.json")]
steps({f"tail{i}":f"lion-tail-{i:02d}" for i in HAVE},3,at("far","tail"),tail)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),len(HAVE))
