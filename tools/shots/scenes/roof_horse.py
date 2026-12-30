"""It writes the scene `quiet-roof-horse` as a draft in `out/` (see README.md)."""
import sys,math,json,os,random;
from kit_sc import *
rnd=random.Random(9); F=1/30; L=94.2; END=93.6
s=Sc("roof","bg-quay-men",1,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=50"; s.d["cast"]=[]
def lim(x,y,z): return [round(min(max(x,1440/z),2880-1440/z)),round(min(max(y,1080/z),2160-1080/z))]
def cam(t,x,y,z,e="step"): return {"t":0 if t==0 else round(t-.006,3),"at":lim(x,y,z),"zoom":z,"ease":e}
s.d["camera"]=[cam(0,1440,1080,1),cam(8,1440,1080,2),cam(11,1330,1290,1.22),cam(25.6,1440,1080,2),cam(30.4,1440,1080,1),cam(37,1440,1080,1.1),cam(40.4,1560,1640,3.2),cam(42.3,1500,1050,1.25),cam(44.5,1440,1080,2),cam(45.2,1440,1080,1.1),cam(46.1,1440,1080,1),cam(55.6,1360,1000,1.2),cam(60.2,1330,610,1.8),cam(71.0,1440,1080,1),cam(73.4,1440,1080,2),cam(76.4,1500,1040,1.08),cam(81.0,1500,1040,1.08),cam(88.6,1570,1130,1.32,"inout")]
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def e(t,a,d): return sm((t-a)/d)
def bump(t,a,up,hold,down): return e(t,a,up)*(1-e(t,a+up+hold,down))
def rigpin(a): return json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]
def T(i): return round(i*F-.006,3) if i>0 else 0
old={}
def cast(n,a,z,at=(0,0),scale=1,pin=None,hide=True):
    a=a if a.startswith("last-") else "roofhorse-"+a
    s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(v,1) for v in at],"scale":scale,"pin":pin or rigpin(a),"z":z})
    if hide: s.put(0,n,None,"fade",0); s.keys[-1]["ease"]="step"
def put(i,who,part,ch,v,tol):
    k=(who,part,ch); vv=v if isinstance(v,(list,tuple)) else [v]
    if k in old and max(abs(a-b) for a,b in zip(old[k],vv))<tol: return
    old[k]=vv; s.put(T(i),who,part,ch,[round(float(a),3 if ch=="scale" else 1) for a in vv] if len(vv)>1 else round(float(vv[0]),2)); s.keys[-1]["ease"]="step"
def fade(t,who,v,ease="step"): s.put(round(max(0,t),3),who,None,"fade",v); s.keys[-1]["ease"]=ease
def show(n,a,b): fade(a-.006 if a else 0,n,1); fade(b-.006,n,0) if b<L else None
now={}
def only(slot,i,n):
    """of the pictures of one slot only this one is seen"""
    if now.get(slot)==n: return
    if now.get(slot): fade(T(i),now[slot],0)
    if n: fade(T(i),n,1)
    now[slot]=n
NEAR=((8,11),(25.6,30.4),(44.5,45.2),(73.4,76.4)); ROOF=46.1; MEAD=47.8
def isnear(t): return any(a-1e-6<=t<b-1e-6 for a,b in NEAR)
# ---- the wind: from where it blows (0 from the left, 180 from the right) and how strong
WIND=[(0,170,.10),(2.0,170,.12),(2.6,0,.9),(4.6,0,.75),(6.5,0,.45),(9,0,.35),(12.5,8,.5),(15,-6,.6),(17,26,.8),(18.4,-8,.9),(20.4,46,1.05),(21.6,4,.95),(23.2,40,1.0),(24.1,0,.9),(25.2,0,.5),(26.0,0,.03),(30.5,0,.0),(31.3,105,.34),(34,150,.36),(36.6,175,.6),(38,190,1.0)]
def wind(t):
    for (a,p,w),(b,q,v) in zip(WIND,WIND[1:]):
        if t<=b: u=sm((t-a)/(b-a)) if b>a else 1; return p+(q-p)*u, w+(v-w)*u
    return WIND[-1][1:]
th=168.0; om=0.0; TH=[]
for i in range(round(37*30)):
    for _ in range(20):
        t=i*F; p,w=wind(t); d=math.radians(p-th); grip=1.0+1.7*max(0,math.sin(math.radians(th*7)))**3+ (2.6 if abs(om)<4 else 0)   # iron on iron: small stops
        f=560*w*w*math.sin(d)+60*w*math.sin(9*t)
        om+=(f-om*(1.15*grip))*F/20; th+=om*F/20
    TH.append(th)
t0=TH[-1]
# the last beat: speed 0 to 1, and the waves that pass, counted
GO=81.6; GROW=8.0
def speed(t): return e(t,GO,GROW)
WV=[0.0]
for i in range(1,round(L*30)+2): t=i*F; WV.append(WV[-1]+(0 if t<GO else (.42+.68*speed(t))*F))
RUN=[0.0]
for i in range(1,round(L*30)+2): RUN.append(RUN[-1]+speed(i*F)*F)
def at(a,t): return a[min(len(a)-1,max(0,round(t*30)))]
def gal(t): return 2*math.pi*at(WV,t)
def swing(t):
    # slowly up in front, a little faster down; one stiff piece
    g=gal(t); one=1.5*(bump(t,77.7,.5,.1,.9)+1.2*bump(t,80.5,.5,.1,.8)); return one+2.7*(.35+.65*speed(t))*e(t,GO,2)*math.sin(g-.6+.42*math.sin(g-.6))
def theta(t):
    if t<37: return TH[min(len(TH)-1,round(t*30))]
    if t<46.2: u=t-37; return t0+18*u+15.5*max(0,u-.6)**2.05
    j=13*math.exp(-1.5*(t-64.6))*math.sin(5.2*(t-64.6)) if t>64.6 else 0; j+=9*math.exp(-1.6*(t-66.9))*math.sin(5.0*(t-66.9)) if t>66.9 else 0
    k=e(t,73,5); return 372+(14-14*k)-12+4*math.sin(.8*t)*(1-k)+j+k*1.6*math.sin(2*math.pi*.31*t)
def strain(t): return 0 if t>=46.1 else min(1,wind(t)[1]) if t<37 else min(1.6,.8+.12*(t-37))
def lean(t):
    """how far the rod hangs to the right, in degrees"""
    if t<37: w=wind(t)[1]; return .35*w*math.sin(23*t)+.5*w*w
    if t<46.2: return 1.6*math.sin(17*t)*min(1,(t-37)/3)+30*max(0,(t-41.2)/4.9)**2.2+3*bump(t,42.9,.1,.1,.3)+5*bump(t,44.3,.1,.2,.4)
    k=e(t,76.4,1.2); q=e(t,81,6); return 8.5-1.5*k-6*q+.8*math.sin(1.7*t)*(1-q)+swing(t)+(1.6*math.exp(-1.3*(t-64.6))*math.sin(6*(t-64.6)) if t>64.6 else 0)
# ---- places
cast("land","land",-20,pin=[0,0],hide=False); fade(0,"land",1); fade(37-.006,"land",0); cast("storm","storm",-20,pin=[0,0],scale=2); show("storm",37,46.1)
cast("far","far",-19,pin=[0,0],scale=2); show("far",8,11); show("far",25.6,30.4)
cast("ridge","ridge",3,(1440,1795)); show("ridge",0,46.1); cast("rod","rod",2,(1560,1790),1,[30-0,0]); cast("collar","collar",4,(1560,1802))
for a,b in ((0,8),(11,25.6),(30.4,44.5),(45.2,46.1)): show("rod",a,b) ; show("collar",a,b)
cast("rod2","rod",2,(1500,1090),[1,.60],[30-0,0]); cast("earth","earth",1,(1500,1604)); cast("tuft","tuft",8,(1500,1604))
ROD=85.55
for a,b in ((47.8,60.2),(60.2,73.4),(76.4,ROD)): show("rod2",a,b); show("earth",a,b); show("tuft",a,b)
for k in range(72): cast(f"v{k}",f"turn-{k:02d}",5)
for k in range(9): cast(f"h{k}",f"head-{k}",6)
for k in range(21):
    for q in range(4): cast(f"p{k}-{q}",f"rope-{k:02d}-{q}",6)
rodpin=rigpin("roofhorse-rod")
def horse(i,t,foot,up,sc):
    ln=math.radians(lean(t)); b=(foot[0]+up*math.sin(ln),foot[1]-up*math.cos(ln)-(20*speed(t)*math.sin(gal(t)+.9) if t>GO else 0)); a=theta(t); k=round(a/5)%72; ck=math.cos(math.radians(5*k)); c=math.cos(math.radians(a)); r=1 if abs(ck)<.12 else max(.85,min(1.15,abs(c/ck)))
    only("vane",i,f"v{k}"); put(i,f"v{k}",None,"move",b,.25); put(i,f"v{k}",None,"scale",(sc*r,sc),.0015); put(i,f"v{k}",None,"turn",math.degrees(ln),.06); return b,ln
rope=0.0; rv=0.0
for i in range(round(L*30)):
    t=i*F
    p,w=wind(t) if t<37 else (0,1.0+.2*math.sin(5*t)); goal=w*math.cos(math.radians(p)); rv+=(30*(goal-rope)-4.5*rv)*F; rope+=rv*F
    if t<ROOF and not isnear(t):
        b,ln=horse(i,t,(1560,1792),762,1.0); put(i,"rod",None,"move",(b[0]-1560,b[1]-1790),.25); put(i,"rod",None,"turn",math.degrees(ln),.06)
        k=max(0,min(20,round(10+10*max(-1,min(1,rope))))); q=int(t*(1.1+9*abs(rope)))%4; n=f"p{k}-{q}"; only("rope",i,n); put(i,n,None,"move",(b[0]-math.sin(ln)*250,b[1]+math.cos(ln)*250),.3)
        only("head",i,None)
    elif isnear(t):
        only("vane",i,None); only("rope",i,None); live=t>73; dark=44<t<46; j=strain(t) if t<46.1 else .25
        lt=(1+int((t-74.0)*6.5)%8) if t>74.0 else 0; n=f"h{lt}"; only("head",i,n)
        sq=1-.035*(.5+.5*math.sin(.9*t)) if not (25.6<t<30.4) else 1-.20*e(t,27.6,2.8)
        put(i,n,None,"move",(1756+1.5*j*math.sin(47*t)+(6*math.sin(2*math.pi*1.24*t) if live else 0),1971+1.2*j*math.sin(39*t)+(7*math.sin(2*math.pi*1.24*t+1) if live else 0)),.25); put(i,n,None,"scale",(sq,1),.001); put(i,n,None,"turn",(.35*j*math.sin(31*t)+(1.0*math.sin(2*math.pi*1.24*t) if live else 0))+(0 if not dark else 14*(t-44.5)),.03)
    elif t<MEAD or t>END: only("vane",i,None); only("rope",i,None); only("head",i,None)
    else:
        only("head",i,None); only("rope",i,None); b,ln=horse(i,t,(1500,1610),515,1.15); put(i,"rod2",None,"move",(b[0]-1500,b[1]-1090),.25); put(i,"rod2",None,"turn",math.degrees(ln),.06)
# ---- the herd in the fields, and far in the meadow
HP=[(780-1000,1045-1040),(1590-1000,1080-1040)]
cast("field","field",-3,(0,1340)); show("field",11,25.6)
def goes(n,a,b,X,Y,sc,z):
    for h,(x,y) in enumerate(HP):
        m=f"{n}{h}"; cast(m,f"herd-{h}",z,scale=sc); show(m,a,b); ph=1.7*h; f=2.25+.13*h*(-1)**h
        for i in range(round(a*30),round(b*30)):
            t=i*F; put(i,m,None,"move",(X(t)+x*.42*sc+16*math.sin(.5*t+ph),Y(t)+y*.42*sc-6*sc*abs(math.sin(math.pi*f*t+ph))),.3); put(i,m,None,"turn",1.5*math.sin(2*math.pi*f*t+ph),.1)
goes("herd",11,20.6,lambda t:2700-150*(t-11),lambda t:1497-82*(2700-150*(t-11))/2880+110*max(0,(t-16.4)/4.0)**1.6,.60,-5)
goes("away",55.6,60.2,lambda t:2500-450*(t-55.6),lambda t:858,.86,-6); cast("hide","bank",-4); show("hide",55.6,60.2)
# ---- evening and storm
cast("dark","black",30,pin=[0,0],scale=40); fade(0,"dark",0); fade(31.5,"dark",0); fade(37-.01,"dark",.55,"linear"); fade(37,"dark",.12)
cast("flash","flash",-19,pin=[0,0],scale=2); fade(37,"flash",0)
for c,v in ((41.2,.72),(43.0,.80)):
    for d,q in ((0,0),(.07,v),(.13,.35*v),(.20,.85*v),(.62,0)): fade(c+d,"flash",round(q,2),"linear")
fade(46.1-.006,"dark",1); fade(MEAD-.006,"dark",0); fade(END,"dark",1)
for n in range(190):
    m=f"r{n}"; near=rnd.random(); k=.8+1.1*near; cast(m,"last-leaf-streak",25,(0,0),[.34*k,.50*k]); fade(37-.006,m,round(.13+.20*near,2)); fade(46.1-.006,m,0); t=37-rnd.random()*.4; d=.55-.2*near; s.put(0,m,None,"turn",-16); s.keys[-1]["ease"]="step"
    while t<46.1:
        x=rnd.uniform(-900,2900); s.put(round(max(t,0),3),m,None,"move",[round(x),-300]); s.keys[-1]["ease"]="step"; s.put(round(t+d,3),m,None,"move",[round(x+790),2450]); s.keys[-1]["ease"]="linear"; t+=d+rnd.uniform(.02,.2)
# ---- the meadow: still, then one wave, two, and all of it
MS=2880/1120
for k in range(22): cast(f"g{k}",f"pack-{k:02d}",-20,pin=[0,0],scale=round(MS,4))
for k in range(22): cast(f"w{k}",f"wave-{k:02d}",-20,pin=[0,0],scale=round(MS,4))
cast("green","green",-19,pin=[0,0],scale=2); show("green",60.2,71.0); show("green",73.4,76.4)
BGS=1.3; BX=-905.0; BY=-330.0; FAR=150
def bgx(t): return BX+FAR*at(RUN,t)
for i in range(round(MEAD*30),round(END*30)):
    t=i*F
    if t<77.0: n="g0"
    elif t<79.4: n=f"g{min(21,int((t-77.0)*9.2))}"
    elif t<79.9: n="g0"
    elif t<81.6: n=f"g{min(21,int((t-79.9)*13))}"
    else: n=f"w{int(22*at(WV,t)+15)%22}"
    only("grass",i,n)
    if t>=76.4-1e-6: put(i,n,None,"scale",(BGS,BGS),.0001); put(i,n,None,"move",(bgx(t),BY),.3)
only("grass",round(END*30),None)
# the grass that runs: the middle one behind the legs, two near ones, all with the speed of the horse
SPEEDS={"far slope":FAR,"middle grass":950,"near grass":2300,"nearest grass":3700}
def stream(n,a,z,sc,wide,y,v,t1,rise,yb,seed):
    w=wide*sc; cop=math.ceil(3100/w)+1
    for q in range(cop): cast(f"{n}{q}",a,z,(0,0),round(sc,3)); show(f"{n}{q}",t1,END)
    for i in range(round(t1*30),round(END*30)):
        t=i*F; x=(v*at(RUN,t)+seed)%w; yy=y+rise*(1-e(t,t1,2.3))+yb*speed(t)*math.sin(gal(t)+seed)
        for q in range(cop): put(i,f"{n}{q}",None,"move",(x+(q-1)*w,yy),.3)
stream("m","mid",-2,1.0,2880,1392,SPEEDS["middle grass"],GO,900,5,500)
stream("na","near-0",9,2.0,1440,1535,SPEEDS["near grass"],GO+.6,760,9,900)
stream("nb","near-1",12,2.0,1440,1680,SPEEDS["nearest grass"],GO+1.4,800,14,1700)
# one thick tuft runs through between us and the rod: when it has passed, the rod is gone
cast("wisp","wisp",11,scale=1.9); show("wisp",83.6,88.2); base=at(RUN,ROD)
for i in range(round(83.6*30),round(88.2*30)): t=i*F; put(i,"wisp",None,"move",(1530+2300*(at(RUN,t)-base),925),.3)
# the light of each wave goes over the horse, from its head to its tail
for n,lag in ((0,0.0),(1,.13),(2,.24)):
    cast(f"glow{n}",f"glow-{n}",6); hv=None
    for i in range(round(76.4*30),round(END*30)):
        t=i*F; c=at(WV,t)-lag; v=(max(0,math.cos(2*math.pi*(c-.2)))**1.6)*min(1,.45+speed(t))*e(t,GO,1.0) if t>GO else 0
        v=max(v,.8*bump(t,77.75+.5*lag,.35,.05,.5),.8*bump(t,80.35+.5*lag,.3,.05,.45)); v=round(v*.95,2)
        if hv is None or abs(v-hv)>.03 or (v==0 and hv): fade(T(i),f"glow{n}",v); hv=v
    fade(END-.004,f"glow{n}",0)
for i in range(round(76.4*30),round(END*30)):
    t=i*F; b,ln=horse(i,t,(1500,1610),515,1.15); c=math.cos(math.radians(theta(t)))
    for n in range(3): put(i,f"glow{n}",None,"move",b,.25); put(i,f"glow{n}",None,"turn",math.degrees(ln),.06); put(i,f"glow{n}",None,"scale",(1.15*max(.85,min(1.15,c)),1.15),.0015)
print("speeds, stage px per s:"); [print(f"{q:5.1f} s", *[f"{k} {round(v*speed(q)):5d}" for k,v in SPEEDS.items()], f"waves per s {(.42+.68*speed(q)):.2f}") for q in [81.6+x for x in range(0,13)]]
# ---- the wild horse comes near
mp=rigpin("roofhorse-mare"); cast("mare","mare",7,scale=.8,pin=mp); show("mare",60.2,71.0)
NEAR_BY=288
cast("breath","breath",6); BR=(1438,850)
fade(65.5,"breath",0,"linear"); fade(66.0,"breath",.9,"linear"); fade(67.0,"breath",.9,"linear"); fade(68.2,"breath",0,"linear"); s.put(0,"breath",None,"move",list(BR)); s.keys[-1]["ease"]="step"
def mx(t): return -760+1365*(.42*e(t,60.7,.8)+.30*e(t,61.7,.8)+.28*e(t,62.9,1.0))+NEAR_BY*e(t,63.9,1.0)-70*e(t,67.0,.9)-1500*e(t,68.6,2.2)
for i in range(round(60.2*30),round(71*30)):
    t=i*F; st=bump(t,60.7,.2,.4,.2)+bump(t,61.7,.2,.4,.2)+bump(t,62.9,.2,.6,.3)+bump(t,68.7,.2,1.6,.3)
    put(i,"mare",None,"move",(mx(t),1022-9*st*abs(math.sin(7*t))),.3); put(i,"mare",None,"turn",1.0*st*math.sin(7*t),.05); br=1+.006*math.sin(2*math.pi*t/2.1); put(i,"mare",None,"scale",(.8*br,.8*br),.0008)
    put(i,"mare","head","turn",2.4*st*math.sin(7*t+1)-3.5*bump(t,63.7,.6,.7,.6)+4.5*bump(t,66.3,.5,.6,.7)-7*e(t,68.3,.6)+.6*math.sin(1.7*t),.06)
    put(i,"mare","ear","turn",13*bump(t,63.1,.07,.05,.12)-10*bump(t,63.4,.07,.06,.14)+12*bump(t,65.6,.07,.06,.15)+11*bump(t,67.6,.07,.05,.12),.3)
    lid=max(bump(t,c,.08,.05,.11) for c in (62.4,65.2,65.7,67.9))
    for q in ("lid_l","lid_r"): put(i,"mare",q,"scale",(1,max(.002,lid)),.02)
seen={}
for k in s.keys:
    ch=[c for c in ("fade","move","turn","scale") if c in k][0]; seen[(k["who"],k.get("part"),ch,k["t"])]=k
s.keys=list(seen.values()); s.save(); print(len(s.d["cast"]),len(s.d["keys"]),[round(TH[round(q*30)]) for q in (0,2,3,4,5,6,8,16,20,21,23,25,30,33,36)])
