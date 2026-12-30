"""It writes the scene `quiet-donkey` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=30.0; F=1/30; U=2880/2026; CUT=9.6; BACK=22.8
s=Sc("donkey","bg-quay-men",1880,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
def st(x,y): return ((x-190)*U,(y-695)*U)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
q=st(9999,240+772*1.96); near={"at":[2030,round(q[1])],"zoom":1.7,"ease":"step"}; whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":CUT-.006,**near},{"t":BACK-.006,**whole}]
def cast(n,a,z,at=(0,0)):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":1,"pin":pin,"z":z})
def key(t,who,ch,v,e="linear",part=None): s.put(t,who,part,ch,v); s.keys[-1]["ease"]=e
cast("place","donkey-ear-place",-60); cast("tail","donkey-ear-tail",1,st(1004,1712)); [cast(f"e{k}",f"donkey-ear-turn-{k:02d}",2,st(2010,1538)) for k in range(21)]
[cast(f"b{k}",f"donkey-ear-breath-{k:02d}",1,st(1512,1800)) for k in range(1,11)]; [cast(f"l{k}",f"donkey-ear-lid-{k}",1,st(1890,1740)) for k in range(1,6)]
def steps(pre,n,f):
    seen=None; k0=max(0,min(n,round(f(0))))
    for k in range(1,n+1):
        if k!=k0: key(0,f"{pre}{k}","fade",0,"step")
    for i in range(int(L*30)+1):
        k=max(0,min(n,round(f(i*F))))
        if k!=seen:
            t=max(0,round(i*F-.006,3))
            if seen: key(t,f"{pre}{seen}","fade",0,"step")
            if k: key(t,f"{pre}{k}","fade",1,"step")
            seen=k
# breath: in is a little quicker than out; it never stops
def breath(t):
    p=(t/3.3)%1; return 9.6*(ease(p/.42) if p<.42 else 1-ease((p-.42)/.5))
steps("b",10,breath)
def lid(t):
    if t<16.2: return 5*(ease((t-15.0)/.75))
    return 5*(1-ease((t-16.2)/.65))
def quick(t):  # one common quick blink far away and one near the end
    return max([5*max(0,1-abs(t-c)/.13) for c in (20.9,)])
steps("l",5,lambda t:max(lid(t),quick(t)))
# the ear: a flick; then it goes back to the rider, listens with small stirs, and comes round again
E=[(0,0),(7.35,0),(7.45,-10),(7.6,4),(7.8,0),(11.3,0),(11.42,3),(12.15,-31),(12.45,-26),(13.6,-26.5),(13.72,-31.5),(13.95,-27),(17.6,-26),(17.75,-31),(18.0,-26),(18.8,-26),(19.0,-28.5),(19.75,7),(20.05,-1.5),(20.3,0),(24.2,0),(24.32,-8),(24.5,3),(24.7,0),(L+1,0)]
def ear(t):
    for (a,x),(b,y) in zip(E,E[1:]):
        if t<=b: return x+(y-x)*ease((t-a)/(b-a))
seen=None; last=None
for i in range(int(L*30)+1):
    t=i*F; v=ear(t); k=max(0,min(20,round((8-v)/2))); q=round(t,3)
    if k!=seen:
        if seen is None: [key(0,f"e{n}","fade",0,"step") for n in range(21) if n!=k]
        else: key(max(0,round(t-.006,3)),f"e{seen}","fade",0,"step"); key(max(0,round(t-.006,3)),f"e{k}","fade",1,"step")
    z=round(v-(8-2*k),2)
    if k!=seen or z!=last: key(max(0,round(t-.006,3)),f"e{k}","turn",z,"step")
    seen,last=k,z
# the tail: one full swing out and back, the end comes later; one small one near the end
def swing(t0,a,T):
    def at(t):
        u=t-t0
        if u<0: return 0
        if u<.22*T: return a*ease(u/(.22*T))
        return a*math.exp(-(u-.22*T)*2.0/T*1.6)*max(0,(.5+.5*math.cos((u-.22*T)*2*math.pi/T/.9))) if u<.67*T*1.0+.0 else 0
    return at
def tail(t):
    r=0
    for t0,a,T in ((2.6,17,2.3),(25.0,9,2.0)):
        u=(t-t0)/T
        if 0<u<1: r+=a*(ease(u/.30) if u<.30 else (1-ease((u-.30)/.62)))+a*.10*math.sin(u*math.pi*5)*math.sin(u*math.pi)
    return r
for i in range(0,int(L*30)+1,2):
    t=i*F
    if any(a-.1<t<b for a,b in ((0,.1),(2.5,5.8),(24.9,28))):
        up=tail(t); low=1.5*(tail(t-.18)-up)+.12*tail(t-.1)
        key(round(t,3),"tail","turn",round(max(0,up),2),"linear"); key(round(t,3),"tail","turn",round(low,2),"linear","low")
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
