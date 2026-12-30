"""It writes the scene `quiet-china` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=38.0; NEAR,BACK=14.6,33.0; r=random.Random(1844)
s=Sc("china","bg-quay-men",347,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=48"; s.d["cast"]=[]
G=json.load(open(R+"assets/china-pieces/china-pieces.rig.json"))["parts"]; at={p["name"]:p["at"] for p in G}
cx=at["saucer_7"][0]+20; cy=2160-1080/2.75-2
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"},{"t":NEAR,"at":[cx,cy],"zoom":2.75,"ease":"step"},{"t":BACK,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z): s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[0,0],"scale":1,"pin":[0,0],"z":z})
def key(t,ch,v,part): s.put(t,"china",part,ch,v); s.keys[-1]["ease"]="linear"
cast("shelves","china-shelves",-60); cast("china","china-pieces",0)
# something heavy goes by outside, from left to right. Each piece feels it as it passes
def force(t,x):
    tc=14.4+(x-1440)/1440*1.5; u=(t-tc)
    e=math.exp(-(abs(u)/(5.2 if u<0 else 4.2))**1.9)
    wide=1+.5*max(0,min(1,(t-9.5)/3))*(1 if t<NEAR else 0)   # small in the wide view, so stronger there, up to the cut
    return wide*max(0,e-.012)*(1+.18*math.sin(t*2.1+.5)+.1*math.sin(t*5.3))   # it rumbles a little, not evenly
# how much each kind turns about its foot (degrees), how much it slides (stage pixels), how quick
KIND={"saucer":(.45,1.9,.05),"cup":(1.7,1.9,.05),"beaker":(1.05,1.2,.06),"vase":(.6,.9,.085),"urn":(.45,.8,.1),"caster":(.75,.9,.075),"holder":(.75,.9,.07),"cooler":(.4,.9,.08),
      "bowl":(.32,.9,.075),"lid":(.95,1.5,.05),"boat":(.32,.9,.08),"basket":(.26,.9,.08),"figure":(.25,.6,.09),"jug":(.85,.9,.07)}
EDGE=(20.3,27.5)
for p in G:
    n=p["name"]; k=n.rsplit("_",1)[0]; a,m,step=KIND[k]; x=p["at"][0]; own=r.uniform(.8,1.2); t=0; sign=1; key(0,"turn",0,n); key(0,"move",[0,0],n)
    t=1.0; still=True; slide=0
    while t<L:
        f=force(t,x)*own
        if f<.02:
            if not still: key(round(t,3),"turn",0 if n!="cup_7" else 0,n); key(round(t,3),"move",[round(slide,2),round(slide*.03,2)],n); still=True
            t+=.1; continue
        if still: key(round(t-.05,3),"turn",0,n); key(round(t-.05,3),"move",[round(slide,2),round(slide*.03,2)],n); still=False
        sign=-sign
        if n=="cup_7": slide+=max(0,f-.12)*step*7.4*r.uniform(.3,1.7)
        key(round(t,3),"turn",round(sign*a*f*r.uniform(.35,1),3),n); key(round(t,3),"move",[round(slide+m*f*r.uniform(-1,1),2),round(slide*.03,2)],n)
        t+=step*r.uniform(.8,1.35)
    if n=="cup_7": END=slide
print("the cup has moved",round(END,1),"stage pixels")
# the cup at the edge: when all is quiet it tips once, waits, comes back, and rests
ks=[k for k in s.keys if k.get("part")=="cup_7"]; last=max(k["t"] for k in ks); print("the cup is quiet at",last)
s.keys=[k for k in s.keys if not(k.get("part")=="cup_7" and k["t"]>EDGE[0]-.3)]
key(EDGE[0]-.25,"turn",0,"cup_7"); key(EDGE[0]-.25,"move",[round(END,2),round(END*.03,2)],"cup_7")
def tip(t):  # degrees to the right. It goes up in small pushes of the shaking, hangs for a breath, falls back
    u=t-EDGE[0]
    if u<0: return 0
    if u<1.7: q=u/1.7; return 4.6*(q*q*(3-2*q))+.22*math.sin(u*19)*math.sin(math.pi*q)*(1-q*.5)
    if u<3.0: return 4.6+.16*math.sin((u-1.7)*2.4)
    v=u-3.0
    if v<.6: return (4.6+.16*math.sin(1.3*2.4))*math.cos(math.pi/2*v/.6)
    w=v-.6; return -1.25*math.exp(-w/.55)*math.sin(2*math.pi*w/.62)
FALL=EDGE[0]+3.6
w_=112*1.0
t=EDGE[0]
while t<EDGE[1]:
    d=tip(t); half=66
    # it tips over the right side of its foot: that point stays where it is
    rad=math.radians(d); hx=half if d>=0 else -half
    key(round(t,3),"turn",round(d,3),"cup_7"); key(round(t,3),"move",[round(END+hx*(1-math.cos(rad)),2),round(END*.03-hx*math.sin(rad),2)],"cup_7"); t+=.0333
key(EDGE[1],"turn",0,"cup_7"); key(EDGE[1],"move",[round(END,2),round(END*.03,2)],"cup_7")
# the saucer answers when the cup falls back: a hair, and it is quiet again
s.keys=[k for k in s.keys if not(k.get("part")=="saucer_7" and k["t"]>FALL-.12)]
key(FALL-.08,"turn",0,"saucer_7"); key(FALL-.08,"move",[0,0],"saucer_7")
for i in range(1,34):
    w=i*.0333; key(round(FALL+w,3),"turn",round(-.42*math.exp(-w/.3)*math.sin(2*math.pi*w/.31),3),"saucer_7"); key(round(FALL+w,3),"move",[round(-1.6*(1-math.exp(-w/.08))+.7*math.exp(-w/.25)*math.sin(2*math.pi*w/.31),2),0],"saucer_7")
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
