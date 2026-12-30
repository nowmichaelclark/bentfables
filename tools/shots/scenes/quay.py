"""It writes the scene `quiet-quay` as a draft in `out/` (see README.md).
This script is older than the scene: do not copy its result over the scene."""
import sys,random,math;
from kit_sc import *
L=40.5; r=random.Random(31); K=2880/5046
s=Sc("quay","bg-quay-men",103,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=60"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1440,1080],1.0),(5,[1450,1070],1.03),(16.5,[1890,880],1.9),(24,[1930,850],1.98),(34.5,[850,900],1.95),(L,[830,880],2.05)]]
B="../assets/bg-quay-men/bg-quay-men.rig.json"
def q(p): return [round(p[0]*K,1),round((p[1]-150)*K,1)]
def copy(n,pts,pin,z,**x): s.d["cast"].append({"name":n,"rig":B,"at":q(pin),"pin":q(pin),"z":z,"inside":{"points":[q(p) for p in pts]},**x})
def lin(who,ch,f,step=.2):
    t=0
    while t<=L: s.put(t,who,None,ch,f(t)); s.keys[-1]["ease"]="linear"; t+=step
# masts
def wind(t): return .75+1.0*math.exp(-((t-12)/4.5)**2)+1.2*math.exp(-((t-21)/3.5)**2)+.8*math.exp(-((t-36)/3.5)**2)
def swell(t): return wind(t)
copy("masts-far",[[3960,860],[4200,860],[4400,760],[4500,900],[4500,1670],[3960,1580]],[4250,1760],-45); lin("masts-far","turn",lambda t:.80*swell(t)*math.sin(t*1.05+.8))
copy("masts",[[4540,30],[4780,30],[4790,1140],[4800,1700],[4330,1710],[4380,1000]],[4590,1830],-44); lin("masts","turn",lambda t:.66*swell(t)*math.sin(t*.92))
# water
W=[[-20,2150],[812,2150],[830,2990],[-20,3440]]
for i,(ax,ay,p) in enumerate([(24,6,2.9),(-18,9,3.7)]):
    n=f"water{i+1}"; copy(n,W,[400,2700],-43+i); s.put(0,n,None,"fade",.5); lin(n,"move",lambda t,ax=ax,ay=ay,p=p,i=i:[round(ax*math.sin(t*6.283/p+i),1),round(ay*math.sin(t*6.283/(p*1.3)),1)]); lin(n,"scale",lambda t,p=p,i=i:[1,round(1.012+.012*math.sin(t*6.283/(p*.8)+i),4)])
# the men: breath in the back, small moves of a head
def man(n,torso,tp,head,hp,br,per,ph,looks,z):
    def b(t): return .5-.5*math.cos(t*6.283/per+ph)
    if torso:
        copy(n+"-back",torso,tp,z); lin(n+"-back","scale",lambda t:[round(1+br*.5*b(t),5),round(1+br*b(t),5)])
    copy(n+"-head",head,hp,z+1); up=(tp[1]-hp[1])*K*br if torso else 0
    lin(n+"-head","move",lambda t:[0,round(-up*b(t),2)])
    for t,v in looks: s.put(t,n+"-head",None,"turn",round(.7*v,2))
man("a",[[830,1620],[950,1490],[1110,1445],[1310,1480],[1470,1640],[1470,2000],[1400,2060],[870,2040]],[1150,2060],[[930,1140],[1265,1140],[1265,1400],[1180,1450],[1030,1450],[930,1380]],[1110,1450],.007,4.1,0,[(0,0),(4,0),(5.6,-2.2),(9,-1.8),(11,.4),(30,0),(32,-1.6),(38,-1.4),(40,0),(L,0)],-10)
man("b",None,None,[[1290,1170],[1590,1170],[1590,1420],[1500,1480],[1380,1480],[1290,1400]],[1420,1470],0,4,0,[(0,0),(2.4,0),(3.4,2.2),(6.5,1.6),(8,-.8),(12,0),(34,0),(35.4,1.8),(L,1)],-8)
man("c",None,None,[[1540,1355],[1765,1355],[1750,1500],[1700,1540],[1580,1540],[1540,1480]],[1640,1540],0,4,0,[(0,0),(6.4,0),(7.8,-2.4),(11,-2),(13,0),(36,0),(37.2,-1.8),(L,-1.2)],-6)
man("d",[[1770,1720],[1880,1530],[1990,1490],[2120,1530],[2210,1680],[2190,2050],[1850,2070]],[2000,2070],[[1855,1225],[2110,1225],[2105,1430],[2060,1490],[1930,1490],[1860,1420]],[1990,1490],.006,4.6,1.5,[(0,0),(8,0),(9.4,1.8),(13,1.4),(15,0),(33,0),(34.6,-1.6),(L,-.8)],-12)
man("e",None,None,[[2110,1105],[2425,1105],[2425,1360],[2330,1420],[2160,1430],[2110,1350]],[2270,1425],0,4,0,[(0,0),(3,-1.4),(6,1),(10,-1),(14,.8),(19,-.8),(26,.8),(33,-1),(40,.6),(L,0)],-14)
man("f",[[2430,1960],[2540,1520],[2700,1380],[3060,1370],[3200,1500],[3330,1800],[3200,2020],[2970,2200],[2400,2090]],[2800,2160],[[2685,1045],[3060,1045],[3070,1230],[3030,1385],[2760,1390],[2685,1290]],[2880,1390],.0065,4.3,.7,[(0,0),(18,0),(20.5,-1.8),(24,-1.4),(25.5,.6),(31,0),(33,-2),(39,-1.6),(L,-1)],-4)
man("g",[[3340,1500],[3450,1340],[3640,1240],[3780,1230],[3930,1480],[3950,1960],[3620,2200],[3480,2180]],[3700,2190],[[3290,845],[3765,845],[3765,1160],[3650,1240],[3430,1330],[3290,1300]],[3570,1270],.0065,4.8,2.2,[(0,0),(21,0),(22.4,2.0),(23.4,.4),(24.4,1.8),(26.5,0),(30,0),(32,-1.7),(38,-1.3),(L,0)],-2)
# loose cloth: hems and trouser legs in the wind
for n,pts,pin,am,per,z in [("hem-a",[[880,1930],[1390,1930],[1400,2062],[870,2045]],[1140,1900],.55,1.3,-9),("hem-d",[[1850,1960],[2200,1960],[2195,2070],[1850,2080]],[2010,1930],.7,1.1,-9),("legs-d",[[1905,2110],[2215,2110],[2225,2780],[1890,2780]],[2050,2090],.38,1.7,-13),("hem-f",[[2380,1960],[2700,2040],[3000,2080],[3085,2250],[2960,2235],[2380,2125]],[2700,1880],.55,1.2,-3),("hem-g",[[3490,2000],[3920,1880],[3960,1990],[3800,2150],[3620,2240],[3490,2215]],[3700,1880],.75,1.0,-1)]:
    copy(n,pts,pin,z); ph=r.uniform(0,6); lin(n,"turn",lambda t,am=am,per=per,ph=ph:am*wind(t)*.62*(math.sin(t*6.283/per+ph)*.7+.3*math.sin(t*6.283/(per*.61)+2*ph)),.1)
# the shade of two clouds, from the sea over the men
for i,(t0,t1,y,k,f) in enumerate([(1.5,25,1020,3.6,.52),(20,43.5,960,3.4,.56)]):
    n=f"shade{i+1}"; s.d["cast"].append({"name":n,"rig":"../assets/cloud-shade/cloud-shade.rig.json","at":[1440,y],"scale":[k,k*1.05],"pin":[450,350],"z":10})
    s.put(0,n,None,"fade",0); s.put(t0,n,None,"fade",0); s.put(t0+2.5,n,None,"fade",f); s.put(min(L,t1-1),n,None,"fade",f)
    x0=-2700 if i==0 else -2900; v=(5600 if i==0 else 5500)/(t1-t0); lin(n,"move",lambda t,x0=x0,v=v,t0=t0:[round(x0+v*max(0,t-t0),1),round(30*math.sin(t*.2),1)],.5)
s.d["cast"].append({"name":"sky","rig":"../assets/quay-sky/quay-sky.rig.json","at":[0,0],"pin":[0,0],"scale":1,"z":11}); s.put(0,"sky",None,"fade",.66)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
