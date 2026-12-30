"""It writes the scene `quiet-school` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=43; r=random.Random(23)
s=Sc("school","bg-schoolroom",102,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=60"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1774,790],3.9),(6,[1774,790],3.9),(10.5,[985,1040],3.0),(17,[985,1040],3.0),(24.5,[1440,1080],1.0),(L,[1440,1080],1.0)]]
B="../assets/bg-schoolroom/bg-schoolroom.rig.json"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def copy(n,pts,pin,z=-40): s.d["cast"].append({"name":n,"rig":B,"at":pin,"pin":pin,"z":z,"inside":{"points":pts}})
DOOR=29.5
def draught(t): return 0 if t<DOOR+.5 else (1-math.exp(-(t-DOOR-.5)/.5))*math.exp(-(t-DOOR-.5)/7)
def lin(who,ch,f,step,part=None):
    t=0
    while t<=L: s.put(t,who,part,ch,f(t)); s.keys[-1]["ease"]="linear"; t+=step
# the pendulum: a second to each side
copy("pendulum",[[1763,798],[1784,798],[1788,811],[1774,824],[1759,811]],[1774,700]); lin("pendulum","turn",lambda t:2.4*math.sin(math.pi*t),.1)
# two lamps on their chains
for n,pin,box in [("lamp-left",[883,400],[[868,404],[898,404],[902,560],[950,600],[960,690],[806,690],[816,600],[864,560]]),("lamp-right",[2122,395],None)]:
    if box is None: box=[[x+1239,y-6] for x,y in [[868,404],[898,404],[902,560],[950,600],[960,690],[806,690],[816,600],[864,560]]]
    copy(n,box,pin); ph=0 if n=="lamp-left" else 1.1
    lin(n,"turn",lambda t,ph=ph:.10*math.sin(t*2.0+ph)+2.3*draught(t)*math.sin((t-DOOR)*3.1+ph),.12)
# curtains and flag
for n,pts,pin,a,sc in [("curtain-front",[[0,800],[165,800],[190,1250],[0,1270]],[80,800],.5,.012),("curtain-back",[[402,880],[582,880],[588,1168],[402,1180]],[490,880],.4,.012),("flag",[[450,790],[500,790],[520,1160],[440,1160],[430,1080]],[482,760],.35,.006)]:
    copy(n,pts,pin,-39 if n=="flag" else -40); t=0;i=0
    while t<L: w=1+3.2*draught(t); s.put(t,n,None,"turn",a*w*(1 if i%2 else -1)*(.4+.6*r.random())); s.put(t,n,None,"scale",[round(1+sc*w*r.uniform(-1,1),4),1]); t+=(1.6+.9*r.random())/(w**.4); i+=1
def sheet(n,z,at=None): s.d["cast"].append({"name":n,"rig":rig(n),"at":at or [0,0],"scale":4 if n=="school-dark" else 1,"pin":[0,0] if n=="school-dark" else json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"],"z":z})
sheet("school-dark",0); sheet("school-sun",1); sheet("school-door-thin",2); sheet("school-door",3)
for t,v in [(0,.74),(8,.76),(16,.70),(26,.52),(36,.38),(L,.33)]: s.put(t,"school-dark",None,"fade",v)
for t,v in [(0,0),(14,0),(25,.85),(L,.95)]: s.put(t,"school-sun",None,"fade",v)
for t,v in [(0,0),(DOOR,0),(DOOR+.5,.85),(DOOR+1.3,.5),(DOOR+2,0)]: s.put(t,"school-door-thin",None,"fade",v)
for t,v in [(0,0),(DOOR+.45,0),(DOOR+1.7,1),(L,1)]: s.put(t,"school-door",None,"fade",v)
# the child comes into the door, stops, looks at the clock, and takes one more step
s.d["cast"].append({"name":"child","rig":rig("school-child"),"at":[1640,2215],"scale":1,"pin":[410,850],"z":4,"inside":{"points":[[1300,2200],[2040,2200],[1790,1440],[1720,1130],[1440,1130],[1450,1440]]}})
C=DOOR+2.4
for t,x,y in [(0,30,800),(C,30,800),(C+.55,24,640),(C+.9,20,615),(C+1.45,12,440),(C+1.8,8,415),(C+2.4,2,270),(C+6.0,0,266),(C+6.6,-6,200),(C+7.1,-4,174),(L,-6,172)]: s.put(t,"child",None,"move",[x,y])
for t,v in [(0,0),(C-.1,0),(C+.4,.84),(L,.84)]: s.put(t,"child",None,"fade",v)
for t,v in [(0,0),(C,1.4),(C+.6,-1.4),(C+1.5,1.4),(C+2.5,0),(C+6.0,0),(C+6.5,-1.6),(C+7.2,.2),(L,0)]: s.put(t,"child",None,"turn",v)
for t,v in [(0,0),(C+3.0,0),(C+3.8,9),(C+5.2,8),(C+5.9,0),(C+7.4,0),(C+8.4,-5),(L,-4)]: s.put(t,"child","head","turn",v)
# the kettle
for i in range(5):
    m=f"steam{i+1}"; s.d["cast"].append({"name":m,"rig":rig(f"steam-wisp-{[2,4,1,3,2][i]}"),"at":[893,1072],"scale":[1,1],"pin":[260,985],"z":5}); s.put(0,m,None,"fade",0)
    life=4.6; t=.1+life*i/5
    while t<L:
        l=life*r.uniform(.88,1.12); fl=-1 if r.random()<.5 else 1; g=r.uniform(.85,1.15); w=draught(t+l*.6); f=.72*(1-.4*min(1,t/40))
        for u,sw,sh,fd,up in [(0,.35,.25,0,0),(.3,.62,.55,1,.12),(.65,.85,.85,.75,.45),(1,1.1,1.1,0,1)]:
            s.put(t+u*l,m,None,"scale",[round(fl*.26*g*sw,3),round(.24*g*sh,3)]); s.put(t+u*l,m,None,"move",[round((r.uniform(-6,8)+70*w)*up),round(-70*up)]); s.put(t+u*l,m,None,"turn",round(28*w*up,1)); s.put(t+u*l,m,None,"fade",round(f*fd,3))
        t+=l+.05
seen={}
for q in s.keys: seen[(q["t"],q["who"],next(c for c in("turn","move","scale","fade") if c in q))]=q
s.keys=list(seen.values()); s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
