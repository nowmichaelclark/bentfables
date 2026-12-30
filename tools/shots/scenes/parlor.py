"""It writes the scene `quiet-parlor` as a draft in `out/` (see README.md)."""
import sys,math,json;
from kit_sc import *
from pc import ka
L=54.0; F=1/30; A1,A2=20.0,33.0
s=Sc("parlor","bg-quay-men",1864,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=42"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z,at):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":list(at),"scale":1,"pin":pin,"z":z})
def key(t,who,v): s.put(max(0,round(t,3)),who,None,"fade",v); s.keys[-1]["ease"]="step"
def view(t): return "near" if A1-.02<t<A2-.02 else "far"
cast("far","parlor-far",-60,(0,0)); cast("near","parlor-near",-59,(0,0))
key(0,"near",0); key(A1-.006,"near",1); key(A1-.006,"far",0); key(A2-.006,"near",0); key(A2-.006,"far",1)
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def puff(t,a,up,hold,down): return sm((t-a)/up)*(1-sm((t-a-up-hold)/down))
def wind(t): return .5*puff(t,8.6,1.3,.5,2.2)+.72*puff(t,23.4,1.2,.6,2.4)+1.04*puff(t,38.2,1.6,1.0,3.0)
def swing(n,force,hz,damp,late):
    x=v=0.0; w=2*math.pi*hz; cur=0; out=[0]; sub=20
    for i in range(1,int(L*30)+1):
        for j in range(sub):
            t=(i-1)*F+j*F/sub; a=w*w*(n*force*wind(t-late)-x)-2*damp*w*v; v+=a*F/sub; x+=v*F/sub
        if abs(x-cur)>.6: cur=max(0,min(n,round(x)))
        out.append(cur)
    return out
def steps(name,n,z,seq,views):
    for v in views:
        for k in range(1,n+1): cast(f"{v}-{name}{k}",f"parlor-{v}-{name}-{k:02d}",z,ka(v,name)); key(0,f"{v}-{name}{k}",0)
        seen=0
        for i in range(1,int(L*30)+1):
            k=seq[i] if view(i*F)==v else 0
            if k!=seen:
                if seen: key(i*F-.006,f"{v}-{name}{seen}",0)
                if k: key(i*F-.006,f"{v}-{name}{k}",1)
                seen=k
q={"end":(14,.86,.55,.42,0),"left":(16,.92,.36,.75,.8),"right":(10,.9,.36,.8,2.0)}
for z,(n,a) in enumerate(q.items(),1):
    r=swing(*a); c=[i for i in range(1,len(r)) if r[i]!=r[i-1]]; g=[(round(c[0]*F,1))]+[x for p,x2 in zip(c,c[1:]) if x2-p>45 for x in (round(p*F,1),round(x2*F,1))]+[round(c[-1]*F,1)]
    print(n,"max",max(r),"moves",g); steps(n,a[0],z,r,("far","near") if n=="end" else ("far",))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
