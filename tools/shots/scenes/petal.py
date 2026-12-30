"""It writes the scene `quiet-petal` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=25; F=1/30; U=2880/2724; GO=9.6; T=2.5
s=Sc("petal","bg-quay-men",1907,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=46"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def st(x,y): return ((x-30)*U,(y-2)*U)
CUT=GO+26*F-.006; q=st(2170,347)   # near first: only the flowers. It falls out below, and in the same moment comes the whole
whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":4.994,"at":[round(q[0]),round(q[1])],"zoom":3.0,"ease":"step"},{"t":round(CUT,3),**whole}]
q=None
def cast(n,a,z,at,sc=1):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
cast("place","petal-place",-60,(0,0)); cast("leaf1","petal-leaf-1",1,st(1988,118)); cast("leaf2","petal-leaf-2",1,st(2006,412)); cast("shade","petal-shade",2,(0,0)); cast("petal","petal-free",3,(0,0)); cast("held","petal-one",3,(0,0))
def bump(t,a,up,down): return ease((t-a)/up)*(1-ease((t-a-up)/down))
def air(t): return .30+.12*math.sin(t*.8)+1.0*bump(t,4.6,.9,2.2)+1.3*bump(t,8.6,.9,3.2)+.95*bump(t,17.0,1.0,3.4)+.4*bump(t,26,1.2,3)
for i in range(L*12+1):
    t=round(i/12,3); a=air(t)
    key(t,"leaf1","turn",round(-1.5*a+1.5*a*math.sin(t*2.7+.4)+.6*a*math.sin(t*4.3),2)); key(t,"leaf2","turn",round(1.2*a+1.6*a*math.sin(t*2.1+2)+.7*a*math.sin(t*3.7+1),2))
# before it falls it hangs by its upper edge
J=(1984,293); C=(1972,333); r0=math.hypot(C[0]-J[0],C[1]-J[1]); a0=math.atan2(C[1]-J[1],C[0]-J[0])
WAY=[(0,1972,333),(.35,1955,395),(.75,1893,560),(1.15,1905,800),(1.5,1962,1060),(1.85,1915,1335),(2.15,1838,1590),(2.4,1770,1820),(2.5,1752,1893)]
TILT=[(0,1,0),(.35,.80,14),(.75,.42,38),(1.15,.92,6),(1.5,.40,-34),(1.85,.95,-4),(2.15,.50,26),(2.4,.40,12),(2.5,.44,8)]
def cr(P,t,c):
    if t<=P[0][0]: return P[0][c]
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]
        if t<=b[0]:
            p=P[max(0,i-1)]; q=P[min(len(P)-1,i+2)]; h=b[0]-a[0]; u=(t-a[0])/h
            ma=(b[c]-p[c])/(b[0]-p[0])*h if i else 0; mb=(q[c]-a[c])/(q[0]-a[0])*h
            return (2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*ma+(-2*u**3+3*u*u)*b[c]+(u**3-u*u)*mb
    return P[-1][c]
K=1/1.5
WHO='held'
def put(t,x,y,turn,sx,sy): 
    p=st(x,y)
    for w in ([WHO] if WHO=='held' or t>GO+.7 else ['petal','held']):
        key(t,w,"move",[round(p[0],1),round(p[1],1)]); key(t,w,"turn",round(turn,2)); key(t,w,"scale",[round(sx,3),round(sy,3)])
i=0
while i*F<GO:
    t=i*F; a=air(t); h=max(0,a-.45); turn=h*(5*math.sin(t*5.1)+3*math.sin(t*8.3+1))+h*4; loose=ease((t-8.7)/.9); turn+=14*loose
    if i%2==0 or t>8.4:
        q=a0+math.radians(turn); put(round(t,3),J[0]+r0*math.cos(q),J[1]+r0*math.sin(q)+3*loose,turn,K,K*(1-.05*h*(1+math.sin(t*4.2))))
    i+=1
q=a0+math.radians(turn); ox,oy=J[0]+r0*math.cos(q)-1972,J[1]+r0*math.sin(q)+3-333; lt=turn; h0=1-.05*h
n=int(T*30); WHO='petal'
key(0,'petal','fade',0,'step'); key(round(GO-.004,3),'petal','fade',1,'step'); key(0,'held','fade',1,'step'); key(round(GO-.004,3),'held','fade',0,'step')
for j in range(n+1):
    u=j*F; w=max(0,1-u/.5); k=K*(1+.12*ease((u-.9)/1.6)); x,y=cr(WAY,u,1)+ox*w,cr(WAY,u,2)+oy*w
    if 700<y<1450: assert x-70>1712,(u,x,y)   # never over the hand
    put(round(GO+u,3),x,y,cr(TILT,u,2)+lt*w,k,k*cr(TILT,u,1)*(h0 if u==0 else 1))
D=GO+T; k=K*1.12; X,Y=1752,1893
# it rocks on the cloth, slides a hair, and lies. Later a breath of air moves it once more
for t,dx,dy,tu,sy in ((.10,-9,3,3,.36),(.24,-15,5,-3,.47),(.42,-18,6,2,.40),(.66,-19,6,-1,.435),(.95,-19,6,0,.42)): put(round(D+t,3),X+dx,Y+dy,tu,k,k*sy); s.keys[-1]["ease"]=s.keys[-2]["ease"]=s.keys[-3]["ease"]="inout"
for t,dx,dy,tu,sy in ((17.4,-19,6,0,.42),(17.9,-20,6,-3,.50),(18.4,-31,9,-9,.45),(18.9,-41,12,-14,.52),(19.5,-46,13,-15,.40),(20.0,-46,13,-14,.425)): put(t,X+dx,Y+dy,tu,k,k*sy); s.keys[-1]["ease"]=s.keys[-2]["ease"]=s.keys[-3]["ease"]="inout"
def shade(t,dx,dy,f,sc,e="inout"): p=st(X+dx+5,Y+dy+22); key(t,"shade","move",[round(p[0],1),round(p[1],1)],e); key(t,"shade","fade",f,e); key(t,"shade","scale",sc,e)
shade(0,60,10,0,1.5); shade(D-.42,60,10,0,1.5); shade(D-.12,22,5,.45,1.15); shade(D,0,0,.9,.95); shade(D+.42,-18,6,1,.92); shade(17.4,-19,6,1,.92); shade(18.9,-41,12,.9,.97); shade(20.0,-46,13,1,.92)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
