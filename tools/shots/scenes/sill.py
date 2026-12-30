"""It writes the scene `quiet-sill` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
CFG={"rig": "sill-drop", "w": 148}  # rig of the drop, its width and height in the file, pin at the top
L=33.2; F=1/30; CUT=5.0; WIDE=22.0; END=27.0; HX,HY=651,1781; G=9.8*100*10*2.087  # one pixel of the photo is about a millimetre
s=Sc("sill","bg-quay-men",1877,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"; s.d["cast"]=[]
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
near={"at":[540,1545],"zoom":3.4,"ease":"step"}; whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":CUT-.006,**near},{"t":WIDE-.006,**whole},{"t":END-.006,**near}]
def cast(n,a,z,at,sc=1,pin=None):
    pin=pin or json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z})
def key(t,who,ch,v,e="step"): s.put(max(0,round(t,3)),who,None,ch,v); s.keys[-1]["ease"]=e
cast("place","sill-place",-60,(0,0)); [cast(f"w{k}",f"sill-wet-{k:02d}",1,(494,1571)) for k in range(1,31)]
cast("drop",CFG["rig"],3,(HX,HY)); s.d["cast"][-1]["turn"]=-6; cast("free","sill-drop-falls",3,(HX,HY))
# the wet line: it seeps, waits at the lip of the sill, and runs
P=[(5.7,0),(6.5,3.5),(8.4,8),(9.6,12),(11.6,22),(13.0,30)]
def wet(t):
    if t<=P[0][0]: return 0
    for (a,x),(b,y) in zip(P,P[1:]):
        if t<=b: return x+(y-x)*(t-a)/(b-a)
    return 30
for k in range(1,31): key(0,f"w{k}","fade",0)
seen=0
for i in range(int(L*30)+1):
    k=round(wet(i*F))
    if k!=seen:
        if seen: key(i*F-.006,f"w{seen}","fade",0)
        key(i*F-.006,f"w{k}","fade",1); seen=k
# the drops: when each one begins to grow and when it falls; the last one only hangs
D=[(12.8,14.3),(14.6,16.0),(16.3,18.0),(18.3,21.0),(23.4,99)]
D=[(round(a*30)/30,round(b*30)/30 if b<99 else b) for a,b in D]
full=37/CFG["w"]; k0=full
key(0,"drop","fade",0); key(0,"free","fade",0)
for n,(a,b) in enumerate(D):
    key(a,"drop","fade",1)
    i=round(a*30)
    end=min(b,L)
    while i*F<end-.01:
        t=i*F; g=(t-a)/((b if b<99 else a+8.4)-a); g=min(1,g); q=.30+.70*ease(g)**.8
        if b==99: q=min(q,.93); 
        sway=.012*math.sin(t*7)*g; heavy=ease((g-.82)/.18) if b<99 else 0  # just before it falls it grows longer
        if i%2==0 or t<a+.1 or heavy>0:
            key(t,"drop","move",[0,round(-1.5*(1-q),2)]); key(t,"drop","scale",[round(k0*q*(1-.10*heavy+sway),4),round(k0*q*(1+.16*heavy-sway),4)])
        i+=1
    if b<99:
        key(b-.006,"drop","fade",0); key(b-.006,"free","fade",1); j=0
        while HY+9+.5*G*(j*F)**2<2165:
            m=(1.0,.94,1.05,.98,1.0)[min(j,4)]
            key(b+j*F,"free","move",[0,round(9+.5*G*(j*F)**2,1)]); key(b+j*F,"free","scale",[round(.80*k0/m,4),round(.86*k0*m,4)]); j+=1
        key(b+j*F-.006,"free","fade",0); print(n,"falls in",j,"pictures")
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
