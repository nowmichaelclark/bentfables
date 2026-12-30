"""It writes the scene `quiet-sails` as a draft in `out/` (see README.md)."""
import sys,random,math,json;
from kit_sc import *
L=38; r=random.Random(97); U=2160/4110*6245/1400
s=Sc("sails","bg-quay-men",163,L,quiet=False,bgk=1.0,depth=1); s.d["music"]["request"]="bpm=60"
def rig(n): return f"../assets/{n}/{n}.rig.json"
def pin(n): return json.load(open(R+f"assets/{n}/{n}.rig.json"))["parts"][0]["pin"]
s.d["cast"]=[{"name":"river","rig":rig("sails-river"),"at":[0,0],"scale":1,"pin":[0,0],"z":-60}]
A=[930,1575]; B=[1440,1080]
s.d["camera"]=[{"t":t,"at":a,"zoom":z,"ease":"step" if t==0 else "inout"} for t,a,z in [(0,A,2.05),(8,A,2.05),(16,B,1.0),(L,B,1.0)]]
def lin(who,ch,f,ts,part=None):
    for t in ts: s.put(t,who,part,ch,f(t)); s.keys[-1]["ease"]="linear"
def grid(a,b,st): 
    n=round((b-a)/st); return [round(a+(b-a)*i/n,3) for i in range(n+1)]
def g(t,c,a,b): return math.exp(-((t-c)/(a if t<c else b))**2)
# the wind comes over the land from the right, and goes away over the river to the left
def wind(t,x): u=t-(2880-x)/560; return g(u,20.6,1.5,4.2)+.45*g(u,29.5,1.5,2.5)
s.d["cast"].append({"name":"sky","rig":rig("sails-sky"),"at":[-120,0],"scale":1,"pin":[0,0],"z":-59}); lin("sky","move",lambda t:[round(-110+5.2*t,1),0],grid(0,L,2))
# the mirror images, in strips: still, until the wind breaks them
FISH=[(1.8,1010,1500,1.5),(5.0,700,1800,1.1)]
s.d["cast"].append({"name":"mirror","rig":rig("sails-mirror"),"at":[900,1300],"scale":1,"pin":[900,1300],"z":-40})
N=44; Y=[(487+313*((i+.5)/N)**1.2)*U for i in range(N)]
ts=sorted(set(grid(0,9,.2)+grid(9,16.4,.4)+grid(16.4,34,.16)+grid(34,L,.3)))
for i,m in enumerate(Y):
    near=(i+4)/N; p1,p2=r.uniform(0,6.28),r.uniform(0,6.28)
    def f(t,i=i,near=near,p1=p1,p2=p2,m=m):
        w=wind(t,900); fish=0
        for a,x,y,k in FISH:
            if t>a: d=abs(m-y)/ (150*k); fish+=7*k*math.exp(-((d-(t-a)*.42)/.35)**2)*math.exp(-(t-a)/2.2)*math.sin((t-a)*7-d*6)
        slow=1.8*near*math.sin(t*1.1-i*.33)+.9*near*math.sin(t*1.9-i*.7)
        quick=(5+26*near)*w*(math.sin(t*4.6-i*.95+p1*.25)+.6*math.sin(t*7.3-i*1.55+p2*.3))*.5
        return [round(slow+quick+fish,1),round((.3+2.5*w)*near*math.sin(t*3.1-i*.8),1)]
    lin("mirror","move",f,ts,f"strip{i+1}")
# a fish comes up, twice: a ring in the mirror
for j,(t,x,y,k) in enumerate(FISH):
    q=f"ring{j+1}"; s.d["cast"].append({"name":q,"rig":rig("water-ring"),"at":[x,y],"scale":1,"pin":[500,150],"z":-20}); s.put(0,q,None,"fade",0)
    for dt,z,v in [(0,.03,0),(.12,.08,.7),(.9,.3,.6),(2,.56,.42),(3.4,.85,.25),(4.8,1.1,0)]:
        s.put(t+dt,q,None,"scale",[round(z*k,3)]*2); s.keys[-1]["ease"]="linear"; s.put(t+dt,q,None,"fade",v); s.keys[-1]["ease"]="linear"
# the sails lean and fill
wt=sorted(set(grid(0,16,1)+grid(16,L,.2)))
for i,(x,k,ph) in enumerate(((291,1.0,0),(332,.9,1.2),(431,1.25,2.1))):
    n=f"sails-sail-{i+1}"; s.d["cast"].append({"name":f"sail{i+1}","rig":rig(n),"at":[0,0],"scale":1,"pin":[0,0],"z":2+i})
    lin(f"sail{i+1}","turn",lambda t:round(-k*(5.2*wind(t,x*U)+.12*math.sin(t*1.3+ph)+.35*wind(t,x*U)*math.sin(t*3.2+ph)),3),wt,"sail")
    lin(f"sail{i+1}","scale",lambda t:[round(1+.26*wind(t,x*U)*(1+.4*math.sin(t*2.6+ph)),4),1],wt,"sail")
# the trees
s.d["cast"].append({"name":"trees","rig":rig("sails-trees"),"at":[0,0],"scale":1,"pin":[0,0],"z":6})
for i,x in enumerate((655,742,812,900,1050,1185,1330)):
    k=(1.1,.8,.9,1.2,1.0,.75,.85)[i]
    lin("trees","turn",lambda t:round(-k*(1.8*wind(t,x*U)+(.12+1.0*wind(t,x*U))*math.sin(t*2.9+i*1.7)+.3*wind(t,x*U)*math.sin(t*6.1+i)),3),wt,f"tree{i+1}")
# the grass of the bank
for i,(x,y) in enumerate(((852,921),(910,905),(990,921),(1092,921),(1186,921))):
    n=f"sails-grass-{i+1}"; q=(round(x*U),round(y*U)); s.d["cast"].append({"name":f"grass{i+1}","rig":rig(n),"at":list(q),"scale":1,"pin":[q[0]+pin(n)[0],q[1]+pin(n)[1]],"z":8+i})
    lin(f"grass{i+1}","turn",lambda t:round(-(1.6*wind(t,x*U)+(.2+1.1*wind(t,x*U))*math.sin(t*3.4+i*1.3)),3),wt)
# the light: dim, and then clear with the wind
s.d["cast"].append({"name":"dim","rig":rig("cabin-dark"),"at":[1440,1080],"scale":[4.6,4.4],"pin":[360,270],"z":20})
for t,v in [(0,.12),(15,.2),(20,.2),(27,0),(L,0)]: s.put(t,"dim",None,"fade",v)
s.d["cast"].append({"name":"light","rig":rig("sails-light"),"at":[0,0],"scale":2,"pin":pin("sails-light"),"z":-55})
for t,v in [(0,.2),(18,.1),(27.5,1),(L,1)]: s.put(t,"light",None,"fade",v)
s.save(); print(len(s.d["cast"]),len(s.d["keys"]))
