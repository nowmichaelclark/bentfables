"""It writes the scene `quiet-icy-night` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=56; r=random.Random(8)
s=Sc("icy","bg-quay-men",331,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=42"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z,sc=1): s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[0,0],"scale":sc,"pin":json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"],"z":z})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
cast("place","icy-place",-60); cast("soft","icy-soft",-50); cast("smooth","icy-smooth",-49); cast("glow","icy-glow",-20,4)
# the trail: first half filled, then gone. So slow that nobody sees it go
for t,v in((0,0),(9,0),(29,1),(L,1)): key(t,"soft","fade",v)
for t,v in((0,0),(23,0),(44,1),(L,1)): key(t,"smooth","fade",v)
for t,v in((0,0),(8,0),(22,.8),(36,.9),(50,.35),(L,.3)): key(t,"glow","fade",v,"inout")
# snow: streams of sheets, one after the other. (kind, scale of the sheet, pixels a second down, z, from, to, how many streams)
SW,SH=1900,700
def stream(kind,k,v,z,t0,t1,every,fade=None):
    """sheets start above the picture at t0, t0+every ... They fall with a slant to the left, as in the photo"""
    i=0; t=t0
    while t<t1:
        n=f"{kind}{z}-{i}"; h=SH*k; sl=.30+.05*r.uniform(-1,1); y0=-h-60; dur=(2160-y0)/v
        cast(n,f"icy-snow-{kind}-{1+(i%3)}",z,k); x0=r.uniform(-60,240)+ (0 if k*SW>3300 else 0); ph=r.uniform(0,6); vv=v*r.uniform(.94,1.06); dur=(2160+h+60)/vv
        a=max(0,t); b=min(L,t+dur)
        if a>0: s.put(0,n,None,"fade",0); s.keys[-1]["ease"]="step"
        key(max(0,a-.005) if a>0 else 0,n,"fade",1 if not fade else fade(a),"step")
        q=a
        while True:
            u=q-t; key(q,n,"move",[round(x0-sl*vv*u+sl*vv*dur*.42+16*k*math.sin(u*.8+ph),1),round(y0+vv*u+10*k*math.sin(u*1.1+ph),1)])
            if fade and q>a: key(q,n,"fade",round(fade(q),3) if q<b or b==L else 0)
            if q>=b: break
            q=min(b,q+.5)
        if b<L and not fade: key(b,n,"fade",0,"step")
        i+=1; t+=every
def bump(a,b,c,d,top): return lambda t: top*max(0,min(1,(t-a)/(b-a)))*max(0,min(1,(d-t)/(d-c)))
# far: small and slow. It is there all over the picture and grows out of nothing
for j,z in enumerate((-19,-18)): stream("far",2.05,125+20*j,z,-24+5*j,54,SH*2.05/(125+20*j),bump(8+3*j,20+3*j,42,54-3*j,.8))
# middle: comes from above. One thin sheet at first
stream("mid",2.05,215,-10,4.0,5,99); stream("mid",2.05,205,-9,10,42,SH*2.05/205); stream("mid",2.05,235,-8,17,37,SH*2.05/235*1.3)
# near: few, large, soft
stream("near",2.05,330,5,13,38,SH*2.05/330*1.35)
# the last few flakes
stream("mid",2.05,190,-7,47.5,48,99)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
