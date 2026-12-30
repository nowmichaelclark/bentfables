"""It writes the scene `quiet-flax` as a draft in `out/` (see README.md)."""
import sys,math,json,random;
from kit_sc import *
L=40.5; F=1/30; U=2880/1790; FREE=11.2
s=Sc("flax","bg-quay-men",1887,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=44"; s.d["cast"]=[]
s.d["camera"]=[{"t":0,"at":[1440,1080],"zoom":1.0,"ease":"step"}]
def st(x,y): return ((x-1085)*U,(y-125)*U)
def cast(n,a,z,at,sc=1):
    pin=json.load(open(R+f"assets/{a}/{a}.rig.json"))["parts"][0]["pin"]; s.d["cast"].append({"name":n,"rig":f"../assets/{a}/{a}.rig.json","at":[round(at[0],1),round(at[1],1)],"scale":sc,"pin":pin,"z":z})
def key(t,who,ch,v,e="linear"): s.put(t,who,None,ch,v); s.keys[-1]["ease"]=e
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
cast("place","flax-place",-60,(0,0)); cast("curl","flax-curl",2,st(2192,842)); cast("tail","flax-tail",2,st(2160,1100))
SEE=[st(*q) for q in [(2110,770),(2150,790),(2176,806),(2200,840),(2208,900),(2204,960),(2190,1010),(2176,1070),(2190,1100),(2250,1150),(2300,1300),(2330,1480),(2900,1480),(2900,100),(1905,100),(1905,330),(1975,440),(2075,640)]]
for k in (1,2,3): cast(f"w{k}",f"flax-wisp-{k}",3,(0,0)); s.d["cast"][-1]["inside"]={"points":[[round(v,1) for v in q] for q in SEE]}
# the air: never even; it grows before the wisp comes free, and once more when it sinks
def air(t):
    b=.32+.22*math.sin(t*.71+.5)+.16*math.sin(t*1.13+2)
    b+=.75*ease((t-7.4)/1.4)*(1-ease((t-9.2)/1.2))+1.15*ease((t-10.2)/.8)*(1-ease((t-12.4)/2.6))+.5*ease((t-23)/1.5)*(1-ease((t-26)/2.5))
    return b*(1-.55*ease((t-34)/4))
def shake(t,p): return math.sin(t*2.3+p)+.55*math.sin(t*3.9+1.7*p)+.3*math.sin(t*6.1+p*.6)
# the way of the wisp in the photo: where it lies on the bundle, then up into the dark, nearly still, down and out
W=[(FREE,2232,912),(12.0,2275,880),(13.2,2340,810),(14.8,2415,700),(16.6,2478,575),(18.4,2516,475),(20.0,2532,432),(21.6,2537,420),(23.2,2541,424),(24.6,2556,452),(26.2,2596,530),(27.8,2612,640),(29.6,2572,770),(31.4,2520,900),(33.2,2528,1050),(35.0,2580,1215),(36.8,2606,1400),(38.4,2612,1570)]
def way(t):
    if t<=W[0][0]: return W[0][1],W[0][2]
    for i in range(len(W)-1):
        a,b=W[i],W[i+1]
        if t<=b[0]:
            p=W[max(0,i-1)]; q=W[min(len(W)-1,i+2)]; h=b[0]-a[0]; u=(t-a[0])/h; r=[]
            for c in (1,2):
                ma=(b[c]-p[c])/(b[0]-p[0])*h if i else 0; mb=(q[c]-a[c])/(q[0]-a[0])*h
                r.append((2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*ma+(-2*u**3+3*u*u)*b[c]+(u**3-u*u)*mb)
            return r
    return W[-1][1],W[-1][2]
last={}
def put(t,w,ch,v,e):
    if last.get((w,ch))==v: return
    last[(w,ch)]=v; key(t,w,ch,v,e)
PER=[(1895,120),(1900,330),(1965,440),(2065,640),(2112,765),(2150,765),(2215,805),(2222,1080),(2120,1105),(2112,1480)]
def edge(y):
    for (a,b),(c,d) in zip(PER,PER[1:]):
        if b<=y<=d: return a+(c-a)*(y-b)/max(1,d-b)
    return 1895
for i in range(int(L*15)+1):
    t=round(i/15,3); a=air(t)
    put(t,"curl","turn",round(2.6*a*shake(t,.3)-2.2*a,2),"linear"); put(t,"curl","scale",[round(1+.03*a*shake(t*.8,2),3),1],"linear")
    put(t,"tail","turn",round(1.15*a*shake(t*.8,1.4)-1.1*a,2),"linear")
prev=0
for i in range(int(38.6*30)):
    t=i*F; a=air(t); x,y=way(t); x+=2; k=ease((t-FREE)/2.2); u=max(0,t-FREE)
    slow=1-.6*ease((t-18.5)/2)*(1-ease((t-23.6)/2))
    if t<FREE:  # one more loose loop: it hangs down along the edge, then the air lifts it
        g=ease((t-7.2)/4.0); turn=78-46*g*min(1.15,a)+3.2*a*shake(t*.9,2.2)*(.35+g); x+=-14+16*g; y+=52-46*g; op=.30+.30*g*a
        last_turn=turn
    else:
        prev+=F*slow*(5.5+11*math.exp(-u*.5)+4*math.sin(t*.63)); turn=last_turn-prev+(1-k)*1.5*a*(shake(t*.9,2.2)-shake(FREE*.9,2.2)); y+=6*(1-k)
        op=.62+.38*math.sin(t*.47-1.2)*slow+.10*math.sin(t*1.21)
        x+=k*9*math.sin(t*1.05); y+=k*7*math.sin(t*1.37+1)
        if t>13.4: assert x-230>edge(y)-60 or x-130>edge(y),(t,x,y)
    # it turns in the air: narrower and wider, and the parts bend against each other
    lean=.80+.20*math.cos(t*.41+.6); fat=1.0-.45*(1-op)+.10*math.sin(t*.77)
    px,py=st(x,y); f=.88+.12*ease((900-y)/300)*(1 if t>FREE else 0)-.16*ease((y-800)/400)*(t>25)
    c,n=math.cos(math.radians(turn)),math.sin(math.radians(turn))
    for w,dt,dx,dy,ph in (("w1",0,0,0,0),("w2",-11,10,-9,1.9),("w3",10,-12,8,3.7)):
        sw=.5*math.sin(t*.9+ph)+.35*math.sin(t*1.7+2*ph); ang=turn+dt*op+5.5*sw*op; ox,oy=dx*op+4*sw,dy*op*1.4+3*sw
        if i%2: continue
        q=(px+ox*c-oy*n,py+ox*n+oy*c)
        key(round(t,3),w,"move",[round(q[0],1),round(q[1],1)]); key(round(t,3),w,"turn",round(ang,2)); key(round(t,3),w,"scale",[round(lean*(1+.05*sw),3),round(fat*(1+.10*sw),3)])
        if i%6==0: key(round(t,3),w,"fade",round(f,2))
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
