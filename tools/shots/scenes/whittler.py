"""It writes the scene `quiet-whittler` as a draft in `out/` (see README.md)."""
import sys,random;
from kit_sc import *
Lh=44; K=2880/4280
s=Sc("x","bg-whittler-wall",90,Lh,quiet=False,bgk=1.0,depth=1); s.n="whittler"
s.d["music"]={"seed":90,"request":"bpm=66"}
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":e} for t,a,z,e in [(0,[1440,1080],1.0,"step"),(7,[1420,1075],1.04,"inout"),(15,[1380,810],1.62,"inout"),(21,[1390,815],1.66,"inout"),(28,[1480,1090],2.1,"inout"),(33,[1480,1095],2.12,"inout"),(42,[1420,1070],1.05,"inout"),(Lh,[1440,1080],1.0,"inout")]]
from PIL import Image
W=Image.open(R+"assets/whittler/mask.png").width; x0=round(.27*5319); y0=round(.29*4725)
at=((x0-497)*K,(y0-1195)*K); pin=(500,1636)  # feet line, thousandths
px=(pin[0]*W/1000,pin[1]*W/1000); k=K*(round(.62*5319)-x0)/W
w=s.add("whittler",(round(at[0]+px[0]*k),round(at[1]+px[1]*k)),round(k,5),pin,3); print(k,W)
r=random.Random(4)
# breath: only up, 4 s
t=0;i=0
while t<Lh: s.put(t,w,None,"scale",[1,1+.0035*(i%2)]); t+=2+.25*r.random(); i+=1
# strokes of the knife, in groups, with rests; the head follows
T=[(1.2,7),(10.5,8),(20,9),(31.5,6)]
head=[(0,0)]
for t0,n in T:
    t=t0; head+=[(t0-.6,head[-1][1]),(t0+.6,1.2)]
    for j in range(n):
        d=.42+.12*r.random(); b=.55+.25*r.random()
        s.put(t,w,"hand_far","move",[0,0]); s.put(t,w,"hand_far","turn",0)
        s.put(t+d,w,"hand_far","move",[round(52+14*r.random()),round(20+6*r.random())]); s.put(t+d,w,"hand_far","turn",round(1.5+r.random(),2))
        s.put(t+d+b,w,"hand_far","move",[0,0]); s.put(t+d+b,w,"hand_far","turn",0)
        s.put(t,w,"hand_near","turn",0); s.put(t+d,w,"hand_near","turn",.7); s.put(t+d+b,w,"hand_near","turn",0)
        t+=d+b+.06
    head+=[(t+.3,.8),(t+1.5,-1.8 if n!=8 else -2.6)]
    # he turns the stick to look at it
    s.put(t+.4,w,"hand_near","turn",0); s.put(t+1.4,w,"hand_near","turn",-2.6); s.put(t+2.4,w,"hand_near","turn",-2.2); s.put(t+3.1,w,"hand_near","turn",0)
head+=[(41,.3),(Lh,0)]
s.looks(w,"head",[(t,v) for t,v in sorted(head) if 0<=t<=Lh])
# the hen: the same photo again, only inside her head's outline
hen={"name":"hen","rig":"../assets/bg-whittler-wall/bg-whittler-wall.rig.json","at":[372,1800],"pin":[372,1800],"z":-40,"inside":{"points":[[285,1600],[440,1600],[450,1700],[425,1815],[330,1815],[285,1720]]}}
s.d["cast"].append(hen)
for t,v in [(0,0),(3,0),(3.25,-2.2),(5,-2.2),(5.2,.8),(8.4,.8),(8.6,-1.2),(9.6,0),(12,0),(28,0),(33,0),(33.2,-2),(34.8,-2),(35,1),(37.5,1),(37.7,-1.5),(39.5,-1.5),(39.7,0)]: s.put(t,"hen",None,"turn",v)
# dry grass in front
for n,(x,kk,tr) in enumerate([(2560,.62,3),(2790,.8,-3),(2330,.42,-2),(160,.55,4)]):
    g=s.add("bluestem",(x,2370),kk,(140,3000),20,name=f"grass{n+1}",turn=tr,flip=n%2==1,depth=1.25)
    s.wave(g,None,"turn",0,1.5,3.6+.5*n); s.wave(g,"top","turn",0,2.6,2.7+.3*n)
s.save()
