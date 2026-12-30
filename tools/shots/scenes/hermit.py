"""It writes the scene `quiet-hermit` as a draft in `out/` (see README.md)."""
import sys,math,json,os,random;
from kit_sc import *
random.seed(4); F=1/30; L=87.0; HZ=415
s=Sc("hermit","bg-quay-men",1,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
def cam(t,x,y,z): return {"t":0 if t==0 else round(t-.006,3),"at":[round(min(max(x,1440/z),2880-1440/z)),round(min(max(y,1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[cam(0,1440,1080,1),cam(5,1880,1400,2.6),cam(10.6,1850,1395,3.7),cam(14.2,1880,1400,2.6),cam(15.5,1600,1300,1.45),cam(20,1500,1400,2.6),cam(27.8,1425,1305,5.2),cam(29.9,1500,1400,2.6),cam(36,1440,1230,1.2),cam(45.2,1250,1310,1.5),cam(49.6,960,1190,3.1),cam(51,1440,1080,1),cam(53,960,1190,3.1),cam(55.2,1440,1080,1),cam(63.2,1270,1400,2.4),cam(72.4,1080,1300,1.35),cam(78,1930,1500,2.6)]
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def e(t,a,d): return sm((t-a)/d)
def rigpin(a): return json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]
def cast(n,a,z,at=(0,0),scale=1,pin=None,hide=True):
    s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":list(at),"scale":scale,"pin":pin or rigpin(a),"z":z})
    if hide: s.put(0,n,None,"fade",0); s.keys[-1]["ease"]="step"
def T(i): return round(i*F-.006,3) if i>0 else 0
old={}
def put(i,who,part,ch,v,tol):
    k=(who,part,ch); vv=v if isinstance(v,(list,tuple)) else [v]
    if k in old and max(abs(a-b) for a,b in zip(old[k],vv))<tol: return
    old[k]=vv; s.put(T(i),who,part,ch,[round(float(a),3 if ch=="scale" else 1) for a in vv] if len(vv)>1 else round(float(vv[0]),2)); s.keys[-1]["ease"]="step"
def fade(t,who,v,ease="step"): s.put(round(t,3),who,None,"fade",v); s.keys[-1]["ease"]=ease
P=lambda y:(y-HZ)/(1500-HZ)     # how large a thing is on the ground at y
cast("beach","hermit-beach",-20,pin=[0,0],hide=False)
# ---- waves: (starts, is highest, turns, is gone, highest front, drawn over all)
OVER=55.19   # until then the great wave runs behind the crab, then over it
RUNS=[(1.0,3.6,3.9,6.6,1000,0),(15.0,17.6,17.9,20.4,1190,0),(29.8,32.6,32.9,35.8,1310,0),(36.4,39.7,40.2,43.9,1548,0),(50.8,58.0,59.2,64.0,2330,1)]
LOW=770
def front(t,r):
    a,b,c,d,y,_=r
    if t<b:
        u=max(0,(t-a)/(b-a))
        if r[5]: return LOW+(1130-LOW)*sm(u/.42)*1.0+(y-1130)*max(0,(u-.36)/.64)**2
        return LOW+(y-LOW)*(1-(1-u)**1.9)
    if t<c: return y-8*(t-b)/(c-b)
    u=min(1,(t-c)/(d-c)); return y-8-(y-8-LOW)*(u**1.5*(1.25-.25*u))
def sheetsize(y): return (1.62+max(0,y-900)/700*.36,max(.62,(y-480)/470))
FRONT={0:(1,1),1:(2,1),2:(2,-1),3:(1,1),4:(2,1)}   # which row of lobes, which side
for k,r in enumerate(RUNS):
    for tag,z,a0,b0 in ([("",0,r[0],r[3])] if not r[5] else [("u",0,r[0],OVER),("",20,OVER,r[3])]):
        w=f"wave{k}{tag}"; cast(w,"hermit-wave",z)
        q_,side=FRONT[k]; cast(f"t{k}{tag}",f"hermit-front-{q_}",z+1)
        for i in range(math.ceil(a0*30-.01),round(min(b0,r[2]+(r[3]-r[2])*.65)*30)+1):
            t=i*F; y=front(t,r); f=P(y); ys=y-250*f; drift=40*math.sin((t-r[0])*.5)
            put(i,w,None,"move",(1440+drift,ys),.6); put(i,w,None,"scale",sheetsize(ys),.004); put(i,w,None,"turn",-3.0,.1)
            n=f"t{k}{tag}"; put(i,n,None,"move",(1440+(drift-20)*side,y),.5); put(i,n,None,"scale",(side*(.90+.12*f),.10+.72*f),.003); put(i,n,None,"turn",-3.0,.1)
        for n in [w,f"t{k}{tag}"]:
            if tag=="u" or not r[5]: fade(a0,n,0); fade(a0+.7,n,1,"linear")
            else: fade(a0+.004,n,1)
            if tag=="u": fade(b0+.004,n,0)
            else: fade(r[2],n,1); fade(r[2]+(r[3]-r[2])*(.5 if n==w else .42),n,0,"linear")
    z=20 if r[5] else 0; n=f"lace{k}"; cast(n,"hermit-lace",z)
    for i in range(math.ceil(r[2]*30),round(r[3]*30)+1):
        t=i*F; y=front(t,r); ys=y-10; put(i,n,None,"move",(1440+40*math.sin((t-r[0])*.5),ys),.6); put(i,n,None,"scale",sheetsize(ys),.004); put(i,n,None,"turn",-3.0,.1)
    fade(r[2]+.02,n,0); fade(r[2]+.5,n,1,"linear"); fade(r[3]-1.0,n,1); fade(r[3],n,0,"linear")
    y=r[4]; end=RUNS[k+1][1] if k+1<len(RUNS) else 200
    for n,a,b,top in ((f"wet{k}",-15,min(r[3]+13,end),1),(f"shine{k}",-14,min(r[3]+5,end),1)):
        cast(n,"hermit-wet" if n[0]=="w" else "hermit-shine",a); i=round(r[1]*30); put(i,n,None,"move",(1440,y-26),0); put(i,n,None,"scale",sheetsize(y-26),0); put(i,n,None,"turn",-3.0,0)
        fade(r[1]-.1,n,top); fade(r[3]-.6,n,top); fade(b,n,(.30 if k<4 else .10) if n[0]=="w" else 0,"linear")
        if k+1<len(RUNS) and n[0]=="w": fade(end+.05,n,0)
# the fourth wave reaches the feet: only its low edge lies before them, and foam goes round what stands in it
r=RUNS[3]; near=[i for i in range(round(r[0]*30),round(r[2]*30+18)) if front(i*F,r)>1450]
for m in (0,):
    n=f"rim{m}"; q="t3"; cast(n,"hermit-rim-1",8); a,b=near[0]*F,near[-1]*F
    for ch in ("move","scale","turn"):
        ks=sorted((k for k in s.keys if k["who"]==q and ch in k),key=lambda k:k["t"]); first=[k for k in ks if k["t"]<=T(near[0])][-1:]
        for k in first+[k for k in ks if T(near[0])<k["t"]<=T(near[-1]+8)]: s.keys.append(dict(k,who=n,t=max(k["t"],T(near[0]))))
    fade(a,n,0); fade(a+.3,n,1,"linear"); fade(r[2],n,1); fade(b+.25,n,0,"linear")
def swept(x,y,t0):
    """when the water next reaches a mark in the sand"""
    for r in RUNS:
        for j in range(round(r[0]*10),round(r[1]*10)):
            if j/10>t0 and front(j/10,r)-30>y-(x-1440)*.05: return j/10
    return None
# ---- the crab
LEGS=("leg","leg_foot","back","back_foot","claw","eyes","horn1","horn2","horn3","horn4","leg_far","back_far")
marks=[]
class Crab:
    def __init__(c,name,rig,z,k=.40): c.n,c.k=name,k; cast(name,rig,z,pin=[454,653]); cast(name+"-sh","hermit-shade",1); cast(name+"-sh2","hermit-shade",1); cast(name+"-sh3","hermit-touch",2); cast(name+"-sh4","hermit-touch",2); c.phase=0; c.last=None; c.lasty=None; c.nextmark=0; c.house="house" in [p["name"] for p in json.load(open(R+f"assets/{rig}/{rig}.rig.json"))["parts"]]
    def show(c,a,b,sh=True):
        for n in (c.n,c.n+"-sh",c.n+"-sh2",c.n+"-sh3",c.n+"-sh4") if sh else (c.n,): fade(a-.006 if a else 0,n,1); fade(b-.006,n,0)
    def pose(c,i,x,y,pull=0,reach=0,feel=0,look=0,hop=0,sink=0,face=1,cower=0,tilt=0,trail=True,skip=(),shade=1):
        """x, y: the ground under it. pull: how far it draws itself into its house, in pixels of the photo. reach: the claw. feel: the long feeler. look: the eyes"""
        t=i*F; k=c.k*P(y); dx=0 if c.last is None else math.hypot(x-c.last,(y-c.lasty)*1.6); fwd=-1 if c.last is not None and (x-c.last)*face>0 else 1
        c.last,c.lasty=x,y; c.phase+=fwd*dx/(150*k/.4*.4/.4)*2*math.pi*.62; ph=c.phase; mv=min(1,dx/(1.2*k/.4)); c.mv=.7*getattr(c,"mv",0)+.3*mv; mv=c.mv
        if trail and shade:
            c.nextmark+=dx
            if c.nextmark>38*k/.4: c.nextmark=0; side=len(marks)%2; marks.append((t+.12,x+face*((-26 if side else 34)+random.uniform(-7,7))*k/.4,y+((9 if side else -19)+random.uniform(-6,6))*k/.4,k/.4*random.uniform(.8,1.15)))
        bob=3.0*k/.4*mv*abs(math.sin(ph)); breath=.8*math.sin(2*math.pi*t/2.7)
        if "move" not in skip: put(i,c.n,None,"move",(x+face*pull*k,y-bob-hop+sink),.35); put(i,c.n,None,"turn",face*(tilt+1.2*mv*math.sin(ph*2)),.12)
        if "scale" not in skip: put(i,c.n,None,"scale",(face*k,k),.002)
        if shade:
            put(i,c.n+"-sh",None,"move",(x-face*22*k,y-10*k),.5); put(i,c.n+"-sh",None,"scale",(.95*k*(1-min(.4,hop/60)),.60*k),.004)
            put(i,c.n+"-sh2",None,"move",(x+face*185*k,y-42*k),.5); put(i,c.n+"-sh2",None,"scale",(.52*k,.42*k),.004)
            up=1-min(.7,hop/30); sw=mv*math.sin(ph)
            put(i,c.n+"-sh3",None,"move",(x-face*(8+22*sw)*k,y+2*k),.5); put(i,c.n+"-sh3",None,"scale",(.24*k*up,.24*k*up),.003)
            put(i,c.n+"-sh4",None,"move",(x+face*(225+20*sw)*k,y-40*k),.5); put(i,c.n+"-sh4",None,"scale",(.27*k*up,.24*k*up),.003)
        fold=min(1,pull/150)
        a=dict(leg=15*mv*math.sin(ph)-20*fold-10*cower,leg_foot=13*mv*max(0,math.cos(ph))+26*fold+8*cower,back=13*mv*math.sin(ph+math.pi)+16*fold+6*cower,back_foot=-10*mv*max(0,-math.cos(ph))-14*fold,
          leg_far=14*mv*math.sin(ph+2.6),back_far=12*mv*math.sin(ph+5.4),claw=2.5*mv*math.sin(ph+1)+reach-12*fold-6*cower,eyes=look+.5*breath-7*fold,
          horn1=4*math.sin(2.1*t)+3*mv*math.sin(ph)+9*look/6-12*cower,horn2=3*math.sin(1.7*t+1)-8*cower,horn3=3.5*math.sin(2.6*t+2)+feel-14*fold,horn4=3*math.sin(1.9*t+.6)+3*mv*math.cos(ph)+10*fold)
        if c.house and "house" not in skip: put(i,c.n,"house","move",(-pull,0),.6); put(i,c.n,"house","turn",1.6*mv*math.sin(ph-.8)-.05*pull*0,.12)
        for q,v in a.items():
            if q not in skip: put(i,c.n,q,"turn",v,.35)
        if reach: put(i,c.n,"claw","move",(-.8*reach,-.5*reach),.6)
        elif (c.n,"claw","move") in old: put(i,c.n,"claw","move",(0,0),.6)
def way(pts,t):
    """a path of (time, x, y), at ease at both ends of each piece"""
    if t<=pts[0][0]: return pts[0][1:]
    for (a,*p),(b,*q) in zip(pts,pts[1:]):
        if t<=b: u=sm((t-a)/(b-a)) if b-a<1.2 else (lambda v:v+ (sm(v)-v)*.5)((t-a)/(b-a)); return [m+(n-m)*u for m,n in zip(p,q)]
    return pts[-1][1:]
def bump(t,a,up,hold,down): return e(t,a,up)*(1-e(t,a+up+hold,down))
# act 1: alone, and its house is too small; the shell; the first wave
A=Crab("a","hermit-old",4); A.show(0,49.6)
W1=[(0,2640,1500),(5.0,2190,1500),(7.7,2010,1500),(8.3,2010,1500),(10.3,1840,1500),(14.3,1840,1500),(15.5,1790,1500),(17.4,1705,1500),(18.4,1705,1500),(18.9,1655,1500),(20.9,1655,1500),(21.6,1574,1500),(22.62,1574,1500),(22.78,1690,1500),(26.0,1690,1500),(27.5,1600,1500),(29.4,1600,1500),(30.1,1556,1500),(32.9,1556,1500),(33.6,1640,1500),(34.6,1640,1500),(35.2,1618,1500),(35.7,1640,1500),(45.9,1640,1500),(49.4,985,1300),(60,985,1300)]
for i in range(0,round(49.6*30)):
    t=i*F; x,y=way(W1,t)
    pull=150*bump(t,11.0,.3,.55,.35)+165*bump(t,12.1,.18,.75,.25)+(20*math.sin(17*t)*bump(t,12.3,.1,.5,.1))+55*bump(t,22.8,.15,1.3,.8)+70*bump(t,38.9,.4,2.6,.9)
    tilt=4*bump(t,11.05,.3,.5,.3)+6*bump(t,12.1,.18,.75,.25)+2.5*bump(t,12.3,.1,.5,.1)*math.sin(17*t)
    reach=17*bump(t,22.05,.4,.10,.08)+15*bump(t,28.4,.7,.6,.4)+21*bump(t,30.1,.5,1.0,.15)
    feel=10*bump(t,18.0,.3,1.6,.5)+13*bump(t,27.4,.5,1.0,.4)-9*bump(t,24.4,.4,.9,.4)
    look=7*bump(t,12.9,.3,.5,.3)-5*bump(t,13.7,.2,.4,.3)+8*bump(t,17.5,.2,.8,.3)+7*bump(t,24.5,.25,.7,.3)-6*bump(t,32.0,.2,.4,.2)+8*bump(t,33.7,.2,.6,.2)+8*bump(t,36.8,.3,1.6,.4)+9*bump(t,43.6,.4,1.7,.4)
    hop=22*math.sin(math.pi*max(0,min(1,(t-22.62)/.17)))
    A.pose(i,x,y,pull=pull,reach=reach,feel=feel,look=look,hop=hop,cower=bump(t,22.8,.15,1.4,.7)+bump(t,38.6,.4,2.9,.9),tilt=tilt,sink=4*bump(t,38.9,.4,2.6,.9))
# the big shell: lies, answers a knock, is rolled away
SK=.34; FAC={1:1.36,2:1.0,3:1.18,4:1.27}
for k in (1,3,4): cast(f"roll{k}",f"hermit-shell-{k}",3)
cast("roll2","hermit-shell-2",3); cast("lies","hermit-lies-2",3); cast("big-sh","hermit-shade",1); cast("big-sh2","hermit-shade",1); cast("big-sh3","hermit-touch",2)
C0=(1250,1500-112); C1=(815,1290-112*P(1290))
def bigshade(i,x,g,k,dim=1): put(i,"big-sh",None,"move",(x-6,g-7*k),.6); put(i,"big-sh",None,"scale",(1.02*k*.40,.72*k*.40),.004); put(i,"big-sh2",None,"move",(x-10,g-24*k),.6); put(i,"big-sh2",None,"scale",(1.35*k*.40,1.1*k*.40),.004); put(i,"big-sh3",None,"move",(x-2,g-1*k),.6); put(i,"big-sh3",None,"scale",(.27*k,.13*k),.003)
fade(0,"lies",1); fade(0,"big-sh",1); fade(0,"big-sh2",1); fade(0,"big-sh3",1)
for i in range(0,round(39.0*30)):
    t=i*F; rock=3.4*math.exp(-3.2*(t-30.75))*math.sin(9*(t-30.75)) if t>30.75 else 0; rock+=1.2*math.exp(-6*(t-22.5))*math.sin(14*(t-22.5)) if t>22.5 else 0
    put(i,"lies",None,"move",(C0[0]-rock*1.2,C0[1]),.3); put(i,"lies",None,"scale",(SK,SK),.01); put(i,"lies",None,"turn",4-rock,.08)
bigshade(0,C0[0],1500,1)
prev="lies"
for i in range(round(39.0*30),round(43.4*30)):
    t=i*F
    a=e(t,39.0,.9); b=e(t,40.2,2.9); x=C0[0]+75*a-(C0[0]+75-C1[0])*b; g=1500+22*a-(1522-1290)*b; k=P(g)
    ang=(75*a-(C0[0]+75-C1[0])*b)/(140*.9)*57.3*1.0            # clockwise when it goes right
    tot=-(C0[0]+75-C1[0])/(140*.9)*57.3+75/(140*.9)*57.3; full=round(tot/360)*360; ang=ang*full/tot if tot else 0
    q=(ang+45)%360; v=[2,3,4,1][int(q//90)%4]; tr=(q%90)-45
    n=f"roll{v}" if t<43.35 else "roll2"
    if n!=prev: fade(T(i),prev,0); fade(T(i),n,1); prev=n
    put(i,n,None,"move",(x,g-112*k-10*abs(math.sin(math.radians(ang*2)))*k*(1-e(t,42.6,.5))),.3); put(i,n,None,"scale",(SK*FAC[v]*k,)*2,.002); put(i,n,None,"turn",tr*(1-.0) if t<43.0 else tr*(1-e(t,43.0,.3)),.2); bigshade(i,x,g,k)
i=round(43.4*30); fade(T(i),prev,0); fade(T(i),"lies",1); old.pop(("lies",None,"move"),None); put(i,"lies",None,"move",C1,0); put(i,"lies",None,"scale",(SK*P(1290),)*2,0); put(i,"lies",None,"turn",4,0)
fade(57.0,"lies",0); fade(57.0,"big-sh",0); fade(57.0,"big-sh2",0); fade(57.0,"big-sh3",0)
# act 2: its back to the opening; out of the old one, into the new one
B=Crab("b","hermit-old",4); B.show(49.6,53.45); D_=Crab("d","hermit-bare",4); D_.show(53.45,57.0)
G=1296
for i in range(round(49.6*30),round(53.45*30)):
    t=i*F; x=1034-22*e(t,53.0,.4)+8*bump(t,50.2,.2,.3,.2)
    B.pose(i,x,G,face=-1,look=8*bump(t,49.9,.2,.5,.2)-6*bump(t,50.6,.15,.4,.2)+7*bump(t,53.0,.1,.3,.1),cower=.35,tilt=5*e(t,53.05,.35),trail=False)
for i in range(round(53.45*30),round(57.0*30)):
    t=i*F; u=e(t,53.62,.42); q=e(t,54.1,.75); x=1012-100*u-34*q
    D_.pose(i,x,G-30*math.sin(math.pi*u)-26*q,face=-1,cower=1*u,pull=120*q,look=5*bump(t,54.4,.1,.3,.2),trail=False,tilt=-14*u*(1-.5*q),skip=("scale",))
    kk=D_.k*P(G)*(1-.30*q); put(i,"d",None,"scale",(-kk,kk),.002)
for n in ("d-sh","d-sh2","d-sh3","d-sh4"): fade(54.0,n,1); fade(54.3,n,0,"linear")
# the old house falls to the side; the wave takes it along
cast("empty","hermit-empty",3); cast("empty-sh","hermit-shade",1)
fade(53.45-.006,"empty",1)
OK=.42*.40*P(G)
for i in range(round(53.45*30),round(54.6*30)):
    t=i*F; u=min(1,(t-53.45)/.36); r=e(t,53.8,.6); put(i,"empty",None,"move",(990+170*sm(u)+40*r,1150-30*math.sin(math.pi*u)+118*u*u),.3); put(i,"empty",None,"scale",(OK,OK),.01); put(i,"empty",None,"turn",12+70*u+26*r,.2)
E1=(1850,1540); ek=.42*.40*P(1590)*1.15
i=round(57.6*30); put(i,"empty",None,"move",E1,0); put(i,"empty",None,"scale",(ek,ek),0); put(i,"empty",None,"turn",-24,0); fade(57.6,"empty-sh",1); put(i,"empty-sh",None,"move",(E1[0]-4,E1[1]+66),0); put(i,"empty-sh",None,"scale",(.40,.34),0)
# act 3: the water goes back, the shell lies still, then feet
N=Crab("n","hermit-new",4); GN=1470; CN=(1330,GN-88); cast("still","hermit-lies-3",3); cast("n0","hermit-shade",1)
fade(57.6,"still",1); i=round(57.6*30); put(i,"still",None,"move",CN,0); put(i,"still",None,"scale",(SK*1.18*P(GN),)*2,0)
for j in range(round(64.4*30),round(66.0*30)):
    t=j*F; put(j,"still",None,"turn",1.5*math.sin(16*t)*bump(t,64.6,.1,.25,.15)+2.2*math.sin(15*t)*bump(t,65.5,.1,.3,.1),.05)
fade(57.6,"n0",1); put(i,"n0",None,"move",(CN[0]-8,GN-6),0); put(i,"n0",None,"scale",(.46,.30),0); fade(68.9,"n0",1); fade(69.6,"n0",0,"linear"); cast("n1","hermit-touch",2); fade(57.6,"n1",1); put(i,"n1",None,"move",(CN[0]+10,GN-3),0); put(i,"n1",None,"scale",(.25,.13),0); fade(68.6,"n1",1); fade(69.2,"n1",0,"linear"); cast("e1","hermit-touch",2); fade(57.6,"e1",1); put(i,"e1",None,"move",(E1[0]+4,E1[1]+72),0); put(i,"e1",None,"scale",(.22,.13),0)
fade(66.0-.006,"still",0); fade(66.0-.006,"n",1); fade(200 if False else 78-.006,"n",0)
for n in ("n-sh","n-sh2","n-sh3","n-sh4"): fade(68.8,n,0); fade(69.6,n,1,"linear"); fade(78-.006,n,0)
kn=.40*P(GN); HC=(763-640,496-925)   # the middle of the house, from the ground point of the figure
WN=[(66,0),(70.4,0),(72.4,-105),(74.6,-265),(75.2,-265),(78,-470)]
for i in range(round(66.0*30),round(78*30)):
    t=i*F; out=.34*e(t,66.1,.7)-.10*e(t,67.0,.2)+.30*e(t,67.6,.6)+.46*e(t,68.6,.8); th=-56*(1-e(t,68.5,1.0)); up=e(t,68.5,1.0)
    dx=way(WN,t)[0]; s_=1-out; k=kn
    # the middle of the house stays where the shell lay, and rises when the crab stands up
    a=math.radians(th); hx=(HC[0]*math.cos(a)-HC[1]*math.sin(a))*k; hy=(HC[0]*math.sin(a)+HC[1]*math.cos(a))*k
    rest=(CN[0],CN[1]); stand=(CN[0],GN+HC[1]*k); cx,cy=rest[0]+(stand[0]-rest[0])*up,rest[1]+(stand[1]-rest[1])*up
    N.pose(i,cx-hx+dx,GN,shade=up>.6,skip=("move","house","leg","back","claw"),look=7*bump(t,66.9,.2,.5,.2)+6*bump(t,69.8,.2,.6,.2)-5*bump(t,74.6,.2,.3,.2))
    ph=N.phase; put(i,"n",None,"move",(cx-hx+dx,cy-hy-2.4*N.mv*abs(math.sin(ph))),.3); put(i,"n",None,"turn",th+1.0*N.mv*math.sin(2*ph),.1)
    # the body lies in the house and comes out of it
    bx,by=(300*s_,95*s_); put(i,"n","body","move",(bx,by),.6)
    for h in ("house","hollow"): put(i,"n",h,"move",(-bx,-by),.6)
    g=1-.62*min(1,s_*1.25)
    for q in ("leg","back","claw","leg_far","back_far","horn1","horn2","horn3","horn4"): put(i,"n",q,"scale",(g,g),.01)
    put(i,"n",None,"scale",(k,k),.002) if False else None
    put(i,"n","leg","turn",15*N.mv*math.sin(ph)-46*s_,.35); put(i,"n","back","turn",13*N.mv*math.sin(ph+math.pi)+40*s_,.35); put(i,"n","claw","turn",2.5*N.mv*math.sin(ph+1)-20*s_,.35)
# the end: a smaller crab, and the small old house
Z=Crab("z","hermit-small",6,k=.225); Z.show(78,L+1); GZ=1606
WZ=[(78,2560),(81.6,2200),(82.7,2200),(83.4,2140),(84.2,2140),(84.9,2096),(100,2096)]
for i in range(round(78*30),round(L*30)):
    t=i*F; x=way([(a,b,GZ) for a,b in WZ],t)[0]
    Z.pose(i,x,GZ,look=8*bump(t,81.7,.2,.6,.3),feel=12*bump(t,81.8,.3,1.4,.5),reach=16*e(t,85.0,.45),trail=True)
# marks of feet, until the water takes them
for j,(t,x,y,k) in enumerate(marks):
    n=f"mark{j}"; cast(n,f"hermit-mark-{j%3+1}",-10,(round(x),round(y)),round(.40*k,3)); fade(t,n,.9); w=swept(x,y,t)
    if w and w<L: fade(w,n,.9); fade(w+.15,n,0,"linear")
seen={}
for k in s.keys:   # a later fade at 0 s takes the place of the first
    if k["t"]==0 and "fade" in k: seen[k["who"]]=k
s.keys=[k for k in s.keys if not (k["t"]==0 and "fade" in k and seen[k["who"]] is not k)]
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),len(marks))
