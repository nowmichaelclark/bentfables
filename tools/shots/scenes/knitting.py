"""It writes the scene `quiet-knitting` as a draft in `out/` (see README.md).
This script is older than the scene: do not copy its result over the scene."""
import sys,random;
from kit_sc import *
Lh=46; W,H=10161,7307; K=2880/(3776*2)
s=Sc("x","bg-girl-wall",91,Lh,quiet=False,bgk=1.0,depth=1); s.n="knitting"
s.d["music"]={"seed":91,"request":"bpm=64"}
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":e} for t,a,z,e in [(0,[1400,1490],1.75,"step"),(14,[1390,1440],1.9,"inout"),(20,[1390,1430],1.9,"inout"),(37,[1435,1085],1.03,"inout"),(Lh,[1440,1080],1.0,"inout")]]
fw=Image.open(R+"assets/knitting-girl/mask.png").width; x0=round(.2*W); y0=round(.08*H); k=K*(round(.7*W)-x0)/fw
pin=(480,1062); px=[v*fw/1000 for v in pin]
at=[(x0-1124)*K+px[0]*k,(y0-331)*K+px[1]*k]; w=s.add("knitting-girl",(round(at[0]),round(at[1])),round(k,5),pin,3); print(k,at)
r=random.Random(7)
t=0;i=0
while t<Lh: s.put(t,w,None,"scale",[1,1+.0028*(i%2)]); t+=1.75+.25*r.random(); i+=1
# stitches: a small round of both hands, with rests
def rest(t): return any(a<=t<b for a,b in [(6.6,9.2),(19.5,23.2),(37.5,40)])
t=.4
for h in ("hand_left","hand_right","yarn","needle"): s.put(0,w,h,"turn",0)
while t<Lh-1.6:
    if rest(t): t+=.4; continue
    d=.34+.1*r.random(); e=.34+.12*r.random()
    s.put(t,w,"hand_left","turn",0); s.put(t+d,w,"hand_left","turn",round(-1.1-.4*r.random(),2)); s.put(t+d+e,w,"hand_left","turn",round(.5*r.random(),2))
    s.put(t+.12,w,"hand_right","turn",0); s.put(t+.12+d,w,"hand_right","turn",round(1.3+.5*r.random(),2)); s.put(t+.12+d+e,w,"hand_right","turn",round(-.4*r.random(),2))
    s.put(t,w,"yarn","turn",0); s.put(t+d+.08,w,"yarn","turn",round(-1.2-.6*r.random(),2)); s.put(t+d+e+.1,w,"yarn","turn",round(.6*r.random(),2))
    s.put(t+.1,w,"needle","turn",0); s.put(t+.1+d,w,"needle","turn",round(1.1+.7*r.random(),2)); s.put(t+.1+d+e,w,"needle","turn",round(-.4*r.random(),2))
    t+=d+e+.32+(.25 if r.random()<.2 else 0)
s.looks(w,"head",[(0,0),(3,.6),(6.4,.5),(8.4,-.9),(10,-.7),(12.4,.6),(19,.5),(20.8,-.9),(23,-.7),(25,.6),(37,.6),(39,-.7),(41,-.5),(Lh,0)])
for n,(x,y,kk,tr,f) in enumerate([(120,2470,1.05,12,False),(2830,2520,.8,-12,True)]):
    g=s.add("willow-twig",(x,y),kk,(445,740),20,name=f"twig{n+1}",turn=tr,flip=f,depth=1.3)
    s.wave(g,None,"turn",0,1.5,3.7+.6*n); s.wave(g,"top","turn",0,1.8,2.9); s.wave(g,"right_leaves","turn",0,2.2,2.5); s.wave(g,"left_leaf","turn",0,2.6,2.2)
for n,(x,y,kk,tr,z,fd) in enumerate([(620,620,.62,20,-20,.62),(1900,640,.55,200,5,.42),(1330,1960,.6,95,5,.30),(2250,1500,.7,300,-20,.55)]):
    g=f"shade{n+1}"; s.d["cast"].append({"name":g,"rig":"../assets/leaf-shade/leaf-shade.rig.json","at":[x,y],"turn":tr,"scale":kk,"z":z,"pin":[1100,870]})
    t=0;i=0
    while t<Lh:
        s.put(t,g,None,"fade",round(fd*(1 if i%2==0 else .55+.25*r.random()),2)); s.put(t,g,None,"move",[round(26*r.uniform(-1,1)),round(16*r.uniform(-1,1))]); s.put(t,g,None,"turn",round(r.uniform(-3,3),2)); t+=1.7+1.5*r.random(); i+=1
s.save()
