"""It writes the scene `quiet-swallows` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=34; F=1/30; r=random.Random(394)
s=Sc("nest","bg-quay-men",394,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z,pin=(0,0),at=None,sc=1): s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":list(at or pin),"scale":sc,"pin":list(pin),"z":z})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
OPEN,LAG,COME,HOLD,LEAVE=9.6,.17,11.4,.5,13.7
SHUT,LAST=16.6,23.4
fr=lambda t:round(round(t/F)*F-.006,3)
OPEN,LAG2,COME,FEED,AWAY,LEAVE,SHUT,LAST=map(fr,(OPEN,OPEN+LAG,COME,COME+HOLD,LEAVE,LEAVE+.17,SHUT,LAST))
cast("place","nest-place",-60)
TWO,ONE,PAR=(1330,1040),(1700,1085),(1960,1330)
cast("beg2","nest-beg-two",2,TWO); cast("wait2","nest-wait-two",2,TWO); cast("last","nest-beg-last",3,ONE); cast("beg1","nest-beg-one",4,ONE); cast("wait1","nest-wait-one",4,ONE)
cast("land","nest-land",5,(1400,1060)); cast("landp","nest-land-parent",6,PAR); cast("feed","nest-feed",5,(1400,1060)); cast("feedp","nest-feed-parent",6,PAR)
air=json.load(open(R+"assets/nest-parent-air/nest-parent-air.rig.json"))["parts"][0]["pin"]; cast("air","nest-parent-air",7,air,(2100,900),4)
def show(who,spans):
    key(0,who,"fade",1 if spans and spans[0][0]==0 else 0,"step")
    for a,b in spans:
        if a>0: key(a,who,"fade",1,"step")
        if b<L: key(b,who,"fade",0,"step")
show("wait2",[(0,OPEN),(SHUT,L)]); show("wait1",[(0,LAG2),(LAST,L)])
show("beg2",[(OPEN,COME),(LEAVE,SHUT)]); show("beg1",[(LAG2,COME),(LEAVE,SHUT)]); show("last",[(SHUT,LAST)])
show("land",[(COME,FEED),(AWAY,LEAVE)]); show("landp",[(COME,FEED),(AWAY,LEAVE)]); show("feed",[(FEED,AWAY)]); show("feedp",[(FEED,AWAY)])
show("air",[(fr(COME-2*F),COME),(LEAVE,fr(LEAVE+2*F))])
for t,m in ((0,(900,1500)),(fr(COME-2*F),(620,1000)),(fr(COME-F),(250,400)),(COME,(0,0)),(LEAVE,(230,360)),(fr(LEAVE+F),(640,1020))): key(t,"air","move",m if isinstance(m,list) else list(m),"step")
# waiting: each one breathes at its own pace, and now and then one shifts its weight
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def calm(who,t0,t1,per,a,sh):
    t=t0; k=0
    while t<t1-.05: key(t,who,"scale",[1,round(1+(a if k%2 else 0)*r.uniform(.8,1.15),4)],"inout"); t+=per/2*r.uniform(.88,1.14); k+=1
    key(t0,who,"turn",0,"inout"); v=0
    for q,w,d in sh:
        if t0<q<t1: key(q,who,"turn",v,"inout"); v=w; key(q+d,who,"turn",v,"inout")
calm("wait2",0,OPEN-.14,1.9,.007,[(3.1,.5,.35),(6.6,-.2,.45)]); calm("wait1",0,LAG2-.14,1.5,.009,[(2.2,-.9,.3),(5.2,.7,.35),(7.9,0,.3)])
# a beak opens: a small dip, then up in three pictures, a hair too high, and still
def up(who,old,t,q):
    key(t-.13,old,"scale",[1,1],"inout"); key(t-F,old,"scale",[1,.982],"inout")
    for j,v in enumerate((.86,.95,1.012,1.015,1.006,1)): key(t+j*F,who,"scale",[1,v])
up("beg2","wait2",OPEN,0); up("beg1","wait1",LAG2,0)
def beg(who,t0,t1,a,per):  # uneven, each on its own
    t=t0; k=1; key(t,who,"turn",0,"inout")
    while t<t1-.3: t+=per*r.uniform(.7,1.35); key(min(t,t1),who,"turn",round(k*a*r.uniform(.5,1),2),"inout"); k=-k
    # and a stretch
beg("beg2",OPEN+.2,COME,.8,.34); beg("beg1",LAG2+.2,COME,1.4,.27)
key(LEAVE,"beg2","turn",1.2,"inout"); key(LEAVE,"beg1","turn",2.0,"inout"); key(LEAVE,"beg2","scale",[1,1.012],"inout"); key(SHUT-1.2,"beg2","scale",[1,1],"inout")
beg("beg2",LEAVE+.7,SHUT-.3,.5,.5); beg("beg1",LEAVE+.8,SHUT-.3,.9,.42); key(SHUT,"beg1","turn",0,"inout"); key(SHUT,"beg2","turn",0,"inout")
# the parent: wings still move when it takes hold, a push down into the beak, twice
for j,(a,b) in enumerate(((3.2,1.0),(1.4,1.02),(-.6,.985),(.9,1.01),(-.3,.995),(0,1))): key(COME+j*2*F,"landp","turn",a); key(COME+j*2*F,"landp","scale",[b,1])
for j,a in enumerate((0,-1,.6,0)): key(COME+j*2*F,"land","turn",a*.5)
f=FEED
for t,a,m in ((0,.8,(8,-4)),(.2,-.7,(-7,5)),(.42,.3,(2,0)),(.62,-.9,(-10,7)),(1.0,-.7,(-8,5)),(1.3,.5,(5,-3)),(1.75,.7,(8,-4))): key(f+t,"feedp","turn",a,"inout"); key(f+t,"feedp","move",list(m),"inout")
for t,a in ((0,-.3),(.2,.35),(.42,0),(.62,.45),(1.0,.35),(1.3,-.2),(1.75,-.4)): key(f+t,"feed","turn",a,"inout")
for j,a in enumerate((0,1.5,3.5,6)): key(AWAY+j*2*F,"landp","turn",a); key(AWAY+j*2*F,"landp","move",[4*j*j,2*j*j])
# two beaks close at once, small settle; the last one waits a long time
key(SHUT,"wait2","scale",[1,1.05]); key(SHUT+F,"wait2","scale",[1,1.018]); key(SHUT+3*F,"wait2","scale",[1,.99]); key(SHUT+.3,"wait2","scale",[1,1],"inout"); 
calm("wait2",SHUT+.5,L,2.1,.007,[(20.3,.4,.4),(27.6,-.1,.5)])
key(SHUT,"last","turn",0,"inout"); 
for t,a in ((17.9,.0),(18.2,1.6),(19.6,1.4),(19.9,-.6),(21.6,-.4),(22.0,.7),(LAST-.25,.5),(LAST-F,-.6)): key(t,"last","turn",a,"inout")
t=SHUT;k=0
while t<LAST-.6: key(t,"last","scale",[1,1+(.008 if k%2 else 0)],"inout"); t+=.62*r.uniform(.85,1.2); k+=1
key(LAST-.3,"last","scale",[1,1],"inout"); key(LAST-F,"last","scale",[1,.96],"inout")
key(LAST,"wait1","scale",[1,1.05]); key(LAST+F,"wait1","scale",[1,1.02]); key(LAST+3*F,"wait1","scale",[1,.988]); key(LAST+.3,"wait1","scale",[1,1],"inout")
calm("wait1",LAST+.5,L,1.7,.009,[(29.0,-.8,.3),(31.4,-.2,.4)])
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
