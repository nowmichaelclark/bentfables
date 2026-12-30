"""It writes the scene `quiet-eel-net` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=39; r=random.Random(77)
s=Sc("eel-net","bg-quay-men",131,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=58"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def pin(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
W=rig("eel-water"); s.d["cast"]=[{"name":"water","rig":W,"at":[0,0],"scale":1,"pin":[0,0],"z":-60}]
C=[1300,1200]; F=[1440,1080]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,F,1.0),(12,F,1.0),(17.5,C,1.42),(28,C,1.42),(33.5,F,1.0),(L,F,1.0)]]
def lin(who,ch,f,step=.2,part=None):
    t=0
    while t<=L+.01: s.put(min(t,L),who,part,ch,f(t)); s.keys[-1]["ease"]="linear"; t+=step
# the clouds go over, very slowly
s.d["cast"].append({"name":"sky","rig":rig("eel-sky"),"at":[0,0],"scale":1,"pin":pin("eel-sky"),"z":-59}); lin("sky","move",lambda t:[round(-90+4.2*t,2),0],2)
def air(t): return 1+1.3*math.exp(-((t-27)/3)**2)
# the water in bands from the far shore to us
Y=[690,730,775,825,880,940,1005,1075,1150,1230,1315,1405,1500,1600,1705,1815,1930,2050,2230]
for i,(a,b) in enumerate(zip(Y,Y[1:])):
    n=f"band{i+1}"; m=(a+b)/2
    s.d["cast"].append({"name":n,"rig":W,"at":[1440,round(m)],"scale":[1.012,1],"pin":[1440,round(m)],"z":-50+i,"inside":{"points":[[-60,a],[2940,a],[2940,b],[-60,b]]}})
    g=.5+.36*i
    lin(n,"move",lambda t,i=i,g=g:[round(air(t)*g*(math.sin(t*1.7-i*.8)+.5*math.sin(t*2.9-i*1.5+1)),2),round(air(t)*(.25+.09*i)*math.sin(t*1.4-i*.7),2)],.2)
# drops fall from the net, one at a time, and rings go out
N=0
def drop(t,x,y,k,high):
    global N; N+=1
    f=math.sqrt(2*high/1500); q=f"ring{N}"
    s.d["cast"].append({"name":q,"rig":rig("water-ring"),"at":[x,y],"scale":1,"pin":[500,150],"z":-20}); s.put(0,q,None,"fade",0)
    for dt,z,v in [(0,.04,0),(.1,.1,1),(.6,.27,1),(1.4,.5,.8),(2.5,.77,.42),(3.9,1.05,0)]:
        s.put(t+dt,q,None,"scale",[round(z*k,3)]*2); s.keys[-1]["ease"]="linear"; s.put(t+dt,q,None,"fade",v); s.keys[-1]["ease"]="linear"
    d=f"drop{N}"
    s.d["cast"].append({"name":d,"rig":rig("net-drop"),"at":[x,y-high],"scale":.8,"pin":[13,74],"z":6}); s.put(0,d,None,"fade",0)
    # it hangs and grows, and lets go
    s.put(t-f-.9,d,None,"fade",0); s.put(t-f-.5,d,None,"fade",1); s.put(t-.02,d,None,"fade",1); s.put(t+.05,d,None,"fade",0)
    s.put(t-f-.9,d,None,"scale",[.4,.3]); s.put(t-f,d,None,"scale",[1,1])
    for j in range(9):
        u=j/8; s.put(t-f+f*u,d,None,"move",[0,round(high*u*u,1)]); s.keys[-1]["ease"]="linear"
def edge(x):
    P=[(662,1359),(1179,1450),(1440,1482),(1533,1522),(1973,1522)]
    for (a,b),(c,d) in zip(P,P[1:]):
        if a<=x<=c: return b+(d-b)*(x-a)/(c-a)
for t,x,k,h in [(15.2,1640,1.0,150),(17.9,1220,.95,130),(20.3,1760,1.15,170),(22.9,1430,1.0,140),(25.3,1660,1.2,170),(27.9,1300,1.0,140),(31.2,1740,1.1,160),(34.6,1420,1.0,140)]: drop(t,x,round(edge(x))+28,round(k*1.18,2),h)
s.d["cast"].append({"name":"boat","rig":rig("eel-boat"),"at":[1200,1400],"scale":1,"pin":[1200+pin("eel-boat")[0],1400+pin("eel-boat")[1]],"z":0})
lin("boat","turn",lambda t:round(.1*math.sin(t*1.05)+.05*math.sin(t*.63+1),3)); lin("boat","move",lambda t:[round(1.6*math.sin(t*.5),2),round(1.5*math.sin(t*1.05+.5),2)])
# the mist lies on the far shore, and goes
for i,(x,y,k,v) in enumerate([(700,640,[2.0,1.25],.95),(2100,690,[-2.0,1.4],1),(1500,790,[2.3,.9],.8)]):
    q=f"mist{i+1}"; s.d["cast"].append({"name":q,"rig":rig("shore-mist"),"at":[x,y],"scale":k,"pin":[750,130],"z":-8+i})
    lin(q,"move",lambda t,i=i:[round((11+4*i)*t-250,1),round(-1.6*t+20,1)],1)
    for t,w in [(0,v),(14,v),(25+i*1.5,.45*v),(34+i,0)]: s.put(t,q,None,"fade",w)
# and over the men: they come out of it
for i,(x,y,k,v,z,a,b) in enumerate([(1250,1180,[4.9,5.8],.86,14,.6,8),(1700,1150,[-5.2,5.8],.8,15,2,11.5),(1300,1250,[4.8,-5.8],.6,13,4,14)]):
    q=f"thick{i+1}"; s.d["cast"].append({"name":q,"rig":rig("thick-mist"),"at":[x,y],"scale":k,"pin":[480,270],"z":z})
    lin(q,"move",lambda t,i=i:[round([34,-26,20][i]*t,1),round(-3*t,1)],.5)
    for t,w in [(0,v),(a,v),(b,0)]: s.put(t,q,None,"fade",w)
# early: grey. Then the sun comes from the left
s.d["cast"].append({"name":"dawn","rig":rig("cabin-dark"),"at":[1440,1080],"scale":[4.6,4.4],"pin":[360,270],"z":20})
for t,v in [(0,.3),(14,.26),(33,0)]: s.put(t,"dawn",None,"fade",v)
for i in range(3):
    n=f"eel-sun-{i+1}"; s.d["cast"].append({"name":f"sun{i+1}","rig":rig(n),"at":[0,0],"scale":2,"pin":pin(n),"z":21+i})
    for t,v in [(0,0),(23.5+2.2*i,0),(30+2.2*i,.95),(L,1)]: s.put(t,f"sun{i+1}",None,"fade",v)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
