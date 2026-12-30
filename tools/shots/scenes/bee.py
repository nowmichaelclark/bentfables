"""It writes the scene `quiet-bee` as a draft in `out/` (see README.md)."""
import sys,random,math;
from kit_sc import *
L=33.6; r=random.Random(21); q=2880/2048
s=Sc("bee","bg-tithonia",99,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=64"
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,[1240,760],2.25),(9,[1190,800],2.1),(18,[1330,860],1.7),(26.5,[1290,860],1.6),(31.5,[1400,1060],1.03),(L,[1420,1070],1.02)]]
B="../assets/bg-tithonia/bg-tithonia.rig.json"
# the flower and its petals: the photo again, with some garden round it
F=[[0,280],[60,340],[110,400],[270,390],[400,220],[760,200],[1290,230],[1440,520],[1560,640],[1560,1050],[2000,1080],[2350,1200],[2880,1760],[2880,2160],[0,2160]]
piv=[1150,2700]
s.d["cast"].append({"name":"flower","rig":B,"at":piv,"pin":piv,"z":-40,"inside":{"points":F}})
LAND,GO=-20,27.6
def sway(t):
    v=.16*math.sin(t*1.25)+.10*math.sin(t*2.1+1)
    if t<GO: v+=1.45+.05*math.sin(t*3.3)
    else: v+=1.6*math.exp(-(t-GO)*.62)*math.cos((t-GO)*5.2)-.12*(1-math.exp(-(t-GO)))
    return v
t=0
while t<=L: s.put(t,"flower",None,"turn",sway(t)); s.keys[-1]["ease"]="linear"; t+=1/15
at=[round(480*q,1),round(120*q,1)]
def bee(n,z): s.d["cast"].append({"name":n,"rig":"../assets/photo-bumblebee/photo-bumblebee.rig.json","at":[at[0]+640*q,at[1]+500*q],"scale":round(q,4),"pin":[640,500],"z":z})
bee("bee",3); bee("bee-blur",4)
def path(t):
    """move, turn, how hard the wings beat"""
    if t>GO+2.9: return (2600,-1500),0,0
    if t<LAND:
        u=(t-4.4)/(LAND-4.4); e=1-(1-u)**2.2
        w=(1-u)**.7
        return (2300*(1-e)+70*w*math.sin(t*5.2), -900*(1-e)**1.3-60*w*abs(math.sin(t*3.7))-55*math.sin(math.pi*min(1,u*1.0))*u), -7*(1-e)+3*w*math.sin(t*4.1), 1
    if t>GO:
        u=(t-GO)/2.9; (x0,y0),a0,_=SIT; k0=(1-u)**2; return (x0*k0+60*math.sin(u*5)*(1-u)-2300*u**2.3, y0*k0-330*u**.8-1300*u**2.4+25*math.sin(t*6)), a0*k0+5*math.sin(u*4)+9*u, 1
    # on the flower: it moves with it, and works
    a=math.radians(sway(t)); X,Y=at[0]+640*q-piv[0],at[1]+500*q-piv[1]
    dx=X*math.cos(a)-Y*math.sin(a)-X; dy=X*math.sin(a)+Y*math.cos(a)-Y
    k=t-LAND; w=min(1,k/1.5)*min(1,(GO-t)/1.0)
    dx+=w*(7*math.sin(k*.9)+4*math.sin(k*2.3)); dy+=w*(5*math.sin(k*1.7)+3*math.sin(k*3.1))
    b=0
    for t0,d in [(4.6,.4),(11.8,.35),(12.5,.6),(20.2,.5),(GO-1.4,.35),(GO-.55,.6)]:
        if t0<=t<t0+d: b=.6
    return (dx,dy),math.degrees(a)+w*1.1*math.sin(k*1.1),b
SIT=path(GO)
n=0
while n<L*30:
    t=n/30; (x,y),turn,b=path(t); fly=b>0 or t>GO-.1
    if t>GO+2.95:
        if n==0 or abs(t-GO-3.0)<.06:
            for m in("bee","bee-blur"): s.put(t,m,None,"move",[2600 if n==0 else -2600,-1500]); s.keys[-1]["ease"]="step"; s.put(t,m,None,"fade",0 if m=="bee-blur" else 1)
        n+=1; continue
    step=1 if fly else 4
    for m,ph in(("bee",0),("bee-blur",1)):
        s.put(t,m,None,"move",[round(x,1),round(y,1)]); s.keys[-1]["ease"]="linear"; s.put(t,m,None,"turn",turn); s.keys[-1]["ease"]="linear"
        w=(4.0 if (n+ph)%2 else -5.0)*(b**.5) if b else .5*math.sin(t*1.9)
        s.put(t,m,"wing","turn",w); s.keys[-1]["ease"]="step" if b else "linear"
        k=t-LAND
        s.put(t,m,"abdomen","turn",1.6*math.sin(t*4.4)*(1 if not fly else .5)+.6*math.sin(t*1.3)); s.keys[-1]["ease"]="linear"
        s.put(t,m,"head","turn",(2.6*math.sin(k*2.7)*(.5+.5*math.sin(k*.6)) if 0<k<GO-LAND else 0)); s.keys[-1]["ease"]="linear"
        s.put(t,m,"mid_leg","turn",(1.2*math.sin(k*1.9+1) if 0<k<GO-LAND else -3)); s.keys[-1]["ease"]="linear"
    s.put(t,"bee-blur",None,"fade",.5 if b else 0); s.keys[-1]["ease"]="step"
    n+=step
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
