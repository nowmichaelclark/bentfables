"""It writes the scene `quiet-reed-cutter` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=31.5; F=1/30; U=2880/1034; X0=Y0=42; B,C=15.2,22.2
UP=-(94-Y0)*U; LOW=-((42+1418)*U-Y0*U-2160)
s=Sc("reed-cutter","bg-quay-men",1886,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
rigs={}
for n,z in (("place",-60),("tops",1),("stems",2),("water",3),("front",5)):
    a=f"reedcut-{n}"; rigs[n]=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"]
    s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[0,0],"scale":1,"pin":[0,0],"z":z})
    for t,v in ((0,UP),(B,LOW),(C,UP)): s.put(t,n,None,"move",[0,round(v,1)]); s.keys[-1]["ease"]="step"
# the wind: full, with gusts, then it drops from 10.5 on; one last faint breath at 26.5
def wind(t):
    g=.62+.2*math.sin(t*.83+.4)+.16*math.sin(t*1.57+2.1)+.10*math.sin(t*2.9)
    g+=.35*ease((t-6.2)/1.2)*(1-ease((t-8.6)/1.8))
    g*=1-ease((t-10.2)/3.6)
    return g+.50*ease((t-22.2)/.8)*(1-ease((t-24.0)/1.4))
random.seed(1886); last={}
def put(t,w,p,ch,v):
    if last.get((w,p,ch))==v: return
    last[(w,p,ch)]=v; s.put(t,w,p,ch,v); s.keys[-1]["ease"]="linear"
sim={}
for row,big,hz in (("tops",1.75,.50),("stems",.57,.50)):
    for q in rigs[row]:
        cx=q["at"][0]; lag=(2880-cx)/2880*1.5+random.uniform(-.02,.02); w0=2*math.pi*hz*(1+.05*math.sin(cx/310)); p1=cx/260; a=-.5;v=0;h=1/120;out=[]
        t=-6
        while t<=L:
            u=t-lag; w=wind(max(u,0) if u<0 else u); f=-w*(.95+.34*math.sin(u*2.15-cx/700)+.14*math.sin(u*3.7+p1))
            v+=(w0*w0*(f-a)-2*.13*w0*v)*h; a+=v*h; t+=h
            out.append(a)
        sim[row,q["name"]]=[round(big*x,2) for x in out]
for i in range(int(L*15)+1):
    t=round(i/15,3)
    if B<t<C-.07: continue
    for (row,n),o in sim.items(): put(t,row,n,"turn",o[min(len(o)-1,int(round((t+6)*120)))])
bands=rigs["water"]; N=len(bands)
for i in range(int(L*15)+1):
    t=round(i/15,3); near=lambda k:.35+.65*k/N
    w=max(0,wind(t-.6)); r=.95*(1-ease((t-15.8)/7.0))  # water keeps the wind a little longer
    if t>22: r=0
    for k,q in enumerate(bands):
        d=26*r*near(k)*(math.sin(k*1.9-t*3.1)+.6*math.sin(k*.83+t*2.2+1)+.35*math.sin(k*3.1-t*4.7))
        put(t,"water",q["name"],"move",[round(d,1),round(4*r*math.sin(k*1.1-t*2.6),1)])
ok=[sim[k] for k in sim if k[0]=="tops"]
for t0 in range(0,32,2): print(t0,[round(o[int((t0+6)*120)],1) for o in ok[::3]])
print("widest step between neighbours",max(abs(a-b) for o,q in zip(ok,ok[1:]) for a,b in zip(o,q)), max(map(max,ok)),min(map(min,ok)))
s.save(); print(len(s.d["keys"]),N)
