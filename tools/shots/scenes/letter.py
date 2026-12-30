"""It writes the scene `quiet-letter` as a draft in `out/` (see README.md)."""
import sys,math,json;
from kit_sc import *
L=44.5; F=1/30; A1,A2=18.0,32.0; V=dict(far=(25,1790,4890),near=(640,3430,2500))
s=Sc("letter","bg-quay-men",1907,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=50"; s.d["cast"]=[]
def st(v,x,y): a,b,w=V[v]; return ((x-a)*2880/w,(y-b)*2880/w)
whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
s.d["camera"]=[{"t":0,**whole}]
def cast(n,a,z,at):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0]),round(at[1])],"scale":1,"pin":pin,"z":z})
def key(t,who,v,e="step"): s.put(max(0,round(t,3)),who,None,"fade",v); s.keys[-1]["ease"]=e
def view(t): return "near" if A1-.02<t<A2-.02 else "far"
for v,z in(("far",-60),("near",-59)): cast(v,f"letter-{v}",z,(0,0))
key(0,"near",0); key(A1-.006,"near",1); key(A1-.006,"far",0); key(A2-.006,"near",0); key(A2-.006,"far",1)
def sm(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def puff(t,a,up,hold,down): return sm((t-a)/up)*(1-sm((t-a-up-hold)/down))
# the draught: three times, never the same
def wind(t): return .55*puff(t,9.4,.9,.5,1.6)+1.0*puff(t,21.4,1.0,.7,2.2)+.35*puff(t,26.6,.8,.3,1.5)+.75*puff(t,35.0,.9,.6,2.0)
def swing(force,hz,damp,late,lo,hi):
    x=v=0.0; w=2*math.pi*hz; sub=20; cur=0; out=[0]
    for i in range(1,int(L*30)+1):
        for j in range(sub):
            t=(i-1)*F+j*F/sub; a=w*w*(force*wind(t-late)-x)-2*damp*v; v+=a*F/sub; x+=v*F/sub
        if abs(x-cur)>.6: cur=max(lo,min(hi,round(x)))
        out.append(cur)
    return out
def steps(pre,part,ks,rest,box,z,seq,views):
    for v in views:
        for k in ks: cast(f"{v}-{pre}{k}",f"letter-{v}-{part}-{k:02d}" if part=="sheet" else f"letter-{v}-{part}-{k}",z,st(v,*box)); key(0,f"{v}-{pre}{k}",0)
        seen=None
        for i in range(1,int(L*30)+1):
            k=seq[i] if view(i*F)==v else None
            if k==rest: k=None
            if k!=seen:
                if seen is not None: key(i*F-.006,f"{v}-{pre}{seen}",0)
                if k is not None: key(i*F-.006,f"{v}-{pre}{k}",1)
                seen=k
sheet=[k+6 for k in swing(9.5,.62,1.05,.45,-6,14)]
fl=swing(3.4,1.35,.9,0,-4,4); leaves=[0 if k==0 else (k+5 if k<0 else k+4) for k in fl]
steps("s","sheet",range(0,21),6,(1960,3990),2,sheet,("far","near")); steps("l","leaves",range(1,9),0,(1500,2420),1,leaves,("far",))
def span(q,rest): c=[i*F for i in range(1,len(q)) if q[i]!=q[i-1]]; return min(q),max(q),round(c[0],1),round(c[-1],1)
print("sheet",span(sheet,6),"leaves",span(leaves,0)); print([ (round(i*F,1),sheet[i]) for i in range(630,900,12)])
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
