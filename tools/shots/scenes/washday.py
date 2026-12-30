"""It writes the scene `quiet-washday` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
q=2880/5248; X0=90; k=5.431; L=45; r=random.Random(17)
def st(x,y): return [round((x*k-X0)*q),round(y*k*q)]
s=Sc("x","bg-washday",98,L,quiet=False,bgk=1.0,depth=1); s.n="washday"; s.d["music"]["request"]="bpm=68"
c=lambda x,y:st(x,y)
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[770,960],1.95),(9,[800,970],1.9),(20,c(440,385),2.05),(28,c(455,380),1.95),(35.5,[1440,1030],1.08),(L,[1440,1040],1.05)]]
for n in ("wash-line","wash-arms"):
    m={"name":n,"rig":f"../assets/{n}/{n}.rig.json","at":[round(-X0*q),0],"scale":round(q,5),"z":3 if n=="wash-line" else 4}
    if n=="wash-arms": m["inside"]={"points":[c(x,y) for x,y in [(340,290),(470,290),(470,463),(452,462.5),(430,465),(398,464),(340,464)]]}
    s.d["cast"].append(m)
G=36.4
def wind(t): return .38+.4*math.exp(-((t-4.5)/2.2)**2)+.3*math.exp(-((t-14)/2.5)**2)+(1.35*math.exp(-((t-G)/1.1)**2) if t<G else 1.35*math.exp(-((t-G)/2.3)**2))-(.08 if t>G+6 else 0)
W="wash-line"

# one wave that runs down each cloth: every strip repeats the one above, later
for name,N,A,per,ph,lag in (("sheet",7,.9,3.0,.5,.17),("sock",3,2.6,1.7,2.3,.13),("cloth",5,1.15,2.3,2.6,.14),("towel",5,1.25,2.1,3.0,.13)):
    wob=[r.uniform(0,6.28) for _ in range(3)]
    def f(t): a=wind(max(0,t-ph)); w=6.283/per; return a*(.35+.8*math.sin(w*t+wob[0])+.35*math.sin(1.63*w*t+wob[1])+.2*math.sin(2.7*w*t+wob[2]))
    for i in range(N):
        part=name if i==0 else f"{name}_{i+1}"; t=0
        while t<=L+.01:
            u=t-i*lag; g=(.8+.22*i)
            v=A*g*(f(u) if i==0 else f(u)-.55*f(u+lag)); s.put(min(t,L),W,part,"turn",round(max(-5.8,min(5.8,v)),2))
            s.put(min(t,L),W,part,"scale",[round(1-.012*abs(f(u-.1)),4) if i==0 else 1,round(1-.02*max(0,f(u)),4)]); t+=per/9
# she dips the linen and lifts it
s.put(0,"wash-arms","body","turn",0); t=1.0
while t<L-2.6:
    a=.75+.15*r.random(); d=3.4+.9*r.random()
    s.put(t,"wash-arms","body","turn",0); s.put(t+a,"wash-arms","body","turn",round(d,2)); s.put(t+a+.25,"wash-arms","body","turn",round(d*.9,2)); s.put(t+2*a+.4,"wash-arms","body","turn",-.5); s.put(t+2*a+.8,"wash-arms","body","turn",0); t+=2*a+1.0+.5*r.random()
B="../assets/bg-washday/bg-washday.rig.json"
for n,(pts,pin) in enumerate([([(60,2),(400,2),(470,20),(420,45),(330,140),(240,200),(60,215)],(165,215)),([(400,110),(560,95),(700,150),(690,235),(520,240),(400,235)],(540,245)),([(790,60),(985,30),(985,230),(850,270),(790,255)],(900,270))]):
    g=f"trees{n+1}"; s.d["cast"].append({"name":g,"rig":B,"at":c(*pin),"pin":c(*pin),"z":-40+n,"inside":{"points":[c(*p) for p in pts]}}); t=0;i=0
    while t<L: a=wind(max(0,t-(0,1.2,2.8)[n])); s.put(t,g,None,"turn",round(.5*a*(1 if i%2 else -1)*(.7+.5*r.random()),3)); t+=1.0+.5*r.random(); i+=1
# the row behind the women: the photo again, inside the cloths, very weak
for n,(pts,pin,d) in enumerate([([(203,214),(300,228),(392,243),(384,262),(352,276),(343,303),(303,306),(297,340),(203,326)],(300,230),1.1),([(441,248),(523,247),(523,290),(518,300),(520,345),(505,372),(478,388),(452,388),(449,362),(441,340)],(480,247),1.6),([(627,262),(678,268),(674,342),(618,336),(606,296),(626,280)],(650,265),1.9)]):
    g=f"row{n+1}"; s.d["cast"].append({"name":g,"rig":B,"at":c(*pin),"pin":c(*pin),"z":-30+n,"inside":{"points":[c(*p) for p in pts]}}); t=0;i=0
    while t<L: a=wind(max(0,t-d)); s.put(t,g,None,"turn",round(.42*a*(1 if i%2 else -1)*(.7+.5*r.random()),3)); s.put(t,g,None,"scale",[1,round(1-.012*a*(i%2),4)]); t+=1.0+.45*r.random(); i+=1
for k_ in s.keys: k_["t"]=round(min(L,k_["t"]),3)
s.save()
