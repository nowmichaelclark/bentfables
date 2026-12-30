"""It writes the scene `quiet-kettle` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
L=48; r=random.Random(5)
s=Sc("kettle","bg-kitchen",97,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=58"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1240,800],2.05),(3.5,[1262,812],2.0),(14,[2260,1190],2.45),(30,[2350,1190],2.95),(L,[1440,1080],1.02)]]
B="../assets/bg-kitchen/bg-kitchen.rig.json"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def copy(n,pts,pin,z=-40): s.d["cast"].append({"name":n,"rig":B,"at":pin,"pin":pin,"z":z,"inside":{"points":pts}})
def boil(t): return 0 if t<4 else min(1,(t-4)/16)          # how hard it boils
def day(t): return min(1,max(0,(t-10)/30))
# curtains, valance, ribbon, towel: the photo again, a small turn
O=(950,350)
def P(l): return [[x+O[0],y+O[1]] for x,y in l]
for n,pts,pin,a,sc in [("curtain-left",[(78,140),(250,140),(205,330),(130,470),(100,520),(78,420)],(130,120),.8,.022),("curtain-right",[(280,145),(455,140),(455,415),(400,480),(330,400)],(400,120),.8,.022),("valance",[(74,58),(456,58),(460,160),(74,160)],(265,56),.2,.012),("ribbon",[(232,505),(306,505),(312,620),(236,628)],(270,512),2.6,.03)]:
    copy(n,P(pts),list(P([pin])[0]),-40 if n!="valance" else -39); t=0;i=0
    while t<L: s.put(t,n,None,"turn",a*(1 if i%2 else -1)*(.5+.5*r.random())); s.put(t,n,None,"scale",[round(1+sc*r.uniform(-1,1),4),1]); t+=1.5+.9*r.random(); i+=1
copy("towel",[[1764,1062],[1834,1062],[1846,1442],[1764,1420]],[1800,1066]); s.wave("towel",None,"turn",0,.35,4.4)
# lids: they tremble when it boils
copy("pot-lid",[[2082,1198],[2175,1176],[2215,1176],[2314,1212],[2300,1221],[2190,1218],[2082,1207]],[2090,1210]); copy("kettle-lid",[[2438,1274],[2470,1255],[2498,1232],[2520,1232],[2536,1252],[2536,1279],[2480,1277]],[2440,1276])
t=13.
while t<L:
    b=boil(t); n=r.randint(2,5)
    for i in range(n):
        for who,k in (("kettle-lid",1.),("pot-lid",.38)):
            s.put(t,who,None,"turn",round((-k*b*r.uniform(.5,1.2)) if i%2==0 else 0,3))
        t+=.09+.05*r.random()
    s.put(t,"kettle-lid",None,"turn",0); s.put(t,"pot-lid",None,"turn",0); t0=t; t+=.5+2.2*r.random()*(1.3-b)
    s.put(t-.05,"kettle-lid",None,"turn",0); s.put(t-.05,"pot-lid",None,"turn",0)
# light
for n,z in (("kitchen-dark",0),("kitchen-stove-dark",1),("kitchen-pane-dark",2)): s.d["cast"].append({"name":n,"rig":rig(n),"at":[1440,1080],"scale":4,"pin":[360,270],"z":z})
for t,v in [(0,1),(9,.97),(22,.72),(34,.38),(L,.05)]: s.put(t,"kitchen-dark",None,"fade",v)
for t,v in [(0,1),(3,1),(16,.45),(28,0)]: s.put(t,"kitchen-pane-dark",None,"fade",v)
t=0
while t<L: s.put(t,"kitchen-stove-dark",None,"fade",max(0,(1-day(t))*(.42+.13*r.uniform(-1,1)))); t+=.16+.22*r.random()
# steam: some wisps at a time, each climbs, grows and goes
def steam(who,at,n,t0,life,w,h,rise,full,z):
    for i in range(n):
        m=f"{who}{i+1}"; fig=f"steam-wisp-{[2,4,1,3][i%4]}"
        s.d["cast"].append({"name":m,"rig":rig(fig),"at":list(at),"scale":[.1,.1],"pin":[260,985],"z":z})
        s.put(0,m,None,"fade",0); t=t0+life*i/n
        while t<L:
            l=life*r.uniform(.85,1.15); b=boil(t+1); f=full*b*(1-.25*day(t)); g=(.55+.45*b)*r.uniform(.85,1.15); fl=-1 if r.random()<.5 else 1
            dx=r.uniform(-16,22); x0=r.uniform(-1,1)*(w*90 if who=="pot" else 3)
            ks=[(0,.35,.25,0,0),(.3,.62,.55,1,.12),(.65,.85,.85,.75,.45),(1,1.1,1.1,0,1)]
            for u,sw,sh,fd,up in ks:
                s.put(t+u*l,m,None,"scale",[round(fl*10*w*g*sw,3),round(10*h*g*sh,3)]); s.put(t+u*l,m,None,"move",[round(x0+dx*up,1),round(-rise*g*up,1)]); s.put(t+u*l,m,None,"fade",f*fd)
            t+=l+.04
steam("spout",(2440,1262),6,4.5,4.2,.42,.46,120,.9,6)
steam("lid",(2505,1256),3,15,3.4,.26,.2,60,.4,5)
steam("pot",(2200,1212),5,9,4.8,.6,.4,100,.5,4)
s.d["cast"].append({"name":"sun","rig":rig("kitchen-sun"),"at":[1690,960],"scale":[1.05,1.25],"pin":[280,260],"z":3})
for t,v,x in [(0,0,40),(30,0,40),(37,.16,20),(43,.42,6),(L,.46,-6)]: s.put(t,"sun",None,"fade",v); s.put(t,"sun",None,"move",[x,round(-x*.5)])
s.n="kettle"; s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
