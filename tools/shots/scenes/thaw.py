"""It writes the scene `quiet-thaw` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=25.0; F=1/30; U=1.44; r=random.Random(1923); GO=12.6
s=Sc("thaw","bg-quay-men",1923,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1887,748],"zoom":1.45,"ease":"step"}]
def st(x,y): return ((x-340)*U,(y-900)*U)
PANE=[[round(v,1) for v in st(*q)] for q in [(1649,880),(1904,880),(1904,1590),(1649,1590)]]
def cast(n,a,z,at=(0,0),sc=1,inside=None):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; m={"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z}
    if inside: m["inside"]={"points":inside}
    s.d["cast"].append(m)
def key(t,who,ch,v,e="linear"): s.put(max(0,t),who,None,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
fr=lambda t:round(round(t/F)*F-.006,3)
B=st(2345,1700); BS=st(2283,1771)
cast("place","thaw-place",-60); cast("shade","thaw-shade",1,BS,inside=PANE); cast("shadesnow","thaw-shade-snow",2,BS,inside=PANE); cast("twig","thaw-twig",5,B)
for k in range(1,7): cast(f"snow{k}",f"thaw-snow-{k}",6,B)
# the drops: (it lets go at, where on the twig, how far down it is seen)
DROPS=[(4.6,1838,1232,1546),(8.9,1772,1170,1550),(12.3667,1806,1206,1548)]
# the twig: a spring. Free of its snow its rest is higher
n=240; hz=2.05; w0=2*math.pi*hz; th=v=0.; TH=[]
for i in range(int(L*n)+1):
    t=i/n; free=ease((t-GO)/.07); rest=3.3*free; damp=.62+.10*free
    air=.10*math.sin(t*.83)+.07*math.sin(t*1.57+1)
    for a,*_ in DROPS:
        if abs(t-a)<.5/n: v+=1.9
    v+=(-(w0**2)*(th-rest-air)-2*damp*v)/n; th+=v/n; TH.append(th)
def ang(t): return TH[max(0,min(len(TH)-1,round(t*n)))]
for i in range(int(L/F)+1):
    a=round(ang(i*F),2)
    for w in ("twig","shade")+(("shadesnow",)+tuple(f"snow{k}" for k in range(1,7)) if i*F<=GO else ()): key(fr(i*F),w,"turn",a)
def rot(p,t):
    a=math.radians(ang(t)); q=st(*p); dx,dy=q[0]-B[0],q[1]-B[1]; return B[0]+dx*math.cos(a)-dy*math.sin(a),B[1]+dx*math.sin(a)+dy*math.cos(a)
for j,(t0,x,y,end) in enumerate(DROPS):
    w=f"drop{j}"; cast(w,"thaw-drop",7,(0,0),1); key(0,w,"turn",90,"step"); key(0,w,"fade",0,"step"); g=t0-2.6
    key(fr(g),w,"fade",0); key(fr(g+1.2),w,"fade",.8); m=int(2.6/F)
    for i in range(0,m+1,2):
        t=g+i*F
        if t>t0+F*.4: break
        q=rot((x,y),t); k=.18+.34*ease((t-g)/2.6); key(fr(t),w,"move",[round(q[0],1),round(q[1]+5*k/.52-6,1)]); key(fr(t),w,"scale",[round(k*(1+.35*ease((t-t0+.5)/.5)),3),round(k,3)])
    q=rot((x,y),t0); y0=q[1]-1; ye=st(0,end)[1]; i=1
    while True:
        u=i*F; yy=y0+.5*3600*u*u
        if yy>=ye: break
        key(fr(t0+u),w,"move",[round(q[0],1),round(yy,1)],"step"); key(fr(t0+u),w,"scale",[1.15,.46],"step"); i+=1
    key(fr(t0+i*F),w,"fade",0,"step")
# the snow lets go, from its middle to both ends, within three pictures
C=[1735,1790,1838,1884,1925,1975]
for k in range(1,7):
    t0=GO+[2,1,0,0,1,2][k-1]*F; w=f"snow{k}"; a0=ang(t0); vx,vy,tu=r.uniform(-55,10),r.uniform(-150,-60),r.uniform(-9,9)
    T=.72; key(fr(t0),w,"fade",1); key(fr(t0+.22),w,"fade",.95); key(fr(t0+T),w,"fade",0)
    # it turns round its own middle: the figure's joint is far away
    cx,cy=st(C[k-1],[1125,1175,1212,1258,1292,1338][k-1])
    for i in range(1,int(T/F)+1):
        u=i*F; a=a0+tu*u; ra=math.radians(a); dx,dy=cx-B[0],cy-B[1]; mx=vx*u; my=vy*u+.5*2700*u*u; ra0=math.radians(a0)
        px=B[0]+dx*math.cos(ra0)-dy*math.sin(ra0)+mx; py=B[1]+dx*math.sin(ra0)+dy*math.cos(ra0)+my
        key(fr(t0+u),w,"turn",round(a,2)); key(fr(t0+u),w,"move",[round(px-B[0]-(dx*math.cos(ra)-dy*math.sin(ra)),1),round(py-B[1]-(dx*math.sin(ra)+dy*math.cos(ra)),1)])
    key(0,w,"move",[0,0]); key(fr(t0),w,"move",[0,0])
key(0,"shade","fade",0,"step"); key(fr(GO+F),"shade","fade",1,"step"); key(fr(GO+F),"shadesnow","fade",0,"step")
# the dust: it falls fast at first, then the air holds it
for j in range(22):
    w=f"dust{j}"; f=(j+.5)/22; x=1722+f*235; y=1110+(x-1722)*.92+r.uniform(-10,35); a="thaw-dust-%d"%(1+j%2); k=r.uniform(.42,.95)
    cast(w,a,8,(0,0),[k*(-1 if j%3==0 else 1),k]); t0=GO+r.uniform(.03,.30); v1=r.uniform(90,210); v0=r.uniform(200,700); q=st(x,y); ph=r.uniform(0,6); lean=r.uniform(-34,-6); life=r.uniform(3.6,7.2); top=r.uniform(.6,1)
    key(0,w,"fade",0,"step"); key(fr(t0),w,"fade",0); key(fr(t0+.14),w,"fade",round(top,2)); key(fr(t0+life*.55),w,"fade",round(top*.7,2)); key(fr(t0+life),w,"fade",0)
    sp=r.uniform(-14,14); i=0
    while i*.1<=life:
        u=i*.1; yy=q[1]+v1*u+v0*.45*(1-math.exp(-u/.45)); xx=q[0]+lean*u+16*math.sin(u*1.1+ph)-16*math.sin(ph); key(round(t0+u,3),w,"move",[round(xx,1),round(yy,1)]); i+=1
    key(fr(t0),w,"turn",round(ph*20,1)); key(fr(t0+life),w,"turn",round(ph*20+sp*life/2,1))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),[round(max(TH),2),round(min(TH),2)])
