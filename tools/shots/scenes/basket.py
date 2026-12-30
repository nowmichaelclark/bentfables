"""It writes the scene `quiet-basket` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=30.0; r=random.Random(11)
s=Sc("basket","bg-quay-men",263,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def J(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"]
s.d["cast"]=[]
def cast(n,z,sc=1): s.d["cast"].append({"name":n,"rig":rig(n),"at":[0,0],"scale":sc,"pin":[0,0],"z":z})
cast("basket-place",-60); cast("basket-straw",0)
for i in range(1,13): cast(f"basket-sun-{i}",1,2)
cast("basket-stalks",6)
def key(t,who,ch,v,part=None,e="linear"): s.put(t,who,part,ch,v); s.keys[-1]["ease"]=e
CUT,BACK=8.4,17.8
s.d["camera"]=[{"t":0,"at":[1440,1180],"zoom":1.12,"ease":"step"},{"t":CUT-.006,"at":[1700,1420],"zoom":2.3,"ease":"step"},{"t":BACK-.006,"at":[1440,1180],"zoom":1.12,"ease":"step"}]
# the draught: it comes in from the left in a few breaths, and calms down between
G=[(1.6,1.0,1.1),(5.2,.55,.9),(11.5,.6,1.3),(17,.5,1.2),(21.8,.9,1.5),(25.5,1.35,1.9),(29.6,.8,1.4),(34,1.2,1.8),(38.6,.9,1.6),(43,.6,1.4)]
def wind(t,x):
    t=t-x/2880*1.3; w=0
    for a,k,d in G:
        u=t-a
        if u>0: w+=k*(1-math.exp(-u/.35))*math.exp(-u/d)*1.35*.2
    return w
def sway(who,part,x,push,shake,f,ph):
    n=int(L/.1)
    for i in range(n+1):
        t=i*.1; w=wind(t,x); sh=math.sin(2*math.pi*f*t+ph)*.75+math.sin(2*math.pi*f*1.63*t+2.1*ph)*.35
        key(round(t,2),who,"turn",round(push*w+shake*(.03+w)*sh,3),part)
A={"rod":(300,.45,.75,1.25),"arch":(80,.7,1.0,.95),"stem":(300,1.6,2.0,1.5),"reed":(2560,1.6,1.7,.7),"blade":(2600,3,3,1.3),"bent":(2560,1.5,1.8,1.1),"twig":(30,1.2,1.3,.8),"hanger":(130,-1.6,2.2,.9),"leaf":(2450,5,6,1.45),"awn":(1560,1.6,2.2,1.7)}
for i,(p,(x,push,shake,f)) in enumerate(A.items()): sway("basket-stalks",p,x,push,shake,f,i*1.7)
for i,p in enumerate(J("basket-straw")):
    e=p["name"][0]=="e"; sway("basket-straw",p["name"],p["at"][0],.9 if e else 2.2,.6 if e else 1.5,(.55 if e else .8)+.23*r.random(),i*2.3)
# the sun: its edge comes in from the left, passes over him, his hands and the basket, stays, and goes the same way
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def at(ts,b):
    for (t0,b0),(t1,b1) in zip(ts,ts[1:]):
        if b<=b1: return t0+(t1-t0)*(b-b0)/(b1-b0)
    return ts[-1][0]
IN=[(3.0,0),(8.4,4.0),(9.8,5.0),(14.0,8.6),(16.4,12)]; OUT=[(19.6,0),(20.8,3.6),(23.2,6.2),(25.2,8.8),(27.6,12)]
for i in range(12):
    who=f"basket-sun-{i+1}"; a,b=at(IN,i+.5),at(OUT,i+.5)
    for t,v in ((0,0),(a-.75,0),(a+.75,1),(b-1.1,1),(b+1.1,.06)): key(round(t,2),who,"fade",v,None,"inout")
s.d["cast"].append({"name":"cloud","rig":rig("cabin-dark"),"at":[1440,1080],"scale":[5,4.6],"pin":[360,270],"z":-5})
key(0,"cloud","fade",.30)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
