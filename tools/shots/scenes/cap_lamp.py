"""It writes the scene `quiet-cap-lamp` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=43; r=random.Random(23331); X0,Y0,U=152,122,2880/2736
def st(x,y): return ((x-X0)*U,(y-Y0)*U)
s=Sc("lamp","bg-quay-men",353,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
M=st(1928,322)
def cast(n,a,z,at=(0,0),sc=1,**k):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z,**k})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
cast("place","lamp-place",-60); cast("glow","lamp-glow",-50,(0,0),2); cast("rock","lamp-rock-shade",-49,(0,0),2)
s.d["cast"].append({"name":"dim","rig":"../assets/cabin-dark/cabin-dark.rig.json","at":[1440,1080],"scale":[5,4.6],"pin":[360,270],"z":-40})
cast("halo","lamp-halo",0,(M[0]-28,M[1]-55),4.2)
for i in range(1,6): cast(f"flame{i}",f"lamp-flame-{i}",1+i,M)
# how strong the flame is (1: as in the photo), and how the draught bends it
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def draught(t): return .55*ease((t-10.2)/.9)*(1-ease((t-12.2)/1.8))+1.0*ease((t-19.6)/1.6)*(1-ease((t-26.4)/2.6))
def alive(t): return .5*math.sin(t*2.03+.4)+.32*math.sin(t*3.41+1.9)+.28*math.sin(t*5.27+.7)   # slow and uneven, no beat
def level(t):
    v=1+.05*alive(t)*1.0
    v*=1-.30*ease((t-10.4)/1.0)*(1-ease((t-12.0)/2.2))
    fall=ease((t-20.0)/3.4); low=.17+.018*math.sin(t*2.7)+.012*math.sin(t*4.4+1)
    back=ease((t-27.8)/3.3)+.10*math.exp(-((t-31.3)/.9)**2)
    k=fall*(1-min(1,back)); v=v*(1-k)+low*k
    if back>1: v*=back
    return v
def late(t,lag=.13):  # the light on the rock follows a hair later, and never flickers
    n=9; return sum(level(t-lag-.05*(i-4)) for i in range(n))/n
# the shapes go over into each other, never at a fixed time
SEQ=[]; t=-.3; last=1
while t<L+1:
    c=[i for i in range(1,6) if i!=last]; 
    if draught(t)>.35: c=[i for i in c if i in(3,5,1)] or c
    n=r.choice(c); d=r.uniform(.34,.75); SEQ.append((t,d,last,n)); last=n; t+=d
def weights(t):
    for a,d,o,n in SEQ:
        if a<=t<a+d: q=ease((t-a)/d); return {o:1-q,n:q}
    return {1:1}
N=int(L*20)
for i in range(N+1):
    t=round(i*.05,3); v=level(t); D=draught(t); w=weights(t)
    turn=-34*D+3.2*alive(t*1.13+3)*(1-.6*D)+D*5*math.sin(t*4.7+1)*math.sin(t*1.9)
    tall=v**.85*(1+.045*alive(t*1.31+7)); wide=(.42+.58*v)*(1+.03*alive(t*1.7+11)) if v>.3 else (.46+.54*v)
    for k in range(1,6):
        q=w.get(k,0); f=min(1,(1-(1-q)**1.6))*min(1,.55+1.1*v)
        key(t,f"flame{k}","fade",round(f,3)); 
        if q>0 or weights(min(L,t+.05)).get(k,0)>0: key(t,f"flame{k}","scale",[round(wide,3),round(max(.30,tall),3)]); key(t,f"flame{k}","turn",round(turn,2))
    if i%2==0:
        g=late(t); key(t,"halo","fade",round(max(.10,min(1,.86*g**1.3)),3)); key(t,"halo","move",[round(-46*D*g,1),round((1-g)*48,1)]); key(t,"halo","scale",round(.45+.55*min(1.1,g),3))
        key(t,"glow","fade",round(max(0,min(1,.62*(g-.12)/.88)),3)); key(t,"rock","fade",round(max(0,min(.74,.74*(1-g)/.83)),3)); key(t,"dim","fade",round(max(0,min(.36,.36*(1-g)/.83)),3))
# dust, only before the rock at the left, never over the person. It moves before the flame does
op=[[0,0],[1690,0],[1690,330],[1560,620],[1560,1060],[1490,1200],[1470,1560],[1500,2160],[0,2160]]
for j,(a,b) in enumerate(((1,0),(2,1),(1,2))):
    who=f"dust{j}"; cast(who,f"lamp-dust-{a}",-30,(0,0),1.5,inside={"points":op}); x0,y0=[(-120,120),(260,760),(-300,1050)][j]; x=x0; y=y0
    for i in range(int(L*5)+1):
        t=i*.2; q=draught(t+1.1); x-=(5+150*q*(.7+.3*j))*.2; y+=(5+3*j-20*q)*.2
        key(round(t,2),who,"move",[round(x+9*math.sin(t*.5+j),1),round(y+6*math.sin(t*.37+2*j),1)]); key(round(t,2),who,"fade",round(.5*min(1,max(0,late(t)-.1)),3))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),[round(level(q),2) for q in(5,11.5,17,22,24,26,28,30,32,38)])
