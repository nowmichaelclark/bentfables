"""It writes the scene `quiet-dog` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=44; CUT=7.8; r=random.Random(5)
s=Sc("dog","bg-quay-men",303,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=58"; s.d["cast"]=[]
def cast(n,z,pin=None): p=pin or [0,0]; s.d["cast"].append({"name":n,"rig":f"../assets/{n}/{n}.rig.json","at":p,"scale":1,"pin":p,"z":z})
def key(t,who,ch,v,part=None,e="linear"): s.put(t,who,part,ch,v); s.keys[-1]["ease"]=e
K=1.40625; P=[round(1602*K),round(1006*K)]  # where the wall meets the ledge: the dog is fixed there
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.03,"ease":"step"},{"t":CUT,"at":[1330,1000],"zoom":1.16,"ease":"step"}]
cast("dog-near",-60); cast("dog-street",1,P); cast("dog-us",2,P); cast("dog-lids-half",3,P); cast("dog-lids-shut",4,P); cast("dog-near-wall",6); cast("dog-far",10); cast("dog-far-ear",11)
for w in("dog-far","dog-far-ear"): key(CUT-.005,w,"fade",0,None,"step")
F=1/30
# who looks where: at us, along the street, at us again
H=[("dog-us",CUT,17.4),("dog-street",17.4,29.2),("dog-us",29.2,L)]
for w in("dog-us","dog-street"):
    key(0,w,"fade",0,None,"step")
    for n,a,b in H:
        if n==w:
            key(a-.005,w,"fade",1,None,"step")
            if b<L: key(b-.005,w,"fade",0,None,"step")
OFF={"dog-us":{},"dog-street":{}}
def swap(t,old,new,e):
    """the head goes to the side as a stretch from the wall, e is how much. No gap can open at the wall"""
    for j,u in ((-5,0),(-4,.05),(-3,.13),(-2,.24),(-1,.36)): OFF[old][round(t+j*F,3)]=[e*u]
    for j,u in ((0,.32),(1,.2),(2,.12),(3,.07),(4,.04),(6,.012),(9,0)): OFF[new][round(t+j*F,3)]=[-e*u]
swap(17.4,"dog-us","dog-street",.15); swap(29.2,"dog-street","dog-us",-.15)
# breath: slow, with one deep sigh near the end
SIGH=36.6
def breath(t):
    u=(t/3.5)%1; b=.5-.5*math.cos(math.pi*u/.42) if u<.42 else(.5+.5*math.cos(math.pi*(u-.42)/.45) if u<.87 else 0)
    if t>SIGH-1.2: 
        v=t-SIGH; b=b*max(0,min(1,(v-3.4)/1.5)) if v>-.2 else b*(1-min(1,(v+1.2)))
        if -1.2<v<3.6: b+=2.3*(math.sin(math.pi/2*min(1,(v+1.2)/1.5))**2 if v<.3 else math.exp(-(v-.3)/.55))-(.55*(1-math.exp(-max(0,v-.3)/.6))*max(0,1-max(0,v-1.8)/1.8))
    return b
def nod(t):  # tiny moves of the head
    return 2.4*math.sin(t*.8)+1.5*math.sin(t*1.37+1),(.22*math.sin(t*.61+.4)+.12*math.sin(t*1.21))
def off(w,t):
    O=OFF[w]; Q=sorted(O)
    if not Q: return [0]
    if t<=Q[0] : return [0]
    if t>=Q[-1]: return O[Q[-1]]
    for p,q in zip(Q,Q[1:]):
        if t<=q:
            if q-p>1: return [0]
            u=(t-p)/(q-p); return [a+(b-a)*u for a,b in zip(O[p],O[q])]
ts=[round(CUT+i*.1,3) for i in range(int((L-CUT)*10)+1)]
for w,own in(("dog-us","dog-us"),("dog-street","dog-street"),("dog-lids-half","dog-us"),("dog-lids-shut","dog-us")):
    for t in sorted(set(ts)|set(OFF[own])):
        e=off(own,t)[0]; n=nod(t)[1]; b=breath(t)
        # the ledge falls to the left: what goes to the left goes down a little too
        key(t,w,"turn",round(-math.degrees(.105*e)+.12*n,3)); key(t,w,"scale",[round(1+e+.0022*b+.0016*n,4),round(1+.0085*b,4)])
# lids: blinks, narrow eyes in the wind, and the heavy lids of the end
def lids(k,pts):
    w=f"dog-lids-{k}"; key(0,w,"fade",0,None,"step")
    for t,v in pts: key(t,w,"fade",v)
def blink(t,d=.14): return ([(t-.07,0),(t,1),(t+d,1),(t+d+.09,0)],[(t-.03,0),(t+.02,1),(t+d-.03,1),(t+d+.03,0)])
h1,s1=blink(12.6); h2,s2=blink(15.9,.1); h3,s3=blink(31.4,.16)
lids("half",h1+h2+h3+[(34.6,0),(35.2,1),(35.9,1),(36.2,0),(37.6,0),(38.3,1),(L,1)])
lids("shut",s1+s2+s3+[(39.6,0),(40.1,1),(41.2,1),(41.7,0),(43.0,0),(43.6,1),(L,1)])
# the wind in the ears and in the long hair. Gusts come and go
G=[(1.4,.8,1.2),(4.6,1.0,1.4),(8.8,.7,1),(10.6,.6,1.1),(14.1,1.0,1.4),(18.8,1.1,1.6),(22.2,.7,1.3),(25.0,1.2,1.8),(30.6,.7,1.2),(33.3,1.0,1.4),(38.0,.5,1.4),(41.4,.7,1.5)]
def wind(t):
    return sum(k*(1-math.exp(-(t-a)/.18))*math.exp(-(t-a)/d)*1.4 for a,k,d in G if t>a)
def flap(who,part,a,b,push,shake,f,ph,extra=()):
    t=a
    while t<=b+1e-6:
        w=wind(t); v=push*w+shake*(.1+w)*(math.sin(2*math.pi*f*t+ph)*.7+math.sin(2*math.pi*f*1.71*t+2*ph)*.4)
        for q,am,d in extra:
            if q<t<q+.6: v+=am*math.sin(math.pi*min(1,(t-q)/.12))*0+am*math.exp(-((t-q-.12)/.09)**2)
        key(round(t,3),who,"turn",round(v,2),part); t+=.0667
flap("dog-far-ear","ear",0,CUT,-8,6.5,2.1,0,((3.3,-14,0),(6.1,-12,0)))
flap("dog-us","ear_right",CUT,17.5,-2.2,1.5,2.3,.5,((16.9,-7,0),)); flap("dog-us","ear_right",29,L,-2.2,1.5,2.3,.5,((34.0,-5,0),))
flap("dog-us","ear_left",CUT,17.5,2.6,1.9,2.7,1.2,((17.05,5,0),)); flap("dog-us","ear_left",29,L,2.6,1.9,2.7,1.2)
flap("dog-street","ear",17.3,29.3,2.4,1.5,2.2,.3,((21.0,-6,0),(28.6,-8,0)))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
