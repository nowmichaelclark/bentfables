"""It writes the scene `quiet-cud` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=32.0; F=1/30; U=2880/1560; CUT=6.8; BACK=23.6
s=Sc("cud","bg-quay-men",1870,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
def st(x,y): return (round((x-850)*U),round((y-102)*U))
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
q=st(1935,1037); near={"at":[round(q[0]),round(q[1])],"zoom":2.5,"ease":"step"}; whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":CUT-.006,**near},{"t":BACK-.006,**whole}]
def cast(n,a,z,at=(0,0)): s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":1,"pin":[0,0],"z":z})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
cast("place","cud-place",-60)
def steps(pre,asset,n,two,z,x,y,f):
    nm=lambda k:f"{pre}{k}"
    for k in range(1,n+1): cast(nm(k),f"cud-{asset}-{k:02d}" if two else f"cud-{asset}-{k}",z,st(x,y))
    seen=None; k0=f(0)
    for k in range(1,n+1):
        if k!=k0: key(0,nm(k),"fade",0,"step")
    for i in range(int(L*30)+1):
        k=f(i); assert 0<=k<=n
        if k!=seen:
            t=max(0,round(i*F-.006,3))
            if seen: key(t,nm(seen),"fade",0,"step")
            if k and t>0: key(t,nm(k),"fade",1,"step")
            seen=k
# the breath of the two sheep
def br(P,o,n): return lambda i:(lambda p:round(n*(ease(p/.42) if p<.42 else 1-ease((p-.42)/.5))))(((i*F+o)/P)%1)
steps("b","breath",8,0,1,1460,1010,br(3.0,.4,8)); steps("fb","far-breath",6,0,1,960,820,br(2.3,1.1,6))
# the cud: rounds of the jaw, each of 21 to 26 pictures; stop; down; quiet; up; stop; rounds again
random.seed(1870); STOP,DOWN,UP,AGAIN=round(12.2*30),round(12.75*30),round(17.6*30),round(19.05*30)
chew={}
def rounds(a,b):
    i=a
    while True:
        n=random.choice((22,23,23,24,25))
        if i+n>b: return i
        for j in range(n): chew[i+j]=round(23*j/n)%23
        i+=n
end=rounds(0,STOP); print("last round ends",end*F); rounds(AGAIN,int(L*30)+40)
steps("c","chew",22,1,3,1840,1050,lambda i:chew.get(i,0))
def lump(i):
    if DOWN<=i<DOWN+18: return max(1,min(22,round(22-22*(i-DOWN)/18)))
    if UP<=i<UP+29: return max(1,min(22,round(23*ease((i-UP+3)/33))))
    return 0
steps("l","lump",22,1,2,1770,1035,lump)
E=[(0,0),(4.3,0),(4.4,4),(4.52,0),(15.1,0),(15.2,4),(15.3,1),(15.4,4),(15.62,0),(26.9,0),(27,4),(27.15,0),(99,0)]
def ear(i):
    t=i*F
    for (a,x),(b,y) in zip(E,E[1:]):
        if t<=b: return round(x+(y-x)*ease((t-a)/(b-a)))
steps("e","ear",4,0,4,1860,1010,ear)
# the other sheep eats: some bites, then a rest
nib={}; i=0; random.seed(5)
while i<int(L*30):
    for _ in range(random.choice((3,4,6))):
        n=random.choice((19,21,24))
        for j in range(n): nib[i+j]=int(10*j/n)
        i+=n
    i+=random.choice((14,26,40))
steps("n","far-nose",9,0,2,1350,970,lambda i:nib.get(i,0))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
