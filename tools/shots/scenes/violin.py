"""It writes the scene `quiet-violin` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=33.0; F=1/30; U=2880/1216; K=.21; SIT=7.6; GO=25.4
s=Sc("moth","bg-quay-men",1868,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def st(x,y): return ((x-470)*U,(y-213)*U)
def cast(n,a,z,at=(0,0),sc=1):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z})
def key(t,who,ch,v,e="linear"): s.put(max(0,t),who,None,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
fr=lambda t:round(round(t/F)*F-.006,3)
SIT,GO=[round(v/F)*F for v in (SIT,GO)]
cast("place","violin-place",-60,sc=2)
for n,a,z in (("far","wing-far",1),("body","body",2),("f1","feeler-1",2),("f2","feeler-2",3),("wing","wing",4),("fly1","fly-1",5),("fly2","fly-2",5),("fly3","fly-3",5)): cast(n,f"bow-moth-{a}",z)
FEET=(800,1512); J={"body":FEET,"far":(650,1020),"wing":(650,1020),"f1":(572,918),"f2":(540,915)}
AT=st(1566,391); A=-33; k=.90
def breathe(t): return .02*math.sin(t*1.9)
def openw(t):  # how far the wings are open
    o=.55*math.exp(-max(0,t-SIT)*2.2)
    for a,up,hold,down,h in ((10.2,1.7,.5,1.6,.85),(15.0,1.9,1.6,2.1,1.0),(24.75,.16,0,.14,.35),(25.1,.15,0,.13,.5)):
        o=max(o,h*ease((t-a)/up)*(1-ease((t-a-up-hold)/down)))
    return o
def local(p,j,t,dy):  # where a joint of the moth is on the stage
    a=math.radians(A); x=-(j[0]-FEET[0])*K*k; y=(j[1]-FEET[1])*K*k*(1+dy); return AT[0]+x*math.cos(a)-y*math.sin(a),AT[1]+x*math.sin(a)+y*math.cos(a)
last={}
def put(i,w,ch,v):
    o=last.get((w,ch))
    if o and o[1]==v: last[(w,ch)]=(o[0],v,i); return
    if o and o[2]>o[0]: key(fr(o[2]*F),w,ch,o[1])
    key(fr(i*F),w,ch,v); last[(w,ch)]=(i,v,i)
for i in range(round(SIT/F),round(GO/F)+1):
    t=i*F; o=openw(t); u=t-SIT; dy=-.10*math.exp(-u*6)*math.cos(u*16)+.006*math.sin(t*2.3)
    f=lambda p:sum(h*math.exp(-((t-a)/.16)**2) for a,h in p)
    turns={"body":0,"wing":-13*o,"far":21*o,"f1":3*math.sin(t*.7)*math.sin(t*1.9)+f([(9.1,11),(9.5,-6),(13.9,9),(19.6,12),(20.0,-5),(22.8,8),(24.5,-14)]),"f2":3*math.sin(t*.8+2)*math.sin(t*1.5)+f([(9.3,-9),(14.1,7),(19.8,-10),(22.6,-7),(24.55,12)])}
    for w,extra in turns.items():
        q=local(w,J[w],t,dy); put(i,w,"move",[round(q[0],1),round(q[1],1)]); put(i,w,"turn",round(A+extra,1)); sc=[k,round(k*(1+dy),3)]
        if w=="wing": sc=[round(k*(1-.05*o),3),round(k*(1-.20*o),3)]
        if w=="far": sc=[round(k*(1-.08*o),3),round(k*(1-.10*o),3)]
        put(i,w,"scale",sc)
for w in J: key(0,w,"fade",0,"step"); key(fr(SIT),w,"fade",1,"step"); key(fr(GO),w,"fade",0,"step")
H=local("wing",J["wing"],SIT,0); hp=(H[0]/U+470,H[1]/U+213)
IN=[(0,1672,905),(.45,1632,800),(.9,1655,690),(1.3,1595,600),(1.7,1640,500),(2.05,1628,400),(2.35,1590,335),(2.6,hp[0]+3,hp[1]-12),(83/30,*hp)]
OUT=[(0,*hp),(.25,1540,330),(.6,1500,355),(1.0,1462,300),(1.4,1490,262),(1.8,1440,235),(2.2,1462,190),(2.5,1440,150)]
def cr(P,t,c):
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]
        if t<=b[0]:
            p=P[max(0,i-1)]; q=P[min(len(P)-1,i+2)]; h=b[0]-a[0]; u=(t-a[0])/h
            ma=(b[c]-p[c])/(b[0]-p[0])*h if i else 0; mb=(q[c]-a[c])/(q[0]-a[0])*h
            return (2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*ma+(-2*u**3+3*u*u)*b[c]+(u**3-u*u)*mb
    return P[-1][c]
for w in ("fly1","fly2","fly3"): key(0,w,"fade",0,"step")
for P,t0,fade in ((IN,SIT-83*F,lambda u:ease((u-.1)/1.5)),(OUT,GO,lambda u:1-ease((u-.7)/1.6))):
    n=round(P[-1][0]/F)
    for i in range(n):
        u=i*F; x,y=cr(P,u,1),cr(P,u,2)+5*math.sin(i*1.9); assert x>1400 and (y<560 or x>1500),(u,x,y)
        q=st(x,y); on=("fly1","fly2","fly3","fly2")[i%4]; t=fr(t0+u); fl=-1 if P is OUT and i>3 else 1
        key(t,on,"fade",round(.92*fade(u),2),"step"); [key(t,o,"fade",0,"step") for o in ("fly1","fly2","fly3") if o!=on]; key(t,on,"move",[round(q[0],1),round(q[1],1)],"step"); key(t,on,"turn",round(fl*(-28+16*math.sin(u*5.1)),1),"step"); key(t,on,"scale",[fl*k,k],"step")
    for w in ("fly1","fly2","fly3"): key(fr(t0+n*F),w,"fade",0,"step")
s.save(); print(len(s.d["cast"]),len(s.d["keys"]),[round(v) for v in hp])
