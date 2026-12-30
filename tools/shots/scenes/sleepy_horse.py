"""It writes the scene `quiet-sleepy-horse` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=34.0; F=1/30; U=2880/1990; CUT=6.6; BACK=24.6
s=Sc("horse","bg-quay-men",1885,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
def st(x,y): return ((x-60)*U,(y-985)*U)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
near={"at":[765,980],"zoom":1.9,"ease":"step"}; whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":CUT-.006,**near},{"t":BACK-.006,**whole}]
J=(800,1790); V=lambda x,y:(260+x/1.343,1330+y/1.343); FL,FR=V(276,150),V(405,176)
def cast(n,a,z,at): 
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":1,"pin":pin,"z":z})
def key(t,who,ch,v,e="step"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
cast("place","doze-place",-60,(0,0))
for k in range(1,10): cast(f"c{k}",f"doze-chest-{k}",1,st(600,1960)); cast(f"s{k}",f"doze-side-{k}",1,st(1452,1900))
cast("earl","doze-ear-left",2,st(*FL))
for k in range(13): cast(f"n{k}",f"doze-neck-{k:02d}",3,st(*J))
cast("head","doze-head",4,st(*J)); cast("earr","doze-ear-right",5,st(*FR))
for k in range(1,7): cast(f"o{k}",f"doze-nose-{k}",6,st(*J))
for k in range(1,7): cast(f"l{k}",f"doze-lid-{k}",6,st(*J))
def way(P):
    def f(t):
        if t<=P[0][0]: return P[0][1]
        for (a,x),(b,y) in zip(P,P[1:]):
            if t<=b: return x+(y-x)*ease((t-a)/(b-a))
        return P[-1][1]
    return f
# awake; the eye grows heavy; the ears go loose; the head sinks in two goes; the start; a long calm; and it begins again
sink=way([(0,0),(11.6,0),(14.4,2.9),(15.0,2.7),(18.8,7.0),(19.4,6.8),(20.3,7.6),(20.42,7.7),(20.72,-.1),(20.9,.35),(21.3,0),(28.8,0),(34,1.9)])
lid=way([(0,0),(3.9,0),(4.0,6),(4.05,6),(4.18,0),(7.6,0),(8.5,3.2),(8.8,3.2),(9.5,.8),(10.0,.8),(11.4,4.6),(11.9,3.6),(13.3,6),(20.4,6),(20.52,0),(21.75,0),(21.85,6),(21.9,6),(22.03,0),(23.4,0),(23.5,6),(23.55,6),(23.68,0),(27,0),(28.4,3),(29,2),(30.8,5),(31.2,4.4),(33,6)])
el=way([(0,0),(2.4,0),(2.52,8),(2.7,-1),(2.85,0),(12.0,0),(15.5,17),(19.8,21),(20.40,21),(20.60,-3),(20.8,1),(21,0),(30,0),(34,9)])
er=way([(0,0),(5.1,0),(5.22,9),(5.4,-1),(5.55,0),(12.6,0),(16.5,20),(20.0,25),(20.42,25),(20.64,-3),(20.85,1),(21.05,0),(23.9,0),(24.0,8),(24.2,0),(30.6,0),(34,11)])
# the breath: slower in sleep; a deeper one after the start
T=0; ph=[]
for i in range(int(L*30)+2):
    t=i*F; per=3.6+1.1*ease((t-10)/3)*(1-ease((t-20.3)/.3)); T+=F/per; ph.append(T)
def breath(i):
    p=ph[i]%1; a=1.0 if i*F<20.3 or i*F>25 else 1.0
    return 9*a*(ease(p/.42) if p<.42 else 1-ease((p-.42)/.5))
seen={}; val={}
def show(pre,ks,k,t):
    if pre not in seen:
        for n in ks:
            if n!=k: key(0,f"{pre}{n}","fade",0)
    elif seen[pre]!=k:
        if seen[pre] in ks: key(t,f"{pre}{seen[pre]}","fade",0)
        if k in ks: key(t,f"{pre}{k}","fade",1)
    seen[pre]=k
def put(t,w,ch,v):
    if val.get((w,ch))!=v: key(t,w,ch,v); val[w,ch]=v
for i in range(int(L*30)+1):
    t=i*F; q=max(0,round(t-.006,3)); d=sink(t)+(.10+.022*sink(t))*(1-2*breath(i)/9); 
    k=max(0,min(12,round(d*1.5))); show("n",range(13),k,q); put(q,f"n{k}","turn",round(k/1.5-d,3)); put(q,"head","turn",round(-d,3))
    n=max(0,min(6,round(lid(t)))); show("l",range(1,7),n,q)
    if n: put(q,f"l{n}","turn",round(-d,3))
    o=max(0,min(6,round(breath(i)/1.5))); show('o',range(1,7),o,q)
    if o: put(q,f'o{o}','turn',round(-d,3))
    r=math.radians(-d); c,sn=math.cos(r),math.sin(r)
    for w,f,g,sg in (("earl",FL,el,-1),("earr",FR,er,1)):
        x,y=f[0]-J[0],f[1]-J[1]; p=st(J[0]+x*c-y*sn,J[1]+x*sn+y*c); a0=st(*f)
        put(q,w,"move",[round(p[0]-a0[0],2),round(p[1]-a0[1],2)]); put(q,w,"turn",round(-d+sg*g(t),3)); put(q,w,"scale",[round(1-.010*abs(g(t)),3),1])
    b=max(0,min(9,round(breath(i)))); show("c",range(1,10),b,q); show("s",range(1,10),b,q)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
