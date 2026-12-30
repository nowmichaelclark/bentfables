"""It writes the scene `quiet-china-cat` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
F=1/30; Y=1481; L=57.0; random.seed(1844)
s=Sc("china-cat","bg-quay-men",1844,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
def cam(t,x,y,z): return {"t":0 if t==0 else round(t-.006,3),"at":[round(min(max(x,1440/z),2880-1440/z)),round(min(max(y,1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[cam(0,1200,1290,1.5),cam(7.4,430,1230,3.4),cam(9.8,2150,1290,2.3),cam(16.6,430,1230,3.4),cam(18.6,1950,1370,2.6),cam(22.3,1330,1290,1.5),
 cam(25.8,1240,1290,2.3),cam(32.6,960,1290,1.8),cam(36.8,900,1290,2.4),cam(39.0,1200,1290,1.5),cam(50.2,1080,1330,3.2)]
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def cast(n,a,z,at,pin=None,scale=1):
    if pin is None: pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]
    s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":list(at),"scale":scale,"pin":pin,"z":z})
def key(t,who,ch,v,e="step",part=None): s.put(max(0,round(t,3)),who,part,ch,v); s.keys[-1]["ease"]=e
cast("shelves","china-shelves",-60,(0,0),[0,0]); cast("patch","china-cat-patch",-59,(945,1345)); cast("china","china-pieces",0,(0,0),[0,0])
for p in("cup_5","saucer_5"): key(0,"china","move",[-4000,0],"step",p)
cast("saucer","china-cat-saucer",1,(1050,1483)); cast("cup","china-cat-cup",2,(1031,1427))
# ---- the cat: for each frame where it is, which picture of the stride, and which body
NF=int(L*30)+1; cat=[None]*NF
def fr(t): return round(t*30)
def hold(a,b,x,idx,body=None):
    for i in range(fr(a),min(NF,fr(b))): cat[i]=(x,idx,body(i*F) if callable(body) else body)
def walk(a,x0,idx0,n,slow=0,step=1):
    """n pictures from x0; the last ones slower when it is going to stop. Gives the time when it stands."""
    f=fr(a); k=0
    while k<n:
        left=n-k; hold_=1 if left>26 or not slow else 2 if left>7 else 3
        for _ in range(hold_):
            if f<NF: cat[f]=(x0-9*k,(idx0+k)%60,None)
            f+=1
        k+=step if left>6 else 1
    return f*F
a=walk(10.2,2084+9*84,(30-84)%60,84,1)
hold(a,18.6,2084,30,lambda t: (lambda k: f"up-{k}" if k else None)(round(5*sm((t-14.3)/.5)))); print("sees the moth",round(a,2))
hold(18.6,19.0,2084,30); a=walk(19.0,2084,30,60,1); hold(a,22.6,1544,30); print("paw lifted",round(a,2))
a=walk(22.6,1544,30,60,1); print("at the cup",round(a,2))
def atcup(t):
    k=round(12*(sm((t-27.4)/1.6)-sm((t-34.15)/.3)))
    if k: return f"nose-{k:02d}"
    e=round(4*(sm((t-26.25)/.2)-sm((t-26.95)/.35))); return f"ear-{e}" if e else None
hold(a,34.5,1004,30,atcup)
a=walk(34.5,1004,30,42,0,2); print("quick step ends",round(a,2)); STEP=a
def after(t):
    k=min(3,round((t-STEP)*30/1.4)) if t<STEP+.42 else 3+round(7*sm((t-STEP-.42)/.65)); return f"low-{k}" if k>0 else None
hold(a,36.8,626,12,after); LOOK=(36.8,39.0); hold(39.0,39.7,626,12); a=walk(39.7,626,12,170); print("gone",round(a,2))
def emit(z,f,make):
    names={}; seen=None; pos={}
    for i in range(NF):
        c=f(cat[i]) if cat[i] else None
        n=c[0] if c else None
        if n and n not in names: names[n]=i; cast(n,make(n),z,(0,Y))
        if n!=seen:
            if seen: key(i*F-.006,seen,"fade",0)
            if n:
                if names[n]==i and i>0: key(0,n,"fade",0)
                key(i*F-.006,n,"fade",1)
            seen=n
        if n and pos.get(n)!=c[1]: key(i*F-.006,n,"move",[c[1],0]); pos[n]=c[1]
GATHER={fr(STEP+.5)+2*j+q:j+1 for j in range(9) for q in (0,1)}
for i in range(fr(STEP+.5)+18,fr(36.8)): GATHER[i]=9
for i in range(NF): cat[i]=cat[i]+(i,) if cat[i] else None
emit(-13,lambda c:(f"gather-{GATHER[c[3]]}" if c[3] in GATHER else f"far-{c[1]:02d}",c[0]),lambda n:"china-cat-"+n)
emit(-12,lambda c:(c[2] or f"body-{c[1]//3:02d}",c[0]),lambda n:"china-cat-"+n)
emit(-11,lambda c:(f"near-{c[1]:02d}",c[0]),lambda n:"china-cat-"+n)
seen=None
for k in range(1,4): cast(f"look{k}",f"china-cat-look-{k}",-12,(700,Y)); key(0,f"look{k}","fade",0)
for i in range(fr(LOOK[0]),fr(LOOK[1])+1):
    k=None if i>=fr(LOOK[1]) else 1+round(2*sm((i*F-LOOK[0]-.15)/.5))
    if k!=seen:
        if seen is not None: key(i*F-.006,f"look{seen}","fade",0)
        if k is not None: key(i*F-.006,f"look{k}","fade",1)
        seen=k
def breaths(where,n,x,a,b,per=3.1):
    seen=None
    for k in range(1,n+1): cast(f"br-{where}{k}",f"china-cat-breath-{where}-{k}",-11,(x,Y)); key(0,f"br-{where}{k}","fade",0)
    for i in range(fr(a),fr(b)+1):
        u=((i*F-a)/per)%1; k=round(n*(sm(u/.42) if u<.42 else 1-sm((u-.46)/.42))) if i<fr(b) else 0; k=k or None
        if k!=seen:
            if seen: key(i*F-.006,f"br-{where}{seen}","fade",0)
            if k: key(i*F-.006,f"br-{where}{k}","fade",1)
            seen=k
breaths("cup",4,1004,25.9,34.1); breaths("after",4,626,35.75,36.8,1.05); breaths("look",3,700,37.45,39.0,1.55)
# ---- the cup and its saucer
def rattle(who,a,b,big,grow=False,hz=9.5):
    key(a-.034,who,"turn",0,"linear"); n=round((b-a)*30)
    for i in range(n):
        u=i/n; e=(u**1.3*(1-sm((u-.93)/.07))) if grow else math.sin(math.pi*u)**.6
        key(a+i/30,who,"turn",round(big*e*math.sin(2*math.pi*hz*i/30+1)*(1+.4*math.sin(i*1.7)),2),"linear")
    key(b,who,"turn",0,"linear")
key(0,"cup","turn",0,"linear"); key(0,"saucer","turn",0,"linear")
rattle("cup",2.9,4.5,1.5); rattle("cup",22.7,25.7,1.4,True); rattle("cup",25.8,28.7,1.8)
C=34.8; key(C-.034,"cup","turn",0,"linear"); key(C-.034,"cup","move",[0,0],"linear"); key(C-.034,"cup","scale",[1,1],"linear")
for i in range(0,30):
    t=i/30
    if t<.24: u=sm(t/.24); x,y,q,k=-40*u,5*u,-17*u,1+.02*u
    else: v=t-.24; x,y,q,k=-40-150*v,5+60*v+3300*v*v,-17-95*v,1.02+.22*v
    key(C+t,"cup","move",[round(x,1),round(y,1)],"linear"); key(C+t,"cup","turn",round(q,1),"linear"); key(C+t,"cup","scale",[round(k,3)]*2,"linear")
key(C+1.0,"cup","fade",0)
key(C+.1,"saucer","turn",0,"linear")
for i in range(1,58): key(C+.1+i/30,"saucer","turn",round(6.5*math.exp(-i/27)*math.sin(i*.62),2),"linear")
key(36.8-.006,"saucer","turn",0)
rattle("saucer",49.2,50.0,.7)
# ---- the moth
MS=.45
for k in range(7): cast(f"moth{k}",f"china-cat-moth-{k}",5,(0,0),None,MS); key(0,f"moth{k}","fade",0)
for k in(1,2,3): cast(f"fly{k}",f"china-cat-moth-fly-{k}",5,(0,0),None,MS); key(0,f"fly{k}","fade",0)
CUP,BEAK,SAUC=(1052,1297),(318,1243),(1050,1413)
paths=[[(.2,150,960),(.9,520,1120),(1.6,800,1080),(2.3,960,1190),(2.9,*CUP)],[(4.15,*CUP),(4.5,960,1170),(5.1,740,1090),(5.8,470,1140),(6.4,*BEAK)],
 [(33.1,*BEAK),(33.5,560,1130),(33.95,850,1200),(34.25,960,1235),(34.6,800,1150),(35.05,540,1118),(35.6,110,1125)],[(46.4,190,640),(47.2,560,900),(47.9,900,1090),(48.5,1160,1210),(49.2,*SAUC)]]
def at(P,t):
    i=max(j for j,p in enumerate(P[:-1]) if p[0]<=t); a,b=P[i],P[i+1]; u=(t-a[0])/(b[0]-a[0]); h=b[0]-a[0]
    def m(j,c): return 0 if j in(0,len(P)-1) else (P[j+1][c]-P[j-1][c])/(P[j+1][0]-P[j-1][0])
    e=math.sin(math.pi*min(1,(t-P[0][0])/(P[-1][0]-P[0][0]))); w=(9*e*math.sin(t*21),15*e*math.sin(t*16+1))
    return [(1+2*u)*(1-u)**2*a[c]+u*(1-u)**2*h*m(i,c)+u*u*(3-2*u)*b[c]+u*u*(u-1)*h*m(i+1,c)+w[c-1] for c in(1,2)]
def openw(t):
    o=0
    for a,up,hold_,dn in((8.0,.35,.3,.45),(17.2,.25,.15,.4),(51.6,.9,.7,1.0)): o=max(o,sm((t-a)/up)*(1-sm((t-a-up-hold_)/dn)))
    for a in(3.3,6.7,49.6): o=max(o,.5*sm((t-a)/.15)*(1-sm((t-a-.15)/.3)))
    return round(6*o)
def moth(i):
    t=i*F
    for P in paths:
        if P[0][0]<=t<P[-1][0]:
            x,y=at(P,t); x2,_=at(P,min(P[-1][0]-.001,t+.1)); left=x2<x-1; return (f"fly{(1,2,3,2)[i%4]}",round(x,1),round(y-8,1),left)
    if 2.9<=t<4.15: return (f"moth{openw(t)}",*CUP,False)
    if 6.4<=t<33.1: return (f"moth{openw(t)}",*BEAK,False)
    if t>=49.2: return (f"moth{openw(t)}",*SAUC,False)
seen=None; pos={}
for i in range(NF):
    c=moth(i); n=c[0] if c else None
    if n!=seen:
        if seen: key(i*F-.006,seen,"fade",0)
        if n: key(i*F-.006,n,"fade",1)
        seen=n
    if n and pos.get(n)!=c[1:]:
        key(i*F-.006,n,"move",[c[1],c[2]]); key(i*F-.006,n,"scale",[-1 if c[3] else 1,1]); pos[n]=c[1:]
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
