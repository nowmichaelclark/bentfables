"""It writes the scene `quiet-porch-fern` as a draft in `out/` (see README.md)."""
import sys,math,json;
from kit_sc import *
L=25.8; F=1/30; U=2880/2256; A1,A2,A3=5.4,9.8,21.3
s=Sc("porch-fern","bg-quay-men",1930,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
def st(x,y): return ((x+560)*U,(y+392)*U)
whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
def cam(x,y,z): p=st(x,y); return {"at":[round(min(max(p[0],1440/z),2880-1440/z)),round(min(max(p[1],1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":A2-.006,**cam(610,560,2.0)},{"t":A3-.006,**whole}]
def cast(n,a,z,at):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0]),round(at[1])],"scale":1,"pin":pin,"z":z})
def key(t,who,v): s.put(max(0,round(t,3)),who,None,"fade",v); s.keys[-1]["ease"]="step"
cast("porch","fern-porch",-60,(0,0)); cast("place","fern-place",-59,(0,0))
key(0,"place",0)
for t,a,b in ((A1,"porch","place"),(A3,"place","porch")): key(t-.006,a,0); key(t-.006,b,1)
def smooth(u): u=max(0,min(1,u)); return u*u*(3-2*u)
# a draught: first a light one, then one toss, then a last breath of it
def wind(t):
    g=.28*smooth((t-6.4)/1.0)*(1-smooth((t-8.6)/.9))
    g+=1.0*smooth((t-10.1)/.55)*(1-smooth((t-12.0)/1.6))
    g+=.42*smooth((t-15.4)/.7)*(1-smooth((t-16.6)/1.2))
    return g*(1+.35*math.sin(t*5.3)+.25*math.sin(t*8.9+1))
# name: foot, back, on, steps in a full wind, swings a second, how soon it rests, how late the wind comes
FR={"left":((345,1010),5,13,6.4,1.15,.85,0.0),"mid":((480,1040),5,13,4.7,1.45,.62,.14),"right":((720,730),3,6,2.4,1.3,.55,.34),"tall":((650,800),3,6,2.7,.95,.42,.26)}
for z,(n,(foot,back,on,force,hz,damp,late)) in enumerate(FR.items()):
    for k in range(-back,on+1):
        cast(f"{n}{k+back}",f"fern-{n}-{k+back:02d}",1+z,st(*foot)); key(0,f"{n}{k+back}",0)
    top=bot=0; x=v=0.0; w=2*math.pi*hz; sub=20; cur=0; seen=None; last=None
    for i in range(int(L*30)+1):
        t=i*F
        for j in range(sub):
            a=w*w*(force*wind(t-late+j*F/sub)-x)-2*damp*v; v+=a*F/sub; x+=v*F/sub
        if abs(x-cur)>.62: cur=max(-back,min(on,round(x)))   # no trembling between two steps
        top=max(top,x); bot=min(bot,x); want=cur if A1-.02<t<A3-.02 else None
        if want!=seen:
            if seen is not None: key(t-.006,f"{n}{seen+back}",0)
            if want is not None: key(t-.006,f"{n}{want+back}",1)
            if seen is not None and want is not None: last=t
            seen=want
        if t in (0,) : pass
    print(n,"rests",last,"top",round(top,1),"low",round(bot,1))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
