"""It writes the scene `quiet-sunroom` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=31; F=1/30; U=2880/2155; CUT=18.4; POP=11.9
s=Sc("sunroom","bg-quay-men",1889,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
def st(x,y): return ((x-45)*U,(y-440)*U)
cx,cy=st(1452,872); Z=2.9
s.d["camera"]=[{"t":0,"at":[round(cx),round(cy)],"zoom":Z,"ease":"step"},{"t":CUT-.006,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
P=st(1322.5,812.5)
def cast(n,a,z,at):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":1,"pin":pin,"z":z})
def key(t,who,ch,v,e="step"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
cast("place","sunroom-place",-60,(0,0))
cast("wall","sunroom-wall",-50,(0,0))
for n,pts in (("blind1",[(1010,445),(1990,445),(1990,803),(1573,803),(1570,945),(1330,945),(1330,816),(1304,803),(1304,667),(1010,652)]),("blind2",[(1508,1012),(1568,1030),(1568,1270),(1945,1274),(1945,1450),(1340,1450),(1340,1155),(1468,1150),(1488,1110)])):
    cast(n,"sunroom-blind",-45,(0,0)); s.d["cast"][-1]["inside"]={"points":[[round(v,1) for v in st(*q)] for q in pts]}
    # the blind rocks once: a slow way up, back past its place, and still
    for i in range(0,150):
        v=i*.05; m=-8.5*ease(v/1.0)*math.exp(-max(0,v-1.0)*.62)*math.cos(max(0,v-1.0)*2.5)*(1-ease((v-5.6)/1.6))
        key(21.9+v,n,"move",[round(m*.28,2),round(m,2)],"linear")
for k in range(16): cast(f"c{k}",f"sunroom-curl-{k:02d}",2,P)
for k in range(1,7): cast(f"s{k}",f"sunroom-swing-{k}",2,P)
cast("heart","sunroom-heart",5,P)
# how far the corner is up (0 to 15): two breaths of air, then a stronger one
def puff(t,a,up,hold,down,h): 
    if t<a: return 0
    if t<a+up: return h*ease((t-a)/up)
    if t<a+up+hold: return h*(1+.10*math.sin((t-a-up)*9.1)*math.sin((t-a-up)*3.3+.4))
    q=(t-a-up-hold)/down; return h*(1-ease(q)) if q<1 else max(0,.10*h*math.exp(-(q-1)*3)*math.sin((q-1)*7)) 
def curl(t): return max(puff(t,3.6,.7,.5,.9,5.5),puff(t,7.0,.8,1.1,.8,10.5),puff(t,11.0,.55,9,1,14.2))
# after the pin has gone: it falls round the left pin, a little too far, and comes to rest against the heart
REST=16.2
def ang(t):
    u=t-POP
    if u<0: return 0
    a=REST*(1-math.exp(-u*3.4)*(math.cos(u*8.2)+.41*math.sin(u*8.2)))
    if t>22.6:  # a last breath, in the whole room
        v=t-22.6; a-=3.4*ease(v/1.1)*math.exp(-max(0,v-1.1)*1.15)*math.cos(max(0,v-1.1)*3.6)
    return a
last={}; 
def put(i,w,ch,v):
    o=last.get((w,ch))
    if o==v: return
    last[(w,ch)]=v; key(max(0,round(i*F-.006,3)),w,ch,v)
names=[f"c{k}" for k in range(16)]+[f"s{k}" for k in range(1,7)]; big=0
for i in range(int(L/F)+1):
    t=i*F
    if t<POP: k=min(15,max(0,round(curl(t)))); on=f"c{k}"; turn=0
    else:
        a=ang(t); u=t-POP; k=round(a/3); big=max(big,a)
        if k<1: q=max(0,round(14*(1-u/.14))); on=f"c{q}"; turn=a
        else: k=min(6,k); on=f"s{k}"; turn=a-3*k
    for n in names: put(i,n,"fade",1 if n==on else 0)
    if t>=POP: put(i,on,"turn",round(turn,2))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),"max",round(big,1))
