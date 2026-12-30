"""It writes the scene `quiet-shepherds` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
L=38; r=random.Random(71); K=1.92
s=Sc("shepherds","bg-quay-men",107,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=58"
B="../assets/shepherds-rest/shepherds-rest.rig.json"; s.d["cast"]=[{"name":"photo","rig":B,"at":[0,0],"scale":1,"pin":[0,0],"z":-50}]
C=lambda x,y:[round(x*K),round(y*K)]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,C(750,562.5),1.0),(13,C(750,562.5),1.0),(18,C(850,665),2.0),(22.5,C(850,665),2.0),(28,C(506,866),4.3),(L,C(506,866),4.3)]]
G=[(5,2.6),(12,1.8),(20.5,2.2),(31.5,2.4)]
def wind(t): return .38+sum(m*math.exp(-((t-a)/b)**2) for (a,b),m in zip(G,(1.4,1.0,1.0,.7)))
def copy(n,pts,pin,z):
    P=[pin[0]*K,pin[1]*K]; P=[round(v,1) for v in P]; s.d["cast"].append({"name":n,"rig":B,"at":P,"pin":P,"z":z,"inside":{"points":[[round(x*K,1),round(y*K,1)] for x,y in pts]}})
def lin(who,ch,f,step=.12):
    t=0
    while t<=L: s.put(t,who,None,ch,f(t)); s.keys[-1]["ease"]="linear"; t+=step
def sway(n,pts,pin,am,per,z,mv=0,step=.12):
    copy(n,pts,pin,z); ph=r.uniform(0,6); d=pin[0]/1500*1.6
    g=lambda t:wind(t-d)*(math.sin(t*6.283/per+ph)*.65+.35*math.sin(t*6.283/(per*.53)+2*ph))
    lin(n,"turn",lambda t:am*g(t),step)
    if mv: lin(n,"move",lambda t:[round(mv*(g(t-.2)+.5*(wind(t-d)-.38)),2),round(-.4*mv*g(t-.5),2)],step*2)
# the leaves: uneven groups that overlap
def blob(cx,cy,rx,ry): return [(round(cx+rx*math.cos(a)*r.uniform(.82,1.12),1),round(cy+ry*math.sin(a)*r.uniform(.82,1.12),1)) for a in [i*6.283/9+.2 for i in range(9)]]
i=0
for row,(y,x0,x1) in enumerate([(45,200,1500),(155,160,1500),(265,190,1470),(355,230,620),(360,900,1340),(455,290,600)]):
    x=x0+(row%2)*55
    while x<x1:
        if not (650<x<860 and y>300):
            i+=1; cy=y+r.uniform(-14,14); sway(f"leaf{i}",blob(x,cy,106,74),(x+r.uniform(-20,20),cy-80),r.uniform(1.3,2.1),r.uniform(1.3,2.4),-45+i%9,3.4,.24)
        x+=160
print("leaves",i)
# grass, brushwood, a plant
for k,(x,y) in enumerate([(150,1010),(290,985),(420,1040),(560,1050),(700,1035),(860,1040),(1010,1050),(330,1085),(620,1095),(930,1098)]): sway(f"grass{k+1}",blob(x,y,78,36),(x,y+42),r.uniform(1.0,1.7),r.uniform(1.4,2.3),-30+k%5)
sway("plant",[(745,600),(805,640),(803,696),(755,690),(742,650)],(748,705),2.4,1.4,-20); sway("twig",[(1345,370),(1430,395),(1400,520),(1370,520)],(1388,530),1.3,1.7,-20)
sway("stems",[(1080,660),(1135,690),(1150,765),(1095,760)],(1120,775),1.6,1.5,-20)
# cloth: the bow, the hems
sway("bow",[(612,512),(655,520),(652,572),(620,560)],(655,545),2.2,1.3,-18); sway("skirt",[(612,640),(738,650),(735,862),(648,862),(608,840)],(680,625),.5,2.7,-19); sway("apron",[(850,792),(925,800),(880,900),(822,950),(804,905)],(890,785),.7,2.2,-18); sway("hem",[(890,850),(1045,840),(1035,890),(950,934),(885,915)],(960,825),.6,2.5,-19)
# the sheep: one grazes, one lies and chews
copy("graze",[(255,800),(330,800),(372,832),(350,896),(340,922),(262,922)],(385,790),-25); lin("graze","turn",lambda t:1.7*math.sin(t*1.5)+1.1*math.sin(t*3.7+1))
copy("back",[(395,700),(500,668),(592,690),(588,770),(470,800),(395,780)],(500,800),-26); lin("back","scale",lambda t:[1,round(1+.009*(.5-.5*math.cos(t*2.2)),5)],.2)
copy("lie",[(520,835),(610,830),(692,890),(688,968),(500,965),(490,880)],(600,975),-24); lin("lie","scale",lambda t:[round(1+.005*(.5-.5*math.cos(t*2.0+1)),5),round(1+.013*(.5-.5*math.cos(t*2.0+1)),5)],.2)
PH=[1000,1640]; s.d["cast"].append({"name":"head","rig":"../assets/shepherds-sheep/shepherds-sheep.rig.json","at":PH,"pin":[PH[0]-640,PH[1]-1420],"z":-23})
for t,v in [(0,0),(8,0),(8.8,-2.2),(12,-1.8),(13,0),(30.6,0),(32.6,5.6),(34.2,5.2),(36.7,-8.6),(L,-9)]: s.put(t,"head",None,"turn",v)
# light: a cloud's shade that goes, leaf shades that wander
x=[(0,-5600),(15,-5600),(25.5,1500),(28.6,1500),(34,4500),(L,5600)]
s.d["cast"].append({"name":"shade","rig":"../assets/cloud-shade/cloud-shade.rig.json","at":[0,1080],"scale":[7.2,7.2],"pin":[450,350],"z":10}); s.put(0,"shade",None,"fade",.46)
for t,v in x: s.put(t,"shade",None,"move",[v,0])
for n,(x,y,kk,tr,fd) in enumerate([(1500,1150,.95,20,.26),(1000,1650,.8,200,.22),(2050,1500,.8,100,.25)]):
    h=f"dapple{n+1}"; s.d["cast"].append({"name":h,"rig":"../assets/leaf-shade/leaf-shade.rig.json","at":[x,y],"turn":tr,"scale":kk,"pin":[1100,870],"z":8}); ph=r.uniform(0,6)
    lin(h,"move",lambda t,ph=ph:[round(48*wind(t-.8)*math.sin(t*1.25+ph),1),round(22*wind(t-.8)*math.sin(t*1.9+2*ph),1)]); lin(h,"turn",lambda t,ph=ph:3.2*wind(t-.8)*math.sin(t*1.05+ph)); s.put(0,h,None,"fade",fd)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
