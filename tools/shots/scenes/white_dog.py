"""It writes the scene `quiet-white-dog` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=27.0; F=1/30; U=2880/2760; GO=6.2; T=3.2; D=GO+T; CUT=8.8; BACK=20.4
s=Sc("whitedog","bg-quay-men",1887,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"; s.d["cast"]=[]
def st(x,y): return ((x-230)*U,(y-150)*U)
q=st(1215,1726); near={"at":[round(q[0]),round(q[1])],"zoom":2.12,"ease":"step"}; whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":CUT-.006,**near},{"t":BACK-.006,**whole}]
def cast(n,a,z,at=(0,0),sc=1):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
cast("place","white-dog-place",-60); [cast(f"b{k}",f"white-dog-breath-{k:02d}",1,st(900,1560)) for k in range(1,14)]; cast("ear","white-dog-ear",2,st(1166,1340)); cast("shade","white-dog-shade",3); cast("held","white-dog-leaf-held",4); cast("leaf","white-dog-leaf",5)
key(0,"leaf","fade",0,"step"); key(GO,"leaf","fade",0); key(GO+.9,"leaf","fade",1); key(0,"held","fade",1,"step"); key(GO+.9,"held","fade",0,"step")
# the breath: slow; held while it listens; then one long breath out
def breath(t):
    if t<D+.15: return .5-.5*math.cos(2*math.pi*(t+.2)/2.5)
    if t<15.3: return b0+(.42-b0)*ease((t-D-.15)/.4)
    if t<16.5: return .42+1.05*ease((t-15.3)/1.2)
    if t<18.6: return 1.47*(1-ease((t-16.5)/1.7))
    return .5-.5*math.cos(2*math.pi*(t-18.6)/2.9)
b0=.5-.5*math.cos(2*math.pi*(D+.35)/2.5)
seen=None
k0=max(0,min(13,round(8.8*breath(0))))
for k in range(1,14):
    if k!=k0: key(0,f"b{k}","fade",0,"step")
for i in range(int(L*30)+1):
    k=max(0,min(13,round(8.8*breath(i*F))))
    if k!=seen:
        t=max(0,round(i*F-.006,3))
        if seen: key(t,f"b{seen}","fade",0,"step")
        if k: key(t,f"b{k}","fade",1,"step")
        seen=k
# the ear: up at once when the leaf lands, a turn after the last stir of the leaf, then slowly down
for t,a in ((0,0),(2.9,0),(3.0,5),(3.13,-1),(3.3,0),(D+.10,0),(D+.20,15),(D+.27,19),(D+.42,16.5),(12.55,16.5),(12.65,21),(12.8,17),(14.3,17),(14.4,13),(14.5,16),(15.5,15),(17.2,1),(17.6,-1),(18.2,0),(22.9,0),(23.0,6),(23.15,-1),(23.35,0)):
    key(t,"ear","turn",a,"inout"); key(t,"ear","scale",[1,round(1+.006*max(0,a),3)],"inout")
# the leaf
C=(767,678); J=(757,588); r0=math.dist(C,J); a0=math.atan2(C[1]-J[1],C[0]-J[0])
W=[(0,767,682),(.4,752,770),(.95,872,985),(1.45,962,1175),(1.9,888,1420),(2.35,905,1660),(2.75,1040,1885),(3.05,1160,2050),(3.2,1205,2118)]
P=[(0,0,1,1),(.4,14,.9,.95),(.95,-38,.55,1),(1.45,-62,.8,.9),(1.9,-30,.5,1),(2.35,-84,.8,.95),(2.75,-58,.45,1),(3.05,-76,.55,1),(3.2,-80,.42,1)]
def cr(P,t,c):
    if t<=P[0][0]: return P[0][c]
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]
        if t<=b[0]:
            p=P[max(0,i-1)]; q=P[min(len(P)-1,i+2)]; h=b[0]-a[0]; u=(t-a[0])/h
            ma=(b[c]-p[c])/(b[0]-p[0])*h if i else 0; mb=(q[c]-a[c])/(q[0]-a[0])*h
            return (2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*ma+(-2*u**3+3*u*u)*b[c]+(u**3-u*u)*mb
    return P[-1][c]
def leaf(t,x,y,turn,sx,sy,e="linear"): p=st(x,y); [(key(t,w,"move",[round(p[0],1),round(p[1],1)],e),key(t,w,"turn",round(turn,2),e),key(t,w,"scale",[round(sx,3),round(sy,3)],e)) for w in (("held","leaf") if t<GO+1 else ("leaf",))]
def air(t): return .25+.9*ease((t-3.6)/.8)*(1-ease((t-5.0)/.7))+1.5*ease((t-5.5)/.6)
i=0
while i*F<GO:
    t=i*F; tr=air(t)*(2.6*math.sin(t*4.3)+1.6*math.sin(t*7.1+1))
    if i%2==0 or t>5.4: q=a0+math.radians(tr); leaf(round(t,3),J[0]+r0*math.cos(q),J[1]+r0*math.sin(q),tr,1,1)
    i+=1
q=a0+math.radians(tr); ox,oy=J[0]+r0*math.cos(q)-767,J[1]+r0*math.sin(q)-682
for j in range(int(T*30)+1):
    u=j*F; w=max(0,1-u/.4); x,y=cr(W,u,1)+ox*w,cr(W,u,2)+oy*w; assert x+110<1380,(u,x); leaf(round(GO+u,3),x,y,cr(P,u,1)+tr*w,cr(P,u,2),cr(P,u,3))
X,Y=1205,2118
for t,dx,dy,tu,sy in ((D+.09,7,3,-76,.36),(D+.22,11,4,-79,.46),(D+.4,12,4,-78,.40),(12.3,12,4,-78,.40),(12.5,15,4,-73,.52),(12.75,24,7,-65,.37),(13.0,27,8,-67,.44),(13.3,27,8,-66.5,.40)): leaf(round(t,3),X+dx,Y+dy,tu,sy,1,"inout")
def shade(t,dx,dy,f,sc): p=st(X+dx+4,Y+dy+16); key(t,"shade","move",[round(p[0],1),round(p[1],1)],"inout"); key(t,"shade","fade",f,"inout"); key(t,"shade","scale",sc,"inout")
shade(0,-60,30,0,1.4); shade(D-.45,-60,30,0,1.4); shade(D-.1,-12,6,.55,1.15); shade(D+.05,0,0,1,1); shade(D+.4,12,4,1,1); shade(12.3,12,4,1,1); shade(12.75,24,7,.9,1.05); shade(13.3,27,8,1,1)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
