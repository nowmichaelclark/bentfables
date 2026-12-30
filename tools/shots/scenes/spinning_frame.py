"""It writes the scene `quiet-spinning-frame` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=42.5; OFF=8.0; CUT=27.0; r=random.Random(1910); X0,Y0,U=120,285,2880/1900
s=Sc("frame","bg-quay-men",337,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=56"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[round((545-X0)*U),round((1205-Y0)*U)],"zoom":3.27,"ease":"step"},{"t":CUT,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def J(a): return json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"]
def cast(n,a,z,pin=(0,0),**k): s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[0,0],"scale":1,"pin":list(pin),"z":z,**k})
def key(t,who,ch,v,part=None,e="linear"): s.put(t,who,part,ch,v); s.keys[-1]["ease"]=e
cast("place","frame-place",-60); cast("shake","frame-shake",-40); cast("front","frame-front",4)
def power(t): return 1 if t<OFF else max(0,1-(t-OFF)/13)**1.2
# the machine and its threads tremble. Weaker toward the hands, so that it ends nowhere at a line. Uneven, never a beat
for p in J("frame-shake"):
    x=p["at"][0]/U+X0; w=max(0,1-(x-300)/1080)**1.1*(.55 if p["at"][1]/U+Y0<800 else 1)
    t=0
    while t<OFF+14:
        a=3.3*w*power(t)*r.uniform(.45,1); g=r.uniform(0,2*math.pi)
        key(round(t,3),"shake","move",[round(a*math.cos(g)*1.1,2),round(a*math.sin(g)*.7,2)],p["name"]); t+=r.uniform(.05,.09)
    key(OFF+14.2,"shake","move",[0,0],p["name"])
# the bobbins
B=[[239.5, 1470.3, 319.8, 1721.9], [356.2, 1460.2, 433.5, 1702.1], [466.9, 1450.7, 538.1, 1682.4], [569.9, 1441.6, 639.7, 1662.3], [673.0, 1432.7, 726.1, 1645.0], [764.0, 1424.0, 820.0, 1629.3], [848.8, 1416.0, 904.9, 1610.9], [929.2, 1407.7, 985.3, 1597.8], [1006.5, 1399.9, 1061.1, 1586.5], [1080.8, 1392.5, 1130.8, 1574.4], [1150.5, 1385.4, 1200.5, 1559.1], [1217.2, 1378.8, 1264.2, 1548.8], [1280.8, 1372.6, 1324.8, 1538.4], [1341.5, 1366.6, 1385.4, 1527.8], [1399.1, 1360.8, 1441.5, 1516.8], [1455.2, 1354.6, 1496.1, 1507.1], [1508.2, 1348.7, 1547.6, 1498.0], [1558.2, 1343.2, 1594.6, 1489.6], [1608.3, 1337.8, 1640.1, 1481.2], [1656.8, 1332.3, 1690.1, 1472.6], [1699.2, 1327.6, 1734.1, 1465.3], [1741.6, 1324.6, 1776.5, 1459.5], [1782.6, 1321.7, 1815.9, 1454.0], [1823.5, 1318.9, 1853.8, 1448.6], [1861.4, 1316.3, 1891.7, 1443.4], [1899.3, 1313.7, 1926.6, 1438.5], [1935.7, 1311.1, 1962.9, 1433.5], [1972.0, 1308.6, 1996.3, 1428.8], [2003.9, 1306.6, 2025.1, 1424.8]]; n=len(B)
# the first ten stand in the near view: their stops lie well apart, and the last one is among them
order=[14,3,22,9,28,6,18,11,25,1]; rest=[q for q in range(n) if q not in order]; r.shuffle(rest); order+=rest
for i,(x0,y0,x1,y1) in enumerate(B):
    x0,y0,x1,y1=x0-6,y0-10,x1+6,y1+10; w,h=x1-x0,y1-y0; who=f"turn{i}"; far=i/(n-1); c=w*.32
    stop=18.3+6.7*(order[i]+.5*r.random())/n                      # each at its own moment
    T=7.4+r.uniform(-.5,.5); st=stop-T; v0=1.25*r.uniform(.9,1.1)   # turns a second when one can begin to follow it
    P=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]
    cast(who,f"frame-turn-{1+i%3}",1,(0,120),inside={"points":[[round(a,1),round(b,1)] for a,b in P]})
    k=w/100; strong=1-.6*far; ph=r.uniform(0,1); total=v0*T/2.7
    def turns(t):
        if t<=st: return -v0*(st-t)
        if t<stop: u=(t-st)/T; return total*(1-(1-u)**2.7)
        q=t-stop; return total-.045*(1-math.exp(-q/.22))*(1+.55*math.exp(-q/.45)*math.cos(q*5))
    a0=st-2.2; t=a0
    s.put(0,who,None,"fade",0); s.keys[-1]["ease"]="step"; key(a0,who,"fade",0); key(st+1.2,who,"fade",round(.72*strong,3)); key(stop,who,"fade",round(strong,3))
    def put(t): 
        # it turns to the left; the sheet is 11 turns long
        xx=x0-200*k*((turns(t)-turns(a0))+ph)*1.0; key(t,who,"move",[round(xx,1),round((y0+y1)/2,1)])
    key(0,who,"scale",[round(k,4),round(h/236,4)],None,"step")
    m=turns(stop)-turns(a0)
    assert 200*k*(m+ph)+w<2200*k,(m,ph)
    while t<stop+1.75: put(round(t,3)); t+=.1
    if t-.1<stop+1.79: put(round(stop+1.8,3))
# lint: it whirls a little in the draught of the machine, and sinks when all is quiet. Never over the person (they stand from 1500 on)
def st(x,y): return ((x-X0)*U,(y-Y0)*U)
W=[ # tuft, begins, from, to, seconds, size
 (4,2.0,(760,1000),(420,1690),15,.6),(1,12.5,(430,960),(700,1690),17,.65),
 (2,19.5,(600,960),(560,1690),19,.95),(5,21.5,(900,930),(905,1640),17.5,1.0),(3,23.5,(1100,1130),(1085,1600),15,.95),(1,25.0,(330,930),(330,1690),17,.95),
 (4,25.2,(1992,860),(1996,1560),15.5,.95),(2,26.0,(1994,640),(2002,1540),24,.8),(5,28.5,(760,930),(1000,1615),13,.95),(1,30.5,(1000,900),(760,1690),21,.9)]
for i,(n_,t0,(xa,ya),(xb,yb),dur,k) in enumerate(W):
    k*=1.25
    who=f"lint{i}"; cast(who,f"frame-lint-{n_}",8,J(f"frame-lint-{n_}")[0]["at"]); ph=r.uniform(0,6); f=r.uniform(.28,.42); amp=r.uniform(26,48) if xa<1900 else 15
    s.put(0,who,None,"fade",0); s.keys[-1]["ease"]="step"; key(t0,who,"fade",0); key(t0+1.6,who,"fade",.95)
    t=t0; end=t0+dur; lies=yb<1700 and end<L
    while True:
        u=(t-t0)/dur; calm=max(0,min(1,(end-t)/1.2)) if lies else 1
        x=xa+(xb-xa)*(u*u*(3-2*u))+amp*calm*math.sin(2*math.pi*f*(t-t0)+ph)+9*calm*math.sin(t*2.3+ph)*(1+1.5*power(t)); y=ya+(yb-ya)*u-7*calm*math.cos(4*math.pi*f*(t-t0)+2*ph)
        X,Y=st(x,y); q=min(L,t); key(round(q,2),who,"move",[round(X,1),round(Y,1)]); key(round(q,2),who,"turn",round(math.degrees(.9*math.sin(2*math.pi*f*(t-t0)+ph+1)*calm)+40*i,1),"lint")
        key(round(q,2),who,"scale",[round(k*(1-.22*calm*math.sin(t*1.7+ph)),3),round(k*(1+.12*calm*math.sin(t*1.3)),3)])
        if t>=min(end,L): break
        t=t+.2 if t+.24<min(end,L) else min(end,L)
for k in s.keys:  # nothing may come over the person: their back and skirt end at 1930 of the photo, their hands begin at 1130
    if k["who"].startswith("lint") and "move" in k: x=k["move"][0]/U+X0; assert x<1175 or x>1945,(k["who"],k["t"],x)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
