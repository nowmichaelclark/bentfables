"""It writes the scene `quiet-painters` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=35.5; r=random.Random(68); U=2.0876
s=Sc("painters","bg-quay-men",171,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=66"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def pin(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
def P(x,y): return [round((x-10.08)*U),round(y*U)]
s.d["cast"]=[{"name":"yard","rig":rig("yard-place"),"at":[0,0],"scale":1,"pin":[0,0],"z":-60}]
A=[815,1600]; B=[1600,1500]; C=[1440,1080]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,B,2.2),(14.5,B,2.2),(21,C,1.0),(L,C,1.0)]]
def grid(a,b,st): n=round((b-a)/st); return [round(a+(b-a)*i/n,3) for i in range(n+1)]
T=grid(0,L,.2)
def lin(who,ch,f,ts=T):
    for t in ts: s.put(t,who,None,ch,f(t)); s.keys[-1]["ease"]="linear"
def g(t,c,a,b=None): return math.exp(-((t-c)/(a if t<c else (b or a)))**2)
def wind(t,x): u=t-(x-1440)/1400; return .12+.9*g(u,3.2,1.0,1.6)+1.15*g(u,8.6,1.4,2.4)+1.1*g(u,25.5,1.6,3)+.7*g(u,32,1.2)
def move(name,foot,z,turn=0,sx=0,sy=0,hz=2.6,ph=0,lean=0):
    n=f"yard-move-{name}"; q=P(*foot); s.d["cast"].append({"name":name,"rig":rig(n),"at":q,"scale":1,"pin":[q[0]+pin(n)[0],q[1]+pin(n)[1]],"z":z})
    if turn or lean: lin(name,"turn",lambda t:round(wind(t,q[0])*(lean+turn*(math.sin(t*hz+ph)+.35*math.sin(t*hz*1.9+ph*2))),3))
    if sx or sy: lin(name,"scale",lambda t:[round(1+wind(t,q[0])*sx*(.5+.5*math.sin(t*hz*.8+ph)),4),round(1+wind(t,q[0])*sy*(.55+.45*math.sin(t*hz+ph)),4)])
move("umbrella-left",(752,652),1,turn=1.3,sx=.03,sy=.3,hz=3.4)
move("umbrella-right",(838,668),2,turn=1.1,sx=.03,sy=.3,hz=3.0,ph=1.4)
move("washing-1",(672,694),3,turn=5.5,sx=.06,sy=.07,hz=3.7); move("washing-2",(724,724),4,turn=5.5,sx=.06,sy=.07,hz=3.3,ph=1)
move("awning",(1090,0),5,sx=.0,sy=.022,hz=1.9)
move("vine-roof",(945,247),6,turn=2.2,ph=2); move("vine-top",(1095,235),7,turn=1.2,hz=2.2,ph=.5); move("vine-middle",(1095,325),8,turn=1.3,hz=2.5,ph=1.5); move("vine-low",(1075,470),9,turn=1.4,hz=2.7,ph=2.5)
move("plant-1",(1172,692),10,turn=1.3,hz=2.4); move("plant-2",(1178,762),11,turn=1.1,hz=2.8,ph=1); move("plant-3",(1148,868),12,turn=1.2,hz=2.5,ph=2); move("plant-4",(1300,790),13,turn=1.2,hz=2.3,ph=3)
# light: a dull start, then the sun; at the end the shadow of a cloud goes over the whole yard
for i in range(3):
    n=f"yard-sun-{i+1}"; s.d["cast"].append({"name":f"sun{i+1}","rig":rig(n),"at":[0,0],"scale":2,"pin":pin(n),"z":20+i}); d=i*.8
    for t,v in [(0,1),(5+d,1),(7+d,.1),(10+d,.1),(12.5+d,1),(22+d,1),(24+d,.1),(28.5+d,.1),(31.5+d,1),(L,1)]: s.put(t,f"sun{i+1}",None,"fade",v)
# a tree that we do not see throws its leaves on the wall
for i,(x,y,k,tu,v) in enumerate([(640,930,.62,14,.6),(980,420,.8,-40,.55),(180,300,.8,70,.5)]):
    n=f"leaves{i+1}"; s.d["cast"].append({"name":n,"rig":rig("leaf-shade"),"at":[x,y],"scale":k,"pin":[1100,870],"turn":tu,"z":17,"inside":{"points":[[-60,-60],P(462,-28),P(468,520),P(468,760),P(430,712),P(400,712),P(360,718),P(325,716),P(300,735),P(280,830),[-60,1740]]}})
    for t,w in [(0,v),(22,v),(24.5,.15*v),(28,.15*v),(31,v),(L,v)]: s.put(t,n,None,"fade",w)
    lin(n,"turn",lambda t:round((.5+1.6*wind(t,400))*math.sin(t*1.5+i*2)+.5*math.sin(t*2.7+i),2)); lin(n,"move",lambda t:[round((5+14*wind(t,400))*math.sin(t*1.1+i),1),round(6*math.sin(t*1.7+i*2),1)])
for i,(t0,t1,y,k,v) in enumerate([(2,14.5,1300,[4.2,5.4],.36),(20,33,900,[4.6,5.2],.36),(22,35,1500,[3.6,4],.26)]):
    n=f"cloud{i+1}"; s.d["cast"].append({"name":n,"rig":rig("cloud-shade"),"at":[-1900,y],"scale":k,"pin":[450,350],"z":31+i,"inside":{"points":[[-60,-60],P(478,-28),P(462,60),P(472,300),P(505,300),P(528,318),P(531,302),P(684,295),P(692,318),P(781,311),P(782,224),P(806,224),P(807,300),P(820,233),P(832,230),P(834,206),P(858,206),P(860,227),P(975,212),P(990,275),P(965,-28),[2940,-60],[2940,2220],[-60,2220]]}}); s.put(0,n,None,"fade",v)
    s.put(t0,n,None,"move",[0,0]); s.put(t1,n,None,"move",[6700,60]); s.keys[-1]["ease"]="linear"
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
