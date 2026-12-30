"""It writes the scene `quiet-hedgehog` as a draft in `out/` (see README.md)."""
import sys,math,json,os,random;
from kit_sc import *
rnd=random.Random(11); F=1/30; L=84.0
s=Sc("hog","bg-quay-men",1,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
def cam(t,x,y,z): return {"t":0 if t==0 else round(t-.006,3),"at":[round(min(max(x,1440/z),2880-1440/z)),round(min(max(y,1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[cam(0,1440,1080,1),cam(6.7,1800,1290,2.2),cam(9.2,1440,1150,1.12),cam(16.6,1850,1290,2.0),cam(18.0,1440,1080,2),cam(21.0,1500,1150,1.25),cam(27.7,1440,1150,1.12),cam(29.4,1700,1200,1.5),cam(33.6,1440,1150,1.12),cam(36.7,1900,1180,1.7),cam(41.0,1440,1080,2),cam(49.4,1440,1150,1.12),cam(53.6,1690,1270,1.9),cam(56.0,1500,1150,1.25),cam(59.0,1760,1230,1.8),cam(61.6,1440,1080,1),cam(65.2,1640,1200,1.45),cam(69.2,1480,1130,1.1),cam(74.4,1640,1210,1.55)]
FACE=((18.0,21.0),(41.0,49.4))
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def e(t,a,d): return sm((t-a)/d)
def bump(t,a,up,hold,down): return e(t,a,up)*(1-e(t,a+up+hold,down))
def rigpin(a): return json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]
def T(i): return round(i*F-.006,3) if i>0 else 0
old={}; first={}
def cast(n,a,z,at=(0,0),scale=1,pin=None,hide=True):
    s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(v,1) for v in at],"scale":scale,"pin":pin or rigpin(a),"z":z})
    if hide: s.put(0,n,None,"fade",0); s.keys[-1]["ease"]="step"
def put(i,who,part,ch,v,tol):
    k=(who,part,ch); vv=v if isinstance(v,(list,tuple)) else [v]
    if k in old and max(abs(a-b) for a,b in zip(old[k],vv))<tol: return
    old[k]=vv; s.put(T(i),who,part,ch,[round(float(a),3 if ch=="scale" else 1) for a in vv] if len(vv)>1 else round(float(vv[0]),2)); s.keys[-1]["ease"]="step"
def fade(t,who,v,ease="step"): s.put(round(max(0,t),3),who,None,"fade",v); s.keys[-1]["ease"]=ease
def show(n,a,b): fade(a-.006 if a else 0,n,1); fade(b-.006,n,0) if b<L else None
cast("place","hedgehog-place",-20,pin=[0,0],hide=False); cast("front","hedgehog-front",10,hide=False)
for a,b in FACE: s.put(round(a-.006,3),"front",None,"fade",0); s.keys[-1]["ease"]="step"; s.put(round(b-.006,3),"front",None,"fade",1); s.keys[-1]["ease"]="step"
# ---- the wind, and the straw that shows it. Below 0 it blows to the left and takes, above 0 it brings
GUST=[(22.8,.5,.3,.8,-.28),(25.0,.45,1.7,1.0,-.80),(31.0,.45,1.5,1.0,-.85),(36.9,.45,1.7,1.0,-.80),(41.9,.5,1.9,.7,-.70),(45.5,.4,1.9,.9,-1.0),(61.9,.5,2.0,.9,.62),(65.5,.5,2.1,.9,.80),(69.5,.5,3.0,1.1,1.0)]
def wind(t):
    b=sum(a*bump(t,t0,u,h,d) for t0,u,h,d,a in GUST); return b*(1+.16*math.sin(7.3*t)+.10*math.sin(11.9*t+1))
def bent(t): return max(-1,min(1,wind(t)+.05*math.sin(1.3*t)))
prev=None
for k in range(21): cast(f"straw{k}",f"hedgehog-straw-{k:02d}",2,(2190,1372))
for i in range(round(L*30)):
    k=round(10+10*bent(i*F))
    if k!=prev:
        if prev is not None: fade(T(i),f"straw{prev}",0)
        fade(T(i),f"straw{k}",1); prev=k
# ---- the hedgehog from the side
HS=.92; KIND=("beech","maple","oak","bit")
class Hog:
    def __init__(c,n,rig,pin,ear,mouth): c.n=n; c.rig=rig; c.pin=pin; c.ear,c.mouth=ear,mouth; cast(n,rig,4,pin=pin,scale=HS); cast(n+"-sh","hedgehog-shade",1); cast(n+"-sh2","hedgehog-shade",1); c.ph=0; c.last=None; c.mv=0; c.dir=1 if n=="r" else -1
    def pose(c,i,x,head=0,leaf=None,sink=0,lean=0):
        t=i*F; dx=0 if c.last is None else abs(x-c.last); dx=0 if dx>60 else dx; c.last=x; c.ph+=dx/210*2*math.pi; c.mv+=.25*(min(1,dx/3.0)-c.mv); mv=c.mv; w=wind(t)
        y=1462+sink-5*mv*abs(math.sin(c.ph)); tr=lean+1.5*mv*math.sin(c.ph)
        put(i,c.n,None,"move",(x,y),.35); put(i,c.n,None,"turn",tr,.06); br=1+.007*math.sin(2*math.pi*t/2.4)
        put(i,c.n,None,"scale",(HS,HS*br),.0015)
        put(i,c.n+"-sh",None,"move",(x-30*c.dir,1452),.6); put(i,c.n+"-sh",None,"scale",(1.45,.80),.01); put(i,c.n+"-sh2",None,"move",(x-20*c.dir,1470),.6); put(i,c.n+"-sh2",None,"scale",(1.05,.34),.01)
        b=0 if abs(w)<.18 else 1+int(t*11)%2
        for k in range(3): put(i,c.n,f"body{k}","scale",(1,1) if k==b else (.002,.002),.5)
        put(i,c.n,"leg_front","turn",17*mv*math.sin(c.ph),.3); put(i,c.n,"leg_back","turn",17*mv*math.sin(c.ph+2.7),.3)
        h=head+2.2*mv*math.sin(c.ph+.8)+.7*math.sin(1.9*t); put(i,c.n,"head","turn",h,.08)
        if c.n=="r":
            for k in KIND: put(i,"r",k,"scale",(1,1) if k==leaf else (.002,.002),.5)
            if leaf: put(i,"r",leaf,"turn",3.5*mv*math.sin(2*c.ph)+2*math.sin(2.3*t)-26*min(0,w)*0+18*abs(w)*math.sin(13*t),.2)
    def show(c,a,b):
        for n in (c.n,c.n+"-sh",c.n+"-sh2"): show(n,a,b)
r=Hog("r","hedgehog-right",[567,657],(1110,640),(1452,912)); l=Hog("l","hedgehog-left",[336,666],(1130,520),(735,795))
def way(pts,t):
    if t<=pts[0][0]: return pts[0][1]
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if t<=b: u=(t-a)/(b-a); u=u+(sm(u)-u)*.55; return p+(q-p)*u
    return pts[-1][1]
def run(c,a,b,pts,head=lambda t:0,leaf=lambda t:None,**k):
    c.show(a,b); c.last=None
    for i in range(math.ceil(a*30-.01),round(b*30)): t=i*F; c.pose(i,way(pts,t),head(t),leaf(t),**{q:v(t) for q,v in k.items()})
press=lambda t,a:9*bump(t,a,.25,.15,.25)
# it brings the first, goes, brings the second
run(r,0,9.2,[(0,-60),(2.0,470),(2.3,470),(5.2,1330),(5.6,1370),(6.5,1370),(6.95,1285),(9.2,1285)],lambda t:-3*bump(t,2.0,.15,.2,.15)+13*bump(t,5.7,.4,.3,.4)+press(t,7.1)+press(t,7.9),lambda t:"beech" if t<6.15 else None)
run(l,9.2,12.6,[(9.2,1230),(9.6,1230),(12.6,-420)],lambda t:-3*bump(t,9.3,.2,.2,.2))
run(r,12.6,18.0,[(12.6,-260),(15.4,1180),(16.0,1560),(16.3,1580),(16.75,1580),(17.1,1510),(18.0,1510)],lambda t:13*bump(t,16.2,.3,.25,.35)+press(t,17.2),lambda t:"maple" if t<16.65 else None)
# the third, from the front; then the three lie there, and it is content
run(r,21.0,27.7,[(21.0,1640),(22.1,1640),(23.3,1400),(27.7,1400)],lambda t:12*bump(t,20.6,.3,.3,.4)+press(t,21.9)-5*e(t,23.2,.6)*(1-e(t,24.7,.4))-8*bump(t,25.3,.3,.4,.3)-15*bump(t,26.3,.35,1.1,.3),lambda t:"oak" if t<21.3 else None)
run(l,27.7,29.4,[(27.7,1330),(28.4,1330),(28.8,1285),(29.4,1285)],lambda t:7*bump(t,27.8,.4,.9,.3))
run(r,29.4,33.6,[(29.4,1390),(30.5,1640),(33.6,1650)],lambda t:9*bump(t,30.4,.3,.5,.3)-6*bump(t,31.4,.2,.6,.3)-16*bump(t,32.4,.3,.9,.3),lean=lambda t:1.6*e(t,30.5,.4))
run(l,33.6,36.7,[(33.6,1560),(33.95,1560),(36.4,-460),(36.7,-460)],lambda t:5*bump(t,33.6,.2,.3,.2))
# it comes back with a small piece, looks for long, and lies down without a bed
run(r,49.4,59.0,[(49.4,250),(52.2,1130),(52.7,1180),(56.6,1180),(58.2,1610),(59.0,1610)],lambda t:-4*bump(t,52.6,.4,.7,.5)+10*bump(t,54.0,.5,.35,.6)-3*bump(t,55.3,.3,.5,.3)+14*e(t,58.0,.7),lambda t:"bit" if t<54.65 else None,sink=lambda t:34*e(t,58.1,.8))
# ---- the three leaves on the ground
BED={"beech":(1720,1330,6.15,1.0),"maple":(1960,1238,16.65,1.0),"oak":(2060,1398,21.3,1.0)}
class Air:
    """leaves in the air share their pictures"""
    slots={}
    def use(c,kind,k,z,i,j):
        for n,(free) in c.slots.setdefault((kind,k,z),{}).items():
            if free<=i: c.slots[(kind,k,z)][n]=j+1; return n
        m=len(c.slots[(kind,k,z)]); n=f"{'soft' if z>=30 else 'air'}-{kind}-{k}-{z}-{m}"; cast(n,f"hedgehog-soft-{kind}-{k}" if z>=30 else f"hedgehog-air-{kind}-{k:02d}",z); c.slots[(kind,k,z)][n]=j+1; return n
air=Air()
def fly(kind,a,b,path,z,k0=0,spin=1.5,poses=14):
    """path(t) gives x, y, scale and turn; the pose goes round `spin` pictures a frame/10"""
    i=round(a*30); end=round(b*30)
    while i<end:
        q=int(k0+(i-round(a*30))*spin/3)%poses; j=i
        while j<end and int(k0+(j-round(a*30))*spin/3)%poses==q: j+=1
        n=air.use(kind,q,z,i,j); fade(T(i),n,1)
        for f in range(i,j):
            x,y,sc,tr=path(f*F); g=(n,None,"move"); old.pop(g,None) if f==i else None; put(f,n,None,"move",(x,y),.3); put(f,n,None,"scale",(sc,sc),.004); put(f,n,None,"turn",tr,.2)
        fade(T(j),n,0); i=j
GO={"beech":26.25,"maple":38.1,"oak":32.35}
for kind,(x,y,a,sc) in BED.items():
    n=f"bed-{kind}"; g=GO[kind]; cast(n,f"hedgehog-lie-{kind}",3,(x,y)); cast(n+"-sh","hedgehog-shade",2,(x+(10 if kind!="oak" else 60),y+34),[.62,.55]); show(n,a,g); show(n+"-sh",a,g)
    pr={"beech":(7.1,7.9),"maple":(17.2,),"oak":(21.9,)}[kind]
    for i in range(round(a*30),round(g*30)):
        t=i*F; w=abs(wind(t)); lift=e(t,g-.75,.7); q=5*w*math.sin(19*t)*lift+3.0*w*math.sin(15*t); dn=sum(bump(t,p+.1,.18,.12,.3) for p in pr); set_=1+.10*(1-e(t,a,.35))
        put(i,n,None,"turn",q-9*lift,.1); put(i,n,None,"scale",(1+.02*dn,(1-.10*dn)*set_-.12*lift*abs(math.sin(9*t))),.004); put(i,n,None,"move",(0,8*dn-16*lift),.3)
    dur=2.1; hop=rnd.uniform(200,320)
    def path(t,x=x,y=y,g=g,hop=hop): u=t-g; return (x-90*u-560*u*u+40*math.sin(4*u), y-16-(430+hop*.5)*math.sin(min(1.0,u/1.6)*math.pi*.60)-50*math.sin(5*u)*u, 1.0, -70*u-20*math.sin(4*u))
    fly(kind,g,g+dur,path,18,spin=2.6)
# the small piece stays where it falls
cast("bit","hedgehog-lie-bit",3,(1490,1440)); show("bit",54.65,59.0); cast("bit-sh","hedgehog-shade",2,(1500,1456),[.22,.2]); show("bit-sh",54.65,59.0)
# ---- the face from near
K=1.65; FP=(1663,1476); FPIN=[690,1302]; LK=1.0; cast("soft","hedgehog-behind",8,pin=[1120,1390]); cast("near","hedgehog-near",13,(1440,1470),1.3); cast("face","hedgehog-face",12,pin=FPIN); cast("snout","hedgehog-snout",16); cast("lipsh","hedgehog-shade",17)
for a,b in FACE:
    for n in ("soft","near","face","snout"): show(n,a,b)
for w in range(4):
    for k in range(8): cast(f"tug{w}{k}",f"hedgehog-tug-{w}-{k}",15)
cast("tugbit","hedgehog-tug-bit",15); prev=None; TEAR=47.35
for a,b in FACE:
    for i in range(round(a*30),round(b*30)):
        t=i*F; w=-wind(t) if t>30 else 0; near=(t-18.0)/3 if t<30 else 1; k=K*(.94+.06*sm(near)); walk=(1-e(t,20.3,.5)) if t<30 else (1-e(t,41.0,.8)); ph=2*math.pi*1.7*t
        hold=max(0,w); late=max(0,-wind(t-.22)) if t>30 else 0; tug=late*(1+.16*math.sin(3.7*t)+.07*math.sin(23*t)); back=bump(t,42.9,.7,.7,.6)*30+bump(t,46.3,.7,.3,.08)*46; rel=bump(t,44.7,.4,.5,.3)
        gone=1 if t>=TEAR else 0; rec=14*math.exp(-5*(t-TEAR))*math.cos(11*(t-TEAR)) if gone else 0
        x=FP[0]-26*tug*(1-gone)+back+rec+7*walk*math.sin(ph/2); y=FP[1]-(1-sm(near))*30-9*walk*abs(math.sin(ph/2))+10*rel-back*.6+(12*e(t,48.0,.7) if gone else 0); tr=1.5*walk*math.sin(ph/2)+4.2*tug*(1-gone)-back*.13-rec*.12+(2.5*bump(t,47.8,.3,.9,.4))
        def at(px,py):
            q=math.radians(tr); dx,dy=(px-1120)*k,(py-1390)*k; return (x+dx*math.cos(q)-dy*math.sin(q),y+dx*math.sin(q)+dy*math.cos(q))
        put(i,"face",None,"move",(x,y),.3); put(i,"face",None,"scale",(k,k),.0015); put(i,"face",None,"turn",tr,.05)
        put(i,"soft",None,"move",(FP[0]+.25*(x-FP[0]),FP[1]+.25*(y-FP[1])),.3); put(i,"soft",None,"scale",(k*1.02,k*1.02),.0015)
        put(i,"snout",None,"move",at(985,1000),.3); put(i,"snout",None,"scale",(k,k),.0015); put(i,"snout",None,"turn",tr,.05)
        bb=0 if abs(w)<.18 else 1+int(t*11)%2
        for q in (1,2): put(i,"face",f"body{q}","scale",(1,1) if q==bb else (.002,.002),.5)
        lid=max(bump(t,c,.07,.05,.10) for c in (19.3,42.6,44.95,48.35,48.75)); lid=max(lid,.42*bump(t,42.4,.3,1.6,.3),.5*bump(t,46.0,.3,1.1,.2))
        for q in ("lid_l","lid_r"): put(i,"face",q,"scale",(1,max(.002,lid)),.02)
        m=at(1000,1296)
        lv=min(3,int(hold*3.3+.35)); q=f"tug{lv}{int(t*(5 if lv<1 else 11+3*lv))%8 if (lv or walk>.2) else int(1.2*t)%8}" if not gone else "tugbit"
        if q!=prev:
            if prev: fade(T(i),prev,0)
            fade(T(i),q,1); prev=q
        put(i,q,None,"move",m,.3) if (q,None,"move") in old else put(i,q,None,"move",m,0); pull=1+.05*max(0,hold)*(.5+.5*math.sin(5.1*t)); put(i,q,None,"scale",(k/K*LK,k/K*LK*(pull if not gone else 1)),.002); put(i,q,None,"turn",tr+(3*math.sin(9*t)*hold)+4*walk*math.sin(ph/2+.6),.1)
    fade(b-.006,prev,0); prev=None
for i in range(round(TEAR*30),round((TEAR+.62)*30)):
    u=i*F-TEAR; k=min(5,int(u/.1)); n=f"gone{k}"
    if (n,None,"move") not in old: cast(n,f"hedgehog-tug-gone-{k}",19); fade(T(i),n,1); fade(round(TEAR+.1*(k+1),3) if k<5 else TEAR+.62,n,0)
    put(i,n,None,"move",(1430-520*u-1700*u*u,1330-420*u+160*math.sin(6*u)),.3); put(i,n,None,"scale",(1+.5*u,)*2,.004)
# ---- rolled up; and then the wind brings the leaves
CX,CY=1770,1482; cast("curl","hedgehog-curl",4,(CX,CY),.76); show("curl",59.0,L+1)
for n,at,sc in (("curl-sh",(CX,CY-24),(1.4,.8)),("curl-sh2",(CX,CY-4),(1.1,.34))): cast(n,"hedgehog-shade",1,at,list(sc)); show(n,59.0,L+1)
def breath(t): return .5-.5*math.cos(2*math.pi*(t-59)/3.4)
for i in range(1770,round(L*30),4): s.put(T(i),"curl",None,"scale",[1,round(1+.014*breath(i*F),4)]); s.keys[-1]["ease"]="linear" if i>1770 else "step"
N=190; HH=415; KN=("oak","maple","beech","poplar","gum"); TOP=[]
def wide(dx): return 900 if dx<0 else 640
def hill(dx): return HH*max(0,1-abs(dx/wide(dx))**2.5)*(1+.10*math.sin(dx/130.)+.07*math.sin(dx/57.+1))
GU=((62.75,1.7,.10),(66.3,2.1,.42),(70.25,3.0,1.0))   # when a gust brings its leaves, for how long, and how full the heap is after it
def when(p):
    a=0
    for t0,d,b in GU:
        if p<=b: return t0+d*(p-a)/(b-a)
        a=b
FAR=[(260,1452),(420,1395),(590,1470),(730,1420),(2480,1445),(2610,1392),(2330,1480),(140,1420),(880,1478),(2720,1462),(2560,1486),(1010,1490)]
for n in range(N+len(FAR)):
    off=n>=N; p=n/N if not off else rnd.random(); t0=when(p); kind=rnd.choice(KN); k=rnd.randrange(6)
    dx=rnd.gauss(-110,400*(1.05-.30*p)); dx=max(-880,min(620,dx)); low=max(0,p*1.12-.45); u=min(1,rnd.uniform(low,min(1.0,.14+p*1.10)))
    if u>.80: kind=rnd.choice(("beech","maple","poplar","beech"))
    X,Y=CX+dx,CY-10-hill(dx)*u*.90
    if off: X,Y=FAR[n-N]; u=0; dx=0
    d=rnd.uniform(1.35,2.5)-.3*min(1,abs(dx)/600); y0=rnd.uniform(420,1480) if n>2 else 1300; x0=-260-rnd.uniform(0,300); sc=rnd.uniform(.84,1.08); swing=rnd.uniform(20,80); fr=rnd.uniform(3.5,6.0); fin=dx/760*20+rnd.uniform(-14,14); ph=rnd.uniform(0,6)
    t1=t0+d
    def path(t,X=X,Y=Y,x0=x0,y0=y0,t0=t0,d=d,sc=sc,swing=swing,fr=fr,fin=fin,ph=ph):
        v=max(0,min(1,(t-t0)/d)); q=v+.16*math.sin(math.pi*v)*1.0; hop=swing*math.sin(fr*(t-t0)+ph)*math.sin(math.pi*min(1,v*1.02))-190*math.sin(math.pi*v)**1.3
        return (x0+(X-x0)*q, y0+(Y-y0)*sm(v)**1.2+hop, sc, fin*v+25*(1-v)*math.sin(fr*(t-t0)))
    fly(kind,t0,t1,path,18,k0=rnd.randrange(14),spin=rnd.uniform(1.1,1.9))
    m=f"heap{n}"; cast(m,f"hedgehog-bed-{kind}-{k}",(5+int(3.99*(1-u)) if not off else 3),(X,Y),round(sc,3)); fade(round(t1,1)*0+T(round(t1*30)),m,1); TOP.append((Y,X,m,t1))
    i0=round(t1*30)
    for i in range(i0,i0+22):   # it lands, tips, lies still
        w=i*F-t1; put(i,m,None,"turn",fin+15*math.exp(-5.5*w)*math.cos(13*w),.25); put(i,m,None,"scale",(1,1+.16*math.exp(-6*w)*math.cos(11*w)),.006)
    g=(CY-Y)/HH
    for i in range(round(max(t1+1.0,73.9)*30)//10*10,round(L*30),10): s.put(T(i),m,None,"move",[0,round(-12*g*breath(i*F),2)]); s.keys[-1]["ease"]="linear"
# others pass: some behind, some very near us
for n in range(30):
    t0=rnd.choice((62.7,66.2,66.6,70.2,70.9,71.6))+rnd.uniform(0,1.3); d=rnd.uniform(1.5,2.4); y0=rnd.uniform(250,1150); sc=rnd.uniform(.45,.62); fr=rnd.uniform(3,6); ph=rnd.uniform(0,6)
    fly(rnd.choice(KN),t0,t0+d,lambda t,t0=t0,d=d,y0=y0,sc=sc,fr=fr,ph=ph:(-200+3300*(t-t0)/d,y0+90*math.sin(fr*(t-t0)+ph)-120*(t-t0)/d,sc,40*math.sin(fr*(t-t0))),2,k0=rnd.randrange(14),spin=1.7)
for n in range(34):
    t0=rnd.choice((62.9,66.3,66.9,70.3,71.0,71.7,72.2))+rnd.uniform(0,.9); d=rnd.uniform(.55,1.0); y0=rnd.uniform(250,2000); sc=rnd.uniform(2.2,3.8); fr=rnd.uniform(3,7); ph=rnd.uniform(0,6)
    fly(rnd.choice(("oak","maple","poplar")),t0,t0+d,lambda t,t0=t0,d=d,y0=y0,sc=sc,fr=fr,ph=ph:(-600+4200*(t-t0)/d,y0+120*math.sin(fr*(t-t0)+ph),sc,50*(t-t0)/d),30,k0=rnd.randrange(8),spin=1.3,poses=8)
# ---- snow, few and small; the last one stays on the top leaf
top=min(q for q in TOP if abs(q[1]-CX+100)<330 and q[3]<76)
for n in range(34):
    m=f"fl{n}"; near=rnd.random(); sc=.35+.55*near; cast(m,"hedgehog-flake",24 if near>.55 else 3,(0,0),round(sc,3)); fade(74.6+.1*n,m,0); fade(75.0+.25*n,m,.9,"linear")
    y=rnd.uniform(380,1500); x=rnd.uniform(950,2650); v=70+75*near; t=74.6; put(round(t*30),m,None,"move",(x,y),0); ph=rnd.uniform(0,6)
    for i in range(round(74.8*30),round(L*30),6):
        y+=v*.2; x+=0
        if y>1640: y=480; j=True
        else: j=False
        s.put(T(i),m,None,"move",[round(x+16*math.sin(.9*i*F+ph)-8*(i*F-74),1),round(y,1)]); s.keys[-1]["ease"]="step" if j else "linear"
cast("last","hedgehog-flake",25,(0,0),.95); X,Y=top[1]+18,top[0]+26; fade(76.8,"last",0); fade(77.1,"last",1,"linear")
for i in range(round(76.8*30),round(81.2*30)+1,4): u=(i*F-76.8)/4.4; s.put(T(i),"last",None,"move",[round(X+60*(1-u)*math.sin(4.5*u+1),1),round(Y-430*(1-u),1)]); s.keys[-1]["ease"]="linear"
for i in range(round(81.4*30),round(L*30),8): s.put(T(i),"last",None,"move",[round(X,1),round(Y-11*breath(i*F),2)]); s.keys[-1]["ease"]="linear"
seen={}
for k in s.keys:
    ch=[c for c in ("fade","move","turn","scale") if c in k][0]; seen[(k["who"],k.get("part"),ch,k["t"])]=k
s.keys=list(seen.values())
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),"top",top)
