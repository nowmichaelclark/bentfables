"""It writes the scene `quiet-cabin` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
L=50; r=random.Random(17)
s=Sc("cabin","bg-ga-cabin",101,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=56"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1160,850],1.28),(8,[1240,900],1.22),(21,[1750,1440],2.35),(34,[1740,1430],2.45),(46,[1440,1080],1.03),(L,[1440,1080],1.01)]]
B="../assets/bg-ga-cabin/bg-ga-cabin.rig.json"; k=2880/747
def rig(n): return f"../assets/{n}/{n}.rig.json"
def wind(t): return .6+.9*math.exp(-((t-6)/3)**2)+.8*math.exp(-((t-31)/4)**2)+.6*math.exp(-((t-44)/3)**2)
for n,pts,pin,a in [("bough-left",[(0,40),(120,50),(118,130),(110,200),(60,215),(0,190)],(-10,120),.7),("bough-right",[(560,70),(747,50),(747,215),(690,225),(600,205),(545,185),(530,160)],(760,120),.75),("tops",[(200,0),(560,0),(540,95),(400,108),(200,105)],(380,240),.45),("bush",[(0,320),(80,325),(104,400),(100,470),(0,480)],(40,500),.7),("corner",[(640,0),(747,0),(747,60),(650,60)],(760,-20),.6)]:
    q=[round(v*k) for v in pin]; s.d["cast"].append({"name":n,"rig":B,"at":q,"pin":q,"z":-40,"inside":{"points":[[round(x*k),round(y*k)] for x,y in pts]}}); t=0;i=0
    while t<L: w=wind(t); s.put(t,n,None,"turn",a*w*(1 if i%2 else -1)*(.5+.5*r.random())); s.put(t,n,None,"scale",[round(1+.005*w*(i%2),4),1]); t+=1.3+.8*r.random(); i+=1
def sheet(n,at,kk,pin,z,**x): s.d["cast"].append({"name":n,"rig":rig(n),"at":at,"scale":kk,"pin":pin,"z":z,**x})
sheet("cabin-dark",[1440,1080],4,[360,270],0); sheet("cabin-spill",[1800,1560],1,[650,600],2); sheet("cabin-fire",[1800,1560],1,[650,600],3)
for t,v in [(0,.50),(12,.66),(26,.86),(38,.93),(L,.96)]: s.put(t,"cabin-dark",None,"fade",v)
# somebody in the room, one time
sheet("cabin-someone",[1500,1720],.72,[400,960],4,inside={"points":[[1684,1070],[1852,1074],[1858,1672],[1716,1630]]})
s.put(0,"cabin-someone",None,"fade",.9); 
for t,x in [(0,-260),(29.0,-260),(29.8,20),(30.6,290),(31.4,560),(32.2,820)]: s.put(t,"cabin-someone",None,"move",[x,round(9*math.sin(x*.05))])
def shade(t): return .30*math.exp(-((t-30.8)/.8)**2)   # it stands in the light
LIT=9.5; t=0
def base(t):
    if t<LIT: return 0
    if t<LIT+.5: return .55
    if t<LIT+1.1: return .28
    return .42+.5*min(1,(t-LIT-1)/7)
for n in("cabin-fire","cabin-spill"): s.put(0,n,None,"fade",0); s.put(LIT-.12,n,None,"fade",0)
t=LIT
while t<L:
    f=r.uniform(-1,1); b=base(t); g=b*(1+.13*f)*(1-shade(t))
    s.put(t,"cabin-fire",None,"fade",min(1,g*1.05)); s.put(t,"cabin-spill",None,"fade",min(1,g*(.25+.75*min(1,max(0,(t-8)/16)))*(1+.05*f)))
    t+=.13+.22*r.random()
# smoke: each wisp stands with its thin foot in the chimney, then the air takes it
def night(t): return min(1,max(0,(t-6)/26))
N=8
for i in range(N):
    m=f"smoke{i+1}"; s.d["cast"].append({"name":m,"rig":rig(f"steam-wisp-{[2,4,1,2,4,3,2,4][i]}"),"at":[602,262],"scale":[1,1],"pin":[260,990],"z":1}); s.put(0,m,None,"fade",0)
    life=8.8; t=-life+life*i/N
    while t<L:
        l=life*r.uniform(.92,1.08); full=(.80-.60*night(t+l/2))*r.uniform(.88,1.08); fl=-1 if r.random()<.35 else 1; x0=r.uniform(-34,34); w=wind(max(0,t+l/2)); lean=r.uniform(-5,5)
        for u,sw,sh,fd,mx,my,tn in [(0,.34,.20,0,0,8,30),(.16,.46,.34,.85,0,0,44),(.42,.60,.50,1,6,-2,57),(.68,.82,.64,.55,70,-16,65),(1,1.15,.78,0,250,-40,72)]:
            tt=t+u*l
            if tt<0: continue
            s.put(tt,m,None,"scale",[round(fl*sw,3),round(sh,3)]); s.put(tt,m,None,"move",[round(x0+mx*(.7+.5*w)),round(my)]); s.put(tt,m,None,"turn",round(min(80,tn+lean+7*(w-.6)),1)); s.put(tt,m,None,"fade",round(full*fd,3))
        t+=l+.05
# no two keys at one time
seen={}
for q in s.keys: seen[(q["t"],q["who"],next(c for c in("turn","move","scale","fade") if c in q))]=q
s.keys=list(seen.values()); s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
