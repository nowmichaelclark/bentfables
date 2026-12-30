"""It writes the scene `quiet-empty-chair` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
q=2880/5460; L=41; r=random.Random(8)
s=Sc("x","bg-porch-chair",96,L,quiet=False,bgk=1.0,depth=1); s.n="empty-chair"; s.d["music"]["request"]="bpm=60"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1560,1590],1.95),(9,[1550,1570],1.86),(27,[1440,1095],1.03),(L,[1440,1080],1.0)]]
box=(2322,2585); px=(1510*5460/2880-box[0],2112*5460/2880-box[1])
s.d["cast"].append({"name":"chair","rig":"../assets/porch-rocker/porch-rocker.rig.json","at":[1510,2112],"scale":round(q,5),"z":3,"pin":[round(px[0]),round(px[1])]})
def rock(t0,A,tau,T,end):
    n=0; t=t0
    while t<end:
        v=A*math.exp(-(t-t0)/tau)*(1 if n%2==0 else -1)
        if abs(v)<.05: break
        s.put(t,"chair",None,"turn",round(v,3)); t+=T/2*(1+.1*math.exp(-(t-t0)/8)); n+=1
    s.put(t,"chair",None,"turn",0); return t
e=rock(0,4.2,8.5,1.75,24); print("still at",e)
s.put(28.5,"chair",None,"turn",0); s.put(29.3,"chair",None,"turn",-1.1); e=rock(30.2,2.2,5.5,1.75,44); print(e)
sh={"size": [1426, 419], "pin": [713, 285]}
s.d["cast"].append({"name":"contact","rig":"../assets/porch-rocker-shade/porch-rocker-shade.rig.json","at":[1510+12,2118],"scale":round(q,5),"z":2,"pin":sh["pin"]}); s.keys.append({"t":0,"who":"contact","fade":.62})
for k in [k for k in s.keys if k["who"]=="chair" and "turn" in k]: s.put(k["t"],"contact",None,"move",[round(7*k["turn"]),0]); s.put(k["t"],"contact",None,"turn",round(.35*k["turn"],3))
B="../assets/bg-porch-chair/bg-porch-chair.rig.json"
# the real trees outside: the photo again, inside the gaps of the porch
def wind(t): return .5+.8*math.exp(-((t-31.5)/5.5)**2)+.35*math.exp(-((t-8)/4)**2)
for n,(pts,pin) in enumerate([([[330,130],[700,420],[715,1180],[560,1250],[320,1180]],[520,1250]),([[860,560],[900,560],[900,1000],[865,1010]],[880,1010]),([[1090,560],[1290,640],[1560,690],[1740,680],[1740,1130],[1240,1130],[1090,1100]],[1400,1140])]):
    g=f"trees{n+1}"; s.d["cast"].append({"name":g,"rig":B,"at":pin,"pin":pin,"z":-40+n,"inside":{"points":pts}}); t=0;i=0
    while t<L: a=wind(t); s.put(t,g,None,"turn",round((.55*a)*(1 if i%2 else -1)*(.7+.5*r.random()),3)); s.put(t,g,None,"scale",[round(1+.006*a*(i%2),4),1]); t+=1.1+.5*r.random(); i+=1
for n,(x,y,kk,tr,z,fd) in enumerate([(2380,900,.75,100,2,.34),(2150,1350,.6,20,2,.30),(560,1500,.6,200,2,.30)]):
    h=f"shade{n+1}"; s.d["cast"].append({"name":h,"rig":"../assets/leaf-shade/leaf-shade.rig.json","at":[x,y],"turn":tr,"scale":kk,"z":z,"pin":[1100,870]}); t=0;i=0
    while t<L: a=wind(t); s.put(t,h,None,"fade",round(fd*(1 if i%2==0 else .6+.2*r.random()),2)); s.put(t,h,None,"move",[round(60*a*r.uniform(-1,1)),round(24*a*r.uniform(-1,1))]); s.put(t,h,None,"turn",round(5*a*r.uniform(-1,1),2)); t+=1.2+1.0*r.random(); i+=1
s.save()
