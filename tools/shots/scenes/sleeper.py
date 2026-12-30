"""It writes the scene `quiet-sleeper` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=41.0; U=2880/2668; A1,A2=16.0,25.0
s=Sc("sleeper","bg-quay-men",1895,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
def st(x,y): return ((x-156)*U,(y-123)*U)
whole={"at":[1440,1080],"zoom":1.0,"ease":"step"}
def cam(x,y,z): p=st(x,y); return {"at":[round(min(max(p[0],1440/z),2880-1440/z)),round(min(max(p[1],1080/z),2160-1080/z))],"zoom":z,"ease":"step"}
s.d["camera"]=[{"t":0,**whole},{"t":A1-.006,**cam(650,900,1.9)},{"t":A2-.006,**whole}]
def cast(n,a,z,at,scale=1):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0]),round(at[1])],"scale":scale,"pin":pin,"z":z})
def key(t,who,ch,v): s.put(max(0,round(t,3)),who,None,ch,v); s.keys[-1]["ease"]="linear"
cast("place","sleeper-place",-60,(0,0)); cast("glow","sleeper-glow",1,st(900,1880))
cast("stone","sleeper-stone",90,st(156,1752))
sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
i=0
while i*.5<=L:
    t=i*.5; key(t,"glow","fade",round(max(0,min(1,.42+.2*math.sin(t*.9)+.14*math.sin(t*1.73+1)+.1*math.sin(t*2.9+2))),2)); i+=1
r=random.Random(7); n=0
def wisp(t0,life,kind,a,b,k0,k1,top,sway,turn,late=1):
    """from a to b (photo), from size k0 to k1; it is born in the thick smoke and thins as it goes"""
    global n; n+=1; w=f"w{n}"; pa=st(*a); cast(w,f"sleeper-wisp-{kind}",3+n,pa)
    ph=r.random()*6; tilt=r.choice((-1,1))
    def at(t):
        u=max(0,min(1,(t-t0)/life)); rise=u**1.12
        x=(a[0]+(b[0]-a[0])*u**late+sway*math.sin(ph+u*4.2)*u)*U-a[0]*U; y=(b[1]-a[1])*rise*U
        k=k0+(k1-k0)*u**.8; f=top*sm(u/.16)*(1-sm((u-.42)/.58))
        return [round(x,1),round(y,1)],[round(k*(1+.10*math.sin(ph+u*5)),3),round(k*(1.05+.3*u+.08*math.sin(ph+1+u*4)),3)],round(f,3),round(tilt*turn*u,2)
    ts=[0.0]+[x for x in (t0+j*life/16 for j in range(17)) if .05<x<L]
    if t0>0: key(0,w,"fade",0)
    for t in ts:
        m,k,f,q=at(t)
        if t==0 and t0>0: f=0
        key(t,w,"move",m); key(t,w,"scale",k); 
        if not(t==0 and t0>0): key(t,w,"fade",f)
        key(t,w,"turn",q)
t=-11.0
while t<L-1.5:   # the column before the canoe and up into the sky
    life=r.uniform(11,15); wisp(t,life,r.choice((1,2,3,1,3)),(r.uniform(250,430),r.uniform(1290,1400)),(r.uniform(150,480),r.uniform(170,420)),r.uniform(.75,.95),r.uniform(1.7,2.5),r.uniform(.55,.95)*(1 if t<25 else .55),r.uniform(20,60),r.uniform(4,16)); t+=r.uniform(1.2,2.9)
t=-5.0
while t<L-1.5:   # small ones that creep out between the logs
    life=r.uniform(6,8.5); wisp(t,life,r.choice((2,3)),(r.uniform(640,700),r.uniform(1690,1725)),(r.uniform(700,830),r.uniform(1560,1600)),.35,r.uniform(.6,.8),r.uniform(.3,.5),12,14); t+=r.uniform(3.2,5.4)
wisp(23.6,15.5,1,(400,1330),(760,330),.95,2.5,1.0,30,10,2.2)   # the last, larger one
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
