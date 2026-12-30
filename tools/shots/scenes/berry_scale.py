"""It writes the scene `quiet-berry-scale` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=29.5; F=1/30; U=2880/2414; A1,A2,A3=4.4,10.4,23.0; UPT,DOWN=7.6,9.9; DIP=10.55
s=Sc("berry-scale","bg-quay-men",1877,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"; s.d["cast"]=[]
def st(x,y): return ((x-108)*U,(y-336)*U)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
def cam(x,y,z): p=st(x,y); return {"at":[round(min(max(p[0],1440/z),2880-1440/z)),round(min(max(p[1],1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":A1-.006,**cam(760,1660,2.5)},{"t":A2-.006,**cam(2085,1150,4.6)},{"t":A3-.006,**whole}]
def cast(n,a,z,at):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":1,"pin":pin,"z":z})
def key(t,who,ch,v,e="step"): s.put(max(0,round(t,3)),who,None,ch,v); s.keys[-1]["ease"]=e
cast("place","berry-place",-60,(0,0)); cast("weight","berry-weight",2,st(2034,1135)); cast("pan","berry-pan",3,st(2130,1130))
for k in range(1,13): cast(f"h{k}",f"berry-hoof-{k:02d}",1,st(600,1660))
for k in range(1,8): cast(f"b{k}",f"berry-breath-{k}",1,st(760,1330))
def steps(pre,n,f):
    k0=f(0)
    for k in range(1,n+1):
        if k!=k0: key(0,f"{pre}{k}","fade",0)
    seen=k0
    for i in range(1,int(L*30)+1):
        k=f(i*F)
        if k!=seen:
            if seen: key(i*F-.006,f"{pre}{seen}","fade",0)
            if k: key(i*F-.006,f"{pre}{k}","fade",1)
            seen=k
def hoof(t):
    if t<UPT: return 0
    if t<UPT+.75: return round(12*ease((t-UPT)/.75))
    if t<DOWN-.2: return round(12-1.3*(1-math.cos((t-UPT-.75)*4.2)))   # it does not hold quite still
    return max(0,round(12*(1-((t-DOWN+.2)/.2)**1.6))) if t<DOWN else 0
steps("h",12,hoof)
def breath(t):
    p=(t/3.4+.1)%1; return round(7*(ease(p/.42) if p<.42 else 1-ease((p-.42)/.5)))
steps("b",7,breath)
# the pan: down first, then up and down at one pace, less and less
A,PER,TAU=23.0,1.15,2.75
last=None
def swing(t):
    u=t-DIP
    if u<0: return 0
    v=A*math.sin(2*math.pi*u/PER)*math.exp(-u/TAU); fr=1.0*min(1,u/3)  # a little friction, so it really stops
    env=A*math.exp(-u/TAU); return v*max(0,1-fr/env*1.2) if env>fr*1.2 else 0
key(0,"pan","move",[0,0],"linear"); key(0,"weight","move",[0,0],"linear"); key(DIP,"pan","move",[0,0],"linear"); key(DIP,"weight","move",[0,0],"linear")
i=1; end=None
while DIP+i*F<A3+1:
    v=round(swing(DIP+i*F),1)
    if v!=last: key(DIP+i*F,"pan","move",[0,v],"linear"); key(DIP+i*F,"weight","move",[0,round(-.85*v,1)],"linear"); last=v; end=DIP+i*F if v else end
    elif v==0 and last==0 and (not s.keys or True): pass
    i+=1
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),"rests at",end)
