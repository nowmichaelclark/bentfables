"""It writes the scene `quiet-window` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=29.5; F=1/30; U=2880/1520
s=Sc("window","bg-quay-men",1896,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def st(x,y): return (x*U,(y-415)*U)
GLASS=[[round(v,1) for v in st(*q)] for q in [(-5,880),(262,880),(286,985),(312,1035),(318,1100),(320,1430),(-5,1430)]]  # the clear pane: never the curtain, never the hand
def cast(n,a,z,at=(0,0),sc=1,glass=True):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; m={"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z}
    if glass: m["inside"]={"points":GLASS}
    s.d["cast"].append(m)
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
fr=lambda t:round(round(t/F)*F-.006,3)
PV=(-310,1290); cast("place","window-place",-60,sc=2,glass=False); cast("twig","window-twig",1,st(*PV))
for n in ("up","low","bow"):
    cast(n+"L",f"window-wren-{n}",2); cast(n+"R",f"window-wren-{n}",2,sc=[-1,1])
cast("air","window-wren-air",3)
COME,GONE=7.8,22.6
# (time, pose, looks to the left or the right, where on the twig)
P=[(COME,"low","R",150),(8.9,"up","R",150),(11.3,"up","L",146),(13.1,"low","L",146),(13.35,"bow","L",146),(13.75,"low","L",146),(14.0,"bow","L",146),(14.5,"low","L",146),(15.0,"up","L",146),(17.3,"low","R",150),(17.45,"up","R",182),(22.45,"low","R",182)]
BOB=[8.35,9.9,10.15,12.2,16.0,16.25,18.5]
TX=(0,60,120,180,240,300); TY=(1218,1206,1183,1156,1132,1113)
def tw(x):
    for i in range(5):
        if x<=TX[i+1]: return TY[i]+(TY[i+1]-TY[i])*(x-TX[i])/60
# the twig: a soft spring that carries the wren
hz=1.45; w0=2*math.pi*hz; damp=1.15; th=0; v=0; TH=[]; n=240
kicks=[(COME,16),(GONE,-13),(11.3,2.2),(13.35,1.2),(14.0,1.2),(17.3,-3),(17.5,7)]+[(b,1.0) for b in BOB]
for i in range(int(L*n)+1):
    t=i/n; load=1.45 if COME<=t<GONE else 0
    if t>=17.45 and load: load=1.62
    wind=.13*math.sin(t*1.3)+.10*math.sin(t*2.17+1)+.12*math.sin(t*.61+2)
    for a,k in kicks:
        if abs(t-a)<.5/n: v+=k
    v+=(-(w0**2)*(th-load-wind)-2*damp*v)/n; th+=v/n; TH.append(th)
def ang(t): return TH[min(len(TH)-1,max(0,round(t*n)))]
def on(x,t):
    a=math.radians(ang(t)); dx,dy=x-PV[0],tw(x)-PV[1]; return st(PV[0]+dx*math.cos(a)-dy*math.sin(a),PV[1]+dx*math.sin(a)+dy*math.cos(a))
N=int(L/F)
for i in range(N+1): key(max(0,fr(i*F)),"twig","turn",round(ang(i*F),2))
names=[a+b for a in("up","low","bow") for b in "LR"]
for nme in names: key(0,nme,"fade",0,"step")
for j,(t,p,d,x) in enumerate(P):
    e=P[j+1][0] if j+1<len(P) else GONE; w=p+d; sg=-1 if d=="R" else 1
    key(fr(t),w,"fade",1,"step"); key(fr(e),w,"fade",0,"step"); i0,i1=round(t/F),round(e/F)
    for i in range(i0,i1+1):
        T=i*F; X=x
        if t==17.3: X=150+32*ease((T-t)/.15)
        q=on(X,T); hop=26*math.sin(math.pi*min(1,(T-17.3)/.15)) if t==17.3 else 0
        b=1+.006*math.sin(T*9.5)   # it breathes fast
        for a in BOB:
            if a<=T<a+.24: b*=1-.10*math.sin(math.pi*(T-a)/.24)
        u=T-t
        if u<.10: b*=.95+.05*u/.10      # a pose settles in three pictures
        if t==COME: b*=1-.13*math.exp(-u*7)
        if t==22.45: b*=1-.16*ease(u/.15)
        key(fr(T),w,"move",[round(q[0],1),round(q[1]+9-hop,1)]); key(fr(T),w,"scale",[1,round(b,3)]); key(fr(T),w,"turn",round(.5*ang(T)*1-(2.5 if d=="L" else 2.5)+.8*math.sin(T*1.1),2))
key(0,"air","fade",0,"step")
for t0,pts in ((COME,[(20,1015,-8,.7,1),(95,1085,-4,.95,1)]),(GONE,[(120,1080,0,.95,1),(25,1010,2,.75,1)])):
    a=t0-2*F if t0==COME else t0
    for j,(x,y,tu,f,_) in enumerate(pts):
        q=st(x,y); key(fr(a+j*F),"air","fade",f,"step"); key(fr(a+j*F),"air","move",[round(q[0]),round(q[1])],"step"); key(fr(a+j*F),"air","turn",tu+(60 if t0==COME else 60),"step")
    key(fr(a+2*F),"air","fade",0,"step")
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),round(min(TH),2),round(max(TH),2))
