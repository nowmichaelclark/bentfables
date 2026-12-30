"""It writes the scene `quiet-last-leaf` as a draft in `out/` (see README.md)."""
import sys,math,json,os,random;
from kit_sc import *
sys.path.insert(0,R+"tools/shots"); import last_leaf as LL, numpy as np
F=1/30; L=LL.LENGTH; NF=round(L*30); C=LL.CUTS; random.seed(5)
ST=LL.story(); BIG=[i for i in LL.chosen()]; FORK=LL.on_stage(LL.SPUR[0]); ROOT=LL.on_stage(LL.MAIN[1]); NODE=LL.on_stage(LL.NODE)
s=Sc("last-leaf","bg-quay-men",1,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=42"; s.d["cast"]=[]
def cam(t,x,y,z): return {"t":0 if t==0 else round(t-.006,3),"at":[round(min(max(x,1440/z),2880-1440/z)),round(min(max(y,1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[cam(0,1440,1080,1),cam(13,1000,1120,1.5),cam(26.0,1440,1080,1),cam(32.6,1230,1590,1.9),cam(37.6,1440,1080,1),cam(47.2,1150,615,4.8),cam(49.0,1190,950,1.75),cam(53,1440,1080,1),cam(60.4,1250,1330,1.65),cam(63.0,1180,1330,2.6),cam(69.9,1200,1500,2.3),cam(75.9,1250,1250,1.6),cam(79.4,1440,1080,1),cam(85.0,1330,600,2.5)]
sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
def cast(n,a,z,at,scale=1,pin=None):
    if pin is None: pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]
    s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0]),round(at[1])],"scale":scale,"pin":pin,"z":z})
def key(t,who,ch,v,e="step"): s.put(max(0,round(t,3)),who,None,ch,v); s.keys[-1]["ease"]=e
def T(i): return i*F-.006 if i else 0
# seasons
order=[("mist",0),("rain",C["rain"]),("mist2",C["storm"]),("frost",C["frost"]),("spring",C["spring"])]
for j,(n,t) in enumerate(order):
    f={"mist2":"rain"}.get(n,n); cast(n,f"last-leaf-{f}",-60+j,(0,0),2)
    if j: key(0,n,"fade",0); key(t-.006,n,"fade",1)
# twig and spur give; where the leaf hangs then
def rot(p,o,deg): a=math.radians(deg); d=p-o; return o+np.array([d[0]*math.cos(a)-d[1]*math.sin(a),d[0]*math.sin(a)+d[1]*math.cos(a)])
cast("twig","last-leaf-twig",-20,ROOT); cast("spur","last-leaf-spur",-19,FORK); cast("bud","last-leaf-bud",-18,NODE,.62); [cast(f"buds{k}",f"last-leaf-buds-{k:02d}",6,NODE,.62) for k in range(LL.BUDS)]
BUDK=[f"buds{k}" for k in range(LL.BUDS)]; OPEN=[C["spring"]]+[85.3+3.2*(k-.5)/(LL.BUDS-1) for k in range(1,LL.BUDS)]
for k,n in enumerate(BUDK):
    key(0,n,"fade",0); key(OPEN[k]-.006,n,"fade",1)
    if k+1<LL.BUDS: key(OPEN[k+1]-.006,n,"fade",0)
key(C["spring"]-.006,"bud","fade",0)
extra=[0.0]*NF
v=x=0.0
for i in range(NF):   # the spur springs up when our leaf has gone
    t=i*F
    for _ in range(20):
        goal=2.2 if t<LL.LETGO else -0.6
        if t>=C["spring"]: v+=(150*(goal-x)-3.4*v)*F/20; x+=v*F/20
        else: x=2.2 if t>C["spring"]-.05 else 0
    extra[i]=x
node=[]; old={}
def put(i,who,ch,v,tol):
    if who+ch in old and max(abs(a-b) for a,b in zip(np.atleast_1d(old[who+ch]),np.atleast_1d(v)))<tol: return
    old[who+ch]=v; key(T(i),who,ch,[round(float(a),1) for a in v] if np.ndim(v) else round(float(v),2))
for i in range(NF):
    f=ST[i]; m,p=f["main"],f["spur"]+extra[i]; fk=rot(FORK,ROOT,m); nd=rot(rot(NODE,FORK,p),FORK,0); nd=rot(nd,ROOT,m); node.append(nd)
    put(i,"twig","turn",m,.02); put(i,"spur","turn",m+p,.05); put(i,"spur","move",fk-FORK,.3)
    for b,a in [("bud",42)]*(i*F<C["spring"]+.1)+[(n,8) for k,n in enumerate(BUDK) if (k==0 or i*F>84.5) and i*F>C["spring"]-.1]: put(i,b,"move",nd-NODE,.3); put(i,b,"turn",a+m+p,.05)
for n in BUDK: key(0,n,"scale",[.86,.86])
# our leaf
have=[i for i in BIG if os.path.exists(R+f"assets/last-leaf-big-{i:04d}/last-leaf-big-{i:04d}.rig.json")]; gone=round(LL.LETGO*30)
def flutter(i):
    t=i*F; f=ST[i]; w=min(1,abs(f["wind"])); a=0 if w<.12 else 1.7*min(1,w*1.6)*(math.sin(2*math.pi*7.3*t)+.5*math.sin(2*math.pi*8.9*t+1))
    return a+1.5*f["stir"]*math.sin(2*math.pi*6.1*t)
def TURN(q): return -ST[q]["swing"]+flutter(q)+(5*sm((q*F-LL.CRACK)/.12) if q*F>LL.CRACK else 0)
under={}
for j,i in enumerate(have):
    end=min(gone,have[j+1] if j+1<len(have) else gone)
    for kind,k,z in (("lip",LL.SHOW,4),("stem",1/3,2)):
        a=f"last-leaf-{kind}-{i:04d}"
        if os.path.exists(R+f"assets/{a}"): n=f"{kind}{i}"; under.setdefault(i,[]).append(n); cast(n,a,z,NODE,k); key(0,n,"fade",0); key(T(i),n,"fade",1); key(T(end),n,"fade",0)
for k,a,b in ((1,LL.CRACK,LL.CRACK+.6),(2,LL.CRACK+.6,LL.LETGO)):
    n=f"fibre{k}"; cast(n,f"last-leaf-fibre-{k}",3,NODE,1/6); key(0,n,"fade",0); key(a,n,"fade",1); key(b,n,"fade",0)
    for q in range(int(a*30),int(b*30)+1): put(q,n,"move",node[q]-NODE,.3)
old={}
for j,i in enumerate(have):
    n=f"big{i}"; cast(n,f"last-leaf-big-{i:04d}",1,NODE,LL.SHOW); end=min(gone,have[j+1] if j+1<len(have) else gone)
    if i: key(0,n,"fade",0); key(T(i),n,"fade",1)
    key(T(end),n,"fade",0); old={}
    for q in range(i,end):
        thread=LL.tear(q*F)
        for u in under.get(i,()): put(q,u,"turn",TURN(q),.05); put(q,u,"move",node[q]-NODE+thread,.3)
        put(q,n,"turn",-ST[q]["swing"]+flutter(q)+(5*sm((q*F-LL.CRACK)/.12) if q*F>LL.CRACK else 0),.05); put(q,n,"move",node[q]-NODE+thread,.3)
# its fall: slow, turning, to and fro
P=-24; old={}; start=node[gone]+LL.tear(99); prev=None
for k in range(LL.FALLS): cast(f"fall{k}",f"last-leaf-fall-{k:02d}",1,NODE,LL.SHOW); key(0,f"fall{k}","fade",0)
for i in range(gone,round(85*30)):
    u=i*F-LL.LETGO; k=int(max(0,u-.25)*12*sm(u/1.2))%LL.FALLS; e=sm(u/.9)
    y=150*max(0,u-.05)**1.55+18*e*math.sin(2.6*u); xx=150*e*math.sin(1.55*u)+40*u; r=-16*e*math.sin(1.55*u+.9)
    n=f"fall{k}"
    if n!=prev:
        if prev: key(T(i),prev,"fade",0)
        key(T(i),n,"fade",1); prev=n
    key(T(i),n,"move",[round(start[0]-NODE[0]+xx,1),round(start[1]-NODE[1]+y,1)]); key(T(i),n,"turn",round(5*(1-e)+r,2))
if prev: key(85-.006,prev,"fade",0)
# ---- the small leaves. at = stage, scale, when it goes, None: slow fall
SM=1.45
def sw(t):  # swing of a small leaf in a gust that began .4 s before
    w=LL.small_blow(t); return 56*w
def stream(name,at,k,z,gusts,leave,wander,slow=False,down=False,seen_to=None,lean=0):
    made={}; prev=None
    def use(i,fig,mv,tr):
        nonlocal prev
        n=f"{name}-{fig}"
        if n not in made:
            made[n]=1; cast(n,"last-leaf-"+fig,z,at,SM*k)
            if i: key(0,n,"fade",0)
        if n!=prev:
            if prev: key(T(i),prev,"fade",0)
            key(T(i),n,"fade",1); prev=n
        key(T(i),n,"move",[round(float(mv[0]),1),round(float(mv[1]),1)]); key(T(i),n,"turn",round(float(tr),2))
    swing=vs=0.0; lastkey=None
    for i in range(0,round((seen_to or leave+3.2)*30)):
        t=i*F
        if t<leave:
            g=[(t-a,b) for a,b in gusts if 0<=t-a<3.1]; tt,amp=(g[-1] if g else (0,0)); w=LL.small_blow(tt)*amp if g else .05
            for _ in range(20): vs+=(30*(56*w-swing)-2.8*vs)*F/20; swing+=vs*F/20
            fig=f"small-{min(93,int(tt*30)//3*3 if amp>.6 else 0):02d}"
            fl=0 if w<.12 else 1.8*math.sin(2*math.pi*7.9*t+at[0])
            d=rot(np.array(at),ROOT,ST[i]["main"])-np.array(at); st=(fig,round(swing+fl,1))
            if st!=lastkey: use(i,fig,d,-(swing+fl)+lean); lastkey=st
        else:
            u=t-leave
            if slow:
                e=sm(u/.8); a=2.2*u; mv=(d[0]+130*e*math.sin(a)+15*u,d[1]+26*u+88*u**1.75-24*e*abs(math.sin(a))); tr=-(swing*(1-e))-26*e*math.cos(a)*sm(u/1.2)+lean*(1-e); k2=int(7.0*max(0,u-.3))%28
            elif down:
                e=sm(u/.5); mv=(d[0]+430*u+150*u*u+90*e*math.sin(2.7*u),d[1]+60*u+300*u*u-70*e*math.sin(2.7*u+.6)); tr=-swing*(1-e)+e*(-34*math.sin(2.7*u+.4)-25*u); k2=int(15*u)%28
            else:
                mv=(d[0]+wander*u+520*u*u,d[1]-60*u+190*u*u+60*math.sin(5*u)); tr=-swing-170*u; k2=int(26*u)%28
            if at[1]+mv[1]>2700 or at[0]+mv[0]>3500: break
            use(i,f"drop-{k2:02d}",mv,tr)
    if prev: key(T(i+1),prev,"fade",0)
G=[(1.55,.75),(5.05,1.0),(9.15,.7)]
def lag(d): return [(a+d,b) for a,b in G]
stream("a",(852,425),.8,2,lag(.0),2.75,300,down=True,lean=14)
stream("b",(152,1423),1.0,-3,lag(-.12),6.35,250)
stream("c",(517,962),.85,-3,lag(-.05),6.95,320,lean=-6)
stream("d",(880,196),.5,-4,lag(.04),10.25,340,lean=-24)
stream("n",(690,742),1.0,2,G+[(16.0,.5)],21.9,0,slow=True,lean=-3)
# ---- rain, the drop at the tip
for tag,num,t0,t1,box,wx,wy in (("r",120,C["rain"],32.6,(-100,2980,-350,2500),.34,.62),("q",120,32.6,37.6,(420,2060,700,2500),.30,.40),("p",120,37.6,C["storm"],(-100,2980,-350,2500),.34,.62)):
    for j in range(num):
        n=f"{tag}{j}"; near=random.random(); k=.55+.8*near; cast(n,"last-leaf-streak",(5 if near>.7 else -8),(0,0),[wx*k,wy*k]); key(0,n,"fade",0); d=(.62-.2*near)*(box[3]-box[2])/2850; t=t0-d*random.random()
        key(t0-.006,n,"fade",round((.24 if tag=="q" else .15)+.26*near*random.random(),2)); key(t1-.006,n,"fade",0)
        while t<t1:
            x=random.uniform(box[0],box[1]); key(max(t,0),n,"move",[round(x),box[2]]); key(t+d,n,"move",[round(x-60*(box[3]-box[2])/2850),box[3]],"linear"); t+=d+random.uniform(.02,.3)
from PIL import Image as _P
_tp={}
def tip(i):
    """where the lowest point of our leaf is on the stage, read from its picture"""
    b=max(j for j in have if j<=i)
    if b not in _tp:
        d=R+f"assets/last-leaf-big-{b:04d}/"; m=np.asarray(_P.open(d+"parts/body.png").convert("LA"))[...,1]>110; pin=json.load(open(d+f"last-leaf-big-{b:04d}.rig.json"))["parts"][0]["pin"]
        y=np.nonzero(m.any(1))[0][-1]; x=np.nonzero(m[y])[0].mean(); _tp[b]=np.array([x-pin[0],y-pin[1]])*LL.SHOW
    late=i*F>LL.CRACK; g=-ST[i]["swing"]+flutter(i)+(5 if late else 0)
    return node[i]+LL.tear(i*F)+rot(_tp[b],np.zeros(2),g)
def drops(tag,t0,t1,big):
    cast(tag,"last-leaf-hang",5,(0,0),.30*big); key(0,tag,"fade",0); key(t0,tag,"fade",0,"step"); key(t0+.4,tag,"fade",1,"linear")
    for i in range(round(t0*30),round(t1*30)+1,2):
        k=.12+.88*sm((i*F-t0)/(t1-t0))**1.2; q=tip(i); key(T(i),tag,"move",[round(q[0],1),round(q[1]-14,1)],"linear"); key(T(i),tag,"scale",[round(k,3)]*2,"linear")
    q=tip(round(t1*30)-1)
    for j in range(1,14): u=j/30; key(t1+u,tag,"move",[round(q[0],1),round(q[1]+40*u+3600*u*u,1)],"linear")
    key(t1+.45,tag,"fade",0)
drops("drop1",30.6,LL.DROP,1.0); drops("drop2",59.05,60.1,.6); drops("drop3",60.45,61.7,.7)
# ---- snow in the frost
for j,(n,sp,z) in enumerate((("snowfall-far-1",90,-10),("snowfall-mid-1",150,-9),("snowfall-near-1",230,6))):
    for q in (0,1):
        m=f"{n}-{q}"; cast(m,n,z,(1440,1080),1.55,[0,0]); key(0,m,"fade",0); key(C["frost"]-.006,m,"fade",.8); key(C["spring"]-.006,m,"fade",0)
        key(C["frost"]-.01,m,"move",[0,-q*2600-200]); key(C["spring"],m,"move",[-60*(j+1),-q*2600-200+sp*8],"linear")
# the ladybird: something stirs under the rolled edge, looks out of the slit, climbs over the other roll, walks down it, flies
_lp={}
def slit(i):
    """for each stage row under the pin (leaf not turned): right edge of the left roll, left edge of the right roll, left outline"""
    b=max(j for j in have if j<=i)
    if b not in _lp:
        k=.25; global SH3
        if "SH3" not in globals(): SH3=LL.Sheet("beechleaf",size=k,over=2)
        _,m,rr,ll=SH3.draw(canvas=(1900,1900),pin=(950,700),lips=True,**ST[b]["pose"]); f=LL.SIZE*LL.SHOW/k; out=[]
        for y in range(m.shape[0]):
            a=np.nonzero(m[y]>.5)[0]
            if len(a)<4 or y<=700*k+30: continue
            p=np.nonzero(rr[y]>.5)[0]; q=np.nonzero(ll[y]>.5)[0]
            out.append(((y-700*k)*f,((q[-1] if len(q) else a[0])-950*k)*f,((p[0] if len(p) else a[-1])-950*k)*f,(a[0]-950*k)*f))
        _lp[b]=np.array(out)
    return _lp[b]
def at(i,y):
    q=slit(i); return [float(np.interp(y,q[:,0],np.convolve(np.pad(q[:,c],6,"edge"),np.ones(13)/13,"valid"))) for c in (1,2,3)]
def ease(t,a,d): return sm((t-a)/d)
K=140/285; Y0=(LL.STEM+LL.GUEST[0])*LL.SIZE*LL.SHOW-20; YB=slit(74*30)[-1,0]-165
for k in range(8): cast(f"peek{k}",f"last-leaf-peek-{k}",3,(0,0),K); key(0,f"peek{k}","fade",0)
for k in range(8): cast(f"walk{k}",f"last-leaf-walk-{k}",3,(0,0),K); key(0,f"walk{k}","fade",0)
cast("shade","last-leaf-walk-shade",2,(0,0),.90); key(0,"shade","fade",0)
A,E_=62.95,LL.FLIES; prev=None; st=None; leg=0.; lastq=None; TRACE=[]
for i in range(round(A*30),round(E_*30)):
    t=i*F
    peek=.36*ease(t,63.7,.35)-.22*ease(t,64.5,.4)+.30*ease(t,65.3,.4)-.24*ease(t,66.0,.3)+.44*ease(t,66.6,.6)   # something stirs twice; then head and two feet are in the slit, and it waits
    over=ease(t,68.0,1.7); down=.33*ease(t,69.9,.95)+.37*ease(t,71.1,1.0)+.30*ease(t,72.4,.8); round_=ease(t,73.3,.8)
    y=Y0+30*peek+85*over; y=y+(YB-y)*down; L_,R_,O_=at(i,y); slitx=(L_+R_)/2
    hid=R_+95; lipx=O_+max((min(L_,R_)-O_)*.52,62+48*down)
    x=hid+(slitx+6-hid)*min(1,peek+.4*over); x=x+(lipx-x)*over
    head=-100-14*over-66*down+7*math.sin(1.9*t)*(1-down)*peek-125*round_
    want=np.array([x,y,head]); st=want if st is None else st+.4*(want-st)
    v=0 if lastq is None else math.hypot(*(st[:2]-lastq[:2]))+.35*abs(st[2]-lastq[2]); lastq=st.copy(); leg+=v/62
    g=TURN(i); p=node[i]+LL.tear(t)+rot(st[:2],np.zeros(2),g); n=f"{'peek' if t<68.1 else 'walk'}{int(leg*8)%8}"
    if n!=prev:
        if prev: key(T(i),prev,"fade",0)
        key(T(i),n,"fade",1); prev=n
    key(T(i),n,"move",[round(float(p[0]),1),round(float(p[1]),1)]); key(T(i),n,"turn",round(float(st[2]+g),2))
    key(T(i),"shade","fade",round(sm((t-68)/.8),2)) if 68<=t<69 else None
    key(T(i),"shade","move",[round(float(p[0])+13,1),round(float(p[1])+15-11*down,1)]); key(T(i),"shade","turn",round(float(st[2]+g),2))
key(E_-.006,prev,"fade",0); key(E_-.006,"shade","fade",0)
for k in (1,2): cast(f"wing{k}",f"last-leaf-lady-fly-{k}",7,(0,0),.6); key(0,f"wing{k}","fade",0)
prev=None; last=p; t0=float(st[2]+g)%360
for i in range(round(E_*30),round((E_+2.6)*30)):
    u=i*F-E_; k=1+(i%2); n=f"wing{k}"; f=max(0,u-.45)   # opens its wings on the leaf, then up and away over it
    mv=last+np.array([150*f+430*f**2+18*math.sin(5*f),-250*f-420*f*f]); tr=t0+(50-t0)*sm(f/.6)-4*math.sin(7*f); op=.42+.58*sm(u/.22); b=1+.22*min(f,1)
    if mv[0]>3400 or mv[1]<-300: break
    if prev: key(T(i),prev,"fade",0)
    key(T(i),n,"fade",1); prev=n
    key(T(i),n,"move",[round(float(mv[0]),1),round(float(mv[1]),1)]); key(T(i),n,"turn",round(tr,2)); key(T(i),n,"scale",[round(b*op*(1-.12*(i%4>1)),3),round(b,3)])
key(T(i),prev,"fade",0)
s.save(); print(len(have),len(s.d["cast"]),len(s.d["keys"]),"tip 72 s",tip(72*30),"tip rain",tip(36*30))
