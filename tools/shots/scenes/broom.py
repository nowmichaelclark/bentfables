"""It writes the scene `quiet-broom` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=50; X0,Y0,U=480,620,2880/2200
s=Sc("broom","bg-quay-men",311,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def cast(n,a,z,**k):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["at"] if "leaf" in a or "shade" in a else [0,0]
    s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[0,0],"scale":1,"pin":pin,"z":z,**k})
def key(t,who,ch,v,part=None,e="linear"): s.put(t,who,part,ch,v); s.keys[-1]["ease"]=e
def st(p): return ((p[0]-X0)*U,(p[1]-Y0)*U)
def J(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"]
cast("broom-place","broom-place",-60); cast("broom-twigs","broom-twigs",-50)
# the line of the threshold: before it the light stone, behind it the dark house
SILL=[(893,2152),(1180,2092),(1470,2024),(1600,1992),(1700,1925)]
house=[[round(v) for v in st(p)] for p in SILL+[(1720,1500),(1450,1500),(893,1500)]]
stone=[[round(v) for v in st(p)] for p in SILL+[(1720,1860),(2900,1700),(2900,2400),(300,2400),(300,2000),(893,2000)]]
# the wind: four gusts with long pauses. The creepers feel each one a little before the leaves
G=[(4.6,.8,1.5),(15.2,1.0,1.7),(26.4,1.2,1.7),(38.4,.7,1.3),(42.6,.3,.8)]
def wind(t): return sum(k*(1-math.exp(-(t-a)/.4))*math.exp(-max(0,t-a-.3)/d)*1.25 for a,k,d in G if t>a)
for i,p in enumerate(J("broom-twigs")):
    x=p["at"][0]; f=.75+.21*(i%4)
    for j in range(int(L/.1)+1):
        t=j*.1; w=wind(t+.9-(2880-x)/2880*.5); key(round(t,2),"broom-twigs","turn",round(-1.1*w+(.05+.75*w)*math.sin(2*math.pi*f*t+i*2.1)+.25*w*math.sin(2*math.pi*f*2.3*t+i),3),p["name"])
# a leaf: steps of its way in pixels of the photo (time, x, y, turn, half turns over). It moves in small scrapes
def leaf(n,k,way,flat=.46,z=5,inside=False):
    r=random.Random(n*7); names=[f"broom-leaf-{n}",f"broom-shade-{n}"]+([f"broom-leaf-in-{n}"] if inside else [])
    cast(names[1],"broom-shade",z,**({"inside":{"points":stone}} if inside else {})); cast(names[0],f"broom-leaf-{n}",z+1,**({"inside":{"points":stone}} if inside else {}))
    if inside: cast(names[2],f"broom-leaf-in-{n}",z+1,inside={"points":house})
    pts=[]
    for (t0,x0,y0,a0,f0),(t1,x1,y1,a1,f1) in zip(way,way[1:]):
        m=max(1,round((t1-t0)/.0667)); far=math.hypot(x1-x0,y1-y0)
        # scrapes: it goes in pushes, not evenly
        steps=max(1,round(far/95)); w=[r.uniform(.5,1.5) for _ in range(steps)]; tot=sum(w)
        for i in range(m):
            u=i/m; e=u*u*(3-2*u) if far<260 else 1-(1-u)**1.9
            if steps>2:
                q=e*steps; b=int(min(steps-1,q)); fr=q-b; fr=fr*fr*(3-2*fr); e=(sum(w[:b])+w[min(b,steps-1)]*fr)/tot if b<steps else 1
            v=u*u*(3-2*u); wob=(6 if far>60 else 0)*math.sin(u*steps*math.pi*2)*math.sin(math.pi*u)
            hop=abs(math.sin(math.pi*(f0+(f1-f0)*v)))
            tilt=.10*math.sin(u*steps*math.pi*2+1)*math.sin(math.pi*u) if far>60 else 0
            pts.append((t0+(t1-t0)*u,x0+(x1-x0)*e,y0+(y1-y0)*e,a0+(a1-a0)*v+wob,f0+(f1-f0)*v,hop,tilt))
    t,x,y,a,f=way[-1]; pts.append((t,x,y,a,f,0,0))
    last=None
    for i,(t,x,y,a,f,hop,tilt) in enumerate(pts):
        now=(round(x,1),round(y,1),round(a,1),round(f,3),round(hop,3),round(tilt,3))
        if last==now and i+1<len(pts) and tuple(round(v,p) for v,p in zip(pts[i+1][1:],(1,1,1,3,3,3)))==now: continue
        last=now
        sx,sy=st((x,y)); q=k*U*(1+(y-2100)/900); c=math.cos(math.pi*f); lift=hop*34*k*4*U*.25
        # it lies flat and foreshortened. When it turns over it stands on its edge for a moment
        ky=q*(flat*c+(.62*hop if c>=0 else -.62*hop)*.55+tilt); kx=q*(1-.12*hop)
        for nm in(names[0],)+((names[2],) if inside else ()):
            key(t,nm,"move",[round(sx,1),round(sy-lift-3,1)]); key(t,nm,"scale",[round(kx,4),round(ky if abs(ky)>.004 else .004,4)]); key(t,nm,"turn",round(a,1),"leaf")
        key(t,names[1],"move",[round(sx+24+lift*.75,1),round(sy+7-lift*.12,1)]); key(t,names[1],"scale",[round(kx*1.3*(1+.25*hop),4),round(q*1.15*(1-.25*hop),4)])
    return names
K=.50
# 1: it comes with the first gust, stops, turns over late, and goes in with the second, between the door and the broom
leaf(1,K*1.05,[(0,2800,2232,40,0),(5.0,2800,2232,40,0),(7.9,2130,2222,-60,0),(8.7,2110,2221,-66,0),(9.5,2050,2215,-95,1),(15.6,2050,2215,-95,1),(16.2,1980,2212,-120,1),(17.7,1560,2150,-235,2),(18.3,1545,2110,-245,2),(19.3,1535,2010,-290,2),(20.6,1540,1955,-330,3),(21.4,1532,1945,-338,3)],inside=True)
# 2: the smallest comes with the second gust, and lies on the threshold until the third
leaf(3,K*.8,[(0,2820,2150,10,0),(15.9,2820,2150,10,0),(18.9,1960,2206,-150,1),(20.0,1640,2196,-190,1),(21.3,1500,2120,-235,2),(22.0,1488,2112,-240,2),(26.9,1488,2112,-240,2),(27.7,1500,2040,-290,3),(29.2,1590,1925,-330,3)],inside=True,z=7)
# 3: the third gust takes this one past the door
leaf(2,K*1.0,[(0,2820,2255,80,0),(26.6,2820,2255,80,0),(28.6,1900,2246,-140,2),(29.7,1330,2238,-260,3),(30.6,1080,2222,-300,3),(31.4,1040,2219,-306,4),(38.9,1040,2219,-306,4),(39.6,1010,2217,-318,4)],z=9)
# 4: the last one. It scrapes along, stops, and with the last breath of wind it comes to the broom and stays
leaf(4,K*1.1,[(0,2820,2205,-20,0),(38.5,2820,2205,-20,0),(40.8,2150,2188,-130,1),(41.6,2120,2186,-136,1),(42.9,2120,2186,-136,1),(43.8,1930,2182,-170,1),(44.6,1822,2170,-186,1),(44.9,1816,2169,-181,1),(45.2,1820,2170,-185,1),(45.6,1819,2170,-184,1)],z=8)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
