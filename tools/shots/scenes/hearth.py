"""It writes the scene `quiet-hearth` as a draft in `out/` (see README.md)."""
import sys,math,json;
from kit_sc import *
L=50.0; F=1/30; A1,A2=14.0,34.0; V=dict(far=(140,180,5800),near=(1720,1470,2400))
s=Sc("hearth","bg-quay-men",1900,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
def st(v,x,y): a,b,w=V[v]; return ((x-a)*2880/w,(y-b)*2880/w)
whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
def cam(x,y,z): p=st("near",x,y); return {"at":[round(min(max(p[0],1440/z),2880-1440/z)),round(min(max(p[1],1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":A1-.006,**cam(3110,2500,1.6)},{"t":A2-.006,**whole}]
def cast(n,a,z,at):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0]),round(at[1])],"scale":1,"pin":pin,"z":z})
def key(t,who,v,e="step"): s.put(max(0,round(t,3)),who,None,"fade",v); s.keys[-1]["ease"]=e
def view(t): return "near" if A1-.02<t<A2-.02 else "far"
for v,z in(("far",-60),("near",-59)): cast(v,f"hearth-{v}",z,(0,0))
key(0,"near",0); key(A1-.006,"near",1); key(A1-.006,"far",0); key(A2-.006,"near",0); key(A2-.006,"far",1)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def steps(pre,part,n,box,z,f,views=("far","near")):
    for v in views:
        for k in range(1,n+1): cast(f"{v}-{pre}{k}",f"hearth-{v}-{part}-{k}",z,st(v,*box))
        g=lambda t: f(t) if view(t)==v else 0
        k0=g(0); seen=k0
        for k in range(1,n+1):
            if k!=k0: key(0,f"{v}-{pre}{k}",0)
        for i in range(1,int(L*30)+1):
            k=g(i*F)
            if k!=seen:
                if seen: key(i*F-.006,f"{v}-{pre}{seen}",0)
                if k: key(i*F-.006,f"{v}-{pre}{k}",1)
                seen=k
def breath(t):
    p=(t/2.9+.1)%1; return round(5*(ease(p/.45) if p<.45 else 1-ease((p-.45)/.5)))
def blink(t): return round(6*(ease((t-24.6)/.42)-ease((t-25.4)/.65)))
def ear(t): return round(8*(ease((t-42.0)/.4)-ease((t-45.6)/.9)))
steps("b","breath",5,(3300,2380),1,breath); steps("e","ear",8,(3290,2035),2,ear,("far",)); steps("l","blink",6,(3180,2205),3,blink,("near",))
def glow(t): return round(max(0,min(1,.42+.22*math.sin(t*.8)+.15*math.sin(t*1.37+1)+.08*math.sin(t*2.3+2))),2)
for v in V:
    cast(f"{v}-glow",f"hearth-{v}-glow",4,st(v,1300,2350)); on=[(0,A1),(A2,L)] if v=="far" else [(A1,A2)]
    key(0,f"{v}-glow",glow(0) if v=="far" else 0,"linear")
    for a,b in on:
        if a>0: key(a-.04,f"{v}-glow",0,"linear"); key(a-.006,f"{v}-glow",glow(a),"step")
        t=a+.5
        while t<b-.3: key(t,f"{v}-glow",glow(t),"linear"); t+=.5
        if b<L: key(b-.006,f"{v}-glow",0,"step")
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
